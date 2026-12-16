<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/OpenShell · page 1 OpenShell Overview · fetched 2026-11-19 -->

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

