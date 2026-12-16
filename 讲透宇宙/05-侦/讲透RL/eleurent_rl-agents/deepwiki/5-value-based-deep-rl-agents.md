<!-- source: DeepWiki mcp.deepwiki.com · repo eleurent/rl-agents · page 5 Value-Based Deep RL Agents · fetched 2026-12-07 -->

# Value-Based Deep RL Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl_agents/agents/common/models.py](rl_agents/agents/common/models.py)
- [rl_agents/agents/deep_q_network/abstract.py](rl_agents/agents/deep_q_network/abstract.py)
- [rl_agents/agents/deep_q_network/pytorch.py](rl_agents/agents/deep_q_network/pytorch.py)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)

</details>



Value-based agents in `rl-agents` are model-free reinforcement learning algorithms that approximate the optimal action-value function $Q^*(s, a)$. This family includes online methods like **Deep Q-Networks (DQN)** and offline batch methods like **Fitted Q-Iteration (FTQ)**. The library also provides specialized variants for constrained environments, such as **Budgeted Fitted Q-Iteration (BFTQ)**, which manages a trade-off between rewards and costs.

### System Architecture: Value-Based Agents

The following diagram illustrates how value-based agents bridge the gap between high-level reinforcement learning concepts and the specific PyTorch implementations in the codebase.

**Code Entity Mapping: Value-Based Hierarchy**
```mermaid
graph TD
    subgraph "Interface Space"
        A["AbstractStochasticAgent"] -- "Inherits" --> B["AbstractDQNAgent"]
        C["AbstractAgent"] -- "Inherits" --> D["AbstractFTQAgent"]
    end

    subgraph "Implementation Space (Code Entities)"
        B -- "Implements" --> E["DQNAgent"]
        D -- "Implements" --> F["FTQAgent"]
        D -- "Implements" --> G["BFTQAgent"]
    end

    subgraph "Neural Network Space (rl_agents/agents/common/models.py)"
        E -- "uses" --> H["DuelingNetwork"]
        E -- "uses" --> I["MultiLayerPerceptron"]
        G -- "uses" --> J["BudgetedMLP"]
    end

    subgraph "Logic Flow"
        E -- "calls" --> K["compute_bellman_residual"]
        F -- "calls" --> L["value_iteration_epochs"]
    end
```
**Sources:** [rl_agents/agents/deep_q_network/abstract.py:10-12](), [rl_agents/agents/deep_q_network/pytorch.py:14-16](), [rl_agents/agents/common/models.py:50-107]()

---

### Deep Q-Network (DQN)
The `DQNAgent` is an online deep RL agent that utilizes a `ReplayMemory` to store transitions and a target network to stabilize training [rl_agents/agents/deep_q_network/abstract.py:16-17](). It supports modern enhancements such as **Double DQN**, which mitigates value overestimation by using the policy network for action selection and the target network for evaluation [rl_agents/agents/deep_q_network/pytorch.py:60-64]().

**Key Features:**
* **Flexible Architectures:** Supports `MultiLayerPerceptron`, `DuelingNetwork`, `ConvolutionalNetwork`, and `EgoAttention` via a unified `model_factory` [rl_agents/agents/common/models.py:6-157]().
* **Training Loop:** Transitions are recorded via `record()`, which triggers a minibatch sample, Bellman residual computation, and an optimizer step [rl_agents/agents/deep_q_network/abstract.py:37-63]().
* **Multi-Agent Support:** Capable of handling tuple-based state and action spaces for multi-agent environments [rl_agents/agents/deep_q_network/abstract.py:54-58]().

For details, see [Deep Q-Network (DQN)](#5.1).

**Sources:** [rl_agents/agents/deep_q_network/pytorch.py:14-73](), [rl_agents/agents/deep_q_network/abstract.py:10-95]()

---

### Fitted Q-Iteration (FTQ)
The `FTQAgent` implements an offline, batch-mode reinforcement learning algorithm. Unlike DQN which updates continuously, FTQ treats the reinforcement learning problem as a sequence of supervised regression problems [README.md:26-26](). It is particularly useful in scenarios where data collection is expensive or must be performed ahead of training.

**Core Mechanism:**
* **Epoch-Based Updates:** The agent iterates through `value_iteration_epochs`, where in each epoch, it performs multiple `regression_epochs` to fit the current Q-target [rl_agents/agents/common/models.py:41-43]().
* **Model Resets:** Often involves resetting the model weights between major value iteration steps to ensure stability in the regression phase.

For details, see [Fitted Q-Iteration (FTQ)](#5.2).

**Sources:** [README.md:26-26](), [rl_agents/agents/common/models.py:41-43]()

---

### Budgeted Fitted Q-Iteration (BFTQ)
The `BFTQAgent` is a safe reinforcement learning variant that extends FTQ to handle multi-objective problems with constraints. It learns a policy that maximizes reward while keeping a specific "cost" signal below a defined budget [README.md:27-28]().

**Algorithm Components:**
* **Dual Q-Functions:** The agent maintains Q-functions for both reward and cost.
* **Pareto Frontier:** It computes a convex hull of possible policies to find the optimal mixture that satisfies the budget constraint.
* **Budgeted MLP:** Uses a specialized architecture (`BudgetedMLP`) that takes the remaining budget as an additional input to the network.

For details, see [Budgeted Fitted Q-Iteration (BFTQ)](#5.3).

**Sources:** [README.md:27-28]()

---

### Comparison of Value-Based Agents

| Feature | DQNAgent | FTQAgent | BFTQAgent |
| :--- | :--- | :--- | :--- |
| **Learning Mode** | Online / Incremental | Offline / Batch | Offline / Batch |
| **Action Space** | Discrete [rl_agents/agents/deep_q_network/abstract.py:14-15]() | Discrete | Discrete |
| **Optimization** | Bellman Residual [rl_agents/agents/deep_q_network/pytorch.py:40-73]() | Repeated Regression | Budgeted Regression |
| **Constraints** | None | Penalty-based | Pareto Frontier / Budget |
| **Target Update** | Periodic/Soft [rl_agents/agents/deep_q_network/abstract.py:91-94]() | Per Epoch | Per Epoch |

**Code-to-System Logic Diagram**
```mermaid
sequenceDiagram
    participant E as Environment
    participant A as DQNAgent
    participant M as ReplayMemory
    participant N as value_net (PyTorch)

    E->>A: observation (state)
    A->>N: get_state_action_values(state)
    N-->>A: Q-values
    A->>A: exploration_policy.sample()
    A->>E: action
    E-->>A: next_state, reward, done
    A->>M: push(transition)
    A->>M: sample_minibatch()
    M-->>A: batch
    A->>A: compute_bellman_residual(batch)
    A->>N: step_optimizer(loss)
```
**Sources:** [rl_agents/agents/deep_q_network/abstract.py:37-83](), [rl_agents/agents/deep_q_network/pytorch.py:32-73]()

---

