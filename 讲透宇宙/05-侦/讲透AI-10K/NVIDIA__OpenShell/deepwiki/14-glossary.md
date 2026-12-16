<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/OpenShell · page 14 Glossary · fetched 2026-11-19 -->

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