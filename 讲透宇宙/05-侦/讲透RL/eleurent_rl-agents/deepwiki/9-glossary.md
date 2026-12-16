<!-- source: DeepWiki mcp.deepwiki.com · repo eleurent/rl-agents · page 9 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl_agents/agents/budgeted_ftq/agent.py](rl_agents/agents/budgeted_ftq/agent.py)
- [rl_agents/agents/budgeted_ftq/bftq.py](rl_agents/agents/budgeted_ftq/bftq.py)
- [rl_agents/agents/budgeted_ftq/convex_hull_graham.py](rl_agents/agents/budgeted_ftq/convex_hull_graham.py)
- [rl_agents/agents/budgeted_ftq/graphics.py](rl_agents/agents/budgeted_ftq/graphics.py)
- [rl_agents/agents/budgeted_ftq/greedy_policy.py](rl_agents/agents/budgeted_ftq/greedy_policy.py)
- [rl_agents/agents/budgeted_ftq/models.py](rl_agents/agents/budgeted_ftq/models.py)
- [rl_agents/agents/budgeted_ftq/policies.py](rl_agents/agents/budgeted_ftq/policies.py)
- [rl_agents/agents/common/factory.py](rl_agents/agents/common/factory.py)
- [rl_agents/agents/common/models.py](rl_agents/agents/common/models.py)
- [rl_agents/agents/common/utils.py](rl_agents/agents/common/utils.py)
- [rl_agents/agents/control/__init__.py](rl_agents/agents/control/__init__.py)
- [rl_agents/agents/control/interval_feedback.py](rl_agents/agents/control/interval_feedback.py)
- [rl_agents/agents/control/linear_feedback.py](rl_agents/agents/control/linear_feedback.py)
- [rl_agents/agents/deep_q_network/abstract.py](rl_agents/agents/deep_q_network/abstract.py)
- [rl_agents/agents/deep_q_network/pytorch.py](rl_agents/agents/deep_q_network/pytorch.py)
- [rl_agents/agents/dynamic_programming/graphics.py](rl_agents/agents/dynamic_programming/graphics.py)
- [rl_agents/agents/dynamic_programming/robust_value_iteration.py](rl_agents/agents/dynamic_programming/robust_value_iteration.py)
- [rl_agents/agents/dynamic_programming/value_iteration.py](rl_agents/agents/dynamic_programming/value_iteration.py)
- [rl_agents/agents/fitted_q/abstract.py](rl_agents/agents/fitted_q/abstract.py)
- [rl_agents/agents/fitted_q/pytorch.py](rl_agents/agents/fitted_q/pytorch.py)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/constrained_epc.py](rl_agents/agents/robust/constrained_epc.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [rl_agents/agents/simple/__init__.py](rl_agents/agents/simple/__init__.py)
- [rl_agents/agents/simple/open_loop.py](rl_agents/agents/simple/open_loop.py)
- [rl_agents/agents/simple/random.py](rl_agents/agents/simple/random.py)
- [rl_agents/agents/tree_search/abstract.py](rl_agents/agents/tree_search/abstract.py)
- [rl_agents/agents/tree_search/deterministic.py](rl_agents/agents/tree_search/deterministic.py)
- [rl_agents/agents/tree_search/graphics.py](rl_agents/agents/tree_search/graphics.py)
- [rl_agents/agents/tree_search/mcts.py](rl_agents/agents/tree_search/mcts.py)
- [rl_agents/agents/tree_search/mdp_gape.py](rl_agents/agents/tree_search/mdp_gape.py)
- [rl_agents/agents/tree_search/olop.py](rl_agents/agents/tree_search/olop.py)
- [rl_agents/agents/tree_search/platypoos.py](rl_agents/agents/tree_search/platypoos.py)
- [rl_agents/configuration.py](rl_agents/configuration.py)
- [rl_agents/trainer/evaluation.py](rl_agents/trainer/evaluation.py)
- [rl_agents/trainer/state_sampler.py](rl_agents/trainer/state_sampler.py)
- [rl_agents/utils.py](rl_agents/utils.py)
- [scripts/configs/HighwayEnv/agents/OpenLoopAgent/idle.json](scripts/configs/HighwayEnv/agents/OpenLoopAgent/idle.json)
- [scripts/configs/HighwayEnv/agents/PlaTyPOOSAgent/baseline.json](scripts/configs/HighwayEnv/agents/PlaTyPOOSAgent/baseline.json)
- [scripts/configs/LaneKeepingEnv/agents/constrained_epc.json](scripts/configs/LaneKeepingEnv/agents/constrained_epc.json)
- [scripts/configs/LaneKeepingEnv/agents/linear.json](scripts/configs/LaneKeepingEnv/agents/linear.json)
- [scripts/configs/LaneKeepingEnv/agents/open_loop.json](scripts/configs/LaneKeepingEnv/agents/open_loop.json)
- [scripts/configs/LaneKeepingEnv/env.json](scripts/configs/LaneKeepingEnv/env.json)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)
- [setup.py](setup.py)
- [tests/agents/test_utils.py](tests/agents/test_utils.py)

</details>



This page provides a comprehensive reference for terms, abbreviations, and architectural concepts specific to the `rl-agents` codebase.

## Core Architectural Concepts

### Agent-Environment Interface
The framework follows a standard interaction loop where an `AbstractAgent` interacts with a `gymnasium` environment.
*   **act(state)**: Returns a single action for the current state [rl_agents/agents/tree_search/abstract.py:95-96]().
*   **plan(observation)**: Returns a sequence of actions (used primarily by planning agents) [rl_agents/agents/tree_search/abstract.py:49-68]().
*   **record(state, action, reward, next_state, done, info)**: Stores transitions for learning [rl_agents/agents/tree_search/abstract.py:92-93]().

### Configuration System
*   **Configurable**: A base class that allows objects to be initialized with a dictionary and provides a `default_config()` [rl_agents/configuration.py:1-20]().
*   **base_config**: A key used in JSON configurations to implement inheritance between configuration files [rl_agents/agents/common/factory.py:52-56]().

### Factory Pattern
*   **agent_factory**: Dynamically imports and instantiates an agent class based on the `__class__` key in a configuration [rl_agents/agents/common/factory.py:12-27]().
*   **load_environment**: Instantiates a Gymnasium environment, imports necessary modules, and applies configurations [rl_agents/agents/common/factory.py:59-94]().

**Entity Relationship: Framework Orchestration**
The following diagram illustrates how the `Evaluation` class bridges the high-level configuration to the specific code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        EVAL["Evaluation Process"]
        CFG["JSON Config"]
        ENV["Environment"]
        AGT["Agent"]
    end

    subgraph "Code Entity Space"
        EvaluationClass["rl_agents.trainer.evaluation.Evaluation"]
        AgentFactory["rl_agents.agents.common.factory.agent_factory"]
        EnvFactory["rl_agents.agents.common.factory.load_environment"]
        AbstractAgent["rl_agents.agents.common.abstract.AbstractAgent"]
    end

    EVAL --> EvaluationClass
    CFG --> AgentFactory
    ENV --> EnvFactory
    AGT --> AbstractAgent
    
    EvaluationClass -- calls --> AgentFactory
    EvaluationClass -- calls --> EnvFactory
```
Sources: [rl_agents/trainer/evaluation.py:23-47](), [rl_agents/agents/common/factory.py:12-27](), [rl_agents/agents/common/factory.py:59-94]()

---

## Algorithm Abbreviations & Jargon

| Term | Full Name | Definition |
| :--- | :--- | :--- |
| **BFTQ** | Budgeted Fitted Q-Iteration | An offline RL algorithm that optimizes a reward function subject to a cost constraint [rl_agents/agents/budgeted_ftq/bftq.py:25-52](). |
| **CEM** | Cross-Entropy Method | A sampling-based planner that iteratively refines a Gaussian distribution of action sequences [README.md:150-156](). |
| **DQN** | Deep Q-Network | A value-based RL agent using neural networks to approximate the Q-function [rl_agents/agents/deep_q_network/pytorch.py:14-30](). |
| **FTQ** | Fitted Q-Iteration | An offline RL algorithm that performs value iteration by solving a sequence of regression problems [README.md:195-200](). |
| **MCTS** | Monte-Carlo Tree Search | A planning algorithm that builds a look-ahead tree using simulations [rl_agents/agents/tree_search/mcts.py:12-19](). |
| **OLOP** | Open Loop Optimistic Planning | A planning algorithm for stochastic environments with a fixed budget [rl_agents/agents/tree_search/olop.py:11-18](). |
| **OPD** | Optimistic Planning for Deterministic Systems | A planning algorithm that expands nodes based on the highest upper bound of value in deterministic MDPs [rl_agents/agents/tree_search/deterministic.py:91-101](). |
| **UCT** | Upper Confidence bounds applied to Trees | The selection rule used in MCTS to balance exploration and exploitation [rl_agents/agents/tree_search/mcts.py:100-127](). |

Sources: [README.md:138-200](), [rl_agents/agents/budgeted_ftq/bftq.py:25-52](), [rl_agents/agents/deep_q_network/pytorch.py:14-30]()

---

## Technical Terms

### Budget
In planning agents, the `budget` refers to the number of allowed environment simulations or node expansions per decision step [rl_agents/agents/tree_search/abstract.py:120-122]().

### Closed-loop vs. Open-loop
*   **Closed-loop**: Planning where the agent considers observations/states reached after an action (e.g., standard MCTS) [rl_agents/agents/tree_search/mcts.py:125-127]().
*   **Open-loop**: Planning a sequence of actions without conditioning on intermediate states (e.g., OLOP, OPD) [rl_agents/agents/tree_search/olop.py:13-15]().

### Pareto Frontier
In `BFTQ`, this represents the set of optimal trade-offs between reward and cost. The agent computes the convex hull of these points to find the optimal mixture policy [rl_agents/agents/budgeted_ftq/bftq.py:150-160]().

### Receding Horizon
A mechanism where an agent plans for a long horizon but only executes a few steps before replanning. Controlled by the `receding_horizon` config [rl_agents/agents/tree_search/abstract.py:39-41]().

**Data Flow: Planning Execution**
The following diagram maps the planning logic to code classes.

```mermaid
graph LR
    subgraph "Planning Logic"
        ROOT["Root Node Creation"]
        EXPAND["Expansion & Simulation"]
        BACKUP["Value Backpropagation"]
        PLAN["Final Action Sequence"]
    end

    subgraph "Code Implementation"
        AbstractPlanner["rl_agents.agents.tree_search.abstract.AbstractPlanner"]
        NodeClass["rl_agents.agents.tree_search.abstract.Node"]
        RunMethod["AbstractPlanner.run()"]
        GetPlan["AbstractPlanner.get_plan()"]
    end

    ROOT --> AbstractPlanner
    EXPAND --> RunMethod
    BACKUP --> NodeClass
    PLAN --> GetPlan

    RunMethod -- uses --> NodeClass
    GetPlan -- traverses --> NodeClass
```
Sources: [rl_agents/agents/tree_search/abstract.py:109-210](), [rl_agents/agents/tree_search/abstract.py:212-237]()

---

## Visualization Entities

*   **AgentGraphics**: A dispatcher that renders agent-specific overlays (like MCTS trees) onto the environment viewer [rl_agents/trainer/evaluation.py:105-106]().
*   **TreePlot**: Generates a static Matplotlib visualization of a search tree, often saved to Tensorboard [rl_agents/agents/tree_search/graphics.py:116-135]().
*   **RewardViewer**: A real-time plotting utility for tracking episode rewards during training [rl_agents/trainer/evaluation.py:111-112]().

Sources: [rl_agents/trainer/evaluation.py:100-112](), [rl_agents/agents/tree_search/graphics.py:116-135]()