# Page: OpenShell Overview

# OpenShell Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/build-from-issue/SKILL.md](.agents/skills/build-from-issue/SKILL.md)
- [.agents/skills/create-github-issue/SKILL.md](.agents/skills/create-github-issue/SKILL.md)
- [.agents/skills/create-github-pr/SKILL.md](.agents/skills/create-github-pr/SKILL.md)
- [.agents/skills/create-spike/SKILL.md](.agents/skills/create-spike/SKILL.md)
- [.agents/skills/fix-security-issue/SKILL.md](.agents/skills/fix-security-issue/SKILL.md)
- [.agents/skills/review-github-pr/SKILL.md](.agents/skills/review-github-pr/SKILL.md)
- [.agents/skills/review-security-issue/SKILL.md](.agents/skills/review-security-issue/SKILL.md)
- [.agents/skills/sync-agent-infra/SKILL.md](.agents/skills/sync-agent-infra/SKILL.md)
- [.agents/skills/triage-issue/SKILL.md](.agents/skills/triage-issue/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [crates/openshell-cli/src/main.rs](crates/openshell-cli/src/main.rs)
- [crates/openshell-cli/src/run.rs](crates/openshell-cli/src/run.rs)
- [crates/openshell-cli/tests/ensure_providers_integration.rs](crates/openshell-cli/tests/ensure_providers_integration.rs)
- [crates/openshell-cli/tests/mtls_integration.rs](crates/openshell-cli/tests/mtls_integration.rs)
- [crates/openshell-cli/tests/provider_commands_integration.rs](crates/openshell-cli/tests/provider_commands_integration.rs)
- [crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs](crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs)
- [crates/openshell-cli/tests/sandbox_name_fallback_integration.rs](crates/openshell-cli/tests/sandbox_name_fallback_integration.rs)
- [crates/openshell-core/src/config.rs](crates/openshell-core/src/config.rs)
- [crates/openshell-gateway/src/lib.rs](crates/openshell-gateway/src/lib.rs)
- [crates/openshell-server/src/cli.rs](crates/openshell-server/src/cli.rs)
- [crates/openshell-server/src/compute/mod.rs](crates/openshell-server/src/compute/mod.rs)
- [crates/openshell-server/src/config_file.rs](crates/openshell-server/src/config_file.rs)
- [crates/openshell-server/src/grpc/mod.rs](crates/openshell-server/src/grpc/mod.rs)
- [crates/openshell-server/src/grpc/policy.rs](crates/openshell-server/src/grpc/policy.rs)
- [crates/openshell-server/src/grpc/provider.rs](crates/openshell-server/src/grpc/provider.rs)
- [crates/openshell-server/src/grpc/sandbox.rs](crates/openshell-server/src/grpc/sandbox.rs)
- [crates/openshell-server/src/lib.rs](crates/openshell-server/src/lib.rs)
- [crates/openshell-server/src/storage_proto.rs](crates/openshell-server/src/storage_proto.rs)
- [crates/openshell-server/tests/common/mod.rs](crates/openshell-server/tests/common/mod.rs)
- [crates/openshell-server/tests/supervisor_relay_integration.rs](crates/openshell-server/tests/supervisor_relay_integration.rs)
- [docs/how-it-works/gateways/configuration.mdx](docs/how-it-works/gateways/configuration.mdx)
- [docs/how-it-works/sandboxes/overview.mdx](docs/how-it-works/sandboxes/overview.mdx)
- [proto/openshell.proto](proto/openshell.proto)
- [sdk/go/proto/openshellv1/openshell.pb.go](sdk/go/proto/openshellv1/openshell.pb.go)
- [skills/debug-openshell-cluster/SKILL.md](skills/debug-openshell-cluster/SKILL.md)
- [skills/openshell-cli/SKILL.md](skills/openshell-cli/SKILL.md)

</details>



OpenShell is a secure, private runtime for fleets of autonomous AI agents [README.md:19](). Agents frequently require powerful capabilities—such as reading files, installing packages, calling APIs, and utilizing credentials—which traditionally expose host systems to severe risks. OpenShell provides these capabilities without granting unrestricted access to sensitive data, secrets, or network infrastructure through declarative YAML policies and deep kernel-level isolation [README.md:19]().

This page introduces the core architecture, primary components, repository layout, and the agent-first development model that underpins the system.

---

## Core Architecture: Gateway, Supervisor, and Sandbox

OpenShell divides its responsibilities into three distinct operational tiers to enforce defense-in-depth security:

1. **Gateway (`openshell-server`)**: The authenticated control-plane server responsible for managing sandbox lifecycles, authenticating clients via mTLS or OIDC, issuing session JWTs, and persisting global configuration and policy states [AGENTS.md:26]().
2. **Supervisor (`openshell-supervisor-network`, `openshell-supervisor-process`)**: The local agent-side and host-side monitoring runtime that enforces process identity, intercepts system calls via Landlock/seccomp, and mediates network and inference requests [AGENTS.md:28-62]().
3. **Sandbox (`openshell-sandbox`, `crates/openshell-sandbox`)**: The isolated execution environment where untrusted agent workloads run with strictly reduced capabilities [AGENTS.md:27]().

### Component Topology and Code Mapping

The following diagram bridges natural language subsystem names to concrete Rust crates, structs, and service definitions within the codebase (`[crates/openshell-server/src/lib.rs]()`, `[crates/openshell-cli/src/main.rs]()`).

```mermaid
graph TB
subgraph "User_Space"
    CLI["openshell_cli<br/>(crates/openshell-cli)"]
    TUI["openshell_tui<br/>(crates/openshell-tui)"]
    SDK["Python_SDK<br/>(python/openshell)"]
end

subgraph "Control_Plane_Gateway"
    GW_SERVER["OpenShellService<br/>(crates/openshell-server)"]
    STORE["Store Persistence<br/>(crates/openshell-server/persistence)"]
    CDRV["ComputeDriver<br/>(crates/openshell-driver-*)"]
    PROV["ProviderCatalog<br/>(crates/openshell-providers)"]
end

subgraph "Execution_Plane_Sandbox"
    SUP["SandboxRuntime<br/>(crates/openshell-sandbox)"]
    NET_SUP["NetworkSupervisor<br/>(crates/openshell-supervisor-network)"]
    PROC_SUP["ProcessSupervisor<br/>(crates/openshell-supervisor-process)"]
    OPA["OpaEngine<br/>(crates/openshell-policy)"]
    ROUTER["PrivacyRouter<br/>(crates/openshell-router)"]

    subgraph "Agent_Isolation"
        AGENT_PROC["RestrictedAgentProcess<br/>(e.g., Claude Code)"]
        OCSF["OcsfEventLogger<br/>(crates/openshell-ocsf)"]
    end
end

CLI -->|"gRPC / Tonic"| GW_SERVER
TUI -->|"gRPC / Tonic"| GW_SERVER
GW_SERVER --> STORE
GW_SERVER --> CDRV
GW_SERVER --> PROV
CDRV -->|"provisions"| SUP
SUP -->|"spawn + restrict"| AGENT_PROC
AGENT_PROC -->|"egress"| NET_SUP
NET_SUP -->|"evaluate"| OPA
NET_SUP -->|"inference.local"| ROUTER
PROC_SUP -->|"monitor"| AGENT_PROC
AGENT_PROC -->|"telemetry"| OCSF
```

**Diagram: OpenShell Component Topology and Code Mapping**

**Sources:** [AGENTS.md:24-70](), [crates/openshell-server/src/lib.rs:26-58](), [crates/openshell-cli/src/main.rs:79-127]()

---

## Key Components and Implementation Details

### 1. Gateway Server (`openshell-server`)
Implemented in `[crates/openshell-server/src/lib.rs]()`, the gateway exposes a multiplexed gRPC and HTTP listener [crates/openshell-server/src/lib.rs:7-11](). It delegates sandbox provisioning to pluggable compute drivers (`ComputeDriver` trait implementations) such as Docker, Podman, Kubernetes, and VM runtimes [crates/openshell-server/src/compute/mod.rs:36-48](). State is durability-guaranteed via a `Store` abstraction supporting SQLite and Postgres backends [crates/openshell-server/src/lib.rs:38]().

### 2. Sandbox Supervisors (`openshell-supervisor-network` & `openshell-supervisor-process`)
These supervisor runtimes enforce security boundaries directly around the agent container or virtual machine:
- **Process Isolation**: Drops capabilities and applies strict seccomp filters and Landlock filesystem rules [AGENTS.md:27-33]().
- **Binary Identity**: Resolves executable paths securely via procfs (`openshell-binary-identity`) to prevent binary substitution attacks [AGENTS.md:30]().

### 3. Inference and Privacy Routing (`inference.local`)
When agents call `https://inference.local`, the network supervisor strips raw agent credentials and injects gateway-managed provider tokens before forwarding traffic to approved LLM endpoints [README.md:19-26]().

---

## Protection Layers

OpenShell enforces policy across four primary vectors, combining static restriction at startup with dynamic hot-reloadable rule evaluation:

| Layer | Enforcement Component | Purpose | Enforcement Model |
|---|---|---|---|
| **Filesystem** | `openshell-supervisor-process` | Prevent unauthorized file reads/writes | Static (applied at sandbox startup) |
| **Network** | `openshell-supervisor-network` | Restrict outbound TCP/UDP endpoints and domains | Dynamic (hot-reloadable via OPA) |
| **Process** | `openshell-supervisor-process` | Control allowed system calls and signals | Static (applied at sandbox startup) |
| **Inference** | `openshell-supervisor-network` | Reroute LLM calls and inject provider secrets | Dynamic (hot-reloadable) |

### Data Flow: Request Enforcement and Inference Routing

```mermaid
sequenceDiagram
    participant Agent as "RestrictedAgentProcess<br/>(crates/openshell-sandbox)"
    participant Proxy as "NetworkSupervisor<br/>(crates/openshell-supervisor-network)"
    participant OPA as "OpaEngine<br/>(crates/openshell-policy)"
    participant Router as "PrivacyRouter<br/>(crates/openshell-router)"
    participant Ext as "ExternalServices"

    Agent->>Proxy: "TCP CONNECT / HTTP Request"
    Proxy->>Proxy: "Resolve Binary Identity (SHA256)"
    Proxy->>OPA: "evaluate(binary, destination, port)"
    
    alt Denied
        OPA-->>Proxy: "Deny"
        Proxy-->>Agent: "403 Forbidden / Connection Reset"
    else Allowed
        OPA-->>Proxy: "Allow"
        Proxy->>Ext: "Forward Traffic"
        Ext-->>Agent: "Response"
    else Inference (inference.local)
        OPA-->>Proxy: "Route to Inference"
        Proxy->>Router: "Forward Request"
        Router->>Router: "Inject Managed Credentials"
        Router->>Ext: "Forward to LLM Provider"
        Ext-->>Agent: "Inference Response"
    end
```

**Diagram: Request Enforcement and Inference Routing Data Flow**

**Sources:** [README.md:19-26](), [AGENTS.md:33-61]()

---

## Repository Layout

OpenShell organizes its codebase into modular crates, integration test harnesses, protocols, and deployment scripts:

| Directory | Description & Code Mapping |
|---|---|
| `crates/` | Core Rust crates including gateway server (`openshell-server`), sandbox runtime (`openshell-sandbox`), supervisor (`openshell-supervisor-network`), policy engine (`openshell-policy`), and drivers [AGENTS.md:23-63]() |
| `proto/` | Protobuf service definitions (`openshell.proto`, `sandbox.proto`, `compute_driver.proto`) for gRPC contracts [AGENTS.md:66]() |
| `deploy/` | Dockerfiles, Kubernetes manifests, and Helm charts for production gateway orchestration [AGENTS.md:69]() |
| `sdk/` | Official language client SDKs for Go, TypeScript, and Rust [README.md:71-73]() |
| `python/openshell/` | Python SDK bindings and CLI wrappers [README.md:70]() |
| `e2e/` | End-to-end integration test suites exercising full gateway, driver, and policy workflows [AGENTS.md:67-68]() |
| `tests/` | Unit, integration, and component tests across workspace crates |
| `examples/` | Sample policies, Jupyter integrations, multi-agent workflows, and custom proxy configurations |
| `providers/` | Credential provider schemas and YAML registry definitions for cloud secrets and APIs |
| `telemetry/` | Telemetry collection logic and anonymous operational reporting configurations [README.md:83-88]() |

**Sources:** [README.md:64-88](), [AGENTS.md:21-71]()

---

## Development Philosophy: Agent-First

OpenShell is engineered using an **agent-first** philosophy: systems are designed and implemented with the assistance of autonomous AI agents while human maintainers direct project architecture, security reviews, and roadmaps [CONTRIBUTING.md:3](). Key tenets include:
- **Agent Skills:** Modular skills under `skills/` (for users) and `.agents/skills/` (for contributors) automate diagnostics, CLI operations, and issue triage [CONTRIBUTING.md:77-88]().
- **Vouch System:** To ensure contribution integrity, first-time contributors must complete a peer-review vouch process before pull requests are evaluated [CONTRIBUTING.md:21-33]().

**Sources:** [CONTRIBUTING.md:3-33](), [AGENTS.md:1-20]()

---

## Next Steps

To explore OpenShell in depth, proceed to the following comprehensive wiki sections:
- **Getting Started** (Installation, First Sandbox, System Requirements) [README.md:34-42]()
- **Core Concepts** (Sandboxes, Gateways, Policies, Providers) [README.md:45-48]()
- **CLI Reference** (Gateway, Sandbox, Policy, TUI commands) [AGENTS.md:24]()
- **Gateway Architecture & Deployment** (Runtime, PKI, Helm, Persistence) [AGENTS.md:26]()
- **Sandbox System** (Isolation backends, Network mediation, OCSF logging) [AGENTS.md:27-37]()
- **Policy System** (OPA integration, L4/L7 enforcement, Prover) [AGENTS.md:33-57]()
- **Compute Drivers** (Docker, Podman, Kubernetes, VM, MXC) [AGENTS.md:48-55]()
- **APIs, SDKs and Extensibility** (gRPC services, Interceptors, Middleware) [AGENTS.md:36-60]()
- **Advanced Features and Examples** (Inference routing, GPU, Agent Launchers) [AGENTS.md:70]()
- **Development & Contributing** (mise tasks, Agent-first model, RFCs) [CONTRIBUTING.md:3-80]()
- **Testing & Quality** (E2E suites, Conformance, VM harness) [AGENTS.md:67-68]()
- **Build & Release System** (Versioning, CI gates, Packaging) [README.md:17]()
- **Glossary** (Domain terminology and code pointers) [README.md:19]()

**Sources:** [README.md:17-53](), [AGENTS.md:20-71](), [CONTRIBUTING.md:3-80]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-release-canary/SKILL.md](.agents/skills/test-release-canary/SKILL.md)
- [.github/workflows/release-canary.yml](.github/workflows/release-canary.yml)
- [docs/about/installation.mdx](docs/about/installation.mdx)
- [docs/about/support-matrix.mdx](docs/about/support-matrix.mdx)
- [docs/how-it-works/policies/prover.mdx](docs/how-it-works/policies/prover.mdx)
- [docs/how-it-works/sandboxes/runtimes.mdx](docs/how-it-works/sandboxes/runtimes.mdx)
- [install.sh](install.sh)
- [snap/hooks/install](snap/hooks/install)
- [snap/hooks/post-refresh](snap/hooks/post-refresh)
- [snapcraft.yaml](snapcraft.yaml)
- [tasks/scripts/test-install-sh.sh](tasks/scripts/test-install-sh.sh)
- [tasks/scripts/test-packaging-assets.sh](tasks/scripts/test-packaging-assets.sh)
- [tasks/scripts/test-snap-install-hook.sh](tasks/scripts/test-snap-install-hook.sh)

</details>



This section guides you through installing OpenShell and creating your first sandbox. OpenShell provides a secure, policy-governed runtime for AI agents by isolating them in sandboxed environments `[docs/about/installation.mdx:11-12]()`.

For detailed platform requirements and kernel dependencies, see [System Requirements](#2.3). For a comprehensive walkthrough of sandbox creation and agent interaction, see [Creating Your First Sandbox](#2.2). For details on the installation script and package managers, see [Installation](#2.1).

## Overview of Getting Started Flow

OpenShell consists of two primary runtime components: the **CLI** (the `openshell` binary) and the **Gateway** (the control plane managing sandbox lifecycles) `[docs/about/installation.mdx:11-23]()`. On local machines, the gateway typically runs as a background service (systemd or Homebrew) and manages sandboxes via Docker, Podman, or a MicroVM driver `[docs/about/installation.mdx:66-76]()`.

### Diagram: Natural Language to Code Entity Space: Installation & Bootstrap

The following diagram maps the high-level installation and startup concepts to the specific code entities and scripts that implement them.

```mermaid
flowchart TB
    subgraph "Installation Space"
        INSTALL_SH["install.sh script"]
        DETECT_LIBC["detect_glibc_version()"]
        OS_CHECK["semver_at_least()"]
    end

    subgraph "CLI Bootstrap Space"
        CLI_BIN["openshell CLI"]
        STATUS_CMD["openshell status"]
        GW_ADD["openshell gateway add"]
        RESOLVE_GW["resolve_gateway()"]
    end

    subgraph "Gateway Service Space"
        GW_BIN["openshell-gateway binary"]
        SYSTEMD["openshell-gateway.service (Linux)"]
        BREW_SVC["openshell brew service (macOS)"]
        SNAP_GW["snap.openshell.user-gateway (Snap)"]
    end

    INSTALL_SH -->|"checks libc"| DETECT_LIBC
    INSTALL_SH -->|"verifies version"| OS_CHECK
    INSTALL_SH -->|"installs"| GW_BIN
    INSTALL_SH -->|"starts"| SYSTEMD
    INSTALL_SH -->|"starts"| BREW_SVC
    INSTALL_SH -->|"manages"| SNAP_GW
    CLI_BIN -->|"resolves context"| RESOLVE_GW
    CLI_BIN -->|"verifies connection"| STATUS_CMD
    STATUS_CMD -->|"Health RPC"| GW_BIN
    GW_ADD -->|"registers metadata"| GW_BIN
```

Sources: `[install.sh:107-136](), [install.sh:187-198](), [docs/about/installation.mdx:11-23](), [snapcraft.yaml:163-168]()`

## Installation Methods

The recommended way to install OpenShell is via the official installation script, which detects your OS and uses the native package manager (RPM, DEB, or Homebrew) `[install.sh:7-9]()`. Alternatively, users on supported Linux distributions can install via Snap `[docs/about/installation.mdx:104-106]()`.

### Supported Installation Targets

| Method | Platform | Details |
|--------|----------|---------|
| **Binary Script** | Linux / macOS | `curl -LsSf https://raw.githubusercontent.com/NVIDIA/OpenShell/main/install.sh | sh` installs packages and starts the gateway service; the script detects glibc version on Linux to ensure compatibility `[install.sh:187-213]()` |
| **Homebrew** | macOS (Apple Silicon) | Installs `openshell` CLI and starts a launchd service managed by Homebrew `[docs/about/installation.mdx:91-98]()` |
| **APT / DNF** | Ubuntu / Fedora | Linux distributive package installation (`.deb` or `.rpm`) installs the service as a systemd user service `[docs/about/installation.mdx:104-106]()` |
| **Snap** | Linux | Strict confinement snap package with Docker requirements, providing CLI, TUI, Prover, and Gateway as snap apps `[snapcraft.yaml:108-168]()`, `[docs/about/installation.mdx:135-144]()` |
| **Helm** | Kubernetes | Deploy gateway in a cluster with Helm charts, specifying version explicitly or using dev/pipeline tags `[docs/about/installation.mdx:50-65]()` |

The install script respects environment variables like `OPENSHELL_VERSION` (for version pinning) and `OPENSHELL_INSTALL_METHOD` (for selecting package type) `[install.sh:16-67]()`. To upgrade from older versions or migrate installation types, the installer includes guard logic and prompts `[install.sh:162-198]()`. The script also configures your PATH and manages gateway service start accordingly.

For package metadata validation and packaging artifacts tests, see relevant scripts in `tasks/scripts/` `[tasks/scripts/test-packaging-assets.sh:40-147]()`. Snap packaging strictly enforces confinement and dependencies listed in `snapcraft.yaml` `[snapcraft.yaml:87-168]`. 

For detailed install instructions and setup of the service, see [Installation](#2.1).

Sources: `[install.sh:7-67](), [docs/about/installation.mdx:50-144](), [snapcraft.yaml:87-168](), [tasks/scripts/test-packaging-assets.sh:40-147]()`

## Creating Your First Sandbox

Once the gateway is running, users create sandboxes to run isolated agent workloads. Sandboxes are ephemeral, isolated runtime environments managed by the gateway and enabled by compute drivers `[docs/how-it-works/sandboxes/runtimes.mdx:11-16]()`.

### Diagram: Sandbox Creation and Gateway Interaction Sequence

The CLI facilitates sandbox creation by interacting with the gateway via gRPC, which in turn uses the configured compute driver to prepare the sandbox runtime.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "openshell CLI"
    participant GW as "Gateway (openshell-gateway)"
    participant Driver as "ComputeDriver (Docker/Podman/VM)"

    User->>CLI: "openshell sandbox create -- claude"
    Note over CLI: "Pick up local API keys from environment"
    CLI->>GW: "CreateSandboxRequest (gRPC)"
    GW->>Driver: "CreateSandbox (gRPC)"
    Driver-->>GW: "Sandbox Metadata"
    GW-->>CLI: "SandboxResponse (Phase: Provisioning)"
    CLI->>GW: "WatchSandboxRequest (Stream)"
    GW-->>CLI: "SandboxStreamEvent"
    CLI->>User: "Sandbox Ready (Phase: Ready)"
```

Sources: `[docs/how-it-works/sandboxes/runtimes.mdx:11-25]()`

### Verifying Sandbox Security

The default sandbox policy strictly limits outbound access, enforcing a secure boundary. Verification steps:

1. Create sandbox: `openshell sandbox create --name demo` `[docs/about/installation.mdx:89-92]()`
2. Test blocked network access: `openshell sandbox exec -n demo -- curl https://api.github.com`
3. Attach provider credentials to enable access to services `[docs/how-it-works/sandboxes/runtimes.mdx:91-106]()`
4. Connect interactively: `openshell sandbox connect demo` `[docs/about/installation.mdx:89-92]()`

See the detailed tutorial in [Creating Your First Sandbox](#2.2) for a step-by-step walkthrough.

Sources: `[docs/about/installation.mdx:89-92](), [docs/how-it-works/sandboxes/runtimes.mdx:91-106]()`

## System Requirements Overview

OpenShell leverages modern OS and kernel features for sandbox isolation, networking, and security `[docs/about/support-matrix.mdx:9-10]()`. Understanding system prerequisites ensures proper installation and runtime behavior.

| Requirement          | Minimum Version / Feature                | Notes                                     |
|----------------------|----------------------------------------|-------------------------------------------|
| **glibc**            | 2.28+                                  | Linux gateway and CLI packages require this minimum `[install.sh:27-27]()` |
| **Docker**           | 28.0 or later                          | Needed for Docker compute driver support `[docs/about/installation.mdx:72-72]()` |
| **Podman**           | 5.x                                   | Required for rootless Podman compute driver on Linux `[docs/about/installation.mdx:73-73]()` |
| **macOS**            | Apple Silicon (arm64)                   | For Homebrew-managed gateway, requires Hypervisor.framework for VM driver `[docs/about/installation.mdx:74-74]()` |
| **Kernel Features**  | Landlock, seccomp notify, namespaces    | Kernel security features for isolation (see [System Requirements](#2.3)) |
| **Service Support**  | systemd user services or launchd         | For managing the gateway background service `[docs/about/installation.mdx:93-107]()` |

For comprehensive details on each platform, runtime, and kernel configuration, see [System Requirements](#2.3).

Sources: `[install.sh:27-27](), [docs/about/installation.mdx:72-107](), [docs/about/support-matrix.mdx:9-10]()`

## Next Steps

- **Installation:** Learn how to customize the install and verify your setup in [Installation](#2.1).
- **First Sandbox:** Follow the detailed tutorial to launch your first agent in [Creating Your First Sandbox](#2.2).
- **System Requirements:** Review detailed platform and driver requirements in [System Requirements](#2.3).

---

This page provides a high-level view to help you get going with OpenShell's installation, sandbox creation, and prerequisite review. For full details, please navigate to the child pages linked above.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-release-canary/SKILL.md](.agents/skills/test-release-canary/SKILL.md)
- [.github/workflows/release-canary.yml](.github/workflows/release-canary.yml)
- [.github/workflows/rpm-package.yml](.github/workflows/rpm-package.yml)
- [.packit.yaml](.packit.yaml)
- [deploy/man/openshell-gateway.8.md](deploy/man/openshell-gateway.8.md)
- [deploy/rpm/CONFIGURATION.md](deploy/rpm/CONFIGURATION.md)
- [deploy/rpm/QUICKSTART.md](deploy/rpm/QUICKSTART.md)
- [deploy/rpm/TROUBLESHOOTING.md](deploy/rpm/TROUBLESHOOTING.md)
- [deploy/rpm/gateway.toml.default](deploy/rpm/gateway.toml.default)
- [docs/about/installation.mdx](docs/about/installation.mdx)
- [docs/about/support-matrix.mdx](docs/about/support-matrix.mdx)
- [docs/how-it-works/policies/prover.mdx](docs/how-it-works/policies/prover.mdx)
- [docs/how-it-works/sandboxes/runtimes.mdx](docs/how-it-works/sandboxes/runtimes.mdx)
- [install.sh](install.sh)
- [openshell.spec](openshell.spec)
- [snap/hooks/install](snap/hooks/install)
- [snap/hooks/post-refresh](snap/hooks/post-refresh)
- [snapcraft.yaml](snapcraft.yaml)
- [tasks/scripts/test-install-sh.sh](tasks/scripts/test-install-sh.sh)
- [tasks/scripts/test-packaging-assets.sh](tasks/scripts/test-packaging-assets.sh)
- [tasks/scripts/test-snap-install-hook.sh](tasks/scripts/test-snap-install-hook.sh)

</details>



This page documents the OpenShell installation process, including the `install.sh` script mechanics, native package distribution (RPM/Debian/Homebrew/Snap), version selection environment variables, upgrade guards, and gateway service bootstrapping with PATH setup. For detailed platform and kernel requirements, see [System Requirements](2.3).

---

## Installation Methods

OpenShell supports multiple installation methods that target various platforms and packaging formats.

| Method | Command | Platform Support |
|--------|---------|------------------|
| **Unified Installer Script** | `curl -LsSf https://raw.githubusercontent.com/NVIDIA/OpenShell/main/install.sh \| sh` | Linux (glibc), macOS (Apple Silicon) [install.sh:1-100]() |
| **Homebrew Tap** | `brew install nvidia/openshell/openshell` | macOS (Apple Silicon) [install.sh:19-26]() |
| **Snap Package** | `sudo snap install openshell` | Linux (Ubuntu and other distros) [snapcraft.yaml:4-99]() |
| **RPM Package (Fedora/RHEL)** | `sudo dnf install openshell` | x86_64, aarch64 [docs/about/installation.mdx:59-61]() |
| **Debian Package (Ubuntu/Debian)** | `sudo apt install ./openshell.deb` | x86_64, aarch64 [docs/about/installation.mdx:61-63]() |

The recommended entry point for most users is the unified installer shell script (`install.sh`). This script auto-detects the host environment and picks the appropriate package type for installation, simplifying the process [install.sh:7-94]().

Sources:
[install.sh:1-100](), [snapcraft.yaml:4-99](), [docs/about/installation.mdx:59-63]()

---

## `install.sh` Script Overview

The `install.sh` shell script implements a robust, cross-platform installer for OpenShell. It handles version selection, platform detection, native package selection, dependency verification, and installation orchestration.

```mermaid
flowchart TD
    Start["User runs install.sh"]
    ParseEnv["Parse env vars: OPENSHELL_VERSION, OPENSHELL_INSTALL_METHOD, OPENSHELL_ACK_BREAKING_UPGRADE"]
    DetectPlatform["Detect OS and architecture"]
    CheckGlibc["Linux: check glibc >= 2.28 or abort"]
    SelectPackage["Select installation method (deb/rpm/snap/brew)"]
    VerifyUpgrade["Check for breaking upgrades from old versions"]
    InstallPackage["Download and install package"]
    ConfigureGateway["Configure gateway service and client"]
    Done["Installation complete"]

    Start --> ParseEnv --> DetectPlatform
    DetectPlatform -->|Linux| CheckGlibc --> SelectPackage
    DetectPlatform -->|macOS| SelectPackage
    SelectPackage --> VerifyUpgrade --> InstallPackage --> ConfigureGateway --> Done
```

**Details:**

- **Version Selection**:  
  The installer honors the `OPENSHELL_VERSION` environment variable to install a specific release [install.sh:16-39]().  
  - If unset, installs the latest tagged release.  
  - Special values supported:  
    - `dev`: rolling development builds  
    - `pre`: latest prerelease requiring an authenticated GitHub CLI session  

- **Platform Detection**:  
  Uses `uname` and other heuristics to detect OS type and architecture, focusing on Linux x86_64/aarch64 and macOS Apple Silicon (arm64) [install.sh:150-180]().  

- **glibc Compatibility**:  
  On Linux, `install.sh` verifies the glibc version via `detect_glibc_version()` (using `ldd --version` or fallback `getconf GNU_LIBC_VERSION`) and prohibits installation via `require_linux_package_glibc()` if glibc < 2.28 or if musl libc is detected [install.sh:161-220]().  

- **Package Method Selection**:  
  Linux package method defaults to `.deb` on Debian/Ubuntu or `.rpm` on Fedora/RHEL unless overridden by `OPENSHELL_INSTALL_METHOD` environment variable (`deb`, `rpm`, or `snap`) [install.sh:229-282, 320-370]().  

- **Upgrade Guard**:  
  Detects if an existing native (non-snap) OpenShell installation exists with version < 0.0.37 (breaking release). In such cases, installation with snap is blocked via `guard_native_to_snap_transition()` unless `OPENSHELL_ACK_BREAKING_UPGRADE=1` is set [install.sh:285-315]().  

Sources:
[install.sh:16-39](), [install.sh:150-220](), [install.sh:229-370]()

---

## Packaging Formats

### RPM and Debian Packages

OpenShell ships prebuilt `.rpm` and `.deb` packages for supported Linux distributions:

- The RPM package (`openshell.spec`) contains:
  - `openshell` CLI binary
  - `openshell-gateway` service binary
  - Standalone `openshell-prover` binary for local policy validation
  - Systemd user service unit (`openshell-gateway.service`) that launches the gateway in user context
  - Default gateway TOML configurations seeded on first startup
  - Migration scripts for config schema changes at upgrades

- The Debian package is similar, bundling control files (`deploy/deb/control.in`) and systemd units (`deploy/deb/openshell-gateway.service`) under `~/.config/openshell`.

Both package types declare requirements on Podman or Docker engines as runtime dependencies [openshell.spec:40-180](), [docs/about/installation.mdx:89-102]().

Sources:
[openshell.spec:40-180](), [docs/about/installation.mdx:89-102](), [tasks/scripts/test-packaging-assets.sh:40-57]()

---

### Snap Package

The Snap package (`openshell`) supports Linux across distributions with `snapd`:

- Contains `openshell` CLI, `openshell.term` terminal UI, standalone `openshell.prover`, and `openshell.gateway` service [snapcraft.yaml:4-174]().
- Runs gateway as a system snap service at port 17670 [snapcraft.yaml:33-167]().
- Requires a system Docker daemon from system packages — Docker snap is incompatible [snapcraft.yaml:21-24]().
- Uses strict confinement with plugs for `home`, `network`, `system-observe`, and `docker` [snapcraft.yaml:89-162]().
- Provides policy-enforced refresh that preserves active sandbox sessions via `refresh-mode: endure` [snapcraft.yaml:141-144]().

Snap packages do **not** migrate state or configuration from native Debian or RPM installs and require manual cleanup before migration [docs/about/installation.mdx:105-134]().

Sources:
[snapcraft.yaml:4-174](), [docs/about/installation.mdx:105-134]()

---

### Homebrew Packaging (macOS)

For Apple Silicon macOS:

- The installer installs the release Homebrew formula `nvidia/openshell/openshell` [install.sh:19-26]().
- The formula includes CLI binaries, the `openshell-gateway` daemon, and the VM runtime driver.
- The gateway runs as a Homebrew service bound to `https://localhost:17670` [docs/about/installation.mdx:93-98]().
- Configuration files are located either at `~/.config/openshell/gateway.toml` or the Homebrew global config path [docs/about/installation.mdx:100-101]().

Sources:
[install.sh:19-26](), [docs/about/installation.mdx:76-101]()

---

## Upgrade Guards and Version Selection

### Environment Variables Control

- `OPENSHELL_VERSION`: Release tag or special build to install (`dev`, `pre`) [install.sh:16-39]().
- `OPENSHELL_INSTALL_METHOD`: Package install method on Linux (`deb`, `rpm`, `snap`) [install.sh:64-67]().
- `OPENSHELL_ACK_BREAKING_UPGRADE`: Acknowledge upgrade from pre-0.0.37 native installs [install.sh:61-63]().

### Upgrade Guard Mechanics

The script checks if there is an existing native `openshell` CLI binary with version less than the breaking release minimum (`0.0.37`), and if so, it refuses to proceed with snap installation unless the user acknowledges the upgrade manually via `OPENSHELL_ACK_BREAKING_UPGRADE=1` [install.sh:285-315]().

Sources:
[install.sh:16-67](), [install.sh:285-315]()

---

## Gateway Service Setup and PATH Configuration

The gateway service is bootstrapped differently depending on OS and package method:

| Platform | Service Manager | Service Type | Config Location | TLS and Client Certs |
|----------|-----------------|--------------|-----------------|---------------------|
| Linux (deb/rpm) | systemd user service | `openshell-gateway.service` | `~/.config/openshell/gateway.toml` | `~/.config/openshell/gateways/openshell/mtls/` with PKI generated on first start |
| macOS (Homebrew) | launchd via `brew services` | `openshell-gateway` Homebrew service | `~/.config/openshell/gateway.toml` or Homebrew prefix | Client certs auto-placed by Homebrew |
| Linux (Snap) | system snap service | `snap.openshell.gateway.service` | `/var/snap/openshell/common/gateway.toml` | TLS bundle at `$SNAP_COMMON/tls`, handled by snap wrapper |

```mermaid
flowchart LR
    subgraph LinuxDebRPM["Linux Native Packages"]
        UserConfig["~/.config/openshell/gateway.toml"]
        MtlsDir["~/.config/openshell/gateways/openshell/mtls/*"]
        ServiceUnit["systemd user service\nopenshell-gateway.service"]
        Binary["openshell-gateway binary"]
    end

    subgraph MacOSHomebrew["macOS Homebrew"]
        BrewConfig["$(brew --prefix)/var/openshell/gateway.toml"]
        BrewService["launchd / brew services\nopenshell-gateway"]
    end

    subgraph SnapPackage["Linux Snap Package"]
        SnapConfig["/var/snap/openshell/common/gateway.toml"]
        SnapTls["$SNAP_COMMON/tls"]
        SnapService["system snap service\nsnap.openshell.gateway.service"]
        Wrapper["openshell-gateway-wrapper"]
    end

    UserConfig --> ServiceUnit --> Binary
    MtlsDir --> Binary
    BrewConfig --> BrewService
    SnapConfig -- Config --> Wrapper
    SnapTls --> Wrapper
    Wrapper --> SnapService
```

**Key Points:**

- The **gateway service** user unit or service wrapper generates PKI (`mTLS`) certificates on first launch automatically via `openshell-gateway generate-certs` [tasks/scripts/test-packaging-assets.sh:75-77]().
- Service execution includes a config preflight check (`openshell-gateway config preflight`) to validate the gateway TOML before startup [tasks/scripts/test-packaging-assets.sh:88]().
- Client certificates are stored in user home directories for native installs, enabling CLI zero-config mTLS authentication.
- The CLI installs in standard binary directories and updates the user's PATH automatically for immediate usage.

Sources:
[docs/about/installation.mdx:130-160](), [openshell.spec:120-160](), [tasks/scripts/test-packaging-assets.sh:40-88]()

---

## Environment Variables Summary

| Variable                  | Usage Description                                            | Default Value / Behavior                              |
|---------------------------|--------------------------------------------------------------|------------------------------------------------------|
| `OPENSHELL_VERSION`       | Release tag or special build to install (`dev`, `pre`)       | Latest stable release if unset [install.sh:16-24]()  |
| `OPENSHELL_INSTALL_METHOD`| Package install method on Linux (`deb`, `rpm`, `snap`)       | Auto-detect native package manager [install.sh:230-260]() |
| `OPENSHELL_ACK_BREAKING_UPGRADE` | Acknowledge upgrade from pre-0.0.37 native installs      | Must be unset or `1` to allow snap install [install.sh:285-315]() |
| `OPENSHELL_DRIVERS`       | Compute driver override (e.g., `vm`, `docker`)                | Auto-detect [docs/about/installation.mdx:33]()       |
| `OPENSHELL_LOCAL_TLS_DIR` | Directory path for local TLS certificates                     | `~/.local/state/openshell/tls` by default             |
| `OPENSHELL_TELEMETRY_ENABLED` | Enable/disable anonymous telemetry                        | Enabled by default, can be disabled                    |

Sources:
[install.sh:16-67](), [docs/about/installation.mdx:33]()

---

## Post-Installation Verification

After installation completes, verify the following:

| Checkpoint              | Command Example                                   | Notes                                |
|-------------------------|-------------------------------------------------|------------------------------------|
| Gateway service status  | `systemctl --user status openshell-gateway`     | Linux RPM/Debian packages           |
|                         | `brew services list`                             | macOS Homebrew                      |
|                         | `snap services openshell.gateway`                | Snap package                       |
| CLI connectivity         | `openshell status`                               | Should connect securely to gateway |
| Sandbox lifecycle example| Create/exec/delete a test sandbox via CLI       | Confirming sandbox driver integration  |
| Gateway logs             | `journalctl --user -u openshell-gateway -f`     | Real-time service logs on Linux     |
|                         | `brew services logs openshell`                   | macOS Homebrew                      |
|                         | `snap logs openshell.gateway`                     | Snap package                        |

Sources:
[docs/about/installation.mdx:93-128](), [.github/workflows/release-canary.yml:33-92]()

---

## Diagrams Bridging Natural Language and Code Entities

### 1. Installation Workflow to Script Implementation

```mermaid
graph TD
    CLIUser["User runs install.sh"]
    EnvVars["Reads env vars: OPENSHELL_VERSION, INSTALL_METHOD, ACK_BREAKING_UPGRADE"]
    platformDetect["Calls detect_platform()"]
    glibcCheck["Calls require_linux_package_glibc()"]
    packageSelect["Calls linux_package_method()"]
    upgradeGuard["Calls guard_native_to_snap_transition()"]
    installInvoke["Invokes package install function"]
    gatewayRegister["Runs gateway registration steps"]
    finish["Installation finished"]

    CLIUser --> EnvVars
    EnvVars --> platformDetect
    platformDetect -->|Linux| glibcCheck
    glibcCheck --> packageSelect
    platformDetect -->|macOS| packageSelect
    packageSelect --> upgradeGuard
    upgradeGuard --> installInvoke
    installInvoke --> gatewayRegister
    gatewayRegister --> finish
```

- `detect_platform` identifies OS and architecture [install.sh:150-180]().  
- `require_linux_package_glibc` verifies glibc version for Linux installs [install.sh:215-222]().  
- `linux_package_method` decides package format based on user input and system detection [install.sh:229-282]().  
- `guard_native_to_snap_transition` ensures safe upgrade path [install.sh:285-315]().  

Sources:
[install.sh:150-315]()

---

### 2. Gateway Service Startup Components

```mermaid
graph LR
    subgraph openshell-gateway.service [systemd user service]
        ConfigPreflight["ExecStartPre: openshell-gateway config preflight"]
        GenerateCerts["ExecStartPre: openshell-gateway generate-certs"]
        GatewayBinary["ExecStart: openshell-gateway"]
        EnvFile["Environment file: gateway.env"]
    end
    subgraph FileSystem
        ConfigFile["~/.config/openshell/gateway.toml"]
        StoreDB["~/.local/state/openshell/gateway.db"]
        TLSDir["~/.local/state/openshell/tls/"]
        ClientCerts["~/.config/openshell/gateways/openshell/mtls/*"]
    end

    EnvFile --> GatewayBinary
    ConfigPreflight --> GatewayBinary
    GenerateCerts --> TLSDir
    GatewayBinary --> ConfigFile
    GatewayBinary --> StoreDB
    GatewayBinary --> ClientCerts
```

- The user service executes preflight and cert-generation before gateway daemon start [tasks/scripts/test-packaging-assets.sh:70-88]().  
- Configuration is persisted and migrated under user home directory [openshell.spec:135-159]().  

Sources:
[openshell.spec:135-159](), [tasks/scripts/test-packaging-assets.sh:70-88]()

---

# References  
| | File | Lines | Description |  
|---|---------|------------------|-------------|  
|1|install.sh|1-480|Installer script: main mechanics, platform detection, glibc checking, package selection, upgrade guards, install calls|  
|2|docs/about/installation.mdx|1-158|Installation user guides, environment variables, gateway service details|  
|3|snapcraft.yaml|1-180|Snap package definition, confinement, apps included, gateway wrapper and refresh mode|  
|4|openshell.spec|1-160|RPM packaging spec, gateway service unit, config management|  
|5|tasks/scripts/test-install-sh.sh|1-198|Test coverage of glibc checks and package method selection, upgrade guard|  

Sources:  
[install.sh:1-480](), [docs/about/installation.mdx:1-158](), [snapcraft.yaml:1-174](), [openshell.spec:1-160](), [tasks/scripts/test-install-sh.sh:1-198]()

---

# Page: Creating Your First Sandbox

# Creating Your First Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/main.rs](crates/openshell-cli/src/main.rs)
- [crates/openshell-cli/src/run.rs](crates/openshell-cli/src/run.rs)
- [crates/openshell-cli/tests/ensure_providers_integration.rs](crates/openshell-cli/tests/ensure_providers_integration.rs)
- [crates/openshell-cli/tests/mtls_integration.rs](crates/openshell-cli/tests/mtls_integration.rs)
- [crates/openshell-cli/tests/provider_commands_integration.rs](crates/openshell-cli/tests/provider_commands_integration.rs)
- [crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs](crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs)
- [crates/openshell-cli/tests/sandbox_name_fallback_integration.rs](crates/openshell-cli/tests/sandbox_name_fallback_integration.rs)
- [crates/openshell-server/src/grpc/mod.rs](crates/openshell-server/src/grpc/mod.rs)
- [crates/openshell-server/src/grpc/policy.rs](crates/openshell-server/src/grpc/policy.rs)
- [crates/openshell-server/src/grpc/provider.rs](crates/openshell-server/src/grpc/provider.rs)
- [crates/openshell-server/src/grpc/sandbox.rs](crates/openshell-server/src/grpc/sandbox.rs)
- [crates/openshell-server/src/storage_proto.rs](crates/openshell-server/src/storage_proto.rs)
- [crates/openshell-server/tests/common/mod.rs](crates/openshell-server/tests/common/mod.rs)
- [crates/openshell-server/tests/supervisor_relay_integration.rs](crates/openshell-server/tests/supervisor_relay_integration.rs)
- [docs/how-it-works/sandboxes/overview.mdx](docs/how-it-works/sandboxes/overview.mdx)
- [examples/sandbox-policy-quickstart/README.md](examples/sandbox-policy-quickstart/README.md)
- [examples/sandbox-policy-quickstart/demo.sh](examples/sandbox-policy-quickstart/demo.sh)
- [examples/sandbox-policy-quickstart/policy.yaml](examples/sandbox-policy-quickstart/policy.yaml)
- [proto/openshell.proto](proto/openshell.proto)
- [sdk/go/proto/openshellv1/openshell.pb.go](sdk/go/proto/openshellv1/openshell.pb.go)
- [skills/generate-sandbox-policy/examples.md](skills/generate-sandbox-policy/examples.md)
- [skills/openshell-cli/SKILL.md](skills/openshell-cli/SKILL.md)

</details>



This page provides a comprehensive technical walkthrough of creating your first OpenShell sandbox. It covers the full process: registering and selecting a gateway, creating a sandbox, configuring providers for credential injection, and interacting with the sandbox via the CLI.

This includes the core implementation behind command invocation, RPC invocations, data flow between components, and sandbox lifecycle tracking.

For installation steps, see [Installation](2.1). For sandbox architecture and policy enforcement internals, see [Sandbox System](6).

Sources: [crates/openshell-cli/src/main.rs:1-187](), [crates/openshell-cli/src/run.rs:1-167]()

---

## Prerequisites

Before starting sandbox creation, ensure the following prerequisites:

- **OpenShell CLI Installed:** Confirm with `openshell --version`. The CLI codebase entrypoint is [`crates/openshell-cli/src/main.rs:1-187`](), and command implementations reside in [`crates/openshell-cli/src/run.rs:1-167`]().
- **Active Gateway Registered and Selected:** The gateway is the central control plane. You must have one added and selected in CLI state. The CLI resolves the active gateway via environment, config files, or CLI flags ([`crates/openshell-cli/src/main.rs:78-126`]).
- **Compute Driver Setup:** The gateway must have a configured compute driver backend responsible for sandbox lifecycle management ([`crates/openshell-server/src/grpc/sandbox.rs:1-50`]()).
- **Provider Credentials Ready:** Prepare credentials for providers (e.g., OpenAI or Anthropic API keys). These are securely stored, managed, and attached to sandboxes ([`crates/openshell-cli/src/run.rs:24-35`]()).

Sources: [crates/openshell-cli/src/main.rs:78-126](), [crates/openshell-cli/src/run.rs:24-35](), [crates/openshell-server/src/grpc/sandbox.rs:1-50]()

---

## Gateway Registration & Selection

Gateways serve as the control plane for sandbox provisioning and management. The CLI must resolve which gateway to target for commands.

### Gateway Resolution Mechanism

The CLI resolves the active gateway through a strict priority order implemented in `resolve_gateway` ([`crates/openshell-cli/src/main.rs:79-127`]):

1. `--gateway-endpoint` CLI flag with optional explicit gateway name.
2. `--gateway` CLI flag specifying registered gateway name.
3. `OPENSHELL_GATEWAY` environment variable.
4. Active gateway saved in `~/.config/openshell/active_gateway`.

The function `resolve_gateway` returns a `GatewayContext` containing the gateway name and endpoint URL ([`crates/openshell-cli/src/main.rs:26-31`](), [`crates/openshell-cli/src/main.rs:79-127`]).

### Authentication Application

Before issuing gRPC requests, `apply_auth` applies authentication tokens based on the gateway auth mode, supporting Cloudflare Access JWT or OIDC tokens ([`crates/openshell-cli/src/main.rs:155-184`]).

Sources: [crates/openshell-cli/src/main.rs:26-31](), [crates/openshell-cli/src/main.rs:79-127](), [crates/openshell-cli/src/main.rs:155-184]()

---

## Creating a Sandbox

The core user operation is `openshell sandbox create`, implemented in [`crates/openshell-cli/src/run.rs`](), which invokes the gateway's `CreateSandbox` gRPC endpoint ([`proto/openshell.proto:47-54`]).

### Command Flow & Implementation

- The CLI parses the `sandbox create` command parameters (`--from`, `--name`, `--cpu`, `--memory`, `--gpu`, etc.).
- If an agent or provider is specified, `ensure_required_providers()` confirms required providers are registered and active ([`crates/openshell-cli/src/run.rs:24-27`]).
- The CLI transmits a `CreateSandboxRequest` protobuf message to the gateway (`[proto/openshell.proto:47-54]()`).
- The gateway validates the specification and instantiates the runtime via the configured compute driver ([`crates/openshell-server/src/grpc/sandbox.rs:28-42`]).
- The CLI monitors provisioning progress via the `WatchSandboxRequest` stream, displaying interactive progress bars ([`crates/openshell-cli/src/run.rs:10-18`]()).

Sources: [crates/openshell-cli/src/run.rs:10-35](), [proto/openshell.proto:47-54](), [crates/openshell-server/src/grpc/sandbox.rs:28-42]()

---

## Provider Setup and Attachment

Providers supply credentials securely injected into sandbox environments at runtime.

### Provider Lifecycle During Creation

- When sandbox creation detects missing providers, it orchestrates provider creation from local credentials ([`crates/openshell-cli/src/run.rs:24-35`]).
- Providers are registered via `CreateProvider` and attached to the sandbox via `AttachSandboxProvider` ([`proto/openshell.proto:141-150`]).
- Credential values are redacted in responses but securely injected into the sandbox supervisor environment ([`crates/openshell-server/src/grpc/provider.rs:52-68`]).

Sources: [crates/openshell-cli/src/run.rs:24-35](), [proto/openshell.proto:141-150](), [crates/openshell-server/src/grpc/provider.rs:52-68]()

---

## Sandbox Provisioning Lifecycle and Status Tracking

Sandbox phases are represented by the `SandboxPhase` enum, tracking transitions from `SANDBOX_PHASE_PROVISIONING` to `SANDBOX_PHASE_READY` or `SANDBOX_PHASE_ERROR` ([`sdk/go/proto/openshellv1/openshell.pb.go:92-111`]).

### State Machine of Sandbox Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Provisioning : "CreateSandbox"
    Provisioning --> Ready : "SandboxPhase::READY"
    Provisioning --> Error : "SandboxPhase::ERROR"
    Ready --> Stopping : "StopSandbox"
    Stopping --> Stopped : "SandboxPhase::STOPPED"
    Stopped --> Starting : "StartSandbox"
    Starting --> Ready : "SandboxPhase::READY"
    Ready --> Deleting : "DeleteSandbox"
    Deleting --> [*]
```

Sources: [sdk/go/proto/openshellv1/openshell.pb.go:92-111](), [crates/openshell-server/src/grpc/sandbox.rs:28-46]()

---

## Connecting and Interacting with the Sandbox

Once ready, sandboxes accept interactive terminal sessions and remote execution.

### Connecting via SSH

The CLI initiates an interactive session by calling `CreateSshSession` on the gateway, receiving an `SshRelayTarget` that tunnels through the supervisor ([`proto/openshell.proto:30-41`](), [`crates/openshell-cli/src/run.rs:98-102`]).

### Executing Commands

`openshell sandbox exec` runs commands directly via the `ExecSandbox` gRPC stream ([`proto/openshell.proto:53`]).

Sources: [proto/openshell.proto:30-54](), [crates/openshell-cli/src/run.rs:98-102]()

---

## Summary Table of Key CLI Commands and Corresponding RPCs

| CLI Command | RPC Method | Role |
|---|---|---|
| `gateway add` | `AddGateway` | Register gateway endpoint |
| `gateway select` | N/A | Select active gateway in local state |
| `sandbox create` | `CreateSandbox` | Provision new sandbox environment |
| `sandbox connect` | `CreateSshSession` | Establish interactive remote SSH session |
| `sandbox exec` | `ExecSandbox` | Execute single command with streamed output |
| `provider create` | `CreateProvider` | Register credential provider |
| `sandbox provider attach` | `AttachSandboxProvider` | Bind provider to sandbox environment |

Sources: [proto/openshell.proto:23-230](), [crates/openshell-cli/src/run.rs:24-35]()

---

## Code Entity Mapping Diagrams

### Diagram 1: Gateway Resolution Flow

```mermaid
graph TD
    UserInput["openshell gateway select / add"] --> ResolveGateway["openshell_cli::main::resolve_gateway()"]
    ResolveGateway --> CheckFlag["--gateway-endpoint flag"]
    ResolveGateway --> CheckEnv["OPENSHELL_GATEWAY env var"]
    ResolveGateway --> LoadActive["openshell_bootstrap::load_active_gateway()"]
    LoadActive --> LoadMeta["openshell_bootstrap::load_gateway_metadata()"]
    LoadMeta --> Context["GatewayContext {name, endpoint}"]
```

Sources: [crates/openshell-cli/src/main.rs:79-127](), [crates/openshell-bootstrap]()

### Diagram 2: Sandbox Creation and Provisioning Pipeline

```mermaid
sequenceDiagram
    participant CLI as "openshell_cli::run"
    participant RunRs as "openshell_cli::run::sandbox_create"
    participant GrpcServer as "openshell_server::grpc::sandbox::CreateSandbox"
    participant Driver as "compute::Driver"

    CLI->>RunRs: "sandbox create"
    RunRs->>GrpcServer: "CreateSandbox(CreateSandboxRequest)"
    GrpcServer->>Driver: "provision_sandbox()"
    Driver-->>GrpcServer: Resource allocation ready
    GrpcServer-->>RunRs: "SandboxResponse"
    RunRs->>GrpcServer: "WatchSandboxRequest" (Stream)
    GrpcServer-->>RunRs: "SandboxStreamEvent" (Phase Ready)
```

Sources: [crates/openshell-cli/src/run.rs:10-35](), [crates/openshell-server/src/grpc/sandbox.rs:28-42](), [proto/openshell.proto:47-54]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-release-canary/SKILL.md](.agents/skills/test-release-canary/SKILL.md)
- [.github/workflows/release-canary.yml](.github/workflows/release-canary.yml)
- [crates/openshell-core/Cargo.toml](crates/openshell-core/Cargo.toml)
- [crates/openshell-crypto/README.md](crates/openshell-crypto/README.md)
- [crates/openshell-sandbox/Cargo.toml](crates/openshell-sandbox/Cargo.toml)
- [crates/openshell-sandbox/src/lib.rs](crates/openshell-sandbox/src/lib.rs)
- [crates/openshell-sandbox/src/main.rs](crates/openshell-sandbox/src/main.rs)
- [crates/openshell-sandbox/src/sandbox/linux/landlock.rs](crates/openshell-sandbox/src/sandbox/linux/landlock.rs)
- [crates/openshell-sandbox/src/sandbox/linux/mod.rs](crates/openshell-sandbox/src/sandbox/linux/mod.rs)
- [crates/openshell-server/src/tls.rs](crates/openshell-server/src/tls.rs)
- [crates/openshell-supervisor-network/Cargo.toml](crates/openshell-supervisor-network/Cargo.toml)
- [crates/openshell-supervisor-network/src/l7/tls.rs](crates/openshell-supervisor-network/src/l7/tls.rs)
- [docs/about/installation.mdx](docs/about/installation.mdx)
- [docs/about/support-matrix.mdx](docs/about/support-matrix.mdx)
- [docs/how-it-works/policies/prover.mdx](docs/how-it-works/policies/prover.mdx)
- [docs/how-it-works/sandboxes/runtimes.mdx](docs/how-it-works/sandboxes/runtimes.mdx)
- [install.sh](install.sh)
- [snap/hooks/install](snap/hooks/install)
- [snap/hooks/post-refresh](snap/hooks/post-refresh)
- [snapcraft.yaml](snapcraft.yaml)
- [tasks/scripts/test-install-sh.sh](tasks/scripts/test-install-sh.sh)
- [tasks/scripts/test-packaging-assets.sh](tasks/scripts/test-packaging-assets.sh)
- [tasks/scripts/test-snap-install-hook.sh](tasks/scripts/test-snap-install-hook.sh)

</details>



This page documents the platform, software, kernel, and hardware requirements for running OpenShell. It covers host system prerequisites, compute driver requirements (Docker, Podman, MicroVM, Kubernetes, and Windows MXC), active kernel security features (Landlock, seccomp), runtime qualification pipelines, and packaging dependencies.

For installation instructions, see [Installation](2.1). For deployment topology options, see [Gateway Deployment](5.1).

## Platform Support

OpenShell supports Linux, macOS, and Windows host systems. The CLI, gateway, policy prover, and container images are built for multiple architectures to enable deployment across developer workstations, cloud instances, and edge hardware.

| Platform                      | Architecture            | Status       | Notes                                                         |
|-------------------------------|------------------------|--------------|---------------------------------------------------------------|
| Linux (Debian/Ubuntu)          | x86_64 (amd64)          | Supported    | Requires glibc >= 2.28 for gateway binaries                   |
| Linux (Debian/Ubuntu)          | aarch64 (arm64)         | Supported    | Common on ARM servers and edge devices                         |
| macOS                         | Apple Silicon (arm64)   | Supported    | Supports Hypervisor.framework for VM driver                    |
| Windows 11                   | x86_64                  | Supported    | Via MXC (Microsoft Execution Containers) driver               |

OpenShell's CLI binary for Linux is a static musl build and does **not** depend on glibc at runtime. However, the `openshell-gateway` binary requires glibc version 2.28 or newer on Linux systems, a requirement enforced by preflight checks in [install.sh]() and tested in [tasks/scripts/test-install-sh.sh]() [install.sh:27-28,215-222](), [tasks/scripts/test-install-sh.sh:67-101]().

### Platform Detection and Preflight Logic

The installation script performs automated detection of the host OS and libc version to determine installation feasibility and select appropriate package channels [install.sh:161-218]().

```mermaid
graph TB
    START["install.sh entrypoint"]
    DETECT_OS["detect_os()"]
    DETECT_LIBC["detect_glibc_version()"]
    CHECK_MIN["version_at_least_major_minor(detected, 2.28)"]
    
    LINUX["Linux (Debian/RPM)"]
    DARWIN["macOS (Homebrew)"]
    
    FAIL_LIBC["Fail: glibc < 2.28 or musl"]
    PROCEED["Proceed with package install"]

    START --> DETECT_OS
    DETECT_OS -->|Linux| LINUX
    DETECT_OS -->|macOS| DARWIN

    LINUX --> DETECT_LIBC
    DETECT_LIBC --> CHECK_MIN
    CHECK_MIN -- No --> FAIL_LIBC
    CHECK_MIN -- Yes --> PROCEED

    DARWIN --> PROCEED
```

Sources: [install.sh:161-218](), [tasks/scripts/test-install-sh.sh:67-101](), [docs/about/installation.mdx:102-107]()

---

## Supported Compute Drivers

The OpenShell gateway supports multiple compute drivers responsible for sandbox lifecycle management. The choice of compute driver significantly affects system requirements and runtime guarantees [docs/how-it-works/sandboxes/runtimes.mdx:11-25]().

| Compute Driver | System Requirements | Status |
|----------------|---------------------|--------|
| **Docker** | Docker Desktop or Docker Engine 28.0+ on the gateway host; Linux or Windows (WSL 2). | Supported |
| **Podman** | Linux with Podman 5.x+, cgroups v2, user socket access, rootless networking setup. | Supported |
| **MicroVM (VM)** | Host must support virtualization: Hypervisor.framework (macOS) or KVM (Linux). | Experimental |
| **Kubernetes** | Kubernetes cluster and Helm v3+; cluster config and permissions. | Supported |
| **Microsoft Execution Containers (MXC)** | Windows 11 with MXC support; integrated with Windows sandbox capabilities. | Supported |

### MicroVM and Container Driver Details

- **Docker Driver**: Requires socket access (`/var/run/docker.sock`) and supports NVIDIA CDI (Container Device Interface) for GPU workloads [docs/how-it-works/sandboxes/runtimes.mdx:108-129]().
- **Podman Driver**: Requires rootless cgroups v2 and user session bus configurations [docs/about/installation.mdx:72-73]().
- **MicroVM Runtime**: Uses `openshell-driver-vm` with `libkrun` as the embedded VM runtime. Requires host virtualization capabilities (Hypervisor.framework or KVM) and `gvproxy` for virtio-net egress [docs/about/installation.mdx:74]().

Sources: [docs/about/installation.mdx:66-88](), [docs/how-it-works/sandboxes/runtimes.mdx:18-129]()

---

## Kernel Security Features and Runtime Qualification

OpenShell relies on Linux kernel security facilities to enforce sandbox isolation with defense in depth. Before admitting any workload, the `openshell-sandbox` binary actively exercises and qualifies every kernel primitive required by the boundary [crates/openshell-sandbox/src/main.rs:65-110]().

### Landlock LSM and seccomp-notify

- **Landlock LSM**: Restricts reads, writes, and mounts to declared paths. OpenShell requires Landlock ABI version 3 or higher for protected baseline paths [crates/openshell-sandbox/src/main.rs:157-160]().
- **seccomp (Secure Computing Mode)**: Restricts system calls using BPF filters combined with user-space notification (`seccomp_notify`) for fine-grained interception [crates/openshell-sandbox/src/main.rs:162-164]().
- **Runtime Qualification**: The `qualify_runtime()` function in `crates/openshell-sandbox/src/main.rs` inspects process status, capabilities, `no_new_privs`, dumpable flags, Landlock ABI levels, and seccomp notification support, returning a `RuntimeQualification` evidence structure [crates/openshell-sandbox/src/lib.rs:40-55](), [crates/openshell-sandbox/src/main.rs:110-165]().

```mermaid
graph TD
    subgraph "openshell-sandbox Binary"
        MAIN["main.rs / run_capability_probe()"]
        QUAL["qualify_runtime()"]
        REPR["QualificationReport"]
    end

    subgraph "Kernel Primitives"
        PROC["/proc/self/status (Caps, NoNewPrivs)"]
        LAND["Landlock ABI v3+ / Allow-Deny Rules"]
        SECC["Seccomp Notification API & AddFd"]
        MEM["Task Memory & Socket Confinement"]
    end

    MAIN --> QUAL
    QUAL --> PROC
    QUAL --> LAND
    QUAL --> SECC
    QUAL --> MEM
    QUAL --> REPR
```

Sources: [crates/openshell-sandbox/src/lib.rs:38-55](), [crates/openshell-sandbox/src/main.rs:65-165]()

---

## Runtime Dependencies and Packaging

### Packaging Formats and Distribution

- **glibc >= 2.28**: Required for gateway and supervisor binaries on Linux.
- **Static musl binaries**: The `openshell` CLI, `openshell-sandbox`, and `openshell-prover` binaries are statically linked to musl for standalone portability.
- **Snapd**: Required for Snap users; connects to Docker daemon via system plugs and slots (`snapcraft.yaml`) [snapcraft.yaml:87-162]().

### Configuration File Discovery

The gateway and CLI search for configuration files in standard platform-specific locations:

| Location                    | Notes                       |
|-----------------------------|-----------------------------|
| `~/.config/openshell/gateway.toml` | User config on Linux/macOS    |
| `$SNAP_COMMON/gateway.toml`          | Snap specific config on Linux |
| `/opt/homebrew/var/openshell/gateway.toml` | Homebrew on macOS               |

Sources: [install.sh:22-28](), [snapcraft.yaml:110-165](), [docs/about/installation.mdx:91-107]()

---

## System Components and Code Entity Mapping

The relationship between platform capabilities, installation artifacts, and underlying Rust crates is mapped below.

### Diagram 1: Platform Support and Code Binaries

```mermaid
graph TB
    subgraph "System Targets"
        LINUX["Linux (amd64/arm64)"]
        MACOS["macOS (Apple Silicon)"]
        WINDOWS["Windows 11 (MXC)"]
    end

    subgraph "Code Entities / Binaries"
        CLI["openshell (CLI binary; musl static)"]
        GATEWAY["openshell-gateway (Gateway Runtime, requires glibc 2.28+)"]
        SANDBOX["openshell-sandbox (Runtime Boundary, musl static)"]
        PROVER["openshell-prover (SMT Policy Prover)"]
    end

    LINUX --> CLI
    LINUX --> GATEWAY
    LINUX --> SANDBOX
    LINUX --> PROVER
    MACOS --> CLI
    MACOS --> GATEWAY
    MACOS --> PROVER
    WINDOWS --> CLI
    WINDOWS --> GATEWAY
    WINDOWS --> PROVER
```

Sources: [install.sh:22-28](), [snapcraft.yaml:108-165](), [docs/about/installation.mdx:13-88]()

### Diagram 2: Kernel Security Feature Verification in Code

```mermaid
graph TD
    subgraph "Workspace Crates"
        LIB["openshell-sandbox (crates/openshell-sandbox/src/lib.rs)"]
        MAIN["openshell-sandbox main (crates/openshell-sandbox/src/main.rs)"]
        BACKEND["openshell-sandbox-backend"]
    end

    subgraph "Verification Functions"
        QR["RuntimeQualification struct"]
        RQ["qualify_runtime()"]
        LA["require_landlock_abi()"]
        SN["probe_notification_api()"]
    end

    LIB --> QR
    MAIN --> RQ
    RQ --> LA
    RQ --> SN
    RQ --> BACKEND
```

Sources: [crates/openshell-sandbox/src/lib.rs:38-78](), [crates/openshell-sandbox/src/main.rs:65-165]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/main.rs](crates/openshell-cli/src/main.rs)
- [crates/openshell-cli/src/run.rs](crates/openshell-cli/src/run.rs)
- [crates/openshell-cli/tests/ensure_providers_integration.rs](crates/openshell-cli/tests/ensure_providers_integration.rs)
- [crates/openshell-cli/tests/mtls_integration.rs](crates/openshell-cli/tests/mtls_integration.rs)
- [crates/openshell-cli/tests/provider_commands_integration.rs](crates/openshell-cli/tests/provider_commands_integration.rs)
- [crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs](crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs)
- [crates/openshell-cli/tests/sandbox_name_fallback_integration.rs](crates/openshell-cli/tests/sandbox_name_fallback_integration.rs)
- [crates/openshell-server/src/grpc/mod.rs](crates/openshell-server/src/grpc/mod.rs)
- [crates/openshell-server/src/grpc/policy.rs](crates/openshell-server/src/grpc/policy.rs)
- [crates/openshell-server/src/grpc/provider.rs](crates/openshell-server/src/grpc/provider.rs)
- [crates/openshell-server/src/grpc/sandbox.rs](crates/openshell-server/src/grpc/sandbox.rs)
- [crates/openshell-server/src/storage_proto.rs](crates/openshell-server/src/storage_proto.rs)
- [crates/openshell-server/tests/common/mod.rs](crates/openshell-server/tests/common/mod.rs)
- [crates/openshell-server/tests/supervisor_relay_integration.rs](crates/openshell-server/tests/supervisor_relay_integration.rs)
- [docs/how-it-works/sandboxes/overview.mdx](docs/how-it-works/sandboxes/overview.mdx)
- [proto/openshell.proto](proto/openshell.proto)
- [sdk/go/proto/openshellv1/openshell.pb.go](sdk/go/proto/openshellv1/openshell.pb.go)
- [skills/openshell-cli/SKILL.md](skills/openshell-cli/SKILL.md)

</details>



This page provides a high-level overview of the fundamental concepts that form the foundation of the OpenShell runtime: **sandboxes**, **gateways and workspaces**, **policies**, and **providers**. These components interact to create secure, isolated execution environments to run AI agents and manage their capabilities in a controlled manner.

As a parent page, this section introduces each sub-topic conceptually. For detailed technical specifications, configuration parameters, and operational guides, refer to the child pages:
- [Sandboxes](#3.1) — Isolated execution environments, lifecycle phases, and use cases.
- [Gateways and Workspaces](#3.2) — Control plane routing, workspace scoping, deployment modes, and multi-replica operation.
- [Policies](#3.3) — Declarative policy system governing filesystem, process, and network behavior.
- [Providers](#3.4) — Provider credential management, profiles, YAML registry, credential refresh, and environment variable injection.

For practical use and CLI workflows, see [Getting Started](#2). For in-depth system architecture, refer to [Gateway Architecture & Deployment](#5) and [Sandbox System](#6).

Sources: [proto/openshell.proto:15-23](), [crates/openshell-cli/src/main.rs:4-24]()

---

## System Model

OpenShell adopts a strict **control plane / execution plane** architecture:

- The **Gateway** acts as the control plane managing sandboxes via gRPC endpoints (`OpenShell` service), policies, and access control [proto/openshell.proto:15-23]().
- **Sandboxes** provide isolated execution environments for AI agent workloads, orchestrated by compute drivers and supervised locally [proto/openshell.proto:47-54]().
- **Policies** declare and enforce sandbox restrictions on filesystem access, process invocation, and network egress [crates/openshell-server/src/grpc/policy.rs:4-73]().
- **Providers** manage authentication credentials and secure environment or token injection into sandboxes [crates/openshell-server/src/grpc/provider.rs:4-39]().

The following diagram maps these natural language concepts to their respective code entities and components in the repository, bridging high-level architectural names to concrete code references:

### High-Level System Architecture (Natural Language to Code Entities)
```mermaid
graph TB
    subgraph "UserInterface"
        CLI["openshell_cli<br/>(crates/openshell-cli/src/main.rs)"]
    end
    
    subgraph "ControlPlaneGateway"
        SERVER["OpenShellServer<br/>(crates/openshell-server/src/grpc/sandbox.rs)"]
        POLICY_RPC["PolicyHandler<br/>(crates/openshell-server/src/grpc/policy.rs)"]
        PROVIDER_RPC["ProviderHandler<br/>(crates/openshell-server/src/grpc/provider.rs)"]
    end
    
    subgraph "ExecutionPlaneSandbox"
        SANDBOX_PROTO["SandboxMessage<br/>(proto/openshell.proto)"]
        RUN_MODULE["CliRunner<br/>(crates/openshell-cli/src/run.rs)"]
    end
    
    CLI -->|CreateSandboxRequest| SERVER
    CLI -->|UpdateSandboxPolicy| POLICY_RPC
    CLI -->|AttachSandboxProvider| PROVIDER_RPC
    
    SERVER -->|manages| SANDBOX_PROTO
    SANDBOX_PROTO --> RUN_MODULE
```
Sources: [proto/openshell.proto:23-54](), [crates/openshell-cli/src/main.rs:16-24](), [crates/openshell-cli/src/run.rs:4-35](), [crates/openshell-server/src/grpc/sandbox.rs:4-42]()

---

## The Four Core Concepts

### Sandboxes

A **sandbox** is an isolated runtime environment where AI agents or workloads execute safely [docs/how-it-works/sandboxes/overview.mdx:11-12](). Sandboxes apply multiple layers of defense, including process isolation, filesystem boundaries, and network mediation proxies. 

Sandboxes are created via gateway RPCs (`CreateSandbox`) and managed through lifecycle phases such as `PROVISIONING`, `READY`, `STOPPED`, `SUSPENDED`, or `COMPLETED` [proto/openshell.proto:47-54](), [sdk/go/proto/openshellv1/openshell.pb.go:92-111]().

For detailed technical specifications, isolation backends, lifecycle states, and orchestration flows, see the child page: [Sandboxes](#3.1).

Sources: [proto/openshell.proto:47-54](), [sdk/go/proto/openshellv1/openshell.pb.go:92-111](), [docs/how-it-works/sandboxes/overview.mdx:11-12]()

---

### Gateways and Workspaces

The **gateway** serves as the central control plane managing sandboxes, policies, providers, and authentication tokens [proto/openshell.proto:15-46](). It exposes multiplexed gRPC and HTTP interfaces (`OpenShell` service) and coordinates workspace scoping to separate tenants, teams, or agent workflows.

Persistence of domain state is handled via database stores with optimistic concurrency control (`Store`), supporting SQLite and PostgreSQL backends [crates/openshell-server/src/grpc/mod.rs:88-112]().

For deployment modes, multi-replica synchronization, and workspace isolation details, see [Gateways and Workspaces](#3.2).

Sources: [proto/openshell.proto:15-46](), [crates/openshell-server/src/grpc/mod.rs:88-112]()

---

### Policies

OpenShell enforces runtime safety through a **declarative policy system**, structured via protobuf schemas (`SandboxPolicy`) and evaluated via policy integration layers [crates/openshell-server/src/grpc/policy.rs:56-80](). Policies govern:
- Filesystem read/write scopes.
- Network endpoints, L7 inspection rules, and SSRF protections [crates/openshell-server/src/grpc/policy.rs:74-80]().
- Live updates and dynamic revision merging [crates/openshell-server/src/grpc/policy.rs:4-73]().

For schema definitions, OPA engine integration, static/dynamic validation rules, and formal verification, see [Policies](#3.3).

Sources: [crates/openshell-server/src/grpc/policy.rs:4-80]()

---

### Providers

**Providers** manage external credential lifecycles, profile catalogs, and secure environment variable injection for sandboxes [crates/openshell-server/src/grpc/provider.rs:4-39](). Providers ensure that agents access external cloud services (such as LLM APIs or object storage) under the principle of least privilege without exposing master credentials.

For credential drivers, profiles, the YAML registry format, and refresh workflows, see [Providers](#3.4).

Sources: [crates/openshell-server/src/grpc/provider.rs:4-39]()

---

## Runtime Interaction Flow

The diagram below depicts how core components interact during sandbox creation, provider attachment, and policy enforcement gRPC calls:

### Sandbox Creation and Policy Enforcement Flow
```mermaid
sequenceDiagram
    participant CLI as "openshell_cli<br/>(crates/openshell-cli/src/main.rs)"
    participant GW as "OpenShellServer<br/>(crates/openshell-server/src/grpc/sandbox.rs)"
    participant POL as "PolicyHandler<br/>(crates/openshell-server/src/grpc/policy.rs)"
    participant PRV as "ProviderHandler<br/>(crates/openshell-server/src/grpc/provider.rs)"
    
    CLI->>GW: CreateSandbox(CreateSandboxRequest)
    GW->>PRV: Resolve Provider Profiles & Credentials
    PRV-->>GW: Inject Provider Environment
    GW-->>CLI: SandboxResponse (Ready)
    
    CLI->>POL: UpdateSandboxPolicy(SandboxPolicy)
    POL->>GW: Publish Config Update to Supervisor
```
Sources: [proto/openshell.proto:47-54](), [crates/openshell-server/src/grpc/sandbox.rs:28-42](), [crates/openshell-server/src/grpc/policy.rs:56-73](), [crates/openshell-server/src/grpc/provider.rs:26-31]()

---

## Next Steps

- For sandbox execution environments and lifecycle phases, see [Sandboxes](#3.1).
- For control plane architecture and workspace scoping, see [Gateways and Workspaces](#3.2).
- For declarative policy schemas and enforcement mechanics, see [Policies](#3.3).
- For provider credentials, profiles, and registry management, see [Providers](#3.4).

---

*End of section 3.*

# References

- [proto/openshell.proto]()
- [crates/openshell-cli/src/main.rs]()
- [crates/openshell-cli/src/run.rs]()
- [crates/openshell-server/src/grpc/sandbox.rs]()
- [crates/openshell-server/src/grpc/policy.rs]()
- [crates/openshell-server/src/grpc/provider.rs]()
- [crates/openshell-server/src/grpc/mod.rs]()
- [sdk/go/proto/openshellv1/openshell.pb.go]()
- [docs/how-it-works/sandboxes/overview.mdx]()

---

# Page: Sandboxes

# Sandboxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/Cargo.toml](crates/openshell-core/Cargo.toml)
- [crates/openshell-crypto/README.md](crates/openshell-crypto/README.md)
- [crates/openshell-sandbox/Cargo.toml](crates/openshell-sandbox/Cargo.toml)
- [crates/openshell-sandbox/src/lib.rs](crates/openshell-sandbox/src/lib.rs)
- [crates/openshell-sandbox/src/main.rs](crates/openshell-sandbox/src/main.rs)
- [crates/openshell-sandbox/src/sandbox/linux/landlock.rs](crates/openshell-sandbox/src/sandbox/linux/landlock.rs)
- [crates/openshell-sandbox/src/sandbox/linux/mod.rs](crates/openshell-sandbox/src/sandbox/linux/mod.rs)
- [crates/openshell-server/src/tls.rs](crates/openshell-server/src/tls.rs)
- [crates/openshell-supervisor-network/Cargo.toml](crates/openshell-supervisor-network/Cargo.toml)
- [crates/openshell-supervisor-network/src/l7/tls.rs](crates/openshell-supervisor-network/src/l7/tls.rs)
- [e2e/rust/src/harness/sandbox.rs](e2e/rust/src/harness/sandbox.rs)
- [e2e/rust/tests/sandbox_labels.rs](e2e/rust/tests/sandbox_labels.rs)
- [e2e/rust/tests/sandbox_lifecycle.rs](e2e/rust/tests/sandbox_lifecycle.rs)

</details>



**Purpose and Scope:** This page defines sandboxes as isolated execution environments within OpenShell, detailing their implementation, lifecycle phases, kernel and userspace isolation enforcement mechanisms, and integration with the gateway and compute drivers.

---

## What is a Sandbox?

A **sandbox** in OpenShell is an isolated execution environment where an AI agent or untrusted workload runs. Sandboxes combine strong kernel-level runtime isolation with userspace policy controls. The core runtime boundary is implemented in the `openshell-sandbox` crate, which manages sandbox startup, supervision, environment setup, credential injection, and isolation enforcement [crates/openshell-sandbox/src/lib.rs:4-78]().

Key architectural characteristics include:
- **Capability-Free In-Workload Boundary:** The supervisor binary `openshell-sandbox` is initialized by the compute driver and coordinates the workload lifecycle [crates/openshell-sandbox/src/lib.rs:4-78]().
- **Dual Trust Level Model:** The supervisor launches with elevated bootstrap privileges to consume protected bootstrap material, then drops privileges and launches the workload as an unprivileged UID/GID [crates/openshell-sandbox/src/main.rs:113-119]().
- **Kernel-Enforced Isolation:** Security guarantees rely on Landlock LSM filesystem restrictions, seccomp BPF syscall filters, and process namespace confinement [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:56-87](), [crates/openshell-sandbox/src/sandbox/linux/mod.rs:76-82]().

Sources: [crates/openshell-sandbox/src/lib.rs:4-78](), [crates/openshell-sandbox/src/main.rs:113-119]()

---

## Sandbox Components and Code Mapping

The following diagram bridges natural language sandbox concepts to their concrete code entities in the OpenShell codebase.

Title: Sandbox Component Architecture and Code Mapping
```mermaid
graph TB
    subgraph "openshell_sandbox [crates/openshell-sandbox/src/lib.rs]"
        runFunc["run(config_path: &Path, qualification: RuntimeQualification) -> Result<()> [72-78]"]
        boundaryServer["boundary_server::run_boundary() [11-11]"]
    end

    subgraph "Linux Isolation [crates/openshell-sandbox/src/sandbox/linux/mod.rs]"
        prepSandbox["prepare(policy: &SandboxPolicy, workdir: Option<&str>) -> Result<PreparedSandbox> [28-34]"]
        enforceSandbox["enforce(prepared: PreparedSandbox) -> Result<()> [76-82]"]
        landlockMod["landlock::prepare() & require_abi() [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:56-87]"]
        seccompMod["seccomp::apply() [crates/openshell-sandbox/src/sandbox/linux/seccomp.rs]"]
    end

    subgraph "E2E Test Harness [e2e/rust/src/harness/sandbox.rs]"
        sandboxGuard["SandboxGuard::create(args: &[&str]) -> Result<Self> [131-133]"]
    end

    sandboxGuard -->|Invokes CLI Create| runFunc
    runFunc --> boundaryServer
    boundaryServer --> prepSandbox
    prepSandbox --> landlockMod
    prepSandbox --> seccompMod
    prepSandbox --> enforceSandbox
```
Sources: [crates/openshell-sandbox/src/lib.rs:72-78](), [crates/openshell-sandbox/src/sandbox/linux/mod.rs:28-82](), [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:56-87](), [e2e/rust/src/harness/sandbox.rs:131-133]()

| Component Name | Code Entity & Location | Role & Responsibility |
|----------------|------------------------|------------------------|
| Sandbox Entrypoint | `openshell_sandbox::run()` [crates/openshell-sandbox/src/lib.rs:72-78]() | Authenticated entrypoint launching the boundary-local sandbox server. |
| Boundary Supervisor | `boundary_server::run_boundary()` [crates/openshell-sandbox/src/lib.rs:11-76]() | Manages boot configuration, session sockets, and process monitoring. |
| Linux Prepared Sandbox | `openshell_sandbox::linux::PreparedSandbox` [crates/openshell-sandbox/src/sandbox/linux/mod.rs:18-21]() | Holds Landlock rulesets (`PreparedRuleset`) and `SandboxPolicy` prior to enforcement. |
| Landlock Baseline & Policy | `openshell_sandbox::linux::landlock::prepare()` [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:114-116]() | Opens path file descriptors and builds the Landlock ruleset. |
| Test Lifecycle Guard | `openshell_e2e::harness::sandbox::SandboxGuard` [e2e/rust/src/harness/sandbox.rs:89-102]() | RAII harness managing container/VM sandbox creation and automated cleanup. |

Sources: [crates/openshell-sandbox/src/lib.rs:72-78](), [crates/openshell-sandbox/src/sandbox/linux/mod.rs:18-21](), [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:114-116](), [e2e/rust/src/harness/sandbox.rs:89-102]()

---

## Sandbox Lifecycle Phases

Sandboxes traverse structured lifecycle states managed by compute drivers, the gateway, and internal supervisors.

Title: Sandbox Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> Provisioning : CreateSandbox RPC / CLI
    
    state Provisioning {
        [*] --> PullingImage : Driver pulls container image
        PullingImage --> InitializingStorage : Setup workspace & runtime root
        InitializingStorage --> SupervisorStart : Run openshell-sandbox bootstrap
    }

    Provisioning --> Ready : run() establishes boundary listener

    state Ready {
        [*] --> ActiveWorkload : Child process spawned unprivileged
        ActiveWorkload --> PolicyHotReload : WatchSandbox stream updates OPA rules
        PolicyHotReload --> ActiveWorkload : Rules applied dynamically
    }

    Ready --> Terminating : DeleteSandbox RPC / Guard Drop
    Terminating --> [*] : Compute driver cleanup & process exit
```
Sources: [crates/openshell-sandbox/src/lib.rs:66-78](), [e2e/rust/tests/sandbox_lifecycle.rs:120-137]()

### Lifecycle Execution Details
1. **Provisioning:** The compute driver allocates network and process namespaces, mounts storage volumes, and stages bootstrap secrets [crates/openshell-sandbox/src/main.rs:28-34]().
2. **Startup & Qualification:** The `openshell-sandbox` binary runs, performing kernel capability probes (`qualify_runtime`) for Landlock ABI and seccomp notification support [crates/openshell-sandbox/src/main.rs:110-165]().
3. **Execution:** The workload runs unprivileged. The supervisor maintains connection gRPC channels and proxies network traffic.
4. **Termination:** Upon deletion request or test guard drop, child processes are terminated and backend resources are purged [e2e/rust/src/harness/sandbox.rs:89-102]().

Sources: [crates/openshell-sandbox/src/main.rs:28-165](), [e2e/rust/src/harness/sandbox.rs:89-102]()

---

## Isolation Backends and Enforcement

OpenShell relies on defense-in-depth kernel primitives enforced during sandbox startup:

- **Landlock Filesystem Enforcement:** Requires Landlock ABI v3+ (Linux 6.2+) [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:72-78](). The `prepare()` function opens path file descriptors (`PathFd`) ahead of enforcement to build an allowlist ruleset [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:114-116]().
- **Capability-Free Baseline:** `prepare_capability_free_baseline()` builds a mandatory self-protection ruleset that omits private driver state directories (such as `/.openshell`) while granting standard filesystem paths [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:137-142]().
- **Seccomp BPF Filters:** Applied via `seccomp::apply()` during phase 2 enforcement in the child process right before `exec()` [crates/openshell-sandbox/src/sandbox/linux/mod.rs:76-82]().

Title: Landlock and Seccomp Enforcement Flow
```mermaid
graph LR
    subgraph "Phase 1: Parent Preparation"
        Probe["landlock::probe_availability() [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:56-68]"]
        Prep["landlock::prepare() [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:114-116]"]
        Base["prepare_capability_free_baseline() [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:137-142]"]
    end

    subgraph "Phase 2: Child Enforcement"
        Enforce["linux::enforce() [crates/openshell-sandbox/src/sandbox/linux/mod.rs:76-82]"]
        LandlockRestrict["landlock::enforce(ruleset)"]
        SeccompApply["seccomp::apply()"]
    end

    Probe --> Prep
    Prep --> Base
    Base --> Enforce
    Enforce --> LandlockRestrict
    LandlockRestrict --> SeccompApply
```
Sources: [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:56-142](), [crates/openshell-sandbox/src/sandbox/linux/mod.rs:76-82]()

Sources: [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:56-142](), [crates/openshell-sandbox/src/sandbox/linux/mod.rs:76-82]()

---

## Use Cases and E2E Testing

Sandboxes provide secure, isolated environments for AI agents executing arbitrary code or querying external tool APIs. In the test suite, `SandboxGuard` provides automated RAII lifecycle management for integration testing [e2e/rust/src/harness/sandbox.rs:89-102]().

Example E2E test lifecycle verification ensures long-running executions survive recovery deadlines without terminating active payloads [e2e/rust/tests/sandbox_lifecycle.rs:117-137]().

Sources: [e2e/rust/src/harness/sandbox.rs:89-102](), [e2e/rust/tests/sandbox_lifecycle.rs:117-137]()

---

# Page: Gateways and Workspaces

# Gateways and Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/config.rs](crates/openshell-core/src/config.rs)
- [crates/openshell-core/src/provider_credentials.rs](crates/openshell-core/src/provider_credentials.rs)
- [crates/openshell-core/src/secrets.rs](crates/openshell-core/src/secrets.rs)
- [crates/openshell-gateway/src/lib.rs](crates/openshell-gateway/src/lib.rs)
- [crates/openshell-server/src/cli.rs](crates/openshell-server/src/cli.rs)
- [crates/openshell-server/src/compute/mod.rs](crates/openshell-server/src/compute/mod.rs)
- [crates/openshell-server/src/config_file.rs](crates/openshell-server/src/config_file.rs)
- [crates/openshell-server/src/lib.rs](crates/openshell-server/src/lib.rs)
- [docs/how-it-works/gateways/configuration.mdx](docs/how-it-works/gateways/configuration.mdx)
- [docs/how-it-works/providers/overview.mdx](docs/how-it-works/providers/overview.mdx)
- [docs/how-it-works/workspaces.mdx](docs/how-it-works/workspaces.mdx)
- [docs/kubernetes/workspaces.mdx](docs/kubernetes/workspaces.mdx)
- [e2e/python/test_sandbox_providers.py](e2e/python/test_sandbox_providers.py)
- [skills/debug-openshell-cluster/SKILL.md](skills/debug-openshell-cluster/SKILL.md)

</details>



## Purpose and Scope

This page details **gateways** as the central control plane in OpenShell, clarifying their role in sandbox management, workspace scoping, and deployment modes. It explains how gateways orchestrate lifecycles, enforce security policies, handle multi-replica operation, and deliver scoped isolation through workspaces. The documentation includes architectural insights, key code entities, data flows, and diagrams bridging conceptual components with their code implementations.

Sources: `[crates/openshell-server/src/lib.rs:4-15]()`, `[docs/how-it-works/workspaces.mdx:11-18]()`

---

## Gateways as the Control Plane

A gateway is the core OpenShell server process (`openshell-gateway`) acting as the system control plane. It exposes a multiplexed gRPC and HTTP API that clients (CLI, SDKs, supervisors) use for operations ranging from sandbox lifecycle management to observability and policy enforcement.

**Control Plane Functions:**

- **Sandbox Orchestration**: The gateway creates, updates, and deletes sandboxes by invoking a pluggable runtime interface that abstracts runtime-specific provisioning details (`Docker`, `Podman`, `Kubernetes`, MicroVMs) `[crates/openshell-server/src/lib.rs:12-15]()`, `[crates/openshell-server/src/cli.rs:164-174]()`.
- **State Persistence**: It uses a durable `Store` abstraction (backed by SQLite or Postgres) to persist domain objects such as sandboxes, policies, and provider credentials, ensuring strong consistency and recoverability `[crates/openshell-server/src/lib.rs:38-39]()`, `[crates/openshell-server/src/cli.rs:126-132]()`.
- **Authentication & Authorization**: Facilitates multi-modal authentication including mTLS client certs, OIDC bearer tokens, JWTs minted by the gateway, and extension credentials. It manages identity, roles, and role-based access control enforcement `[crates/openshell-server/src/lib.rs:16-18]()`, `[crates/openshell-server/src/cli.rs:75-125]()`.
- **Extension Support**: Supports extended gateway middleware and interceptor registration with secure short-lived credentials minted by the gateway for controlled extension invocation `[crates/openshell-server/src/lib.rs:115-184]()`.
- **Supervisor Session Relay**: Manages long-lived gRPC supervisor sessions, enabling `exec`, `connect`, and service forwarding commands to reach sandboxes through secure relay protocols `[crates/openshell-server/src/lib.rs:48-52]()`.

### Gateway Request Handling Pipeline

```mermaid
graph TD
    Client["UserClient"]
    Supervisor["SandboxSupervisor"]
    TcpListener["TcpListener"]
    TlsAcceptor["TlsAcceptor"]
    Multiplexer["MultiplexService"]
    GrpcRouter["OpenShellService"]
    HttpRouter["HttpRouter"]
    Store["Store"]
    ComputeRuntime["ComputeRuntime"]
    SupervisorSessions["SupervisorSessionRegistry"]
    SandboxIndex["SandboxIndex"]

    Client -->|TCPConnection| TcpListener
    Supervisor -->|TCPConnection| TcpListener
    TcpListener --> TlsAcceptor
    TlsAcceptor --> Multiplexer
    Multiplexer -->|GrpcRequests| GrpcRouter
    Multiplexer -->|HttpRequests| HttpRouter
    GrpcRouter --> Store
    GrpcRouter --> ComputeRuntime
    GrpcRouter --> SupervisorSessions
    ComputeRuntime --> SandboxIndex
```

Sources: `[crates/openshell-server/src/lib.rs:25-33]`, `[crates/openshell-server/src/lib.rs:96-97]`

---

## Workspace Scoping in OpenShell

### Workspaces as Isolation Scopes

Workspaces define logical namespaces under which sandboxes, policies, provider profiles, and credentials exist. They enable separation by teams, projects, or environments within the same gateway instance and help enforce scoped data access `[docs/how-it-works/workspaces.mdx:11-18]`.

- Each persisted object carries a workspace string label or selector `[e2e/python/test_sandbox_providers.py:84-91]`.
- Queries to the persistence layer filter by workspace to ensure strict isolation.
- Workspaces are used in authorization decisions, restricting users and sandboxes to their permitted scope `[docs/how-it-works/workspaces.mdx:28-37]`.

Sources: `[docs/how-it-works/workspaces.mdx:11-37]`, `[e2e/python/test_sandbox_providers.py:82-94]`

---

## Gateway Deployment Modes

OpenShell gateways support multiple deployment forms tailored to environment and scale.

| Mode | Description | Auth & Driver Notes |
|---|---|---|
| **Local Single-User** | Typical developer setup, running gateway locally with mTLS for local authentication. | Uses Docker or Podman drivers for sandbox orchestration. Gateway listens on local loopback by default `[docs/how-it-works/gateways/configuration.mdx:70-73]`. |
| **Cluster Shared** | Multi-user shared deployments on Kubernetes or Cloud, using OIDC for user auth and mTLS for inter-service communication. | Uses Kubernetes compute driver with Namespaced supervisor Pods and shared Postgres backend for persistence `[docs/how-it-works/gateways/configuration.mdx:19-25]`. |
| **Multi-Replica Cluster** | Gateways deployed as StatefulSet or Deployment with multiple replicas for high availability. | Uses database-backed synchronization with durable leases and advisory locking for consistent lease mastership `[crates/openshell-server/src/cli.rs:134-162]`. |
| **Remote Access** | Gateway accessed via SSH tunnels, with relay through supervisors for sandbox connect and command forwarding. | Requires TLS and mTLS, with gateway issuing JWTs for sandbox supervisors and relays for CLI client commands `[crates/openshell-server/src/lib.rs:48-52]`. |

### Multi-Replica Operation

In multi-replica setups, gateways coordinate through the persistent store to maintain lease ownership and avoid split-brain scenarios:

- Connection pools are bounded by `db_max_connections` and `db_lock_max_connections` to prevent exhausting backing database resources across replicas `[crates/openshell-server/src/cli.rs:134-162]`.
- On-disk SQLite databases run in WAL mode with `synchronous=FULL` on local filesystems, while Postgres configurations leverage connection pooling and lock tables `[docs/how-it-works/gateways/configuration.mdx:22-25]`.

Sources: `[crates/openshell-server/src/cli.rs:134-162]`, `[docs/how-it-works/gateways/configuration.mdx:22-25]`

---

## Multi-Replica Gateway Architecture Diagram

```mermaid
flowchart TB
    subgraph GatewayReplica1 ["GatewayReplica1"]
        direction TB
        GRPC1["OpenShellService1"]
        LeaseLogic1["LeaseAndPolicyValidation"]
    end

    subgraph GatewayReplica2 ["GatewayReplica2"]
        direction TB
        GRPC2["OpenShellService2"]
        LeaseLogic2["LeaseAndPolicyValidation"]
    end

    StoreCluster["SharedPersistentStore"]

    GRPC1 --> StoreCluster
    LeaseLogic1 --> StoreCluster
    GRPC2 --> StoreCluster
    LeaseLogic2 --> StoreCluster

    StoreCluster -.->|AdvisoryLocksAndConsistency| LeaseLogic1
    StoreCluster -.->|AdvisoryLocksAndConsistency| LeaseLogic2
```

Sources: `[crates/openshell-server/src/cli.rs:134-162]`, `[docs/how-it-works/gateways/configuration.mdx:22-25]`

---

## Gateway Workspace and Sandbox Data Flow

The following diagram links natural language concepts of workspaces and sandboxes to their core persistence and runtime code abstractions:

```mermaid
graph TD
    Workspace["WorkspaceLogicalNamespace"]
    SandboxMeta["SandboxMetadata"]
    PolicyDoc["ProtoSandboxPolicy"]
    StoreLayer["Store"]
    SandboxIndex["SandboxIndex"]
    ComputeRuntime["ComputeRuntime"]
    SupervisorSession["SupervisorSessionRegistry"]

    Workspace -->|ScopedObjectLookup| StoreLayer
    StoreLayer -->|CachesSandboxInfo| SandboxIndex
    SandboxIndex --> ComputeRuntime
    SupervisorSession --> ComputeRuntime
    ComputeRuntime -->|ManagesLifecycle| SandboxMeta
    SandboxMeta -->|EnforcesPolicy| PolicyDoc
    PolicyDoc --> StoreLayer
```

Sources: `[crates/openshell-server/src/lib.rs:38-44]`, `[crates/openshell-server/src/compute/mod.rs:19-27]`, `[docs/how-it-works/workspaces.mdx:11-18]`

---

## Summary of Key Classes and Functions

| Concept | Code Entity / File | Role / Description |
|---|---|---|
| Gateway Main Library | `crates/openshell-server/src/lib.rs` | Central server assembly: gRPC/HTTP multiplexing, extension auth, compute runtime init `[crates/openshell-server/src/lib.rs:6-15]` |
| CLI Interface and Config | `crates/openshell-server/src/cli.rs` | Parses CLI flags, env, config file precedence, instantiates gateway config `[crates/openshell-server/src/cli.rs:73-100]` |
| Gateway Configuration File | `docs/how-it-works/gateways/configuration.mdx` | TOML schema guide and precedence for gateway and drivers configuration `[docs/how-it-works/gateways/configuration.mdx:11-23]` |
| Gateway Multiplex Service | `crates/openshell-server/src/multiplex.rs` | Routes connections to gRPC or HTTP based on headers for API multiplexing |
| Persistence Store | `crates/openshell-server/src/persistence/mod.rs` | Interfaces and implementations (SQLite/Postgres) for durable data storage `[crates/openshell-server/src/persistence/mod.rs:19-22]` |
| Workspace Enforcement | `docs/how-it-works/workspaces.mdx` | Object queries and authorization scopes for multi-tenancy `[docs/how-it-works/workspaces.mdx:28-44]` |
| Compute Runtime Abstraction | `crates/openshell-server/src/compute/mod.rs` | Abstract runtime interface for sandbox creation and control `[crates/openshell-server/src/compute/mod.rs:4-15]` |
| Supervisor Session Registry | `crates/openshell-server/src/lib.rs` | Tracking active sandbox-to-gateway RPC streams `[crates/openshell-server/src/lib.rs:51-52]` |

Sources: `[crates/openshell-server/src/lib.rs:6-52]`, `[crates/openshell-server/src/cli.rs:73-100]`, `[docs/how-it-works/gateways/configuration.mdx:11-23]`, `[crates/openshell-server/src/persistence/mod.rs:19-22]`, `[crates/openshell-server/src/compute/mod.rs:4-15]`, `[docs/how-it-works/workspaces.mdx:28-44]`

---

# Page: Policies

# Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/net.rs](crates/openshell-core/src/net.rs)
- [crates/openshell-policy/src/lib.rs](crates/openshell-policy/src/lib.rs)
- [crates/openshell-policy/src/merge.rs](crates/openshell-policy/src/merge.rs)
- [crates/openshell-providers/src/profiles.rs](crates/openshell-providers/src/profiles.rs)
- [crates/openshell-sandbox/src/mechanistic_mapper.rs](crates/openshell-sandbox/src/mechanistic_mapper.rs)
- [docs/extensibility/isolation-backends.mdx](docs/extensibility/isolation-backends.mdx)
- [docs/how-it-works/policies/default-policy.mdx](docs/how-it-works/policies/default-policy.mdx)
- [docs/how-it-works/policies/manage-policies.mdx](docs/how-it-works/policies/manage-policies.mdx)
- [docs/how-it-works/policies/network-rules.mdx](docs/how-it-works/policies/network-rules.mdx)
- [docs/how-it-works/policies/overview.mdx](docs/how-it-works/policies/overview.mdx)
- [docs/how-it-works/policies/schema.mdx](docs/how-it-works/policies/schema.mdx)
- [e2e/python/test_sandbox_policy.py](e2e/python/test_sandbox_policy.py)
- [proto/sandbox.proto](proto/sandbox.proto)
- [sdk/go/proto/sandboxv1/sandbox.pb.go](sdk/go/proto/sandboxv1/sandbox.pb.go)

</details>



Purpose: Introduce the declarative policy system for governing sandbox filesystem, process, and network behavior.

Policies in OpenShell are declarative YAML specifications that establish strict security boundaries for sandboxed AI agent environments. They govern filesystem access, network connectivity, process privileges, and syscall permissions, delivering a comprehensive defense-in-depth security model enforced at both the isolation kernel level and in the network proxy layer [proto/sandbox.proto:19-36](), [crates/openshell-policy/src/lib.rs:4-10]().

The policy system integrates static kernel-level constraints—enforced by Landlock LSM and seccomp filters—with a runtime-enforced dynamic network policy layer powered by an embedded evaluation engine. This dual-layer enforcement ensures agent workloads operate with minimal privilege and tightly controlled interactions [crates/openshell-policy/src/lib.rs:35-80]().

Sources: [proto/sandbox.proto:19-36](), [crates/openshell-policy/src/lib.rs:4-80]()

---

## Policy Structure

The core policy entity in OpenShell is the `SandboxPolicy` protobuf message, which consists of five main enforcement domains [proto/sandbox.proto:21-36]():

| Policy Domain | What it Controls | Enforcement Mechanism | Changeable After Sandbox Creation? |
|---|---|---|---|
| `FilesystemPolicy` | Read/write access to host filesystem paths | Landlock LSM (kernel-level) | No (immutable, sandbox restart needed) |
| `LandlockPolicy` | Landlock compatibility and mode | Kernel ABI Enforcement | No |
| `ProcessPolicy` | User and group identity for sandboxed processes | `setuid`/`setgid`, seccomp | No |
| `NetworkPolicies` | Outbound network connections and L7 inspection | Policy Engine + Sandbox Proxy | Yes (dynamic hot-reload via gateway) |
| `NetworkMiddlewares` | Middleware configurations for HTTP/WS egress | Middleware Chain + Proxy | Yes |

### `SandboxPolicy` Protobuf Snapshot

```proto
message SandboxPolicy {
  uint32 version = 1;
  FilesystemPolicy filesystem = 2;
  LandlockPolicy landlock = 3;
  ProcessPolicy process = 4;
  map<string, NetworkPolicyRule> network_policies = 5;
  map<string, NetworkMiddlewareConfig> network_middlewares = 6;
}
```

Key structural properties:
- Network policies are keyed by unique rule names (e.g., `"gitlab"`, `"claude_code"`) [proto/sandbox.proto:31]().
- Filesystem and process policies are static and locked at sandbox creation [docs/how-it-works/policies/schema.mdx:35-38]().
- Network-related policies and middlewares support live runtime updates [proto/sandbox.proto:19-86]().

Sources: [proto/sandbox.proto:21-86](), [crates/openshell-policy/src/lib.rs:4-80](), [docs/how-it-works/policies/schema.mdx:15-38]()

---

## Policy Domains in Detail

### Filesystem Policy

Defines a path-based allowlist governing the sandbox's visible filesystem scope [proto/sandbox.proto:39-46]():
- `include_workdir`: Automatically include the current working directory as writable [proto/sandbox.proto:41]().
- `read_only`: List of read-only directories (e.g., `/usr`, `/lib`) [proto/sandbox.proto:43]().
- `read_write`: List of writable directories (e.g., `/sandbox`, `/tmp`) [proto/sandbox.proto:45]().

The supervisor enriches this baseline with runtime-required paths and device nodes—especially critical for GPU workloads where `/proc` access and GPU device nodes need write permission [crates/openshell-policy/src/lib.rs:35-80](), [docs/how-it-works/policies/default-policy.mdx:58-102]().

### Process Policy

Controls the Linux user and group identity that runs the sandboxed agent process [proto/sandbox.proto:55-60]():
- `run_as_user`: Username or UID, defaults to driver settings [proto/sandbox.proto:56]().
- `run_as_group`: Group name or GID, defaults to driver settings [proto/sandbox.proto:59]().

This policy prevents privilege escalation by dropping capabilities and forbidding root-level execution [docs/how-it-works/policies/schema.mdx:85-93]().

### Landlock Policy

Specifies the compatibility mode for Landlock enforcement (`best_effort` or `hard_requirement`) to cope with kernel versions or deployment environments [proto/sandbox.proto:49-52](), [docs/how-it-works/policies/schema.mdx:65-84]().

### Network Policies

The dynamic portion of the policy, network policies govern outbound connections per binary identity with fine-grained restrictions [proto/sandbox.proto:63-169]().
- `NetworkPolicyRule`: Associates a named rule with endpoints and binaries [proto/sandbox.proto:62-70]().
- `Endpoints`: Hostname or glob pattern, one or more ports, optional protocol for L7 inspection (`rest`, `websocket`, `graphql`, `json-rpc`, `mcp`), TLS mode, enforcement behavior, and allowed IP ranges [proto/sandbox.proto:140-169]().
- `Binaries`: List of executable path globs authorized to connect [proto/sandbox.proto:68]().

### Network Middleware

Policies can include reusable HTTP/WS middleware configuration blocks (`NetworkMiddlewareConfig`), applied dynamically to traffic flows matching endpoint selectors [proto/sandbox.proto:73-86]().

Sources: [proto/sandbox.proto:39-169](), [crates/openshell-policy/src/lib.rs:35-80](), [docs/how-it-works/policies/default-policy.mdx:58-102]()

---

## Policy Enforcement Architecture

Policies are split into two principal enforcement layers:
- **Static Enforcement (Kernel Level)**: Landlock LSM restricts filesystem visibility and mutation; seccomp filters and user/group ID restrictions limit process syscall access and privilege. Locked at sandbox creation time.
- **Dynamic Enforcement (Runtime Level)**: The sandbox CONNECT proxy intercepts outbound TCP traffic, evaluates network policies per connection, and relays L7 traffic inspecting HTTP/GraphQL/MCP/JSON-RPC rules [crates/openshell-policy/src/lib.rs:35-70]().

### Diagram: High-Level Policy Enforcement Flow

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        YAML["Policy YAML (User authored)"]
        PROTO["SandboxPolicy (Protobuf model)"]
        REGO["Internal Rego policy (sandbox-policy.rego)"]
    end

    subgraph CodeEntities["Code Entity Space"]
        COMPOSE["compose_effective_policy()"]
        OPA["OpaEngine (openshell_supervisor_network::opa::OpaEngine)"]
        EVAL_NET["evaluate_network_policy()"]
        EVAL_L7["evaluate_l7_rule()"]
        LL["Landlock LSM (Kernel enforcement)"]
        SC["Seccomp filter + setuid/setgid"]
        PROXY["Sandbox Proxy (CONNECT proxy)"]
        L7RELAY["HTTP/WS L7 relay + inspection"]
        MIDDLW["Supervisor Middleware Chain"]
    end

    YAML --> COMPOSE
    COMPOSE --> PROTO
    PROTO --> OPA
    REGO --> OPA

    OPA --> EVAL_NET
    OPA --> EVAL_L7

    EVAL_NET --> PROXY
    PROXY --> L7RELAY
    L7RELAY --> MIDDLW

    OPA -.-> LL
    OPA -.-> SC

    style YAML fill:none
    style PROTO fill:none
    style REGO fill:none
    style COMPOSE fill:none
    style OPA fill:none
    style EVAL_NET fill:none
    style EVAL_L7 fill:none
    style LL fill:none
    style SC fill:none
    style PROXY fill:none
    style L7RELAY fill:none
    style MIDDLW fill:none
```

Sources: [crates/openshell-policy/src/lib.rs:20-69](), [proto/sandbox.proto:20-86]()

---

## Policy Loading and Lifecycle

### Initialization and Composition

When a sandbox starts, the gateway-supplied policy and optional local YAML overlays are merged via `compose_effective_policy()` into a consolidated `SandboxPolicy` protobuf [crates/openshell-policy/src/lib.rs:37-40](). Included provider profiles and dynamic overlays are merged with semantics that preserve provider-owned rules and expand user overlays [crates/openshell-policy/src/merge.rs:30-145]().

### Runtime Hot Reload of Network Policies

Network policies and middleware configs support live runtime updates:
- The supervisor polls the gateway for new policy versions.
- The policy undergoes validation to ensure no ambiguities or unsafe matches.
- If valid, the new policy generation replaces the active generation atomically.
- Earlier connections pinned to previous generations are closed to prevent stale authorization bypasses [docs/how-it-works/policies/manage-policies.mdx:183-186]().

### Diagram: Policy Loading and Hot Reload Flow

```mermaid
flowchart TD
    RUN_SANDBOX["run_sandbox()"] --> LOAD_POLICY["load_policy() from Gateway & Disk"]

    subgraph PolicyCrate["openshell_policy crate"]
        COMPOSE["compose_effective_policy()"]
        MERGE["merge_policy()"]
        VALIDATE["validate_and_canonicalize_sandbox_policy()"]
    end

    LOAD_POLICY --> COMPOSE
    COMPOSE --> VALIDATE
    VALIDATE --> OPA_NEW["OpaEngine::new()"]

    OPA_NEW --> RUN_AGENT["spawn_agent_process()"]
    
    UPDATES["Policy update event (polling or CLI)"] --> LOAD_POLICY
    OPA_NEW -.-> CLOSE_OLD["Close pinned old-relay connections"]

    style RUN_SANDBOX fill:none
    style LOAD_POLICY fill:none
    style COMPOSE fill:none
    style MERGE fill:none
    style VALIDATE fill:none
    style OPA_NEW fill:none
    style RUN_AGENT fill:none
    style UPDATES fill:none
    style CLOSE_OLD fill:none
```

Sources: [crates/openshell-policy/src/lib.rs:35-42](), [crates/openshell-policy/src/merge.rs:30-145]()

---

## Policy Validation and Safety Checks

OpenShell enforces rigorous validation to maintain policy safety and correctness:
- **Endpoint Ambiguity Checking:** Multiple network rules may not ambiguously cover the same endpoint with conflicting metadata or allowed IPs, verified via `find_endpoint_ambiguities()` [crates/openshell-policy/src/lib.rs:22-24](). Ambiguities trigger `FAILED_PRECONDITION` errors [e2e/python/test_sandbox_policy.py:147-183]().
- **SSRF Protections:** Loopback (`127.0.0.0/8`), link-local (`169.254.0.0/16`), and unspecified IP ranges are always blocked by `is_always_blocked_ip()` and `is_always_blocked_net()`, preventing access to cloud metadata services [crates/openshell-core/src/net.rs:22-163]().
- **Allowed IPs Control:** If specified in an endpoint, allowlist IP subnet matching replaces SSRF controls for that endpoint [proto/sandbox.proto:160-167]().
- **Binary Identity Pinning:** Network access is scoped to binaries by glob paths matching executable paths pinned at runtime [proto/sandbox.proto:68]().

Sources: [crates/openshell-policy/src/lib.rs:22-24](), [crates/openshell-core/src/net.rs:22-163](), [e2e/python/test_sandbox_policy.py:147-183]()

---

## Policy Recommendations and Advisor

To assist policy authors, the system includes a **Mechanistic Mapper** (`generate_proposals`) that deterministically analyzes connection denial logs (`DenialSummary`) to auto-generate draft policies [crates/openshell-sandbox/src/mechanistic_mapper.rs:45-60]():
- Denials are grouped by `(host, port, binary)` tuples [crates/openshell-sandbox/src/mechanistic_mapper.rs:60-74]().
- Well-known ports receive higher confidence scoring [crates/openshell-sandbox/src/mechanistic_mapper.rs:24-43]().
- Proposals exclude always-blocked destinations to prevent infinite proposal loops [crates/openshell-sandbox/src/mechanistic_mapper.rs:115-127]().
- L7 request samples are mapped into concrete HTTP/REST rules when inspection is active [crates/openshell-sandbox/src/mechanistic_mapper.rs:102-142]().

Sources: [crates/openshell-sandbox/src/mechanistic_mapper.rs:15-181]()

---

# Page: Providers

# Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/provider_credentials.rs](crates/openshell-core/src/provider_credentials.rs)
- [crates/openshell-core/src/secrets.rs](crates/openshell-core/src/secrets.rs)
- [crates/openshell-server/src/persistence/mod.rs](crates/openshell-server/src/persistence/mod.rs)
- [crates/openshell-server/src/persistence/postgres.rs](crates/openshell-server/src/persistence/postgres.rs)
- [crates/openshell-server/src/persistence/sqlite.rs](crates/openshell-server/src/persistence/sqlite.rs)
- [crates/openshell-server/src/persistence/tests.rs](crates/openshell-server/src/persistence/tests.rs)
- [crates/openshell-server/src/provider_refresh.rs](crates/openshell-server/src/provider_refresh.rs)
- [docs/how-it-works/providers/overview.mdx](docs/how-it-works/providers/overview.mdx)
- [docs/how-it-works/workspaces.mdx](docs/how-it-works/workspaces.mdx)
- [docs/kubernetes/workspaces.mdx](docs/kubernetes/workspaces.mdx)
- [e2e/python/test_sandbox_providers.py](e2e/python/test_sandbox_providers.py)

</details>



## Purpose and Scope

This page documents OpenShell's provider system, which centralizes credential management for external services such as Claude, GitLab, GitHub, NVIDIA, OpenAI, and cloud providers. Providers serve as named collections of credentials and configuration stored in the gateway's database and abstract the way credentials are injected into sandboxed workloads. This system secures secret handling by injecting placeholders and resolving them securely at runtime.

The page covers provider credential management, provider profiles, the `providers/` YAML registry system, credential refresh workflows, and environment variable injection mechanics inside sandboxes.

Sources: [docs/how-it-works/providers/overview.mdx:11-13](), [crates/openshell-core/src/provider_credentials.rs:18-42]()

---

## What is a Provider?

A **provider** represents a named credential and configuration set for external services, maintained centrally in the gateway. Instead of scattering secrets across multiple sandboxes, providers enable defining them once and referencing them across many workloads.

**Key characteristics:**

| Property                  | Description                                                                                 | Source                                             |
|---------------------------|---------------------------------------------------------------------------------------------|----------------------------------------------------|
| **Storage**               | Persisted via `Store` (backed by `SqliteStore` or `PostgresStore`). Credential values are redacted in responses. | [crates/openshell-server/src/persistence/sqlite.rs:50-58](), [crates/openshell-server/src/persistence/postgres.rs:42-48]() |
| **Injection**             | Credentials are provided to sandboxes as environment variables or resolved at proxy time using placeholders (`openshell:resolve:env:`). | [crates/openshell-core/src/secrets.rs:13-16]() |
| **Discovery**             | CLI supports automatic credential discovery from local environments using provider profiles. | [docs/how-it-works/providers/overview.mdx:34-42]()     |
| **Profiles**              | Declarative YAML profiles define provider types, endpoint and binary metadata, credential policies, and refresh strategies. | [e2e/python/test_sandbox_providers.py:169-184]() |
| **Credential Refresh**    | Supports long-lived credential refresh (OAuth2 tokens, AWS STS tokens, etc.) managed by the gateway and stored via `StoredProviderCredentialRefreshState`. | [crates/openshell-server/src/provider_refresh.rs:25-28]() |

Sources: [crates/openshell-server/src/persistence/sqlite.rs:50-58](), [crates/openshell-core/src/secrets.rs:13-16](), [crates/openshell-server/src/provider_refresh.rs:25-28]()

---

## Provider Profiles and the Registry

Provider profiles specify the structural contracts for provider instances:
- Credential schemas (environment variable names, required flags, auth styles)
- API endpoint metadata (host, ports, protocol)
- Binaries authorized to use credentials
- Policy rules and L7 enforcement rules
- Credential refresh profiles defining rotation strategies

Profiles are loaded from the `providers/` registry or imported interactively via gRPC.

### Profile Structure

A profile contains:
- **Credentials**: Defined by variable names, required flags, environment injection keys, and HTTP auth styles (header, query parameter).
- **Token Grants**: Optional token exchange rules (e.g., OIDC to service token).
- **Refresh**: Defines how credentials are rotated automatically by the gateway.
- **Discovery**: Rules used to infer credentials from local environment variables.

Sources: [e2e/python/test_sandbox_providers.py:169-203]()

---

## Creating and Managing Providers

### Provider Creation & Persistence

Providers are created with the CLI command or via gRPC APIs (`CreateProvider`). The gateway validates the provider type against imported profiles and persists the state using the server persistence layer.

```bash
openshell provider create --name <provider-name> --type <provider-type> [options]
```

When refresh strategies are configured, the gateway initializes a durable refresh record using `create_refresh_state` and manages its background rotation loop.

### Code Entity Mapping: Provider Persistence & Refresh Setup

```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserCLI["User CLI Command"] --> GatewayAPI["Gateway API Server"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        GatewayAPI --> CreateProvider["openshell_server::persistence::SqliteStore::put"]
        GatewayAPI --> RefreshState["openshell_server::provider_refresh::create_refresh_state"]
        RefreshState --> StoredState["StoredProviderCredentialRefreshState"]
        StoredState --> Store["Store::create_scoped"]
    end

    UserCLI -.-> GatewayAPI
    GatewayAPI -.-> CreateProvider
```

Sources: [crates/openshell-server/src/persistence/sqlite.rs:145-153](), [crates/openshell-server/src/provider_refresh.rs:102-126]()

---

## Credential Refresh and Expiry

Providers support gateway-managed credential refresh to maintain valid session tokens or short-lived credentials automatically without user intervention.

- **Refresh Strategies**: Profiles define refresh strategies such as OAuth2 refresh token, AWS STS token exchange, or Google service account JWT minting.
- **Concurrency Control**: Updates to refresh states use optimistic concurrency and version-matched writes (`persist_refresh_state_if_current`) to prevent race conditions (CWE-362).
- **Expiry Tracking**: The system tracks credential expiry timestamps to proactively refresh credentials before they expire.

### Code Entity Mapping: Refresh State Machine

```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        BackgroundScheduler["Background Expiry Monitor"] --> TriggerRefresh["Trigger Token Rotation"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        TriggerRefresh --> FetchMaterial["refresh_material_scope"]
        FetchMaterial --> UpdateToken["persist_refresh_state_if_current"]
        UpdateToken --> VersionCheck["Store::put_if with MatchResourceVersion"]
        VersionCheck --> Persistence["SqliteStore / PostgresStore"]
    end

    TriggerRefresh -.-> FetchMaterial
```

Sources: [crates/openshell-server/src/provider_refresh.rs:38-47](), [crates/openshell-server/src/provider_refresh.rs:136-162]()

---

## Environment Variable Injection Mechanics

Provider plugins influence the sandbox environment by injecting additional environment variables during sandbox creation, managed via `ProviderCredentialState`.

- **Placeholders**: The supervisor injects placeholders (e.g., `openshell:resolve:env:VAR_NAME`) instead of raw secrets into the sandbox environment to prevent leakage via environment introspection.
- **Non-Secret Config**: Provider plugins inject non-secret configuration data (e.g., project IDs, regions, loopback metadata endpoints) directly into the child process environment.

### Code Entity Mapping: Credential State & Secret Resolution

```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        SandboxInit["Sandbox Initialization"] --> BuildEnv["Build Child Environment Snapshot"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        BuildEnv --> CredState["ProviderCredentialState::from_bound_environment"]
        CredState --> SecretResolver["SecretResolver::from_provider_env_for_current_revision"]
        SecretResolver --> MarkerCheck["openshell_core::secrets::contains_reserved_credential_marker"]
        MarkerCheck --> ProxyRewrite["Proxy-Time Placeholder Replacement"]
    end

    BuildEnv -.-> CredState
```

Sources: [crates/openshell-core/src/provider_credentials.rs:100-140](), [crates/openshell-core/src/secrets.rs:52-59]()

---

## Credential Security and Policy Enforcement

- **Redaction**: Provider credential values are never returned raw via `list` or `get` gRPC calls. Only key names and metadata are exposed.
- **Binary Identity Enforcement**: Provider profiles specify `NetworkBinary` entries which restrict credential usage to specific binaries by path pattern.
- **SSRF Protections and Allowed IPs**: Policies contain explicit `allowed_ips` CIDRs to control where credentials can be used.
- **Inspection & Rewriting**: Outbound requests containing placeholders are intercepted, validated against endpoints, and rewritten by the proxy with real secrets just before transmission.

Sources: [docs/how-it-works/providers/overview.mdx:144-172](), [e2e/python/test_sandbox_providers.py:201-205]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/commands/common.rs](crates/openshell-cli/src/commands/common.rs)
- [crates/openshell-cli/src/commands/mod.rs](crates/openshell-cli/src/commands/mod.rs)
- [crates/openshell-cli/src/commands/provider_readiness.rs](crates/openshell-cli/src/commands/provider_readiness.rs)
- [crates/openshell-cli/src/main.rs](crates/openshell-cli/src/main.rs)
- [crates/openshell-cli/src/run.rs](crates/openshell-cli/src/run.rs)
- [crates/openshell-cli/src/test_utils.rs](crates/openshell-cli/src/test_utils.rs)
- [crates/openshell-cli/tests/ensure_providers_integration.rs](crates/openshell-cli/tests/ensure_providers_integration.rs)
- [crates/openshell-cli/tests/mtls_integration.rs](crates/openshell-cli/tests/mtls_integration.rs)
- [crates/openshell-cli/tests/provider_commands_integration.rs](crates/openshell-cli/tests/provider_commands_integration.rs)
- [crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs](crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs)
- [crates/openshell-cli/tests/sandbox_name_fallback_integration.rs](crates/openshell-cli/tests/sandbox_name_fallback_integration.rs)
- [crates/openshell-server/src/grpc/mod.rs](crates/openshell-server/src/grpc/mod.rs)
- [crates/openshell-server/src/grpc/policy.rs](crates/openshell-server/src/grpc/policy.rs)
- [crates/openshell-server/src/grpc/provider.rs](crates/openshell-server/src/grpc/provider.rs)
- [crates/openshell-server/src/grpc/sandbox.rs](crates/openshell-server/src/grpc/sandbox.rs)
- [crates/openshell-server/src/storage_proto.rs](crates/openshell-server/src/storage_proto.rs)
- [crates/openshell-server/tests/common/mod.rs](crates/openshell-server/tests/common/mod.rs)
- [crates/openshell-server/tests/supervisor_relay_integration.rs](crates/openshell-server/tests/supervisor_relay_integration.rs)
- [docs/how-it-works/sandboxes/overview.mdx](docs/how-it-works/sandboxes/overview.mdx)
- [proto/openshell.proto](proto/openshell.proto)
- [sdk/go/proto/openshellv1/openshell.pb.go](sdk/go/proto/openshellv1/openshell.pb.go)
- [skills/openshell-cli/SKILL.md](skills/openshell-cli/SKILL.md)

</details>



This page provides a high-level overview of the `openshell` command-line interface (CLI), covering its structure, global flags, environment variables, gateway resolution mechanisms, authentication modes, and links to the detailed child pages for each command group.

For deep technical details on individual command groups, refer to the child pages listed at the bottom of this page.

---

## CLI Structure

The `openshell` CLI is organized into command groups reflecting the core functional areas of OpenShell, implemented in `crates/openshell-cli` and configured in `crates/openshell-cli/src/main.rs`.

All commands follow the general invocation pattern:

```bash
openshell [GLOBAL FLAGS] <command> <subcommand> [COMMAND FLAGS]
```

### Primary Command Groups

| Command Group | Description | Alias | Child Page Link |
|---------------|-------------|-------|-----------------|
| `gateway` | Manage gateway lifecycle: add, list, use, login, info, status, select. | `gw` | [Gateway Commands](#4.1) |
| `sandbox` | Manage sandboxes: create, connect, list, delete, exec, upload, download, forward. | `sb` | [Sandbox Commands](#4.2) |
| `policy` | Manage sandbox and global policies: set, get, list; and settings channels. | `pol` | [Policy and Settings Commands](#4.3) |
| `provider` | Manage provider credentials and profiles: create, list, refresh, readiness checks. | — | [Provider and Profile Commands](#4.4) |
| `doctor` | Gateway diagnostics and troubleshooting: logs, exec, check commands. | `dr` | [Diagnostics and Doctor Commands](#4.5) |
| `term` | Interactive terminal UI based on ratatui, supporting monitoring and management. | — | [Terminal UI (openshell term)](#4.6) |

Sources: [crates/openshell-cli/src/main.rs:8-24](), [crates/openshell-cli/src/run.rs:19-37]()

### Internal Command Hierarchy

```mermaid
graph TB
    CLI["openshell CLI"]

    CLI --> Gateway["gateway (gw)"]
    CLI --> Sandbox["sandbox (sb)"]
    CLI --> Policy["policy (pol)"]
    CLI --> Provider["provider"]
    CLI --> Doctor["doctor (dr)"]
    CLI --> Term["term"]

    Gateway --> GWAdd["gateway_add"]
    Gateway --> GWLogin["gateway_login"]
    Gateway --> GWInfo["gateway_info"]
    Gateway --> GWSelect["gateway_select"]

    Sandbox --> SBCreate["CreateSandboxRequest"]
    Sandbox --> SBConnect["sandbox_connect"]
    Sandbox --> SBList["ListSandboxesRequest"]
    Sandbox --> SBDelete["DeleteSandboxRequest"]

    Policy --> PolGet["GetGatewayConfigRequest"]
    Policy --> PolSetting["settings"]

    Provider --> ProvCreate["provider_create"]
    Provider --> ProvList["provider_list"]
```

**Title:** CLI Command Group and Code Entity Mapping

Sources: [crates/openshell-cli/src/main.rs:1-30](), [crates/openshell-cli/src/run.rs:19-37]()

---

## Global Flags and Environment Variables

Global flags apply across all commands and must be supplied before any subcommand.

| Flag | Short | Environment Variable | Description |
|------|-------|----------------------|-------------|
| `--gateway <name>` | `-g` | `OPENSHELL_GATEWAY` | Specifies the active gateway name |
| `--gateway-endpoint <url>` | — | `OPENSHELL_GATEWAY_ENDPOINT` | Directly specifies the gateway endpoint URL |
| `--verbose` | `-v` | — | Increases logging verbosity (repeatable) |
| `--help` | `-h` | — | Displays help information |
| `--version` | `-V` | — | Displays CLI version |

Sources: [crates/openshell-cli/src/main.rs:79-127]()

---

## Gateway Resolution and Context

The CLI resolves gateway contexts dynamically through a prioritized lookup chain:

1. The `--gateway-endpoint` flag or `OPENSHELL_GATEWAY_ENDPOINT` environment variable.
2. The `--gateway` flag or `OPENSHELL_GATEWAY` environment variable.
3. The active gateway stored in local configuration (`~/.config/openshell/active_gateway`).

```mermaid
flowchart TD
    Start["CLI Invocation"] --> CheckEndpoint["resolve_gateway() endpoint check"]
    CheckEndpoint -->|("--gateway-endpoint set")| UseEndpoint["Parse GatewayContext with raw endpoint"]
    CheckEndpoint -->|("--gateway-endpoint absent")| CheckFlag["Check --gateway flag or OPENSHELL_GATEWAY env"]
    CheckFlag -->|("Found")| LoadMeta["load_gateway_metadata()"]
    CheckFlag -->|("Absent")| LoadActive["load_active_gateway()"]
    LoadActive -->|("Found")| LoadMeta
    LoadActive -->|("Absent")| Err["Return miette error: No active gateway"]
    LoadMeta --> Resolved["Return GatewayContext"]
```

**Title:** Gateway Resolution Flow (`resolve_gateway`)

Sources: [crates/openshell-cli/src/main.rs:48-127]()

---

## Authentication and TLS

Authentication tokens and mTLS options are managed via `TlsOptions` and applied prior to establishing gRPC connections.

- **Cloudflare JWT (`cloudflare_jwt`):** Loads edge tokens via `load_edge_token()` and injects them into request headers.
- **OIDC (`oidc`):** Loads OIDC token bundles via `load_oidc_token()`, refreshing them automatically when near expiration.

```mermaid
graph LR
    subgraph Natural Language Space
        User["User Identity"]
        Token["OIDC / Edge Token"]
        SecureChan["Secure gRPC Channel"]
    end

    subgraph Code Entity Space
        AO["apply_auth()"]
        LET["load_edge_token()"]
        LOID["load_oidc_token()"]
        TO["TlsOptions"]
        GC["grpc_client()"]
    end

    User --> AO
    Token --> LET
    Token --> LOID
    LET --> TO
    LOID --> TO
    AO --> TO
    TO --> GC
    GC --> SecureChan
```

**Title:** Authentication and TLS Binding (`apply_auth`)

Sources: [crates/openshell-cli/src/main.rs:160-204](), [crates/openshell-cli/src/run.rs:38-42]()

---

## Related Child Pages

For comprehensive documentation on specific CLI commands and subsystems, consult the child pages:

- [Gateway Commands](#4.1) — Gateway lifecycle management (`add`, `list`, `use`, `login`, `info`, `status`, `select`).
- [Sandbox Commands](#4.2) — Sandbox operations (`create`, `connect`, `list`, `delete`, `exec`, `upload`, `download`, `forward`).
- [Policy and Settings Commands](#4.3) — Global and sandbox-scoped policy and settings channels.
- [Provider and Profile Commands](#4.4) — Provider and profile creation, listing, readiness, and credential rotation.
- [Diagnostics and Doctor Commands](#4.5) — Troubleshooting helpers, health checks, and logs.
- [Terminal UI (openshell term)](#4.6) — Interactive Ratatui-based TUI overview.

Sources: [skills/openshell-cli/SKILL.md:1-43]()

---

# Page: Gateway Commands

# Gateway Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-bootstrap/src/edge_token.rs](crates/openshell-bootstrap/src/edge_token.rs)
- [crates/openshell-bootstrap/src/lib.rs](crates/openshell-bootstrap/src/lib.rs)
- [crates/openshell-bootstrap/src/metadata.rs](crates/openshell-bootstrap/src/metadata.rs)
- [crates/openshell-bootstrap/src/mtls.rs](crates/openshell-bootstrap/src/mtls.rs)
- [crates/openshell-bootstrap/src/oidc_token.rs](crates/openshell-bootstrap/src/oidc_token.rs)
- [crates/openshell-bootstrap/src/paths.rs](crates/openshell-bootstrap/src/paths.rs)
- [crates/openshell-cli/src/auth.rs](crates/openshell-cli/src/auth.rs)
- [crates/openshell-cli/src/callback.rs](crates/openshell-cli/src/callback.rs)
- [crates/openshell-cli/src/commands/gateway.rs](crates/openshell-cli/src/commands/gateway.rs)
- [crates/openshell-cli/src/lib.rs](crates/openshell-cli/src/lib.rs)
- [crates/openshell-cli/src/oidc_auth.rs](crates/openshell-cli/src/oidc_auth.rs)
- [crates/openshell-server/src/auth/http.rs](crates/openshell-server/src/auth/http.rs)
- [docs/how-it-works/gateways/authentication.mdx](docs/how-it-works/gateways/authentication.mdx)
- [scripts/keycloak-realm.json](scripts/keycloak-realm.json)

</details>



This page documents the gateway management commands available through the `openshell gateway` CLI group (`add`, `list`, `use`, `login`, `info`, `status`, `select`). These commands allow users to register, list, select, authenticate with, inspect, and check the health status of gateways. Gateways serve as the control plane endpoints for managing sandboxes and other OpenShell resources.

---

## Command Overview

The key gateway management commands within the CLI are implemented under `crates/openshell-cli/src/commands/gateway.rs`:

| Command          | Purpose                                         | Description                                                                                 |
|------------------|------------------------------------------------|---------------------------------------------------------------------------------------------|
| `add`            | Register a gateway                              | Adds metadata for an already running gateway, storing connection and authentication info.  |
| `list`           | List registered gateways                        | Displays gateways registered via metadata on the local filesystem.                         |
| `use`            | Alias for `select`                             | Sets the default gateway by updating local active gateway state.                           |
| `login`          | Authenticate with a gateway                     | Executes authentication (OIDC, Edge token) and stores credentials.                         |
| `info`           | Show detailed gateway information              | Queries gateway metadata and runtime status including extensions and compute drivers.      |
| `status`         | Check gateway health and connectivity          | Performs gRPC and HTTP health probes to report gateway availability and authentication.    |
| `select`         | Set the active gateway                          | Saves the selected gateway as the CLI's active target for subsequent commands.             |

These commands interact closely with gateway metadata utilities (`openshell-bootstrap`) and TLS/authentication helpers (`openshell-cli/src/tls.rs`, `crates/openshell-cli/src/oidc_auth.rs`, `crates/openshell-cli/src/auth.rs`).

Sources:  
[crates/openshell-cli/src/commands/gateway.rs:1-190]()  
[crates/openshell-bootstrap/src/lib.rs:13-19]()

---

## Gateway Resolution and Code Space

When any CLI command needs to talk to the gateway, it resolves the target through a priority chain defined in metadata utilities:
1. `--gateway-endpoint <URL>` flag (direct URL).
2. `-g <NAME>` flag.
3. `OPENSHELL_GATEWAY` environment variable.
4. Active gateway from `~/.config/openshell/active_gateway`, falling back to `/etc/openshell/active_gateway` when no user selection exists.

### Gateway Resolution Data Flow (Natural Language to Code Space)

```mermaid
graph TB
    CLICommand["CLI Command Invocation"] --> ResolveChain{Gateway Resolution Chain}
    ResolveChain -->|"--gateway-endpoint"| DirectURL["Direct Endpoint URL"]
    ResolveChain -->|"--gateway / -g"| FlagName["Gateway Name Flag"]
    ResolveChain -->|Evar "OPENSHELL_GATEWAY"| EnvName["Environment Variable"]
    ResolveChain -->|Fallback| ActiveFile["load_active_gateway()"]

    FlagName --> LoadMeta["load_gateway_metadata(name)"]
    EnvName --> LoadMeta
    ActiveFile --> LoadMeta

    subCode["Code Entity Space"]
    LoadMeta --> ResolvePath["resolve_gateway_metadata_path(name)"]
    ResolvePath --> ParseMeta["parse_gateway_metadata(path)"]
    ParseMeta --> MetadataStruct["GatewayMetadata Struct"]
    MetadataStruct --> TlsBuilder["grpc_client(server, tls)"]
```
Sources:  
[crates/openshell-bootstrap/src/metadata.rs:108-132]()  
[crates/openshell-bootstrap/src/lib.rs:14-18]()  
[docs/how-it-works/gateways/authentication.mdx:13-23]()

---

## Gateway Metadata and Authentication Context

The CLI stores gateway metadata locally to resolve connection parameters and authentication modes. The core metadata is defined in the struct `GatewayMetadata` [crates/openshell-bootstrap/src/metadata.rs:13-74]():

```rust
pub struct GatewayMetadata {
    pub name: String,
    pub gateway_endpoint: String,
    pub is_remote: bool,
    pub gateway_port: u16,
    pub remote_host: Option<String>,
    pub resolved_host: Option<String>,
    pub auth_mode: Option<String>,          // e.g., "mtls", "oidc", "cloudflare_jwt"
    pub edge_team_domain: Option<String>,
    pub edge_auth_url: Option<String>,
    pub oidc_issuer: Option<String>,
    pub oidc_client_id: Option<String>,
    pub oidc_audience: Option<String>,
    pub oidc_scopes: Option<String>,
    pub vm_driver_state_dir: Option<PathBuf>,
}
```

The metadata is persisted as `metadata.json` under user or system config directories, e.g., `~/.config/openshell/gateways/<name>/metadata.json`.

### Authentication Modes & Token Storage
- **mTLS (mutual TLS):** Default for local gateways; client certificates are loaded from the `mtls` directory (`ca.crt`, `tls.crt`, `tls.key`).
- **OIDC (OpenID Connect):** Tokens stored in `oidc_token.json` via `store_oidc_token` [crates/openshell-bootstrap/src/oidc_token.rs:48-60](). The CLI handles token refresh and interactive login flows (`oidc_browser_auth_flow` in `crates/openshell-cli/src/oidc_auth.rs`).
- **Cloudflare JWT / Edge Auth:** Used when behind Cloudflare edge proxy via browser login flows [crates/openshell-cli/src/auth.rs:110-151]().

Sources:  
[crates/openshell-bootstrap/src/metadata.rs:13-74]()  
[crates/openshell-bootstrap/src/oidc_token.rs:38-60]()  
[crates/openshell-cli/src/auth.rs:110-151]()

---

## Command Details

### `gateway add`
Registers a new gateway by writing metadata locally without creating the infrastructure itself. Used for gateways running externally or remotely.
- Validates and persists a `GatewayMetadata` instance to the user's gateways directory.
- Resolves SSH aliases (for remote hosts) using `ssh -G` calls via `resolve_ssh_hostname` [crates/openshell-bootstrap/src/metadata.rs:154-177]() to map to reachable hostnames.
- Allows configuring auth modes (`mtls`, `oidc`, or `cloudflare_jwt`).

Sources:  
[crates/openshell-bootstrap/src/metadata.rs:108-177]()  
[crates/openshell-cli/src/commands/gateway.rs:16-21]()

### `gateway list`
Lists gateways from the local registry, showing name, endpoint, authentication mode, and source (user or system) using `list_gateways_with_source`.
- Reads metadata from both user and system directories (`openshell_bootstrap::list_gateways`).
- Displays gateway names with origin and current selection indicator.

Sources:  
[crates/openshell-bootstrap/src/lib.rs:14-19]()  
[crates/openshell-bootstrap/src/metadata.rs:95-120]()

### `gateway use` / `gateway select`
Sets the active gateway by saving the specified gateway name in the active gateway file via `save_active_gateway`.
- Validates the gateway exists in the registry before saving.
- Subsequent CLI commands resolve against this active gateway automatically.

Sources:  
[crates/openshell-bootstrap/src/lib.rs:14-19]()  
[crates/openshell-bootstrap/src/metadata.rs:108-120]()

### `gateway login`
Performs authentication against the selected gateway.
- Supports OIDC flows including Authorization Code + PKCE (interactive browser-based login via `oidc_browser_auth_flow`) and device/client credentials flows [crates/openshell-cli/src/oidc_auth.rs:192-204]().
- Stores OIDC tokens in `oidc_token.json` with expiration metadata (`OidcTokenBundle`) [crates/openshell-bootstrap/src/oidc_token.rs:18-35]().
- Supports Cloudflare Access browser-based auth flow (`browser_auth_flow` in `crates/openshell-cli/src/auth.rs`) with ephemeral localhost callback server (`bind_callback_listener` in `crates/openshell-cli/src/callback.rs`) [crates/openshell-cli/src/auth.rs:110-151]().

Sources:  
[crates/openshell-cli/src/oidc_auth.rs:192-204]()  
[crates/openshell-bootstrap/src/oidc_token.rs:18-35]()  
[crates/openshell-cli/src/auth.rs:110-151]()  
[crates/openshell-cli/src/callback.rs:54-70]()

### `gateway info`
Retrieves detailed gateway information and runtime status by querying the gateway's `GetGatewayInfo` gRPC endpoint (`GetGatewayInfoRequest`) [crates/openshell-cli/src/commands/gateway.rs:28-60]().
- Displays protocol versions, extensions, compute drivers, and versions.
- Reports authentication mode and cluster role information.

Sources:  
[crates/openshell-cli/src/commands/gateway.rs:28-60]()

### `gateway status`
Performs a comprehensive health and status check on the gateway:
1. Attempts to connect with gRPC client (`grpc_client`) and calls `Health` (`HealthRequest`) [crates/openshell-cli/src/commands/gateway.rs:79-80]().
2. Verifies authentication by calling `GetGatewayInfo` [crates/openshell-cli/src/commands/gateway.rs:85-92]().
3. On gRPC failure, falls back to performing HTTP health check on the endpoint (`http_health_check`) [crates/openshell-cli/src/commands/gateway.rs:105-121]().
4. Reports connection state, version, error messages, and authentication status in human-readable or JSON output.

### Gateway Status Probe Flow (Code Entity Space)

```mermaid
graph TD
    GatewayStatus["gateway_status()"] --> GrpcClientCall["grpc_client(server, tls)"]
    GrpcClientCall -->|Ok| HealthReq["client.health(HealthRequest {})"]
    GrpcClientCall -->|Err| HttpFallback["http_health_check(server, tls)"]
    
    HealthReq -->|Ok| GetInfo["client.get_gateway_info(GetGatewayInfoRequest {})"]
    HealthReq -->|Err| HttpFallback
    
    GetInfo -->|Ok| AuthVerified["GatewayAuthenticationState::Verified"]
    GetInfo -->|Err| AuthFailed["GatewayAuthenticationState::Failed"]
    
    AuthVerified --> RenderStatus["status_to_json() / stdout print"]
    AuthFailed --> RenderStatus
    HttpFallback --> RenderStatus
```
Sources:  
[crates/openshell-cli/src/commands/gateway.rs:64-190]()  

---

# Summary

The gateway commands enable managing gateway registrations and connectivity within the CLI. They provide local registration via `add`, active gateway resolution, authentication handling via OIDC, mTLS, or Edge tokens, and status/info inspection using gRPC and HTTP probing. The modular design separates metadata storage (`openshell-bootstrap`), TLS/authentication (`openshell-cli/src/tls.rs`, `oidc_auth.rs`, `auth.rs`), and command execution (`openshell-cli/src/commands/gateway.rs`).

Sources:  
[crates/openshell-bootstrap/src/lib.rs:13-19]()  
[crates/openshell-cli/src/commands/gateway.rs:1-190]()

---

# Page: Sandbox Commands

# Sandbox Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/main.rs](crates/openshell-cli/src/main.rs)
- [crates/openshell-cli/src/run.rs](crates/openshell-cli/src/run.rs)
- [crates/openshell-cli/src/ssh.rs](crates/openshell-cli/src/ssh.rs)
- [crates/openshell-cli/tests/ensure_providers_integration.rs](crates/openshell-cli/tests/ensure_providers_integration.rs)
- [crates/openshell-cli/tests/mtls_integration.rs](crates/openshell-cli/tests/mtls_integration.rs)
- [crates/openshell-cli/tests/provider_commands_integration.rs](crates/openshell-cli/tests/provider_commands_integration.rs)
- [crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs](crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs)
- [crates/openshell-cli/tests/sandbox_name_fallback_integration.rs](crates/openshell-cli/tests/sandbox_name_fallback_integration.rs)
- [crates/openshell-core/src/forward.rs](crates/openshell-core/src/forward.rs)
- [crates/openshell-server/src/grpc/mod.rs](crates/openshell-server/src/grpc/mod.rs)
- [crates/openshell-server/src/grpc/policy.rs](crates/openshell-server/src/grpc/policy.rs)
- [crates/openshell-server/src/grpc/provider.rs](crates/openshell-server/src/grpc/provider.rs)
- [crates/openshell-server/src/grpc/sandbox.rs](crates/openshell-server/src/grpc/sandbox.rs)
- [crates/openshell-server/src/storage_proto.rs](crates/openshell-server/src/storage_proto.rs)
- [crates/openshell-server/tests/common/mod.rs](crates/openshell-server/tests/common/mod.rs)
- [crates/openshell-server/tests/supervisor_relay_integration.rs](crates/openshell-server/tests/supervisor_relay_integration.rs)
- [crates/openshell-tui/src/lib.rs](crates/openshell-tui/src/lib.rs)
- [docs/how-it-works/sandboxes/overview.mdx](docs/how-it-works/sandboxes/overview.mdx)
- [proto/openshell.proto](proto/openshell.proto)
- [sdk/go/proto/openshellv1/openshell.pb.go](sdk/go/proto/openshellv1/openshell.pb.go)
- [skills/openshell-cli/SKILL.md](skills/openshell-cli/SKILL.md)

</details>



OpenShell provides a comprehensive CLI command set to manage the lifecycle, execution, file synchronization, and port forwarding of isolated sandboxes. These commands use the OpenShell Gateway's gRPC API for control-plane operations and a specialized SSH-over-HTTPS proxy for data-plane interactions.

## Command Overview

The `openshell sandbox` command group supports the following primary operations:

| Command | Purpose | Implementation Details |
| :--- | :--- | :--- |
| `create` | Provision and start a new sandbox | `CreateSandbox` gRPC call plus `WatchSandbox` streaming RPC updates [crates/openshell-cli/src/run.rs:46-63]() |
| `connect` | Open an interactive shell session | SSH-over-HTTPS CONNECT proxy implemented in `sandbox_connect` [crates/openshell-cli/src/ssh.rs:76-79]() |
| `list` | List all sandboxes visible to the user | `ListSandboxes` gRPC call [crates/openshell-cli/src/run.rs:55-55]() |
| `delete` | Delete one or more sandboxes | `DeleteSandbox` gRPC call [crates/openshell-cli/src/run.rs:49-49]() |
| `exec` | Run a single command inside sandbox | SSH exec command through `sandbox_exec` [crates/openshell-cli/src/ssh.rs:77]() |
| `upload` | Upload files/directories to sandbox | `sandbox_sync_up` using tar-over-SSH [crates/openshell-cli/src/ssh.rs:78]() |
| `download` | Download files/directories from sandbox | `sandbox_sync_down` using tar-over-SSH [crates/openshell-cli/src/ssh.rs:78]() |
| `forward` | Manage local port forwards to sandbox services | SSH port forwards managed with persistence [crates/openshell-cli/src/run.rs:80-82]() |

Sources:  
[crates/openshell-cli/src/run.rs:46-63](), [crates/openshell-cli/src/ssh.rs:76-79](), [crates/openshell-cli/src/main.rs:15-22]()

---

## Command Execution Flow

The CLI translates user commands into structured calls that interact with the Gateway API and underlying compute drivers. For example, sandbox creation involves layered steps from validation, authentication, to streaming status.

### Sandbox Creation Flow

```mermaid
flowchart TB
    subgraph CLI["CLI (Natural Language Space)"]
        USER["User input: openshell sandbox create"]
        PARSER["clap::Parser: SandboxCommands::Create"]
        RUN["run.rs: sandbox_create()"]
    end

    subgraph BOOTSTRAP["Bootstrap & Authentication Layer"]
        RESOLVE["resolve_gateway() (main.rs)"]
        TLS["TlsOptions (tls.rs)"]
        APPLY["apply_auth() (main.rs)"]
    end

    subgraph GRPC["gRPC Transport (Code Entity Space)"]
        CLIENT["grpc_client() (tls.rs)"]
        STUB["OpenShellClient::CreateSandbox RPC"]
        REQ["CreateSandboxRequest (Protobuf)"]
    end

    subgraph GATEWAY["Gateway Server"]
        SERVICE["OpenShellServer::create_sandbox() (grpc/sandbox.rs)"]
        DRIVER["ComputeDriver (Docker/K8s/VM)"]
        WATCH["WatchSandbox RPC stream events"]
    end

    USER --> PARSER
    PARSER --> RUN
    RUN --> RESOLVE
    RESOLVE --> APPLY
    APPLY --> TLS
    TLS --> CLIENT
    CLIENT --> STUB
    STUB --> REQ
    REQ --> SERVICE
    SERVICE --> DRIVER
    DRIVER --> WATCH
    WATCH -.- RUN
```

Sources:  
[crates/openshell-cli/src/main.rs:78-126](), [crates/openshell-cli/src/run.rs:46-63](), [crates/openshell-cli/src/run.rs:38](), [proto/openshell.proto:46-53]()  

---

## `sandbox create`

The `create` command provisions a new sandbox instance according to provided specifications such as CPU, memory, GPU, environment variables, and base image/template references [docs/how-it-works/sandboxes/overview.mdx:11-163]().

### Lifecycle and Progress Reporting

- The CLI sends a `CreateSandboxRequest` containing a detailed `SandboxSpec` over gRPC to the Gateway server [crates/openshell-cli/src/run.rs:46-63]().
- After submission, the CLI listens on a `WatchSandboxRequest` streaming endpoint to receive real-time lifecycle events and status updates, including image pulls and provisioning details [crates/openshell-cli/src/run.rs:61]().
- Progress bars and user-friendly messages are provided via an interactive display abstraction for provisioning stages [crates/openshell-cli/src/run.rs:118-136]().
- If provisioning exceeds configured timeouts or ready conditions are false, helpful error messages guide users [crates/openshell-cli/src/run.rs:10-18]().

### Key Options and Parameters

- `--from`: Specifies the sandbox base image or template [docs/how-it-works/sandboxes/overview.mdx:17-21]().
- `--gpu`: Requests GPU resources. CLI parses numeric GPU counts or the default driver preference and encodes them into `GpuResourceRequirements` protobuf [crates/openshell-cli/src/main.rs:128-141]().
- `--driver-config-json`: Passes backend-specific driver configuration as JSON objects keyed per driver (e.g., Kubernetes RuntimeClass) [docs/how-it-works/sandboxes/overview.mdx:115-133]().

Sources:  
[crates/openshell-cli/src/run.rs:46-63](), [crates/openshell-cli/src/main.rs:128-141](), [proto/openshell.proto:48-50](), [docs/how-it-works/sandboxes/overview.mdx:11-163]()  

---

## `sandbox connect`

The `connect` command opens an interactive shell session inside an existing sandbox, using a specialized SSH proxy tunnel over HTTPS CONNECT [crates/openshell-cli/src/ssh.rs:76-184]().

### SSH Proxy Architecture

OpenShell encapsulates SSH sessions inside HTTP CONNECT tunnels to enable firewall traversal, authentication, and tunneling over mTLS-secured HTTPS.

```mermaid
flowchart LR
    subgraph LOCAL["Local Machine (CLI)"]
        SSH["/usr/bin/ssh"]
        PROXY["openshell ssh-proxy"]
    end

    subgraph GATEWAY["Gateway (Proxy)"]
        CONNECT["HTTPS CONNECT Tunnel<br/>(Invoke CreateSshSession RPC)"]
        AUTH["Token & mTLS Authentication (OIDC/Cloudflare)"]
    end

    subgraph SANDBOX["Sandbox (Runtime)"]
        SSHD["openshell-sandbox Supervisor SSHD"]
    end

    SSH -->|stdin/stdout| PROXY
    PROXY -->|HTTP CONNECT| CONNECT
    CONNECT -->|Verify identity via apply_auth()| AUTH
    AUTH -->|SSH connection routed to SSHD| SSHD
```

- The CLI initiates a `CreateSshSession` RPC to the Gateway to receive a session token and connect endpoint [crates/openshell-cli/src/ssh.rs:82-125]().
- SSH command line options are crafted for the proxy, setting keepalives and disabling host key checks to improve reliability [crates/openshell-cli/src/ssh.rs:167-184]().
- Supports special editors via `--editor` flag (`vscode`, `cursor`), resolved to respective binaries using an `Editor` enum abstraction [crates/openshell-cli/src/ssh.rs:49-72]().

Sources:  
[crates/openshell-cli/src/ssh.rs:76-184]()  

---

## File Synchronization (`upload` and `download`)

OpenShell supports efficient, bidirectional file transfers between the local CLI and sandboxes by streaming `tar` archives over the SSH session [crates/openshell-cli/src/ssh.rs:24-26]().

### Tar-over-SSH Protocol

- **Upload:**  
  Uses `tar -cf -` client-side streamed into the sandbox via `tar -xf -` on the server, tunneled over SSH. Implemented in `sandbox_sync_up` [crates/openshell-cli/src/ssh.rs:78]().

- **Download:**  
  Invokes `tar -cf -` within the sandbox and streams out to the local filesystem using `sandbox_sync_down` [crates/openshell-cli/src/ssh.rs:78]().

- **Git Integration:**  
  Upload commands detect whether the upload directory is inside a Git repo and apply `.gitignore` filters to exclude unnecessary files unless explicitly overridden. The `SandboxUploadPlan` enum distinguishes `GitAware` and `Regular` uploads [crates/openshell-cli/src/run.rs:104-110]().

Sources:  
[crates/openshell-cli/src/ssh.rs:24-26](), [crates/openshell-cli/src/run.rs:104-110]()  

---

## Port Forwarding (`forward`)

OpenShell enables SSH-based TCP port forwarding to expose sandbox services on the local machine [crates/openshell-core/src/forward.rs:21-47]().

- SSH port forwards are managed as background processes with PID files stored in a dedicated directory indexed by sandbox ID and bind address [crates/openshell-core/src/forward.rs:21-47]().
- The CLI supports starting and stopping forwards. When a sandbox is deleted, all associated forwards are stopped automatically using `stop_forwards_for_sandbox` [crates/openshell-cli/src/run.rs:80-82]().
- Forward existence is tracked by matching running processes to recorded PIDs and command lines via `find_forward_by_port` [crates/openshell-cli/src/forward.rs:103-105]().

Sources:  
[crates/openshell-core/src/forward.rs:21-112](), [crates/openshell-cli/src/run.rs:80-82]()  

---

## Management and Context Handling

### List and Delete

- The `list` command fetches sandbox descriptors using the `ListSandboxesRequest` gRPC call [crates/openshell-cli/src/run.rs:58]().
- The `delete` command deletes sandboxes by name via `DeleteSandboxRequest` [crates/openshell-cli/src/run.rs:52](). If the deleted sandbox matches the CLI's "last used" sandbox marker, that marker is cleared via `clear_last_sandbox_if_matches` helper [crates/openshell-bootstrap/src/lib.rs]() (re-exported in [crates/openshell-cli/src/run.rs:45-47]()).
- The CLI stores and resolves the "last used" sandbox name to simplify commands that omit the sandbox name [crates/openshell-bootstrap/src/lib.rs]().

### Gateway and Sandbox Context Resolution

- The CLI resolves gateways using `resolve_gateway` which considers the command-line flags, environment variables, and active gateway metadata files [crates/openshell-cli/src/main.rs:78-126]().
- When a sandbox is successfully created, its name is saved as the default for subsequent `sandbox` commands using `save_last_sandbox` [crates/openshell-bootstrap/src/lib.rs]().

Sources:  
[crates/openshell-cli/src/run.rs:45-63](), [crates/openshell-cli/src/main.rs:78-126](), [proto/openshell.proto:171-178]()

---

## Summary Diagram: Sandbox Commands to Code Entities

```mermaid
flowchart TB
    subgraph CLI["openshell CLI"]
        CREATE["sandbox create\n(run.rs: create_sandbox)"]
        CONNECT["sandbox connect\n(ssh.rs: sandbox_connect)"]
        LIST["sandbox list\n(run.rs: list_sandboxes)"]
        DELETE["sandbox delete\n(run.rs: delete_sandbox)"]
        EXEC["sandbox exec\n(ssh.rs: sandbox_exec)"]
        UPLOAD["sandbox upload\n(ssh.rs: sandbox_sync_up)"]
        DOWNLOAD["sandbox download\n(ssh.rs: sandbox_sync_down)"]
        FORWARD["sandbox forward\n(run.rs: forward management)"]
    end

    subgraph GRPC["Gateway gRPC API"]
        GRPC_CREATE["CreateSandbox RPC\n(grpc/sandbox.rs)"]
        GRPC_LIST["ListSandboxes RPC\n(grpc/sandbox.rs)"]
        GRPC_DELETE["DeleteSandbox RPC\n(grpc/sandbox.rs)"]
        GRPC_SSH_SESSION["CreateSshSession RPC\n(grpc/sandbox.rs)"]
    end

    subgraph BACKEND["Gateway Compute Driver\n(docker, k8s, vm)"]
        DRIVER["ComputeDriver Interface"]
        WATCH["WatchSandbox Streaming"]
    end

    CREATE --> GRPC_CREATE
    LIST --> GRPC_LIST
    DELETE --> GRPC_DELETE
    CONNECT --> GRPC_SSH_SESSION
    CREATE --> BACKEND
    GRPC_CREATE --> DRIVER
    DRIVER --> WATCH
    WATCH -.-> CREATE
```

Sources:  
[crates/openshell-cli/src/run.rs:46-63](), [crates/openshell-cli/src/ssh.rs:76-102](), [crates/openshell-server/src/grpc/sandbox.rs:28-42]()

---

## Detailed Components and Data Flow

- `sandbox_create()` in `crates/openshell-cli/src/run.rs` implements sandbox creation including request preparation, gateway resolution, authentication application, RPC submission, and watch stream consumption [crates/openshell-cli/src/run.rs:46-63]().
- `sandbox_connect()` in `crates/openshell-cli/src/ssh.rs` manages SSH session establishment via the HTTPS CONNECT tunnel, including token acquisition, ssh arguments construction, and invoking user SSH [crates/openshell-cli/src/ssh.rs:76-79]().
- `sandbox_sync_up()` and `sandbox_sync_down()` in `crates/openshell-cli/src/ssh.rs` implement the tar streaming upload/download over SSH to the sandbox [crates/openshell-cli/src/ssh.rs:100-101]().
- Underlying gRPC service handlers such as `create_sandbox()` reside in `crates/openshell-server/src/grpc/sandbox.rs`, acting as the gateway control-plane for lifecycle, streaming status events, and managing compute drivers [crates/openshell-server/src/grpc/sandbox.rs:28-54]().

Sources:  
[crates/openshell-cli/src/run.rs:46-63](), [crates/openshell-cli/src/ssh.rs:76-102](), [crates/openshell-server/src/grpc/sandbox.rs:28-54]()

---

# Page: Policy and Settings Commands

# Policy and Settings Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/net.rs](crates/openshell-core/src/net.rs)
- [crates/openshell-core/src/settings.rs](crates/openshell-core/src/settings.rs)
- [crates/openshell-ocsf/src/format/mod.rs](crates/openshell-ocsf/src/format/mod.rs)
- [crates/openshell-ocsf/src/tracing_layers/jsonl_layer.rs](crates/openshell-ocsf/src/tracing_layers/jsonl_layer.rs)
- [crates/openshell-ocsf/tests/console_output.rs](crates/openshell-ocsf/tests/console_output.rs)
- [crates/openshell-policy/src/lib.rs](crates/openshell-policy/src/lib.rs)
- [crates/openshell-policy/src/merge.rs](crates/openshell-policy/src/merge.rs)
- [crates/openshell-providers/src/profiles.rs](crates/openshell-providers/src/profiles.rs)
- [crates/openshell-sandbox/src/mechanistic_mapper.rs](crates/openshell-sandbox/src/mechanistic_mapper.rs)
- [crates/openshell-supervisor/src/logging.rs](crates/openshell-supervisor/src/logging.rs)
- [e2e/python/test_sandbox_policy.py](e2e/python/test_sandbox_policy.py)
- [proto/sandbox.proto](proto/sandbox.proto)
- [sdk/go/proto/sandboxv1/sandbox.pb.go](sdk/go/proto/sandboxv1/sandbox.pb.go)

</details>



This section describes the CLI commands and internal implementations related to managing sandbox policies and configuring settings in OpenShell. It focuses on the handling of declarative security policies for running sandboxes and the usage of settings channels for applying global and per-sandbox configuration overrides.

---

## Purpose and Scope

OpenShell employs a policy-driven security model to govern sandbox isolation boundaries and network access. Policies consist of immutable static components (e.g., filesystem and process execution constraints) set at sandbox creation, and dynamic components (network rules, middleware configuration) that can be updated live. The commands covered here enable operators to list, retrieve, update, and incrementally modify sandbox policies.

In addition, OpenShell exposes a **settings channel** interface supporting top-level global and sandbox-scoped runtime configuration parameters beyond policies — such as toggling OCSF JSON export or other behavioral flags — managed through similar get/set mechanisms.

This page covers the CLI commands `openshell policy get/set/list/update`, the underlying gRPC and persistence layer interactions, and the architectural principles behind configuration scoping and dynamic reloads.

Sources: [crates/openshell-policy/src/lib.rs:4-10](), [proto/sandbox.proto:20-36]()

---

## Policy Commands Overview

OpenShell's sandbox policies are expressed in a canonical YAML schema which is programmatically converted to/from Protobuf messages exchanged between CLI, Gateway, and Sandbox Supervisor components. The policy structure includes:

- **Static configurations** such as:
  - Filesystem access (`FilesystemPolicy`)
  - Kernel Landlock enforcement (`LandlockPolicy`)
  - Process user/group constraints (`ProcessPolicy`)

- **Dynamic, runtime-modifiable configurations** such as:
  - Network access rules (`NetworkPolicyRule`)
  - Supervisor network middlewares (`NetworkMiddlewareConfig`)

> Static fields are immutable after sandbox creation; changing them requires sandbox recreation. Dynamic fields support hot reload by the supervisor.

### Core Commands

| Command                      | Description                                                          |
| ---------------------------- | -------------------------------------------------------------------- |
| `openshell policy get`       | Retrieve current policy revision and status, optionally by version.  |
| `openshell policy set`       | Replace the dynamic parts of the sandbox policy atomically.           |
| `openshell policy list`      | Show the revision history of policy updates for a sandbox.           |
| `openshell policy update`    | Perform incremental merges (add/remove rules) for fine-grained edits.|
| `openshell policy prove`     | Formally verify policies using SMT solver against credentials.       |

Sources: [proto/sandbox.proto:21-36](), [e2e/python/test_sandbox_policy.py:35-44]()

---

## Policy Command Details

### `openshell policy get`

- Retrieves the current known active sandbox policy.
- Can request a specific revision (`--rev` flag) or full YAML output (`--full`).
- The underlying RPC fetches the `PolicyRecord` from persistent storage (`Store`) and returns the policy along with metadata.
- Supports filtering out provider-injected rules to show base user policy only (`--base`).

**Key Functionality:**
- Gateway gRPC handler fetches cache or database records: see `crates/openshell-server/src/grpc/policy.rs` [crates/openshell-policy/src/lib.rs:37-40]().

Sources: [crates/openshell-policy/src/lib.rs:37-40]()

---

### `openshell policy set`

- Pushes a new policy to the running sandbox, replacing its dynamic config.
- Validates no static fields change (`filesystem`, `landlock`, `process`) to maintain sandbox integrity.
- Hot reload is enabled by forwarding the updated network policies and middleware configs to the supervisor.
- Gateway calls policy validation routines to guarantee correctness before applying.

**Key Flows:**

```mermaid
sequenceDiagram
    participant CLI as "openshell policy set"
    participant Gateway as "Gateway Server (openshell-server)"
    participant Store as "Persistence Layer (Store)"
    participant Sandbox as "Sandbox Supervisor"

    CLI->>Gateway: Send `SetSandboxPolicy` gRPC request with new policy
    Gateway->>Gateway: validate_static_fields_unchanged()
    Gateway->>Gateway: merge_policy() & compose_effective_policy()
    Gateway->>Store: Atomic write to PolicyRecord
    Store-->>Gateway: Confirm success with version N
    Gateway-->>CLI: Reply success
    Gateway-->>Sandbox: Notify via WatchSandbox stream
    Sandbox->>Sandbox: Close stale connections and apply new policy version
```

- Hot restart of network policies triggers immediate supervisor enforcement via generation changes [crates/openshell-policy/src/merge.rs:30-45]().

Sources: [crates/openshell-policy/src/merge.rs:30-45](), [proto/sandbox.proto:21-36]()

---

### `openshell policy update`

- Supports incremental policy updates via `PolicyMergeOperation` requests.
- Applies additive or subtractive changes to network rules without replacing the whole policy.
- Implemented with optimistic concurrency and retries on resource version conflicts.
- Uses `merge_policy()` from the `openshell-policy` crate to generate the new effective policy state.

**Retry Loop Pseudocode:**

```mermaid
sequenceDiagram
    participant Gateway as "Gateway Server"

    rect rgb(230,230,230)
    loop Up to MERGE_RETRY_LIMIT times
        Gateway->>Gateway: Fetch current policy version from Store
        Gateway->>Gateway: merge_policy(base=current, change=update)
        alt merge success
            Gateway->>Store: AtomicPolicyRevisionWrite(updated_policy)
            break
        else conflict
            continue
        end
    end
    end
```

- Returns detailed errors on ambiguous rules or validation failures.

Sources: [crates/openshell-policy/src/merge.rs:30-145]()

---

## Policy Revision History (`policy list`)

- Shows the indexed incremental history of all applied policy versions for a sandbox.
- Sources for this data are the `PolicyRecord` entries persisted in the gateway's backing store (e.g., SQLite or Postgres).
- Useful for audit, rollback, and troubleshooting.

Sources: [crates/openshell-policy/src/lib.rs:37-52]()

---

## Settings Channel Commands

Besides policies, OpenShell uses the `settings` command group to manage runtime configuration flags scoped globally or per sandbox. Settings are small key-value pairs controlling optional features such as:

- Enabling OCSF JSON audit export (`ocsf_json_enabled`).
- Toggling agent policy proposals (`agent_policy_proposals_enabled`).
- Configuring approval modes (`proposal_approval_mode`).

Settings follow the same model of scoped storage and polling for updates, with fast asynchronous propagation based on watcher streams. Applying settings requires no sandbox restart.

**Example usage:**

```shell
# Enable OCSF JSON export globally:
openshell settings set --global --key ocsf_json_enabled --value true

# Enable OCSF JSON export for a named sandbox only:
openshell settings set my-sandbox --key ocsf_json_enabled --value true

# Get the current setting value:
openshell settings get my-sandbox --key ocsf_json_enabled
```

Sources: [crates/openshell-core/src/settings.rs:6-139]()

---

## Data Flow and Key Components

### 1. CLI Client

- Issues gRPC calls to the gateway for `policy get/set/list/update` and `settings get/set/list`.
- Serializes/deserializes Protobuf policy and settings messages.
- Users interact via YAML or flags for policy editing and configuration.

### 2. Gateway Server (`openshell-server`)

- Maintains authoritative state for all sandboxes, policies, and settings.
- Validates policies with static checks and OPA integration.
- Stores policies atomically via the `Store` abstraction.
- Sends update notifications to sandbox supervisors via watch streams.
- Applies concurrency control and retries during policy merges.

### 3. Persistence Layer (`Store`)

- Provides atomic operations, revision indexing, and full revision history.
- Backed by SQLite or PostgreSQL databases.
- Maintains a consistent view for policy versions and setting changes.

### 4. Sandbox Supervisor (`openshell-sandbox`)

- Watches for policy and settings change notifications from the gateway.
- On receiving a new policy generation, it closes stale network and L7 inspection connections to enforce the new policy state immediately.
- Applies dynamic policy changes without sandbox restart for network rules and middleware.
- Reports status updates back to the gateway.

Sources: [crates/openshell-policy/src/lib.rs:10-35](), [crates/openshell-core/src/settings.rs:60-139]()

---

## Code Entity Mapping: Policy System

This diagram bridges the high-level natural language policy components to their Rust crate structs and Protobuf message representations.

```mermaid
graph TB
    subgraph Natural_Language["Natural Language Concepts"]
        NL_FS["Filesystem Policy Rules"]
        NL_Land["Landlock Enforcement"]
        NL_Proc["Process Execution Policy"]
        NL_Net["Network Policy Rules"]
        NL_Mid["Network Middleware Configs"]
    end

    subgraph Rust_Entities["Rust: crates/openshell-policy"]
        Rust_PolicyFile["PolicyFile (openshell-policy-schema)"]
        Rust_Filesystem["FilesystemDef"]
        Rust_Landlock["LandlockDef"]
        Rust_Process["ProcessDef"]
        Rust_NetworkRule["NetworkPolicyRuleDef"]
        Rust_Middleware["NetworkMiddlewareConfigDef"]
    end

    subgraph Protobuf["Protobuf: proto/sandbox.proto"]
        Proto_Policy["message SandboxPolicy"]
        Proto_Filesystem["message FilesystemPolicy"]
        Proto_Landlock["message LandlockPolicy"]
        Proto_Process["message ProcessPolicy"]
        Proto_NetworkRule["message NetworkPolicyRule"]
        Proto_Middleware["message NetworkMiddlewareConfig"]
    end

    NL_FS --> Rust_Filesystem
    NL_Land --> Rust_Landlock
    NL_Proc --> Rust_Process
    NL_Net --> Rust_NetworkRule
    NL_Mid --> Rust_Middleware

    Rust_Filesystem --> Proto_Filesystem
    Rust_Landlock --> Proto_Landlock
    Rust_Process --> Proto_Process
    Rust_NetworkRule --> Proto_NetworkRule
    Rust_Middleware --> Proto_Middleware

    Rust_PolicyFile --> Proto_Policy
```

Sources: [crates/openshell-policy/src/lib.rs:60-69](), [proto/sandbox.proto:21-36]()

---

## Dynamic Enforcement and Middleware Flow

Network policies can include dynamic middleware configurations which apply layered inspection, denial, credential injection, or redaction to egress requests. These operate at runtime, supporting multi-stage filtering in defined order.

```mermaid
graph LR
    Binary["Binary Identity (/proc/pid/exe)"] -->|Initiates| Proxy["Sandbox Proxy"]
    Destination["Destination (host:port)"] -->|Target of request| Proxy

    Proxy -->|Policy Evaluation| OPA["OPA Engine (NetworkPolicyRule)"]

    OPA -- "If Admitted" --> Middleware["Middleware Selection\n(NetworkMiddlewareConfig)"]

    Middleware -- "Order 10: Credential Injection" --> CredentialInjection["Credential Injection (NetworkCredentialBinding)"]
    CredentialInjection --> Upstream["Upstream API"]

    OPA -- "If Denied" --> Block["Policy Denied: 403 Forbidden / Connection Reset"]
```

Middleware `order` field determines execution sequence; `include` and `exclude` fields specify host patterns for selective application.

Sources: [proto/sandbox.proto:73-96](), [crates/openshell-supervisor/src/logging.rs:21-67]()

---

## Static vs Dynamic Policy Scopes

| Policy Component          | Immutable? | Scope        | Description                          |
|--------------------------|------------|--------------|------------------------------------|
| FilesystemPolicy         | Yes        | Sandbox-level | Read/write and RO directories       |
| LandlockPolicy           | Yes        | Sandbox-level | Linux Landlock kernel sandboxing    |
| ProcessPolicy            | Yes        | Sandbox-level | User and group to run processes     |
| NetworkPolicyRule        | No         | Sandbox-level | Network endpoint access rules       |
| NetworkMiddlewareConfig  | No         | Sandbox-level | Config for network egress middleware|

Sources: [proto/sandbox.proto:21-36]()

---

## Summary

- Policies have immutable sandbox-scoped static components set at creation.
- Dynamic rules and middleware configs can be safely hot-updated at runtime.
- The Gateway server manages policy persistence, validation, and orchestrates propagation.
- The supervisor watches for changes and applies them immediately to network enforcement layers.
- Settings provide an analogous channel for runtime feature toggles, scoped globally or at sandbox level.

Sources: [crates/openshell-policy/src/lib.rs:4-10](), [crates/openshell-core/src/settings.rs:26-57]()

---

## References and Sources

- [crates/openshell-policy/src/lib.rs:4-69]()
- [crates/openshell-policy/src/merge.rs:30-145]()
- [proto/sandbox.proto:20-96]()
- [e2e/python/test_sandbox_policy.py:35-44]()
- [crates/openshell-core/src/settings.rs:6-139]()
- [crates/openshell-ocsf/src/tracing_layers/jsonl_layer.rs:22-51]()

---

*This page is a LEAF section (4.3) focusing on policy and settings commands, integral to configuring sandbox security and runtime behavior in OpenShell.*

---

# Page: Provider and Profile Commands

# Provider and Profile Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/commands/common.rs](crates/openshell-cli/src/commands/common.rs)
- [crates/openshell-cli/src/commands/mod.rs](crates/openshell-cli/src/commands/mod.rs)
- [crates/openshell-cli/src/commands/provider_readiness.rs](crates/openshell-cli/src/commands/provider_readiness.rs)
- [crates/openshell-cli/src/test_utils.rs](crates/openshell-cli/src/test_utils.rs)
- [crates/openshell-core/src/provider_credentials.rs](crates/openshell-core/src/provider_credentials.rs)
- [crates/openshell-core/src/secrets.rs](crates/openshell-core/src/secrets.rs)
- [docs/how-it-works/providers/overview.mdx](docs/how-it-works/providers/overview.mdx)
- [docs/how-it-works/workspaces.mdx](docs/how-it-works/workspaces.mdx)
- [docs/kubernetes/workspaces.mdx](docs/kubernetes/workspaces.mdx)
- [e2e/python/test_sandbox_providers.py](e2e/python/test_sandbox_providers.py)

</details>



## Purpose and Scope

This page documents the CLI commands related to managing **providers** and **provider profiles** within OpenShell. These commands facilitate creation, listing, deletion, readiness checks, and credential refresh operations for providers and their profiles. Providers represent external service configurations and credentials (e.g., cloud services, LLM providers) stored on the gateway, which sandboxes can reference to inject environment variables and authorize access [docs/how-it-works/providers/overview.mdx:11-14]().

The commands mediate communication between the CLI and gateway server via gRPC requests defined in protobuf files (such as `Provider`, `ProviderProfile`, `CreateProviderRequest`, and `ListProvidersRequest`). This page details the implementation of key commands, their data flow, and how the system manages asynchronous readiness and credential rotation states via components like `ProviderCredentialState` and `ProviderWaitOptions` [crates/openshell-cli/src/commands/provider_readiness.rs:24-42](), [crates/openshell-core/src/provider_credentials.rs:83-85]().

Sources: [crates/openshell-cli/src/commands/provider_readiness.rs:24-42](), [crates/openshell-core/src/provider_credentials.rs:83-85](), [docs/how-it-works/providers/overview.mdx:11-14]()


## Command Categories

### Provider Commands

- **Create a provider (`openshell provider create`)**  
  Creates a new provider record with credentials and configuration [docs/how-it-works/providers/overview.mdx:40-62](). The command supports input formats such as existing environment variables (`--from-existing`), explicit credential flags (`--credential`), or gateway OIDC tokens (`--from-oidc-token`) [docs/how-it-works/providers/overview.mdx:40-78](). The CLI sends a `CreateProviderRequest` to the gateway, which performs validation and persists the provider [e2e/python/test_sandbox_providers.py:83-94]().
- **List providers (`openshell provider list`)**  
  Lists stored providers on the gateway with pagination and output format options. Internally uses the `ListProvidersRequest` RPC.  
- **Delete provider (`openshell provider delete`)**  
  Removes a provider record by ID using `DeleteProviderRequest` [e2e/python/test_sandbox_providers.py:101-109](). Handles error aggregation when deleting multiple providers [docs/how-it-works/providers/overview.mdx:126-134]().  

### Provider Profile Commands

- **Create / Import provider profiles (`openshell provider profile import/create`)**  
  Supports creating or importing provider credential profiles in bulk or individually. Profiles describe credential refresh strategies with various fields and hooks [docs/how-it-works/providers/overview.mdx:141-158](). Uses `ImportProviderProfilesRequest` and `CreateProviderProfileRequest` [e2e/python/test_sandbox_providers.py:142-152]().
- **List provider profiles (`openshell provider profile list`)**  
  Lists known profiles and their diagnostic statuses via `ListProviderProfilesRequest`.  
- **Delete provider profiles (`openshell provider profile delete`)**  
  Deletes one or multiple profiles by ID with `DeleteProviderProfileRequest` [e2e/python/test_sandbox_providers.py:117-125](), [docs/how-it-works/providers/overview.mdx:126-130]().  
- **Lint provider profiles (`openshell provider profile lint`)**  
  Validates and diagnoses profiles for common errors or misconfiguration using `LintProviderProfilesRequest`.  

### Provider Readiness and Credential Refresh

- **Check provider readiness (`openshell provider readiness wait`)**  
  Waits for a provider to become ready after creation or configuration updates using `ProviderWaitOptions` and `wait_for_mutation_statuses` [crates/openshell-cli/src/commands/provider_readiness.rs:24-42, 175-179](). Readiness signals confirm that credentials and configuration have finished propagating and are authorized [docs/how-it-works/providers/overview.mdx:33-34]().
- **Refresh provider credentials (`openshell provider refresh rotate`)**  
  Initiates an active credential refresh/rotation for a provider, managing snapshot revisions via `ProviderCredentialSnapshot` and `ProviderCredentialState` [crates/openshell-core/src/provider_credentials.rs:19-25, 83-85]().

Sources: [crates/openshell-cli/src/commands/provider_readiness.rs:24-42, 175-179](), [crates/openshell-core/src/provider_credentials.rs:19-25, 83-85](), [e2e/python/test_sandbox_providers.py:83-152](), [docs/how-it-works/providers/overview.mdx:33-78, 126-158]()


## Data Model and Key Classes

| Data Entity | Role | Defined/Cited in |
| --- | --- | --- |
| `Provider` | Core message representing a configured provider record including type, credentials, metadata, and attached profiles | `datamodel_pb2.Provider`, `openshell_core::proto` [e2e/python/test_sandbox_providers.py:86-92]() |
| `ProviderProfile` | Defines credential refresh profiles associated with providers; includes strategy, hooks, and diagnostic info | `openshell_core::proto`, `ImportProviderProfiles` [e2e/python/test_sandbox_providers.py:142-152]() |
| `ProviderCredentialState` | Manages runtime credential snapshots, revisions, and static/dynamic bindings inside the supervisor | [crates/openshell-core/src/provider_credentials.rs:83-85]() |
| `ProviderWaitOptions` | Configures CLI timeout, wait behavior, and output formats for provider mutations and readiness checks | [crates/openshell-cli/src/commands/provider_readiness.rs:24-42]() |
| `ProviderMutationExpectation` | Holds expectation context (workspace, provider name, kind) to validate mutation receipts | [crates/openshell-cli/src/commands/provider_readiness.rs:62-74]() |

Sources: [crates/openshell-cli/src/commands/provider_readiness.rs:24-74](), [crates/openshell-core/src/provider_credentials.rs:83-85](), [e2e/python/test_sandbox_providers.py:86-92, 142-152]()


## Provider Command Implementation Details

### Provider Creation Logic

The CLI interacts with the gateway via tonic gRPC clients (`GrpcClient`) [crates/openshell-cli/src/commands/provider_readiness.rs:6]() to execute operations like `CreateProvider` and `ImportProviderProfiles`.

- `provider_create` calls `CreateProviderRequest` with user-supplied parameters (such as `--from-existing`, `--credential`, or `--from-oidc-token`), transmitting workspace scopes and configuration dictionaries [docs/how-it-works/providers/overview.mdx:40-78](), [e2e/python/test_sandbox_providers.py:83-94]().
- For refresh-backed providers, the command waits for the gateway to configure refresh metadata and mint initial access tokens before reporting success [docs/how-it-works/providers/overview.mdx:33-34]().
- `finish_provider_mutation` validates incoming mutation receipts through `validate_mutation_receipts()`, ensuring that `mutation_id`, `workspace`, and `provider` name match expectations before polling readiness statuses [crates/openshell-cli/src/commands/provider_readiness.rs:76-137, 143-173]().

```mermaid
graph TD
  CLI["openshell-cli provider create"] -->|CreateProviderRequest| GRPCClient
  GRPCClient -->|gRPC call| GatewayServer
  GatewayServer -->|validate_provider_fields()| Validation
  GatewayServer -->|persist Provider object| PersistenceStore
  PersistenceStore -->|SQLite/Postgres| DB
  GatewayServer -->|return redacted Provider| GRPCClient
  GRPCClient --> CLI
```
*Figure 1: Provider Creation and Validation Data Flow*

Sources: [crates/openshell-cli/src/commands/provider_readiness.rs:76-173](), [docs/how-it-works/providers/overview.mdx:33-78](), [e2e/python/test_sandbox_providers.py:83-94]()

### Listing Providers

CLI calls `ListProvidersRequest` against the gateway to retrieve paginated provider lists.
- Results are rendered as tables, JSON, or YAML depending on command-line flags validated by `ProviderWaitOptions::validate` [crates/openshell-cli/src/commands/provider_readiness.rs:45-53]().
- Pagination uses tokens to iterate over large sets of workspace-scoped providers.

### Provider Profile Management

Profile commands support importing, linting, listing, and deleting profiles.
- Bulk import utilizes `ImportProviderProfilesRequest`, passing a list of `ProviderProfileImportItem` structs bound to a workspace selector [e2e/python/test_sandbox_providers.py:142-152]().
- Deletion operations (`DeleteProviderProfile`) gracefully handle `NOT_FOUND` RPC errors when clearing out test fixtures or obsolete profiles [e2e/python/test_sandbox_providers.py:117-130]().

### Provider Readiness and Credential Rotation

Readiness checks are driven by `wait_for_mutation_statuses` and `wait_for_provider_status_until`, enforcing strict deadlines across concurrent polling workers [crates/openshell-cli/src/commands/provider_readiness.rs:139-185](), [crates/openshell-sdk/src/provider_readiness.rs:15-16]().
- `ProviderCredentialState` maintains local credential snapshots (`ProviderCredentialSnapshot`), installation identifiers, and revision counters to ensure that stale credentials cannot be silently published [crates/openshell-core/src/provider_credentials.rs:19-25, 57-60, 83-85]().

Sources: [crates/openshell-cli/src/commands/provider_readiness.rs:45-53, 139-185](), [crates/openshell-core/src/provider_credentials.rs:19-60, 83-85](), [e2e/python/test_sandbox_providers.py:117-152]()


## Command Flow Diagram

**Provider Creation and Readiness Polling Flow**

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "openshell-cli"
    participant Client as "GrpcClient"
    participant Gateway as "Gateway Server"
    participant Readiness as "wait_for_mutation_statuses"

    User->>CLI: "openshell provider create --name aws --type aws --wait"
    CLI->>Client: CreateProviderRequest
    Client->>Gateway: CreateProvider(CreateProviderRequest)
    Gateway-->>Client: ProviderMutationReceipts
    Client->>Readiness: finish_provider_mutation()
    Readiness->>Client: GetProviderStatusRequest (Polling)
    Client->>Gateway: GetProviderStatus
    Gateway-->>Client: ProviderReadinessStatus
    Readiness-->>CLI: Readiness Complete / Timeout
    CLI->>User: Display Mutation Result & Status
```
*Figure 2: Sequence of Provider Creation and Asynchronous Readiness Polling*

Sources: [crates/openshell-cli/src/commands/provider_readiness.rs:143-185](), [e2e/python/test_sandbox_providers.py:83-94]()


## Provider and Profile Command-Namespace to Code Entity Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    CLI["openshell CLI"]
    ProvCreate["Provider Create / Attach"]
    ProfImport["Profile Import"]
    ReadinessWait["Readiness Wait & Refresh"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    ProviderCmd["openshell-cli/src/commands/provider.rs"]
    ReadinessMod["openshell-cli/src/commands/provider_readiness.rs"]
    SdkReadiness["openshell_sdk::provider_readiness"]
    CoreState["openshell_core::provider_credentials::ProviderCredentialState"]
    SecretRes["openshell_core::secrets::SecretResolver"]
    end

    CLI --> ProviderCmd
    ProvCreate --> ProviderCmd
    ProfImport --> ProviderCmd
    ReadinessWait --> ReadinessMod
    ReadinessMod --> SdkReadiness
    ReadinessMod --> CoreState
    CoreState --> SecretRes
```
*Figure 3: Bridging Natural Language Operations to Rust Code Entities in Openshell*

Sources: [crates/openshell-cli/src/commands/provider_readiness.rs:1-185](), [crates/openshell-core/src/provider_credentials.rs:83-3335](), [crates/openshell-core/src/secrets.rs:180-2635]()


# Summary

The **Provider and Profile Commands** group offers a robust interface for managing external service credentials, tokens, and configurations in OpenShell via the CLI and gRPC gateway API. The implementation leverages sophisticated validation, mutation receipt verification (`validate_mutation_receipts`), asynchronous readiness polling (`finish_provider_mutation`), and snapshot-based credential lifecycle tracking (`ProviderCredentialState`) to ensure secure and reliable secret propagation into runtime sandboxes [crates/openshell-cli/src/commands/provider_readiness.rs:76-173](), [crates/openshell-core/src/provider_credentials.rs:19-85]().

Sources: [crates/openshell-cli/src/commands/provider_readiness.rs:76-173](), [crates/openshell-core/src/provider_credentials.rs:19-85]()

---

# Page: Diagnostics and Doctor Commands

# Diagnostics and Doctor Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/main.rs](crates/openshell-cli/src/main.rs)
- [crates/openshell-cli/src/run.rs](crates/openshell-cli/src/run.rs)
- [crates/openshell-cli/tests/ensure_providers_integration.rs](crates/openshell-cli/tests/ensure_providers_integration.rs)
- [crates/openshell-cli/tests/mtls_integration.rs](crates/openshell-cli/tests/mtls_integration.rs)
- [crates/openshell-cli/tests/provider_commands_integration.rs](crates/openshell-cli/tests/provider_commands_integration.rs)
- [crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs](crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs)
- [crates/openshell-cli/tests/sandbox_name_fallback_integration.rs](crates/openshell-cli/tests/sandbox_name_fallback_integration.rs)
- [crates/openshell-server/src/grpc/mod.rs](crates/openshell-server/src/grpc/mod.rs)
- [crates/openshell-server/src/grpc/policy.rs](crates/openshell-server/src/grpc/policy.rs)
- [crates/openshell-server/src/grpc/provider.rs](crates/openshell-server/src/grpc/provider.rs)
- [crates/openshell-server/src/grpc/sandbox.rs](crates/openshell-server/src/grpc/sandbox.rs)
- [crates/openshell-server/src/storage_proto.rs](crates/openshell-server/src/storage_proto.rs)
- [crates/openshell-server/tests/common/mod.rs](crates/openshell-server/tests/common/mod.rs)
- [crates/openshell-server/tests/supervisor_relay_integration.rs](crates/openshell-server/tests/supervisor_relay_integration.rs)
- [crates/openshell-supervisor-network/src/l7/middleware.rs](crates/openshell-supervisor-network/src/l7/middleware.rs)
- [crates/openshell-supervisor-network/src/l7/token_grant_injection.rs](crates/openshell-supervisor-network/src/l7/token_grant_injection.rs)
- [docs/how-it-works/sandboxes/overview.mdx](docs/how-it-works/sandboxes/overview.mdx)
- [docs/observability/accessing-logs.mdx](docs/observability/accessing-logs.mdx)
- [docs/observability/logging.mdx](docs/observability/logging.mdx)
- [docs/observability/ocsf-json-export.mdx](docs/observability/ocsf-json-export.mdx)
- [docs/security/best-practices.mdx](docs/security/best-practices.mdx)
- [docs/tutorials/first-network-policy.mdx](docs/tutorials/first-network-policy.mdx)
- [docs/tutorials/github-push-access.mdx](docs/tutorials/github-push-access.mdx)
- [proto/openshell.proto](proto/openshell.proto)
- [sdk/go/proto/openshellv1/openshell.pb.go](sdk/go/proto/openshellv1/openshell.pb.go)
- [skills/openshell-cli/SKILL.md](skills/openshell-cli/SKILL.md)

</details>



This page documents the diagnostic commands available in the `openshell` CLI under the `doctor` command group (alias: `dr`). These commands enable troubleshooting and runtime inspection of OpenShell gateways and their compute platforms. They are crucial for validating deployment prerequisites, retrieving logs, executing commands inside gateway containers, and generating AI-assisted diagnostic prompts.

These commands integrate closely with gateway metadata, transport security settings, and deployment modes. They abstract over runtime implementations such as Docker, Podman, Kubernetes, VM, or external compute drivers, and support remote gateways via SSH tunnels.

---

## Command Overview

The `doctor` command group provides focused diagnostic and troubleshooting helpers:

| Command | Alias | Description | Typical Usage |
|---|---|---|---|
| `doctor check` | - | Verify Docker runtime readiness and config | Pre-flight check for Docker runtime availability |
| `doctor logs` | - | Fetch or stream gateway container logs | Examine gateway startup or runtime logs |
| `doctor exec` | - | Run arbitrary commands inside gateway container | Inspect cluster state, invoke `kubectl` in k3s-in-docker deployments |
| `doctor llm.txt` | - | Output diagnostic prompt suitable for LLM agents | Provide rich context for AI-powered troubleshooting |

**Automatic context resolution**: All doctor commands resolve the active gateway configuration (`GatewayMetadata`) and adapt to the deployment environment. They leverage stored metadata, TLS config, and CLI flags or environment variables [crates/openshell-cli/src/run.rs:45-47]().

Sources: `crates/openshell-cli/src/run.rs:45-47](), [crates/openshell-cli/src/main.rs:79-127()`

---

## Command Details and Implementation

### doctor check

The `doctor check` command validates the presence, connectivity, and responsiveness of a container runtime. It is intended as a deployment prerequisite verification step.

- Attempts to connect to the runtime socket or endpoint.
- Queries version and status information.
- Reports issues such as missing runtime components, inaccessible sockets, or permission errors.
- Provides actionable remediation messages for common failure causes.

Example usage:

```bash
openshell doctor check
```

This command is implemented by invoking runtime probing logic inside the CLI that detects and interacts with Docker/Podman or other container runtimes as configured [crates/openshell-cli/src/main.rs:79-127]().

Sources: `crates/openshell-cli/src/main.rs:79-127()`

---

### doctor logs

Fetches and streams logs from the gateway container, abstracting over the underlying container runtime or remote environment.

Capabilities:
- Retrieve last $N$ lines or full logs.
- Tail logs in real time.
- Supports logs from native deployments (Docker, Podman) and extensions.
- When remote gateway metadata specifies an SSH connection, tunnels the logs command over an SSH session to the gateway host.

Example usage:

```bash
# Fetch the last 100 lines of logs
openshell doctor logs --lines 100

# Tail logs live
openshell doctor logs --tail
```

Implementation notes:
- Resolves active gateway metadata for container ID and runtime [crates/openshell-cli/src/main.rs:115-127]().
- Uses the runtime API or SSH to execute log fetch commands.
- Streams logs to CLI stdout or processes them for further consumption [crates/openshell-cli/src/run.rs:43-48]().

Sources: `crates/openshell-cli/src/main.rs:115-127()`, `crates/openshell-cli/src/run.rs:43-48()`

---

### doctor exec

Runs arbitrary commands inside the gateway container environment.

Typical use cases:
- Executing `kubectl` commands inside a k3s-in-docker gateway deployment without requiring `kubectl` to be installed locally.
- Running diagnostic commands or scripts to inspect gateway internals, cluster state, and resource availability.

Example usage:

```bash
# Check Kubernetes readiness endpoint
openshell doctor exec -- kubectl get --raw=/readyz

# List pods in all namespaces inside gateway
openshell doctor exec -- kubectl get pods -A
```

The CLI determines the gateway container, selects the appropriate runtime `exec` interface, and issues the command, propagating exit codes back to the user. This command supports remote gateways by connecting via SSH if required [crates/openshell-cli/src/run.rs:73-78]().

Sources: `crates/openshell-cli/src/run.rs:73-78()`

---

### doctor llm.txt

Outputs a large, structured diagnostic prompt formatted for input into AI language models (LLMs). This prompt consolidates:

- Gateway topology and architecture overview.
- Known common failure points and troubleshooting heuristics.
- Logs and configuration context extract.
- Guidance on debugging steps and command usage.

Use case:

```bash
openshell doctor llm.txt > diagnostic_prompt.md
```

This provides AI-assisted diagnostics via external skill agents or chatbots. The generation logic collects runtime status and telemetry context from the gateway to populate a comprehensive Markdown document designed for LLM consumption.

Sources: `crates/openshell-cli/src/main.rs:79-127()`

---

## Internals and Data Flow

The doctor commands operate through a sequence of context resolution, authentication, and runtime execution phases. Below is a detailed data flow and control path bridging user intent ("Natural Language Space") to underlying code entities ("Code Entity Space").

### Doctor Command Execution Flow

```mermaid
graph TB
    CLI["User CLI: openshell doctor <subcommand>"] --> CLIRun["openshell_cli::run (crates/openshell-cli/src/run.rs)"]
    CLIRun --> GatewayResolve["Gateway context resolution (openshell_cli::main)"]
    GatewayResolve --> GateMeta["GatewayMetadata struct (openshell_bootstrap)"]
    GateMeta --> TLSConfig["TlsOptions struct (crates/openshell-cli/src/tls.rs)"]
    GateMeta --> AuthState["GatewayAuthenticationState"]

    subgraph "Command Dispatch and Runtime Interaction"
        AuthState --> GatewayCommands["gateway_* commands (crates/openshell-cli/src/commands/gateway.rs)"]
        GatewayCommands --> GrpcClient["grpc_client() (crates/openshell-cli/src/tls.rs)"]
        GatewayCommands --> RuntimeBackend["Runtime backend (unix socket, SSH)"]
    end

    subgraph "Backend Runtime"
        RuntimeBackend --> ContainerExec["Runtime exec API (Docker/Podman/K8s/VM)"]
        RuntimeBackend --> ContainerLogs["Runtime logs API"]
        RuntimeBackend --> SSHTunnel["SSH Tunnel for remote gateways"]
    end

    ContainerExec --> GatewayContainer["Gateway container environment"]
    ContainerLogs --> GatewayContainer

    GatewayContainer --> SandboxSupervisor["Supervisor and Compute Driver processes"]
```

Sources: `crates/openshell-cli/src/run.rs:39-42()`, `crates/openshell-cli/src/main.rs:79-127()`

### Diagnostic Workflow for Doctor Commands

```mermaid
graph TD
    UserIntent["User issues diagnostic command"] --> CLIResolve["CLI resolves active gateway & TLS config"]
    CLIResolve --> RunDiag["Invokes doctor subcommand implementation"]
    
    RunDiag --> CheckDocker["doctor check verifies Docker socket"]
    RunDiag --> FetchLogs["doctor logs fetches logs via runtime API or SSH"]
    RunDiag --> RunExec["doctor exec runs commands in container or VM"]
    RunDiag --> GenerateLLM["doctor llm.txt outputs AI diagnostic prompt"]

    subgraph CodeEntities
        CLIRun["openshell_cli::run"]
        GatewayCmd["openshell_cli::commands::gateway"]
        GrpcClient["openshell_cli::tls::grpc_client"]
        SSHHandler["openshell_bootstrap SSH helper"]
        RuntimeExec["Container runtime exec interface"]
        RuntimeLogs["Container runtime logs interface"]
    end

    CLIResolve -.-> CLIRun
    RunDiag -.-> GatewayCmd
    FetchLogs -.-> RuntimeLogs
    RunExec -.-> RuntimeExec
    FetchLogs -.-> SSHHandler
    RunExec -.-> SSHHandler
```

Sources: `crates/openshell-cli/src/run.rs:40-42()`, `crates/openshell-cli/src/main.rs:79-127()`

---

## Common Failure Patterns and Diagnostics

Doctor commands help identify and remediate typical cluster and runtime problems:

| Failure Pattern | Root Cause | Doctor Command Usage | Recovery Hint |
|---|---|---|---|
| `No active gateway` | No gateway is selected or registered | `openshell gateway select <name>`; `doctor check` | Register or select the gateway for CLI context |
| `Connection refused` | Gateway process down or unreachable | `doctor logs`, `doctor exec` | Start gateway service or check network tunnel |
| `TLS/certificate errors` | Certificate trust chain or TLS config mismatch | `doctor logs` to inspect gateway startup logs | Validate mTLS cert files and config correctness |
| `Unauthorized / Unauthenticated` | Outdated or missing edge/OIDC tokens | `gateway login <name>` then retry commands | Renew stored gateway credentials |
| Missing or inaccessible Docker runtime | Docker daemon not running or socket not accessible | `doctor check` | Start Docker service and verify socket path |
| Kubernetes deployment failures | Helm release or pod scheduling issues | `doctor logs`, `doctor exec -- kubectl get events` | Inspect Kubernetes manifests and runtime logs |

Sources: `crates/openshell-cli/src/main.rs:107-127()`, `docs/security/best-practices.mdx:1-35()`

---

## Summary

The doctor command group offers a unified, flexible interface to diagnose gateway and sandbox deployment issues:

- Pre-flight runtime checks (`doctor check`).
- Access to live gateway container logs (`doctor logs`).
- Execution of diagnostic commands inside gateways (`doctor exec`).
- AI prompt generation for advanced agent-assisted troubleshooting (`doctor llm.txt`).

These commands rely on gateway metadata resolution and secure communication channels supporting both local and remote gateways.

Sources: `crates/openshell-cli/src/main.rs:79-127()`

---

# Page: Terminal UI (openshell term)

# Terminal UI (openshell term)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/tui-development/SKILL.md](.agents/skills/tui-development/SKILL.md)
- [crates/openshell-cli/src/ssh.rs](crates/openshell-cli/src/ssh.rs)
- [crates/openshell-core/src/forward.rs](crates/openshell-core/src/forward.rs)
- [crates/openshell-tui/src/app.rs](crates/openshell-tui/src/app.rs)
- [crates/openshell-tui/src/lib.rs](crates/openshell-tui/src/lib.rs)
- [crates/openshell-tui/src/ui/create_provider.rs](crates/openshell-tui/src/ui/create_provider.rs)
- [crates/openshell-tui/src/ui/create_sandbox.rs](crates/openshell-tui/src/ui/create_sandbox.rs)
- [crates/openshell-tui/src/ui/dashboard.rs](crates/openshell-tui/src/ui/dashboard.rs)
- [crates/openshell-tui/src/ui/global_settings.rs](crates/openshell-tui/src/ui/global_settings.rs)
- [crates/openshell-tui/src/ui/mod.rs](crates/openshell-tui/src/ui/mod.rs)
- [crates/openshell-tui/src/ui/providers.rs](crates/openshell-tui/src/ui/providers.rs)
- [crates/openshell-tui/src/ui/sandbox_detail.rs](crates/openshell-tui/src/ui/sandbox_detail.rs)
- [crates/openshell-tui/src/ui/sandbox_draft.rs](crates/openshell-tui/src/ui/sandbox_draft.rs)
- [crates/openshell-tui/src/ui/sandbox_settings.rs](crates/openshell-tui/src/ui/sandbox_settings.rs)

</details>



## Purpose and Scope

The `openshell term` command launches an interactive terminal user interface (TUI) client for the OpenShell platform, offering a live, keyboard-driven dashboard to monitor gateways, manage sandboxes, inspect logs, and handle provider credentials. This TUI enhances user experience by exposing cluster state and policy management without resorting to repeated CLI commands.

Implemented in the `crates/openshell-tui/` crate, the UI leverages the Rust-based `ratatui` library for rendering terminal graphics and `crossterm` for terminal event handling and input capture [crates/openshell-tui/src/lib.rs:1-58](), [.agents/skills/tui-development/SKILL.md:12-25]().

**Sources:** [crates/openshell-tui/src/lib.rs:1-58](), [.agents/skills/tui-development/SKILL.md:12-25]()

---

## Architecture Overview

The TUI runs as an async client application connecting to the configured OpenShell Gateway service via gRPC. It maintains rich internal state (`App`) including UI screen, focused panels, cached data (gateways, providers, sandboxes, logs), and controls the UI rendering loop.

The main event loop is orchestrated in `run()` (in `crates/openshell-tui/src/lib.rs`), which configures the terminal, spawns asynchronous data fetching tasks, and processes input and periodic timers through the `EventHandler` [crates/openshell-tui/src/lib.rs:94-182]().

### Core Components

| Concept                | Code Entity                                  | Purpose                                         |
|------------------------|----------------------------------------------|------------------------------------------------|
| Terminal App Entry     | `run()` in `crates/openshell-tui/src/lib.rs`                  | Async main loop initializing terminal UI and event loop |
| Global UI State       | `App` struct in `crates/openshell-tui/src/app.rs`                       | Central in-memory UI state, including focus, cached data, and pending operations |
| Event Handling        | `EventHandler` struct in `crates/openshell-tui/src/event.rs`           | Async input and timer event dispatch            |
| Terminal Rendering    | `ui::draw()` in `crates/openshell-tui/src/ui/mod.rs`                    | Composes screen layout and calls screen-specific draw functions |
| Theming               | `Theme` struct in `crates/openshell-tui/src/theme.rs`                   | Defines adaptive light/dark color palettes      |
| gRPC Client           | `OpenShellClient` from `openshell-core`| Communicates with the gateway for command and data fetch |
| Clipboard handling    | `crates/openshell-tui/src/clipboard.rs`                                 | Supports OSC 52 terminal clipboard integration  |

### Data Flow Summary

- `run()` initializes the gRPC client and `App`, configures terminal modes [crates/openshell-tui/src/lib.rs:94-122]().
- The `EventHandler` asynchronously yields keyboard input, background refresh ticks, and gRPC response events [crates/openshell-tui/src/lib.rs:136-138]().
- User input triggers state mutations in `App` [crates/openshell-tui/src/lib.rs:138]().
- Background refresh workers poll gateway APIs to update gateway lists, sandboxes, providers, settings, and logs, updating `App` [crates/openshell-tui/src/lib.rs:126-130]().
- The UI redraw timer triggers `ui::draw()` which renders using the current `App` state and the `Theme` [crates/openshell-tui/src/lib.rs:132-134]().
- Keybindings invoke asynchronous operations such as creating providers, deleting sandboxes, or fetching logs [crates/openshell-tui/src/lib.rs:140-182]().

### Diagram: Natural Language Space to Code Entity Space (TUI Architecture & Event Loop)

This diagram maps system architectural concepts directly to their underlying Rust symbols, file locations, and modules within the `openshell-tui` crate.

```mermaid
graph TB
    subgraph "Natural Language Space: TUI Architecture"
        Entry["Terminal Startup & Main Loop"]
        State["Application State Manager"]
        Event["Event Dispatcher"]
        Renderer["Terminal Graphics Engine"]
    end

    subgraph "Code Entity Space: crates/openshell-tui/"
        RunFn["pub async fn run() \n [crates/openshell-tui/src/lib.rs:94-182]"]
        AppStruct["pub struct App \n [crates/openshell-tui/src/app.rs:24-60]"]
        EventHandlerStruct["struct EventHandler \n [crates/openshell-tui/src/event.rs:10-50]"]
        DrawFn["pub fn draw() \n [crates/openshell-tui/src/ui/mod.rs:26-67]"]
    end

    Entry --> RunFn
    State --> AppStruct
    Event --> EventHandlerStruct
    Renderer --> DrawFn

    RunFn --> AppStruct
    RunFn --> EventHandlerStruct
    EventHandlerStruct --> AppStruct
    AppStruct --> DrawFn
```

**Sources:** [crates/openshell-tui/src/lib.rs:87-182](), [crates/openshell-tui/src/app.rs:1-53](), [crates/openshell-tui/src/ui/mod.rs:10-67](), [crates/openshell-tui/src/event.rs:10-80](), [.agents/skills/tui-development/SKILL.md:27-44]()

---

## Screens and Focus Model

### Screens (`Screen` enum)

The TUI supports three main full-screen layouts represented by the `Screen` enum in `crates/openshell-tui/src/app.rs` [crates/openshell-tui/src/app.rs:24-33]():

| Screen      | Description                                            | UI Modules                           |
|-------------|--------------------------------------------------------|------------------------------------|
| `Splash`    | Initial splash screen shown at startup, auto-dismissed | `crates/openshell-tui/src/ui/splash.rs`                     |
| `Dashboard` | Lists gateways, provider credentials, global settings, and sandboxes in a structured layout | `crates/openshell-tui/src/ui/dashboard.rs`                   |
| `Sandbox`   | Single sandbox detailed view with metadata, policy, settings, logs, and network draft rules | `crates/openshell-tui/src/ui/sandbox_detail.rs`, `crates/openshell-tui/src/ui/sandbox_policy.rs`, `crates/openshell-tui/src/ui/sandbox_settings.rs`, `crates/openshell-tui/src/ui/sandbox_logs.rs`, `crates/openshell-tui/src/ui/sandbox_draft.rs` |

### Focus (`Focus` enum)

The `Focus` enum tracks which UI panel currently accepts input [crates/openshell-tui/src/app.rs:41-53]():

| Focus             | Screen     | Meaning                                       |
|-------------------|------------|-----------------------------------------------|
| `Gateways`        | Dashboard  | Gateway list focused                          |
| `Providers`       | Dashboard  | Provider or Global Settings focus (tabbed)  |
| `Sandboxes`       | Dashboard  | Sandbox table focused                         |
| `SandboxPolicy`   | Sandbox    | Bottom pane focused on policy or settings tab|
| `SandboxLogs`     | Sandbox    | Log viewer pane focused                       |
| `SandboxDraft`    | Sandbox    | Network draft policy recommendations list    |

### Tab Enums

Two enums switch between sub-views inside focused panes:

| Tab Enum          | Options                           | Description                                      |
|-------------------|---------------------------------|------------------------------------------------|
| `MiddlePaneTab`   | `Providers` / `GlobalSettings`  | Dashboard middle pane toggles                  |
| `SandboxPolicyTab`| `Policy` / `Settings`            | Sandbox bottom pane toggles                      |

### Diagram: Natural Language Space to Code Entity Space (Screen Dispatch & Rendering)

```mermaid
graph TB
    subgraph "Natural Language Space: Layout & Screens"
        RootDraw["Root UI Drawer"]
        DashScreen["Dashboard Layout"]
        SandboxScreen["Sandbox Layout"]
    end

    subgraph "Code Entity Space: crates/openshell-tui/src/ui/"
        DrawMod["pub fn draw() \n [crates/openshell-tui/src/ui/mod.rs:26-67]"]
        DashMod["dashboard::draw() \n [crates/openshell-tui/src/ui/dashboard.rs]"]
        SandboxDetailMod["sandbox_detail::draw() \n [crates/openshell-tui/src/ui/sandbox_detail.rs:62-244]"]
        SandboxLogsMod["sandbox_logs::draw() \n [crates/openshell-tui/src/ui/sandbox_logs.rs:17-175]"]
        SandboxDraftMod["sandbox_draft::draw() \n [crates/openshell-tui/src/ui/sandbox_draft.rs:17-175]"]
        SandboxSettingsMod["sandbox_settings::draw() \n [crates/openshell-tui/src/ui/sandbox_settings.rs:12-102]"]
    end

    RootDraw --> DrawMod
    DrawMod --> DashScreen
    DrawMod --> SandboxScreen
    DashScreen --> DashMod
    SandboxScreen --> SandboxDetailMod
    SandboxScreen --> SandboxLogsMod
    SandboxScreen --> SandboxDraftMod
    SandboxScreen --> SandboxSettingsMod
```

**Sources:** [crates/openshell-tui/src/app.rs:20-53](), [crates/openshell-tui/src/ui/mod.rs:26-67](), [.agents/skills/tui-development/SKILL.md:61-130]()

---

## Async Data Flow

### Data Fetching and Refresh

The TUI performs live data fetching asynchronously over gRPC:

- On startup, `run()` triggers initial gateway list refresh and health check [crates/openshell-tui/src/lib.rs:126-130]().
- Periodic refreshes of sandboxes, providers, workspace info, and global settings occur by timers firing events in `EventHandler` [crates/openshell-tui/src/lib.rs:124]().
- Background tasks are spawned for CRUD operations on providers, sandboxes, settings, and log fetching [crates/openshell-tui/src/lib.rs:140-182]().
- Sandbox log streaming uses gRPC streams to push logs live into the UI [crates/openshell-tui/src/lib.rs:145]().
- Draft policy approval executes asynchronously and updates sandbox policies in the backend [crates/openshell-tui/src/lib.rs:131-182]().

### Data Model Highlights

- `App` maintains versioned caches of gateways, providers, sandboxes, global & sandbox settings, and draft chunks [crates/openshell-tui/src/app.rs:40-220]().
- Log lines are stored with detailed metadata for structured rendering in `LogLine` structs [crates/openshell-tui/src/app.rs:59-68]().
- Settings are typed and display smart formatting, distinguishing global vs sandbox scope [crates/openshell-tui/src/app.rs:119-217]().

**Sources:** [crates/openshell-tui/src/lib.rs:100-183](), [crates/openshell-tui/src/app.rs:38-74](), [crates/openshell-tui/src/event.rs:10-61](), [.agents/skills/tui-development/SKILL.md:139-164]()

---

## Theming and Visual Design

The UI supports adaptive theming based on terminal background color detection or explicit user override [crates/openshell-tui/src/theme.rs](), [crates/openshell-tui/src/lib.rs:105]().

- Themes define colors and styles for titles, focus indicators, status text, borders, logs, and interactive elements.
- Auto-detection uses OSC 11 terminal sequences to probe background color before entering raw mode [crates/openshell-tui/src/lib.rs:105]().
- Users can explicitly select `Dark`, `Light` or `Auto` color scheme via CLI flags or environment variable `OPENSHELL_THEME`.

**Sources:** [crates/openshell-tui/src/lib.rs:100-106](), [crates/openshell-tui/src/theme.rs:1-50]()

---

## Clipboard Support

The TUI allows copying text to the system clipboard using the OSC 52 terminal control sequence encoded in base64 [crates/openshell-tui/src/clipboard.rs:1-28]().

- Clipboard writes are used primarily for log detail and sandbox draft views to facilitate copy-paste from the terminal.
- Implemented as a utility called by the UI render or keybindings with proper terminal escape codes.

**Sources:** [crates/openshell-tui/src/clipboard.rs:1-28]()

---

## Keybindings

The TUI is designed around efficient keyboard navigation and command entry with two key input modes (`InputMode` in `crates/openshell-tui/src/app.rs`) [crates/openshell-tui/src/app.rs:36-39]().

### Global and Screen-wide Bindings

| Key        | Action                                      | Context/Screen                 |
|------------|---------------------------------------------|-------------------------------|
| `1`        | Switch to Dashboard screen                   | Global                        |
| `2`        | Switch to Sandboxes screen                   | Global                        |
| `j`/`k`    | Move selection cursor up/down                | Lists or Tables               |
| `Tab`      | Cycle focus area or tab                       | Dashboard/Sandbox screens     |
| `Enter`    | Select item, open detail, or start editing   | Selection in lists or text fields |
| `d`        | Delete selected item or unset setting        | Selection                    |
| `c`        | Open create modal (e.g. provider, sandbox)   | Dashboard                    |
| `f`        | Toggle log autoscroll (follow mode)          | Log viewer                   |
| `h/l`      | Switch tabs in middle dashboard/ sandbox settings pane | Depends on pane                 |
| `a`        | Approve selected draft network rule          | Drafts pane                  |
| `Esc`      | Cancel modal, close popup, or cancel input   | Modal overlays              |
| `q`        | Quit application                              | Global                      |

**Sources:** [crates/openshell-tui/src/app.rs:35-53](), [crates/openshell-tui/src/ui/mod.rs:178-188](), [.agents/skills/tui-development/SKILL.md:85-105]()

---

# Page: Gateway Architecture & Deployment

# Gateway Architecture & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/config.rs](crates/openshell-core/src/config.rs)
- [crates/openshell-gateway/src/lib.rs](crates/openshell-gateway/src/lib.rs)
- [crates/openshell-server/src/cli.rs](crates/openshell-server/src/cli.rs)
- [crates/openshell-server/src/compute/mod.rs](crates/openshell-server/src/compute/mod.rs)
- [crates/openshell-server/src/config_file.rs](crates/openshell-server/src/config_file.rs)
- [crates/openshell-server/src/lib.rs](crates/openshell-server/src/lib.rs)
- [docs/how-it-works/gateways/configuration.mdx](docs/how-it-works/gateways/configuration.mdx)
- [skills/debug-openshell-cluster/SKILL.md](skills/debug-openshell-cluster/SKILL.md)

</details>



This page provides a high-level overview of the OpenShell Gateway architecture and deployment targets, describing the gateway server runtime, configuration management, TLS/PKI infrastructure, authentication mechanisms, and supported compute backends. For detailed technical documentation, each key topic is linked to specialized child pages.

The gateway is the central control plane of OpenShell. It exposes gRPC and HTTP APIs for CLI, SDK, and supervisor clients, coordinates sandbox lifecycle via pluggable compute drivers (e.g., Docker, Kubernetes), manages persistent state, and enforces security policies. It also implements TLS and authentication to protect all communications. Gateway deployment targets range from local workstation binaries and containers to Kubernetes clusters managed by Helm.

---

## Gateway Server Runtime

The gateway server is implemented primarily in the `openshell-server` crate, which bundles a multiprotocol server exposing gRPC services and HTTP endpoints on a single multiplexed TCP listener [crates/openshell-server/src/lib.rs:3-50](). The default binding port is `DEFAULT_SERVER_PORT` (`17670`) [crates/openshell-core/src/config.rs:25-27](). In addition to the main API, the gateway serves designated endpoints for health checking (`/healthz`, `/readyz`) and Prometheus metrics (`/metrics`). These may be bound on separate ports from the main service.

The runtime initializes a persistence `Store` supporting SQLite or Postgres backends, an in-memory sandbox index cache, and a composite authenticator chain to validate client connections using mTLS, OIDC tokens, or local JWTs. Support for multiple compiled-in compute drivers is provided via a registry, and runtime driver selection is configured per deployment or autodetected from environment cues [crates/openshell-server/src/lib.rs:16-48](), [crates/openshell-core/src/config.rs:158-191]().

The CLI executable entrypoint parses flags and environment variables via `run_server()` or `Cli` structs, constructs a comprehensive runtime configuration, and then invokes the main server loop [crates/openshell-server/src/cli.rs:20-170](). TLS listeners use certificates specified on startup or managed via deployed PKI tooling. Graceful shutdown and peer relay for multi-replica clusters are handled internally.

For deep-dive details, see [Gateway Runtime and Startup](#5.1).

### Gateway Server Architecture Diagram

```mermaid
graph TB
    subgraph "UserSpace"
        CLI["openshell CLI"]
        SDK["Python/TypeScript/Go SDK"]
    end
    
    subgraph Gateway["openshell-server Gateway Server<br/>(crates/openshell-server/src/lib.rs)"]
        SERVICE["OpenShellService (gRPC + HTTP multiplex)"]
        STORE["persistence::Store<br/>(SQLite/Postgres)"]
        AUTH["AuthenticatorChain<br/>(mTLS, OIDC, JWT)"]
        POLICY["policy_store::PolicyStore"]
        INDEX["sandbox_index::SandboxIndex (cache)"]
    end
    
    subgraph ComputeRuntime["Compute Drivers & Runtime"]
        DOCKER["DockerComputeDriver"]
        PODMAN["PodmanComputeDriver"]
        K8S["KubernetesComputeDriver"]
        VM["VmComputeDriver"]
        MXC["MxcComputeDriver (Windows)"]
    end

    subgraph Infrastructure
        DOCKER_DAEMON["Docker Engine"]
        K8S_CLUSTER["Kubernetes cluster & Helm"]
        LIBKRUN["libkrun MicroVM"]
        WINDOWS_MXC["Windows MS Execution Containers"]
    end
    
    CLI -->|gRPC + mTLS| SERVICE
    SDK -->|gRPC + mTLS| SERVICE
    
    SERVICE --> STORE
    SERVICE --> AUTH
    SERVICE --> POLICY
    SERVICE --> INDEX
    
    SERVICE --> DOCKER
    SERVICE --> PODMAN
    SERVICE --> K8S
    SERVICE --> VM
    SERVICE --> MXC
    
    DOCKER --> DOCKER_DAEMON
    K8S --> K8S_CLUSTER
    VM --> LIBKRUN
    MXC --> WINDOWS_MXC
```

**Sources:**  
[crates/openshell-server/src/lib.rs:4-50](), [crates/openshell-server/src/cli.rs:20-170](), [crates/openshell-core/src/config.rs:25-27]()

---

## Gateway Configuration

The gateway is highly configurable using a layered approach:

- Configuration file (`gateway.toml` format),
- Environment variables (prefixed with `OPENSHELL_`),
- CLI flags.

This precedence ordering ensures flexible deployments and smooth overrides: CLI flags take precedence over environment variables, which override the on-disk config file, which in turn falls back to built-in defaults [docs/how-it-works/gateways/configuration.mdx:10-25]().

The configuration file is rooted at `[openshell]` with schema version `SCHEMA_VERSION` (`2`) [crates/openshell-server/src/config_file.rs:39-80](). It includes global gateway settings such as bind addresses, TLS certificates, log levels, policy failure modes, and nested driver-specific configuration under `[openshell.drivers.<name>]` tables. Credential drivers occupy separate sections.

Commonly configured aspects include:
- Gateway listener binding (`bind_address`, `health_bind_address`, `metrics_bind_address`) [crates/openshell-server/src/config_file.rs:96-102](),
- TLS certificates and client CA bundles,
- Compute driver selection and driver-specific options [crates/openshell-server/src/config_file.rs:131-138](),
- OIDC and mTLS authentication settings,
- Policy validation behavior [crates/openshell-server/src/config_file.rs:153-155](),
- Sandbox session TTL and SSH parameters [crates/openshell-server/src/config_file.rs:141-142]().

Local development may disable TLS entirely, while production deployments typically enforce mTLS with robust PKI.

For complete schema definitions and preflight validation workflows, see [Gateway Configuration](#5.2).

**Sources:**  
[docs/how-it-works/gateways/configuration.mdx:10-100](), [crates/openshell-server/src/config_file.rs:39-180](), [crates/openshell-core/src/config.rs:150-190]()

---

## Authentication and Authorization

Security is enforced through multiple layers of authentication and authorization:

- **mTLS Authentication:** Mutual TLS is supported for clients including CLI, supervisors, and internal components. Certificates may be bootstrapped with `certgen` tooling or integrated via cert-manager in Kubernetes.
- **OIDC Bearer Tokens:** The gateway can validate JSON Web Tokens issued by external OIDC providers (e.g., Keycloak, Azure Entra ID).
- **Gateway JWTs:** The gateway issues scoped JSON Web Tokens for sandbox supervisors and extensions to authenticate sandbox clients.
- **Sandbox Session Tokens:** Supervisors are given JWTs representing sandbox principals and roles to enforce policy boundaries.
- **Roles and Principals:** Authentication binds to configured principal identities and roles that govern access to gateway and sandbox resources.

The gateway code includes logic to mint and refresh short-lived extension credentials (EdDSA tokens) necessary for middleware and interceptors running within the gateway process environment [crates/openshell-server/src/lib.rs:95-180](). These authentication modules interoperate with the gateway's protocol multiplexing and authorization interceptors to provide secure yet extensible access controls.

For comprehensive details, see [Authentication and Authorization](#5.3).

**Sources:**  
[crates/openshell-server/src/lib.rs:95-180]()

---

## PKI and TLS Infrastructure

TLS termination is a crucial aspect of the gateway's security posture. The gateway supports:

- **Automatic Certificate Generation:** Using built-in `certgen` CLI subcommands or the Helm pre-install hook (`GenerateCerts`) for initial mTLS PKI secrets [crates/openshell-server/src/cli.rs:43-45]().
- **Cert-Manager Integration:** Kubernetes deployments integrate with cert-manager for automated certificate management and rotation.
- **Certificate Rotation and Revocation:** The gateway's runtime supports certificate reloading and key rotation without downtime.
- **mTLS Client Bootstrap:** Supervisors and sandbox clients receive client certificates and trusted roots to establish mutual TLS connections.

PKI artifacts are managed in the `openshell-server::certgen` module [crates/openshell-server/src/lib.rs:17]() and deployed secrets are configurable within the Helm chart for Kubernetes.

See [PKI and TLS](#5.4) for detailed mechanisms and commands.

**Sources:**  
[crates/openshell-server/src/cli.rs:43-45](), [crates/openshell-server/src/lib.rs:17]()

---

## Kubernetes Deployment and Helm Chart

Production-grade OpenShell gateways are commonly deployed on Kubernetes using the Helm chart located in `deploy/helm/openshell`. This chart facilitates:

- Customizable values for the gateway configuration file, TLS secrets, and compute driver selection.
- StatefulSet or Deployment manifests to support multi-replica gateway clusters.
- Integration with external Postgres backends for persistence.
- RBAC and ClusterRole bindings for secure operation.
- NetworkPolicy resources to restrict pod communications.
- Support for OpenShift with route modifications.
- Developer tools such as Skaffold and k3s for iterative development workflows.

The gateway configuration is templated via Helm with strict validation and supports operator overrides for all critical parameters.

Refer to [Kubernetes Deployment (Helm)](#5.5) for comprehensive setup instructions and architecture.

**Sources:**  
[docs/how-it-works/gateways/configuration.mdx:20-70]()

---

## Supported Deployment Targets

OpenShell gateways can be deployed in multiple environments:

- **Local workstation:** Binary or container process running with Docker or Podman backends [skills/debug-openshell-cluster/SKILL.md:8-12]().
- **Kubernetes clusters:** Helm-managed deployments integrating with cert-manager, Postgres, and advanced networking.
- **Experimental VM backends:** MicroVM isolation via `libkrun` [crates/openshell-gateway/src/lib.rs:19-20]().
- **Windows:** Native support via Microsoft Execution Containers (MXC) [crates/openshell-gateway/src/lib.rs:23]().
- **External or Custom Compute Drivers:** The gateway supports out-of-tree compute drivers connected over Unix sockets [skills/debug-openshell-cluster/SKILL.md:8-32]().

Driver selection can be configured explicitly or autodetected on startup with fallback priorities: Kubernetes > Podman > Docker, subject to compiled-in registrations [skills/debug-openshell-cluster/SKILL.md:22-28]().

---

### Deployment Workflow Diagram

```mermaid
stateDiagram-v2
    [*] --> Start: "Gateway process startup"
    
    Start --> ParseArgs: "Parse CLI args & Env vars (crates/openshell-server/src/cli.rs)"
    ParseArgs --> LoadConfig: "Load gateway.toml (config_file.rs)"
    LoadConfig --> DetectDriver: "Autodetect or use configured compute_driver"
    
    DetectDriver --> InitStore: "Initialize persistence Store (SQLite/Postgres)"
    InitStore --> InitializeAuth: "Setup mTLS, OIDC, JWT auth modules"
    InitializeAuth --> StartListeners: "Bind multiplexed TCP listener (gRPC + HTTP)"
    
    StartListeners --> AcceptClients: "Accept supervisor/CLI/SDK connections"
    AcceptClients --> ServeAPI: "Serve OpenShellService (grpc, http routers)"
    
    ServeAPI --> [*]: "On shutdown or error"
```

**Sources:**  
[crates/openshell-server/src/cli.rs:20-170](), [crates/openshell-server/src/config_file.rs:10-180](), [crates/openshell-gateway/src/lib.rs:19-32](), [skills/debug-openshell-cluster/SKILL.md:8-32]()

---

## Server Persistence Layer

The gateway utilizes a persistence abstraction `Store` that supports SQLite or Postgres backends accessed via `sqlx`. This layer holds persistent domain entities, including:

- Sandbox definitions and state,
- Policies and policy generations,
- Provider profiles and credential cache.

Additionally, auxiliary caches like `sandbox_index` optimize runtime queries for active sandboxes [crates/openshell-server/src/lib.rs:44](). The policy store manages declarative policy configuration and validation to enforce sandbox security boundaries [crates/openshell-server/src/lib.rs:39]().

The persistence subsystem is foundational for gateway scalability and fault tolerance, ensuring data integrity with SQLite WAL or Postgres transactional semantics.

For further exploration, see [Server Persistence Layer](#5.6).

**Sources:**  
[crates/openshell-server/src/lib.rs:38-44]()

---

## Cluster Debugging and Troubleshooting

Operators can diagnose gateway deployment issues using the `debug-openshell-cluster` skill and CLI diagnostic commands. Common troubleshooting topics include:

- Gateway startup and health check failures [skills/debug-openshell-cluster/SKILL.md:3-3](),
- TLS and certificate errors [skills/debug-openshell-cluster/SKILL.md:75-75](),
- Compute driver connectivity (Docker/Podman/K8s/VM) [skills/debug-openshell-cluster/SKILL.md:8-11](),
- Helm deployment issues [skills/debug-openshell-cluster/SKILL.md:3-3](),
- Supervisor middleware startup problems [skills/debug-openshell-cluster/SKILL.md:3-3](),
- Log access and verification.

Thorough diagnostics start with verifying CLI reachability, identifying the active compute platform, and reviewing gateway logs and events [skills/debug-openshell-cluster/SKILL.md:10-11](). The detailed workflow is captured in `skills/debug-openshell-cluster/SKILL.md` [skills/debug-openshell-cluster/SKILL.md:1-78]().

See [Cluster Debugging and Troubleshooting Gateways](#5.7) for detailed steps and tools.

**Sources:**  
[skills/debug-openshell-cluster/SKILL.md:1-78]()

---

## Further Reading and Child Pages

For deep-dives into specific aspects of gateway architecture and deployment, refer to the following child pages:

- [Gateway Runtime and Startup](#5.1) — Document `run_server()`, `ServerState`, multiplexed gRPC/HTTP listeners, health/metrics endpoints, shutdown, and peer relay for multi-replica gateways.
- [Gateway Configuration](#5.2) — Document the `gateway.toml` schema, CLI flags and env precedence, `config_file.rs` validation, config preflight, and local dev gateway scripts.
- [Authentication and Authorization](#5.3) — Document mTLS, OIDC, gateway JWT issuance, sandbox session tokens, principals/roles, and auth endpoints.
- [PKI and TLS](#5.4) — Explain certificate generation (`certgen`, bootstrap PKI), cert-manager integration, rotation, and mTLS client bootstrap.
- [Kubernetes Deployment (Helm)](#5.5) — Document the Helm chart (`deploy/helm/openshell`), values, StatefulSet vs Deployment, external Postgres, RBAC, and dev loops.
- [Server Persistence Layer](#5.6) — Document the `Store` abstraction, SQLite and Postgres backends, migrations, policy store, and sandbox index cache.
- [Cluster Debugging and Troubleshooting Gateways](#5.7) — Document the `debug-openshell-cluster` workflow, log access, common failures, and recovery.

---

**Sources:**  
[crates/openshell-server/src/lib.rs:1-194](),  
[crates/openshell-server/src/cli.rs:10-173](),  
[crates/openshell-core/src/config.rs:150-190](),  
[docs/how-it-works/gateways/configuration.mdx:1-100](),  
[skills/debug-openshell-cluster/SKILL.md:1-78]()

---

# Page: Gateway Runtime and Startup

# Gateway Runtime and Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/config.rs](crates/openshell-core/src/config.rs)
- [crates/openshell-core/src/grpc_client.rs](crates/openshell-core/src/grpc_client.rs)
- [crates/openshell-gateway/src/lib.rs](crates/openshell-gateway/src/lib.rs)
- [crates/openshell-server/src/auth/audit.rs](crates/openshell-server/src/auth/audit.rs)
- [crates/openshell-server/src/auth/authenticator.rs](crates/openshell-server/src/auth/authenticator.rs)
- [crates/openshell-server/src/auth/guard.rs](crates/openshell-server/src/auth/guard.rs)
- [crates/openshell-server/src/auth/principal.rs](crates/openshell-server/src/auth/principal.rs)
- [crates/openshell-server/src/auth/sandbox_jwt.rs](crates/openshell-server/src/auth/sandbox_jwt.rs)
- [crates/openshell-server/src/auth/workspace_authz.rs](crates/openshell-server/src/auth/workspace_authz.rs)
- [crates/openshell-server/src/cli.rs](crates/openshell-server/src/cli.rs)
- [crates/openshell-server/src/compute/mod.rs](crates/openshell-server/src/compute/mod.rs)
- [crates/openshell-server/src/config_file.rs](crates/openshell-server/src/config_file.rs)
- [crates/openshell-server/src/grpc/auth_rpc.rs](crates/openshell-server/src/grpc/auth_rpc.rs)
- [crates/openshell-server/src/grpc/service.rs](crates/openshell-server/src/grpc/service.rs)
- [crates/openshell-server/src/grpc/workspace.rs](crates/openshell-server/src/grpc/workspace.rs)
- [crates/openshell-server/src/lib.rs](crates/openshell-server/src/lib.rs)
- [crates/openshell-server/src/multiplex.rs](crates/openshell-server/src/multiplex.rs)
- [crates/openshell-server/src/service_routing.rs](crates/openshell-server/src/service_routing.rs)
- [docs/how-it-works/gateways/configuration.mdx](docs/how-it-works/gateways/configuration.mdx)
- [skills/debug-openshell-cluster/SKILL.md](skills/debug-openshell-cluster/SKILL.md)

</details>



## Purpose and Scope

This page documents the internal runtime and startup sequence of the OpenShell gateway server. It covers the `run_server()` function, the `ServerState` lifecycle and data structures, the multiplexed gRPC and HTTP listeners, built-in health and metrics endpoints, graceful shutdown logic, and the peer relay mechanism used for multi-replica gateway setups. It focuses on describing core implementation concepts, data flow, and key types, using precise code references.

Sources: [crates/openshell-server/src/lib.rs:1-63](), [crates/openshell-server/src/cli.rs:23-40]()

---

## run_server() — Gateway Runtime Entrypoint

The primary starting point for the OpenShell gateway server runtime is the entrypoint handled by the CLI and server initialization modules.

- **Initialization**:  
  `run_server()` sets up the runtime environment by loading configuration via `config_file.rs`, initializing the persistence store (`persistence`), setting up authorization chains, and registering compiled compute drivers into a `ComputeDriverRegistry` at gateway startup [crates/openshell-server/src/lib.rs:12-14](), [crates/openshell-server/src/cli.rs:23-25]().

- **TLS Setup and Listeners**:  
  It configures server TLS secrets based on CLI flags and config files, binding TCP listeners (`bind_gateway_listener`) to configured endpoints for the main multiplexed gateway listener, as well as optional separate health and metrics listeners [crates/openshell-server/src/lib.rs:94-95](), [crates/openshell-server/src/cli.rs:92-108]().

- **Extension Token Management**:  
  The gateway issues and refreshes extension credentials (`mint_gateway_extension_credential()` and `spawn_gateway_extension_token_refresh()`) to allow middleware and interceptors to authenticate securely with generated bearer tokens [crates/openshell-server/src/lib.rs:119-193]().

- **ServerState Creation**:  
  The core shared state struct (`ServerState`) is instantiated, holding runtime components including the `Store`, configuration, compute drivers, extension tokens, telemetry, and tracing components.

Sources: [crates/openshell-server/src/lib.rs:90-193](), [crates/openshell-server/src/cli.rs:23-177]()

---

## ServerState — Gateway Runtime Shared Data

`ServerState` is the principal runtime structure maintaining the shared state of the gateway server.

- **Purpose**:  
  Decouples the networking and protocol handling layers from backend logic and state persistence, centralizing control over server-wide lifecycle events like shutdown.

- **Concurrency & State**:  
  Managed via shared references and thread-safe abstractions (`Arc`, `Mutex`, atomic flags) within the Tokio runtime environment.

Sources: [crates/openshell-server/src/lib.rs:77-84](), [crates/openshell-server/src/cli.rs:134-162]()

---

## Multiplexed gRPC/HTTP Listeners

OpenShell gateway runs gRPC and HTTP services simultaneously over the same TCP port using a protocol multiplexing strategy implemented in `multiplex.rs`.

- **Demultiplexing Strategy**:  
  Incoming TCP connections are inspected to route requests to either gRPC service handlers (`OpenShellService`) or HTTP routers (`http_router`, `service_http_router`, `health_router`, `metrics_router`) based on headers and path [crates/openshell-server/src/lib.rs:96-97](), [crates/openshell-server/src/multiplex.rs:4-18]().

- **Request Instrumentation**:  
  Each request is assigned a UUID request ID via `UuidRequestId` and instrumented with OpenTelemetry tracing spans (`make_request_span()`) [crates/openshell-server/src/multiplex.rs:58-141]().

Sources: [crates/openshell-server/src/lib.rs:96-97](), [crates/openshell-server/src/multiplex.rs:4-141]()

---

## Health and Metrics Endpoints

For operational readiness and monitoring, the gateway exposes dedicated endpoints:

- **Health Checks**:  
  HTTP endpoints such as `/health`, `/healthz`, and `/readyz` report liveness and readiness status [crates/openshell-server/src/multiplex.rs:70-73]().

- **Prometheus Metrics**:  
  The `/metrics` endpoint serves scrape data via `metrics_router()` [crates/openshell-server/src/lib.rs:97]().

- **Binding Options**:  
  Configured via CLI arguments (`--health-port`, `--metrics-port`) or corresponding environment variables and config fields [crates/openshell-server/src/cli.rs:101-108](), [crates/openshell-server/src/config_file.rs:98-101]().

Sources: [crates/openshell-server/src/lib.rs:97](), [crates/openshell-server/src/cli.rs:101-108](), [crates/openshell-server/src/config_file.rs:98-101](), [crates/openshell-server/src/multiplex.rs:70-73]()

---

## Graceful Shutdown

The gateway server orchestrates a clean shutdown sequence upon receiving interruption signals.

- **Coordinated Stop**:  
  Closing listeners, stopping in-flight requests gracefully, flushing telemetry, and signaling task aborts across background workers and extension refresh loops.

Sources: [crates/openshell-server/src/lib.rs:77-84](), [crates/openshell-server/src/cli.rs:23-40]()

---

## Peer Relay for Multi-Replica Gateways

OpenShell supports multi-replica gateway deployments for high availability and scaling.

- **Peer Coordination**:  
  Gateways communicate readiness state and provider credential freshness among peers.

- **PeerReportProviderReadiness**:  
  An RPC endpoint (`PeerReportProviderReadiness`) allows gateways to report readiness and synchronize mutual state across replicas [crates/openshell-server/src/multiplex.rs:76]().

Sources: [crates/openshell-server/src/lib.rs:26-41](), [crates/openshell-server/src/multiplex.rs:70-78]()

---

## Technical Diagrams: Natural Language to Code Entity Space

### Diagram 1: Gateway Runtime Main Components and Code Entities

Title: Gateway Runtime Component Architecture

```mermaid
flowchart TD
    RunServer["run_server()"] --> ServerState["ServerState"]
    ServerState --> ConfigFile["ConfigFile (config_file.rs)"]
    ServerState --> Store["Store (persistence)"]
    ServerState --> ComputeDriverRegistry["ComputeDriverRegistry"]
    RunServer --> Multiplexer["multiplex::Service (multiplex.rs)"]
    Multiplexer --> GrpcService["OpenShellService (grpc.rs)"]
    Multiplexer --> HttpRouter["http_router / health_router (http.rs)"]
    ServerState --> ExtensionTokens["GatewayExtensionCredential (lib.rs)"]
    ServerState --> PeerRelay["PeerReportProviderReadiness (provider_refresh.rs)"]
```

Sources: [crates/openshell-server/src/lib.rs:18-50](), [crates/openshell-server/src/multiplex.rs:4-22](), [crates/openshell-server/src/config_file.rs:40-79]()

### Diagram 2: Protocol Multiplexing and Routing Flow

Title: Multiplexed gRPC and HTTP Routing Flow

```mermaid
flowchart TD
    ClientRequest["Client Request"] --> TcpListener["TcpListener (gateway_listener.rs)"]
    TcpListener --> Multiplexer["multiplex::Builder (multiplex.rs)"]
    Multiplexer -->|"gRPC HTTP/2"| GrpcHandler["OpenShellService (grpc.rs)"]
    Multiplexer -->|"HTTP/1.x / REST"| HttpRouter["http_router (http.rs)"]
    HttpRouter --> HealthEndpoints["Health / Readiness (/healthz, /readyz)"]
    HttpRouter --> MetricsEndpoint["Metrics Endpoint (/metrics)"]
```

Sources: [crates/openshell-server/src/lib.rs:25-33](), [crates/openshell-server/src/multiplex.rs:14-22]()

---

# Page: Gateway Configuration

# Gateway Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/config.rs](crates/openshell-core/src/config.rs)
- [crates/openshell-gateway/src/lib.rs](crates/openshell-gateway/src/lib.rs)
- [crates/openshell-server/src/cli.rs](crates/openshell-server/src/cli.rs)
- [crates/openshell-server/src/compute/mod.rs](crates/openshell-server/src/compute/mod.rs)
- [crates/openshell-server/src/config_file.rs](crates/openshell-server/src/config_file.rs)
- [crates/openshell-server/src/lib.rs](crates/openshell-server/src/lib.rs)
- [deploy/docker/docker-compose.yml](deploy/docker/docker-compose.yml)
- [deploy/docker/gateway.toml](deploy/docker/gateway.toml)
- [docs/how-it-works/gateways/configuration.mdx](docs/how-it-works/gateways/configuration.mdx)
- [docs/how-it-works/gateways/container-deployment.mdx](docs/how-it-works/gateways/container-deployment.mdx)
- [skills/debug-openshell-cluster/SKILL.md](skills/debug-openshell-cluster/SKILL.md)
- [tasks/gateway.toml](tasks/gateway.toml)
- [tasks/scripts/build-env.sh](tasks/scripts/build-env.sh)
- [tasks/scripts/gateway-docker.sh](tasks/scripts/gateway-docker.sh)
- [tasks/scripts/gateway-podman.sh](tasks/scripts/gateway-podman.sh)
- [tasks/scripts/gateway-vm.sh](tasks/scripts/gateway-vm.sh)
- [tasks/scripts/gateway.sh](tasks/scripts/gateway.sh)
- [tasks/scripts/test-build-env.sh](tasks/scripts/test-build-env.sh)
- [tasks/scripts/vm/build-supervisor-bundle.sh](tasks/scripts/vm/build-supervisor-bundle.sh)

</details>



This page documents the OpenShell gateway runtime configuration focusing on the `gateway.toml` schema, CLI flags and environment variable precedence, configuration validation and preflight, and the local development gateway launch scripts. It covers the gateway's file format and structured layering of configuration, the CLI integration design for flag/env/config resolution, validation logic for the TOML config payload, preflight CLI commands to check config correctness, and the scripts that facilitate local manual testing with various compute drivers.

---

## 1. `gateway.toml` Configuration Schema

OpenShell gateways load a hierarchical TOML configuration file, typically named `gateway.toml`, structured under the `[openshell]` root key. Configuration entries relevant to the gateway runtime live under `[openshell.gateway]`, with driver-specific settings isolated into `[openshell.drivers.<name>]` tables. Credential drivers get their own `[openshell.credential_drivers.<name>]` subtables.

### Schema Versioning and Layout

- The file must declare a schema version at `[openshell].version = 2`.
- Gateway-wide settings are stored under `[openshell.gateway]`. All fields are optional except for `version`.
- Driver configs are isolated per driver under `[openshell.drivers.<driver_name>]`. This isolation avoids inheritance or interference with global gateway settings.
- Configuration must avoid specifying certain sensitive fields, such as database URL, inside the file itself. These are loaded solely via environment variables or CLI flags (`docs/how-it-works/gateways/configuration.mdx:11-23]`).

Example file snippet (simplified):

```toml
[openshell]
version = 2

[openshell.gateway]
name = "openshell"
compute_driver = "docker"
disable_tls = true
log_level = "info"

[openshell.drivers.docker]
default_image = "nvcr.io/nvidia/base/ubuntu:24.04"
supervisor_image = "openshell/supervisor:dev"
sandbox_runtime_image = "openshell/sandbox:dev"
image_pull_policy = "if_not_present"
sandbox_label = "docker-dev"
grpc_endpoint = "http://127.0.0.1:17670"
app_armor_profile = "Unconfined"
```

### Fields and Features

- **Identity**: `name` designates the operator-readable gateway installation name (`docs/how-it-works/gateways/configuration.mdx:57]`).
- **Listeners**: `bind_address` and optional `health_bind_address` and `metrics_bind_address` control server socket binding (`crates/openshell-server/src/config_file.rs:97-101]`).
- **Logging**: `log_level` sets runtime verbosity (`crates/openshell-server/src/config_file.rs:105]`).
- **Compute Driver**: `compute_driver` chooses which runtime driver to use, or disables to enable detection (`crates/openshell-server/src/config_file.rs:131-132]`).
- **Sandbox-related settings**: SSH session TTL, policy validation modes, and sandbox service routing DNS names (`crates/openshell-server/src/config_file.rs:142-158]`).

### Validation and Restrictions

- The config loader rejects disallowed fields intruding into the file (e.g., `database_url`).
- The file must specify `[openshell].version` exactly as `2` (`crates/openshell-server/src/config_file.rs:40-61]`).

### Schema Source and Details

The schema is formally represented and parsed in the Rust type `ConfigFile` defined in `crates/openshell-server/src/config_file.rs` [42-80]() which deserializes and validates field shapes.

Sources: `crates/openshell-server/src/config_file.rs:42-80]`, `docs/how-it-works/gateways/configuration.mdx:11-57]`

---

## 2. CLI Flags and Environment Variable Precedence

The gateway binary accepts both command line flags and environment variables as configuration inputs. Configuration can be specified:

- Via explicit command line flags (`--name`, `--port`, `--disable-tls`, etc.).
- Via environment variables prefixed with `OPENSHELL_` (e.g. `OPENSHELL_GATEWAY_NAME`, `OPENSHELL_SERVER_PORT`).
- Via a TOML config file, specified by `--config` flag or `OPENSHELL_GATEWAY_CONFIG` environment variable (`docs/how-it-works/gateways/configuration.mdx:11]`).
- Built-in/runtime defaults apply if none of the above provide a value.

The overall precedence order is:

```text
CLI flag > OPENSHELL_* env var > TOML config file > built-in default
```

### CLI Flag and Env Definitions

The flags and env vars are declared with `clap` in `crates/openshell-server/src/cli.rs` [28-173](), notably in the `RunArgs` struct starting at line 72.

```mermaid
graph TD
    CLI["CLIFlags"] -->|Override| Merge["EffectiveConfig"]
    Env["OPENSHELL_EnvVars"] -->|Override| Merge
    File["GatewayTomlFile"] -->|Override| Merge
    Default["BuiltInDefaults"] -->|Fallback| Merge

    subgraph CodeSpace
        CliStruct["RunArgs (cli.rs)"]
        ConfigFileStruct["GatewayFileSection (config_file.rs)"]
    end
    
    CLI -.-> CliStruct
    Env -.-> CliStruct
    File -.-> ConfigFileStruct
```
Sources: `crates/openshell-server/src/cli.rs:28-173]`, `docs/how-it-works/gateways/configuration.mdx:13-17]`

---

## 3. Config Validation: `config_file.rs`

The gateway loads and parses the TOML file via the `ConfigFile` and related types (`OpenShellRoot`, `GatewayFileSection`) from the `[openshell]` schema (`crates/openshell-server/src/config_file.rs:42-80]`).

- Validation ensures schema version correctness (`version = 2`).
- Rejects disallowed file-supplied fields such as `database_url`.
- Checks for unknown fields with Serde's `deny_unknown_fields` (`crates/openshell-server/src/config_file.rs:48]`).

```mermaid
graph TD
  CFGLOAD["LoadAndParseTomlFile"] --> VALIDATE["ValidateSchemaVersion"]
  VALIDATE --> CONFIGFILE["ConfigFileStruct"]
  CONFIGFILE --> DRIVER_TABLE["DriversTableTomlValue"]
  CONFIGFILE --> CREDENTIAL_DRIVERS["CredentialDriversTable"]

  subgraph CodeSpaceEntity
    CFGLOAD --> ParseFn["ConfigFile::parse"]
    CONFIGFILE --> StructRoot["OpenShellRoot (config_file.rs)"]
    DRIVER_TABLE --> StructDriver["BTreeMap<String, toml::Value>"]
  end
```
Sources: `crates/openshell-server/src/config_file.rs:42-80]`

---

## 4. Config Preflight CLI Command

The `openshell-gateway config preflight` CLI command allows operators to validate configuration files without launching the gateway server (`crates/openshell-server/src/cli.rs:56-71`).

- Runs extensive checks on the TOML syntax and schema.
- Ensures disallowed or deprecated fields are not used.

**Usage example:**

```bash
openshell-gateway config preflight --path /path/to/gateway.toml
```
Sources: `crates/openshell-server/src/cli.rs:56-71]`

---

## 5. Local Development Gateway Scripts

To simplify running OpenShell gateway instances locally during development, the repository provides shell scripts under `tasks/scripts/` that automate launching gateway servers configured for specific compute drivers.

### Scripts

| Script Name                | Purpose                                                | Highlights                                                  |
|----------------------------|--------------------------------------------------------|-------------------------------------------------------------|
| `gateway.sh`               | Entry point for standalone launcher; detects driver    | Detects Kubernetes, Podman, or Docker in order; then execs corresponding script; errors if none found [tasks/scripts/gateway.sh:1-229]() |
| `gateway-docker.sh`        | Local Docker-driven gateway runner                      | Sets gateway name, ports, images; builds and runs the gateway binary; generates certs locally; prepares `gateway.toml` with Docker driver config [tasks/scripts/gateway-docker.sh:1-204]() |
| `gateway-vm.sh`            | VM driver-based gateway test script                     | Configures VM-specific paths; environment variables; builds; generates certs; persists state under local cache paths [tasks/scripts/gateway-vm.sh:1-202]() |

Sources: `tasks/scripts/gateway.sh:1-229]`, `tasks/scripts/gateway-docker.sh:1-204]`, `tasks/scripts/gateway-vm.sh:1-202]`

---

## 6. Data Flow & Diagrams

### Configuration Loading Flow

```mermaid
graph LR
  subgraph Sources
    CLI["CliFlags"]
    ENV["EnvVariables"]
    FILE["GatewayTomlFile"]
    DEFAULT["BuiltInDefaults"]
  end

  subgraph RuntimeConfig
    COMBINE["MergePrecedenceLayer"]
    VALIDATE["ValidateSchema"]
    APPLY["ApplyOverrides"]
    CONFIG["ConfigStruct (openshell-core)"]
  end

  CLI -->|Highest| COMBINE
  ENV --> COMBINE
  FILE --> VALIDATE --> COMBINE
  DEFAULT --> COMBINE
  COMBINE --> APPLY --> CONFIG
```

Sources: `crates/openshell-server/src/config_file.rs:1-100]`, `crates/openshell-server/src/cli.rs:25-100]`

---

**Sources:**  
- `crates/openshell-server/src/config_file.rs:1-173`  
- `crates/openshell-server/src/cli.rs:28-173`  
- `docs/how-it-works/gateways/configuration.mdx:1-102`  
- `tasks/scripts/gateway.sh:1-229`  
- `tasks/scripts/gateway-docker.sh:1-204`  
- `tasks/scripts/gateway-vm.sh:1-202`  
- `crates/openshell-core/src/config.rs:1-191`

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/auth.rs](crates/openshell-cli/src/auth.rs)
- [crates/openshell-cli/src/callback.rs](crates/openshell-cli/src/callback.rs)
- [crates/openshell-cli/src/lib.rs](crates/openshell-cli/src/lib.rs)
- [crates/openshell-cli/src/oidc_auth.rs](crates/openshell-cli/src/oidc_auth.rs)
- [crates/openshell-core/src/grpc_client.rs](crates/openshell-core/src/grpc_client.rs)
- [crates/openshell-server/src/auth/audit.rs](crates/openshell-server/src/auth/audit.rs)
- [crates/openshell-server/src/auth/authenticator.rs](crates/openshell-server/src/auth/authenticator.rs)
- [crates/openshell-server/src/auth/compute_driver.rs](crates/openshell-server/src/auth/compute_driver.rs)
- [crates/openshell-server/src/auth/guard.rs](crates/openshell-server/src/auth/guard.rs)
- [crates/openshell-server/src/auth/http.rs](crates/openshell-server/src/auth/http.rs)
- [crates/openshell-server/src/auth/oidc.rs](crates/openshell-server/src/auth/oidc.rs)
- [crates/openshell-server/src/auth/peer.rs](crates/openshell-server/src/auth/peer.rs)
- [crates/openshell-server/src/auth/principal.rs](crates/openshell-server/src/auth/principal.rs)
- [crates/openshell-server/src/auth/sandbox_jwt.rs](crates/openshell-server/src/auth/sandbox_jwt.rs)
- [crates/openshell-server/src/auth/sandbox_session.rs](crates/openshell-server/src/auth/sandbox_session.rs)
- [crates/openshell-server/src/auth/workspace_authz.rs](crates/openshell-server/src/auth/workspace_authz.rs)
- [crates/openshell-server/src/grpc/auth_rpc.rs](crates/openshell-server/src/grpc/auth_rpc.rs)
- [crates/openshell-server/src/grpc/workspace.rs](crates/openshell-server/src/grpc/workspace.rs)
- [crates/openshell-server/src/multiplex.rs](crates/openshell-server/src/multiplex.rs)
- [docs/how-it-works/gateways/authentication.mdx](docs/how-it-works/gateways/authentication.mdx)
- [scripts/keycloak-realm.json](scripts/keycloak-realm.json)

</details>



This section documents the comprehensive authentication and authorization mechanisms implemented in OpenShell's gateway server (`crates/openshell-server/src/` [crates/openshell-server/src/multiplex.rs:1-48]()). It covers mutual TLS (mTLS), OpenID Connect (OIDC) user authentication via JWT validation, gateway JWT issuance, sandbox session tokens, principals and roles, OCSF audit logging, and the auth-related gRPC endpoints.

---

## 1. Overview and Scope

OpenShell employs a layered security architecture to authenticate all gateway clients—human users, sandbox supervisor processes, and internal peer replicas—and to authorize operations based on fine-grained roles and workspace scopes.

Key subsystems covered:
- **mTLS (Mutual TLS)** for replica and node authentication.
- **OIDC Authentication** for human users via Keycloak or compliant identity providers.
- **Gateway JWT Issuance** (`SandboxSessionJwtAuthority`) binding sessions to sandbox runtime generations [crates/openshell-server/src/auth/sandbox_jwt.rs:105-168]().
- **Authenticator Chain** (`AuthenticatorChain`) for pluggable, first-match-wins authentication dispatch [crates/openshell-server/src/auth/authenticator.rs:35-55]().
- **OCSF Security Auditing** (`audit.rs`) recording authentication outcomes as standardized security events [crates/openshell-server/src/auth/audit.rs:1-161]().

Sources: `crates/openshell-server/src/auth/authenticator.rs`, `crates/openshell-server/src/auth/sandbox_jwt.rs`, `crates/openshell-server/src/auth/audit.rs`

---

## 2. Mutual TLS (mTLS) Authentication

The gateway enforces mutual TLS for internal communication between replicas and privileged components like compute drivers. 

- TLS certificates are loaded from disk or configuration directories.
- The server verifies client certificates against the configured CA certificate (`ca.crt`).
- Operator certificates (`OU=operator`) can be enabled via configuration to grant administrative capabilities across all workspaces [docs/how-it-works/gateways/authentication.mdx:74-85]().

Sources: `docs/how-it-works/gateways/authentication.mdx`

---

## 3. OpenID Connect (OIDC) User Authentication

Human user requests carry an `Authorization: Bearer <JWT>` header, validated against a cached JWKS fetched from the OIDC issuer's discovery endpoint.

### 3.1 JWKS Caching and Validation

`JwksCache` manages key sets with TTL bounds, cooldowns for unknown `kid` lookups, and concurrency-safe refresh mutexes to prevent thundering herds against issuer endpoints [crates/openshell-server/src/auth/oidc.rs:69-86](). URLs are strictly validated to prevent SSRF and insecure plain HTTP usage outside local loopback environments [crates/openshell-server/src/auth/oidc.rs:117-178]().

Sources: `crates/openshell-server/src/auth/oidc.rs`

---

## 4. Gateway JWT Issuance and Sandbox Session Tokens

Gateways mint session JWTs using EdDSA (Ed25519) to delegate and maintain secure sandbox session identity.

### 4.1 SandboxSessionJwtAuthority

`SandboxSessionJwtAuthority` mints and verifies generation-bound sandbox session tokens [crates/openshell-server/src/auth/sandbox_jwt.rs:105-168](). Every token embeds a SPIFFE-shaped subject prefix (`spiffe://openshell/sandbox/`) to facilitate future identity transitions.

### 4.2 Issuing and Refreshing Tokens

- `IssueSandboxToken`: Called by compute drivers during bootstrap, exchanging driver-authenticated identity for a gateway session JWT [crates/openshell-server/src/grpc/auth_rpc.rs:63-172]().
- `RefreshSandboxToken`: Extends session TTL and advances the credential lineage for an active sandbox.

Sources: `crates/openshell-server/src/auth/sandbox_jwt.rs`, `crates/openshell-server/src/grpc/auth_rpc.rs`

---

## 5. Authenticator Chain and Dispatch

Requests pass through an `AuthenticatorChain` containing ordered `Authenticator` implementations [crates/openshell-server/src/auth/authenticator.rs:35-55]().

```rust
#[async_trait]
pub trait Authenticator: Send + Sync + 'static {
    async fn authenticate(
        &self,
        headers: &http::HeaderMap,
        path: &str,
    ) -> Result<Authentication, AuthRejection>;
}
```

Authenticators return:
- `Accepted(Principal)` — Caller recognized; chain terminates successfully.
- `NotApplicable` — Mechanism does not apply (e.g., no Bearer token); falls through.
- `Declined(AuthDecline)` — Credential presented but invalid for this authenticator; falls through to preserve error classification.
- `Err(AuthRejection)` — Authenticator applies but rejects the caller; fails closed immediately [crates/openshell-server/src/auth/authenticator.rs:35-55]().

Sources: `crates/openshell-server/src/auth/authenticator.rs`

---

## 6. OCSF Audit Logging

Authentication failures and logons are recorded via `openshell-ocsf` as standardized security events [crates/openshell-server/src/auth/audit.rs:1-161](). Functions like `emit_authentication_failure` and `reject_credential` map failure reasons (e.g., `ExpiredCredential`, `InvalidCredential`) to OCSF severity levels and action dispositions without leaking credentials [crates/openshell-server/src/auth/audit.rs:69-143]().

Sources: `crates/openshell-server/src/auth/audit.rs`

---

## 7. Data Flow Diagrams

### Diagram 1: AuthenticatorChain Resolution Flow
```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Multiplex as "crate::multiplex"
    participant Chain as "AuthenticatorChain"
    participant SandboxJwt as "SandboxSessionJwtAuthenticator"
    participant DriverAuth as "ComputeDriverAuthenticator"
    participant OidcAuth as "OidcAuthenticator"

    Client->>Multiplex: "gRPC Request with Bearer Token"
    Multiplex->>Chain: "authenticate(headers, path)"
    Chain->>SandboxJwt: "authenticate()"
    SandboxJwt-->>Chain: "NotApplicable / Declined"
    Chain->>DriverAuth: "authenticate()"
    DriverAuth-->>Chain: "NotApplicable / Declined"
    Chain->>OidcAuth: "authenticate()"
    OidcAuth-->>Chain: "Accepted(Principal::User)"
    Chain-->>Multiplex: "Ok(Authentication::Accepted)"
```
Sources: `crates/openshell-server/src/auth/authenticator.rs`, `crates/openshell-server/src/multiplex.rs`

### Diagram 2: Token Issuance and Refresh Flow
```mermaid
sequenceDiagram
    participant Driver as "Compute Driver"
    participant AuthRpc as "crate::grpc::auth_rpc"
    participant Authority as "SandboxSessionJwtAuthority"

    Driver->>AuthRpc: "handle_issue_sandbox_token()"
    AuthRpc->>Authority: "mint_persisted_launch()"
    Authority-->>AuthRpc: "SandboxLaunchAuthentication"
    AuthRpc-->>Driver: "IssueSandboxTokenResponse(token)"
    
    Note over Driver,Authority: "Subsequent token lifecycle renewal"
    Driver->>AuthRpc: "handle_refresh_sandbox_token()"
    AuthRpc->>Authority: "mint_refresh()"
    Authority-->>AuthRpc: "New Signed JWT"
    AuthRpc-->>Driver: "RefreshSandboxTokenResponse"
```
Sources: `crates/openshell-server/src/grpc/auth_rpc.rs`, `crates/openshell-server/src/auth/sandbox_jwt.rs`

---

## 8. Summary Table of Key Code Entities

| Class / Module | Role and Responsibility | Location |
|---|---|---|
| `Authenticator` | Pluggable trait for request authentication | `crates/openshell-server/src/auth/authenticator.rs:35-55` [crates/openshell-server/src/auth/authenticator.rs:35-55]() |
| `AuthenticatorChain` | Ordered dispatch runner for authenticators | `crates/openshell-server/src/auth/authenticator.rs` [crates/openshell-server/src/auth/authenticator.rs:1-186]() |
| `OidcAuthenticator` | Validates OIDC Bearer tokens against JWKS | `crates/openshell-server/src/auth/oidc.rs` [crates/openshell-server/src/auth/oidc.rs:1-181]() |
| `JwksCache` | Caches and refreshes JWKS keys securely | `crates/openshell-server/src/auth/oidc.rs:69-86` [crates/openshell-server/src/auth/oidc.rs:69-86]() |
| `SandboxSessionJwtAuthority` | Mints and verifies sandbox session JWTs | `crates/openshell-server/src/auth/sandbox_jwt.rs:105-168` [crates/openshell-server/src/auth/sandbox_jwt.rs:105-168]() |
| `handle_issue_sandbox_token` | Exchanges bootstrap credentials for gateway JWT | `crates/openshell-server/src/grpc/auth_rpc.rs:63-172` [crates/openshell-server/src/grpc/auth_rpc.rs:63-172]() |
| `audit` module | Emits OCSF authentication failure and logon records | `crates/openshell-server/src/auth/audit.rs` [crates/openshell-server/src/auth/audit.rs:1-161]() |

Sources: `crates/openshell-server/src/auth/authenticator.rs`, `crates/openshell-server/src/auth/oidc.rs`, `crates/openshell-server/src/auth/sandbox_jwt.rs`, `crates/openshell-server/src/grpc/auth_rpc.rs`, `crates/openshell-server/src/auth/audit.rs`

---

# Page: PKI and TLS

# PKI and TLS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-bootstrap/Cargo.toml](crates/openshell-bootstrap/Cargo.toml)
- [crates/openshell-bootstrap/src/edge_token.rs](crates/openshell-bootstrap/src/edge_token.rs)
- [crates/openshell-bootstrap/src/lib.rs](crates/openshell-bootstrap/src/lib.rs)
- [crates/openshell-bootstrap/src/metadata.rs](crates/openshell-bootstrap/src/metadata.rs)
- [crates/openshell-bootstrap/src/mtls.rs](crates/openshell-bootstrap/src/mtls.rs)
- [crates/openshell-bootstrap/src/oidc_token.rs](crates/openshell-bootstrap/src/oidc_token.rs)
- [crates/openshell-bootstrap/src/paths.rs](crates/openshell-bootstrap/src/paths.rs)
- [crates/openshell-bootstrap/src/pki.rs](crates/openshell-bootstrap/src/pki.rs)
- [crates/openshell-cli/Cargo.toml](crates/openshell-cli/Cargo.toml)
- [crates/openshell-cli/src/commands/gateway.rs](crates/openshell-cli/src/commands/gateway.rs)
- [crates/openshell-cli/src/completers.rs](crates/openshell-cli/src/completers.rs)
- [crates/openshell-cli/src/tls.rs](crates/openshell-cli/src/tls.rs)
- [crates/openshell-core/src/replica_routing.rs](crates/openshell-core/src/replica_routing.rs)
- [crates/openshell-sdk/README.md](crates/openshell-sdk/README.md)
- [crates/openshell-sdk/src/client.rs](crates/openshell-sdk/src/client.rs)
- [crates/openshell-sdk/src/config.rs](crates/openshell-sdk/src/config.rs)
- [crates/openshell-sdk/src/lib.rs](crates/openshell-sdk/src/lib.rs)
- [crates/openshell-sdk/src/routing.rs](crates/openshell-sdk/src/routing.rs)
- [crates/openshell-sdk/src/transport.rs](crates/openshell-sdk/src/transport.rs)
- [crates/openshell-sdk/src/types.rs](crates/openshell-sdk/src/types.rs)
- [crates/openshell-sdk/tests/client_mock.rs](crates/openshell-sdk/tests/client_mock.rs)
- [crates/openshell-server/src/certgen.rs](crates/openshell-server/src/certgen.rs)
- [deploy/helm/openshell/templates/certgen.yaml](deploy/helm/openshell/templates/certgen.yaml)
- [deploy/helm/openshell/tests/certgen_test.yaml](deploy/helm/openshell/tests/certgen_test.yaml)
- [deploy/helm/openshell/tests/gateway_pod_security_context_test.yaml](deploy/helm/openshell/tests/gateway_pod_security_context_test.yaml)

</details>



## Purpose and Scope

This page documents OpenShell's Public Key Infrastructure (PKI) and TLS certificate management system. It covers certificate generation (`generate-certs`, `openshell-bootstrap` PKI), cert-manager integration, rotation, storage, and mTLS client bootstrap. It also describes authentication modes including mutual TLS (mTLS), OpenID Connect (OIDC), cert-manager integration in Kubernetes, and the internal sandbox JWT signing mechanism used for supervisor-to-gateway identity bootstrap.

---

## Certificate Architecture

OpenShell uses a tiered PKI to secure gateway communications. The default mode secures transport between the CLI, gateway, and sandbox supervisors using mTLS with certificates signed by an internal CA. 

Mutual TLS ensures endpoint identity verification. The sandbox supervisors authenticate the gateway using the CA certificate and authenticate to the gateway using sandbox JWTs signed by the gateway's JWT signing key.

### Gateway mTLS Hierarchy

```mermaid
graph TB
    subgraph "Certificate Authority"
        CA["PkiBundle Root CA self-signed"]
    end
    
    subgraph "Server Certificates"
        SERVER_CERT["PkiBundle server_cert_pem"]
        SERVER_KEY["PkiBundle server_key_pem"]
    end
    
    subgraph "Client Certificates"
        CLIENT_CERT["PkiBundle client_cert_pem"]
        CLIENT_KEY["PkiBundle client_key_pem"]
    end
    
    CA -->|"signs"| SERVER_CERT
    CA -->|"signs"| CLIENT_CERT
    
    subgraph "Kubernetes Secrets openshell namespace"
        SECRET_SERVER["server_secret_name kubernetes.io/tls"]
        SECRET_CLIENT["client_secret_name kubernetes.io/tls"]
        SECRET_JWT["jwt_secret_name Opaque"]
    end
    
    SERVER_CERT -.-> SECRET_SERVER
    CA -.-> SECRET_CLIENT
    CLIENT_CERT -.-> SECRET_CLIENT
    
    subgraph "CLI Filesystem ~/.config/openshell/gateways/{name}/mtls/"
        CLI_CA["ca.crt"]
        CLI_CERT["tls.crt"]
        CLI_KEY["tls.key"]
    end
    
    CA -.-> CLI_CA
    CLIENT_CERT -.-> CLI_CERT
    CLIENT_KEY -.-> CLI_KEY
```

- The root CA is self-signed and used internally.
- The server certificate authenticates the gateway TLS listener.
- The client certificate authorizes the CLI or supervisor clients.
- Kubernetes Secrets contain these artifacts for in-cluster operation.
- The CLI discovers TLS assets on the local filesystem for each gateway by default.

Sources: [crates/openshell-server/src/certgen.rs:4-108](), [crates/openshell-bootstrap/src/lib.rs:8-12]()

---

### Dual Certificate Architecture for cert-manager Integration

When integrating external PKI issuers (such as cert-manager ACME issuers), OpenShell supports a dual-certificate scheme:

| Certificate             | Purpose                                                    | Signed By                     |
|------------------------|------------------------------------------------------------|-------------------------------|
| Internal Server Cert   | Internal DNS/IP names for supervisor pods and services    | OpenShell-generated self-signed CA |
| External Server Cert   | Public DNS names for external clients                     | External CA via cert-manager or issuer |
| Client Cert           | Used by CLI clients for mTLS                              | OpenShell-generated CA        |

The gateway uses Server Name Indication (SNI) to present the appropriate certificate for incoming connections. Supervisors trust the internal cert verified by the OpenShell CA. CLI or external clients receive the externally signed certificate.

This allows leveraging public trusted CAs for external-facing gateways without exposing internal service names in publicly signed certs.

Sources: [deploy/helm/openshell/templates/certgen.yaml:4-127](), [crates/openshell-server/src/certgen.rs:67-71]()

---

## Certificate Generation and Bootstrapping

OpenShell bootstraps its PKI using the `generate-certs` subcommand of the `openshell-gateway` binary, implemented in `crates/openshell-server/src/certgen.rs`. The command supports multiple operation modes depending on the deployment environment.

### Deployment Modes

| Mode             | Trigger                          | Action                                                                                                           |
|------------------|---------------------------------|------------------------------------------------------------------------------------------------------------------|
| Kubernetes (full) | Default (in-cluster with no `jwt-only` flag) | Generates CA, server TLS secret, client TLS secret, and sandbox JWT signing secret as Kubernetes Secrets in the specified namespace. Also manages related ConfigMaps if backend TLS policy enabled. |
| JWT-only         | `--jwt-only` flag               | Creates only the JWT signing secret; used when cert-manager manages TLS certs externally.                       |
| Local            | `--output-dir <DIR>` flag       | Writes PEM certificates and keys to local filesystem in a stable layout. Includes client certs for CLI auto-discovery. |

The CLI and gateway rely on consistent PKI materials either locally (development or non-Kubernetes) or dynamically fetched in Kubernetes.

### Idempotency and State Reconciliation

The internal `decide_k8s` function checks the existence of server, client, and JWT secrets and returns an action:

- `SkipExists`: All secrets present; no changes needed.
- `CreateJwtOnly`: TLS secrets present but JWT secret missing; legacy upgrade path to create the JWT secret only.
- `CreateAll`: No secrets found; create full PKI.
- `PartialState`: Partially present state; error out to avoid inconsistent or incomplete deployment.

This behavior ensures safe incremental upgrades and cluster readiness without destroying valid keys unexpectedly.

```rust
fn decide_k8s(server_exists: bool, client_exists: bool, jwt_exists: bool) -> K8sAction {
    match (server_exists, client_exists, jwt_exists) {
        (true, true, true) => K8sAction::SkipExists,
        (true, true, false) => K8sAction::CreateJwtOnly,
        (false, false, false) => K8sAction::CreateAll,
        _ => K8sAction::PartialState,
    }
}
```

### Internal PKI Bundle Generation

`generate_pki` creates a full PKI bundle including:

- Self-signed root CA keypair.
- Server certificate with default and extra SANs.
- Client certificate for CLI with organizational fields.
- Ed25519 private key pair for JWT signing.

Certificate expiration is set to long-lived defaults suitable for ephemeral clusters.

Sources: [crates/openshell-server/src/certgen.rs:110-135]()

---

## Cert-Manager Integration and Helm Support

The OpenShell Helm chart supports two major PKI provisioning modes:

| Mode               | Description                                                                                                                                             |
|--------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------|
| Built-in PKI InitJob (default) | A Kubernetes Job runs the `generate-certs` command during install/upgrade, producing self-signed internal CA and certs.                            |
| cert-manager (recommended for production) | cert-manager manages CA and certificates lifecycle. The OpenShell Job runs in JWT-only mode to create sandbox JWT secrets. The chart includes manifests for Issuer and Certificate CRDs. |

Cert-manager support requires installation of its CRDs and controller separately.

Sources: [deploy/helm/openshell/templates/certgen.yaml:4-127]()

---

## Authentication Mechanisms Overview

OpenShell supports multiple authentication layers depending on deployment context:

| Mechanism       | Description                                                    | Usage Scenario                                         | Backing Artifacts                        |
|-----------------|----------------------------------------------------------------|-------------------------------------------------------|-----------------------------------------|
| Gateway mTLS    | CLI and supervisor authenticate via client certs against gateway CA | Local and Kubernetes deployments using mTLS client auth | Server & Client TLS certs, CA cert, stored in Secrets/FS |
| OIDC            | TLS with bearer tokens validated against an OIDC issuer       | Multi-user shared gateways, cloud native environments | OIDC issuer URL stored in GatewayMetadata |
| Edge Auth JWT   | Edge reverse proxy injects JWT bearer tokens                   | Shared environments using edge proxies (e.g. Cloudflare)| Edge token stored and injected by CLI interceptor |
| Sandbox JWTs    | Gateway issues JWTs for supervisor to authenticate RPC calls   | Supervisor-to-gateway identity validation             | JWT signing key stored in Secret         |

Sources: [crates/openshell-cli/src/tls.rs:21-98](), [crates/openshell-bootstrap/src/metadata.rs:13-74]()

---

## Implementation Details: Code-to-Entity Mapping

The following diagram maps abstract PKI and TLS concepts to concrete code entities in OpenShell:

```mermaid
classDiagram
    class CertgenArgs {
        +Option<PathBuf> output_dir
        +Option<String> namespace
        +bool jwt_only
        +Vec<String> server_sans
        +Option<String> server_secret_name
        +Option<String> client_secret_name
        +Option<String> jwt_secret_name
    }
    class GatewayMetadata {
        +String name
        +String gateway_endpoint
        +Option<String> auth_mode
        +Option<String> oidc_issuer
        +Option<String> edge_team_domain
        +Option<String> oidc_audience
    }
    class TlsOptions {
        +Option<PathBuf> ca
        +Option<PathBuf> cert
        +Option<PathBuf> key
        +Option<String> edge_token
        +Option<String> oidc_token
        +bool gateway_insecure
    }

    CertgenArgs ..> GatewayMetadata : "uses gateway namespace and config"
    GatewayMetadata ..> TlsOptions : "resolves cert directory via tls_dir_for_gateway"
    TlsOptions ..> TlsOptions : "with_default_paths resolves FS location"
```

Sources: [crates/openshell-server/src/certgen.rs:40-108](), [crates/openshell-cli/src/tls.rs:21-98](), [crates/openshell-bootstrap/src/metadata.rs:13-74]()

---

## Key Functions and Classes

| Entity               | Location                                      | Role                                                                                  |
|----------------------|-----------------------------------------------|---------------------------------------------------------------------------------------|
| `run` (certgen)      | [crates/openshell-server/src/certgen.rs:110-135]() | Entrypoint for `generate-certs` CLI, dispatches local or Kubernetes output modes      |
| `run_kubernetes`      | [crates/openshell-server/src/certgen.rs:156-170]() | Creates and reconciles Kubernetes Secrets and ConfigMaps for TLS and JWT              |
| `GatewayMetadata`    | [crates/openshell-bootstrap/src/metadata.rs:13-74]() | Stores CLI gateway info: endpoint, auth_mode, OIDC config, and connection parameters  |
| `TlsOptions`         | [crates/openshell-cli/src/tls.rs:21-36]()          | CLI TLS config: file paths, tokens, and cert resolution                               |
| `require_tls_materials` | [crates/openshell-cli/src/tls.rs:157-184]()      | Validates and loads CA, client cert, and key from disk                                |

Sources: [crates/openshell-server/src/certgen.rs:110-170](), [crates/openshell-bootstrap/src/metadata.rs:13-74](), [crates/openshell-cli/src/tls.rs:21-184]()

---

## End-to-End mTLS Client Bootstrap Data Flow

This diagram illustrates the lifecycle from PKI generation to client (CLI or supervisor) connection authenticated with certificates:

```mermaid
sequenceDiagram
    participant Deploy as HelmChart
    participant CertgenJob as openshell_server::certgen::run
    participant K8sAPI as KubernetesAPI
    participant Secrets as KubernetesSecrets
    participant CLI as openshell_cli::tls
    participant Gateway as OpenShellGateway
    participant Supervisor as SandboxSupervisor

    Deploy->>CertgenJob: "Start generate-certs pre-install hook"
    CertgenJob->>K8sAPI: "Create Secrets with cert and key PEMs"
    K8sAPI--)Secrets: "TLS and JWT secrets stored"
    CLI->>Secrets: "Read client TLS certificates from Secrets or local FS"
    CLI->>Gateway: "Connect via mTLS with client cert/key"
    Gateway->>Gateway: "Verify client cert signed by trusted CA"
    Supervisor->>Gateway: "Connect presenting CA cert via projected Secret"
    Gateway->>Supervisor: "Mint sandbox JWT signed with private key"
    Supervisor->>Gateway: "Present JWT on subsequent RPCs for auth"
```

Sources: [deploy/helm/openshell/templates/certgen.yaml:4-127](), [crates/openshell-server/src/certgen.rs:110-170](), [crates/openshell-cli/src/tls.rs:157-184]()

---

## Summary

OpenShell's PKI and TLS system provides strong security for all internal and external communication channels using:

- Automatic generation of a custom, self-signed CA PKI bundle.
- Kubernetes Secrets or local filesystem PEM storage, with clear idempotency and upgrade paths.
- Support for cert-manager integration during Kubernetes deployment for production-grade certificate lifecycle management.
- Multiple authentication mechanisms: mTLS primary for CLI and sandbox supervisors, OIDC for user access, and token injection for edge proxies.
- JWT signing keys for sandbox identity issuance for supervisor RPC authentication.
- Extensive CLI and gateway code handling certificate discovery, TLS configuration, and token management.

This design ensures secure, manageable gateway deployment in diverse environments from local testing to cloud-native production clusters.

Sources: [crates/openshell-server/src/certgen.rs:4-170](), [crates/openshell-cli/src/tls.rs:21-184](), [crates/openshell-bootstrap/src/metadata.rs:13-74]()

---

# Page: Kubernetes Deployment (Helm)

# Kubernetes Deployment (Helm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/helm/openshell/README.md](deploy/helm/openshell/README.md)
- [deploy/helm/openshell/README.md.gotmpl](deploy/helm/openshell/README.md.gotmpl)
- [deploy/helm/openshell/ci/values-namespace-admin.yaml](deploy/helm/openshell/ci/values-namespace-admin.yaml)
- [deploy/helm/openshell/skaffold.yaml](deploy/helm/openshell/skaffold.yaml)
- [deploy/helm/openshell/templates/_gateway-workload.tpl](deploy/helm/openshell/templates/_gateway-workload.tpl)
- [deploy/helm/openshell/templates/_helpers.tpl](deploy/helm/openshell/templates/_helpers.tpl)
- [deploy/helm/openshell/templates/clusterrole.yaml](deploy/helm/openshell/templates/clusterrole.yaml)
- [deploy/helm/openshell/templates/clusterrolebinding.yaml](deploy/helm/openshell/templates/clusterrolebinding.yaml)
- [deploy/helm/openshell/templates/gateway-config.yaml](deploy/helm/openshell/templates/gateway-config.yaml)
- [deploy/helm/openshell/templates/peer-role.yaml](deploy/helm/openshell/templates/peer-role.yaml)
- [deploy/helm/openshell/templates/role.yaml](deploy/helm/openshell/templates/role.yaml)
- [deploy/helm/openshell/templates/rolebinding.yaml](deploy/helm/openshell/templates/rolebinding.yaml)
- [deploy/helm/openshell/templates/statefulset.yaml](deploy/helm/openshell/templates/statefulset.yaml)
- [deploy/helm/openshell/tests/clusterrole_test.yaml](deploy/helm/openshell/tests/clusterrole_test.yaml)
- [deploy/helm/openshell/tests/clusterrolebinding_test.yaml](deploy/helm/openshell/tests/clusterrolebinding_test.yaml)
- [deploy/helm/openshell/tests/gateway_config_test.yaml](deploy/helm/openshell/tests/gateway_config_test.yaml)
- [deploy/helm/openshell/tests/sandbox_namespace_test.yaml](deploy/helm/openshell/tests/sandbox_namespace_test.yaml)
- [deploy/helm/openshell/tests/statefulset_client_ca_test.yaml](deploy/helm/openshell/tests/statefulset_client_ca_test.yaml)
- [deploy/helm/openshell/values.yaml](deploy/helm/openshell/values.yaml)
- [deploy/kube/gpu-manifests/nvidia-device-plugin-helmchart.yaml](deploy/kube/gpu-manifests/nvidia-device-plugin-helmchart.yaml)
- [docs/kubernetes/access-control.mdx](docs/kubernetes/access-control.mdx)
- [docs/kubernetes/ingress.mdx](docs/kubernetes/ingress.mdx)
- [docs/kubernetes/managing-certificates.mdx](docs/kubernetes/managing-certificates.mdx)
- [docs/kubernetes/openshift.mdx](docs/kubernetes/openshift.mdx)
- [docs/kubernetes/setup.mdx](docs/kubernetes/setup.mdx)

</details>



## Purpose and Scope

This page documents the official OpenShell Helm chart located in `deploy/helm/openshell` [deploy/helm/openshell/README.md:1-10](). It covers configuration via `values.yaml` [deploy/helm/openshell/values.yaml:1-155](), the gateway TOML configuration template (`templates/gateway-config.yaml`) [deploy/helm/openshell/templates/gateway-config.yaml:1-22](), workload patterns (StatefulSet vs Deployment) [deploy/helm/openshell/values.yaml:19-28](), external PostgreSQL database integration [deploy/helm/openshell/values.yaml:6-8](), cluster RBAC and ClusterRoles [deploy/helm/openshell/README.md:37-46](), `NetworkPolicy` isolation [docs/kubernetes/setup.mdx:11-17](), workspace charting, OpenShift deployment specifics, and local iterative development using Skaffold [deploy/helm/openshell/skaffold.yaml:1-32]() and k3s.

Sources: `deploy/helm/openshell/README.md:1-10`, `deploy/helm/openshell/values.yaml:1-155`, `deploy/helm/openshell/templates/gateway-config.yaml:1-23`, `docs/kubernetes/setup.mdx:11-17`, `deploy/helm/openshell/skaffold.yaml:1-32`

---

## Chart Values and Configuration (`values.yaml`)

The chart's `values.yaml` defines default parameters and customization toggles for the gateway, supervisor, sandbox runtime, and persistence layer [deploy/helm/openshell/values.yaml:1-155]().

- **Replica Count and Workload Kind**:
  ```yaml
  replicaCount: 1
  workload:
    kind: statefulset
    allowMultiReplicaStatefulSet: false
  ```
  `replicaCount` governs the number of gateway pods [deploy/helm/openshell/values.yaml:6-8](). `workload.kind` selects between `statefulset` (default for SQLite) and `deployment` (required when using an external database for multi-replica setups) [deploy/helm/openshell/values.yaml:19-28]().

- **Image Configuration**:
  Supports global defaults (`global.image.registry`, `tag`, `pullPolicy`) as well as component-specific overrides under `gateway.image`, `sandboxRuntime.image`, and `supervisor.image` [deploy/helm/openshell/values.yaml:10-71](). Image digests take precedence over tags [deploy/helm/openshell/README.md:1-50]().

- **RBAC & Service Accounts**:
  Controls whether namespaced and cluster-scoped RBAC objects are created [deploy/helm/openshell/README.md:37-46](), along with custom service account bindings.

Sources: `deploy/helm/openshell/values.yaml:1-155`, `deploy/helm/openshell/README.md:37-46`

---

## Gateway Configuration Template (`gateway-config` & `gateway.toml`)

The chart renders `templates/gateway-config.yaml`, creating a Kubernetes `ConfigMap` that populates `/etc/openshell/gateway.toml` inside the gateway container [deploy/helm/openshell/templates/gateway-config.yaml:1-22]().

- The gateway reads this TOML file upon startup [deploy/helm/openshell/templates/_gateway-workload.tpl:23-28](). CLI arguments and `OPENSHELL_*` environment variables override file settings [deploy/helm/openshell/templates/gateway-config.yaml:1-13]().
- Secret-bearing parameters (such as database connection strings or token encryption keys) are excluded from the ConfigMap and injected via Kubernetes `Secret` environment variables [deploy/helm/openshell/templates/gateway-config.yaml:10-12]().
- Test suites in `tests/gateway_config_test.yaml` validate properties such as WebSocket tunnel toggles, service hostname formatting (`service_hostname_format`), and Kubernetes resource admission parameters [deploy/helm/openshell/tests/gateway_config_test.yaml:16-118]().

Sources: `deploy/helm/openshell/templates/gateway-config.yaml:1-23`, `deploy/helm/openshell/templates/_gateway-workload.tpl:23-28`, `deploy/helm/openshell/tests/gateway_config_test.yaml:16-118`

---

## StatefulSet vs Deployment Workload Patterns

Depending on persistence and scaling requirements, the chart provisions the gateway workload as either a `StatefulSet` or a `Deployment`:

- **StatefulSet (`templates/statefulset.yaml`)**: Used by default when `workload.kind` is set to `statefulset` [deploy/helm/openshell/values.yaml:19-23](). It mounts a persistent volume claim (`openshell-data`) using a `volumeClaimTemplate` to provide dedicated SQLite storage per pod [deploy/helm/openshell/templates/statefulset.yaml:21-31]().
- **Deployment**: Utilized when deploying multi-replica gateways backed by an external shared database (`server.externalDbSecret`) [deploy/helm/openshell/values.yaml:19-23](). Pod IP extraction and peer endpoint environment variables are configured dynamically in the pod template [deploy/helm/openshell/templates/_gateway-workload.tpl:81-88]().

Sources: `deploy/helm/openshell/values.yaml:19-28`, `deploy/helm/openshell/templates/statefulset.yaml:1-32`, `deploy/helm/openshell/templates/_gateway-workload.tpl:81-88`

---

## External PostgreSQL and Multi-Replica Operation

To run multiple gateway replicas safely, state must be centralized outside local SQLite instances [deploy/helm/openshell/values.yaml:6-8]().

- Setting `server.externalDbSecret` instructs the gateway to read its database connection URI from the specified Kubernetes Secret (`uri` key) [deploy/helm/openshell/templates/_gateway-workload.tpl:120-126]().
- Ephemeral PostgreSQL fixtures and integration tests leverage these connection parameters to verify multi-replica consensus, token leasing, and state store synchronization [deploy/helm/openshell/skaffold.yaml:139-140]().

Sources: `deploy/helm/openshell/values.yaml:6-8`, `deploy/helm/openshell/templates/_gateway-workload.tpl:120-126`, `deploy/helm/openshell/skaffold.yaml:139-140`

---

## RBAC, ServiceAccounts, and ClusterRoles

The Helm chart splits permissions between namespaced resources and cluster-scoped prerequisites:

- **Cluster-Scoped Objects**: A `ClusterRole` and `ClusterRoleBinding` (named `<fullname>-node-reader-<namespace>`) are created to allow node discovery, runtime class inspection, and `TokenReview` verification [deploy/helm/openshell/README.md:37-46](), [deploy/helm/openshell/templates/clusterrole.yaml:22-40]().
- **Namespace-Admin Split**: On clusters where cluster-scoped objects are managed independently, `rbac.clusterScoped.create` can be set to `false`, allowing cluster administrators to apply the cluster role once while namespace administrators handle chart deployments [deploy/helm/openshell/README.md:48-78]().
- **Sandbox RBAC**: In the default `shared` workspace mode, a namespaced `Role` grants permissions over Agent Sandbox custom resources (`agents.x-k8s.io`) [deploy/helm/openshell/README.md:81-87]().

Sources: `deploy/helm/openshell/README.md:37-144`, `deploy/helm/openshell/templates/clusterrole.yaml:1-154`

---

## NetworkPolicy Enforcement and Security

Network isolation is critical for securing AI agent sandboxes:

- The chart and Kubernetes compute driver automatically provision namespace-wide `NetworkPolicy` objects that isolate sandbox workloads [docs/kubernetes/setup.mdx:11-17]().
- Ingress is restricted exclusively to trusted supervisor pods connecting on the workload boundary port [docs/kubernetes/setup.mdx:28-34](). Egress is mediated by the supervisor proxy [docs/kubernetes/setup.mdx:28-34]().
- **Prerequisite**: The cluster's CNI *must* actively enforce `NetworkPolicy` for both ingress and egress [docs/kubernetes/setup.mdx:11-17](). Unenforced networks allow sandbox workloads to bypass policy restrictions [docs/kubernetes/setup.mdx:11-17]().

Sources: `docs/kubernetes/setup.mdx:11-34`, `deploy/helm/openshell/templates/clusterrole.yaml:123-126`

---

## Workspace Chart and Multi-Namespace Deployment

OpenShell supports three workspace modes under `server.drivers.kubernetes.workspaceMode`: `shared`, `managed`, and `operator` [deploy/helm/openshell/templates/clusterrole.yaml:5-6]() (see also [5.5 Kubernetes Driver]()).

- **Shared Mode**: All sandboxes execute within a single release namespace, using resource name prefixing (`{workspace}--{name}`) to prevent collisions.
- **Managed and Operator Modes**: The gateway dynamically creates or manages dedicated namespaces (`openshell-{gateway_id}-{workspace}`) [deploy/helm/openshell/templates/clusterrole.yaml:63-66]().
- **Split Releases**: For platform-managed deployments, the primary gateway chart can be installed with `workspaceResources.enabled=false`, while the auxiliary `openshell-workspace` chart is deployed separately into each workspace namespace [deploy/helm/openshell/README.md:12-19]().

Sources: `deploy/helm/openshell/README.md:12-19`, `deploy/helm/openshell/templates/clusterrole.yaml:5-81`

---

## OpenShift Deployment Considerations

Deploying OpenShell on OpenShift requires attention to Security Context Constraints (SCC) and restricted security policies:

- Shared supervisor and gateway pods adhere to restricted pod security contexts (non-root UIDs, `runAsUser: 65534`, and `RuntimeDefault` seccomp profiles) [deploy/helm/openshell/values.yaml:121-132]().
- Workspace namespaces require appropriate SCC UID/GID range annotations, read by the gateway via namespace inspection permissions [deploy/helm/openshell/templates/clusterrole.yaml:49-52]().

Sources: `deploy/helm/openshell/values.yaml:117-132`, `deploy/helm/openshell/templates/clusterrole.yaml:49-52`

---

## Skaffold and k3s Local Development Loop

Developers can run an iterative local Kubernetes loop using Skaffold and k3s/k3d [deploy/helm/openshell/skaffold.yaml:1-32]():

- `skaffold.yaml` defines custom build commands that stage Rust binaries locally on the host and build container images (`openshell/gateway`, `openshell/supervisor`, `openshell/sandbox`) without pushing to remote registries [deploy/helm/openshell/skaffold.yaml:19-75]().
- Running `mise run helm:skaffold:dev` compiles code changes, updates Helm releases locally, and port-forwards gateway endpoints for testing [deploy/helm/openshell/skaffold.yaml:10-12]().

Sources: `deploy/helm/openshell/skaffold.yaml:1-169`

---

## System Components and Code Mapping

The following diagrams bridge natural language concepts to concrete Helm templates, configuration files, and runtime code entities.

### Architecture to Code Mapping

```mermaid
flowchart TB
  subgraph NaturalLanguage["Natural Language Concepts"]
    GatewayValues["Helm values.yaml"]
    ConfigTemplate["gateway-config ConfigMap"]
    GatewayWorkload["Gateway StatefulSet / Deployment"]
    ClusterRBAC["ClusterRole & ClusterRoleBinding"]
    NetworkIsolation["NetworkPolicy Isolation"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    ValuesYaml["deploy/helm/openshell/values.yaml"]
    GatewayConfigYaml["deploy/helm/openshell/templates/gateway-config.yaml"]
    StatefulSetTpl["deploy/helm/openshell/templates/statefulset.yaml"]
    ClusterRoleTpl["deploy/helm/openshell/templates/clusterrole.yaml"]
    DriverEngine["crates/openshell-driver-kubernetes/src/driver.rs"]
  end

  GatewayValues --> ValuesYaml
  ConfigTemplate --> GatewayConfigYaml
  GatewayWorkload --> StatefulSetTpl
  ClusterRBAC --> ClusterRoleTpl
  NetworkIsolation --> DriverEngine
```

Sources: `deploy/helm/openshell/values.yaml`, `deploy/helm/openshell/templates/gateway-config.yaml`, `deploy/helm/openshell/templates/statefulset.yaml`, `deploy/helm/openshell/templates/clusterrole.yaml`, `crates/openshell-driver-kubernetes/src/driver.rs`

### Deployment Data Flow

```mermaid
flowchart LR
  SkaffoldDev["skaffold.yaml"] --> DockerBuild["tasks/scripts/docker-build-image.sh"]
  DockerBuild --> HelmChart["deploy/helm/openshell Chart"]
  HelmChart --> ConfigMapGen["templates/gateway-config.yaml"]
  HelmChart --> WorkloadGen["templates/statefulset.yaml / deployment.yaml"]
  ConfigMapGen --> GatewayPod["openshell-gateway Pod"]
  WorkloadGen --> GatewayPod
  GatewayPod --> K8sDriver["openshell-driver-kubernetes"]
  K8sDriver --> SandboxCR["agents.x-k8s.io Sandbox CR"]
  SandboxCR --> SupervisorPod["Supervisor Pod"]
  SupervisorPod --> NetPolicy["NetworkPolicy"]
```

Sources: `deploy/helm/openshell/skaffold.yaml`, `deploy/helm/openshell/templates/gateway-config.yaml`, `deploy/helm/openshell/templates/statefulset.yaml`, `crates/openshell-driver-kubernetes/src/driver.rs`

---

# Page: Server Persistence Layer

# ServerPersistenceLayer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-ocsf/src/test_support.rs](crates/openshell-ocsf/src/test_support.rs)
- [crates/openshell-server/src/auth/audit/test_support.rs](crates/openshell-server/src/auth/audit/test_support.rs)
- [crates/openshell-server/src/grpc/mutation_replay.rs](crates/openshell-server/src/grpc/mutation_replay.rs)
- [crates/openshell-server/src/grpc/mutation_replay/ordinary.rs](crates/openshell-server/src/grpc/mutation_replay/ordinary.rs)
- [crates/openshell-server/src/grpc/mutation_replay/ordinary/tests.rs](crates/openshell-server/src/grpc/mutation_replay/ordinary/tests.rs)
- [crates/openshell-server/src/grpc/mutation_replay/streaming.rs](crates/openshell-server/src/grpc/mutation_replay/streaming.rs)
- [crates/openshell-server/src/grpc/mutation_replay/tests.rs](crates/openshell-server/src/grpc/mutation_replay/tests.rs)
- [crates/openshell-server/src/persistence/mod.rs](crates/openshell-server/src/persistence/mod.rs)
- [crates/openshell-server/src/persistence/postgres.rs](crates/openshell-server/src/persistence/postgres.rs)
- [crates/openshell-server/src/persistence/sqlite.rs](crates/openshell-server/src/persistence/sqlite.rs)
- [crates/openshell-server/src/persistence/tests.rs](crates/openshell-server/src/persistence/tests.rs)
- [crates/openshell-server/src/provider_refresh.rs](crates/openshell-server/src/provider_refresh.rs)
- [crates/openshell-supervisor/src/endpoint_status.rs](crates/openshell-supervisor/src/endpoint_status.rs)
- [crates/openshell-supervisor/src/provider_readiness.rs](crates/openshell-supervisor/src/provider_readiness.rs)

</details>



The Server Persistence Layer manages the durable storage of OpenShell gateway state, including sandbox metadata, provider credentials, system settings, and security policies. It provides a unified `Store` abstraction to interact with the underlying database, transparently supporting both SQLite and PostgreSQL backends. This layer implements optimistic concurrency control, supports migrations, and includes specialized persistence for policy revisions and provider credential refresh state. Additionally, it maintains an in-memory index cache for sandbox lookups to optimize performance under load.

## Architecture Overview

At the heart of the persistence layer is the `Store` enum, which dispatches calls to either `SqliteStore` or `PostgresStore` implementations, chosen based on configuration [crates/openshell-server/src/persistence/mod.rs:1-29](). The server initializes one global `Store` instance and shares it across gRPC services via the `ServerState`.

Title: "Persistence Store Architecture"
```mermaid
flowchart TD
    subgraph "Physical Storage"
        SQLiteDB["SqliteConnection"]
        PostgresDB["PgPool"]
    end

    subgraph "Persistence Layer [crates/openshell-server/src/persistence]"
        StoreEnum["Store"]
        SqliteStoreStruct["SqliteStore"]
        PostgresStoreStruct["PostgresStore"]
        ObjectRecordStruct["ObjectRecord"]
        PersistenceErrorEnum["PersistenceError"]
    end

    SQLiteDB --> SqliteStoreStruct
    PostgresDB --> PostgresStoreStruct
    SqliteStoreStruct -->|implements| StoreEnum
    PostgresStoreStruct -->|implements| StoreEnum
    StoreEnum --> ObjectRecordStruct
    StoreEnum -.-> PersistenceErrorEnum
```

Sources: [crates/openshell-server/src/persistence/mod.rs:1-29](), [crates/openshell-server/src/persistence/sqlite.rs:49-58](), [crates/openshell-server/src/persistence/postgres.rs:41-48]()

## The Store Abstraction

The `Store` abstraction covers common CRUD operations over a unified `objects` table, which stores diverse resources distinguished by their `object_type`. Key fields include `id`, `name`, `workspace`, and the protobuf-encoded `payload`. Metadata such as `created_at_ms`, `updated_at_ms`, labels (as JSON), and an optimistic concurrency `resource_version` are also managed [crates/openshell-server/src/persistence/mod.rs:107-122]().  

Operations support filtering by workspace or labels, pagination using keyset cursors, and atomic conditional writes (compare-and-swap semantics).

### Write Conditions and Concurrency Control

The persistence layer uses the `WriteCondition` enum to control write semantics [crates/openshell-server/src/persistence/mod.rs:185-210]():

- `MustCreate` ensures insertion succeeds only if the object does not yet exist; useful for leader leases or exclusive claims.
- `MatchResourceVersion(u64)` performs updates only if the current version matches the supplied one, preventing lost update races.
- `Unconditional` performs upsert semantics without version checks.

Conflicts or unique violations are returned as `PersistenceError::Conflict` or `PersistenceError::UniqueViolation`, respectively. Expected conflicts (e.g., losing a `MustCreate` race) are not marked as errors in tracing spans to avoid noise during normal concurrency [crates/openshell-server/src/persistence/mod.rs:74-83](), [crates/openshell-server/src/persistence/tests.rs:39-79]().

### Backend Support

OpenShell supports two primary database backends, configurable via the database URL scheme:

- **SQLite**: Used by default for local or single-node deployments. Supports in-memory mode for testing, and automatically hardens on-disk database files to be owner-only permission-restricted for security [crates/openshell-server/src/persistence/sqlite.rs:49-58](). To optimize performance under heavy write loads (e.g., SSH session token minting), it employs WAL journaling with `synchronous=FULL` for critical writes, and a relaxed `synchronous=NORMAL` pool for less critical writes [crates/openshell-server/src/persistence/sqlite.rs:123-142]().

- **PostgreSQL**: Recommended for production and multi-replica setups. Utilizes a connection pool with configurable max connections. Supports advisory locks to serialize cross-object mutations safely [crates/openshell-server/src/persistence/postgres.rs:41-48]().

Sources: [crates/openshell-server/src/persistence/mod.rs:185-210](), [crates/openshell-server/src/persistence/sqlite.rs:49-142](), [crates/openshell-server/src/persistence/postgres.rs:41-48](), [crates/openshell-server/src/persistence/tests.rs:39-79]()

## Data Flow and Entity Model

The persistence layer converts between raw database records and Protobuf messages used in server logic. Objects stored include sandboxes, policies, providers, and credential refresh states.

Title: "Persistence Entity Model and Data Flow"
```mermaid
graph LR
    subgraph "PersistenceDB"
        ObjectsTable["objects_table"]
    end

    subgraph "Persistence Entities [crates/openshell-server/src/persistence]"
        ObjectRecord["ObjectRecord"]
        PolicyRecord["PolicyRecord"]
        DraftChunkRecord["DraftChunkRecord"]
    end

    subgraph "Policy Store Logic [crates/openshell-server/src/policy_store.rs]"
        AtomicPolicyRevisionWrite["AtomicPolicyRevisionWrite"]
        ProjectPolicyRevision["project_policy_revision_onto_sandbox"]
    end

    ObjectsTable --> ObjectRecord
    ObjectRecord -->|typed as| PolicyRecord
    ObjectRecord -->|typed as| DraftChunkRecord
    AtomicPolicyRevisionWrite --> PolicyRecord
    AtomicPolicyRevisionWrite --> ProjectPolicyRevision
    ProjectPolicyRevision --> PolicyRecord
```

Each stored object contains a protobuf-encoded payload. The policy store adds semantics for atomic writes that project annotations onto sandbox metadata atomically and maintain policy versioning consistency. The draft system supports incremental policy changes proposed by agents [crates/openshell-server/src/policy_store.rs:1-150]().

Sources: [crates/openshell-server/src/persistence/mod.rs:107-122](), [crates/openshell-server/src/persistence/mod.rs:185-210](), [crates/openshell-server/src/policy_store.rs:1-150]()

## Database Migrations

Schema migrations are embedded and run automatically on server startup to evolve the database layout.

- **SQLite migrations** are located in the `./migrations/sqlite` directory and embedded via `SQLITE_MIGRATOR` [crates/openshell-server/src/persistence/sqlite.rs:28-36]().
- **Postgres migrations** reside in `./migrations/postgres` and are embedded via `POSTGRES_MIGRATOR` [crates/openshell-server/src/persistence/postgres.rs:29-37]().

Migrations include data transformations such as legacy time field updates applied within transaction blocks and guarded by advisory locks (Postgres) or serialized via application logic (SQLite) to prevent conflicts [crates/openshell-server/src/persistence/sqlite.rs:123-142](), [crates/openshell-server/src/persistence/postgres.rs:41-135]().

Sources: [crates/openshell-server/src/persistence/sqlite.rs:28-36](), [crates/openshell-server/src/persistence/postgres.rs:29-37]()

## Policy Store

The `PolicyStoreExt` trait extends the base store with specialized methods for managing sandbox security policies and draft chunks [crates/openshell-server/src/persistence/tests.rs:4-10](). 

Key features:
- Atomic creation of policy revisions, projecting annotations onto sandbox metadata with optional backfilling of the initial static policy.
- Pagination and retrieval of policies by version.
- Updating policy loading status and superseding older policies.
- Managing draft policy chunks applied incrementally and evaluated before committing.

These abstractions enable the policy subsystem to safely manage evolving security declarations tied to sandboxes.

Sources: [crates/openshell-server/src/persistence/tests.rs:4-10](), [crates/openshell-server/src/policy_store.rs:1-150]()

## Provider Credential Refresh State Persistence

To manage the lifecycle of dynamic credentials tied to providers (e.g., OAuth tokens), the persistence layer stores refresh states as first-class objects [crates/openshell-server/src/provider_refresh.rs:4-48]().

Highlights include:
- Refresh states are scoped by the provider ID to isolate namespace and avoid cross-contamination.
- Names for refresh objects encode the provider ID and credential keys (hex-encoded) for uniqueness.
- Updates use version-matching semantics to avoid race conditions in concurrent refresh operations.
- Functions support listing all refresh states keyed by provider, creating new refresh states atomically, and replacing only if the current version matches [crates/openshell-server/src/provider_refresh.rs:97-174]().

This persistence design ensures continuous, secure credential rotation in high-availability scenarios.

Sources: [crates/openshell-server/src/provider_refresh.rs:4-48](), [crates/openshell-server/src/provider_refresh.rs:97-174]()

## Sandbox Index Cache

The server maintains an in-memory `SandboxIndex` to cache frequently accessed sandbox metadata. This index reduces database load and accelerates operations like gRPC log streaming and policy evaluation by avoiding repeated DB reads.

The cache tracks sandbox state grouped by workspace and sandbox ID, exposing fast lookups and event-driven updates to maintain consistency between in-memory and persisted state.

Sources: [crates/openshell-server/src/grpc/mutation_replay/tests.rs:38-52]()

---

## Summary Diagram

This overview diagram depicts key system names mapped to their main code entities, bridging natural language concepts with concrete Rust types and modules.

Title: "System to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Persistence Module [crates/openshell-server/src/persistence]"
        Store["Store"]
        Sqlite["SqliteStore"]
        Postgres["PostgresStore"]
        ObjectRec["ObjectRecord"]
        PersistenceErr["PersistenceError"]
    end

    subgraph "Policy Store [crates/openshell-server/src/policy_store.rs]"
        AtomicWrite["AtomicPolicyRevisionWrite"]
        PolicyUtils["project_policy_revision_onto_sandbox"]
    end

    subgraph "Provider Refresh [crates/openshell-server/src/provider_refresh.rs]"
        RefreshState["StoredProviderCredentialRefreshState"]
        RefreshFns["create_refresh_state"]
    end

    subgraph "Data Flow"
        Store --> Sqlite
        Store --> Postgres
        Sqlite --> ObjectRec
        Postgres --> ObjectRec
        ObjectRec -.-> PersistenceErr
        AtomicWrite --> PolicyUtils
        Store -.uses.-> AtomicWrite
        Store -.uses.-> RefreshState
        RefreshState -.uses.-> Store
    end
```

Sources:  
- [crates/openshell-server/src/persistence/mod.rs:25-122]()  
- [crates/openshell-server/src/persistence/sqlite.rs:49-58]()  
- [crates/openshell-server/src/persistence/postgres.rs:41-48]()  
- [crates/openshell-server/src/policy_store.rs:1-150]()  
- [crates/openshell-server/src/provider_refresh.rs:25-54]()

---

The Server Persistence Layer is critical for the correctness, data integrity, and scalability of the OpenShell gateway, supporting both lightweight development setups and production-ready highly available clusters via robust backends, migrations, and concurrency control.

---

# Page: Cluster Debugging and Troubleshooting Gateways

# Cluster Debugging and Troubleshooting Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/config.rs](crates/openshell-core/src/config.rs)
- [crates/openshell-gateway/src/lib.rs](crates/openshell-gateway/src/lib.rs)
- [crates/openshell-server/src/cli.rs](crates/openshell-server/src/cli.rs)
- [crates/openshell-server/src/compute/mod.rs](crates/openshell-server/src/compute/mod.rs)
- [crates/openshell-server/src/config_file.rs](crates/openshell-server/src/config_file.rs)
- [crates/openshell-server/src/lib.rs](crates/openshell-server/src/lib.rs)
- [crates/openshell-supervisor-network/src/l7/middleware.rs](crates/openshell-supervisor-network/src/l7/middleware.rs)
- [crates/openshell-supervisor-network/src/l7/token_grant_injection.rs](crates/openshell-supervisor-network/src/l7/token_grant_injection.rs)
- [docs/how-it-works/gateways/configuration.mdx](docs/how-it-works/gateways/configuration.mdx)
- [docs/observability/accessing-logs.mdx](docs/observability/accessing-logs.mdx)
- [docs/observability/logging.mdx](docs/observability/logging.mdx)
- [docs/observability/ocsf-json-export.mdx](docs/observability/ocsf-json-export.mdx)
- [docs/security/best-practices.mdx](docs/security/best-practices.mdx)
- [docs/tutorials/first-network-policy.mdx](docs/tutorials/first-network-policy.mdx)
- [docs/tutorials/github-push-access.mdx](docs/tutorials/github-push-access.mdx)
- [skills/debug-openshell-cluster/SKILL.md](skills/debug-openshell-cluster/SKILL.md)

</details>



This page documents the debug workflow encapsulated in the `debug-openshell-cluster` skill, methods for accessing key logs, common gateway failure patterns, and recovery strategies for OpenShell gateway clusters. It is targeted at operators and developers diagnosing gateway health failures, startup issues, and runtime errors across supported compute drivers: Docker, Podman, Kubernetes, VM, and external drivers.

## Purpose and Scope

- Provide a structured workflow for pinpointing gateway cluster failures based on `skills/debug-openshell-cluster/SKILL.md`.
- Detail access to gateway, supervisor, sandbox logs, and structured OCSF telemetry.
- Explain common failure symptoms by platform and driver, mapping them to codebase configuration and server execution entities.
- Describe recovery techniques relevant to gateways, sandbox startup, compute drivers, and middleware.
- Reference key classes, functions, and configuration structures in `openshell-server` and `openshell-core`.

Sources: [skills/debug-openshell-cluster/SKILL.md:1-51]()

---

## 1. Diagnostic Workflow: `debug-openshell-cluster` Skill

The `debug-openshell-cluster` skill (`[skills/debug-openshell-cluster/SKILL.md:2-3]`) defines a deterministic, step-by-step diagnostic procedure for operators to troubleshoot unhealthy or unreachable OpenShell gateway deployments. 

### Key Steps in the Workflow

1. **CLI Reachability Check:**  
   Validate endpoint connectivity using `openshell gateway list`, `openshell gateway info`, and `openshell status` [skills/debug-openshell-cluster/SKILL.md:57-62](). Failures indicate a stopped gateway service, network port blockage, or TLS trust mismatch. Direct target overrides use `--gateway-endpoint <url>` [skills/debug-openshell-cluster/SKILL.md:64-68]().
2. **Compute Platform Identification:**  
   Determine the underlying compute driver (`docker`, `podman`, `kubernetes`, `vm`, or custom out-of-tree socket) via `[crates/openshell-server/src/cli.rs:164-173]()` configuration or environment detection.
3. **Gateway Startup & Configuration Preflight:**  
   Inspect initialization logs for errors during listener binding, TOML parsing (`[crates/openshell-server/src/config_file.rs:40-80]()`), TLS/PKI provisioning, and database pool admission (`[crates/openshell-server/src/cli.rs:131-162]()`).
4. **Compute Driver Diagnostics:**  
   Inspect container or pod runtimes using platform tooling (`docker logs`, `podman logs`, `kubectl logs`) corresponding to the runtime driver instantiated by `ComputeDriverRegistry` (`[crates/openshell-server/src/compute/mod.rs:85-95]()`).
5. **Supervisor and Middleware Verification:**  
   Examine supervisor process status (`openshell-supervisor`) and middleware execution chains (`[crates/openshell-supervisor-network/src/l7/middleware.rs:31-52]()`) to catch asynchronous startup failures, binary sideloading issues, or proxy policy rejections.
6. **Authentication and Security Validation:**  
   Verify mTLS client certificates, OIDC bearer tokens, and gateway-minted sandbox JWTs.

Sources: [skills/debug-openshell-cluster/SKILL.md:6-78](), [crates/openshell-server/src/cli.rs:26-177]()

### Diagram: Diagnostic Workflow from Natural Language to Code and CLI Entities

```mermaid
flowchart TD
    A["NaturalLanguage: Gateway Unreachable or Sandbox Pending"] --> B["Step 1: Check CLI Reachability"]
    B --> C["Step 2: Identify Compute Platform"]
    C --> D["Step 3: Inspect Gateway Startup"]
    D --> E["Step 4: Platform Logs"]
    E --> F["Step 5: Supervisor & Middleware"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        CliParser["Cli struct\n[crates/openshell-server/src/cli.rs:31-40]"]
        ConfigLoader["ConfigFile struct\n[crates/openshell-server/src/config_file.rs:42-52]"]
        DriverRegistry["ComputeDriverRegistry\n[crates/openshell-server/src/compute/mod.rs:85-89]"]
        ServerRuntime["run_server()\n[crates/openshell-server/src/lib.rs]"]
        MiddlewareRunner["ChainRunner\n[crates/openshell-supervisor-network/src/l7/middleware.rs:31-52]"]
    end

    B --> CliParser
    C --> DriverRegistry
    D --> ConfigLoader
    D --> ServerRuntime
    F --> MiddlewareRunner
```
**Sources:** [skills/debug-openshell-cluster/SKILL.md:56-102](), [crates/openshell-server/src/cli.rs:31-40](), [crates/openshell-server/src/config_file.rs:42-52](), [crates/openshell-server/src/compute/mod.rs:85-89](), [crates/openshell-supervisor-network/src/l7/middleware.rs:31-52]()

---

## 2. Accessing Logs and Observability Layers

OpenShell exposes multi-tier logging across the gateway, container supervisors, and sandboxes, integrating standard Rust `tracing` output with structured [OCSF (Open Cybersecurity Schema Framework v1.8.0)](https://ocsf.io) event logging (`[docs/observability/logging.mdx:25-30]()`).

### 2.1 Gateway Logs and Metrics
Gateway operational events—including TLS certificate reloads, gRPC listener bindings, database pool acquisition, and interceptor authorizations—are emitted via standard stdout/stderr streams collected by `systemd` (`journalctl -u openshell-gateway.service`) or Kubernetes pod logs (`kubectl logs`) [skills/debug-openshell-cluster/SKILL.md:70-76]().

### 2.2 Supervisor Container Logs
Supervisors manage sandbox processes inside isolation containers or pods. They capture binary sideloading, network proxy mediation, and lifecycle phases:
- **Docker/Podman:** `docker logs <container-id>` or `podman logs <container-id>` [skills/debug-openshell-cluster/SKILL.md:10-40]()
- **Kubernetes:** `kubectl logs <pod-name> -c agent` [skills/debug-openshell-cluster/SKILL.md:10-40]()

### 2.3 Sandbox gRPC Log Streaming and OCSF Shorthand
Sandboxes push logs via gRPC back to the gateway. Operators can stream these logs using the CLI:
```bash
openshell logs <sandbox_name> --source sandbox
```
Structured events use an `OCSF` tag prefix for real-time scanning (e.g., `OCSF NET:OPEN [MED] DENIED ...`) [docs/observability/logging.mdx:29-40](). For SIEM integration, full OCSF JSON records can be exported via `[openshell.gateway.ocsf_log]` configuration in `gateway.toml` [docs/observability/ocsf-json-export.mdx:10-18]().

Sources: [docs/observability/logging.mdx:10-67](), [docs/observability/ocsf-json-export.mdx:10-25]()

---

## 3. Common Gateway Failures and Recovery

The following table catalogs common gateway and sandbox deployment failures, their underlying codebase or configuration triggers, and recovery steps.

| Symptom / Error | Probable Cause | Recovery / Code Reference |
|---|---|---|
| `No active gateway` | Gateway endpoint not registered in client state. | Register via `openshell gateway add <endpoint>` [skills/debug-openshell-cluster/SKILL.md:72](). |
| Connection refused | Gateway process down, bind port mismatch, or firewall block. | Verify `bind_address` and `port` in `[openshell.gateway]` (`[crates/openshell-server/src/cli.rs:90-100]()`). |
| TLS verification error | Mismatched client CA bundle or expired gateway certs. | Check certificate paths or re-run PKI bootstrap (`certgen`). |
| `Unauthenticated` response | Missing or expired OIDC bearer token / gateway JWT. | Execute `openshell gateway login` [skills/debug-openshell-cluster/SKILL.md:77](). |
| Compute driver probe failure | Unrecognized driver name or missing compiled-in feature. | Verify `compute_driver` setting in `gateway.toml` matches drivers installed by `install_default_compute_drivers` (`[crates/openshell-gateway/src/lib.rs:70-88]()`). |
| Sandbox creation pending | Kubernetes scheduling failure, missing PVC, or image pull block. | Inspect Kubernetes events and `imagePullSecrets` via `kubectl describe pod`. |
| Supervisor middleware failure | Interceptor/middleware plugin crash or auth rejection. | Review middleware chain runner logs (`[crates/openshell-supervisor-network/src/l7/middleware.rs:31-75]()`). |

Sources: [skills/debug-openshell-cluster/SKILL.md:70-78](), [crates/openshell-gateway/src/lib.rs:70-88](), [crates/openshell-server/src/cli.rs:90-100]()

### Diagram: Failure Symptom to Code and Configuration Entities

```mermaid
graph TD
    Symptom["Runtime Failure / Symptom\n(e.g., Driver Mismatch, Auth Denial)"] --> ConfigFile["ConfigFile Parser\n[crates/openshell-server/src/config_file.rs]"]
    ConfigFile --> GatewayServer["Gateway Server Runtime\n[crates/openshell-server/src/lib.rs]"]
    GatewayServer --> DriverRegistry["ComputeDriverRegistry\n[crates/openshell-server/src/compute/mod.rs]"]
    DriverRegistry --> ComputeDriverInstance["ComputeDriverInstance\n[crates/openshell-gateway/src/lib.rs]"]
    ComputeDriverInstance --> Supervisor["Supervisor Process / Container"]
```
**Sources:** [crates/openshell-server/src/config_file.rs:40-100](), [crates/openshell-server/src/lib.rs:16-56](), [crates/openshell-server/src/compute/mod.rs:85-95](), [crates/openshell-gateway/src/lib.rs:70-120]()

---

## 4. Implementation Highlights and Recovery Architecture

### Configuration Preflight and Validation
Before binding network listeners, the gateway executes configuration validation through `ConfigPreflightArgs` (`[crates/openshell-server/src/cli.rs:58-71]()`), verifying TOML syntax, database connection strings, and compute driver requirements without starting the full server loop.

### Database Pool and Mutation Guards
Postgres and SQLite persistence layers manage concurrent transactions using configurable ceilings (`db_max_connections`, `db_lock_max_connections`) (`[crates/openshell-server/src/cli.rs:134-162]()`). Exhausting these pools leads to request queueing and admission timeouts. Inspect connection counts and WAL mode health (`[docs/how-it-works/gateways/configuration.mdx:22-25]`) during high load or deadlock scenarios.

### Policy Enforcement and Fail-Closed Safeguards
When sandbox policies fail validation or communication with OPA engine modules breaks down, the gateway enforces safety mechanisms controlled by `PolicyValidationFailureMode` (`[crates/openshell-core/src/config.rs:77-87]()`). Operators can select between `fail_closed` (blocking egress until a valid generation is loaded) and `retain_last_valid`.

Sources: [crates/openshell-server/src/cli.rs:58-162](), [crates/openshell-core/src/config.rs:77-87](), [docs/how-it-works/gateways/configuration.mdx:22-25]()

---

## Summary Reference

| Component / Utility | Code / Configuration Pointer |
|---|---|
| `debug-openshell-cluster` Skill | `[skills/debug-openshell-cluster/SKILL.md:1-1624]()` |
| CLI & Server Startup Arguments | `[crates/openshell-server/src/cli.rs:26-177]()` |
| TOML Configuration Loader | `[crates/openshell-server/src/config_file.rs:40-100]()` |
| Compute Driver Registry | `[crates/openshell-server/src/compute/mod.rs:85-95]()` |
| Gateway Server Binary Composition | `[crates/openshell-gateway/src/lib.rs:70-88]()` |
| Supervisor L7 Middleware Chain | `[crates/openshell-supervisor-network/src/l7/middleware.rs:31-75]()` |

Sources: [skills/debug-openshell-cluster/SKILL.md:1-1624](), [crates/openshell-server/src/cli.rs:26-177](), [crates/openshell-server/src/config_file.rs:40-100](), [crates/openshell-server/src/compute/mod.rs:85-95](), [crates/openshell-gateway/src/lib.rs:70-88](), [crates/openshell-supervisor-network/src/l7/middleware.rs:31-75]()

---

# Page: Sandbox System

# Sandbox System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/Cargo.toml](crates/openshell-core/Cargo.toml)
- [crates/openshell-crypto/README.md](crates/openshell-crypto/README.md)
- [crates/openshell-sandbox/Cargo.toml](crates/openshell-sandbox/Cargo.toml)
- [crates/openshell-sandbox/src/lib.rs](crates/openshell-sandbox/src/lib.rs)
- [crates/openshell-sandbox/src/main.rs](crates/openshell-sandbox/src/main.rs)
- [crates/openshell-sandbox/src/sandbox/linux/landlock.rs](crates/openshell-sandbox/src/sandbox/linux/landlock.rs)
- [crates/openshell-sandbox/src/sandbox/linux/mod.rs](crates/openshell-sandbox/src/sandbox/linux/mod.rs)
- [crates/openshell-server/src/tls.rs](crates/openshell-server/src/tls.rs)
- [crates/openshell-supervisor-network/Cargo.toml](crates/openshell-supervisor-network/Cargo.toml)
- [crates/openshell-supervisor-network/src/l7/tls.rs](crates/openshell-supervisor-network/src/l7/tls.rs)

</details>



The sandbox system provides isolated execution environments for AI agents and user workloads. It creates a secure runtime boundary orchestrated by the `openshell-sandbox` supervisor binary [crates/openshell-sandbox/src/main.rs:4-60](). This boundary enforces policy-driven isolation leveraging Linux kernel mechanisms such as Landlock LSM (Linux Security Module), seccomp BPF for syscall filtering, and network namespaces, complemented by userspace enforcement including an HTTP CONNECT proxy integrated with the OPA (Open Policy Agent) engine. The supervisor manages sandbox lifecycle phases including policy loading, network isolation setup, process launching, privilege dropping, and real-time log streaming back to the gateway.

This page offers a high-level overview of the sandbox system architecture and its key concepts. For comprehensive technical details and code-level descriptions, please consult the following child pages which cover distinct subsystems of the sandbox system:

- [Sandbox Architecture](#6.1)
- [Supervisor Processes and Sessions](#6.2)
- [Isolation Backends and Enforcement](#6.3)
- [Network Isolation and Mediation](#6.4)
- [HTTP CONNECT Proxy and L7 Inspection](#6.5)
- [Log Streaming and Observability](#6.6)
- [OCSF Audit Logging](#6.7)

---

## Purpose and Scope

The sandbox system’s goal is to safely execute untrusted workloads with strong isolation guarantees. It achieves this by combining kernel-level sandboxing techniques with supervised environment controls. The `openshell-sandbox` binary takes on the role of the supervisor process, typically running as PID 1 within the sandbox container, and orchestrates:

- Enforcement of filesystem access policies using Landlock [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:4-50]().
- Application of syscall filtering rules through seccomp [crates/openshell-sandbox/src/sandbox/linux/seccomp.rs]().
- Network traffic isolation using Linux network namespaces supplemented by a user-space proxy [crates/openshell-supervisor-network/Cargo.toml:5-10]().
- Injection and management of credential and provider environment variables.
- Integration with the gateway and telemetry subsystems for policy synchronization and observability.

The system provides defense-in-depth: static policies (e.g., filesystem and process identity) are locked at sandbox startup, while network isolation and L7 protocol inspection policies can be hot-reloaded dynamically. For detailed architecture specifics, see [Sandbox Architecture](#6.1).

Sources: [crates/openshell-sandbox/src/lib.rs:4-27](), [crates/openshell-sandbox/src/main.rs:52-60]()

---

## Core Components

The sandbox system is composed of multiple interacting components spanning user-space binaries, kernel isolation mechanisms, and external control planes.

Title: Sandbox System Logical Components and Code Entities
```mermaid
graph TB
    subgraph "Supervisor and Sandbox Processes (Natural Language Space)"
        SUPERVISOR["openshell-sandbox (Supervisor binary)\ncrates/openshell-sandbox/src/main.rs"]
        BOUNDARY_SERVER["Boundary Server\ncrates/openshell-sandbox/src/lib.rs"]
        MAIN_SESSION["MainSession (PTY / session multiplexer)\ncrates/openshell-sandbox/src/main_session.rs"]
        MANAGED_CHILDREN["ManagedChildren (child process monitor)\ncrates/openshell-sandbox/src/managed_children.rs"]
        NETWORK_BROKER["NetworkBroker\ncrates/openshell-sandbox/src/network_broker.rs"]
    end

    subgraph "Kernel-Level Isolation (Code Entity Space)"
        LANDLOCK["Landlock LSM\ncrates/openshell-sandbox/src/sandbox/linux/landlock.rs"]
        SECCOMP["seccomp BPF\ncrates/openshell-sandbox/src/sandbox/linux/seccomp.rs"]
    end

    subgraph "External Systems"
        GATEWAY["Gateway (openshell-server)\ncrates/openshell-server/src/tls.rs"]
        OCSF_LOGGING["OCSF Audit Logging\ncrates/openshell-ocsf"]
    end

    SUPERVISOR -->|Runs| BOUNDARY_SERVER
    BOUNDARY_SERVER -->|Manages| MAIN_SESSION
    MAIN_SESSION -->|Spawns & tracks| MANAGED_CHILDREN
    BOUNDARY_SERVER --> NETWORK_BROKER
    MANAGED_CHILDREN -->|Enforced by| LANDLOCK
    MANAGED_CHILDREN -->|Filtered by| SECCOMP
    SUPERVISOR -->|Consults policies| GATEWAY
    SUPERVISOR -->|Emit events| OCSF_LOGGING
```

Sources: [crates/openshell-sandbox/src/lib.rs:6-35](), [crates/openshell-sandbox/src/main.rs:48-70]()

Component roles and descriptions are maintained across the supervisor and isolation crates. For specific supervisor process lifecycle details, see [Supervisor Processes and Sessions](#6.2).

Sources: [crates/openshell-sandbox/src/lib.rs:4-36](), [crates/openshell-sandbox/src/main.rs:10-60]()

---

## Sandbox Lifecycle Overview

The sandbox lifecycle is carefully orchestrated in phases, handling bootstrap, workload execution, and termination.

Title: Network and L7 Inspection Subsystem Architecture
```mermaid
graph LR
    subgraph "Natural Language Space"
        CLIENT_WORKLOAD["Sandbox Workload Process"]
        SUPERVISOR_PROXY["Supervisor Proxy & L7 Engine"]
        UPSTREAM_SERVICE["Upstream API / LLM Service"]
    end

    subgraph "Code Entity Space"
        NETWORK_BROKER_MOD["Network Broker\ncrates/openshell-sandbox/src/network_broker.rs"]
        TLS_TERMINATION["TLS Termination & CA\ncrates/openshell-supervisor-network/src/l7/tls.rs"]
        POLICY_ENGINE["Policy Engine & OPA\ncrates/openshell-supervisor-network"]
    end

    CLIENT_WORKLOAD -->|TCP Egress| NETWORK_BROKER_MOD
    NETWORK_BROKER_MOD -->|HTTP CONNECT| SUPERVISOR_PROXY
    SUPERVISOR_PROXY -->|Inspects & Terminates| TLS_TERMINATION
    SUPERVISOR_PROXY -->|Evaluates Rules| POLICY_ENGINE
    SUPERVISOR_PROXY -->|Proxies Validated Request| UPSTREAM_SERVICE
```

Sources: [crates/openshell-sandbox/src/lib.rs:20-30](), [crates/openshell-supervisor-network/src/l7/tls.rs:4-15]()

For comprehensive details on network configuration and policy routing, refer to [Network Isolation and Mediation](#6.4) and [HTTP CONNECT Proxy and L7 Inspection](#6.5).

Sources: [crates/openshell-supervisor-network/Cargo.toml:5-25]()

---

## Isolation Backends and Enforcement

The sandbox enforces process and filesystem isolation primarily through Linux kernel capabilities:
- **Landlock**: Filesystem allowlisting rules prepared via path file descriptors and enforced before workload `exec` [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:90-110]().
- **seccomp notify/filtering**: Syscall filtering blocks forbidden operations and provides asynchronous notifications [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:160-165]().

For detailed isolation mechanisms, see [Isolation Backends and Enforcement](#6.3).

Sources: [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:50-100](), [crates/openshell-sandbox/src/sandbox/linux/mod.rs:20-85]()

---

## Network Isolation and Mediation

Network isolation ensures complete namespace encapsulation per sandbox. Outbound flows are transparently intercepted and routed through the supervisor proxy stack. For full details, see [Network Isolation and Mediation](#6.4).

Sources: [crates/openshell-sandbox/src/lib.rs:24-25](), [crates/openshell-supervisor-network/Cargo.toml:5-20]()

---

## HTTP CONNECT Proxy and L7 Inspection

The supervisor HTTP CONNECT proxy handles TLS termination, client identity resolution, and Layer 7 protocol inspection (REST, GraphQL, MCP, SigV4). Consult [HTTP CONNECT Proxy and L7 Inspection](#6.5) for specifics.

Sources: [crates/openshell-supervisor-network/src/l7/tls.rs:4-40]()

---

## Log Streaming and Observability

The sandbox streams runtime diagnostics and audit records using structured logging layers and OpenTelemetry integration. For details, see [Log Streaming and Observability](#6.6).

Sources: [crates/openshell-sandbox/src/lib.rs:14-16](), [crates/openshell-core/Cargo.toml:50-63]()

---

## OCSF Audit Logging

The sandbox leverages the `openshell-ocsf` crate to emit security-relevant events conforming to OCSF schemas for SIEM ingestion [crates/openshell-sandbox/src/main.rs:12-15](). For implementation details, see [OCSF Audit Logging](#6.7).

Sources: [crates/openshell-sandbox/src/main.rs:12-18](), [crates/openshell-sandbox/src/sandbox/linux/mod.rs:110-165]()

---

# Summary

The sandbox system in OpenShell provides a capability-free security boundary combining kernel-level isolation with supervised proxies. Review the linked child pages for deep technical specifications:

- [Sandbox Architecture](#6.1)
- [Supervisor Processes and Sessions](#6.2)
- [Isolation Backends and Enforcement](#6.3)
- [Network Isolation and Mediation](#6.4)
- [HTTP CONNECT Proxy and L7 Inspection](#6.5)
- [Log Streaming and Observability](#6.6)
- [OCSF Audit Logging](#6.7)

Sources: [crates/openshell-sandbox/src/lib.rs:4-78](), [crates/openshell-sandbox/src/main.rs:48-60]()

---

# Page: Sandbox Architecture

# Sandbox Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/Cargo.toml](crates/openshell-core/Cargo.toml)
- [crates/openshell-core/src/jwt.rs](crates/openshell-core/src/jwt.rs)
- [crates/openshell-crypto/README.md](crates/openshell-crypto/README.md)
- [crates/openshell-isolation-interface/src/contract.rs](crates/openshell-isolation-interface/src/contract.rs)
- [crates/openshell-isolation-interface/tests/backend_conformance.rs](crates/openshell-isolation-interface/tests/backend_conformance.rs)
- [crates/openshell-sandbox-backend/README.md](crates/openshell-sandbox-backend/README.md)
- [crates/openshell-sandbox-backend/src/boundary_protocol.rs](crates/openshell-sandbox-backend/src/boundary_protocol.rs)
- [crates/openshell-sandbox-backend/src/lib.rs](crates/openshell-sandbox-backend/src/lib.rs)
- [crates/openshell-sandbox-backend/src/runtime.rs](crates/openshell-sandbox-backend/src/runtime.rs)
- [crates/openshell-sandbox-backend/src/runtime/tests/flow_control.rs](crates/openshell-sandbox-backend/src/runtime/tests/flow_control.rs)
- [crates/openshell-sandbox-backend/src/runtime/tests/network_recovery.rs](crates/openshell-sandbox-backend/src/runtime/tests/network_recovery.rs)
- [crates/openshell-sandbox-backend/src/runtime_initiated.rs](crates/openshell-sandbox-backend/src/runtime_initiated.rs)
- [crates/openshell-sandbox-backend/src/sandbox_auth.rs](crates/openshell-sandbox-backend/src/sandbox_auth.rs)
- [crates/openshell-sandbox/Cargo.toml](crates/openshell-sandbox/Cargo.toml)
- [crates/openshell-sandbox/src/boundary_server.rs](crates/openshell-sandbox/src/boundary_server.rs)
- [crates/openshell-sandbox/src/lib.rs](crates/openshell-sandbox/src/lib.rs)
- [crates/openshell-sandbox/src/main.rs](crates/openshell-sandbox/src/main.rs)
- [crates/openshell-sandbox/src/main_session.rs](crates/openshell-sandbox/src/main_session.rs)
- [crates/openshell-sandbox/src/sandbox/linux/landlock.rs](crates/openshell-sandbox/src/sandbox/linux/landlock.rs)
- [crates/openshell-sandbox/src/sandbox/linux/mod.rs](crates/openshell-sandbox/src/sandbox/linux/mod.rs)
- [crates/openshell-server/src/tls.rs](crates/openshell-server/src/tls.rs)
- [crates/openshell-supervisor-network/Cargo.toml](crates/openshell-supervisor-network/Cargo.toml)
- [crates/openshell-supervisor-network/src/l7/tls.rs](crates/openshell-supervisor-network/src/l7/tls.rs)
- [rfc/0012-isolation-backend/README.md](rfc/0012-isolation-backend/README.md)
- [tests/suites/drivers/Cargo.lock](tests/suites/drivers/Cargo.lock)

</details>



The sandbox architecture defines the design, startup orchestration, and runtime operations of the `openshell-sandbox` process boundary. It governs secure workload execution within isolated namespaces and enforces layered policies including process, filesystem, network, and logging controls. This page details the sandbox startup sequence, the sandbox boundary server and protocol, the sandbox-backend runtime, the main session multiplexer, and component initialization steps.

This page is a leaf and does not have child pages. For complementary sandbox topics see the Sandbox System parent and other child pages (e.g. Supervisor Processes and Sessions).

---

## Purpose and Scope

The `openshell-sandbox` provides a capability-free, authenticated execution environment boundary that is co-located inside the workload runtime [crates/openshell-sandbox/src/lib.rs:4-8](). It accepts bootstrap configuration and communicates with the driver and gateway via a gRPC-based sandbox boundary protocol [crates/openshell-sandbox-backend/src/boundary_protocol.rs:4-8](). The sandbox runs a main supervisor process that applies policy, network mediation, and logs, then launches and monitors the child workload processes.

This document covers:

- The sandbox startup orchestration from command-line argument parsing through policy loading to child process launch.
- The boundary server and control protocol that runs inside the sandbox providing authenticated RPCs for control, logging, and network mediation [crates/openshell-sandbox/src/boundary_server.rs:4-8]().
- The sandbox-backend runtime that acts as the host-side backend implementing the `IsolationBackend` interface [crates/openshell-sandbox-backend/src/runtime.rs:4-5]().
- The main session multiplexer for the canonical sandbox process's I/O streams.
- The orderly initialization of key sandbox components including filesystem permissions, SSH server (optional), network namespace and proxy setup.

---

## Sandbox Startup Orchestration

The entry point for sandbox startup is the `run()` function in `crates/openshell-sandbox/src/lib.rs` [crates/openshell-sandbox/src/lib.rs:72-78](). It initializes the sandbox by invoking `boundary_server::run_boundary()` with the path of the protected bootstrap configuration and a runtime qualification struct representing evidence about kernel capabilities and environment [crates/openshell-sandbox/src/lib.rs:72-78]().

Internally:

- The CLI binary (`crates/openshell-sandbox/src/main.rs`) uses Clap to parse arguments such as `--bootstrap` pointing to the bootstrap configuration [crates/openshell-sandbox/src/main.rs:48-60]().
- The sandbox performs a "capability probe" mode to actively qualify its kernel environment capabilities before proceeding with enforced sandboxing [crates/openshell-sandbox/src/main.rs:63-70]().
- The runtime qualification encapsulates seccomp notification support, Landlock ABI, and network DNS round-trip probes [crates/openshell-sandbox/src/lib.rs:46-55]().
- The `boundary_server` module establishes the authenticated sandbox control server by listening on the configured transport [crates/openshell-sandbox/src/boundary_server.rs:4-8]().

### Sandbox Startup Sequence Diagram

```mermaid
flowchart TD
    A["main.rs: parse CLI args"]
    B["lib.rs: run() calls run_boundary()"]
    C["boundary_server.rs: start sandbox boundary listener"]
    D["Parse bootstrap config and validate environment"]
    E["Initialize runtime components: network, logging"]
    F["Load and validate SandboxPolicy"]
    G["Prepare filesystem, chown writable paths"]
    H["Create network namespace + veth if proxy mode enabled"]
    I["Start network proxy and bypass monitor tasks"]
    J["Spawn main sandbox child process with configured environment"]
    K["Run main session multiplexer for child's process I/O"]
    L["Background policy poll loop and event handlers"]
    M["Wait for child exit and propagate exit code"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L --> M
```

Sources:  
[crates/openshell-sandbox/src/lib.rs:72-78](),  
[crates/openshell-sandbox/src/main.rs:48-60](),  
[crates/openshell-sandbox/src/boundary_server.rs:4-8]()

---

## Sandbox Boundary Server and Protocol

The `boundary_server` module in `crates/openshell-sandbox/src/boundary_server.rs` implements the inner transport and lifecycle glue for the capability-free sandbox runtime [crates/openshell-sandbox/src/boundary_server.rs:4-8](). It hosts gRPC services implementing the protocols shared between the sandbox and its supervisor backend [crates/openshell-sandbox/src/boundary_server.rs:45-61]().

Details:

- The protocol uses multiplexed HTTP/2 gRPC streams over local Unix sockets, TCP, or virtual device connections [crates/openshell-sandbox-backend/src/boundary_protocol.rs:4-10]().
- RPC services include process exec, signal sending, network mediation (proxy decisions), policy attach/confirm, and log streaming [crates/openshell-sandbox/src/boundary_server.rs:45-61]().
- Authentication uses JWT tokens scoped for the sandbox session, verified via `SessionJwtVerifier` [crates/openshell-sandbox/src/boundary_server.rs:38-40]().
- The sandbox connection registry tracks active connections and enforces stream limits [crates/openshell-sandbox/src/boundary_server.rs:63-66]().
- Control keepalives and handshake timeouts ensure sandbox liveness and orderly termination [crates/openshell-sandbox/src/boundary_server.rs:85-88]().

Sources:  
[crates/openshell-sandbox/src/boundary_server.rs:4-66](),  
[crates/openshell-sandbox-backend/src/boundary_protocol.rs:4-10]()

---

## Sandbox-Backend Runtime

The backend runtime integration is defined in `crates/openshell-sandbox-backend/src/runtime.rs` [crates/openshell-sandbox-backend/src/runtime.rs:4-5](). It implements host-side runtime control for an already-provisioned remote boundary [crates/openshell-sandbox-backend/src/runtime.rs:4-5]().

Key behavior:

- The backend connects to the sandbox boundary over gRPC and performs attach and confirm calls for session establishment [crates/openshell-sandbox-backend/src/runtime.rs:83-88]().
- Network and DNS mediation requests are proxied to the sandbox boundary process [crates/openshell-sandbox-backend/src/runtime.rs:44-45]().
- Exec calls launch workload processes inside the sandbox with injected environment and correct user credentials [crates/openshell-sandbox-backend/src/runtime.rs:25-30]().
- The backend handles sandbox session snapshots, lifecycle events, and recovery semantics [crates/openshell-sandbox-backend/src/runtime.rs:13-17]().
- Resource claims (e.g., GPU presence) adjust policy and filesystem access [crates/openshell-sandbox-backend/lib.rs:37-43]().

Sources:  
[crates/openshell-sandbox-backend/src/runtime.rs:4-30](),  
[crates/openshell-sandbox-backend/src/lib.rs:37-43]()

---

## Main Session and I/O Multiplexing

The `main_session` module inside `crates/openshell-sandbox/src/main_session.rs` manages the canonical sandbox process's stdin/stdout/stderr multiplexing and exit status observation.

Functionality:

- Maintains a ring-buffered event log for stdout and stderr streams.
- Retains a lossless output buffer for exec commands to avoid losing output when consumers are slow.
- Publishes output via watch channels to subscribers (logging or RPC sinks).
- Detects process exit and generates exit events.
- Supports terminal control for TTYs if allocated.

Sources:  
[crates/openshell-sandbox/src/lib.rs:20-20]()

---

## Component Initialization and Environment Setup

The sandbox supervisor prepares its environment and child process with these steps:

- **Filesystem Preparation**: Writable paths specified by policy are prepared and validated via Landlock filesystem sandboxing rulesets [crates/openshell-sandbox/src/sandbox/linux/landlock.rs:4-8]().
- **Provider Environment Injection**: Environment variables containing provider credentials and service endpoints are merged and injected into child environments [crates/openshell-sandbox/src/lib.rs:30-30]().
- **Network Namespace Setup**: If proxy mode is enabled, a network namespace is established along with veth pairs and packet filtering.
- **Tracing and Logging**: Structured logging is established, integrated with the OCSF audit logging framework [crates/openshell-sandbox/src/main.rs:13-17]().
- **Final Child Exec**: The final unprivileged workload process is spawned with a pre-exec closure to apply Landlock restrictions, seccomp filters, and user identity switching [crates/openshell-sandbox/src/sandbox/linux/mod.rs:72-82]().

Sources:  
[crates/openshell-sandbox/src/sandbox/linux/landlock.rs:4-8](),  
[crates/openshell-sandbox/src/sandbox/linux/mod.rs:72-82]()

---

## Sandbox Logical Topology and Code Entity Associations

We illustrate how the system components associate with concrete code modules and functions in the codebase, providing a bridge from conceptual system design to code entities.

### Sandbox Startup Orchestration vs Code Entities

```mermaid
flowchart TD
    CLI["Command Line Interface\n\"crates/openshell-sandbox/src/main.rs\""]
    RUN["run()\n\"crates/openshell-sandbox/src/lib.rs\""]
    BOUNDARY["run_boundary()\n\"crates/openshell-sandbox/src/boundary_server.rs\""]
    FS_PREPARE["prepare()\n\"crates/openshell-sandbox/src/sandbox/linux/landlock.rs\""]
    NETWORK["NetworkBroker\n\"crates/openshell-sandbox/src/network_broker.rs\""]
    PROCESS_SPAWN["spawn_workload()\n\"crates/openshell-sandbox/src/delegated.rs\""]
    MAIN_SESSION["MainSession\n\"crates/openshell-sandbox/src/main_session.rs\""]

    CLI --> RUN --> BOUNDARY
    BOUNDARY --> FS_PREPARE
    FS_PREPARE --> NETWORK
    NETWORK --> PROCESS_SPAWN
    PROCESS_SPAWN --> MAIN_SESSION
```

Sources:  
[crates/openshell-sandbox/src/main.rs](),  
[crates/openshell-sandbox/src/lib.rs](),  
[crates/openshell-sandbox/src/boundary_server.rs](),  
[crates/openshell-sandbox/src/sandbox/linux/landlock.rs](),  
[crates/openshell-sandbox/src/network_broker.rs](),  
[crates/openshell-sandbox/src/delegated.rs](),  
[crates/openshell-sandbox/src/main_session.rs]()

### Sandbox Boundary Server and Protocol Components

```mermaid
flowchart TD
    BOUNDARY_SERVER["boundary_server module\n\"crates/openshell-sandbox/src/boundary_server.rs\""]
    AUTH["SessionJwtVerifier\n\"crates/openshell-core/src/jwt.rs\""]
    RPC_SERVICES["IsolationBackendServer impl\n\"crates/openshell-sandbox-backend/src/backend_proto\""]
    STREAM_HANDLING["encode_frame/read_frame\n\"crates/openshell-sandbox-backend/src/boundary_protocol.rs\""]
    MEDIATION["mediation module\n\"crates/openshell-sandbox-backend/src/mediation.rs\""]

    BOUNDARY_SERVER --> AUTH
    BOUNDARY_SERVER --> RPC_SERVICES
    RPC_SERVICES --> STREAM_HANDLING
    RPC_SERVICES --> MEDIATION
```

Sources:  
[crates/openshell-sandbox/src/boundary_server.rs](),  
[crates/openshell-core/src/jwt.rs](),  
[crates/openshell-sandbox-backend/src/boundary_protocol.rs](),  
[crates/openshell-sandbox-backend/src/mediation.rs]()

---

## Summary

The sandbox architecture is a modular system that integrates capability-free kernel security mechanisms, dynamic policy enforcement, network mediation, and robust logging under a unified supervisor boundary [crates/openshell-sandbox/src/lib.rs:4-8](). Its startup orchestrates multiple components that collectively ensure a secure, controlled workload runtime environment.

All control interactions flow over a unified boundary transport protocol, shared by the sandbox and its supervising backend [crates/openshell-sandbox-backend/src/boundary_protocol.rs:4-8](). The runtime leverages Linux kernel features including Landlock, seccomp notify, and network namespaces for process and resource isolation [crates/openshell-sandbox/src/sandbox/linux/mod.rs:4-8]().

Sources:  
[crates/openshell-sandbox/src/lib.rs:4-8](),  
[crates/openshell-sandbox-backend/src/boundary_protocol.rs:4-8](),  
[crates/openshell-sandbox/src/sandbox/linux/mod.rs:4-8]()

---

## References

- `crates/openshell-sandbox/src/lib.rs:4-78]()
- `crates/openshell-sandbox/src/main.rs:48-70]()
- `crates/openshell-sandbox/src/boundary_server.rs:4-88]()
- `crates/openshell-sandbox-backend/src/runtime.rs:4-30]()
- `crates/openshell-sandbox/src/main_session.rs:1-195]()

Sources:  
[crates/openshell-sandbox/src/lib.rs:4-78](),  
[crates/openshell-sandbox/src/main.rs:48-70](),  
[crates/openshell-sandbox/src/boundary_server.rs:4-88](),  
[crates/openshell-sandbox-backend/src/runtime.rs:4-30]()

---

# Page: Supervisor Processes and Sessions

# Supervisor Processes and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/openshell-server/Cargo.toml](crates/openshell-server/Cargo.toml)
- [crates/openshell-server/README.md](crates/openshell-server/README.md)
- [crates/openshell-server/src/supervisor_pool.rs](crates/openshell-server/src/supervisor_pool.rs)
- [crates/openshell-server/src/supervisor_session.rs](crates/openshell-server/src/supervisor_session.rs)
- [crates/openshell-supervisor-control/README.md](crates/openshell-supervisor-control/README.md)
- [crates/openshell-supervisor-control/src/controller.rs](crates/openshell-supervisor-control/src/controller.rs)
- [crates/openshell-supervisor-control/src/coordinator.rs](crates/openshell-supervisor-control/src/coordinator.rs)
- [crates/openshell-supervisor-control/src/lib.rs](crates/openshell-supervisor-control/src/lib.rs)
- [crates/openshell-supervisor-control/src/pool_timing.rs](crates/openshell-supervisor-control/src/pool_timing.rs)
- [crates/openshell-supervisor-process/Cargo.toml](crates/openshell-supervisor-process/Cargo.toml)
- [crates/openshell-supervisor-process/src/ssh.rs](crates/openshell-supervisor-process/src/ssh.rs)
- [crates/openshell-supervisor/README.md](crates/openshell-supervisor/README.md)
- [crates/openshell-supervisor/src/backend_setup.rs](crates/openshell-supervisor/src/backend_setup.rs)
- [crates/openshell-supervisor/src/backend_setup/tests.rs](crates/openshell-supervisor/src/backend_setup/tests.rs)
- [crates/openshell-supervisor/src/lib.rs](crates/openshell-supervisor/src/lib.rs)
- [crates/openshell-supervisor/src/main.rs](crates/openshell-supervisor/src/main.rs)
- [crates/openshell-supervisor/src/shared.rs](crates/openshell-supervisor/src/shared.rs)
- [deny.toml](deny.toml)
- [deploy/helm/openshell/templates/supervisor.yaml](deploy/helm/openshell/templates/supervisor.yaml)
- [deploy/helm/openshell/tests/supervisor_test.yaml](deploy/helm/openshell/tests/supervisor_test.yaml)
- [e2e/rust/Cargo.lock](e2e/rust/Cargo.lock)
- [examples/governance-interceptor/Cargo.lock](examples/governance-interceptor/Cargo.lock)
- [examples/isolation-backend-v8/Cargo.lock](examples/isolation-backend-v8/Cargo.lock)
- [examples/supervisor-middleware-content-guard/Cargo.lock](examples/supervisor-middleware-content-guard/Cargo.lock)
- [tests/suites/conformance/Cargo.lock](tests/suites/conformance/Cargo.lock)
- [tests/suites/features/Cargo.lock](tests/suites/features/Cargo.lock)
- [tests/testkit/Cargo.lock](tests/testkit/Cargo.lock)
- [tests/tmachine/Cargo.lock](tests/tmachine/Cargo.lock)

</details>



This page documents the OpenShell supervisor system's handling of processes and sessions within the sandbox, focusing on `openshell-supervisor`, `openshell-supervisor-process` (SSH, sessions, and reconnect logic), the gateway's `supervisor_session` registry, and side-loaded binary provisioning.

---

## 1. Supervisor Binary and Side-Loading

The `openshell-supervisor` binary acts as the core supervisor runtime inside each isolated environment. It starts with elevated privileges to configure isolation backends (namespaces, Landlock rules, seccomp filters), drops privileges to the target sandbox user, runs an embedded SSH server for interactive access, and maintains a bidirectional gRPC control stream with the gateway.

Compute drivers do not typically bake the supervisor binary into user workload container images. Instead, they side-load the binary via read-only volume mounts or bind mounts at startup.

```mermaid
graph TD
    subgraph "Compute Drivers"
        A["DockerComputeDriver / PodmanComputeDriver"] -->|Mounts Binary| B["/opt/openshell/bin/openshell-supervisor"]
    end
    subgraph "Sandbox Runtime"
        B -->|Executes as PID 1| C["run_ssh_server()"]
        C -->|Initializes| D["ssh_server_init()"]
        D -->|Validates Key| E["parse_host_key()"]
    end
```
*Figure 1: Code-Entity mapping for supervisor binary provisioning and initialization.*

**Sources:**  
[crates/openshell-supervisor/src/main.rs:27-105](),  
[crates/openshell-driver-docker/src/lib.rs:77-88]()

---

## 2. Supervisor Process Management (`openshell-supervisor-process`)

The `openshell-supervisor-process` crate handles process lifecycles, execution boundaries, and secure interactive access via an embedded SSH server built on the `russh` crate.

### Embedded SSH Server and Reconnects
The server listens on a restricted Unix socket (e.g., `/run/openshell/ssh.sock`) with strict permissions (`0o600` or `0o660`). Host keys are parsed and verified using `parse_host_key` before binding [crates/openshell-supervisor-process/src/ssh.rs:89-101](). 

Key functions managing this flow include:
- `ssh_server_init`: Prepares directories, sets up permissions, binds the Unix listener, and configures `russh::server::Config` [crates/openshell-supervisor-process/src/ssh.rs:103-164]().
- `run_ssh_server`: The primary async loop driving authentication, channel allocation, and connection multiplexing [crates/openshell-supervisor-process/src/ssh.rs:167-181]().

```mermaid
sequenceDiagram
    participant CLI as "openshell CLI"
    participant Gateway as "OpenShell Gateway gRPC"
    participant SSH as "run_ssh_server()"
    participant Init as "ssh_server_init()"
    participant Main as "MainSession"

    CLI->>Gateway: "GetSandbox + CreateSshSession RPC"
    Gateway-->>CLI: "Session Token & Connection Metadata"
    CLI->>SSH: "Connect via Proxy Command"
    SSH->>Init: "Bind Unix Socket & Parse Key"
    Init-->>SSH: "Active UnixListener"
    SSH->>Main: "Spawn & Attach Process Streams"
```
*Figure 2: Code-Entity interaction sequence for SSH session establishment and process attachment.*

### Key Data Structures and Functions

| Name | Role / Description | Location (lines) |
| :--- | :--- | :--- |
| `run_ssh_server` | Main asynchronous SSH server loop handling client connections. | `crates/openshell-supervisor-process/src/ssh.rs:167-181` |
| `ssh_server_init` | Generates Ed25519 host keys, configures `russh` server, and binds Unix sockets. | `crates/openshell-supervisor-process/src/ssh.rs:103-164` |
| `parse_host_key` | Validates unencrypted Ed25519 SSH host keys for the embedded server. | `crates/openshell-supervisor-process/src/ssh.rs:89-101` |
| `filter_main_detach_sequence` | Filters special byte sequences used for session detachment. | `crates/openshell-supervisor-process/src/ssh.rs:56-77` |
| `MainSession` | Represents the main sandbox process execution session and I/O streams. | `crates/openshell-supervisor-process/src/main_session.rs` |

**Sources:**  
[crates/openshell-supervisor-process/src/ssh.rs:56-181]()

---

## 3. Gateway `supervisor_session` Registry

The gateway maintains an active registry of supervisor connections in `ServerState`, tracking persistent bidirectional gRPC streams (`ConnectSupervisor`) [crates/openshell-server/src/supervisor_session.rs:30-100]().

- **Session Modes:** Configured via `SessionMode::Poll` or `SessionMode::Push` for configuration delivery.
- **Heartbeats:** Managed via a constant `HEARTBEAT_INTERVAL_SECS` (15 seconds) to ensure liveliness.
- **Relay Caps:** Enforces `MAX_PENDING_RELAYS` (256 globally) and `MAX_PENDING_RELAYS_PER_SANDBOX` (32 per sandbox) to prevent resource exhaustion from unacknowledged relay channels.

**Sources:**  
[crates/openshell-server/src/supervisor_session.rs:30-100]()

---

## 4. Side-Loaded Binary Provisioning Details

Compute drivers provision the supervisor binary and configuration artifacts via read-only volume mounts and bind mounts. This isolates the supervisor runtime from the underlying agent container image.

- **Binary Mount:** Mounted at `/opt/openshell/bin/openshell-supervisor`.
- **Secret & Token Mounts:** Configured at standardized paths like `/etc/openshell/auth/sandbox.jwt` and `/etc/openshell/tls/client/ca.crt`.

**Sources:**  
[crates/openshell-core/src/driver_utils.rs:70-120]()

---

# Page: Isolation Backends and Enforcement

# Isolation Backend and Enforcement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/jwt.rs](crates/openshell-core/src/jwt.rs)
- [crates/openshell-isolation-interface/src/contract.rs](crates/openshell-isolation-interface/src/contract.rs)
- [crates/openshell-isolation-interface/tests/backend_conformance.rs](crates/openshell-isolation-interface/tests/backend_conformance.rs)
- [crates/openshell-sandbox-backend/README.md](crates/openshell-sandbox-backend/README.md)
- [crates/openshell-sandbox-backend/src/boundary_protocol.rs](crates/openshell-sandbox-backend/src/boundary_protocol.rs)
- [crates/openshell-sandbox-backend/src/runtime.rs](crates/openshell-sandbox-backend/src/runtime.rs)
- [crates/openshell-sandbox-backend/src/runtime/tests/flow_control.rs](crates/openshell-sandbox-backend/src/runtime/tests/flow_control.rs)
- [crates/openshell-sandbox-backend/src/runtime/tests/network_recovery.rs](crates/openshell-sandbox-backend/src/runtime/tests/network_recovery.rs)
- [crates/openshell-sandbox-backend/src/sandbox_auth.rs](crates/openshell-sandbox-backend/src/sandbox_auth.rs)
- [crates/openshell-sandbox/README.md](crates/openshell-sandbox/README.md)
- [crates/openshell-sandbox/src/boundary_server.rs](crates/openshell-sandbox/src/boundary_server.rs)
- [crates/openshell-sandbox/src/delegated.rs](crates/openshell-sandbox/src/delegated.rs)
- [crates/openshell-sandbox/src/linux/proc_fd.rs](crates/openshell-sandbox/src/linux/proc_fd.rs)
- [crates/openshell-sandbox/src/linux/socket_registry.rs](crates/openshell-sandbox/src/linux/socket_registry.rs)
- [crates/openshell-sandbox/src/network_broker.rs](crates/openshell-sandbox/src/network_broker.rs)
- [crates/openshell-sandbox/src/process.rs](crates/openshell-sandbox/src/process.rs)
- [e2e/rust/tests/listener_lifetime.rs](e2e/rust/tests/listener_lifetime.rs)
- [rfc/0012-isolation-backend/README.md](rfc/0012-isolation-backend/README.md)

</details>



## Purpose and Scope

This page details the technical design and implementation of capability-free isolation backends and enforcement mechanisms within OpenShell sandbox runtimes on Linux systems. It covers the isolation-interface contract, Linux Landlock filesystem sandboxing, seccomp syscall notification, the bounded socket registry, privilege dropping, and process lifecycle enforcement within the sandbox boundary.

---

## Isolation-Interface Contract

OpenShell defines a strict **isolation-interface contract** between the host supervisor, sandbox boundary, and backends. This contract abstracts fundamental sandbox operations—such as process execution, I/O forwarding, network mediation, and lifecycle management—behind gRPC and transport definitions [crates/openshell-sandbox-backend/src/boundary_protocol.rs:4-11]().

- The protocol is versioned and serializes typed protobuf messages (`RequestEnvelope`, `ResponseEnvelope`) alongside multiplexed binary streams over gRPC [crates/openshell-sandbox-backend/src/runtime.rs:10-43]().
- Sandbox lifecycle phases include:
  - **Attach:** Establish connection and transmit sandbox policy [crates/openshell-sandbox-backend/src/runtime/tests/network_recovery.rs:122-141]().
  - **Confirm:** Validate enforcement evidence and receive baseline state snapshots [crates/openshell-sandbox-backend/src/runtime/tests/network_recovery.rs:143-150]().
  - **Exec:** Create new execution sessions with customized environment parameters and arguments.
  - **Signal:** Send POSIX signals to running child processes through secure signaling state.
  - **Network Mediation:** Intercept and evaluate network connection requests (`AcceptNetwork`, `MediateFrame`) [crates/openshell-sandbox-backend/src/runtime/tests/network_recovery.rs:151-174]().

The host-side backend coordinates these interactions via `openshell-sandbox-backend` [crates/openshell-sandbox-backend/src/runtime.rs:4-36]().

### Key Types and Traits

- `IsolationBackend` / `IsolationBackendClient` (gRPC control interface) [crates/openshell-sandbox-backend/src/runtime.rs:13-17]()
- `SandboxRuntimeDescriptor` (runtime transport and routing specifications) [crates/openshell-sandbox-backend/src/runtime.rs:85-88]()
- `NativeLinuxSandboxAuditEvidence` (mechanism-specific validation structures) [crates/openshell-sandbox-backend/src/boundary_protocol.rs:104-128]()

```mermaid
flowchart TB
    Supervisor["Supervisor"] -->|"OpenBoundary / Attach"| Client["IsolationBackendClient"]
    Client -->|"gRPC / SandboxProtocol"| Server["IsolationBackendServer"]
    Server --> Boundary["sandbox::linux::prepare_capability_free"]

    classDef codeEntity fill:#f9f,stroke:#333,stroke-width:1px;
    class Supervisor,Client,Server,Boundary codeEntity;
```

**Sources:**  
[crates/openshell-sandbox-backend/src/runtime.rs:10-153]()  
[crates/openshell-sandbox-backend/src/boundary_protocol.rs:3-162]()  

---

## Landlock Filesystem Sandboxing

### Overview

Linux Landlock is a Security Module (LSM) enabling fine-grained filesystem restrictions without requiring root privileges. OpenShell applies a two-phase enforcement model:

1. **Preparation Phase:** Open relevant filesystem paths as file descriptors (`PathFd`) under privileged contexts before forking [crates/openshell-sandbox/src/process.rs:75-83]().
2. **Enforcement Phase:** The unprivileged child process applies these rulesets via `restrict_self()` during pre-exec initialization.

### Implementation Highlights

- **Audit Requirements:** `NativeLinuxSandboxAuditEvidence` mandates Landlock ABI version >= 3 and active allow/deny enforcement [crates/openshell-sandbox-backend/src/boundary_protocol.rs:118-120,147-148]().
- **Ruleset Preparation:** The sandbox policy configures filesystem paths (`read_only`, `read_write`) which are validated against effective identity rules [crates/openshell-sandbox/src/process.rs:75-97]().

### Diagram: Landlock Lifecycle and Enforcement

```mermaid
flowchart LR
    Root["Supervisor (root)"] -->|"prepare_child_sandbox()"| Prep["PreparedSandbox"]
    Prep -->|"fork()"| Child["Child Process Pre-Exec"]
    Child -->|"landlock::enforce()"| Kernel["Linux Kernel Landlock LSM"]
    Kernel -->|"Restrict FS visibility"| Sandboxed["Sandboxed Workload"]

    classDef codeEntity fill:#f9f,stroke:#333,stroke-width:1px;
    class Root,Prep,Child,Kernel,Sandboxed codeEntity;
```

**Sources:**  
[crates/openshell-sandbox/src/process.rs:75-97]()  
[crates/openshell-sandbox-backend/src/boundary_protocol.rs:109-160]()  

---

## Seccomp Notify and Syscall Filtering

OpenShell employs **seccomp syscall filters** via the `seccomp_notify` API on Linux kernels $\ge$ 5.7 to intercept prohibited operations in userspace [crates/openshell-sandbox/src/boundary_protocol.rs:89-97]().

- **SeccompEvidence:** Tracks notification round-trips, listener creation, ID validation, `addfd` transfers, and task memory reads [crates/openshell-sandbox-backend/src/boundary_protocol.rs:89-97]().
- **Mediation Interception:** Syscalls like `connect` and socket operations are trapped and handed off to the network broker for policy evaluation.

**Sources:**  
[crates/openshell-sandbox/src/network_broker.rs:4-28]()  
[crates/openshell-sandbox-backend/src/boundary_protocol.rs:84-98]()  

---

## Socket Registry and Network Mediation

The in-workload **network broker** and bounded **socket registry** handle socket-time seccomp virtualization [crates/openshell-sandbox/src/network_broker.rs:4-29](), [crates/openshell-sandbox/src/linux/socket_registry.rs:4-10]().

- `SocketRegistry` tracks stable socket identities (inode, generation, and `SO_COOKIE`) within a bounded capacity [crates/openshell-sandbox/src/linux/socket_registry.rs:15-24,173-178]().
- `PendingTcpOpen` handles external TCP connections blocked in `connect(2)` until the supervisor evaluates the policy decision [crates/openshell-sandbox/src/network_broker.rs:84-110]().
- `PendingDnsQuery` intercepts DNS exchanges at sandbox-local resolver endpoints (`127.0.0.53:53`) [crates/openshell-sandbox/src/network_broker.rs:36-40,135-142]().

**Sources:**  
[crates/openshell-sandbox/src/network_broker.rs:1-140]()  
[crates/openshell-sandbox/src/linux/socket_registry.rs:1-118]()  

---

## Privilege Dropping in the Sandbox

Before executing workloads, the sandbox process drops privileges according to `SandboxPolicy` [crates/openshell-sandbox/src/process.rs:187-207]():

- **Identity Derivation:** `session_user_and_home` determines the target user and home directory (defaulting to `/sandbox`) [crates/openshell-sandbox/src/process.rs:187-207]().
- **Environment Sanitization:** Strips supervisor-only environment variables (`SUPERVISOR_ONLY_ENV_VARS`) and ambient proxy routing (`PROXY_ENV_VARS`) from the child process [crates/openshell-sandbox/src/process.rs:116-158]().
- **Credential Injection:** Injects authorized provider credentials and custom environment configurations safely [crates/openshell-sandbox/src/process.rs:174-181]().

**Sources:**  
[crates/openshell-sandbox/src/process.rs:116-207]()  

---

## Process Lifecycle Enforcement

The delegation and spawning framework (`spawn_workload`) coordinates process assembly, workspace validation, PID limit checks, and terminal signal tracking [crates/openshell-sandbox/src/delegated.rs:31-156]().

- **Workspace Validation:** Validates OCI workspace directories against effective identities [crates/openshell-sandbox/src/delegated.rs:52-60]().
- **Signal & Session Handling:** Registers process groups with `BoundaryRuntimeState` to manage terminal signals and exit conditions securely [crates/openshell-sandbox/src/delegated.rs:122-131]().
- **OSCF Auditing:** Emits structured process activity audit events on successful spawn [crates/openshell-sandbox/src/delegated.rs:132-144]().

**Sources:**  
[crates/openshell-sandbox/src/delegated.rs:31-156]()  
[crates/openshell-sandbox/src/process.rs:75-111]()  

---

## Summary Table: Enforcement Mechanisms and Backends

| Mechanism | Implementation Location | Purpose and Description |
| :--- | :--- | :--- |
| **Isolation Interface** | `crates/openshell-sandbox-backend/src/runtime.rs` | Host-side backend client and gRPC protocol handlers. |
| **Landlock** | `crates/openshell-sandbox/src/process.rs` | Two-phase filesystem restrictions via kernel LSM rulesets. |
| **Seccomp Notify** | `crates/openshell-sandbox/src/network_broker.rs` | Syscall notification capture and mediation handling. |
| **Socket Registry** | `crates/openshell-sandbox/src/linux/socket_registry.rs` | Bounded tracking of socket identities, inodes, and cookies. |
| **Privilege Dropping** | `crates/openshell-sandbox/src/process.rs` | UID/GID switching, group cleanup, and env sanitization. |
| **Lifecycle Enforcement** | `crates/openshell-sandbox/src/delegated.rs` | Workload launch orchestration, PID verification, and OCSF emission. |

**Sources:**  
[crates/openshell-sandbox-backend/src/runtime.rs:10-153]()  
[crates/openshell-sandbox/src/process.rs:75-207]()  
[crates/openshell-sandbox/src/network_broker.rs:4-110]()  
[crates/openshell-sandbox/src/linux/socket_registry.rs:15-118]()  
[crates/openshell-sandbox/src/delegated.rs:31-156]()

---

# Page: Network Isolation and Mediation

# Network Isolation and Mediation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [crates/openshell-driver-docker/src/isolation.rs](crates/openshell-driver-docker/src/isolation.rs)
- [crates/openshell-driver-mxc/tests/wxc_exec_real.rs](crates/openshell-driver-mxc/tests/wxc_exec_real.rs)
- [crates/openshell-ocsf/src/events/http_activity.rs](crates/openshell-ocsf/src/events/http_activity.rs)
- [crates/openshell-ocsf/src/objects/endpoint.rs](crates/openshell-ocsf/src/objects/endpoint.rs)
- [crates/openshell-sandbox/README.md](crates/openshell-sandbox/README.md)
- [crates/openshell-sandbox/src/linux/proc_fd.rs](crates/openshell-sandbox/src/linux/proc_fd.rs)
- [crates/openshell-sandbox/src/linux/socket_registry.rs](crates/openshell-sandbox/src/linux/socket_registry.rs)
- [crates/openshell-sandbox/src/network_broker.rs](crates/openshell-sandbox/src/network_broker.rs)
- [crates/openshell-server/src/network_trust.rs](crates/openshell-server/src/network_trust.rs)
- [crates/openshell-supervisor-network/src/host.rs](crates/openshell-supervisor-network/src/host.rs)
- [crates/openshell-supervisor-network/src/identity.rs](crates/openshell-supervisor-network/src/identity.rs)
- [crates/openshell-supervisor-network/src/lib.rs](crates/openshell-supervisor-network/src/lib.rs)
- [crates/openshell-supervisor-network/src/policy_dns/mod.rs](crates/openshell-supervisor-network/src/policy_dns/mod.rs)
- [crates/openshell-supervisor-network/src/policy_dns/store.rs](crates/openshell-supervisor-network/src/policy_dns/store.rs)
- [crates/openshell-supervisor-network/src/policy_dns/wire.rs](crates/openshell-supervisor-network/src/policy_dns/wire.rs)
- [crates/openshell-supervisor-network/src/test_support.rs](crates/openshell-supervisor-network/src/test_support.rs)
- [e2e/rust/tests/listener_lifetime.rs](e2e/rust/tests/listener_lifetime.rs)
- [e2e/rust/tests/transparent_tcp.rs](e2e/rust/tests/transparent_tcp.rs)

</details>



## Purpose and Scope

This section details the mechanisms OpenShell employs to isolate sandboxed workloads within network namespaces and mediate their network traffic through a specialized network broker, transparent TCP capture, and policy DNS system. It covers Linux network namespaces, seccomp-notification-based mediation handled by `openshell-sandbox::network_broker`, transparent TCP redirection, policy-gated DNS resolution (`openshell-supervisor-network::policy_dns`), trust-on-first-use binary identity enforcement (`openshell-supervisor-network::identity`), and bypass detection strategies.

This leaf page focuses on the technical implementation, data structures, and key code entities involved in network isolation and mediation.

Sources:  
[crates/openshell-sandbox/src/network_broker.rs:4-110](), [crates/openshell-supervisor-network/src/policy_dns/mod.rs:82-173]()

---

## Network Namespaces and Isolation

OpenShell uses Linux **network namespaces** to encapsulate each sandbox’s network stack. Within a dedicated network namespace, the sandbox sees an isolated set of network interfaces and routing tables independent from the host and other sandboxes. 

For containerized or VM drivers, a **veth pair** connects the sandbox's isolated side with the host side where the supervisor's network proxy runs. For alternative compute drivers like Windows MXC, a host-side loopback proxy (`crates/openshell-supervisor-network/src/host.rs`) redirects sandbox egress traffic to a per-sandbox loopback listener [crates/openshell-supervisor-network/src/host.rs:4-11]().

From the OpenShell supervisor's perspective, the following components interact across network namespaces:
- **Sandbox Network Namespace**: Hosts the sandboxed workload, its loopback interface, and DNS client sockets pointed at the sandbox-local resolver endpoint.
- **Host Network Namespace**: Hosts the supervisor and the egress proxy (`openshell-supervisor-network`) that enforces policy, performs TLS interception, and resolves credentials transparently.

### Diagram: Network Namespace Isolation and Components

```mermaid
graph LR
    subgraph "Host_NetNS"
        PROXY["openshell-supervisor-network::proxy::ProxyHandle"]
        OPA["openshell-supervisor-network::opa::OpaEngine"]
        POLICYDNS["openshell-supervisor-network::policy_dns::PolicyDnsService"]
        BROKER["openshell-sandbox::network_broker::NetworkBroker"]
    end
    subgraph "Sandbox_NetNS"
        WORKLOAD["Sandboxed Process"]
        VETH_SANDBOX["veth Namespace Interface"]
        DNS_CLIENT["UDP Socket -> policy-dns"]
    end
    subgraph "Host Interface"
        VETH_HOST["veth Supervisor Interface"]
    end

    WORKLOAD -->|All Network Traffic| VETH_SANDBOX
    VETH_SANDBOX --> VETH_HOST
    VETH_HOST --> PROXY
    PROXY --> OPA
    PROXY --> POLICYDNS
    WORKLOAD -->|DNS Queries UDP/53| DNS_CLIENT
    DNS_CLIENT -.-> POLICYDNS
    BROKER -->|seccomp notify mediation| WORKLOAD
```

Sources:  
[crates/openshell-sandbox/src/network_broker.rs:4-110](), [crates/openshell-supervisor-network/src/host.rs:4-58]()

---

## The Network Broker

`openshell-sandbox::network_broker` is the subsystem that manages transparency and mediation of network operations initiated by the sandboxed workload [crates/openshell-sandbox/src/network_broker.rs:4-5]() via **seccomp-notifications**.

Key roles and types of the network broker:
- **`PendingTcpOpen`**: Represents one external TCP open blocked in `connect(2)` until the supervisor decides [crates/openshell-sandbox/src/network_broker.rs:84-92](). Holds destination socket address, binary identity evidence, and response channels.
- **`PendingDnsQuery`**: Captures DNS exchanges received by the sandbox-local resolver endpoint [crates/openshell-sandbox/src/network_broker.rs:135-142]().
- **`SocketRegistry`**: A bounded registry tracking socket identity (`SocketIdentity`), metadata (`SocketMetadata`), and states (`SocketState::Created`, `SocketState::Connected`, `SocketState::Listening`, etc.) [crates/openshell-sandbox/src/linux/socket_registry.rs:15-78]().
- **Concurrency Controls**: Uses explicit slots and atomic counters (e.g., `OPEN_QUEUE_CAPACITY`, `DNS_WORKER_CAPACITY`) to prevent workload resource saturation [crates/openshell-sandbox/src/network_broker.rs:30-81]().

### Broker Data Flow Summary

1. Sandbox workload issues a network syscall (e.g., `connect()`).
2. Seccomp interceptor notifies the broker (`NotificationListener`).
3. Broker validates the socket state in `SocketRegistry` and queues a `PendingTcpOpen`.
4. The supervisor evaluates the request against policy and returns a `TcpOpenDecision`.
5. Upon approval, a TCP relay connection is established and the socket is injected into the workload process.

### Diagram: Network Broker Core Components and Flow

```mermaid
graph TD
    SCMP["openshell_sandbox::linux::seccomp_notify::NotificationListener"] --> NB["openshell_sandbox::network_broker::NetworkBroker"]
    NB --> PO["openshell_sandbox::network_broker::PendingTcpOpen"]
    PO --> DECISION["TcpOpenDecision Channel"]
    DECISION --> NB
    NB --> RELAY["TcpStream Relay Setup"]
    NB --> REG["openshell_sandbox::linux::socket_registry::SocketRegistry"]
    NB --> DNSQ["openshell_sandbox::network_broker::PendingDnsQuery"]
    DNSQ --> DRELAY["DnsRelay (UDP/TCP to 127.0.0.1:53)"]
```

Sources:  
[crates/openshell-sandbox/src/network_broker.rs:4-110](), [crates/openshell-sandbox/src/linux/socket_registry.rs:15-88]()

---

## Transparent TCP Mediation

OpenShell performs **transparent TCP mediation** by intercepting socket connect syscalls via seccomp notifications within the sandbox.

- When a process calls `connect()`, the network broker delays the syscall completion until the supervisor approves or denies the connection according to network policies.
- If approved, the broker creates a TCP relay connection on behalf of the sandbox to the external peer, forwarding traffic bidirectionally.
- Policy checks evaluate destination IP/port, binary identity, and contextual metadata without requiring application-level proxy configuration.

Sources:  
[crates/openshell-sandbox/src/network_broker.rs:84-115]()

---

## Policy DNS

OpenShell replaces traditional DNS resolution inside sandboxes with a **Policy DNS system** (`openshell-supervisor-network::policy_dns`) to enforce access control at the domain name level [crates/openshell-supervisor-network/src/policy_dns/mod.rs:9-13]().

- **`PolicyDnsService`**: Evaluates query eligibility against active `OpaEngine` policies before invoking the trusted upstream resolver [crates/openshell-supervisor-network/src/policy_dns/mod.rs:86-106]().
- **Synthetic Address Allocation**: Authorised domains are mapped to synthetic IP addresses managed by `ResolvedEndpointStore` and `SyntheticPools` [crates/openshell-supervisor-network/src/policy_dns/store.rs:40-144]().
- **Observations & Denials**: Unapproved-name observations are tracked in bounded pools, and ineligible queries emit OCSF network activity events and denials [crates/openshell-supervisor-network/src/policy_dns/mod.rs:130-159]().

Sources:  
[crates/openshell-supervisor-network/src/policy_dns/mod.rs:53-173](), [crates/openshell-supervisor-network/src/policy_dns/store.rs:40-144]()

---

## Bypass Detection and Binary Identity Enforcement

OpenShell combines several layers to detect and prevent network boundary circumvention:

- **SSRF Protection & Cloud Metadata Shielding**: Restricts traffic to cloud metadata endpoints (e.g., `169.254.169.254`) and monitors host gateway aliases (`host.openshell.internal`) [crates/openshell-supervisor-network/src/policy_dns/mod.rs:129-136]().
- **TOFU Binary Identity Cache (`BinaryIdentityCache`)**: Verifies executable integrity on first network request using SHA256 hashing and cached file fingerprints, denying requests if binaries are modified mid-sandbox [crates/openshell-supervisor-network/src/identity.rs:4-33]().
- **Procfs Descriptor Inspections**: Validates process and socket inodes using `/proc/<tid>/fd` scans (`openshell_sandbox::linux::proc_fd`) to ensure socket ownership cannot be spoofed [crates/openshell-sandbox/src/linux/proc_fd.rs:16-53]().

Sources:  
[crates/openshell-supervisor-network/src/identity.rs:96-134](), [crates/openshell-sandbox/src/linux/proc_fd.rs:16-53]()

---

# Summary

OpenShell establishes robust network isolation and mediation by:
- Creating isolated Linux network namespaces per sandbox.
- Mediating network syscalls via a seccomp-notification-based `NetworkBroker`.
- Arbitrating access through an OPA-backed policy engine and transparent TCP relay.
- Using a policy-gated DNS service (`PolicyDnsService`) that maps domain names to synthetic address pools.
- Enforcing binary integrity and TOFU identity caching (`BinaryIdentityCache`) to block tampering and bypass attempts.

---

# References

- `crates/openshell-sandbox/src/network_broker.rs` (lines 4-110)
- `crates/openshell-sandbox/src/linux/socket_registry.rs` (lines 15-88)
- `crates/openshell-supervisor-network/src/policy_dns/mod.rs` (lines 82-173)
- `crates/openshell-supervisor-network/src/policy_dns/store.rs` (lines 40-144)
- `crates/openshell-supervisor-network/src/host.rs` (lines 4-58)
- `crates/openshell-supervisor-network/src/identity.rs` (lines 96-134)
- `crates/openshell-sandbox/src/linux/proc_fd.rs` (lines 16-53)

---

# Page: HTTP CONNECT Proxy and L7 Inspection

# HTTP CONNECT Proxy and L7 Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-supervisor-network/data/sandbox-policy.rego](crates/openshell-supervisor-network/data/sandbox-policy.rego)
- [crates/openshell-supervisor-network/src/l7/graphql.rs](crates/openshell-supervisor-network/src/l7/graphql.rs)
- [crates/openshell-supervisor-network/src/l7/http.rs](crates/openshell-supervisor-network/src/l7/http.rs)
- [crates/openshell-supervisor-network/src/l7/jsonrpc.rs](crates/openshell-supervisor-network/src/l7/jsonrpc.rs)
- [crates/openshell-supervisor-network/src/l7/mcp.rs](crates/openshell-supervisor-network/src/l7/mcp.rs)
- [crates/openshell-supervisor-network/src/l7/mod.rs](crates/openshell-supervisor-network/src/l7/mod.rs)
- [crates/openshell-supervisor-network/src/l7/relay.rs](crates/openshell-supervisor-network/src/l7/relay.rs)
- [crates/openshell-supervisor-network/src/l7/rest.rs](crates/openshell-supervisor-network/src/l7/rest.rs)
- [crates/openshell-supervisor-network/src/l7/rest/http_response.rs](crates/openshell-supervisor-network/src/l7/rest/http_response.rs)
- [crates/openshell-supervisor-network/src/opa.rs](crates/openshell-supervisor-network/src/opa.rs)
- [crates/openshell-supervisor-network/src/proxy.rs](crates/openshell-supervisor-network/src/proxy.rs)
- [crates/openshell-supervisor-network/src/run.rs](crates/openshell-supervisor-network/src/run.rs)
- [e2e/mcp-conformance/README.md](e2e/mcp-conformance/README.md)
- [e2e/rust/src/harness/mod.rs](e2e/rust/src/harness/mod.rs)
- [e2e/rust/tests/forward_proxy_graphql_l7.rs](e2e/rust/tests/forward_proxy_graphql_l7.rs)
- [e2e/rust/tests/forward_proxy_l7_bypass.rs](e2e/rust/tests/forward_proxy_l7_bypass.rs)
- [e2e/rust/tests/host_gateway_alias.rs](e2e/rust/tests/host_gateway_alias.rs)
- [e2e/rust/tests/proxy_egress_pipeline.rs](e2e/rust/tests/proxy_egress_pipeline.rs)

</details>



## Purpose and Scope

The HTTP CONNECT proxy in OpenShell acts as an application-layer network interception and mediation system for sandboxed workloads. It provides process-identity binding, binary integrity verification, SSL/TLS termination, and fine-grained Layer 7 (L7) protocol inspection. This enables detailed security enforcement on outbound connections, including request-level validation and credential binding.

Core capabilities include:
- Mediating outbound HTTP CONNECT requests and transparent connections from sandboxed processes.
- Resolving binary identity through `/proc` inspection and trust-on-first-use (TOFU) SHA-256 verification.
- Enforcing OPA (Open Policy Agent) network access policies at connection and request levels via `OpaEngine` [crates/openshell-supervisor-network/src/opa.rs:178-181]().
- Performing Server Side Request Forgery (SSRF) mitigation by analyzing internal, link-local, and cloud metadata IP addresses.
- Supporting transparent TLS termination and re-signing of requests (e.g., AWS SigV4).
- Inspecting L7 protocols such as REST, WebSocket, GraphQL, JSON-RPC, MCP, and applying middleware chains for request filtering and transformation.

This page documents the supervisor network proxy's architecture, data flow, implementation details of identity resolution, OPA integration, TLS handling, and L7 protocol inspection.

Sources:  
[crates/openshell-supervisor-network/src/proxy.rs:4-48]()  
[crates/openshell-supervisor-network/src/l7/relay.rs:4-13]()  
[crates/openshell-supervisor-network/src/l7/mod.rs:1-171]()  
[crates/openshell-supervisor-network/src/l7/rest.rs:4-120]()  
[crates/openshell-supervisor-network/src/opa.rs:172-185]()  

---

## Proxy Architecture and Lifecycle

The HTTP CONNECT proxy is managed by the network supervisor runtime, which binds a `TcpListener` to accept incoming sandbox network connections and mediates them according to configured policies and inspection settings.

### Listener Binding Modes

- **Network Namespace Mode (Linux):** The proxy binds to the sandbox's virtual Ethernet host address to intercept outbound TCP connections within the sandbox's separate network namespace.
- **Sidecar/Transparent Interception Topology:** In container scenarios, sockets are diverted to the supervisor proxy, handling connection setup and header parsing.

Upon accepting connections, the proxy reads the incoming request, parses the target address, and dispatches handling based on policy and protocol configuration.

Sources:  
[crates/openshell-supervisor-network/src/proxy.rs:60-74]()  
[crates/openshell-supervisor-network/src/run.rs:48-71]()  

---

## Connection Handling Flow

### Diagram: Proxy Accept and Handle Connection Flow (Code Entity Space)

```mermaid
flowchart TD
    A["TcpListener::accept()"] --> B["proxy::handle_tcp_connection()"]
    B --> C["Read MAX_HEADER_BYTES for CONNECT request"]
    C --> D["Parse CONNECT host:port"]
    D --> E{"Is method CONNECT?"}
    E -- "No" --> F["send_deny_response() 403 Forbidden"]
    E -- "Yes" --> G{"Is host == inference.local?"}
    G -- "Yes" --> H["handle_inference_interception()"]
    G -- "No" --> I["OpaEngine::evaluate_network_action()"]
    I --> J["Generate EgressDecision"]
    J --> K{"Allow connection?"}
    K -- "No" --> L["Emit denial event; send 403"]
    K -- "Yes" --> M["destination::validate_destination()"]
    M --> N{"Valid destination?"}
    N -- "No" --> O["Deny with SSRF finding"]
    N -- "Yes" --> P["TcpStream::connect() upstream"]
    P --> Q["Send HTTP 200 CONNECT established"]
    Q --> R["relay::relay_with_inspection()"]
```

Sources:  
[crates/openshell-supervisor-network/src/proxy.rs:55-80]()  
[crates/openshell-supervisor-network/src/opa.rs:71-86]()  

---

## Process Identity and OPA Evaluation

### Binary Identity Resolution

The proxy uses the sandbox's process introspection functionality to identify the binary responsible for the outgoing connection:
1. The proxy inspects `/proc/net/tcp` to identify the socket inode matching the outbound connection.
2. It maps the socket inode to a process PID via `/proc/<pid>/fd`.
3. The binary path is resolved from `/proc/<pid>/exe`.
4. The SHA-256 digest of the binary is checked against cached entries (TOFU) in `BinaryIdentityCache`.
5. It builds a comprehensive `ProcessIdentityEvidence` including binary path, SHA-256, ancestors, and command-line paths (`cmdline_paths`) [crates/openshell-supervisor-network/src/opa.rs:117-128]().

### OPA Policy Decision

The proxy queries the embedded OPA engine (`OpaEngine`) with network access inputs (`NetworkInput`):
- Target host and port [crates/openshell-supervisor-network/src/opa.rs:118-119]()
- Binary path and SHA-256 [crates/openshell-supervisor-network/src/opa.rs:120-121]()
- Ancestor binary paths [crates/openshell-supervisor-network/src/opa.rs:124]()
- Command-line execution paths [crates/openshell-supervisor-network/src/opa.rs:128]()

The OPA query evaluates `openshell.sandbox/network_action` from `sandbox-policy.rego`, producing an `EgressAuthorization`:
- `NetworkAction::Allow { matched_policy }` with matched endpoint configurations.
- `NetworkAction::Deny { reason }`.

### Diagram: Identity Resolution and OPA Query (Code Entity Space)

```mermaid
flowchart TD
    A["proxy::resolve_tcp_peer_identity()"] --> B["identity::BinaryIdentityCache::resolve()"]
    B --> C["Read /proc/net/tcp socket inode"]
    C --> D["Identify owner PID via /proc/<pid>/fd"]
    D --> E["Resolve binary path via /proc/<pid>/exe"]
    E --> F["Verify or cache SHA-256 fingerprint"]
    F --> G["Build egress::ProcessIdentityEvidence"]
    G --> H["opa::OpaEngine::evaluate_network_action()"]
    H --> I["regorus::Engine evaluate openshell.sandbox"]
    I --> J["Return opa::EgressAuthorization"]
```

Sources:  
[crates/openshell-supervisor-network/src/proxy.rs:15-18]()  
[crates/openshell-supervisor-network/src/opa.rs:107-129]()  
[crates/openshell-supervisor-network/data/sandbox-policy.rego:16-24]()  

---

## SSRF Protection and Destination Validation

Despite an OPA policy allowing a connection, destination validation is applied by `destination::validate_destination()`:
- Rejects internal IPs such as RFC 1918 private addresses (`10.0.0.0/8`, `192.168.0.0/16`, etc.), link-local addresses, and loopback IPs [crates/openshell-supervisor-network/src/proxy.rs:31-34]().
- Blocks cloud metadata service IP addresses (e.g., `169.254.169.254`) regardless of hostname alias.
- Allows authorized internal host aliases only when matching exact driver-injected endpoints.

Sources:  
[crates/openshell-supervisor-network/src/proxy.rs:131-135]()  

---

## L7 Protocol Inspection and Supported Providers

When a matched policy endpoint specifies a `protocol` field for L7 inspection, the proxy invokes `relay::relay_inspected_http_stream_for_test` or `relay_with_inspection`:
- Parses each request within the tunnel.
- Evaluates each request against OPA policy for method, path, operation type, and parameters.
- Supports middleware chains (`ChainRunner`) for request/response processing [crates/openshell-supervisor-network/src/opa.rs:26]().
- Forwards allowed requests or returns policy-defined error responses.

### L7EvalContext

The `L7EvalContext` struct holds runtime evaluation state:
- Host, port, and workspace [crates/openshell-supervisor-network/src/l7/relay.rs:47-53]()
- Matched policy name and binary path [crates/openshell-supervisor-network/src/l7/relay.rs:57-59]()
- Secret resolvers and provider credentials [crates/openshell-supervisor-network/src/l7/relay.rs:65-73]()
- Endpoint observation and activity senders [crates/openshell-supervisor-network/src/l7/relay.rs:79-87]()

### Supported Protocol Providers

| Protocol | Implementation / Module | Key Features |
|---|---|---|
| REST | `rest::RestProvider` | HTTP/1.1 request line and headers parsing, path canonicalization options, chunked encoding support [crates/openshell-supervisor-network/src/l7/rest.rs:98-118](). |
| WebSocket | `websocket` module | HTTP upgrade inspection, message frame parsing, `permessage-deflate`, credential rewrite in text frames. |
| GraphQL | `graphql` module | Operation classification (`query`, `mutation`), field extraction, persisted queries support [e2e/rust/tests/forward_proxy_graphql_l7.rs:97-102](). |
| JSON-RPC | `jsonrpc::parse_jsonrpc_http_request` | Inspects JSON-RPC 2.0 method names, payload envelopes, batch limits [crates/openshell-supervisor-network/src/l7/jsonrpc.rs:11-19](). |
| MCP | `mcp` module | Model Context Protocol revision validation, strict tool-name checking [crates/openshell-supervisor-network/src/l7/mod.rs:139-145](). |

### Credential Injection and AWS SigV4 Signing

For provider-credentialed endpoints:
- Placeholders in headers and bodies are detected.
- Dynamic tokens are injected via `TokenGrantResolver` [crates/openshell-supervisor-network/src/l7/relay.rs:81-83]().
- AWS SigV4 signing is supported across modes (`SigV4`, `SigV4Body`, `SigV4NoBody`), buffering request bodies up to 10 MiB when signing payloads [crates/openshell-supervisor-network/src/l7/rest.rs:48-50]().

Sources:  
[crates/openshell-supervisor-network/src/l7/relay.rs:45-88]()  
[crates/openshell-supervisor-network/src/l7/rest.rs:98-150]()  
[crates/openshell-supervisor-network/src/l7/jsonrpc.rs:25-52]()  

---

## Detailed Data Flow Diagram: From Client Connection to L7 Relay

```mermaid
graph TD
    ClientConn["Sandbox TCP Connection"] --> ProxyListener["ProxyHandle TcpListener"]
    ProxyListener --> ProxyAccept["proxy::handle_tcp_connection()"]
    ProxyAccept --> ReadRequest["Read CONNECT Request"]
    ReadRequest --> IdentityResolver["proxy::resolve_tcp_peer_identity()"]
    IdentityResolver --> OpaEval["opa::OpaEngine::evaluate_network_action()"]
    OpaEval --> EgressDecision["Generate EgressDecision"]
    EgressDecision -->|Allow| SSRFCheck["destination::validate_destination()"]
    EgressDecision -->|Deny| DenyResp["Send 403 Forbidden"]
    SSRFCheck -->|Pass| TcpConnect["TcpStream::connect() upstream"]
    TcpConnect --> Send200["Send HTTP 200 CONNECT Established"]
    Send200 --> SelectL7{"L7 Configured?"}
    SelectL7 -->|No| RawRelay["tokio::io::copy_bidirectional()"]
    SelectL7 -->|Yes| L7Relay["relay::relay_inspected_http_stream()"]
    L7Relay --> Providers["L7 Providers (RestProvider, JsonRpc, GraphQL)"]
    Providers --> Middleware["Middleware ChainRunner"]
    Middleware --> Upstream["Upstream Server"]
```

Sources:  
[crates/openshell-supervisor-network/src/proxy.rs:55-80]()  
[crates/openshell-supervisor-network/src/l7/relay.rs:4-13]()  

---

## Summary of Key Classes and Functions

| Class / Function Name | Role / Description | File Path & Code Reference |
|---|---|---|
| `ProxyHandle` | TCP listener and accept loop manager for proxy connections. | `crates/openshell-supervisor-network/src/proxy.rs` [crates/openshell-supervisor-network/src/proxy.rs:60-90]() |
| `resolve_tcp_peer_identity` | Resolves process and binary identity for a connecting TCP socket. | `crates/openshell-supervisor-network/src/proxy.rs` [crates/openshell-supervisor-network/src/proxy.rs:10-18]() |
| `BinaryIdentityCache` | TOFU cache of binary SHA-256 fingerprints for file integrity. | `crates/openshell-supervisor-network/src/proxy.rs` [crates/openshell-supervisor-network/src/proxy.rs:15-16]() |
| `OpaEngine` | Embedded OPA policy engine evaluating network access rules. | `crates/openshell-supervisor-network/src/opa.rs` [crates/openshell-supervisor-network/src/opa.rs:172-181]() |
| `L7EvalContext` | Context container for L7 protocol request evaluation and secrets. | `crates/openshell-supervisor-network/src/l7/relay.rs` [crates/openshell-supervisor-network/src/l7/relay.rs:45-88]() |
| `RestProvider` | HTTP/1.1 protocol provider with path canonicalization and proxy relay. | `crates/openshell-supervisor-network/src/l7/rest.rs` [crates/openshell-supervisor-network/src/l7/rest.rs:98-118]() |

Sources:  
[crates/openshell-supervisor-network/src/proxy.rs:10-90]()  
[crates/openshell-supervisor-network/src/opa.rs:172-181]()  
[crates/openshell-supervisor-network/src/l7/relay.rs:45-88]()  

---

## Observability and Auditing

OpenShell logs proxy and L7 inspection activity using structured OCSF events and tracing instrumentation:
- **OCSF Net:Open Events:** Capture allowed and denied TCP connection opens alongside process attributes.
- **OCSF HTTP Activity:** Records HTTP methods, targets, and response dispositions.
- **Security Findings:** Policy and middleware violations emit structured detection findings for SIEM export.

Sources:  
[crates/openshell-supervisor-network/src/proxy.rs:44-48]()  
[crates/openshell-supervisor-network/src/l7/relay.rs:27-31]()

---

# Page: Log Streaming and Observability

# Log Streaming and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/isolation_registration.rs](crates/openshell-core/src/isolation_registration.rs)
- [crates/openshell-core/src/paths.rs](crates/openshell-core/src/paths.rs)
- [crates/openshell-otel-test-support/Cargo.toml](crates/openshell-otel-test-support/Cargo.toml)
- [crates/openshell-otel-test-support/src/lib.rs](crates/openshell-otel-test-support/src/lib.rs)
- [crates/openshell-otel-test-support/tests/common/mod.rs](crates/openshell-otel-test-support/tests/common/mod.rs)
- [crates/openshell-otel-test-support/tests/tls_gzip_export.rs](crates/openshell-otel-test-support/tests/tls_gzip_export.rs)
- [crates/openshell-otel-test-support/tests/tls_untrusted_export.rs](crates/openshell-otel-test-support/tests/tls_untrusted_export.rs)
- [crates/openshell-otel/Cargo.toml](crates/openshell-otel/Cargo.toml)
- [crates/openshell-otel/src/lib.rs](crates/openshell-otel/src/lib.rs)
- [crates/openshell-server/src/compute/mutation_guard.rs](crates/openshell-server/src/compute/mutation_guard.rs)
- [crates/openshell-server/src/compute/provisioning_deadline.rs](crates/openshell-server/src/compute/provisioning_deadline.rs)
- [crates/openshell-server/src/gateway_metrics.rs](crates/openshell-server/src/gateway_metrics.rs)
- [crates/openshell-server/src/otel_tracing.rs](crates/openshell-server/src/otel_tracing.rs)
- [crates/openshell-server/src/persistence/mutation_lock.rs](crates/openshell-server/src/persistence/mutation_lock.rs)
- [crates/openshell-supervisor-network/src/l7/middleware.rs](crates/openshell-supervisor-network/src/l7/middleware.rs)
- [crates/openshell-supervisor-network/src/l7/token_grant_injection.rs](crates/openshell-supervisor-network/src/l7/token_grant_injection.rs)
- [crates/openshell-supervisor/src/sandbox_instance_host.rs](crates/openshell-supervisor/src/sandbox_instance_host.rs)
- [docs/observability/accessing-logs.mdx](docs/observability/accessing-logs.mdx)
- [docs/observability/gateway-metrics.mdx](docs/observability/gateway-metrics.mdx)
- [docs/observability/logging.mdx](docs/observability/logging.mdx)
- [docs/observability/ocsf-json-export.mdx](docs/observability/ocsf-json-export.mdx)
- [docs/security/best-practices.mdx](docs/security/best-practices.mdx)
- [docs/tutorials/first-network-policy.mdx](docs/tutorials/first-network-policy.mdx)
- [docs/tutorials/github-push-access.mdx](docs/tutorials/github-push-access.mdx)

</details>



## Purpose and Scope

This page documents the log streaming and observability infrastructure within OpenShell, focusing on how sandbox logs are pushed to the gateway, aggregated by the `TracingLogBus`, surfaced via gRPC streaming APIs, and integrated with OpenTelemetry (OTEL) tracing for distributed observability. It details the implementation of the sandbox log push layers, the gateway’s log aggregation bus, OTEL tracing setup, and how logs can be accessed by clients such as the CLI and terminal UI.

---

## Architecture Overview: Log Streaming Pipeline

The log streaming system enables real-time forwarding of sandbox supervisor logs and security audit events to the gateway, which then fans them out to clients or stores them temporarily.

Title: "Sandbox Log Streaming Pipeline Architecture"
```mermaid
graph TB
    subgraph "SandboxSupervisor"
        TS["TracingEvents"]
        OCSF["OCSFEvents"]
        PUSH["LogPushLayer"]
        CHAN["mpscChannel"]
        TASK["BackgroundPushTask"]
    end

    subgraph "Grpctransport"
        RPC["PushSandboxLogsRpc"]
    end

    subgraph "GatewayServer"
        STATE["ServerState"]
        BUS["TracingLogBus"]
        HANDLER["PushSandboxLogsHandler"]
    end

    subgraph "Clients"
        WATCH["WatchSandboxStream"]
        CLI["OpenshellLogsCli"]
        TUI["OpenshellTermTui"]
    end

    TS --> PUSH
    OCSF --> PUSH
    PUSH -->|try_send| CHAN
    CHAN --> TASK
    TASK -->|BatchedRequest| RPC
    RPC --> HANDLER
    HANDLER --> BUS
    BUS --> WATCH
    WATCH --> CLI
    WATCH --> TUI
```

- **Sandbox Supervisor**: Uses a specialized `LogPushLayer` tracing layer that asynchronously sends logs and OCSF audit events into a bounded mpsc channel [crates/openshell-supervisor-process/src/log_push.rs:1-100]().
- **Background Push Task**: Consumes from the channel and forwards batched log lines via the gRPC `PushSandboxLogs` client-streaming RPC to the gateway [crates/openshell-sandbox/src/delegated.rs:30-145]().
- **Gateway Server**: The gRPC handler receives and merges sandbox log lines into the `TracingLogBus` [crates/openshell-server/src/grpc/mod.rs:1-80]().
- **TracingLogBus**: Maintains a recent tail buffer of logs and broadcasts them to watchers [crates/openshell-server/src/tracing_bus.rs:1-100]().
- **Clients**: The CLI and terminal UI watch log streams via gRPC from the gateway and present logs with timestamps and security context [docs/observability/accessing-logs.mdx:9-49]().

Sources:  
- [crates/openshell-server/src/tracing_setup.rs:16-76]()  
- [docs/observability/accessing-logs.mdx:9-74]()  
- [crates/openshell-sandbox/src/delegated.rs:30-145]()  

---

## The `TracingLogBus`: Central Log Aggregation and Distribution

The `TracingLogBus` is the gateway’s main log aggregation component. It collects internal gateway logs and streams pushed sandbox logs into a unified channel for consumption.

### Core Characteristics

- **Initialization**: Created at gateway startup, it returns a `tracing_subscriber::Layer` that injects gateway logs into the bus [crates/openshell-server/src/tracing_setup.rs:18-19]().
- **Buffering**: Holds an in-memory ring buffer of recent log lines for each sandbox, enabling tailing of logs on demand [crates/openshell-server/src/tracing_bus.rs:1-50]().
- **Broadcasting**: Implements a broadcast mechanism so multiple clients can watch logs simultaneously without loss [crates/openshell-server/src/tracing_bus.rs:50-120]().
- **Consumer Watch**: Clients can resume streams, using opaque cursor tokens, to handle disconnect/reconnect scenarios gracefully [docs/observability/accessing-logs.mdx:61-78]().

### Integration Points

- The gateway routing stack calls `push_sandbox_logs()` gRPC server handler to append sandbox logs to the bus [crates/openshell-server/src/grpc/mod.rs:100-150]().
- Clients connect to the `WatchSandbox` streaming RPC, which reads logs merged by the bus from various sandboxes [docs/observability/accessing-logs.mdx:61-78]().
- The CLI command `openshell logs` and the terminal UI consume from the WatchSandbox stream to display logs [docs/observability/accessing-logs.mdx:11-34]().

Sources:  
- [crates/openshell-server/src/tracing_setup.rs:16-79]()  
- [docs/observability/accessing-logs.mdx:50-70]()  

---

## Log Formatting and OCSF Structured Events

OpenShell supports two complementary logging formats for observability and security:

| Format             | Purpose                              | Tooling/Format                 | Notes                                              |
|--------------------|------------------------------------|-------------------------------|----------------------------------------------------|
| Standard Tracing   | Developer-focused debug/info logs  | Rust `tracing` events          | Includes info, warn, error with target and message |
| OCSF Structured    | Security audit, SIEM integration   | `openshell-ocsf` crate events | Maps logs to Open Cybersecurity Schema Framework (OCSF) v1.8.0 event classes |

### OCSF Event Classes and Shorthands

OpenShell emits security-relevant events tagged with OCSF classes, facilitating detailed audit and SIEM ingestion:

| Shorthand    | OCSF Class              | UID  | Description                             |
|--------------|------------------------|------|----------------------------------------|
| `NET:`       | Network Activity        | 4001 | TCP proxy CONNECT, bypass detection    |
| `HTTP:`      | HTTP Activity           | 4002 | L7 enforcement, HTTP forwarding         |
| `SSH:`       | SSH Activity            | 4007 | SSH authentication, handshakes         |
| `PROC:`      | Process Activity        | 1007 | Process lifecycle (launch, exit)        |
| `FINDING:`   | Detection Finding       | 2004 | Security findings (nonce replay etc.)   |
| `CONFIG:`    | Device Config           | 5019 | Policy reload, Landlock setup            |
| `LIFECYCLE:` | Application Lifecycle   | 6002 | Sandbox/supervisor lifecycle events     |
| `API:`       | API Activity            | 6003 | Inference calls, gateway authorization denials |

### Shorthand Log Format

The crate `openshell-ocsf` formats structured events into concise single-line shorthand strings with timestamps formatted as `HH:MM:SS.mmm`, severity tags like `[INFO]`, `[MED]`, `[HIGH]`, and readable context truncation [docs/observability/logging.mdx:70-108]().

Sources:  
- [docs/observability/logging.mdx:14-27]()  
- [docs/observability/logging.mdx:51-65]()  
- [crates/openshell-ocsf/src/format/shorthand.rs:51-60]()  

---

## OpenTelemetry (OTEL) Tracing Integration

OpenShell integrates distributed tracing via OpenTelemetry to provide rich observability into gateway and compute driver activity.

Title: "OpenTelemetry Tracing Data Flow"
```mermaid
graph LR
subgraph "GatewayServer"
    CFG["OtlpConfig"]
    PROVIDER["SdkTracerProvider"]
    LAYER["TargetOtlpLayer"]
end

subgraph "ComputeDriver"
    D_TRACING["ComputeDriverTracing"]
    D_PROVIDER["DriverSdkTracerProvider"]
end

subgraph "OtlpCollector"
    OTLP["OtlpGrpcCollectorEndpoint"]
end

CFG --> PROVIDER
PROVIDER --> LAYER
PROVIDER --> OTLP
D_TRACING --> D_PROVIDER
D_PROVIDER --> OTLP
```

### Key Implementation Points

- **Configuration**: The OTel trace export is enabled via the `[openshell.gateway.otlp]` TOML config section specifying the OTLP endpoint [crates/openshell-server/src/otel_tracing.rs:11-34]().
- **Service Identity**: Service name defaults to `"openshell-gateway"` unless overridden [crates/openshell-server/src/otel_tracing.rs:35-38]().
- **Tracing Layer**: `otel_tracing` builds a `tracing_subscriber::Layer` that forwards gateway spans to the OTLP exporter [crates/openshell-server/src/otel_tracing.rs:118-184]().
- **Error Handling**: Helper types and guards (`mark_error`, `ErrorStatusGuard`) mark spans as failed automatically on errors [crates/openshell-otel/src/lib.rs:66-115]().
- **gRPC Interception**: `TracedGrpcStream` wraps outbound response streams to record status [crates/openshell-otel/src/grpc.rs:17-60]().

Sources:  
- [crates/openshell-server/src/otel_tracing.rs:11-184]()  
- [crates/openshell-otel/src/lib.rs:63-108]()  
- [crates/openshell-otel/src/grpc.rs:17-63]()  

---

## Accessing Logs

Clients can consume logs through multiple interfaces:

### CLI Streaming

The `openshell logs` CLI command streams logs from the gateway in real-time via gRPC [docs/observability/accessing-logs.mdx:11-18](). Each line includes timestamp, source, level, and message [docs/observability/accessing-logs.mdx:19-28]().

### Terminal UI (TUI)

The `openshell term` terminal UI displays sandbox logs with the same formatting and live updates as the CLI [docs/observability/accessing-logs.mdx:32-34]().

### Main Process Container Logs

Main process stdout and stderr are written to the container runtime logs [docs/observability/accessing-logs.mdx:36-39](). Use container tooling to read them:
- `docker logs <container>` [docs/observability/accessing-logs.mdx:43]()
- `kubectl logs <pod> -c agent` [docs/observability/accessing-logs.mdx:41]()
- `podman logs <container>` [docs/observability/accessing-logs.mdx:44]()

### Direct Sandbox Filesystem Access

The supervisor writes shorthand logs to `/var/log/openshell.YYYY-MM-DD.log` inside the supervisor filesystem [docs/observability/accessing-logs.mdx:79-81]().

### Loss Awareness and Resume

The watch stream supports opaque cursor tokens that allow clients to resume after disconnects [docs/observability/accessing-logs.mdx:61-78](). The gateway distinguishes recoverable lag from unrecoverable gaps (`OUT_OF_RANGE`) [docs/observability/accessing-logs.mdx:66-70]().

Sources:  
- [docs/observability/accessing-logs.mdx:9-120]()  
- [crates/openshell-sandbox/src/container_log.rs:25-177]()  

---

## Appendix: Key Code Entities and Their Relationships

Title: "Log Streaming Component Class Relationships"
```mermaid
classDiagram
    class LogPushLayer{
        +Layer
        +try_send(SandboxLogLine)
    }
    
    class MainSession{
        -OutputLog
        +publish(MainOutput)
    }
    
    class TracingLogBus{
        +layer() Layer
        +broadcast(SandboxLogLine)
    }
    
    class RunPushLoop{
        +async fn run()
        -mpscReceiver
        -client PushSandboxLogsClient
    }
    
    LogPushLayer --> MpscSender : emits
    RunPushLoop ..> MpscReceiver : consumes
    RunPushLoop --> PushSandboxLogsClient : rpc
    PushSandboxLogsClient --> PushSandboxLogsHandler : streams
    PushSandboxLogsHandler --> TracingLogBus : aggregates
    TracingLogBus --> OpenshellLogsCli : CLI
    TracingLogBus --> OpenshellTermTui : TUI
```

Sources:  
- [crates/openshell-sandbox/src/main_session.rs:25-195]()  
- [crates/openshell-sandbox/src/delegated.rs:30-145]()  
- [crates/openshell-server/src/tracing_setup.rs:16-160]()  

---

## References

1. **Sandbox supervisor main session and log retention**: `crates/openshell-sandbox/src/main_session.rs` [25-195]()  
2. **Sandbox log push assembly**: `crates/openshell-sandbox/src/delegated.rs` [30-145]()  
3. **Gateway tracing setup and `TracingLogBus` integration**: `crates/openshell-server/src/tracing_setup.rs` [16-160]()  
4. **OpenTelemetry tracing provider and layer**: `crates/openshell-server/src/otel_tracing.rs` [1-184]()  
5. **OTEL shared crate with error mark and tracing helpers**: `crates/openshell-otel/src/lib.rs` [63-115]()  
6. **gRPC request tracing via OTEL**: `crates/openshell-otel/src/grpc.rs` [17-63]()  
7. **Accessing logs guide**: `docs/observability/accessing-logs.mdx` [9-120]()  
8. **OCSF formatting and event class reference**: `crates/openshell-ocsf/src/format/shorthand.rs` [51-60]()

---

# Page: OCSF Audit Logging

# OCSF Audit Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-ocsf-validate/src/lib.rs](crates/openshell-ocsf-validate/src/lib.rs)
- [crates/openshell-ocsf/Cargo.toml](crates/openshell-ocsf/Cargo.toml)
- [crates/openshell-ocsf/src/builders/base.rs](crates/openshell-ocsf/src/builders/base.rs)
- [crates/openshell-ocsf/src/builders/config.rs](crates/openshell-ocsf/src/builders/config.rs)
- [crates/openshell-ocsf/src/builders/finding.rs](crates/openshell-ocsf/src/builders/finding.rs)
- [crates/openshell-ocsf/src/builders/http.rs](crates/openshell-ocsf/src/builders/http.rs)
- [crates/openshell-ocsf/src/builders/lifecycle.rs](crates/openshell-ocsf/src/builders/lifecycle.rs)
- [crates/openshell-ocsf/src/builders/mod.rs](crates/openshell-ocsf/src/builders/mod.rs)
- [crates/openshell-ocsf/src/builders/network.rs](crates/openshell-ocsf/src/builders/network.rs)
- [crates/openshell-ocsf/src/builders/process.rs](crates/openshell-ocsf/src/builders/process.rs)
- [crates/openshell-ocsf/src/builders/ssh.rs](crates/openshell-ocsf/src/builders/ssh.rs)
- [crates/openshell-ocsf/src/ctx.rs](crates/openshell-ocsf/src/ctx.rs)
- [crates/openshell-ocsf/src/enums/mod.rs](crates/openshell-ocsf/src/enums/mod.rs)
- [crates/openshell-ocsf/src/enums/os_type.rs](crates/openshell-ocsf/src/enums/os_type.rs)
- [crates/openshell-ocsf/src/events/mod.rs](crates/openshell-ocsf/src/events/mod.rs)
- [crates/openshell-ocsf/src/format/shorthand.rs](crates/openshell-ocsf/src/format/shorthand.rs)
- [crates/openshell-ocsf/src/lib.rs](crates/openshell-ocsf/src/lib.rs)
- [crates/openshell-ocsf/src/objects/device.rs](crates/openshell-ocsf/src/objects/device.rs)
- [crates/openshell-ocsf/src/objects/http.rs](crates/openshell-ocsf/src/objects/http.rs)
- [crates/openshell-ocsf/tests/roundtrip.rs](crates/openshell-ocsf/tests/roundtrip.rs)
- [crates/openshell-supervisor-process/src/log_push.rs](crates/openshell-supervisor-process/src/log_push.rs)
- [e2e/rust/tests/ocsf_jsonl_conformance.rs](e2e/rust/tests/ocsf_jsonl_conformance.rs)

</details>



The purpose of this page is to document the `openshell-ocsf` crate, OCSF v1.8.0 event classes and builders, data schemas, severity mappings, log streaming, and OCSF JSONL export for SIEM integration within OpenShell.

---

## Purpose and Scope

The OpenShell audit logging system provides structured, high-fidelity security events for all sandbox activities. By leveraging the **Open Cybersecurity Schema Framework (OCSF) v1.8.0**, OpenShell ensures that network connections, HTTP requests, process executions, and security findings are logged in a vendor-neutral format suitable for ingestion by SIEMs and security data lakes.

The implementation resides primarily in the `openshell-ocsf` crate, supporting dual formatting (`format_shorthand` and OCSF JSONL), type-safe event builders, and integration with the tracing and log-push infrastructure.

Sources: [crates/openshell-ocsf/src/lib.rs:4-23]()

---

## Architecture and Data Flow

Audit logging is tightly integrated with the `openshell-sandbox` tracing pipeline and the supervisor push layers. Events are captured at points of enforcement or observation, converted into typed OCSF events via builder APIs, formatted into JSONL or human-readable shorthand, and streamed or persisted for external collection.

### Audit Log Pipeline

```mermaid
graph TD
    subgraph SandboxContainer ["Sandbox Container"]
        A[App_Process] -- "Network / HTTP Request" --> B[HTTP_CONNECT_Proxy]
    end

    subgraph Supervisor ["openshell-sandbox supervisor"]
        B -- "Conveys Event" --> C[DenialAggregator]
        C -- "Flushes Event Data" --> D[MechanisticMapper]
        D -- "Builds OcsfEvent" --> E[openshell-ocsf crate Builders & Objects]

        E -- "to_json() -> JSONL" --> F["/var/log/openshell-ocsf.YYYY-MM-DD.log"]
        E -- "format_shorthand() -> single line string" --> G["openshell.log shorthand format"]

        E -- "Tracing event emitted" --> H[LogPushLayer]
        H -- "gRPC PushLogs to Gateway" --> I[Gateway openshell-server]
    end

    subgraph GatewayServer ["Gateway Server"]
        I -- "Policy submission" --> J[Draft Rule Store]
    end
```

Sources: [crates/openshell-ocsf/src/builders/mod.rs:4-8](), [crates/openshell-ocsf/src/builders/http.rs:82-118](), [crates/openshell-sandbox/src/mechanistic_mapper.rs:4-13]()

---

## OCSF Event Classes

OpenShell maps sandbox activities to canonical OCSF v1.8.0 event classes. This enables security analysts and SIEM systems to interpret logs consistently across environments.

| Shorthand Prefix | OCSF Class Name | Class UID | OpenShell Trigger | Key Fields Captured |
|------------------|-----------------|-----------|-------------------|---------------------|
| `NET:` | Network Activity | 4001 | TCP proxy CONNECT, SSRF detection | `src_endpoint`, `dst_endpoint`, `actor.process`, `firewall_rule` |
| `HTTP:` | HTTP Activity | 4002 | HTTP L7 forward requests | `http_request.url`, `http_method`, `firewall_rule`, `status_detail` |
| `SSH:` | SSH Activity | 4007 | Interactive sandbox access | `auth_type`, `protocol_ver`, `src_endpoint` |
| `PROC:` | Process Activity | 1007 | Sandbox process lifecycle | `process.name`, `pid`, `launch_type`, `exit_code` |
| `FINDING:` | Detection Finding | 2004 | Security bypass/replay attacks | `finding_info.title`, `confidence_id`, `attacks` (MITRE ATT&CK) |
| `CONFIG:` | Device Config State Change | 5019 | Policy reloads, Landlock setup | `state`, `security_level` |
| `LIFECYCLE:` | Application Lifecycle | 6002 | Supervisor start/stop | `activity_name` (Start/Stop), `app.name` |
| `API:INFERENCE:` | API Activity | 6003 | AI Inference call observability | `ai_operation` profile: model, provider, tokens |

Sources: [crates/openshell-ocsf/src/builders/network.rs:40-115](), [crates/openshell-ocsf/src/builders/http.rs:13-152](), [crates/openshell-ocsf/src/builders/ssh.rs:13-27](), [crates/openshell-ocsf/src/builders/process.rs:60-75]()

---

## Implementation Details

### The `openshell-ocsf` Crate Structure

The crate exposes foundational modules for types, enums, objects, builders, and formatters:

- **Events**: Canonical structs implementing OCSF v1.8.0 definitions (`NetworkActivityEvent`, `HttpActivityEvent`, `SshActivityEvent`, `ProcessActivityEvent`, etc.).
- **Enums**: Strongly typed enumerations such as `SeverityId`, `ActionId`, `ActivityId`, `DispositionId`, and `StatusId`.
- **Objects**: Reusable OCSF domain models including `Endpoint`, `Process`, `FirewallRule`, `Metadata`, `Product`, and `HttpRequest`.

Sources: [crates/openshell-ocsf/src/lib.rs:4-35]()

---

### Event Context and Shared Metadata

The `EventContext` struct holds immutable environmental data initialized at sandbox startup or bound per thread via `bind_thread_ctx`:

```rust
pub struct EventContext {
    pub sandbox_id: String,
    pub sandbox_name: String,
    pub container_image: String,
    pub hostname: String,
    pub product_version: String,
    pub proxy_ip: IpAddr,
    pub proxy_port: u16,
    pub origin: EventOrigin,
}
```

The producing component is tracked via `EventOrigin`, distinguishing between a `Supervisor` and a named `Gateway`. Context resolution uses thread-local bindings (`THREAD_CTX`) falling back to process-wide settings.

Sources: [crates/openshell-ocsf/src/builders/mod.rs:125-206](), [crates/openshell-ocsf/src/ctx.rs:13-61]()

---

### Fluent Builders and Compile-Time Enforcement

Each OCSF event class features a dedicated builder implementing type-state or conditional validation patterns. For example, `HttpActivityBuilder` requires an HTTP request or response before building, enforced through marker types like `MissingHttpContext` and `HasHttpContext`.

Macro helpers such as `impl_builder_setters!`, `impl_activity_setter!`, and `impl_action_disposition_setters!` standardize setter boilerplate across `NetworkActivityBuilder`, `SshActivityBuilder`, and `ProcessActivityBuilder`.

Sources: [crates/openshell-ocsf/src/builders/mod.rs:9-93](), [crates/openshell-ocsf/src/builders/http.rs:12-80](), [crates/openshell-ocsf/src/builders/network.rs:12-73](), [crates/openshell-ocsf/src/builders/ssh.rs:12-65](), [crates/openshell-ocsf/src/builders/process.rs:12-60]()

---

### Dual Formatters and Shorthand Rendering

Events can be serialized into OCSF-compliant JSON lines (`to_json()`, `to_json_line()`) or rendered via `format_shorthand()` into human-readable single-line entries. The shorthand format uses `format_ts()` for timestamps, `severity_tag()` for bracketed tags, and escaped fields for vertical scannability.

```text
NET:OPEN [INFO] ALLOWED python3(42) -> api.example.com:443
NET:OPEN [MED] DENIED python3(42) -> blocked.com:443
```

Sources: [crates/openshell-ocsf/src/format/shorthand.rs:13-61]()

---

### Log Streaming and Observability

The `LogPushLayer` integrates with the `tracing` subscriber framework to capture log and OCSF events, buffering them into a `LogSink` channel (`LOG_PUSH_QUEUE_LINES`) and streaming them via the `PushSandboxLogs` gRPC client.

```rust
pub struct LogSink {
    sandbox_id: Arc<str>,
    tx: mpsc::Sender<SandboxLogLine>,
}
```

Events are transmitted best-effort (`try_send`) to prevent sandbox performance degradation or deadlock under heavy logging loads.

Sources: [crates/openshell-supervisor-process/src/log_push.rs:22-110]()

---

## Detailed Event Class Relationships: Natural Language to Code Mapping

### Mapping: Real-World Event to Code Builders and Context

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A[Sandbox_Event_HTTP_CONNECT_Deny]
        B[Policy_Decision_Deny]
        C[User_Action_SSH_Login]
        D[Process_Activity_exec_python]
    end

    subgraph CodeEntitySpace ["Code Entity Space openshell-ocsf crate"]
        E[/EventContext immutable sandbox metadata/]
        F[HttpActivityBuilder]
        G[SshActivityBuilder]
        H[ProcessActivityBuilder]
        I[OcsfEvent]
    end

    A -->|Creates EventContext| E
    B -->|Calls builder| F
    C -->|Calls builder| G
    D -->|Calls builder| H

    E -->|Borrow and configure| F
    E -->|Borrow and configure| G
    E -->|Borrow and configure| H

    F -->|build produces| I
    G -->|build produces| I
    H -->|build produces| I
```

Sources: [crates/openshell-ocsf/src/builders/mod.rs:125-206](), [crates/openshell-ocsf/src/builders/http.rs:12-80](), [crates/openshell-ocsf/src/builders/ssh.rs:12-65](), [crates/openshell-ocsf/src/builders/process.rs:12-60]()

---

### OCSF Event Output Flow Within Sandbox Supervisor

```mermaid
sequenceDiagram
    participant Supervisor as openshell_sandbox_supervisor
    participant Builder as HttpActivityBuilder
    participant Tracing as LogPushLayer
    participant Gateway as openshell_gateway

    Supervisor->>Builder: Create EventContext and set fields
    Builder->>Supervisor: Build OcsfEvent
    Supervisor->>Tracing: Emit tracing event with OcsfEvent
    Tracing->>Gateway: PushSandboxLogs gRPC request
    Gateway->>Gateway: Persist or forward OCSF JSONL event
```

Sources: [crates/openshell-ocsf/src/lib.rs:4-35](), [crates/openshell-supervisor-process/src/log_push.rs:92-151]()

---

# Page: Policy System

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/net.rs](crates/openshell-core/src/net.rs)
- [crates/openshell-policy/src/lib.rs](crates/openshell-policy/src/lib.rs)
- [crates/openshell-policy/src/merge.rs](crates/openshell-policy/src/merge.rs)
- [crates/openshell-providers/src/profiles.rs](crates/openshell-providers/src/profiles.rs)
- [crates/openshell-sandbox/src/mechanistic_mapper.rs](crates/openshell-sandbox/src/mechanistic_mapper.rs)
- [e2e/python/test_sandbox_policy.py](e2e/python/test_sandbox_policy.py)
- [proto/sandbox.proto](proto/sandbox.proto)
- [sdk/go/proto/sandboxv1/sandbox.pb.go](sdk/go/proto/sandboxv1/sandbox.pb.go)

</details>



The policy system controls sandboxed AI agent behavior through a declarative and extensible policy language. It defines rules governing filesystem access, process privileges, and network communications, balancing strong kernel-level enforcement with flexible, dynamic network policy evaluation. The system includes integrated validation, runtime enforcement layers, live updates, automated recommendations, and formal verification tools to ensure security and usability.

This page provides a high-level overview of the key components and concepts within the policy system and links to detailed technical child pages.

---

## Policy Language and Data Model Overview

OpenShell policies are expressed as structured YAML documents following a canonical schema. These are parsed into the `SandboxPolicy` protobuf message used at runtime. The core `SandboxPolicy` contains distinct domains representing:

- **FilesystemPolicy** — Controls directories with read-only and read-write permissions [proto/sandbox.proto:39-46]().
- **LandlockPolicy** — Configures Linux Landlock LSM capabilities for kernel-level isolation [proto/sandbox.proto:49-52]().
- **ProcessPolicy** — Specifies user and group identities for process execution [proto/sandbox.proto:55-60]().
- **NetworkPolicyRules** — Defines allowed network endpoints and binary scopes, supporting both layer 4 (connection-level) and layer 7 (application-layer) filtering [proto/sandbox.proto:63-70]().
- **NetworkMiddlewares** — Configurable middleware chains for advanced network egress inspection [proto/sandbox.proto:73-86]().

These domains enforce sandbox boundaries at different points of the system and vary in mutability and enforcement layers.

### Policy Protobuf Structure and Code Entities

```mermaid
graph TB
    subgraph "Policy Data Model [proto/sandbox.proto]"
        SandboxPolicy["SandboxPolicy (message) [proto/sandbox.proto:21-36]"]
        FilesystemPolicy["FilesystemPolicy (message) [proto/sandbox.proto:39-46]"]
        LandlockPolicy["LandlockPolicy (message) [proto/sandbox.proto:49-52]"]
        ProcessPolicy["ProcessPolicy (message) [proto/sandbox.proto:55-60]"]
        NetworkPolicies["network_policies: map<string, NetworkPolicyRule> [proto/sandbox.proto:63-70]"]
        NetworkMiddlewares["network_middlewares: map<string, NetworkMiddlewareConfig> [proto/sandbox.proto:73-86]"]
    end
    SandboxPolicy --> FilesystemPolicy
    SandboxPolicy --> LandlockPolicy
    SandboxPolicy --> ProcessPolicy
    SandboxPolicy --> NetworkPolicies
    SandboxPolicy --> NetworkMiddlewares
```

**Sources:** [proto/sandbox.proto:19-86](), [crates/openshell-policy/src/lib.rs:37-69]()

---

## Enforcement Layers and Policy Domains

Each policy domain maps to a different enforcement point within the sandbox runtime architecture:

| Policy Domain       | Enforcement Layer                                             | Mutability               | Code Reference            |
|---------------------|---------------------------------------------------------------|--------------------------|---------------------------|
| `filesystem`        | Linux Landlock LSM applied pre-exec, restricts FS access      | Static (immutable at run) | [crates/openshell-sandbox]() (enforcement logic) |
| `landlock`          | Landlock ruleset configuration at sandbox startup            | Static                    |                           |
| `process`           | User/group IDs set via `setuid/setgid` before exec            | Static                    |                           |
| `network_policies`  | Evaluated connection-level and request-level via OPA engine   | Dynamic (hot-reloadable)  | [crates/openshell-sandbox]() (OpaEngine integration) |
| `network_middlewares` | Runtime middleware chain invoked by network proxy            | Dynamic                   |                           |

This layered approach combines compile-time, kernel, supervisor, and proxy enforcement for defense-in-depth.

**Sources:** [proto/sandbox.proto:21-86]()

---

## Runtime Evaluation with OPA Engine Integration

OpenShell embeds an Open Policy Agent (OPA) engine to evaluate network policy rules dynamically on each connection attempt or L7 request. Key features include:

- **Binary Identity Binding:** The network proxy extracts the executable path of each outgoing connection’s initiating binary by reading `/proc/<pid>/exe` and verifies it against policy-defined allowed binaries. Trust-on-first-use with SHA256 hashing ensures integrity.
- **SSRF Protection:** Policies may define `allowed_ips` for endpoints, replacing the default internal-IP block with explicit allowlists [proto/sandbox.proto:160-167](). This prevents server-side request forgery attacks [crates/openshell-core/src/net.rs:57-79]().
- **Fail-Closed Quarantine:** If policy evaluation fails or is ambiguous, the sandbox can deny connections to prevent unintended access.

The `OpaEngine` evaluates the `SandboxPolicy`'s network rules, expanding shorthand access presets, validating rules, and enforcing L4 and L7 network boundaries.

```mermaid
graph LR
    Proxy["Supervisor Transparent CONNECT Proxy"]
    OpaEngine["OpaEngine (policy evaluator)"]
    NetworkPolicy["SandboxPolicy.network_policies"]
    BinaryID["Binary Identity Resolver (/proc/<pid>/exe + SHA256)"]

    Proxy -->|Identify Binary| BinaryID
    Proxy -->|Query Permissions| OpaEngine
    OpaEngine --> NetworkPolicy
```

**Sources:** [crates/openshell-policy/src/lib.rs:37-69](), [proto/sandbox.proto:63-170](), [crates/openshell-core/src/net.rs:57-79]()

---

## Policy Loading, Validation, and Preprocessing

Policy YAML documents are parsed using the `openshell-policy-schema` crate, which strongly enforces the schema with strict field verification [crates/openshell-policy/src/lib.rs:60-69]().

Validation steps include:

- **Semantic Checks:** Ensure protocol-specific L7 fields are only present when their corresponding protocols are selected [crates/openshell-policy/src/l7_validate.rs]().
- **Ambiguity Detection:** Before sandbox launch, the gateway checks for conflicting network endpoint definitions that could cause ambiguous routing or rule application [crates/openshell-policy/src/ambiguity.rs:24]().
- **Default and Merge Semantics:** Provider policies can be overlaid with sandbox-owned rules with deterministic merge behavior [crates/openshell-policy/src/merge.rs:30-145](). Advisory rules are expanded and canonicalized against the live effective policy to preserve non-ambiguous contracts [crates/openshell-policy/src/merge.rs:30-45]().

This preprocessing is implemented mainly in the `openshell-policy` crate, which provides conversion to the runtime protobufs and enforces validation logic before persisting policies [crates/openshell-policy/src/lib.rs:6-10]().

```mermaid
graph LR
    YAML["Policy YAML (PolicyFile)"]
    Parser["openshell-policy-schema Parser"]
    Validation["Semantic Validator and Ambiguity Checker"]
    Proto["SandboxPolicy Protobuf"]
    Gateway["Gateway server policy handlers"]

    YAML --> Parser --> Validation --> Proto --> Gateway
```

**Sources:** [crates/openshell-policy/src/lib.rs:55-167](), [crates/openshell-policy/src/ambiguity.rs:1-24]()

---

## Static vs Dynamic Policies and Live Updates

- **Static Policy Fields** (`filesystem`, `landlock`, `process`): Applied once during sandbox startup and immutable at runtime. These deeply affect kernel-level isolation and user privileges.
- **Dynamic Policy Fields** (`network_policies`, `network_middlewares`): Hot-reloadable on a live sandbox. Changes trigger immediate enforcement updates including closing pinned connections and re-evaluating in-flight requests.

The gateway manages versioned policy generations with support for last-known-good snapshots and robust failure modes. Hot reloads are communicated to the supervisor and proxy processes, ensuring smooth transitions without sandbox restarts.

**Sources:** [proto/sandbox.proto:21-36]()

---

## Policy Recommendations and the Mechanistic Mapper

OpenShell collects denial summaries from runtime audits for policy improvement:

- The **Mechanistic Mapper** (`crates/openshell-sandbox/src/mechanistic_mapper.rs`) automatically generates draft `NetworkPolicyRule` proposals by analyzing denied connection attempts grouped by `(host, port, binary)` tuples [crates/openshell-sandbox/src/mechanistic_mapper.rs:46-74]().
- It provides structured, confidence-weighted recommendations without requiring LLM-based reasoning [crates/openshell-sandbox/src/mechanistic_mapper.rs:5-13]().
- These proposals form the baseline for the **Policy Advisor**, which wraps them with richer contextual rationale and approval workflows [crates/openshell-sandbox/src/mechanistic_mapper.rs:11-13]().

```mermaid
graph LR
    Denials["DenialSummary (runtime audit logs)"]
    Mapper["Mechanistic Mapper\n(crates/openshell-sandbox/src/mechanistic_mapper.rs)"]
    Proposals["Draft PolicyChunk proposals"]
    PolicyAdvisor["Policy Advisor (LLM-enhanced recommendations)"]

    Denials --> Mapper --> Proposals --> PolicyAdvisor
```

**Sources:** [crates/openshell-sandbox/src/mechanistic_mapper.rs:1-181](), [crates/openshell-policy/src/merge.rs:30-142]()

---

## Formal Policy Verification (openshell-prover)

Formal verification uses an SMT solver (Z3) to analyze sandbox policies for security guarantees:

- **Capability Registry:** Tracks binary capabilities and credential scopes to model delegation.
- **Exfiltration Analysis:** Detects potential data leak paths through policy rules.
- **Risk Assessment:** Accepts or flags defined risk classes for fine-grained enforcement.
- **CLI Tool:** The `openshell-prover` CLI enables operators to verify draft policies before approval.

This rigorous tool augments human review and runtime enforcement by mathematically proving policy soundness.

**Sources:** [crates/openshell-policy/src/lib.rs:1-12]()

---

## Child Pages

The details of policy system components are covered in dedicated child pages:

- [Policy Language and Schema](#7.1) — YAML policy schema, protobuf message, and merge semantics.
- [Static vs Dynamic Policies and Live Updates](#7.2) — Immutable vs hot-reloadable policy domains.
- [OPA Engine Integration](#7.3) — OpaEngine internals and Rego evaluation.
- [L4 and L7 Enforcement](#7.4) — Network connection and request-level evaluation.
- [Policy Validation and Recommendations](#7.5) — Validation pipeline and the Policy Advisor.
- [Formal Policy Verification (openshell-prover)](#7.6) — SMT solver-based formal analysis.

---

# Summary Diagram: Natural Language Concepts to Code Entities in Policy System

```mermaid
graph TD
    PolSys["Policy System"]
    YAMLPolicy["Policy YAML (PolicyFile)"]
    SandboxPolicyProto["SandboxPolicy protobuf"]
    OpaEngine["OpaEngine"]
    SupervisorProxy["Supervisor Proxy"]
    GatewayServer["Gateway server"]
    Mapper["Policy Mechanistic Mapper"]
    Prover["openshell-prover (formal verifier)"]

    PolSys --> YAMLPolicy
    YAMLPolicy --> SandboxPolicyProto
    SandboxPolicyProto --> GatewayServer
    GatewayServer -->|Load Validate Persist| SandboxPolicyProto

    SandboxPolicyProto --> OpaEngine
    SupervisorProxy --> OpaEngine
    OpaEngine -->|Evaluate network policy| SandboxPolicyProto

    GatewayServer --> Mapper
    Mapper -->|Recommendations| GatewayServer

    GatewayServer --> Prover
    Prover -->|Formal analysis| GatewayServer
```

---

OpenShell's policy system tightly integrates declarative policy specification, validation, runtime enforcement, and policy lifecycle management to provide a comprehensive security boundary for AI sandboxes.

**Sources:** [proto/sandbox.proto:19-86](), [crates/openshell-policy/src/lib.rs:37-169](), [crates/openshell-policy/src/merge.rs:1-142](), [crates/openshell-sandbox/src/mechanistic_mapper.rs:1-181](), [crates/openshell-core/src/net.rs:57-79]()

---

# Page: Policy Language and Schema

# Policy Language and Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/net.rs](crates/openshell-core/src/net.rs)
- [crates/openshell-policy/src/lib.rs](crates/openshell-policy/src/lib.rs)
- [crates/openshell-policy/src/merge.rs](crates/openshell-policy/src/merge.rs)
- [crates/openshell-providers/src/profiles.rs](crates/openshell-providers/src/profiles.rs)
- [crates/openshell-sandbox/src/mechanistic_mapper.rs](crates/openshell-sandbox/src/mechanistic_mapper.rs)
- [docs/extensibility/isolation-backends.mdx](docs/extensibility/isolation-backends.mdx)
- [docs/how-it-works/policies/default-policy.mdx](docs/how-it-works/policies/default-policy.mdx)
- [docs/how-it-works/policies/manage-policies.mdx](docs/how-it-works/policies/manage-policies.mdx)
- [docs/how-it-works/policies/network-rules.mdx](docs/how-it-works/policies/network-rules.mdx)
- [docs/how-it-works/policies/overview.mdx](docs/how-it-works/policies/overview.mdx)
- [docs/how-it-works/policies/schema.mdx](docs/how-it-works/policies/schema.mdx)
- [e2e/python/test_sandbox_policy.py](e2e/python/test_sandbox_policy.py)
- [proto/sandbox.proto](proto/sandbox.proto)
- [sdk/go/proto/sandboxv1/sandbox.pb.go](sdk/go/proto/sandboxv1/sandbox.pb.go)

</details>



This page documents the policy language and schema used within OpenShell for controlling sandbox behavior. It details the YAML declarative schema, the `SandboxPolicy` protobuf message defining the runtime policy model, and the `openshell-policy` crate that implements parsing, validation, composition, and merge semantics. Additionally, it covers the default restrictive base policy and how multiple policy layers compose into an effective runtime policy.

Policies govern sandbox filesystem, process, and network behavior with fine-grained controls enforced at kernel and userspace layers, enabling strong security guarantees for AI agent workloads.

---

## Policy Language Representations

OpenShell maintains two canonical representations of sandbox policy data, which support full bidirectional conversion:

| Representation        | Format       | Usage                               | Location                                       |
|----------------------|--------------|-----------------------------------|------------------------------------------------|
| YAML Policy Schema   | Human-readable YAML | Authoring policies, CLI input   | `openshell-policy-schema` crate types with Rust conversion in `crates/openshell-policy/src/lib.rs` |
| SandboxPolicy Proto  | Protobuf message | Gateway internal storage, gRPC transport | `proto/sandbox.proto` |

The `openshell-policy` crate implements the conversion logic between YAML and protobuf representations and performs runtime validation and composition.

### Data Flow: YAML to Protobuf

The authored YAML schema is loaded into the `PolicyFile` Rust struct (from `openshell-policy-schema` crate), deserialized using Serde, then converted into the protobuf `SandboxPolicy` message via adapter functions. This message is used internally by the gateway and sandbox supervisor.

Title: YAML to Protobuf Data Flow
```mermaid
flowchart LR
    subgraph YAMLSpace["YAML Space"]
      YAML["YAMLPolicyFile"] 
    end
    subgraph RustSchema["Rust Schema Crate"]
      YAML --> |"SerdeDeserialize"| PolicyFile["PolicyFileStruct\n(openshell_policy_schema)"]
      PolicyFile --> |"to_protoConversion"| SandboxPolicy["SandboxPolicyProto\n(openshell.sandbox.v1)"]
    end
    subgraph GatewayRuntime["Gateway Runtime"]
      SandboxPolicy --> GatewayDB["GatewayStore\n(crates/openshell-server)"]
    end
```
Sources: [crates/openshell-policy/src/lib.rs:57-69](), [proto/sandbox.proto:21-36]()

### Data Flow: Protobuf to YAML

Protobuf `SandboxPolicy` messages are converted back into the schema `PolicyFile` Rust struct with `BTreeMap` used for maps to ensure deterministic key ordering. This struct is then serialized to YAML for display with CLI commands like `openshell policy get`.

Title: Protobuf to YAML Data Flow
```mermaid
flowchart LR
    subgraph GatewayRuntime["Gateway Runtime"]
      SandboxPolicy["SandboxPolicyProto"] 
    end
    subgraph RustSchema["Rust Schema Crate"]
      SandboxPolicy --> |"from_protoConversion"| PolicyFile["PolicyFileStruct\n(BTreeMap)"]
      PolicyFile --> |"serde_yamlSerialization"| YAML["YAMCOutputString"]
    end
```
Sources: [crates/openshell-policy/src/lib.rs:60-69](), [proto/sandbox.proto:21-36]()

---

## The `SandboxPolicy` Protobuf Message

The runtime policy is defined by the `SandboxPolicy` protobuf message (`proto/sandbox.proto`). It aggregates layered security controls:

```protobuf
message SandboxPolicy {
  uint32 version = 1;
  FilesystemPolicy filesystem = 2;
  LandlockPolicy landlock = 3;
  ProcessPolicy process = 4;
  map<string, NetworkPolicyRule> network_policies = 5;
  map<string, NetworkMiddlewareConfig> network_middlewares = 6;
}
```

### Core Components

| Field               | Description                                             |
|---------------------|---------------------------------------------------------|
| `version`           | Policy version number.                                  |
| `filesystem`        | Filesystem access control via Landlock LSM.            |
| `landlock`          | Landlock compatibility and enforcement settings.       |
| `process`           | Runtime user/group identity for sandboxed processes.   |
| `network_policies`  | Map of named network access rules.                      |
| `network_middlewares`| Map of reusable middleware configurations for network requests. |

### Supporting Messages

- **FilesystemPolicy**: specifies read-only and read-write allowed paths and whether to include the working directory [proto/sandbox.proto:38-46]().
- **LandlockPolicy**: controls Landlock kernel module mode (`best_effort` or `hard_requirement`) [proto/sandbox.proto:48-52]().
- **ProcessPolicy**: sets the user and group inside the sandbox [proto/sandbox.proto:54-60]().
- **NetworkPolicyRule**: defines allowed network endpoint hosts/ports and binaries authorized to connect [proto/sandbox.proto:62-70]().
- **NetworkMiddlewareConfig**: defines ordered supervisor middleware applied on network egress [proto/sandbox.proto:72-86]().

Sources: [proto/sandbox.proto:20-86]()

---

## YAML Policy Schema

The YAML schema mirrors the protobuf structure but uses snake_case field names and includes additional convenience shorthands for authoring. A policy file is capped at 4 MiB and rejects unknown fields or duplicate keys [docs/how-it-works/policies/schema.mdx:11-13]().

Example:

```yaml
version: 1

filesystem_policy:
  include_workdir: true
  read_only: ["/usr", "/lib", "/etc"]
  read_write: ["/sandbox", "/tmp"]

landlock:
  compatibility: best_effort

process:
  run_as_user: sandbox
  run_as_group: sandbox

network_policies:
  my_api:
    name: my-api
    endpoints:
      - host: api.example.com
        port: 443
        protocol: rest
        enforcement: enforce
        access: full
    binaries:
      - path: /usr/bin/curl

network_middlewares:
  regex-redactor:
    name: Redact API tokens
    middleware: openshell/regex
    order: 10
    config:
      mode: redact
    on_error: fail_closed
    endpoints:
      include: ["*.example.com"]
```

### Field Mapping Between YAML and Proto

| YAML Field             | Proto Field           | Description                      |
|------------------------|-----------------------|---------------------------------|
| `filesystem_policy`    | `filesystem`          | Filesystem access policy        |
| `landlock`             | `landlock`            | Landlock compatibility          |
| `process`              | `process`             | User/group identity             |
| `network_policies`     | `network_policies`    | Map of network access rules     |
| `network_middlewares`  | `network_middlewares` | Network middleware configs      |

Field validation enforces absolute paths, reasonable list sizes, and prohibits root or invalid user identities in process policy [docs/how-it-works/policies/schema.mdx:51-101]().

Sources: [docs/how-it-works/policies/schema.mdx:11-127](), [proto/sandbox.proto:20-86]()

---

## Policy Composition and Merge Semantics

OpenShell supports layered policy composition and incremental policy updates.

### Provider Policy Layers

Provider-specific policies (e.g., GitHub, AWS) append network rules isolated by naming conventions prefixed with `_provider_`. These provider layers are merged with user policies via `compose_effective_policy()` to build the sandbox effective policy [crates/openshell-policy/src/lib.rs:37-40]().

### Incremental Policy Updates

The `merge_policy()` function enables runtime incremental patching of network policy rules, supporting adding new allow rules, removing binaries or endpoints, and appending L7 allow/deny rules [crates/openshell-policy/src/lib.rs:48-52]().

### Canonicalizing Advisor-Generated Rules

Policy proposals generated from network denial logs ("advisor proposals") are canonicalized against the current live policy state using `canonicalize_advisor_add_rule()` to avoid endpoint contract conflicts [crates/openshell-policy/src/lib.rs:50]().

### Policy Composition Diagram

Title: Policy Composition Flow
```mermaid
flowchart TD
    base["SandboxPolicyBase"]
    providers["ProviderPolicyLayer\n(compose::ProviderPolicyLayer)"]
    composed["compose_effective_policy()"]
    effective["EffectiveSandboxPolicy"]

    base --> composed
    providers --> composed
    composed --> effective

    effective --> merge["merge_policy(PolicyMergeOp)"]
    merge_op["PolicyMergeOp\n(PolicyMergeResult)"]
    merge_op --> merge
    merge --> updated["UpdatedSandboxPolicy"]
```
Sources: [crates/openshell-policy/src/lib.rs:37-52](), [crates/openshell-policy/src/merge.rs:30-145]()

---

## Default Base Policy

OpenShell ships with a minimally permissive default policy locked at sandbox creation time:

- **Filesystem**: Allows read-only access to essential system paths (`/bin`, `/usr`, `/lib`, `/proc`, `/dev/urandom`, `/etc`, `/var/log`) and read-write to the working directory, `/tmp`, and `/dev/null` [docs/how-it-works/policies/default-policy.mdx:26-40]().
- **Landlock**: Uses `best_effort` compatibility mode [docs/how-it-works/policies/default-policy.mdx:40]().
- **Process**: Runs under the unprivileged `sandbox` user/group or driver defaults [docs/how-it-works/policies/default-policy.mdx:49-56]().
- **Network**: No allowed network policies by default (denies all outbound) [docs/how-it-works/policies/default-policy.mdx:42-47]().

This baseline policy can be found or constructed in the `openshell-policy` crate test helpers and python E2E test suites [e2e/python/test_sandbox_policy.py:26-44]().

Sources: [docs/how-it-works/policies/default-policy.mdx:11-57](), [e2e/python/test_sandbox_policy.py:26-44]()

---

## Network Endpoint Configuration and L7 Rules

Network endpoints define allowed egress targets with optional Layer 7 inspection and enforcement metadata.

### Endpoint Fields

| Field                | Description                                                                                  |
|----------------------|----------------------------------------------------------------------------------------------|
| `host`               | Hostname or DNS glob pattern (supports wildcard `*` and recursive `**`) [proto/sandbox.proto:141-144](). |
| `port` / `ports`     | TCP port or list of TCP ports [proto/sandbox.proto:145-168](). |
| `protocol`           | Protocol string selecting inspection mode: `"tcp"`, `"rest"`, `"websocket"`, `"graphql"`, `"mcp"`, `"json-rpc"` [proto/sandbox.proto:148-150](). |
| `enforcement`        | Enforcement mode: `NETWORK_ENFORCEMENT_MODE_ENFORCE`, `NETWORK_ENFORCEMENT_MODE_AUDIT`, or unspecified [proto/sandbox.proto:118-125](). |
| `access`             | Shorthand allowing preset access levels: read-only, read-write, or full [proto/sandbox.proto:127-137](). |
| `allowed_ips`        | List of approved IP addresses or CIDR blocks relaxing SSRF internal IP blocking [proto/sandbox.proto:160-167](). |

Sources: [proto/sandbox.proto:105-169](), [crates/openshell-policy/src/lib.rs:90-150]()

---

## Validation, Ambiguity Checks, and Policy Proposals

Prior to applying policies, OpenShell validates endpoint definitions for conflicts and ambiguous overlaps.

- The `find_endpoint_ambiguities()` function scans for overlapping endpoint definitions that share hosts and ports but have conflicting `allowed_ips` or other metadata, causing the gateway to reject sandbox launch [crates/openshell-policy/src/lib.rs:22-24]().
- When network requests are denied by policy, denial summaries are aggregated and processed by `generate_proposals()` in the mechanistic mapper, which deterministically constructs draft `PolicyChunk` proposals [crates/openshell-sandbox/src/mechanistic_mapper.rs:45-60]().

Sources: [crates/openshell-policy/src/lib.rs:20-25](), [crates/openshell-sandbox/src/mechanistic_mapper.rs:45-181]()

---

## Summary Diagrams

Title: Natural Language to Code Mapping for Policy System
```mermaid
flowchart TD
    PolicyAuthor("NaturalLanguagePolicyAuthor") -->|edits| YAMLFile["YAMLPolicyFile\n(openshell_policy_schema)"]
    YAMLFile -->|serdeDeserialize| PolicyFileStruct["PolicyFileStruct\n(crates/openshell-policy-schema)"]
    PolicyFileStruct -->|to_proto| SandboxPolicyProto["SandboxPolicyProtobuf\n(proto/sandbox.proto)"]
    SandboxPolicyProto --> GatewayStore["GatewayPersistenceStore\n(crates/openshell-server)"]
    GatewayStore --> SupervisorRuntime["SandboxSupervisorRuntime\n(openshell-supervisor)"]

    PolicyUpdates["IncrementalUpdatesCLI"] -->|merge_policy| SandboxPolicyProto
    ProviderLayers["ProviderPolicyLayers\n(compose_effective_policy)"] -->|composition| SandboxPolicyProto

    SupervisorRuntime -->|enforce| LandlockLSM["LandlockKernelModule\n(LandlockPolicy)"]
    SupervisorRuntime -->|enforce| NetworkProxy["UserspaceNetworkProxy\n(OpaEngine)"]
```
Sources: [crates/openshell-policy/src/lib.rs:1-172](), [proto/sandbox.proto:20-86]()

Title: Policy Code Components Architecture
```mermaid
graph LR
  subgraph crates/openshell-policy
    lib_rs["lib.rs\n(ParsingAndMerging)"]
    compose_rs["compose.rs\n(ProviderPolicyLayer)"]
    merge_rs["merge.rs\n(PolicyMergeOp)"]
    schema_crate["openshell-policy-schema\n(SerdeSchemaTypes)"]
  end

  subgraph proto
    sandbox_proto["sandbox.proto\n(SandboxPolicy)"]
  end

  lib_rs --> compose_rs
  lib_rs --> merge_rs
  lib_rs -.-> schema_crate
  lib_rs --> sandbox_proto

  e2e_tests["e2e/python/test_sandbox_policy.py\n(PythonE2ESuite)"]

  schema_crate --> lib_rs
  sandbox_proto --> lib_rs
  lib_rs --> e2e_tests
```
Sources: [crates/openshell-policy/src/lib.rs:1-172](), [proto/sandbox.proto:20-86]()

---

# Page: Static vs Dynamic Policies and Live Updates

# Static vs Dynamic Policies and Live Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/net.rs](crates/openshell-core/src/net.rs)
- [crates/openshell-policy/src/lib.rs](crates/openshell-policy/src/lib.rs)
- [crates/openshell-policy/src/merge.rs](crates/openshell-policy/src/merge.rs)
- [crates/openshell-providers/src/profiles.rs](crates/openshell-providers/src/profiles.rs)
- [crates/openshell-sandbox/src/mechanistic_mapper.rs](crates/openshell-sandbox/src/mechanistic_mapper.rs)
- [crates/openshell-supervisor-network/src/policy_local.rs](crates/openshell-supervisor-network/src/policy_local.rs)
- [e2e/python/test_sandbox_policy.py](e2e/python/test_sandbox_policy.py)
- [proto/sandbox.proto](proto/sandbox.proto)
- [sdk/go/proto/sandboxv1/sandbox.pb.go](sdk/go/proto/sandboxv1/sandbox.pb.go)

</details>



This page explains the architectural distinction between **immutable static policies** enforced at sandbox startup and **hot-reloadable dynamic network policies** enforced at runtime. It covers generation versioning, last-known-good (LKG) state maintenance, failure modes during live updates, and the associated code entities across the OpenShell codebase.

---

## Overview

OpenShell divides security governance into static and dynamic execution boundaries to balance strict OS-level kernel isolation with flexible, observable userspace mediation.

| Policy Category | Governing Fields | Enforcement Mechanism | Mutable at Runtime? |
|-----------------|------------------|----------------------|---------------------|
| **Static** | `filesystem`, `landlock`, `process` [proto/sandbox.proto:21-30]() | Kernel-level LSM (Landlock), seccomp BPF, process credentials | No — locked before `execve()` |
| **Dynamic** | `network_policies`, `network_middlewares` [proto/sandbox.proto:31-36]() | Userspace proxy engine (`OpaEngine`) | Yes — hot-reloaded atomically |

- **Static policies** are evaluated and locked once during sandbox bootstrap within the `pre_exec` hook after `fork()` [e2e/python/test_sandbox_policy.py:80-105](). Once the agent binary executes, these properties cannot be altered without restarting the sandbox.
- **Dynamic policies** are continuously synchronized and evaluated by the in-process OPA engine inside the sandbox supervisor (`openshell-supervisor`) for every outbound connection and application-layer request.

Sources: [proto/sandbox.proto:21-36](), [e2e/python/test_sandbox_policy.py:26-44]()

---

## Static Policy Enforcement

### Startup Orchestration and Kernel Immutability

Static policies define the foundational security posture of the sandbox container or MicroVM. They are compiled into protobuf structures (`SandboxPolicy`) and supplied to the compute driver during sandbox creation [e2e/python/test_sandbox_policy.py:96-97]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Gateway["Gateway Control Plane"]
        Supervisor["Sandbox Supervisor"]
        Kernel["Linux Kernel"]
    end

    subgraph "CodeEntitySpace"
        ProtoSpec["datamodel_pb2.SandboxSpec"]
        FilesystemPolicy["FilesystemPolicy"]
        LandlockPolicy["LandlockPolicy"]
        ProcessPolicy["ProcessPolicy"]
    end

    Gateway -->|Dispatch Spec| Supervisor
    Supervisor -->|Apply Static Spec| ProtoSpec
    ProtoSpec --> FilesystemPolicy
    ProtoSpec --> LandlockPolicy
    ProtoSpec --> ProcessPolicy
    FilesystemPolicy -->|Landlock LSM| Kernel
    ProcessPolicy -->|UID/GID Dropping| Kernel
```

- **Filesystem Policy (`FilesystemPolicy`)**: Defines `include_workdir`, `read_only`, and `read_write` paths [proto/sandbox.proto:38-46](). These are translated into Landlock rulesets.
- **Landlock Policy (`LandlockPolicy`)**: Specifies compatibility semantics such as `best_effort` or `hard_requirement` [proto/sandbox.proto:48-52]().
- **Process Policy (`ProcessPolicy`)**: Enforces non-root execution by setting `run_as_user` and `run_as_group` [proto/sandbox.proto:54-60]().

Sources: [proto/sandbox.proto:21-60](), [e2e/python/test_sandbox_policy.py:26-44]()

---

## Dynamic Policy Enforcement & Hot Reloading

### Network Policy Rules and Proxies

Dynamic policies govern network access via `NetworkPolicyRule` and `NetworkMiddlewareConfig` entries [proto/sandbox.proto:62-86](). The sandbox network proxy evaluates outbound connections against these rules using an embedded OPA ruleset.

```mermaid
sequenceDiagram
    participant Agent as "Sandboxed Process"
    participant Proxy as "openshell-supervisor-network"
    participant Opa as "OpaEngine"
    participant Gateway as "Gateway Policy Store"

    Note over Gateway,Proxy: Continuous policy synchronization
    Gateway-->>Proxy: Push updated SandboxPolicy (Generation N+1)
    Proxy-->>Opa: Compile and swap rule set atomically
    
    Agent->>Proxy: Outbound TCP connect / L7 request
    Proxy->>Opa: Evaluate request against active generation
    Opa-->>Proxy: Decision (Allow / Deny)
    alt Allowed
        Proxy-->>Agent: Tunnel established
    else Denied
        Proxy-->>Agent: Connection terminated (EACCES / EPERM)
    end
```

- Network rules can specify explicit endpoints, protocols (`rest`, `websocket`, `graphql`, `json-rpc`, `mcp`), TLS handling (`NetworkTlsMode`), and enforcement modes (`NetworkEnforcementMode`) [proto/sandbox.proto:105-159]().
- Ambiguous endpoint declarations or conflicting metadata (such as overlapping CIDR rules without proper separation) are rejected by validation hooks before hitting the runtime [e2e/python/test_sandbox_policy.py:147-183]().

Sources: [proto/sandbox.proto:62-169](), [e2e/python/test_sandbox_policy.py:147-183]()

---

## Generation Versioning and State Consistency

To prevent race conditions during policy reloads, OpenShell enforces strict generation versioning:
1. Every `SandboxPolicy` contains an incrementing `version` field [proto/sandbox.proto:21-23]().
2. When a reload occurs, the supervisor assigns the new generation ID to incoming connection contexts.
3. Connections pinned to stale generations are gracefully drained or terminated to prevent split-view evaluation inconsistencies.
4. Policy composition layers (such as `ProviderPolicyLayer`) merge provider credentials with base rules without violating sandbox-owned boundaries [crates/openshell-policy/src/lib.rs:37-40]().

Sources: [proto/sandbox.proto:21-23](), [crates/openshell-policy/src/lib.rs:37-40]()

---

## Failure Modes and Last-Known-Good (LKG) Semantics

When a dynamic policy update is pushed from the gateway or submitted via the in-sandbox policy advisor (`policy.local`), the supervisor subjects the payload to strict validation [crates/openshell-policy/src/lib.rs:41-47]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Incoming["Incoming Policy Chunk / Update"]
        Validate["validate_and_canonicalize_sandbox_policy()"]
        Check{"Valid & Safe?"}
        LKG["Retain Last-Known-Good (LKG) Policy"]
        Active["Hot-Swap to New Active Generation"]
        ReportErr["Report Policy Compilation Error"]
    end

    Incoming --> Validate --> Check
    Check -->|No| LKG --> ReportErr
    Check -->|Yes| Active
```

- **Validation Failures**: If a policy update contains malformed wildcards, circular routing, or invalid IP ranges that violate always-blocked invariants (e.g. loopback `127.0.0.0/8` or link-local `169.254.0.0/16`), validation fails immediately [crates/openshell-core/src/net.rs:57-78]().
- **Last-Known-Good (LKG) Fallback**: The supervisor rejects the corrupt or unsafe payload and preserves the previously compiled working policy. This guarantees that runtime security posture never degrades into an unconstrained or broken state due to a bad update.
- **Error Reporting**: Rejections are logged and surfaced to the gateway control plane and OCSF audit logs for operator review.

Sources: [crates/openshell-policy/src/lib.rs:41-55](), [crates/openshell-core/src/net.rs:57-78]()

---

## Sources

- [proto/sandbox.proto]()
- [crates/openshell-policy/src/lib.rs]()
- [crates/openshell-core/src/net.rs]()
- [e2e/python/test_sandbox_policy.py]()

---

# Page: OPA Engine Integration

# OPA Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-supervisor-network/data/sandbox-policy.rego](crates/openshell-supervisor-network/data/sandbox-policy.rego)
- [crates/openshell-supervisor-network/src/l7/jsonrpc.rs](crates/openshell-supervisor-network/src/l7/jsonrpc.rs)
- [crates/openshell-supervisor-network/src/l7/mcp.rs](crates/openshell-supervisor-network/src/l7/mcp.rs)
- [crates/openshell-supervisor-network/src/l7/mod.rs](crates/openshell-supervisor-network/src/l7/mod.rs)
- [crates/openshell-supervisor-network/src/l7/relay.rs](crates/openshell-supervisor-network/src/l7/relay.rs)
- [crates/openshell-supervisor-network/src/l7/rest.rs](crates/openshell-supervisor-network/src/l7/rest.rs)
- [crates/openshell-supervisor-network/src/opa.rs](crates/openshell-supervisor-network/src/opa.rs)
- [crates/openshell-supervisor-network/src/proxy.rs](crates/openshell-supervisor-network/src/proxy.rs)
- [crates/openshell-supervisor-network/src/run.rs](crates/openshell-supervisor-network/src/run.rs)
- [e2e/mcp-conformance/README.md](e2e/mcp-conformance/README.md)

</details>



## Purpose and Scope

This section documents the integration of the Open Policy Agent (OPA) engine within OpenShell's network proxy subsystem (`[crates/openshell-supervisor-network/src/opa.rs:4-9]()`). The OPA engine (`OpaEngine`) provides fine-grained, runtime network access decisions for sandboxed processes by evaluating Rego policies embedded in the supervisor (`[crates/openshell-supervisor-network/data/sandbox-policy.rego:1-204]()`). It supports policy loading from protobuf messages, dynamic hot reload of network policies, request-level L7 inspection integration, and fail-closed quarantine on policy loading failure.

For related policy schema details, see section **7.1. Policy Language and Schema**. For connection-level enforcement, see **7.4 L4 and L7 Enforcement**.

Sources: `[crates/openshell-supervisor-network/src/opa.rs:4-9]()`, `[crates/openshell-supervisor-network/data/sandbox-policy.rego:1-204]()`

---

## Architecture Overview

The OPA engine resides within the sandbox supervisor’s network subsystem (`[crates/openshell-supervisor-network/src/opa.rs:178-187]()`) and is invoked on every TCP `CONNECT` request processed by `proxy.rs` (`[crates/openshell-supervisor-network/src/proxy.rs:4-8]()`). It verifies target endpoints against network policies and binary identities.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Policy and Protocol Domain"]
        YAML["sandbox-policy.yaml"]
        PROTO["SandboxPolicy proto"]
    end

    subgraph CodeEntitySpace ["Code Entity Implementation"]
        BAKED["BAKED_POLICY_RULES (sandbox-policy.rego)"]
        ENG["regorus::Engine"]
        MBOX["Mutex<regorus::Engine>"]
        OPA["OpaEngine struct in opa.rs"]
        PRX["ProxyHandle in proxy.rs"]
    end

    YAML --> BAKED
    PROTO --> OPA
    BAKED --> ENG
    ENG --> MBOX
    MBOX --> OPA
    OPA --> PRX

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: Bridging Policy Input to `OpaEngine` Code Entities.*

Sources: `[crates/openshell-supervisor-network/src/opa.rs:4-41]`, `[crates/openshell-supervisor-network/src/proxy.rs:4-8]`

---

## The `OpaEngine` Structure and Key Methods

### Thread-Safe Embedded OPA Engine

`OpaEngine` encapsulates the Rust-based Rego engine (`regorus::Engine`) behind a `Mutex` to enforce serialized evaluation (`[crates/openshell-supervisor-network/src/opa.rs:178-187]()`).

```rust
pub struct OpaEngine {
    engine: Mutex<regorus::Engine>,
    binary_identity_required: bool,
    generation: Arc<AtomicU64>,
    // ...
}
```

Sources: `[crates/openshell-supervisor-network/src/opa.rs:178-187]()`

### Summary of Core Methods

| Method | Description | Code Location |
| :--- | :--- | :--- |
| `new_regorus_engine()` | Instantiates `regorus::Engine` with built-in extensions like `openshell.endpoint_path_matches` | `[crates/openshell-supervisor-network/src/opa.rs:42-58]()` |
| `from_proto()` | Initializes `OpaEngine` from a `ProtoSandboxPolicy` | `[crates/openshell-supervisor-network/src/opa.rs:178-187]()` |
| `evaluate_network()` | Executes Rego evaluation against `NetworkInput` | `[crates/openshell-supervisor-network/src/opa.rs:118-129]()` |
| `reload_from_proto()` | Atomically hot-reloads policy data and bumps the generation counter | `[crates/openshell-supervisor-network/src/opa.rs:178-187]()` |

Sources: `[crates/openshell-supervisor-network/src/opa.rs:42-187]()`

---

## Policy Loading, Validation, and Fail-Closed Quarantine

### Loading from Proto

Policies arrive as serialized `ProtoSandboxPolicy` structures (`[crates/openshell-core/src/proto.rs]`). `inject_runtime_policy_data()` appends runtime metadata (`[crates/openshell-supervisor-network/src/opa.rs:131-141]()`) such as `require_binary_identity`.

### Fail-Closed Quarantine

If loading or reloading a policy fails due to syntax errors or invalid semantics, `OpaEngine` enters a fail-closed quarantine mode where all network connections are unconditionally rejected.

Sources: `[crates/openshell-supervisor-network/src/opa.rs:100-160]()`

---

## Network Access Evaluation Flow

When a client initiates a connection, `proxy.rs` collects process attributes (`NetworkInput`) and queries `OpaEngine::evaluate_network()` (`[crates/openshell-supervisor-network/src/opa.rs:118-129]()`).

```mermaid
sequenceDiagram
    participant Client as SandboxProcess
    participant Proxy as ProxyService (proxy.rs)
    participant Engine as OpaEngine (opa.rs)
    participant Regorus as regorus::Engine

    Client->>Proxy: TCP CONNECT request
    Proxy->>Engine: evaluate_network(NetworkInput)
    Engine->>Regorus: eval("data.openshell.sandbox.network_action")
    Regorus-->>Engine: NetworkAction::Allow / Deny
    Engine-->>Proxy: PolicyDecision
    alt allowed
        Proxy->>Client: 200 Connection Established
    else denied
        Proxy->>Client: 403 Forbidden
    end
```
*Figure 2: Evaluation sequence invoking `OpaEngine` and `regorus::Engine`.*

Sources: `[crates/openshell-supervisor-network/src/opa.rs:71-129]`, `[crates/openshell-supervisor-network/src/proxy.rs:4-8]`

---

## Access Preset Expansion and `sandbox-policy.rego` Rules

Presets such as `read-only` are expanded at load time into explicit HTTP methods and paths. The baked-in Rego script `sandbox-policy.rego` implements the core decision logic (`[crates/openshell-supervisor-network/data/sandbox-policy.rego:18-20]()`).

```rego
default allow_network = false

allow_network if {
    network_policy_for_request
}
```

Sources: `[crates/openshell-supervisor-network/data/sandbox-policy.rego:1-204]()`

---

## Hot Reload and Policy Generation Guard

Hot reloads update the policy state and increment an internal generation counter via `PolicyGenerationGuard` (`[crates/openshell-supervisor-network/src/opa.rs:178-187]()`). Long-lived streams utilize this guard to detect stale policies and force reconnections (`[crates/openshell-supervisor-network/src/l7/relay.rs:22]()`).

Sources: `[crates/openshell-supervisor-network/src/opa.rs:178-187]`, `[crates/openshell-supervisor-network/src/l7/relay.rs:22]`

---

# Page: L4 and L7 Enforcement

# L4 and L7 Enforcement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [crates/openshell-driver-docker/src/isolation.rs](crates/openshell-driver-docker/src/isolation.rs)
- [crates/openshell-driver-mxc/tests/wxc_exec_real.rs](crates/openshell-driver-mxc/tests/wxc_exec_real.rs)
- [crates/openshell-server/src/network_trust.rs](crates/openshell-server/src/network_trust.rs)
- [crates/openshell-supervisor-network/src/host.rs](crates/openshell-supervisor-network/src/host.rs)
- [crates/openshell-supervisor-network/src/identity.rs](crates/openshell-supervisor-network/src/identity.rs)
- [crates/openshell-supervisor-network/src/l7/graphql.rs](crates/openshell-supervisor-network/src/l7/graphql.rs)
- [crates/openshell-supervisor-network/src/l7/http.rs](crates/openshell-supervisor-network/src/l7/http.rs)
- [crates/openshell-supervisor-network/src/l7/mod.rs](crates/openshell-supervisor-network/src/l7/mod.rs)
- [crates/openshell-supervisor-network/src/l7/relay.rs](crates/openshell-supervisor-network/src/l7/relay.rs)
- [crates/openshell-supervisor-network/src/l7/rest.rs](crates/openshell-supervisor-network/src/l7/rest.rs)
- [crates/openshell-supervisor-network/src/l7/rest/http_response.rs](crates/openshell-supervisor-network/src/l7/rest/http_response.rs)
- [crates/openshell-supervisor-network/src/lib.rs](crates/openshell-supervisor-network/src/lib.rs)
- [crates/openshell-supervisor-network/src/opa.rs](crates/openshell-supervisor-network/src/opa.rs)
- [crates/openshell-supervisor-network/src/proxy.rs](crates/openshell-supervisor-network/src/proxy.rs)
- [crates/openshell-supervisor-network/src/run.rs](crates/openshell-supervisor-network/src/run.rs)
- [crates/openshell-supervisor-network/src/test_support.rs](crates/openshell-supervisor-network/src/test_support.rs)
- [e2e/rust/src/harness/mod.rs](e2e/rust/src/harness/mod.rs)
- [e2e/rust/tests/forward_proxy_graphql_l7.rs](e2e/rust/tests/forward_proxy_graphql_l7.rs)
- [e2e/rust/tests/forward_proxy_l7_bypass.rs](e2e/rust/tests/forward_proxy_l7_bypass.rs)
- [e2e/rust/tests/host_gateway_alias.rs](e2e/rust/tests/host_gateway_alias.rs)
- [e2e/rust/tests/proxy_egress_pipeline.rs](e2e/rust/tests/proxy_egress_pipeline.rs)

</details>



This page covers the detailed mechanics and implementation of **Layer 4 (L4) connection-level enforcement** and **Layer 7 (L7) request-level enforcement** in OpenShell. It explains how OpenShell authorizes outbound TCP connections from sandboxed processes based on binary identity and destination endpoint, enforces SSRF protections, and performs deep inspection of application-layer requests using protocol-aware middleware and OPA policy evaluation.

---

## Overview

OpenShell enforces sandbox network policy in two main phases:

- **L4 Enforcement** occurs at the TCP connection establishment level via the HTTP CONNECT proxy inside the supervisor. It performs:
  - Verification of the requesting process identity bound to the connection.
  - Matching against network authorization rules in OPA based on binary identity and destination.
  - SSRF protection by blocking problematic IP addresses even if authorized by policy.

- **L7 Enforcement** occurs optionally inside a CONNECT tunnel for inspected endpoints when a `protocol` such as `rest`, `websocket`, or `graphql` is configured. Each application-layer request within the tunnel is:
  - Parsed and evaluated against granular L7 rules in OPA.
  - Enforced either in `audit` (log violations) or `enforce` (block violating requests) mode.
  - Passed through configured supervisor middleware for header/body rewriting, signing, or detection.

Both enforcement layers integrate tightly, flowing context and identity information between them to maintain strong binding between binary, endpoint, and request.

Sources:
- [crates/openshell-supervisor-network/src/proxy.rs:4-100]()
- [crates/openshell-supervisor-network/src/l7/relay.rs:1-175]()
- [crates/openshell-supervisor-network/src/opa.rs:1-187]()
- [crates/openshell-supervisor-network/src/l7/mod.rs:1-172]()
- [crates/openshell-supervisor-network/src/l7/rest.rs:1-179]()

---

## Connection-Level (L4) Evaluation

### Key Steps for Each Outbound Connection

1. **CONNECT Request Parsing**  
   When a sandboxed process attempts a TCP connection, the HTTP CONNECT proxy parses the destination host and port from the HTTP CONNECT request (`[crates/openshell-supervisor-network/src/proxy.rs:131-135]`).

2. **Binary Identity Resolution**  
   The supervisor identifies the binary opening the connection using a `/proc`-based walk:
   - The socket inode is found.
   - The owner PID of the socket is resolved.
   - Executable path and ancestors are determined by reading `/proc/<pid>/exe` and `/proc/<pid>/status`.
   This establishes the requesting binary's canonical path and hashed identity (`[crates/openshell-supervisor-network/src/proxy.rs:40-43]()`).

3. **Binary Identity Binding with Cache (TOFU)**  
   The `BinaryIdentityCache` caches SHA256 hashes of binaries at given paths to detect binary replacement attacks (Trust On First Use). A changed binary results in denial of further connections (`[crates/openshell-supervisor-network/src/proxy.rs:15-15]()`).

4. **OPA Network Policy Evaluation**  
   The resolved binary identity and connection info (host, port) are wrapped as a `NetworkInput` struct and passed to the embedded OPA engine (`OpaEngine`). The OPA evaluation uses baked-in Rego rules in `sandbox-policy.rego` to decide an allow/deny `NetworkAction` (`[crates/openshell-supervisor-network/src/opa.rs:37-85]()`).

5. **SSRF and IP Validation**  
   Even after OPA authorizes the connection, the proxy resolves the destination DNS names to IP addresses and blocks requests to reserved, link-local, or metadata service IPs (`[crates/openshell-core/src/net.rs]()`).

6. **Tunnel Establishment or Denial**  
   On authorization, a `200 Connection Established` response is sent, and the TCP tunnel is opened. On denial, an HTTP error response is returned (`[crates/openshell-supervisor-network/src/proxy.rs:40-43]()`).

Sources:
- [crates/openshell-supervisor-network/src/proxy.rs:4-100]()
- [crates/openshell-supervisor-network/src/opa.rs:37-85]()

---

### L4 Connection Enforcement Flow Diagram

```mermaid
sequenceDiagram
    participant Process as "Sandboxed Process"
    participant Proxy as "proxy::handle_tcp_connection"
    participant Identity as "identity::resolve_tcp_peer_identity"
    participant Cache as "BinaryIdentityCache"
    participant OPA as "OpaEngine::evaluate_network_action"
    participant SSRF as "net::is_always_blocked_ip"
    participant Upstream as "Upstream Server"

    Process->>Proxy: "TCP CONNECT api.example.com:443"
    Proxy->>Identity: "Resolve binary identity from /proc"
    Identity-->>Proxy: "BinaryIdentity{path, hash, ancestors}"
    Proxy->>Cache: "check_or_insert(BinaryIdentity)"
    Cache-->>Proxy: "Ok (SHA256 verified)"
    Proxy->>OPA: "evaluate_network_action(NetworkInput)"
    OPA-->>Proxy: "Allow | Deny"
    alt Deny
        Proxy->>Process: "HTTP 403 Forbidden"
    else Allow
        Proxy->>SSRF: "Validate resolved IPs"
        alt SSRF Block
            Proxy->>Process: "HTTP 403 Forbidden"
        else Allowed IPs
            Proxy->>Upstream: "TcpStream::connect()"
            Proxy->>Process: "HTTP 200 Connection Established"
            Proxy->>Proxy: "Proceed to L7 Inspection if configured"
        end
    end
```

Sources:
- [crates/openshell-supervisor-network/src/proxy.rs:4-100]()
- [crates/openshell-supervisor-network/src/opa.rs:37-85]()

---

### OPA Network Policy Evaluation

The OPA engine is represented by `OpaEngine` wrapping the `regorus::Engine`. It evaluates policies compiled from the sandbox's `SandboxPolicy` protobuf expanded with runtime data (`[crates/openshell-supervisor-network/src/opa.rs:172-181]()`).

- The input (`NetworkInput`) includes the binary path, SHA256 hash, ancestors, host, and port (`[crates/openshell-supervisor-network/src/opa.rs:117-129]()`).
- The key Rego rule evaluated is `network_action`, returning either `Allow` or `Deny` with details (`[crates/openshell-supervisor-network/src/opa.rs:77-85]()`).
- Matching occurs against policy network rules based on host, port, binary path, and ancestors.

Sources:
- [crates/openshell-supervisor-network/src/opa.rs:71-129]()

---

### Binary Identity Resolution and Cache

Binary identity is fundamental to L4 enforcement:
- The supervisor inspects the socket inode, resolves its owning PID via `identity::resolve_tcp_peer_identity` (`[crates/openshell-supervisor-network/src/proxy.rs:15-15]()`).
- Reads symbolic links to determine the executable real path and gathers ancestor paths.
- The `BinaryIdentityCache` implements TOFU caching of binary hashes (`sha256`) at given paths to detect unauthorized binary swaps.

Sources:
- [crates/openshell-supervisor-network/src/proxy.rs:15-16]()

---

### SSRF Protection

To block SSRF and proxy bypass:
- The proxy verifies resolved IP addresses are not within forbidden ranges:
  - Loopback (`127.0.0.0/8`, `::1`)
  - Link-local (`169.254.0.0/16`, `fe80::/10`)
  - Metadata IPs (`169.254.169.254` on IPv4)
  - Named private IPs configured as "always blocked" (`[crates/openshell-core/src/net.rs:31-34]()`).
- Hostnames recognized as trusted host gateway aliases (e.g. `host.docker.internal`) are exempted if resolving to allowed driver-injected IPs.

Sources:
- [crates/openshell-core/src/net.rs:31-34]()

---

### Summary of L4 Code Entities

| Entity | Description |
| --- | --- |
| `proxy::handle_tcp_connection` | Entry point for TCP CONNECT proxy; parses CONNECT request and enforces L4 policy (`[crates/openshell-supervisor-network/src/proxy.rs:4-74]()`). |
| `identity::resolve_tcp_peer_identity` | Resolves a TCP connection's owning process identity (`[crates/openshell-supervisor-network/src/proxy.rs:15-16]()`). |
| `BinaryIdentityCache` | Caches binary SHA256 hashes for TOFU trust (`[crates/openshell-supervisor-network/src/proxy.rs:15-16]()`). |
| `OpaEngine` | Embedded Rego engine for network policy evaluation (`[crates/openshell-supervisor-network/src/opa.rs:172-181]()`). |
| `NetworkInput` | Input struct for OPA evaluation (`[crates/openshell-supervisor-network/src/opa.rs:117-129]()`). |
| `net::is_always_blocked_ip` | IP filtering for SSRF protection (`[crates/openshell-core/src/net.rs:31-34]()`). |

Sources:
- [crates/openshell-supervisor-network/src/proxy.rs:4-74]()
- [crates/openshell-supervisor-network/src/opa.rs:117-181]()
- [crates/openshell-core/src/net.rs:31-34]()

---

## Endpoint and Binary Matching

Endpoints in policies are matched using:
- Exact or glob hostnames (`*` for single label, `**` for wildcard subdomains).
- Single port (`port`) or multiple ports (`ports`).
- Allowed IP ranges restricting endpoint reachability.
- Request protocol (optional) activating L7 inspection.

Binaries are matched against resolved paths and validated hashes, including ancestry for scripts interpreted by languages.

Sources:
- [e2e/rust/tests/forward_proxy_l7_bypass.rs:65-87]()

---

## Request-Level (L7) Rule Evaluation and Enforcement

When an endpoint defines an L7 protocol (`rest`, `graphql`, `mcp`, `websocket`, `json-rpc`), OpenShell inspects each request inside the CONNECT tunnel:
- **L7EvalContext** structures the request context including host, port, workspace, binary path, command args, provider credentials, and middleware state(s) (`[crates/openshell-supervisor-network/src/l7/relay.rs:45-88]()`).
- **Request Parsing:** L7 providers parse requests according to protocol (e.g. HTTP/REST in `RestProvider`) (`[crates/openshell-supervisor-network/src/l7/rest.rs:98-125]()`).
- **Rego Evaluation:** The request fields are evaluated against fine-grained L7 rules from policy using OPA dynamic evaluation (`[crates/openshell-supervisor-network/src/l7/relay.rs:4-9]()`).
- **Enforcement Modes:**
  - `Audit`: Log violations, forward requests upstream (`[crates/openshell-supervisor-network/src/l7/mod.rs:103-109]()`).
  - `Enforce`: Deny violating requests with a policy denial response (`[crates/openshell-supervisor-network/src/l7/mod.rs:103-109]()`).

Sources:
- [crates/openshell-supervisor-network/src/l7/relay.rs:45-88]()
- [crates/openshell-supervisor-network/src/l7/rest.rs:98-150]()
- [crates/openshell-supervisor-network/src/l7/mod.rs:103-109]()

---

### L7 Request Evaluation Flow

```mermaid
sequenceDiagram
    participant Proxy as "proxy::connect_and_relay"
    participant L7Provider as "RestProvider"
    participant OPA as "OpaEngine"
    participant Client as "Sandboxed Process"
    participant Upstream as "Upstream Server"

    Proxy->>L7Provider: "parse_request()"
    L7Provider->>OPA: "evaluate_l7_request_policy(L7EvalContext, L7Request)"
    alt Allowed or Audit mode
        L7Provider->>Upstream: "relay_request()"
        Upstream->>L7Provider: "response"
        L7Provider->>Client: "relay_response()"
    else Deny (Enforce mode)
        L7Provider->>Client: "send_deny_response()"
    end
```

Sources:
- [crates/openshell-supervisor-network/src/l7/relay.rs:4-9]()
- [crates/openshell-supervisor-network/src/l7/rest.rs:121-150]()

---

### L7EvalContext

`L7EvalContext` contains vital information for policy evaluation and request inspection (`[crates/openshell-supervisor-network/src/l7/relay.rs:45-88]()`):
- Host and port from CONNECT request.
- Workspace the sandbox belongs to.
- Matched L4 policy name.
- Binary identity (path, ancestors, command-line).
- Provider credentials for dynamic injection.

Sources:
- [crates/openshell-supervisor-network/src/l7/relay.rs:45-88]()

---

### Key Types and Traits

| Symbol | Role |
| --- | --- |
| `L7Provider` trait | Parses & relays a specific L7 protocol, enforces per-request rules (`[crates/openshell-supervisor-network/src/l7/provider.rs]()`). |
| `RestProvider` | HTTP/1.1 L7Provider implementation, including header/body parsing and denial (`[crates/openshell-supervisor-network/src/l7/rest.rs:98-118]()`). |
| `L7Request` | Parsed L7 request data struct passed to policy (`[crates/openshell-supervisor-network/src/l7/provider.rs]()`). |
| `EnforcementMode` | Defines `Audit` or `Enforce` mode per endpoint (`[crates/openshell-supervisor-network/src/l7/mod.rs:103-109]()`). |

Sources:
- [crates/openshell-supervisor-network/src/l7/rest.rs:98-118]()
- [crates/openshell-supervisor-network/src/l7/mod.rs:103-109]()

---

## Diagram: From Natural Language to Code Entities for L4 Enforcement

```mermaid
graph TD
  NL1["TCP CONNECT to host:port"]
  NL2["Resolve Binary Identity"]
  NL3["Check Binary Identity Cache (TOFU)"]
  NL4["Evaluate Network Policy with OPA"]
  NL5["SSRF IP Validation"]
  NL6["Connect or Deny Tunnel"]

  CE1["proxy::handle_tcp_connection() \n(crates/openshell-supervisor-network/src/proxy.rs)"]
  CE2["identity::resolve_tcp_peer_identity()\n(crates/openshell-supervisor-network/src/identity.rs)"]
  CE3["BinaryIdentityCache\n(crates/openshell-supervisor-network/src/proxy.rs)"]
  CE4["OpaEngine::evaluate_network_action()\n(crates/openshell-supervisor-network/src/opa.rs)"]
  CE5["net::is_always_blocked_ip()\n(crates/openshell-core/src/net.rs)"]
  CE6["TcpStream::connect()\n(tokio) and send reply"]

  NL1 --> CE1
  CE1 --> NL2
  NL2 --> CE2
  CE2 --> NL3
  NL3 --> CE3
  CE3 --> NL4
  CE4 --> CE4
  CE4 --> NL5
  NL5 --> CE5
  CE5 --> NL6
  CE6 --> CE6
```

Sources:
- [crates/openshell-supervisor-network/src/proxy.rs:4-74]()
- [crates/openshell-supervisor-network/src/opa.rs:37-85]()
- [crates/openshell-core/src/net.rs:31-34]()

---

## Diagram: From Natural Language to Code Entities for L7 Enforcement

```mermaid
graph TD
  NL1["OpenCONNECT Established; L7 Inspection Activated"]
  NL2["Receive & Parse L7 Request"]
  NL3["Build L7EvalContext"]
  NL4["Evaluate L7 Request Policy with OPA"]
  NL5["Enforce or Audit Request"]
  NL6["Relay Response or Send Deny"]

  CE1["RestProvider::parse_request()\n(crates/openshell-supervisor-network/src/l7/rest.rs)"]
  CE2["L7EvalContext Struct\n(crates/openshell-supervisor-network/src/l7/relay.rs)"]
  CE3["OpaEngine::evaluate_l7_request()\n(crates/openshell-supervisor-network/src/opa.rs)"]
  CE4["RestProvider::relay()\n(crates/openshell-supervisor-network/src/l7/rest.rs)"]
  CE5["RestProvider::deny()\n(crates/openshell-supervisor-network/src/l7/rest.rs)"]

  NL1 --> CE1
  CE1 --> NL3
  CE3 --> CE2
  CE2 --> CE4
  CE4 --> CE5
  CE5 --> NL6
```

Sources:
- [crates/openshell-supervisor-network/src/l7/rest.rs:120-150]()
- [crates/openshell-supervisor-network/src/l7/relay.rs:45-88]()
- [crates/openshell-supervisor-network/src/opa.rs:37-85]()

---

## Summary

- **L4 enforcement** ensures TCP connections are authorized based on binary identity and destination endpoint.
- **Binary identity resolution and TOFU caching** prevent binary replacement attacks.
- **SSRF protections** block reserved and metadata IPs even if policy allows connections.
- **L7 enforcement** inspects individual requests in authorized tunnels, supporting audit and block modes.

Sources:
- [crates/openshell-supervisor-network/src/proxy.rs:4-100]()
- [crates/openshell-supervisor-network/src/l7/relay.rs:1-175]()

---

# Page: Policy Validation and Recommendations

# Policy Validation and Recommendations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/net.rs](crates/openshell-core/src/net.rs)
- [crates/openshell-policy/src/lib.rs](crates/openshell-policy/src/lib.rs)
- [crates/openshell-policy/src/merge.rs](crates/openshell-policy/src/merge.rs)
- [crates/openshell-providers/src/profiles.rs](crates/openshell-providers/src/profiles.rs)
- [crates/openshell-sandbox/src/mechanistic_mapper.rs](crates/openshell-sandbox/src/mechanistic_mapper.rs)
- [crates/openshell-server/src/grpc/validation.rs](crates/openshell-server/src/grpc/validation.rs)
- [crates/openshell-supervisor-middleware/src/response.rs](crates/openshell-supervisor-middleware/src/response.rs)
- [docs/extensibility/supervisor-middleware/configure.mdx](docs/extensibility/supervisor-middleware/configure.mdx)
- [e2e/python/test_sandbox_policy.py](e2e/python/test_sandbox_policy.py)
- [proto/sandbox.proto](proto/sandbox.proto)
- [sdk/go/proto/sandboxv1/sandbox.pb.go](sdk/go/proto/sandboxv1/sandbox.pb.go)
- [skills/debug-openshell-cluster/references/supervisor-middleware.md](skills/debug-openshell-cluster/references/supervisor-middleware.md)
- [skills/generate-sandbox-policy/SKILL.md](skills/generate-sandbox-policy/SKILL.md)

</details>



This page documents the gateway validation pipeline, the mechanistic mapper, denial aggregation, draft policy chunks, and the Policy Advisor approval workflow in OpenShell. These components work together to provide automated, secure, and iterative policy recommendations, validation, and hot-reload capabilities for running AI agent sandboxes.

---

## 1. Gateway Validation Pipeline

The gateway server validates all incoming sandbox specifications, execution requests, and policy changes before persistence or runtime deployment. The validation pipeline is implemented as a set of pure helper functions in `crates/openshell-server/src/grpc/validation.rs` that enforce strict schema boundaries, length limits, and character invariants without depending on mutable server state.

### Key Validation Routines

- `validate_sandbox_spec(name: &str, spec: &SandboxSpec) -> Result<(), Status>`: Validates sandbox naming constraints, provider counts, log level string lengths, and overall policy size constraints.
  [crates/openshell-server/src/grpc/validation.rs:166-187]()
- `validate_exec_request_fields(req: &ExecSandboxRequest) -> Result<(), Status>`: Enforces bounds on command argument count (`MAX_EXEC_COMMAND_ARGS`), individual argument length (`MAX_EXEC_ARG_LEN`), workdir size, and rejects null bytes or control characters in environment maps.
  [crates/openshell-server/src/grpc/validation.rs:46-85]()
- `validate_dns1123_label(name: &str, field: &str) -> Result<(), Status>`: Verifies that resource names adhere to DNS-1123 label constraints (lowercase alphanumeric and hyphens, max 63 characters, no leading/trailing or consecutive hyphens).
  [crates/openshell-server/src/grpc/validation.rs:120-160]()

Sources: `[crates/openshell-server/src/grpc/validation.rs:11-187]()`

---

## 2. Mechanistic Mapper

The mechanistic mapper is a zero-LLM baseline engine implemented in `crates/openshell-sandbox/src/mechanistic_mapper.rs` that deterministically translates raw network denial events into concrete `PolicyChunk` proposals.

### Mechanics and Proposal Generation

- **Denial Grouping**: Denials are grouped by `(host, port, binary)` tuples to isolate distinct traffic flows [crates/openshell-sandbox/src/mechanistic_mapper.rs:60-74]().
- **SSRF Hardening**: Destinations that map to always-blocked IP addresses (loopback, link-local `169.254.0.0/16`, unspecified) or known metadata hostnames (e.g., `metadata.google.internal`) are automatically filtered out by `is_always_blocked_destination` / `is_always_blocked_ip` checks (`[crates/openshell-core/src/net.rs:27-79]()`) to prevent proposal loops.
- **Rule Construction**: Generates a `NetworkPolicyRule` containing a targeted `NetworkEndpoint` and `NetworkBinary` path restriction without automatically injecting `allowed_ips`, enforcing a secure two-step workflow where IP allowlisting requires separate administrative action.

Sources: `[crates/openshell-sandbox/src/mechanistic_mapper.rs:45-165]()`, `[crates/openshell-core/src/net.rs:27-79]()`

---

## 3. Denial Aggregation and Process Identity

Denial events emitted by the sandbox proxy and bypass monitors are captured by the `DenialAggregator` within the sandbox supervisor. 

- **Deduplication**: Aggregates high-frequency connection rejections over temporal sliding windows to reduce log noise.
- **Binary Attribution**: Binds denials to precise process identities (`NetworkBinary`), ensuring that generated recommendations adhere to least-privilege scoping rather than granting broad namespace-level network access.

Sources: `[crates/openshell-sandbox/src/mechanistic_mapper.rs:60-114]()`

---

## 4. Draft Policy Chunks and Persistence

Policy recommendations are structured as **Draft Policy Chunks** containing:
- Proposed network policy rules (`NetworkPolicyRule`) with exact endpoint and binary scopes (`[proto/sandbox.proto:62-70]()`).
- Confidence scores calculated from denial frequency, well-known port matching (`WELL_KNOWN_PORTS`), and SSRF safety flags (`[crates/openshell-sandbox/src/mechanistic_mapper.rs:24-43]()`).
- Rationale strings identifying the offending binary and target socket.

These chunks are persisted in the server store (SQLite/Postgres backends) pending operator review or automated approval policies.

Sources: `[crates/openshell-sandbox/src/mechanistic_mapper.rs:150-181]`, `[proto/sandbox.proto:62-70]()`

---

## 5. Policy Advisor Approval Workflow and Rule Canonicalization

The Policy Advisor framework allows sandboxed agents to propose granular L7 rules via a local API endpoint (`http://policy.local`), which are then validated and canonicalized against active effective policies.

### Canonicalization Function

When an advisor-proposed rule is submitted, `canonicalize_advisor_add_rule` (`[crates/openshell-policy/src/merge.rs:30-145]()`) evaluates the incoming rule against the existing `effective_policy`:
- Preserves existing endpoint inspection contracts and TLS modes (`[crates/openshell-policy/src/merge.rs:46-70]()`).
- Prevents advisors from widening exact-host private address trust by assigning advisor-proposed provenance markers (`[crates/openshell-policy/src/merge.rs:56-68]()`).
- Automatically resolves rule name collisions by appending numeric suffixes (`[crates/openshell-policy/src/merge.rs:131-140]`).

Sources: `[crates/openshell-policy/src/merge.rs:30-145]()`

---

## 6. System Architecture Diagrams

### Diagram 1: Gateway Validation and Mechanistic Mapping Pipeline
This diagram illustrates how validation routines and the mechanistic mapper process network denials into draft policies.

```mermaid
graph TD
    subgraph "Validation_Code_Space"
        A["validate_sandbox_spec" / "crates/openshell-server/src/grpc/validation.rs"]
        B["validate_exec_request_fields" / "crates/openshell-server/src/grpc/validation.rs"]
        C["validate_dns1123_label" / "crates/openshell-server/src/grpc/validation.rs"]
    end

    subgraph "Mapping_Code_Space"
        D["generate_proposals" / "crates/openshell-sandbox/src/mechanistic_mapper.rs"]
        E["is_always_blocked_ip" / "crates/openshell-core/src/net.rs"]
    end

    F["Client Request"] --> A
    F --> B
    F --> C
    G["Raw Denial Events"] --> D
    D --> E
    E -->|Valid Endpoint| H["PolicyChunk Proposals"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```

Sources: `[crates/openshell-server/src/grpc/validation.rs:46-187]()`, `[crates/openshell-sandbox/src/mechanistic_mapper.rs:45-127]`, `[crates/openshell-core/src/net.rs:62-79]()`

---

### Diagram 2: Policy Advisor and Rule Canonicalization Workflow
This diagram bridges advisor-submitted proposals with internal policy merge mechanics.

```mermaid
graph TD
    subgraph "Advisor_Policy_Space"
        I["PolicyAdvisor API" / "crates/openshell-sandbox/src/policy_local.rs"]
        J["canonicalize_advisor_add_rule" / "crates/openshell-policy/src/merge.rs"]
    end

    subgraph "Persistence_And_Merge"
        K["merge_policy" / "crates/openshell-policy/src/merge.rs"]
        L["Store Persistence Layer" / "crates/openshell-server/src/persistence/mod.rs"]
    end

    I -->|Agent Rule Submission| J
    J -->|Canonicalized Rule| K
    K --> L

    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
```

Sources: `[crates/openshell-policy/src/merge.rs:30-145]()`

---

# Page: Formal Policy Verification (openshell-prover)

# Formal Policy Verification (openshell-prover)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-prover/README.md](crates/openshell-prover/README.md)
- [crates/openshell-prover/src/finding.rs](crates/openshell-prover/src/finding.rs)
- [crates/openshell-prover/src/lib.rs](crates/openshell-prover/src/lib.rs)
- [crates/openshell-prover/src/model.rs](crates/openshell-prover/src/model.rs)
- [crates/openshell-prover/src/policy.rs](crates/openshell-prover/src/policy.rs)
- [crates/openshell-prover/src/queries.rs](crates/openshell-prover/src/queries.rs)
- [crates/openshell-prover/src/registry.rs](crates/openshell-prover/src/registry.rs)
- [crates/openshell-prover/src/report.rs](crates/openshell-prover/src/report.rs)
- [docs/how-it-works/policies/advisor.mdx](docs/how-it-works/policies/advisor.mdx)

</details>



## Purpose and Scope

`openshell-prover` (`crates/openshell-prover`) is OpenShell's formal verification engine. It encodes sandbox policies, binary capabilities, and credential scopes as Z3 SMT constraints and checks reachability queries to detect unintended data exfiltration paths, L7 inspection bypasses, and privilege expansions [crates/openshell-prover/src/lib.rs:4-8](). 

This page documents the prover architecture, the binary capability registry, credential scope analysis, the four categorical verification queries, accepted risks, and the prover CLI and containment API.

Sources: `[crates/openshell-prover/src/lib.rs:4-8]()`, `[crates/openshell-prover/README.md:6-15]()`

---

## Core Architecture and Data Flow

The prover orchestrates input parsing, capability loading, model construction, and Z3 solver execution through the primary entry point `prove` [crates/openshell-prover/src/lib.rs:42-80](). 

### Prover Verification Pipeline (Natural Language to Code Entity Mapping)

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Policy["Candidate Policy YAML"]
        NL_Registry["Binary Capabilities Registry"]
        NL_Creds["Credential Set Scope"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        PE["parse_policy() (crates/openshell-prover/src/policy.rs)"]
        RC["load_embedded_binary_registry() (crates/openshell-prover/src/registry.rs)"]
        CS["load_credential_set_embedded() (crates/openshell-prover/src/credentials.rs)"]
        RM["ReachabilityModel::new() (crates/openshell-prover/src/model.rs)"]
        Z3["Solver::new() (z3::Solver)"]
        RAQ["run_all_queries() (crates/openshell-prover/src/queries.rs)"]
        RPT["render_report() (crates/openshell-prover/src/report.rs)"]
    end

    NL_Policy --> PE
    NL_Registry --> RC
    NL_Creds --> CS

    PE --> RM
    RC --> RM
    CS --> RM

    RM --> Z3
    Z3 --> RAQ
    RAQ --> RPT
```

Sources: `[crates/openshell-prover/src/lib.rs:42-80]`, `[crates/openshell-prover/src/model.rs:63-85]`, `[crates/openshell-prover/src/queries.rs:69-77]()`

---

## Binary Capability Registry

The binary capability registry catalogs known binaries and their network/protocol properties. It is embedded at compile time via `include_dir!` or overridden at runtime via filesystem paths [crates/openshell-prover/src/registry.rs:16-161]().

### Key Structures

- `BinaryRegistry`: Container mapping paths to `BinaryCapability` [crates/openshell-prover/src/registry.rs:123-126]().
- `BinaryCapability`: Defines `path`, `description`, `protocols`, `spawns`, `can_exfiltrate`, `exfil_mechanism`, and `can_construct_http` [crates/openshell-prover/src/registry.rs:104-113]().
- `BinaryProtocol`: Defines protocol name, transport, description, `bypasses_l7`, and supported actions [crates/openshell-prover/src/registry.rs:94-101]().

When a binary is not found in the registry, `get_or_unknown()` falls back to a conservative descriptor (`can_exfiltrate: true`, `can_construct_http: true`) [crates/openshell-prover/src/registry.rs:136-158]().

Sources: `[crates/openshell-prover/src/registry.rs:16-161]()`

---

## Credential Scope Analysis and Policy Modeling

The prover parses policies directly into prover-specific types to retain fields like `access`, `protocol`, and individual L7 rules [crates/openshell-prover/src/policy.rs:4-9]().

### Policy Intent and Endpoints

- `PolicyIntent`: Inferred access intent (`L4Only`, `ReadOnly`, `ReadWrite`, `Full`, `Custom`) [crates/openshell-prover/src/policy.rs:17-37]().
- `Endpoint`: Encapsulates `host`, `port`, `ports`, `protocol`, `tls`, `enforcement`, `access`, and `rules` (L7 rules) [crates/openshell-prover/src/policy.rs:57-68]().
- `FilesystemPolicy`: Manages `include_workdir`, `read_only`, and `read_write` paths, resolving symbolic workdirs via `WORKDIR_PATH_SYMBOL` (`<OCI_WORKDIR>`) [crates/openshell-prover/src/policy.rs:163-194]().

### Policy Concepts to Code Entities Mapping

```mermaid
graph LR
    subgraph Natural_Language_Concepts ["Natural Language Concepts"]
        NC_Intent["Inferred Endpoint Access Intent"]
        NC_Rules["L7 Method & Path Rules"]
        NC_Fs["Filesystem Read/Write Scope"]
        NC_Creds["Credential Scope In Scope"]
    end

    subgraph Prover_Code_Entities ["Prover Code Entities"]
        CE_Intent["PolicyIntent (crates/openshell-prover/src/policy.rs)"]
        CE_Endpoint["Endpoint (crates/openshell-prover/src/policy.rs)"]
        CE_Fs["FilesystemPolicy (crates/openshell-prover/src/policy.rs)"]
        CE_Creds["CredentialSet (crates/openshell-prover/src/credentials.rs)"]
    end

    NC_Intent --> CE_Intent
    NC_Rules --> CE_Endpoint
    NC_Fs --> CE_Fs
    NC_Creds --> CE_Creds
```

Sources: `[crates/openshell-prover/src/policy.rs:17-194]`, `[crates/openshell-prover/src/credentials.rs]()`

---

## Exfiltration Detection and Verification Queries

`check_credential_safety()` runs four formal queries against the `ReachabilityModel` [crates/openshell-prover/src/queries.rs:69-77](). Findings are categorical (not severity-graded) and wrapped in `Finding` and `ExfilPath` structures [crates/openshell-prover/src/finding.rs:26-75]().

| Finding Category Constant | Prover Question / Condition |
|---------------------------|----------------------------|
| `category::LINK_LOCAL_REACH` | Does the policy grant reach to an IP in `169.254.0.0/16`, `fe80::/10`, or `metadata.google.internal`? (Unconditional) [crates/openshell-prover/src/queries.rs:44-67, 104-118]() |
| `category::L7_BYPASS_CREDENTIALED` | Does a binary with `bypasses_l7` reach a host where a sandbox credential is in scope? [crates/openshell-prover/src/queries.rs:125-142]() |
| `category::CREDENTIAL_REACH_EXPANSION` | Does a binary gain credentialed reach to a `(host, port)` it could not reach before? [crates/openshell-prover/src/queries.rs:148-165]() |
| `category::CAPABILITY_EXPANSION` | On a `(binary, host, port)` already reached with credentials, does the policy add a new HTTP method? [crates/openshell-prover/src/queries.rs:167-185]() |

Sources: `[crates/openshell-prover/src/queries.rs:44-185]`, `[crates/openshell-prover/src/finding.rs:26-75]`, `[crates/openshell-prover/README.md:76-88]()`

---

## Accepted Risks and Reporting

The prover supports rendering full terminal reports (`render_report`), compact lint output (`render_compact`), and single-line shorthands (`finding_shorthand`) [crates/openshell-prover/src/report.rs:42-122, 128-186]().

- **Accepted Risks**: Loaded via `load_accepted_risks` and applied via `apply_accepted_risks` to suppress known exceptions [crates/openshell-prover/src/lib.rs:68-71]().
- **Exit Codes**: `prove()` returns `Ok(0)` when no active findings remain (or all are accepted), `Ok(1)` when unaccepted findings exist, and `Err(_)` on solver or input errors [crates/openshell-prover/src/lib.rs:30-48]().

Sources: `[crates/openshell-prover/src/lib.rs:30-48]`, `[crates/openshell-prover/src/report.rs:42-186]()`

---

## Prover CLI and Containment API

`openshell-prover` exposes a programmatic containment API (`check_within_boundary`) for checking whether a candidate policy stays within an operator-supplied boundary [crates/openshell-prover/README.md:6-54]().

```rust
use std::time::Duration;
use openshell_prover::containment::{
    CheckOptions, CheckResult, check_within_boundary, parse_policy_str,
};

let boundary = parse_policy_str("version: 1\n")?;
let candidate = parse_policy_str("version: 1\n")?;
let result = check_within_boundary(
    &boundary,
    &candidate,
    CheckOptions::new(Duration::from_secs(10)),
);
let authorized = matches!(result, CheckResult::Within(_));
```

`CheckResult` is closed to four states: `Within`, `Exceeds`, `Unsupported`, and `Inconclusive` [crates/openshell-prover/README.md:61-64]().

Sources: `[crates/openshell-prover/README.md:6-70]()`

---

# Page: Compute Drivers

# Compute Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/config.rs](crates/openshell-core/src/config.rs)
- [crates/openshell-driver-podman/src/grpc.rs](crates/openshell-driver-podman/src/grpc.rs)
- [crates/openshell-gateway/src/lib.rs](crates/openshell-gateway/src/lib.rs)
- [crates/openshell-server/src/cli.rs](crates/openshell-server/src/cli.rs)
- [crates/openshell-server/src/compute/mod.rs](crates/openshell-server/src/compute/mod.rs)
- [crates/openshell-server/src/config_file.rs](crates/openshell-server/src/config_file.rs)
- [crates/openshell-server/src/lib.rs](crates/openshell-server/src/lib.rs)
- [crates/openshell-server/src/test_support.rs](crates/openshell-server/src/test_support.rs)
- [docs/how-it-works/gateways/configuration.mdx](docs/how-it-works/gateways/configuration.mdx)
- [proto/compute_driver.proto](proto/compute_driver.proto)
- [skills/debug-openshell-cluster/SKILL.md](skills/debug-openshell-cluster/SKILL.md)

</details>



The compute driver layer is responsible for the lifecycle management of sandboxes across different execution environments. It abstracts the underlying infrastructure—whether it be local containers, remote Kubernetes clusters, or MicroVMs—behind a unified gRPC interface.

## Architecture Overview

OpenShell uses a driver-based architecture where the gateway communicates with a specific compute driver implementation via the `ComputeDriver` gRPC service defined in `proto/compute_driver.proto` [proto/compute_driver.proto:25-66](). The gateway selects a driver at startup based on configuration or auto-detection logic [crates/openshell-server/src/cli.rs:131-134]().

### Driver Registry and Selection

Compute drivers are installed into a registry at gateway startup [crates/openshell-server/src/lib.rs:12-14](). The gateway can be configured to use a specific driver via the `--compute-driver` CLI flag or `OPENSHELL_COMPUTE_DRIVER` environment variable [crates/openshell-server/src/cli.rs:135-139](). If no driver is explicitly selected, the gateway probes installed registrations in a predefined priority order (Kubernetes, Podman, then Docker) [skills/debug-openshell-cluster/SKILL.md:29-31](). The VM driver has no probe and must be explicitly opted-in [skills/debug-openshell-cluster/SKILL.md:31-32]().

External compute drivers can be integrated by specifying a Unix domain socket path via `--compute-driver-socket` or `OPENSHELL_COMPUTE_DRIVER_SOCKET` [crates/openshell-server/src/cli.rs:142-151](). This allows the gateway to connect to an operator-provided external endpoint, replacing normal construction for the selected driver name [crates/openshell-server/src/cli.rs:147-151]().

### Resource Admission

Compute drivers report their supported resource capabilities and an effective operator admission policy via the `GetCapabilitiesResponse` RPC [proto/compute_driver.proto:73-108](). The gateway requires an exact policy match before activating the driver [proto/compute_driver.proto:107-108](). This mechanism allows for fine-grained control over resource requests, such as CPU, memory, and GPU [proto/compute_driver.proto:127-148]().

### Configuration Passthrough

Driver-specific configuration is managed through TOML tables under `[openshell.drivers.<name>]` in the gateway configuration file [crates/openshell-server/src/config_file.rs:70-71](). These settings are passed verbatim to each driver's deserialization implementation, allowing drivers to evolve their schemas independently [crates/openshell-server/src/config_file.rs:66-71](). The gateway selector `compute_driver = "<driver>"` accepts a single scalar driver name, or can be omitted for auto-detection [docs/how-it-works/gateways/configuration.mdx:66-67]().

**Compute Driver System Entities**
```mermaid
graph TD
    subgraph "Gateway Space"
        G["openshell-gateway"]
        GatewayConfig["gateway.toml (config_file.rs)"]
        ComputeDriverRegistry["ComputeDriverRegistry"]
    end

    subgraph "gRPC Interface"
        CDService["ComputeDriver Service (proto/compute_driver.proto)"]
    end

    subgraph "Driver Implementation Space"
        D_DOCKER["DockerComputeDriver"]
        D_PODMAN["PodmanComputeDriver"]
        D_K8S["KubernetesComputeDriver"]
        D_VM["VmComputeDriver"]
        D_MXC["MxcComputeDriver"]
        ExternalDriver["External ComputeDriver"]
    end

    G -- "Configures" --> GatewayConfig
    GatewayConfig -- "Loads driver settings" --> ComputeDriverRegistry
    G -- "Selects/Calls" --> CDService
    CDService -- "Implements" --> D_DOCKER
    CDService -- "Implements" --> D_PODMAN
    CDService -- "Implements" --> D_K8S
    CDService -- "Implements" --> D_VM
    CDService -- "Implements" --> D_MXC
    CDService -- "Connects to" --> ExternalDriver

    D_DOCKER -.->|bollard| DockerDaemon["Docker Engine"]
    D_PODMAN -.->|PodmanClient| PodmanSocket["Podman Socket"]
    D_K8S -.->|kube-rs| K8sAPI["K8s API Server"]
    D_VM -.->|libkrun/gvproxy| MicroVM["MicroVM Instance"]
    D_MXC -.->|wxc-exec| MXCBackend["Microsoft Execution Containers"]
    ExternalDriver -.-> ExternalComputePlatform["External Compute Platform"]

    style G fill:#f9f,stroke:#333,stroke-width:2px
    style CDService fill:#ccf,stroke:#333,stroke-width:2px
    style ComputeDriverRegistry fill:#fcf,stroke:#333,stroke-width:2px
    style GatewayConfig fill:#fcf,stroke:#333,stroke-width:2px
```
Sources: [crates/openshell-server/src/lib.rs:12-14](), [crates/openshell-server/src/cli.rs:135-151](), [crates/openshell-server/src/config_file.rs:70-71](), [proto/compute_driver.proto:25-66](), [proto/compute_driver.proto:73-108](), [proto/compute_driver.proto:127-148](), [skills/debug-openshell-cluster/SKILL.md:29-32]()

---

## Docker and Podman Drivers

These drivers manage sandboxes as standard OCI containers. They handle image pinning, binary extraction, secrets management, networking, and GPU CDI.

For details, see [Docker and Podman Drivers](#8.1).

Sources: [crates/openshell-core/src/config.rs:43-44](), [crates/openshell-core/src/config.rs:86-87]()

---

## Kubernetes Driver

The Kubernetes driver orchestrates sandboxes as Pods, optionally using the `Agent Sandbox` CRD. It supports different supervisor sideloading methods and topology options.

For details, see [Kubernetes Driver](#8.2).

Sources: [skills/debug-openshell-cluster/SKILL.md:29-31]()

---

## VM Runtime (openshell-driver-vm)

The VM driver provides hardware-virtualized isolation using a MicroVM runtime based on `libkrun`. It manages rootfs application, kernel configuration, `gvproxy` networking, and VFIO for GPU passthrough.

For details, see [VM Runtime (openshell-driver-vm)](#8.3).

Sources: [skills/debug-openshell-cluster/SKILL.md:31-32]()

---

## Windows Native Support (MXC Driver)

The MXC driver provides native Windows 11 sandbox support using Microsoft Execution Containers. It supports AppContainer and IsolationSession backends, translates OpenShell policies to MXC configurations, and uses a host-side CONNECT proxy for network policy enforcement.

For details, see [Windows Native Support (MXC Driver)](#8.4).

Sources: [skills/debug-openshell-cluster/SKILL.md:33-35]()

---

## Credential Drivers

Credential drivers manage secure storage and retrieval of credentials for various backends, including encrypted databases, Kubernetes Secrets, and Vault/OpenBao.

For details, see [Credential Drivers](#8.5).

Sources: [crates/openshell-server/src/config_file.rs:73-76]()

---

# Page: Docker and Podman Drivers

# Docker and Podman Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/driver_utils.rs](crates/openshell-core/src/driver_utils.rs)
- [crates/openshell-driver-docker/README.md](crates/openshell-driver-docker/README.md)
- [crates/openshell-driver-docker/src/lib.rs](crates/openshell-driver-docker/src/lib.rs)
- [crates/openshell-driver-docker/src/tests.rs](crates/openshell-driver-docker/src/tests.rs)
- [crates/openshell-driver-podman/Cargo.toml](crates/openshell-driver-podman/Cargo.toml)
- [crates/openshell-driver-podman/README.md](crates/openshell-driver-podman/README.md)
- [crates/openshell-driver-podman/src/client.rs](crates/openshell-driver-podman/src/client.rs)
- [crates/openshell-driver-podman/src/config.rs](crates/openshell-driver-podman/src/config.rs)
- [crates/openshell-driver-podman/src/container.rs](crates/openshell-driver-podman/src/container.rs)
- [crates/openshell-driver-podman/src/driver.rs](crates/openshell-driver-podman/src/driver.rs)
- [crates/openshell-driver-podman/src/isolation.rs](crates/openshell-driver-podman/src/isolation.rs)
- [crates/openshell-driver-podman/src/main.rs](crates/openshell-driver-podman/src/main.rs)
- [crates/openshell-driver-vm/src/lifecycle.rs](crates/openshell-driver-vm/src/lifecycle.rs)
- [e2e/rust/tests/podman_gateway_start.rs](e2e/rust/tests/podman_gateway_start.rs)
- [e2e/rust/tests/podman_oci_identity.rs](e2e/rust/tests/podman_oci_identity.rs)

</details>



This page details the implementation of the Docker and Podman compute drivers within OpenShell (`openshell-driver-docker` and `openshell-driver-podman`). These drivers are responsible for orchestrating sandboxed environments using container technologies. We will cover their architecture, how they manage container/supervisor pairs, image pinning, binary extraction, secrets management, networking, GPU CDI integration, and resource admission.

## Architecture: Container/Supervisor Pair

Both the Docker and Podman drivers employ a two-container architecture for each sandbox:

1.  **`openshell-sandbox` (Workload Container)**: This container runs the agent process and the user's workload. It is the isolated environment where user code executes. It is responsible for the workload process tree, seccomp notification broker, Landlock baseline, binary identity, and exec/signal/wait/PTY operations [crates/openshell-driver-docker/README.md:25-28]().
2.  **`openshell-supervisor` (Companion Container)**: This container acts as a trusted companion to the workload. It handles the gateway session, policy engine, credentials, interception CA, SSH relay, L7 inspection, and external upstream connections [crates/openshell-driver-docker/README.md:29-32]().

This separation ensures that sensitive operations and network mediation are handled by a trusted component, while the workload remains highly isolated.

The supervisor joins the workload's user namespace to preserve UID/GID mapping for shared-volume access, but PID, mount, and network namespaces remain separate [crates/openshell-driver-podman/README.md:37-39]().

```mermaid
graph TD
    subgraph "Gateway"
        G["OpenShellGateway"]
    end

    subgraph "ComputeDriver (Docker/Podman)"
        CD["ComputeDriver"]
        CD -- "CreateSandbox RPC" --> S["Supervisor Container openshell-supervisor"]
        CD -- "CreateSandbox RPC" --> W["Workload Container openshell-sandbox"]
    end

    subgraph "Sandbox Environment"
        W -- "Authenticated gRPC / Private UDS" --> S
        S -- "Policy Enforcement" --> N["Network Host/External"]
        W -- "Agent Process" --> U["User Workload"]
    end

    G -- "gRPC API" --> CD
    U -- "Exec/Signal/Wait/PTY" --> W
    S -- "Gateway Session, Policy, Credentials" --> G

    style G fill:#fff,stroke:#333,stroke-width:2px
    style CD fill:#fff,stroke:#333,stroke-width:2px
    style S fill:#fff,stroke:#333,stroke-width:2px
    style W fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style U fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [crates/openshell-driver-docker/README.md:24-32](), [crates/openshell-driver-podman/README.md:6-8](), [crates/openshell-driver-podman/README.md:37-39]()

## Image Pinning and Binary Extraction

Both workload and supervisor images are pinned by immutable image ID [crates/openshell-driver-podman/README.md:79](). The drivers extract trusted runtime binaries from these images.

For the `openshell-sandbox` binary, the driver extracts it from the `sandbox_runtime_image` into a verified host cache and mounts it read-only into each sandbox container [crates/openshell-driver-podman/src/config.rs:66-69](). This ensures that the sandbox always runs a trusted, statically linked binary. The path to this binary inside the container is `SANDBOX_RUNTIME_IMAGE_BINARY_PATH` (`/openshell-sandbox`) [crates/openshell-core/src/driver_utils.rs:97]().

The `openshell-supervisor` binary is supplied by the `supervisor_image` [crates/openshell-driver-podman/src/config.rs:88](). The Docker driver copies these trusted runtime bytes through the Docker archive API [crates/openshell-driver-docker/README.md:48-49]().

The `supervisor_image_should_refresh` function [crates/openshell-core/src/driver_utils.rs:33]() determines if a new supervisor image needs to be pulled. The `extract_first_tar_entry` function [crates/openshell-core/src/driver_utils.rs:33]() is used to extract binaries from tar archives.

```mermaid
graph TD
    subgraph "HostSystem"
        A[/"ImageRegistry nvcr.io"/]
        B["ComputeDriver Docker/Podman"]
        C["VerifiedHostCache"]
    end

    subgraph "ContainerEnvironment"
        D["WorkloadContainer openshell-sandbox"]
        E["SupervisorContainer openshell-supervisor"]
    end

    A -- "Pull Image (by immutable ID)" --> B
    B -- "Extract openshell-sandbox binary" --> C
    C -- "Mount Read-Only" --> D[".openshell/runtime/openshell-sandbox"]
    B -- "Extract openshell-supervisor binary" --> E["/openshell-supervisor"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [crates/openshell-driver-docker/README.md:48-49](), [crates/openshell-driver-docker/src/lib.rs:33](), [crates/openshell-driver-podman/README.md:79](), [crates/openshell-driver-podman/src/config.rs:83-88](), [crates/openshell-driver-podman/src/driver.rs:15](), [crates/openshell-core/src/driver_utils.rs:33](), [crates/openshell-core/src/driver_utils.rs:97]()

## Secrets Management

OpenShell handles sensitive information like gateway JWTs and upstream proxy credentials securely.

*   **Gateway JWTs**: For Podman, per-sandbox gateway JWTs are stored as Podman secrets [crates/openshell-driver-podman/README.md:29](). The `create_sandbox_token_secret` function creates these secrets, and `cleanup_sandbox_token_secret` removes them [crates/openshell-driver-podman/src/driver.rs:1()]. The secret name is generated by `token_secret_name` [crates/openshell-driver-podman/src/container.rs:63](). These are mounted into the supervisor container at `SANDBOX_TOKEN_MOUNT_PATH` (`/etc/openshell/auth/sandbox.jwt`) [crates/openshell-core/src/driver_utils.rs:129]().
*   **Upstream Proxy Credentials**: Corporate proxy credentials (`user:pass`) are provided via a file specified by `proxy_auth_file` in the gateway configuration [crates/openshell-driver-docker/README.md:59](). The driver reads these credentials and copies them into the supervisor-only named volume for each supervisor launch [crates/openshell-driver-docker/README.md:67-76](). They are mounted at `UPSTREAM_PROXY_AUTH_MOUNT_PATH` (`/etc/openshell/auth/upstream-proxy`) [crates/openshell-core/src/driver_utils.rs:136]() and referenced via `SUPERVISOR_PROXY_AUTH_MOUNT_PATH` (`/.openshell/supervisor/upstream-proxy-auth`) [crates/openshell-driver-docker/src/lib.rs:119]().
*   **Proxy CA Bundle**: The corporate proxy CA bundle, if configured, is also copied into the supervisor-only volume and mounted at `SUPERVISOR_PROXY_CA_BUNDLE_MOUNT_PATH` (`/.openshell/supervisor/upstream-proxy-ca-bundle.pem`) [crates/openshell-driver-docker/src/lib.rs:120-121]().

These mechanisms ensure that credentials are not exposed in container environment variables or metadata.

```mermaid
graph TD
    subgraph "GatewayConfiguration"
        A["gateway.toml"]
    end

    subgraph "ComputeDriver (Docker/Podman)"
        B["ComputeDriver"]
    end

    subgraph "ContainerEnvironment"
        C["SupervisorContainer"]
        D["WorkloadContainer"]
    end

    A -- "proxy_auth_file" --> B
    A -- "proxy_ca_bundle" --> B
    A -- "SandboxLaunchAuthentication" --> B

    B -- "Create Podman Secret (sandbox_token)" --> C["/etc/openshell/auth/sandbox.jwt"]
    B -- "Copy to Supervisor Volume (proxy_auth_file)" --> C["/.openshell/supervisor/upstream-proxy-auth"]
    B -- "Copy to Supervisor Volume (proxy_ca_bundle)" --> C["/.openshell/supervisor/upstream-proxy-ca-bundle.pem"]

    C -- "Uses for Upstream Connections" --> E["ExternalNetwork"]
    D -- "No direct access to secrets"

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [crates/openshell-driver-docker/README.md:59-76](), [crates/openshell-driver-docker/src/lib.rs:119-121](), [crates/openshell-driver-podman/README.md:29](), [crates/openshell-driver-podman/src/container.rs:63](), [crates/openshell-driver-podman/src/driver.rs:1](), [crates/openshell-core/src/driver_utils.rs:129](), [crates/openshell-core/src/driver_utils.rs:136]()

## Networking

The networking model for sandboxes is designed for maximum isolation and controlled egress:

*   **Workload Container (`openshell-sandbox`)**: Uses `network_mode=none` [crates/openshell-driver-docker/README.md:111](). It has no external network interface or published ports. All TCP and DNS operations are mediated by a seccomp user-notification broker, which sends requests across a private channel to the supervisor [crates/openshell-driver-docker/README.md:30-36](). The driver mounts a read-only `/etc/resolv.conf` with `nameserver 127.0.0.53` to ensure DNS requests are routed through the supervisor [crates/openshell-driver-podman/src/driver.rs:40]().
*   **Supervisor Container (`openshell-supervisor`)**: Uses host networking [crates/openshell-driver-docker/README.md:112](). This allows it to reach the gateway's primary loopback listener and originate approved upstream connections [crates/openshell-driver-docker/README.md:45-47](). The supervisor mediates all network traffic based on policy.
*   **Private Channel**: An authenticated Unix socket (or gRPC over UDS) connects the workload and supervisor containers. This channel carries TCP, DNS, and control streams [crates/openshell-driver-podman/README.md:10-12](). A shared named volume carries the authenticated Unix socket and sandbox bootstrap material [crates/openshell-driver-docker/README.md:38-41]().

```mermaid
graph TD
    subgraph "WorkloadContainer (openshell-sandbox)"
        W["Agent Process"]
        S["Seccomp Notification Broker"]
        D["DNS Relay (127.0.0.53)"]
        W -- "TCP/DNS Request" --> S
        S -- "Private UDS / gRPC" --> P["Policy Proxy Supervisor"]
        D -- "DNS Query" --> P
    end

    subgraph "SupervisorContainer (openshell-supervisor)"
        P -- "Policy Evaluation" --> H["Host Network"]
        P -- "Authenticated Gateway Session" --> G["OpenShell Gateway"]
    end

    subgraph "External"
        H -- "Approved Egress" --> E["External Destinations"]
    end

    style W fill:#fff,stroke:#333,stroke-width:2px
    style S fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [crates/openshell-driver-docker/README.md:38-47](), [crates/openshell-driver-docker/README.md:111-112](), [crates/openshell-driver-podman/README.md:10-12](), [crates/openshell-driver-podman/src/driver.rs:40]()

## GPU CDI Integration

OpenShell supports GPU-enabled sandboxes through NVIDIA Container Device Interface (CDI).

*   **CDI Device Selection**: The `cdi_devices` field in `PodmanSandboxDriverConfig` [crates/openshell-driver-podman/src/container.rs:86-93]() allows specifying CDI devices. The `CdiGpuDefaultSelector` and `CdiGpuInventory` structs [crates/openshell-driver-docker/src/lib.rs:36-39]() are used to manage and select GPUs.
*   **Validation**: The `validate_cdi_device_names` and `validate_cdi_gpu_device_request` functions [crates/openshell-driver-docker/src/lib.rs:38]() ensure that requested GPU devices are valid. Resource admission checks are performed, and GPU devices are temporarily exempt from certain admission policies [crates/openshell-driver-docker/README.md:24]().
*   **Resource Requirements**: GPU resource requirements are specified using `GpuResourceRequirements` [crates/openshell-driver-docker/src/lib.rs:49](). The `effective_driver_gpu_count` function [crates/openshell-driver-docker/src/lib.rs:37]() helps determine the number of GPUs.

Sources: [crates/openshell-driver-docker/README.md:24](), [crates/openshell-driver-docker/src/lib.rs:36-39](), [crates/openshell-driver-docker/src/lib.rs:49](), [crates/openshell-driver-podman/src/container.rs:86-93]()

## Resource Admission

Resource admission is a critical security feature that governs what resources a sandbox can request.

*   **Default Behavior**: Caller driver configuration is disabled by default. Existing volumes require administrator-controlled approval labels. Raw bind mounts have no supported label resolver and are denied under enforcement [crates/openshell-driver-docker/README.md:22-26]().
*   **`ResourceAdmissionConfig`**: The `resource_admission` field in `PodmanComputeConfig` [crates/openshell-driver-podman/src/config.rs:33]() defines the operator-owned external attachment approval policy.
*   **Bind Mounts**: Enabling bind mounts requires `enable_bind_mounts` to be set to `true` in the configuration [crates/openshell-driver-podman/src/config.rs:110](). However, even when enabled, bind mounts or image mounts must be evaluated against the admission policy via `admit_mount_types` in `PodmanSandboxDriverConfig` [crates/openshell-driver-podman/src/container.rs:96-111]().
*   **Driver Config**: Driver JSON configuration gating requires `allow_driver_config = true` [crates/openshell-driver-podman/src/config.rs:31]() to be enabled.
*   **Validation**: Admission checks run before launch, restart, and periodically for running workloads [crates/openshell-driver-docker/README.md:25-26]().

Sources: [crates/openshell-driver-docker/README.md:22-26](), [crates/openshell-driver-podman/src/config.rs:31-33](), [crates/openshell-driver-podman/src/config.rs:110](), [crates/openshell-driver-podman/src/container.rs:96-111]()

---

# Page: Kubernetes Driver

# Kubernetes Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-driver-kubernetes/Cargo.toml](crates/openshell-driver-kubernetes/Cargo.toml)
- [crates/openshell-driver-kubernetes/README.md](crates/openshell-driver-kubernetes/README.md)
- [crates/openshell-driver-kubernetes/src/config.rs](crates/openshell-driver-kubernetes/src/config.rs)
- [crates/openshell-driver-kubernetes/src/driver.rs](crates/openshell-driver-kubernetes/src/driver.rs)
- [crates/openshell-driver-kubernetes/src/grpc.rs](crates/openshell-driver-kubernetes/src/grpc.rs)
- [crates/openshell-driver-kubernetes/src/lib.rs](crates/openshell-driver-kubernetes/src/lib.rs)
- [crates/openshell-driver-kubernetes/src/main.rs](crates/openshell-driver-kubernetes/src/main.rs)
- [e2e/mcp-conformance.sh](e2e/mcp-conformance.sh)
- [e2e/rust/tests/oidc_pkce.rs](e2e/rust/tests/oidc_pkce.rs)
- [e2e/rust/tests/workspace_namespace_managed.rs](e2e/rust/tests/workspace_namespace_managed.rs)
- [e2e/rust/tests/workspace_namespace_operator.rs](e2e/rust/tests/workspace_namespace_operator.rs)

</details>



This page documents the Kubernetes compute driver (`openshell-driver-kubernetes`), which enables OpenShell to orchestrate sandboxes as Kubernetes pods. It covers the Agent Sandbox Custom Resource Definitions (CRDs), different workspace/namespace modes, the architecture of sandbox runtime pods, their lifecycle, control connection direction, and the necessary Kubernetes Role-Based Access Control (RBAC) configurations [crates/openshell-driver-kubernetes/README.md:1-118](), [crates/openshell-driver-kubernetes/Cargo.toml:5-15]().

## Agent Sandbox CRDs

The Kubernetes driver interacts with the Kubernetes API to manage `Sandbox` custom resources [crates/openshell-driver-kubernetes/README.md:18-19](). It dynamically detects the available `Sandbox` API version at runtime, preferring `v1beta1` over `v1alpha1`. If the Agent Sandbox controller is upgraded in-place, the gateway needs to be restarted for the driver to re-detect the API versions.

The driver maps Kubernetes object states and platform events into the shared compute-driver protobuf surface used by the gateway. When it creates an Agent Sandbox resource, it serializes the active W3C trace context into the controller-reserved `opentelemetry.io/trace-context` annotation, allowing asynchronous reconciliation spans to attach to the originating OpenShell create trace [crates/openshell-driver-kubernetes/README.md:50-54]().

Sources:
* [crates/openshell-driver-kubernetes/README.md:18-19]()
* [crates/openshell-driver-kubernetes/README.md:50-54]()

## Workspace and Namespace Modes

The Kubernetes driver supports three modes for mapping OpenShell workspaces to Kubernetes namespaces, configured via the `workspace_mode` setting [crates/openshell-driver-kubernetes/README.md:20-21](), [crates/openshell-driver-kubernetes/src/config.rs:144-158]().

### Shared Mode

In `Shared` mode (the default), all sandboxes are rendered into a single, statically configured Kubernetes namespace [crates/openshell-driver-kubernetes/README.md:22-23](), [crates/openshell-driver-kubernetes/src/config.rs:147-150](). To avoid naming collisions, resource names use the format `{workspace}--{name}` [crates/openshell-driver-kubernetes/README.md:23]().

### Managed Mode

In `Managed` mode, the driver automatically creates and deletes a Kubernetes namespace for each workspace. The namespace names follow the convention `openshell-{gateway_id}-{workspace_name}` [crates/openshell-driver-kubernetes/README.md:24-25](), [crates/openshell-driver-kubernetes/src/config.rs:151-153](). A `ServiceAccount` (`openshell-sandbox`) is created within each managed namespace, and OpenShift SCC annotations are copied or waited on as needed [crates/openshell-driver-kubernetes/README.md:25-30]().

When a workspace is deleted, the driver attempts to clean up the corresponding Kubernetes namespace. This cleanup is best-effort and depends on controller finalization timing [e2e/rust/tests/workspace_namespace_managed.rs:12-15]().

Sources:
* [crates/openshell-driver-kubernetes/README.md:22-30]()
* [crates/openshell-driver-kubernetes/src/config.rs:147-153]()
* [e2e/rust/tests/workspace_namespace_managed.rs:12-15]()

### Operator Mode

In `Operator` mode, workspace names are mapped one-to-one to pre-provisioned Kubernetes namespaces. These namespaces are discovered either through a label selector (`operator_namespace_label`) or a drop-in allowlist file (`operator_namespace_file`) [crates/openshell-driver-kubernetes/README.md:31-35](), [crates/openshell-driver-kubernetes/src/config.rs:154-158](). If a workspace's namespace is not in the current allowlist, sandbox creation fails closed [crates/openshell-driver-kubernetes/README.md:34-35]().

Workspace deletion in operator mode only removes gateway state and does not delete or access the operator-managed Kubernetes namespace [crates/openshell-driver-kubernetes/README.md:38-40](). Granting a namespace to the operator allowlist implies administrative trust, as the allowlist is not a tenant isolation boundary [crates/openshell-driver-kubernetes/README.md:58-63]().

Sources:
* [crates/openshell-driver-kubernetes/README.md:31-40]()
* [crates/openshell-driver-kubernetes/README.md:58-63]()
* [crates/openshell-driver-kubernetes/src/config.rs:154-158]()

### Workspace Mode Configuration

The `KubernetesComputeConfig` struct defines the configuration for the Kubernetes compute driver, including `workspace_mode`, `gateway_id`, namespace settings, operator namespace allowlists, and image pull configurations [crates/openshell-driver-kubernetes/src/config.rs:4-10]().

```mermaid
graph TD
    subgraph "KubernetesComputeConfig"
        A["WorkspaceMode Config"]
        B["gateway_id: String"]
        C["namespace: String"]
        D["operator_namespace_label: Option<String>"]
        E["operator_namespace_file: Option<String>"]
    end

    subgraph "WorkspaceMode Enum"
        WM_S["Shared"]
        WM_M["Managed"]
        WM_O["Operator"]
    end

    A --> WM_S
    A --> WM_M
    A --> WM_O

    WM_S -->|"Single Namespace"| C
    WM_M -->|"Auto-creates openshell-{gateway_id}-{workspace_name}"| B
    WM_O -->|"Discovers pre-provisioned NS"| D
    WM_O -->|"Discovers pre-provisioned NS"| E
```
**KubernetesComputeConfig and Workspace Modes**

Sources:
* [crates/openshell-driver-kubernetes/src/config.rs:4-10]()

## Sandbox Runtime Pods

The Kubernetes driver orchestrates two main pods for each sandbox: a workload Pod and a supervisor Pod [crates/openshell-driver-kubernetes/README.md:68-71]().

### Workload Pod

The workload Pod stages the statically linked musl `openshell-sandbox` binary from `sandbox_runtime_image` [crates/openshell-driver-kubernetes/README.md:68-70](). This pod runs the agent process, applies Landlock and child seccomp filters, identifies binaries behind network syscalls, and relays mediated streams to the supervisor [crates/openshell-driver-kubernetes/README.md:73-77](). The workload Pod does not receive gateway credentials, provider identity sockets, or corporate proxy credentials [crates/openshell-driver-kubernetes/README.md:77-79]().

### Supervisor Pod

A directly managed Pod runs the dynamically linked glibc `openshell-supervisor` from `supervisor_image` [crates/openshell-driver-kubernetes/README.md:70-71](). The supervisor authenticates to the gateway using a JWT, loads policy and provider state, performs destination and L7 authorization, and opens upstream connections [crates/openshell-driver-kubernetes/README.md:74-78]().

The supervisor Pod has a direct, non-controller owner reference to the `Sandbox` resource, linking its garbage-collection lifecycle to the sandbox without competing with the Agent Sandbox controller for workload-Pod ownership [crates/openshell-driver-kubernetes/README.md:86-89]().

### Security and Isolation

Both pods run as the namespace-resolved non-root UID/GID with `allowPrivilegeEscalation: false`, `capabilities.drop: [ALL]`, and the runtime default seccomp profile [crates/openshell-driver-kubernetes/README.md:80-82](). The sandbox installs a nested seccomp user-notification filter without requesting a capability in the Pod spec [crates/openshell-driver-kubernetes/README.md:82-84](). Startup fails closed when the runtime blocks required seccomp or Landlock operations [crates/openshell-driver-kubernetes/README.md:84-85]().

### Control Connection Direction

Every new runtime generation uses `runtime-initiated` control (`KubernetesControlConnection::RuntimeInitiated`), where the sandbox runtime dials its supervisor's per-sandbox Service [crates/openshell-driver-kubernetes/src/config.rs:82-90](), [crates/openshell-driver-kubernetes/README.md:110-118](). Legacy generations use `supervisor-initiated` control and continue working until upgraded or restarted [crates/openshell-driver-kubernetes/src/config.rs:82-90](), [crates/openshell-driver-kubernetes/README.md:110-118]().

### Network Policy

The driver creates one namespace-wide `NetworkPolicy` before releasing any workload Pod [crates/openshell-driver-kubernetes/README.md:98-99](). This policy selects every OpenShell workload, denies all workload egress, and permits OpenShell supervisor Pods to reach the sandbox TLS port [crates/openshell-driver-kubernetes/README.md:98-102](). The authenticated Sandbox Protocol binds each connection to exact sandbox and supervisor Pod identities [crates/openshell-driver-kubernetes/README.md:102-104](). Supervisors have normal egress for gateway, DNS, and policy-approved upstream connections unless restricted by policy [crates/openshell-driver-kubernetes/README.md:104-107]().

The cluster CNI must enforce ingress and egress `NetworkPolicy` for every sandbox namespace [crates/openshell-driver-kubernetes/README.md:105-107]().

Sources:
* [crates/openshell-driver-kubernetes/README.md:68-118]()
* [crates/openshell-driver-kubernetes/src/config.rs:82-90]()

## Sandbox Lifecycle

Each sandbox generation uses immutable bootstrap Secrets [crates/openshell-driver-kubernetes/README.md:88-90](). A trusted init container stages the sandbox bootstrap into memory, which the sandbox removes before starting untrusted code. The TLS channel binds the namespace, `Sandbox` CR, workload Pod, supervisor Pod, and shared network-policy identities [crates/openshell-driver-kubernetes/README.md:94-95]().

Stopping a sandbox deletes both workload and supervisor Pods [crates/openshell-driver-kubernetes/README.md:95-96](). Starting a sandbox rotates Secrets and creates a new supervisor Pod before releasing a new workload Pod [crates/openshell-driver-kubernetes/README.md:96-98]().

The `LifecycleGates` struct manages per-sandbox serialization for lifecycle RPCs and driver reconciliation [crates/openshell-driver-kubernetes/src/driver.rs:16](), and the `gate_for` helper provides synchronization primitives for specific sandbox IDs.

```mermaid
graph TD
    A["Gateway Server"] -->|"Creates Sandbox CR"| B["Kubernetes API Server"]
    B -->|"Creates Workload Pod"| C["Workload Pod openshell-sandbox"]
    B -->|"Creates Supervisor Pod"| D["Supervisor Pod openshell-supervisor"]

    C -->|"Applies Landlock/seccomp"| E["Agent Process"]
    C -->|"Mediates streams"| D

    D -->|"Authenticates (JWT)"| A
    D -->|"Loads Policy & Provider State"| A
    D -->|"Performs L7 Auth"| A
    D -->|"Opens Upstream Connections"| F["External Services"]

    A -->|"Creates NetworkPolicy"| B
    B -->|"Enforces NetworkPolicy"| G["Cluster CNI"]
    G -->|"Restricts Egress"| C
    G -->|"Permits Supervisor to TLS"| D

    A -->|"Manages Bootstrap Secrets"| B
    B -->|"Stages Secrets"| C
    B -->|"Stages Secrets"| D
```
**Kubernetes Sandbox Runtime Lifecycle**

Sources:
* [crates/openshell-driver-kubernetes/README.md:88-99]()
* [crates/openshell-driver-kubernetes/src/driver.rs:16]()

## RBAC Needs

Kubernetes policies are additive, and the API does not guarantee CNI enforcement [crates/openshell-driver-kubernetes/README.md:105-107](). Therefore, sandbox namespaces must be administratively controlled. Untrusted principals must not be able to create permissive policies, create Pods, read bootstrap Secrets, or spoof OpenShell role labels [crates/openshell-driver-kubernetes/README.md:100-104]().

In shared and managed modes, only the driver and its trusted Agent Sandbox controller are permitted to administer the sandbox namespace, `Sandbox` CRs, sandbox pods, or configured sandbox `ServiceAccount` [crates/openshell-driver-kubernetes/README.md:55-58]().

In operator mode, the platform operator owns the namespace lifecycle but must prevent other principals from creating or mutating `Sandbox` CRs, creating sandbox pods with fabricated owner references, or using the configured sandbox `ServiceAccount` [crates/openshell-driver-kubernetes/README.md:58-63]().

The `e2e/rust/tests/workspace_namespace_operator.rs` test suite verifies that the gateway, when running in operator mode, lacks `Secret` access in namespaces without the `openshell-workspace` chart installed [e2e/rust/tests/workspace_namespace_operator.rs:197-207]().

Sources:
* [crates/openshell-driver-kubernetes/README.md:55-63]()
* [crates/openshell-driver-kubernetes/README.md:100-107]()
* [e2e/rust/tests/workspace_namespace_operator.rs:197-207]()

## Kubernetes Driver Implementation

The core logic for the Kubernetes driver resides in `KubernetesComputeDriver` defined in `crates/openshell-driver-kubernetes/src/driver.rs`, and the gRPC service binding resides in `crates/openshell-driver-kubernetes/src/grpc.rs` [crates/openshell-driver-kubernetes/src/driver.rs:4](), [crates/openshell-driver-kubernetes/src/grpc.rs:30-50]().

```mermaid
graph TD
    A["OpenShell Gateway"] -->|"gRPC Calls"| B["ComputeDriverService openshell-driver-kubernetes/src/grpc.rs"]
    B -->|"Delegates to"| C["KubernetesComputeDriver openshell-driver-kubernetes/src/driver.rs"]
    C -->|"Configured by"| D["KubernetesComputeConfig openshell-driver-kubernetes/src/config.rs"]
    D -->|"Selects"| E["WorkspaceMode (Shared, Managed, Operator)"]

    C -->|"Manages"| F["Sandbox CR (agents.x-k8s.io)"]
    F -->|"Provisions"| G["Workload Pod (openshell-sandbox)"]
    F -->|"Provisions"| H["Supervisor Pod (openshell-supervisor)"]

    G -->|"Isolation"| I["Landlock & Seccomp"]
    H -->|"Control/Policy"| J["Gateway Control Plane"]

    C -->|"Applies"| K["NetworkPolicy"]
    K -->|"Enforced by"| L["Cluster CNI"]
```
**Kubernetes Driver Implementation Architecture**

Sources:
* [crates/openshell-driver-kubernetes/src/driver.rs:4]()
* [crates/openshell-driver-kubernetes/src/grpc.rs:30-50]()
* [crates/openshell-driver-kubernetes/src/config.rs:4-10]()

---

# Page: VM Runtime (openshell-driver-vm)

# VM Runtime (openshell-driver-vm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-binaries.yml](.github/workflows/build-binaries.yml)
- [.github/workflows/build-vm-driver.yml](.github/workflows/build-vm-driver.yml)
- [crates/openshell-core/src/driver_mounts.rs](crates/openshell-core/src/driver_mounts.rs)
- [crates/openshell-driver-vm/Cargo.toml](crates/openshell-driver-vm/Cargo.toml)
- [crates/openshell-driver-vm/README.md](crates/openshell-driver-vm/README.md)
- [crates/openshell-driver-vm/build.rs](crates/openshell-driver-vm/build.rs)
- [crates/openshell-driver-vm/runtime/README.md](crates/openshell-driver-vm/runtime/README.md)
- [crates/openshell-driver-vm/runtime/kernel/openshell.kconfig](crates/openshell-driver-vm/runtime/kernel/openshell.kconfig)
- [crates/openshell-driver-vm/runtime/pins.env](crates/openshell-driver-vm/runtime/pins.env)
- [crates/openshell-driver-vm/scripts/openshell-vm-sandbox-init.sh](crates/openshell-driver-vm/scripts/openshell-vm-sandbox-init.sh)
- [crates/openshell-driver-vm/src/driver.rs](crates/openshell-driver-vm/src/driver.rs)
- [crates/openshell-driver-vm/src/ffi.rs](crates/openshell-driver-vm/src/ffi.rs)
- [crates/openshell-driver-vm/src/lib.rs](crates/openshell-driver-vm/src/lib.rs)
- [crates/openshell-driver-vm/src/main.rs](crates/openshell-driver-vm/src/main.rs)
- [crates/openshell-driver-vm/src/rootfs.rs](crates/openshell-driver-vm/src/rootfs.rs)
- [crates/openshell-driver-vm/src/runtime.rs](crates/openshell-driver-vm/src/runtime.rs)
- [crates/openshell-gateway/src/vm.rs](crates/openshell-gateway/src/vm.rs)
- [nix/pkgs/vm-runtime.nix](nix/pkgs/vm-runtime.nix)
- [tasks/scripts/vm/_lib.sh](tasks/scripts/vm/_lib.sh)
- [tasks/scripts/vm/build-libkrun-macos.sh](tasks/scripts/vm/build-libkrun-macos.sh)
- [tasks/scripts/vm/build-libkrun.sh](tasks/scripts/vm/build-libkrun.sh)
- [tasks/scripts/vm/compress-vm-runtime.sh](tasks/scripts/vm/compress-vm-runtime.sh)
- [tasks/scripts/vm/download-kernel-runtime.sh](tasks/scripts/vm/download-kernel-runtime.sh)
- [tasks/scripts/vm/package-vm-runtime.sh](tasks/scripts/vm/package-vm-runtime.sh)

</details>



The OpenShell VM Runtime is a high-performance MicroVM execution layer designed to provide hardware-level isolation for AI agents. Built on `libkrun`, it supports macOS (via Apple Hypervisor.framework) and Linux (via KVM). The runtime is distributed as a self-contained system where the kernel, rootfs, and networking proxy are embedded directly into the binary [crates/openshell-driver-vm/README.md:1-6]().

## Architecture Overview

The VM system follows a "MicroVM-in-a-binary" philosophy. The `openshell-driver-vm` binary embeds a zstd-compressed runtime bundle consisting of `libkrun`, `libkrunfw` (kernel), `gvproxy`, and the `openshell-sandbox` supervisor [crates/openshell-driver-vm/README.md:12-14]().

### Component Interaction

The system operates across three distinct layers: the Host (macOS/Linux), the Guest VM (running the agent), and the Network Proxy.

**OpenShell VM Execution Flow**

```mermaid
graph TD
    subgraph "HostProcess"
        G["openshell-gateway<br/>(vm::spawn)"] -->|"gRPC over UDS<br/>compute-driver.sock"| D["openshell-driver-vm<br/>VmDriver"]
        D -->|"spawns"| GVP["gvproxy"]
    end

    subgraph "PerSandboxMicroVM"
        I["openshell-vm-sandbox-init.sh"] -->|"execs"| S["openshell-sandbox"]
    end

    D -->|"libkrun_start_enter"| I
    GVP -.->|"virtio-net"| Guest
    S -.->|"authenticated gRPC<br/>policy + relay"| G

    style G fill:none
    style D fill:none
    style GVP fill:none
    style I fill:none
    style S fill:none
```
Sources: [crates/openshell-driver-vm/README.md:9-28](), [crates/openshell-gateway/src/vm.rs:58-61]()

## Compute Driver (openshell-driver-vm)

The `openshell-driver-vm` is the specific implementation of the `ComputeDriver` gRPC interface for VM-based sandboxes. The OpenShell gateway spawns this driver as a subprocess and communicates with it over a Unix Domain Socket (UDS) [crates/openshell-driver-vm/README.md:12-14]().

### Configuration and Discovery
The driver handles sandbox lifecycle through the `ComputeDriver` trait implementation in `driver.rs` [crates/openshell-driver-vm/src/driver.rs:57-71](). It manages state, including per-sandbox overlay disks and image caches, in a configurable `state_dir` [crates/openshell-driver-vm/src/main.rs:130-133](). The gateway resolves the driver binary by searching `driver_dir`, conventional paths like `/usr/libexec/openshell`, or siblings of the gateway binary [crates/openshell-driver-vm/README.md:139]().

### VM Launch Configuration
The `VmLaunchConfig` struct defines the parameters for the MicroVM execution:
- **Resources**: Defaulting to 2 vCPUs and 2048 MiB RAM [crates/openshell-driver-vm/src/driver.rs:116-117]().
- **Storage**: Each sandbox boots from a cached immutable bootstrap `ext4` root disk plus a per-sandbox writable sparse overlay disk (default 4096 MiB) [crates/openshell-driver-vm/src/driver.rs:118]().
- **Backends**: Supports `VmBackend` configurations for standard execution and device passthrough [crates/openshell-driver-vm/src/runtime.rs:29]().

Sources: [crates/openshell-driver-vm/src/driver.rs:57-118](), [crates/openshell-driver-vm/src/main.rs:130-133](), [crates/openshell-driver-vm/src/lib.rs:49-52](), [crates/openshell-driver-vm/README.md:139]()

## Embedded Rootfs and Image Management

The driver implements a multi-stage rootfs preparation strategy to allow arbitrary OCI images to run within the VM environment.

### Layered Storage
1.  **Bootstrap Image**: An immutable `ext4` image containing the base OS and OpenShell runtime components [crates/openshell-driver-vm/README.md:15]().
2.  **Image Preparation**: If the requested sandbox image differs from the bootstrap, the driver extracts the OCI image using `umoci` inside a temporary bootstrap VM to create a read-only `ext4` image disk [crates/openshell-driver-vm/README.md:15](), [crates/openshell-driver-vm/src/rootfs.rs:175-177]().
3.  **Overlay**: A writable `ext4` overlay disk is mounted as the upper layer to persist changes [crates/openshell-driver-vm/README.md:15]().

### Guest Initialization
The `openshell-vm-sandbox-init.sh` script runs as PID 1. It is responsible for:
- Mounting essential filesystems (`/proc`, `/sys`, `/dev`, `/tmp`, `/run`) [crates/openshell-driver-vm/scripts/openshell-vm-sandbox-init.sh:28-34]().
- Configuring guest image rootfs via `umoci` if required [crates/openshell-driver-vm/scripts/openshell-vm-sandbox-init.sh:152-182]().
- Executing the `openshell-sandbox` supervisor [crates/openshell-driver-vm/scripts/openshell-vm-sandbox-init.sh:115-118]().

Sources: [crates/openshell-driver-vm/README.md:15](), [crates/openshell-driver-vm/src/rootfs.rs:175-177](), [crates/openshell-driver-vm/scripts/openshell-vm-sandbox-init.sh:28-34](), [crates/openshell-driver-vm/scripts/openshell-vm-sandbox-init.sh:115-118](), [crates/openshell-driver-vm/scripts/openshell-vm-sandbox-init.sh:152-182]()

## Kernel Configuration and Pins

The VM driver uses a custom Linux kernel configuration (`openshell.kconfig`) to enable necessary features for sandbox enforcement and networking. This configuration is applied during the `libkrunfw` build process [tasks/scripts/vm/build-libkrun.sh:36-37]().

Key kernel features enabled include:
-   `CONFIG_VIRTIO_NET`: For virtualized networking via `gvproxy`.
-   `CONFIG_VSOCK`: For `virtio-vsock` communication between host and guest.
-   `CONFIG_BRIDGE`, `CONFIG_BRIDGE_NETFILTER`: For network bridging and filtering.
-   `CONFIG_VFIO_PCI`: For GPU device passthrough.

Dependency versions for `umoci`, `libkrunfw`, and `libkrun` are pinned in `pins.env` to ensure reproducible builds [crates/openshell-driver-vm/runtime/pins.env:1-33](). These pins can be overridden by environment variables for development or testing purposes [crates/openshell-driver-vm/runtime/pins.env:9-11]().

Sources: [crates/openshell-driver-vm/runtime/pins.env:1-33](), [tasks/scripts/vm/build-libkrun.sh:36-37]()

## Networking via gvproxy

OpenShell utilizes `gvproxy` (from `gvisor-tap-vsock`) to provide a virtualized network stack with transparent host access.

- **Host Loopback**: `gvproxy` NAT-rewrites traffic to route guest requests to the host loopback interface.
- **DNS**: The driver uses internal domain resolution aliasing to map host services securely into the microVM namespace [crates/openshell-driver-vm/src/driver.rs:153-158]().
- **Isolation**: Traffic is routed through `gvproxy`, providing a layer of separation between the guest and the physical host network [crates/openshell-driver-vm/README.md:30]().

Sources: [crates/openshell-driver-vm/README.md:30]()

## VFIO and GPU Support

The VM driver supports experimental GPU passthrough on Linux using VFIO.

- **Requirements**: Requires host support for IOMMU and root privileges for device bind/unbind operations [crates/openshell-driver-vm/README.md:75-82]().
- **Implementation**: The driver uses `openshell-vfio` to manage Sysfs interactions [crates/openshell-driver-vm/src/lib.rs:33](). When enabled, the VM is launched with increased resource capabilities.

Sources: [crates/openshell-driver-vm/README.md:75-82](), [crates/openshell-driver-vm/src/lib.rs:33]()

## Platform Support and Security

### macOS Entitlements
On macOS, the `openshell-driver-vm` binary must be codesigned with specific entitlements to access the `Hypervisor.framework`, specifically `com.apple.security.hypervisor` [crates/openshell-driver-vm/README.md:130-134]().

### Connectivity Model
The in-guest supervisor opens an outbound gRPC connection back to the host gateway over `virtio-vsock`. All communication (such as SSH and `ExecSandbox`) is multiplexed over this established channel [crates/openshell-driver-vm/README.md:7-13]().

**Entity Mapping: VM Lifecycle**

```mermaid
sequenceDiagram
    participant G as "openshell-gateway"
    participant D as "openshell-driver-vm"
    participant V as "libkrun"
    participant I as "openshell-vm-sandbox-init.sh"
    participant S as "openshell-sandbox"

    G->>D: "CreateSandbox(CreateSandboxRequest)"
    D->>D: "prepare_sandbox_rootfs_from_image_root()"
    D->>V: "run_vm(VmLaunchConfig)"
    V->>I: "Boot (PID 1)"
    I->>I: "prepare_guest_image_rootfs()"
    I->>S: "exec openshell-sandbox"
    S->>G: "ConnectSupervisor (gRPC stream)"
```
Sources: [crates/openshell-driver-vm/src/driver.rs:57-71](), [crates/openshell-driver-vm/src/rootfs.rs:175-177](), [crates/openshell-driver-vm/scripts/openshell-vm-sandbox-init.sh:152-182](), [crates/openshell-driver-vm/README.md:7-15]()

---

# Page: Windows Native Support (MXC Driver)

# Windows Native Support (MXC Driver)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/build-openshell-mxc-windows/SKILL.md](.agents/skills/build-openshell-mxc-windows/SKILL.md)
- [.agents/skills/build-openshell-mxc-windows/reference.md](.agents/skills/build-openshell-mxc-windows/reference.md)
- [.github/workflows/windows-msvc.yml](.github/workflows/windows-msvc.yml)
- [crates/openshell-driver-mxc/README.md](crates/openshell-driver-mxc/README.md)
- [crates/openshell-driver-mxc/src/driver.rs](crates/openshell-driver-mxc/src/driver.rs)
- [tasks/scripts/windows-msvc.ps1](tasks/scripts/windows-msvc.ps1)

</details>



This page documents the `openshell-driver-mxc` compute driver, which provides native Windows 11 support for OpenShell sandboxes using Microsoft Execution Containers (MXC, also known as `wxc-exec`) [crates/openshell-driver-mxc/README.md:13-14](). It covers the driver's architecture, its use of AppContainer and IsolationSession backends, how OpenShell policies are mapped to MXC configurations, network policy enforcement via a host-side CONNECT proxy, the filesystem grant model, driver configuration, packaging, and the Windows MSVC build lane. A key distinction of this driver is that it operates without an in-sandbox supervisor, unlike its Linux counterparts [crates/openshell-driver-mxc/README.md:30-32]().

## Design Overview

The `openshell-driver-mxc` is an in-process `ComputeDriver` linked directly into `openshell-gateway` [crates/openshell-driver-mxc/README.md:23-25](). It reports runtime readiness (`driver_reports_runtime_readiness`), meaning the gateway does not expect a supervisor session to confirm sandbox health [crates/openshell-driver-mxc/README.md:25-27](). The driver directly launches and monitors the configured workload, eliminating the need for an in-sandbox supervisor or a `ConnectSupervisor` relay [crates/openshell-driver-mxc/README.md:29-32]().

The driver supports two primary backends for MXC (`MxcBackend`):
*   **`ProcessContainer`** (default): Uses a one-shot `AppContainer`. It enforces a genuine default-deny filesystem policy, where any write to an ungranted path is denied by the OS [crates/openshell-driver-mxc/src/driver.rs:46-50]().
*   **`IsolationSession`**: Provides a persistent, attachable session with a lifecycle of `provision` → `start` → `exec` → `stop` → `deprovision`. However, its filesystem policy is grant-only and does not support a default-deny model [crates/openshell-driver-mxc/src/driver.rs:37-45]().

The canonical `SandboxPolicy` is passed to the driver via `DriverSandboxSpec.policy` during sandbox creation [crates/openshell-driver-mxc/README.md:26-28]().

### Core Architecture and MXC Driver Integration

The MXC driver fits into the OpenShell core architecture as a `ComputeDriver`, handling the platform-specific aspects of sandbox provisioning and lifecycle management on Windows.

```mermaid
graph TD
    CLI["CLI"]
    GW["openshell-gateway"]
    CDRV["openshell-driver-mxc"]
    MXC_BACKEND["wxc-exec.exe"]
    WORKLOAD["Agent Workload"]

    CLI -- "gRPC" --> GW
    GW -- "gRPC / UDS" --> CDRV
    CDRV -- "Command Invocation" --> MXC_BACKEND
    MXC_BACKEND -- "OS Isolation" --> WORKLOAD

    subgraph CP ["Control Plane"]
        GW
        CDRV
    end

    subgraph DP ["Data Plane (Windows Host)"]
        MXC_BACKEND
        WORKLOAD
    end
```
**Diagram: MXC Driver in OpenShell Architecture**
Sources: [crates/openshell-driver-mxc/README.md:23-32](), [crates/openshell-driver-mxc/src/driver.rs:66-68]()

### Capability Matrix

The MXC driver supports a specific set of capabilities:

| Capability | MXC driver | Closing it requires |
|---|---|---|
| Filesystem policy | ✅ provision-time AppContainer shares | — |
| Governed egress | Available behind `egress_proxy` on `process_container` | Gateway event-bus wiring follow-on |
| Network policy | Split into MXC `network.proxy` + trimmed OpenShell policy on `process_container` | MXC feedback item M1 for persistent sessions |
| Network middleware | ❌ rejected before launch | Gateway middleware-registry injection |
| Process policy | ❌ host-side governance design; OS isolation only | Not pursued |
| Interactive exec/connect/forward | ❌ exec runs in-driver, no client attach | Gateway interactive-exec surgery |
| Bundled agent image | ❌ no OCI image; relies on Windows host install | — |
| Restart durability | ❌ in-memory registry; restart orphans live sessions | Follow-on |
| Concurrent sandboxes | ⚠️ isolation_session v1 is single-session | MXC backend feature |

Sources: [crates/openshell-driver-mxc/README.md:33-46]()

## Policy Mapping

The `openshell-driver-mxc` translates the OpenShell `SandboxPolicy` into MXC configuration fragments. This translation happens before any MXC registry entry is created or `wxc-exec` is invoked, ensuring that mapping failures prevent partial sandbox creation.

The `EmbeddedPolicyMapper` implements the `PolicyMapper` trait (`crates/openshell-driver-mxc/src/policy.rs`) [crates/openshell-driver-mxc/src/driver.rs:8](). It directly calls the embedded policy map module, normalizing filesystem paths to Windows format and rejecting sandbox creation if any `error`-severity policy loss occurs.

The `MappedConfig` struct contains:
*   `readwrite_paths`: Paths granted read-write access.
*   `readonly_paths`: Paths granted read-only access.
*   `trimmed_policy`: An optional `SandboxPolicy` for the host CONNECT proxy, used when governed egress is enabled.
*   `proxy_addr`: An optional loopback address for MXC to redirect sandbox egress to [crates/openshell-driver-mxc/src/driver.rs:143-145]()

### Network Policy Enforcement

Network policy enforcement is handled differently depending on whether a governed egress path is bound. When `egress_proxy` is enabled in `MxcComputeConfig` [crates/openshell-driver-mxc/src/driver.rs:78-84](), the driver allocates a unique ephemeral port per sandbox and starts a host CONNECT proxy (`openshell_supervisor_network::host::HostProxyHandle`) [crates/openshell-driver-mxc/src/driver.rs:145]().

```mermaid
graph TD
    A["SandboxPolicy"] --> B["EmbeddedPolicyMapper::map"]
    B --> C{"Egress Proxy Enabled?"}

    C -- "Yes (Pattern C)" --> D["mxc_config (Filesystem)"]
    C -- "Yes (Pattern C)" --> E["trimmed_policy (Network)"]
    D --> F["wxc-exec.exe"]
    E --> G["HostProxyHandle"]
    F -- "OS Isolation" --> H["Agent Workload"]
    G -- "Enforces L7/Network Policy" --> H

    C -- "No" --> I["Direct Mapping"]
    I --> J{"Check for Policy Loss"}
    J -- "Error Loss" --> K["Reject Creation"]
    J -- "Success" --> F
```
**Diagram: Policy Mapping and Network Enforcement Flow**
Sources: [crates/openshell-driver-mxc/src/driver.rs:78-84](), [crates/openshell-driver-mxc/src/driver.rs:143-145]()

## Driver Configuration

The MXC driver's host runtime settings are configured in the gateway's TOML file under `[openshell.drivers.mxc]` [crates/openshell-driver-mxc/README.md:52-70]().

```toml
[openshell.drivers.mxc]
wxc_exec_path = "C:\\path\\to\\wxc-exec.exe"
backend = "process_container"
default_configuration_id = "composable"
pc_least_privilege = false
pc_capabilities = []
egress_proxy = false
egress_proxy_addr = ""
debug = false
etw_audit = false
```
Sources: [crates/openshell-driver-mxc/src/driver.rs:61-92]()

The `MxcComputeConfig` struct defines these fields:
*   `wxc_exec_path`: Path to `wxc-exec.exe` [crates/openshell-driver-mxc/src/driver.rs:67]()
*   `backend`: Target `MxcBackend` (`isolation_session` or `process_container`) [crates/openshell-driver-mxc/src/driver.rs:69]()
*   `pc_least_privilege`: Request a Less-Privileged AppContainer for `process_container` [crates/openshell-driver-mxc/src/driver.rs:71]()
*   `pc_capabilities`: AppContainer capabilities to grant [crates/openshell-driver-mxc/src/driver.rs:73]()
*   `default_configuration_id`: MXC `configurationId` for isolation sessions (defaults to `"composable"`, avoids `"small"`) [crates/openshell-driver-mxc/src/driver.rs:74-76]()
*   `egress_proxy`: Enables Pattern-C governed egress [crates/openshell-driver-mxc/src/driver.rs:78-80]()
*   `egress_proxy_addr`: Loopback `IP:PORT` seed for egress redirection [crates/openshell-driver-mxc/src/driver.rs:82-84]()
*   `debug`: Enables `--debug` on `wxc-exec` [crates/openshell-driver-mxc/src/driver.rs:87]()
*   `etw_audit`: Enables the in-process ETW to OCSF audit consumer (Plane A) [crates/openshell-driver-mxc/src/driver.rs:89-92]()

Per-sandbox workload settings are supplied via `template.driver_config.mxc` or `--driver-config-json` [crates/openshell-driver-mxc/README.md:76-82]().

## Windows MSVC Build Lane and Packaging

Native Windows MSVC compilation and test validation are maintained via mise tasks and PowerShell wrappers [/.agents/skills/build-openshell-mxc-windows/SKILL.md:10-15]() located in `tasks/scripts/windows-msvc.ps1` [tasks/scripts/windows-msvc.ps1:1-17]() and driven by `.github/workflows/windows-msvc.yml` [/.github/workflows/windows-msvc.yml:1-22]().

The build pipeline builds deliverables including:
*   `openshell-gateway.exe` [/.agents/skills/build-openshell-mxc-windows/SKILL.md:25]()
*   `openshell.exe` [/.agents/skills/build-openshell-mxc-windows/SKILL.md:26]()
*   `openshell-supervisor.exe` [/.agents/skills/build-openshell-mxc-windows/SKILL.md:27]()
*   `openshell-windows-sandbox.exe` [/.agents/skills/build-openshell-mxc-windows/SKILL.md:28]()

Unsupported Windows runtime packages (such as Docker, Kubernetes, Podman, and VM drivers) are explicitly excluded from top-level workspace builds and lints via Cargo flags in `tasks/scripts/windows-msvc.ps1`:
```powershell
$UnsupportedDriverPackageExcludes = "--exclude openshell-driver-docker --exclude openshell-driver-kubernetes --exclude openshell-driver-kubernetes-secrets --exclude openshell-driver-podman --exclude openshell-driver-vault --exclude openshell-driver-vm --exclude openshell-sandbox --exclude openshell-vfio"
```
Sources: [tasks/scripts/windows-msvc.ps1:53-54](), [.agents/skills/build-openshell-mxc-windows/SKILL.md:71-75]()

Sources:
- [.github/workflows/windows-msvc.yml]()
- [.agents/skills/build-openshell-mxc-windows/SKILL.md]()
- [.agents/skills/build-openshell-mxc-windows/reference.md]()
- [crates/openshell-driver-mxc/src/driver.rs]()
- [tasks/scripts/windows-msvc.ps1]()
- [crates/openshell-driver-mxc/README.md]()

---

# Page: Credential Drivers

# Credential Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/provider_credentials.rs](crates/openshell-core/src/provider_credentials.rs)
- [crates/openshell-core/src/secrets.rs](crates/openshell-core/src/secrets.rs)
- [docs/how-it-works/providers/overview.mdx](docs/how-it-works/providers/overview.mdx)
- [docs/how-it-works/workspaces.mdx](docs/how-it-works/workspaces.mdx)
- [docs/kubernetes/workspaces.mdx](docs/kubernetes/workspaces.mdx)
- [e2e/policy-advisor/test.sh](e2e/policy-advisor/test.sh)
- [e2e/policy-advisor/wait-smoke.sh](e2e/policy-advisor/wait-smoke.sh)
- [e2e/python/test_sandbox_providers.py](e2e/python/test_sandbox_providers.py)
- [e2e/rust/tests/credential_drivers.rs](e2e/rust/tests/credential_drivers.rs)
- [e2e/rust/tests/driver_config_volume.rs](e2e/rust/tests/driver_config_volume.rs)
- [e2e/rust/tests/gpu/workloads.rs](e2e/rust/tests/gpu/workloads.rs)
- [e2e/rust/tests/provider_auto_create.rs](e2e/rust/tests/provider_auto_create.rs)
- [e2e/rust/tests/vm_overlay.rs](e2e/rust/tests/vm_overlay.rs)

</details>



## Purpose and Scope

This page documents the credential storage backends supported by OpenShell, collectively known as **credential drivers**. These drivers are responsible for the secure persistence and retrieval of sensitive data—such as API keys, OAuth tokens, and secrets—associated with providers. OpenShell supports three primary storage backends: an encrypted database credstore, Kubernetes Secrets, and HashiCorp Vault (or OpenBao). This document details their implementation architectures, data flows, runtime placeholder resolution via `openshell-core`, and comprehensive end-to-end (E2E) testing coverage including remote Unix Domain Socket (UDS) interactions.

Sources: [e2e/rust/tests/credential_drivers.rs:1-86](), [crates/openshell-core/src/provider_credentials.rs:1-42]()

## Overview of Credential Management and Snapshots

OpenShell manages credentials as first-class entities bound to providers and workspaces. When credentials are created or updated, they are delegated to the active credential driver backend rather than stored in plain text. At runtime, sandboxes never receive raw secrets directly; instead, the gateway injects supervisor-managed placeholders into the sandbox environment.

The runtime state is managed via `ProviderCredentialSnapshot` and `ProviderCredentialState` inside `crates/openshell-core/src/provider_credentials.rs`, which coordinate with `SecretResolver` in `crates/openshell-core/src/secrets.rs` to ensure secrets are resolved securely inside the supervisor process.

```mermaid
graph TD
    subgraph "Code Entity Space: openshell-core"
        A["ProviderCredentialState"] --> B["ProviderCredentialSnapshot"];
        A --> C["SecretResolver"];
        B --> D["ChildEnvironmentSnapshot"];
        C --> E["UnresolvedPlaceholderError"];
    end

    subgraph "Natural Language Space"
        F["Gateway Storage Driver"] --> A;
        A -- "Extracts Environment" --> G["Sandbox Environment Map"];
        G -- "Contains Placeholders" --> H["Supervisor Interception"];
        H -- "Resolves Raw Secrets" --> I["Workload Process"];
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
**Diagram: Runtime Credential State and Supervisor Resolution**
Sources: [crates/openshell-core/src/provider_credentials.rs:18-42](), [crates/openshell-core/src/secrets.rs:105-189]()

Sources: [crates/openshell-core/src/provider_credentials.rs:1-140](), [crates/openshell-core/src/secrets.rs:1-192]()

## Credential Driver Implementations

OpenShell provides modular drivers for different deployment targets:

### 1. Encrypted Database Credstore
The default driver stores encrypted credentials directly within OpenShell's persistence layer (managed via SQLite or PostgreSQL depending on the gateway configuration). Encryption keys are managed by the gateway runtime, making this ideal for standalone or non-Kubernetes deployments.

### 2. Kubernetes Secrets
When deployed in a Kubernetes cluster, OpenShell can utilize native Kubernetes Secrets as a backing store. 
* **Implementation Details:** When a provider is created, a deterministic secret name is calculated using `managed_kubernetes_secret_name`, which applies a SHA-256 hash over the provider's identity tuple (workspace, ID, provider name, and credential key) [e2e/rust/tests/credential_drivers.rs:53-70]().
* **Data Flow:** The gateway translates provider CRUD operations into Kubernetes API calls against the target namespace secrets. The sandbox receives placeholder strings, and the supervisor resolves them via gRPC calls to the gateway or local snapshot cache.

### 3. Vault / OpenBao
For enterprise environments utilizing HashiCorp Vault or OpenBao, OpenShell provides a dedicated Vault credential driver.
* **Implementation Details:** Similar to the Kubernetes driver, Vault paths are derived deterministically using `managed_vault_path`, ensuring isolation per provider identity and workspace [e2e/rust/tests/credential_drivers.rs:72-76]().
* **Data Flow:** The gateway interacts with the Vault API (or through helper execution wrappers like `bao` in test harnesses) to write, read, and delete secret payloads [e2e/rust/tests/credential_drivers.rs:118-145]().

Sources: [e2e/rust/tests/credential_drivers.rs:30-76](), [e2e/rust/tests/credential_drivers.rs:118-145]()

## Remote UDS Operation and Placeholder Resolution

Communication between components—such as the CLI interacting with the gateway or the sandbox supervisor fetching environment configurations—can operate over secure remote Unix Domain Sockets (UDS). 

Credential placeholders follow a rigid syntax defined in `crates/openshell-core/src/secrets.rs` using `PLACEHOLDER_PREFIX` (`openshell:resolve:env:`) [crates/openshell-core/src/secrets.rs:13-18](). The supervisor scans environment variables and HTTP headers using `contains_reserved_credential_marker` and `header_value_contains_reserved_credential_marker` to intercept and substitute actual secret values at runtime [crates/openshell-core/src/secrets.rs:52-72](). If a placeholder cannot be resolved or fails endpoint verification, an `UnresolvedPlaceholderError` is returned, enforcing fail-closed security [crates/openshell-core/src/secrets.rs:107-147]().

```mermaid
graph TD
    subgraph "Code Entity Space: Credential Resolution Flow"
        A["openshell_pb2.CreateProviderRequest"] --> B["ProviderCredentialState::from_environment"];
        B --> C["SecretResolver::from_provider_env_for_current_revision"];
        C --> D["contains_reserved_credential_marker"];
        D --> E["UnresolvedPlaceholderError::unavailable"];
    end

    subgraph "Natural Language Space"
        F["Client CLI"] --> G["Gateway Credential Store"];
        G --> H["Sandbox Supervisor"];
        H --> I["Child Process Execution"];
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
**Diagram: Credential Resolution and Error Handling Flow**
Sources: [crates/openshell-core/src/provider_credentials.rs:101-140](), [crates/openshell-core/src/secrets.rs:52-147]()

Sources: [crates/openshell-core/src/secrets.rs:1-192](), [crates/openshell-core/src/provider_credentials.rs:101-180]()

## End-to-End (E2E) Test Coverage

OpenShell maintains rigorous E2E test suites in `e2e/rust/tests/credential_drivers.rs` and Python suites in `e2e/python/test_sandbox_providers.py` to validate driver correctness, secure placeholder injection, and cleanup lifecycles.

### Credential Driver E2E Test Flow

```mermaid
graph TD
    subgraph "Code Entity Space: Test Harness"
        A["openshell_cmd"] --> B["run_cli"];
        B --> C["managed_kubernetes_secret_name"];
        B --> D["managed_vault_path"];
        C --> E["kubectl"];
        D --> F["bao"];
    end

    subgraph "Natural Language Space"
        G["Create Provider"] --> H["Store in Backend K8s/Vault"];
        H --> I["Create Sandbox with Provider"];
        I --> J["Verify Placeholder in Sandbox Env"];
        J --> K["Delete Provider & Cleanup Backend"];
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
**Diagram: Credential Driver E2E Verification Workflow**
Sources: [e2e/rust/tests/credential_drivers.rs:10-145](), [e2e/rust/tests/credential_drivers.rs:200-411]()

Sources: [e2e/rust/tests/credential_drivers.rs:1-412](), [e2e/python/test_sandbox_providers.py:1-120]()

## Code Entities and Their Roles

The following table maps the conceptual components of credential drivers to their corresponding code entities in the codebase.

| Concept | Code Entity | Role |
| :------ | :---------- | :--- |
| **Provider Credential State** | `crates/openshell-core/src/provider_credentials.rs` | Defines `ProviderCredentialState`, `ProviderCredentialSnapshot`, and `ChildEnvironmentSnapshot` for runtime snapshot management. |
| **Secret Resolution & Markers** | `crates/openshell-core/src/secrets.rs` | Implements `SecretResolver`, placeholder detection (`PLACEHOLDER_PREFIX`), and fail-closed error types (`UnresolvedPlaceholderError`). |
| **Kubernetes Secret Naming** | `managed_kubernetes_secret_name` [e2e/rust/tests/credential_drivers.rs:68-70]() | Computes deterministic SHA-256-based secret names for the Kubernetes Secrets driver. |
| **Vault Path Generation** | `managed_vault_path` [e2e/rust/tests/credential_drivers.rs:72-76]() | Computes deterministic storage paths for the Vault/OpenBao driver. |
| **Provider Lifecycle Helpers** | `provider` [e2e/python/test_sandbox_providers.py:71-80]() | Context manager handling provider creation and cleanup during Python E2E test runs. |
| **Kubernetes / Vault CLI Harness** | `kubectl` [e2e/rust/tests/credential_drivers.rs:97-116](), `bao` [e2e/rust/tests/credential_drivers.rs:118-145]() | Executable wrappers used in Rust E2E tests to directly inspect cluster and Vault storage states. |

Sources: [crates/openshell-core/src/provider_credentials.rs:1-42](), [crates/openshell-core/src/secrets.rs:1-150](), [e2e/rust/tests/credential_drivers.rs:53-145](), [e2e/python/test_sandbox_providers.py:71-98]()

---

# Page: APIs, SDKs and Extensibility

# APIs, SDKs and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/main.rs](crates/openshell-cli/src/main.rs)
- [crates/openshell-cli/src/run.rs](crates/openshell-cli/src/run.rs)
- [crates/openshell-cli/tests/ensure_providers_integration.rs](crates/openshell-cli/tests/ensure_providers_integration.rs)
- [crates/openshell-cli/tests/mtls_integration.rs](crates/openshell-cli/tests/mtls_integration.rs)
- [crates/openshell-cli/tests/provider_commands_integration.rs](crates/openshell-cli/tests/provider_commands_integration.rs)
- [crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs](crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs)
- [crates/openshell-cli/tests/sandbox_name_fallback_integration.rs](crates/openshell-cli/tests/sandbox_name_fallback_integration.rs)
- [crates/openshell-server/src/grpc/mod.rs](crates/openshell-server/src/grpc/mod.rs)
- [crates/openshell-server/src/grpc/policy.rs](crates/openshell-server/src/grpc/policy.rs)
- [crates/openshell-server/src/grpc/provider.rs](crates/openshell-server/src/grpc/provider.rs)
- [crates/openshell-server/src/grpc/sandbox.rs](crates/openshell-server/src/grpc/sandbox.rs)
- [crates/openshell-server/src/storage_proto.rs](crates/openshell-server/src/storage_proto.rs)
- [crates/openshell-server/tests/common/mod.rs](crates/openshell-server/tests/common/mod.rs)
- [crates/openshell-server/tests/supervisor_relay_integration.rs](crates/openshell-server/tests/supervisor_relay_integration.rs)
- [docs/how-it-works/sandboxes/overview.mdx](docs/how-it-works/sandboxes/overview.mdx)
- [proto/openshell.proto](proto/openshell.proto)
- [sdk/go/proto/openshellv1/openshell.pb.go](sdk/go/proto/openshellv1/openshell.pb.go)
- [skills/openshell-cli/SKILL.md](skills/openshell-cli/SKILL.md)

</details>



This page provides a high-level overview of OpenShell's API surface, the available Software Development Kits (SDKs), and various extension points within the system. OpenShell is designed to be extensible, allowing users to integrate with existing systems and build custom functionalities. Detailed technical information for each topic is provided in dedicated child pages.

## gRPC API and Protobuf Definitions

OpenShell exposes its core functionalities through a gRPC API defined using Protocol Buffers (Protobuf) [proto/openshell.proto:1-14](). The Protobuf definitions serve as the canonical source of truth, specifying the `OpenShell` service, RPC methods, and data structures used for communication between clients and the gateway [proto/openshell.proto:23-29](). These definitions include core resource models like `Sandbox`, `Provider`, and `Policy`, alongside specialized extensions for compute drivers, supervisor middleware, and inference routing.

For details, see [gRPC API and Protobuf Definitions](#9.1).

### API Contract Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        PublicAPI["Public API Gateway"]
        DataModel["Core Data Structures"]
    end

    subgraph "Code Entity Space"
        ProtoService["service OpenShell"]
        ProtoFile["proto/openshell.proto"]
        DataModelProto["datamodel.proto"]
    end

    PublicAPI --> ProtoService
    ProtoService --> ProtoFile
    DataModel --> DataModelProto
    ProtoFile --> DataModelProto
```
Sources: [proto/openshell.proto:1-14](), [proto/openshell.proto:23-29]()

## Python, Go, TypeScript and Rust SDKs

Official SDKs are provided for Python, Go, TypeScript, and Rust to simplify interaction with the OpenShell gateway. These client libraries wrap the underlying gRPC APIs, managing connection state, authentication providers, and TLS configuration via structures like `TlsOptions` [crates/openshell-cli/src/run.rs:40-42](). They support execution streaming, command handling, and built-in conformance tests to guarantee cross-language compatibility.

For details, see [Python, Go, TypeScript and Rust SDKs](#9.2).

### SDK Client Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        LanguageClients["Language SDKs"]
        ClientAuth["TLS and Auth Handling"]
    end

    subgraph "Code Entity Space"
        GoProto["sdk/go/proto/openshellv1/openshell.pb.go"]
        CliRun["crates/openshell-cli/src/run.rs"]
        TlsOpts["crates/openshell-cli/src/tls.rs"]
    end

    LanguageClients --> GoProto
    ClientAuth --> CliRun
    ClientAuth --> TlsOpts
```
Sources: [sdk/go/proto/openshellv1/openshell.pb.go:10-13](), [crates/openshell-cli/src/run.rs:40-42]()

## Gateway Interceptors

Gateway interceptors provide a mechanism to customize and extend gateway behavior at the gRPC request level. Interceptors handle tasks such as validating incoming requests, injecting JWT extension tokens for authorization, enforcing binding policies, and sourcing provider profile catalogs. The `governance-interceptor` serves as a primary reference implementation for custom enforcement logic.

For details, see [Gateway Interceptors](#9.3).

Sources: [crates/openshell-server/src/grpc/mod.rs:1-18]()

## Supervisor Middleware

The supervisor middleware chain enables deep customization of sandbox runtime behaviors. Defined via extension kinds such as `EXTENSION_KIND_SUPERVISOR_MIDDLEWARE` [sdk/go/proto/openshellv1/openshell.pb.go:33-41](), the middleware protocol supports remote and built-in handlers. This extension point facilitates advanced features like custom header manipulation, WebSocket connection handling, and content inspection.

For details, see [Supervisor Middleware](#9.4).

Sources: [sdk/go/proto/openshellv1/openshell.pb.go:33-41]()

---

# Page: gRPC API and Protobuf Definitions

# gRPC API and Protobuf Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/main.rs](crates/openshell-cli/src/main.rs)
- [crates/openshell-cli/src/run.rs](crates/openshell-cli/src/run.rs)
- [crates/openshell-cli/tests/ensure_providers_integration.rs](crates/openshell-cli/tests/ensure_providers_integration.rs)
- [crates/openshell-cli/tests/mtls_integration.rs](crates/openshell-cli/tests/mtls_integration.rs)
- [crates/openshell-cli/tests/provider_commands_integration.rs](crates/openshell-cli/tests/provider_commands_integration.rs)
- [crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs](crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs)
- [crates/openshell-cli/tests/sandbox_name_fallback_integration.rs](crates/openshell-cli/tests/sandbox_name_fallback_integration.rs)
- [crates/openshell-core/build.rs](crates/openshell-core/build.rs)
- [crates/openshell-core/src/lib.rs](crates/openshell-core/src/lib.rs)
- [crates/openshell-driver-podman/src/grpc.rs](crates/openshell-driver-podman/src/grpc.rs)
- [crates/openshell-server/build.rs](crates/openshell-server/build.rs)
- [crates/openshell-server/src/grpc/mod.rs](crates/openshell-server/src/grpc/mod.rs)
- [crates/openshell-server/src/grpc/policy.rs](crates/openshell-server/src/grpc/policy.rs)
- [crates/openshell-server/src/grpc/provider.rs](crates/openshell-server/src/grpc/provider.rs)
- [crates/openshell-server/src/grpc/sandbox.rs](crates/openshell-server/src/grpc/sandbox.rs)
- [crates/openshell-server/src/storage_proto.rs](crates/openshell-server/src/storage_proto.rs)
- [crates/openshell-server/src/test_support.rs](crates/openshell-server/src/test_support.rs)
- [crates/openshell-server/tests/common/mod.rs](crates/openshell-server/tests/common/mod.rs)
- [crates/openshell-server/tests/supervisor_relay_integration.rs](crates/openshell-server/tests/supervisor_relay_integration.rs)
- [docs/how-it-works/sandboxes/overview.mdx](docs/how-it-works/sandboxes/overview.mdx)
- [proto/compute_driver.proto](proto/compute_driver.proto)
- [proto/openshell.proto](proto/openshell.proto)
- [sdk/go/proto/openshellv1/openshell.pb.go](sdk/go/proto/openshellv1/openshell.pb.go)
- [skills/openshell-cli/SKILL.md](skills/openshell-cli/SKILL.md)

</details>



The gRPC API defines the bidirectional communication protocol between the OpenShell gateway (`openshell-server`), sandbox supervisors (`openshell-sandbox`), and compute drivers (`openshell-driver-podman`, Kubernetes drivers, etc.). The API enables sandboxes to fetch policies (`GetSandboxConfig`), report status (`ReportPolicyStatus`), and stream logs (`PushSandboxLogs`) to the gateway for centralized management. It also provides the control plane interface for the CLI (`openshell-cli`) and TUI to manage the sandbox lifecycle and orchestrate compute resources.

For details on the declarative policy schema transmitted over this API, see [Policy Language and Schema](#7.1). For details on live updates and failure modes, see [Static vs Dynamic Policies and Live Updates](#7.2).

---

## Service Architecture and Topology

The gRPC communication follows a hub-and-spoke model where the gateway (`openshell-server`) acts as the central control plane managing persistent mTLS-authenticated connections from sandbox supervisors, while utilizing a separate internal driver API (`ComputeDriver`) to communicate with container or VM runtimes.

**Diagram: gRPC Service Topology and Code Entities**

```mermaid
graph TB
    subgraph "GatewayCluster [crates/openshell-server]"
        GW_SERVICE["OpenShellService (openshell.v1.OpenShell)"]
        STATE["ServerState"]
        POLICY_STORE[("Store (SQLite/Postgres)")]
    end
    
    subgraph "ComputeDriver [crates/openshell-driver-podman]"
        DRV_SERVICE["ComputeDriverService (openshell.compute.v1.ComputeDriver)"]
    end

    subgraph "SandboxPod [openshell-sandbox]"
        SB_CLIENT["OpenShellClient (Tonic)"]
        SB_LOG["LogPushLayer"]
    end

    subgraph "CLITUI [crates/openshell-cli]"
        CLI_REQ["OpenShellClient"]
    end
    
    SB_CLIENT -->|"GetSandboxConfig"| GW_SERVICE
    SB_CLIENT -->|"ReportPolicyStatus"| GW_SERVICE
    SB_LOG -->|"PushSandboxLogs"| GW_SERVICE
    
    CLI_REQ -->|"CreateSandbox"| GW_SERVICE
    CLI_REQ -->|"ExecSandbox"| GW_SERVICE
    
    GW_SERVICE -->|"CreateSandbox"| DRV_SERVICE
    DRV_SERVICE -->|"WatchSandboxes"| GW_SERVICE
    
    GW_SERVICE --> STATE
    STATE --> POLICY_STORE
```

Sources: [proto/openshell.proto:15-23](), [proto/compute_driver.proto:18-43](), [crates/openshell-server/src/grpc/mod.rs:20-71](), [crates/openshell-cli/src/run.rs:47-64]()

---

## Core RPC Methods

The `OpenShell` service defines several categories of RPCs: policy management, sandbox/provider CRUD, observability, and interactive relay.

**Diagram: RPC Method Categories and Handlers**

```mermaid
graph LR
    subgraph "PolicyConfig [grpc/policy.rs]"
        GET_SB_CFG["GetSandboxConfig"]
        REPORT_STATUS["ReportPolicyStatus"]
        UPDATE_CFG["UpdateConfig"]
        LIST_POLICIES["ListSandboxPolicies"]
    end
    
    subgraph "SandboxOps [grpc/sandbox.rs]"
        CREATE_SB["CreateSandbox"]
        EXEC_SB["ExecSandbox"]
        DELETE_SB["DeleteSandbox"]
        SSH_SESS["CreateSshSession"]
    end
    
    subgraph "ProviderOps [grpc/provider.rs]"
        CREATE_PROV["CreateProvider"]
        GET_ENV["GetSandboxProviderEnvironment"]
        ATTACH_PROV["AttachSandboxProvider"]
    end
    
    subgraph "Observability [grpc/sandbox.rs]"
        PUSH_LOGS["PushSandboxLogs"]
        WATCH_SB["WatchSandbox"]
    end

    CREATE_SB --> GW_ROUTER["OpenShellServer"]
    EXEC_SB --> GW_ROUTER
    GET_SB_CFG --> GW_ROUTER
    PUSH_LOGS --> GW_ROUTER
```

Sources: [proto/openshell.proto:24-332](), [crates/openshell-server/src/grpc/mod.rs:20-71](), [crates/openshell-server/src/grpc/sandbox.rs:28-46](), [crates/openshell-server/src/grpc/policy.rs:56-76]()

---

## Protobuf Definitions Layout (`proto/`)

The OpenShell project uses Protocol Buffers (Protobuf) for defining its gRPC services and message structures under the `proto/` directory:

- `proto/openshell.proto`: Defines the main `OpenShell` gRPC service and public API resource model (`Sandbox`, `SandboxSpec`, etc.) [proto/openshell.proto:15-23]().
- `proto/sandbox.proto`: Defines configuration, status, and event payloads referenced by `openshell.proto`.
- `proto/compute_driver.proto`: Defines the `ComputeDriver` service for orchestrating compute backends (Docker, Podman, Kubernetes, VM runtime) [proto/compute_driver.proto:18-43]().
- `proto/supervisor_middleware.proto`: Protocol definitions for supervisor network middleware extension points.
- `proto/inference.proto`: Defines inference routing and transparent interception services [proto/openshell.proto:239-247]().
- `proto/datamodel.proto`: Common data models such as `ObjectMeta` and `WorkspaceSelector` [proto/datamodel.proto:12-29]().

Sources: [proto/openshell.proto:8-13](), [proto/compute_driver.proto:18-43](), [proto/datamodel.proto:12-29]()

---

## Authorization Metadata & Interceptors

All RPCs in `openshell.proto` carry `(openshell.options.v1.authorization)` annotations specifying required authentication modes, scopes, and roles. The gateway authorization interceptor validates these against the extracted principal.

**Diagram: Authorization Metadata Flow**

```mermaid
sequenceDiagram
    participant CLI as "openshell-cli"
    participant GW as "OpenShellServer"
    participant AuthZ as "WorkspaceAuthz"
    participant Store as "Store"

    CLI->>GW: gRPC Request (e.g. CreateSandbox)
    GW->>AuthZ: authorize_sandbox_workspace()
    AuthZ->>Store: Lookup Principal Roles & Scopes
    Store-->>AuthZ: Principal (roles: user, scopes: sandbox:write)
    AuthZ->>AuthZ: Verify authorization options annotation
    alt Authorized
        AuthZ-->>GW: OK
        GW->>GW: Execute Handler
    else Denied
        AuthZ-->>CLI: Status::PERMISSION_DENIED
    end
```

Sources: [proto/openshell.proto:26-54](), [crates/openshell-server/src/grpc/sandbox.rs:14-17](), [crates/openshell-server/src/grpc/auth_rpc.rs:1]()

---

## Compatibility Checks

Protobuf backward and forward compatibility is enforced via validation scripts in the CI pipeline. The `check_proto_compatibility.py` script ensures that protocol changes do not break deployed binaries or mixed-version gateway/supervisor deployments. Additionally, `FILE_DESCRIPTOR_SET` is compiled into `openshell-core` for runtime reflection and schema verification tests [crates/openshell-core/src/lib.rs:103-108]().

Sources: [crates/openshell-core/src/lib.rs:103-108](), [tasks/scripts/check_proto_compatibility.py]()

---

## Key Policy and Sandbox RPC Workflows

### GetSandboxConfig
Fetched periodically by sandbox supervisors to detect policy updates [crates/openshell-server/src/grpc/policy.rs:56-64](). Returns the complete `SandboxPolicy`, revision, and SHA-256 policy hash.

### UpdateConfig
Updates settings or policy at sandbox or global scope [crates/openshell-server/src/grpc/policy.rs:72]().

### ReportPolicyStatus
Reports the result of a policy load attempt (`LOADED` or `FAILED`) from the sandbox to the gateway [crates/openshell-server/src/grpc/policy.rs:69]().

Sources: [proto/openshell.proto:274-296](), [crates/openshell-server/src/grpc/policy.rs:56-73]()

---

Sources: [proto/openshell.proto:15-332](), [proto/compute_driver.proto:18-43](), [crates/openshell-core/src/lib.rs:103-108](), [crates/openshell-server/src/grpc/mod.rs:20-71](), [crates/openshell-server/src/grpc/sandbox.rs:28-46](), [crates/openshell-server/src/grpc/policy.rs:56-76](), [crates/openshell-cli/src/run.rs:47-64]()

---

# Page: Python, Go, TypeScript and Rust SDKs

# Python, Go, TypeScript and Rust SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/Cargo.toml](crates/openshell-cli/Cargo.toml)
- [crates/openshell-cli/src/completers.rs](crates/openshell-cli/src/completers.rs)
- [crates/openshell-cli/src/tls.rs](crates/openshell-cli/src/tls.rs)
- [crates/openshell-core/src/replica_routing.rs](crates/openshell-core/src/replica_routing.rs)
- [crates/openshell-sdk/README.md](crates/openshell-sdk/README.md)
- [crates/openshell-sdk/src/client.rs](crates/openshell-sdk/src/client.rs)
- [crates/openshell-sdk/src/config.rs](crates/openshell-sdk/src/config.rs)
- [crates/openshell-sdk/src/lib.rs](crates/openshell-sdk/src/lib.rs)
- [crates/openshell-sdk/src/routing.rs](crates/openshell-sdk/src/routing.rs)
- [crates/openshell-sdk/src/transport.rs](crates/openshell-sdk/src/transport.rs)
- [crates/openshell-sdk/src/types.rs](crates/openshell-sdk/src/types.rs)
- [crates/openshell-sdk/tests/client_mock.rs](crates/openshell-sdk/tests/client_mock.rs)
- [docs/sdk/python.mdx](docs/sdk/python.mdx)
- [docs/sdk/typescript.mdx](docs/sdk/typescript.mdx)
- [e2e/mcp-conformance/host-bridge.py](e2e/mcp-conformance/host-bridge.py)
- [pyproject.toml](pyproject.toml)
- [python/generate_python_proto_test.py](python/generate_python_proto_test.py)
- [python/grpc_transport_test.py](python/grpc_transport_test.py)
- [python/grpc_typing_test.py](python/grpc_typing_test.py)
- [python/openshell/__init__.py](python/openshell/__init__.py)
- [python/openshell/sandbox.py](python/openshell/sandbox.py)
- [python/openshell/sandbox_test.py](python/openshell/sandbox_test.py)
- [python/wheel_verifier_test.py](python/wheel_verifier_test.py)
- [sdk/go/openshell/v1/exec_client.go](sdk/go/openshell/v1/exec_client.go)
- [sdk/go/openshell/v1/exec_client_test.go](sdk/go/openshell/v1/exec_client_test.go)
- [sdk/go/openshell/v1/routing.go](sdk/go/openshell/v1/routing.go)
- [sdk/go/openshell/v1/routing_test.go](sdk/go/openshell/v1/routing_test.go)
- [sdk/go/openshell/v1/sandbox_client.go](sdk/go/openshell/v1/sandbox_client.go)
- [sdk/go/openshell/v1/sandbox_client_test.go](sdk/go/openshell/v1/sandbox_client_test.go)
- [sdk/go/openshell/v1/ssh_client.go](sdk/go/openshell/v1/ssh_client.go)
- [sdk/go/openshell/v1/tcp_client.go](sdk/go/openshell/v1/tcp_client.go)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/buf.gen.yaml](sdk/typescript/buf.gen.yaml)
- [sdk/typescript/src/client.test.ts](sdk/typescript/src/client.test.ts)
- [sdk/typescript/src/client.ts](sdk/typescript/src/client.ts)
- [sdk/typescript/src/errors.test.ts](sdk/typescript/src/errors.test.ts)
- [sdk/typescript/src/errors.ts](sdk/typescript/src/errors.ts)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [tasks/scripts/generate_python_proto.py](tasks/scripts/generate_python_proto.py)
- [tasks/scripts/verify-python-wheel.py](tasks/scripts/verify-python-wheel.py)
- [uv.lock](uv.lock)

</details>



OpenShell provides native SDKs for Python (`python/openshell`), Go (`sdk/go`), TypeScript (`sdk/typescript`), and Rust (`crates/openshell-sdk`) to facilitate programmatic sandbox management and secure code execution [pyproject.toml:9-11](), [crates/openshell-sdk/README.md:1-5](), [sdk/typescript/src/client.ts:4-12](). These SDKs abstract gRPC communication over Protocol Buffers, manage authentication via mutual TLS (mTLS) or OIDC bearer token injection, and provide language-specific conveniences (such as Python function serialization via `cloudpickle` and TypeScript asynchronous streaming).

---

## Python SDK (`python/openshell`)

The Python SDK is packaged as `openshell` [pyproject.toml:9-10]() and requires Python >=3.11 [pyproject.toml:15](). It interacts with the OpenShell Gateway via `grpcio` and `googleapis-common-protos` [pyproject.toml:16-22]().

### SandboxClient and SandboxSession

The primary entry point is `SandboxClient`, which manages the gRPC channel connection and delegates operations to scoped service clients [python/openshell/sandbox.py:200-274](). A `SandboxSession` binds a `SandboxClient` to a specific sandbox identifier, offering shell execution and custom Python function invocation [python/openshell/sandbox.py:513-560]().

- **`SandboxClient.__init__`**: Initializes an underlying gRPC channel with optional `TlsConfig` and `_BearerAuthInterceptor` [python/openshell/sandbox.py:142-195]().
- **`SandboxSession.exec()`**: Executes a raw command string or array inside the sandbox, streaming `stdout` and `stderr` through `ExecSandboxRequest` [python/openshell/sandbox.py:520-538]().
- **`SandboxSession.exec_python()`**: Serializes a local Python callable and its arguments using `cloudpickle`, passing them via the environment variable `OPENSHELL_PYFUNC_B64` to execute via `_SANDBOX_PYTHON_BIN` inside the remote container [python/openshell/sandbox.py:540-560](), [python/openshell/sandbox_test.py:24-26]().

### Data Flow: Python Function Execution

```mermaid
sequenceDiagram
    participant App as "UserApplication"
    participant SDK as "SandboxSession.exec_python"
    participant GW as "Gateway (OpenShellService)"
    participant SB as "SandboxSupervisor"

    App->>SDK: "exec_python(my_func, args=(1, 2))"
    Note over SDK: "Serialize my_func and args with cloudpickle"
    SDK->>GW: "ExecSandboxRequest(command=['python', '-c', ...], env={'OPENSHELL_PYFUNC_B64': '...'})"
    GW->>SB: "Forward RPC via ComputeDriver"
    Note over SB: "Spawn python process using _SANDBOX_PYTHON_BIN"
    SB->>SB: "Read OPENSHELL_PYFUNC_B64, unpickle and invoke callable"
    SB-->>GW: "Stream SandboxStreamEvent (stdout/stderr/exit)"
    GW-->>SDK: "Stream chunks"
    SDK-->>App: "ExecResult(exit_code, stdout, stderr)"
```

Sources: [pyproject.toml:16-21](), [python/openshell/sandbox.py:142-560](), [python/openshell/sandbox_test.py:24-26]()

---

## Go SDK (`sdk/go`)

The Go SDK (`sdk/go/openshell/v1`) provides idiomatic gRPC client bindings mirroring Kubernetes client patterns (`k8s.io/client-go`) [sdk/go/openshell/v1/sandbox_client.go:1-30]().

### AuthProvider and Credential Injection

The SDK uses an `AuthProvider` interface to inject credentials into every outgoing RPC without manual header manipulation:
- **`StaticToken`**: Injects a fixed `Authorization: Bearer <token>` header [sdk/go/openshell/v1/routing.go:20-45]().
- **`RefreshableToken`**: Wraps an `oauth2.TokenSource` to provide automatic token caching, proactive skew checking, and single-flight refresh coordination.
- **Owner Routing**: Operations like `Exec` inject the `x-openshell-replica` routing header populated from an internal `OwnerCache` to optimize multi-replica gateway deployments [sdk/go/openshell/v1/routing.go:50-95]().

Sources: [sdk/go/openshell/v1/sandbox_client.go:1-50](), [sdk/go/openshell/v1/routing.go:1-95]()

---

## TypeScript SDK (`sdk/typescript`)

The TypeScript SDK (`@nvidia/openshell-sdk`) runs on Node.js and modern browser environments, built on top of `@connectrpc/connect` and protobuf-generated stubs (`src/gen/`) [sdk/typescript/src/client.ts:4-45]().

### Architecture and Methods

`OpenShellClient` composes specialized resource clients (`SandboxClient`, `SandboxTemplateClient`, and `ProviderClient`) mirroring the CLI noun-verb model [sdk/typescript/src/client.ts:4-12](), [sdk/typescript/src/providers.ts:1-25]().

- **`OpenShellClient.connect()`**: Initializes the Connect transport with specified TLS or bearer configuration [sdk/typescript/src/transport.ts:1-50]().
- **`SandboxClient.execStream()`**: Returns an async iterable stream draining `ExecSandboxOutput` events [sdk/typescript/src/client.ts:560-579]().
- **`SandboxClient.execInteractive()`**: Sets up bidirectional pseudo-terminal streaming sessions [sdk/typescript/src/client.ts:581-600]().
- **`SandboxClient.portForward()`**: Establishes local TCP port forwarding tunnels to sandbox endpoints [sdk/typescript/src/client.ts:602-648]().

Sources: [sdk/typescript/src/client.ts:4-648](), [sdk/typescript/src/transport.ts:1-50]()

---

## Rust SDK (`crates/openshell-sdk`)

The Rust SDK (`openshell-sdk`) is the shared async core powering the CLI (`openshell-cli`), TUI (`openshell-tui`), and cross-language wrappers [crates/openshell-sdk/README.md:1-10]().

### Core Client Design

`OpenShellClient` is cheaply clonable, multiplexing requests over a shared HTTP/2 tonic [`Channel`] [crates/openshell-sdk/src/client.rs:36-50](). It exposes two distinct layers:
1. **Curated Surface**: High-level methods for sandbox CRUD, reusable template management, readiness waits (`wait_ready`), deletion waits (`wait_deleted`), and non-streaming execution (`exec`) [crates/openshell-sdk/src/client.rs:100-160]().
2. **Raw gRPC Surface**: Direct access via `raw_grpc()` and `raw_sandbox_updates()` for providers, policies, settings, logs, SSH, and port forwarding [crates/openshell-sdk/src/client.rs:105-140]().

### Conformance Tests

Comprehensive conformance tests (`crates/openshell-sdk/tests/client_mock.rs`) validate the SDK against an in-process mock gateway implementing `OpenShellServer` [crates/openshell-sdk/tests/client_mock.rs:4-30](). The mock captures fixture state and handles scripted event sequences, verifying edge cases such as token expiration, replica routing headers, and stream cancellation [crates/openshell-sdk/tests/client_mock.rs:47-110]().

Sources: [crates/openshell-sdk/README.md:1-56](), [crates/openshell-sdk/src/client.rs:36-160](), [crates/openshell-sdk/tests/client_mock.rs:4-110]()

---

## Security, TLS Configuration & Authentication Providers

All four SDKs support mutual TLS (mTLS) client certificates, custom Certificate Authority (CA) bundles, and OIDC bearer token injection.

### TLS Trust Profiles
- **System Roots**: Defaulting to `TlsConfig()` / empty TLS options uses the host operating system trust store [python/openshell/sandbox.py:142-156](), [crates/openshell-cli/src/tls.rs:21-48]().
- **Custom CA & mTLS**: Callers specify `ca_path`, `cert_path`, and `key_path` (enforcing that client cert and key are provided together) [python/openshell/sandbox.py:159-162](), [crates/openshell-cli/src/tls.rs:100-184]().

### Bearer Token Rotation
- **Python**: `_BearerAuthInterceptor` evaluates a `token_provider` callback dynamically on every gRPC call [python/openshell/sandbox.py:174-195]().
- **Rust**: `EdgeAuthInterceptor` reads from a thread-safe `BearerSlot` updated by a background `TokenSource` [crates/openshell-sdk/src/client.rs:41-48]().

### SDK Code Entity Mapping

```mermaid
classDiagram
    class OpenShellClient {
        +channel: Channel
        +interceptor: EdgeAuthInterceptor
        +token_source: Option<TokenSource>
        +connect(config: ClientConfig) Result
        +exec(name: &str, options: ExecOptions) Result
    }
    class SandboxClient_Python {
        +_stub: openshell_pb2_grpc.OpenShellStub
        +exec_python(fn)
    }
    class SandboxClient_TS {
        +transport: Transport
        +execStream(name, options)
    }
    class AuthProvider_Go {
        +StaticToken(token)
        +RefreshableToken(tokenSource)
    }
    class ExecSandboxRequest {
        +sandbox_id: string
        +command: string[]
        +environment: map<string, string>
    }

    OpenShellClient --> ExecSandboxRequest : "Sends via tonic gRPC"
    SandboxClient_Python --> ExecSandboxRequest : "Serializes via cloudpickle"
    SandboxClient_TS --> ExecSandboxRequest : "Assembles Connect request"
    AuthProvider_Go --> ExecSandboxRequest : "Injects Authorization header"
```

Sources: [python/openshell/sandbox.py:142-195](), [crates/openshell-sdk/src/client.rs:36-50](), [sdk/typescript/src/client.ts:4-45](), [sdk/go/openshell/v1/sandbox_client.go:1-30]()

---

# Page: Gateway Interceptors

# Gateway Interceptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/grpc_client.rs](crates/openshell-core/src/grpc_client.rs)
- [crates/openshell-server/src/auth/audit.rs](crates/openshell-server/src/auth/audit.rs)
- [crates/openshell-server/src/auth/authenticator.rs](crates/openshell-server/src/auth/authenticator.rs)
- [crates/openshell-server/src/auth/guard.rs](crates/openshell-server/src/auth/guard.rs)
- [crates/openshell-server/src/auth/principal.rs](crates/openshell-server/src/auth/principal.rs)
- [crates/openshell-server/src/auth/sandbox_jwt.rs](crates/openshell-server/src/auth/sandbox_jwt.rs)
- [crates/openshell-server/src/auth/workspace_authz.rs](crates/openshell-server/src/auth/workspace_authz.rs)
- [crates/openshell-server/src/grpc/auth_rpc.rs](crates/openshell-server/src/grpc/auth_rpc.rs)
- [crates/openshell-server/src/grpc/service.rs](crates/openshell-server/src/grpc/service.rs)
- [crates/openshell-server/src/grpc/workspace.rs](crates/openshell-server/src/grpc/workspace.rs)
- [crates/openshell-server/src/multiplex.rs](crates/openshell-server/src/multiplex.rs)
- [crates/openshell-server/src/service_routing.rs](crates/openshell-server/src/service_routing.rs)

</details>



This page documents gateway-side gRPC interceptors in OpenShell: their configuration, JWT extension token verification, failure and binding policies, provider profile sourcing mechanisms, and the reference `governance-interceptor` implementation.

Sources: [docs/extensibility/gateway-interceptors.mdx:1-15](), [crates/openshell-server/src/multiplex.rs:27-28]()

## When to Use Gateway Interceptors

Gateway interceptors provide a mechanism to extend OpenShell's control plane with deployment-specific governance and business logic. They allow external gRPC services to modify or validate selected API writes before the gateway processes them, and to observe successful operations after they are committed. Typical use cases include:
*   Applying mandatory policies to newly created sandboxes.
*   Rejecting modifications to provider configurations or policies that violate organizational standards.
*   Enforcing tenant-specific quotas or resource naming conventions.
*   Observing committed operations for auditing or asset inventory.
*   Providing authoritative or composed catalogs of provider profiles.

Interceptors augment rather than replace the gateway's built-in persistence, authentication, authorization, policy safety checks, and driver validation. The gateway remains the system of record and executes its own validation passes after any interceptor modifications.

Sources: [docs/extensibility/gateway-interceptors.mdx:10-24]()

## How Interception Works

The gateway integrates interceptors into its request processing pipeline after authentication and before dispatching operations to core service handlers.

### Interceptor Execution Flow

```mermaid
graph TD
    ClientRequest["Client Request"] --> Authenticate["Authenticate (AuthenticatorChain)"];
    Authenticate --> DecodeSecrets["Decode and Omit Secrets"];
    DecodeSecrets --> ModifyOp["GatewayInterceptorRuntime::evaluate (modify_operation)"];
    ModifyOp -- "JSON Patches" --> ApplyPatches["Apply Patches to Request Body"];
    ApplyPatches --> ValidateSchema["Validate against Protobuf Schema"];
    ValidateSchema --> ValidatePhase["GatewayInterceptorRuntime::evaluate (validate)"];
    ValidatePhase -- "Allow/Deny" --> GatewayHandler["OpenShellService Handler"];
    GatewayHandler --> CommitOp["Store::put_if / Commit Operation"];
    CommitOp --> PostCommit["GatewayInterceptorRuntime::evaluate (post_commit)"];
    PostCommit -- "Log Annotations" --> SuccessfulResponse["Successful gRPC Response"];
    ValidatePhase -- "Deny" --> DeniedResponse["Denied gRPC Response"];
    ModifyOp -- "Deny" --> DeniedResponse;

    subgraph "Gateway Interceptor Runtime"
        ModifyOp; ValidatePhase; PostCommit;
    end
```
**Figure 1: Gateway Interceptor Processing Flow and Code Entities**

Sources: [crates/openshell-server/src/multiplex.rs:27-56](), [docs/extensibility/gateway-interceptors.mdx:28-44]()

The interception lifecycle involves three distinct phases:
*   `modify_operation`: Receives the proposed request payload and may return RFC 6902 JSON patches, allow, or deny the operation.
*   `validate`: Receives the modified request alongside optional current state to confirm or reject policy compliance.
*   `post_commit`: Purely observational; receives the successful gateway response and may attach log annotations.

Only explicitly allowlisted unary mutation RPCs are interceptable. The gateway converts operations to protobuf JSON representations for evaluation, applies patches atomically, validates against protobuf schemas, and reconverts to protobuf before passing to handlers.

Sources: [docs/extensibility/gateway-interceptors.mdx:32-44]()

## Implement an Interceptor Service

An interceptor service must implement the `openshell.gateway_interceptor.v1.GatewayInterceptor` gRPC service defined in protocol buffers (`proto/gateway_interceptor.proto`). The service exposes three primary RPC endpoints:
*   `Describe`: Declares service bindings, version compatibility, and supported capabilities.
*   `Evaluate`: Handles invocation across the `modify_operation`, `validate`, and `post_commit` phases.
*   `SnapshotProviderProfiles`: Optionally streams a catalog of dynamic provider profiles.

Sources: [docs/extensibility/gateway-interceptors.mdx:45-51]()

## Declare and Authorize Bindings

Interceptors declare their intended bindings within the `InterceptorManifest` returned by the `Describe` RPC. The gateway validates these declarations at startup against compiled protobuf descriptors and an explicit allowlist.

The `binding_policy` parameter dictates how manifest bindings interact with gateway configuration:
*   `dynamic`: Enables valid manifest bindings while allowing gateway configuration to narrow or disable them (compatibility default, emits a startup warning).
*   `allowlist`: Enables only operator-configured RPCs and phases; extra manifest bindings are ignored and logged.
*   `exact`: Requires configured RPCs and phases to match the manifest declarations precisely.

Sources: [docs/extensibility/gateway-interceptors.mdx:65-79]()

## Register an Interceptor Service

Interceptors are configured within the `gateway.toml` server configuration file under the gateway interceptors array.

```toml
[[openshell.gateway.interceptors]]
name               = "policy-governance"
grpc_endpoint      = "https://governance.example:18081"
tls_ca_cert_path   = "/path/to/governance-ca.pem"
audience           = "urn:example:governance"
order              = 10
failure_policy     = "fail_closed"
binding_policy     = "allowlist"
timeout            = "500ms"
max_response_bytes = 1048576
max_patches        = 32

[[openshell.gateway.interceptors.bindings]]
rpc    = "openshell.v1.OpenShell/CreateSandbox"
phases = ["modify_operation", "validate"]
```

The gateway supports `http://`, `https://`, and `unix://` transport endpoints. When JWT signing is enabled, network interceptors communicate over TLS with verified system trust roots or a custom `tls_ca_cert_path`.

Sources: [docs/extensibility/gateway-interceptors.mdx:77-99]()

## JWT Extension Tokens

When gateway JWT signing is active, the gateway mints a short-lived bearer token for each request sent to an interceptor service, proving the call originates from a trusted gateway instance.

The JWT contains the following standard claims:
*   `iss`: `openshell-gateway:<gateway_id>`
*   `aud`: The registration audience (defaults to `urn:openshell:extension:interceptor:<name>`).
*   `caller_kind`: `gateway`

Services verify these tokens using the gateway's public signing key or JWKS retrieved via `/.well-known/openid-configuration`.

Sources: [crates/openshell-server/src/auth/sandbox_jwt.rs:1-26](), [docs/extensibility/overview.mdx:110-123]()

## Failure Policies

The `failure_policy` configuration governs gateway behavior when an interceptor service encounters an error, timeout, or becomes unreachable:
*   `fail_closed`: (Default) Rejects the operation immediately, preventing unverified writes from bypassing governance checks.
*   `fail_open`: Proceeds with the operation without interception, prioritizing availability over strict governance.

Sources: [docs/extensibility/gateway-interceptors.mdx:100-105]()

## Provider Profile Sourcing

Gateway interceptors can dynamically supply provider profiles alongside the gateway's internal store.

### Provider Profile Sourcing Architecture

```mermaid
graph TD
    Gateway["Gateway Server"] --> ProfileSourceManager["ProviderProfileSources"];
    ProfileSourceManager --> UserSource["UserProviderProfileSource"];
    ProfileSourceManager --> InterceptorSource["GatewayInterceptorProfileSource"];
    UserSource --> GatewayStore["Store (Persistence Layer)"];
    InterceptorSource --> InterceptorGRPC["Interceptor SnapshotProviderProfiles RPC"];
    GatewayStore --> ScopedProfile["ScopedSnapshotProfile (Platform/Workspace)"];
    InterceptorGRPC --> InterceptorProfile["ScopedSnapshotProfile (Static)"];
    ScopedProfile --> CollectedSnapshot["CollectedProviderProfileSnapshot"];
    InterceptorProfile --> CollectedSnapshot;
    CollectedSnapshot --> EffectiveProfiles["Effective Provider Profiles"];

    subgraph "Gateway Control Plane"
        Gateway; ProfileSourceManager; UserSource; InterceptorSource; GatewayStore; CollectedSnapshot;
    end

    subgraph "External Interceptor Service"
        InterceptorGRPC;
    end
```
**Figure 2: Provider Profile Sourcing and Code Entity Mapping**

Sources: [crates/openshell-server/src/grpc/auth_rpc.rs:1-33](), [docs/extensibility/gateway-interceptors.mdx:107-125]()

The `GatewayInterceptorProfileSource` queries the interceptor's `SnapshotProviderProfiles` RPC, wrapping returned profiles into `ScopedSnapshotProfile` instances with static scope. These are aggregated alongside `UserProviderProfileSource` entries fetched from the persistent `Store`.

Sources: [docs/extensibility/gateway-interceptors.mdx:107-125]()

## Governance Interceptor Example

The `examples/governance-interceptor` directory provides a complete reference implementation demonstrating interceptor service logic, cryptographically signed policy validation, and dynamic provider profile distribution. It implements the `GatewayInterceptor` gRPC interface to inspect operations, enforce signing keys via `PolicySigner`, and dispatch phase handlers (`modify_operation`, `validate`, `post_commit`).

Sources: [docs/extensibility/gateway-interceptors.mdx:12-13](), [examples/governance-interceptor/src/main.rs:1-100]()

---

# Page: Supervisor Middleware

# Supervisor Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/middleware.rs](crates/openshell-core/src/middleware.rs)
- [crates/openshell-supervisor-middleware-builtins/Cargo.toml](crates/openshell-supervisor-middleware-builtins/Cargo.toml)
- [crates/openshell-supervisor-middleware-builtins/src/lib.rs](crates/openshell-supervisor-middleware-builtins/src/lib.rs)
- [crates/openshell-supervisor-middleware-builtins/src/regex.rs](crates/openshell-supervisor-middleware-builtins/src/regex.rs)
- [crates/openshell-supervisor-middleware/src/headers.rs](crates/openshell-supervisor-middleware/src/headers.rs)
- [crates/openshell-supervisor-middleware/src/lib.rs](crates/openshell-supervisor-middleware/src/lib.rs)
- [crates/openshell-supervisor-middleware/src/remote.rs](crates/openshell-supervisor-middleware/src/remote.rs)
- [crates/openshell-supervisor-middleware/src/response.rs](crates/openshell-supervisor-middleware/src/response.rs)
- [crates/openshell-supervisor-middleware/src/websocket.rs](crates/openshell-supervisor-middleware/src/websocket.rs)
- [crates/openshell-supervisor-network/src/l7/websocket.rs](crates/openshell-supervisor-network/src/l7/websocket.rs)
- [docs/extensibility/supervisor-middleware/configure.mdx](docs/extensibility/supervisor-middleware/configure.mdx)
- [examples/supervisor-middleware-content-guard/src/main.rs](examples/supervisor-middleware-content-guard/src/main.rs)
- [proto/supervisor_middleware.proto](proto/supervisor_middleware.proto)
- [skills/debug-openshell-cluster/references/supervisor-middleware.md](skills/debug-openshell-cluster/references/supervisor-middleware.md)
- [skills/generate-sandbox-policy/SKILL.md](skills/generate-sandbox-policy/SKILL.md)

</details>



This page details the supervisor middleware chain in OpenShell, covering its protocol, remote middleware integration, built-in middleware, and how it handles HTTP headers and WebSocket messages. It also includes an example of a content-guard middleware. The supervisor middleware provides a mechanism for inspecting, modifying, and enforcing policies on network traffic originating from sandboxes.

## Purpose and Scope

The supervisor middleware subsystem allows operators and developers to insert synchronous evaluation, inspection, and modification stages into sandbox outbound network paths (HTTP requests, HTTP responses, and WebSocket messages). This document covers the gRPC protocol contracts, remote client adapters, in-process built-ins, header safety rules, WebSocket session mechanics, and reference implementations.

Sources:
- [proto/supervisor_middleware.proto:1-35]()
- [crates/openshell-core/src/middleware.rs:34-68]()

## Middleware Protocol

The supervisor middleware operates over a gRPC protocol defined in `proto/supervisor_middleware.proto` [proto/supervisor_middleware.proto:1-722](). This protocol allows external services to act as middleware, inspecting and potentially modifying HTTP requests, HTTP responses, and WebSocket messages.

The core services are:
*   `SupervisorMiddleware`: Handles HTTP request evaluation and WebSocket session management [proto/supervisor_middleware.proto:15-35]().
*   `HttpResponsePreReturn`: Handles HTTP response evaluation [proto/supervisor_middleware.proto:44-51]().

Middleware services must implement the `Describe` RPC to provide a `MiddlewareManifest` [proto/supervisor_middleware.proto:17-17, 53-73](), which declares the middleware's name, version, and supported `MiddlewareBinding`s [proto/supervisor_middleware.proto:61-62, 75-91](). A `MiddlewareBinding` specifies the `SupervisorMiddlewareOperation` (e.g., `HttpRequest`, `WebSocketMessage`) and `SupervisorMiddlewarePhase` (e.g., `PreCredentials`, `PreReturn`) it supports, along with optional `max_payload_bytes` and `request_timeout` [proto/supervisor_middleware.proto:75-91]().

The `ValidateConfig` RPC allows the supervisor to validate a middleware's policy configuration [proto/supervisor_middleware.proto:19-20, 93-107]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MiddlewareProtocolDiscovery"] --> B["ValidatePolicyConfiguration"];
    end

    subgraph "CodeEntitySpace"
        C["SupervisorMiddleware"] --> D["Describe(MiddlewareDescribeRequest)"];
        C --> E["ValidateConfig(ValidateConfigRequest)"];
        C --> F["EvaluateHttpRequest(HttpRequestEvaluation)"];
        G["HttpResponsePreReturn"] --> H["Evaluate(HttpResponseEvent)"];
    end

    A --> C;
    B --> E;

    style C fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Protocol Mapping from Natural Language to Code Entities**

Sources:
- [proto/supervisor_middleware.proto:15-35]()
- [proto/supervisor_middleware.proto:44-51]()
- [proto/supervisor_middleware.proto:53-73]()
- [proto/supervisor_middleware.proto:75-91]()
- [proto/supervisor_middleware.proto:93-107]()

## Remote Middleware

Remote middleware services communicate with the supervisor via gRPC. The `crates/openshell-supervisor-middleware/src/remote.rs` module handles this communication, adapting the supervisor's internal `InProcessMiddleware` trait to the gRPC protocol.

The `RemoteMiddlewareService` struct [crates/openshell-supervisor-middleware/src/remote.rs:122-126]() is responsible for connecting to a remote middleware endpoint. It uses `connect_channel` [crates/openshell-supervisor-middleware/src/remote.rs:17-18, 140]() to establish a gRPC channel, optionally secured with TLS and bearer tokens.

The `GrpcMiddlewareService` [crates/openshell-supervisor-middleware/src/remote.rs:31-33]() wraps the `SupervisorMiddlewareEndpoint` trait, providing methods to `describe`, `validate_config`, `evaluate_http_request`, `open_websocket_session`, and `open_http_response_pre_return` [crates/openshell-supervisor-middleware/src/remote.rs:63-120](). These methods convert the supervisor's internal data structures into the protobuf messages required by the gRPC service.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["RemoteMiddlewareRegistration"] --> NL2["SecureChannelBootstrap"];
    end

    subgraph "CodeEntitySpace"
        CE1["GrpcMiddlewareService"] --> CE2["RemoteMiddlewareService"];
        CE2 --> CE3["SupervisorMiddlewareClient"];
        CE2 --> CE4["HttpResponsePreReturnClient"];
        CE3 --> CE5["connect_channel()"];
    end

    NL1 --> CE1;
    NL2 --> CE5;

    style CE1 fill:none,stroke:#333,stroke-width:2px
    style CE2 fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Remote Middleware Architecture and Code Mapping**

Sources:
- [crates/openshell-supervisor-middleware/src/remote.rs:31-33]()
- [crates/openshell-supervisor-middleware/src/remote.rs:63-120]()
- [crates/openshell-supervisor-middleware/src/remote.rs:122-126]()
- [crates/openshell-supervisor-middleware/src/remote.rs:140]()

## Built-in Middleware

OpenShell includes first-party built-in middleware implementations, located in `crates/openshell-supervisor-middleware-builtins`. These are in-process middleware services that execute directly without crossing a gRPC boundary, ensuring zero serialization overhead for platform-managed checks.

Built-ins conform to the `InProcessMiddleware` trait defined in `crates/openshell-core/src/middleware.rs` [crates/openshell-core/src/middleware.rs:38-68](). They handle requests via borrowed views (`HttpRequestView`) [crates/openshell-core/src/middleware.rs:75-84]() which avoid allocations during HTTP evaluation. An example built-in is the regex redactor (`openshell/regex`) [docs/extensibility/supervisor-middleware/configure.mdx:121-125](), which evaluates payloads against fixed redaction patterns.

Sources:
- [crates/openshell-core/src/middleware.rs:38-84]()
- [docs/extensibility/supervisor-middleware/configure.mdx:121-125]()

## HTTP Header and WebSocket Handling

### HTTP Header Mutations

Middleware can propose mutations to HTTP headers. The `crates/openshell-supervisor-middleware/src/headers.rs` module defines the logic for validating and applying these mutations.

The `apply` function [crates/openshell-supervisor-middleware/src/headers.rs:124-129]() takes the `HeaderAuthority` (Request, Response, ResponseTrailers), existing headers, connection-nominated headers, and a slice of `HeaderMutation` [crates/openshell-supervisor-middleware/src/headers.rs:7]() objects to produce a verified header list.

Several constraints are enforced to prevent malicious or unsafe header modifications:
*   **Count Limit**: A maximum of `MAX_HEADER_MUTATIONS` (64) mutations are allowed [crates/openshell-supervisor-middleware/src/headers.rs:11, 130-134]().
*   **Size Limit**: Total mutation bytes are capped at `MAX_HEADER_MUTATION_BYTES` (32 KiB) [crates/openshell-supervisor-middleware/src/headers.rs:12, 93-96]().
*   **Protected Headers**: Middleware cannot mutate protected headers (e.g., `Host`, `Content-Length`) [crates/openshell-supervisor-middleware/src/headers.rs:26, 71-74]().
*   **Hop-by-Hop Headers**: Hop-by-hop headers (e.g., `Connection`, `Keep-Alive`) cannot be mutated [crates/openshell-supervisor-middleware/src/headers.rs:27, 77-80]().
*   **Unsafe Values**: Header values containing unsafe characters are rejected [crates/openshell-supervisor-middleware/src/headers.rs:28, 83-86]().
*   **Credential Placeholders**: Middleware cannot inject credential placeholders into header values [crates/openshell-supervisor-middleware/src/headers.rs:29, 89-92]().

Sources:
- [crates/openshell-supervisor-middleware/src/headers.rs:7-29]()
- [crates/openshell-supervisor-middleware/src/headers.rs:71-96]()
- [crates/openshell-supervisor-middleware/src/headers.rs:124-134]()

### WebSocket Message Handling

The supervisor middleware can inspect and modify WebSocket messages. The `crates/openshell-supervisor-middleware/src/websocket.rs` module manages the lifecycle of WebSocket sessions and message processing streams.

A `WebSocketPreflightInput` [crates/openshell-supervisor-middleware/src/websocket.rs:39-51]() is sent to middleware to determine if a WebSocket upgrade should be allowed and how messages should be handled. The middleware responds with a `WebSocketPreflightDecision` [crates/openshell-supervisor-middleware/src/websocket.rs:17-18](), which can be `Inspect`, `Allow`, or `Deny`.

The `crates/openshell-supervisor-network/src/l7/websocket.rs` module implements the underlying WebSocket relay logic, including message assembly budgets (`WebSocketAssemblyBudget`) [crates/openshell-supervisor-network/src/l7/websocket.rs:45-48](), framing validation, and interaction with the middleware chain. Client-to-server text frames are parsed and subjected to policy, while server-to-client traffic bypasses inspection to protect response privacy [crates/openshell-supervisor-network/src/l7/websocket.rs:4-8]().

```mermaid
graph TD
    subgraph "WebSocketRelay"
        A["WebSocketUpgradeRequest"] --> B["WebSocketAssemblyBudget::reserve()"];
        B --> C["WebSocketPreflightInput"];
        C --> D["WebSocketSessionEventStream"];
    end

    subgraph "MiddlewareEvaluation"
        D --> E["WebSocketMessageAdmission"];
        E --> F["WebSocketMessageOutcome"];
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
```
**Diagram: WebSocket Relay and Middleware Flow**

Sources:
- [crates/openshell-supervisor-middleware/src/websocket.rs:14-22]()
- [crates/openshell-supervisor-middleware/src/websocket.rs:39-51]()
- [crates/openshell-supervisor-network/src/l7/websocket.rs:4-8]()
- [crates/openshell-supervisor-network/src/l7/websocket.rs:45-48]()

## Content Guard Example

The `examples/supervisor-middleware-content-guard` directory contains an example middleware service that acts as a content guard. This service demonstrates how to implement a remote middleware that inspects and optionally modifies HTTP request bodies and WebSocket messages.

The `ContentGuard` service [examples/supervisor-middleware-content-guard/src/main.rs:127]() can operate in two modes:
*   `Redact`: Replaces occurrences of configured terms with a designated replacement string [examples/supervisor-middleware-content-guard/src/main.rs:51-60]().
*   `Deny`: Blocks requests or messages containing configured terms [examples/supervisor-middleware-content-guard/src/main.rs:51-59]().

The `GuardConfig` struct parses the middleware's configuration, including the `mode`, `terms` to look for, and the `replacement` string [examples/supervisor-middleware-content-guard/src/main.rs:57-114]().

This example implements both `SupervisorMiddleware` and `HttpResponsePreReturn` gRPC services [examples/supervisor-middleware-content-guard/src/main.rs:10-15](), showcasing configuration validation, request body inspection, and WebSocket message parsing.

Sources:
- [examples/supervisor-middleware-content-guard/src/main.rs:10-15]()
- [examples/supervisor-middleware-content-guard/src/main.rs:51-60]()
- [examples/supervisor-middleware-content-guard/src/main.rs:57-114]()
- [examples/supervisor-middleware-content-guard/src/main.rs:127]()

---

# Page: Advanced Features and Examples

# Advanced Features and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/rust/tests/upload_create.rs](e2e/rust/tests/upload_create.rs)
- [examples/multi-agent-notepad/.gitignore](examples/multi-agent-notepad/.gitignore)
- [examples/multi-agent-notepad/README.md](examples/multi-agent-notepad/README.md)
- [examples/multi-agent-notepad/demo.sh](examples/multi-agent-notepad/demo.sh)
- [examples/multi-agent-notepad/policy.template.yaml](examples/multi-agent-notepad/policy.template.yaml)
- [examples/multi-agent-notepad/prompts/synthesis.md](examples/multi-agent-notepad/prompts/synthesis.md)
- [examples/multi-agent-notepad/prompts/worker.md](examples/multi-agent-notepad/prompts/worker.md)
- [examples/multi-agent-notepad/runner.sh](examples/multi-agent-notepad/runner.sh)

</details>



This page serves as a high-level overview of OpenShell's advanced capabilities, specialized runtime configurations, and the `examples/` catalog. These features extend basic sandbox creation and policy enforcement to support transparent LLM inference routing, bidirectional file synchronization, hardware acceleration, bring-your-own-container (BYOC) images, cloud provider integrations, and manifest-driven agent orchestrations.

For detailed technical documentation, refer to the child pages:
- [Inference Routing (inference.local)](#10.1)
- [File Sync, Port Forwarding and Services](#10.2)
- [GPU Support](#10.3)
- [Custom and Community Sandbox Images](#10.4)
- [Examples and Tutorials](#10.5)
- [Cloud Provider Integrations](#10.6)
- [Agent Launcher System (scripts/agents)](#10.7)

---

## Overview of Advanced Capabilities

OpenShell organizes its advanced runtime extensions into distinct subsystems that handle interception, state synchronization, hardware acceleration, and declarative provisioning.

Title: OpenShell Advanced Features Architecture
```mermaid
graph TD
    subgraph "Natural Language Space: User & Agents"
        User["UserOrAgentRequest"]
        Prompt["PromptAndTaskDefinition"]
    end

    subgraph "Code Entity Space: Gateway & Runtime"
        CLI["openshell CLI"] --> Gateway["openshell-gateway Server"]
        Gateway --> Router["openshell-router gRPC"]
        Gateway --> Driver["ComputeDriverInterface"]
    end

    subgraph "Advanced Subsystems"
        Router --> Inf["Inference Routing (inference.local)"]
        Driver --> GPU["GPU Acceleration (NVIDIA Container Toolkit/CDI)"]
        Driver --> Sync["File Sync & Tar-Over-SSH Upload/Download"]
        Gateway --> Prov["Provider Registry & Credentials (providers/)"]
        Gateway --> Ex["Examples Catalog (examples/)"]
    end

    User --> CLI
    Prompt --> Ex
```
Sources: [examples/multi-agent-notepad/demo.sh:141-156](), [e2e/rust/tests/upload_create.rs:24-50]()

---

## 10.1 Inference Routing (inference.local)

OpenShell provides transparent inference interception for LLM workloads. Sandboxed applications communicate with LLM providers using the internal hostname `inference.local`, avoiding direct exposure of API keys or authentication tokens inside the container filesystem.

For full implementation details, protocol detection, privacy routing, and credential injection, see [Inference Routing (inference.local)](#10.1).

Title: Inference Interception and Routing Flow
```mermaid
sequenceDiagram
    participant Agent as "SandboxProcess (/usr/bin/codex)"
    participant Supervisor as "openshell-supervisor (L7 Interceptor)"
    participant Router as "openshell-router (Backend Dispatch)"
    participant Provider as "ProviderStore (Credential Store)"

    Agent->>Supervisor: "HTTPS POST inference.local/v1/chat/completions"
    Supervisor->>Supervisor: "detect_inference_pattern()"
    Supervisor->>Router: "proxy_with_candidates(ResolvedRoute)"
    Router->>Provider: "resolve_credential_placeholder()"
    Provider-->>Router: "Inject API Token / SigV4"
    Router->>Remote: "Dispatch Upstream Request"
    Remote-->>Agent: "Streaming Response"
```
Sources: [examples/multi-agent-notepad/runner.sh:180-189]()

---

## 10.2 File Sync, Port Forwarding and Services

OpenShell provides robust mechanisms for managing sandbox files and network services, supporting bidirectional file movement, automatic workspace synchronization, and TCP port forwarding.

For complete documentation on tar-over-SSH workflows, `--sync` flags, and service exposure, see [File Sync, Port Forwarding and Services](#10.2).

Title: File Upload and Synchronization Mapping
```mermaid
graph LR
    subgraph "Host Environment"
        LocalDir["LocalPath (/project)"]
        CLI["openshell sandbox create --upload"]
    end

    subgraph "Transport & Sandbox Boundary"
        CLI --> Tar["Tar-Over-SSH Stream"]
        Tar --> Supervisor["openshell-supervisor"]
    end

    subgraph "Sandbox Container Filesystem"
        Supervisor --> RemoteDir["RemotePath (/sandbox/data)"]
    end
```
Sources: [e2e/rust/tests/upload_create.rs:24-50]()

---

## 10.3 GPU Support

GPU-enabled sandboxes allow AI agents to execute hardware-accelerated workloads such as local model inference and tensor computations. OpenShell integrates with the NVIDIA Container Toolkit, Container Device Interface (CDI), and RuntimeClass mechanisms.

For detailed information on VFIO passthrough, device selection, and end-to-end GPU validation, see [GPU Support](#10.3).

Sources: [examples/multi-agent-notepad/demo.sh:158-165]()

---

## 10.4 Custom and Community Sandbox Images

OpenShell supports Bring Your Own Container (BYOC) workflows, allowing users to execute sandboxes using custom OCI images from any compatible registry via the `--from` flag.

For details on image resolution, security hardening, and E2E coverage, see [Custom and Community Sandbox Images](#10.4).

Sources: [examples/multi-agent-notepad/demo.sh:162-165]()

---

## 10.5 Examples and Tutorials

The `examples/` directory contains reference implementations demonstrating complex multi-agent workflows, policy management, and sandbox orchestration. A primary reference implementation is the **Multi-Agent Shared Notepad Demo** (`examples/multi-agent-notepad/`), which coordinates multiple parallel coding agents using a GitHub repository as durable shared memory [examples/multi-agent-notepad/README.md:6-7]().

Title: Multi-Agent Shared Notepad Architecture
```mermaid
graph TD
    subgraph "Natural Language Space: Agent Tasks"
        WorkerPrompt["prompts/worker.md"] --> WorkerAgent["Worker Agent Sandbox"]
        SynthPrompt["prompts/synthesis.md"] --> SynthAgent["Synthesis Agent Sandbox"]
    end

    subgraph "Code Entity Space: Integration & Storage"
        WorkerAgent --> RunnerScript["runner.sh (worker() / put_contents())"]
        SynthAgent --> RunnerScript
        RunnerScript --> GitHubAPI["GitHub REST API (/repos/OWNER/REPO/contents/runs/)"]
    end

    subgraph "Policy & Providers"
        PolicyTemplate["policy.template.yaml"] --> NetPolicy["Network Policy Enforcement"]
        ProvCreate["demo.sh (create_providers())"] --> TokenStore["Provider OAuth Store"]
    end
```

For a complete catalog of policy quickstarts, jupyter sandboxes, local inference demos, and CTF tutorials, see [Examples and Tutorials](#10.5).

Sources: [examples/multi-agent-notepad/demo.sh:1-165](), [examples/multi-agent-notepad/README.md:1-170](), [examples/multi-agent-notepad/runner.sh:1-212](), [examples/multi-agent-notepad/policy.template.yaml:1-67]()

---

## 10.6 Cloud Provider Integrations

OpenShell provides native integration with cloud services, supporting AWS Signature Version 4 (SigV4) for Bedrock and S3, Google Cloud credential injection and metadata forwarding, and Vertex AI routing. Providers are centrally defined using the declarative YAML registry under `providers/`.

For configuration schemas and credential refresh workflows, see [Cloud Provider Integrations](#10.6).

Sources: [examples/multi-agent-notepad/demo.sh:141-156]()

---

## 10.7 Agent Launcher System (scripts/agents)

The manifest-driven agent launcher system simplifies the orchestration of complex AI agent runs. It combines declarative `agent.yaml` specifications, shell execution harnesses (`run.sh`), and specialized review agents like the Gator review agent.

For details on manifest schemas, execution modes, and runtime harnesses, see [Agent Launcher System (scripts/agents)](#10.7).

Sources: [examples/multi-agent-notepad/runner.sh:1-22]()

---

# Page: Inference Routing (inference.local)

# Inference Routing (inference.local)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-supervisor-network/data/sandbox-policy.rego](crates/openshell-supervisor-network/data/sandbox-policy.rego)
- [crates/openshell-supervisor-network/src/l7/jsonrpc.rs](crates/openshell-supervisor-network/src/l7/jsonrpc.rs)
- [crates/openshell-supervisor-network/src/l7/mcp.rs](crates/openshell-supervisor-network/src/l7/mcp.rs)
- [crates/openshell-supervisor-network/src/l7/mod.rs](crates/openshell-supervisor-network/src/l7/mod.rs)
- [crates/openshell-supervisor-network/src/l7/relay.rs](crates/openshell-supervisor-network/src/l7/relay.rs)
- [crates/openshell-supervisor-network/src/l7/rest.rs](crates/openshell-supervisor-network/src/l7/rest.rs)
- [crates/openshell-supervisor-network/src/opa.rs](crates/openshell-supervisor-network/src/opa.rs)
- [crates/openshell-supervisor-network/src/proxy.rs](crates/openshell-supervisor-network/src/proxy.rs)
- [crates/openshell-supervisor-network/src/run.rs](crates/openshell-supervisor-network/src/run.rs)
- [e2e/mcp-conformance/README.md](e2e/mcp-conformance/README.md)

</details>



This document explains OpenShell's transparent inference interception system, which allows sandboxed processes to send inference API requests to a special virtual hostname (`inference.local`) that is automatically routed to configured backend providers. This enables sandboxes to access LLM inference services without exposing real API credentials or endpoints.

For general network policy enforcement, see [L4 and L7 Enforcement (7.4)](). For application-layer inspection of regular HTTPS traffic, see [HTTP CONNECT Proxy and L7 Inspection (6.5)]().

## Purpose and Architecture

The inference routing subsystem provides a local, privacy-preserving interface for LLM inference APIs inside sandboxed environments. Instead of hardcoding real provider endpoints and credentials, sandboxed code sends requests to `https://inference.local/v1/chat/completions` (or other standard paths). The sandbox proxy intercepts these connections, strips user-provided credentials, detects the inference protocol, and forwards requests to a configured backend with injected provider credentials.

**Key components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `inference.local` virtual host | `crates/openshell-server/src/inference.rs` | Hardcoded canonical name for the managed inference route [crates/openshell-server/src/inference.rs:43-43]() |
| `InferenceService` | `crates/openshell-server/src/inference.rs` | Gateway control plane for managing routes [crates/openshell-server/src/inference.rs:33-35]() |
| `InferenceProviderProfile` | `crates/openshell-core/src/inference.rs` | Registry of provider-specific API shapes and auth styles [crates/openshell-core/src/inference.rs:46-62]() |
| `openshell-router` crate | `crates/openshell-router/src/` | Data plane logic for request transformation and forwarding [crates/openshell-router/src/lib.rs:33-36]() |

Sources: [crates/openshell-server/src/inference.rs:33-43](), [crates/openshell-core/src/inference.rs:46-62](), [crates/openshell-router/src/lib.rs:33-36]()

## Interception and Detection

Requests targeting `inference.local` are intercepted by the sandbox proxy. The system uses pattern matching to identify the specific inference protocol being used.

### Detection Patterns

The system matches incoming HTTP requests against a list of known API shapes [crates/openshell-supervisor-network/src/l7/inference.rs:64-141]().

| Protocol | Method | Path | Response Framing |
|----------|--------|-----------|------------------|
| `openai_chat_completions` | POST | `/v1/chat/completions` | Streaming [crates/openshell-supervisor-network/src/l7/inference.rs:66-72]() |
| `openai_completions` | POST | `/v1/completions` | Streaming [crates/openshell-supervisor-network/src/l7/inference.rs:73-79]() |
| `openai_responses` | POST | `/v1/responses` | Streaming [crates/openshell-supervisor-network/src/l7/inference.rs:80-86]() |
| `openai_embeddings` | POST | `/v1/embeddings` | Buffered [crates/openshell-supervisor-network/src/l7/inference.rs:87-93]() |
| `anthropic_messages` | POST | `/v1/messages` | Streaming [crates/openshell-supervisor-network/src/l7/inference.rs:94-100]() |
| `model_discovery` | GET | `/v1/models` | Buffered [crates/openshell-supervisor-network/src/l7/inference.rs:101-109]() |
| `model_discovery` | GET | `/v1/models/*` | Buffered [crates/openshell-supervisor-network/src/l7/inference.rs:110-116]() |
| `aws_bedrock_invoke` | POST | `/model/*/invoke` | Buffered [crates/openshell-supervisor-network/src/l7/inference.rs:133-139]() |

Sources: [crates/openshell-supervisor-network/src/l7/inference.rs:64-141]()

### Data Plane Flow (Natural Language to Code)

The following diagram maps the logical flow of a request to the specific Rust functions and modules responsible for execution, bridging natural language spaces to concrete code entities.

Inference Data Plane Execution
```mermaid
sequenceDiagram
    participant Agent as "Agent (Sandbox Process)"
    participant Proxy as "Sandbox Proxy (openshell-sandbox)"
    participant Router as "Router (openshell-router)"
    participant Backend as "Upstream Provider"

    Agent->>Proxy: "HTTPS Request to inference.local"
    Note over Proxy: "Interception via HTTP CONNECT"
    
    Note over Proxy,Router: "Transition to Routing Logic"
    
    Proxy->>Router: "proxy_with_candidates_streaming()"
    Router->>Router: "proxy_to_backend_streaming()"
    Router->>Router: "sanitize_request_headers()"
    Note over Router: "Inject AuthHeader (Bearer/Custom)"
    
    Router->>Backend: "Forwarded Request (reqwest)"
    Backend->>Router: "HTTP Response"
    Router->>Proxy: "StreamingProxyResponse"
    Proxy->>Agent: "next_chunk() (if Streaming)"
```

Sources: [crates/openshell-router/src/lib.rs:105-144](), [crates/openshell-router/src/backend.rs:126-169](), [crates/openshell-router/src/backend.rs:106-114]()

## Control Plane (Gateway)

The Gateway manages the lifecycle of inference configurations via the `Inference` gRPC service [crates/openshell-server/src/inference.rs:66-154]().

### Configuration and Validation

When `set_inference_route` is called, the gateway:
1. **Resolves Provider**: Fetches the `Provider` and `Workspace` from the `Store` [crates/openshell-server/src/inference.rs:107-110]().
2. **Verifies Endpoint**: If verification is enabled, it calls `verify_backend_endpoint` to probe the upstream [crates/openshell-server/src/inference.rs:112-123](), [crates/openshell-router/src/lib.rs:10-10]().
3. **Persists Route**: Saves the `InferenceRoute` with a monotonic version increment [crates/openshell-server/src/inference.rs:125-140]().

### Bundle Delivery

Sandboxes retrieve the active configuration via `get_inference_bundle`. The server resolves all provider-specific details (endpoints, keys, protocols) into a `GetInferenceBundleResponse` containing `ResolvedRoute` objects [crates/openshell-server/src/inference.rs:67-91](), [proto/inference.proto:167-173]().

Gateway Entity Mapping
```mermaid
flowchart LR
    subgraph Storage ["Storage (Persistence)"]
        Store[("Store (sqlx)")]
        RouteMsg["InferenceRoute (Proto)"]
        ProvMsg["Provider (Proto)"]
    end

    subgraph InferenceService ["InferenceService (crates/openshell-server/src/inference.rs)"]
        SetRPC["set_inference_route()"]
        GetBundle["get_inference_bundle()"]
        Upsert["upsert_cluster_inference_route_with_credentials()"]
    end

    CLI["openshell CLI"] --> SetRPC
    SetRPC --> Upsert
    Upsert --> Store
    
    Sandbox["openshell-sandbox"] -- "gRPC" --> GetBundle
    GetBundle --> Store
    Store -.-> RouteMsg
    Store -.-> ProvMsg
```

Sources: [crates/openshell-server/src/inference.rs:66-141](), [proto/inference.proto:148-173](), [crates/openshell-server/src/inference.rs:113-123]()

## Privacy Router (Request Transformation)

The `openshell-router` crate implements the transformation logic that strips sandbox credentials and injects gateway-managed ones [crates/openshell-router/src/backend.rs:126-169]().

### Header Sanitization

The `sanitize_request_headers` function enforces a strict allowlist. It explicitly strips:
- `authorization`
- `x-api-key`
- `host`
- `content-length`
- Hop-by-hop headers (e.g., `connection`, `keep-alive`, `proxy-authenticate`, `proxy-authorization`, `proxy-connection`) [crates/openshell-router/src/backend.rs:171-185]()

It also performs provider-specific stripping, such as removing `anthropic-beta` for Vertex AI Anthropic routes [crates/openshell-router/src/backend.rs:151-154]().

### Response Framing

The router distinguishes between `Streaming` and `Buffered` responses to ensure reliability [crates/openshell-supervisor-network/src/l7/inference.rs:26-40]().
- **Streaming**: Used for token streams (SSE) [crates/openshell-supervisor-network/src/l7/inference.rs:26-36]().
- **Buffered**: Used for JSON objects (embeddings, models) [crates/openshell-supervisor-network/src/l7/inference.rs:37-40]().

Sources: [crates/openshell-router/src/backend.rs:126-185](), [crates/openshell-supervisor-network/src/l7/inference.rs:26-40]()

## Provider Profiles

The `InferenceProviderProfile` in `openshell-core` defines how to interact with different backends [crates/openshell-core/src/inference.rs:46-62]().

| Provider Type | Auth Style | Default Headers | Passthrough Headers |
|---------------|------------|-----------------|---------------------|
| `openai` | `Bearer` | None | `openai-organization`, `x-model-id` [crates/openshell-core/src/inference.rs:89-98]() |
| `anthropic` | `Custom("x-api-key")` | `anthropic-version: 2023-06-01` | `anthropic-version`, `anthropic-beta` [crates/openshell-core/src/inference.rs:100-109]() |
| `nvidia` | `Bearer` | None | `x-model-id` [crates/openshell-core/src/inference.rs:158-167]() |
| `google-vertex-ai` | `Bearer` | None | None [crates/openshell-core/src/inference.rs:146-156]() |
| `aws-bedrock` | `None` (Bridge) | None | None [crates/openshell-core/src/inference.rs:29-30]() |

Sources: [crates/openshell-core/src/inference.rs:89-167](), [crates/openshell-core/src/inference.rs:29-30]()

## Troubleshooting and Limits

- **Response Size**: The router caps buffered response bodies at 32 MB to prevent unbounded memory allocation [crates/openshell-router/src/backend.rs:14-14]().
- **Timeouts**: The default per-route timeout is 60 seconds [crates/openshell-router/src/config.rs:12-12]().
- **Mocking**: For development, routes with the `mock://` scheme return canned responses based on the protocol (e.g., `openai_chat_completions` returns a valid OpenAI-shaped JSON) [crates/openshell-router/src/mock.rs:7-49]().
- **Credential Interception**: OpenShell prevents agents from leaking credentials by scanning for reserved markers like `openshell:resolve:env:` in outbound traffic [crates/openshell-core/src/secrets.rs:10-15](), [crates/openshell-core/src/secrets.rs:31-37]().

Sources: [crates/openshell-router/src/backend.rs:14-14](), [crates/openshell-router/src/config.rs:12-12](), [crates/openshell-router/src/mock.rs:7-49](), [crates/openshell-core/src/secrets.rs:10-37]()

---

# Page: File Sync, Port Forwarding and Services

# File Sync, Port Forwarding and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/ssh.rs](crates/openshell-cli/src/ssh.rs)
- [crates/openshell-cli/tests/sandbox_upload_integration.rs](crates/openshell-cli/tests/sandbox_upload_integration.rs)
- [crates/openshell-conformance/src/lib.rs](crates/openshell-conformance/src/lib.rs)
- [crates/openshell-conformance/src/scenarios/file_transfer.rs](crates/openshell-conformance/src/scenarios/file_transfer.rs)
- [crates/openshell-conformance/src/scenarios/mod.rs](crates/openshell-conformance/src/scenarios/mod.rs)
- [crates/openshell-conformance/src/scenarios/policy_behavior.rs](crates/openshell-conformance/src/scenarios/policy_behavior.rs)
- [crates/openshell-core/src/forward.rs](crates/openshell-core/src/forward.rs)
- [crates/openshell-server/src/grpc/service.rs](crates/openshell-server/src/grpc/service.rs)
- [crates/openshell-server/src/service_routing.rs](crates/openshell-server/src/service_routing.rs)
- [crates/openshell-tui/src/lib.rs](crates/openshell-tui/src/lib.rs)
- [docs/upgrade/0-1-0.mdx](docs/upgrade/0-1-0.mdx)
- [e2e/policy-advisor/README.md](e2e/policy-advisor/README.md)
- [tests/suites/conformance/cli/tests/policy_advisor.rs](tests/suites/conformance/cli/tests/policy_advisor.rs)

</details>



This document describes OpenShell's file synchronization system for transferring files between a local machine and remote sandboxes, as well as TCP port forwarding and service exposure. File sync enables uploading source code, configuration files, and data into a sandbox before execution, and downloading output artifacts, logs, and results after processing. TCP port forwarding and service exposure enable routing traffic from external clients or developer machines into containerized sandbox services.

For information about sandbox creation and lifecycle, see [Sandboxes](3.1). For policy-based filesystem and network access control within sandboxes, see [Policy Language](7.1).

## Overview

OpenShell provides three core operational channels for data transfer, network tunneling, and service routing:

1.  **File Synchronization**: Explicit upload (`openshell sandbox upload`), download (`openshell sandbox download`), and creation-time upload (`--upload <local>:<dest>`) utilizing a tar-over-SSH transport mechanism [crates/openshell-conformance/src/scenarios/file_transfer.rs:21-36]().
2.  **TCP Port Forwarding**: Background and foreground SSH-backed port forwarding managed via local PID tracking (`openshell-core/src/forward.rs`) [crates/openshell-core/src/forward.rs:1-125]().
3.  **Service Exposure**: Dynamic HTTP/WebSocket service exposure via gRPC service registration and Axum-backed reverse proxying (`openshell-server/src/service_routing.rs`) [crates/openshell-server/src/service_routing.rs:1-135]().

Sources: [crates/openshell-conformance/src/scenarios/file_transfer.rs:21-36](), [crates/openshell-core/src/forward.rs:1-125](), [crates/openshell-server/src/service_routing.rs:1-135]()

---

## File Synchronization System

### Upload and Download Commands

The `openshell sandbox upload` and `openshell sandbox download` commands push or pull files into running sandboxes. The implementation is driven by `sandbox_sync_up` and `sandbox_sync_down` in `crates/openshell-cli/src/ssh.rs` [crates/openshell-cli/src/ssh.rs:6-26]().

```bash
# Upload current directory to /sandbox
openshell sandbox upload <sandbox-name> .

# Download sandbox output to local directory
openshell sandbox download <sandbox-name> /sandbox/output ./output
```

### File Sync Architecture and Code Entity Mapping

The following diagram bridges the abstract file synchronization user flow to concrete code entities across `openshell-cli`, the SSH proxy tunnel, and container runtime components.

Title: File Sync Component and Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCmd["User Upload/Download CLI Command"]
        TarPipe["Tar-over-SSH Stream"]
        SandboxFS["Sandbox Filesystem Extraction"]
    end

    subgraph "Code Entity Space"
        UploadFn["openshell_cli::ssh::sandbox_sync_up()"]
        DownloadFn["openshell_cli::ssh::sandbox_sync_down()"]
        TarBuilder["tar::Builder / tar::Archive"]
        ProxyCmd["openshell_core::forward::build_proxy_command()"]
        SSHBase["ssh_base_command()"]
        SandboxTar["GNU tar (/usr/bin/tar)"]
    end

    UserCmd --> UploadFn
    UserCmd --> DownloadFn
    UploadFn --> TarBuilder
    DownloadFn --> TarBuilder
    TarBuilder --> ProxyCmd
    ProxyCmd --> SSHBase
    SSHBase --> TarPipe
    TarPipe --> SandboxTar
    SandboxTar --> SandboxFS

    style UploadFn fill:#f9f,stroke:#333,stroke-width:2px
    style DownloadFn fill:#f9f,stroke:#333,stroke-width:2px
    style ProxyCmd fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [crates/openshell-cli/src/ssh.rs:6-26](), [crates/openshell-core/src/forward.rs:127-156]()

### Git Integration and Filtering

By default, `sandbox upload` respects `.gitignore` rules if the source resides within a Git work tree [crates/openshell-cli/tests/sandbox_upload_integration.rs:51-73](). This prevents large or sensitive build artifacts from polluting remote sandboxes. Users can bypass this behavior with the `--no-git-ignore` flag [crates/openshell-cli/tests/sandbox_upload_integration.rs:36-38]().

Sources: [crates/openshell-cli/tests/sandbox_upload_integration.rs:36-73](), [crates/openshell-conformance/src/scenarios/file_transfer.rs:69-103]()

---

## TCP Port Forwarding

### PID Management and Process Tracking

OpenShell supports TCP port forwarding through SSH tunnel management, allowing developers to bind local ports to services running inside a sandbox container. Background forwards are tracked using PID files stored in the XDG configuration directory (`~/.config/openshell/forwards/`) [crates/openshell-core/src/forward.rs:20-47]().

The core PID management functions are defined in `crates/openshell-core/src/forward.rs` [crates/openshell-core/src/forward.rs:1-125]():
- `forward_pid_path(workspace, name, port)`: Computes the isolated PID file path [crates/openshell-core/src/forward.rs:41-47]().
- `write_forward_pid(...)`: Records the active PID, sandbox ID, and bind address (`<pid>\t<sandbox_id>\t<bind_addr>`) [crates/openshell-core/src/forward.rs:52-69]().
- `find_ssh_forward_pid(...)`: Locates active SSH forward processes via `pgrep` and command-line validation [crates/openshell-core/src/forward.rs:74-101]().
- `pid_matches_openshell_ssh_forward(...)`: Verifies process argument tokens against expected forward specifications [crates/openshell-core/src/forward.rs:141-153]().

### Port Forward Flow Diagram

Title: TCP Port Forwarding Data Flow

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant CLI as "openshell-cli"
    participant PIDFile as "forward_pid_path()"
    participant SSH as "SSH Forward Process"
    participant Gateway as "Gateway Proxy"
    participant Sandbox as "Sandbox Container"

    User->>CLI: "openshell sandbox forward <sandbox> 8080:80"
    CLI->>SSH: "Spawn ssh -L 8080:localhost:80 via ProxyCommand"
    SSH->>Gateway: "Establish encrypted TCP/SSH tunnel"
    Gateway->>Sandbox: "Route connection to sandbox port 80"
    CLI->>PIDFile: "write_forward_pid() -> ~/.config/openshell/forwards/..."
    PIDFile-->>CLI: "PID recorded"
    CLI-->>User: "Port forward active on localhost:8080"
```

Sources: [crates/openshell-core/src/forward.rs:1-125]()

---

## Service Exposure and Routing

### Gateway Service Routing Architecture

OpenShell gateways provide automatic L7 routing for containerized sandbox services via domain-based or path-based service endpoints [crates/openshell-server/src/service_routing.rs:4-48](). When a user exposes a port using `openshell service expose`, the control plane registers a `ServiceEndpoint` resource in the durable persistence store [crates/openshell-server/src/grpc/service.rs:35-64]() and reserves a routing hostname hash [crates/openshell-server/src/grpc/service.rs:158-161]().

### Service Exposure and Upstream Pooling

To avoid the performance overhead of opening a new supervisor relay and HTTP/1 handshake per incoming request, the gateway maintains an `ServiceUpstreamPool` [crates/openshell-server/src/service_routing.rs:77-85](). 

The key components in `crates/openshell-server/src/service_routing.rs` include:
- `ServiceUpstreamPool`: Manages a pool of idle upstream connections (`UpstreamSender`) to sandbox services [crates/openshell-server/src/service_routing.rs:77-85]().
- `UpstreamPoolInner::sweep_if_due`: Periodically prunes expired or closed idle upstreams [crates/openshell-server/src/service_routing.rs:60-75]().
- `ServiceUpstreamPool::take` / `put`: Reuses idle connections that satisfy `is_ready()` and respect `UPSTREAM_IDLE_TIMEOUT` (15 seconds) [crates/openshell-server/src/service_routing.rs:100-134]().

### Service Routing and Exposure Code Entity Mapping

Title: Service Exposure and HTTP Routing Code Entity Mapping

```mermaid
graph TB
    subgraph "Control Plane / gRPC API"
        ExposeAPI["handle_expose_service()"]
        ValidateReq["validate_service_exposure_request()"]
        StorePut["Store::put_if()"]
    end

    subgraph "Data Plane / HTTP Proxy"
        AxumRouter["Axum HTTP Router"]
        UpstreamPool["ServiceUpstreamPool"]
        PooledConn["PooledUpstream (UpstreamSender)"]
    end

    subgraph "Sandbox Target"
        SupervisorProxy["Supervisor L7 Proxy"]
        ContainerApp["Sandbox Application (port N)"]
    end

    ExposeAPI --> ValidateReq
    ValidateReq --> StorePut
    AxumRouter --> UpstreamPool
    UpstreamPool --> PooledConn
    PooledConn --> SupervisorProxy
    SupervisorProxy --> ContainerApp

    style ExposeAPI fill:#f9f,stroke:#333,stroke-width:2px
    style UpstreamPool fill:#f9f,stroke:#333,stroke-width:2px
    style AxumRouter fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [crates/openshell-server/src/grpc/service.rs:35-187](), [crates/openshell-server/src/service_routing.rs:40-135]()

### Authorization Modes

Exposed services support two primary authorization modes configured via `ServiceAuthorizationMode` [crates/openshell-server/src/grpc/service.rs:75-84]():
1.  **Strip (`ServiceAuthorizationMode::Strip`)**: Strips incoming authentication headers before forwarding traffic to the sandbox application.
2.  **BearerPassthrough (`ServiceAuthorizationMode::BearerPassthrough`)**: Passes incoming bearer tokens directly to the sandbox application for upstream authorization checks.

Sources: [crates/openshell-server/src/grpc/service.rs:75-84]()

---

## Summary of File Sync, Forwarding, and Services APIs

| Feature | Primary Command / API | Core Implementation Modules | Key Code Structures |
| :--- | :--- | :--- | :--- |
| **File Upload** | `openshell sandbox upload` | `crates/openshell-cli/src/ssh.rs` | `tar::Builder`, `sandbox_sync_up` |
| **File Download** | `openshell sandbox download` | `crates/openshell-cli/src/ssh.rs` | `tar::Archive`, `sandbox_sync_down` |
| **Port Forwarding** | `openshell sandbox forward` | `crates/openshell-core/src/forward.rs` | `ForwardPidRecord`, `find_ssh_forward_pid` |
| **Service Exposure** | `openshell service expose` | `crates/openshell-server/src/grpc/service.rs` | `ServiceEndpoint`, `handle_expose_service` |
| **HTTP Routing** | Gateway Ingress Routing | `crates/openshell-server/src/service_routing.rs` | `ServiceUpstreamPool`, `PooledUpstream` |

Sources: [crates/openshell-cli/src/ssh.rs:6-26](), [crates/openshell-core/src/forward.rs:1-125](), [crates/openshell-server/src/grpc/service.rs:35-64](), [crates/openshell-server/src/service_routing.rs:77-85]()

---

# Page: GPU Support

# GPU Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/driver_utils.rs](crates/openshell-core/src/driver_utils.rs)
- [crates/openshell-driver-docker/README.md](crates/openshell-driver-docker/README.md)
- [crates/openshell-driver-docker/src/lib.rs](crates/openshell-driver-docker/src/lib.rs)
- [crates/openshell-driver-docker/src/tests.rs](crates/openshell-driver-docker/src/tests.rs)
- [crates/openshell-driver-podman/README.md](crates/openshell-driver-podman/README.md)
- [crates/openshell-driver-podman/src/config.rs](crates/openshell-driver-podman/src/config.rs)
- [crates/openshell-driver-podman/src/container.rs](crates/openshell-driver-podman/src/container.rs)
- [crates/openshell-driver-podman/src/driver.rs](crates/openshell-driver-podman/src/driver.rs)
- [crates/openshell-driver-podman/src/main.rs](crates/openshell-driver-podman/src/main.rs)
- [deploy/helm/openshell/ci/values-namespace-admin.yaml](deploy/helm/openshell/ci/values-namespace-admin.yaml)
- [deploy/helm/openshell/templates/clusterrole.yaml](deploy/helm/openshell/templates/clusterrole.yaml)
- [deploy/helm/openshell/templates/clusterrolebinding.yaml](deploy/helm/openshell/templates/clusterrolebinding.yaml)
- [deploy/helm/openshell/templates/peer-role.yaml](deploy/helm/openshell/templates/peer-role.yaml)
- [deploy/helm/openshell/templates/role.yaml](deploy/helm/openshell/templates/role.yaml)
- [deploy/helm/openshell/templates/rolebinding.yaml](deploy/helm/openshell/templates/rolebinding.yaml)
- [deploy/helm/openshell/tests/clusterrole_test.yaml](deploy/helm/openshell/tests/clusterrole_test.yaml)
- [deploy/helm/openshell/tests/clusterrolebinding_test.yaml](deploy/helm/openshell/tests/clusterrolebinding_test.yaml)
- [deploy/helm/openshell/tests/sandbox_namespace_test.yaml](deploy/helm/openshell/tests/sandbox_namespace_test.yaml)
- [deploy/kube/gpu-manifests/nvidia-device-plugin-helmchart.yaml](deploy/kube/gpu-manifests/nvidia-device-plugin-helmchart.yaml)
- [e2e/policy-advisor/test.sh](e2e/policy-advisor/test.sh)
- [e2e/policy-advisor/wait-smoke.sh](e2e/policy-advisor/wait-smoke.sh)
- [e2e/rust/tests/credential_drivers.rs](e2e/rust/tests/credential_drivers.rs)
- [e2e/rust/tests/driver_config_volume.rs](e2e/rust/tests/driver_config_volume.rs)
- [e2e/rust/tests/gpu/workloads.rs](e2e/rust/tests/gpu/workloads.rs)
- [e2e/rust/tests/provider_auto_create.rs](e2e/rust/tests/provider_auto_create.rs)
- [e2e/rust/tests/vm_overlay.rs](e2e/rust/tests/vm_overlay.rs)

</details>



OpenShell provides comprehensive GPU support for sandbox workloads, enabling AI agents to access host NVIDIA GPUs for local inference, fine-tuning, and accelerated computation. This support is implemented across container-based runtimes (Docker, Podman, Kubernetes) utilizing the NVIDIA Container Toolkit and Container Device Interface (CDI), and via experimental VFIO passthrough for VM-based runtimes.

Sources: 
- [crates/openshell-driver-docker/src/lib.rs:36-39]()
- [crates/openshell-driver-podman/src/container.rs:10-12]()

---

## GPU Resource Selection and CDI

OpenShell uses the **Container Device Interface (CDI)** standard for deterministic and secure GPU device injection into containers. Unlike traditional environment variable-based injection (`NVIDIA_VISIBLE_DEVICES`), CDI allows OpenShell compute drivers to select specific physical GPUs and map them explicitly into sandbox containers.

### CDI Components and Selection Logic

The selection logic is centralized in `openshell-core` and shared across multiple compute drivers:

- **`CdiGpuInventory`**: Scans the host system to discover available CDI-qualified NVIDIA GPU devices and their properties `[crates/openshell-core/src/gpu.rs:27-90]()`.
- **`CdiGpuDefaultSelector`**: Implements device selection strategies, such as round-robin or explicit device IDs specified by the sandbox or operator `[crates/openshell-core/src/gpu.rs:159-162]()`.
- **`driver_gpu_requirements`**: Extracts GPU resource requests (e.g., counts or requirements) from sandbox protobuf messages `[crates/openshell-core/src/gpu.rs:30-35]()`.
- **Validation Functions**: Functions like `validate_cdi_device_names` and `validate_cdi_gpu_device_request` ensure requested device IDs are valid and consistent `[crates/openshell-core/src/lib.rs:36-39]()`.

### Data Flow: GPU Request to Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        REQ["User Sandbox Request<br/>(GPU Count / Limits)"]
    end

    subgraph "CodeEntitySpace"
        GRPS["openshell_core::proto::compute::v1::GpuResourceRequirements"]
        INV["openshell_core::gpu::CdiGpuInventory"]
        SEL["openshell_core::gpu::CdiGpuDefaultSelector"]
        REQ_FN["openshell_core::gpu::driver_gpu_requirements()"]
        VAL_FN["openshell_core::gpu::validate_cdi_gpu_device_request()"]
    end

    subgraph "ContainerRuntime"
        CDI["CDI Specification Devices<br/>(nvidia.com/gpu=0)"]
    end

    REQ --> GRPS
    GRPS --> REQ_FN
    REQ_FN --> INV
    INV --> SEL
    SEL --> VAL_FN
    VAL_FN --> CDI
```
*Diagram 1: Bridging natural language GPU requests to `openshell_core::gpu` code entities.*

Sources:
- [crates/openshell-core/src/lib.rs:36-39]()
- [crates/openshell-driver-podman/src/container.rs:10-12]()

---

## Docker and Podman Integration

OpenShell's container compute drivers for Docker and Podman implement GPU device injection via the NVIDIA Container Toolkit using CDI device requests.

### Docker Driver GPU Support

- The Docker driver uses the `bollard` Rust client to communicate with the Docker Engine API `[crates/openshell-driver-docker/src/lib.rs:11-22]()`.
- GPU injection occurs via setting `DeviceRequest` entries in the Docker `HostConfig`, corresponding to lists of CDI device strings `[crates/openshell-driver-docker/src/lib.rs:13-18]()`.
- The driver validates GPU resource requests against host inventory and ensures counts are supported `[crates/openshell-driver-docker/src/lib.rs:36-39]()`.

### Podman Driver GPU Support

- The Podman driver manages GPU injection via the `cdi_devices` field in `PodmanSandboxDriverConfig`, which is deserialized from `driver_config` JSON inside sandbox templates `[crates/openshell-driver-podman/src/container.rs:84-134]()`.
- The `cdi_devices` option accepts strings like `nvidia.com/gpu=all` or `nvidia.com/gpu=0` `[crates/openshell-driver-podman/src/container.rs:84-93]()`.
- Resource admission enforces security policies restricting unsanctioned device or mount requests `[crates/openshell-driver-podman/src/container.rs:96-111]()`.

### Data Flow: Driver Container Configuration to CDI Execution

```mermaid
graph TB
    subgraph "CodeEntitySpace: Container Config"
        CFG["openshell_driver_podman::container::PodmanSandboxDriverConfig"]
        TPQ["openshell_driver_podman::container::PodmanSandboxDriverConfig::from_template()"]
        VAL["openshell_core::gpu::validate_cdi_device_names()"]
    end

    subgraph "Runtime Execution"
        DOCKER_LIB["openshell_driver_docker::lib"]
        PODMAN_DRV["openshell_driver_podman::driver::PodmanComputeDriver"]
    end

    CFG --> TPQ
    TPQ --> VAL
    VAL --> DOCKER_LIB
    VAL --> PODMAN_DRV
```
*Diagram 2: Code entity mapping for driver configuration and CDI device validation.*

Sources:
- [crates/openshell-driver-docker/src/lib.rs:11-39]()
- [crates/openshell-driver-podman/src/container.rs:84-134]()
- [crates/openshell-driver-podman/src/driver.rs:18-21]()

---

## Kubernetes and RuntimeClass Integration

For Kubernetes workloads, OpenShell utilizes the Kubernetes `RuntimeClass` feature to leverage the NVIDIA Container Runtime for GPU scheduling and device injection.

- The Kubernetes cluster is configured with a `RuntimeClass` named `nvidia` which enables the NVIDIA GPU container runtime.
- The NVIDIA Device Plugin advertises `nvidia.com/gpu` resources to the Kubernetes scheduler.
- The Kubernetes compute driver annotates sandbox PodSpecs with GPU resource requests and attaches `RuntimeClassName: "nvidia"` to activate the NVIDIA runtime `[deploy/helm/openshell/templates/clusterrole.yaml:22-24]()`.

```mermaid
graph LR
    GW["OpenShell Gateway"]
    K8S_DRV["Kubernetes Compute Driver"]
    K8S_API["Kubernetes API Server"]
    SCHED["Kubernetes Scheduler"]
    NODE["K8s Node with GPU"]
    
    GW --> K8S_DRV
    K8S_DRV --> K8S_API
    K8S_API --> SCHED
    SCHED --> NODE
```

Sources:
- [deploy/helm/openshell/templates/clusterrole.yaml:20-27]()

---

## VM Driver and VFIO Passthrough

OpenShell's experimental VM driver supports GPU passthrough via VFIO for near-native performance by directly passing PCIe GPU devices to the sandbox MicroVM.

### VFIO Lifecycle

1. **Device Unbind**: The GPU PCI device is unbound from the host NVIDIA driver using sysfs unbind mechanisms.
2. **VFIO Binding**: The device is bound to the `vfio-pci` stub driver.
3. **IOMMU Group Isolation**: The entire IOMMU group is isolated for the VM guest.
4. **Mapping to VM**: The MicroVM virtualization layer maps MMIO BARs into guest address space.
5. **Guest Setup**: Inside the guest, initialization scripts detect GPU availability and load NVIDIA kernel drivers.

Sources:
- [crates/openshell-core/src/gpu.rs:27-90]()

---

## GPU End-to-End Workloads and Testing

OpenShell includes E2E validation suites for GPU-enabled sandboxes:
- Tests verify basic GPU availability (`nvidia-smi -L`) and launch GPU workloads built from container images with CDI device requests.
- Conformance and E2E test suites validate that correct GPU inventory counts and CDI device parameters propagate successfully.

Sources:
- [e2e/rust/tests/credential_drivers.rs:1-15]()

---

## Summary of GPU Configuration Across Drivers

| Feature | Docker / Podman Driver | Kubernetes | VM Driver (Experimental) |
|---|---|---|---|
| Mechanism | CDI / NVIDIA Container Toolkit | RuntimeClass `nvidia` + Device Plugin | VFIO Direct PCIe Passthrough |
| Device Selection | Round-robin / Explicit CDI Device IDs | Kubernetes GPU scheduler | PCIe BDF Passthrough |
| Isolation | Container & cgroups | Pod Security, cgroups & namespaces | Hardware (IOMMU support) |
| Configuration Access | `driver_config.cdi_devices` JSON | Pod Spec `resources.limits.nvidia.com/gpu` | `vfio_pci_bdfs` list |

Sources:
- [crates/openshell-driver-docker/src/lib.rs:36-39]()
- [crates/openshell-driver-podman/src/container.rs:84-134]()
- [deploy/helm/openshell/templates/clusterrole.yaml:22-27]()

---

# Page: Custom and Community Sandbox Images

# Custom and Community Sandbox Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/Dockerfile.gateway](deploy/docker/Dockerfile.gateway)
- [deploy/docker/Dockerfile.supervisor](deploy/docker/Dockerfile.supervisor)
- [examples/bring-your-own-container/Dockerfile](examples/bring-your-own-container/Dockerfile)
- [examples/bring-your-own-container/README.md](examples/bring-your-own-container/README.md)
- [scripts/lint-mermaid/package-lock.json](scripts/lint-mermaid/package-lock.json)
- [scripts/lint-mermaid/package.json](scripts/lint-mermaid/package.json)

</details>



This page documents OpenShell's community sandbox registry, image resolution system, and Bring Your Own Container (BYOC) capabilities. Community sandboxes are pre-built container images published to GHCR that provide ready-to-use execution environments for specific agents, tools, or workflows.

For information about sandbox architecture and the supervisor binary, see [6.1 Sandbox Architecture](). For policy enforcement within sandboxes, see [7. Policy System](). For GPU-enabled sandbox configuration, see [8.3 GPU Support]().

## Purpose and Scope

Custom and community sandbox images allow users to:

- **Pull pre-built images** from the community registry instead of building custom images.
- **Use specialized environments** optimized for specific agents such as Claude Code, OpenCode, and Ollama.
- **Bring custom containers** via explicit image references or local Dockerfiles.
- **Discover and share** sandbox configurations through the OpenShell-Community repository.

The `--from` flag on `openshell sandbox create` serves as the universal entry point for community catalog lookups, local directory builds, and direct container image references.

Sources:
- [examples/bring-your-own-container/README.md:39-40]()

## Community Registry Structure

The OpenShell Community registry is primarily hosted on GitHub Container Registry (GHCR) with a structured naming convention for discoverability and version management.

### Registry Hierarchy

```mermaid
graph TB
    subgraph "GHCR Registry"
        GHCR["ghcr.io/nvidia/openshell-community/"]
        SANDBOXES["sandboxes/"]
        
        BASE["base:latest"]
        OLLAMA["ollama:latest"]
        PI["pi:latest"]
        
        GHCR --> SANDBOXES
        SANDBOXES --> BASE
        SANDBOXES --> OLLAMA
        SANDBOXES --> PI
    end
    
    BASE_DESC["Python 3.13, Node<br/>Claude Code, OpenCode, Codex"]
    OLLAMA_DESC["Ollama, Local model support"]
    
    BASE -.-> BASE_DESC
    OLLAMA -.-> OLLAMA_DESC
```

Sources:
- [examples/bring-your-own-container/README.md:39-40]()

### Image Naming Convention

| Component | Pattern | Example |
|-----------|---------|---------|
| **Registry Prefix** | `ghcr.io/nvidia/openshell-community/sandboxes` | `DEFAULT_COMMUNITY_REGISTRY` |
| **Path** | `/{name}` | `/base` |
| **Tag** | `:latest` | Applied automatically during expansion |

Sources:
- [examples/bring-your-own-container/README.md:39-40]()

## Image Resolution Logic

The image resolution system expands bare sandbox names into fully-qualified container image references. If the input contains a `/`, `:`, or `.`, it is treated as a direct image reference or a local path; otherwise, it is expanded against the community registry.

### Resolution Decision Tree

```mermaid
graph TD
    INPUT["CLI: openshell sandbox create --from [value]"]
    IS_DOCKERFILE{{"value is a local directory or Dockerfile?"}}
    IS_REF{{"value contains '/', ':', or '.'?"}}
    
    BUILD_LOCAL["Build local image via ImageGuard / Docker daemon"]
    DIRECT_REF["Use image reference as-is"]
    EXPAND_DEFAULT["Expand to ghcr.io/nvidia/openshell-community/sandboxes/{value}:latest"]
    
    INPUT --> IS_DOCKERFILE
    IS_DOCKERFILE -->|Yes| BUILD_LOCAL
    IS_DOCKERFILE -->|No| IS_REF
    
    IS_REF -->|Yes| DIRECT_REF
    IS_REF -->|No| EXPAND_DEFAULT
```

Sources:
- [e2e/rust/tests/custom_image.rs:83-84]()

### Resolution Examples

| Input | Interpreted As | Resulting Image Resolution |
|-------|----------------|----------------------------|
| `base` | Community shorthand | `ghcr.io/nvidia/openshell-community/sandboxes/base:latest` |
| `./my-sandbox-dir` | Local directory | Build temporary image from local path |
| `my-registry.example.com/my-image:latest` | Full reference | `my-registry.example.com/my-image:latest` |

Sources:
- [e2e/rust/tests/custom_image.rs:83-84]()

## Bring Your Own Container (BYOC)

OpenShell allows running arbitrary container images. When a user provides a custom Dockerfile or a direct image reference, the system applies the same security and isolation layers as it does for standard images.

### BYOC Requirements

To ensure a custom image works correctly within an OpenShell sandbox, the following requirements should be met:

1. **Entrypoint Overridden**: The image's `CMD` or `ENTRYPOINT` is replaced by the `openshell-supervisor` at runtime [examples/bring-your-own-container/README.md:46-49]().
2. **Explicit Start Command**: Users must pass the application's start command after `--` in the CLI (e.g., `openshell sandbox create --from ./Dockerfile -- python app.py`) [examples/bring-your-own-container/README.md:49-49]().
3. **Dependencies**: The image must include required tools if needed, such as `curl` for debugging [examples/bring-your-own-container/Dockerfile:11-12]().
4. **Standard Base**: Use a standard Linux base image (e.g., `python:3.13-slim`); distroless or `scratch` images are not supported [examples/bring-your-own-container/README.md:80-81]().
5. **Non-root User**: Declare a non-root OCI `USER` for Docker and Podman, such as `app` with UID/GID `1500:1500` [examples/bring-your-own-container/Dockerfile:15-27]().
6. **Writable Workspace**: Prepare `/sandbox` as the workspace and ensure it is writable by the selected identity [examples/bring-your-own-container/README.md:77-78]().

Sources:
- [examples/bring-your-own-container/Dockerfile:11-12]()
- [examples/bring-your-own-container/Dockerfile:15-27]()
- [examples/bring-your-own-container/README.md:46-49]()
- [examples/bring-your-own-container/README.md:49-49]()
- [examples/bring-your-own-container/README.md:77-78]()
- [examples/bring-your-own-container/README.md:80-81]()

### Local Dockerfile Build Flow

When the CLI detects a Dockerfile path via the `--from` flag:
1. **Build**: The CLI builds the image using the local container runtime (Docker or Podman) [e2e/rust/tests/custom_image.rs:83-84]().
2. **Tag**: The image is tagged for the target gateway's compute driver.
3. **Run**: The sandbox is created using the newly built image, injecting the supervisor binary.

Sources:
- [e2e/rust/tests/custom_image.rs:83-84]()

## Supervisor Side-Loading

The `openshell-supervisor` binary is side-loaded into the container at runtime. This ensures that custom images do not need to include OpenShell-specific binaries. The gateway extracts this binary from a supervisor image and caches it in the data directory.

```mermaid
graph TD
    subgraph "GatewayNodeHost"
        CACHE["/var/lib/openshell/openshell/docker-supervisor/.../openshell-supervisor"]
    end

    subgraph "SandboxContainerRuntime"
        subgraph "FileSystem"
            USER_IMG["User Binaries /usr/bin/python"]
            MOUNT["/opt/openshell/bin/openshell-supervisor defined via Dockerfile.supervisor"]
        end
        
        PROC["openshell-supervisor Process PID 1"]
    end

    CACHE -- "Side-loaded via bind-mount" --> MOUNT
    MOUNT -- "Executes as entrypoint" --> PROC
    PROC -- "Spawns agent command" --> USER_IMG
```

Sources:
- [deploy/docker/Dockerfile.supervisor:11-18]()

The `openshell-supervisor` binary is built using a minimal base image specified by `SUPERVISOR_BASE_IMAGE` (`gcr.io/distroless/base-nossl-debian13`), ensuring a minimal runtime footprint [deploy/docker/Dockerfile.supervisor:11-11]().

Sources:
- [deploy/docker/Dockerfile.supervisor:11-11]()

## End-to-End Coverage for Custom Images

OpenShell includes comprehensive end-to-end tests to ensure that custom images function as expected with core sandbox features. These tests cover:

- **Custom Image Creation**: Building a custom image from a `Dockerfile` and verifying its contents and user/group IDs [e2e/rust/tests/custom_image.rs:69-110]().
- **User Identity Enforcement**: Confirming that the sandbox runs processes under the specified non-root user and group from the custom image [e2e/rust/tests/custom_image.rs:107-109]().
- **Filesystem Isolation**: Verifying that the sandbox's filesystem policies are correctly applied and that custom image marker files are accessible [e2e/rust/tests/custom_image.rs:102-105]().
- **Workspace Management**: Testing that the OCI working directory is correctly set and file operations function properly [e2e/rust/tests/custom_image.rs:112-149]().
- **Network Policy Enforcement**: Ensuring L7 policies are enforced correctly for applications running in custom images [e2e/rust/tests/forward_proxy_l7_bypass.rs:96-146](), [e2e/rust/tests/forward_proxy_graphql_l7.rs:132-188](), including dynamic updates [crates/openshell-supervisor-network/src/proxy/relay.rs:144-157]().
- **Provider Credential Injection**: Validating provider credentials injection and resolution [e2e/rust/tests/host_gateway_alias.rs:150-186](), [e2e/rust/tests/proxy_egress_pipeline.rs:131-167]().

These tests use `SandboxGuard` and `ImageGuard` test harnesses [e2e/rust/tests/custom_image.rs:15-16]().

Sources:
- [crates/openshell-supervisor-network/src/proxy/relay.rs:144-157]()
- [e2e/rust/tests/custom_image.rs:15-16]()
- [e2e/rust/tests/custom_image.rs:69-110]()
- [e2e/rust/tests/custom_image.rs:102-105]()
- [e2e/rust/tests/custom_image.rs:107-109]()
- [e2e/rust/tests/custom_image.rs:112-149]()
- [e2e/rust/tests/forward_proxy_graphql_l7.rs:132-188]()
- [e2e/rust/tests/forward_proxy_l7_bypass.rs:96-146]()
- [e2e/rust/tests/host_gateway_alias.rs:150-186]()
- [e2e/rust/tests/proxy_egress_pipeline.rs:131-167]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-ocsf/src/events/http_activity.rs](crates/openshell-ocsf/src/events/http_activity.rs)
- [crates/openshell-ocsf/src/objects/endpoint.rs](crates/openshell-ocsf/src/objects/endpoint.rs)
- [crates/openshell-supervisor-network/src/policy_dns/mod.rs](crates/openshell-supervisor-network/src/policy_dns/mod.rs)
- [crates/openshell-supervisor-network/src/policy_dns/store.rs](crates/openshell-supervisor-network/src/policy_dns/store.rs)
- [crates/openshell-supervisor-network/src/policy_dns/wire.rs](crates/openshell-supervisor-network/src/policy_dns/wire.rs)
- [e2e/rust/tests/transparent_tcp.rs](e2e/rust/tests/transparent_tcp.rs)
- [e2e/rust/tests/upload_create.rs](e2e/rust/tests/upload_create.rs)
- [examples/multi-agent-notepad/.gitignore](examples/multi-agent-notepad/.gitignore)
- [examples/multi-agent-notepad/README.md](examples/multi-agent-notepad/README.md)
- [examples/multi-agent-notepad/demo.sh](examples/multi-agent-notepad/demo.sh)
- [examples/multi-agent-notepad/policy.template.yaml](examples/multi-agent-notepad/policy.template.yaml)
- [examples/multi-agent-notepad/prompts/synthesis.md](examples/multi-agent-notepad/prompts/synthesis.md)
- [examples/multi-agent-notepad/prompts/worker.md](examples/multi-agent-notepad/prompts/worker.md)
- [examples/multi-agent-notepad/runner.sh](examples/multi-agent-notepad/runner.sh)
- [examples/sandbox-policy-quickstart/README.md](examples/sandbox-policy-quickstart/README.md)
- [examples/sandbox-policy-quickstart/demo.sh](examples/sandbox-policy-quickstart/demo.sh)
- [examples/sandbox-policy-quickstart/policy.yaml](examples/sandbox-policy-quickstart/policy.yaml)
- [skills/generate-sandbox-policy/examples.md](skills/generate-sandbox-policy/examples.md)

</details>



This page catalogs the hands-on examples, demonstrations, and step-by-step tutorials provided in the OpenShell repository. These resources illustrate platform capabilities ranging from basic network isolation and fine-grained L7 policy enforcement to complex multi-agent orchestration, private IP routing, local inference interception, and interactive policy debugging.

The primary implementations reside under the `examples/` directory in the repository, while user-facing guides are organized within `docs/get-started/tutorials/` [examples/sandbox-policy-quickstart/README.md:1-6](), [examples/multi-agent-notepad/README.md:1-8]().

---

## Policy Quickstart

The `examples/sandbox-policy-quickstart/` directory provides a concise walkthrough and an automated script (`demo.sh`) demonstrating OpenShell's network policy engine [examples/sandbox-policy-quickstart/README.md:1-18](). The example showcases:
1. **Default-Deny Networking**: All outbound traffic from a newly created sandbox is blocked by default [examples/sandbox-policy-quickstart/README.md:37-47]().
2. **Proxy Interception**: Outbound requests to external endpoints (such as `api.github.com:443`) are intercepted by the sandbox proxy and rejected with an HTTP `403` status if no policy authorizes them [examples/sandbox-policy-quickstart/README.md:43-50]().
3. **Hot-Reload Policy Updates**: The `openshell policy update` command dynamically modifies allowed network endpoints while the sandbox continues running, without requiring container restarts [examples/sandbox-policy-quickstart/README.md:73-108]().
4. **L7 Method Enforcement**: The `rest` protocol analyzer enables TLS termination and fine-grained method restrictions, allowing `GET`, `HEAD`, and `OPTIONS` (via the `read-only` access preset) while blocking `POST`, `PUT`, and `DELETE` [examples/sandbox-policy-quickstart/README.md:83-87](), [examples/sandbox-policy-quickstart/README.md:162-181]().
5. **Audit Logging**: Every permitted or denied attempt is logged as an OCSF network or HTTP activity event inspectable via `openshell logs` [examples/sandbox-policy-quickstart/README.md:58-71](), [examples/sandbox-policy-quickstart/README.md:188-201]().

### Policy Quickstart Flow

The sequence below illustrates the state transitions and components involved during the quickstart execution.

**Policy Quickstart Entity and Control Flow**
```mermaid
sequenceDiagram
    participant NL as "Natural Language Intent ('Allow GitHub read-only')"
    participant CLI as "openshell [CLI Command]"
    participant GW as "run_server() [Gateway]"
    participant Proxy as "SandboxProxy [L7 Interception]"
    participant Opa as "OpaEngine [Policy Evaluation]"
    participant Ext as "api.github.com [External API]"

    NL->>CLI: openshell policy update demo --add-endpoint api.github.com:443:read-only:rest:enforce
    CLI->>GW: Submit policy update gRPC request
    GW->>Opa: Reload policy generation & update OPA rules
    
    Note over CLI,Ext: Sandbox Runtime Execution
    CLI->>Proxy: curl -s https://api.github.com/zen (GET)
    Proxy->>Opa: Evaluate binary path & destination port
    Opa-->>Proxy: ALLOW (read-only rest preset)
    Proxy->>Ext: Forward HTTPS request (TLS terminated)
    Ext-->>Proxy: 200 OK
    Proxy-->>CLI: Response output

    CLI->>Proxy: curl -X POST https://api.github.com/... (POST)
    Proxy->>Opa: Evaluate binary path & destination method
    Opa-->>Proxy: DENY (POST not permitted by read-only)
    Proxy-->>CLI: 403 Forbidden (policy_denied)
```
Sources: [examples/sandbox-policy-quickstart/demo.sh:86-159](), [examples/sandbox-policy-quickstart/README.md:74-108](), [examples/sandbox-policy-quickstart/policy.yaml:13-34]()

---

## Multi-Agent Shared Notepad

The `examples/multi-agent-notepad/` directory demonstrates a Map/Reduce parallel agent pattern where $N$ independent worker sandboxes research sub-topics and commit markdown notes to a shared GitHub repository acting as a durable notepad [examples/multi-agent-notepad/README.md:9-50]().

### Key Implementation Details
- **Durable Shared State**: GitHub branches and file SHAs provide a durable concurrency-controlled store that survives individual sandbox lifecycles [examples/multi-agent-notepad/README.md:16-26]().
- **Concurrency & Conflict Handling**: The runner script incorporates retry loops to manage HTTP `409 Conflict` responses when concurrent agent commits race on ref updates [examples/multi-agent-notepad/README.md:16-20]().
- **Credential Isolation**: Real Codex OAuth tokens and GitHub personal access tokens are stored securely in the gateway credential registry via `openshell provider create`. Sandboxes receive temporary placeholder tokens; the proxy resolves credentials at the network boundary so tokens never reside on the container filesystem [examples/multi-agent-notepad/demo.sh:141-156](), [examples/multi-agent-notepad/README.md:126-136]().

### Multi-Agent Coordination Architecture

**Multi-Agent Notepad Data Flow**
```mermaid
graph TD
    subgraph "Host Orchestrator Space"
        Demo["demo.sh [Host Script]"] -->|1. create_providers()| Gateway["OpenShell Gateway"]
        Demo -->|2. sandbox create --provider| Gateway
    end

    subgraph "Sandbox Worker Instances"
        W1["Sandbox mn-a1"] -->|3. runner.sh execution| C1["Codex Agent Workload"]
        W1 -->|4. HTTPS PUT /contents/runs/| Proxy["SandboxProxy [Credential Injection]"]
    end

    subgraph "External Control Plane"
        Proxy -->|5. Forward with Resolved Token| GitHub["GitHub REST API (Shared Notepad)"]
        GitHub -->|6. Aggregate Notes| Synthesis["Synthesis Agent Sandbox"]
    end
```
Sources: [examples/multi-agent-notepad/demo.sh:13-156](), [examples/multi-agent-notepad/README.md:33-149]()

---

## Jupyter Sandbox

The `examples/jupyter-sandbox/` tutorial showcases running a Jupyter notebook server within an isolated OpenShell sandbox environment [examples/jupyter-sandbox/README.md:1-5]().

### Key Implementation Details
- **Base Image Integration**: Uses standard OCI Jupyter images (`quay.io/jupyter/base-notebook`) encapsulating the Jupyter Server and IPython kernels [examples/jupyter-sandbox/README.md:26-27]().
- **Service Exposure**: The `--expose 8888` CLI option tunnels and publishes the Jupyter service port through the gateway's control plane to a local host endpoint [examples/jupyter-sandbox/README.md:25-30]().
- **Remote Kernel Execution**: Clients execute remote notebooks (`nb execute demo.ipynb`) against the secure sandboxed kernel without exposing raw host resources [examples/jupyter-sandbox/README.md:48-52]().

Sources: [examples/jupyter-sandbox/README.md:1-52](), [examples/jupyter-sandbox/policy.yaml:1-20]()

---

## Agent-Driven Policy Management

The `skills/generate-sandbox-policy/examples.md` specification details how autonomous agents and users can programmatically formulate granular security policies [skills/generate-sandbox-policy/examples.md:1-12]().

### Policy Generation Patterns
- **L4 Pass-Through**: Authorizing raw TCP or TLS traffic to specific destination netblocks without L7 inspection overhead [skills/generate-sandbox-policy/examples.md:15-30]().
- **Read-Only Presets**: Applying REST presets (`access: read-only`) to permit safe read verbs (`GET`, `HEAD`, `OPTIONS`) while restricting mutating operations [skills/generate-sandbox-policy/examples.md:36-57]().
- **Auto-Discovery Workflows**: Agents querying online API specifications or local documentation to derive tight endpoint allowlists rather than relying on broad wildcard permits [skills/generate-sandbox-policy/examples.md:131-175]().

Sources: [skills/generate-sandbox-policy/examples.md:1-175]()

---

## Private IP Routing & Transparent TCP

OpenShell mediates network connections destined for private IP ranges and local services through policy-gated DNS and transparent TCP capture [crates/openshell-supervisor-network/src/policy_dns/mod.rs:9-13]().

### Implementation Mechanics
- **Synthetic Address Allocation**: The `ResolvedEndpointStore` allocates synthetic IPv4/IPv6 addresses (`crates/openshell-supervisor-network/src/policy_dns/store.rs`) for approved domain names.
- **SSRF and Private Range Guardrails**: The proxy inspects resolved target IP addresses against blocked ranges and applies allowed IP exceptions (`allowed_ips`) when authorized by policy rules [crates/openshell-supervisor-network/src/policy_dns/store.rs:140-167](), [e2e/rust/tests/transparent_tcp.rs:115-134]().
- **Musl and Glibc Compatibility**: Specialized DNS probes and test fixtures validate that static binaries using musl or glibc resolver routines correctly resolve domains via the UDP policy DNS broker [e2e/rust/tests/transparent_tcp.rs:26-141]().

Sources: [crates/openshell-supervisor-network/src/policy_dns/mod.rs:9-45](), [crates/openshell-supervisor-network/src/policy_dns/store.rs:1-180](), [e2e/rust/tests/transparent_tcp.rs:1-204]()

---

## Local Inference Routing

OpenShell supports private local inference routing, allowing sandboxed agents to invoke local LLM backends securely without leaking data to public endpoints.

### Key Configurations
- **Ollama Integration**: Routing requests transparently to host-level Ollama instances via `host.openshell.internal:11434` [docs/get-started/tutorials/inference-ollama.mdx:106-130]().
- **LM Studio Integration**: Translating OpenAI-compatible (`/v1/chat/completions`) and Anthropic-compatible (`/v1/messages`) schemas through the gateway proxy when invoking `https://inference.local` [docs/get-started/tutorials/local-inference-lmstudio.mdx:78-187]().

### Natural Language to Code Entity Space: Inference Routing

**Inference Routing Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Intent["'Route agent inference calls to local Qwen model'"]
    end

    subgraph "Sandbox Code Entity Space"
        Code["curl https://inference.local/v1/chat/completions"] --> Proxy["SandboxProxy [L7 Interceptor]"]
    end

    subgraph "Gateway Code Entity Space"
        InfCmd["openshell inference set [CLI Command]"] --> Provider["OpenAI/Anthropic Provider [Data Model]"]
        Provider --> DNS["host.openshell.internal [Resolver]"]
    end

    subgraph "Host Execution Space"
        DNS --> Engine["Ollama / LM Studio [HTTP Server Bindings]"]
    end

    Intent --> Code
    Proxy --> Provider
```
Sources: [docs/get-started/tutorials/inference-ollama.mdx:151-175](), [docs/get-started/tutorials/local-inference-lmstudio.mdx:78-187]()

---

## SPIFFE Token Grant/Exchange Demos

OpenShell architecture supports SPIFFE (Secure Production Identity Framework for Everyone) standards for workload identity attestation:
- **Workload Attestation**: Sandboxes acquire verifiable SPIFFE IDs at startup through bootstrap services.
- **Token Exchange**: Workloads exchange attestation documents for short-lived downstream tokens to authenticate with external APIs.
- **Policy Enforcement**: Policies reference SPIFFE IDs directly in authorization rules for fine-grained identity-based access control.

Sources: [crates/openshell-supervisor-network/src/policy_dns/mod.rs:1-15]()

---

## Transparent TCP Redis

Transparent TCP proxying extends OpenShell's mediation capabilities to raw TCP protocols such as Redis:
- **Connection Interception**: The transparent TCP proxy intercepts traffic destined for Redis ports without requiring application-layer code modifications.
- **Policy Evaluation**: Evaluates connection requests against source binary identity and destination rules.
- **Credential Injection**: Securely injects database passwords or auth tokens into the TCP handshake stream without exposing credentials to the container filesystem.

Sources: [e2e/rust/tests/transparent_tcp.rs:1-140]()

---

## Policy Advisor CTF

The `examples/policy-advisor/` directory contains an interactive Capture-the-Flag style challenge illustrating OpenShell's policy recommendation pipeline in Mechanistic Mode [examples/policy-advisor/README.md:1-3]().

### Workflow Steps
1. **Denial Generation**: A test script (`ctf.py`) attempts unauthorized requests, triggering proxy denials [examples/policy-advisor/README.md:14-15]().
2. **Mechanistic Mapping**: The sandbox mapper aggregates denials and generates structured `PolicyChunk` proposals containing confidence metrics and rationale [examples/policy-advisor/README.md:18-23]().
3. **Interactive TUI Approval**: Users launch `openshell term` to inspect pending policy recommendations and interactively approve or bulk-accept rules [examples/policy-advisor/README.md:26-29]().
4. **Hot-Reload & Retry**: Approved rules merge into active policies via hot reload, allowing subsequent script retries to succeed [examples/policy-advisor/README.md:30-31]().

Sources: [examples/policy-advisor/README.md:1-94]()

---

## Documentation Tutorials

The `docs/get-started/tutorials/` directory provides additional step-by-step guides:
- **First Network Policy**: Introduces default-deny behavior, log inspection, and L7 hot reload [docs/get-started/tutorials/first-network-policy.mdx:11-170]().
- **GitHub Push Access Workflow**: Demonstrates iterative debugging (`Fail -> Diagnose -> Update -> Verify`) and credential injection [docs/get-started/tutorials/github-sandbox.mdx:11-135]().
- **VSCode Remote Sandbox**: Configures remote IDE development over secure SSH proxy tunnels [examples/vscode-remote-sandbox.md:1-50]().
- **Docker Compose Gateway**: Guides local multi-service deployments running gateways and agent sandboxes [docs/get-started/tutorials/docker-compose.mdx:1-45]().

Sources: [docs/get-started/tutorials/index.mdx:13-45](), [examples/vscode-remote-sandbox.md:1-21]()

---

## Summary of Cataloged Examples and Tutorials

| Resource | Primary Purpose | Key Commands & Files |
| :--- | :--- | :--- |
| **Policy Quickstart** | L7 read-only REST enforcement walk-through | `openshell sandbox create`, `openshell policy update` [examples/sandbox-policy-quickstart/README.md:1-20]() |
| **Multi-Agent Notepad** | Parallel agent research coordinated via GitHub | `demo.sh`, `runner.sh` [examples/multi-agent-notepad/README.md:33-70]() |
| **Jupyter Sandbox** | Running notebooks securely in isolated runtimes | `openshell sandbox create --expose` [examples/jupyter-sandbox/README.md:1-30]() |
| **Agent-Driven Policy** | Generating tight specifications from intent | `skills/generate-sandbox-policy/examples.md` [skills/generate-sandbox-policy/examples.md:1-30]() |
| **Private IP & TCP** | Secure routing for internal endpoints and Redis | `e2e/rust/tests/transparent_tcp.rs` [e2e/rust/tests/transparent_tcp.rs:1-140]() |
| **Local Inference** | Private LLM routing via Ollama and LM Studio | `docs/get-started/tutorials/inference-ollama.mdx` [docs/get-started/tutorials/inference-ollama.mdx:100-175]() |
| **SPIFFE Demos** | Workload identity attestation and token exchange | Architecture specifications [crates/openshell-supervisor-network/src/policy_dns/mod.rs:1-10]() |
| **Policy Advisor CTF** | Interactive policy recommendation and TUI workflow | `openshell term`, `examples/policy-advisor/` [examples/policy-advisor/README.md:1-94]() |
| **Docs Tutorials** | Getting started, VSCode remote, and Docker Compose | `docs/get-started/tutorials/` [docs/get-started/tutorials/index.mdx:1-45]() |

Sources: [docs/get-started/tutorials/index.mdx:13-45](), [examples/sandbox-policy-quickstart/README.md:1-20](), [examples/multi-agent-notepad/README.md:33-70](), [examples/policy-advisor/README.md:1-94]()

---

# Page: Cloud Provider Integrations

# Cloud Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-core/src/net.rs](crates/openshell-core/src/net.rs)
- [crates/openshell-core/src/provider_credentials.rs](crates/openshell-core/src/provider_credentials.rs)
- [crates/openshell-core/src/secrets.rs](crates/openshell-core/src/secrets.rs)
- [crates/openshell-policy/src/lib.rs](crates/openshell-policy/src/lib.rs)
- [crates/openshell-policy/src/merge.rs](crates/openshell-policy/src/merge.rs)
- [crates/openshell-providers/src/profiles.rs](crates/openshell-providers/src/profiles.rs)
- [crates/openshell-sandbox/src/mechanistic_mapper.rs](crates/openshell-sandbox/src/mechanistic_mapper.rs)
- [docs/how-it-works/providers/overview.mdx](docs/how-it-works/providers/overview.mdx)
- [docs/how-it-works/workspaces.mdx](docs/how-it-works/workspaces.mdx)
- [docs/kubernetes/workspaces.mdx](docs/kubernetes/workspaces.mdx)
- [e2e/python/test_sandbox_policy.py](e2e/python/test_sandbox_policy.py)
- [e2e/python/test_sandbox_providers.py](e2e/python/test_sandbox_providers.py)
- [proto/sandbox.proto](proto/sandbox.proto)
- [sdk/go/proto/sandboxv1/sandbox.pb.go](sdk/go/proto/sandboxv1/sandbox.pb.go)

</details>



OpenShell provides specialized integrations for major cloud providers to ensure secure, authenticated access to AI services and infrastructure from within sandboxed environments. These integrations handle complex credential signing (AWS SigV4), dynamic token injection and metadata emulation (Google Cloud ADC), protocol-aware routing (Vertex AI), and declarative configuration via the provider profiles and the `providers/` YAML registry.

## Overview of Integration Components

The integration system bridges the gap between raw cloud credentials and the sandbox's local interfaces. It consists of three primary layers:

1.  **Provider Registry and Profiles**: A centralized plugin system in `openshell-providers` that handles discovery of credentials and parsing of declarative provider type profiles [crates/openshell-providers/src/lib.rs:102-125](), [crates/openshell-providers/src/profiles.rs:4-18]().
2.  **Inference Routing**: The `inference.local` routing subsystem that intercepts LLM calls and applies cloud-specific auth and path transformations [crates/openshell-server/src/inference.rs:43-57]().
3.  **Credential Resolver**: A security layer managed by `ProviderCredentialState` and `SecretResolver` that handles secret placeholders, preventing raw keys from leaking into logs or persistent storage [crates/openshell-core/src/provider_credentials.rs:19-25](), [crates/openshell-core/src/secrets.rs:183-192]().

### Integration Data Flow

The following diagram illustrates how a request from a sandbox to `inference.local` is transformed into an authenticated cloud provider request using the internal routing logic.

**Diagram: Inference Request Transformation Flow**
```mermaid
graph TD
    subgraph SandboxSpace ["Sandbox Space"]
        Agent["AI Agent / SDK"] --> InfLocal["https://inference.local"]
    end

    subgraph OpenShellRouter ["openshell-router (Code Entity Space)"]
        InfLocal -- "Intercepted" --> RouterProxy["Router::proxy_with_candidates_streaming"]
        RouterProxy -- "ResolvedRoute" --> BackendPrepare["backend::proxy_to_backend"]
        BackendPrepare -- "Apply AuthHeader" --> AuthInj["AuthHeader (Bearer/Custom/None)"]
        BackendPrepare -- "Transform Path" --> PathRew["Vertex Path Rewrite"]
    end

    subgraph CloudEndpoints ["Cloud Provider Endpoints"]
        AuthInj -- "Bearer/Custom" --> Vertex["Google Vertex AI"]
        PathRew -- "model_in_path: true" --> Vertex
        AuthInj -- "None (SigV4 Pending)" --> Bedrock["AWS Bedrock (Bridge Mode)"]
    end
```
Sources: [crates/openshell-router/src/lib.rs:61-99](), [crates/openshell-router/src/backend.rs:183-205](), [crates/openshell-core/src/inference.rs:16-30]()

---

## The Providers YAML Registry and Profiles

OpenShell manages provider types and credentials through a declarative schema parsed by `openshell-providers` and exposed via gRPC management RPCs.

### Profile Structure and Validation
Provider profiles are defined in YAML configuration files or imported dynamically via `ImportProviderProfiles` [e2e/python/test_sandbox_providers.py:140-153](). Each profile specifies:
*   **Identity and Metadata**: A unique `id`, `display_name`, `description`, and `category` (such as inference or storage) [crates/openshell-profiles/src/profiles.rs:169-174]().
*   **Credential Definitions**: A list of credential descriptors (`ProviderProfileCredential`) mapping required environment variables, authentication styles (`auth_style`), and header injection names (`header_name`) [crates/openshell-profiles/src/profiles.rs:175-184]().
*   **Endpoint Bindings**: Associated `NetworkEndpoint` declarations enforcing security modes, allowed binaries, and TLS configurations [crates/openshell-profiles/src/profiles.rs:185-200]().

Validation logic in `openshell-providers` ensures duplicate profile IDs are rejected, credential environment variables do not overlap improperly, and endpoint configurations satisfy L7 semantic rules [crates/openshell-providers/src/profiles.rs:33-59]().

Sources: [crates/openshell-providers/src/profiles.rs:4-59](), [e2e/python/test_sandbox_providers.py:140-153]()

---

## Credential Discovery, Placeholders, and Injection

OpenShell uses a strict "placeholder" system to prevent raw secrets from ever being persisted in the sandbox specification or visible in cleartext within the sandbox environment unless explicitly resolved by the supervisor.

### Placeholder Visibility
Sandbox child processes see provider environment variables as placeholders rather than raw secrets.
*   **Placeholder Format**: `openshell:resolve:env:<KEY>` [e2e/python/test_sandbox_providers.py:41-48]()
*   **Resolution**: The `SecretResolver` manages these placeholders, ensuring that the redacted target is used for logging while the resolved target is used exclusively for upstream forwarding [crates/openshell-core/src/secrets.rs:157-192]().

### Provider Registry and Plugins
The `ProviderRegistry` manages different cloud and service plugins. Each plugin discovers credentials from the local environment and injects specific environment variables into the sandbox [crates/openshell-providers/src/lib.rs:59-79]().

| Provider ID | Discovery Strategy | Credential Env Vars |
| :--- | :--- | :--- |
| `google-vertex-ai` | `VertexProvider` | `GOOGLE_VERTEX_AI_TOKEN`, `VERTEX_AI_TOKEN` [crates/openshell-core/src/inference.rs:115-120]() |
| `anthropic` | `SPEC` | `ANTHROPIC_API_KEY` [crates/openshell-core/src/inference.rs:100-104]() |
| `openai` | `SPEC` | `OPENAI_API_KEY` [crates/openshell-core/src/inference.rs:89-93]() |
| `nvidia` | `SPEC` | `NVIDIA_API_KEY` [crates/openshell-core/src/inference.rs:158-162]() |
| `aws-bedrock` | `Generic` | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` (deferred) [crates/openshell-core/src/inference.rs:87-88]() |

Sources: [crates/openshell-providers/src/lib.rs:107-125](), [crates/openshell-core/src/inference.rs:89-165]()

---

## Google Cloud Integration and Metadata Emulation

The `google-cloud` provider enables sandboxes to access Google Cloud APIs (e.g., Cloud Storage, BigQuery, Vertex AI) with native GCP credentials by emulating the GCE metadata server and injecting credential placeholders.

### Authentication Flows
OpenShell supports two primary authentication flows for Google Cloud:

1.  **Application Default Credentials (gcloud ADC)**:
    *   The gateway exchanges a refresh token for short-lived access tokens.
    *   Configured using `--from-gcloud-adc` or by manually providing `client_id`, `client_secret`, and `refresh_token` for the `oauth2-refresh-token` strategy [docs/how-it-works/providers/google.mdx:38-81]().
2.  **Service Account Key**:
    *   The gateway signs JWTs and exchanges them for access tokens using the `google-service-account-jwt` strategy.
    *   Requires `client_email` and `private_key` from a service account JSON key file [docs/how-it-works/providers/google.mdx:88-110]().

### Configuration Keys
The following configuration keys can be set with `--config key=value` during provider creation:

| Key | Description | Example |
|-----|-------------|---------|
| `project_id` | GCP project ID | `my-project-123` |
| `region` | GCP region | `us-central1` |
| `service_account_email` | Optional SA email for metadata endpoint | `sa@proj.iam.gserviceaccount.com` |

Sources: [docs/how-it-works/providers/google.mdx:113-121](), [crates/openshell-core/src/google_cloud.rs:39-46]()

### How it Works: GCE Metadata Server Emulation
When a sandbox starts with the `google-cloud` provider:
1.  The gateway mints a fresh GCP access token and stores it in the sandbox proxy's credential resolver [docs/how-it-works/providers/google.mdx:129-130]().
2.  The sandbox relays HTTP requests to the reserved `127.0.0.1:8174` metadata endpoint. The supervisor emulates the GCE instance metadata API and serves credential placeholders to GCP SDKs [docs/how-it-works/providers/google.mdx:131-134]().
    *   The `openshell-supervisor-network::google_cloud_metadata` module implements this emulation [crates/openshell-supervisor-network/src/google_cloud_metadata.rs:1-14]().
    *   The `METADATA_LOOPBACK_ADDR` constant defines the reserved loopback address [crates/openshell-core/src/google_cloud.rs:19]().
    *   Requests to this address are handled by `handle_forward_request` in the supervisor [crates/openshell-supervisor-network/src/google_cloud_metadata.rs:53-65]().
3.  When an SDK makes an API call, it sends the placeholder in the `Authorization` header. The sandbox proxy TLS-terminates the connection, resolves the placeholder to the real token, and forwards the request to GCP [docs/how-it-works/providers/google.mdx:135-138]().
4.  The gateway automatically refreshes tokens before expiry, and the proxy's resolver is updated atomically [docs/how-it-works/providers/google.mdx:139-141]().

### Injected Environment Variables
The `google-cloud` provider automatically injects several environment variables into the sandbox:

| Variable | Value | Purpose |
|----------|-------|---------|
| `GCE_METADATA_HOST` | `127.0.0.1:8174` | GCP SDK metadata discovery (supervisor emulator) |
| `GCE_METADATA_IP` | `127.0.0.1:8174` | Python `google-auth` ping detection |
| `METADATA_SERVER_DETECTION` | `assume-present` | Node.js `gcp-metadata` skip detection |
| `GCP_PROJECT_ID` | from `project_id` config | GCP SDK project |
| `GOOGLE_CLOUD_PROJECT` | from `project_id` config | Alternative project var |
| `CLOUD_ML_REGION` | from `region` config | GCP region |
| `GCP_LOCATION` | from `region` config | Alternative region var |

Sources: [docs/how-it-works/providers/google.mdx:167-175](), [crates/openshell-core/src/google_cloud.rs:29-35](), [crates/openshell-core/src/google_cloud.rs:73-86]()

---

## AWS SigV4 Signing for Bedrock and S3

OpenShell supports AWS SigV4 signing for services like Bedrock and S3. This is handled by the `openshell-supervisor-network::sigv4` module [crates/openshell-supervisor-network/src/lib.rs:23](). The supervisor intercepts requests to AWS endpoints and applies the necessary SigV4 headers using credentials managed by the gateway. This ensures that sandboxed applications can interact with AWS services without directly handling AWS access keys or secret keys.

Sources: [crates/openshell-supervisor-network/src/lib.rs:20-26]()

---

## Vertex AI Routing and Model Path Transformations

Vertex AI requires specialized handling because the model ID is often part of the URL path rather than the request body, and it uses Google Cloud IAM tokens.

*   **Endpoint Resolution**: The base URL is dynamically constructed using `VERTEX_AI_PROJECT_ID` and `VERTEX_AI_REGION` [crates/openshell-core/src/inference.rs:122-126](). These are derived from the provider's configuration [crates/openshell-providers/src/lib.rs:28-36]().
*   **Path Rewriting**: If `model_in_path` is true, the router embeds the model identifier into the URL [crates/openshell-router/src/config.rs:55-56]().
*   **Anthropic on Vertex**: Special logic strips `anthropic-beta` headers and `context_management` body fields which Vertex AI's strict Pydantic validation rejects [crates/openshell-router/src/backend.rs:85-93](), [crates/openshell-router/src/backend.rs:139-155]().

The `VertexProvider` plugin in `openshell-providers` is responsible for injecting Vertex-specific environment variables into the sandbox [crates/openshell-providers/src/lib.rs:94-95]().

Sources: [crates/openshell-core/src/inference.rs:122-126](), [crates/openshell-router/src/config.rs:55-56](), [crates/openshell-router/src/backend.rs:85-155]()

---

## Implementation Details: Code Entities

The integration relies on `InferenceService` to resolve bundles and the `Router` to execute the proxy logic, backed by credential state machines.

**Diagram: Provider Management and Resolution**
```mermaid
classDiagram
    class InferenceService {
        +get_inference_bundle()
        +set_inference_route()
    }

    class ResolvedRoute {
        +String endpoint
        +String api_key
        +AuthHeader auth
        +bool model_in_path
    }

    class SecretResolver {
        +from_provider_env_for_revision()
        +resolve_placeholders()
    }

    class ProviderRegistry {
        +discover_existing()
        +inject_env()
    }

    InferenceService ..> ResolvedRoute : "resolves"
    ResolvedRoute --> AuthHeader : "uses"
    SecretResolver ..> ResolvedRoute : "provides api_key"
    ProviderRegistry ..> InferenceService : "supplies metadata"
```
Sources: [crates/openshell-server/src/inference.rs:67-91](), [crates/openshell-router/src/config.rs:40-60](), [crates/openshell-providers/src/lib.rs:102-125]()

### Inference Route Configuration
Users configure routing via gRPC, which persists `InferenceRouteConfig` objects in the store [proto/inference.proto:59-66]().
*   **Route Names**: Standard routes include `inference.local` (user-facing) and `sandbox-system` (internal) [crates/openshell-server/src/inference.rs:43-44]().
*   **Verification**: The server can synchronously verify the upstream endpoint before persisting the route [proto/inference.proto:84-85](), [crates/openshell-router/src/backend.rs:10-11]().

Sources: [crates/openshell-server/src/inference.rs:1-141](), [crates/openshell-router/src/backend.rs:1-182](), [proto/inference.proto:59-66]()

---

# Page: Agent Launcher System (scripts/agents)

# Agent Launcher System (scripts/agents)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/launch-openshell-gator/SKILL.md](.agents/skills/launch-openshell-gator/SKILL.md)
- [.claude/agents/principal-engineer-reviewer.md](.claude/agents/principal-engineer-reviewer.md)
- [scripts/agents/README.md](scripts/agents/README.md)
- [scripts/agents/gator/Dockerfile](scripts/agents/gator/Dockerfile)
- [scripts/agents/gator/README.md](scripts/agents/gator/README.md)
- [scripts/agents/gator/agent.yaml](scripts/agents/gator/agent.yaml)
- [scripts/agents/gator/bin/gh](scripts/agents/gator/bin/gh)
- [scripts/agents/gator/bin/gh_guard_test.sh](scripts/agents/gator/bin/gh_guard_test.sh)
- [scripts/agents/gator/bin/review_feedback_ledger_test.sh](scripts/agents/gator/bin/review_feedback_ledger_test.sh)
- [scripts/agents/gator/prompts/gator.md](scripts/agents/gator/prompts/gator.md)
- [scripts/agents/gator/skills/gator-gate/SKILL.md](scripts/agents/gator/skills/gator-gate/SKILL.md)
- [scripts/agents/gator/skills/gator-gate/references/review-findings-schema.md](scripts/agents/gator/skills/gator-gate/references/review-findings-schema.md)
- [scripts/agents/image.sh](scripts/agents/image.sh)
- [scripts/agents/image_test.sh](scripts/agents/image_test.sh)
- [scripts/agents/run.sh](scripts/agents/run.sh)
- [scripts/agents/run_test.sh](scripts/agents/run_test.sh)
- [scripts/agents/runtime/harnesses/codex/exec_test.sh](scripts/agents/runtime/harnesses/codex/exec_test.sh)
- [scripts/agents/runtime/launch.sh](scripts/agents/runtime/launch.sh)
- [scripts/agents/runtime/launch_test.sh](scripts/agents/runtime/launch_test.sh)
- [scripts/agents/runtime/supervisor.sh](scripts/agents/runtime/supervisor.sh)
- [scripts/agents/runtime/supervisor_test.sh](scripts/agents/runtime/supervisor_test.sh)

</details>



The Agent Launcher System provides a manifest-driven framework for packaging, deploying, and supervising headless AI agents within OpenShell sandboxes. It bridges host-side credential management and local tooling builds with secure, isolated execution in OpenShell sandboxes.

Sources: [scripts/agents/README.md:1-25](), [scripts/agents/run.sh:1-50]()

## 1. Overview & Core Architecture

The launcher system consists of a generic host orchestrator script (`run.sh`), declarative agent manifests (`agent.yaml`), an in-sandbox runtime supervisor (`supervisor.sh`), modular harness adapters, and agent-specific payloads such as skills and subagents [scripts/agents/README.md:1-24]().

### Core Components Table

| Component | Code Entity Path | Responsibility |
| :--- | :--- | :--- |
| **Launcher Orchestrator** | `scripts/agents/run.sh` [scripts/agents/run.sh:1-50]() | Host-side entrypoint. Parses manifests, injects gateway providers, builds/selects sandbox images, and initiates sandbox creation. |
| **Agent Manifest** | `scripts/agents/<agent>/agent.yaml` [scripts/agents/gator/agent.yaml:1-94]() | Declarative specification of agent identity, payload version, sandbox defaults, harness settings, providers, skills, and subagents. |
| **Runtime Entrypoint** | `scripts/agents/runtime/entrypoint.sh` [scripts/agents/README.md:13-14]() | Container startup entrypoint that initializes the environment and delegates to the supervisor. |
| **Supervisor** | `scripts/agents/runtime/supervisor.sh` [scripts/agents/README.md:13-15]() | Manages bounded harness execution loops, handles run modes (`once` vs `watch`), backoff, and result telemetry. |
| **Harness Adapters** | `scripts/agents/runtime/harnesses/<name>/` [scripts/agents/README.md:13-18]() | Runtime-specific integration scripts (e.g., `codex/exec.sh`) that configure local CLI auth and invoke model interactions. |

Sources: [scripts/agents/run.sh:1-50](), [scripts/agents/gator/agent.yaml:1-94](), [scripts/agents/README.md:1-24]()

---

## 2. Manifest Configuration (`agent.yaml`)

Agents are defined by an `agent.yaml` manifest that dictates runtime parameters without embedding raw execution logic [scripts/agents/README.md:38-64]().

*   `id`, `display_name`, `description`: Human and runtime identity fields [scripts/agents/README.md:38-43]().
*   `payload_version`: An integer version token used by watchers to detect stale sandbox binaries [scripts/agents/gator/agent.yaml:4-5](), [scripts/agents/gator/prompts/gator.md:16-23]().
*   `sandbox`: Defines the sandbox name prefix (DNS-1123 label, max 19 characters), target gateway, and source image/Dockerfile (`from: agent://.`) [scripts/agents/README.md:32-36, 44-46]().
*   `harness`: Sets the default harness (`codex`) and parameters like model name and reasoning level [scripts/agents/gator/agent.yaml:14-20]().
*   `runtime`: Configures execution mode (`once` or `watch`), polling intervals, and transient failure limits [scripts/agents/gator/agent.yaml:21-25]().
*   `providers`: Maps external host-side credentials (via commands or files) to environment variables injected into the sandbox [scripts/agents/gator/agent.yaml:35-77]().
*   `skills` & `subagents`: Declares Markdown skill files and secondary agent definitions (e.g., `principal-engineer-reviewer.md`) baked into the payload [scripts/agents/gator/agent.yaml:78-94]().

Sources: [scripts/agents/gator/agent.yaml:1-94](), [scripts/agents/README.md:38-64]()

---

## 3. Host-to-Sandbox Data Flow & Injection

The launcher translates natural-language execution requests and host authentication material into structured container images and gateway provider bindings.

### Diagram: Host-to-Sandbox Launcher Pipeline
```mermaid
graph TD
    UserCmd["UserPrompt: scripts/agents/run.sh"] --> LoadManifest["ManifestParser: agent.yaml"]
    LoadManifest --> ResolveCreds["CredentialResolver: gh auth token / auth.json"]
    ResolveCreds --> GatewayAPI["GatewayClient: openshell provider create"]
    LoadManifest --> BuildPayload["PayloadBuilder: /etc/openshell/agent-payload"]
    BuildPayload --> DockerBuild["ImageBuilder: docker build / openshell sandbox create"]
    GatewayAPI --> SandboxLaunch["SandboxRuntime: openshell sandbox create"]
    DockerBuild --> SandboxLaunch
    SandboxLaunch --> Entrypoint["RuntimeEntrypoint: entrypoint.sh"]
    Entrypoint --> Supervisor["RuntimeSupervisor: supervisor.sh"]
    Supervisor --> Harness["HarnessAdapter: harnesses/codex/exec.sh"]

    subgraph "Natural Language & Host Space"
        UserCmd
        ResolveCreds
    end

    subgraph "Code Entity Space"
        LoadManifest
        GatewayAPI
        BuildPayload
        DockerBuild
        SandboxLaunch
        Entrypoint
        Supervisor
        Harness
    end
```
Sources: [scripts/agents/run.sh:1-201](), [scripts/agents/README.md:65-113](), [scripts/agents/gator/README.md:22-48]()

---

## 4. Runtime Modes and Supervision

Agents operate under two primary execution patterns handled by `supervisor.sh` [scripts/agents/README.md:114-140]().

*   **`once` Mode**: Executes a single bounded harness reconciliation cycle and exits with the harness status code, destroying the sandbox unless `--keep` is specified [scripts/agents/run.sh:141-144](), [scripts/agents/README.md:116-119]().
*   **`watch` Mode**: Keeps the sandbox alive while repeatedly running bounded cycles separated by `poll_interval_seconds` [scripts/agents/gator/agent.yaml:22-23](), [scripts/agents/README.md:120-125](). 
*   **Result Sentinels**: Harness cycles report status via a JSON line payload emitted to stdout: `OPENSHELL_AGENT_RESULT {"status":"waiting","next_poll_seconds":900,"reason":"checks_pending","notes":"..."}` [scripts/agents/gator/prompts/gator.md:25-28](), [scripts/agents/README.md:124-127]().
*   **Resiliency**: Transient transport or subagent failures return `transient_failure`, causing the supervisor to back off and retry without terminating the watch session [scripts/agents/gator/skills/gator-gate/SKILL.md:33-35](), [scripts/agents/README.md:134-140]().

Sources: [scripts/agents/run.sh:141-161](), [scripts/agents/gator/agent.yaml:21-25](), [scripts/agents/gator/prompts/gator.md:22-30](), [scripts/agents/README.md:114-140]()

---

## 5. Reference Implementation — Gator Agent

The **Gator Agent** (`scripts/agents/gator/`) serves as the canonical implementation for automated GitHub issue and pull request validation, using the `gator-gate` skill state machine [scripts/agents/gator/README.md:1-4](), [scripts/agents/gator/skills/gator-gate/SKILL.md:1-11]().

### Gator Subsystems and Binaries
*   **`gh` Wrapper & Guard (`scripts/agents/gator/bin/gh`)**: Intercepts GitHub CLI API calls to enforce the one-disposition-per-head-SHA rule, prepends the mandatory `> **gator-agent**` comment marker, and rejects duplicate or stale comments [scripts/agents/gator/bin/gh:9-10, 145-191]().
*   **`review-feedback-ledger` (`scripts/agents/gator/bin/review-feedback-ledger`)**: Builds a tree-aware review history tracking resolved vs open findings across commits via GitHub GraphQL APIs [scripts/agents/gator/README.md:32-33](), [scripts/agents/gator/bin/review_feedback_ledger_test.sh:15-148]().
*   **`validate-review-findings` (`scripts/agents/gator/bin/validate-review-findings`)**: Enforces structured JSON schemas for review findings, verifying reachability and concrete evidence [scripts/agents/gator/README.md:34-35](), [scripts/agents/gator/skills/gator-gate/references/review-findings-schema.md:16-38]().
*   **`resolve-gator-review-threads` (`scripts/agents/gator/bin/resolve-gator-review-threads`)**: Resolves addressed Gator-owned review threads by ledger finding ID [scripts/agents/gator/README.md:33]().
*   **`principal-engineer-reviewer` Subagent (`.claude/agents/principal-engineer-reviewer.md`)**: Injected via the `REVIEWER_COMMAND` environment variable to conduct deterministic code audits [scripts/agents/gator/agent.yaml:88-93](), [scripts/agents/gator/prompts/gator.md:36]().

### Diagram: Gator Review Execution Flow
```mermaid
graph TD
    Supervisor["RuntimeSupervisor: supervisor.sh"] --> GatorPrompt["PromptTemplate: prompts/gator.md"]
    GatorPrompt --> GatorSkill["AgentSkill: gator-gate/SKILL.md"]
    GatorSkill --> Ledger["ReviewLedger: review-feedback-ledger"]
    Ledger --> ReviewerSub["SubAgent: principal-engineer-reviewer.md"]
    ReviewerSub --> Validation["FindingValidator: validate-review-findings"]
    Validation --> GHGuard["GitHubWrapper: bin/gh"]
    GHGuard --> GHApi["GitHubAPI: REST/GraphQL"]
    GatorSkill --> ThreadResolver["ThreadResolver: resolve-gator-review-threads"]
    ThreadResolver --> GHApi

    subgraph "In-Sandbox Execution Space"
        Supervisor
        GatorPrompt
        GatorSkill
        Ledger
        ReviewerSub
        Validation
        GHGuard
        ThreadResolver
    end

    subgraph "External Control Plane"
        GHApi
    end
```
Sources: [scripts/agents/gator/agent.yaml:88-94](), [scripts/agents/gator/bin/gh:1-191](), [scripts/agents/gator/prompts/gator.md:1-39](), [scripts/agents/gator/README.md:32-35](), [scripts/agents/gator/skills/gator-gate/SKILL.md:1-35](), [scripts/agents/gator/bin/review_feedback_ledger_test.sh:15-148](), [scripts/agents/gator/skills/gator-gate/references/review-findings-schema.md:16-38]()

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/build-from-issue/SKILL.md](.agents/skills/build-from-issue/SKILL.md)
- [.agents/skills/create-github-issue/SKILL.md](.agents/skills/create-github-issue/SKILL.md)
- [.agents/skills/create-github-pr/SKILL.md](.agents/skills/create-github-pr/SKILL.md)
- [.agents/skills/create-spike/SKILL.md](.agents/skills/create-spike/SKILL.md)
- [.agents/skills/fix-security-issue/SKILL.md](.agents/skills/fix-security-issue/SKILL.md)
- [.agents/skills/review-github-pr/SKILL.md](.agents/skills/review-github-pr/SKILL.md)
- [.agents/skills/review-security-issue/SKILL.md](.agents/skills/review-security-issue/SKILL.md)
- [.agents/skills/sync-agent-infra/SKILL.md](.agents/skills/sync-agent-infra/SKILL.md)
- [.agents/skills/triage-issue/SKILL.md](.agents/skills/triage-issue/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page provides an overview of OpenShell's development model and contribution process. OpenShell is built **agent-first**: the project uses AI agents as primary contributors and designs systems to support both human and AI collaboration [CONTRIBUTING.md:1-4](). This page introduces the contribution workflow, vouch system, development setup, and quality gates.

For specific development setup instructions, see [Development Environment and mise Tasks](#11.1). For details on agent skills and workflow automation, see [Agent-First Development Model and Skills](#11.2). For the RFC process, see [RFC Process](#11.5).

---

## Agent-First Development Philosophy

OpenShell is built with an agent-first approach: we design systems and use AI agents to implement them. This is not "vibe coding" — it's a deliberate architecture where agents are first-class contributors with specialized skills and workflow chains [CONTRIBUTING.md:1-4](), [AGENTS.md:7-10]().

**The Critical Rule**: You must understand your code. Using AI agents to write code is not just acceptable, it's how this project works. But you must be able to explain what your changes do and how they interact with the rest of the system. If you can't, don't submit it [CONTRIBUTING.md:5-9]().

This rule is enforced during code review. Submitting agent-generated code without understanding it — regardless of how clean it looks — wastes maintainer time and will result in your PR being closed [CONTRIBUTING.md:5-9]().

**Key Documents**:
- `CONTRIBUTING.md` — Human-facing contribution guide [CONTRIBUTING.md:1-87]().
- `AGENTS.md` — Agent-facing instructions (injected into agent context) [AGENTS.md:1-115]().

For more details, see [Agent-First Development Model and Skills](#11.2).

Sources: [CONTRIBUTING.md:1-87](), [AGENTS.md:1-115]()

---

## Contribution Workflow Overview

### Natural Language to Code Entity Mapping: Workflow Execution
This diagram bridges the high-level contribution stages to the specific GitHub Action files and scripts that execute them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["Vouch Request"]
        Triage["Issue Triage"]
        Dev["Development"]
        Check["Vouch Check"]
        CI["CI Validation"]
    end

    subgraph "Code Entity Space"
        VCmd[".github/workflows/vouch-command.yml"]
        VCheck[".github/workflows/vouch-check.yml"]
        ITriage[".github/workflows/issue-triage.yml"]
        HLint[".github/workflows/helm-lint.yml"]
        VFile[".github/VOUCHED.td"]
    end

    Req --> VCmd
    VCmd --> VFile
    Triage --> ITriage
    Dev --> VCheck
    VCheck --> VFile
    VFile --> CI
    CI --> HLint
```

**Workflow States**:
1. **Vouch Request** — External contributors open a discussion requesting vouch approval [CONTRIBUTING.md:21-32]().
2. **Issue Triage** — The `triage-issue` skill is used to assess community issues, validate technical claims, and prepare valid work for human disposition [.agents/skills/triage-issue/SKILL.md:1-10]().
3. **Development** — Contributors work with agent skills to explore and implement [CONTRIBUTING.md:11-20]().
4. **Vouch Check** — Automated check against `VOUCHED.td` to prevent spam from unvouched users [CONTRIBUTING.md:21-32]().
5. **CI Run** — Workflows like `helm-lint.yml` run specialized linting and unit tests [.github/workflows/stale.yml:1-58]().

For detailed workflow sequences, see [Vouch System and PR Workflows](#11.3).

Sources: [CONTRIBUTING.md:11-32](), [.agents/skills/triage-issue/SKILL.md:1-10](), [.github/workflows/stale.yml:1-58]()

---

## The Vouch System

OpenShell uses a **vouch system** for first-time contributors. This exists because AI makes it trivial to generate plausible-looking but low-quality contributions, and we can no longer trust by default [CONTRIBUTING.md:21-24]().

**Vouch Process**:
1. **Request Vouch** — Contributor opens a Vouch Request discussion in their own words [CONTRIBUTING.md:25-30]().
2. **Approval** — A maintainer comments `/vouch` if the request is approved [CONTRIBUTING.md:25-30]().
3. **Automated Update** — The `vouch-command` workflow appends the username to `.github/VOUCHED.td` [AGENTS.md:1-71]().
4. **PR Gate** — The `vouch-check` workflow auto-closes PRs from unvouched users [CONTRIBUTING.md:31-33]().

For details on the vouch request process, see [Vouch System and PR Workflows](#11.3).

Sources: [CONTRIBUTING.md:21-33](), [AGENTS.md:1-71]()

---

## Development Environment Components

### Code Entity Mapping: Local Dev Stack
This diagram maps local development concepts to the specific configuration files and scripts used in the repo.

```mermaid
graph TD
    subgraph "Tooling & Config"
        MT["mise.toml"]
        MLock["mise.lock"]
        TDir["tasks/*.toml"]
    end

    subgraph "Execution Helpers"
        OSB["scripts/bin/openshell"]
        KBS["kubectl"]
        UV["uv"]
    end

    subgraph "Source Crates"
        CLI["crates/openshell-cli/"]
        Srv["crates/openshell-server/"]
        Sbx["crates/openshell-sandbox/"]
    end

    MT --> TDir
    MT --> MLock
    OSB --> CLI
    MT -- "installs" --> KBS
    MT -- "installs" --> UV
    UV -- "manages" --> VEnv[".venv"]
```

**Tool Management**: OpenShell uses [mise](https://mise.jdx.dev/) to manage development tools. `mise.toml` declares tool versions (e.g., Python, Rust, Go). Consistency is maintained via `mise.lock` [README.md:54-88]().

**Task System**: Tasks are defined in `tasks/*.toml` (e.g., CI and build tasks) and included in the mise configuration [AGENTS.md:1-71]().

For environment setup and mise task details, see [Development Environment and mise Tasks](#11.1).

Sources: [README.md:54-88](), [AGENTS.md:1-71]()

---

## Agent Skills Architecture

Agent skills live in `.agents/skills/`. Your agent's harness can discover and load them natively to assist with development tasks [CONTRIBUTING.md:77-88](), [AGENTS.md:11-20]().

**Key Skills**:
- `triage-issue`: Assess and route community-filed issues [.agents/skills/triage-issue/SKILL.md:1-10]().
- `build-from-issue`: Plan and implement work from a GitHub issue [.agents/skills/build-from-issue/SKILL.md:1-10]().
- `create-spike`: Investigate a problem and produce a structured issue [.agents/skills/create-spike/SKILL.md:1-10]().
- `create-github-issue`: Create well-structured GitHub issues [.agents/skills/create-github-issue/SKILL.md:1-10]().
- `create-github-pr`: Create GitHub pull requests [.agents/skills/create-github-pr/SKILL.md:1-10]().
- `openshell-cli`: CLI usage, sandbox lifecycle, provider management, and BYOC workflows [CONTRIBUTING.md:81-88]().
- `debug-openshell-cluster`: Diagnose gateway deployment and health issues [CONTRIBUTING.md:81-88]().

For a full catalog of skills, see [Agent-First Development Model and Skills](#11.2).

Sources: [CONTRIBUTING.md:77-88](), [AGENTS.md:11-20](), [.agents/skills/triage-issue/SKILL.md:1-10](), [.agents/skills/build-from-issue/SKILL.md:1-10](), [.agents/skills/create-spike/SKILL.md:1-10](), [.agents/skills/create-github-issue/SKILL.md:1-10](), [.agents/skills/create-github-pr/SKILL.md:1-10]()

---

## Testing and CI Pipeline

OpenShell employs a multi-tiered CI system to ensure quality across Rust and Python components.

**CI Gates**:
- **Task Runner**: `mise ci` runs the full suite of checks including linting, type checks, and tests [AGENTS.md:1-71]().
- **Docker Build**: A dedicated CI runner image contains all pre-installed development tools [AGENTS.md:1-71]().
- **mise Integration**: CI jobs use `mise install --locked` to ensure consistent tool versions across environments [AGENTS.md:1-71]().
- **CI Automation**: Workflows manage multi-arch builds and integration tests [.github/workflows/stale.yml:1-58]().

Sources: [AGENTS.md:1-71](), [.github/workflows/stale.yml:1-58]()

---

## RFC and Documentation Process

Substantial changes to the OpenShell architecture or policy system require a formal proposal.

**RFC Process**:
Proposed changes follow the RFC (Request for Comments) lifecycle. Agents can assist using the `create-rfc` skill [CONTRIBUTING.md:77-88](). RFCs are managed in the `rfc/` directory. For details, see [RFC Process](#11.5).

**Documentation Guidelines**:
Documentation is published via a Fern-based pipeline [AGENTS.md:1-71](). Updates are expected for any change affecting gateway configuration or user-facing CLI behavior [CONTRIBUTING.md:77-88](). The `update-docs` skill helps automate these updates [CONTRIBUTING.md:77-88](). For style guides and technical details, see [Documentation System](#11.4).

Sources: [CONTRIBUTING.md:77-88](), [AGENTS.md:1-71]()

---

## Project Structure

| Path | Components | Purpose |
|------|-----------|---------|
| `crates/openshell-cli/` | CLI binary | User-facing command-line interface [AGENTS.md:20-30](). |
| `crates/openshell-server/` | Gateway server | Control-plane API and sandbox lifecycle [AGENTS.md:20-30](). |
| `crates/openshell-sandbox/` | Sandbox runtime | Capability-free workload launcher, process identity, and seccomp-mediated I/O [AGENTS.md:20-30](). |
| `crates/openshell-policy/` | Policy engine | Filesystem, network, and process constraints [AGENTS.md:30-40](). |
| `python/openshell/` | Python SDK | Python bindings and CLI packaging [AGENTS.md:60-71](). |
| `.agents/skills/` | Agent skills | Internal contributor and maintainer workflows [AGENTS.md:10-20](). |
| `skills/` | Public skills | Installable workflows for using and operating OpenShell [AGENTS.md:10-20](). |
| `deploy/` | Docker, Helm, K8s | Deployment manifests and CI configuration [AGENTS.md:60-71](). |

Sources: [AGENTS.md:10-71]()

---

# Page: Development Environment and mise Tasks

# Development Environment and mise Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/helm-dev-environment/SKILL.md](.agents/skills/helm-dev-environment/SKILL.md)
- [.github/actions/pr-gate/action.yml](.github/actions/pr-gate/action.yml)
- [.github/actions/release-helm-oci/action.yml](.github/actions/release-helm-oci/action.yml)
- [.github/actions/setup-buildx/action.yml](.github/actions/setup-buildx/action.yml)
- [.github/workflows/ci-image.yml](.github/workflows/ci-image.yml)
- [.github/workflows/e2e-label-help.yml](.github/workflows/e2e-label-help.yml)
- [.github/workflows/helm-lint.yml](.github/workflows/helm-lint.yml)
- [.github/workflows/required-ci-gates.yml](.github/workflows/required-ci-gates.yml)
- [.gitignore](.gitignore)
- [TESTING.md](TESTING.md)
- [deploy/docker/Dockerfile.ci](deploy/docker/Dockerfile.ci)
- [deploy/helm/openshell/.helmignore](deploy/helm/openshell/.helmignore)
- [deploy/helm/openshell/ci/values-skaffold.yaml](deploy/helm/openshell/ci/values-skaffold.yaml)
- [e2e/with-kube-gateway.sh](e2e/with-kube-gateway.sh)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [mise.lock](mise.lock)
- [mise.toml](mise.toml)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tasks/gateway.toml](tasks/gateway.toml)
- [tasks/helm.toml](tasks/helm.toml)
- [tasks/scripts/build-env.sh](tasks/scripts/build-env.sh)
- [tasks/scripts/gateway-docker.sh](tasks/scripts/gateway-docker.sh)
- [tasks/scripts/gateway-podman.sh](tasks/scripts/gateway-podman.sh)
- [tasks/scripts/gateway-vm.sh](tasks/scripts/gateway-vm.sh)
- [tasks/scripts/gateway.sh](tasks/scripts/gateway.sh)
- [tasks/scripts/helm-k3s-local.sh](tasks/scripts/helm-k3s-local.sh)
- [tasks/scripts/test-build-env.sh](tasks/scripts/test-build-env.sh)
- [tasks/scripts/vm/build-supervisor-bundle.sh](tasks/scripts/vm/build-supervisor-bundle.sh)
- [tasks/test.toml](tasks/test.toml)

</details>



This page documents the prerequisites, toolchain bootstrapping via `mise.toml` [mise.toml:4-80]() and `mise.lock` [mise.lock:1-125](), modular task includes under `tasks/*.toml` [mise.toml:80](), the Nix development flake (`flake.nix`) [flake.nix:1-195](), the `scripts/bin/openshell` development wrapper [mise.toml:59](), and local gateway build and debugging workflows [tasks/scripts/gateway.sh:1-229]().

Sources: [mise.toml:4-80](), [mise.lock:1-125](), [flake.nix:1-195](), [tasks/scripts/gateway.sh:1-229]()

## mise Toolchain and Lockfile Tooling

OpenShell manages its development toolchain through `mise` [mise.toml:4-80](). The configuration defines pinned versions for core compilers, build runtimes, and CI utilities [mise.toml:21-45](). The accompanying `mise.lock` file ensures deterministic tool versions across local workstations and containerized CI runners [mise.lock:1-125]().

The minimum required `mise` version is explicitly specified to enforce compatibility with experimental features and lockfile schemas [mise.toml:10]().

**Toolchain Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space: Tool Bootstrap"
        A["Developer Workstation"] -->|Runs| B["mise trust"];
        B -->|Reads| C["mise.toml"];
        C -->|Pins Versions| D["mise.lock"];
        D -->|Downloads Binaries| E["miSE Environment Cache"];
    end

    subgraph "Code Entity Space: Config Files"
        C -.-> F["mise.toml (Config Root)"];
        D -.-> G["mise.lock (Platforms & Checksums)"];
        E -.-> H["deploy/docker/Dockerfile.ci"];
    end
    
    F -->|Includes| I["tasks/*.toml"];
    H -->|Executes| J["mise install --locked"];
```
Sources: [mise.toml:4-80](), [mise.lock:1-125](), [deploy/docker/Dockerfile.ci:73-81]()

The environment block in `mise.toml` automatically configures search paths and cache directories [mise.toml:58-70]():
- `PATH` includes `scripts/bin/` via `{{config_root}}/scripts/bin` [mise.toml:59]().
- Python virtual environment is provisioned at `.venv` [mise.toml:60]().
- `KUBECONFIG` is rooted at `{{config_root}}/kubeconfig` [mise.toml:63]().
- `RUSTC_WRAPPER` is set to `sccache` with a localized disk cache path (`SCCACHE_DIR`) [mise.toml:68-69]().

Sources: [mise.toml:58-73]()

## Task System and Task Includes under `tasks/`

Task definitions are decoupled from the main configuration and modularized under the `tasks/` directory [mise.toml:7-8](). `mise.toml` uses task configuration includes to load all TOML files matching the glob pattern `tasks/*.toml` [mise.toml:79-80]().

The task framework powers both local developer workflows and CI execution gates [tasks/test.toml:6-27](). For example, comprehensive testing tasks are declared in `tasks/test.toml`, covering Rust unit tests, Python unit tests, SBOM checks, and script validations [tasks/test.toml:6-27]().

**Task Architecture and Execution**
```mermaid
graph TD
    subgraph "Natural Language Space: Task Runner"
        A["Developer Command"] -->|Executes| B["mise run test"];
    end

    subgraph "Code Entity Space: TOML Task Definitions"
        B --> C["mise.toml task_config.includes"];
        C --> D["tasks/test.toml [test] depends"];
        D --> E["test:rust (cargo nextest run)"];
        D --> F["test:python (uv run pytest)"];
        D --> G["test:sbom (pytest deploy/sbom/)"];
    end
```
Sources: [mise.toml:79-80](), [tasks/test.toml:6-27]()

Common development tasks include:
- `mise run test`: Executes Rust, Python, and SDK test suites [tasks/test.toml:6-27]().
- `mise run e2e`: Runs end-to-end tests against ephemeral gateway instances [tasks/test.toml:99-101]().
- `mise run ci`: Executes full linter, compile check, and test pipelines [TESTING.md:6-9]().

Sources: [tasks/test.toml:6-101](), [TESTING.md:6-9]()

## Nix Flake Development Environment

For systems utilizing Nix, the repository provides a complete development flake (`flake.nix`) [flake.nix:1-195](). The flake configures cross-compilation toolchains (`x86_64-gnu`, `x86_64-musl`, `aarch64-gnu`, `aarch64-musl`, `aarch64-darwin`) [flake.nix:40-122](), integrates `rust-overlay` [flake.nix:20-23](), and sets up code formatting via `treefmt-nix` [flake.nix:24-27]().

Sources: [flake.nix:1-195]()

The flake exposes several apps for artifact construction and protocol verification:
- `apps.check-protobuf-compatibility`: Invokes `tasks/scripts/check_proto_compatibility.py` via `buf` and `git` [flake.nix:135-144]().
- `apps.build-artifacts`: Builds cross-platform binaries, deb/rpm packages, and container images [flake.nix:152-191]().

Sources: [flake.nix:135-191]()

## The `scripts/bin/openshell` Helper

The repository includes a development helper script located at `scripts/bin/openshell` (exposed via `mise` path injection) [mise.toml:59](). 

When invoked, the wrapper checks the freshness of local build artifacts (such as `target/debug/openshell`), automatically triggers a compilation if the binary is stale or missing, and forwards all arguments directly to the compiled executable. This removes the need for manual `cargo build` invocations during iterative CLI development.

Sources: [mise.toml:59]()

## Local Build and Debug Workflows

Local gateway execution and debugging are managed by orchestration scripts under `tasks/scripts/` [tasks/scripts/gateway.sh:1-229]().

### Compute Driver Auto-Detection

The `tasks/scripts/gateway.sh` runner detects the available compute backend following a strict runtime order: Kubernetes -> Podman -> Docker [tasks/scripts/gateway.sh:6-11]().

**Gateway Driver Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space: Local Gateway Startup"
        A["mise run gateway"] --> B{Detect Environment};
    end

    subgraph "Code Entity Space: Script Routines"
        B -->|KUBERNETES_SERVICE_HOST set| C["kubernetes driver"];
        B -->|podman info success| D["tasks/scripts/gateway-podman.sh"];
        B -->|docker info success| E["tasks/scripts/gateway-docker.sh"];
        E --> F["tasks/scripts/gateway-toml.sh"];
        F --> G["cargo build -p openshell-gateway"];
        G --> H["target/debug/openshell-gateway"];
    end
```
Sources: [tasks/scripts/gateway.sh:6-11](), [tasks/scripts/gateway.sh:92-111](), [tasks/scripts/gateway-docker.sh:28-45]()

### Local Docker Gateway Workflow

When executing `mise run gateway:docker`, `tasks/scripts/gateway-docker.sh` performs the following validation and startup sequence:
1. Verifies the Docker CLI daemon reachability [tasks/scripts/gateway-docker.sh:133-140]().
2. Ensures local runtime images (`supervisor` and `sandbox`) are present or built using `mise run build:docker:*` [tasks/scripts/gateway-docker.sh:60-84]().
3. Compiles `openshell-gateway` via `cargo build -p openshell-gateway` [tasks/scripts/gateway-docker.sh:163-166]().
4. Generates ephemeral TLS and JWT signing keys in the state directory (`.cache/gateway-docker/tls`) [tasks/scripts/gateway-docker.sh:167-174]().
5. Renders a local `gateway.toml` configuration mapping the Docker driver, bind ports, and namespace settings [tasks/scripts/gateway-docker.sh:175-204]().

Sources: [tasks/scripts/gateway-docker.sh:1-206]()

### Cluster Debugging Helpers

Developers can inspect local Kubernetes clusters (created via `helm:k3s:create`) using repository-local tool wrappers [SKILL.md:27-38](). `scripts/bin/kubectl` and `scripts/bin/k9s` automatically reference the isolated `kubeconfig` file located at the repository root [mise.toml:63]().

Sources: [mise.toml:63](), [.agents/skills/helm-dev-environment/SKILL.md:27-38]()

---

# Page: Agent-First Development Model and Skills

# Agent-First Development Model and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/build-from-issue/SKILL.md](.agents/skills/build-from-issue/SKILL.md)
- [.agents/skills/create-github-issue/SKILL.md](.agents/skills/create-github-issue/SKILL.md)
- [.agents/skills/create-github-pr/SKILL.md](.agents/skills/create-github-pr/SKILL.md)
- [.agents/skills/create-spike/SKILL.md](.agents/skills/create-spike/SKILL.md)
- [.agents/skills/fix-security-issue/SKILL.md](.agents/skills/fix-security-issue/SKILL.md)
- [.agents/skills/review-github-pr/SKILL.md](.agents/skills/review-github-pr/SKILL.md)
- [.agents/skills/review-security-issue/SKILL.md](.agents/skills/review-security-issue/SKILL.md)
- [.agents/skills/sync-agent-infra/SKILL.md](.agents/skills/sync-agent-infra/SKILL.md)
- [.agents/skills/triage-issue/SKILL.md](.agents/skills/triage-issue/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [crates/openshell-supervisor-middleware/src/response.rs](crates/openshell-supervisor-middleware/src/response.rs)
- [docs/extensibility/supervisor-middleware/configure.mdx](docs/extensibility/supervisor-middleware/configure.mdx)
- [skills/debug-openshell-cluster/references/supervisor-middleware.md](skills/debug-openshell-cluster/references/supervisor-middleware.md)
- [skills/generate-sandbox-policy/SKILL.md](skills/generate-sandbox-policy/SKILL.md)

</details>



This document explains OpenShell's agent-first development philosophy, the structural and audience distinction between `AGENTS.md` and `CONTRIBUTING.md`, the vouch system for trust management, and the complete catalog of agent skills (`skills/`, `.agents/skills/`) and agent definitions (`.agents/agents/`, `.claude/`, `.opencode/`).

## Philosophy: Agent-First, Not Agent-Only

OpenShell is built **agent-first**. The project designs systems and uses agents to implement them — this is not "vibe coding" [AGENTS.md:9](). The distinction between agent-first and agent-only is fundamental to how the project operates.

**Agent-first means:**
- AI agents are the primary tool for code exploration, diagnostics, and implementation [CONTRIBUTING.md:15]().
- The `.agents/skills/` directory provides specialized capabilities that make agents effective [CONTRIBUTING.md:16]().
- Architecture is documented in machine-readable formats that agents can consume [AGENTS.md:3]().

**Agent-first is NOT agent-only:**
- Humans must understand every change they submit, even if an agent wrote it [CONTRIBUTING.md:7]().
- Design decisions are made by humans, implementation is accelerated by agents [AGENTS.md:9]().
- Quality gates enforce human comprehension, not just passing tests [CONTRIBUTING.md:9]().

**Philosophy and Process Flow**

```mermaid
graph TB
    subgraph "Agent-First Philosophy"
        DESIGN["Human: System Design<br/>Architecture Decisions"]
        AGENT_IMPL["Agent: Implementation<br/>Code Generation"]
        HUMAN_REVIEW["Human: Code Review<br/>Understanding Verification"]
        SUBMIT["Submit PR"]
    end
    
    subgraph "Agent-Only (Explicitly Rejected)"
        AUTO_GEN["Agent Generates Code"]
        AUTO_SUBMIT["Auto-Submit PR"]
        STYLE1["No Human Understanding Required"]
    end
    
    DESIGN --> AGENT_IMPL
    AGENT_IMPL --> HUMAN_REVIEW
    HUMAN_REVIEW -->|"Can explain every line"| SUBMIT
    HUMAN_REVIEW -->|"Cannot explain"| AGENT_IMPL
    
    AUTO_GEN -.->|"Not allowed"| AUTO_SUBMIT
    AUTO_SUBMIT -.-> STYLE1
```
Sources: [CONTRIBUTING.md:3-20](), [AGENTS.md:1-10]()

## The Critical Rule

The project enforces one non-negotiable requirement:

> **You must understand your code.** [CONTRIBUTING.md:7]()

This means:
- You can use AI agents to write code (encouraged) [CONTRIBUTING.md:7]().
- You must be able to explain what your changes do without the agent open [CONTRIBUTING.md:18]().
- You must understand how your changes interact with the rest of the system [CONTRIBUTING.md:7]().
- Submitting code you cannot explain wastes maintainer time and results in PR closure [CONTRIBUTING.md:9]().
- Repeat offenders are blocked from the project [CONTRIBUTING.md:9]().

During review, maintainers will ask: **"Can you explain this code?"** If the answer is no, the PR is closed regardless of how clean it looks.

Sources: [CONTRIBUTING.md:5-10](), [CONTRIBUTING.md:13-20]()

## AGENTS.md vs CONTRIBUTING.md

OpenShell maintains two parallel entry points for contributors, targeting different actors in the development lifecycle:

| File | Audience | Purpose | Key Sections |
|------|----------|---------|--------------|
| `AGENTS.md` | AI agents | Machine-readable instructions injected into agent context | Project identity, workflow chains, architecture map, conventions [AGENTS.md:1-71]() |
| `CONTRIBUTING.md` | Human developers | Human-readable guide with setup, workflow, and reference | Installation, agent skills table, PR process, commit conventions [CONTRIBUTING.md:1-97]() |

### AGENTS.md Structure

The `AGENTS.md` file is designed to be **injected into agent context on every interaction** [AGENTS.md:3](). It provides the structural knowledge agents need to operate correctly within the OpenShell ecosystem.

**AGENTS.md Content Architecture**

```mermaid
graph LR
    AGENTS["AGENTS.md<br/>(Agent Context)"]
    
    subgraph "Core Sections"
        IDENTITY["Project Identity<br/>'Built agent-first'"]
        SKILLS["Skills Reference<br/>.agents/skills/"]
        WORKFLOWS["Workflow Chains<br/>triage->spike->build"]
        ARCH["Architecture Map<br/>crates/ -> components"]
        VOUCH["Vouch System<br/>Auto-close rules"]
        CONVENTIONS["Conventions<br/>Commits, testing, docs"]
    end
    
    AGENTS --> IDENTITY
    AGENTS --> SKILLS
    AGENTS --> WORKFLOWS
    AGENTS --> ARCH
    AGENTS --> VOUCH
    AGENTS --> CONVENTIONS
```
Sources: [AGENTS.md:1-10](), [AGENTS.md:29-66]()

### CONTRIBUTING.md Structure

The human guide includes the comprehensive agent skills table, detailed task reference, and practical examples. It assumes the reader is interacting with an agent and provides the information needed to direct that agent effectively.

**CONTRIBUTING.md for Humans**

```mermaid
graph TB
    CONTRIB["CONTRIBUTING.md<br/>(Human Guide)"]
    
    subgraph "Getting Started"
        RULE["Critical Rule<br/>Understand your code"]
        AI_USAGE["AI Usage Guidelines<br/>Do/Don't lists"]
        FIRST_TIME["First-Time Contributors<br/>Vouch request process"]
    end
    
    subgraph "Development"
        PREREQ["Prerequisites<br/>mise, Rust, Python, Docker"]
        SETUP["Setup Commands<br/>mise trust, mise run"]
    end
    
    subgraph "Reference"
        SKILLS_TABLE["Agent Skills Table<br/>categorized inventory"]
        WORKFLOW_CHAINS["Workflow Chains<br/>Community/internal/security"]
        PROJECT_STRUCT["Project Structure<br/>crates/, python/, proto/"]
    end
    
    CONTRIB --> RULE
    CONTRIB --> AI_USAGE
    CONTRIB --> FIRST_TIME
    CONTRIB --> PREREQ
    CONTRIB --> SETUP
    CONTRIB --> SKILLS_TABLE
    CONTRIB --> WORKFLOW_CHAINS
    CONTRIB --> PROJECT_STRUCT
```
Sources: [CONTRIBUTING.md:1-97]()

## Vouch System as Trust Infrastructure

The vouch system addresses the risk of low-quality, high-volume AI contributions. External contributors must be vouched before their PRs are accepted [CONTRIBUTING.md:23]().

**Vouch System Workflow**

```mermaid
sequenceDiagram
    participant Contributor
    participant GH_Discussions as "GitHub Discussions<br/>(Vouch Request)"
    participant Maintainer
    participant VouchCmd as "vouch-command.yml<br/>Workflow"
    participant VouchedTD as ".github/VOUCHED.td<br/>(vouched branch)"
    participant PR as "Pull Request"
    participant VouchCheck as "vouch-check.yml<br/>Workflow"
    
    Contributor->>GH_Discussions: "Open vouch request<br/>(own words, not AI)"
    Maintainer->>GH_Discussions: "Comment: /vouch"
    GH_Discussions->>VouchCmd: "Trigger on discussion_comment"
    
    VouchCmd->>VouchCmd: "Check commenter permission"
    VouchCmd->>VouchedTD: "Append username to list"
    
    Contributor->>PR: "Open pull request"
    PR->>VouchCheck: "Trigger pull_request_target"
    
    VouchCheck->>VouchCheck: "Check org membership/vouch status"
    
    alt "Vouched or Org Member"
        VouchCheck->>PR: "Allow PR"
    else "Not vouched"
        VouchCheck->>PR: "Auto-close PR"
    end
```
Sources: [CONTRIBUTING.md:21-32](), [AGENTS.md:67-73]()

### Vouch System Components

- **Vouch Request**: Contributors must describe what they want to change in their own words; AI-generated requests are denied [CONTRIBUTING.md:27]().
- **VOUCHED.td**: A file on a dedicated branch that tracks trusted usernames [AGENTS.md:71]().
- **Bypass**: Org members and collaborators with push access bypass this check automatically [CONTRIBUTING.md:31]().

Sources: [CONTRIBUTING.md:25-31](), [AGENTS.md:67-73]()

## Catalog of Agent Skills and Definitions

Agent skills are self-contained workflow modules. They are categorized into public skills for using OpenShell and internal skills for developing it, complemented by agent definitions under `.agents/agents/`, `.claude/`, and `.opencode/`.

### Public Agent Skills (`skills/`)

These skills are designed for users of OpenShell and can be installed with `npx skills add NVIDIA/OpenShell` [README.md:57](). They reside in the `skills/` directory [README.md:60]() and do not require an OpenShell source checkout [CONTRIBUTING.md:86](). They rely on `openshell --help` and published documentation for information [CONTRIBUTING.md:86]().

| Skill | Purpose | Code Entity / Implementation Path |
|---|---|---|
| `openshell-cli` | CLI usage, sandbox lifecycle, provider management, and BYOC workflows [CONTRIBUTING.md:81]() | `skills/openshell-cli/` |
| `debug-openshell-cluster` | Diagnose gateway deployment and health issues [CONTRIBUTING.md:82]() | `skills/debug-openshell-cluster/` |
| `debug-inference` | Diagnose attached-provider inference, native endpoints, and migration from the retired managed endpoint [CONTRIBUTING.md:83]() | `skills/debug-inference/` |
| `generate-sandbox-policy` | Generate YAML sandbox policies from requirements or API documentation [CONTRIBUTING.md:84]() | `skills/generate-sandbox-policy/SKILL.md:1-50()` |

Sources: [README.md:53-60](), [CONTRIBUTING.md:75-87](), [AGENTS.md:15-16](), [skills/generate-sandbox-policy/SKILL.md:1-50]()

### Contributor Agent Skills (`.agents/skills/`)

These skills are for internal development and maintenance of OpenShell. They are marked as `internal: true` in their `SKILL.md` metadata [CONTRIBUTING.md:89](), which prevents them from being publicly discovered by the Agent Skills CLI [CONTRIBUTING.md:89](). Repository-aware agent harnesses can load them natively [CONTRIBUTING.md:89]().

| Category | Skill | Purpose | Code Entity / Implementation Path |
|---|---|---|---|
| Contributing | `create-spike` | Investigate a problem, produce a structured GitHub issue [CONTRIBUTING.md:94]() | `.agents/skills/create-spike/SKILL.md:1-15()` |
| Contributing | `create-rfc` | Create RFC proposals from the repository template [CONTRIBUTING.md:95]() | `.agents/skills/create-rfc/` |
| Issues & Triage | `triage-issue` | Assess community issues, validate technical claims, and request missing evidence [.agents/skills/triage-issue/SKILL.md:1-3]() | `.agents/skills/triage-issue/SKILL.md:1-20()` |
| Issues & Triage | `build-from-issue` | Plan and implement work described in a GitHub issue, including verification and PR creation [.agents/skills/build-from-issue/SKILL.md:1-4]() | `.agents/skills/build-from-issue/SKILL.md:1-30()` |
| PR Workflows | `create-github-pr` | Create GitHub pull requests using the `gh` CLI [.agents/skills/create-github-pr/SKILL.md:1-4]() | `.agents/skills/create-github-pr/SKILL.md:1-35()` |
| PR Workflows | `review-github-pr` | Review a GitHub pull request for correctness, style, and project guidelines | `.agents/skills/review-github-pr/SKILL.md:1-10()` |
| Security | `review-security-issue` | Review a security issue, identify vulnerability, and propose remediation | `.agents/skills/review-security-issue/SKILL.md:1-10()` |
| Security | `fix-security-issue` | Implement an authorized fix for a reviewed security issue and open PR [.agents/skills/fix-security-issue/SKILL.md:1-4]() | `.agents/skills/fix-security-issue/SKILL.md:1-10()` |
| Docs | `update-docs-from-commits` | Scan git commits for user-facing changes and draft documentation updates [.agents/skills/update-docs/SKILL.md:1-4]() | `.agents/skills/update-docs/SKILL.md:1-10()` |
| Infrastructure | `sync-agent-infra` | Reconcile contributor skills, `AGENTS.md`, `CONTRIBUTING.md`, and templates [.agents/skills/sync-agent-infra/SKILL.md:1-4]() | `.agents/skills/sync-agent-infra/SKILL.md:1-15()` |

Sources: [CONTRIBUTING.md:88-95](), [AGENTS.md:17-18](), [.agents/skills/triage-issue/SKILL.md:1-3](), [.agents/skills/build-from-issue/SKILL.md:1-4](), [.agents/skills/create-github-pr/SKILL.md:1-4](), [.agents/skills/fix-security-issue/SKILL.md:1-4](), [.agents/skills/sync-agent-infra/SKILL.md:1-15]()

### Agent Personas and Definitions (`.agents/agents/`, `.claude/`, `.opencode/`)

OpenShell supports specialized sub-agent persona definitions and runner configurations across `.agents/agents/`, `.claude/`, and `.opencode/`.

- **`.agents/agents/`**: Contains definitions for sub-agent personas, such as `principal-engineer-reviewer` [AGENTS.md:70](), which guides agent behavior during code reviews to focus on architectural constraints, security boundaries, and code understanding.
- **`.claude/` & `.opencode/`**: Contain platform-specific agent runner configs and tool declarations tailored for Claude and OpenCode development environments interfacing with the OpenShell codebase.

Sources: [AGENTS.md:70]()

### Natural Language Space to Code Entity Space: Skill Discovery & Execution

The following diagram bridges natural language operator commands to concrete repository skill paths and execution functions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_REQ["User: 'Create a PR for fix #123'"]
        NL_TRIAGE["User: 'Triage issue #456'"]
    end

    subgraph "CodeEntitySpace"
        CLI["gh CLI (github CLI wrapper)"]
        CREATE_PR_SKILL[".agents/skills/create-github-pr/SKILL.md"]
        TRIAGE_SKILL[".agents/skills/triage-issue/SKILL.md"]
        BUILD_ISSUE[".agents/skills/build-from-issue/SKILL.md"]
        SYNC_INFRA[".agents/skills/sync-agent-infra/SKILL.md"]
    end

    NL_REQ -->|"Triggers"| CREATE_PR_SKILL
    NL_TRIAGE -->|"Triggers"| TRIAGE_SKILL
    CREATE_PR_SKILL -->|"Executes"| CLI
    TRIAGE_SKILL -->|"Invokes gh issue view"| CLI
    BUILD_ISSUE -.->|"Updates"| SYNC_INFRA
```
Sources: [.agents/skills/create-github-pr/SKILL.md:1-15](), [.agents/skills/triage-issue/SKILL.md:1-15](), [.agents/skills/build-from-issue/SKILL.md:1-15]()

### Natural Language Space to Code Entity Space: Issue Pipeline Execution

The following diagram bridges natural language problem descriptions to the underlying repository issue handling and workflow files.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DESC["User describes bug or feature request"]
    end

    subgraph "CodeEntitySpace"
        ISSUE_TEMP[".github/ISSUE_TEMPLATE/bug_report.yml"]
        CREATE_ISSUE_SKILL[".agents/skills/create-github-issue/SKILL.md"]
        STALE_WORKFLOW[".github/workflows/stale.yml"]
        PR_TEMPLATE[".github/PULL_REQUEST_TEMPLATE.md"]
    end

    DESC -->|"Populates"| ISSUE_TEMP
    ISSUE_TEMP -->|"Parsed by"| CREATE_ISSUE_SKILL
    STALE_WORKFLOW -->|"Manages"| ISSUE_TEMP
    CREATE_ISSUE_SKILL -->|"Aligns with"| PR_TEMPLATE
```
Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-30](), [.agents/skills/create-github-issue/SKILL.md:1-25](), [.github/workflows/stale.yml:1-30](), [.github/PULL_REQUEST_TEMPLATE.md:1-20]()

## Workflow Chains: Connecting Skills

Workflow chains define end-to-end sequences for common development patterns [AGENTS.md:15](). These pipelines are managed by human-applied labels or direct user requests [.agents/skills/build-from-issue/SKILL.md:10-20]().

**Workflow Chain Architecture**

```mermaid
graph LR
    subgraph "Community Inflow Chain"
        TRIAGE["triage-issue"]
        SPIKE["create-spike"]
        BUILD["build-from-issue"]
        TRIAGE --> SPIKE --> BUILD
    end
    
    subgraph "Internal Development Chain"
        SPIKE_INT["create-spike"]
        BUILD_INT["build-from-issue"]
        SPIKE_INT --> BUILD_INT
    end
    
    subgraph "Security Chain"
        REVIEW_SEC["review-security-issue"]
        FIX_SEC["fix-security-issue"]
        REVIEW_SEC --> FIX_SEC
    end
```
Sources: [AGENTS.md:15-27](), [.agents/skills/build-from-issue/SKILL.md:10-30]()

### Chain Definitions

- **Community Inflow**: `triage-issue` → human disposition → `create-spike` → `build-from-issue` [AGENTS.md:19](). This chain starts with `triage-issue` [.agents/skills/triage-issue/SKILL.md:1-3]() to assess, validate, and route community-filed issues.
- **Internal Development**: `create-spike` → human disposition → `build-from-issue` [AGENTS.md:21](). The `create-spike` skill [.agents/skills/create-spike/SKILL.md:1-4]() investigates a problem and produces a structured GitHub issue. The `build-from-issue` skill [.agents/skills/build-from-issue/SKILL.md:1-4]() then plans and implements the work described in the issue.
- **Security**: `review-security-issue` → `fix-security-issue` [AGENTS.md:23](). The `review-security-issue` skill reviews a security issue, identifies the vulnerability, assesses its impact, and proposes a remediation plan. The `fix-security-issue` skill [.agents/skills/fix-security-issue/SKILL.md:1-4]() implements the authorized fix.
- **Policy Iteration**: `openshell-cli` → `generate-sandbox-policy` [AGENTS.md:25]().

Sources: [AGENTS.md:15-27](), [.agents/skills/triage-issue/SKILL.md:1-15](), [.agents/skills/create-spike/SKILL.md:1-4](), [.agents/skills/build-from-issue/SKILL.md:1-4](), [.agents/skills/fix-security-issue/SKILL.md:1-4]()

## Code Understanding as Quality Gate

The maintainer review process enforces code understanding through a specific verification pattern.

**Review Verification Steps:**
1. Maintainer asks: **"Can you explain this code?"**
2. Contributor must answer **without the agent open** [CONTRIBUTING.md:18]().
3. Explanation must cover what the change does and how it interacts with the system [CONTRIBUTING.md:7]().

Sources: [CONTRIBUTING.md:5-10](), [CONTRIBUTING.md:13-20]()

## Before Opening Issues: Agent Diagnostics Requirement

The project requires contributors to use agent skills for diagnostics before filing issues [CONTRIBUTING.md:41]().

**Issue Creation Requirement Flow**

```mermaid
flowchart TD
    PROBLEM["Encounter Problem"]
    PROBLEM --> CLONE["Clone repository"]
    CLONE --> POINT["Point agent at repo"]
    POINT --> LOAD_SKILL["Load diagnostic skill"]
    
    LOAD_SKILL --> SKILL_CHOICE{"Problem Type"}
    SKILL_CHOICE -->|"Cluster"| DEBUG_CLUSTER["debug-openshell-cluster"]
    SKILL_CHOICE -->|"Inference"| DEBUG_INFERENCE["debug-inference"]
    
    DEBUG_CLUSTER --> INVESTIGATE["Agent investigates"]
    DEBUG_INFERENCE --> INVESTIGATE
    
    INVESTIGATE --> RESOLVED{"Resolved?"}
    RESOLVED -->|"No"| CREATE_ISSUE["Open issue with agent diagnostic output"]
```
Sources: [CONTRIBUTING.md:39-61](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-30]()

### Summary: Agent-First in Practice

The agent-first development model creates a feedback loop that benefits both the project and contributors. Agents accelerate execution via specialized skills like `build-from-issue` [.agents/skills/build-from-issue/SKILL.md:1-4](), while humans ensure correctness and maintain accountability through mandatory understanding [CONTRIBUTING.md:7]().

Sources: [CONTRIBUTING.md:1-20](), [AGENTS.md:1-10](), [.agents/skills/sync-agent-infra/SKILL.md:8-25]()

---

# Page: Vouch System and PR Workflows

# Vouch System and PR Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-captain/SKILL.md](.agents/skills/release-captain/SKILL.md)
- [.agents/skills/watch-github-actions/SKILL.md](.agents/skills/watch-github-actions/SKILL.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/DISCUSSION_TEMPLATE/vouch-request.yml](.github/DISCUSSION_TEMPLATE/vouch-request.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/VOUCHED.td](.github/VOUCHED.td)
- [.github/workflows/issue-triage.yml](.github/workflows/issue-triage.yml)
- [.github/workflows/pr-issue-acceptance.yml](.github/workflows/pr-issue-acceptance.yml)
- [.github/workflows/release-qualification.yml](.github/workflows/release-qualification.yml)
- [.github/workflows/vouch-check.yml](.github/workflows/vouch-check.yml)
- [.github/workflows/vouch-command.yml](.github/workflows/vouch-command.yml)
- [.github/zizmor.yml](.github/zizmor.yml)
- [CI.md](CI.md)
- [tasks/scripts/check_issue_acceptance.cjs](tasks/scripts/check_issue_acceptance.cjs)
- [tasks/scripts/check_issue_acceptance.test.cjs](tasks/scripts/check_issue_acceptance.test.cjs)
- [tasks/scripts/check_proto_compatibility.py](tasks/scripts/check_proto_compatibility.py)
- [tasks/scripts/generate-qualification-summary.sh](tasks/scripts/generate-qualification-summary.sh)

</details>



This page documents the OpenShell project's vouch system, which manages contributions from external users, alongside automated PR workflows, issue acceptance gates, mirroring infrastructure, and release qualification checks.

---

## Vouch System

The vouch system is a trust gate for first-time external contributors to the OpenShell project. It addresses a specific challenge in the AI-native development era: agent-assisted development makes it trivial to generate plausible-looking but low-quality or unsafe contributions at scale. The system requires external contributors to be explicitly approved by a maintainer before their pull requests are accepted for testing or review.

### Design Rationale

The vouch system enforces a human review checkpoint for first-time contributors while maintaining velocity for trusted contributors. It operates on a "Default Deny" principle for external PRs.

| Principle | Implementation |
|-----------|----------------|
| **Default Deny** | PRs from unvouched users are automatically closed [[.github/workflows/vouch-check.yml:107-112]]() |
| **Explicit Trust** | Maintainers must actively approve new contributors via the `/vouch` command [[.github/workflows/vouch-command.yml:19-20]]() |
| **Transparent Process** | Vouch requests are public GitHub Discussions [[.github/ISSUE_TEMPLATE/config.yml:3-8]]() |
| **Minimal Friction** | Once vouched, contributors bypass the gate for all future PRs [[.github/workflows/vouch-check.yml:79-82]]() |
| **Automatic Bypass** | Org members and bots (e.g., Dependabot) skip the gate [[.github/workflows/vouch-check.yml:18-41]](), [[.github/workflows/vouch-check.yml:52-55]]() |

Sources: [[.github/ISSUE_TEMPLATE/config.yml:3-8]](), [[.github/workflows/vouch-check.yml:12-113]]()

### Architecture Overview

The vouch system bridges the "Natural Language Space" (GitHub Discussions) to the "Code Entity Space" (GitHub Actions workflows and the `.github/VOUCHED.td` state file).

#### System Flow: Vouch Request to Enforcement

```mermaid
flowchart TB
    Contributor["External Contributor"]
    Discussion["GitHub Discussion<br/>(.github/DISCUSSION_TEMPLATE/vouch-request.yml)"]
    Maintainer["Maintainer"]

    subgraph "Vouch Management (.github/workflows/vouch-command.yml)"
        VouchCmd["process-vouch job"]
        AuthCheck["getCollaboratorPermissionLevel()"]
        CommitVouch["commitVouch() helper"]
    end

    subgraph "Repository State"
        VouchedFile[".github/VOUCHED.td<br/>(branch: vouched)"]
    end

    subgraph "PR Enforcement (.github/workflows/vouch-check.yml)"
        VouchGate["vouch-gate job"]
        CheckOrg["checkMembershipForUser()"]
        VerifyVouched["Check VOUCHED.td content"]
    end

    Contributor -->|"1. Opens Request"| Discussion
    Maintainer -->|"2. Reviews & Comments /vouch"| Discussion
    Discussion -->|"3. Triggers Workflow<br/>(on: discussion_comment)"| VouchCmd
    VouchCmd --> AuthCheck
    AuthCheck -->|"4. Authorized"| CommitVouch
    CommitVouch -->|"5. Appends username"| VouchedFile
    VouchedFile -- "6. Vouched branch created if not exists" --> VouchCmd

    Contributor -->|"7. Opens PR<br/>(on: pull_request_target)"| VouchGate
    VouchGate --> CheckOrg
    CheckOrg -->|"If Not Org Member"| VerifyVouched
    VerifyVouched -->|"8. Reads Branch State"| VouchedFile
    VerifyVouched -->|"9. Result"| PRAction["Close PR or Allow CI"]
```

Sources: [[.github/DISCUSSION_TEMPLATE/vouch-request.yml:1-46]](), [[.github/workflows/vouch-command.yml:1-202]](), [[.github/workflows/vouch-check.yml:1-113]]()

### File Format: VOUCHED.td

The vouch database is a simple text file located at `.github/VOUCHED.td`. Crucially, this file is managed on a dedicated `vouched` branch to prevent contributors from vouching themselves by editing the file within their own PR branch [[.github/workflows/vouch-check.yml:57-59]]().

**Format specification:**
- One GitHub username per line.
- Case-insensitive matching.
- Lines starting with `#` are comments.
- Lines starting with `-` are ignored metadata.

| Property | Value |
|----------|-------|
| **Branch** | `vouched` [[.github/workflows/vouch-command.yml:89]]() |
| **Path** | `.github/VOUCHED.td` [[.github/workflows/vouch-command.yml:88]]() |
| **Parsing Logic** | Trim whitespace, filter empty lines, skip `#` and `-` [[.github/workflows/vouch-command.yml:134-139]]() |

Sources: [[.github/VOUCHED.td:1-11]](), [[.github/workflows/vouch-command.yml:88-89]](), [[.github/workflows/vouch-command.yml:134-139]](), [[.github/workflows/vouch-check.yml:57-59]]()

### Approval Workflow: vouch-command.yml

This workflow automates the addition of users to the vouch list when a maintainer approves a request. It is triggered by a `discussion_comment` event when the comment body is exactly `/vouch` [[.github/workflows/vouch-command.yml:3-5]](), [[.github/workflows/vouch-command.yml:19-20]]().

#### Authorization Logic
Only users with `admin`, `maintain`, or `write` permissions on the repository can successfully trigger the vouching process [[.github/workflows/vouch-command.yml:75]](). The `getCollaboratorPermissionLevel` API call is used to determine the commenter's permissions [[.github/workflows/vouch-command.yml:71-75]]().

#### Concurrent Write Handling
The workflow implements optimistic locking using the GitHub API's `sha` parameter to handle concurrent `/vouch` commands from different maintainers [[.github/workflows/vouch-command.yml:165-182]](). If a `409 Conflict` occurs, it re-reads the file and retries the commit [[.github/workflows/vouch-command.yml:169-182]]().

```mermaid
sequenceDiagram
    participant W as "vouch-command.yml"
    participant API as "GitHub REST API"
    participant TD as "vouched branch (VOUCHED.td)"

    W->>API: "getContent(path='.github/VOUCHED.td', ref='vouched')"
    API-->>W: "returns content + current_SHA"
    W->>W: "Append new username to content"
    W->>API: "createOrUpdateFileContents(path='.github/VOUCHED.td', message='chore: vouch <user>', sha=current_SHA, branch='vouched')"
    Note right of API: "If SHA has changed since read..."
    API-->>W: "409 Conflict"
    W->>API: "getContent() (Retry Loop)"
    API-->>W: "returns fresh content + new_SHA"
    W->>API: "createOrUpdateFileContents(path='.github/VOUCHED.td', message='chore: vouch <user>', sha=new_SHA, branch='vouched')"
```

Sources: [[.github/workflows/vouch-command.yml:3-5]](), [[.github/workflows/vouch-command.yml:19-20]](), [[.github/workflows/vouch-command.yml:68-75]](), [[.github/workflows/vouch-command.yml:165-182]]()

### Enforcement Workflow: vouch-check.yml

The `vouch-check.yml` workflow acts as the gatekeeper for all incoming pull requests from external forks. It is triggered on `pull_request_target` events when a PR is `opened` or `reopened` [[.github/workflows/vouch-check.yml:3-5]]().

| Check Step | Entity/Logic | Source |
|------|--------------|--------|
| **Org Membership** | `github.rest.orgs.checkMembershipForUser` | [[.github/workflows/vouch-check.yml:28-31]]() |
| **Bot Bypass** | `authorType === 'Bot'` | [[.github/workflows/vouch-check.yml:52-55]]() |
| **List Verification** | `usernames.some(name => name.toLowerCase() === author.toLowerCase())` | [[.github/workflows/vouch-check.yml:72-74]]() |

If a contributor is not found in the `vouched` branch's `.github/VOUCHED.td` file, the PR is automatically closed with a comment directing them to the Vouch Request discussion category [[.github/workflows/vouch-check.yml:87-112]]().

Sources: [[.github/workflows/vouch-check.yml:3-5]](), [[.github/workflows/vouch-check.yml:43-112]]()

### Operational Management & CODEOWNERS

Manual edits to the vouch list are restricted. The `.github/CODEOWNERS` file ensures that any manual changes to `.github/VOUCHED.td` require explicit review from the core team (`@NVIDIA/openshell-codeowners`), even if a user has general write access [[.github/CODEOWNERS:5-5]]().

```text
# .github/CODEOWNERS:5
.github/VOUCHED.td @NVIDIA/openshell-codeowners
```

Sources: [[.github/CODEOWNERS:5-5]]()

---

## PR Workflows and Automated Gates

Beyond the vouch system, several automated workflows manage Pull Requests, issue triage, and release qualification.

### Issue Triage Automation

The `issue-triage.yml` workflow automatically labels newly opened issues from non-maintainers with `state:triage-needed` [[.github/workflows/issue-triage.yml:1-57]](). The `label-non-maintainer-issues` job checks the author's permission level using `github.rest.repos.getCollaboratorPermissionLevel` [[.github/workflows/issue-triage.yml:25-29]]().

Sources: [[.github/workflows/issue-triage.yml:1-57]]()

### Issue Acceptance Gate

Community contributions must be tied to an accepted issue. The `checkIssueAcceptance` script (`tasks/scripts/check_issue_acceptance.cjs`) runs as part of PR validation to ensure that community pull requests link at least one issue bearing the `state:accepted` label via `Fixes #NNN` or `Closes #NNN` references [[.github/workflows/pr-issue-acceptance.yml:1-1]](), [[tasks/scripts/check_issue_acceptance.cjs:30-53]]().

```mermaid
flowchart TD
    Start["PR Evaluated"] --> CheckBot{"Author is dependabot[bot]?"}
    CheckBot -- Yes --> Exempt["Exempt from issue acceptance"]
    CheckBot -- No --> CheckPerm{"Author has write/maintain/admin?"}
    CheckPerm -- Yes --> Pass["Gate Passed"]
    CheckPerm -- No --> GetIssues["Fetch closingIssuesReferences via GraphQL"]
    GetIssues --> HasIssues{"Any issues linked?"}
    HasIssues -- No --> Fail["Fail: Must link issue with state:accepted"]
    HasIssues -- Yes --> CheckLabels["Verify state:accepted label on all linked issues"]
    CheckLabels --> LabelsOK{"All issues accepted?"}
    LabelsOK -- Yes --> Pass
    LabelsOK -- No --> Fail
```

Sources: [[.github/workflows/pr-issue-acceptance.yml:1-1]](), [[tasks/scripts/check_issue_acceptance.cjs:4-81]]()

### `copy-pr-bot` Mirroring and PR Gates

PRs from forks are mirrored by NVIDIA's `copy-pr-bot` to internal `pull-request/<N>` branches in order to safely execute workflows with repository secrets [[CI.md:7-14]](). 

The `.github/actions/pr-gate/action.yml` composite action validates that mirrored pushes match the current PR head SHA and verify any required labels before executing expensive test suites or deployment actions [[.github/actions/pr-gate/action.yml:1-77]]().

Sources: [[CI.md:7-14]](), [[.github/actions/pr-gate/action.yml:1-77]]()

### Qualification Profiles & Protobuf Compatibility

Release qualification and pre-release pipelines aggregate test runs (security scans, conformance suites, E2E tests, and protobuf compatibility checks) into a structured summary via `tasks/scripts/generate-qualification-summary.sh` [[tasks/scripts/generate-qualification-summary.sh:1-91]](), [[.github/workflows/release-qualification.yml:1-269]]().

The protobuf compatibility checker (`tasks/scripts/check_proto_compatibility.py`) uses `buf` to evaluate schema stability against previous stable releases, enforcing minor/patch train rules [[tasks/scripts/check_proto_compatibility.py:1-146]](), [[CI.md:20-57]]().

```mermaid
graph TD
    PR["Candidate Commit / Tag"] --> BufCheck["tasks/scripts/check_proto_compatibility.py"]
    BufCheck --> BufBuild["buf build proto"]
    BufBuild --> BufBreaking["buf breaking proto --against baseline"]
    BufBreaking --> AllowedCheck{"Breaking changes allowed by train policy?"}
    AllowedCheck -- "Minor increment (0.x)" --> Warn["Emit warning, pass check"]
    AllowedCheck -- "Patch increment / No active train" --> Fail["Fail check"]
    AllowedCheck -- "No breaking changes" --> Pass["Pass check"]
```

Sources: [[CI.md:20-57]](), [[tasks/scripts/check_proto_compatibility.py:1-146]](), [[tasks/scripts/generate-qualification-summary.sh:1-91]](), [[.github/workflows/release-qualification.yml:1-269]]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/sbom/SKILL.md](.agents/skills/sbom/SKILL.md)
- [.github/workflows/branch-docs.yml](.github/workflows/branch-docs.yml)
- [.github/workflows/publish-docs-website.yml](.github/workflows/publish-docs-website.yml)
- [.github/workflows/sync-docs.yml](.github/workflows/sync-docs.yml)
- [docs/about/overview.mdx](docs/about/overview.mdx)
- [docs/index.mdx](docs/index.mdx)
- [docs/index.yml](docs/index.yml)
- [docs/security/verify-image-contents.mdx](docs/security/verify-image-contents.mdx)
- [fern/README.md](fern/README.md)
- [fern/docs.yml](fern/docs.yml)
- [fern/fern.config.json](fern/fern.config.json)
- [tasks/scripts/sync_docs_website.py](tasks/scripts/sync_docs_website.py)
- [tasks/scripts/sync_docs_website_test.py](tasks/scripts/sync_docs_website_test.py)

</details>



## Purpose and Scope

This page explains the structure, tooling, style standards, and publishing pipelines for OpenShell documentation. OpenShell uses a modern documentation stack based on **Fern** and **MyST Markdown** to provide a high-quality developer experience for both human developers and autonomous AI agents. [`fern/docs.yml:1-7`](), [`docs/index.mdx:33-36`]()

Sources: [`fern/docs.yml:1-7`](), [`docs/index.mdx:33-36`]()

## Documentation Structure

OpenShell documentation is organized into functional folders within the `docs/` directory, managed by a central navigation configuration file (`docs/index.yml`) and published via `fern/docs.yml`. [`docs/index.yml:8-31`](), [`fern/docs.yml:6-44`]()

### Directory Layout and Navigation

The site structure is defined in `docs/index.yml`, which maps folders and files to the sidebar hierarchy. [`docs/index.yml:8-31`]()

```mermaid
graph TD
    subgraph "docs/ Source Directory"
        INDEX_MDX["index.mdx (Landing Page)"]
        INDEX_YML["index.yml (Navigation Config)"]
        
        subgraph "about/"
            ABOUT_OVERVIEW["overview.mdx"]
            ABOUT_ARCH["architecture.mdx"]
            ABOUT_INSTALL["installation.mdx"]
            ABOUT_RUN_AGENT["run-your-first-agent.mdx"]
            ABOUT_SUPPORT["support-matrix.mdx"]
        end
        
        subgraph "how-it-works/"
            HOW_IT_WORKS_GATEWAYS["gateways/"]
            HOW_IT_WORKS_WORKSPACES["workspaces.mdx"]
            HOW_IT_WORKS_SANDBOXES["sandboxes/"]
            HOW_IT_WORKS_PROVIDERS["providers/"]
            HOW_IT_WORKS_POLICIES["policies/"]
            HOW_IT_WORKS_INFERENCE["inference.mdx"]
        end

        subgraph "extensibility/"
            EXT_OVERVIEW["overview.mdx"]
            EXT_SUPERVISOR_MW["supervisor-middleware/"]
            EXT_GATEWAY_INT["gateway-interceptors.mdx"]
            EXT_DRIVERS["drivers.mdx"]
            EXT_ISOLATION["isolation-backends.mdx"]
        end

        subgraph "tutorials/"
            TUT_INDEX["index.mdx"]
            TUT_PI_OPENROUTER["run-pi-with-openrouter.mdx"]
            TUT_FIRST_NET_POL["first-network-policy.mdx"]
            TUT_GH_PUSH["github-push-access.mdx"]
            TUT_MS_GRAPH["microsoft-graph-provider-refresh.mdx"]
        end

        subgraph "sdk/"
            SDK_GO["go.mdx"]
            SDK_RUST["rust.mdx"]
            SDK_PYTHON["python.mdx"]
            SDK_TYPESCRIPT["typescript.mdx"]
            SDK_API_ERRORS["api-errors.mdx"]
            SDK_PROTO_TIME["protobuf-time-types.mdx"]
        end

        subgraph "upgrade/"
            UPGRADE_0_1_0["0-1-0.mdx"]
        end

        SECURITY_BP["security/best-practices.mdx"]
        K8S_INGRESS["kubernetes/ingress.mdx"]
    end
    
    INDEX_YML --> INDEX_MDX
    INDEX_YML --> about/
    INDEX_YML --> how-it-works/
    INDEX_YML --> extensibility/
    INDEX_YML --> tutorials/
    INDEX_YML --> sdk/
    INDEX_YML --> upgrade/
    INDEX_YML --> SECURITY_BP
    INDEX_YML --> K8S_INGRESS

    about/ --> ABOUT_OVERVIEW
    about/ --> ABOUT_ARCH
    about/ --> ABOUT_INSTALL
    about/ --> ABOUT_RUN_AGENT
    about/ --> ABOUT_SUPPORT

    how-it-works/ --> HOW_IT_WORKS_GATEWAYS
    how-it-works/ --> HOW_IT_WORKS_WORKSPACES
    how-it-works/ --> HOW_IT_WORKS_SANDBOXES
    how-it-works/ --> HOW_IT_WORKS_PROVIDERS
    how-it-works/ --> HOW_IT_WORKS_POLICIES
    how-it-works/ --> HOW_IT_WORKS_INFERENCE

    extensibility/ --> EXT_OVERVIEW
    extensibility/ --> EXT_SUPERVISOR_MW
    extensibility/ --> EXT_GATEWAY_INT
    extensibility/ --> EXT_DRIVERS
    extensibility/ --> EXT_ISOLATION

    tutorials/ --> TUT_INDEX
    tutorials/ --> TUT_PI_OPENROUTER
    tutorials/ --> TUT_FIRST_NET_POL
    tutorials/ --> TUT_GH_PUSH
    tutorials/ --> TUT_MS_GRAPH

    sdk/ --> SDK_GO
    sdk/ --> SDK_RUST
    sdk/ --> SDK_PYTHON
    sdk/ --> SDK_TYPESCRIPT
    sdk/ --> SDK_API_ERRORS
    sdk/ --> SDK_PROTO_TIME

    upgrade/ --> UPGRADE_0_1_0
```
Sources: [`docs/index.mdx:1-126`](), [`docs/index.yml:1-141`](), [`docs/about/overview.mdx:1-65`](), [`fern/docs.yml:1-128`]()

### Fern Configuration

The global site configuration is managed in `fern/docs.yml`. This file controls visual themes, branding, URL routing, and version bindings. [`fern/docs.yml:6-44`]()

*   **Production URL:** `docs.nvidia.com/openshell` mapped to Fern instances [`fern/docs.yml:8`]()
*   **Branding:** Uses NVIDIA dark/light logos and the `#76B900` accent color (`accentPrimary`) [`fern/docs.yml:25-47`]()
*   **Version Management:** The "Dev" version points to the `docs/index.yml` navigation tree with slug `dev` [`fern/docs.yml:58-64`]()
*   **Redirects:** Handles legacy pathing and tutorial moves to ensure URL stability across versions [`fern/docs.yml:66-127`]()

Sources: [`fern/docs.yml:1-128`]()

## Content Standards

### MyST Markdown & MDX

Documentation is authored in **MyST Markdown** utilizing `.mdx` extensions. This format supports rich interactive components such as tabs, callouts, steps, and command terminals. [`docs/index.mdx:10-11`]()

| Component | Usage |
|-----------|-------|
| `<Steps>` | Sequential walkthroughs with table-of-contents integration. |
| `<Tabs>` | Switching between protocols or code languages (e.g., Python vs Go). |
| `<Note>` | Important auxiliary information or callouts. [`docs/about/overview.mdx:13-17`]() |
| `<Warning>` | Critical security notices or disclaimer blocks. [`docs/index.mdx:134-146`]() |
| `<CommandTerminal>` | Custom component for displaying CLI examples. [`docs/index.mdx:50`]() |

Sources: [`docs/index.mdx:10-11`](), [`docs/index.mdx:134-146`](), [`docs/about/overview.mdx:13-17`]()

### Frontmatter Requirements

Every documentation page must include a YAML frontmatter block for metadata and SEO, along with the standard Apache 2.0 SPDX license header as comments. [`docs/index.mdx:1-8`]()

```yaml
---
# SPDX-FileCopyrightText: Copyright (c) 2025-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
title: "Page Title"
description: "One-sentence summary of the page."
keywords: "Generative AI, AI Agents, Sandboxing"
---
```
Sources: [`docs/index.mdx:1-8`]()

## Documentation Publishing Pipeline

OpenShell employs an automated pipeline controlled by `tasks/scripts/sync_docs_website.py` to sync documentation from the source repository into the `docs-website` branch for publication via Fern. [`tasks/scripts/sync_docs_website.py:14-49`](), [`fern/README.md:39-49`]()

### The Sync Process and Data Flow

The script manages version snapshots (`dev`, `latest`, `stable`, or custom version slugs), validating inputs, updating snapshot metadata in `fern/.docs-snapshots.yml`, and updating site navigation configurations. [`tasks/scripts/sync_docs_website.py:30-80`](), [`fern/README.md:39-49`]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Natural Language Space]"
        SRC_DOCS["docs/ Markdown Files"]
        SRC_NAV["docs/index.yml"]
        FERN_DOCS_YML["fern/docs.yml (Source)"]
    end

    subgraph "CodeEntitySpace[Code Entity Space]"
        SYNC_SCRIPT["tasks/scripts/sync_docs_website.py"]
        READ_YAML["read_yaml()"]
        WRITE_YAML["write_yaml()"]
        RESET_DIR["reset_directory()"]
        MERGE_DIR["merge_directory()"]
        PARSE_VERSIONS["parse_versions()"]
        RENDER_VERSIONS["render_versions()"]
    end

    subgraph "FernSpace[Fern Documentation Space: docs-website branch]"
        PAGES_DIR["fern/pages-<slug>/"]
        VER_YML["fern/versions/<slug>.yml"]
        DOCS_YML_TARGET["fern/docs.yml (Target)"]
        SNAPSHOT_META["fern/.docs-snapshots.yml"]
    end

    SRC_DOCS --> SYNC_SCRIPT
    SRC_NAV --> READ_YAML
    FERN_DOCS_YML --> READ_YAML

    SYNC_SCRIPT -- "copies content" --> PAGES_DIR
    SYNC_SCRIPT -- "generates" --> VER_YML
    SYNC_SCRIPT -- "updates" --> DOCS_YML_TARGET
    SYNC_SCRIPT -- "updates" --> SNAPSHOT_META

    READ_YAML -- "parses" --> PARSE_VERSIONS
    PARSE_VERSIONS -- "processes" --> RENDER_VERSIONS
    RENDER_VERSIONS -- "updates yaml" --> WRITE_YAML

    RESET_DIR -- "cleans and copies" --> PAGES_DIR
    MERGE_DIR -- "merges unassigned" --> PAGES_DIR
```
Sources: [`tasks/scripts/sync_docs_website.py:1-209`](), [`fern/README.md:39-49`]()

### Key Functions and Logic

| Function | Role / Implementation |
|----------|-----------------------|
| `sync_docs` | Orchestrates the copying of documentation assets and pages into the target version directories. |
| `resolve_slug` | Validates channel types (`dev`, `latest`, `stable`, `version`) and ensures `version_slug` matches `SLUG_RE` (`[A-Za-z0-9._-]+`) to prevent path traversal. [`tasks/scripts/sync_docs_website.py:27-81`]() |
| `reset_directory` | Safely replaces existing snapshot directories by clearing and executing `shutil.copytree()`. [`tasks/scripts/sync_docs_website.py:119-124`]() |
| `read_snapshot_metadata` / `write_snapshot_metadata` | Manages reading and writing `.docs-snapshots.yml` tracking records. [`tasks/scripts/sync_docs_website.py:165-199`]() |
| `parse_versions` / `render_versions` | Parses and serializes version arrays in Fern site configuration. |

Sources: [`tasks/scripts/sync_docs_website.py:15-199`]()

## CI/CD Workflows

### Branch Docs Preview (`branch-docs.yml`)
Triggers on pull requests modifying `docs/`, `fern/`, or associated validation scripts. [`.github/workflows/branch-docs.yml:3-17`]() When `FERN_TOKEN` is available, it installs Fern CLI, validates documentation structure (`fern check`), and posts a temporary preview URL as a pull request comment. [`.github/workflows/branch-docs.yml:30-108`]()

### Sync Docs Website (`sync-docs.yml`)
A reusable workflow invoked by release pipelines (`release-dev.yml`, `release-publish.yml`) or via `workflow_dispatch`. [`.github/workflows/sync-docs.yml:6-99`]() It checks out the `docs-website` branch, runs `tasks/scripts/sync_docs_website.py` via `uv`, validates the site, and coordinates publishing under concurrency group `docs-website`. [`.github/workflows/sync-docs.yml:103-202`]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Release Event / Dispatch]"
        WF_DISPATCH["workflow_dispatch / release workflow"]
    end

    subgraph "CodeEntitySpace[Workflow Pipeline]"
        SYNC_YAML[".github/workflows/sync-docs.yml"]
        SYNC_PY["tasks/scripts/sync_docs_website.py"]
        PUBLISH_WF[".github/workflows/publish-docs-website.yml"]
    end

    subgraph "FernSpace[Production Target]"
        DOCS_WEBSITE_BRANCH["docs-website Branch"]
        FERN_GEN["fern generate --docs"]
        PRODUCTION_SITE["docs.nvidia.com/openshell"]
    end

    WF_DISPATCH --> SYNC_YAML
    SYNC_YAML -- "executes" --> SYNC_PY
    SYNC_PY -- "updates" --> DOCS_WEBSITE_BRANCH
    DOCS_WEBSITE_BRANCH --> PUBLISH_WF
    PUBLISH_WF -- "runs" --> FERN_GEN
    FERN_GEN -- "publishes" --> PRODUCTION_SITE
```
Sources: [`.github/workflows/sync-docs.yml:1-202`](), [`.github/workflows/publish-docs-website.yml:1-74`]()

### Publish Docs Website (`publish-docs-website.yml`)
Manages deployment of the `docs-website` branch, supporting `preview` mode with a custom ID or `production` mode running `fern generate --docs` against `docs.nvidia.com/openshell`. [`.github/workflows/publish-docs-website.yml:4-74`]()

Sources: [`.github/workflows/sync-docs.yml:1-202`](), [`.github/workflows/branch-docs.yml:1-108`](), [`.github/workflows/publish-docs-website.yml:1-74`]()

## Style Guide and Maintenance

OpenShell follows a direct, code-first technical style guide. Contributions and documentation updates should adhere to these principles:
1. **Active Voice:** Describe system behavior directly (e.g., "The gateway issues a JWT").
2. **Code Entities:** Use backticks for all code symbols, file paths, configuration keys, and CLI commands.
3. **No Superlatives:** Avoid marketing fluff or vague adjectives.
4. **Agent-Aware Authoring:** Ensure reference pages are parseable and useful for autonomous AI agents operating within the repository.

Sources: [`fern/README.md:1-75`]()

---

# Page: RFC Process

# RFC Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/create-rfc/SKILL.md](.agents/skills/create-rfc/SKILL.md)
- [.agents/skills/create-rfc/agents/openai.yaml](.agents/skills/create-rfc/agents/openai.yaml)
- [rfc/0000-template/README.md](rfc/0000-template/README.md)
- [rfc/0001-core-architecture/README.md](rfc/0001-core-architecture/README.md)
- [rfc/0002-agent-driven-policy-management/README.md](rfc/0002-agent-driven-policy-management/README.md)
- [rfc/README.md](rfc/README.md)

</details>



Substantial changes to OpenShell are proposed via the **Request for Comments (RFC)** process. This ensures that architectural decisions, API contracts, and cross-cutting system changes are documented, debated, and agreed upon before implementation begins [rfc/README.md:1-3]().

## Purpose and Scope

The RFC process is designed for changes that are significant enough to require stakeholder input or that affect multiple components of the system [rfc/README.md:3-4](). An RFC is created only when maintainers decide an originating GitHub issue needs a structured design review [rfc/README.md:5-5](). New features always start as a GitHub issue using the feature request template rather than an unsolicited RFC pull request [rfc/README.md:3-3]().

**Use an RFC for:**
*   An architectural or design decision for the platform [rfc/README.md:35-35]().
*   Change to an API or command-line tool [rfc/README.md:36-36]().
*   Change to an internal API or tool [rfc/README.md:37-37]().
*   Add or change a company or team process [rfc/README.md:38-38]().
*   A design for testing [rfc/README.md:39-39]().

**Do NOT use an RFC for:**
*   Bug fixes [rfc/README.md:47-47]().
*   Small feature additions scoped to a single component (use a spike issue instead) [rfc/README.md:48-48]().
*   Documentation changes or dependency updates [rfc/README.md:50-51]().
*   Refactoring that doesn't change public interfaces [rfc/README.md:52-52]().

Sources: [rfc/README.md:3-54]()

## RFC Lifecycle

The lifecycle of a proposal moves from initial issue investigation to a formal document, then through a review period, and finally to consensus, implementation, and completion.

### Lifecycle Flow
"Natural Language States" to "Code Artifacts"

| Phase | Action | Code Entity / Location |
| :--- | :--- | :--- |
| **Investigation** | Explore feasibility | `create-spike` skill [.agents/skills/create-rfc/SKILL.md:24-25]() |
| **Creation** | Scaffold from template | `create-rfc` skill [.agents/skills/create-rfc/SKILL.md:1-4]() |
| **Proposal** | Create RFC folder | `rfc/NNNN-my-feature/` [rfc/README.md:101-107]() |
| **Review** | Open Pull Request | GitHub PR with `rfc` label [rfc/README.md:119-124]() |
| **Consensus** | Update Metadata | `state: accepted` in YAML [rfc/README.md:84-84]() |
| **Persistence** | Finalize Docs | `architecture/` directory [rfc/README.md:29-29]() |

Sources: [.agents/skills/create-rfc/SKILL.md:1-25](), [rfc/README.md:22-124]()

### State Transitions

RFCs track their progress using a `state` field in their YAML front matter [rfc/README.md:57-68]().

| State | Description |
| :--- | :--- |
| `draft` | The RFC is being written and is not yet ready for formal review [rfc/README.md:82-82](). |
| `review` | Under active discussion in a pull request [rfc/README.md:83-83](). |
| `accepted` | The proposal has been accepted and is ready for implementation [rfc/README.md:84-84](). |
| `rejected` | The proposal was reviewed and declined [rfc/README.md:85-85](). |
| `implemented` | The idea has been entirely implemented [rfc/README.md:86-86](). |
| `superseded` | Replaced by a newer RFC [rfc/README.md:87-87](). |

Sources: [rfc/README.md:57-87]()

### Process Diagram
The following diagram illustrates the transition from a Spike issue to an implemented RFC.

Title: "RFC Lifecycle and State Machine"
```mermaid
graph TD
    subgraph "Discovery"
        A["GitHub Issue"] --> B["Spike Issue (create-spike)"]
    end

    subgraph "Proposal (rfc/ directory)"
        B --> C["state: draft"]
        C --> D["state: review"]
    end

    subgraph "Review (GitHub PR)"
        D --> E{"Consensus?"}
        E -- "No" --> F["state: rejected"]
        E -- "Yes" --> G["state: accepted"]
    end

    subgraph "Execution"
        G --> H["Implementation PRs"]
        H --> I["state: implemented"]
        I --> J["Update architecture/ docs"]
    end
```
Sources: [rfc/README.md:78-133](), [rfc/README.md:22-29]()

## Directory Structure and Templates

Each RFC is self-contained within its own directory under `rfc/`. This allows for accompanying diagrams, mockups, or technical specifications to stay grouped with the proposal [rfc/README.md:101-109](). New proposals are generated by copying the template folder `rfc/0000-template/` [rfc/README.md:110-117]().

```text
rfc/
├── 0000-template/
│   └── README.md
├── 0001-core-architecture/
│   └── README.md
├── 0002-agent-driven-policy-management/
│   └── README.md
├── 0003-gateway-configuration/
│   └── README.md
├── 0004-sandbox-resource-requirements/
│   └── README.md
├── 0005-sandbox-proxy-egress-adapter/
│   ├── README.md
│   ├── current-shape.md
│   ├── implementation-plan.md
│   └── technical-design.md
├── 0006-driver-config-passthrough/
│   └── README.md
├── 0009-supervisor-middleware/
│   ├── README.md
│   └── appendices/
├── 0010-gateway-interceptors/
│   └── README.md
├── 0011-multi-player-design/
│   └── README.md
├── 0013-native-windows-mxc/
│   └── README.md
└── 0014-release-stability/
    ├── README.md
    ├── build-matrix.md
    ├── release-qualification.md
    └── release-version-selection.md
```

### Metadata Format
Every RFC must begin with YAML front matter capturing authors, state, and related links [rfc/README.md:57-68]():

```yaml
---
authors:
  - "@username"
state: draft
links:
  - https://github.com/NVIDIA/OpenShell/issues/NNN
---
```
Sources: [rfc/README.md:57-77](), [rfc/README.md:101-117]()

## Major Architectural RFCs

The following RFCs represent foundational decisions and active design work across the OpenShell platform (ranging from core architecture up to multi-sandbox HA supervisors):

### RFC 0001 - Core Architecture
Proposes a composable core architecture built around the **CLI**, **Gateway**, and **Supervisor** [rfc/0001-core-architecture/README.md:9-11](). It defines four internal subsystems for the gateway: compute, credentials, control-plane identity, and sandbox identity, each delegating to pluggable drivers [rfc/0001-core-architecture/README.md:13-14]().

Title: "Core Architecture (RFC 0001)"
```mermaid
graph TB
    CLI["CLI"]
    IDP["Identity Provider / CA"]

    subgraph CP ["Control Plane"]
        GW["Gateway"]
        SCH["Compute"]
        PCREDS["Credentials"]
        CPIDENT["Control Plane Identity"]
        SIDENT["Sandbox Identity"]
        GW --- SCH
        GW --- PCREDS
        GW --- CPIDENT
        GW --- SIDENT
        SCH -->|"gRPC / UDS"| CDRV["Compute Driver"]
        PCREDS -->|"gRPC / UDS"| CRDRV["Credentials Driver"]
        CPIDENT -->|"gRPC / UDS"| CPIDRV["Control Plane Identity Driver"]
        SIDENT -->|"gRPC / UDS"| SIDRV["Sandbox Identity Driver"]
    end

    subgraph DP ["Data Plane"]
        subgraph SB1 ["Sandbox 1"]
            SUP1["Supervisor"]
            ISO1["Isolation Backend"]
            AGENT1["Agent Process"]
        end
        subgraph SB2 ["Sandbox 2"]
            SUP2["Supervisor"]
            ISO2["Isolation Backend"]
            AGENT2["Agent Process"]
        end
    end

    CLI -->|gRPC| GW
    CPIDRV -->|"OIDC / OAuth2 / mTLS"| IDP
    CDRV -->|"provisions"| DP
    CDRV ~~~ SB1
    CDRV ~~~ SB2
    SUP1 -->|"gRPC (initiated by supervisor; control + relay)"| GW
    SUP2 -->|"gRPC (initiated by supervisor; control + relay)"| GW
    SUP1 --- ISO1
    SUP2 --- ISO2
    ISO1 -->|"enforces policy on"| AGENT1
    ISO2 -->|"enforces policy on"| AGENT2
    style CLI fill:#b39ddb,stroke:#9575cd,color:#fff
    style GW fill:#b39ddb,stroke:#9575cd,color:#fff
    style SCH fill:#b39ddb,stroke:#9575cd,color:#fff
    style PCREDS fill:#b39ddb,stroke:#9575cd,color:#fff
    style CPIDENT fill:#b39ddb,stroke:#9575cd,color:#fff
    style SIDENT fill:#b39ddb,stroke:#9575cd,color:#fff
    style SUP1 fill:#b39ddb,stroke:#9575cd,color:#fff
    style SUP2 fill:#b39ddb,stroke:#9575cd,color:#fff

    style CDRV fill:#a5d6a7,stroke:#81c784,color:#fff
    style CRDRV fill:#a5d6a7,stroke:#81c784,color:#fff
    style CPIDRV fill:#a5d6a7,stroke:#81c784,color:#fff
    style SIDRV fill:#a5d6a7,stroke:#81c784,color:#fff
    style IDP fill:#a5d6a7,stroke:#81c784,color:#fff
    style ISO1 fill:#a5d6a7,stroke:#81c784,color:#fff
    style ISO2 fill:#a5d6a7,stroke:#81c784,color:#fff
    style AGENT1 fill:#a5d6a7,stroke:#81c784,color:#fff
    style AGENT2 fill:#a5d6a7,stroke:#81c784,color:#fff

    LEGEND["Core vs Integrated Infrastructure"]
    style LEGEND fill:none,stroke:none,color:#666,font-size:12px
```
Sources: [rfc/0001-core-architecture/README.md:33-103]()

### RFC 0002 - Agent-Driven Policy Management
Evolves the Policy Advisor into a workflow where agents can inspect current policy, draft narrow changes, and submit them for review via `policy.local` [rfc/0002-agent-driven-policy-management/README.md:10-18](). It introduces structured L7 REST deny responses and a sandbox-local HTTP API [rfc/0002-agent-driven-policy-management/README.md:44-50]().

Sources: [rfc/0002-agent-driven-policy-management/README.md:10-50]()

### RFC 0003 - Gateway Configuration
Introduces a TOML-based configuration file (`gateway.toml`) that unifies settings for core options, TLS, OIDC, and drivers [rfc/0003-gateway-configuration/README.md:9-11](). It establishes a precedence order: CLI flags > Env Vars > TOML config > Defaults [rfc/0003-gateway-configuration/README.md:34-38]().

Sources: [rfc/0003-gateway-configuration/README.md:9-38]()

### RFC 0004 - Sandbox Resource Requirements
Documents the resource requirements model for sandboxes, defining how CPU, memory, and GPU resources are requested and allocated across different compute drivers.

Sources: [rfc/README.md:1-131]()

### RFC 0005 - Sandbox Proxy Egress Adapter
Proposes a design for a sandbox proxy egress adapter, which handles outbound network traffic from sandboxes, applying policies and re-signing requests [rfc/0005-sandbox-proxy-egress-adapter/README.md:25-39](). It refactors sandbox egress around shared authorization, destination-validation, and relay boundaries [rfc/0005-sandbox-proxy-egress-adapter/README.md:25-27]().

Title: "Unified Adapter Flow (RFC 0005)"
```mermaid
flowchart TD
    User["Userland payload / harness"]

    subgraph ExplicitProxy["Explicit proxy listener"]
        ProxyBytes["HTTP proxy bytes"]
        IsConnect{"CONNECT request?"}
        Connect["CONNECT adapter"]
        Forward["Forward HTTP adapter"]
        ProxyBytes --> IsConnect
        IsConnect -- Yes --> Connect
        IsConnect -- No --> Forward
    end

    subgraph NativeTcp["Policy DNS + native TCP"]
        NameLookup["Userland DNS lookup"]
        PolicyDns["Policy DNS adapter"]
        DnsEligible{"Eligible native TCP<br/>policy endpoint?"}
        DnsDeny["Local DNS refusal<br/>no upstream lookup"]
        TrustedDns["Trusted upstream lookup<br/>and destination filtering"]
        DnsMapping["Synthetic IP + active mapping<br/>to validated real addresses"]
        DnsAnswer["Return synthetic IP"]
        NativeConnect["Userland connect(synthetic_ip:port)"]
        TcpAdapter["Transparent TCP adapter<br/>recover mapping"]
        NameLookup --> PolicyDns
    end
```
Sources: [rfc/0005-sandbox-proxy-egress-adapter/README.md:128-152](), [rfc/0005-sandbox-proxy-egress-adapter/technical-design.md:23-40]()

### RFC 0006 - Driver Config Passthrough
Documents the design for passing infrastructure-specific configuration through the gateway to underlying compute drivers without polluting the core `Sandbox` model.

Sources: [rfc/README.md:1-131]()

### RFC 0009 - Supervisor Middleware
Introduces an extension system for hooks that can inspect, transform, and block operations [rfc/0009-supervisor-middleware/README.md:23-26](). The implementation includes `HTTP_REQUEST/PRE_CREDENTIALS` and `WEBSOCKET_MESSAGE/PRE_CREDENTIALS` hooks [rfc/0009-supervisor-middleware/appendices/protocol-extensions.md:49-56]().

Title: "Supervisor Middleware Hook Data Flow (RFC 0009)"
```mermaid
flowchart LR
    subgraph "Supervisor Proxy Flow"
        A["Incoming Request"] --> B["Policy Check"]
        B --> C["EvaluateHttpRequest"]
        C --> D["Credential Injection"]
        D --> E["Upstream Relay"]
    end

    subgraph "Middleware Service"
        F["EvaluateHttpRequest RPC"]
        G["Decision: Allow/Deny"]
        H["Transformation"]
    end

    C <--> F
    F --> G
    F --> H
```
Sources: [rfc/0009-supervisor-middleware/README.md:25-36](), [rfc/0009-supervisor-middleware/appendices/protocol-extensions.md:49-56]()

### RFC 0010 - Gateway Interceptors
Proposes a mechanism for gateway-side interceptors to modify or inspect gRPC requests and responses, enabling advanced features like auditing and custom routing.

Sources: [rfc/README.md:1-131]()

### RFC 0011 - Multi-Player Design
Outlines a multi-player design for OpenShell, enabling collaborative or multi-agent interactions within and across sandboxes.

Sources: [rfc/README.md:1-131]()

### RFC 0013 - Native Windows MXC
Details the design for native Windows 11 support using Microsoft Execution Containers (MXC), including how policies are mapped and network enforcement is handled without an in-sandbox supervisor.

Sources: [rfc/README.md:1-131]()

### RFC 0014 - Release Stability
Defines OpenShell's exit from alpha and establishes a predictable release cycle. It proposes development releases for every commit, nightly pre-releases, and qualified stable releases every Tuesday [rfc/0014-release-stability/README.md:19-21](). It also defines Stable and Experimental API maturity, compatibility, and versioning rules [rfc/0014-release-stability/README.md:21-23]().

Title: "Release Cadence and Maturity (RFC 0014)"
```mermaid
graph TD
    subgraph "Development"
        DEV_COMMIT["Commit to main"] --> DEV_RELEASE["Development Release"]
    end

    subgraph "Pre-release"
        DEV_RELEASE --> NIGHTLY_PRE["Nightly Pre-release"]
        NIGHTLY_PRE --> QUALIFICATION["Release Qualification"]
    end

    subgraph "Stable"
        QUALIFICATION -- "Passes All Checks" --> STABLE_RELEASE["Stable Release (Tuesday)"]
    end

    DEV_RELEASE -- "Early Adopters" --> NIGHTLY_PRE
    QUALIFICATION -- "Fails Checks" --> DEV_RELEASE
```
Sources: [rfc/0014-release-stability/README.md:19-80]()

---

# Page: Licensing, SBOM and Third-Party Notices

# Licensing, SBOM and Third-Party Notices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/sbom/SKILL.md](.agents/skills/sbom/SKILL.md)
- [.github/workflows/branch-docs.yml](.github/workflows/branch-docs.yml)
- [.github/workflows/publish-docs-website.yml](.github/workflows/publish-docs-website.yml)
- [.github/workflows/sync-docs.yml](.github/workflows/sync-docs.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [crates/openshell-server/Cargo.toml](crates/openshell-server/Cargo.toml)
- [crates/openshell-supervisor-process/Cargo.toml](crates/openshell-supervisor-process/Cargo.toml)
- [crates/openshell-supervisor-process/src/ssh.rs](crates/openshell-supervisor-process/src/ssh.rs)
- [deny.toml](deny.toml)
- [deploy/deb/control.in](deploy/deb/control.in)
- [deploy/deb/control.in.license](deploy/deb/control.in.license)
- [deploy/helm/openshell-workspace/templates/_helpers.tpl](deploy/helm/openshell-workspace/templates/_helpers.tpl)
- [docs/security/verify-image-contents.mdx](docs/security/verify-image-contents.mdx)
- [e2e/kubernetes/openbao-tls-values.yaml](e2e/kubernetes/openbao-tls-values.yaml)
- [e2e/rust/Cargo.lock](e2e/rust/Cargo.lock)
- [examples/governance-interceptor/Cargo.lock](examples/governance-interceptor/Cargo.lock)
- [examples/isolation-backend-v8/Cargo.lock](examples/isolation-backend-v8/Cargo.lock)
- [examples/supervisor-middleware-content-guard/Cargo.lock](examples/supervisor-middleware-content-guard/Cargo.lock)
- [scripts/keycloak-realm.json.license](scripts/keycloak-realm.json.license)
- [scripts/lint-mermaid/lint-mermaid.mjs](scripts/lint-mermaid/lint-mermaid.mjs)
- [scripts/update_license_headers.py](scripts/update_license_headers.py)
- [tests/suites/conformance/Cargo.lock](tests/suites/conformance/Cargo.lock)
- [tests/suites/features/Cargo.lock](tests/suites/features/Cargo.lock)
- [tests/testkit/Cargo.lock](tests/testkit/Cargo.lock)
- [tests/tmachine/Cargo.lock](tests/tmachine/Cargo.lock)

</details>



This page documents the tooling, automation scripts, and policy frameworks used across the OpenShell codebase to enforce source-code license headers, generate Software Bills of Materials (SBOMs), compile third-party notices, and govern dependency compliance and cryptographic boundary rules via `cargo-deny`.

---

## License Header Tooling

The OpenShell project mandates SPDX license headers across all source files. The enforcement and updating of these headers are managed by `scripts/update_license_headers.py`. 

### Implementation and Operation Modes

The script inspects file extensions to apply the correct comment syntax for `SPDX-FileCopyrightText` and `SPDX-License-Identifier` tags. For files that do not support inline block comments (such as packaging configuration templates), sidecar `.license` files are utilized—for instance, `deploy/deb/control.in.license` [deploy/deb/control.in.license:1-2]() acts as the license sidecar for `deploy/deb/control.in` [deploy/deb/control.in:1-17]().

The script operates in two distinct modes:
* **Update Mode**: Automatically inserts or updates SPDX headers on targeted source files.
* **Check Mode**: Validates that all eligible files contain the correct header, exiting with a non-zero status code if any headers are missing or malformed. This mode runs as part of pre-commit checks and CI validation pipelines.

```mermaid
graph TD
    Start["StartUpdateOrCheck"] --> Discover["discover_files()"];
    Discover --> Filter{"is_excluded(path)"};
    Filter -- Yes --> Skip["SkipFile"];
    Filter -- No --> Style{"get_comment_style(path)"};
    Style -- SidecarRequired --> Sidecar["CheckSidecarFile()"];
    Style -- InlineSupported --> Read["readFile()"];
    Read --> Validate{"has_valid_header()"};
    Validate -- Yes --> NoOp["NoChangeNeeded"];
    Validate -- No --> Mode{"ExecutionMode"};
    Mode -- Update --> Inject["make_header() & WriteFile()"];
    Mode -- Check --> Fail["ReportErrorAndExit()"];
```
**Diagram: License Header Tooling Flow (Code Entity Space)**
Sources: `scripts/update_license_headers.py`, `deploy/deb/control.in.license`

Sources: `scripts/update_license_headers.py`, `deploy/deb/control.in.license`, `deploy/deb/control.in`

---

## SBOM Generation

Software Bill of Materials (SBOMs) are compiled using `syft` combined with custom Python utility scripts. The workflow is automated via task definitions in `tasks/sbom.toml`.

### Pipeline Stages

1. **Generation (`sbom:generate`)**: Scans the workspace directory using `syft` to produce a CycloneDX JSON SBOM (`openshell-source-VERSION.cdx.json`), omitting development and build artifacts such as `.github/`, `.venv/`, and target directories.
2. **License Resolution (`sbom:resolve`)**: Executes `deploy/sbom/resolve_licenses.py` to query public registries (such as crates.io, npm, and PyPI) concurrently using a thread pool, filling in missing or hash-based license entries with canonical identifiers.
3. **CSV Export (`sbom:csv`)**: Converts the resolved CycloneDX JSON SBOM into a human-readable summary CSV (`openshell-source-VERSION.csv`) via `deploy/sbom/sbom_to_csv.py`.
4. **Advisory Check (`sbom:check`)**: Performs a validation pass to detect any remaining unresolved licenses.

```mermaid
graph TD
    SbomStart["mise run sbom"] --> Generate["sbom:generate (syft)"];
    Generate --> CdxJson["Generate .cdx.json"];
    CdxJson --> Resolve["sbom:resolve (resolve_licenses.py)"];
    Resolve --> Query["Query Registries (crates.io / npm / PyPI)"];
    Query --> Csv["sbom:csv (sbom_to_csv.py)"];
    Csv --> ExportCsv["Generate openshell-source-VERSION.csv"];
    ExportCsv --> Check["sbom:check (Advisory Validation)"];
```
**Diagram: SBOM Generation Pipeline**
Sources: `tasks/sbom.toml`, `deploy/sbom/resolve_licenses.py`

Sources: `tasks/sbom.toml`, `deploy/sbom/resolve_licenses.py`

---

## Third-Party Notices and Cargo About

To comply with licensing distribution requirements for bundled third-party libraries, OpenShell generates a unified `THIRD-PARTY-NOTICES` document.

### Generation Workflow

The process is triggered via `mise run notices`, which executes `scripts/generate_third_party_notices.py`. This script invokes `cargo-about`, utilizing configuration rules defined in `about.toml` to categorize and format dependency licenses into the final notice output. Additionally, build-time version strings and metadata are injected via build scripts like `crates/openshell-core/build.rs` [crates/openshell-core/build.rs:1-118]() to ensure artifact traceability.

```mermaid
graph TD
    NoticeStart["mise run notices"] --> Script["scripts/generate_third_party_notices.py"];
    Script --> CargoAbout["Invoke cargo-about"];
    CargoAbout --> Config["Read about.toml"];
    Config --> Format["Format License Text"];
    Format --> Output["Generate THIRD-PARTY-NOTICES"];
```
**Diagram: Third-Party Notice Generation Flow**
Sources: `about.toml`, `THIRD-PARTY-NOTICES`, `crates/openshell-core/build.rs`

Sources: `about.toml`, `THIRD-PARTY-NOTICES`, `crates/openshell-core/build.rs`

---

## Cargo Deny Policy and Compliance

Dependency security advisories, license compliance, and architectural boundary rules are enforced using `cargo-deny`, configured via `deny.toml`.

### Policy Enforcement Areas

* **Advisories**: Integrates RustSec and NVD vulnerability databases, treating unmaintained dependencies as workspace errors and flagging yanked crates (`deny.toml:12-18` [deny.toml:12-18]()).
* **Allowed Licenses**: Restricts permitted dependency licenses to an approved permissive set, including Apache-2.0, MIT, BSD variants, BSL-1.0, ISC, Zlib, and CC0-1.0 (`deny.toml:25-44` [deny.toml:25-44]()).
* **Cryptographic Dependency Guardrails**: Enforces strict wrapper policies to ensure that cryptographic implementations (such as `aws-lc-rs`, `ring`, and native `openssl` bindings) remain strictly behind approved provider facades like `openshell-crypto` (`deny.toml:50-258` [deny.toml:50-258]()).

```mermaid
graph TD
    DenyStart["cargo-deny check"] --> ReadConfig["Read deny.toml"];
    ReadConfig --> Adv["Advisories Check (RustSec / NVD)"];
    ReadConfig --> Lic["License Compliance Check"];
    ReadConfig --> Bans["Cryptographic Dependency & Wrapper Bans"];
    Adv --> Pass{"Valid?"};
    Lic --> Pass;
    Bans --> Pass;
    Pass -- Yes --> Success["Build Gate Passed"];
    Pass -- No --> Fail["Build Failure / Policy Violation"];
```
**Diagram: Cargo Deny Policy Enforcement Engine**
Sources: `deny.toml`, `Cargo.toml`

Sources: `deny.toml`, `Cargo.toml`

---

# Page: Testing & Quality

# Testing & Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/helm-dev-environment/SKILL.md](.agents/skills/helm-dev-environment/SKILL.md)
- [TESTING.md](TESTING.md)
- [e2e/with-kube-gateway.sh](e2e/with-kube-gateway.sh)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tasks/test.toml](tasks/test.toml)

</details>



This page provides a high-level overview of the testing and quality assurance strategies employed in the OpenShell codebase. Our approach follows a test pyramid model, encompassing unit tests, integration tests, end-to-end (`e2e`) tests, and specialized conformance suites. This layered strategy ensures robustness, correctness, and adherence to specifications across various components and deployment environments.

## Test Pyramid Overview

The OpenShell testing strategy is structured as a pyramid, with a broad base of fast, isolated unit tests, a middle layer of integration tests, and a narrower top layer of comprehensive E2E and conformance tests. This structure optimizes for feedback speed and test coverage efficiency across Rust, Python, and TypeScript SDK components [TESTING.md:1-24]().

Title: Test Pyramid Architecture
```mermaid
graph TD
    A["E2E & Conformance Tests"]
    B["VM-Based Integration Harness"]
    C["Integration Tests"]
    D["Unit Tests"]

    D --> C
    C --> B
    B --> A
```
Sources: [TESTING.md:1-24]()

## E2E Test Suites

End-to-end (`e2e`) tests validate the complete OpenShell system, from CLI interaction to sandbox execution, across various compute drivers. These tests are critical for verifying the system's behavior in realistic deployment scenarios. The E2E suite includes both Rust and Python-based tests, and supports different gateway wrappers for Docker, Podman, VM, and Kubernetes environments [tasks/test.toml:99-110](). Specialized tests cover areas like MCP conformance, policy advisor functionality, and GPU-enabled sandboxes.

For details, see [E2E Test Suites](#12.1).
Sources: [tasks/test.toml:99-114](), [TESTING.md:156-178]()

## Conformance Suites

The `openshell-conformance` crate defines a set of scenarios and tests to ensure that OpenShell implementations adhere to expected behavior and specifications. This suite is crucial for validating the core functionality and interoperability of the system, especially across different compute drivers and configurations. It includes tests for various drivers and features, and can be run via a dedicated conformance CLI.

For details, see [Conformance Suites](#12.2).
Sources: [tasks/test.toml:115-130](), [flake.nix:135-144]()

## VM-Based Integration Harness (tmachine, nix, ansible)

For more complex integration scenarios, OpenShell utilizes a VM-based integration harness. This harness, built around `tests/config.nix`, `tests/tmachine`, and Ansible playbooks, allows for testing OpenShell within disposable guest virtual machines. This setup is particularly useful for validating distro and package compatibility, as well as ensuring the correct interaction of OpenShell components in a full operating system environment.

For details, see [VM-Based Integration Harness (tmachine, nix, ansible)](#12.3).
Sources: [TESTING.md:21-23](), [flake.nix:129-134]()

## Unit Tests and Helm Chart Tests

Unit tests form the foundation of our testing pyramid, providing rapid feedback on individual components. Rust unit tests are typically co-located with the code using `#[cfg(test)]` modules, while integration tests reside in `crates/*/tests/`. Python unit tests follow a `*_test.py` naming convention and use mock-based patterns for isolated testing. Additionally, Helm chart tests ensure the correctness of our Kubernetes deployment configurations.

For details, see [Unit Tests and Helm Chart Tests](#12.4).
Sources: [TESTING.md:14-45](), [TESTING.md:132-155]()

## Test Execution Flow

The `mise run test` command orchestrates the execution of various test suites, including Rust, Python, and TypeScript SDK tests, along with specialized checks for SBOM, `install.sh`, and documentation. The `mise run e2e` command focuses on end-to-end tests, typically spinning up a Docker-backed or Kubernetes gateway for the test run [tasks/test.toml:6-27]().

Title: Test Execution Task Graph
```mermaid
graph TD
    A[("mise run test")] --> B["test:rust"]
    A --> C["test:python"]
    A --> D["sdk:ts:test"]
    A --> E["test:sbom"]
    A --> F["test:install-sh"]
    A --> G["test:build-env"]
    A --> H["test:gateway-pull-policy"]
    A --> I["test:e2e-image-overrides"]
    A --> J["test:gateway-config"]
    A --> K["test:packaging-assets"]
    A --> L["test:qualification-summary"]
    A --> M["test:codex-security-release-range"]
    A --> N["test:docs-website"]
    A --> O["test:docs-nav"]

    P[("mise run e2e")] --> Q["e2e:rust"]
    P --> R["e2e:python"]
    P --> S["e2e:mcp"]

    subgraph "Rust Test Execution"
        B --> B1["cargo test --workspace --exclude openshell-server"]
        B --> B2["cargo test -p openshell-server --features test-support"]
        B --> B3["cargo nextest run --config-file .config/nextest.toml --manifest-path examples/supervisor-middleware-content-guard/Cargo.toml"]
    end

    subgraph "Python Test Execution"
        C --> C1["uv run pytest python/"]
    end

    subgraph "E2E Rust Execution"
        Q --> Q1["e2e/rust/e2e-docker.sh"]
        Q1 --> Q2["e2e_run_openshell_conformance 'Docker'"]
        Q1 --> Q3["cargo test --manifest-path e2e/rust/Cargo.toml --features e2e-docker"]
    end

    subgraph "E2E Python Execution"
        R --> R1["e2e/with-docker-gateway.sh"]
        R1 --> R2["uv run pytest e2e/python"]
    end

    subgraph "E2E MCP Conformance"
        S --> S1["e2e/mcp-conformance.sh"]
    end
```
Sources: [tasks/test.toml:6-27](), [tasks/test.toml:99-110](), [tasks/test.toml:158-163]()

---

# Page: E2E Test Suites

# E2E Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/policy-advisor/test.sh](e2e/policy-advisor/test.sh)
- [e2e/policy-advisor/wait-smoke.sh](e2e/policy-advisor/wait-smoke.sh)
- [e2e/python/test_sandbox_api.py](e2e/python/test_sandbox_api.py)
- [e2e/rust/Cargo.toml](e2e/rust/Cargo.toml)
- [e2e/rust/e2e-docker.sh](e2e/rust/e2e-docker.sh)
- [e2e/rust/e2e-kubernetes.sh](e2e/rust/e2e-kubernetes.sh)
- [e2e/rust/e2e-podman.sh](e2e/rust/e2e-podman.sh)
- [e2e/rust/e2e-vm.sh](e2e/rust/e2e-vm.sh)
- [e2e/rust/src/harness/sandbox.rs](e2e/rust/src/harness/sandbox.rs)
- [e2e/rust/tests/credential_drivers.rs](e2e/rust/tests/credential_drivers.rs)
- [e2e/rust/tests/driver_config_volume.rs](e2e/rust/tests/driver_config_volume.rs)
- [e2e/rust/tests/gpu/workloads.rs](e2e/rust/tests/gpu/workloads.rs)
- [e2e/rust/tests/provider_auto_create.rs](e2e/rust/tests/provider_auto_create.rs)
- [e2e/rust/tests/sandbox_labels.rs](e2e/rust/tests/sandbox_labels.rs)
- [e2e/rust/tests/sandbox_lifecycle.rs](e2e/rust/tests/sandbox_lifecycle.rs)
- [e2e/rust/tests/vm_overlay.rs](e2e/rust/tests/vm_overlay.rs)
- [e2e/support/gateway-common.sh](e2e/support/gateway-common.sh)
- [e2e/with-docker-gateway.sh](e2e/with-docker-gateway.sh)
- [e2e/with-podman-gateway.sh](e2e/with-podman-gateway.sh)
- [sdk/go/README.md](sdk/go/README.md)
- [sdk/go/docs/src/api/fake.md](sdk/go/docs/src/api/fake.md)
- [sdk/go/docs/src/getting-started.md](sdk/go/docs/src/getting-started.md)
- [sdk/go/go.mod](sdk/go/go.mod)
- [sdk/go/go.sum](sdk/go/go.sum)
- [sdk/go/mise.toml](sdk/go/mise.toml)

</details>



This document describes the end-to-end (E2E) testing system that validates OpenShell's complete functionality in a CI environment. The E2E test workflow pulls freshly-built component images by SHA, bootstraps a local gateway using various compute drivers (Docker, Podman, Kubernetes, VM), and executes Python and Rust test suites to ensure system integrity.

## Workflow Structure

The E2E test system is orchestrated primarily through [.github/workflows/e2e-test.yml:1-128](), which is called by [.github/workflows/branch-e2e.yml:126-140]() for pull requests. Unlike simple unit tests, E2E tests require a functional gateway and supervisor image.

### PR CI and Label Gating
OpenShell uses self-hosted runners for GPU and ARM access. PRs from external contributors are mirrored to `pull-request/<N>` branches by `copy-pr-bot` before E2E tests can run [CI.md:9-11]().

Three opt-in labels trigger the suites:
- `test:e2e`: Runs standard Python, Rust, and MCP suites [.github/workflows/branch-e2e.yml:45-45](), [CI.md:17-18]().
- `test:e2e-gpu`: Runs GPU-specific tests on NVIDIA hardware [.github/workflows/branch-e2e.yml:46-46](), [CI.md:19-19]().
- `test:e2e-kubernetes`: Runs tests against High Availability (HA) and credential-driver scenarios [.github/workflows/e2e-kubernetes-test.yml:1-134](), [CI.md:20-22]().

**Sources:** [.github/workflows/branch-e2e.yml:1-78](), [.github/workflows/e2e-test.yml:1-128](), [CI.md:1-27]()

### E2E Test Workflow Execution Flow

The workflow follows a matrix strategy to validate different environments in parallel. Prebuilt artifacts (CLI and Gateway) are shared across jobs to reduce compilation overhead.

**E2E Build and Execution Flow**
```mermaid
graph TB
    subgraph "Build Phase (branch-e2e.yml)"
        buildGateway[build-gateway] -- "ghcr.io image" --> e2eTestYml[e2e-test.yml]
        buildSupervisor[build-supervisor] -- "ghcr.io image" --> e2eTestYml
        buildCli[build-cli] -- "Artifact" --> e2eTestYml
        buildConformance[build-conformance] -- "Artifact" --> e2eTestYml
    end

    subgraph "Matrix: E2E Suite (e2e-test.yml)"
        direction TB
        suitePython[suite: python]
        suiteRustDocker[suite: rust-docker]
        suiteMcp[suite: mcp]
        suiteOidcPython[suite: oidc-python]
        suiteKube[suite: kubernetes]
        suiteGpu[suite: gpu]
        suitePodman[suite: podman]
        suiteVm[suite: vm]
    end

    subgraph "Execution (with-docker-gateway.sh)"
        startEphemeralGatewayDocker[Start Ephemeral Gateway (Docker)]
        runCargoTestDocker[Run cargo test]
        cleanupContainersDocker[Cleanup Containers]

        suiteRustDocker --> startEphemeralGatewayDocker
        startEphemeralGatewayDocker --> runCargoTestDocker
        runCargoTestDocker --> cleanupContainersDocker
    end

    subgraph "Execution (with-podman-gateway.sh)"
        startEphemeralGatewayPodman[Start Ephemeral Gateway (Podman)]
        runCargoTestPodman[Run cargo test]
        cleanupContainersPodman[Cleanup Containers]

        suitePodman --> startEphemeralGatewayPodman
        startEphemeralGatewayPodman --> runCargoTestPodman
        runCargoTestPodman --> cleanupContainersPodman
    end

    subgraph "Execution (e2e-kubernetes-test.yml)"
        setupKindCluster[Set up kind cluster]
        runKubeE2E[Run Kubernetes E2E]

        suiteKube --> setupKindCluster
        setupKindCluster --> runKubeE2E
    end

    subgraph "Execution (e2e-vm.sh)"
        buildVmPrereqs[Build VM Prerequisites]
        startEphemeralGatewayVm[Start Ephemeral Gateway (VM)]
        runCargoTestVm[Run cargo test]
        cleanupVm[Cleanup VM]

        suiteVm --> buildVmPrereqs
        buildVmPrereqs --> startEphemeralGatewayVm
        startEphemeralGatewayVm --> runCargoTestVm
        runCargoTestVm --> cleanupVm
    end

    e2eTestYml -.-> suitePython
    e2eTestYml -.-> suiteRustDocker
    e2eTestYml -.-> suiteMcp
    e2eTestYml -.-> suiteOidcPython
    e2eTestYml -.-> suiteKube
    e2eTestYml -.-> suiteGpu
    e2eTestYml -.-> suitePodman
    e2eTestYml -.-> suiteVm

    buildGateway -.-> startEphemeralGatewayDocker
    buildGateway -.-> startEphemeralGatewayPodman
    buildGateway -.-> startEphemeralGatewayVm
    buildGateway -.-> setupKindCluster
    buildCli -.-> runCargoTestDocker
    buildCli -.-> runCargoTestPodman
    buildCli -.-> runCargoTestVm
    buildCli -.-> runKubeE2E
    buildConformance -.-> runCargoTestDocker
    buildConformance -.-> runCargoTestPodman
    buildConformance -.-> runCargoTestVm
    buildConformance -.-> runKubeE2E
```

**Sources:** [.github/workflows/e2e-test.yml:41-65](), [.github/workflows/branch-e2e.yml:79-111](), [tasks/test.toml:81-83](), [.github/workflows/branch-e2e.yml:108-131]()

## Test Environment Bootstrap

Tests are executed using wrapper scripts that manage the lifecycle of a standalone gateway. These scripts isolate CLI metadata from the developer's real configuration by setting `XDG_CONFIG_HOME` to an ephemeral work directory [e2e/with-kube-gateway.sh:99-100](), [e2e/with-podman-gateway.sh:141-142]().

### Compute Driver Scenarios
- **Docker**: The default driver used for smoke tests. The harness handles host-to-container path resolution for GitHub Actions [tasks/test.toml:119-122](). The `e2e/with-docker-gateway.sh` script manages the Docker gateway lifecycle, including sandbox container logging and cleanup [e2e/with-docker-gateway.sh:143-174]().
- **Podman**: Validates compatibility with Podman. The **Rootless** mode runs directly on the Ubuntu host to observe AppArmor and user namespace policies [.github/workflows/e2e-test.yml:129-137](), [tasks/test.toml:164-167](). The `e2e/with-podman-gateway.sh` script handles Podman-specific setup, including XDG configuration and network management [e2e/with-podman-gateway.sh:67-80](), [e2e/with-podman-gateway.sh:141-177]().
- **Kubernetes**: Uses `kind` (Kubernetes in Docker) to deploy the OpenShell Helm chart. Local images are loaded into `kind` nodes before `mise run e2e:kubernetes` is executed [.github/workflows/e2e-kubernetes-test.yml:111-134](), [tasks/test.toml:170-175]().
- **MicroVM**: Validates the `openshell-driver-vm` runtime using the VM compute driver [e2e/rust/e2e-vm.sh:1-415](). The `e2e/rust/e2e-vm.sh` script builds necessary VM components (libkrun, bundled supervisor) and manages the gateway lifecycle [e2e/rust/e2e-vm.sh:79-132]().

### High Availability (HA) and Database Scenarios
The `test:e2e-kubernetes` label exercises multi-replica synchronization.
- **External PostgreSQL**: When `OPENSHELL_E2E_KUBE_DB_SCENARIOS=1` is set, the harness deploys an ephemeral PostgreSQL fixture and configures the gateway to use it via a Kubernetes Secret [e2e/with-kube-gateway.sh:32-35](), [e2e/with-kube-gateway.sh:150-170]().
- **Credential Drivers**: Tests backends like `kubernetes-secrets` and `vault` (using an OpenBao fixture) for secure provider credential storage [e2e/with-kube-gateway.sh:43-48](), [e2e/with-kube-gateway.sh:185-201]().

**Sources:** [e2e/with-kube-gateway.sh:1-201](), [tasks/test.toml:170-175](), [.github/workflows/e2e-kubernetes-test.yml:1-134](), [e2e/with-docker-gateway.sh:1-181](), [e2e/with-podman-gateway.sh:1-177](), [e2e/rust/e2e-vm.sh:1-415]()

## Python E2E Test Suite

The Python suite leverages the `openshell` SDK to perform high-level agent interactions and OIDC authorization flows.

### Implementation Details
- **Parallelism**: Uses `pytest-xdist` with a default of 5 parallel workers (`-n ${E2E_PARALLEL:-5}`) [tasks/test.toml:159-162]().
- **OIDC Testing**: Specialized jobs like `oidc-python` run against a Keycloak fixture to validate workspace authorization [.github/workflows/e2e-test.yml:53-55](), [tasks/test.toml:125-131]().
- **Environment**: Requires `python:proto` task to generate gRPC stubs before execution [.github/workflows/e2e-test.yml:119-121](), [tasks/test.toml:158-158]().
- **Sandbox Fixture**: The `sandbox` fixture from `e2e/python/conftest.py` provides a factory for creating and managing sandbox lifecycles within tests [TESTING.md:127-129]().
- **`exec_python`**: This utility serializes a Python callable using `cloudpickle`, sends it to the sandbox for execution, and returns the result. It requires specific patterns for closures or bound methods to avoid serialization issues [TESTING.md:137-169]().

**Sources:** [tasks/test.toml:155-162](), [.github/workflows/e2e-test.yml:50-55](), [TESTING.md:110-177](), [e2e/python/conftest.py]().

## Rust E2E Test Suite

The Rust suite ([e2e/rust/Cargo.toml]()) focuses on CLI conformance, protocol inspection, and security enforcement.

### Conformance and Protocol Testing
- **CLI Conformance**: The `e2e_run_openshell_conformance` function, sourced from `e2e/support/conformance.sh`, executes the `openshell-conformance` binary against the running gateway. This is a core part of Docker, Podman, and VM Rust E2E tests [e2e/rust/e2e-docker.sh:21](), [e2e/rust/e2e-podman.sh:72](), [e2e/rust/e2e-vm.sh:300]().
- **WebSocket Conformance**: Validates interactive terminal stability and L7 protocol handling [tasks/test.toml:140-145](), [e2e/rust/Cargo.toml:172-174]().
- **MCP Conformance**: Checks the Model Context Protocol implementation against the official `modelcontextprotocol/conformance` repository [.github/workflows/e2e-test.yml:100-109](), [tasks/test.toml:147-150]().
- **Policy Advisor E2E**: Tests mechanistic L4 smoke and proposal generation [tasks/test.toml:235]().
- **Sandbox Lifecycle**: Tests in `e2e/rust/tests/sandbox_lifecycle.rs` cover various aspects of sandbox management, including `exec` behavior, large output handling, and cleanup [e2e/rust/tests/sandbox_lifecycle.rs:115-207](). The `SandboxGuard` struct in `e2e/rust/src/harness/sandbox.rs` provides RAII-style cleanup for sandboxes created during tests [e2e/rust/src/harness/sandbox.rs:89-102]().

### GPU E2E Tests
GPU tests verify that the `NVIDIA_VISIBLE_DEVICES` injection and CDI (Container Device Interface) specs are correctly handled.
- **Workload Building**: Test images are built locally via `e2e:workloads:build` [tasks/test.toml:94-96]().
- **Execution**: Runs on native runners with GPU access, verifying device visibility within the sandbox [tasks/test.toml:90-92](), [e2e/rust/Cargo.toml:232-234](). The `e2e-gpu-test.yaml` workflow specifically targets GPU runners and performs Docker GPU prerequisite checks like `docker info --format '{{json .CDISpecDirs}}'` and `nvidia-smi -L` [.github/workflows/e2e-gpu-test.yaml:78-80]().
- **GPU Baseline Paths**: The `enrich_gpu_filesystem_paths` function in `crates/openshell-sandbox/src/boundary_server.rs` dynamically adds necessary filesystem paths for GPU devices to the sandbox policy based on detected hardware [crates/openshell-sandbox/src/boundary_server.rs:108-153]().

### Entity Mapping: Code to Test

**Code to E2E Entity Mapping**
```mermaid
classDiagram
    class E2E_Workflows {
        +branch-e2e.yml
        +e2e-test.yml
        +e2e-kubernetes-test.yml
        +e2e-gpu-test.yaml
    }
    class Mise_Tasks {
        +e2e:rust [tasks/test.toml:119]
        +e2e:python [tasks/test.toml:155]
        +e2e:mcp [tasks/test.toml:147]
        +e2e:kubernetes [tasks/test.toml:170]
        +e2e:vm [tasks/test.toml:205]
        +e2e:gpu [tasks/test.toml:90]
        +e2e:workloads:build [tasks/test.toml:94]
    }
    class Test_Harness_Scripts {
        +e2e/with-docker-gateway.sh
        +e2e/with-podman-gateway.sh
        +e2e/with-kube-gateway.sh
        +e2e/rust/e2e-vm.sh
        +e2e/rust/src/harness/sandbox.rs::SandboxGuard
    }
    class Rust_Tests {
        +e2e/rust/tests/policy_activation.rs
        +e2e/rust/tests/provider_files.rs
        +e2e/rust/tests/oidc_pkce.rs
        +e2e/rust/tests/vm_overlay.rs
        +e2e/rust/tests/custom_image.rs
        +e2e/rust/tests/service_bearer_passthrough.rs
        +e2e/rust/tests/rootfs_tar.rs
        +e2e/rust/tests/docker_preflight.rs
        +e2e/rust/tests/docker_corporate_proxy.rs
        +e2e/rust/tests/driver_config_volume.rs
        +e2e/rust/tests/gateway_start.rs
        +e2e/rust/tests/local_driver_token_restart.rs
        +e2e/rust/tests/ephemeral_cleanup.rs
        +e2e/rust/tests/podman_gateway_start.rs
        +e2e/rust/tests/podman_host_gateway.rs
        +e2e/rust/tests/podman_corporate_proxy.rs
        +e2e/rust/tests/podman_oci_identity.rs
        +e2e/rust/tests/podman_resource_limits.rs
        +e2e/rust/tests/provider_refresh_handles.rs
        +e2e/rust/tests/provider_readiness.rs
        +e2e/rust/tests/vm_gateway_start.rs
        +e2e/rust/tests/vm_corporate_proxy.rs
        +e2e/rust/tests/provider_token_exchange.rs
        +e2e/rust/tests/kubernetes_ha_rebalancing.rs
        +e2e/rust/tests/kubernetes_corporate_proxy.rs
        +e2e/rust/tests/credential_gating.rs
        +e2e/rust/tests/websocket_conformance.rs
        +e2e/rust/tests/user_namespaces.rs
        +e2e/rust/tests/host_gateway_alias.rs
        +e2e/rust/tests/forward_proxy_l7_bypass.rs
        +e2e/rust/tests/forward_proxy_graphql_l7.rs
        +e2e/rust/tests/forward_proxy_jsonrpc_l7.rs
        +e2e/rust/tests/workspace_lifecycle.rs
        +e2e/rust/tests/sandbox_templates.rs
        +e2e/rust/tests/proxy_egress_pipeline.rs
        +e2e/rust/tests/workspace_namespace_managed.rs
        +e2e/rust/tests/workspace_namespace_operator.rs
        +e2e/rust/tests/gpu.rs
        +openshell-conformance-cli
    }
    class Python_Tests {
        +e2e/python/test_security_tls.py
        +e2e/python/conftest.py::sandbox
    }
    class Core_Components {
        +crates/openshell-sandbox/src/boundary_server.rs::enrich_gpu_filesystem_paths
        +crates/openshell-sandbox-backend/src/runtime.rs::OpenShellRuntimeBackend
        +crates/openshell-sandbox-backend/src/boundary_protocol.rs::NativeLinuxSandboxAuditEvidence
    }

    E2E_Workflows --> Mise_Tasks : triggers
    Mise_Tasks --> Test_Harness_Scripts : executes
    Test_Harness_Scripts --> Rust_Tests : runs
    Test_Harness_Scripts --> Python_Tests : runs
    Rust_Tests --> Core_Components : interacts with
    Python_Tests --> Core_Components : interacts with
```

**Sources:** [tasks/test.toml:81-235](), [.github/workflows/branch-e2e.yml:126-193](), [e2e/rust/Cargo.toml:1-245](), [e2e/rust/e2e-docker.sh:1-52](), [e2e/rust/e2e-podman.sh:1-104](), [.github/workflows/e2e-gpu-test.yaml:1-80](), [e2e/rust/tests/sandbox_lifecycle.rs:1-207](), [e2e/rust/src/harness/sandbox.rs:1-174](), [crates/openshell-sandbox/src/boundary_server.rs:108-153](), [crates/openshell-sandbox-backend/src/runtime.rs:75-106](), [crates/openshell-sandbox-backend/src/boundary_protocol.rs:105-168]().

## Disposable Linux VMs for Package Validation

The `nix/test-guest/` harness provides a robust system for booting and configuring disposable Linux virtual machines (VMs) via QEMU. This is crucial for validating OpenShell packages (DEB, RPM, Snap) across various distributions and configurations.

### Architecture and Components
The system leverages Nix, QEMU, and Ansible to manage VM lifecycles.
- `default.nix`: Assembles the guest and cache flake apps, selecting host architecture and acceleration, and exposing distro profiles and configuration playbooks [nix/test-guest/default.nix:59-84]().
- `run.sh`: Manages the disposable guest lifecycle, including cache lookup, cloud-image realization, cloud-init seed creation, QEMU startup, SSH readiness, Ansible execution, artifact installation, guest command execution, and cleanup [nix/test-guest/README.md:60-61]().
- `cache.sh`, `cache-lib.sh`, `cache-seal.sh`: Handle disk caching, identity, validation, and state removal before capture [nix/test-guest/README.md:62-64]().
- `distros/*.nix`: Define immutable base-image catalogs for various distributions like Ubuntu, CentOS, Fedora, and Rocky [nix/test-guest/README.md:65-66](), [nix/test-guest/default.nix:20-26]().
- `configuration/*.yml`: Ansible playbooks that layer optional capabilities (e.g., Docker, rootless Podman, SELinux, Snapd) onto a base guest [nix/test-guest/README.md:67-68](), [nix/test-guest/default.nix:28-33]().
- `provisioners/roles/*`: Per-run Ansible roles that set up the system after artifacts are installed, not part of the cached VM [nix/test-guest/README.md:69-70](), [nix/test-guest/default.nix:43-48]().

### Supported Distributions and Configurations
The `nix run .#test-guest -- --list` command can be used to list available distros and configurations [nix/test-guest/README.md:96-98]().
- **Distros**: Ubuntu 24.04, Ubuntu 26.04, CentOS Stream 10, Fedora 44, Rocky Linux 9 [nix/test-guest/README.md:75-79]().
- **Configurations**:
    - `docker`: Installs and configures Docker.
    - `podman-rootless`: Configures rootless Podman, supporting Fedora and Ubuntu 26.04+ [nix/test-guest/README.md:87-92]().
    - `selinux`: Installs tooling, enables enforcing mode, and verifies SELinux [nix/test-guest/README.md:132-141]().
    - `snapd`: Prepares `snapd` for local Snap lifecycle experiments on Ubuntu [nix/test-guest/README.md:81-85]().

### Usage
Users can boot an interactive VM, apply configurations, and install packages:
```bash
# Boot a base Ubuntu VM
nix run .#test-guest -- --distro ubuntu-24-04

# Apply Docker configuration
nix run .#test-guest -- --distro ubuntu-24-04 --with docker

# Install a .deb package
nix run .#test-guest -- --distro ubuntu-24-04 --install /path/to/openshell.deb

# Run a command inside the VM
nix run .#test-guest -- --distro rocky --with selinux -- getenforce
```
The `--copy` argument allows copying files to the guest, preserving permissions or setting a specific mode [nix/test-guest/run.sh:104-107](), [nix/test-guest/README.md:149-151]().

**Test Guest Harness Overview**
```mermaid
graph TD
    User[User/CI] --> NixRun["nix run .#test-guest -- ..."]
    NixRun --> RunScript[nix/test-guest/run.sh]

    subgraph "Guest VM Lifecycle (run.sh)"
        CacheLookup[Cache Lookup (cache.sh)]
        CloudImageRealization[Cloud Image Realization]
        CloudInitSeedCreation[Cloud-init Seed Creation]
        QEMUStartup[QEMU Startup]
        SSHReadiness[SSH Readiness]
        AnsibleExecution[Ansible Execution (configuration/*.yml)]
        ArtifactInstallation[Artifact Installation (--install, --copy)]
        GuestCommandExecution[Guest Command Execution]
        Cleanup[Cleanup]

        RunScript --> CacheLookup
        CacheLookup --> CloudImageRealization
        CloudImageRealization --> CloudInitSeedCreation
        CloudInitSeedCreation --> QEMUStartup
        QEMUStartup --> SSHReadiness
        SSHReadiness --> AnsibleExecution
        AnsibleExecution --> ArtifactInstallation
        ArtifactInstallation --> GuestCommandExecution
        GuestCommandExecution --> Cleanup
    end

    subgraph "Nix Store Catalogs (default.nix)"
        DistroCatalog[distros/*.nix]
        ConfigurationCatalog[configuration/*.yml]
        ProvisionerCatalog[provisioners/roles/*]

        RunScript --> DistroCatalog
        RunScript --> ConfigurationCatalog
        RunScript --> ProvisionerCatalog
    end

    DistroCatalog -- "Image URL, Hash, OS Info" --> CloudImageRealization
    ConfigurationCatalog -- "Ansible Playbooks" --> AnsibleExecution
    ProvisionerCatalog -- "Ansible Roles" --> ArtifactInstallation
```

**Sources:** [nix/test-guest/README.md:1-157](), [nix/test-guest/run.sh:1-247](), [nix/test-guest/default.nix:1-147]()

## CI Quality Gates

Status checks are aggregated in the `Required CI Gates` (documented in `CI.md`) to provide clear pass/fail feedback on PRs.

- **OpenShell / Branch Checks**: Basic validation of the mirror and unit tests [CI.md:104-104]().
- **OpenShell / E2E**: Aggregated result of standard Docker, Podman, and Rust/Python suites [CI.md:105-105]().
- **OpenShell / GPU E2E**: Tracking for specialized GPU runner jobs [CI.md:106-106]().
- **Label Help**: A bot provides instructions to maintainers when labels are applied, pointing to the specific run IDs for manual re-triggering [.github/workflows/e2e-label-help.yml:1-83]().

**Sources:** [CI.md:7-28](), [.github/workflows/branch-e2e.yml:18-77](), [.github/workflows/e2e-label-help.yml:37-81]()

---

# Page: Conformance Suites

# Conformance Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e-suites.yml](.github/workflows/e2e-suites.yml)
- [crates/openshell-cli/tests/sandbox_upload_integration.rs](crates/openshell-cli/tests/sandbox_upload_integration.rs)
- [crates/openshell-conformance/src/lib.rs](crates/openshell-conformance/src/lib.rs)
- [crates/openshell-conformance/src/scenarios/file_transfer.rs](crates/openshell-conformance/src/scenarios/file_transfer.rs)
- [crates/openshell-conformance/src/scenarios/mod.rs](crates/openshell-conformance/src/scenarios/mod.rs)
- [crates/openshell-conformance/src/scenarios/policy_behavior.rs](crates/openshell-conformance/src/scenarios/policy_behavior.rs)
- [docs/upgrade/0-1-0.mdx](docs/upgrade/0-1-0.mdx)
- [e2e/policy-advisor/README.md](e2e/policy-advisor/README.md)
- [tasks/scripts/check_cargo_lockfile_alignment.py](tasks/scripts/check_cargo_lockfile_alignment.py)
- [tests/runner/src/execute.rs](tests/runner/src/execute.rs)
- [tests/runner/src/main.rs](tests/runner/src/main.rs)
- [tests/runner/src/test_env.rs](tests/runner/src/test_env.rs)
- [tests/suites/conformance/cli/tests/policy_advisor.rs](tests/suites/conformance/cli/tests/policy_advisor.rs)
- [tests/suites/features/Cargo.toml](tests/suites/features/Cargo.toml)
- [tests/suites/features/keycloak-provider-refresh/Cargo.toml](tests/suites/features/keycloak-provider-refresh/Cargo.toml)
- [tests/tmachine/ansible/roles/keycloak/tasks/main.yaml](tests/tmachine/ansible/roles/keycloak/tasks/main.yaml)
- [tests/tmachine/config.nix](tests/tmachine/config.nix)

</details>



This page details the `openshell-conformance` crate, which provides a framework for defining and executing portable conformance scenarios against the OpenShell CLI. It covers the structure of scenario definitions, runner mechanisms, test suites (`tests/suites/conformance/`, `tests/suites/features/`), and the command-line interface for running these tests across virtualized environments.

---

## 1. The `openshell-conformance` Crate and Core Engine

The `openshell-conformance` crate [crates/openshell-conformance/src/lib.rs:4-4]() provides reusable support for portable `OpenShell` CLI conformance scenarios. It exposes core primitives for orchestrating multi-step CLI operations, validating JSON payloads, managing temporary sandboxes, and handling cleanup timeouts.

### Scenario and Runner Structures

A conformance scenario is defined by the `Scenario` struct [crates/openshell-conformance/src/lib.rs:33-38](), which pairs a unique string name with an asynchronous execution closure:

```rust
pub struct Scenario {
    pub name: &'static str,
    run: for<'a> fn(&'a mut OpenShellRunner) -> ScenarioFuture<'a>,
}
```
[crates/openshell-conformance/src/lib.rs:33-38]()

The `OpenShellRunner` maintains test execution state, tracks active resources via a randomly generated run ID (`generate_run_id()` [crates/openshell-conformance/src/lib.rs:54-60]()), and interfaces directly with the `openshell` CLI binary. 

### Command Execution and Results

Each command execution yields a `CommandResult` struct [crates/openshell-conformance/src/lib.rs:63-74](), capturing the exit status, duration, stdout, and stderr streams. It provides helper methods such as:
* `CommandResult::success()` [crates/openshell-conformance/src/lib.rs:77-79](): Verifies exit status success.
* `CommandResult::json::<T>()` [crates/openshell-conformance/src/lib.rs:97-104](): Deserializes stdout into strongly-typed structures, returning a `RunnerError::InvalidJson` [crates/openshell-conformance/src/lib.rs:144-149]() if parsing fails.
* `CommandResult::require_success()` [crates/openshell-conformance/src/lib.rs:106-111](): Asserts command success, formatting a detailed diagnostic message upon failure.

Failure states outside scenario assertions are handled by `RunnerError` [crates/openshell-conformance/src/lib.rs:131-159](), covering process spawn errors (`RunnerError::Spawn`), execution timeouts (`RunnerError::Timeout`), and poll timeouts (`RunnerError::PollTimeout`).

```mermaid
graph TD
    TestRunner["Test Runner (cargo-nextest / tests/runner/src/execute.rs)"] -->|"Spawns"| ConformanceCLI["openshell-conformance Binary"]
    ConformanceCLI -->|"Initializes"| Runner["OpenShellRunner (crates/openshell-conformance/src/lib.rs)"]
    Runner -->|"Executes Step"| CLI["openshell CLI Binary"]
    CLI -->|"Returns Output"| CmdResult["CommandResult (crates/openshell-conformance/src/lib.rs)"]
    CmdResult -->|"Deserializes JSON / Checks Status"| Scenario["Scenario Logic (crates/openshell-conformance/src/scenarios/)"]
    Scenario -->|"Tracks/Deletes Sandboxes"| Runner

    subgraph "Code Entity Space"
        Runner
        CmdResult
        Scenario
    end

    subgraph "Natural Language Space"
        TestRunner
        ConformanceCLI
        CLI
    end
```
**Diagram 1: Conformance Execution Data Flow (Mapping System Concepts to Code Entities)**

Sources:
* [crates/openshell-conformance/src/lib.rs:4-4]()
* [crates/openshell-conformance/src/lib.rs:33-38]()
* [crates/openshell-conformance/src/lib.rs:54-60]()
* [crates/openshell-conformance/src/lib.rs:63-74]()
* [crates/openshell-conformance/src/lib.rs:77-79]()
* [crates/openshell-conformance/src/lib.rs:97-104]()
* [crates/openshell-conformance/src/lib.rs:106-111]()
* [crates/openshell-conformance/src/lib.rs:131-159]()
* [crates/openshell-conformance/src/lib.rs:144-149]()

---

## 2. Scenario Definitions and Categories

The `openshell-conformance` crate organizes test scenarios under `crates/openshell-conformance/src/scenarios/` [crates/openshell-conformance/src/scenarios/mod.rs:4-10](). 

| Scenario Constant | Module Path | Description |
| :--- | :--- | :--- |
| `SMOKE_SCENARIO` | `scenarios::smoke` [crates/openshell-conformance/src/scenarios/smoke.rs]() | Verifies basic gateway connectivity and sandbox bootstrap readiness. |
| `SANDBOX_LIFECYCLE_SCENARIO` | `scenarios::sandbox_lifecycle` [crates/openshell-conformance/src/scenarios/sandbox_lifecycle.rs]() | Exercises sandbox creation, execution, connection, and deletion lifecycles. |
| `FILE_TRANSFER_ROUND_TRIP_SCENARIO` | `scenarios::file_transfer` [crates/openshell-conformance/src/scenarios/file_transfer.rs:21-24]() | Validates bi-directional file and directory upload/download payloads. |
| `FILE_TRANSFER_GIT_FILTERING_SCENARIO` | `scenarios::file_transfer` [crates/openshell-conformance/src/scenarios/file_transfer.rs:27-30]() | Certifies Git-aware upload filtering rules and ignore semantics. |
| `FILE_TRANSFER_PATH_SAFETY_SCENARIO` | `scenarios::file_transfer` [crates/openshell-conformance/src/scenarios/file_transfer.rs:33-36]() | Ensures workspace path safety, preventing directory traversal escapes. |
| `MECHANISTIC_PROPOSAL_SCENARIO` | `scenarios::policy_behavior` [crates/openshell-conformance/src/scenarios/policy_behavior.rs]() | Tests automated policy proposal generation for blocked L7 endpoints. |
| `NEW_HOSTNAME_PROPOSAL_SCENARIO` | `scenarios::policy_behavior` [crates/openshell-conformance/src/scenarios/policy_behavior.rs]() | Verifies draft proposal generation when accessing unlisted hostnames. |
| `POLICY_LOCAL_SCENARIO` | `scenarios::policy_behavior` [crates/openshell-conformance/src/scenarios/policy_behavior.rs]() | Exercises sandbox-local policy inspection via the `policy.local` endpoint. |

Sources:
* [crates/openshell-conformance/src/scenarios/mod.rs:4-19]()
* [crates/openshell-conformance/src/scenarios/file_transfer.rs:21-36]()

---

## 3. Test Suites and Workspace Alignment

Conformance tests are packaged into distinct workspaces under `tests/suites/` [3.5. Policies](), including `tests/suites/conformance/` and `tests/suites/features/` [tasks/scripts/check_cargo_lockfile_alignment.py:37-42](). Because these suites maintain independent lockfiles while depending on core workspace crates, the build system enforces strict dependency version alignment via `tasks/scripts/check_cargo_lockfile_alignment.py` [tasks/scripts/check_cargo_lockfile_alignment.py:9-23]().

### tmachine and Test Runner Integration

Virtual machine test execution is coordinated by `openshell-test-runner` (`tests/runner/src/main.rs`) and defined inside `tests/tmachine/config.nix` [tests/tmachine/config.nix:170-205](). Test suites such as `conformance`, `policy-advisor`, `provider-refresh`, and `oci-image` are bundled into test archives and executed against isolated guest environments [tests/tmachine/config.nix:178-205]().

```mermaid
graph TD
    NixFlake["Nix Test Runner (tests/runner/src/main.rs)"] -->|"Boots VM"| Tmachine["tmachine Session (tests/tmachine/config.nix)"]
    Tmachine -->|"Extracts Bundle"| GuestEnv["Guest Environment (/var/tmp/openshell-tests)"]
    GuestEnv -->|"Executes nextest"| Nextest["cargo-nextest Runner (tests/runner/src/execute.rs)"]
    Nextest -->|"Invokes Suite"| ConformanceSuite["Conformance Test Suite (tests/suites/conformance/)"]
    ConformanceSuite -->|"Calls CLI"| CLI["openshell CLI Binary"]

    subgraph "Code Entity Space"
        NixFlake
        Tmachine
        Nextest
        ConformanceSuite
    end

    subgraph "Infrastructure Space"
        GuestEnv
        CLI
    end
```
**Diagram 2: Test Runner and tmachine Integration Architecture**

Sources:
* [tasks/scripts/check_cargo_lockfile_alignment.py:37-42]()
* [tests/tmachine/config.nix:170-205]()
* [tests/runner/src/main.rs:24-54]()
* [tests/runner/src/execute.rs:106-122]()

---

## 4. Conformance CLI and Execution

The `openshell-conformance` binary provides a direct command-line interface for executing portable scenarios during development or inside CI jobs.

### Command Structure

```bash
openshell-conformance <COMMAND> [OPTIONS]
```

*   `list`: Enumerate all compiled scenarios available in the binary.
*   `run <SCENARIO_NAMES...>`: Execute specific scenario identifiers.
    *   `--openshell-bin <PATH>`: Specify the target `openshell` CLI executable path.

### Example Invocation

To execute policy proposal conformance scenarios against a local debug build:

```bash
openshell-conformance run mechanistic-proposal new-hostname-proposal policy-local \
  --openshell-bin target/debug/openshell
```

In automated CI environments (such as GitHub Actions workflows defined in `.github/workflows/e2e-suites.yml`), test bundles are compiled, shipped into `tmachine` guests, and executed via Ansible playbooks using `cargo-nextest` [tests/tmachine/config.nix:178-183]().

Sources:
* [e2e/policy-advisor/README.md:61-63]()
* [.github/workflows/e2e-suites.yml:40-58]()
* [tests/tmachine/config.nix:178-183]()

---

# Page: VM-Based Integration Harness (tmachine, nix, ansible)

# VM-Based Integration Harness (tmachine, nix, ansible)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration-runner.yml](.github/workflows/integration-runner.yml)
- [.github/workflows/integration-test.yml](.github/workflows/integration-test.yml)
- [.github/workflows/prepare-integration-inputs.yml](.github/workflows/prepare-integration-inputs.yml)
- [nix/test-guest/README.md](nix/test-guest/README.md)
- [nix/test-guest/cache-seal.sh](nix/test-guest/cache-seal.sh)
- [nix/test-guest/cache.sh](nix/test-guest/cache.sh)
- [nix/test-guest/configuration/podman-rootful.yml](nix/test-guest/configuration/podman-rootful.yml)
- [nix/test-guest/configuration/podman-rootless.yml](nix/test-guest/configuration/podman-rootless.yml)
- [nix/test-guest/configuration/snapd.yml](nix/test-guest/configuration/snapd.yml)
- [nix/test-guest/configuration/tasks/podman-common.yml](nix/test-guest/configuration/tasks/podman-common.yml)
- [nix/test-guest/default.nix](nix/test-guest/default.nix)
- [nix/test-guest/provisioners/roles/gateway-podman/tasks/development-gateway.yml](nix/test-guest/provisioners/roles/gateway-podman/tasks/development-gateway.yml)
- [nix/test-guest/provisioners/roles/gateway-podman/tasks/lifecycle.yml](nix/test-guest/provisioners/roles/gateway-podman/tasks/lifecycle.yml)
- [nix/test-guest/provisioners/roles/gateway-podman/tasks/main.yml](nix/test-guest/provisioners/roles/gateway-podman/tasks/main.yml)
- [nix/test-guest/run.sh](nix/test-guest/run.sh)
- [tests/tmachine/Cargo.toml](tests/tmachine/Cargo.toml)
- [tests/tmachine/src/ansible.rs](tests/tmachine/src/ansible.rs)
- [tests/tmachine/src/config.rs](tests/tmachine/src/config.rs)
- [tests/tmachine/src/main.rs](tests/tmachine/src/main.rs)
- [tests/tmachine/src/qemu/layer.rs](tests/tmachine/src/qemu/layer.rs)
- [tests/tmachine/src/qemu/mod.rs](tests/tmachine/src/qemu/mod.rs)
- [tests/tmachine/src/qemu/setup.rs](tests/tmachine/src/qemu/setup.rs)
- [tests/tmachine/src/qemu/test.rs](tests/tmachine/src/qemu/test.rs)
- [tests/tmachine/src/qemu/vm.rs](tests/tmachine/src/qemu/vm.rs)

</details>



This page documents the VM-based integration harness used for testing OpenShell, focusing on `tests/config.nix`, `tests/tmachine`, Ansible playbooks and roles, Nix-based disposable guest environments (`nix/test-guest`), and the validation of distro-specific packages [nix/test-guest/README.md:1-8](). This system provides a robust and reproducible environment for running integration tests against various operating systems and configurations, ensuring the stability and compatibility of OpenShell across different deployment scenarios.

## Overview of the VM-Based Integration Harness

The VM-based integration harness leverages Nix, QEMU, and Ansible to create, configure, and test disposable Linux virtual machines [nix/test-guest/README.md:8](). This setup is crucial for validating OpenShell's behavior on different distributions, with various container runtimes (Docker, Podman), and with different installation methods (binaries, `.deb`, `.rpm`, Helm charts) [nix/test-guest/README.md:71-80](). The core components are:

*   **`tmachine`**: A Nix package that orchestrates the VM lifecycle, including image management, QEMU invocation, and SSH connectivity [.github/workflows/integration-runner.yml:91-92]().
*   **Nix (`nix/test-guest`)**: Provides reproducible guest environments, manages dependencies, and defines the base VM images and configurations [nix/test-guest/README.md:8]().
*   **Ansible**: Used for provisioning and configuring the guest VMs, installing OpenShell components, and running test suites within the VMs [nix/test-guest/README.md:8]().

This harness is integrated into the CI/CD pipeline, particularly for release and development workflows, to perform conformance and feature-specific integration tests [.github/workflows/integration-runner.yml:1-101]().

Sources:
- [nix/test-guest/README.md:1-8]()

### Integration with CI Workflows

The VM-based integration harness is a critical part of OpenShell's CI/CD process [.github/workflows/integration-runner.yml:1-101](). It's invoked in various GitHub Actions workflows to ensure broad compatibility and stability.

**Integration Runner Workflow (`integration-runner.yml`)**:
Encapsulates the logic for setting up the Nix environment, enabling KVM access (`/dev/kvm`), downloading artifacts, caching `tmachine` disks, and executing the `tmachine` command [`nix run .#tmachine -- test`][.github/workflows/integration-runner.yml:58-92]().

**Prepare Integration Inputs (`prepare-integration-inputs.yml`)**:
Collects candidate CLI and gateway binaries, Debian/RPM packages, test archives, test workload images, and exports OpenShell container images from GHCR into tarballs [.github/workflows/prepare-integration-inputs.yml:70-166]().

#### Diagram: CI Workflow Integration

```mermaid
graph TD
    A["Push to main / Tag Release"] --> B["Compute Versions"]
    B --> C["Build Binaries"]
    B --> D["Build VM Driver"]
    B --> E["Build Images"]
    C --> F["Package Binaries"]
    D --> F
    E --> F
    F --> G["Prepare Integration Inputs (prepare-integration-inputs.yml)"]
    G --> H["Integration Runner (integration-runner.yml)"]
    H --> I["Run tmachine Tests (tmachine)"]

    subgraph "GitHub Actions Workflows"
        B -.-> C
        B -.-> D
        B -.-> E
        C -.-> F
        D -.-> F
        E -.-> F
        F -.-> G
        G -.-> H
        H -.-> I
    end

    subgraph "Integration Runner Details"
        H_A["Download Integration Inputs"] --> H_B["Setup Nix (setup-nix)"]
        H_B --> H_C["Enable KVM (/dev/kvm)"]
        H_C --> H_D["Execute tmachine (.#tmachine)"]
        H --> H_A
    end
```
Sources:
- [.github/workflows/integration-runner.yml:1-101]()
- [.github/workflows/integration-test.yml:1-58]()
- [.github/workflows/prepare-integration-inputs.yml:1-166]()

## `tmachine` (tests/tmachine)

The `tmachine` Nix package is the core orchestrator for the VM-based integration tests [tests/tmachine/src/config.rs:10-16](). It's defined in `tests/tmachine` and called by `tests/config.nix`. It provides the capability to define virtual machines, their base images, and the setup and test playbooks to run on them [tests/tmachine/src/config.rs:18-55]().

The `tmachine` configuration structure (`Config`) includes [tests/tmachine/src/config.rs:10-16]():
1.  **Machines (`Vec<Machine>`)**: Specifying base images for different distributions [tests/tmachine/src/config.rs:19-22]().
2.  **Environments (`Vec<Environment>`)**: Combining a machine with a set of Ansible playbooks for initial setup and Galaxy roles [tests/tmachine/src/config.rs:25-38]().
3.  **Installers (`Vec<Installer>`)**: Specifying how OpenShell components are installed and the artifacts required [tests/tmachine/src/config.rs:41-46]().
4.  **Test Suites (`Vec<Testsuite>`)**: Defining the Ansible playbooks and inputs that execute actual tests within the configured VM, with optional interactivity [tests/tmachine/src/config.rs:49-55]().

The `tmachine` runner invokes `ansible-playbook` via `tests/tmachine/src/ansible.rs` and manages QEMU execution through `tests/tmachine/src/qemu/` [tests/tmachine/src/ansible.rs:30-65]().

Sources:
- [tests/tmachine/src/config.rs:10-64]()
- [tests/tmachine/src/ansible.rs:30-65]()

## Nix Disposable Guests (`nix/test-guest`)

The `nix/test-guest` directory defines the infrastructure for creating and managing disposable Linux VMs [nix/test-guest/README.md:1-8](). It uses Nix flakes to ensure reproducibility and provides a command-line interface for interacting with these guests [nix/test-guest/README.md:12-18]().

### Directory Structure

The `nix/test-guest` directory is structured as follows [nix/test-guest/README.md:28-57]():
*   `default.nix`: Assembles the guest and cache flake applications, selecting host architecture, acceleration, and providing runtime tools [nix/test-guest/default.nix:13-147]().
*   `run.sh`: Manages the disposable guest lifecycle, including cache lookup, cloud-image realization, cloud-init seed creation, QEMU startup, SSH readiness, Ansible execution, artifact installation, guest command execution, and cleanup [nix/test-guest/README.md:61-62]()
*   `cache.sh`: Ensures a prepared disk exists locally and can pull or push it as an OCI artifact [nix/test-guest/README.md:63]()
*   `cache-lib.sh`: Defines deterministic cache identity and validation helpers [nix/test-guest/README.md:64]()
*   `cache-seal.sh`: Removes per-instance state and zeroes free space before capturing a guest for caching [nix/test-guest/README.md:65]()
*   `distros/`: Contains Nix expressions for defining immutable base-image catalogs (`ubuntu-24-04.nix`, `ubuntu-26-04.nix`, `centos.nix`, `fedora.nix`, `rocky.nix`) [nix/test-guest/README.md:35-40]()
*   `configuration/`: Stores host-executed Ansible playbooks that layer optional capabilities onto a base guest (`docker.yml`, `podman-rootful.yml`, `podman-rootless.yml`, `selinux.yml`, `snapd.yml`) [nix/test-guest/README.md:41-51]()
*   `provisioners/roles/`: Contains per-run Ansible roles that assemble a system from copied or installed artifacts (`gateway-podman`, `openshell-development`, `openshell-rpm`) [nix/test-guest/README.md:52-57]()

Sources:
- [nix/test-guest/README.md:28-57]()
- [nix/test-guest/default.nix:13-147]()

### Supported Configurations

The `nix/test-guest` system supports a matrix of Linux distributions and configurations [nix/test-guest/README.md:71-80]():

| Distro | Docker | Rootful Podman | Rootless Podman | SELinux | Package format |
| --- | --- | --- | --- | --- | --- |
| Ubuntu 24.04 | Yes | Yes | No | No | `.deb` |
| Ubuntu 26.04 | Yes | Yes | Yes | No | `.deb` |
| CentOS Stream 10 | No | Yes | No | Yes | `.rpm` |
| Fedora 44 | No | Yes | Yes | Yes | `.rpm` |
| Rocky Linux 9 | Yes | Yes | No | Yes | `.rpm` |

The `podman-rootless` configuration is specifically designed for Fedora and Ubuntu 26.04+, configuring the necessary environment for rootless Podman, including AppArmor rules for Ubuntu and subordinate-ID utilities for Fedora [nix/test-guest/README.md:86-92](). The `podman-rootful` configuration installs Podman and enables its system API socket [nix/test-guest/README.md:94-96]().

Sources:
- [nix/test-guest/README.md:71-100]()

### Interactive VM Usage

Developers can interactively boot and configure VMs using the `nix run .#test-guest` command [nix/test-guest/README.md:104-128]().
For example, to boot a base Ubuntu VM [nix/test-guest/README.md:109-113]%:
`nix run .#test-guest -- --distro ubuntu-24-04`

To apply the Docker configuration [nix/test-guest/README.md:115-119]%:
`nix run .#test-guest -- --distro ubuntu-24-04 --with docker`

The `--with` argument is repeatable, allowing multiple configurations to be applied [nix/test-guest/run.sh:16-17](). The `--provision` argument applies post-artifact system provisioners [nix/test-guest/run.sh:17](). The `--install` and `--copy` arguments facilitate transferring and installing artifacts into the guest [nix/test-guest/run.sh:18-21]().

Sources:
- [nix/test-guest/README.md:104-138]()
- [nix/test-guest/run.sh:9-30]()

#### Diagram: `nix run .#test-guest` Flow

```mermaid
graph TD
    A["User executes nix run .#test-guest"] --> B["Parse Arguments (run.sh)"]
    B -- "--distro ubuntu-24-04" --> C["Select Base Image (distroCatalog)"]
    B -- "--with docker" --> D["Select Configuration Playbooks (configurationCatalog)"]
    B -- "--provision gateway-podman" --> E["Select Provisioner Roles (provisionerCatalog)"]
    B -- "--install pkg.deb" --> F["Identify Packages for Installation"]
    B -- "--copy src:dest" --> G["Identify Files for Copy"]
    C --> H["Cache Lookup / Download Base Image"]
    H --> I["Create Disposable Disk Overlay"]
    I --> J["Generate Cloud-init Seed"]
    J --> K["Start QEMU VM (TEST_GUEST_QEMU)"]
    K --> L["Wait for SSH Readiness"]
    L --> M["Execute Configuration Playbooks (Ansible)"]
    M --> N["Transfer and Install Packages/Files"]
    N --> O["Execute Provisioner Roles (Ansible)"]
    O --> P{"Guest Command Specified?"}
    P -- "Yes" --> Q["Execute Guest Command via SSH"]
    P -- "No" --> R["Open Interactive SSH Session"]
    Q --> S["Cleanup / Shutdown VM"]
    R --> S
```
Sources:
- [nix/test-guest/run.sh:71-145]()
- [nix/test-guest/default.nix:119-125]()

## Ansible Playbooks and Roles

Ansible is extensively used within the `tmachine` and `test-guest` harnesses for configuring guest VMs and executing tests [tests/tmachine/src/ansible.rs:29-65]().

### Configuration Playbooks

These playbooks are used to set up the environment within the guest VM. Examples include [nix/test-guest/README.md:41-51]():
*   `configuration/docker.yml`: Installs and configures Docker [nix/test-guest/default.nix:29]().
*   `configuration/podman-rootful.yml`: Configures rootful Podman [nix/test-guest/default.nix:30]().
*   `configuration/podman-rootless.yml`: Configures rootless Podman [nix/test-guest/default.nix:31]().
*   `configuration/selinux.yml`: Configures SELinux [nix/test-guest/default.nix:32]().
*   `configuration/snapd.yml`: Prepares snapd [nix/test-guest/default.nix:33]().

Sources:
- [nix/test-guest/default.nix:28-34]()
- [nix/test-guest/README.md:41-51]()

### Ansible Roles and Provisioners

Ansible roles encapsulate reusable automation content [nix/test-guest/README.md:66-67](). Key provisioner roles include [nix/test-guest/default.nix:43-47]%:
*   `openshell-development`: Sets up development dependencies.
*   `openshell-rpm`: Handles RPM package installation.
*   `gateway-podman`: Configures the gateway to use Podman as a compute driver, handling both rootful and rootless modes [nix/test-guest/README.md:94-99]().

Sources:
- [nix/test-guest/default.nix:43-47]()
- [nix/test-guest/README.md:66-67]()

#### Diagram: Ansible Execution Flow in `tmachine`

```mermaid
graph TD
    A["tmachine starts VM (QemuVm::start)"] --> B["SSH Connection Established"]
    B --> C["Ansible Host (tests/tmachine/src/ansible.rs)"]
    C --> D{"Configuration Playbooks"}
    D -- "e.g., docker.yml, podman-rootful.yml" --> E["VM Configured"]
    E --> F{"Artifact Transfer"}
    F -- "Binaries, .deb, .rpm" --> G["Artifacts Present on VM"]
    G --> H{"Installer Playbooks"}
    H --> I["OpenShell Installed on VM"]
    I --> J{"Provisioner Roles (gateway-podman)"}
    J --> K["OpenShell Components Started"]
    K --> L{"Test Suite Playbooks (run_playbooks)"}
    L --> M["Tests Executed on VM"]
    M --> N["Test Results Collected"]
    N --> O["VM Shutdown / Cleanup (Session::down)"]
```
Sources:
- [tests/tmachine/src/qemu/test.rs:11-31]()
- [tests/tmachine/src/qemu/layer.rs:41-48]()
- [tests/tmachine/src/ansible.rs:29-65]()

## Distro and Package Validation

The VM-based harness is critical for validating OpenShell across different Linux distributions and package formats [nix/test-guest/README.md:1-8]().

### Distro-Specific Testing

The `nix/test-guest` catalog defines various distros (`ubuntu-24-04`, `ubuntu-26-04`, `centos`, `fedora`, `rocky`) [nix/test-guest/default.nix:20-26]() combined with setup configurations. This allows testing OpenShell's compatibility with:
*   **Ubuntu (24.04, 26.04)**: With Docker, rootful Podman, and rootless Podman [nix/test-guest/README.md:75-76]()
*   **Fedora (44)**: With rootful Podman, rootless Podman, and SELinux [nix/test-guest/README.md:78]()
*   **CentOS Stream 10 / Rocky Linux 9**: With Docker (Rocky), rootful Podman, and SELinux [nix/test-guest/README.md:77-79]()

Sources:
- [nix/test-guest/README.md:71-80]()
- [nix/test-guest/default.nix:20-26]()

### Package Format Validation

The integration tests and workflows validate multiple distribution channels:
*   **`.deb` packages**: Tested on Ubuntu environments [nix/test-guest/README.md:75-76]()
*   **`.rpm` packages**: Tested on Fedora, CentOS, and Rocky environments [nix/test-guest/README.md:77-79]()
*   **Raw binaries**: Packaged via musl/gnu toolchains and installed through development provisioners [.github/workflows/prepare-integration-inputs.yml:70-85]()

This comprehensive approach ensures that all official distribution methods for OpenShell are thoroughly tested in realistic VM environments [nix/test-guest/README.md:1-8]().

Sources:
- [nix/test-guest/README.md:1-8]()
- [.github/workflows/prepare-integration-inputs.yml:70-85]()

---

# Page: Unit Tests and Helm Chart Tests

# Unit Tests and Helm Chart Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/commands/common.rs](crates/openshell-cli/src/commands/common.rs)
- [crates/openshell-cli/src/commands/mod.rs](crates/openshell-cli/src/commands/mod.rs)
- [crates/openshell-cli/src/commands/provider_readiness.rs](crates/openshell-cli/src/commands/provider_readiness.rs)
- [crates/openshell-cli/src/test_utils.rs](crates/openshell-cli/src/test_utils.rs)
- [crates/openshell-server/tests/auth_endpoint_integration.rs](crates/openshell-server/tests/auth_endpoint_integration.rs)
- [crates/openshell-server/tests/edge_tunnel_auth.rs](crates/openshell-server/tests/edge_tunnel_auth.rs)
- [crates/openshell-server/tests/multiplex_integration.rs](crates/openshell-server/tests/multiplex_integration.rs)
- [crates/openshell-server/tests/multiplex_tls_integration.rs](crates/openshell-server/tests/multiplex_tls_integration.rs)
- [crates/openshell-server/tests/ws_tunnel_integration.rs](crates/openshell-server/tests/ws_tunnel_integration.rs)
- [deploy/helm/openshell/ci/values-namespace-admin.yaml](deploy/helm/openshell/ci/values-namespace-admin.yaml)
- [deploy/helm/openshell/templates/clusterrole.yaml](deploy/helm/openshell/templates/clusterrole.yaml)
- [deploy/helm/openshell/templates/clusterrolebinding.yaml](deploy/helm/openshell/templates/clusterrolebinding.yaml)
- [deploy/helm/openshell/templates/peer-role.yaml](deploy/helm/openshell/templates/peer-role.yaml)
- [deploy/helm/openshell/templates/role.yaml](deploy/helm/openshell/templates/role.yaml)
- [deploy/helm/openshell/templates/rolebinding.yaml](deploy/helm/openshell/templates/rolebinding.yaml)
- [deploy/helm/openshell/tests/clusterrole_test.yaml](deploy/helm/openshell/tests/clusterrole_test.yaml)
- [deploy/helm/openshell/tests/clusterrolebinding_test.yaml](deploy/helm/openshell/tests/clusterrolebinding_test.yaml)
- [deploy/helm/openshell/tests/sandbox_namespace_test.yaml](deploy/helm/openshell/tests/sandbox_namespace_test.yaml)
- [deploy/kube/gpu-manifests/nvidia-device-plugin-helmchart.yaml](deploy/kube/gpu-manifests/nvidia-device-plugin-helmchart.yaml)

</details>



This page details the unit testing strategy and Helm chart testing within the OpenShell project. It covers the configuration of `nextest` for Rust tests, the structure and purpose of server and CLI integration test crates, test utilities for mocking components, and Helm chart unit testing methodology.

## Purpose and Scope

OpenShell relies on a multi-tiered testing strategy spanning unit tests, integration test suites, and Helm chart unit tests. This page documents the configuration of the `cargo-nextest` runner, integration test crates in `openshell-server` and `openshell-cli`, testing support utilities (`test_support.rs`), and Helm chart validation using `helm unittest`.

Sources:
- `/.config/nextest.toml:1-32` [/.config/nextest.toml:1-32]()
- `[crates/openshell-server/tests/multiplex_integration.rs:1-152]()`

## Nextest Configuration

OpenShell uses `nextest` as its test runner for Rust-based tests. The `nextest.toml` configuration file `[/.config/nextest.toml:1-32]()` defines profiles and settings for running tests in CI and E2E Kubernetes environments.

### CI Profile

The `ci` profile `[/.config/nextest.toml:4-10]()` configures general CI runs with settings:
*   `fail-fast = false`: Runs all tests to completion even if some fail.
*   `status-level = "slow"`: Reports tests exceeding a threshold as slow.
*   `final-status-level = "fail"`: Fails the overall test run if any test fails.
*   `failure-output = "immediate-final"`: Prints failure output immediately and again at conclusion.
*   `slow-timeout = { period = "30s", terminate-after = 4 }`: Flags tests running longer than 30s as slow, terminating after 2 minutes.

### E2E Kubernetes Profile

The `e2e-kubernetes` profile `[/.config/nextest.toml:12-18]()` is tailored for Kubernetes E2E tests:
*   `slow-timeout = { period = "60s", terminate-after = 5 }`: Flags tests running longer than 60s as slow, terminating after 5 minutes.

### Test Groups and Concurrency

`nextest` manages concurrency via test groups. The `kubernetes-ha` test group `[/.config/nextest.toml:23-24]()` enforces `max-threads = 1` for High Availability (HA) tests modifying shared cluster state (such as rolling gateway deployments). An override `[/.config/nextest.toml:26-28]()` assigns tests matching `/gateway_(scale_and_rollout|pod_rolls)$/` to this group. JUnit XML reports are output as specified in `[/.config/nextest.toml:31-32]()`.

Title: Nextest Configuration Architecture
```mermaid
graph TD
    A["nextest.toml"] --> B["Profile: ci"]
    A --> C["Profile: e2e-kubernetes"]
    B --> B1["fail-fast: false"]
    B --> B2["status-level: slow"]
    B --> B3["slow-timeout: 30s, terminate-after: 2m"]
    C --> C1["slow-timeout: 60s, terminate-after: 5m"]
    C --> C2["TestGroup: kubernetes-ha"]
    C2 --> C2_1["max-threads: 1"]
    C2 --> C2_2["Filter: /gateway_(scale_and_rollout|pod_rolls)$/"]
    C --> C3["JUnit Report: results/e2e-kubernetes.xml"]
```
Sources:
- `[/.config/nextest.toml:1-32]()`

## Server and CLI Integration Test Crates

Dedicated integration test crates under `openshell-server/tests/` and `openshell-cli/tests/` verify component interactions, gRPC wire protocols, and TLS termination.

### `openshell-cli` Integration Tests

The CLI integration tests validate CLI workflows against mock servers, verifying command execution, error propagation, and argument handling. Tests like `mtls_integration.rs` and `sandbox_name_fallback_integration.rs` instantiate test servers implementing `OpenShellServer` `[crates/openshell-server/tests/multiplex_integration.rs:16-17]()` and invoke command handlers programmatically.

### `openshell-server` Integration Tests

Server integration tests validate multiplexed HTTP/gRPC routing, TLS handshakes, and mTLS constraints:
*   `multiplex_integration.rs`: Validates serving gRPC and HTTP health checks on the same port `[crates/openshell-server/tests/multiplex_integration.rs:22-69]()` and request-id propagation via tower middleware `[crates/openshell-server/tests/multiplex_integration.rs:77-142]()`.
*   `multiplex_tls_integration.rs`: Tests mTLS client certificate validation, optional client cert handling, and rogue CA rejection `[crates/openshell-server/tests/multiplex_tls_integration.rs:57-207]()`.
*   `edge_tunnel_auth.rs`: Tests dual-auth mode supporting edge proxy tunnels and header-based bearer authentication `[crates/openshell-server/tests/edge_tunnel_auth.rs:1-178]()`.
*   `ws_tunnel_integration.rs`: Validates gRPC-over-WebSocket tunneling (`/_ws_tunnel`) `[crates/openshell-server/tests/ws_tunnel_integration.rs:1-197]()`.
*   `auth_endpoint_integration.rs`: Tests `/auth/connect` Cloudflare Access cookie extraction and HTML redirect logic `[crates/openshell-server/tests/auth_endpoint_integration.rs:1-209]()`.

Title: Server Integration Test Architecture
```mermaid
graph TD
    A["Integration Test Suite"] --> B["multiplex_integration.rs"]
    A --> C["multiplex_tls_integration.rs"]
    A --> D["edge_tunnel_auth.rs"]
    A --> E["ws_tunnel_integration.rs"]
    A --> F["auth_endpoint_integration.rs"]
    B --> B1["MultiplexedService gRPC + HTTP"]
    C --> C1["TlsAcceptor mTLS validation"]
    D --> D1["Dual-auth cert + bearer token"]
    E --> E1["WebSocket byte streaming"]
    F --> F1["OAuth /auth/connect handler"]
```
Sources:
- `[crates/openshell-server/tests/multiplex_integration.rs:22-142]()`
- `[crates/openshell-server/tests/multiplex_tls_integration.rs:57-207]()`
- `[crates/openshell-server/tests/edge_tunnel_auth.rs:1-178]()`
- `[crates/openshell-server/tests/ws_tunnel_integration.rs:1-197]()`
- `[crates/openshell-server/tests/auth_endpoint_integration.rs:1-209]()`

## Test Support Utilities

The server test harness provides shared utilities to construct in-memory stores, mock drivers, and authenticated test principals.

*   `gateway_service_with_driver`: Sets up an in-memory SQLite store `Store`, `ServerState`, and associated dispatch buses for testing gateway logic without external dependencies.
*   `authenticate_as_dev_user`: A Tonic interceptor injecting a `UserPrincipal` with admin/user roles into request extensions for authenticated RPC testing.
*   `FakeComputeDriver`: A mock implementation of the `ComputeDriver` gRPC service recording method calls, managing internal sandbox states, and mocking driver capabilities.

Title: Test Support Components
```mermaid
graph TD
    A["test_support.rs"] --> B["gateway_service_with_driver()"]
    A --> C["authenticate_as_dev_user()"]
    A --> D["FakeComputeDriver"]
    B --> B1["In-memory SQLite Store"]
    B --> B2["ServerState initialization"]
    C --> C1["Tonic Interceptor for UserPrincipal"]
    D --> D1["Records gRPC driver calls"]
    D --> D2["Manages mock sandbox states"]
```
Sources:
- `[crates/openshell-server/tests/multiplex_integration.rs:146-152]()`

## Helm Chart Tests (`helm unittest`)

OpenShell validates Helm charts (`openshell` and `openshell-workspace`) using the `helm-unittest` framework.

### ClusterRole and Role Unit Tests

Helm unit tests under `deploy/helm/openshell/tests/` verify conditional template rendering under different workspace modes and security configurations:
*   `clusterrole_test.yaml`: Asserts that `ClusterRole` resources correctly include namespace labels, apply managed `NetworkPolicy` rules, restrict admission reads to PVCs, omit secret rules in operator/shared modes, and correctly omit the resource when cluster-scoped RBAC is disabled `[deploy/helm/openshell/tests/clusterrole_test.yaml:1-223]()`.

Title: Helm Chart Unit Test Workflow
```mermaid
graph TD
    A["mise run helm:test"] --> B["Verify helm-unittest plugin"]
    B --> C["helm dependency build deploy/helm/openshell"]
    C --> D["helm unittest deploy/helm/openshell"]
    D --> E["helm unittest deploy/helm/openshell-workspace"]
    E --> F["clusterrole_test.yaml assertions"]
```
Sources:
- `[deploy/helm/openshell/tests/clusterrole_test.yaml:1-223]()`

---

# Page: Build & Release System

# Build & Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-captain/SKILL.md](.agents/skills/release-captain/SKILL.md)
- [.agents/skills/watch-github-actions/SKILL.md](.agents/skills/watch-github-actions/SKILL.md)
- [.github/workflows/branch-checks.yml](.github/workflows/branch-checks.yml)
- [.github/workflows/branch-e2e.yml](.github/workflows/branch-e2e.yml)
- [.github/workflows/deb-package.yml](.github/workflows/deb-package.yml)
- [.github/workflows/e2e-kubernetes-test.yml](.github/workflows/e2e-kubernetes-test.yml)
- [.github/workflows/release-dev.yml](.github/workflows/release-dev.yml)
- [.github/workflows/release-qualification.yml](.github/workflows/release-qualification.yml)
- [.github/workflows/release-vm-kernel.yml](.github/workflows/release-vm-kernel.yml)
- [CI.md](CI.md)
- [deploy/helm/openshell/ci/values-high-availability.yaml](deploy/helm/openshell/ci/values-high-availability.yaml)
- [tasks/ci.toml](tasks/ci.toml)
- [tasks/python.toml](tasks/python.toml)
- [tasks/rust.toml](tasks/rust.toml)
- [tasks/scripts/check_proto_compatibility.py](tasks/scripts/check_proto_compatibility.py)
- [tasks/scripts/generate-qualification-summary.sh](tasks/scripts/generate-qualification-summary.sh)

</details>



The build and release system automates the production, testing, and distribution of OpenShell artifacts across multiple platforms. It computes consistent version identifiers via `tasks/scripts/release.py` [.github/workflows/release-dev.yml:52](), builds Docker images, CLI binaries, and VM runtime assets for multiple architectures, runs end-to-end tests, and publishes artifacts to GHCR and GitHub Releases. The system supports multiple release channels: development builds (`:dev` tag) triggered on every `main` branch commit [.github/workflows/release-dev.yml:3-5](), pre-releases, and stable releases triggered by Git tags.

For information about development workflows and contributor setup, see [Development & Contributing](#11). For deployment topologies that consume these artifacts, see [Gateway Architecture & Deployment](#5).

---

## Release Pipeline Overview

```mermaid
graph TB
    subgraph "Triggers"
        PUSH_MAIN["Push to main<br/>.github/workflows/release-dev.yml"]
        PUSH_TAG["Push v*.*.* tag<br/>.github/workflows/release-tag.yml"]
        DISPATCH["workflow_dispatch<br/>.github/workflows/release-auto-tag.yml"]
    end
    
    subgraph "Code Entity Space"
        RELEASE_PY["tasks/scripts/release.py"]
        GEN_SUMMARY["tasks/scripts/generate-qualification-summary.sh"]
        RUST_TOML["tasks/rust.toml"]
        PYTHON_TOML["tasks/python.toml"]
    end
    
    subgraph "Build & Qualification Phase"
        COMP_VER["compute-versions"]
        BUILD_BIN["build-binaries.yml"]
        BUILD_VM["build-vm-driver.yml"]
        SECURITY["security-scan.yml"]
        INTEG["integration-runner.yml"]
    end
    
    subgraph "Publish Phase"
        TAG_DEV["tag-ghcr-dev"]
        GH_REL["GitHub Release"]
    end
    
    PUSH_MAIN --> COMP_VER
    PUSH_TAG --> COMP_VER
    DISPATCH --> COMP_VER
    
    COMP_VER --> RELEASE_PY
    RELEASE_PY --> BUILD_BIN
    RELEASE_PY --> BUILD_VM
    
    BUILD_BIN --> SECURITY
    BUILD_BIN --> INTEG
    INTEG --> GEN_SUMMARY
    
    BUILD_BIN --> TAG_DEV
    BUILD_VM --> GH_REL
```
**Pipeline Execution Flow**

The release pipeline executes in several phases: version computation, build, qualification/test, and publish. Version computation runs once at workflow start using `tasks/scripts/release.py` to avoid race conditions [.github/workflows/release-dev.yml:20-35](). Build jobs run in parallel, producing binaries, VM drivers, and Docker images [.github/workflows/release-dev.yml:62-103](). The qualification and test phase includes security scans and various integration and E2E tests, which gate the release process. Finally, artifacts are published to GHCR, GitHub Releases, and package repositories.

Sources: [.github/workflows/release-dev.yml:1-198](), [.github/workflows/release-tag.yml:1-181](), [tasks/scripts/release.py]()

---

## Version Computation and Release Workflows

OpenShell uses a unified version computation system. The `tasks/scripts/release.py` script derives versions from Git metadata and transforms them for different toolchains. This script is central to ensuring consistent versioning across all artifacts. It handles stable releases, pre-releases, and development builds, adapting the version string to the specific requirements of Python, Cargo, npm, Debian, and RPM ecosystems.

### Version Formats

| Target | Flag | Example | Purpose |
|--------|------|---------|---------|
| Python | `--python` | `0.1.0.dev3` | PEP 440 compliant for `uv` and wheels |
| Cargo | `--cargo` | `0.1.0-dev.3` | SemVer for Rust crate manifests |
| npm | `--npm` | `0.1.0-dev.3.gabcdef` | SemVer 2.0 for TypeScript SDK |
| Debian | `--deb` | `0.1.0~dev3` | Apt-compatible versioning |
| RPM Version | `--rpm-version` | `0.1.0` | RedHat package versioning |
| RPM Release | `--rpm-release` | `0.dev.108.g152d05940` | RedHat package release identifier |

OpenShell maintains primary release workflows for continuous development and stable versioning. These workflows are defined as GitHub Actions and manage the entire lifecycle from code commit to artifact publication. They include `release-dev.yml` for `main` branch builds [.github/workflows/release-dev.yml:3-5](), `release-tag.yml` for official versioned releases, `release-auto-tag.yml`, and `release-canary.yml`.

For details on version formats, release-tag, release-dev, release-auto-tag, and release-canary workflows with qualification gating, see [Version Computation and Release Workflows](#13.1).

Sources: [.github/workflows/release-tag.yml:41-52](), [.github/workflows/release-dev.yml:30-61](), [tasks/scripts/release.py]()

---

## Binary, Container and Package Builds

The build system produces a comprehensive suite of artifacts. Rust binaries are compiled natively or via `cargo zigbuild` for the target architecture, then staged in `deploy/docker/.build/prebuilt-binaries/` before being copied into minimal distroless or Alpine images. This approach ensures small, secure, and reproducible container images. The system leverages Buildx for multi-platform builds, allowing a single workflow to produce images for both `amd64` and `arm64` architectures.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CARGO["cargo build / cargo zigbuild"]
        VM_BUILD["tasks/scripts/vm/build-libkrun.sh"]
        PKG_SNAP["tasks/rust.toml [build:rust:snap]"]
    end
    
    subgraph "Artifact Staging"
        BINS["Static Binaries & Wheels"]
        VM_KERN["VM Runtime & kernel.c"]
        DOCKER_IMG["Docker Images (GHCR)"]
    end
    
    CARGO --> BINS
    VM_BUILD --> VM_KERN
    PKG_SNAP --> DOCKER_IMG
```
**Build Entity Mappings**

- **Binaries**: Static `openshell` CLI (musl), GNU-linked `openshell-gateway` (glibc 2.28), `openshell-conformance-cli`, and `openshell-driver-vm` built via `tasks/rust.toml` [.github/workflows/release-tag.yml:90-131]().
- **Containers**: Gateway, Sandbox, and Supervisor images for `amd64` and `arm64`.
- **VM Assets**: Bundled `libkrun`, `gvproxy`, and kernel firmware for the VM runtime compiled via `.github/workflows/release-vm-kernel.yml` [.github/workflows/release-vm-kernel.yml:55-56]().
- **CI Images**: Specialized Docker images used for running CI jobs, defined in `ghcr.io/nvidia/openshell/ci` [.github/workflows/release-dev.yml:25]().

For details on rust binary builds, docker image builds, prebuilt binary staging, VM driver/kernel builds, and CI image creation, see [Binary, Container and Package Builds](#13.2).

Sources: [.github/workflows/release-tag.yml:90-131](), [.github/workflows/release-dev.yml:62-103](), [.github/workflows/release-vm-kernel.yml:55-64](), [tasks/rust.toml:30-36]()

---

## Packaging and Distribution

Artifacts are distributed through multiple channels to ensure broad availability and ease of consumption.

- **GHCR**: Multi-arch container images are published to `ghcr.io/nvidia/openshell` with appropriate tags (e.g., `:dev`, `:latest`, `X.Y.Z`).
- **GitHub Releases**: Stable and development release assets, including CLI binaries, Python wheels, and VM runtimes, are attached to GitHub Releases.
- **Packaging**: Debian (`.deb`), RPM (`.rpm` via `openshell.spec` and Packit), Snap (`.snap`), and Python Wheels (`.whl`) packages are built and published. Helm OCI charts are also packaged.
- **SDK Packages**: SDKs for Python (`tasks/python.toml`), Go, TypeScript, and Rust are packaged and published to their respective package managers.

For details on deb, rpm, snap, Homebrew, man pages, Helm OCI charts, GHCR publishing, and SDK package publishing, see [Packaging and Distribution](#13.3).

Sources: [.github/workflows/release-tag.yml:175-177](), [.github/workflows/release-dev.yml:175-197](), [tasks/python.toml:13-31]()

---

## CI Gates and Security Scanning

OpenShell's CI/CD pipeline incorporates robust gating mechanisms and security scanning to ensure code quality and integrity.

### CI Gates

- **Branch Checks**: Automatically run on mirrored pull request commits to internal `pull-request/<N>` branches [.github/workflows/branch-checks.yml:6-9]().
- **Required CI Gates**: Posts PR-head statuses to verify the mirror exists, is current, and ran expected push-based workflows [CI.md:16]().
- **E2E Label Gating**: End-to-end test suites are opt-in, triggered by labels like `test:e2e`, `test:e2e-gpu`, and `test:e2e-kubernetes` [.github/workflows/branch-e2e.yml:46-49]().
- **Protobuf Compatibility Checks**: Ensures backward and forward compatibility of Protobuf API definitions using `buf` tooling and `tasks/scripts/check_proto_compatibility.py` [CI.md:20-35]().

### Security Scanning

- **CodeQL**: Static analysis for code vulnerabilities.
- **Trivy**: Scans container images for known vulnerabilities.
- **cargo-deny**: Enforces Rust dependency policies, including license compliance and vulnerability checks via `tasks/rust.toml` [tasks/rust.toml:83-96]().
- **zizmor**: A custom tool for security analysis.
- **Codex Security**: An external security scanning service.

For details on branch checks, required CI gates, E2E label gating, protobuf compatibility checks, and security scans (CodeQL, Trivy, cargo-deny, zizmor, Codex Security), see [CI Gates and Security Scanning](#13.4).

Sources: [CI.md:1-99](), [.github/workflows/branch-checks.yml:1-120](), [.github/workflows/branch-e2e.yml:35-50](), [tasks/rust.toml:83-96]()

---

# Page: Version Computation and Release Workflows

# Version Computation and Release Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-openshell/SKILL.md](.agents/skills/release-openshell/SKILL.md)
- [.agents/skills/test-release-canary/SKILL.md](.agents/skills/test-release-canary/SKILL.md)
- [.github/workflows/release-auto-tag.yml](.github/workflows/release-auto-tag.yml)
- [.github/workflows/release-build.yml](.github/workflows/release-build.yml)
- [.github/workflows/release-canary.yml](.github/workflows/release-canary.yml)
- [.github/workflows/release-prerelease.yml](.github/workflows/release-prerelease.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [deploy/deb/openshell-gateway.service](deploy/deb/openshell-gateway.service)
- [docs/about/installation.mdx](docs/about/installation.mdx)
- [docs/about/support-matrix.mdx](docs/about/support-matrix.mdx)
- [docs/how-it-works/policies/prover.mdx](docs/how-it-works/policies/prover.mdx)
- [docs/how-it-works/sandboxes/runtimes.mdx](docs/how-it-works/sandboxes/runtimes.mdx)
- [install.sh](install.sh)
- [python/openshell/release_formula_test.py](python/openshell/release_formula_test.py)
- [python/release_tooling_test.py](python/release_tooling_test.py)
- [snap/hooks/install](snap/hooks/install)
- [snap/hooks/post-refresh](snap/hooks/post-refresh)
- [snapcraft.yaml](snapcraft.yaml)
- [tasks/scripts/next-prerelease-tag.py](tasks/scripts/next-prerelease-tag.py)
- [tasks/scripts/release.py](tasks/scripts/release.py)
- [tasks/scripts/select-release-candidate.py](tasks/scripts/select-release-candidate.py)
- [tasks/scripts/test-install-sh.sh](tasks/scripts/test-install-sh.sh)
- [tasks/scripts/test-packaging-assets.sh](tasks/scripts/test-packaging-assets.sh)
- [tasks/scripts/test-snap-install-hook.sh](tasks/scripts/test-snap-install-hook.sh)

</details>



This page explains the version computation engine implemented in `tasks/scripts/release.py` and details the release workflows (`release-dev.yml`, `release-tag.yml`, `release-prerelease.yml`, `release-auto-tag.yml`, and `release-canary.yml`) that orchestrate continuous delivery, prerelease qualification, automated tagging, and smoke testing.

## Workflow Ecosystem Overview

OpenShell implements a suite of interconnected GitHub Actions workflows to govern artifacts from development commits to verified stable and prerelease distributions.

Title: Release Workflow Ecosystem
```mermaid
graph TB
    subgraph "Triggers"
        PUSH_MAIN["Push to main branch"]
        PUSH_TAG["Push v*.*.* tag"]
        PUSH_PRE["Push v*.*.*-pre.* tag"]
        CRON["Daily cron scheduled"]
        MANUAL_DISPATCH["Workflow dispatch"]
    end

    subgraph "Workflows"
        RELEASE_DEV[".github/workflows/release-dev.yml"]
        RELEASE_TAG[".github/workflows/release-tag.yml"]
        RELEASE_PRERELEASE[".github/workflows/release-prerelease.yml"]
        RELEASE_AUTO_TAG[".github/workflows/release-auto-tag.yml"]
        RELEASE_CANARY[".github/workflows/release-canary.yml"]
    end

    subgraph "Outputs & Targets"
        GHCR_DEV["GHCR images: dev tag"]
        GH_RELEASE["GitHub Releases"]
        SNAP_STORE["Snap Store Channels"]
        CANARY_RESULTS["Smoke Test Results"]
    end

    PUSH_MAIN --> RELEASE_DEV
    PUSH_TAG --> RELEASE_TAG
    PUSH_PRE --> RELEASE_PRERELEASE
    CRON --> RELEASE_AUTO_TAG
    MANUAL_DISPATCH --> RELEASE_PRERELEASE
    MANUAL_DISPATCH --> RELEASE_CANARY

    RELEASE_DEV --> GHCR_DEV
    RELEASE_DEV -->|"workflow_run trigger"| RELEASE_CANARY

    RELEASE_TAG --> GH_RELEASE
    RELEASE_TAG -->|"workflow_run trigger"| RELEASE_CANARY

    RELEASE_PRERELEASE --> GH_RELEASE
    RELEASE_PRERELEASE --> SNAP_STORE

    RELEASE_AUTO_TAG -->|"creates prerelease tag"| PUSH_PRE

    RELEASE_CANARY --> CANARY_RESULTS
```
Sources: [.github/workflows/release-dev.yml:3-6](), [.github/workflows/release-tag.yml:3-12](), [.github/workflows/release-prerelease.yml:6-16](), [.github/workflows/release-auto-tag.yml:6-11](), [.github/workflows/release-canary.yml:3-8]()

---

## 1. Version Computation Implementation (`tasks/scripts/release.py`)

The core engine for determining multi-ecosystem version strings is `tasks/scripts/release.py`. It inspects Git state (tags, commit distance, and HEAD SHA) to generate consistent version representations across Python, Cargo, NPM, Docker, Debian, RPM, and Snap packaging targets.

### Key Data Structures and Functions

The engine defines a `Versions` dataclass holding target-specific format strings [tasks/scripts/release.py:21-34]():

```python
@dataclass(frozen=True)
class Versions:
    python: str
    cargo: str
    npm: str
    docker: str
    deb: str
    snap: str
    rpm_version: str
    rpm_release: str
    git_tag: str
    git_sha: str
    git_distance: int
```

- **`_compute_versions()`**: Resolves the exact release tag via `_exact_release_tag()` [tasks/scripts/release.py:187-194](), or parses prerelease tags [tasks/scripts/release.py:196-201](). If no tag points to HEAD, it falls back to the latest stable tag with git distance and commit SHA [tasks/scripts/release.py:203-206]().
- **`_versions_from_parts()`**: Handles development builds where `git_distance > 0`. It computes PEP 440 Python versions (`0.1.0.dev3+gabcdef`), translates them to SemVer/Cargo (`0.1.0-dev.3+gabcdef`), adapts NPM/Docker rules (folding build metadata or replacing `+` with `-`), formats Debian versions with `~dev` sorting rules, and enforces Snap's 32-character limit [tasks/scripts/release.py:110-162]().
- **`_versions_from_prerelease()`**: Generates candidate mappings for tags matching `v*.*.*-pre.*` (e.g., `0.1.0-pre.3` mapped to Python `0.1.0rc3`, Cargo/Docker/Snap `0.1.0-pre.3`, and Debian `0.1.0~pre.3-1`) [tasks/scripts/release.py:165-185]().

Sources: [tasks/scripts/release.py:21-206]()

---

## 2. Release Workflows and Pipelines

### Release Dev (`release-dev.yml`)
Triggers continuously on pushes to `main` [sources: .github/workflows/release-dev.yml:3-6](). It executes `compute-versions`, builds binaries, VM drivers, container images, Python wheels, NPM packages, DEB/RPM/Snap packages, runs conformance and E2E suites, and tags GHCR development images [sources: .github/workflows/release-dev.yml:16-198]().

### Release Prerelease (`release-prerelease.yml`)
Triggered by pushes matching `v*.*.*-pre.*` or via `workflow_dispatch` [sources: .github/workflows/release-prerelease.yml:6-16]().
1. **`resolve`**: Determines or creates the candidate tag via `tasks/scripts/next-prerelease-tag.py` [sources: .github/workflows/release-prerelease.yml:46-72]().
2. **`build`**: Compiles binaries and assets [sources: .github/workflows/release-prerelease.yml:83-97]().
3. **`release-notes`**: Generates preview release notes [sources: .github/workflows/release-prerelease.yml:98-110]().
4. **`publish`**: Publishes assets to GitHub Releases, GHCR, and the Snap Store [sources: .github/workflows/release-prerelease.yml:111-132]().
5. **`qualify`**: Runs rigorous security scans (CodeQL, Codex Security) and qualification pipelines [sources: .github/workflows/release-prerelease.yml:133-150]().

### Release Auto-Tag (`release-auto-tag.yml`)
Runs on a scheduled cron (weekdays) or manual dispatch [sources: .github/workflows/release-auto-tag.yml:6-11](). It invokes `tasks/scripts/next-prerelease-tag.py --scheduled`, pushes the resulting candidate git reference, and triggers `release-prerelease.yml` [sources: .github/workflows/release-auto-tag.yml:41-71]().

Sources: [.github/workflows/release-dev.yml:3-198](), [.github/workflows/release-prerelease.yml:6-150](), [.github/workflows/release-auto-tag.yml:6-70]()

---

## 3. Release Canary Verification (`release-canary.yml`)

The `release-canary.yml` workflow executes automated smoke tests on published artifacts immediately following a `Release Dev` completion or via manual dispatch [sources: .github/workflows/release-canary.yml:3-8](). It disables anonymous telemetry (`OPENSHELL_TELEMETRY_ENABLED=false`) during verification [sources: .github/workflows/release-canary.yml:17-19]().

### Canary Verification Matrix

| Job | Runner | Verification Scope |
| :--- | :--- | :--- |
| `macos` | `macos-latest-xlarge` | Installs dev Homebrew artifacts, validates VM driver environment configuration, reaches local gateway, and exercises sandbox lifecycle commands [sources: .github/workflows/release-canary.yml:22-39](). |
| `ubuntu-deb` | `ubuntu-latest` | Cleans snapd, configures Docker daemon, installs dev Debian package via `install.sh`, checks status, and runs a containerized sandbox create/exec/delete workflow [sources: .github/workflows/release-canary.yml:56-93](). |
| `fedora` | `linux-amd64-cpu8` | Boots a privileged `fedora:latest` systemd container, installs RPM package, configures Podman driver in `gateway.env`, and validates sandbox creation [sources: .github/workflows/release-canary.yml:94-179](). |
| `kubernetes` | `ubuntu-latest` + kind | Deploys the dev Helm chart (`0.0.0-dev`) onto a kind cluster and verifies in-cluster gateway reachability and sandbox execution [sources: .agents/skills/test-release-canary/SKILL.md:19-21](). |

Sources: [.github/workflows/release-canary.yml:3-179](), [.agents/skills/test-release-canary/SKILL.md:8-33]()

---

## 4. Installer Version Resolution & Packaging Rules (`install.sh`)

The bootstrap installer script (`install.sh`) resolves target versions and enforces host preflight checks before installation [sources: install.sh:1-83]().

### Version Options (`OPENSHELL_VERSION`)
- **Unset**: Resolves the latest stable tagged release from GitHub Releases (`${GITHUB_URL}/releases/latest`) [sources: install.sh:57-70]().
- **`dev`**: Installs rolling development builds [sources: install.sh:58]().
- **`pre`**: Installs the latest prerelease package (requires an authenticated `gh` session) [sources: install.sh:59-60]().
- **Exact Tag / Prerelease**: Pins exact versions such as `v0.1.0-pre.3` [sources: docs/about/installation.mdx:41-56]().

### Linux Package Glibc Preflight
Linux package installations (`deb` or `rpm`) require glibc `>= 2.28` [sources: install.sh:27, 215-222](). The installer inspects `ldd --version` or `getconf GNU_LIBC_VERSION`, rejecting musl libc or older glibc environments with explicit diagnostics [sources: install.sh:161-213]().

Sources: [install.sh:1-222](), [docs/about/installation.mdx:13-65](), [tasks/scripts/test-install-sh.sh:1-102]()

---

# Page: Binary, Container and Package Builds

# Binary, Container and Package Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-rust-binary/action.yml](.github/actions/build-rust-binary/action.yml)
- [.github/actions/check-job-results/action.yml](.github/actions/check-job-results/action.yml)
- [.github/actions/check-protobuf-compatibility/action.yml](.github/actions/check-protobuf-compatibility/action.yml)
- [.github/actions/pr-gate/action.yml](.github/actions/pr-gate/action.yml)
- [.github/actions/release-helm-oci/action.yml](.github/actions/release-helm-oci/action.yml)
- [.github/actions/setup-buildx/action.yml](.github/actions/setup-buildx/action.yml)
- [.github/actions/setup-e2e-driver/action.yml](.github/actions/setup-e2e-driver/action.yml)
- [.github/actions/setup-e2e-kind/action.yml](.github/actions/setup-e2e-kind/action.yml)
- [.github/actions/setup-e2e-podman/action.yml](.github/actions/setup-e2e-podman/action.yml)
- [.github/actions/setup-e2e-vm/action.yml](.github/actions/setup-e2e-vm/action.yml)
- [.github/actions/setup-mise/action.yml](.github/actions/setup-mise/action.yml)
- [.github/actions/setup-nix/action.yml](.github/actions/setup-nix/action.yml)
- [.github/actions/setup-rust/action.yml](.github/actions/setup-rust/action.yml)
- [.github/workflows/build-binaries.yml](.github/workflows/build-binaries.yml)
- [.github/workflows/build-rpm.yml](.github/workflows/build-rpm.yml)
- [.github/workflows/build-vm-driver.yml](.github/workflows/build-vm-driver.yml)
- [.github/workflows/ci-image.yml](.github/workflows/ci-image.yml)
- [.github/workflows/e2e-label-help.yml](.github/workflows/e2e-label-help.yml)
- [.github/workflows/helm-lint.yml](.github/workflows/helm-lint.yml)
- [.github/workflows/required-ci-gates.yml](.github/workflows/required-ci-gates.yml)
- [.github/workflows/rust-cache.yml](.github/workflows/rust-cache.yml)
- [.gitignore](.gitignore)
- [crates/openshell-driver-vm/build.rs](crates/openshell-driver-vm/build.rs)
- [deploy/docker/Dockerfile.ci](deploy/docker/Dockerfile.ci)
- [deploy/helm/openshell/.helmignore](deploy/helm/openshell/.helmignore)
- [deploy/helm/openshell/ci/values-skaffold.yaml](deploy/helm/openshell/ci/values-skaffold.yaml)
- [mise.lock](mise.lock)
- [mise.toml](mise.toml)
- [nix/pkgs/vm-runtime.nix](nix/pkgs/vm-runtime.nix)
- [tasks/docker.toml](tasks/docker.toml)
- [tasks/helm.toml](tasks/helm.toml)
- [tasks/scripts/docker-build-image.sh](tasks/scripts/docker-build-image.sh)
- [tasks/scripts/helm-k3s-local.sh](tasks/scripts/helm-k3s-local.sh)
- [tasks/scripts/stage-prebuilt-binaries.sh](tasks/scripts/stage-prebuilt-binaries.sh)
- [tasks/scripts/verify-static-binary.sh](tasks/scripts/verify-static-binary.sh)

</details>



## Purpose and Scope

This page details the build, verification, and staging processes for OpenShell's various runtime artifacts. It covers Rust binary cross-compilation (`cargo zigbuild`, `musl` static linking, `glibc` version floors), static and symbol verification scripts, Docker and container image pipelines (`docker-build-image.sh`), prebuilt binary staging (`stage-prebuilt-binaries.sh`), microVM runtime and kernel builds, and CI container image creation (`Dockerfile.ci`, `ci-image.yml`).

---

## Rust Binary Builds

OpenShell's core server, sandbox, and supervisor components are written in Rust. Compilation targets heterogeneous architectures (x86_64, aarch64) and diverse `libc` linking requirements.

### Cross-Compilation with `zig` and `musl`

OpenShell relies on `cargo-zigbuild` to wrap Zig's C/C++ toolchain for cross-compilation, avoiding complex host C-compiler toolchain setups [tasks/scripts/stage-prebuilt-binaries.sh:55-58]().

- **`cargo-zigbuild` & Zig**: Defined in `mise.toml` with `zig = "0.14.1"` and `"github:rust-cross/cargo-zigbuild" = "0.22.3"` [mise.toml:45-48]().
- **`musl` for Static Sandboxes**: The `openshell-sandbox` crate targets `musl` libc to build a fully static standalone executable, minimizing sandbox container footprint and runtime dependencies [tasks/scripts/stage-prebuilt-binaries.sh:114-117]().
- **`glibc` with Version Floor**: Components like `openshell-gateway` and `openshell-supervisor` link against `glibc` with an enforced version floor (e.g., `glibc 2.28`) via `cargo zigbuild` and wrapper scripts [tasks/scripts/stage-prebuilt-binaries.sh:110-122, 181-188](). The C wrapper setup script configures the target environment accordingly [tasks/scripts/stage-prebuilt-binaries.sh:224-226]().

### Static Verification

Compiled binaries undergo strict post-build verification:
- **`verify-static-binary.sh`**: Validates that `musl`-linked outputs (such as `openshell-sandbox`) contain no dynamic interpreter or shared library dependencies [tasks/scripts/stage-prebuilt-binaries.sh:241]().
- **`verify-glibc-symbols.sh`**: Inspects dynamic symbol tables for `glibc`-linked binaries (`openshell-gateway`, `openshell-supervisor`) to ensure no symbols exceed the `2.28` version floor [tasks/scripts/stage-prebuilt-binaries.sh:239-240]().

### Binary Staging (`stage-prebuilt-binaries.sh`)

The script `tasks/scripts/stage-prebuilt-binaries.sh` coordinates target resolution, cargo builds, auditing, and staging:

```mermaid
graph TD
    A["tasks/scripts/stage-prebuilt-binaries.sh"] --> B["resolve_component()"]
    B --> C["target_triple()"]
    C --> D{"Target libc?"}
    D -- "musl" --> E["cargo zigbuild --target *-musl"]
    D -- "gnu" --> F["setup-zig-cc-wrapper.sh + cargo zigbuild"]
    E --> G["verify-static-binary.sh"]
    F --> H["verify-glibc-symbols.sh"]
    G --> I["deploy/docker/.build/prebuilt-binaries/<arch>/"]
    H --> I
```

Sources: [tasks/scripts/stage-prebuilt-binaries.sh:1-243](), [mise.toml:45-48]()

---

## Docker Image Builds

OpenShell produces container images for gateway, sandbox, and supervisor components, orchestrated by `tasks/scripts/docker-build-image.sh` and multi-arch Buildx setups [.github/actions/setup-buildx/action.yml:1-31]().

### Component Dockerfiles & Base Images
- **`Dockerfile.gateway`**: Built on `nvcr.io/nvidia/distroless/cc-debian13` running the glibc-floored `openshell-gateway` binary [deploy/docker/Dockerfile.gateway:11-12]().
- **`Dockerfile.sandbox`**: Built on `nvcr.io/nvidia/distroless/static-debian13` housing the static `openshell-sandbox` binary [deploy/docker/Dockerfile.sandbox:11-12]().
- **`Dockerfile.supervisor`**: Built on `alpine:3.20` supporting `nftables`/`iptables` mediation for network enforcement [deploy/docker/Dockerfile.supervisor:11-15]().

Sources: [.github/actions/setup-buildx/action.yml:1-31]()

---

## CI Image Creation

To ensure a reproducible environment across all CI jobs, OpenShell maintains a dedicated CI container image (`ghcr.io/nvidia/openshell/ci`) defined in `deploy/docker/Dockerfile.ci` and built via `.github/workflows/ci-image.yml` [.github/workflows/ci-image.yml:1-16]().

### Build Pipeline and Tooling
`Dockerfile.ci` starts from `nvcr.io/nvidia/base/ubuntu:noble-20251013`, installs baseline system packages (Clang, Z3 development headers, musl tools, Python, CMake), installs Docker CLI/Buildx, and sets up `mise` using `mise.lock` to lock tool versions [deploy/docker/Dockerfile.ci:9-88]().

```mermaid
graph TD
    A[".github/workflows/ci-image.yml"] --> B["deploy/docker/Dockerfile.ci"]
    B --> C["nvcr.io/nvidia/base/ubuntu:noble"]
    C --> D["apt-get install (clang, musl-tools, z3-dev, etc.)"]
    D --> E["Install mise & copy mise.toml / mise.lock"]
    E --> F["mise install --locked"]
    F --> G["ghcr.io/nvidia/openshell/ci:<sha>-<arch>"]
    G --> H["docker buildx imagetools create (Multi-Arch Manifest)"]
    H --> I["ghcr.io/nvidia/openshell/ci:latest"]
```

Sources: [deploy/docker/Dockerfile.ci:1-90](), [.github/workflows/ci-image.yml:1-108](), [mise.toml:1-80](), [mise.lock:1-125]()

---

## VM Driver and Kernel Builds

The microVM compute driver (`openshell-driver-vm`) requires custom `libkrunfw` firmware and Linux kernel binaries compiled for specific architectures.

- **Cross-Platform Compilation**: Workflows compile `libkrunfw` and the Linux kernel on Linux runners (`tasks/scripts/vm/build-libkrun.sh`), packaging outputs into `.tar.zst` archives (`tasks/scripts/vm/package-vm-runtime.sh`).
- **macOS Acceleration**: macOS builds bypass a full kernel compilation from source by consuming a pre-extracted C byte-array representation (`kernel.c`) and `ABI_VERSION` generated during the Linux ARM64 build step, compiling via `tasks/scripts/vm/build-libkrun-macos.sh`.

Sources: [.github/workflows/release-vm-kernel.yml:1-265]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/check-latest-release/action.yml](.github/actions/check-latest-release/action.yml)
- [.github/workflows/release-publish.yml](.github/workflows/release-publish.yml)
- [.github/workflows/rpm-package.yml](.github/workflows/rpm-package.yml)
- [.github/workflows/sdk-go-tag.yml](.github/workflows/sdk-go-tag.yml)
- [.github/workflows/sdk-typescript-publish.yml](.github/workflows/sdk-typescript-publish.yml)
- [.github/workflows/snap-publish.yml](.github/workflows/snap-publish.yml)
- [.github/workflows/wheel-publish.yml](.github/workflows/wheel-publish.yml)
- [.packit.yaml](.packit.yaml)
- [deploy/man/openshell-gateway.8.md](deploy/man/openshell-gateway.8.md)
- [deploy/rpm/CONFIGURATION.md](deploy/rpm/CONFIGURATION.md)
- [deploy/rpm/QUICKSTART.md](deploy/rpm/QUICKSTART.md)
- [deploy/rpm/TROUBLESHOOTING.md](deploy/rpm/TROUBLESHOOTING.md)
- [deploy/rpm/gateway.toml.default](deploy/rpm/gateway.toml.default)
- [openshell.spec](openshell.spec)
- [sdk/typescript/package-lock.json](sdk/typescript/package-lock.json)
- [sdk/typescript/package.json](sdk/typescript/package.json)

</details>



This page documents the packaging, container publishing, native Linux distribution (`deb`, `rpm`, `snap`), Homebrew formulas, manual pages, Helm OCI charts, GitHub Container Registry (GHCR) publishing, and SDK package publishing (Python and TypeScript) for OpenShell.

## Overview and Release Channels

OpenShell distributes artifacts through multiple channels, distinguishing between moving development builds (`:dev` tags and pre-releases) and immutable stable releases (`:semver` tags and production wheels/packages).

| Artifact Type | Development Channels | Stable Channels | Distribution Registry / Source |
|---------------|----------------------|-----------------|--------------------------------|
| Container Images | `ghcr.io/nvidia/openshell/gateway:dev` | `ghcr.io/nvidia/openshell/gateway:0.0.37` | GHCR (public) |
| CLI / Binaries | `devel` GitHub Release | `v*.*.*` GitHub Release | GitHub Releases |
| Python Wheels | `devel` Release Artifacts | `v*.*.*` Release Artifacts | PyPI / GitHub Releases |
| RPM Packages | COPR `maxamillion/openshell` (`main-commit`) | COPR `release` | Fedora COPR |
| Snap Packages | `latest/edge` channel | `latest/stable` channel | Snap Store |
| TypeScript SDK | `@nvidia/openshell-sdk` (prerelease) | `@nvidia/openshell-sdk` (`latest`) | GitHub Packages (`npm.pkg.github.com`) |

Sources: [.github/workflows/release-publish.yml:1-198](), [.packit.yaml:58-82](), [sdk/typescript/package.json:1-58]()

---

## Native Linux Packaging: RPM and Packit

OpenShell uses an RPM spec file (`openshell.spec`) and [Packit](https://packit.dev/) automation to build and publish RPMs for Fedora and RHEL/EPEL [_packit.yaml:4-10](). 

### Spec File Structure and Sub-packages

The package is partitioned into several functional sub-packages to separate the control-plane daemon from the client CLI and SDKs:
* `openshell`: Core CLI binary and basic runtime files [openshell.spec:15-19]().
* `openshell-gateway`: Gateway server daemon, default TOML templates (`/usr/share/openshell-gateway/gateway.toml.default`), and systemd user unit definitions [openshell.spec:56-67](), [openshell.spec:132-137]().
* `openshell-prover`: Standalone policy boundary verification tool [openshell.spec:69-75]().
* `python3-openshell`: Pure Python SDK sub-package [openshell.spec:77-94]().

### Packit Configuration & Actions

The `.packit.yaml` file defines how upstream git tags translate to RPM versions and configures automated COPR builds [ .packit.yaml:7-11](). During the `create-archive` action, Packit runs a two-step archiving process: it generates a pristine source tarball via `git ls-files` and a vendored Cargo dependencies tarball (`openshell-%{version}-vendor.tar.xz`) to support offline RPM compilation [.packit.yaml:25-31]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Upstream Git Tag"] --> B["Packit RPM Build Engine"]
        B --> C["Source Tarball & Vendor Archive"]
    end

    subgraph "Code_Entity_Space"
        D[".packit.yaml"] -- "actions: get-current-version" --> E["git describe --tags"]
        D -- "actions: create-archive" --> F["cargo vendor --locked"]
        D -- "actions: fix-spec-file" --> G["openshell.spec"]
        G --> H["%%global openshell_version"]
    end

    C --> G
    H --> I["RPM Package Artifacts"]
```
Sources: [.packit.yaml:17-47](), [openshell.spec:4-10]()

On first start of `openshell-gateway.service`, the systemd unit copies the default TOML template to `~/.config/openshell/gateway.toml`, generates mTLS certificates via `openshell-gateway generate-certs`, and executes configuration preflight checks [openshell.spec:132-159](), [deploy/rpm/CONFIGURATION.md:10-44]().

Sources: [openshell.spec:1-323](), [.packit.yaml:1-82](), [deploy/rpm/CONFIGURATION.md:1-195]()

---

## Snap Packaging and Distribution

The Snap distribution bundles the CLI, gateway, supervisor, and sandbox binaries into a self-contained confinement package.

### Workflow and Store Integration

The Snap workflow downloads prebuilt binary assets from GitHub Actions run artifacts and populates the build tree [.github/workflows/snap-publish.yml:82-88](). The `snapcraft` utility packages the application using `snapcraft upload`, targeting channels such as `latest/stable`, `latest/beta`, or `latest/edge` [.github/workflows/snap-publish.yml:106-139]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Workflow Dispatch / Release Tag"] --> B["Download Binary Artifacts"]
        B --> C["Snap Store Upload"]
    end

    subgraph "Code_Entity_Space"
        D[".github/workflows/snap-publish.yml"] -- "matrix arch" --> E["snap-linux-amd64 / arm64"]
        D -- "exec" --> F["snapcraft upload --release"]
        G["tasks/scripts/release.py"] -- "get-version --snap" --> H["snap/prebuilt/version"]
    end

    E --> F
    H --> F
```
Sources: [.github/workflows/snap-publish.yml:58-88](), [.github/workflows/snap-publish.yml:137-139]()

Sources: [.github/workflows/snap-publish.yml:1-139]()

---

## SDK Package Publishing: TypeScript and Python

OpenShell publishes language SDKs to their respective package registries as part of the release pipeline.

### TypeScript SDK (`@nvidia/openshell-sdk`)

The TypeScript SDK is managed under `sdk/typescript/` and published to GitHub Packages (`npm.pkg.github.com`) [sdk/typescript/package.json:1-15](). 

The publishing workflow configures npm authentication using `GITHUB_TOKEN`, patches the package version dynamically via `npm pkg set version`, and publishes with appropriate `dist-tag` mappings (`latest` for stable releases, `release-X.Y` for minor branches) [.github/workflows/sdk-typescript-publish.yml:64-102]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Stable Release Trigger"] --> B["Setup Node and Nix Environment"]
        B --> C["Publish to GitHub Packages"]
    end

    subgraph "Code_Entity_Space"
        D[".github/workflows/sdk-typescript-publish.yml"] -- "working-directory" --> E["sdk/typescript"]
        E --> F["package.json"]
        F -- "scripts: build" --> G["tsc -p tsconfig.build.json"]
        D -- "exec" --> H["npm publish --tag dist_tag"]
    end

    G --> H
```
Sources: [.github/workflows/sdk-typescript-publish.yml:45-102](), [sdk/typescript/package.json:35-43]()

### Python SDK Wheels

Python wheels are built across architectures, verified against GitHub Release tags via `.github/workflows/wheel-publish.yml`, and pushed to PyPI or internal mirrors via GitLab CI triggers [.github/workflows/wheel-publish.yml:50-120]().

Sources: [sdk/typescript/package.json:1-58](), [.github/workflows/sdk-typescript-publish.yml:1-102](), [.github/workflows/wheel-publish.yml:1-120]()

---

## Helm OCI Charts and GHCR Publishing

OpenShell packages its Kubernetes deployment artifacts as Helm charts (`openshell` and `openshell-workspace`) and pushes them as OCI artifacts to GHCR (`oci://ghcr.io/nvidia/openshell`) [.github/actions/release-helm-oci/action.yml:36-99]().

Release actions check for duplicate OCI versions before publishing, rejecting collisions on public tags while supporting SHA-pinned development charts for exact traceability [.github/actions/release-helm-oci/action.yml:67-121]().

Sources: [.github/workflows/release-publish.yml:1-198](), [.github/actions/release-helm-oci/action.yml:1-125]()

---

## Documentation and Man Pages

Manual pages for the CLI (`openshell.1.md`) and gateway (`openshell-gateway.8.md`) are stored in `deploy/man/` and compiled to roff format using `pandoc` during package compilation and RPM builds [openshell.spec:118-120](), [deploy/man/openshell-gateway.8.md:1-25]().

Sources: [openshell.spec:118-120](), [deploy/man/openshell-gateway.8.md:1-159]()

---

# Page: CI Gates and Security Scanning

# CI Gates and Security Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-captain/SKILL.md](.agents/skills/release-captain/SKILL.md)
- [.agents/skills/watch-github-actions/SKILL.md](.agents/skills/watch-github-actions/SKILL.md)
- [.github/actionlint-matcher.json](.github/actionlint-matcher.json)
- [.github/actionlint-sarif-template.txt](.github/actionlint-sarif-template.txt)
- [.github/actionlint.yml](.github/actionlint.yml)
- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/prompts/compatibility-review.md](.github/prompts/compatibility-review.md)
- [.github/prompts/compatibility-review.schema.json](.github/prompts/compatibility-review.schema.json)
- [.github/workflows/cargo-deny.yml](.github/workflows/cargo-deny.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/codex-compatibility.yml](.github/workflows/codex-compatibility.yml)
- [.github/workflows/codex-security.yml](.github/workflows/codex-security.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/release-qualification.yml](.github/workflows/release-qualification.yml)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [.github/workflows/trivy-changes.yml](.github/workflows/trivy-changes.yml)
- [.github/workflows/trivy-scan.yml](.github/workflows/trivy-scan.yml)
- [.github/workflows/workflow-security.yml](.github/workflows/workflow-security.yml)
- [CI.md](CI.md)
- [tasks/scripts/check_proto_compatibility.py](tasks/scripts/check_proto_compatibility.py)
- [tasks/scripts/codex_compatibility.py](tasks/scripts/codex_compatibility.py)
- [tasks/scripts/codex_compatibility_report.py](tasks/scripts/codex_compatibility_report.py)
- [tasks/scripts/generate-qualification-summary.sh](tasks/scripts/generate-qualification-summary.sh)
- [tasks/scripts/test-qualification-summary.sh](tasks/scripts/test-qualification-summary.sh)

</details>



This page details the Continuous Integration (CI) gates and security scanning processes implemented in the OpenShell codebase. These mechanisms ensure code quality, maintain API compatibility, identify security vulnerabilities early in the development lifecycle, and validate release candidates.

## Branch Checks

The `branch-checks.yml` workflow defines a set of essential checks that run on pull requests and merge groups. These checks are crucial for maintaining code quality and consistency before merging changes into the main branch.

**Branch Checks Workflow Overview**
```mermaid
graph TD
    A["On: merge_group, push to pull-request/*, workflow_dispatch"] --> B["pr_metadata: Resolve PR metadata"]
    B --> C{"should_run == 'true'?"}
    C -- Yes --> D["protobuf-compatibility: Check API compatibility"]
    C -- Yes --> E["mise-lockfile: Verify mise.lock sync"]
    C -- Yes --> F["license-headers: Check license headers"]
    C -- Yes --> G["cargo-deny: Check dependencies"]
    C -- Yes --> H["rust-format: Check Rust code format"]
    C -- Yes --> I["cargo-lockfiles: Verify Cargo lockfiles"]
    C -- Yes --> J["rust-lint: Lint Rust code"]
    C -- Yes --> K["rust-test: Run Rust unit tests"]
```
Sources: [.github/workflows/branch-checks.yml:1-203]()

### Protobuf Compatibility Checks

The `protobuf-compatibility` job ensures that changes to `.proto` files do not introduce breaking changes to the API. It uses the `check-protobuf-compatibility` action [flake.nix:145-151]() to compare the current branch's protobuf definitions against a baseline.

The baseline for comparison is determined by:
*   `github.event.merge_group.base_sha` for merge groups.
*   `needs.pr_metadata.outputs.base_sha` for pull requests.
*   The default branch for `workflow_dispatch` events [flake.nix:145-151](), [.github/workflows/branch-checks.yml:52-59]().

The `check-protobuf-compatibility` action executes a Python script `tasks/scripts/check_proto_compatibility.py` [flake.nix:143]() which leverages `buf` for compatibility checks. During `0.x` releases, minor train changes permit compatibility findings as warnings, while patch trains or no active train reject them. Compilation, baseline, and tool errors are always fatal [ .agents/skills/watch-github-actions/SKILL.md:142-152]().

Sources: [.github/workflows/branch-checks.yml:40-59](), [.github/actions/check-protobuf-compatibility/action.yml:1-25](), [flake.nix:145-151](), [tasks/scripts/check_proto_compatibility.py](), [ .agents/skills/watch-github-actions/SKILL.md:142-152]()

### `mise` Lockfile Verification

The `mise-lockfile` job verifies that `mise.lock` is synchronized with `mise.toml`. If `git diff --exit-code mise.lock` detects differences, the job fails, prompting developers to run `mise lock` locally and commit the changes [ .github/workflows/branch-checks.yml:78-83](). This ensures reproducible tool environments.

Sources: [.github/workflows/branch-checks.yml:61-83]()

### License Header Checks

The `license-headers` job uses `mise run license:check` to ensure all source files contain the correct SPDX license headers [ .github/workflows/branch-checks.yml:103](). This helps maintain legal compliance and proper attribution.

Sources: [.github/workflows/branch-checks.yml:86-104]()

### `cargo-deny` Dependency Audits

The `cargo-deny` job performs a comprehensive audit of Rust dependencies using `cargo deny check licenses bans sources` [ .github/workflows/branch-checks.yml:124](). This checks for:
*   **Licenses**: Ensures all dependencies use approved licenses.
*   **Bans**: Prevents the use of known problematic or insecure crates.
*   **Sources**: Verifies dependencies are pulled from trusted sources.

This job runs within a Nix development shell to ensure a consistent environment [ .github/workflows/branch-checks.yml:113]().

Sources: [.github/workflows/branch-checks.yml:105-125](), [flake.nix:50]()

### Rust Formatting and Linting

The `rust-format` job enforces consistent code style across the Rust codebase by running `cargo fmt --all -- --check` for the main workspace and specific example/e2e crates [ .github/workflows/branch-checks.yml:143-146]().

The `rust-lint` job performs static analysis using `cargo clippy --locked --workspace --all-targets -- -D warnings` [ .github/workflows/branch-checks.yml:198-201](). This identifies potential bugs, code smells, and enforces best practices, treating all linter warnings as errors (`-D warnings`). This job runs for `x86_64-linux`, `aarch64-linux`, and `aarch64-darwin` systems [ .github/workflows/branch-checks.yml:173-179]().

Sources: [.github/workflows/branch-checks.yml:126-201]()

### Cargo Lockfile Verification

The `cargo-lockfiles` job executes `tasks/scripts/check-cargo-lockfiles.sh` to verify the consistency of `Cargo.lock` files [ .github/workflows/branch-checks.yml:164](). This ensures that all Rust builds use the exact same dependency versions, preventing unexpected build failures or security regressions due to dependency drift.

Sources: [.github/workflows/branch-checks.yml:149-165]()

## Required CI Gates

The `required-ci-gates.yml` workflow aggregates the status of several critical checks, acting as a gatekeeper for merging pull requests. This workflow ensures that all necessary quality and security checks pass before code can be integrated.

**Required CI Gates Flow**
```mermaid
graph TD
    A["On: pull_request, merge_group"] --> B["pr_metadata: Resolve PR metadata"]
    B --> C{"should_run == 'true'?"}
    C -- Yes --> D["branch-checks: All branch checks"]
    C -- Yes --> E["trivy-changes: Scan deployment config changes"]
    C -- Yes --> F["codeql: CodeQL analysis"]
    C -- Yes --> G["codex-security: Codex Security scan"]
    C -- Yes --> H["dependency-review: Dependency review"]
    C -- Yes --> I["workflow-security: Workflow security reports"]
    D --> J["Result: All gates passed"]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```
Sources: [.github/workflows/required-ci-gates.yml](), [.github/workflows/branch-checks.yml:1-203]()

## E2E Label Gating

The `e2e-label-help.yml` workflow provides guidance to maintainers when specific E2E labels (`test:e2e`, `test:e2e-gpu`, `test:e2e-kubernetes`) are applied to a pull request. Instead of automatically dispatching the E2E workflow, which would hide its status from the PR's Checks tab, it posts a comment explaining how to trigger or re-run the associated E2E tests.

This workflow checks:
*   If a mirror branch (`pull-request/<PR_NUMBER>`) exists and is up-to-date with the PR's head SHA [ .github/workflows/e2e-label-help.yml:61-64]().
*   If an existing E2E run for the current PR head SHA can be re-run [ .github/workflows/e2e-label-help.yml:72-74]().

Based on these checks, it instructs the maintainer to either:
*   Comment `/ok to test <SHA>` to create or refresh the mirror branch [ .github/workflows/e2e-label-help.yml:66-70]().
*   Re-run the "Branch E2E Checks" workflow from the GitHub Actions tab [ .github/workflows/e2e-label-help.yml:75-78]().

The comment also summarizes what the E2E suite will test and how its status will be reported [ .github/workflows/e2e-label-help.yml:44-57]().

Sources: [.github/workflows/e2e-label-help.yml:1-83]()

## Security Scanning

OpenShell employs several security scanning tools to identify vulnerabilities in code, dependencies, and deployment configurations.

### CodeQL

The `codeql.yml` workflow runs GitHub's CodeQL analysis on `push` to `main`, `pull_request`, and on a weekly schedule [.github/workflows/codeql.yml:3-14](). It performs a comprehensive scan of the codebase for security vulnerabilities and coding errors.

**CodeQL Scan Process**
```mermaid
graph TD
    A["On: push to main, pull_request, schedule"] --> B["Initialize CodeQL"]
    B --> C["Autobuild or Custom Build"]
    C --> D["Perform CodeQL Analysis"]
    D --> E["Upload CodeQL Results"]
```
Sources: [.github/workflows/codeql.yml:1-46](), [.github/codeql/codeql-config.yml:1-10]()

The workflow uses the `github/codeql-action/init` action to set up the CodeQL environment and `github/codeql-action/autobuild` for automatic build detection. For more complex projects, a custom build step can be defined [.github/workflows/codeql.yml:30-40](). The results are then uploaded to GitHub Code Scanning using `github/codeql-action/upload-sarif` [.github/workflows/codeql.yml:42-46]().

The CodeQL configuration is defined in `.github/codeql/codeql-config.yml`, which specifies the languages to analyze (Rust, Python, Go, JavaScript, TypeScript) and the security queries to run [.github/codeql/codeql-config.yml:1-10]().

### Trivy

Trivy is used to scan deployment configurations (Helm charts, Dockerfiles) and OCI images for vulnerabilities and misconfigurations.

The `trivy-changes.yml` workflow runs on `pull_request` and `merge_group` events to detect and scan only *changed* deployment configurations [.github/workflows/trivy-changes.yml:6-9]().

**Trivy Changes Workflow**
```mermaid
graph TD
    A["On: pull_request, merge_group"] --> B["changes: Detect deployment configuration changes"]
    B --> C{"should_run == 'true'?"}
    C -- Yes --> D["scan: Scan changed deployment configuration"]
    D --> E["result: Report scan outcome"]
```
Sources: [.github/workflows/trivy-changes.yml:1-189](), [.github/workflows/trivy-scan.yml:1-210]()

The `changes` job identifies modifications to files like `deploy/docker/**`, `deploy/helm/**`, `.trivyignore.yaml`, and `flake.nix` [.github/workflows/trivy-changes.yml:73-83](). If changes are detected, the `scan` job proceeds.

The `scan` job performs the following steps:
1.  **Checkout candidate and baseline**: It checks out both the candidate (PR head) and the baseline (PR base) revisions [.github/workflows/trivy-changes.yml:99-110]().
2.  **Validate ignore policy**: Ensures the `.trivyignore.yaml` is valid [.github/workflows/trivy-changes.yml:119]().
3.  **Scan baseline and candidate**: Scans both revisions using the *baseline* ignore policy to prevent new findings from being immediately ignored [.github/workflows/trivy-changes.yml:134-149]().
4.  **Gate new findings**: The `gate-config-diff` script compares the scan results and rejects new `HIGH` or `CRITICAL` findings introduced by the change [.github/workflows/trivy-changes.yml:151-153]().

The `trivy-scan.yml` workflow is a reusable workflow that can be called manually or by other workflows to perform scans of images and charts [.github/workflows/trivy-scan.yml:10-20](). It supports scanning specific images and Helm charts, configurable severity levels, and SARIF output for GitHub Code Scanning [.github/workflows/trivy-scan.yml:24-39]().

### `cargo-deny`

As mentioned in the Branch Checks section, `cargo-deny` is used to enforce dependency policies, including license compliance, preventing the use of banned crates, and ensuring dependencies come from approved sources [.github/workflows/branch-checks.yml:124](). This is a critical gate for supply chain security.

Sources: [.github/workflows/branch-checks.yml:105-125]()

### Zizmor

Zizmor is a tool used for identifying security vulnerabilities and misconfigurations in GitHub Actions workflows. The `workflow-security.yml` workflow runs Zizmor on `pull_request`, `merge_group`, `push` to `main`, and on a weekly schedule [.github/workflows/workflow-security.yml:7-14]().

**Zizmor Scan Process**
```mermaid
graph TD
    A["On: PR, Merge Group, Push to main, Schedule"] --> B["zizmor: Run Zizmor"]
    B --> C{"Findings > 0?"}
    C -- Yes --> D["Report High-Severity Findings"]
    C -- No --> E["No findings"]
    D --> F["Upload Zizmor SARIF to Code Scanning"]
```
Sources: [.github/workflows/workflow-security.yml:129-199](), [.github/zizmor.yml]()

The `zizmor` job runs `zizmor --offline --persona=regular --min-severity=high` to detect high-severity findings in the workflow definitions [.github/workflows/workflow-security.yml:156-160](). It generates both JSON and SARIF reports [.github/workflows/workflow-security.yml:162-170](). The workflow can be configured to fail on high-severity findings [.github/workflows/workflow-security.yml:151]().

### Codex Security

The `codex-security.yml` workflow integrates Codex Security scanning into the CI pipeline. This workflow is typically triggered on `push` to `main`, `pull_request`, and on a weekly schedule [.github/workflows/codex-security.yml:3-14]().

**Codex Security Scan Process**
```mermaid
graph TD
    A["On: push to main, pull_request, schedule"] --> B["Initialize Codex Security"]
    B --> C["Run Codex Security Scan"]
    C --> D["Upload Codex Security Results"]
```
Sources: [.github/workflows/codex-security.yml:1-40]()

The workflow uses the `codex-security/codex-security-action` to perform the scan [.github/workflows/codex-security.yml:30-34](). The results are then uploaded to GitHub Code Scanning using `github/codeql-action/upload-sarif` [.github/workflows/codex-security.yml:36-40]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/build-from-issue/SKILL.md](.agents/skills/build-from-issue/SKILL.md)
- [.agents/skills/create-github-issue/SKILL.md](.agents/skills/create-github-issue/SKILL.md)
- [.agents/skills/create-github-pr/SKILL.md](.agents/skills/create-github-pr/SKILL.md)
- [.agents/skills/create-spike/SKILL.md](.agents/skills/create-spike/SKILL.md)
- [.agents/skills/fix-security-issue/SKILL.md](.agents/skills/fix-security-issue/SKILL.md)
- [.agents/skills/review-github-pr/SKILL.md](.agents/skills/review-github-pr/SKILL.md)
- [.agents/skills/review-security-issue/SKILL.md](.agents/skills/review-security-issue/SKILL.md)
- [.agents/skills/sync-agent-infra/SKILL.md](.agents/skills/sync-agent-infra/SKILL.md)
- [.agents/skills/triage-issue/SKILL.md](.agents/skills/triage-issue/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [crates/openshell-cli/src/main.rs](crates/openshell-cli/src/main.rs)
- [crates/openshell-cli/src/run.rs](crates/openshell-cli/src/run.rs)
- [crates/openshell-cli/tests/ensure_providers_integration.rs](crates/openshell-cli/tests/ensure_providers_integration.rs)
- [crates/openshell-cli/tests/mtls_integration.rs](crates/openshell-cli/tests/mtls_integration.rs)
- [crates/openshell-cli/tests/provider_commands_integration.rs](crates/openshell-cli/tests/provider_commands_integration.rs)
- [crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs](crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs)
- [crates/openshell-cli/tests/sandbox_name_fallback_integration.rs](crates/openshell-cli/tests/sandbox_name_fallback_integration.rs)
- [crates/openshell-core/src/config.rs](crates/openshell-core/src/config.rs)
- [crates/openshell-gateway/src/lib.rs](crates/openshell-gateway/src/lib.rs)
- [crates/openshell-server/src/cli.rs](crates/openshell-server/src/cli.rs)
- [crates/openshell-server/src/compute/mod.rs](crates/openshell-server/src/compute/mod.rs)
- [crates/openshell-server/src/config_file.rs](crates/openshell-server/src/config_file.rs)
- [crates/openshell-server/src/grpc/mod.rs](crates/openshell-server/src/grpc/mod.rs)
- [crates/openshell-server/src/grpc/policy.rs](crates/openshell-server/src/grpc/policy.rs)
- [crates/openshell-server/src/grpc/provider.rs](crates/openshell-server/src/grpc/provider.rs)
- [crates/openshell-server/src/grpc/sandbox.rs](crates/openshell-server/src/grpc/sandbox.rs)
- [crates/openshell-server/src/lib.rs](crates/openshell-server/src/lib.rs)
- [crates/openshell-server/src/storage_proto.rs](crates/openshell-server/src/storage_proto.rs)
- [crates/openshell-server/tests/common/mod.rs](crates/openshell-server/tests/common/mod.rs)
- [crates/openshell-server/tests/supervisor_relay_integration.rs](crates/openshell-server/tests/supervisor_relay_integration.rs)
- [docs/how-it-works/gateways/configuration.mdx](docs/how-it-works/gateways/configuration.mdx)
- [docs/how-it-works/sandboxes/overview.mdx](docs/how-it-works/sandboxes/overview.mdx)
- [proto/openshell.proto](proto/openshell.proto)
- [sdk/go/proto/openshellv1/openshell.pb.go](sdk/go/proto/openshellv1/openshell.pb.go)
- [skills/debug-openshell-cluster/SKILL.md](skills/debug-openshell-cluster/SKILL.md)
- [skills/openshell-cli/SKILL.md](skills/openshell-cli/SKILL.md)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, domain concepts, and abbreviations used throughout OpenShell. It acts as an exhaustive technical reference for engineers, mapping high-level concepts and system entities to their concrete implementations, Rust crates, Protobuf definitions, and code paths across the repository.

Sources: [README.md:28-29](), [AGENTS.md:27-54]()

---

## Core System Entities

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Gateway** | The control-plane API server that coordinates sandbox lifecycles, manages provider profiles, enforces authorization, and handles mTLS/OIDC authentication. | [crates/openshell-server/src/lib.rs:27-28]() |
| **Sandbox** | An isolated runtime environment consisting of a container or microVM, an isolated supervisor binary, and policy-enforced egress routing. | [README.md:28]() |
| **Provider** | A named credential bundle (e.g., API keys, tokens) securely injected into sandboxes as environment variables or mediated during outbound requests. | [README.md:45]() |
| **Compute Driver** | A pluggable backend abstraction that allows the Gateway to orchestrate sandboxes across Docker, Podman, Kubernetes, VMs, or native Windows containers. | [AGENTS.md:49-54]() |
| **Supervisor** | The `openshell-supervisor` binary running as PID 1 inside the sandbox workload to enforce policies, execute lifecycle orchestration, manage credentials, and mediate network traffic. | [AGENTS.md:29]() |

### Natural Language to Code Mapping: Architecture
The following diagram maps high-level system concepts to the specific Rust crates and Protobuf definitions that implement them.

**System Architecture Mapping**
```mermaid
graph TD
    subgraph "Control_Plane_Gateway"
        Gateway["Gateway Server"] -->|"Implemented by"| OpenshellServer["crates/openshell-server"]
        OpenshellServer -->|"Manages"| ComputeDriver["ComputeDriver (trait)"]
        OpenshellServer -->|"Uses"| PersistenceLayer["Persistence Layer"]
        OpenshellServer -->|"Handles Auth"| GatewayAuthConfig["GatewayAuthConfig"]
    end

    subgraph "Compute_Drivers"
        ComputeDriver -->|"Docker"| OpenshellDriverDocker["crates/openshell-driver-docker"]
        ComputeDriver -->|"Podman"| OpenshellDriverPodman["crates/openshell-driver-podman"]
        ComputeDriver -->|"Kubernetes"| OpenshellDriverKubernetes["crates/openshell-driver-kubernetes"]
        ComputeDriver -->|"VM"| OpenshellDriverVM["crates/openshell-driver-vm"]
        ComputeDriver -->|"MXC (Windows)"| OpenshellDriverMxc["crates/openshell-driver-mxc"]
    end

    subgraph "Data_Plane_Sandbox"
        SandboxRuntime["Sandbox Runtime"] -->|"Implemented by"| OpenshellSandbox["crates/openshell-sandbox"]
        SandboxRuntime -->|"Orchestrated by"| OpenshellSupervisor["crates/openshell-supervisor"]
        OpenshellSupervisor -->|"Enforces Policy via"| OpaEngine["OpaEngine"]
        OpenshellSupervisor -->|"Uses Isolation Interface"| IsolationInterface["crates/openshell-isolation-interface"]
        OpenshellSupervisor -->|"Network Mediation"| OpenshellSupervisorNetwork["crates/openshell-supervisor-network"]
    end

    subgraph "Shared_Components"
        OpenshellCore["crates/openshell-core"]
        Proto["proto/"]
        OpenshellCore -->|"Defines common types, config, errors"| OpenshellServer
        OpenshellCore -->|"Defines common types, config, errors"| OpenshellSandbox
        Proto -->|"gRPC Definitions"| OpenshellServer
        Proto -->|"gRPC Definitions"| OpenshellSandbox
        Proto -->|"gRPC Definitions"| ComputeDriver
    end

    OpenshellServer <--> Proto
    OpenshellSandbox <--> Proto
    OpenshellSupervisor <--> Proto
```
Sources: [README.md:28-29](), [AGENTS.md:27-54](), [crates/openshell-core/src/lib.rs:63-69]()

---

## Technical Jargon & Implementation Terms

### Binary Identity Binding
The process of associating a network request or proxy connection with the specific executable binary on disk that initiated it. The supervisor proxy inspects procfs state and verifies trust-on-first-use (TOFU) binary identity to reject unauthorized processes attempting network egress or provider credential use.
*   **Implementation:** The `openshell-binary-identity` crate provides shared trusted procfs executable identity resolution for isolation backends. [AGENTS.md:30]()
*   **Code Reference:** `crates/openshell-binary-identity/` [AGENTS.md:30]()

### CDI (Container Device Interface)
A standardized specification for injecting container devices, primarily used for provisioning NVIDIA GPUs in container runtimes like Docker and Podman. OpenShell leverages CDI device selection for GPU-enabled sandboxes.
*   **Context:** NVIDIA GPU discovery and device node mounting in Docker and Podman compute drivers.
*   **Code Reference:** `crates/openshell-driver-docker/`, `crates/openshell-driver-podman/` [AGENTS.md:52-53]()

### Compute Driver
An abstraction layer allowing the Gateway to orchestrate sandbox lifecycles across pluggable backends (Docker, Podman, Kubernetes, VM, MXC). Each driver implements the `ComputeDriver` gRPC interface.
*   **Implementation:** `ComputeDriver` trait and concrete driver crates.
*   **Code Reference:** `crates/openshell-driver-docker/`, `crates/openshell-driver-podman/`, `crates/openshell-driver-kubernetes/`, `crates/openshell-driver-vm/`, `crates/openshell-driver-mxc/` [AGENTS.md:49-54]()

### Credential Driver
A component responsible for secure storage, retrieval, and lifecycle management of provider credentials. OpenShell supports multiple pluggable backends including encrypted database tables, Kubernetes Secrets, and HashiCorp Vault.
*   **Implementation:** In-process `CredentialDriver` trait implementations.
*   **Code Reference:** `crates/openshell-driver-db-credstore/`, `crates/openshell-driver-kubernetes-secrets/`, `crates/openshell-driver-vault/` [AGENTS.md:46-48]()

### Gateway
The central control plane of OpenShell. It exposes gRPC/HTTP endpoints, manages sandbox registries, enforces workspace authorization, handles PKI/mTLS, and orchestrates policy evaluation and provider distribution.
*   **Implementation:** The `openshell-server` crate.
*   **Code Reference:** `crates/openshell-server/` [AGENTS.md:26]()

### Inference Routing (`inference.local`)
A transparent network interception mechanism where sandbox workloads make LLM API requests to the virtual hostname `inference.local`. The supervisor proxy terminates TLS, strips sandbox-local tokens, injects the real upstream provider credentials, and forwards the request to approved endpoints.
*   **Implementation:** Managed by `openshell-supervisor-network` and routing logic.
*   **Code Reference:** `crates/openshell-supervisor-network/` [AGENTS.md:59]()

### Landlock (LSM)
A Linux Security Module used by OpenShell to provide unprivileged filesystem sandboxing. It allows the supervisor to restrict which file paths the agent process can read or write at the kernel level.
*   **Implementation:** Defined via the `IsolationBackend` trait in `openshell-isolation-interface`.
*   **Code Reference:** `crates/openshell-isolation-interface/`, `crates/openshell-sandbox/` [AGENTS.md:31]()

### L7 Inspection / Relay
Deep packet inspection and protocol mediation performed by the supervisor proxy on HTTP, WebSocket, GraphQL, and JSON-RPC traffic. It terminates TLS using an ephemeral CA to evaluate routing rules, inspect request paths, and enforce fine-grained payload constraints.
*   **Implementation:** `openshell-supervisor-network`.
*   **Code Reference:** `crates/openshell-supervisor-network/` [AGENTS.md:59]()

### Mechanistic Mapper
A component that observes L4/L7 network denials and automatically generates structured policy proposals (draft policy chunks) that can be reviewed, edited, and approved by operators or agents via the policy advisor workflow.
*   **Implementation:** Policy advisor and mapping engine in the gateway and core crates.
*   **Code Reference:** `crates/openshell-server/src/grpc/policy.rs` [crates/openshell-server/src/grpc/policy.rs:1-144]()

### MXC (Microsoft Execution Containers) Driver
The `openshell-driver-mxc` component is a compute driver for Windows 11 leveraging Microsoft Execution Containers (`AppContainer`/`IsolationSession`) to provide native process-level isolation on Windows hosts.
*   **Implementation:** Windows AppContainer and isolation-session compute backend.
*   **Code Reference:** `crates/openshell-driver-mxc/` [AGENTS.md:55]()

### OCSF (Open Cybersecurity Schema Framework)
A standardized schema for security telemetry and audit events. OpenShell emits structured OCSF JSONL audit logs from sandboxes and gateways for seamless integration with SIEM and monitoring platforms.
*   **Implementation:** `openshell-ocsf` crate.
*   **Code Reference:** `crates/openshell-ocsf/` [AGENTS.md:36]()

### OPA Generation (Open Policy Agent)
The process of compiling authored declarative OpenShell YAML policies into Rego rule sets executed by the embedded Open Policy Agent (`OpaEngine`) inside sandbox supervisors.
*   **Implementation:** `openshell-policy` and `OpaEngine`.
*   **Code Reference:** `crates/openshell-policy/` [AGENTS.md:33]()

### Policy Chunk
A granular, incremental slice of a policy definition (such as added allow or deny rules) generated by advisors or proposed during live policy updates before being merged into the effective sandbox policy.
*   **Implementation:** `PolicyChunk` Protobuf message and draft management APIs.
*   **Code Reference:** `crates/openshell-server/src/grpc/policy.rs` [crates/openshell-server/src/grpc/policy.rs:56-73]()

### Provider Profile
A declarative configuration schema that defines how a specific provider's credentials (such as AWS Bedrock or OpenAI) are sourced, refreshed, and injected into sandbox environments or proxies.
*   **Implementation:** Managed via gateway persistence and profile catalogs.
*   **Code Reference:** `crates/openshell-server/src/grpc/provider.rs` [crates/openshell-server/src/grpc/provider.rs:1-80]()

### Qualification Profile
A set of rigorous validation criteria, integration tests, and performance benchmarks that a release candidate or driver must satisfy before being certified for production deployments.
*   **Implementation:** Release and CI qualification harnesses.
*   **Code Reference:** `tests/` and release automation workflows.

### Sandbox
An isolated execution environment governed by kernel-level isolation primitives and network proxies, hosting autonomous AI agent workloads.
*   **Implementation:** Orchestrated by the gateway compute drivers and launched via `openshell-sandbox`.
*   **Code Reference:** `crates/openshell-sandbox/`, `crates/openshell-server/src/compute/mod.rs` [AGENTS.md:27](), [crates/openshell-server/src/compute/mod.rs:1-117]()

### Supervisor
The `openshell-supervisor` binary executing as PID 1 within the sandbox boundary. It provisions isolation, enforces policies, manages credentials, and runs the network proxy and policy evaluation engine.
*   **Implementation:** `openshell-supervisor` crate.
*   **Code Reference:** `crates/openshell-supervisor/` [AGENTS.md:29]()

### tmachine
A VM-based integration test harness utilizing Nix and Ansible to spin up disposable guest Linux operating systems for validating package installations, kernel feature compatibility, and end-to-end sandbox behavior.
*   **Implementation:** Test configuration and provisioning scripts.
*   **Code Reference:** `tests/tmachine/` [AGENTS.md:70]()

### Vouch
A security and contribution governance mechanism used for first-time OpenShell contributors. Requires a repository maintainer to review and approve a contributor via a discussion before PRs are accepted, mitigating untrusted AI-generated contributions.
*   **Implementation:** Contribution workflow check.
*   **Code Reference:** `CONTRIBUTING.md:21-33` [CONTRIBUTING.md:21-33]()

Sources: [AGENTS.md:26-70](), [CONTRIBUTING.md:21-33](), [crates/openshell-server/src/compute/mod.rs:1-117](), [crates/openshell-server/src/grpc/policy.rs:56-73]()

---

## Code Entity Space: Policy & Logic

This diagram bridges declarative YAML policy concepts to the internal Rust structures and Rego logic used for runtime enforcement.

**Policy Entity Mapping**
```mermaid
graph LR
    subgraph "Declarative_Space_YAML_Proto"
        YAML["policy.yaml"] -->|"Parses_to"| PSP["SandboxPolicy_Proto (proto/sandbox.proto)"]
        PSP -->|"Contains"| NP["NetworkPolicy"]
        PSP -->|"Contains"| FP["FilesystemPolicy"]
        PSP -->|"Contains"| PP["ProcessPolicy"]
    end

    subgraph "Logic_Space_Rust_Rego"
        PSP -->|"Converted_to"| SP["SandboxPolicy_Struct (crates/openshell-policy)"]
        SP -->|"Loaded_into"| OPA["OpaEngine (crates/openshell-policy)"]
        OPA -->|"Evaluates"| REGO["sandbox-policy.rego"]
        SP -->|"Applied_via"| LL["Landlock (crates/openshell-isolation-interface)"]
        SP -->|"Applied_via"| Seccomp["Seccomp (crates/openshell-isolation-interface)"]
    end

    subgraph "Enforcement"
        REGO -->|"Decision"| ALLOW["Allow_Deny_Decision"]
        LL -->|"Filesystem Enforcement"| Kernel["Linux Kernel"]
        Seccomp -->|"Syscall Enforcement"| Kernel
    end
```
Sources: [AGENTS.md:33](), [crates/openshell-core/src/lib.rs:63-69]()

### Key Protobuf Messages
Defined in `proto/`, these messages form the gRPC contract between the Gateway and Sandbox:
*   **`CreateSandboxRequest`**: The configuration specification for provisioning a sandbox workload across compute drivers.
*   **`SandboxPolicy`**: The comprehensive set of network, filesystem, and process constraint rules.
*   **`DriverPlatformEvent`**: Telemetry and state change events emitted by compute drivers.

### Key Server & Sandbox Entities
*   **`AuthInterceptor`**: A gRPC interceptor injecting sandbox bearer credentials into outgoing transport streams. [crates/openshell-core/src/lib.rs:63-69]()
*   **`BoundGatewayListener`**: Manages multiplexed gRPC and HTTP listener sockets on the gateway server. [crates/openshell-server/src/lib.rs:25]()
*   **`OpaEngine`**: Evaluates Rego policies inside supervisor processes. [AGENTS.md:33]()
*   **`SandboxIndex`**: An in-memory correlation cache tracking active sandboxes across gateway replicas. [crates/openshell-server/src/lib.rs:44]()
*   **`TracingLogBus`**: In-memory event bus distributing structured trace logs and audit streams. [crates/openshell-server/src/lib.rs:59]()

Sources: [AGENTS.md:33](), [crates/openshell-server/src/lib.rs:25-59](), [crates/openshell-core/src/lib.rs:63-69]()

---

## Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **BYOC** | Bring Your Own Container | Using custom OCI container images for sandbox workloads. |
| **LKG** | Last Known Good | The fallback policy version applied if a live policy update fails or is rejected. |
| **TOFU** | Trust On First Use | Binary identity verification policy used by the proxy. |
| **OCSF** | Open Cybersecurity Schema Framework | Structured logging schema for audit events and SIEM export. |
| **netns** | Network Namespace | Linux kernel networking namespace isolating sandbox network stacks. |
| **CDI** | Container Device Interface | Specification for injecting GPU device nodes into containers. |
| **SigV4** | AWS Signature Version 4 | Protocol for signing AWS API requests, mediated via proxy re-signing. |
| **MXC** | Microsoft Execution Containers | Windows isolation technology utilized by `openshell-driver-mxc`. |

Sources: [AGENTS.md:27-61](), [crates/openshell-core/src/lib.rs:63-69]()