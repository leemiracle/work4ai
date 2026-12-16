<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 5 Reasoning, Planning and Delegation · fetched 2026-11-25 -->

# Reasoning, Planning and Delegation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/planning.md](docs/planning.md)
- [docs/subagents.md](docs/subagents.md)
- [pydantic_ai_harness/experimental/subagents/__init__.py](pydantic_ai_harness/experimental/subagents/__init__.py)
- [pydantic_ai_harness/planning/README.md](pydantic_ai_harness/planning/README.md)
- [pydantic_ai_harness/planning/_capability.py](pydantic_ai_harness/planning/_capability.py)
- [pydantic_ai_harness/subagents/README.md](pydantic_ai_harness/subagents/README.md)
- [pydantic_ai_harness/subagents/__init__.py](pydantic_ai_harness/subagents/__init__.py)
- [pydantic_ai_harness/subagents/_events.py](pydantic_ai_harness/subagents/_events.py)
- [pydantic_ai_harness/subagents/_models.py](pydantic_ai_harness/subagents/_models.py)
- [pydantic_ai_harness/subagents/_toolset.py](pydantic_ai_harness/subagents/_toolset.py)
- [tests/coder/cassettes/test_coder_integration/test_coder_completes_task.yaml](tests/coder/cassettes/test_coder_integration/test_coder_completes_task.yaml)
- [tests/planning/test_planning.py](tests/planning/test_planning.py)
- [tests/subagents/test_events.py](tests/subagents/test_events.py)
- [tests/subagents/test_subagents.py](tests/subagents/test_subagents.py)
- [tests/subagents/test_subagents_models.py](tests/subagents/test_subagents_models.py)

</details>



This page provides a high-level overview of the capabilities that enable an agent to reason, plan, and delegate tasks effectively. These capabilities shape how the agent thinks and divides its work, encompassing planning, subagents, dynamic workflow, and an advisor mechanism. Each section below introduces a core concept and links to a dedicated child page for in-depth technical details.

## Planning

The `Planning` capability provides the agent with a structured, self-updating task list. This is crucial for long-running agentic tasks where the model might otherwise lose track of its objectives. Unlike traditional methods that re-inject the entire plan into the system prompt (which invalidates the prompt cache and incurs token costs), `Planning` surfaces the current plan as an ephemeral reminder appended to the tail of each request. This approach ensures the model always has an up-to-date view of its tasks without incurring repeated token costs for the cached prefix.

The core of this capability is a small toolset that allows the model to manage its plan. This includes tools for creating or replacing the entire plan (`write_plan`), reading the current plan (`read_plan`), adding individual tasks (`add_task`), updating task statuses (`update_task_status`, `update_task_statuses`), and removing tasks (`remove_task`). For more complex scenarios, `Planning` also supports subtasks and dependencies, enabling hierarchical planning and ensuring tasks are executed in the correct order.

For details, see [Planning Capability](#5.1).

```mermaid
graph TD
    A[Agent] --> B{Planning Capability};
    B -- "Uses toolset" --> C[PlanningToolset];
    C -- "Manages PlanItems" --> D[PlanStore];
    D -- "Persists to" --> E[InMemoryPlanStore];
    D -- "Persists to" --> F[SqlitePlanStore];
    D -- "Persists to" --> G[PostgresPlanStore];
    D -- "Persists to" --> H[RedisPlanStore];
    B -- "Injects ephemeral reminder" --> I[ModelRequest];
    I -- "Anchors cache at" --> J[CachePoint];
    J -- "Last durable content" --> K[UserPromptPart];
```
Sources:
- [pydantic_ai_harness/planning/_capability.py:49-72]()
- [pydantic_ai_harness/planning/README.md:1-3]()
- [pydantic_ai_harness/planning/README.md:10-25]()
- [pydantic_ai_harness/planning/README.md:38-47]()
- [pydantic_ai_harness/planning/README.md:59-67]()
- [pydantic_ai_harness/planning/_store.py]()

## Subagents and Dynamic Workflow

The `SubAgents` capability enables an agent to delegate self-contained tasks to named child agents. This is a powerful mechanism for managing complexity and optimizing context windows. Instead of a single monolithic agent accumulating a vast toolset and a long context, work can be split across specialized sub-agents, each with a focused context. The parent agent uses a single `delegate_task(agent_name, task)` tool to initiate a sub-agent's run. Each sub-agent operates in its own isolated run with its own message history, preventing its conversation from polluting the parent's context.

This capability also supports dynamic workflow orchestration, allowing the model to fan out tasks to multiple sub-agents, chain their execution, or even have them vote on outcomes within a single Python tool call. Per-delegate budgets (`max_agent_calls`) can be set to control resource consumption and prevent runaway sub-agent activity.

For details, see [Subagents and Dynamic Workflow](#5.2).

```mermaid
graph TD
    A[Orchestrator Agent] --> B{SubAgents Capability};
    B -- "Uses tool" --> C[delegate_task(agent_name, task)];
    C -- "Delegates to" --> D[SubAgent(researcher)];
    C -- "Delegates to" --> E[SubAgent(writer)];
    D -- "Runs in isolated context" --> F[Researcher Agent];
    E -- "Runs in isolated context" --> G[Writer Agent];
    F -- "Returns output" --> C;
    G -- "Returns output" --> C;
    B -- "Configures" --> H[SubAgentToolset];
    H -- "Manages" --> I[SubAgent Controls];
    I -- "Includes" --> J[UsageLimits];
    I -- "Includes" --> K[TimeoutSeconds];
    I -- "Includes" --> L[MaxCalls];
```
Sources:
- [pydantic_ai_harness/subagents/README.md:1-3]()
- [pydantic_ai_harness/subagents/README.md:8-14]()
- [pydantic_ai_harness/subagents/README.md:36-37]()
- [pydantic_ai_harness/subagents/_toolset.py:74-142]()
- [pydantic_ai_harness/subagents/_capability.py]()

## Advisor and Trajectory Judge

The `Advisor` and `Trajectory Judge` capabilities introduce mechanisms for external oversight and steering of an agent's run. The `Advisor` allows for mid-run consultation with a stronger, potentially more capable, model. This can be invaluable when the primary agent encounters a complex problem or needs a higher-level strategic input.

The `Trajectory Judge` provides continuous review of the agent's live run. A second model periodically reviews the agent's progress, typically every N requests, over a sliding token window. This allows for real-time assessment of the agent's trajectory and can steer it back on course if it deviates from its objectives or exhibits undesirable behavior. These capabilities enhance the robustness and reliability of agentic systems by providing layers of intelligent supervision.

For details, see [Advisor and Trajectory Judge](#5.3).

---

