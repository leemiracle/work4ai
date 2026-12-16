<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Safety Mechanisms · fetched 2026-11-19 -->

# Safety Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.fr.md](docs/README.fr.md)
- [docs/README.ja-JP.md](docs/README.ja-JP.md)
- [docs/README.ko-KR.md](docs/README.ko-KR.md)
- [docs/README.md](docs/README.md)
- [docs/README.ru-RU.md](docs/README.ru-RU.md)
- [docs/README.vi.md](docs/README.vi.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)

</details>



This page documents the safety mechanisms implemented in the Minecraft bot's autonomous decision-making system to ensure robust operation, preventing infinite loops, resource exhaustion, and unrecoverable error states. These mechanisms provide safeguards at multiple layers including LLM interaction, action execution, memory management, event processing, and JavaScript planning.

For background on the brain's architecture and event processing, see [4.1.1 Brain Architecture](). For details on action execution, refer to [4.1.3 Action System]().

---

## No-Action Follow-up Budget

The no-action follow-up budget mechanism ensures the bot does not get stuck in repetitive evaluation-only turns without taking meaningful actions. It enforces a limited budget for such follow-up turns and generates alerts when the budget is exhausted.

### Budget Parameters

| Parameter           | Value | Purpose                                  |
|---------------------|-------|------------------------------------------|
| Default Budget      | 3     | Initial budget per session (`NO_ACTION_FOLLOWUP_BUDGET_DEFAULT`) |
| Maximum Budget      | 8     | Hard upper limit for manual budget increases (`NO_ACTION_FOLLOWUP_BUDGET_MAX`) |
| Budget Source       | `brain:no_action_followup` | Source ID for synthetic follow-up events (`NO_ACTION_FOLLOWUP_SOURCE_ID`) |
| Budget Alert Source | `brain:no_action_budget`  | Source ID for budget exhaustion alerts (`NO_ACTION_BUDGET_ALERT_SOURCE_ID`) |

All constants are defined in `services/minecraft/src/cognitive/conscious/brain.ts` [services/minecraft/src/cognitive/conscious/brain.ts:218-234]().

### Budget Lifecycle State Machine

Title: "No-Action Follow-up Budget State Machine"
```mermaid
stateDiagram-v2
    state "NoActionBudgetState" as NAB {
        [*] --> Active : "Budget=3"
        Active --> Consumed : "Turn ends with 0 actions"
        Consumed --> Active : "Player chat message received"
        Consumed --> Exhausted : "Budget reaches 0"
        Exhausted --> BudgetAlert : "Emit brain:no_action_budget alert"
        BudgetAlert --> Active : "New player input"
        ManualReset --> Active : "setNoActionBudget(n) called"
        Active --> ManualReset
    }
```

*Diagram: No-Action Follow-up Budget State Machine*

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:184-234]()

### Deduction Logic

On turn completion in the `Brain` class [services/minecraft/src/cognitive/conscious/brain.ts:39-47](), if zero actions occurred (excluding explicit `skip()` calls [services/minecraft/src/cognitive/action/llm-actions.ts:50-55]()), then:

1. The remaining budget is checked; if zero, a `brain:no_action_budget` alert event is emitted to indicate budget exhaustion [services/minecraft/src/cognitive/conscious/brain.test.ts:213-225]().
2. If the budget is still positive and repeated stagnation (evaluation-only turns without state changes) is below limit (`NO_ACTION_STAGNATION_REPEAT_LIMIT = 2`), the budget is decremented, and a synthetic follow-up event of source `brain:no_action_followup` is enqueued to prompt the bot to try a new action approach.
3. This prevents endless cycles of repeated evaluation without meaningful state changes.

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:39-47](), [services/minecraft/src/cognitive/action/llm-actions.ts:50-55](), [services/minecraft/src/cognitive/conscious/brain.test.ts:213-225]()

### Budget Reset Conditions

The follow-up budget resets to the default:

* When the bot processes a player chat message (`chat_message` perception event), signaling fresh external input [services/minecraft/src/cognitive/conscious/brain.test.ts:243-255]().
* Via manual reset calls from the JavaScriptPlanner's sandbox environment (`setNoActionBudget(n)`) for programmatic control [services/minecraft/src/cognitive/conscious/js-planner.test.ts:138-143]().

Sources: [services/minecraft/src/cognitive/conscious/brain.test.ts:243-255](), [services/minecraft/src/cognitive/conscious/js-planner.test.ts:138-143]()

### Runtime Access Via JavaScript Planner

The no-action budget state is exposed read-only in the JavaScriptPlanner sandbox global descriptor as `noActionBudget` (`NoActionBudgetState`). The planner also has access to the `setNoActionBudget(n)` method to clamp and adjust the budget manually, as well as `getNoActionBudget()` to fetch the current state [services/minecraft/src/cognitive/conscious/js-planner.test.ts:132-148](), [services/minecraft/src/cognitive/conscious/brain.ts:184-188]().

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:184-234](), [services/minecraft/src/cognitive/conscious/js-planner.test.ts:132-148]()

---

## Error Burst Guard

The error burst guard monitors LLM execution errors, such as JS syntax errors or runtime exceptions in generated code, over a sliding window of recent turns. Upon detecting an error burst, the guard halts the bot's autonomous execution by forcing a controlled shutdown.

### Guard Parameters

| Parameter         | Value     | Purpose                                     |
|-------------------|-----------|---------------------------------------------|
| Error Threshold   | 3 errors  | Max errors in window to trigger guard (`ERROR_BURST_THRESHOLD`) |
| Sliding Window Size | 5 turns  | Number of turns considered (`ERROR_BURST_WINDOW_TURNS`)          |
| Guard Source      | `brain:error_burst_guard` | Source ID for guard alert (`ERROR_BURST_GUARD_SOURCE_ID`) |

Defined in [services/minecraft/src/cognitive/conscious/brain.ts:237-239]().

### Error Detection Flowchart

Title: "Error Burst Guard Activation Workflow"
```mermaid
graph TD
    TurnComplete["Brain Turn Completes"] --> CheckErrorLogs["Inspect LlmLogEntry for errors"]
    CheckErrorLogs --> CountErrors["Count errors in last 5 turns"]
    CountErrors --> ThresholdCheck{"Error count >= 3?"}
    ThresholdCheck -- "No" --> NormalOperation["Continue normal processing"]
    ThresholdCheck -- "Yes" --> ActivateGuard["Activate ErrorBurstGuardState"]
    ActivateGuard --> EnqueueAlert["Enqueue error burst alert event"]
    EnqueueAlert --> InjectGuardPrompt["Inject guard instructions on next turn"]
    InjectGuardPrompt --> MandateGiveUp["Force tool call: giveUp(reason)"]
```

*Diagram: Error Burst Guard Activation Workflow*

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:190-197, 237-239]()

### Mandatory Response and Prompt Injection

When the error guard is active, the brain's `generateBrainSystemPrompt` method includes directives for the LLM to perform a `giveUp` tool call [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.ts:148](). The `giveUp` tool is implemented in [services/minecraft/src/cognitive/action/llm-actions.ts:41-48]().

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:190-197](), [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.ts:148](), [services/minecraft/src/cognitive/action/llm-actions.ts:41-48]()

---

## LLM Timeout Guards

To prevent the bot from hanging indefinitely on slow or unresponsive LLM provider APIs, the system enforces request-level timeouts on all LLM calls.

### Timeout Architecture Diagram

Title: "LLM Provider Call Timeout Mechanism"
```mermaid
graph LR
    TurnStart["Brain Turn Start"] --> LLMCall["LLMAgent.callLLM()"]
    LLMCall --> AbortSignal["Create AbortController.signal"]
    AbortSignal --> TimeoutSet["Set timeout: DEFAULT_LLM_ATTEMPT_TIMEOUT_MS (60s)"]
    TimeoutSet --> xsaiGenerate["Invoke xsai generateText()"]
    xsaiGenerate -- "Success" --> ScriptProcess["Process generated script"]
    xsaiGenerate -- "Timeout" --> AbortRequest["Abort generation & throw TimeoutError"]
    xsaiGenerate -- "AbortSignal" --> CancelGeneration["User request cancellation"]
```

*Diagram: LLM Provider Call Timeout Mechanism*

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:39-47, 236]()

### Implementation Details

The `LLMAgent` interface [services/minecraft/src/cognitive/conscious/brain.ts:15]() wraps all LLM requests with a timeout of 60 seconds defined by `DEFAULT_LLM_ATTEMPT_TIMEOUT_MS` constant. The `Brain` class coordinates the turn lifecycle to remain responsive even if the LLM is slow or unresponsive.

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:15, 39-47, 236]()

---

## Action Queue Capacity Limits

The control action queue in the brain enforces strict limits on queued actions to avoid unbounded growth in complexity and maintain controllability.

### Queue Capacity Parameters

| Parameter           | Value | Purpose                                |
|---------------------|-------|----------------------------------------|
| Total Capacity      | 5     | Maximum control actions queued (`MAX_QUEUED_CONTROL_ACTIONS`) |
| Executing Slot      | 1     | Single action currently executing       |
| Pending Slots       | 4     | Number of actions pending execution (`MAX_PENDING_CONTROL_ACTIONS`) |
| Recent History Limit | 20    | Retain last 20 actions for context      |

Defined in [services/minecraft/src/cognitive/conscious/brain.ts:229-231]().

### Control Action Queue Management Diagram

Title: "Control Action Queue Capacity Enforcement"
```mermaid
graph TD
    subgraph ControlActionQueue["ActionQueueSnapshot"]
        Executing["Executing Slot (1)"]
        Pending["Pending Slots (4)"]
    end
    LLMScriptAction["LLM script: await goToPlayer(...)"] --> CheckCapacity{"Queue size < 5 ?"}
    CheckCapacity -- "Yes" --> EnqueuePending["Enqueue into pending"]
    CheckCapacity -- "No" --> RejectError["Throw ActionError: Queue Full"]
    EnqueuePending --> TaskExecutor["TaskExecutor.executeAction()"]
    TaskExecutor --> Executing
```

*Diagram: Control Action Queue Capacity Enforcement*

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:155-170]()

### Readonly Actions and Reflex Bypass

Certain instantaneous or meta-actions marked with `readonly: true` [services/minecraft/src/libs/mineflayer/action.ts:11]() do **not** consume control action queue slots:

- `followPlayer` and `clearFollowTarget` adjust the reflex subsystem (`reflexManager`) without enqueuing actions [services/minecraft/src/cognitive/action/llm-actions.ts:106-138]().
- `chat` outputs synchronous text without queueing [services/minecraft/src/cognitive/action/llm-actions.ts:28-39]().
- `skip` explicitly signifies no action [services/minecraft/src/cognitive/action/llm-actions.ts:50-55]().

Sources: [services/minecraft/src/libs/mineflayer/action.ts:11](), [services/minecraft/src/cognitive/action/llm-actions.ts:28-55, 106-138]()

---

## Event Queue and Priority Scheduling

The brain's event queue implements priority scheduling to prevent starvation and ensure human interactions get timely attention.

### Event Queue Limits

| Parameter              | Value | Purpose                                  |
|------------------------|-------|------------------------------------------|
| Maximum Queue Length   | 256   | Cap on total events in the queue (`MAX_EVENT_QUEUE_LENGTH`) |
| High-Priority Streak   | 8     | Limit on consecutive high-priority turns (`MAX_CONSECUTIVE_HIGH_PRIORITY_TURNS`) |

Defined in [services/minecraft/src/cognitive/conscious/brain.ts:240-241]().

### Event Priority Tiers

Events are categorized into priority tiers (lower number = higher priority):

| Tier            | Numeric Value | Constant Name                        |
|-----------------|---------------|------------------------------------|
| Urgent Perception | 0           | `EVENT_PRIORITY_URGENT_PERCEPTION` |
| Perception       | 1             | `EVENT_PRIORITY_PERCEPTION`          |
| Feedback         | 2             | `EVENT_PRIORITY_FEEDBACK`            |
| No-Action Follow-up | 3           | `EVENT_PRIORITY_NO_ACTION_FOLLOWUP`  |

Sources: [services/minecraft/src/cognitive/conscious/brain.ts:225-228, 240-241]()

---

## JavaScript Planner Safety

The `JavaScriptPlanner` executes LLM-generated JavaScript code within a sandboxed environment to ensure containment of errors, infinite loops, and malicious code.

### Sandbox Isolation Features

- **Timeout Control**: Each script execution runs with a `timeoutMs` cap to prevent infinite loops [services/minecraft/src/cognitive/conscious/js-planner.ts:22-28]().
- **Action Call Limits**: A maximum of 5 tool calls per turn (`maxActionsPerTurn`) is enforced [services/minecraft/src/cognitive/conscious/js-planner.ts:22-28]().
- **Memory Isolation**: The sandbox runs via `executeSandboxWorker`, providing fresh context and limited globals to protect host state [services/minecraft/src/cognitive/conscious/js-planner-sandbox-runner.ts:1]().
- **State Persistence**: A special `mem` global is exposed for cross-turn memory, decoupled from the Brain instance itself, allowing safe state storage [services/minecraft/src/cognitive/conscious/js-planner.test.ts:177-185]().

Sources: [services/minecraft/src/cognitive/conscious/js-planner.ts:22-28](), [services/minecraft/src/cognitive/conscious/js-planner.test.ts:177-185](), [services/minecraft/src/cognitive/conscious/js-planner-sandbox-runner.ts:1]()

---

# Summary Diagrams Bridging Natural Language Concepts with Code Entities

## Diagram: Safety Mechanisms Overview to Code Entity Mapping

Title: "Safety Mechanisms Architecture to Code Mapping"
```mermaid
graph LR
    NAT["NaturalLanguageSpace"]
    CODE["CodeEntitySpace"]

    NAT --> NO_ACTION["NoActionFollowupBudget"]
    NAT --> ERROR_BURST["ErrorBurstGuard"]
    NAT --> TIMEOUT["LLMTimeoutGuard"]
    NAT --> ACTION_QUEUE["ActionQueueCapacityLimits"]
    NAT --> EVENT_QUEUE["EventQueuePriority"]
    NAT --> JS_PLANNER["JavaScriptPlannerSafety"]

    NO_ACTION --> BRAIN["Brain"]
    NO_ACTION --> BUDGET_STATES["NoActionBudgetState"]
    NO_ACTION --> JS_PLANNER_SANDBOX["JavaScriptPlanner"]

    ERROR_BURST --> BRAIN
    ERROR_BURST --> BRAIN_PROMPTS["generateBrainSystemPrompt"]
    ERROR_BURST --> LLMACTIONS["llm-actions"]

    TIMEOUT --> LLMAgent["LLMAgent"]
    TIMEOUT --> BRAIN

    ACTION_QUEUE --> BRAIN
    ACTION_QUEUE --> TASK_EXECUTOR["TaskExecutor"]
    ACTION_QUEUE --> LLM_ACTIONS["readonly actions"]

    EVENT_QUEUE --> BRAIN

    JS_PLANNER --> JS_PLANNER_CLASS["JavaScriptPlanner"]
    JS_PLANNER --> SANDBOX_RUNNER["executeSandboxWorker"]

    CODE -- "Defines mechanisms in" --> BRAIN
    CODE -- "Implements low-level logic in" --> JS_PLANNER_CLASS
    CODE -- "Exposes tools in" --> LLMACTIONS
```

*Sources: [services/minecraft/src/cognitive/conscious/brain.ts:15-47]()*

## Diagram: No-Action Budget Event Flow Integration

Title: "No-Action Budget Event Flow Sequence"
```mermaid
sequenceDiagram
    participant Player
    participant Brain
    participant EventQueue
    participant LLM

    Player->>Brain: Send chat_message (input event)
    Brain->>NoActionBudgetState: Reset budget to default (3)
    Brain->>EventQueue: Enqueue perception event
    Brain->>LLM: Run turn
    LLM-->>Brain: Generates zero actions
    Brain->>NoActionBudgetState: Deduct budget (now n-1)
    Brain->>EventQueue: If budget > 0, enqueue no_action_followup event
    EventQueue->>Brain: Process follow-up event
    LLM-->>Brain: Attempts new action plan
    Brain->>ActionQueue: Executes planned actions
```

*Sources: [services/minecraft/src/cognitive/conscious/brain.ts:184-188]()*

---

Sources:  
- [services/minecraft/src/cognitive/conscious/brain.ts:15-47, 155-188, 218-241, 236-239]()  
- [services/minecraft/src/cognitive/action/llm-actions.ts:28-55, 41-48, 106-138]()  
- [services/minecraft/src/cognitive/conscious/brain.test.ts:208-255]()  
- [services/minecraft/src/cognitive/conscious/js-planner.ts:22-28]()  
- [services/minecraft/src/cognitive/conscious/js-planner.test.ts:132-185]()  
- [services/minecraft/src/cognitive/conscious/js-planner-sandbox-runner.ts:1]()  
- [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.ts:148]()  
- [services/minecraft/src/libs/mineflayer/action.ts:11]()

---

