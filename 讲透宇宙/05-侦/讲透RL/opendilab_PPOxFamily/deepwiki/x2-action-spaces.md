<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PPOxFamily · extra page Action Spaces · fetched 2026-12-07 -->

# Action Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter2_action/chapter2_hw_solution.pdf](chapter2_action/chapter2_hw_solution.pdf)
- [chapter2_action/chapter2_qa.pdf](chapter2_action/chapter2_qa.pdf)
- [chapter2_action/discrete_tutorial.py](chapter2_action/discrete_tutorial.py)
- [chapter2_action/discrete_tutorial_zh.py](chapter2_action/discrete_tutorial_zh.py)
- [chapter2_action/hybrid_tutorial.py](chapter2_action/hybrid_tutorial.py)
- [chapter2_action/hybrid_tutorial_zh.py](chapter2_action/hybrid_tutorial_zh.py)
- [chapter3_obs/chapter3_qa.pdf](chapter3_obs/chapter3_qa.pdf)
- [chapter4_reward/chapter4_qa.pdf](chapter4_reward/chapter4_qa.pdf)

</details>



This document explains the different types of action spaces used in reinforcement learning, specifically in the context of Proximal Policy Optimization (PPO) implementation. It covers discrete, continuous, and hybrid action spaces, their implementations, and how to sample actions from each type. For information about observation spaces, see [Observation Processing](#4).

## Introduction to Action Spaces

In reinforcement learning, an action space defines the set of all possible actions that an agent can take in an environment. The choice of action space significantly impacts the policy network architecture, action sampling strategies, and overall algorithm performance.

```mermaid
graph LR
    A["Action Space"] --> B["Discrete Action Space"]
    A --> C["Continuous Action Space"]
    A --> D["Hybrid Action Space"]
    
    B --> B1["DiscretePolicyNetwork"]
    B --> B2["MultiDiscretePolicyNetwork"]
    C --> C1["ContinuousPolicyNetwork"]
    D --> D1["HybridPolicyNetwork"]
    
    B1 --> BE["Example: Atari, Super Mario"]
    B2 --> BME["Example: Multi-button games"]
    C1 --> CE["Example: MuJoCo, robotic control"]
    D1 --> DE["Example: StarCraftII, Honor of Kings"]
```

Sources: [chapter2_action/discrete_tutorial.py:9-16](), [chapter2_action/hybrid_tutorial.py:9-16]()

## Types of Action Spaces

### Discrete Action Space

Discrete action spaces are characterized by a finite set of possible actions. The agent selects one action from this set at each time step. This type of action space is commonly used in video games like Super Mario Bros, Atari games, and other environments with distinct action choices.

```mermaid
graph TD
    A["Observation"] --> B["DiscretePolicyNetwork"]
    B --> C["Encoder"]
    C --> D["FC Head"]
    D --> E["Logits"]
    E --> F["Categorical Distribution"]
    F --> G["Sampled Action"]
    
    subgraph "Implementation Details"
        B1["obs_shape → encoder → head → action_shape"]
        C1["nn.Linear(obs_shape, 32) + ReLU"]
        D1["nn.Linear(32, action_shape)"]
    end
```

Sources: [chapter2_action/discrete_tutorial.py:23-55](), [chapter2_action/discrete_tutorial_zh.py:23-55]()

### Multi-Discrete Action Space

A multi-discrete action space consists of multiple independent discrete action dimensions. Each dimension has its own set of possible values. This is useful for environments where the agent needs to control multiple discrete variables simultaneously.

```mermaid
graph TD
    A["Observation"] --> B["MultiDiscretePolicyNetwork"]
    B --> C["Encoder"]
    C --> D1["FC Head 1"]
    C --> D2["FC Head 2"]
    C --> D3["FC Head N"]
    D1 --> E1["Logits 1"]
    D2 --> E2["Logits 2"]
    D3 --> E3["Logits N"]
    E1 --> F1["Categorical Distribution 1"]
    E2 --> F2["Categorical Distribution 2"]
    E3 --> F3["Categorical Distribution N"]
    F1 --> G1["Action Component 1"]
    F2 --> G2["Action Component 2"]
    F3 --> G3["Action Component N"]
    G1 --> H["Combined Action"]
    G2 --> H
    G3 --> H
```

Sources: [chapter2_action/discrete_tutorial.py:59-90](), [chapter2_action/discrete_tutorial_zh.py:59-90]()

### Continuous Action Space

Continuous action spaces allow the agent to output a value within a continuous range for each action dimension. This is common in physical control tasks like robotic manipulation where smooth, precise control is needed.

```mermaid
graph TD
    A["Observation"] --> B["ContinuousPolicyNetwork"]
    B --> C["Encoder"]
    C --> D1["Mean Head"]
    C --> D2["Std Head"]
    D1 --> E1["Action Mean"]
    D2 --> E2["Action Std"]
    E1 --> F["Gaussian Distribution"]
    E2 --> F
    F --> G["Sampled Action"]
    
    subgraph "Implementation Details"
        B1["obs_shape → encoder → mean_head/std_head"]
        D11["nn.Linear(hidden_dim, action_shape)"]
        D21["nn.Linear(hidden_dim, action_shape) + Softplus"]
    end
```

Sources: [chapter2_action/hybrid_tutorial.py:28-80]()

### Hybrid Action Space

Hybrid action spaces combine discrete and continuous action components. They are typically structured as a tree where discrete actions determine the action type, and the corresponding continuous parameters specify the details of that action.

```mermaid
graph TD
    A["Observation"] --> B["HybridPolicyNetwork"]
    B --> C["Encoder"]
    C --> D1["Discrete Action Type Head"]
    C --> D2["Continuous Action Head"]
    D1 --> E1["Action Type Logits"]
    D2 --> E2["Action Mean/Std"]
    E1 --> F1["Categorical Distribution"]
    E2 --> F2["Gaussian Distribution"]
    F1 --> G1["Selected Action Type"]
    F2 --> G2["Continuous Parameters"]
    G1 --> H["Combined Hybrid Action"]
    G2 --> H
    
    subgraph "Tree Structure"
        T1["TreeTensor"]
        T2["action_type (discrete)"]
        T3["action_args (continuous)"]
        T1 --> T2
        T1 --> T3
    end
```

Sources: [chapter2_action/hybrid_tutorial.py:28-120]()

## Implementation Details

### Discrete Policy Network

The `DiscretePolicyNetwork` class implements a policy for discrete action spaces. It consists of an encoder that processes observations and a head that outputs logits for each possible action.

```python
class DiscretePolicyNetwork(nn.Module):
    def __init__(self, obs_shape: int, action_shape: int) -> None:
        super(DiscretePolicyNetwork, self).__init__()
        self.encoder = nn.Sequential(
            nn.Linear(obs_shape, 32),
            nn.ReLU(),
        )
        self.head = nn.Linear(32, action_shape)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.encoder(x)
        logit = self.head(x)
        return logit
```

To sample an action from this policy:

```python
def sample_discrete_action(logit: torch.Tensor, deterministic: bool = False):
    """Sample action from discrete action space"""
    if deterministic:
        # Deterministic: select the action with highest probability
        action = torch.argmax(logit, dim=-1)
    else:
        # Stochastic: sample from the logit distribution
        prob = torch.softmax(logit, dim=-1)
        dist = torch.distributions.Categorical(prob)
        action = dist.sample()
    return action
```

Sources: [chapter2_action/discrete_tutorial.py:23-55, 93-107](), [chapter2_action/discrete_tutorial_zh.py:23-55, 93-107]()

### Multi-Discrete Policy Network

The `MultiDiscretePolicyNetwork` extends the discrete policy concept to handle multiple independent discrete action components:

```python
class MultiDiscretePolicyNetwork(nn.Module):
    def __init__(self, obs_shape: int, action_shape: List[int]) -> None:
        super(MultiDiscretePolicyNetwork, self).__init__()
        self.encoder = nn.Sequential(
            nn.Linear(obs_shape, 32),
            nn.ReLU(),
        )
        self.head = nn.ModuleList()
        for size in action_shape:
            self.head.append(nn.Linear(32, size))

    def forward(self, x: torch.Tensor) -> List[torch.Tensor]:
        x = self.encoder(x)
        logit = [h(x) for h in self.head]
        return logit
```

To sample an action from this policy:

```python
def sample_multidiscrete_action(logits: List[torch.Tensor], deterministic: bool = False):
    """Sample action from multi-discrete action space"""
    actions = []
    for logit in logits:
        if deterministic:
            action = torch.argmax(logit, dim=-1)
        else:
            prob = torch.softmax(logit, dim=-1)
            dist = torch.distributions.Categorical(prob)
            action = dist.sample()
        actions.append(action)
    return actions
```

Sources: [chapter2_action/discrete_tutorial.py:59-90, 110-124](), [chapter2_action/discrete_tutorial_zh.py:59-90, 110-124]()

### Hybrid Policy Network

The `HybridPolicyNetwork` handles both discrete and continuous action components in a hierarchical structure:

```python
class HybridPolicyNetwork(nn.Module):
    def __init__(self, obs_shape: int, action_shape: Dict[str, int]) -> None:
        super(HybridPolicyNetwork, self).__init__()
        self.encoder = nn.Sequential(
            nn.Linear(obs_shape, 64),
            nn.ReLU(),
        )
        # Discrete action type head
        self.action_type_head = nn.Linear(64, action_shape['action_type'])
        # Continuous action parameters head
        self.action_args_mu = nn.Linear(64, action_shape['action_args'])
        self.action_args_sigma = nn.Sequential(
            nn.Linear(64, action_shape['action_args']),
            nn.Softplus()
        )
```

Sampling from a hybrid policy involves first selecting an action type and then sampling the continuous parameters if needed:

```python
def sample_hybrid_action(policy_output, deterministic=False):
    """Sample action from hybrid action space"""
    action_type_logit = policy_output.action_type
    action_args_mu = policy_output.action_args.mu
    action_args_sigma = policy_output.action_args.sigma
    
    # Sample action type (discrete)
    if deterministic:
        action_type = torch.argmax(action_type_logit, dim=-1)
    else:
        prob = torch.softmax(action_type_logit, dim=-1)
        dist = torch.distributions.Categorical(prob)
        action_type = dist.sample()
    
    # Sample action args (continuous)
    if deterministic:
        action_args = action_args_mu
    else:
        dist = Independent(Normal(action_args_mu, action_args_sigma), 1)
        action_args = dist.sample()
    
    # Combine into hybrid action
    action = ttorch.tensor({
        'action_type': action_type,
        'action_args': action_args
    })
    
    return action
```

Sources: [chapter2_action/hybrid_tutorial.py:28-120]()

## Practical Considerations

When choosing an action space for a specific problem, consider:

1. **Nature of the Environment**: 
   - Discrete spaces are suitable for environments with distinct action choices
   - Continuous spaces are better for problems requiring fine-grained control
   - Hybrid spaces are useful for complex tasks with mixed action types

2. **Network Architecture**:
   - Discrete: Output layer produces logits for a categorical distribution
   - Continuous: Output layers produce means and standard deviations for a Gaussian distribution
   - Hybrid: Combination of both in a hierarchical structure

3. **Exploration Strategies**:
   - Discrete: Exploration through sampling from softmax distribution
   - Continuous: Exploration by sampling from Gaussian with learned variance
   - Hybrid: Combined approach with appropriate exploration for each component

4. **Training Stability**:
   - Continuous spaces often require more careful tuning of learning rates and clipping parameters
   - Hybrid spaces may need specialized training techniques to balance different action components

This table summarizes the key differences between action spaces:

| Action Space | Distribution | Example Applications | Implementation Complexity |
|--------------|--------------|----------------------|---------------------------|
| Discrete     | Categorical  | Atari, Super Mario   | Low                       |
| Multi-Discrete | Multiple Categorical | Multi-button games | Medium |
| Continuous   | Gaussian     | MuJoCo, Robotics     | Medium                    |
| Hybrid       | Tree structure with mixed distributions | StarCraftII, Honor of Kings | High |

Sources: [chapter2_action/chapter2_qa.pdf](), [chapter2_action/chapter2_hw_solution.pdf]()

## Action Sampling Flow

This diagram shows the decision flow when sampling actions from different policy types:

```mermaid
flowchart TD
    A["Observation Input"] --> B{"Policy Type?"}
    
    B -->|"Discrete"| C["DiscretePolicyNetwork"]
    B -->|"Continuous"| D["ContinuousPolicyNetwork"]
    B -->|"Hybrid"| E["HybridPolicyNetwork"]
    
    C --> C1["Compute logits"]
    C1 --> C2{"Deterministic?"}
    C2 -->|"Yes"| C3["argmax(logits)"]
    C2 -->|"No"| C4["Sample from Categorical"]
    C3 --> CAction["Discrete Action"]
    C4 --> CAction
    
    D --> D1["Compute mean and std"]
    D1 --> D2{"Deterministic?"}
    D2 -->|"Yes"| D3["mean"]
    D2 -->|"No"| D4["Sample from Gaussian"]
    D3 --> DAction["Continuous Action"]
    D4 --> DAction
    
    E --> E1["Compute discrete logits"]
    E --> E2["Compute continuous mean/std"]
    E1 --> E3{"Deterministic?"}
    E3 -->|"Yes"| E4["argmax(logits)"]
    E3 -->|"No"| E5["Sample from Categorical"]
    E4 --> E6["action_type"]
    E5 --> E6
    E2 --> E7{"Deterministic?"}
    E7 -->|"Yes"| E8["mean"]
    E7 -->|"No"| E9["Sample from Gaussian"]
    E8 --> E10["action_args"]
    E9 --> E10
    E6 --> EAction["Hybrid Action"]
    E10 --> EAction
```

Sources: [chapter2_action/discrete_tutorial.py:93-124](), [chapter2_action/hybrid_tutorial.py:123-157]()

## Conclusion

Action spaces are a fundamental component of reinforcement learning environments. Understanding the different types of action spaces and how to implement them is crucial for effectively applying PPO to various domains. The PPOxFamily codebase provides implementations for the three main types of action spaces: discrete, continuous, and hybrid, allowing for flexible application to a wide range of problems.

When implementing your own reinforcement learning system, consider the nature of your environment's action space carefully, as it will influence your choice of policy network architecture and action sampling strategy.

Sources: [chapter2_action/discrete_tutorial.py](), [chapter2_action/hybrid_tutorial.py](), [chapter2_action/chapter2_qa.pdf]()

---

