<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/OpenShell · page 3 Core Concepts · fetched 2026-11-22 -->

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

