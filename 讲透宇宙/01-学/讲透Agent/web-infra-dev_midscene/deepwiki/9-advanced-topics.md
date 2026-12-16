<!-- source: DeepWiki mcp.deepwiki.com · repo web-infra-dev/midscene · page 9 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)

</details>





This section documents advanced features, extension points, and specialized capabilities in Midscene designed for power users and contributors. These topics go beyond basic automation workflows and cover customization, debugging, performance optimization, and low-level control mechanisms.

**Scope**: This page focuses on advanced runtime features, extension APIs, and internal mechanisms. For information about:
- Basic Agent methods and interaction patterns, see [Core Agent API Methods](#6.1)
- Platform-specific implementation details, see [Platform Integrations](#5)
- Testing infrastructure and evaluation, see [Testing Infrastructure and Quality Assurance](#10.2)
- Build and development setup, see [Development Infrastructure](#10)

---

## Custom Actions and Extensibility

Midscene's action space is fully extensible. You can define custom actions that integrate seamlessly with AI planning and task execution, allowing platform-specific or domain-specific automation capabilities.

### The `defineAction` Pattern

Custom actions are defined using the `defineAction` utility, which produces a `DeviceAction` object. Each action specifies its name, a description for the AI, a parameter schema (using Zod), and the execution logic in the `call` function. [packages/core/src/types.ts:281-286]()

The `Agent` class aggregates these actions into a `fullActionSpace`. [packages/core/src/agent/agent.ts:232]() During execution, the `TaskBuilder` identifies required actions by matching the AI's `PlanningAction` type against the registered `DeviceAction` names. [packages/core/src/agent/tasks.ts:148-154](), [packages/core/src/agent/task-builder.ts:222]()

### Custom Action Integration Flow

Title: Action Space and Planning Integration
```mermaid
graph TB
    subgraph "Code Entity Space"
        Interface["AbstractInterface<br/>actionSpace()"]
        DefineAction["defineAction()<br/>(packages/core/src/device/index.ts)"]
        CustomAction["DeviceAction<br/>name, paramSchema, call"]
        FullSpace["fullActionSpace[]<br/>(packages/core/src/agent/agent.ts)"]
        TaskExecutor["TaskExecutor<br/>(packages/core/src/agent/tasks.ts)"]
        TaskBuilder["TaskBuilder<br/>(packages/core/src/agent/task-builder.ts)"]
    end

    subgraph "Natural Language Space"
        AIModel["AI Model<br/>Selects action by name"]
        PlanningAction["PlanningAction<br/>(packages/core/src/types.ts)"]
    end

    Interface --> CustomAction
    DefineAction --> CustomAction

    CustomAction --> FullSpace
    FullSpace --> TaskExecutor

    TaskExecutor -.-> AIModel
    AIModel --> PlanningAction

    PlanningAction --> TaskBuilder
    TaskBuilder --> CustomAction
```

Sources: [packages/core/src/agent/agent.ts:232](), [packages/core/src/agent/tasks.ts:148-154](), [packages/core/src/agent/task-builder.ts:222](), [packages/core/src/types.ts:281-286]()

For details, see [Custom Actions and Extensibility](#9.1).

---

## Conversation History and Error Recovery

Midscene manages complex, multi-step tasks through a persistent `ConversationHistory` and automated replanning loops.

### ConversationHistory and Replanning

The `ConversationHistory` class maintains the state of the interaction, including previous messages, memories, and pending feedback for the next planning round. [packages/core/src/ai-model/conversation-history.ts:8-15]() It also tracks `subGoals` and `historicalLogs` to maintain context across turns. [packages/core/src/ai-model/conversation-history.ts:10-12]() The `TaskExecutor` uses feedback mechanisms to aggregate execution results into a format the model can use for the next step, often truncated via `truncatePlanningFeedback` to fit context windows. [packages/core/src/agent/tasks.ts:87-94]()

When the `TaskExecutor` runs an AI-driven action, it monitors for failures. If a task fails or the goal isn't met, the replanning cycle allows the model to adjust its strategy. The `replanningCycleLimit` determines how many times the agent will attempt to re-plan. [packages/core/src/agent/agent.ts:251-257](), [packages/core/src/agent/tasks.ts:114]()

**Replanning Cycle Limits**:
- The `replanningCycleLimit` can be configured via the `AgentOpt` constructor option. [packages/core/src/agent/agent.ts:251-252]()
- The default value is resolved from environment variables (`MIDSCENE_REPLANNING_CYCLE_LIMIT`) or model-specific defaults. [packages/core/src/agent/agent.ts:251-257](), [packages/core/src/agent/tasks.ts:79]()

Sources: [packages/core/src/agent/tasks.ts:87-94](), [packages/core/src/agent/agent.ts:251-257](), [packages/core/src/ai-model/conversation-history.ts:8-21]()

For details, see [Conversation History and Error Recovery](#9.2).

---

## Context Freezing and Page State Management

Context freezing ensures that multiple AI operations are performed against a consistent snapshot of the UI, preventing issues caused by dynamic page changes during a sequence of commands.

### freeze/unfreeze API

The `Agent` class allows developers to manually control context capture via `frozenUIContext`. [packages/core/src/agent/agent.ts:212]() When context is frozen (indicated by `_isFrozen` in `UIContext`), the agent bypasses new screenshot/metadata retrieval and uses the stored `UIContext` for all subsequent operations until unfrozen. [packages/core/src/types.ts:146-179]()

Sources: [packages/core/src/agent/agent.ts:212](), [packages/core/src/types.ts:146-179]()

For details, see [Context Freezing and Page State Management](#9.3).

---

## Observability and Debugging

Midscene provides detailed telemetry for AI interactions and execution performance.

### AI Call Profiling and Observability

The system tracks token usage and timing for every AI request via the `AIUsageInfo` structure. [packages/core/src/types.ts:36-58]()
- `prompt_tokens`, `completion_tokens`: Token consumption breakdown. [packages/core/src/types.ts:37-38]()
- `intent`: Semantic intent of the model call, such as `default`, `planning`, or `insight`. [packages/core/src/types.ts:49-51]()
- `reasoning_content`: Captured for models supporting internal thought processes. [packages/core/src/types.ts:220]()

The `MetricsCollector` aggregates these snapshots to provide instance-level metrics like `totalTokens` and `byIntent` breakdowns. [packages/core/src/agent/metrics.ts:59-95]()

### Logging and Wrappers

Midscene supports `createOpenAIClient` within the model configuration to wrap the OpenAI client instance for integrating tools like LangSmith or Langfuse. [packages/core/src/ai-model/service-caller/index.ts:178]() Debugging can be enabled via environment variables such as `MIDSCENE_LANGSMITH_DEBUG` or `MIDSCENE_LANGFUSE_DEBUG`. [packages/shared/src/env/types.ts:19-20]() The internal `debug` and `warn` loggers are initialized using `getDebug`. [packages/core/src/agent/agent.ts:114-115]()

Sources: [packages/core/src/types.ts:36-58](), [packages/core/src/agent/metrics.ts:59-95](), [packages/core/src/agent/agent.ts:114-115](), [packages/core/src/ai-model/service-caller/index.ts:178](), [packages/shared/src/env/types.ts:19-20]()

For details, see [Observability and Debugging](#9.4).

---

## Browser-Specific Features

For web environments, Midscene provides specialized handling for browser-native events and interactions.

### File Chooser Management

The `withFileChooser` utility allows the agent to handle file upload dialogs by intercepting file chooser events on the `AbstractInterface`. [packages/core/src/agent/tasks.ts:98]() Users can specify files via the `fileChooserAccept` option in `AiActOptions`. [packages/core/src/agent/agent.ts:119]()

### Interface Capabilities
The `AbstractInterface` provides methods specifically for browser-based agents, such as `registerFileChooserListener` and `evaluateJavaScript`. [packages/core/src/device/index.ts:199-210]() Implementation checks like `assertModelFamilyForNonWebContext` ensure models are correctly configured for different platform types. [packages/core/src/agent/agent.ts:243-249]()

Sources: [packages/core/src/agent/tasks.ts:98](), [packages/core/src/agent/agent.ts:119](), [packages/core/src/device/index.ts:199-210](), [packages/core/src/agent/agent.ts:243-249]()

For details, see [Browser-Specific Features](#9.5).

---

## Coordinate Systems and Transformations

Midscene operates across multiple coordinate spaces: the physical screen, logical pixels (CSS), and the shrunk screenshot space used for AI processing to optimize token usage.

### Transformation Pipeline

The `UIContext` stores the `shrunkShotToLogicalRatio`, which is calculated based on the device pixel ratio (DPR) and the `screenshotShrinkFactor`. [packages/core/src/types.ts:162-178]() This ratio is critical for mapping coordinates from a processed screenshot back to logical coordinates for device interaction. [packages/core/src/types.ts:175-177]()

Title: Coordinate Transformation Pipeline
```mermaid
graph LR
    subgraph "Model Space"
        Bbox["bbox: [x1, y1, x2, y2]<br/>(packages/core/src/types.ts)"]
    end

    subgraph "Core Transformation"
        Shrunk["Shrunk Screenshot Space"]
        Ratio["shrunkShotToLogicalRatio<br/>(packages/core/src/types.ts)"]
    end

    subgraph "Execution Space"
        Logical["Logical Coordinates"]
        Action["DeviceAction.call<br/>(packages/core/src/agent/tasks.ts)"]
    end

    Bbox --> Shrunk
    Shrunk -->|"divide by Ratio"| Logical
    Logical --> Action
```

Sources: [packages/core/src/types.ts:162-178](), [packages/core/src/agent/tasks.ts:148-154]()

For details, see [Coordinate Systems and Transformations](#9.6).

---

