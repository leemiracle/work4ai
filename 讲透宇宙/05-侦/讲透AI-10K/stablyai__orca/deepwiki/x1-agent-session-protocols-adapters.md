<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · extra page Agent Session Protocols & Adapters · fetched 2026-11-19 -->

# Agent Session Protocols & Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionPickers.test.ts](mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionPickers.test.ts)
- [mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionPickers.tsx](mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionPickers.tsx)
- [mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionRows.tsx](mobile/src/session/native-chat/input/session-options/MobileNativeChatSessionOptionRows.tsx)
- [mobile/src/session/native-chat/input/session-options/mobile-native-chat-permission-mode-icons.tsx](mobile/src/session/native-chat/input/session-options/mobile-native-chat-permission-mode-icons.tsx)
- [mobile/src/session/native-chat/input/session-options/mobile-native-chat-session-option-labels.ts](mobile/src/session/native-chat/input/session-options/mobile-native-chat-session-option-labels.ts)
- [mobile/src/session/native-chat/input/session-options/use-mobile-structured-option-state.ts](mobile/src/session/native-chat/input/session-options/use-mobile-structured-option-state.ts)
- [src/main/acp/acp-dialects/acp-dialect.ts](src/main/acp/acp-dialects/acp-dialect.ts)
- [src/main/acp/acp-dialects/grok-dialect.ts](src/main/acp/acp-dialects/grok-dialect.ts)
- [src/main/acp/acp-dialects/omp-dialect.ts](src/main/acp/acp-dialects/omp-dialect.ts)
- [src/main/acp/acp-dialects/opencode-child-sessions.ts](src/main/acp/acp-dialects/opencode-child-sessions.ts)
- [src/main/acp/acp-dialects/opencode-dialect.ts](src/main/acp/acp-dialects/opencode-dialect.ts)
- [src/main/acp/conversation-copy/acp-conversation-copy.ts](src/main/acp/conversation-copy/acp-conversation-copy.ts)
- [src/main/acp/discovery/acp-listing-session-models.ts](src/main/acp/discovery/acp-listing-session-models.ts)
- [src/main/acp/fixtures/antigravity-v1.4.1-options.json](src/main/acp/fixtures/antigravity-v1.4.1-options.json)
- [src/main/acp/fixtures/opencode-v2-subagent-background.jsonl](src/main/acp/fixtures/opencode-v2-subagent-background.jsonl)
- [src/main/acp/fixtures/opencode-v2-subagent-close.jsonl](src/main/acp/fixtures/opencode-v2-subagent-close.jsonl)
- [src/main/acp/fixtures/opencode-v2-subagent-foreground.jsonl](src/main/acp/fixtures/opencode-v2-subagent-foreground.jsonl)
- [src/main/acp/fixtures/opencode-v2-subagent-rerun.jsonl](src/main/acp/fixtures/opencode-v2-subagent-rerun.jsonl)
- [src/main/acp/fixtures/opencode-v2-subagent-stop.jsonl](src/main/acp/fixtures/opencode-v2-subagent-stop.jsonl)
- [src/main/acp/launch/acp-client-info.ts](src/main/acp/launch/acp-client-info.ts)
- [src/main/acp/launch/acp-launch-command.ts](src/main/acp/launch/acp-launch-command.ts)
- [src/main/acp/launch/acp-launch-contract.ts](src/main/acp/launch/acp-launch-contract.ts)
- [src/main/acp/launch/acp-structured-launch-resolution.ts](src/main/acp/launch/acp-structured-launch-resolution.ts)
- [src/main/acp/process/acp-agent-connection.ts](src/main/acp/process/acp-agent-connection.ts)
- [src/main/acp/process/acp-structured-connection.ts](src/main/acp/process/acp-structured-connection.ts)
- [src/main/acp/process/testing/acp-scripted-connection.test-fixture.ts](src/main/acp/process/testing/acp-scripted-connection.test-fixture.ts)
- [src/main/acp/protocol/acp-request-retry.ts](src/main/acp/protocol/acp-request-retry.ts)
- [src/main/acp/session/acp-structured-acquire.ts](src/main/acp/session/acp-structured-acquire.ts)
- [src/main/acp/session/acp-structured-location-support.ts](src/main/acp/session/acp-structured-location-support.ts)
- [src/main/acp/session/acp-structured-restore-retry.test.ts](src/main/acp/session/acp-structured-restore-retry.test.ts)
- [src/main/acp/session/acp-structured-session-adapter-resume.test.ts](src/main/acp/session/acp-structured-session-adapter-resume.test.ts)
- [src/main/acp/session/start/acp-session-reopen-failure.ts](src/main/acp/session/start/acp-session-reopen-failure.ts)
- [src/main/acp/session/start/acp-startup-outcome.ts](src/main/acp/session/start/acp-startup-outcome.ts)
- [src/main/acp/session/start/acp-structured-handshake.ts](src/main/acp/session/start/acp-structured-handshake.ts)
- [src/main/acp/text-task/acp-text-task.ts](src/main/acp/text-task/acp-text-task.ts)
- [src/main/acp/transport/acp-errors.ts](src/main/acp/transport/acp-errors.ts)
- [src/main/agent-hooks/server/server-ingest-structured.ts](src/main/agent-hooks/server/server-ingest-structured.ts)
- [src/main/antigravity/antigravity-acp-client-info.test.ts](src/main/antigravity/antigravity-acp-client-info.test.ts)
- [src/main/antigravity/antigravity-acp-environment-sanitizer.ts](src/main/antigravity/antigravity-acp-environment-sanitizer.ts)
- [src/main/antigravity/antigravity-acp-environment.ts](src/main/antigravity/antigravity-acp-environment.ts)
- [src/main/antigravity/antigravity-acp-launch-spec.ts](src/main/antigravity/antigravity-acp-launch-spec.ts)
- [src/main/antigravity/antigravity-acp-runtime.ts](src/main/antigravity/antigravity-acp-runtime.ts)
- [src/main/antigravity/antigravity-browser-helper.test.ts](src/main/antigravity/antigravity-browser-helper.test.ts)
- [src/main/antigravity/antigravity-browser-helper.ts](src/main/antigravity/antigravity-browser-helper.ts)
- [src/main/antigravity/antigravity-chat-sign-in.test.ts](src/main/antigravity/antigravity-chat-sign-in.test.ts)
- [src/main/antigravity/antigravity-chat-sign-in.ts](src/main/antigravity/antigravity-chat-sign-in.ts)
- [src/main/antigravity/antigravity-host-acp.ts](src/main/antigravity/antigravity-host-acp.ts)
- [src/main/antigravity/antigravity-sign-in-models.ts](src/main/antigravity/antigravity-sign-in-models.ts)
- [src/main/antigravity/antigravity-sign-in-server.ts](src/main/antigravity/antigravity-sign-in-server.ts)
- [src/main/claude/claude-stream-json-connection.ts](src/main/claude/claude-stream-json-connection.ts)
- [src/main/claude/structured/claude-kill-delivered-exit-receipt.ts](src/main/claude/structured/claude-kill-delivered-exit-receipt.ts)
- [src/main/claude/structured/claude-structured-acquisition-release.ts](src/main/claude/structured/claude-structured-acquisition-release.ts)
- [src/main/claude/structured/claude-structured-execution-observations.ts](src/main/claude/structured/claude-structured-execution-observations.ts)
- [src/main/claude/structured/claude-structured-option-confirmation.test.ts](src/main/claude/structured/claude-structured-option-confirmation.test.ts)
- [src/main/claude/structured/claude-structured-session-acquisition.ts](src/main/claude/structured/claude-structured-session-acquisition.ts)
- [src/main/claude/structured/claude-structured-session-adapter.ts](src/main/claude/structured/claude-structured-session-adapter.ts)
- [src/main/claude/structured/claude-structured-session-close.ts](src/main/claude/structured/claude-structured-session-close.ts)
- [src/main/claude/structured/claude-structured-session-publication.ts](src/main/claude/structured/claude-structured-session-publication.ts)
- [src/main/claude/structured/claude-structured-session-startup.ts](src/main/claude/structured/claude-structured-session-startup.ts)
- [src/main/claude/structured/claude-structured-session-state.ts](src/main/claude/structured/claude-structured-session-state.ts)
- [src/main/claude/structured/launch/claude-structured-catalog-listing.ts](src/main/claude/structured/launch/claude-structured-catalog-listing.ts)
- [src/main/claude/structured/launch/claude-structured-message-options.ts](src/main/claude/structured/launch/claude-structured-message-options.ts)
- [src/main/claude/structured/launch/claude-structured-options.ts](src/main/claude/structured/launch/claude-structured-options.ts)
- [src/main/claude/structured/launch/claude-structured-session-acquisition-options.ts](src/main/claude/structured/launch/claude-structured-session-acquisition-options.ts)
- [src/main/claude/structured/launch/claude-structured-session-options.ts](src/main/claude/structured/launch/claude-structured-session-options.ts)
- [src/main/codex/structured/session-lifecycle/codex-structured-session-adapter.ts](src/main/codex/structured/session-lifecycle/codex-structured-session-adapter.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-entry.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-entry.ts)
- [src/main/native-chat/agent-model-catalog/agent-model-catalog-live-listings.ts](src/main/native-chat/agent-model-catalog/agent-model-catalog-live-listings.ts)
- [src/main/native-chat/agent-session-journal/journal-domain-status-reads.test.ts](src/main/native-chat/agent-session-journal/journal-domain-status-reads.test.ts)
- [src/main/native-chat/agent-session-journal/journal-sql-status-async-questions.ts](src/main/native-chat/agent-session-journal/journal-sql-status-async-questions.ts)
- [src/main/native-chat/agent-session-journal/journal-sql-status-items.ts](src/main/native-chat/agent-session-journal/journal-sql-status-items.ts)
- [src/main/native-chat/agent-session-journal/journal-sql-status-state.ts](src/main/native-chat/agent-session-journal/journal-sql-status-state.ts)
- [src/main/native-chat/agent-session-journal/journal-status-items.ts](src/main/native-chat/agent-session-journal/journal-status-items.ts)
- [src/main/native-chat/agent-session-journal/journal-status-state.ts](src/main/native-chat/agent-session-journal/journal-status-state.ts)
- [src/main/native-chat/agent-session-wire/host/testing/structured-conversation-command.test.ts](src/main/native-chat/agent-session-wire/host/testing/structured-conversation-command.test.ts)
- [src/main/native-chat/agent-session-wire/observations/structured-agent-session-status-summary-equality.ts](src/main/native-chat/agent-session-wire/observations/structured-agent-session-status-summary-equality.ts)
- [src/main/native-chat/agent-session-wire/observations/structured-agent-session-status-summary.ts](src/main/native-chat/agent-session-wire/observations/structured-agent-session-status-summary.ts)
- [src/main/native-chat/agent-session-wire/operations/structured-agent-session-host-mutations.ts](src/main/native-chat/agent-session-wire/operations/structured-agent-session-host-mutations.ts)
- [src/main/native-chat/agent-session-wire/options/structured-agent-session-option-intent.ts](src/main/native-chat/agent-session-wire/options/structured-agent-session-option-intent.ts)
- [src/main/native-chat/agent-session-wire/options/structured-agent-session-options-read.ts](src/main/native-chat/agent-session-wire/options/structured-agent-session-options-read.ts)
- [src/main/native-chat/agent-session-wire/providers/structured-agent-session-adapter-router.ts](src/main/native-chat/agent-session-wire/providers/structured-agent-session-adapter-router.ts)
- [src/main/native-chat/agent-session-wire/providers/structured-agent-session-adapter.ts](src/main/native-chat/agent-session-wire/providers/structured-agent-session-adapter.ts)
- [src/main/provider-process/managed-provider-process.ts](src/main/provider-process/managed-provider-process.ts)
- [src/main/provider-process/provider-process-close.ts](src/main/provider-process/provider-process-close.ts)
- [src/main/provider-process/provider-process-supervisor.integration.test.ts](src/main/provider-process/provider-process-supervisor.integration.test.ts)
- [src/main/provider-process/provider-process-supervisor.ts](src/main/provider-process/provider-process-supervisor.ts)
- [src/renderer/src/components/native-chat/session/options/controls/NativeChatPermissionModePicker.tsx](src/renderer/src/components/native-chat/session/options/controls/NativeChatPermissionModePicker.tsx)
- [src/renderer/src/components/native-chat/session/options/structured/use-structured-agent-session-option-state.ts](src/renderer/src/components/native-chat/session/options/structured/use-structured-agent-session-option-state.ts)
- [src/renderer/src/components/native-chat/session/status/structured-agent-session-status-projection.ts](src/renderer/src/components/native-chat/session/status/structured-agent-session-status-projection.ts)
- [src/shared/agent-session/agent-session-wire.ts](src/shared/agent-session/agent-session-wire.ts)
- [src/shared/agent-session/options/structured-agent-session-options.ts](src/shared/agent-session/options/structured-agent-session-options.ts)
- [src/shared/agent-session/view/structured-agent-session-agent-status.ts](src/shared/agent-session/view/structured-agent-session-agent-status.ts)
- [src/shared/agent-session/view/structured-agent-session-async-questions.ts](src/shared/agent-session/view/structured-agent-session-async-questions.ts)
- [src/shared/agent-session/view/structured-agent-session-projection.ts](src/shared/agent-session/view/structured-agent-session-projection.ts)
- [src/shared/native-chat/input/native-chat-session-options.ts](src/shared/native-chat/input/native-chat-session-options.ts)

</details>



## Purpose and Scope
This page details the architecture and implementation of Orca's multi-agent session protocols, ACP (Agent Control Protocol) dialects, Claude stream-json connection adapters, Codex/structured session runners, wire contracts, and model catalog resolution mechanisms. Orca abstracts diverse AI coding engines (`opencode`, `omp`, `grok`, `antigravity`, Claude Code, and Codex) into a unified structured session and journal projection layer (`src/shared/agent-session/view/structured-agent-session-projection.ts` [src/shared/agent-session/view/structured-agent-session-projection.ts:1-342]()).

---

## 1. Agent Control Protocol (ACP) & Dialects

Orca interacts with external AI providers using ACP over structured JSON-RPC or piped streams. Because different backends (`opencode`, `omp`, `grok`, `antigravity`) vary in their notification formats, tool result telemetry, compaction errors, and command semantics, Orca defines a extensible `AcpDialect` interface (`src/main/acp/acp-dialects/acp-dialect.ts` [src/main/acp/acp-dialects/acp-dialect.ts:137-172]()).

```mermaid
graph TD
  A["AcpDialectRegistry"] --> B["OMPACPDIALECT"]
  A --> C["OPENCODEACPDIALECT"]
  A --> D["ANTIGRAVITYACPDIALECT"]
  B --> E["OMPDialectNormalization"]
  C --> F["OpenCodeChildSessionMapping"]
  D --> G["AntigravityAuthAndRules"]
  
  subclassDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: ACP Dialect dispatch architecture linking agent backend requirements to dialect definitions.*

### Dialect Specifications
- **OMP Dialect (`OMP_ACP_DIALECT`)**: Implements strict tool output command normalization, parsing exit codes and wall times from raw output payloads, and handling `/model` command replacements (`src/main/acp/acp-dialects/omp-dialect.ts` [src/main/acp/acp-dialects/omp-dialect.ts:42-124]()).
- **OpenCode Dialect (`OPENCODE_ACP_DIALECT`)**: Manages OpenCode 2.x session folders, child session caps (`OPENCODE_CHILD_SESSION_CAPABILITY`), and custom provider quota/rate-limit extraction (`src/main/acp/acp-dialects/opencode-dialect.ts` [src/main/acp/acp-dialects/opencode-dialect.ts:19-132]()).
- **Antigravity Dialect (`ANTIGRAVITY_ACP_DIALECT`)**: Manages proxy environments, OAuth token selection, session rules meta, and specialized launch gates (`src/main/antigravity/antigravity-acp-launch-spec.ts` [src/main/antigravity/antigravity-acp-launch-spec.ts:57-98]()).

Sources:
- `src/main/acp/acp-dialects/acp-dialect.ts` [src/main/acp/acp-dialects/acp-dialect.ts:1-172]()
- `src/main/acp/acp-dialects/omp-dialect.ts` [src/main/acp/acp-dialects/omp-dialect.ts:1-163]()
- `src/main/acp/acp-dialects/opencode-dialect.ts` [src/main/acp/acp-dialects/opencode-dialect.ts:1-132]()
- `src/main/antigravity/antigravity-acp-launch-spec.ts` [src/main/antigravity/antigravity-acp-launch-spec.ts:1-98]()

---

## 2. Claude Stream-JSON Connection & SDK Transport

Claude Code runs through an asynchronous stream-json connection managed by `openClaudeStreamJsonConnection` (`src/main/claude/claude-stream-json-connection.ts` [src/main/claude/claude-stream-json-connection.ts:96-142]()). It wraps Anthropic's Claude Agent SDK `query` function, mediating user message queues, tool-use approvals (`CanUseTool`), dialog callbacks (`OnUserDialog`), and process life-cycle proofs.

```mermaid
graph TD
  A["openClaudeStreamJsonConnection"] --> B["loadClaudeAgentSdk"]
  A --> C["createClaudeCodeProcessSpawn"]
  A --> D["withoutRejectedClaudeApiKey"]
  A --> E["createClaudeUserMessageQueue"]
  
  C --> F["spawnProcess"]
  E --> G["ClaudeSDKQuery"]
  G --> H["ClaudeStreamJsonHandlers"]

  subclassDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Data flow and initialization pipeline for Claude stream-json connection handles.*

### Key Functions and Lifecycle
- **`loadClaudeAgentSdk()`**: Lazy-imports `@anthropic-ai/claude-agent-sdk` to isolate environment checks and SDK-specific error failures (`src/main/claude/claude-stream-json-connection.ts` [src/main/claude/claude-stream-json-connection.ts:33-40]()).
- **`createClaudeUserMessageQueue()`**: Buffers asynchronous prompts sent to the SDK query stream (`src/main/claude/claude-stream-json-connection.ts` [src/main/claude/claude-stream-json-connection.ts:112-114]()).
- **`ClaudeStreamJsonConnection`**: Exposes `send`, `close`, `pauseReading`, `resumeReading`, and error reporting handlers (`src/main/claude/claude-stream-json-connection.ts` [src/main/claude/claude-stream-json-connection.ts:79-94]()).

Sources:
- `src/main/claude/claude-stream-json-connection.ts` [src/main/claude/claude-stream-json-connection.ts:1-142]()

---

## 3. Structured Sessions & Handshake Protocol

When launching an ACP agent or structured Codex/Antigravity session, Orca executes an asynchronous handshake via `initializeAcpStructuredSession` (`src/main/acp/session/start/acp-structured-handshake.ts` [src/main/acp/session/start/acp-structured-handshake.ts:62-108]()). This protocol verifies protocol versions, establishes session roots, handles workspace relocations (when a session moves folders), and manages lane replication.

```mermaid
graph TD
  A["initializeAcpStructuredSession"] --> B["connection.initialize"]
  B --> C["observeAcpForkSupport"]
  C --> D["options.adoptInitialize"]
  D --> E["connection.start"]
  E --> F["acpSessionOtherFolder"]
  F --> G["acpReopenTakeover"]

  subclassDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 3: Structured session handshake and folder takeover control flow.*

### Launch Resolution
The underlying parameters and environment variables are compiled via `resolveAcpLaunchInvocation` (`src/main/acp/launch/acp-structured-launch-resolution.ts` [src/main/acp/launch/acp-structured-launch-resolution.ts:102-113]()). This function overlays shell environment variables, scrubs restricted secrets (like leaked API keys), sets working directories, and injects visual delivery folders (`src/main/acp/launch/acp-structured-launch-resolution.ts` [src/main/acp/launch/acp-structured-launch-resolution.ts:115-151]()).

Sources:
- `src/main/acp/session/start/acp-structured-handshake.ts` [src/main/acp/session/start/acp-structured-handshake.ts:1-151]()
- `src/main/acp/launch/acp-structured-launch-resolution.ts` [src/main/acp/launch/acp-structured-launch-resolution.ts:1-155]()

---

## 4. Structured Agent Session Projection & Wire Contracts

To render native chat components and mobile companion views, Orca projects raw agent journal items (`AgentJournalRenderItem`) into structured native chat messages (`NativeChatMessage`) using `projectStructuredItemsToNativeChat` (`src/shared/agent-session/view/structured-agent-session-projection.ts` [src/shared/agent-session/view/structured-agent-session-projection.ts:159-170]()).

```mermaid
graph TD
  A["projectStructuredItemsToNativeChat"] --> B["projectStructuredItemToNativeChat"]
  B --> C["itemBlocks"]
  C --> D["NativeChatMessage"]
  
  C --> E["messageKindMessage"]
  C --> F["isStructuredAgentSessionToolAction"]
  C --> G["messageKindApproval"]
  C --> H["messageKindQuestion"]
  C --> I["messageKindStatus"]

  subclassDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 4: Journal projection mapping raw items to Native Chat message blocks.*

### Wire Protocol Contracts
Communication between Orca's main process, renderer, and remote cloud relays (`cloud/` workspace) relies on type-safe wire contracts defined in `src/shared/agent-session/agent-session-wire.ts` [src/shared/agent-session/agent-session-wire.ts:1-152]():
- **`AgentSessionHistoryPage`**: Delivers paginated history items, epoch state, fencing numbers, tombstones, and queued drafts (`src/shared/agent-session/agent-session-wire.ts` [src/shared/agent-session/agent-session-wire.ts:77-117]()).
- **`AgentSessionJournalBatch`**: Transmits cursor-qualified reduced state changes rather than deltas to ensure deterministic convergence across distributed relays (`src/shared/agent-session/agent-session-wire.ts` [src/shared/agent-session/agent-session-wire.ts:136-141]()).

Sources:
- `src/shared/agent-session/view/structured-agent-session-projection.ts` [src/shared/agent-session/view/structured-agent-session-projection.ts:1-176]()
- `src/shared/agent-session/agent-session-wire.ts` [src/shared/agent-session/agent-session-wire.ts:1-152]()

---

## 5. Model Catalogs & Session Options

Model configuration and option states are managed via `structuredAgentSessionOptionCatalog` (`src/shared/agent-session/options/structured-agent-session-options.ts` [src/shared/agent-session/options/structured-agent-session-options.ts:39-56]()). This module reconciles catalog providers, discovered models, fast-mode support, thinking levels, and permission modes.

### Option State Machine
- **`createStructuredAgentSessionOptionState`**: Initializes seed catalogs and default records for agents (`src/shared/agent-session/options/structured-agent-session-options.ts` [src/shared/agent-session/options/structured-agent-session-options.ts:91-102]()).
- **`applyStructuredAgentSessionModelCatalog`**: Updates discovered models and synchronizes configuration options when new launch descriptors are received from the host agent (`src/shared/agent-session/options/structured-agent-session-options.ts` [src/shared/agent-session/options/structured-agent-session-options.ts:117-150]()).

Sources:
- `src/shared/agent-session/options/structured-agent-session-options.ts` [src/shared/agent-session/options/structured-agent-session-options.ts:1-150]()

---

