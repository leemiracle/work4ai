<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 3 Agent System (Pro Mode Graph) · fetched 2026-11-19 -->

# Agent System (Pro Mode Graph)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/operator/operator.json](artemis/agents/operator/operator.json)
- [artemis/agents/operator/operator.py](artemis/agents/operator/operator.py)
- [artemis/agents/operator/prompts.py](artemis/agents/operator/prompts.py)
- [artemis/agents/planner/planner.py](artemis/agents/planner/planner.py)
- [artemis/config/__init__.py](artemis/config/__init__.py)
- [artemis/config/agent.py](artemis/config/agent.py)
- [artemis/graph/graph.py](artemis/graph/graph.py)
- [artemis/utils/task_tree.py](artemis/utils/task_tree.py)
- [config/artemis.jsonc](config/artemis.jsonc)
- [tests/unit/agents/test_operator.py](tests/unit/agents/test_operator.py)
- [tests/unit/agents/test_operator_transcript.py](tests/unit/agents/test_operator_transcript.py)
- [tests/unit/agents/test_outputter.py](tests/unit/agents/test_outputter.py)
- [tests/unit/test_config_package.py](tests/unit/test_config_package.py)
- [tests/unit/test_unified_controller_video.py](tests/unit/test_unified_controller_video.py)
- [tests/unit/utils/test_task_tree.py](tests/unit/utils/test_task_tree.py)

</details>



The **Pro Mode** in Artemis is a multi-agent orchestration system built on **LangGraph**. Unlike the reactive Flash Mode, Pro Mode employs a stateful graph that enables long-horizon task completion through goal decomposition, visual verification, and specialized sub-agent collaboration.

## Overview of the Pro Graph

The Pro graph manages complex tasks by separating high-level planning from low-level device interaction. It maintains a persistent `State` object [artemis/graph/state.py:1]() that tracks the execution history, task plan, and current device observations.

### System Architecture: Natural Language to Code Entities

The following diagram illustrates how high-level agent roles map to specific classes and nodes within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space (Agent Roles)"
        Planner["'The Architect' (Planner)"]
        Operator["'The Executor' (Operator)"]
        Validator["'The Gatekeeper' (Validator)"]
        Specialists["'The Experts' (Sub-agents)"]
    end

    subgraph "Code Entity Space (System Implementation)"
        PlannerNode["PlannerNode [artemis/agents/planner/planner.py]"]
        OperatorNode["OperatorNode [artemis/agents/operator/operator.py]"]
        ValidatorNode["ValidatorNode [artemis/agents/validator/validator.py]"]
        SubAgents["Explorer, VideoAnalyzer, Diagnoser [artemis/agents/specialists/]"]
    end

    Planner -.-> PlannerNode
    Operator -.-> OperatorNode
    Validator -.-> ValidatorNode
    Specialists -.-> SubAgents
```
**Sources:** [artemis/agents/planner/planner.py:22-25](), [artemis/agents/operator/operator.py:99-105](), [artemis/agents/validator/validator.py:20-22]()

## Core Graph Nodes

The Pro graph is composed of several primary nodes that collaborate in a cyclic loop to drive the device toward a goal.

### 1. Planner & Operator Nodes
The **PlannerNode** is responsible for macro-level strategy. It decomposes the user's goal into a structured `task_plan.md` and validates milestones as they are completed. The **OperatorNode** acts as the primary executor, perceiving the screen via screenshots and UI XML to select the next physical action (tap, swipe, etc.) or call a specialist sub-agent.
*   For details, see [Planner & Operator Nodes](#3.1).

### 2. Validator, Checker & Safety Net
Before any action is sent to the device, the **ValidatorNode** performs a pre-action check to ensure the tool call is syntactically correct and safe. The **Checker** runs asynchronously to verify subgoal completion using visual and temporal data, while the **Safety Net** monitors for system dialogs or app crashes that require recovery.
*   For details, see [Validator, Checker & Safety Net](#3.2).

### 3. Specialist Sub-Agents
The Operator can delegate specific complex tasks to sub-agents. For example, the `Explorer` handles visual grounding (finding coordinates), while the `VideoAnalyzer` performs temporal analysis of screen recordings to detect transient UI elements that a single screenshot might miss.
*   For details, see [Specialist Sub-Agents](#3.3).

## Collaboration Flow

The graph follows a structured lifecycle for every "turn" in the execution. The `artemis.graph.graph.py` file defines the LangGraph state machine, including the `execution_check_node` [artemis/graph/graph.py:125-126]() which records each step in the `DataEngine` [artemis/graph/graph.py:158-174](). The `OperatorNode` [artemis/agents/operator/operator.py:106]() is central to this loop, building prompts and invoking LLMs to decide on actions.

```mermaid
graph TD
    subgraph "LangGraph State Machine (artemis/graph/graph.py)"
        Start[START] --> PerceptionNode
        PerceptionNode --> OperatorNode
        OperatorNode --> ToolInvocationRouter
        ToolInvocationRouter -- "Tool Call" --> ToolExecutionNode
        ToolExecutionNode --> ExecutionCheckNode
        ExecutionCheckNode --> PlannerNode
        PlannerNode --> EndRouter
        EndRouter -- "Continue" --> PerceptionNode
        EndRouter -- "Finish" --> END[END]
    end

    subgraph "Key Nodes and Their Roles"
        PerceptionNode["PerceptionNode (perception_node)"]
        OperatorNode["OperatorNode (artemis/agents/operator/operator.py)"]
        ToolInvocationRouter["ToolInvocationRouter (decides which tool to call)"]
        ToolExecutionNode["ToolExecutionNode (invokes selected tool)"]
        ExecutionCheckNode["ExecutionCheckNode (execution_check_node)"]
        PlannerNode["PlannerNode (artemis/agents/planner/planner.py)"]
        EndRouter["EndRouter (decides to continue or end)"]
    end

    PerceptionNode -- "Screen Data" --> OperatorNode
    OperatorNode -- "Action/Tool Call" --> ToolInvocationRouter
    ToolExecutionNode -- "Tool Result" --> ExecutionCheckNode
    ExecutionCheckNode -- "Step Recorded" --> PlannerNode
    PlannerNode -- "Updated Plan" --> EndRouter

    style Start fill:#f9f,stroke:#333,stroke-width:2px
    style END fill:#f9f,stroke:#333,stroke-width:2px
```
**Sources:** [artemis/graph/graph.py:26-27](), [artemis/graph/graph.py:62](), [artemis/graph/graph.py:125-126](), [artemis/agents/operator/operator.py:106](), [artemis/agents/planner/planner.py:22]()

## Comparison: Pro vs. Flash Mode

While Pro mode uses a full graph for reasoning, Artemis also supports a **Flash Mode** (`ReactiveRunner`) for simpler, faster tasks. The `artemis.config.agent.py` file defines the configurations for both profiles, including `ProProfileConfig` and `FlashProfileConfig` [artemis/config/agent.py:32-33]().

| Feature | Pro Mode (GraphRunner) | Flash Mode (ReactiveRunner) |
| :--- | :--- | :--- |
| **Architecture** | LangGraph State Machine | Reactive Loop |
| **Planning** | Explicit `task_plan.md` | Inline milestones |
| **Verification** | Async `Checker` + `VideoAnalyzer` | Visual Step Summarizer |
| **Recovery** | `FailureAnalyzer` + `SafetyNet` | Basic retries |
| **Speed** | Slower (High reasoning) | Faster (Low latency) |

*   For details on the reactive implementation, see [Flash Mode (ReactiveRunner)](#3.4).

**Sources:** [artemis/config/agent.py:32-33](), [artemis/config/artemis.jsonc:133-152]()

---

