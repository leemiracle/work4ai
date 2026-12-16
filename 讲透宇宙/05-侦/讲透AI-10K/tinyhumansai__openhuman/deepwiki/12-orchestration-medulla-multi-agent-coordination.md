<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 12 Orchestration, Medulla & Multi-agent Coordination · fetched 2026-11-19 -->

# Orchestration, Medulla & Multi-agent Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openhuman-app/src/lib.rs](crates/openhuman-app/src/lib.rs)
- [crates/openhuman-app/src/main.rs](crates/openhuman-app/src/main.rs)
- [crates/openhuman-core/src/agent/README.md](crates/openhuman-core/src/agent/README.md)
- [crates/openhuman-core/src/agent/harness/session/runtime/accessors.rs](crates/openhuman-core/src/agent/harness/session/runtime/accessors.rs)
- [crates/openhuman-core/src/agent/harness/subagent_runner/ops/graph/dispatch.rs](crates/openhuman-core/src/agent/harness/subagent_runner/ops/graph/dispatch.rs)
- [crates/openhuman-core/src/agent/harness_init/mod.rs](crates/openhuman-core/src/agent/harness_init/mod.rs)
- [crates/openhuman-core/src/agent/harness_init/ops.rs](crates/openhuman-core/src/agent/harness_init/ops.rs)
- [crates/openhuman-core/src/agent/harness_init/registry.rs](crates/openhuman-core/src/agent/harness_init/registry.rs)
- [crates/openhuman-core/src/config/schema/load/env_overlay/search.rs](crates/openhuman-core/src/config/schema/load/env_overlay/search.rs)
- [crates/openhuman-core/src/core/jsonrpc.rs](crates/openhuman-core/src/core/jsonrpc.rs)
- [crates/openhuman-core/src/core/runtime/builder.rs](crates/openhuman-core/src/core/runtime/builder.rs)
- [crates/openhuman-core/src/core/runtime/context.rs](crates/openhuman-core/src/core/runtime/context.rs)
- [crates/openhuman-core/src/inference/provider/factory/chat_model.rs](crates/openhuman-core/src/inference/provider/factory/chat_model.rs)
- [crates/openhuman-core/src/inference/provider/factory/cloud_slug.rs](crates/openhuman-core/src/inference/provider/factory/cloud_slug.rs)
- [crates/openhuman-core/src/inference/provider/factory/local_runtime.rs](crates/openhuman-core/src/inference/provider/factory/local_runtime.rs)
- [crates/openhuman-core/src/inference/provider/factory/routing.rs](crates/openhuman-core/src/inference/provider/factory/routing.rs)
- [crates/openhuman-core/src/inference/provider/factory/subprocess_providers.rs](crates/openhuman-core/src/inference/provider/factory/subprocess_providers.rs)
- [crates/openhuman-core/src/integrations/client_tests.rs](crates/openhuman-core/src/integrations/client_tests.rs)
- [crates/openhuman-core/src/memory/guard/families/retrieval_and_profile.rs](crates/openhuman-core/src/memory/guard/families/retrieval_and_profile.rs)
- [crates/openhuman-core/src/memory/guard/families/typed_ingest_and_answer.rs](crates/openhuman-core/src/memory/guard/families/typed_ingest_and_answer.rs)
- [crates/openhuman-core/src/memory/guard/test_support/retrieval_and_ingest_impls.rs](crates/openhuman-core/src/memory/guard/test_support/retrieval_and_ingest_impls.rs)
- [crates/openhuman-core/src/memory/prefilter_and_checksum_tests.rs](crates/openhuman-core/src/memory/prefilter_and_checksum_tests.rs)
- [crates/openhuman-core/src/memory/safety_tests.rs](crates/openhuman-core/src/memory/safety_tests.rs)
- [crates/openhuman-core/src/memory/sanitize_and_pii_id_tests.rs](crates/openhuman-core/src/memory/sanitize_and_pii_id_tests.rs)
- [crates/openhuman-core/src/memory/tree/tree/rpc_ingest_and_chunk_tests.rs](crates/openhuman-core/src/memory/tree/tree/rpc_ingest_and_chunk_tests.rs)
- [crates/openhuman-core/src/memory/tree/tree/rpc_pipeline_status_tests.rs](crates/openhuman-core/src/memory/tree/tree/rpc_pipeline_status_tests.rs)
- [crates/openhuman-core/src/modules/memory/goals_tools_sources.rs](crates/openhuman-core/src/modules/memory/goals_tools_sources.rs)
- [crates/openhuman-core/src/modules/memory_capability_and_dispatch_tests.rs](crates/openhuman-core/src/modules/memory_capability_and_dispatch_tests.rs)
- [crates/openhuman-core/src/modules/memory_tests.rs](crates/openhuman-core/src/modules/memory_tests.rs)
- [crates/openhuman-core/src/platform/socket/ws_loop/connect.rs](crates/openhuman-core/src/platform/socket/ws_loop/connect.rs)
- [crates/openhuman-core/src/platform/socket/ws_loop/dispatch.rs](crates/openhuman-core/src/platform/socket/ws_loop/dispatch.rs)
- [crates/openhuman-core/src/platform/socket/ws_loop/reconnect.rs](crates/openhuman-core/src/platform/socket/ws_loop/reconnect.rs)
- [crates/openhuman-core/src/skills/catalog/mod.rs](crates/openhuman-core/src/skills/catalog/mod.rs)
- [crates/openhuman-core/src/skills/catalog/stub.rs](crates/openhuman-core/src/skills/catalog/stub.rs)
- [crates/openhuman-core/src/threads/turn_state/mirror/state.rs](crates/openhuman-core/src/threads/turn_state/mirror/state.rs)
- [crates/openhuman-embed/README.md](crates/openhuman-embed/README.md)
- [crates/openhuman-embed/src/harness/error.rs](crates/openhuman-embed/src/harness/error.rs)
- [crates/openhuman-embed/src/harness/mod.rs](crates/openhuman-embed/src/harness/mod.rs)
- [crates/openhuman-embed/tests/harness_embed.rs](crates/openhuman-embed/tests/harness_embed.rs)

</details>



This page provides a high-level overview of OpenHuman's orchestration and multi-agent coordination layer, which manages interactions that go beyond a single agent harness. It covers the Medulla architecture with its client/worker model, peer agent pairing mechanisms, the hosted and hosting surfaces enabling agent teamwork, and the orchestration user interface components.

These components collectively enable scalable multi-agent workflows, secure and private peer messaging, distributed agent control, and a centralized orchestration UI for managing agent teams and sessions.

Technical detail for each sub-topic is split into focused child pages linked below.

---

## Medulla Client & Worker Architecture

Medulla is the orchestration backbone that mediates coordination between hosted agents, workers that perform tasks, and the UI client surfaces that manage and observe them.

- **Medulla Client:** Runs within the host UI (e.g., desktop or web frontend) and communicates with the backend Medulla service using HTTP and Server-Sent Events (SSE). It uses the crates/openhuman-core/src/medulla crate with key types like `WorkerContract` and `VerificationEvidence` for protocol-level interactions.

- **Medulla Worker:** A backend component that connects to the Medulla server over Socket.IO, receiving work assignments and reporting results back. The worker manages sub-agent runs, enforces feature gating, and handles events and operations such as chat messages and resolution commands.

The opposite-direction Socket.IO worker functionality lives under `platform/socket/medulla`, enabling real-time bidirectional communication for robust orchestration.

This split enables scaling work across multiple machines or processes while the client maintains a responsive user experience.

For a comprehensive technical deep dive, see [Medulla Client & Worker](#12.1).

### Medulla Client to Backend Communication Flow

```mermaid
graph LR
    UI_Client["Medulla Client (HTTP + SSE)"]
    Medulla_Backend["Medulla Orchestration Backend (Socket.IO)"]
    Worker_Node["Medulla Worker (platform/socket/medulla)"]

    UI_Client -- "HTTP Requests, SSE Stream" --> Medulla_Backend
    Medulla_Backend -- "Distribute Tasks" --> Worker_Node
    Worker_Node -- "Task Results / Status" --> Medulla_Backend
    Medulla_Backend -- "Events and Data Updates" --> UI_Client
```

Sources:  
- [crates/openhuman-core/src/medulla:1-100]()  
- [crates/openhuman-core/src/platform/socket/medulla]()

---

## Agent Coordination, Peer Pairing & Team Surfaces

OpenHuman supports multiple agents collaborating and interacting in teams. This involves mechanisms for:

- **Agent Orchestration Store:** Maintains state, peer-to-peer messages, and coordination data in a persistent store.

- **Peer Agent Pairing:** Uses secure end-to-end encrypted channels (based on the Signal protocol) to create trusted peer connections between OpenHuman instances, enabling synchronized teamwork while preserving privacy.

- **Hosted and Hosting Surfaces:** Facilities where agents can be "hosted" (running with context/state) or serve as the "hosting" environment managing hosted agents, enabling dynamic delegation and control.

- **Routing & Run Steering:** Parallel fan-out of tasks and running-subagent steering allow flexible delegation and control of agent workloads through the orchestration store.

- **Team UI Components:** React components such as `AgentsLibraryPanel`, `TeamHeader`, and `TeamActivityRail` provide a rich user interface for managing agent teams, peer connections, and collaborative workflows.

Together these systems provide a scalable multi-agent architecture with strong privacy and user control guarantees.

For full implementation details and usage patterns, see [Agent Coordination, Peer Pairing & Team Surfaces](#12.2).

### Multi-agent Coordination & Peer Messaging Architecture

```mermaid
graph TB
    subgraph OrchestrationStore["Orchestration Store (agent/orchestration)"]
        StoreDB["SQLite DB"]
        StoreAPI["Orchestration API"]
    end

    subgraph PeerAgents["Peer Agents"]
        Agent1["Agent Instance A"]
        Agent2["Agent Instance B"]
    end

    subgraph SignalProtocol["Signal Protocol Layer"]
        MsgEncrypt["Encrypt / Decrypt Messages"]
    end

    subgraph HostedSurfaces["Hosted & Hosting Surfaces"]
        HostRuntime["Hosting agent runtime"]
        HostedAgent["Hosted Sub-agent"]
    end

    Agent1 -- "Encrypted Peer Message" --> MsgEncrypt
    MsgEncrypt -- "Decrypted Message" --> StoreDB
    Agent2 -- "Encrypted Peer Message" --> MsgEncrypt
    MsgEncrypt -- "Decrypted Message" --> StoreDB

    StoreDB -- "State & Messages" --> StoreAPI
    StoreAPI -- "Update & Query" --> HostedSurfaces
    HostedSurfaces -- "Control & Run" --> Agent1 & Agent2
```

Sources:  
- [agent/orchestration/store.rs]()  
- [agent/orchestration/pairing.rs]()  
- [app/src/components/team/AgentsLibraryPanel.tsx]()  
- [app/src/components/team/TeamHeader.tsx]()  
- [app/src/components/team/TeamActivityRail.tsx]()

---

## Orchestration UI & User Experience

The orchestration UI surfaces provide rich interfaces within the desktop and web frontends for managing agents and their teams:

- **Team Dashboard:** Displays live activity and status of agent teams, ongoing workflows, and peer connections.

- **Agent Library:** Lets users browse, instantiate, and configure available agents and sub-agents.

- **Activity Rails:** Show historical and live agent actions, messages, and events for situational awareness and audit.

The UI integrates deeply with the orchestration client and backend RPC controllers to offer real-time updates and control over multi-agent behaviors and sessions.

This visual control surface simplifies collaborative AI workflows and operator monitoring of long-running or distributed agent operations.

For UI architecture specifics, see [Agent Coordination, Peer Pairing & Team Surfaces](#12.2).

---

## How These Pieces Fit Together

```mermaid
graph LR
    UserUI["Orchestration UI (React Components)"]
    MedullaClient["Medulla Client (crates/openhuman-core/src/medulla)"]
    MedullaBackend["Medulla Worker / Backend (platform/socket/medulla)"]
    AgentHarness["Agent Harness (agent/harness)"]
    OrchestrationStore["Orchestration Store (agent/orchestration)"]
    PeerPairing["Peer Pairing & Messaging (agent/orchestration/pairing.rs)"]

    UserUI -- "RPC & SSE" --> MedullaClient
    MedullaClient -- "Task Assignments & Events" --> MedullaBackend
    MedullaBackend -- "Sub-agent Runs" --> AgentHarness
    AgentHarness -- "Session State" --> OrchestrationStore
    OrchestrationStore -- "Peer Messages & State" --> PeerPairing
    PeerPairing -- "Encrypted Messaging" --> OrchestrationStore

    UserUI -- "Team & Agent Management" --> OrchestrationStore

    style UserUI fill:none,stroke-width:0
    style MedullaClient fill:none,stroke-width:0
    style MedullaBackend fill:none,stroke-width:0
    style AgentHarness fill:none,stroke-width:0
    style OrchestrationStore fill:none,stroke-width:0
    style PeerPairing fill:none,stroke-width:0
```

This diagram shows the high-level multi-agent orchestration flow, linking user-facing UI components, the Medulla client and worker processes, core agent harness execution, persistent orchestration state storage, and peer-to-peer signaling.

---

## Related Documentation

This page serves as a parent overview in the OpenHuman documentation hierarchy.

- For details on Medulla's HTTP/SSE client, Socket.IO worker, and related schemas/features, see [Medulla Client & Worker](#12.1).

- For deep dives into peer pairing, multi-agent routing, team UI surfaces, and hosting primitives, see [Agent Coordination, Peer Pairing & Team Surfaces](#12.2).

---

# Summary

Orchestration in OpenHuman extends agent coordination beyond a single runtime instance. The Medulla subsystem drives client-worker task distribution with secure event streams. Agent coordination and peer pairing enable collaborative agent teams connected by encrypted channels and a shared state store.

The hosted and hosting surfaces provide flexible control over agent lifecycles and distributed workloads. Finally, the orchestration UI surfaces empower users to monitor, manage, and interact with teams easily.

This modular architecture supports extensible, private, and scalable multi-agent AI workflows.

---

Sources:  
- [crates/openhuman-core/src/medulla:1-150]()  
- [crates/openhuman-core/src/platform/socket/medulla]()  
- [crates/openhuman-core/src/agent/orchestration/store.rs]()  
- [crates/openhuman-core/src/agent/orchestration/pairing.rs]()  
- [app/src/components/team/AgentsLibraryPanel.tsx]()  
- [app/src/components/team/TeamHeader.tsx]()  
- [app/src/components/team/TeamActivityRail.tsx]()

---

