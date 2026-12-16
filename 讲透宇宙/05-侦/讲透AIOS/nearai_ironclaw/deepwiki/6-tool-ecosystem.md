<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 6 Tool Ecosystem · fetched 2026-11-16 -->

# Tool Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app/ironclaw_composition/src/capability_authorization/tests.rs](crates/app/ironclaw_composition/src/capability_authorization/tests.rs)
- [crates/app/ironclaw_composition/src/root/default_system_prompt.rs](crates/app/ironclaw_composition/src/root/default_system_prompt.rs)
- [crates/app/ironclaw_composition/src/root/default_system_prompt/tests.rs](crates/app/ironclaw_composition/src/root/default_system_prompt/tests.rs)
- [crates/app/ironclaw_composition/src/runtime/tests/default_system_prompt.rs](crates/app/ironclaw_composition/src/runtime/tests/default_system_prompt.rs)
- [crates/kernel/ironclaw_host_runtime/src/first_party_tools/schemas.rs](crates/kernel/ironclaw_host_runtime/src/first_party_tools/schemas.rs)
- [crates/kernel/ironclaw_host_runtime/src/first_party_tools/trigger_management.rs](crates/kernel/ironclaw_host_runtime/src/first_party_tools/trigger_management.rs)
- [crates/kernel/ironclaw_host_runtime/src/first_party_tools/trigger_management/tests.rs](crates/kernel/ironclaw_host_runtime/src/first_party_tools/trigger_management/tests.rs)
- [crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs](crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs)
- [crates/loop/ironclaw_loop_host/AGENTS.md](crates/loop/ironclaw_loop_host/AGENTS.md)
- [crates/loop/ironclaw_loop_host/prompts/scheduled_trigger_mode.md](crates/loop/ironclaw_loop_host/prompts/scheduled_trigger_mode.md)
- [crates/loop/ironclaw_loop_host/src/system_prompt_assets.rs](crates/loop/ironclaw_loop_host/src/system_prompt_assets.rs)
- [docs/internal/reborn/contracts/triggers.md](docs/internal/reborn/contracts/triggers.md)

</details>



This page describes the structural organization, core abstractions, and taxonomy of IronClaw's tool system. In the Reborn architecture, tools are represented as **Capabilities** managed by a unified registry and dispatched across multiple runtime lanes (WASM, MCP, Scripts, and First-Party).

For detailed treatment of individual subsystems, see:
- [Tool Registry and Built-in Tools](#6.1) — Tool registration, protection, and core utilities.
- [WASM Tool Sandbox](#6.2) — Sandboxed execution of third-party WASM tools via Wasmtime.
- [Script and Process Sandbox](#6.3) — Isolated execution for shell, scripts, and containerized processes.
- [MCP Protocol Integration](#6.4) — Integration with Model Context Protocol servers.
- [Extension System and Runtime Discovery](#6.5) — Dynamic installation and lifecycle of new capabilities.
- [First-Party Extension Catalog](#6.6) — Bundled extensions under `crates/extensions/packages`: GitHub, Gmail/Google Workspace, Slack, Telegram, memory-native, and coding tools.

For how the agent selects and executes tools during a reasoning loop, see [Tool Execution Pipeline](#5.5).

---

## Core Abstractions

In the Reborn runtime, the `HostRuntime` trait is the narrow boundary that upper services (like the agent loop) build against. It abstracts away the complexities of authorization, resource management, and runtime selection.

### Capability Model
Every tool is identified by a `CapabilityId` and described by a `CapabilityDescriptor`. Capabilities are grouped into extension package units.

**Capability Execution Flow:**
1. **Request**: An agent submits an invocation containing a `CapabilityId` and JSON input.
2. **Pre-flight**: The host checks for required credentials and validation rules.
3. **Authorization**: The capability authorizer evaluates the request against trust policies and effective runtime policies.
4. **Dispatch**: The `CapabilityDispatcher` routes the request to the appropriate runtime lane (WASM, MCP, Script, or First-Party).

### HostRuntime Trait
The `HostRuntime` trait provides a stable contract for turn/loop services, surfacing structured outcomes like `RuntimeCapabilityOutcome` (Completed, Failed, or Blocked by a Gate) `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:53-61]()`.

Sources: `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:30-61]()`

---

## Tool Registry and Runtime Lanes

The `HostRuntimeServices` builder assembles the registry by wiring different runtime adapters into a neutral dispatcher port.

**Architecture Diagram: Reborn Capability Dispatch**

```mermaid
flowchart TD
    subgraph "Agent Userland"
        Loop["AgentLoopExecutor"] -->|"invoke_capability"| HR["HostRuntime"]
    end

    subgraph "Kernel Boundary (ironclaw_host_runtime)"
        HR -->|"authorize()"| Auth["TrustAwareAuthorizer"]
        Auth -->|"dispatch()"| Dispatcher["CapabilityDispatcher"]
        
        Dispatcher --> Lane1["First-Party Lane"]
        Dispatcher --> Lane2["WASM Lane"]
        Dispatcher --> Lane3["MCP Lane"]
        Dispatcher --> Lane4["Script Lane"]
    end

    subgraph "Execution Lanes"
        Lane1 --> FP["Builtin Tools (echo, http, shell)"]
        Lane2 --> WASM["Wasmtime Component Model"]
        Lane3 --> MCP["JSON-RPC / SSE / Stdio"]
        Lane4["ironclaw_scripts"] --> Process["ironclaw_processes (Sandbox)"]
    end
```
Sources: `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:53-61]()`

### Runtime Lane Taxonomy
| Lane | Implementation Crate | Purpose |
| :--- | :--- | :--- |
| **First-Party** | `ironclaw_host_runtime` | Hardcoded, high-performance host utilities. |
| **WASM** | `ironclaw_wasm` | Isolated, capability-safe third-party extensions using Wasmtime. |
| **MCP** | `ironclaw_mcp` | External tool servers following the Model Context Protocol. |
| **Script** | `ironclaw_scripts` | Local scripts and containerized process execution. |

Sources: `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:53-77]()`

---

## Built-in First-Party Tools

First-party tools are host-owned capabilities that bypass extension discovery but still pass through full authorization and resource accounting. They are identified by the `builtin.` prefix.

**Taxonomy of Built-in Capabilities:**

| Category | Capability IDs | Implementation |
| :--- | :--- | :--- |
| **System** | `builtin.echo`, `builtin.time`, `builtin.json` | `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:55-57]()` |
| **Network** | `builtin.http`, `builtin.http.save` | `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:56-56]()` |
| **Filesystem** | `builtin.read_file`, `builtin.write_file`, `builtin.list_dir`, `builtin.glob` | `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:54-57]()` |
| **Execution** | `builtin.shell`, `builtin.apply_patch` | `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:54-61]()` |
| **Memory** | `builtin.memory_read`, `builtin.memory_write`, `builtin.memory_search` | `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:58-59]()` |
| **Triggers** | `builtin.trigger_create`, `builtin.trigger_list`, `builtin.trigger_remove` | `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:67-68]()` |
| **Skills** | `builtin.skill_install`, `builtin.skill_list`, `builtin.skill_remove` | `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:62-63]()` |

### Security Gating
First-party tools define their default permission modes in their manifests. Destructive or high-risk tools (like `shell` or `trigger_create`) default to `PermissionMode::Ask`, requiring explicit user approval via runtime approval gates `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:125-144]()`.

Sources: `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:113-144]()`

---

## Resource and Egress Management

All tools are subject to resource quotas and network policies.
- **Resource Governor**: Tracks resource usage (CPU time, memory, network bytes) and enforces ceilings `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:86-86]()`.
- **Egress Policy**: Manages URL allowlists, SSRF protection, and credential injection for tools making network requests `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:82-85]()`.
- **Obligations**: If a tool requires a secret or specific handling, the host stages security obligations to ensure credentials are only injected at the point of execution after all gates are cleared.

Sources: `[crates/kernel/ironclaw_host_runtime/tests/first_party_builtin_tools.rs:82-87]()`

---

