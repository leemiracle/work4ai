<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 5 Agents · fetched 2026-11-24 -->

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/agents/__init__.py](envharness/agents/__init__.py)
- [envharness/agents/harness_agent.py](envharness/agents/harness_agent.py)
- [envharness/agents/policy.py](envharness/agents/policy.py)

</details>



EnvHarness utilizes a two-agent architecture to drive the harness-search loop. The **HarnessAgent** acts as the "Environment Designer," responsible for proposing and refining environment mutations (Rules and Setup stacks). The **PolicyAgent** acts as the "Task Executor," attempting to solve the tasks within the (potentially mutated) environment.

## Agent Roles and Interaction

The interaction between these agents is managed by the `Orchestrator` [envharness/orchestration/orchestrator.py:34-36](). The HarnessAgent observes the PolicyAgent's performance to decide how to further perturb the environment to meet specific `MutationObjective` goals, such as finding "Difficulty Zones" where the PolicyAgent's success rate is between 20% and 80% [envharness/orchestration/objectives.py:53-58]().

### Agent Interaction Flow

This diagram maps the high-level agent interaction to the specific code entities that facilitate the exchange.

```mermaid
graph TD
    subgraph "Harness Search Loop"
        HA["HarnessAgent (Designer)"]
        PA["PolicyAgent (Executor)"]
        ORC["Orchestrator"]
        ENV["ActionableEnv"]
    end

    ORC -- "propose(ctx)" --> HA
    HA -- "Candidate (rules_code + in_env_actions)" --> ORC
    
    ORC -- "reset() / step(Action)" --> ENV
    ENV -- "EnvResponse (Observation)" --> ORC
    
    ORC -- "act(Observation)" --> PA
    PA -- "Action" --> ORC
    
    ORC -- "decide(Candidate, list[Trace])" --> HA
```
**Sources:** [envharness/agents/harness_agent.py:93-103](), [envharness/agents/policy.py:109-119](), [envharness/orchestration/orchestrator.py:102-120]()

---

## HarnessAgent: Environment Designer

The `HarnessAgent` is an abstract base class (ABC) that defines the lifecycle of environment mutation [envharness/agents/harness_agent.py:93-104](). Unlike traditional agents that select actions from a fixed space, the `HarnessAgent` emits Python source code for a `_Rules(Rules)` class and a list of `in_env_actions` to modify the initial state ($S_0$) [envharness/agents/harness_agent.py:31-33]().

### Core Lifecycle Methods
*   **`propose(ctx)`**: Generates a new `Candidate` mutation based on the current `HarnessAgentContext` [envharness/agents/harness_agent.py:95]().
*   **`decide(candidate, traces, ctx)`**: Evaluates the results of $K$ rollouts and returns a `DecideResult` (e.g., `ACCEPT`, `REJECT`, or `REFINE`) [envharness/agents/harness_agent.py:98-99]().
*   **`refine(candidate, traces, ctx)`**: Updates an existing `Candidate` based on failure analysis from recent traces [envharness/agents/harness_agent.py:102-103]().

### Implementations
*   **`LLMHarnessAgent`**: Uses an LLM to write `rules_code` that overrides A/T/O hooks [envharness/agents/harness_agent.py:202-205]().
*   **`ExploringHarnessAgent`**: Focuses on $S_0$ mutations by replaying trajectories in a scratch environment to find interesting starting states [envharness/agents/harness_agent.py:570-575]().
*   **`ScriptedHarnessAgent`**: Returns pre-defined candidates for deterministic testing [envharness/agents/harness_agent.py:537-540]().

For details, see [HarnessAgent: Environment Designer](#5.1).

**Sources:** [envharness/agents/harness_agent.py:29-36](), [envharness/agents/harness_agent.py:93-104]()

---

## PolicyAgent: Task Executor

The `PolicyAgent` represents the agent being tested or "red-teamed." It consumes tool schemas and observations from the environment and emits `Action` objects [envharness/agents/policy.py:29-33](). It maintains a conversation history and supports multiple output formats to accommodate different LLM capabilities and benchmark requirements.

### Action Formats
The `ActionFormat` enum defines how the agent communicates with the environment [envharness/agents/policy.py:46-60]():
*   **`FUNCTION_CALLING`**: The default mode, using structured tool calls.
*   **`TEXT_COMPLETE`**: Raw text output, mapped to a single-tool bridge.
*   **`THINK_ACTION`**: Support for `<action>...</action>` tags, commonly used in RL-tuned models.
*   **`WEBARENA_RB`**: Delegation to the `ReasoningBank`'s `GenericAgent` for complex web navigation tasks.

### History Management
The agent manages a rolling window of `Message` objects, limited by `max_history` [envharness/agents/policy.py:115](). It handles the injection of `task_prompt` and formatting of `Observation` data into the LLM's context.

For details, see [PolicyAgent: Task Executor](#5.2).

**Sources:** [envharness/agents/policy.py:29-60](), [envharness/agents/policy.py:109-120]()

---

## Data Flow: From LLM to Environment

This diagram illustrates how the `HarnessAgent` generates code that is eventually executed within the environment stack.

```mermaid
graph LR
    subgraph "HarnessAgent Logic"
        LLM["LLM Backend"]
        PC["propose_candidate tool"]
    end

    subgraph "Code Entity Space"
        CAND["Candidate (Pydantic)"]
        RC["rules_code (str)"]
        IEA["in_env_actions (list[Action])"]
        CL["CodeLoader"]
        RINST["_Rules Instance"]
    end

    LLM -- "JSON Response" --> PC
    PC -- "instantiates" --> CAND
    CAND -- "contains" --> RC
    CAND -- "contains" --> IEA
    RC -- "load_rules_instance()" --> CL
    CL -- "exec(rules_code)" --> RINST
    RINST -- "wraps" --> ENV["ActionableEnv"]
```
**Sources:** [envharness/agents/harness_agent.py:124-153](), [envharness/core/types.py:145-155](), [envharness/core/code_loader.py:55-65]()

### Summary of Agent Components

| Component | Class / Enum | Responsibility |
| :--- | :--- | :--- |
| **Designer ABC** | `HarnessAgent` | Interface for proposing/deciding mutations. |
| **Context** | `HarnessAgentContext` | State provided to the designer (traces, objective, baseline). |
| **Executor** | `PolicyAgent` | Solves tasks using tools provided by the bridge. |
| **Action Type** | `ActionFormat` | Determines how the PolicyAgent formats its output. |
| **Result** | `DecideResult` | The HarnessAgent's verdict on a mutation candidate. |

**Sources:** [envharness/agents/harness_agent.py:53-91](), [envharness/agents/policy.py:46-60](), [envharness/core/types.py:228-232]()

---

