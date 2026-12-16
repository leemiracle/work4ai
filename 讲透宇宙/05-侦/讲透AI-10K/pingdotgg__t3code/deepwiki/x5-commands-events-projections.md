<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · extra page Commands, Events & Projections · fetched 2026-11-19 -->

# Commands, Events & Projections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-t3-app/references/sqlite-fixtures.md](.agents/skills/test-t3-app/references/sqlite-fixtures.md)
- [apps/mobile/src/state/olderSettledShelf.ts](apps/mobile/src/state/olderSettledShelf.ts)
- [apps/server/scripts/t3-sqlite-state.test.ts](apps/server/scripts/t3-sqlite-state.test.ts)
- [apps/server/scripts/t3-sqlite-state.ts](apps/server/scripts/t3-sqlite-state.ts)
- [apps/server/src/cli/theme.test.ts](apps/server/src/cli/theme.test.ts)
- [apps/server/src/cli/theme.ts](apps/server/src/cli/theme.ts)
- [apps/server/src/mcp/AcpMcpStdioBridge.test.ts](apps/server/src/mcp/AcpMcpStdioBridge.test.ts)
- [apps/server/src/mcp/AcpMcpStdioBridge.ts](apps/server/src/mcp/AcpMcpStdioBridge.ts)
- [apps/server/src/mcp/McpSessionRegistry.testkit.ts](apps/server/src/mcp/McpSessionRegistry.testkit.ts)
- [apps/server/src/mcp/toolkits/theme/handlers.test.ts](apps/server/src/mcp/toolkits/theme/handlers.test.ts)
- [apps/server/src/mcp/toolkits/theme/handlers.ts](apps/server/src/mcp/toolkits/theme/handlers.ts)
- [apps/server/src/mcp/toolkits/theme/tools.ts](apps/server/src/mcp/toolkits/theme/tools.ts)
- [apps/server/src/observability/EventLoopMonitor.test.ts](apps/server/src/observability/EventLoopMonitor.test.ts)
- [apps/server/src/observability/EventLoopMonitor.ts](apps/server/src/observability/EventLoopMonitor.ts)
- [apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts](apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts](apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.ts](apps/server/src/orchestration-v2/Orchestrator.ts)
- [apps/server/src/orchestration-v2/ProjectSettingsUpgrade.integration.test.ts](apps/server/src/orchestration-v2/ProjectSettingsUpgrade.integration.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.test.ts](apps/server/src/orchestration-v2/ProjectionStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.ts](apps/server/src/orchestration-v2/ProjectionStore.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts)
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.test.ts](apps/server/src/orchestration-v2/ThreadManagementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.ts](apps/server/src/orchestration-v2/ThreadManagementService.ts)
- [apps/server/src/orchestration-v2/ThreadSearch.test.ts](apps/server/src/orchestration-v2/ThreadSearch.test.ts)
- [apps/server/src/orchestration-v2/ThreadSearch.ts](apps/server/src/orchestration-v2/ThreadSearch.ts)
- [apps/server/src/orchestration-v2/ThreadStop.test.ts](apps/server/src/orchestration-v2/ThreadStop.test.ts)
- [apps/server/src/orchestration-v2/messageSearchIndex.ts](apps/server/src/orchestration-v2/messageSearchIndex.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.test.ts](apps/server/src/orchestration-v2/pullRequestWatch.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.ts](apps/server/src/orchestration-v2/pullRequestWatch.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts](apps/server/src/orchestration-v2/runtimeLayer.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.test.ts](apps/server/src/orchestration-v2/threadHistoryPaging.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.ts](apps/server/src/orchestration-v2/threadHistoryPaging.ts)
- [apps/server/src/persistence/Migrations.test.ts](apps/server/src/persistence/Migrations.test.ts)
- [apps/server/src/persistence/Migrations.ts](apps/server/src/persistence/Migrations.ts)
- [apps/server/src/persistence/Migrations/071_PeerLinkFence.ts](apps/server/src/persistence/Migrations/071_PeerLinkFence.ts)
- [apps/server/src/persistence/Migrations/072_WaitingLinkRequestIndex.ts](apps/server/src/persistence/Migrations/072_WaitingLinkRequestIndex.ts)
- [apps/server/src/persistence/Migrations/078_DropOrchestrationEventCorrelationIndex.ts](apps/server/src/persistence/Migrations/078_DropOrchestrationEventCorrelationIndex.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts)
- [apps/server/src/persistence/Sqlite.test.ts](apps/server/src/persistence/Sqlite.test.ts)
- [apps/server/src/persistence/Sqlite.ts](apps/server/src/persistence/Sqlite.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.test.ts](apps/server/src/persistence/reconcileV2PreviewMigration.test.ts)
- [apps/web/src/components/chat/ChatComposer.tsx](apps/web/src/components/chat/ChatComposer.tsx)
- [apps/web/src/components/chat/composerCommandKey.ts](apps/web/src/components/chat/composerCommandKey.ts)
- [apps/web/src/composer-list-continuation.test.ts](apps/web/src/composer-list-continuation.test.ts)
- [apps/web/src/composer-list-continuation.ts](apps/web/src/composer-list-continuation.ts)
- [apps/web/src/composer-logic.test.ts](apps/web/src/composer-logic.test.ts)
- [apps/web/src/composer-logic.ts](apps/web/src/composer-logic.ts)
- [apps/web/src/state/olderSettledShelf.browser.test.tsx](apps/web/src/state/olderSettledShelf.browser.test.tsx)
- [apps/web/src/state/olderSettledShelf.ts](apps/web/src/state/olderSettledShelf.ts)
- [docs/internals/composer-editors.md](docs/internals/composer-editors.md)
- [docs/internals/legacy-orchestration-migration.md](docs/internals/legacy-orchestration-migration.md)
- [docs/user/composer.md](docs/user/composer.md)
- [evals/mcp-tool-use/cases/themes.ndjson](evals/mcp-tool-use/cases/themes.ndjson)
- [packages/client-runtime/src/connection/hostFreeze.ts](packages/client-runtime/src/connection/hostFreeze.ts)
- [packages/client-runtime/src/state/olderSettledThreads.test.ts](packages/client-runtime/src/state/olderSettledThreads.test.ts)
- [packages/client-runtime/src/state/olderSettledThreads.ts](packages/client-runtime/src/state/olderSettledThreads.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.test.ts](packages/client-runtime/src/state/threadHistoryMerge.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.ts](packages/client-runtime/src/state/threadHistoryMerge.ts)
- [packages/contracts/src/orchestrationV2.ts](packages/contracts/src/orchestrationV2.ts)
- [packages/contracts/src/threadPullRequest.ts](packages/contracts/src/threadPullRequest.ts)
- [packages/shared/src/composerTrigger.test.ts](packages/shared/src/composerTrigger.test.ts)
- [packages/shared/src/composerTrigger.ts](packages/shared/src/composerTrigger.ts)
- [packages/shared/src/nodeSqliteClient.test.ts](packages/shared/src/nodeSqliteClient.test.ts)
- [packages/shared/src/nodeSqliteClient.ts](packages/shared/src/nodeSqliteClient.ts)
- [scripts/scenarios/panel-conditioned-enter-still-sends.e2e.ts](scripts/scenarios/panel-conditioned-enter-still-sends.e2e.ts)
- [scripts/scenarios/thread-search-finds-accented-message.e2e.ts](scripts/scenarios/thread-search-finds-accented-message.e2e.ts)
- [scripts/scenarios/thread-search-finds-curly-apostrophe.e2e.ts](scripts/scenarios/thread-search-finds-curly-apostrophe.e2e.ts)

</details>



This section covers the core event sourcing architecture powering the T3Code orchestration engine. It details orchestrator command dispatch and validation, immutable event emission via `EventSinkV2`, `ProjectionStoreV2` denormalized tables and query paths, thread history paging and merging, thread search/FTS indexing, and SQLite persistence backed by versioned migrations.

---

## Command Processing & Invariants

Commands express user or system intents to modify the state of a thread, project, or run. The orchestration layer intercepts these commands, validates prerequisites, injects provenance metadata, and hydrates required thread contexts before committing events.

- **Command Provenance**: `ThreadManagementService` associates provenance (`createdBy`, `creationSource`) with commands via execution metadata wrapping functions such as `withCreationProvenance` [apps/server/src/orchestration-v2/ThreadManagementService.ts:77-105]().
- **Existing Thread Mapping**: `existingThreadIdsForCommand` inspects command types (e.g., `thread.fork`, `thread.merge_back`, `message.dispatch`) to determine which threads must be loaded or hydrated into memory before execution [apps/server/src/orchestration-v2/ThreadManagementService.ts:107-141]().
- **Command Validation and Routing**: The orchestrator (`Orchestrator.ts`) processes validated commands through transaction boundaries, enforcing run concurrency policies, follow-up modes, and state machine invariants.

```mermaid
graph TB
    sub531_NaturalLanguage["Client Command Intent"] --> sub531_ThreadManagement["ThreadManagementService<br/>(apps/server/src/orchestration-v2/ThreadManagementService.ts)"]
    sub531_ThreadManagement --> sub531_Provenance["withCreationProvenance<br/>(apps/server/src/orchestration-v2/ThreadManagementService.ts)"]
    sub531_Provenance --> sub531_ExistingThreads["existingThreadIdsForCommand<br/>(apps/server/src/orchestration-v2/ThreadManagementService.ts)"]
    sub531_ExistingThreads --> sub531_Orchestrator["Orchestrator<br/>(apps/server/src/orchestration-v2/Orchestrator.ts)"]
```

**Sources:** [apps/server/src/orchestration-v2/ThreadManagementService.ts:77-141](), [apps/server/src/orchestration-v2/Orchestrator.ts:1-188]()

---

## Event Emission via EventSink

Once a command is validated and executed, domain events are generated and committed through the event sinking layer.

- **Event Sinking**: `EventSinkV2` handles writing events to the durable event store and updating the denormalized read model [apps/server/src/orchestration-v2/EventSink.ts:1-143]().
- **Conditional Writes**: It implements race-prevention checks such as `writeIfRunCurrent` and `writeIfProviderThreadOwner` to reject stale or conflicting transitions [apps/server/src/orchestration-v2/EventSink.ts:70-137]().
- **Effect Outbox**: Durable side effects and asynchronous workflows are dispatched safely through `EffectOutbox` to ensure fault tolerance across server restarts [apps/server/src/orchestration-v2/EffectOutbox.ts:1-150]().

```mermaid
graph LR
    sub531_Command["Command Execution"] --> sub531_EventSink["EventSinkV2<br/>(apps/server/src/orchestration-v2/EventSink.ts)"]
    sub531_EventSink -->|"Conditional Write"| sub531_Store["Event Store & Projections"]
    sub531_EventSink -->|"Durable Side Effects"| sub531_Outbox["EffectOutbox<br/>(apps/server/src/orchestration-v2/EffectOutbox.ts)"]
```

**Sources:** [apps/server/src/orchestration-v2/EventSink.ts:1-143](), [apps/server/src/orchestration-v2/EffectOutbox.ts:1-150]()

---

## ProjectionStoreV2 Tables and Read Paths

The `ProjectionStoreV2` service manages materialized views of threads, runs, messages, and turn items within SQLite [apps/server/src/orchestration-v2/ProjectionStore.ts:1-181]().

### Projection Architecture

```mermaid
classDiagram
    class ProjectionStoreV2 {
        +apply(event: OrchestrationV2DomainEvent) Effect<OrchestrationV2StoredEvent>
        +getThreadProjection(threadId: ThreadId) Effect<OrchestrationV2ThreadProjection>
        +searchThreads(input: OrchestrationV2SearchThreadInput) Effect<OrchestrationV2SearchThreadResult>
        +getTimelinePage(threadId: ThreadId, options: ProjectionTimelinePageOptions) Effect<OrchestrationV2ThreadHistoryPage>
    }
    class OrchestrationV2ThreadProjection {
        +OrchestrationV2AppThread thread
        +ReadonlyArray<OrchestrationV2Run> runs
        +ReadonlyArray<OrchestrationV2ConversationMessage> messages
        +ReadonlyArray<OrchestrationV2TurnItem> turnItems
    }
    ProjectionStoreV2 --> OrchestrationV2ThreadProjection
```

- **Error Handling**: Explicit tagged errors (`ProjectionStoreApplyEventError`, `ProjectionStoreSetupError`, `ProjectionStoreThreadNotFoundError`, and `ProjectionStoreReadError`) manage failures during projection updates and queries [apps/server/src/orchestration-v2/ProjectionStore.ts:123-175]().
- **Candidate Filtering**: Lightweight types such as `ProjectionLimitRecoveryCandidate` extract minimal field subsets for background workers and settlement checks without loading full conversation trees [apps/server/src/orchestration-v2/ProjectionStore.ts:177-191]().

**Sources:** [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()

---

## Thread History Paging and Merging

Thread transcripts and timelines can grow exceptionally large. The orchestration engine implements specialized paging strategies to handle this efficiently.

- **Paging Policies**: The `threadHistoryPaging.ts` module defines structural limits (`THREAD_HISTORY_MAX_RAW_TURNS`, `THREAD_HISTORY_PAGE_POLICY`) and cursor encoding/decoding (`encodeThreadHistoryCursor`, `decodeThreadHistoryCursor`) to page timeline items safely [apps/server/src/orchestration-v2/threadHistoryPaging.ts:100-121]().
- **Client Merging**: Client runtimes merge paginated chunks smoothly using state utilities defined in `@t3tools/client-runtime` to maintain a consistent UI timeline.

```mermaid
graph TD
    sub531_ClientRequest["Client Request Page"] --> sub531_ProjectionStore["ProjectionStoreV2.getTimelinePage<br/>(apps/server/src/orchestration-v2/ProjectionStore.ts)"]
    sub531_ProjectionStore --> sub531_PagingEngine["threadHistoryPaging<br/>(apps/server/src/orchestration-v2/threadHistoryPaging.ts)"]
    sub531_PagingEngine -->|"Cursor Decode/Encode"| sub531_PageResult["OrchestrationV2ThreadHistoryPage"]
```

**Sources:** [apps/server/src/orchestration-v2/ProjectionStore.ts:1-181](), [apps/server/src/orchestration-v2/threadHistoryPaging.ts:100-121]()

---

## Thread Search & Full-Text Search Index

Fast searching across threads and message history is supported via dedicated search indexes.

- **Message Search Index**: `messageSearchIndex.ts` extracts readable text snippets (`readableSearchText`) and builds search indexes over conversation items and tool outputs [apps/server/src/orchestration-v2/messageSearchIndex.ts:1-101]().
- **Thread Search Service**: `ThreadSearch.ts` executes fast full-text searches across project threads, matching query parameters against stored projections and metadata [apps/server/src/orchestration-v2/ThreadSearch.ts:1-100]().

**Sources:** [apps/server/src/orchestration-v2/messageSearchIndex.ts:1-101](), [apps/server/src/orchestration-v2/ThreadSearch.ts:1-100]()

---

## SQLite Persistence and Migrations

Persistence is handled via `node:sqlite` integrated with Effect-SQL (`nodeSqliteClient.ts` and `Sqlite.ts`).

- **Connection Management**: `nodeSqliteClient.ts` provides robust connection pooling, transaction wrappers, and read-only context protection (`readOnly`) [packages/shared/src/nodeSqliteClient.ts:32-52]().
- **Migration Pipeline**: Schema evolution is managed via sequential, versioned TypeScript migration files (`Migration0001` through `Migration0089+`) registered in `Migrations.ts` [apps/server/src/persistence/Migrations.ts:1-99](). These execute automatically upon server bootstrap to guarantee schema consistency.

```mermaid
sequenceDiagram
    participant sub531_Bootstrap as ServerBootstrap
    participant sub531_Sqlite as SqlitePersistence<br/>(apps/server/src/persistence/Sqlite.ts)
    participant sub531_Migrator as Migrations<br/>(apps/server/src/persistence/Migrations.ts)
    participant sub531_Client as nodeSqliteClient<br/>(packages/shared/src/nodeSqliteClient.ts)

    sub531_Bootstrap->>sub531_Sqlite: Initialize persistence layer
    sub531_Sqlite->>sub531_Migrator: Run pending database migrations (001 to 089)
    sub531_Migrator->>sub531_Client: Execute schema DDL inside transaction
    sub531_Client-->>sub531_Migrator: Migration complete
    sub531_Migrator-->>sub531_Bootstrap: Database ready
```

**Sources:** [packages/shared/src/nodeSqliteClient.ts:32-52](), [apps/server/src/persistence/Migrations.ts:1-99]()

---

