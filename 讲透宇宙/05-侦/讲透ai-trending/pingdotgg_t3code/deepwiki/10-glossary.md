<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts](apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts](apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.ts](apps/server/src/orchestration-v2/Orchestrator.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.test.ts](apps/server/src/orchestration-v2/ProjectionStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.ts](apps/server/src/orchestration-v2/ProjectionStore.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts)
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.test.ts](apps/server/src/orchestration-v2/ThreadManagementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.ts](apps/server/src/orchestration-v2/ThreadManagementService.ts)
- [apps/server/src/orchestration-v2/ThreadStop.test.ts](apps/server/src/orchestration-v2/ThreadStop.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.test.ts](apps/server/src/orchestration-v2/pullRequestWatch.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.ts](apps/server/src/orchestration-v2/pullRequestWatch.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts](apps/server/src/orchestration-v2/runtimeLayer.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.test.ts](apps/server/src/orchestration-v2/threadHistoryPaging.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.ts](apps/server/src/orchestration-v2/threadHistoryPaging.ts)
- [apps/server/src/persistence/Migrations.ts](apps/server/src/persistence/Migrations.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.test.ts](apps/server/src/persistence/reconcileV2PreviewMigration.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.test.ts](packages/client-runtime/src/state/threadHistoryMerge.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.ts](packages/client-runtime/src/state/threadHistoryMerge.ts)
- [packages/contracts/src/orchestrationV2.ts](packages/contracts/src/orchestrationV2.ts)
- [packages/contracts/src/threadPullRequest.ts](packages/contracts/src/threadPullRequest.ts)

</details>



This page provides definitions and technical context for codebase-specific terminology used throughout T3Code. It serves as a high-level onboarding bridge between conceptual jargon and specific implementation entities in the codebase.

As a parent page, this overview outlines core concepts across orchestration and client tooling. For deep technical implementation details, see the child glossary pages:
- [Glossary: Orchestration & Provider Runtime](#10.1) — Core server-side/domain terms such as project, thread, turn, command/event/read model, reactors, provider runtime, and checkpoints.
- [Glossary: Clients, Remote Access, and Tooling](#10.2) — Client- and infrastructure-facing terms including `environmentId`, RPC sessions, worktree mode, stacked git actions, terminal rendering, relay linking, Clerk auth, desktop IPC, release channels, and tooling rules.

---

## Orchestration & Session Terms

The orchestration layer manages the lifecycle of AI-powered coding interactions, from user command input through provider execution, workspace state updates, and durable event-sourced persistence.

### Key Concepts
- **Project**: A logical workspace record rooted at a directory, representing the local code repository or environment workspace, managed via orchestration services [apps/server/src/orchestration-v2/Orchestrator.ts:24-70]().
- **Thread**: A conversational context and durable history of interactions for a project, tracking commands and events [apps/server/src/orchestration-v2/Orchestrator.ts:38-56]().
- **Turn**: One user-to-agent interaction cycle including the AI model's response and subsequent internal follow-ups.

### Event Sourcing Components
- **Decider & Command Processing**: Functions and policies that validate incoming commands (`OrchestrationV2Command`) against current state and emit domain events [apps/server/src/orchestration-v2/Orchestrator.ts:32-46]().
- **Reactors**: Services that react to events or provider runtime actions to perform side effects such as state reconciliation, watch loops, or pull request tracking [apps/server/src/orchestration-v2/ProjectionStore.ts:114-124]().

For complete definitions, workflow descriptions, and type references, see the details in [Glossary: Orchestration & Provider Runtime](#10.1).

Diagram: Orchestration Entity Mapping
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        Turn[""A Turn""]
        State[""The State Read Model""]
        ProviderExec[""AI Provider Execution""]
    end

    subgraph "Code-Entity-Space"
        TurnId["TurnItemId"]
        ProjectionStoreV2["ProjectionStoreV2"]
        OrchestratorV2["OrchestratorV2"]
        ThreadPullRequestLink["ThreadPullRequestLink"]
    end

    Turn -->|Identified-by| TurnId
    Turn -->|Managed-by| ProjectionStoreV2
    State -->|Managed-by| OrchestratorV2
    ProviderExec -->|Linked-via| ThreadPullRequestLink
```
Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:24-70](),  
[apps/server/src/orchestration-v2/ProjectionStore.ts:114-124]()

Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:24-70](),  
[apps/server/src/orchestration-v2/ProjectionStore.ts:114-124]()

---

## Clients, Remote Access, and Tooling

This section outlines key terminology around how end-users and clients (web, desktop, mobile) interact with the T3Code backend, including the remote-access and infrastructure concepts.

### Key Concepts

- **environmentId**: A unique string ID that scopes a backend server instance environment, including machine state and auth boundaries [packages/contracts/src/orchestrationV2.ts:137-140]().
- **Relay Linking**: The mechanism for connecting remote clients to managed environments through cloud relay infrastructure, enabling tunnels and secure remote access [packages/contracts/src/orchestrationV2.ts:116-121]().
- **Worktree Mode**: An isolated Git working tree per thread for safe editing without polluting the user’s main repository checkout [apps/server/src/orchestration-v2/Orchestrator.ts:12-15]().
- **Stacked Git Actions**: Server-side coordination of multiple git-related operations bundled into atomic workflows and viewable via integration layers [apps/server/src/orchestration-v2/ThreadManagementService.ts:138-164]().
- **Terminal & Ghostty**: Terminal sessions managed by terminal managers and rendered using native renderer integrations.

For a full breakdown of client-side and tooling-specific terminology, including Clerk auth, IPC bridging, preview automation, and packaging, see [Glossary: Clients, Remote Access, and Tooling](#10.2).

Diagram: Git & Client Entity Mapping
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        WorktreeMode[""Worktree Isolation Mode""]
        RpcRouting[""WebSocket RPC Routing""]
        TerminalMgmt[""Terminal Management""]
    end

    subgraph "Code-Entity-Space"
        ThreadShell["OrchestrationV2ThreadShell"]
        ThreadManagementService["ThreadManagementService"]
        AgentAwarenessRelay["AgentAwarenessRelay"]
    end

    WorktreeMode -->|Type| ThreadShell
    RpcRouting -->|Schema| ThreadManagementService
    TerminalMgmt -->|Summary| AgentAwarenessRelay
```
Sources:  
[packages/contracts/src/orchestrationV2.ts:116-140](),  
[apps/server/src/orchestration-v2/ThreadManagementService.ts:138-164]()

Sources:  
[packages/contracts/src/orchestrationV2.ts:116-140](),  
[apps/server/src/orchestration-v2/ThreadManagementService.ts:138-164]()

---

## Quick Reference Table

| Term               | Definition                                                                                           | Code Pointer                                    |
|--------------------|--------------------------------------------------------------------------------------------------|------------------------------------------------|
| **Effect**         | Functional programming runtime managing dependencies, concurrency, and typed errors in T3Code.     | [apps/server/src/orchestration-v2/Orchestrator.ts:93-105]() |
| **vp**             | Abbreviation for `vite-plus`, the build and dev task orchestration CLI tool used in T3Code.       | [apps/server/src/orchestration-v2/runtimeLayer.test.ts:7-10]() |
| **Provider**       | An AI model adapter/driver managed by T3Code for AI interaction.                                 | [apps/server/src/orchestration-v2/runtimeLayer.test.ts:139-146]() |
| **MCP**            | Model Context Protocol, used by AI agents for tool integration and preview automation.              | [packages/contracts/src/orchestrationV2.ts:96-98]() |
| **Ghostty**        | Terminal rendering engine integrated into T3Code’s terminal UI for fast, interactive consoles.    | [apps/server/src/orchestration-v2/runtimeLayer.test.ts:97-99]() |

Sources:  
[apps/server/src/orchestration-v2/Orchestrator.ts:93-105](),  
[apps/server/src/orchestration-v2/runtimeLayer.test.ts:7-146](),  
[packages/contracts/src/orchestrationV2.ts:96-98]()

---

This overview page establishes the foundational vocabulary for navigating the T3Code system. For full technical detail including type definitions, function pointers, and runtime behaviors, please see the child pages listed at the start.

---

