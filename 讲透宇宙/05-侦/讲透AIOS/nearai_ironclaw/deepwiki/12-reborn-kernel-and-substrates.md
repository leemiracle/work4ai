<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 12 Reborn Kernel and Substrates · fetched 2026-11-16 -->

# Reborn Kernel and Substrates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/AGENTS.md](crates/AGENTS.md)
- [crates/README.md](crates/README.md)
- [crates/kernel/ironclaw_capabilities/src/helpers.rs](crates/kernel/ironclaw_capabilities/src/helpers.rs)
- [crates/kernel/ironclaw_capabilities/tests/capability_host_dispatcher_integration.rs](crates/kernel/ironclaw_capabilities/tests/capability_host_dispatcher_integration.rs)
- [crates/kernel/ironclaw_capabilities/tests/capability_host_invocation_state_contract.rs](crates/kernel/ironclaw_capabilities/tests/capability_host_invocation_state_contract.rs)
- [crates/kernel/ironclaw_capabilities/tests/capability_host_process_integration.rs](crates/kernel/ironclaw_capabilities/tests/capability_host_process_integration.rs)
- [crates/kernel/ironclaw_host_runtime/tests/host_runtime_contract.rs](crates/kernel/ironclaw_host_runtime/tests/host_runtime_contract.rs)
- [crates/kernel/ironclaw_processes/src/invocation_state.rs](crates/kernel/ironclaw_processes/src/invocation_state.rs)
- [deny.toml](deny.toml)

</details>



The Reborn architecture represents the next-generation integration layer for IronClaw, focusing on a strict kernel-mediated security perimeter and a modular substrate design. It replaces legacy ad-hoc tool execution with a formal **Host Runtime Contract**, ensuring that all runtime lanes operate under a unified capability and obligation model.

The architecture is centered around the `DefaultHostRuntime` and `CapabilityHost` components, which preserve boundaries between upper turn/loop services and lower substrate handles [crates/kernel/ironclaw_host_runtime/tests/host_runtime_contract.rs:109-119]().

## System Overview

The Reborn host coordinates multiple specialized crates to manage the lifecycle of a capability invocation, from trust evaluation to sandboxed execution. The composition of these services wires substrate facades like the filesystem, resource governor, and process manager into a cohesive unit [crates/kernel/ironclaw_capabilities/tests/capability_host_invocation_state_contract.rs:125-127]().

### Component Relationship: Natural Language Space to Code Entity Space
Title: "RebornHostArchitectureComponentMap"
```mermaid
graph TD
    subgraph "UpperServices["Upper Turn & Loop Services"]"
        RebornRuntime["RebornRuntime"] --> |"delegates"| TurnCoordinator["TurnCoordinator"]
        TurnCoordinator --> |"submits"| HostRuntime["DefaultHostRuntime"]
    end

    subgraph "KernelPerimeter["Kernel & Capability Host (ironclaw_host_runtime)"]"
        DefaultHostRuntime["DefaultHostRuntime"] --> CapabilityHost["CapabilityHost"]
        CapabilityHost --> CapabilityDispatchAuthorizer["GrantAuthorizer"]
        CapabilityHost --> ProcessInvocationStore["ProcessInvocationStore"]
    end

    subgraph "SubstratesAndLanes["Substrates & Execution Lanes"]"
        CapabilityHost --> ExtensionRegistry["ExtensionRegistry"]
        CapabilityHost --> RuntimeDispatcher["RuntimeDispatcher"]
        RuntimeDispatcher --> WasmLane["ironclaw_wasm"]
        RuntimeDispatcher --> SandboxLane["ironclaw_sandbox"]
        RuntimeDispatcher --> McpLane["ironclaw_mcp"]
    end
```
Sources: [crates/AGENTS.md:31-51](), [crates/kernel/ironclaw_host_runtime/tests/host_runtime_contract.rs:109-119]()

## Reborn Kernel Boundary and Host API
The `ironclaw_host_api` crate defines the shared vocabulary for the entire Reborn stack, establishing core IDs, scopes, and capability definitions [crates/kernel/ironclaw_host_runtime/tests/host_runtime_contract.rs:44-55](). The kernel enforces a fail-closed policy where obligations must be satisfied before execution begins [crates/kernel/ironclaw_host_runtime/tests/host_runtime_contract.rs:101-138](). The kernel represents the security perimeter that mediates authority, while loops and prompt assembly operate in userland.

For details, see [Reborn Kernel Boundary and Host API](#12.1).

## Reborn Substrate Crates
The architecture relies on a set of low-level substrate crates that provide specialized services abstracted behind traits:
*   `ironclaw_filesystem`: Provides `VirtualPath` and `RootFilesystem` abstractions for virtualized storage [crates/kernel/ironclaw_host_runtime/tests/host_runtime_contract.rs:27-29]().
*   `ironclaw_network`: Centralizes outbound HTTP transport and SSRF protection.
*   `ironclaw_secrets`: Manages typed encrypted repositories and one-shot leases.
*   `ironclaw_resources`: Implements resource governors for quotas [crates/kernel/ironclaw_capabilities/tests/capability_host_dispatcher_integration.rs:27]().
*   `ironclaw_safety`: Handles input sanitization and pattern detection [crates/kernel/ironclaw_capabilities/tests/capability_host_invocation_state_contract.rs:80-172]().

For details, see [Reborn Substrate Crates](#12.2).

## Reborn Runtime Lanes and Dispatcher
The `RuntimeDispatcher` routes validated requests to specific execution lanes based on `RuntimeKind` [crates/kernel/ironclaw_host_runtime/tests/host_runtime_contract.rs:53]():
1. `ironclaw_wasm`: Executes components using the Wasmtime component model.
2. `ironclaw_sandbox`: Provides a unified sandbox lane for untrusted script execution.
3. `ironclaw_mcp`: Integrates Model Context Protocol servers.

For details, see [Reborn Runtime Lanes and Dispatcher](#12.3).

## Capability Authorization and Obligations
The `CapabilityHost` coordinates invocation lifecycles through obligation handlers and dispatch authorizers [crates/kernel/ironclaw_host_runtime/tests/host_runtime_contract.rs:101-119](). Authorization and trust classes govern whether operations proceed immediately or trigger approval workflows [crates/kernel/ironclaw_capabilities/tests/capability_host_invocation_state_contract.rs:37-77]().

### Invocation and Obligation Lifecycle
Title: "CapabilityInvocationAndObligationFlow"
```mermaid
sequenceDiagram
    participant C as "CapabilityHost"
    participant A as "GrantAuthorizer"
    participant S as "ProcessInvocationStore"
    participant D as "TestDispatcher"

    C->>A: authorize(context, capability_id)
    A-->>C: TrustDecision (Grant/Lease/RequireApproval)
    alt RequiresApproval
        C->>S: block_approval(scope, invocation_id, request)
        S-->>C: ProcessInvocationRecord (BlockedApproval)
    else Authorized
        C->>D: dispatch(request, staged_state)
        D-->>C: RuntimeAdapterResult
        C->>S: complete(scope, invocation_id)
    end
```
Sources: [crates/kernel/ironclaw_capabilities/tests/capability_host_invocation_state_contract.rs:37-77](), [crates/kernel/ironclaw_capabilities/tests/capability_host_dispatcher_integration.rs:34-90]()

For details, see [Capability Authorization and Obligations](#12.4).

## Agent Loop Protocol and Runtime Profiles
The host defines `RuntimeProfile` presets that constrain available `RuntimeKind` selections and network policies [crates/kernel/ironclaw_host_runtime/tests/host_runtime_contract.rs:74-80](). Port interfaces and contracts support loop mechanics and execution state tracking across turns.

For details, see [Agent Loop Protocol and Runtime Profiles](#12.5).

---

## Child Pages
*   [Reborn Kernel Boundary and Host API](#12.1)
*   [Reborn Substrate Crates](#12.2)
*   [Reborn Runtime Lanes and Dispatcher](#12.3)
*   [Capability Authorization and Obligations](#12.4)
*   [Agent Loop Protocol and Runtime Profiles](#12.5)

---

