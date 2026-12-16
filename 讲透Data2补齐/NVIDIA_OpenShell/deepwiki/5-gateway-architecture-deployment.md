<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/OpenShell · page 5 Gateway Architecture & Deployment · fetched 2026-11-22 -->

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

