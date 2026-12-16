<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · extra page Turn Execution, Recovery & Reactors · fetched 2026-11-19 -->

# Turn Execution, Recovery & Reactors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/threads/useStartSideChat.ts](apps/mobile/src/features/threads/useStartSideChat.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.testkit.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.testkit.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts)
- [apps/server/src/orchestration-v2/Adapters/ClaudeAgentSdkQueryRunner.test.ts](apps/server/src/orchestration-v2/Adapters/ClaudeAgentSdkQueryRunner.test.ts)
- [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/CodexAdapterV2.ts)
- [apps/server/src/orchestration-v2/ClaudeAutomaticDelivery.integration.test.ts](apps/server/src/orchestration-v2/ClaudeAutomaticDelivery.integration.test.ts)
- [apps/server/src/orchestration-v2/ContextHandoffBudget.test.ts](apps/server/src/orchestration-v2/ContextHandoffBudget.test.ts)
- [apps/server/src/orchestration-v2/ContextHandoffDelivery.ts](apps/server/src/orchestration-v2/ContextHandoffDelivery.ts)
- [apps/server/src/orchestration-v2/ContextHandoffService.test.ts](apps/server/src/orchestration-v2/ContextHandoffService.test.ts)
- [apps/server/src/orchestration-v2/ContextHandoffService.ts](apps/server/src/orchestration-v2/ContextHandoffService.ts)
- [apps/server/src/orchestration-v2/EffectOutbox.ts](apps/server/src/orchestration-v2/EffectOutbox.ts)
- [apps/server/src/orchestration-v2/EffectWorker.test.ts](apps/server/src/orchestration-v2/EffectWorker.test.ts)
- [apps/server/src/orchestration-v2/EffectWorker.ts](apps/server/src/orchestration-v2/EffectWorker.ts)
- [apps/server/src/orchestration-v2/EventSink.test.ts](apps/server/src/orchestration-v2/EventSink.test.ts)
- [apps/server/src/orchestration-v2/EventSink.ts](apps/server/src/orchestration-v2/EventSink.ts)
- [apps/server/src/orchestration-v2/FoundationPersistence.test.ts](apps/server/src/orchestration-v2/FoundationPersistence.test.ts)
- [apps/server/src/orchestration-v2/ProjectionRecovery.test.ts](apps/server/src/orchestration-v2/ProjectionRecovery.test.ts)
- [apps/server/src/orchestration-v2/ProjectionSettlement.test.ts](apps/server/src/orchestration-v2/ProjectionSettlement.test.ts)
- [apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.test.ts](apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.test.ts)
- [apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts](apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts)
- [apps/server/src/orchestration-v2/ProviderSessionManager.test.ts](apps/server/src/orchestration-v2/ProviderSessionManager.test.ts)
- [apps/server/src/orchestration-v2/ProviderSessionManager.ts](apps/server/src/orchestration-v2/ProviderSessionManager.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.ts)
- [apps/server/src/orchestration-v2/ProviderTurnStartService.test.ts](apps/server/src/orchestration-v2/ProviderTurnStartService.test.ts)
- [apps/server/src/orchestration-v2/ProviderTurnStartService.ts](apps/server/src/orchestration-v2/ProviderTurnStartService.ts)
- [apps/server/src/orchestration-v2/PullRequestSyncReactor.test.ts](apps/server/src/orchestration-v2/PullRequestSyncReactor.test.ts)
- [apps/server/src/orchestration-v2/PullRequestSyncReactor.ts](apps/server/src/orchestration-v2/PullRequestSyncReactor.ts)
- [apps/server/src/orchestration-v2/RestartContinuation.test.ts](apps/server/src/orchestration-v2/RestartContinuation.test.ts)
- [apps/server/src/orchestration-v2/RestartContinuation.ts](apps/server/src/orchestration-v2/RestartContinuation.ts)
- [apps/server/src/orchestration-v2/RunExecutionService.test.ts](apps/server/src/orchestration-v2/RunExecutionService.test.ts)
- [apps/server/src/orchestration-v2/RunExecutionService.ts](apps/server/src/orchestration-v2/RunExecutionService.ts)
- [apps/server/src/orchestration-v2/SteeringCompletion.integration.test.ts](apps/server/src/orchestration-v2/SteeringCompletion.integration.test.ts)
- [apps/server/src/orchestration-v2/ThreadFork.execution.test.ts](apps/server/src/orchestration-v2/ThreadFork.execution.test.ts)
- [apps/server/src/orchestration-v2/ThreadForkService.test.ts](apps/server/src/orchestration-v2/ThreadForkService.test.ts)
- [apps/server/src/orchestration-v2/ThreadForkService.ts](apps/server/src/orchestration-v2/ThreadForkService.ts)
- [apps/server/src/orchestration-v2/ThreadPullRequestService.test.ts](apps/server/src/orchestration-v2/ThreadPullRequestService.test.ts)
- [apps/server/src/orchestration-v2/ThreadPullRequestService.ts](apps/server/src/orchestration-v2/ThreadPullRequestService.ts)
- [apps/server/src/orchestration-v2/ThreadSettlementService.test.ts](apps/server/src/orchestration-v2/ThreadSettlementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadSettlementService.ts](apps/server/src/orchestration-v2/ThreadSettlementService.ts)
- [apps/server/src/orchestration-v2/TurnItemPositionStore.test.ts](apps/server/src/orchestration-v2/TurnItemPositionStore.test.ts)
- [apps/server/src/orchestration-v2/TurnItemPositionStore.ts](apps/server/src/orchestration-v2/TurnItemPositionStore.ts)
- [apps/server/src/orchestration-v2/noPullRequestRechecks.ts](apps/server/src/orchestration-v2/noPullRequestRechecks.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.ts](apps/server/src/orchestration-v2/runtimeLayer.ts)
- [apps/server/src/orchestration-v2/testkit/ProviderReplayHarness.ts](apps/server/src/orchestration-v2/testkit/ProviderReplayHarness.ts)
- [apps/server/src/orchestration-v2/testkit/ProviderSwitch.integration.test.ts](apps/server/src/orchestration-v2/testkit/ProviderSwitch.integration.test.ts)
- [apps/server/src/orchestration-v2/testkit/ThreadFork.integration.test.ts](apps/server/src/orchestration-v2/testkit/ThreadFork.integration.test.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/claude_background_monitor_wake/output.ts](apps/server/src/orchestration-v2/testkit/fixtures/claude_background_monitor_wake/output.ts)
- [apps/server/src/provider/ClaudeTurnTokenUsage.ts](apps/server/src/provider/ClaudeTurnTokenUsage.ts)
- [apps/server/src/provider/CodexMcpElicitation.test.ts](apps/server/src/provider/CodexMcpElicitation.test.ts)
- [apps/server/src/provider/CodexMcpElicitation.ts](apps/server/src/provider/CodexMcpElicitation.ts)
- [apps/server/src/provider/TurnTokenUsage.test.ts](apps/server/src/provider/TurnTokenUsage.test.ts)
- [apps/server/src/workspace/restoreMissingWorktree.ts](apps/server/src/workspace/restoreMissingWorktree.ts)
- [apps/web/src/components/chat/useSideChat.ts](apps/web/src/components/chat/useSideChat.ts)
- [docs/user/source-control.md](docs/user/source-control.md)
- [packages/effect-codex-app-server/src/replay.ts](packages/effect-codex-app-server/src/replay.ts)
- [packages/provider-core/src/server/ProviderAdapter.ts](packages/provider-core/src/server/ProviderAdapter.ts)
- [packages/provider-core/src/server/failure.test.ts](packages/provider-core/src/server/failure.test.ts)
- [packages/provider-core/src/server/failure.ts](packages/provider-core/src/server/failure.ts)
- [packages/provider-core/src/server/handoffBudget.ts](packages/provider-core/src/server/handoffBudget.ts)

</details>



This page documents the turn execution pipeline, state recovery mechanisms, durable background workers, and background reactors in the V2 orchestration system `[apps/server/src/orchestration-v2/runtimeLayer.ts:1-10]()`. It bridges AI provider runtimes (`ClaudeAdapterV2.ts`, `CodexAdapterV2.ts`) with the event-sourced orchestration engine, detailing how turns are started, finalized, recovered after restarts, and synchronized with external systems like Pull Requests.

---

## Reactor Architecture Pattern & Session Management

The V2 orchestration engine uses layered Effect services to decouple session residency, event ingestion, and command logic. 

### Key Components

- **ProviderSessionManager**: Manages live provider runtime sessions, supporting opening sessions, releasing idle instances, closing on errors or shutdown, and serving thread liveness inquiries `[apps/server/src/orchestration-v2/ProviderSessionManager.ts:65-176]()`.
- **ProviderEventIngestor**: Consumes raw events produced by provider runtimes and normalizes them into domain-specific orchestration events `[apps/server/src/orchestration-v2/ProviderEventIngestor.ts:46-71]()`.
- **Provider Adapters**: Bridge orchestration commands and runtime events to specific AI provider SDKs (`ClaudeAdapterV2.ts`, `CodexAdapterV2.ts`), handling turn execution, streaming completions, and tool activations `[packages/provider-core/src/server/ProviderAdapter.ts:1-100]()`.

### Data Flow Overview

Title: "ProviderIntegrationDataFlow"
```mermaid
graph TB
    subgraph "Event Sources"
        PS_Stream["ProviderSessionEventStream"]
        ODE["OrchestrationDomainEvents"]
    end

    subgraph "ProviderSessionManager"
        PSM_Open["open() Session Runtime"]
        PSM_Get["get() Active Session"]
        PSM_Release["release() / close()"]
    end

    subgraph "ProviderEventIngestor"
        PEI_Norm["ProviderEventNormalizeError"]
        PEI_Pub["ProviderEventPublishError"]
    end

    subgraph "Provider Adapters"
        Claude["ClaudeAdapterV2.ts"]
        Codex["CodexAdapterV2.ts"]
    end

    subgraph "Orchestration Engine"
        Dispatch["dispatch(command)"]
        Store["Event Store & ProjectionStoreV2"]
    end

    PS_Stream --> PEI_Norm
    PEI_Norm --> PEI_Pub
    PEI_Pub --> Store
    
    ODE --> PSM_Get
    PSM_Get --> Claude
    PSM_Get --> Codex
    Claude --> Dispatch
    Codex --> Dispatch
    Dispatch --> Store
```

Sources:  
[apps/server/src/orchestration-v2/ProviderSessionManager.ts:65-176](),  
[apps/server/src/orchestration-v2/ProviderEventIngestor.ts:46-71](),  
[packages/provider-core/src/server/ProviderAdapter.ts:1-100]()

---

## Turn Execution & Initialization

Turn execution is governed by `RunExecutionService` and initialized via `ProviderTurnStartService`.

### Services & Responsibilities

- **ProviderTurnStartServiceV2**: Responsible for starting turns (`start()`) on a given thread and run, handling reservations, workspace leases, checkpoint verification, and capturing start failures (`failStartingRun()`) `[apps/server/src/orchestration-v2/ProviderTurnStartService.ts:148-165]()`.
- **RunExecutionService**: Manages the active run lifecycle, tracking event routing state, inherited background turn items, subagent termination conditions, and assistant streaming filters `[apps/server/src/orchestration-v2/RunExecutionService.ts:62-124]()`.

Sources:  
[apps/server/src/orchestration-v2/ProviderTurnStartService.ts:148-165](),  
[apps/server/src/orchestration-v2/RunExecutionService.ts:62-124]()

---

## Durable Side Effects: EffectWorker & EffectOutbox

Background operations and side effects that must survive server restarts are processed through a transactional outbox pattern.

### Components

- **EffectOutbox**: Queues side effect descriptions and persistence tasks within the SQLite storage layer before execution.
- **EffectWorker**: Polls the outbox and executes pending effect streams concurrently with retry policies, ensuring reliable delivery of asynchronous tasks such as webhook dispatches and telemetry uploads `[apps/server/src/orchestration-v2/EffectWorker.ts:1-50]()`.

Sources:  
[apps/server/src/orchestration-v2/EffectWorker.ts:1-50](),  
[apps/server/src/orchestration-v2/EffectOutbox.ts:1-50]()

---

## Restart Continuation & Runtime Recovery

When the server restarts or sessions drop unexpectedly, ongoing provider turns need recovery or continuation.

### Recovery Mechanics

- **RestartContinuation**: Evaluates whether interrupted runs can resume using cached notes, provider state, and draft states, generating restart continuation tasks `[apps/server/src/orchestration-v2/RestartContinuation.ts:1-50]()`.
- **ProviderRuntimeRecoveryService**: Sweeps orphaned or active provider sessions upon startup, reattaching to live provider processes or marking runs as interrupted/failed if recovery fails `[apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts:1-50]()`.

Sources:  
[apps/server/src/orchestration-v2/RestartContinuation.ts:1-50](),  
[apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts:1-50]()

---

## Run Finalization & Thread Settlement

Once a run concludes or hits a terminal status, finalization and settlement pipelines clean up resources and update projections.

### Services

- **RunFinalizationService**: Handles post-run cleanup, unsetting active run locks, evaluating checkpoint differentials, and publishing completion events `[apps/server/src/orchestration-v2/RunFinalizationService.ts:1-50]()`.
- **ThreadSettlementService**: Monitors thread states, background tasks, and pull request outcomes to determine automatic thread settlement, liveness status, and archiving/snoozing conditions `[apps/server/src/orchestration-v2/ThreadSettlementService.ts:146-160]()`.

Sources:  
[apps/server/src/orchestration-v2/RunFinalizationService.ts:1-50](),  
[apps/server/src/orchestration-v2/ThreadSettlementService.ts:146-160]()

---

## Pull Request Watch & Sync Reactors

Integration with external Version Control Systems (GitHub, GitLab, Forgejo, etc.) is managed by specialized reactive services.

### Components

- **PullRequestWatchReactor**: Periodically sweeps watched pull requests linked to orchestration threads to detect state transitions, review comments, and check runs.
- **PullRequestSyncReactor**: Synchronizes local branch changes, commit stacks, and PR statuses with the remote code host via `ThreadPullRequestService` `[apps/server/src/orchestration-v2/PullRequestSyncReactor.ts:1-50]()`.

Sources:  
[apps/server/src/orchestration-v2/ThreadPullRequestService.ts:1-50](),  
[apps/server/src/orchestration-v2/PullRequestSyncReactor.ts:1-50]()

---

## Context Handoff & Thread Forking

To allow seamless transitions and parent-child agent workflows, the engine supports rich context propagation.

### Mechanisms

- **ContextHandoffService**: Prepares and packages conversation history, token budgets, and attachment allowances when spawning subagents or handing off context between threads `[apps/server/src/orchestration-v2/ContextHandoffService.ts:1-50]()`.
- **ThreadForkService**: Forks existing threads into new branches or execution nodes, copying necessary projections while maintaining isolated checkpoints `[apps/server/src/orchestration-v2/ThreadForkService.ts:1-50]()`.

Sources:  
[apps/server/src/orchestration-v2/ContextHandoffService.ts:1-50](),  
[apps/server/src/orchestration-v2/ThreadForkService.ts:1-50]()

---

## Code Entity Mapping

The following diagrams map high-level execution and reactor concepts directly to code entities.

### Turn Execution & Recovery Mapping

Title: "TurnExecutionAndRecoveryMapping"
```mermaid
graph LR
    subgraph "Orchestration V2 Services"
        RTS["ProviderTurnStartServiceV2<br/>[apps/server/src/orchestration-v2/ProviderTurnStartService.ts]"]
        RES["RunExecutionService<br/>[apps/server/src/orchestration-v2/RunExecutionService.ts]"]
        RFS["RunFinalizationService<br/>[apps/server/src/orchestration-v2/RunFinalizationService.ts]"]
        PRS["ProviderRuntimeRecoveryService<br/>[apps/server/src/orchestration-v2/ProviderRuntimeRecoveryService.ts]"]
    end

    subgraph "Background & Reactors"
        EW["EffectWorker<br/>[apps/server/src/orchestration-v2/EffectWorker.ts]"]
        EO["EffectOutbox<br/>[apps/server/src/orchestration-v2/EffectOutbox.ts]"]
        TSS["ThreadSettlementService<br/>[apps/server/src/orchestration-v2/ThreadSettlementService.ts]"]
        PRSNC["PullRequestSyncReactor<br/>[apps/server/src/orchestration-v2/PullRequestSyncReactor.ts]"]
    end

    RTS --> RES
    RES --> RFS
    PRS --> RTS
    EO --> EW
    RFS --> TSS
    TSS --> PRSNC
```

Sources:  
[apps/server/src/orchestration-v2/ProviderTurnStartService.ts:148-165](),  
[apps/server/src/orchestration-v2/RunExecutionService.ts:62-124](),  
[apps/server/src/orchestration-v2/EffectWorker.ts:1-50](),  
[apps/server/src/orchestration-v2/ThreadSettlementService.ts:146-160]()

### Session Management & Handoff Sequence

Title: "SessionManagementAndHandoffSequence"
```mermaid
sequenceDiagram
    participant RTS as ProviderTurnStartServiceV2
    participant PSM as ProviderSessionManager
    participant AD as ClaudeAdapterV2
    participant CHS as ContextHandoffService
    participant TFS as ThreadForkService

    RTS->>PSM: get() or open() session
    PSM->>AD: Start turn / execute stream
    AD-->>RTS: Stream runtime events
    CHS->>RTS: Deliver context handoff budget
    TFS->>PSM: Fork thread session
```

Sources:  
[apps/server/src/orchestration-v2/ProviderTurnStartService.ts:148-165](),  
[apps/server/src/orchestration-v2/ProviderSessionManager.ts:65-176](),  
[apps/server/src/orchestration-v2/ContextHandoffService.ts:1-50](),  
[apps/server/src/orchestration-v2/ThreadForkService.ts:1-50]()

---

