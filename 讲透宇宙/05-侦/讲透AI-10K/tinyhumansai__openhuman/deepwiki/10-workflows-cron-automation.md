<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 10 Workflows, Cron & Automation · fetched 2026-11-19 -->

# Workflows, Cron & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/flows/WorkflowCopilotPanel.test.tsx](app/src/components/flows/WorkflowCopilotPanel.test.tsx)
- [app/src/components/flows/WorkflowCopilotPanel.tsx](app/src/components/flows/WorkflowCopilotPanel.tsx)
- [app/src/hooks/useWorkflowBuilderChat.test.ts](app/src/hooks/useWorkflowBuilderChat.test.ts)
- [app/src/hooks/useWorkflowBuilderChat.ts](app/src/hooks/useWorkflowBuilderChat.ts)
- [app/src/pages/FlowCanvasPage.tsx](app/src/pages/FlowCanvasPage.tsx)
- [app/src/pages/__tests__/FlowCanvasPage.test.tsx](app/src/pages/__tests__/FlowCanvasPage.test.tsx)
- [crates/openhuman-core/src/channels/controllers/README.md](crates/openhuman-core/src/channels/controllers/README.md)
- [crates/openhuman-core/src/channels/tests/mod.rs](crates/openhuman-core/src/channels/tests/mod.rs)
- [crates/openhuman-core/src/config/ops/README.md](crates/openhuman-core/src/config/ops/README.md)
- [crates/openhuman-core/src/config/schema/modules.rs](crates/openhuman-core/src/config/schema/modules.rs)
- [crates/openhuman-core/src/cron/README.md](crates/openhuman-core/src/cron/README.md)
- [crates/openhuman-core/src/inference/local/mod.rs](crates/openhuman-core/src/inference/local/mod.rs)
- [crates/openhuman-core/src/integrations/task_sources/README.md](crates/openhuman-core/src/integrations/task_sources/README.md)
- [crates/openhuman-core/src/mcp/audit/README.md](crates/openhuman-core/src/mcp/audit/README.md)
- [crates/openhuman-core/src/mcp/server/README.md](crates/openhuman-core/src/mcp/server/README.md)
- [crates/openhuman-core/src/memory/agent/README.md](crates/openhuman-core/src/memory/agent/README.md)
- [crates/openhuman-core/src/memory/conversations/README.md](crates/openhuman-core/src/memory/conversations/README.md)
- [crates/openhuman-core/src/memory/read_rpc/README.md](crates/openhuman-core/src/memory/read_rpc/README.md)
- [crates/openhuman-core/src/memory/read_rpc/mod.rs](crates/openhuman-core/src/memory/read_rpc/mod.rs)
- [crates/openhuman-core/src/modules/README.md](crates/openhuman-core/src/modules/README.md)
- [crates/openhuman-core/src/platform/service/README.md](crates/openhuman-core/src/platform/service/README.md)
- [crates/openhuman-core/src/runtime/client/mod.rs](crates/openhuman-core/src/runtime/client/mod.rs)
- [crates/openhuman-core/src/runtime/javascript/README.md](crates/openhuman-core/src/runtime/javascript/README.md)
- [crates/openhuman-core/src/runtime/node/README.md](crates/openhuman-core/src/runtime/node/README.md)
- [crates/openhuman-core/src/security/policy/README.md](crates/openhuman-core/src/security/policy/README.md)
- [crates/openhuman-core/src/security/policy/mod.rs](crates/openhuman-core/src/security/policy/mod.rs)
- [crates/openhuman-core/src/web3/README.md](crates/openhuman-core/src/web3/README.md)
- [crates/openhuman-core/src/web3/wallet/README.md](crates/openhuman-core/src/web3/wallet/README.md)
- [crates/openhuman-core/src/web_chat/schemas.rs](crates/openhuman-core/src/web_chat/schemas.rs)
- [crates/openhuman-core/src/web_chat/session.rs](crates/openhuman-core/src/web_chat/session.rs)
- [tests/README.md](tests/README.md)

</details>



OpenHuman's automation layer integrates complex workflow orchestration, scheduled background tasks, and webhook event handling. This system enables agents and tools to execute multi-step automations triggered by natural language commands, timers, or external events, all while respecting security policies and user consent.

This page provides a high-level overview of the automation components:

- The **tinyflows Workflow Engine**: graph execution, capability adapters, autonomy gating.
- The **Flow Canvas UI and Copilot**: natural language workflow authoring and run inspection.
- **Webhooks, Cron scheduling, and background loops**: external event ingress, recurring jobs, and autonomous agent reflection.

For detailed technical information, see the linked child pages.

---

## Workflow Engine (tinyflows)

At the core of OpenHuman's automation is the **tinyflows** engine, which executes workflows modeled as directed graphs (`WorkflowGraph`) with nodes representing triggers, agents, tools, or control flow, and edges representing the flow of execution.

Key features:

- **Graph Model**: Enables complex logic with branching, state, and retries, rather than linear scripts. The graph's schema versioning and migration are supported in `flows/ops.rs`.

- **Capability Adapters**: The `tinyflows::caps` module maps generic flow nodes to real capabilities such as LLM agents, shell commands, or Composio connectors. It enforces autonomy policies by gating nodes against the user's `[autonomy]` tier, rejecting execution if disallowed to ensure security.

- **Workflow Builder Agent**: A specialized `workflow_builder` agent helps author and revise workflows via natural language. It operates in a "propose-only" mode, never executing until the user saves and enables the flow. This agent also maintains revision history and validation of drafts.

This engine and its supporting schemas, operations, and agent are located in the `crates/openhuman-core/src/flows/` directory and related paths.

For comprehensive details on the graph model, schemas, querying, and builder agent implementation, see the child page [Workflow Engine (tinyflows) & Schemas](#10.1).

---

## Flow Canvas, Copilot & Run Inspection UI

Users interact with workflows visually through the **Flow Canvas**, a React-based UI that renders and edits workflow graphs. Core features include:

- **EditableFlowCanvas**: Drag-and-drop node placement, configuration, and connection editing. Explicit "Save" commits edits to the persistent store; no autosave to prevent accidental activation of live schedules.

- **WorkflowCopilotPanel**: An AI assistant panel linked to the `workflow_builder` agent. It translates natural language instructions into graph revisions, surfaces proposed changes with diffs, and allows Accept/Reject actions. The copilot uses a dedicated chat thread and shares the same chat runtime as the main conversation UI.

- **Run Inspection**: Sidebar panels that display details on workflow execution runs, errors, and node-level status in real time.

The canvas and copilot tightly integrate with Redux state slices, socket events for live updates, and the server RPC methods (`flows_get`, `flows_update`, `flows_build`). They enable seamless authoring sessions and troubleshooting.

For thorough coverage of the React components, hooks (`useWorkflowBuilderChat`), node types, palette, graph adapters, and run drawers, consult the child page [Flow Canvas, Copilot & Run Inspection UI](#10.2).

---

## Webhooks, Cron & Background Loops

The automation runtime ingests external triggers and schedules periodic jobs via:

### Webhooks

- Webhook requests enter via long-lived socket tunnels.
- The `WebhookRouter` matches requests to registered handlers, invoking agents or skills, or emitting echo responses.
- Webhook registrations form persistent mappings between external URLs and internal workflow targets.
- The webhook tunnels and router reside in the `crates/openhuman-core/src/webhooks/` domain.

### Cron Scheduler

- Consumes user-specified schedules (cron expressions, one-shot timers, human-readable delays).
- Manages persistent job definitions (`CronJob`s) and execution runs (`CronRun`s).
- Supports retries with exponential backoff; failing jobs may be retried or halted gracefully.
- Executes three main job types: Shell commands (sandboxed by `SecurityPolicy`), Agent jobs (runs agent turns), and Flow schedule triggers (fires flow runs).
- Publishes scheduling events on the global event bus for consumption by flow triggers and other subscribers.
- Implemented in `crates/openhuman-core/src/cron/`.

### Background Loops

- The **Subconscious Heartbeat** runs periodic reflection cycles, background awareness, and manages task escalations or autonomous actions.
- Runs alongside cron to maintain continuous agentic intelligence and context updates.

Detailed descriptions and API references for webhook routing, cron jobs, and background loops are available in the child page [Webhooks, Cron & Background Loops](#10.3).

---

## Automation Entity Mapping: Natural Language to Code

This diagram illustrates how OpenHuman's automation concepts map between user-facing natural language ideas and low-level Rust code modules and functions:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Request["Natural Language Workflow Request"]
        NL_FailedRunFix["Failed Run 'Fix with Agent'"]
        NL_WebhookEvent["Webhook Event Trigger"]
    end

    subgraph "Code Entity Space (OpenHuman Core)"
        WorkflowBuilder[workflow_builder (agent)]
        WorkflowGraph["flows::model::WorkflowGraph"]
        FlowOps["flows::ops::{getFlow, updateFlow, runFlowDetached}"]
        CopilotPanel[WorkflowCopilotPanel (React component)]
        CanvasPage[FlowCanvasPage (React component)]
        Caps["tinyflows::caps::{Capabilities, enforce_node_tier_gate}"]
        CronScheduler["cron::scheduler::run"]
        WebhookRouter["webhooks::router::WebhookRouter"]
    end

    NL_Request --> WorkflowBuilder
    NL_FailedRunFix --> CopilotPanel
    WorkflowBuilder --> WorkflowGraph
    WorkflowGraph --> FlowOps
    FlowOps --> Caps
    Caps --> SecurityPolicy["security::SecurityPolicy"]
    NL_WebhookEvent --> WebhookRouter
    WebhookRouter --> FlowOps
    CronScheduler --> FlowOps
    CanvasPage --> FlowOps
    CopilotPanel --> WorkflowBuilder
```

- The **workflow_builder** agent receives natural language instructions and generates/proposes workflow graph updates.
- The **WorkflowGraph** is persisted and executed via `flows::ops`.
- The **tinyflows::caps** adapters provide capability gating based on user policies.
- **CronScheduler** fires scheduled flow runs and agent tasks.
- **WebhookRouter** dispatches incoming webhook calls to appropriate flows or skills.
- The **React UI components** (CanvasPage, CopilotPanel) enable graphical editing and natural language workflow design.

Sources:  
- [app/src/pages/FlowCanvasPage.tsx:1-150]()  
- [app/src/components/flows/WorkflowCopilotPanel.tsx:1-137]()  
- [app/src/hooks/useWorkflowBuilderChat.ts:1-147]()  
- [crates/openhuman-core/src/flows/README.md:1-60]() (implied)  
- [crates/openhuman-core/src/cron/README.md:1-47]()  
- [crates/openhuman-core/src/webhooks/bus.rs:30-100]() (implied)

---

## Summary Table of Automation Components

| Component                      | Description                                           | Code Location                                     | Key Types / Functions                       |
|-------------------------------|-----------------------------------------------------|--------------------------------------------------|---------------------------------------------|
| **Workflow Engine**            | Graph-based multi-step automations with autonomy gating | `crates/openhuman-core/src/flows/`               | `WorkflowGraph`, `flows::ops`, `workflow_builder` agent |
| **Workflow Builder Agent**     | NL to graph authoring, propose-only workflow edits  | `crates/openhuman-core/src/flows/agents/workflow_builder/` | `ReviseWorkflowTool`, `builder_tools.rs`   |
| **Flow Canvas UI**             | Visual graph builder and run inspector               | `app/src/pages/FlowCanvasPage.tsx`, `components/flows/*` | `FlowCanvasPage`, `WorkflowCopilotPanel`   |
| **Webhooks & Router**          | External HTTP event ingress and routing               | `crates/openhuman-core/src/webhooks/`            | `WebhookRouter`, tunnel registration types |
| **Cron Scheduler**             | Persistent jobs and timer-based triggers              | `crates/openhuman-core/src/cron/`                 | `CronJob`, `scheduler::run`, `agent::Agent` invocation |
| **Background Loops**           | Subconscious agent reflection and task management    | Various (cron, subconscious modules)              | `heartbeat` loops, background tasks         |
| **Security & Autonomy Policy** | Enforces execution restrictions for safety            | `crates/openhuman-core/src/security/policy/`     | `SecurityPolicy`, `enforce_node_tier_gate`  |

---

## Related Child Pages

- [Workflow Engine (tinyflows) & Schemas](#10.1) — Detailed design of workflow graph models, the builder agent, schema evolution, storage, and core flow ops.

- [Flow Canvas, Copilot & Run Inspection UI](#10.2) — React components and hooks that power the visual workflow builder, copilot natural language interface, and run exploration.

- [Webhooks, Cron & Background Loops](#10.3) — Persistent job store, cron scheduling, retry policies, webhook tunnels and routing, and the autonomous background worker loops.

---

Sources:  
- [app/src/pages/FlowCanvasPage.tsx:1-150]()  
- [app/src/components/flows/WorkflowCopilotPanel.tsx:1-137]()  
- [app/src/hooks/useWorkflowBuilderChat.ts:1-147]()  
- [crates/openhuman-core/src/cron/README.md:1-47]()  
- [crates/openhuman-core/src/webhooks/bus.rs:30-161]()  
- [crates/openhuman-core/src/flows/ops.rs:1-110]()  
- [crates/openhuman-core/src/tinyflows/caps.rs:1-132]()

---

