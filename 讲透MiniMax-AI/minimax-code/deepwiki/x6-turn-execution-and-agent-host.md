<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · extra page Turn Execution and Agent Host · fetched 2026-12-14 -->

# Turn Execution and Agent Host

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-modules/context-manager/src/index.ts](packages/agent-modules/context-manager/src/index.ts)
- [packages/agent-modules/context-manager/src/provider-budget.ts](packages/agent-modules/context-manager/src/provider-budget.ts)
- [packages/agent-modules/context-manager/test/provider-budget.test.ts](packages/agent-modules/context-manager/test/provider-budget.test.ts)
- [packages/config/test/context-management-config.test.ts](packages/config/test/context-management-config.test.ts)
- [packages/local-runtime-v2/src/service/model-system/contracts.ts](packages/local-runtime-v2/src/service/model-system/contracts.ts)
- [packages/local-runtime-v2/src/service/turn-system/execution/reminder/session-identity-reminder.ts](packages/local-runtime-v2/src/service/turn-system/execution/reminder/session-identity-reminder.ts)
- [packages/local-runtime-v2/src/service/turn-system/production-composition.ts](packages/local-runtime-v2/src/service/turn-system/production-composition.ts)
- [packages/local-runtime/test/unit/turn-reminder-context.test.ts](packages/local-runtime/test/unit/turn-reminder-context.test.ts)

</details>



This page covers the architecture, implementation, and data flow of turn execution and the agent host within `packages/local-runtime-v2/src/service/turn-system/agent-host/` [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts](). It details how incoming user requests are assembled, prepared, executed via the runner, and monitored using runtime reminders and execution budgets.

---

## 1. Turn Execution Architecture and `LocalRuntimeTurnExecutor`

The agent host coordinates turn execution through `LocalRuntimeTurnExecutor`, which orchestrates lease verification, input preparation, permission gates, tool resolution, and turn outcome tracking [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts]().

When a turn is invoked, the executor relies on a preparation source—specifically `NativeLocalTurnExecutionPreparationSource`—to translate raw session snapshots, user inputs, and attached assets into runner-ready representations [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-execution-preparation.ts]().

```mermaid
graph TD
    sub5["Natural Language: Turn Request"]
    sub6["Code Entity: LocalRuntimeTurnExecutor"]
    sub7["Natural Language: Preparation & Tool Binding"]
    sub8["Code Entity: NativeLocalTurnExecutionPreparationSource"]

    CLI["ClientRequest"] -->|"Execute Turn"| Executor["LocalRuntimeTurnExecutor"]
    Executor --> Preparation["NativeLocalTurnExecutionPreparationSource"]
    Preparation --> Preparer["LocalTurnInputPreparer"]
    Preparer --> Runner["PiTurnRunner"]
    
    sub5 --> CLI
    sub6 --> Executor
    sub7 --> Preparation
    sub8 --> Preparer
```
*Diagram 1: Turn execution lifecycle bridging request handling to `LocalRuntimeTurnExecutor`.*

Sources: [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts](), [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-execution-preparation.ts]()

---

## 2. Turn Assembly and Preparation

Turn input preparation is handled by `LocalTurnInputPreparer` defined in `local-turn-input-preparation.ts` [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-input-preparation.ts](). This class owns:
- **FIFO attachment mapping**: Materializing file uploads and inline media assets (`LocalTurnPreparedAttachment`) [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-input-preparation.ts]().
- **Capability selection**: Resolving desktop features and browser assets (`AgentHostBrowserAsset`) [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-input-preparation.ts]().
- **Reminder ordering**: Assembling background tasks and system prompt injections via `LocalTurnReminderFacts` [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-input-preparation.ts]().

```mermaid
graph TD
    sub9["Natural Language: Prompt & Assets"]
    sub10["Code Entity: LocalTurnInputPreparer"]
    sub11["Natural Language: System & Background Reminders"]
    sub12["Code Entity: NativeLocalTurnExecutionPreparationSource"]

    RawInput["RawUserInputAndAttachments"] -->|Materialize| Preparer["LocalTurnInputPreparer"]
    Preparer --> Reminders["LocalTurnReminderFacts"]
    Reminders --> SystemBlock["SystemReminderInjection"]
    Preparer --> Output["PreparedLocalTurnInput"]

    sub9 --> RawInput
    sub10 --> Preparer
    sub11 --> Reminders
    sub12 --> Output
```
*Diagram 2: Input assembly pipeline connecting raw request inputs to `LocalTurnInputPreparer`.*

Sources: [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-input-preparation.ts](), [packages/local-runtime-v2/src/service/turn-system/agent-host/assembly/local-turn-execution-preparation.ts]()

---

## 3. Runner and Turn Outcome

The runner stage delegates execution to the underlying Pi agent infrastructure. It handles streaming LLM responses, tool executions, and intercepting runtime events.

Key outcome contracts are managed by `turn-outcome.ts` and committed via history writers [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts](). The execution pipeline validates state transitions using turn commit pipelines (`TurnCommitPipeline`), throwing terminal errors (`LocalRuntimeTerminalError`, `AgentTerminalConfirmationError`) if policy or execution validation fails [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts]().

Sources: [packages/local-runtime-v2/src/service/turn-system/agent-host/execution/executor.test.ts]()

---

## 4. Reminders and Execution Budget

The agent host enforces execution time limits and session continuity using specialized runtime hooks.

### Execution Budget Reminders
`createExecutionBudgetReminder` tracks remaining execution time against deadlines and injects temporal warnings into model requests [packages/local-runtime-v2/src/service/turn-system/agent-host/runner/execution-budget-reminder.ts](). It uses fractional thresholds (`BUDGET_FRACTION_THRESHOLDS = [0.5, 0.25, 0.1]`) and a final window (`FINAL_WINDOW_MS = 120_000`) to emit warnings without spamming request tokens [packages/local-runtime-v2/src/service/turn-system/agent-host/runner/execution-budget-reminder.ts]().

```typescript
// Example hook creation signature from execution-budget-reminder.ts
export function createExecutionBudgetReminder(
  executionDeadlineAtMs: number | undefined,
  nowMs: () => number = Date.now,
  canAppend?: ExecutionBudgetReminderAdmission,
  logger?: Pick<PiTurnRunnerLogger, 'info'>,
): PiBeforeLlmCallHook | undefined
```
*Reference: [packages/local-runtime-v2/src/service/turn-system/agent-host/runner/execution-budget-reminder.ts]()*

### Session Identity Reminders
`createSessionIdentityReminderHook` ensures that session IDs remain present in the model-visible context, appending a marker when prior history has been compacted away [packages/local-runtime-v2/src/service/turn-system/execution/reminder/session-identity-reminder.ts](). It validates against `SESSION_IDENTITY_REMINDER_CUSTOM_TYPE` and checks message inclusion via `messagesCarrySessionId` and `fitsReminderInFinalRequest` [packages/local-runtime-v2/src/service/turn-system/execution/reminder/session-identity-reminder.ts:14-36]().

Sources: [packages/local-runtime-v2/src/service/turn-system/agent-host/runner/execution-budget-reminder.ts](), [packages/local-runtime-v2/src/service/turn-system/execution/reminder/session-identity-reminder.ts]()

---

