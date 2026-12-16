<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/OpenShell · page 6 Sandbox System · fetched 2026-11-22 -->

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

