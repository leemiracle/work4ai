<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 4 AI Agent System · fetched 2026-11-19 -->

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/services/agentSignal/scenarios/__tests__/botWakeConfig.test.ts](apps/server/src/services/agentSignal/scenarios/__tests__/botWakeConfig.test.ts)
- [apps/server/src/services/agentSignal/scenarios/__tests__/botWakeDuty.test.ts](apps/server/src/services/agentSignal/scenarios/__tests__/botWakeDuty.test.ts)
- [apps/server/src/services/agentSignal/scenarios/__tests__/botWakeFacts.test.ts](apps/server/src/services/agentSignal/scenarios/__tests__/botWakeFacts.test.ts)
- [apps/server/src/services/agentSignal/scenarios/__tests__/botWakePolicies.test.ts](apps/server/src/services/agentSignal/scenarios/__tests__/botWakePolicies.test.ts)
- [apps/server/src/services/agentSignal/scenarios/botWake/config.ts](apps/server/src/services/agentSignal/scenarios/botWake/config.ts)
- [apps/server/src/services/agentSignal/scenarios/botWake/facts.ts](apps/server/src/services/agentSignal/scenarios/botWake/facts.ts)
- [apps/server/src/services/agentSignal/scenarios/botWake/policies/duty.ts](apps/server/src/services/agentSignal/scenarios/botWake/policies/duty.ts)
- [apps/server/src/services/agentSignal/scenarios/botWake/policies/ownerRules.ts](apps/server/src/services/agentSignal/scenarios/botWake/policies/ownerRules.ts)
- [apps/server/src/services/agentSignal/scenarios/botWake/types.ts](apps/server/src/services/agentSignal/scenarios/botWake/types.ts)
- [apps/server/src/services/bot/BotMessageRouter/catchAll.ts](apps/server/src/services/bot/BotMessageRouter/catchAll.ts)
- [apps/server/src/services/bot/BotMessageRouter/followupGate.test.ts](apps/server/src/services/bot/BotMessageRouter/followupGate.test.ts)
- [apps/server/src/services/bot/BotMessageRouter/followupGate.ts](apps/server/src/services/bot/BotMessageRouter/followupGate.ts)
- [apps/server/src/services/bot/BotMessageRouter/handlers.ts](apps/server/src/services/bot/BotMessageRouter/handlers.ts)
- [apps/server/src/services/bot/BotMessageRouter/index.replyOpening.test.ts](apps/server/src/services/bot/BotMessageRouter/index.replyOpening.test.ts)
- [apps/server/src/services/bot/BotMessageRouter/index.subscribed.test.ts](apps/server/src/services/bot/BotMessageRouter/index.subscribed.test.ts)
- [apps/server/src/services/bot/BotMessageRouter/index.wakeInitiate.test.ts](apps/server/src/services/bot/BotMessageRouter/index.wakeInitiate.test.ts)
- [apps/server/src/services/bot/BotMessageRouter/participants.test.ts](apps/server/src/services/bot/BotMessageRouter/participants.test.ts)
- [apps/server/src/services/bot/BotMessageRouter/participants.ts](apps/server/src/services/bot/BotMessageRouter/participants.ts)
- [apps/server/src/services/bot/BotMessageRouter/testUtils.ts](apps/server/src/services/bot/BotMessageRouter/testUtils.ts)
- [apps/server/src/services/bot/BotMessageRouter/types.ts](apps/server/src/services/bot/BotMessageRouter/types.ts)
- [apps/server/src/services/bot/BotMessageRouter/wakeDecision.duty.test.ts](apps/server/src/services/bot/BotMessageRouter/wakeDecision.duty.test.ts)
- [apps/server/src/services/bot/BotMessageRouter/wakeDecision.initiate.test.ts](apps/server/src/services/bot/BotMessageRouter/wakeDecision.initiate.test.ts)
- [apps/server/src/services/bot/BotMessageRouter/wakeDecision.policies.test.ts](apps/server/src/services/bot/BotMessageRouter/wakeDecision.policies.test.ts)
- [apps/server/src/services/bot/BotMessageRouter/wakeDecision.replay.test.ts](apps/server/src/services/bot/BotMessageRouter/wakeDecision.replay.test.ts)
- [apps/server/src/services/bot/BotMessageRouter/wakeDecision.ts](apps/server/src/services/bot/BotMessageRouter/wakeDecision.ts)
- [apps/server/src/services/bot/__tests__/agentBotProviderSettings.test.ts](apps/server/src/services/bot/__tests__/agentBotProviderSettings.test.ts)
- [apps/server/src/services/bot/platforms/__tests__/botWakeFields.test.ts](apps/server/src/services/bot/platforms/__tests__/botWakeFields.test.ts)
- [apps/server/src/services/bot/platforms/botWakeFields.ts](apps/server/src/services/bot/platforms/botWakeFields.ts)
- [apps/server/src/services/bot/platforms/feishu/definitions/schema.ts](apps/server/src/services/bot/platforms/feishu/definitions/schema.ts)
- [apps/server/src/services/bot/wake/__tests__/classify.test.ts](apps/server/src/services/bot/wake/__tests__/classify.test.ts)
- [apps/server/src/services/bot/wake/__tests__/dutyJudge.test.ts](apps/server/src/services/bot/wake/__tests__/dutyJudge.test.ts)
- [apps/server/src/services/bot/wake/__tests__/scheduler.test.ts](apps/server/src/services/bot/wake/__tests__/scheduler.test.ts)
- [apps/server/src/services/bot/wake/__tests__/signal.test.ts](apps/server/src/services/bot/wake/__tests__/signal.test.ts)
- [apps/server/src/services/bot/wake/classify.ts](apps/server/src/services/bot/wake/classify.ts)
- [apps/server/src/services/bot/wake/dutyJudge.ts](apps/server/src/services/bot/wake/dutyJudge.ts)
- [apps/server/src/services/bot/wake/scheduler.ts](apps/server/src/services/bot/wake/scheduler.ts)
- [apps/server/src/services/bot/wake/signal.ts](apps/server/src/services/bot/wake/signal.ts)
- [locales/en-US/agent.json](locales/en-US/agent.json)
- [locales/en-US/suggestQuestions.json](locales/en-US/suggestQuestions.json)
- [locales/zh-CN/agent.json](locales/zh-CN/agent.json)
- [locales/zh-CN/suggestQuestions.json](locales/zh-CN/suggestQuestions.json)
- [packages/builtin-tool-message/src/manifest.ts](packages/builtin-tool-message/src/manifest.ts)
- [packages/builtin-tool-message/src/systemRole.ts](packages/builtin-tool-message/src/systemRole.ts)
- [packages/database/src/models/__tests__/agent.test.ts](packages/database/src/models/__tests__/agent.test.ts)
- [packages/locales/src/default/agent.ts](packages/locales/src/default/agent.ts)
- [packages/locales/src/default/suggestQuestions.ts](packages/locales/src/default/suggestQuestions.ts)
- [packages/prompts/src/chains/botWakeClassifier.ts](packages/prompts/src/chains/botWakeClassifier.ts)
- [packages/prompts/src/chains/builderSuggestion.test.ts](packages/prompts/src/chains/builderSuggestion.test.ts)
- [packages/prompts/src/chains/builderSuggestion.ts](packages/prompts/src/chains/builderSuggestion.ts)
- [packages/prompts/src/chains/generationContracts.test.ts](packages/prompts/src/chains/generationContracts.test.ts)
- [packages/types/src/agent/index.ts](packages/types/src/agent/index.ts)
- [packages/types/src/agent/item.ts](packages/types/src/agent/item.ts)
- [src/components/FileIcon/index.tsx](src/components/FileIcon/index.tsx)
- [src/features/AgentBuilder/AgentBuilderWelcome.tsx](src/features/AgentBuilder/AgentBuilderWelcome.tsx)
- [src/features/AgentBuilder/SuggestionChips/feedbackStore.test.ts](src/features/AgentBuilder/SuggestionChips/feedbackStore.test.ts)
- [src/features/AgentChannel/PlatformDetail/Body.botWake.test.tsx](src/features/AgentChannel/PlatformDetail/Body.botWake.test.tsx)
- [src/features/AgentChannel/PlatformDetail/Body.tsx](src/features/AgentChannel/PlatformDetail/Body.tsx)
- [src/features/AgentChannel/PlatformDetail/formState.test.ts](src/features/AgentChannel/PlatformDetail/formState.test.ts)
- [src/features/AgentChannel/PlatformDetail/formState.ts](src/features/AgentChannel/PlatformDetail/formState.ts)
- [src/features/AgentChannel/PlatformDetail/index.save.test.tsx](src/features/AgentChannel/PlatformDetail/index.save.test.tsx)
- [src/features/AgentChannel/PlatformDetail/index.tsx](src/features/AgentChannel/PlatformDetail/index.tsx)
- [src/features/AgentChannel/PlatformDetail/saveModules.test.ts](src/features/AgentChannel/PlatformDetail/saveModules.test.ts)
- [src/features/AgentChannel/PlatformDetail/saveModules.ts](src/features/AgentChannel/PlatformDetail/saveModules.ts)
- [src/features/AgentChannel/PlatformDetail/settingsGroups.test.ts](src/features/AgentChannel/PlatformDetail/settingsGroups.test.ts)
- [src/features/AgentChannel/PlatformDetail/settingsGroups.ts](src/features/AgentChannel/PlatformDetail/settingsGroups.ts)
- [src/features/SuggestQuestions/useRandomQuestions.ts](src/features/SuggestQuestions/useRandomQuestions.ts)
- [src/routes/(main)/agent/channel/permission.test.tsx](src/routes/(main)/agent/channel/permission.test.tsx)
- [src/services/agent.ts](src/services/agent.ts)
- [src/store/agent/selectors/agentByIdSelectors.test.ts](src/store/agent/selectors/agentByIdSelectors.test.ts)
- [src/store/agent/selectors/agentByIdSelectors.ts](src/store/agent/selectors/agentByIdSelectors.ts)
- [src/store/agent/selectors/selectors.test.ts](src/store/agent/selectors/selectors.test.ts)
- [src/store/agent/selectors/selectors.ts](src/store/agent/selectors/selectors.ts)
- [src/store/agent/slices/agent/action.test.ts](src/store/agent/slices/agent/action.test.ts)
- [src/store/agent/slices/agent/action.ts](src/store/agent/slices/agent/action.ts)
- [src/store/agent/slices/agent/initialState.ts](src/store/agent/slices/agent/initialState.ts)
- [src/store/agent/slices/builtin/action.ts](src/store/agent/slices/builtin/action.ts)
- [src/store/agent/slices/builtin/index.ts](src/store/agent/slices/builtin/index.ts)
- [src/store/agent/slices/builtin/initialState.ts](src/store/agent/slices/builtin/initialState.ts)
- [src/store/agent/slices/builtin/projection.ts](src/store/agent/slices/builtin/projection.ts)
- [src/store/agent/slices/builtin/replica.test.ts](src/store/agent/slices/builtin/replica.test.ts)

</details>



The AI Agent System in LobeHub defines the core intelligence and execution logic of the platform. It transitions from simple chat interactions to autonomous agentic workflows by combining structured configurations, a robust execution engine, and a multi-step decision loop. 

This is a parent page providing a high-level overview. For detailed documentation, please refer to the child pages linked throughout this document.

## Overview

In LobeHub, an "Agent" is a specialized configuration of an LLM that includes a system role, a specific model provider, and a set of tools. The system orchestrates these agents through a Plan-Execute-Observe loop, allowing them to perform complex tasks, call external APIs, and collaborate in groups. The `AgentService` [apps/server/src/services/agent/index.ts:1-1]() and `AgentModel` [packages/database/src/models/agent.ts:25-25]() are the central components managing agent execution and persistence.

### Agent-to-Code Mapping
The following diagram bridges the natural language concept of an "Agent" to the core technical entities within the codebase.

Title: "Agent Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Concept"]
        B["Agent Settings"]
        C["Tool/Plugin"]
    end

    subgraph "Code Entity Space"
        A --- D["AgentModel"]
        B --- E["LobeAgentConfig"]
        C --- F["AgentPluginEntry"]
        
        D["AgentModel"] --> G["packages/agent-runtime"]
        E["LobeAgentConfig"] --- H["AgentService"]
    end
    
    D --- I["agents table schema"]
    H --- J["agentRouter"]
```
Sources: [packages/database/src/models/agent.ts:40-45](), [packages/types/src/agent/item.ts:38-126](), [packages/types/src/agent/pluginConfig.ts:1-1](), [apps/server/src/services/agent/index.ts:1-1](), [apps/server/src/routers/lambda/agent.ts:149-150]()

---

## Agent Configuration and Builder (4.1)

Agents are defined by the `LobeAgentConfig` [packages/types/src/agent/item.ts:38-126]() schema, which aggregates the system prompt (`systemRole`), model parameters, and enabled plugins. Persistence is handled by `AgentModel` [packages/database/src/models/agent.ts:25-25]() against the `agents` table. The **Agent Builder** [src/features/AgentBuilder/AgentBuilderWelcome.tsx:39-40]() offers a natural language interface to auto-configure agents.

For details, see [Agent Configuration and Builder](#4.1).

Sources: [packages/types/src/agent/item.ts:38-126](), [packages/database/src/models/agent.ts:25-25](), [src/features/AgentBuilder/AgentBuilderWelcome.tsx:39-40]()

---

## Multi-Agent Groups and Collaboration (4.2)

LobeHub supports multi-agent interactions via the `chatGroups` schema. The system supports orchestrator/supervisor modes, response ordering, and group settings UI for agent collaboration in Pages, Schedule, and Project contexts.

For details, see [Multi-Agent Groups and Collaboration](#4.2).

Sources: [packages/database/src/schemas/index.ts]()

---

## Agent Cron Jobs and Scheduling (4.3)

The `agentCronJobs` feature enables automated, recurring tasks using cron expressions. Scheduled tasks are stored in the database and executed asynchronously via background worker routines.

For details, see [Agent Cron Jobs and Scheduling](#4.3).

Sources: [packages/database/src/schemas/index.ts]()

---

## System Agents (4.4)

Built-in system agents (`agentMeta`, `historyCompress`, `queryRewrite`, `translation`, memory analysis) perform background and auxiliary operations. They are configured via `SYSTEM_AGENT` constants and managed through the System Agents settings UI.

For details, see [System Agents](#4.4).

Sources: [packages/database/src/models/agent.ts:1-1](), [apps/server/src/services/agent/index.ts:1-1]()

---

## Agent Evaluation System (4.5)

The evaluation framework benchmarks agent performance using `agentEvals` schemas, evaluation datasets, and rubrics (supported by `eval-rubric` and `eval-dataset-parser` packages). Run tracking is managed via `asyncTasks`.

For details, see [Agent Evaluation System](#4.5).

Sources: [packages/database/src/schemas/index.ts]()

---

## Agent Runtime and Execution Engine (4.6)

The execution engine resides in `packages/agent-runtime`, utilizing `AgentRuntime`, `GeneralChatAgent`, executors, and `AgentRuntimeService` on the server to drive multi-step agentic workflows and completion lifecycles.

### Runtime Execution Mapping
The following diagram connects the natural language execution lifecycle to the underlying runtime services and execution classes.

Title: "Agent Runtime Execution Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["User Chat Turn"]
        PL["Plan-Execute Loop"]
    end

    subgraph "Code Entity Space"
        NL --> S["AgentRuntimeService"]
        S --> R["AgentRuntime"]
        PL --> G["GeneralChatAgent"]
        G --> E["RuntimeExecutors"]
        E --> C["CompletionLifecycle"]
    end
```
Sources: [apps/server/src/services/agent/index.ts:1-1]()

For details, see [Agent Runtime and Execution Engine](#4.6).

Sources: [apps/server/src/services/agent/index.ts:1-1]()

---

## Agent Tracing and Observability (4.7)

The `packages/agent-tracing` package records `ExecutionSnapshot` data via `S3SnapshotStore`, offering step-by-step trace viewers, CLI trace inspection, and replay utilities for debugging runs.

For details, see [Agent Tracing and Observability](#4.7).

Sources: [packages/database/src/schemas/index.ts]()

---

## Bot Channels and Platform Integration (4.8)

External platform integrations (WeChat, QQ, Feishu/Lark, LINE, iMessage) are managed through `AgentBridgeService`, `BotMessageRouter`, and platform-specific chat adapters with webhook callbacks.

For details, see [Heterogeneous Agents and Claude Code](#4.9).

Sources: [apps/server/src/services/bot/BotMessageRouter/handlers.ts:1-158]()

---

## Heterogeneous Agents and Claude Code (4.9)

The `heterogeneous-agents` package integrates external agent CLIs (ClaudeCode, Codex, Trae) via adapters, `spawnAgent`, `resolveCliCommand`, `HeterogeneousAgentCtr`, and the hetero CLI bridge.

For details, see [Heterogeneous Agents and Claude Code](#4.9).

Sources: [packages/heterogeneous-agents/]()

---

## Agent Tasks and Task Lifecycle (4.10)

The task system manages complex objectives via `TaskService` CRUD, subtask planning, dependencies, and `TaskLifecycleService` topic-completion automation, surfaced in the `AgentTasks` UI.

For details, see [Agent Tasks and Task Lifecycle](#4.10).

Sources: [packages/database/src/schemas/index.ts]()

---

## Verification and Delivery Checks (Verify) (4.11)

The Verify/Delivery Checker subsystem validates outputs against criteria/rubrics using verify runs, reports, and auto-repair strategies, including acceptance aggregates and review loops.

For details, see [Verification and Delivery Checks (Verify)](#4.11).

Sources: [packages/database/src/schemas/index.ts]()

---

## Goal Graph System (4.12)

The Goal Graph feature handles long-horizon planning via `GoalService` CRUD, `goalGraph` schemas, `decideNextMove` planning logic, and the `ProcessControl` graph UI.

For details, see [Goal Graph System](#4.12).

Sources: [packages/database/src/schemas/index.ts]()

---

## Chaos Engineering (achaos) (4.13)

Resilience testing is handled via `@achaos/*` packages, establishing experiment/effect/oracle contracts, runner lifecycles, database mutation/rollback ports, and process injection scenarios under `.agents/chaos/`.

For details, see [Chaos Engineering (achaos)](#4.13).

Sources: [packages/database/src/schemas/index.ts]()

---

