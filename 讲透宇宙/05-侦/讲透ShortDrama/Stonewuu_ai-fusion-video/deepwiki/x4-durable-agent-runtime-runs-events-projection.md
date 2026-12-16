<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · extra page Durable Agent Runtime: Runs, Events & Projection · fetched 2026-11-12 -->

# Durable Agent Runtime: Runs, Events & Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/components/dashboard/agent-pipeline/state.ts
- ai-fusion-video-web/components/dashboard/agent-pipeline/types.ts
- ai-fusion-video-web/components/dashboard/notification-panel/history.ts
- ai-fusion-video-web/components/dashboard/notification-panel/timeline.tsx
- ai-fusion-video-web/components/dashboard/shared/tool-call-argument-model.test.ts
- ai-fusion-video-web/components/dashboard/shared/tool-call-argument-model.ts
- ai-fusion-video-web/components/dashboard/shared/tool-call-card.tsx
- ai-fusion-video-web/lib/api/ai-assistant.ts
- ai-fusion-video-web/lib/store/assistant-connection-coordinator.ts
- ai-fusion-video-web/lib/store/assistant-runtime.ts
- ai-fusion-video-web/lib/store/pipeline-timeline.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentUsageSettlementConfiguration.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentConversation.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentEvent.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentMessage.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentModelCallUsage.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentRun.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/enums/ai/AgentModelCallStatus.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/enums/ai/AgentRuntimeErrorCode.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/enums/ai/AgentTerminalOutputType.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentConversationMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentEventMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentMessageMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentModelCallUsageMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/AgentEventRepository.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/AgentModelCallUsageRepository.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/AgentRunRepository.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MybatisAgentModelCallUsageRepository.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentMessageService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventChunkCoalescer.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventEnvelopeSanitizer.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventJournal.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentExecutionHandle.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunMaintenanceScheduler.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunReconciliationService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunReplayService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentScopeEventMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentWaitingStatePort.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AuditLedgerModelUsageSettlementAdapter.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/CancellationCoordinator.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/DefaultRunExecutionSupervisor.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/DurableAgentWaitingStateService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/ModelUsageSettlementPort.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/MySqlAgentEventJournal.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/MySqlRunTerminalCoordinator.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/OwnedExecutionRegistry.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/PlatformSubAgentRunService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/ReplayWakeGate.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/RunLeaseGuard.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/RunTerminalCoordinator.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/AgentEventEnvelope.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/CommittedAgentEvent.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/ModelCallIdentityConflictException.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/NormalizedModelUsage.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/PendingConfirmation.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/PendingExternalExecution.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/ResumeConfirmationCommand.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/ResumeExternalCommand.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/SystemTerminalActor.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/WaitingCheckpoint.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentFencingCancellationIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentJournalTerminalIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentOwnedJournalTakeoverIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentProjectionRecoveryIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentWaitingStateIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/PlatformSubAgentRunServiceIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/AgentMessageServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentConfirmationExpiryCoordinatorTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentEventChunkCoalescerTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentScopeEventMapperTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/RunExecutionSupervisorTests.java

</details>



## Purpose and Scope
This page provides a deep technical dive into the durable execution core of the `ai-fusion-video` (融光) backend. It covers the journaling subsystem (`AgentRun` and `AgentEvent`), database repositories (`MySqlAgentEventRepository`, `AgentRunMapper`, `AgentEventMapper`), chunk coalescing, event sanitization, deterministic message projection (`AgentMessageProjectionService`), run replay (`AgentRunReplayService`), terminal coordination, run leases/fencing, cancellation, reconciliation, maintenance scheduling, waiting-state checkpoints, and model call usage settlement.

---

## 1. Agent Run Journal & Event Repositories
The durable agent runtime relies on an append-only event sourcing pattern stored in MySQL tables (`afv_agent_run` and `afv_agent_event`). 

- `AgentRun` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentRun.java:1-91]() tracks the lifecycle state, owner instance ID, owner epoch, sequence cursors (`next_sequence`, `projected_through_sequence`, `terminal_sequence`), and lease expirations (`lease_until`, `deadline_at`).
- `AgentEvent` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentEvent.java:1-55]() logs individual granular execution steps with sequence numbers, output types, payloads, and asynchronous publication tracking fields (`publish_required`, `publish_status`).
- `MySqlAgentEventRepository` [ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java:33-101]() implements row-lock operations (`FOR UPDATE`) to ensure thread-safe, fence-protected event appends and terminal transitions.
- `AgentRunMapper` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java:16-44]() provides MyBatis queries for locking runs and querying recovery candidates.

```mermaid
graph TD
    ClientReq["Client / Execution Task"] -->|Calls| Repo["MySqlAgentEventRepository"]
    Repo -->|Locks Row FOR UPDATE| RunMapper["AgentRunMapper"]
    RunMapper -->|Reads/Updates| RunTable[(afv_agent_run)]
    Repo -->|Appends Event| EventMapper["AgentEventMapper"]
    EventMapper -->|Inserts Row| EventTable[(afv_agent_event)]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Repo,RunMapper,EventMapper,RunTable,EventTable default;
```
*Figure 1: Durable Journal Append Architecture using Code Entities*

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentRun.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentRun.java:1-91]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentEvent.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentEvent.java:1-55]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java:33-101]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java:16-44]()

---

## 2. Chunk Coalescing & Event Sanitization
Agent execution streams produce high-frequency delta events (such as `TEXT_BLOCK_DELTA` and `THINKING_BLOCK_DELTA`). To avoid exploding database storage and network bandwidth, the runtime implements chunk coalescing and envelope sanitization.

- `AgentEventChunkCoalescer` groups sequential text and reasoning deltas into consolidated blocks before final projection.
- `AgentEventEnvelopeSanitizer` strips sensitive internal keys and normalizes JSON structures in `AgentEventEnvelope`.
- `AgentScopeEventMapper` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentScopeEventMapper.java:43-84]() converts AgentScope core events into standardized `AgentEventEnvelope` instances.

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentScopeEventMapper.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentScopeEventMapper.java:43-84]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventChunkCoalescer.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventChunkCoalescer.java:1-50]()

---

## 3. Message Projection & Replay
The durable event journal acts as the absolute source of truth. User-facing conversation messages are projected deterministically from committed events.

- `AgentMessageProjectionService` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java:36-74]() reads committed event ranges via `AgentEventMapper` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentEventMapper.java:132-136]() and writes reconstructed `AgentMessage` records using `AgentMessageService` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentMessageService.java:83-96]().
- `AgentRunReplayService` handles event replay during agent recovery or crash resumption.

```mermaid
graph TD
    EventJournal[(afv_agent_event)] -->|Selects Range| EventMapper["AgentEventMapper"]
    EventMapper -->|Provides Events| ProjService["AgentMessageProjectionService"]
    ProjService -->|Builds Projection Key| MsgService["AgentMessageService"]
    MsgService -->|Persists Message| MsgMapper["AgentMessageMapper"]
    MsgMapper -->|Saves| MessageTable[(afv_agent_message)]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class EventJournal,EventMapper,ProjService,MsgService,MsgMapper,MessageTable default;
```
*Figure 2: Deterministic Message Projection Pipeline*

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java:36-100]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentEventMapper.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentEventMapper.java:132-136]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentMessageService.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentMessageService.java:83-96]()

---

## 4. Terminal Coordination, Leases, Fencing & Cancellation
To prevent split-brain execution across clustered Spring Boot nodes, runs are protected by ownership epochs and leases.

- `RunLeaseGuard` and `AgentRunMapper` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java:146-162]() enforce owner instance checks and lease validity (`owner_epoch`, `lease_until`).
- `RunTerminalCoordinator` / `MySqlRunTerminalCoordinator` handle successful, failed, or cancelled terminal state transitions.
- `CancellationCoordinator` manages graceful cancellation signals and user abort requests.

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java:146-186]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java:71-101]()

---

## 5. Reconciliation, Maintenance & Waiting-State Checkpoints
Background schedulers ensure that abandoned or stuck runs are properly reconciled.

- `AgentRunReconciliationService` sweeps stale running instances and recovers unprojected terminal runs.
- `AgentRunMaintenanceScheduler` triggers periodic maintenance routines.
- `DurableAgentWaitingStateService` manages runs paused in `WAITING_CONFIRMATION` or `WAITING_EXTERNAL` states.

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java:76-89]()

---

## 6. Model Call Usage Settlement
Every LLM model invocation emits usage telemetry that is recorded for billing and quota tracking.

- `AgentModelCallUsage` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentModelCallUsage.java:1-50]() maps prompt tokens, completion tokens, and cost metrics to runs and conversations.
- `AgentModelCallUsageMapper` provides persistence for usage ledger items.

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentModelCallUsage.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentModelCallUsage.java:1-50]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentModelCallUsageMapper.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentModelCallUsageMapper.java:1-30]()

---

