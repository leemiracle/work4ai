<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 3 Agent Sessions · fetched 2026-11-19 -->

# Agent Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/task-agent-discovery.md](docs/task-agent-discovery.md)
- [docs/tools/task.md](docs/tools/task.md)
- [packages/coding-agent/DEVELOPMENT.md](packages/coding-agent/DEVELOPMENT.md)
- [packages/coding-agent/src/prompts/tools/task.md](packages/coding-agent/src/prompts/tools/task.md)
- [packages/coding-agent/src/sdk.ts](packages/coding-agent/src/sdk.ts)
- [packages/coding-agent/src/session/agent-session-types.ts](packages/coding-agent/src/session/agent-session-types.ts)
- [packages/coding-agent/src/session/agent-session.ts](packages/coding-agent/src/session/agent-session.ts)
- [packages/coding-agent/src/task/executor.ts](packages/coding-agent/src/task/executor.ts)
- [packages/coding-agent/src/task/index.ts](packages/coding-agent/src/task/index.ts)
- [packages/coding-agent/src/task/model-approval.ts](packages/coding-agent/src/task/model-approval.ts)
- [packages/coding-agent/src/task/persisted-revive.ts](packages/coding-agent/src/task/persisted-revive.ts)
- [packages/coding-agent/src/task/settings.ts](packages/coding-agent/src/task/settings.ts)
- [packages/coding-agent/src/task/structured-subagent.ts](packages/coding-agent/src/task/structured-subagent.ts)
- [packages/coding-agent/src/task/types.ts](packages/coding-agent/src/task/types.ts)
- [packages/coding-agent/src/tools/index.ts](packages/coding-agent/src/tools/index.ts)
- [packages/coding-agent/test/task/executor-pass-through.test.ts](packages/coding-agent/test/task/executor-pass-through.test.ts)
- [packages/coding-agent/test/task/model-approval.test.ts](packages/coding-agent/test/task/model-approval.test.ts)
- [packages/coding-agent/test/task/persisted-revive.test.ts](packages/coding-agent/test/task/persisted-revive.test.ts)
- [packages/coding-agent/test/task/structured-subagent.test.ts](packages/coding-agent/test/task/structured-subagent.test.ts)
- [packages/coding-agent/test/task/task-batch.test.ts](packages/coding-agent/test/task/task-batch.test.ts)
- [packages/coding-agent/test/task/task-schema.test.ts](packages/coding-agent/test/task/task-schema.test.ts)
- [packages/coding-agent/test/task/wire-schema.test.ts](packages/coding-agent/test/task/wire-schema.test.ts)
- [packages/coding-agent/test/tools/index.test.ts](packages/coding-agent/test/tools/index.test.ts)
- [packages/coding-agent/test/tools/schema-validation.test.ts](packages/coding-agent/test/tools/schema-validation.test.ts)

</details>



## Purpose and scope

An agent session is the shared lifecycle and state-management abstraction used across interactive, print, and RPC run modes. `AgentSession` encapsulates agent-state access, event subscriptions with session persistence, model and thinking-level management, compaction, and session switching and branching; each run mode adds its own I/O layer [packages/coding-agent/src/session/agent-session.ts:1-14](). This parent page outlines how session concerns fit together and links to the pages covering their implementation.

Sources: packages/coding-agent/src/session/agent-session.ts:1-14

## Core Concepts

A session connects the agent core to the coding-agent runtime. The SDK imports `Agent`, `AgentEvent`, and `AgentMessage` from `@oh-my-pi/pi-agent-core`, while `AgentSession` is described as the shared abstraction across run modes [packages/coding-agent/src/sdk.ts:2-14](), [packages/coding-agent/src/session/agent-session.ts:1-14](). Session state and conversation context are shaped by related concerns: lifecycle operations determine which session is active, persistence preserves session data, and context management keeps the conversation usable as it grows. For details, see [Session Lifecycle](#3.1), [Session Persistence](#3.2), and [Context Management and Compaction](#3.3).

System prompts and guidance influence what the agent sees and how it proceeds; recovery and message-pipeline concerns shape how turns are dispatched and resumed. These topics are covered in [System Prompts](#3.4), [Retry, Fallback and Turn Recovery](#3.5), [Advisors and Autonomous Guidance](#3.6), and [Handoff and Message Pipeline](#3.7) [packages/coding-agent/src/session/agent-session.ts:1-14]().

Sources: packages/coding-agent/src/session/agent-session.ts:1-14; packages/coding-agent/src/sdk.ts:2-14

## Natural Language Space to Code Entity Space

### Diagram 1: Session responsibilities and core entities

The diagram associates the session-level responsibilities named in `AgentSession` with the session class and the agent-core types it imports [packages/coding-agent/src/session/agent-session.ts:1-14](), [packages/coding-agent/src/session/agent-session.ts:23-48]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        "LifecycleAndSharedSessionState" --> "AgentSession"
        "ConversationEvents" --> "AgentEvent"
        "AgentMessages" --> "AgentMessage"
        "SessionPersistence" --> "AgentSession"
        "ModelAndContextManagement" --> "AgentSession"
    end
    subgraph "CodeEntitySpace"
        "AgentSession" --> "packages/coding-agent/src/session/agent-session.ts"
        "AgentEvent" --> "@oh-my-pi/pi-agent-core"
        "AgentMessage" --> "@oh-my-pi/pi-agent-core"
        "Agent" --> "@oh-my-pi/pi-agent-core"
    end
```

Sources: packages/coding-agent/src/session/agent-session.ts:1-14; packages/coding-agent/src/session/agent-session.ts:23-48

### Diagram 2: Session runtime and delegated agent execution

The SDK imports the agent-core `Agent`, while the task executor imports `createAgentSession` and the `AgentSession` type to support subagent execution. This connects the natural-language concepts of a session runtime and delegated work to the code entities that appear in those files [packages/coding-agent/src/sdk.ts:2-14](), [packages/coding-agent/src/task/executor.ts:64-76]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        "CreateACodingAgentSession" --> "createAgentSession"
        "RunAnAgentCore" --> "Agent"
        "DelegateWorkToASubagent" --> "runSubprocess"
        "RepresentASubagentSession" --> "AgentSession"
    end
    subgraph "CodeEntitySpace"
        "createAgentSession" --> "packages/coding-agent/src/sdk.ts"
        "Agent" --> "@oh-my-pi/pi-agent-core"
        "runSubprocess" --> "packages/coding-agent/src/task/executor.ts"
        "AgentSession" --> "packages/coding-agent/src/session/agent-session.ts"
    end
    "packages/coding-agent/src/task/executor.ts" --> "createAgentSession"
    "packages/coding-agent/src/task/executor.ts" --> "AgentSession"
```

Sources: packages/coding-agent/src/sdk.ts:2-14; packages/coding-agent/src/task/executor.ts:64-76

## Session topics

| Topic | Role in the session model | Details |
|---|---|---|
| Lifecycle | Covers creation, resumption, continuation, branching, and forking. | For details, see [Session Lifecycle](#3.1). |
| Persistence | Covers stored session state, artifacts, recovery, and export. | For details, see [Session Persistence](#3.2). |
| Context | Covers context limits, compaction, and overflow handling. | For details, see [Context Management and Compaction](#3.3). |
| Prompt and guidance | Covers system prompts, advisors, and autonomous guidance. | For details, see [System Prompts](#3.4) and [Advisors and Autonomous Guidance](#3.6). |
| Turn and message handling | Covers retries, fallback, recovery, handoff, and message preparation. | For details, see [Retry, Fallback and Turn Recovery](#3.5) and [Handoff and Message Pipeline](#3.7). |

Sources: packages/coding-agent/src/session/agent-session.ts:1-14; packages/coding-agent/src/sdk.ts:2-14

## Summary of Child Pages

For implementation details, consult the child pages:

- **3.1 Session Lifecycle** — Creation, resumption, continuation, branching, and forking.
- **3.2 Session Persistence** — JSONL storage, artifacts, real-time saving, crash recovery, blob store, and export.
- **3.3 Context Management and Compaction** — Token thresholds, compaction strategies, context promotion, and overflow recovery.
- **3.4 System Prompts** — Prompt construction, context files, skills, rules, templates, and customization.
- **3.5 Retry, Fallback and Turn Recovery** — `TurnRecovery`, retry classification, backoff, fallback chains, and replay safety.
- **3.6 Advisors and Autonomous Guidance** — `AdvisorRuntime`, advisors, watchdogs, transcript recording, and emission guards.
- **3.7 Handoff and Message Pipeline** — Handoff generation, session messages, steering, interjections, and message normalization.

Sources: packages/coding-agent/src/session/agent-session.ts:1-14

---

