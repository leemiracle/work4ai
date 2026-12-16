<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/examples · page 5 Reinforcement Learning Examples · fetched 2026-11-19 -->

# Reinforcement Learning Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc-build.yml](.github/workflows/doc-build.yml)
- [distributed/rpc/batch/reinforce.py](distributed/rpc/batch/reinforce.py)
- [distributed/rpc/rl/README.md](distributed/rpc/rl/README.md)
- [distributed/rpc/rl/main.py](distributed/rpc/rl/main.py)
- [distributed/rpc/rl/requirements.txt](distributed/rpc/rl/requirements.txt)
- [reinforcement_learning/README.md](reinforcement_learning/README.md)
- [reinforcement_learning/actor_critic.py](reinforcement_learning/actor_critic.py)
- [reinforcement_learning/reinforce.py](reinforcement_learning/reinforce.py)
- [reinforcement_learning/requirements.txt](reinforcement_learning/requirements.txt)
- [super_resolution/dataset.py](super_resolution/dataset.py)

</details>



This document provides a detailed overview of the reinforcement learning (RL) implementations available in the PyTorch Examples repository. It covers both basic policy gradient methods and distributed reinforcement learning approaches. For information about other machine learning paradigms, refer to [Computer Vision Examples](#2), [Natural Language Processing Examples](#3), and [Generative Models](#4).

## Overview

The repository contains implementations of two fundamental reinforcement learning algorithms:

1. **REINFORCE Algorithm** - A classic Monte Carlo policy gradient method
2. **Actor-Critic Method** - A hybrid approach combining policy and value-based methods

Additionally, it demonstrates distributed reinforcement learning using PyTorch's RPC (Remote Procedure Call) framework with multiple observers and a single agent.

All examples use the CartPole-v1 environment from OpenAI Gym, where the goal is to balance a pole on a moving cart.

## Basic Policy Gradient Methods

### REINFORCE Algorithm

The REINFORCE algorithm, also known as Monte Carlo policy gradient, learns a policy by directly optimizing the expected return using gradient ascent.

```mermaid
flowchart TD
    subgraph "REINFORCE Algorithm Flow"
        A["Environment: CartPole-v1"] --> B["Agent: Policy Network"]
        B --> C["Action Selection"]
        C --> D["Environment Step"]
        D --> E["Record Reward"]
        E --> F["Episode Complete?"]
        F -->|"No"| B
        F -->|"Yes"| G["Calculate Returns"]
        G --> H["Policy Gradient Update"]
        H --> I["New Episode"]
        I --> A
    end
```

Sources: [reinforcement_learning/reinforce.py]()

Key components of the implementation:

1. **Policy Network**: A simple neural network that maps states to action probabilities
   ```python
   class Policy(nn.Module):
       def __init__(self):
           super(Policy, self).__init__()
           self.affine1 = nn.Linear(4, 128)
           self.dropout = nn.Dropout(p=0.6)
           self.affine2 = nn.Linear(128, 2)
   ```

2. **Action Selection**: Stochastically selects actions according to the policy
   - Converts raw network outputs to action probabilities via softmax
   - Uses `Categorical` distribution to sample actions

3. **Episode Processing**: After each episode, calculates discounted returns and updates the policy
   - Computes advantage as the discounted return
   - Updates policy by maximizing the product of log probabilities and advantages

Sources: [reinforcement_learning/reinforce.py:30-78]()

### Actor-Critic Method

The Actor-Critic method combines policy-based and value-based approaches by maintaining two function approximators:
- An **actor** that determines which actions to take
- A **critic** that evaluates the value of each state

```mermaid
flowchart TD
    subgraph "Actor-Critic Architecture"
        A["Input State"] --> B["Shared Feature Extractor\n(affine1 + ReLU)"]
        B --> C["Actor Network\n(action_head)"]
        B --> D["Critic Network\n(value_head)"]
        C --> E["Action Probabilities"]
        D --> F["State Value"]
        E --> G["Action Selection"]
        F --> H["Value for TD Learning"]
        G --> I["Environment Step"]
        I --> J["Reward"]
        J --> K["Advantage Calculation"]
        H --> K
        K --> L["Policy & Value Updates"]
        L --> M["New State"]
        M --> A
    end
```

Sources: [reinforcement_learning/actor_critic.py]()

Implementation details:

1. **Combined Network**: The `Policy` class implements both actor and critic in a single model
   ```python
   class Policy(nn.Module):
       def __init__(self):
           super(Policy, self).__init__()
           self.affine1 = nn.Linear(4, 128)
           # actor's layer
           self.action_head = nn.Linear(128, 2)
           # critic's layer
           self.value_head = nn.Linear(128, 1)
   ```

2. **Forward Pass**: Computes both action probabilities and state value estimates
   ```python
   def forward(self, x):
       x = F.relu(self.affine1(x))
       # actor: action probabilities
       action_prob = F.softmax(self.action_head(x), dim=-1)
       # critic: state value
       state_values = self.value_head(x)
       return action_prob, state_values
   ```

3. **Training Process**: Uses the critic's value estimate to reduce variance in policy updates
   - Computes TD advantage using the critic's estimate
   - Updates both networks simultaneously

Sources: [reinforcement_learning/actor_critic.py:35-134]()

## Distributed Reinforcement Learning with RPC

The repository includes a distributed implementation that uses PyTorch's RPC framework to parallelize reinforcement learning across multiple processes.

```mermaid
flowchart TD
    subgraph "Distributed RL Architecture"
        A["Agent\n(rank 0)"] -- "select_action(state)" --> B["Observer 1\n(rank 1)"]
        A -- "select_action(state)" --> C["Observer 2\n(rank 2)"]
        A -- "select_action(state)" --> D["Observer N\n(rank N)"]
        
        B -- "report_reward(reward)" --> A
        C -- "report_reward(reward)" --> A
        D -- "report_reward(reward)" --> A
        
        B --- E["Environment 1"]
        C --- F["Environment 2"]
        D --- G["Environment N"]
        
        A --- H["Policy Network"]
        A --- I["Optimizer"]
    end
```

Sources: [distributed/rpc/rl/main.py]()

Key components:

1. **Agent Class**: Coordinates training and maintains the policy
   - Manages connections to all observers
   - Selects actions based on states received from observers
   - Aggregates rewards for policy updates

2. **Observer Class**: Manages an individual environment
   - Sends state observations to the agent
   - Applies actions received from the agent
   - Reports rewards back to the agent

3. **RPC Communication**:
   - Uses `rpc_sync` for synchronous remote calls
   - Remote method invocation via `_remote_method` helper

Sources: [distributed/rpc/rl/main.py:72-208]()

### Batch Processing with RPC

The repository also demonstrates an optimized version using batch processing to improve computational efficiency:

```mermaid
flowchart TD
    subgraph "Batch Processing Flow"
        A["Observers"] -- "Send States" --> B["Agent"]
        B -- "Batch States" --> C["Policy Network"]
        C -- "Batch Forward Pass" --> D["Action Distribution"]
        D -- "Sample Actions" --> E["Return Actions to Observers"]
        A -- "Apply Actions" --> F["Environments"]
        F -- "Return Rewards" --> A
        A -- "Report Rewards" --> B
        B -- "Batch Update" --> C
    end
```

Sources: [distributed/rpc/batch/reinforce.py]()

Key optimizations:

1. **Batched Action Selection**: Waits for states from all observers and processes them together
   ```python
   @staticmethod
   @rpc.functions.async_execution
   def select_action_batch(agent_rref, ob_id, state):
       # Accumulate states and process them together
   ```

2. **Async Execution**: Uses `rpc.functions.async_execution` to parallelize processing
   - Reduces latency in the distributed system
   - Optimizes GPU utilization by batching CUDA operations

3. **Performance Comparison**: Includes functionality to compare batched vs. non-batched approaches

Sources: [distributed/rpc/batch/reinforce.py:137-175]()

## Running the Examples

### Basic RL Examples

To run the basic reinforcement learning examples:

```bash
# Install requirements
pip install -r reinforcement_learning/requirements.txt

# Run REINFORCE algorithm
python reinforcement_learning/reinforce.py

# Run Actor-Critic method
python reinforcement_learning/actor_critic.py
```

Command-line options:
- `--gamma`: Discount factor (default: 0.99)
- `--seed`: Random seed (default: 543) 
- `--render`: Flag to render the environment
- `--log-interval`: Interval between training status logs (default: 10)

Sources: [reinforcement_learning/README.md](), [reinforcement_learning/requirements.txt]()

### Distributed RL Example

To run the distributed reinforcement learning example:

```bash
# Install requirements
pip install -r distributed/rpc/rl/requirements.txt

# Run distributed RL
python distributed/rpc/rl/main.py
```

Additional command-line options:
- `--world-size`: Number of processes (1 agent + N-1 observers)

Sources: [distributed/rpc/rl/README.md](), [distributed/rpc/rl/requirements.txt]()

## Implementation Details

### Policy Network Architecture

Both REINFORCE and Actor-Critic use neural network policies with the following structure:

```mermaid
flowchart LR
    subgraph "REINFORCE Policy"
        A1["Input (4)"] --> B1["Linear (128)"] --> C1["Dropout (0.6)"] --> D1["ReLU"] --> E1["Linear (2)"] --> F1["Softmax"] --> G1["Action Probabilities"]
    end
    
    subgraph "Actor-Critic Policy"
        A2["Input (4)"] --> B2["Linear (128)"] --> C2["ReLU"]
        C2 --> D2["Action Head\nLinear (2)"] --> E2["Softmax"] --> F2["Action Probabilities"]
        C2 --> G2["Value Head\nLinear (1)"] --> H2["State Value"]
    end
```

Sources: [reinforcement_learning/reinforce.py:30-45](), [reinforcement_learning/actor_critic.py:35-69]()

### Training Process Comparison

| Algorithm | Update Frequency | Variance Reduction | Network Architecture |
|-----------|------------------|---------------------|---------------------|
| REINFORCE | Episode-based    | Baseline subtraction | Single policy network |
| Actor-Critic | Episode-based | Critic value estimation | Dual-head network |
| Distributed RL | Episode-based | Averaging across observers | Shared policy network |

Sources: [reinforcement_learning/reinforce.py:62-78](), [reinforcement_learning/actor_critic.py:94-134](), [distributed/rpc/rl/main.py:171-207]()

### Environment Interaction

All examples interact with the CartPole-v1 environment from OpenAI Gym, which provides:
- 4-dimensional state space (cart position, cart velocity, pole angle, pole angular velocity)
- 2 possible actions (move left or right)
- Reward of +1 for each timestep the pole remains upright
- Episode termination when the pole falls beyond a certain angle or the cart moves too far

Sources: [reinforcement_learning/actor_critic.py:27-29](), [reinforcement_learning/reinforce.py:25-27]()

The distributed implementation adds a layer of abstraction where observers manage environment instances and communicate with a central agent through RPC.

Sources: [distributed/rpc/rl/main.py:72-111]()

---

