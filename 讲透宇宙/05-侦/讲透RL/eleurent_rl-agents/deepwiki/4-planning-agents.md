<!-- source: DeepWiki mcp.deepwiki.com · repo eleurent/rl-agents · page 4 Planning Agents · fetched 2026-12-07 -->

# Planning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [rl_agents/agents/tree_search/abstract.py](rl_agents/agents/tree_search/abstract.py)
- [rl_agents/agents/tree_search/deterministic.py](rl_agents/agents/tree_search/deterministic.py)
- [rl_agents/agents/tree_search/graphics.py](rl_agents/agents/tree_search/graphics.py)
- [rl_agents/agents/tree_search/mcts.py](rl_agents/agents/tree_search/mcts.py)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)

</details>



Planning agents in `rl-agents` leverage a world transition model (the environment) as an oracle to perform look-ahead search and trajectory optimization. This family of agents ranges from classical dynamic programming on finite MDPs to modern Monte-Carlo Tree Search (MCTS) and sampling-based optimization like the Cross-Entropy Method (CEM).

### Architecture Overview

The planning subsystem is built upon the `AbstractTreeSearchAgent` [rl_agents/agents/tree_search/abstract.py:15-107]() and the `AbstractPlanner` [rl_agents/agents/tree_search/abstract.py:109-210](). The agent handles the interaction with the environment and the receding horizon mechanism, while the planner manages the search tree and budget allocation.

**System Structure: From Agent to Planner**

```mermaid
graph TD
    subgraph "Agent Layer"
        A["AbstractTreeSearchAgent"] -- "owns" --> B["AbstractPlanner"]
    end

    subgraph "Planner Logic"
        B -- "manages" --> C["Node"]
        B -- "calls" --> D["plan(state, observation)"]
    end

    subgraph "Concrete Implementations"
        E["MCTSAgent"] -- "uses" --> F["MCTS Planner"]
        G["DeterministicPlannerAgent"] -- "uses" --> H["OptimisticDeterministicPlanner"]
    end

    D -- "recursively calls" --> I["Node.selection_rule()"]
    F -- "generates" --> J["MCTSNode"]
    H -- "generates" --> K["DeterministicNode"]
```
**Sources:** [rl_agents/agents/tree_search/abstract.py:15-212](), [rl_agents/agents/tree_search/mcts.py:12-100](), [rl_agents/agents/tree_search/deterministic.py:91-140]()

---

### 1. Dynamic Programming Agents
These agents are designed for environments that can be represented as Finite Markov Decision Processes (MDPs). They use the Bellman equation to iteratively compute optimal value functions.
* **ValueIterationAgent**: Performs fixed-point iteration to find the optimal policy.
* **RobustValueIterationAgent**: Extends VI to handle model uncertainty by considering the worst-case transition within an ambiguity set.

For details, see [Dynamic Programming Agents](#4.1).

**Sources:** [README.md:142-148](), [README.md:21-23]()

---

### 2. Tree Search: Core Abstractions
The tree search framework provides a common lifecycle for nodes: expansion, selection, and value backup. It supports different `step_strategy` configurations such as `reset` (start a new tree every step) or `subtree` (reuse the explored branch of the chosen action) [rl_agents/agents/tree_search/abstract.py:172-188]().

For details, see [Tree Search: Core Abstractions](#4.2).

**Sources:** [rl_agents/agents/tree_search/abstract.py:109-210]()

---

### 3. MCTS Variants
Monte-Carlo Tree Search agents use stochastic simulations to estimate state values.
* **UCT (Upper Confidence Trees)**: Uses an optimistic selection rule [rl_agents/agents/tree_search/mcts.py:102-128]().
* **Prior Policies**: Supports guiding the search using `prior_policy` (e.g., from a neural network) and `rollout_policy` [rl_agents/agents/tree_search/mcts.py:16-44]().
* **Advanced Variants**: Includes MCTS-DPW for large action spaces and BRUE for pure exploration.

For details, see [Tree Search: MCTS Variants](#4.3).

**Sources:** [rl_agents/agents/tree_search/mcts.py:12-160]()

---

### 4. Optimistic & Open-Loop Planners
These planners are often used in deterministic or sparse-stochastic settings where value bounds can be maintained.
* **OPD (Optimistic Planning for Deterministic Systems)**: Maintains `value_lower` and `value_upper` bounds to focus search on promising branches [rl_agents/agents/tree_search/deterministic.py:9-90]().
* **OLOP (Open Loop Optimistic Planning)**: Handles stochasticity by planning sequences of actions rather than closed-loop policies.

For details, see [Tree Search: Optimistic & Open-Loop Planners](#4.4).

**Sources:** [rl_agents/agents/tree_search/deterministic.py:91-140](), [README.md:16-19]()

---

### 5. Graph-Based Planners
Instead of a tree, these agents build a Directed Acyclic Graph (DAG) to represent the state space. This allows for state aggregation (recognizing when different action sequences lead to the same state), which significantly reduces the search complexity in structured environments.

For details, see [Tree Search: Graph-Based Planners](#4.5).

---

### 6. Cross-Entropy Method (CEM)
The `CEMAgent` is a sampling-based optimizer specifically designed for continuous action spaces [README.md:150-156](). It iteratively refines a Gaussian distribution of action sequences by selecting the `top_candidates` (elites) from a batch of samples [scripts/configs/ParkingEnv/cem.json:2-7]().

For details, see [Cross-Entropy Method (CEM)](#4.6).

**Sources:** [README.md:150-156](), [scripts/configs/ParkingEnv/cem.json:1-7]()

---

### Visualization and Debugging

Planning agents support rich visualization through `TreeGraphics` and `TreePlot`. These tools allow developers to inspect the search tree, node visit counts, and value estimates in real-time or via saved images.

**Class Mapping: Visualization to Code**

```mermaid
classDiagram
    class AbstractTreeSearchAgent {
        +write_tree()
    }
    class TreePlot {
        +plot()
        +plot_to_writer()
    }
    class TreeGraphics {
        +display()
        +display_node()
    }
    AbstractTreeSearchAgent ..> TreePlot : uses for Tensorboard
    AbstractTreeSearchAgent ..> TreeGraphics : uses for PyGame display
    TreePlot --* AbstractPlanner : inspects
    TreeGraphics --* AbstractPlanner : inspects
```
**Sources:** [rl_agents/agents/tree_search/graphics.py:11-115](), [rl_agents/agents/tree_search/abstract.py:104-106]()

| Tool | File | Purpose |
| :--- | :--- | :--- |
| `TreeGraphics` | [rl_agents/agents/tree_search/graphics.py:11]() | Real-time PyGame rendering of the tree structure and values. |
| `TreePlot` | [rl_agents/agents/tree_search/graphics.py:115]() | Generates static plots (Matplotlib) for Tensorboard logging. |
| `display_tree` | [rl_agents/agents/tree_search/abstract.py:38]() | Config flag to enable tree visualization during execution. |

**Sources:** [rl_agents/agents/tree_search/graphics.py:1-167](), [rl_agents/agents/tree_search/abstract.py:35-41]()

---

