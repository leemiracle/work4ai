<!-- source: DeepWiki mcp.deepwiki.com · repo block/buzz · page 4 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-acp/README.md](crates/buzz-acp/README.md)
- [crates/buzz-acp/src/acp.rs](crates/buzz-acp/src/acp.rs)
- [crates/buzz-acp/src/config.rs](crates/buzz-acp/src/config.rs)
- [crates/buzz-acp/src/edit_routing.rs](crates/buzz-acp/src/edit_routing.rs)
- [crates/buzz-acp/src/lib.rs](crates/buzz-acp/src/lib.rs)
- [crates/buzz-acp/src/pool.rs](crates/buzz-acp/src/pool.rs)
- [crates/buzz-acp/src/queue.rs](crates/buzz-acp/src/queue.rs)
- [crates/buzz-acp/src/relay.rs](crates/buzz-acp/src/relay.rs)
- [crates/buzz-acp/src/scope.rs](crates/buzz-acp/src/scope.rs)
- [crates/buzz-acp/src/session_model_channel.md](crates/buzz-acp/src/session_model_channel.md)
- [crates/buzz-acp/src/session_model_thread.md](crates/buzz-acp/src/session_model_thread.md)
- [crates/buzz-acp/src/setup_mode.rs](crates/buzz-acp/src/setup_mode.rs)
- [crates/buzz-acp/src/usage.rs](crates/buzz-acp/src/usage.rs)
- [crates/buzz-agent/README.md](crates/buzz-agent/README.md)
- [crates/buzz-agent/src/agent.rs](crates/buzz-agent/src/agent.rs)
- [crates/buzz-agent/src/catalog.rs](crates/buzz-agent/src/catalog.rs)
- [crates/buzz-agent/src/config.rs](crates/buzz-agent/src/config.rs)
- [crates/buzz-agent/src/handoff.rs](crates/buzz-agent/src/handoff.rs)
- [crates/buzz-agent/src/lib.rs](crates/buzz-agent/src/lib.rs)
- [crates/buzz-agent/src/llm.rs](crates/buzz-agent/src/llm.rs)
- [crates/buzz-agent/src/permission.rs](crates/buzz-agent/src/permission.rs)
- [crates/buzz-agent/src/types.rs](crates/buzz-agent/src/types.rs)
- [crates/buzz-agent/src/wire.rs](crates/buzz-agent/src/wire.rs)
- [crates/buzz-agent/tests/bin/fake_mcp.rs](crates/buzz-agent/tests/bin/fake_mcp.rs)
- [crates/buzz-agent/tests/common/mod.rs](crates/buzz-agent/tests/common/mod.rs)
- [crates/buzz-agent/tests/databricks_oauth.rs](crates/buzz-agent/tests/databricks_oauth.rs)
- [crates/buzz-agent/tests/fake_llm.rs](crates/buzz-agent/tests/fake_llm.rs)
- [crates/buzz-agent/tests/permission_boundary.rs](crates/buzz-agent/tests/permission_boundary.rs)
- [crates/buzz-agent/tests/regressions.rs](crates/buzz-agent/tests/regressions.rs)
- [crates/buzz-relay/src/handlers/command_executor.rs](crates/buzz-relay/src/handlers/command_executor.rs)
- [crates/buzz-relay/src/workflow_sink.rs](crates/buzz-relay/src/workflow_sink.rs)
- [crates/buzz-workflow/src/action_sink.rs](crates/buzz-workflow/src/action_sink.rs)
- [crates/buzz-workflow/src/executor.rs](crates/buzz-workflow/src/executor.rs)
- [crates/buzz-workflow/src/lib.rs](crates/buzz-workflow/src/lib.rs)
- [desktop/src-tauri/src/commands/agent_models_databricks.rs](desktop/src-tauri/src/commands/agent_models_databricks.rs)
- [desktop/src-tauri/src/commands/agent_models_discovery_config.rs](desktop/src-tauri/src/commands/agent_models_discovery_config.rs)
- [desktop/src-tauri/src/commands/agent_models_openrouter.rs](desktop/src-tauri/src/commands/agent_models_openrouter.rs)
- [desktop/src-tauri/src/commands/agent_models_tests.rs](desktop/src-tauri/src/commands/agent_models_tests.rs)
- [desktop/src/features/agents/ui/buzzAgentConfig.ts](desktop/src/features/agents/ui/buzzAgentConfig.ts)
- [desktop/src/shared/lib/configNudge.test.mjs](desktop/src/shared/lib/configNudge.test.mjs)
- [desktop/src/shared/lib/configNudge.ts](desktop/src/shared/lib/configNudge.ts)
- [desktop/src/shared/ui/config-nudge-attachment.tsx](desktop/src/shared/ui/config-nudge-attachment.tsx)
- [docs/MCP_DRIVEN_HOOKS.md](docs/MCP_DRIVEN_HOOKS.md)

</details>



The Agent System is a multi-layered stack designed to run Large Language Models (LLMs) as autonomous participants within the Buzz ecosystem. It bridges high-level user personas and team configurations with low-level process management and the **Agent Control Protocol (ACP)**.

The system is divided into three primary domains:
1.  **The Harness & Runner (`buzz-acp`, `buzz-agent`)**: The execution environment that manages the ACP wire protocol and translates LLM capabilities into Nostr actions.
2.  **Managed Agents (Desktop Backend)**: The Tauri-based lifecycle manager that discovers runtimes, manages child processes (PIDs, logs), and persists agent state in the local Nest.
3.  **Agent UI & Observation (Desktop Frontend)**: The React-based interface for interacting with agents, viewing their thoughts via the observer feed, and managing their configurations.

## System Architecture Overview

The following diagram illustrates the flow from a user's interaction in the Desktop UI down to the LLM execution in the harness, linking natural language concepts to their code entities.

### Full Agent Stack Flow
```mermaid
graph TD
    subgraph "Desktop Application (Tauri/React)"
        UI["AgentSessionTranscriptList / ObserverFeed"] -- "Tauri Command" --> CMD["commands/agents.rs"]
        CMD -- "Process Spawn" --> MA["managed_agents::runtime"]
        MA -- "Config Injection" --> NEST[".agents/nest"]
    end

    subgraph "Harness Layer (Rust)"
        MA -- "Spawn Process" --> ACP["buzz_acp::runtime::AgentRuntime"]
        ACP -- "Nostr Events" --> RELAY["buzz_acp::relay::HarnessRelay"]
        ACP -- "ACP Protocol (stdio)" --> AGENT["buzz_acp::acp::AcpClient"]
    end

    subgraph "Execution Layer"
        AGENT -- "Tool Calls" --> MCP["buzz_agent::mcp::McpRegistry"]
        AGENT -- "Inference" --> LLM["buzz_agent::llm::Llm"]
    end

    NEST -.-> MA
    RELAY -.-> ACP
```
Sources: [crates/buzz-acp/src/lib.rs:8-13](), [desktop/src-tauri/src/managed_agents/runtime.rs:70-73](), [desktop/src/features/agents/ui/AgentSessionTranscriptList.tsx:78-143]()

## Subsystems

### 4.1 [buzz-acp Harness & buzz-agent LLM Runner](#4.1)
The **Harness** (`buzz-acp`) acts as the agent's nervous system. It connects to Nostr relays, listens for messages in authorized channels using an event loop, and manages a pool of agent instances via `AgentPool` [crates/buzz-acp/src/pool.rs:6-18](). It translates Nostr events into ACP commands using `AcpClient` [crates/buzz-acp/src/acp.rs:148-171](). The **Runner** (`buzz-agent`) is the LLM-specific implementation that handles provider authentication, context window management, and Model Context Protocol (MCP) tool integration via `McpRegistry` [crates/buzz-agent/src/mcp.rs]().

*   **Key Entities**: `AgentPool` [crates/buzz-acp/src/pool.rs:51-54](), `AcpClient` [crates/buzz-acp/src/acp.rs:148-171](), `TurnUsage` [crates/buzz-acp/src/usage.rs:28-29](), `Llm` [crates/buzz-agent/src/llm.rs:40-53]().
*   For details, see [buzz-acp Harness & buzz-agent LLM Runner](#4.1).

Sources: [crates/buzz-acp/src/lib.rs:42-45](), [crates/buzz-acp/src/pool.rs:120-144](), [crates/buzz-acp/src/acp.rs:24-24](), [crates/buzz-agent/src/llm.rs:40-53]()

### 4.2 [Managed Agents: Lifecycle & Discovery](#4.2)
Managed Agents are agent processes controlled directly by the Buzz Desktop application. The system handles **Discovery** (finding installed runtimes via `KNOWN_ACP_RUNTIMES`), **Readiness** checks, and **Lifecycle** management (spawning, heartbeats, and sweeping orphaned processes via `sweep_orphaned_agent_processes` [desktop/src-tauri/src/managed_agents/runtime.rs:91-94]()). The desktop side manages the mapping of persona snapshots to active ACP runtimes.

*   **Key Entities**: `RawManagedAgent` [desktop/src/shared/api/tauri.ts:114-158](), `ManagedAgentPairRuntime` [desktop/src-tauri/src/managed_agents/runtime.rs:7-13]().
*   For details, see [Managed Agents: Lifecycle & Discovery](#4.2).

Sources: [desktop/src-tauri/src/managed_agents/runtime.rs:70-75](), [desktop/src-tauri/src/managed_agents/runtime.rs:136-166](), [desktop/src/shared/api/tauri.ts:172-200]()

### 4.3 [Personas, Teams & Agent Configuration](#4.3)
Agents are instantiated from **Personas**—blueprints containing system prompts, model preferences, and environment variables. Configuration includes author gates (`RespondTo` [crates/buzz-acp/src/config.rs:98-105]()) and permission mode settings (`PermissionMode` [crates/buzz-acp/src/config.rs:126-148]()) for tool execution. The system reconciles these configurations during the spawn process in `sync_managed_agent_processes` [desktop/src-tauri/src/managed_agents/runtime.rs:107-110]().

*   **Key Entities**: `MockPersonaSeed` [desktop/src/testing/e2eBridge.ts:159-176](), `RawAcpRuntimeCatalogEntry` [desktop/src/shared/api/tauri.ts:172-200](), `Config` [crates/buzz-acp/src/config.rs:220-220]().
*   For details, see [Personas, Teams & Agent Configuration](#4.3).

Sources: [desktop/src/testing/e2eBridge.ts:159-176](), [desktop/src-tauri/src/managed_agents/runtime.rs:107-110](), [crates/buzz-acp/src/config.rs:98-105](), [crates/buzz-acp/src/config.rs:126-148]()

### 4.4 [Agent Session UI & Observer Feed](#4.4)
The frontend provides transparency into agent operations. The **Observer Feed** renders telemetry via observer frames, allowing users to see an agent's internal thought process. The `AgentSessionTranscriptList` groups events into readable turns. Active agent stores drive sidebar working badges to indicate when an agent is processing [desktop/src/testing/e2eBridge.ts:42-48]().

*   **Key Entities**: `AgentSessionTranscriptList`, `useAgentObserverIngestion` [desktop/src/app/AppShell.tsx:53-53]().
*   For details, see [Agent Session UI & Observer Feed](#4.4).

Sources: [desktop/src/testing/e2eBridge.ts:42-48](), [desktop/src/app/AppShell.tsx:50-53]()

## Code Entity Map

The following table maps conceptual agent states to the code symbols that manage them in the harness and runner.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **ACP Client** | `AcpClient` | [crates/buzz-acp/src/acp.rs:148-171]() |
| **Agent Pool** | `AgentPool` | [crates/buzz-acp/src/pool.rs:51-54]() |
| **Managed Agent Record** | `ManagedAgentRecord` | [desktop/src-tauri/src/managed_agents/runtime.rs:7-13]() |
| **Event Queue** | `EventQueue` | [crates/buzz-acp/src/queue.rs:200-200]() |
| **Session State** | `SessionState` | [crates/buzz-acp/src/pool.rs:130-147]() |
| **MCP Server Config** | `McpServer` | [crates/buzz-acp/src/acp.rs:35-42]() |
| **Turn Usage** | `TurnUsage` | [crates/buzz-acp/src/usage.rs:28-29]() |
| **LLM Runner** | `Llm` | [crates/buzz-agent/src/llm.rs:40-53]() |
| **Agent Configuration** | `Config` | [crates/buzz-agent/src/config.rs:220-220]() |
| **Permission Mode** | `PermissionMode` | [crates/buzz-acp/src/config.rs:126-148]() |

Sources: [crates/buzz-acp/src/acp.rs:24-34](), [crates/buzz-acp/src/pool.rs:6-18](), [crates/buzz-acp/src/queue.rs:47-47](), [desktop/src-tauri/src/managed_agents/runtime.rs:7-13](), [crates/buzz-agent/src/llm.rs:40-53](), [crates/buzz-agent/src/config.rs:220-220](), [crates/buzz-acp/src/config.rs:126-148]()

### Process Lifecycle State Machine
```mermaid
stateDiagram-v2
    state "buzz-acp Harness" as Harness
    state "buzz-agent LLM Runner" as Runner

    [*] --> Harness : "Desktop spawns buzz-acp"
    Harness --> AcpClientSpawn : "buzz_acp::acp::AcpClient::spawn()"
    AcpClientSpawn --> Runner : "buzz-agent process"
    Runner --> AcpClientInitialize : "buzz_acp::acp::AcpClient::initialize()"
    AcpClientInitialize --> Harness : "Initialized"

    Harness --> SessionNew : "buzz_acp::acp::AcpClient::session_new()"
    SessionNew --> Runner : "Session created"
    Runner --> SessionPrompt : "buzz_acp::acp::AcpClient::session_prompt_with_idle_timeout()"
    SessionPrompt --> Runner : "buzz_agent::llm::Llm::complete()"

    Runner --> StopReason : "buzz_acp::acp::StopReason"
    StopReason --> Harness : "EndTurn / Cancelled"

    Harness --> PublishPresence : "buzz_acp::publish_presence()"
    PublishPresence --> [*] : "online/away/offline"

    Harness --> [*] : "buzz-acp exits"
    Runner --> [*] : "buzz-agent exits"
```
Sources: [crates/buzz-acp/src/lib.rs:88-119](), [crates/buzz-acp/src/pool.rs:5-18](), [desktop/src-tauri/src/managed_agents/runtime.rs:70-75](), [crates/buzz-acp/src/acp.rs:148-171](), [crates/buzz-agent/src/llm.rs:87-94]()

---

