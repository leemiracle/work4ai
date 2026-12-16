<!-- source: DeepWiki mcp.deepwiki.com · repo web-infra-dev/midscene · page 4 Core Automation Engine · fetched 2026-11-13 -->

# Core Automation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/report/e2e/detail-panel.yaml](apps/report/e2e/detail-panel.yaml)
- [packages/cli/vitest.config.ts](packages/cli/vitest.config.ts)
- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/index.ts](packages/core/src/agent/index.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/ai-model/index.ts](packages/core/src/ai-model/index.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/common.ts](packages/core/src/common.ts)
- [packages/core/src/constants.ts](packages/core/src/constants.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/src/utils.ts](packages/core/src/utils.ts)
- [packages/core/tests/unit-test/agent-report-html.test.ts](packages/core/tests/unit-test/agent-report-html.test.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/utils.test.ts](packages/core/tests/unit-test/utils.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)
- [packages/core/vitest.config.ts](packages/core/vitest.config.ts)
- [packages/web-integration/vitest.config.ts](packages/web-integration/vitest.config.ts)

</details>



The Core Automation Engine is the central orchestration layer that powers all Midscene platform integrations. It provides a unified abstraction for AI-driven UI automation across web browsers, mobile devices, and desktop applications. This engine handles agent orchestration, AI model coordination, element location, action execution, caching, and reporting.

For platform-specific implementations that use this engine, see [Platform Integrations](#5). For developer-facing APIs built on top of this engine, see [Developer Interfaces and Integration Patterns](#6). For reporting and visualization features, see [Reporting and Visualization](#7).

## Architecture Overview

The core engine consists of several interconnected components that work together to translate natural language instructions into executable UI actions:

```mermaid
graph TB
    subgraph "User Interface Layer"
        UserAPI["User API (Agent methods)"]
    end
    
    subgraph "Core Orchestration"
        Agent["Agent class<br/>packages/core/src/agent/agent.ts"]
        TaskExecutor["TaskExecutor class<br/>packages/core/src/agent/tasks.ts"]
        TaskBuilder["TaskBuilder class<br/>packages/core/src/agent/task-builder.ts"]
    end
    
    subgraph "AI Service Layer"
        Service["Service class<br/>packages/core/src/service/index.ts"]
        AIModels["AI Model Callers<br/>(callAI, createChatClient, etc.)"]
        ModelConfigMgr["ModelConfigManager<br/>(Intent routing)"]
    end
    
    subgraph "Caching & Optimization"
        TaskCache["TaskCache class<br/>packages/core/src/agent/task-cache.ts"]
    end
    
    subgraph "Platform Abstraction"
        AbstractInterface["AbstractInterface<br/>packages/core/src/device/index.ts"]
        ActionSpace["DeviceAction[]<br/>(Action definitions)"]
    end
    
    subgraph "Execution & Reporting"
        ExecutionSession["ExecutionSession class<br/>packages/core/src/agent/execution-session.ts"]
        TaskRunner["TaskRunner class<br/>packages/core/src/task-runner.ts"]
    end
    
    UserAPI --> Agent
    Agent --> TaskExecutor
    Agent --> Service
    Agent --> TaskCache
    
    TaskExecutor --> TaskBuilder
    TaskExecutor --> Service
    TaskExecutor --> ExecutionSession
    ExecutionSession --> TaskRunner
    
    TaskBuilder --> Service
    TaskBuilder --> TaskCache
    TaskBuilder --> AbstractInterface
    
    Service --> AIModels
    AIModels --> ModelConfigMgr
    
    AbstractInterface --> ActionSpace
```

**Key Components:**
- **Agent**: Main entry point providing user-facing API methods such as `aiAct`, `aiTap`, and `aiQuery` [packages/core/src/agent/agent.ts:146-147]().
- **TaskExecutor**: Manages planning/replanning cycles and coordinates with the task runner [packages/core/src/agent/tasks.ts:100-112]().
- **TaskBuilder**: Converts high-level planning actions into concrete executable tasks by resolving parameters and locations [packages/core/src/agent/tasks.ts:148-154]().
- **Service**: Provides AI-powered operations including element location, data extraction, and assertions [packages/core/src/agent/agent.ts:150]().
- **ModelConfigManager**: Routes different task types (planning, insight, default) to appropriate AI models based on intent [packages/core/src/agent/agent.ts:209]().
- **TaskCache**: Manages persistence and matching for planning and location results [packages/core/src/agent/agent.ts:169]().
- **AbstractInterface**: Defines the contract for platform-specific device control and UI context retrieval [packages/core/src/device/index.ts:172-212]().

**Sources:** [packages/core/src/agent/agent.ts:146-209](), [packages/core/src/agent/tasks.ts:100-154](), [packages/core/src/device/index.ts:172-212]()

## Agent Class

The `Agent` class is the primary orchestrator, coordinating all automation activities across the core engine components.

### Constructor and Initialization

```mermaid
graph LR
    Constructor["Agent.constructor()"]
    Interface["AbstractInterface"]
    Options["AgentOpt"]
    
    InitSteps["Initialization Flow"]
    ModelConfig["ModelConfigManager setup"]
    ServiceInit["Service initialization"]
    CacheSetup["TaskCache setup"]
    ExecutorInit["TaskExecutor creation"]
    ReportGen["ReportGenerator setup"]
    
    Constructor --> Interface
    Constructor --> Options
    Constructor --> InitSteps
    
    InitSteps --> ModelConfig
    InitSteps --> ServiceInit
    InitSteps --> CacheSetup
    InitSteps --> ExecutorInit
    InitSteps --> ReportGen
```

The constructor accepts an `AbstractInterface` instance and configuration `AgentOpt` [packages/core/src/agent/agent.ts:146-159](). Key initialization steps:

1.  **Model Configuration**: Creates a `ModelConfigManager` instance from provided config or uses global defaults [packages/core/src/agent/agent.ts:209]().
2.  **Service Layer**: Initializes the AI service with a context retriever derived from the interface [packages/core/src/agent/agent.ts:150]().
3.  **Cache Setup**: Validates cache input and creates `TaskCache` if enabled [packages/core/src/agent/agent.ts:81](), [packages/core/src/agent/agent.ts:169]().
4.  **Task Executor**: Creates the `TaskExecutor` with the agent's service, cache, and provided action space [packages/core/src/agent/agent.ts:158]().
5.  **Reporting**: Sets up `ReportGenerator` to handle execution dumps and HTML report creation [packages/core/src/agent/agent.ts:237]().

For details, see [Agent Architecture and Lifecycle](#4.1).

**Sources:** [packages/core/src/agent/agent.ts:81-237]().

### User-Facing API Methods

The Agent exposes methods for different automation patterns:

| Method | Type | Purpose |
|--------|------|---------|
| `aiAct()` | Auto Planning | Natural language multi-step tasks with automatic planning and execution [packages/core/src/agent/agent.ts:323-370]() |
| `aiTap()` | Instant Action | Locate and tap an element based on a prompt [packages/core/src/agent/agent.ts:475-492]() |
| `aiInput()` | Instant Action | Locate and input text into a UI element [packages/core/src/agent/agent.ts:525-608]() |
| `aiScroll()` | Instant Action | Perform scrolling actions normalized for the target platform [packages/core/src/agent/agent.ts:673-743]() |
| `aiQuery()` | Data Extraction | Extract structured data from the current UI state [packages/core/src/agent/agent.ts:872-884]() |
| `aiAssert()` | Assertion | Verify UI conditions using AI reasoning [packages/core/src/agent/agent.ts:1062-1136]() |
| `aiWaitFor()` | Wait | Wait until a specific UI state or element appears [packages/core/src/agent/agent.ts:1138-1149]() |
| `aiLocate()` | Location | Find specific element coordinates and metadata [packages/core/src/agent/agent.ts:1036-1060]() |

For details, see [Core Agent API Methods](#6.1).

**Sources:** [packages/core/src/agent/agent.ts:323-1149]().

## Task Execution System

### TaskExecutor: Planning and Execution Orchestration

The `TaskExecutor` class manages the core execution loop including planning, replanning, and action execution.

**Key Responsibilities:**
1.  **Replanning Cycles**: Manages the iterative planning loop, respecting `MIDSCENE_REPLANNING_CYCLE_LIMIT` [packages/core/src/agent/tasks.ts:115]().
2.  **Task Conversion**: Coordinates the conversion of high-level plans to executable units via `TaskBuilder` [packages/core/src/agent/tasks.ts:109]().
3.  **Execution Sessions**: Creates `ExecutionSession` to track the state of a specific task sequence [packages/core/src/agent/tasks.ts:157-185]().
4.  **Context Feedback**: Truncates large action outputs (capped at 500 characters) before sending them back to the AI for replanning [packages/core/src/agent/tasks.ts:86-95]().

For details, see [Task Execution and Planning System](#4.4).

**Sources:** [packages/core/src/agent/tasks.ts:86-185]().

### TaskBuilder: Resolving Action Parameters

The `TaskBuilder` class transforms high-level `PlanningAction` objects into executable units. It follows a strategy for element location:

1.  **Plan Hit**: Uses coordinates already identified during the planning phase if available [packages/core/src/agent/tasks.ts:50]().
2.  **AI Locate**: Fallback to vision-based localization via the AI service layer [packages/core/src/agent/agent.ts:1036-1060]().

For details, see [Vision-Based Element Location System](#4.3).

**Sources:** [packages/core/src/agent/tasks.ts:50](), [packages/core/src/agent/agent.ts:1036-1060]().

## AI Model Integration and Service Layer

The AI service layer provides primitives for element location, data extraction, and assertions.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt<br/>'Click the login button'"]
    end

    subgraph "AI Service Layer"
        ServiceLocate["Service.locate()<br/>packages/core/src/service/index.ts"]
        CallAI["callAI()<br/>packages/core/src/ai-model/index.ts"]
    end

    subgraph "Code Entity Space"
        ModelRuntime["ModelRuntime<br/>packages/core/src/ai-model/models.ts"]
        ModelConfig["IModelConfig<br/>@midscene/shared/env"]
    end

    UserPrompt --> ServiceLocate
    ServiceLocate --> CallAI
    CallAI --> ModelRuntime
    ModelRuntime --> ModelConfig
```

-   **Intent Routing**: Routes requests to specific models (e.g., `planning`, `insight`) via `ModelConfigManager` [packages/core/src/agent/agent.ts:209]().
-   **Client Creation**: Uses `createChatClient` to initialize OpenAI-compatible clients with proxy support and timeouts [packages/core/src/ai-model/service-caller/index.ts:154-230]().
-   **Error Handling**: Implements `AIResponseParseError` to preserve usage info and raw responses when AI output fails to parse [packages/core/src/ai-model/index.ts:2]().

For details, see [AI Model Integration and Service Layer](#4.2) and [Intent Routing and Multi-Model Strategy](#4.8).

**Sources:** [packages/core/src/agent/agent.ts:209](), [packages/core/src/ai-model/index.ts:2](), [packages/core/src/ai-model/service-caller/index.ts:154-230]().

## Action Space and Execution

Midscene uses an extensible `ActionSpace` to define what an agent can do on a device.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Action["'Type hello in the search box'"]
    end

    subgraph "Action Routing"
        TaskExecutor["TaskExecutor.getActionSpace()<br/>packages/core/src/agent/tasks.ts"]
    end

    subgraph "Code Entity Space"
        DeviceAction["DeviceAction<br/>packages/core/src/types.ts"]
        DefineAction["defineActionSleep()<br/>packages/core/src/device/index.ts"]
    end

    NL_Action --> TaskExecutor
    TaskExecutor --> DeviceAction
    DeviceAction --> DefineAction
```

-   **Action Definitions**: The `AbstractInterface` defines the available actions via `actionSpace()` [packages/core/src/device/index.ts:177]().
-   **Action Execution**: The `TaskExecutor` coordinates with the interface to execute defined actions [packages/core/src/agent/tasks.ts:101-105]().
-   **Input Primitives**: Devices implement `PointerInputPrimitives`, `KeyboardInputPrimitives`, and `TouchInputPrimitives` to fulfill actions [packages/core/src/device/index.ts:82-136]().

For details, see [Action Space and Device Actions](#4.7).

**Sources:** [packages/core/src/agent/tasks.ts:101-105](), [packages/core/src/device/index.ts:82-177]().

## Caching and Performance

The engine supports caching via `TaskCache` [packages/core/src/agent/agent.ts:169]():
-   **Task Cache**: Caches the sequence of actions for a prompt [packages/core/src/agent/agent.ts:92]().
-   **Coordinate Transformations**: Uses `shrunkShotToLogicalRatio` to map AI-detected coordinates back to logical device coordinates [packages/core/src/types.ts:177]().
-   **Validation**: Validates cache configuration inputs to ensure consistent execution [packages/core/src/agent/agent.ts:81]().

For details, see [Caching System and Performance Optimization](#4.6).

**Sources:** [packages/core/src/agent/agent.ts:81-169](), [packages/core/src/types.ts:177]().

## Reporting and Visualization

The reporting system captures execution metadata and visual state to generate debugging reports.
-   **Execution Dump**: The `Agent` maintains a `ReportActionDump` and tracks execution data via a `MetricsCollector` [packages/core/src/agent/agent.ts:152](), [packages/core/src/agent/agent.ts:171]().
-   **Visualization**: Reports are generated using `ReportGenerator` which serializes execution state into HTML [packages/core/src/agent/agent.ts:237](). The `reportHTMLContent` utility function is used to embed dump data into the HTML report [packages/core/src/utils.ts:172-177]().
-   **Metrics**: Collects token usage, time cost, and model info per intent (planning, insight) [packages/core/src/types.ts:36-58]().

For details, see [Reporting and Visualization](#7).

**Sources:** [packages/core/src/agent/agent.ts:152-237](), [packages/core/src/types.ts:36-58](), [packages/core/src/utils.ts:172-177]().

---

