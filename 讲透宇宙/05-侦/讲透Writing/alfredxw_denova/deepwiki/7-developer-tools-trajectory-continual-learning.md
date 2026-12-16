<!-- source: DeepWiki mcp.deepwiki.com · repo alfredxw/denova · page 7 Developer Tools: Trajectory & Continual Learning · fetched 2026-11-12 -->

# Developer Tools: Trajectory & Continual Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/continual-learning-user-state-design.md
- internal/agents/builder_prompt_test.go
- internal/agents/chat/public_events.go
- internal/agents/chat/public_events_test.go
- internal/agents/chat/public_interactive_output.go
- internal/agents/harnessstate/manager_test.go
- internal/agents/subagent_test.go
- web/src/features/agents/ContinualLearningPage.tsx
- web/src/features/trajectory/TrajectoryContentInspector.tsx
- web/src/features/trajectory/TrajectoryContentLedger.tsx
- web/src/features/trajectory/TrajectoryConversationRows.tsx
- web/src/features/trajectory/TrajectoryInspector.tsx
- web/src/features/trajectory/TrajectoryLedger.tsx
- web/src/features/trajectory/TrajectoryPage.test.tsx
- web/src/features/trajectory/TrajectoryPage.tsx
- web/src/features/trajectory/TrajectoryTimeline.tsx
- web/src/features/trajectory/TrajectoryTraceWorkspace.tsx
- web/src/features/trajectory/trajectory-content-types.ts
- web/src/features/trajectory/trajectory-content.ts
- web/src/i18n/locales/en-US/trajectory.ts
- web/src/i18n/locales/zh-CN/trajectory.ts

</details>



Denova provides a suite of developer-focused tools for inspecting the inner workings of Agent execution and optimizing Agent behavior over time. These tools are primarily accessed through the **Trajectory** and **Continual Learning** interfaces in Developer Mode.

The system captures high-fidelity traces of every Agent interaction, including model-visible prompts, tool execution details, and precise timing metrics. These traces serve as the foundation for the **Continual Learning** pipeline, where specific runs can be selected as "evidence" to guide the system's automated optimization of prompts and strategies.

## Trajectory Inspection

The Trajectory system provides a multi-layered view of Agent runs, moving from high-level timing overviews to exact, raw protocol exchanges. It is implemented primarily via the `TrajectoryPage` component [web/src/features/trajectory/TrajectoryPage.tsx:23-25]().

### Core Components
*   **Trajectory Ledger**: A hierarchical tree view of model calls, tool calls, and events. It supports filtering by kind (Model, Tools, Context, Errors) and searching across metadata [web/src/i18n/locales/en-US/trajectory.ts:117-130]().
*   **Trajectory Content Ledger**: Reconstructs the readable conversation and exact per-request message sources [web/src/features/trajectory/TrajectoryContentLedger.tsx:27-32]().
*   **Trajectory Timeline**: Visualizes the execution flow, highlighting Time to First Token (TTFT), tool execution latency, and idle gaps [web/src/features/trajectory/TrajectoryTimeline.tsx]().
*   **Record Inspector**: A detailed pane for examining the specific arguments, schemas, and raw JSON of any selected event [web/src/features/trajectory/TrajectoryContentInspector.tsx:34-40]().

### Data Reconstruction Pipeline
The system reconstructs the Agent's "mental state" at any point in time by analyzing the `AgentRunTrace` [web/src/features/trajectory/trajectory-content.ts:57-60]().

| Code Entity | Role |
| :--- | :--- |
| `analyzeTrajectoryContent` | Main pipeline for reconstructing conversation history from raw JSONL traces [web/src/features/trajectory/trajectory-content.ts:57](). |
| `TrajectoryContentEntry` | Represents a single semantic unit (System Prompt, User Message, Assistant History) [web/src/features/trajectory/trajectory-content-types.ts:36](). |
| `TrajectoryToolExchange` | Pairs a tool call with its corresponding result and execution metadata [web/src/features/trajectory/trajectory-content-types.ts:61](). |

For details, see [Trajectory Inspector](#7.1).

## Continual Learning & Harness Optimizer

Continual Learning is the process of using past Trajectory data to improve future Agent performance. This is managed through the **Harness State**, which acts as a persistent memory of "learned" behaviors and project-specific optimizations.

### Harness State Management
The `HarnessWorkspace` allows developers to select specific trajectories as "Evidence" [web/src/features/trajectory/TrajectoryPage.tsx:124-132](). This evidence is then fed into the `HarnessOptimizerChat`, an agentic interface designed to refine the `CREATOR.md` or other system instructions based on observed successes or failures.

### Backend Orchestration
The backend manages the lifecycle of these improvements through the `harnessstate` package.

| Service / Class | Responsibility |
| :--- | :--- |
| `harnessstate.Manager` | Manages the durable storage and versioning of the harness state [internal/agents/subagent_test.go:51-55](). |
| `PublicEventProjector` | Projects internal agent events into the SSE stream for the UI to display [internal/agents/chat/public_events.go:21-25](). |
| `HarnessOptimizerChat` | (UI) Interface for interacting with the optimization agent. |

For details, see [Continual Learning & Harness Optimizer](#7.2).

## System Architecture: Trace to UI

The following diagram illustrates how raw execution events from the Go backend are transformed into the interactive Trajectory UI.

### Data Flow: Execution to Inspection
```mermaid
graph TD
    subgraph "Backend (Go)"
        A["agent.Event"] -- "Project()" --> B["PublicEventProjector"]
        B -- "SSE / JSONL" --> C["agentrun.Event"]
    end

    subgraph "Frontend (React)"
        C -- "API Call" --> D["getAgentRunTrace"]
        D --> E["analyzeTrajectoryContent"]
        E --> F["TrajectoryTraceWorkspace"]
        
        subgraph "UI Views"
            F --> G["TrajectoryTimeline"]
            F --> H["TrajectoryContentLedger"]
            F --> I["TrajectoryContentInspector"]
        end
    end
    
    style A stroke-dasharray: 5 5
    style C stroke-width: 2px
```
**Sources:** [internal/agents/chat/public_events.go:101-105](), [web/src/features/trajectory/trajectory-content.ts:57-60](), [web/src/features/trajectory/TrajectoryPage.tsx:88-91]()

### Continual Learning Feedback Loop
This diagram shows how the developer uses the tools to close the loop between execution and optimization.

```mermaid
graph LR
    subgraph "Execution"
        Run["Agent Run"] --> Trace["AgentRunTrace (JSONL)"]
    end

    subgraph "Inspection"
        Trace --> Insp["TrajectoryPage"]
        Insp --> Select["Select Evidence"]
    end

    subgraph "Optimization"
        Select --> State["Harness State"]
        State --> Opt["HarnessOptimizerChat"]
        Opt -- "Refine" --> Prompt["System Prompt / CREATOR.md"]
    end

    Prompt -- "Injects into" --> Run
```
**Sources:** [web/src/features/trajectory/TrajectoryPage.tsx:23-33](), [internal/agents/subagent_test.go:59-70](), [docs/continual-learning-user-state-design.md]()

## Developer Mode Controls
In the UI, these tools are gated by the `DeveloperMode` flag in `config.toml` [internal/agents/subagent_test.go:50](). When enabled:
*   The **Trajectory** tab appears in the workbench shell.
*   The system captures **full content** (prompts/responses) instead of just metadata [web/src/i18n/locales/en-US/trajectory.ts:65]().
*   **SubAgents** can be inspected as nested runs within the parent trajectory [internal/agents/chat/public_events.go:111-116]().

### Key Metrics Tracked
The system provides several key performance indicators (KPIs) for every model call:
*   **TTFT**: Time to First Token [web/src/i18n/locales/en-US/trajectory.ts:47]().
*   **Throughput**: Tokens generated per second [web/src/i18n/locales/en-US/trajectory.ts:48]().
*   **Token Usage**: Breakdown of prompt, completion, and cached tokens [internal/agents/chat/public_events_test.go:31-35]().
*   **Tool Gap**: The time spent between the model requesting a tool and the tool starting execution [web/src/i18n/locales/en-US/trajectory.ts:132]().

---

