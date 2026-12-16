<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PPOxFamily · extra page Discrete Actions · fetched 2026-12-07 -->

# Discrete Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter2_action/discrete_tutorial.py](chapter2_action/discrete_tutorial.py)
- [chapter2_action/discrete_tutorial_zh.py](chapter2_action/discrete_tutorial_zh.py)

</details>



## Purpose and Scope

This page explains how to implement PPO for environments with discrete action spaces. Discrete actions are one of the most commonly used action spaces in reinforcement learning, particularly in environments like video games (Super Mario Bros, Atari, Procgen). In discrete action spaces, the agent must select one action from a fixed set of possible choices at each step.

For information about hybrid action spaces (combining discrete and continuous actions), see [Hybrid Actions](#3.2).

Sources: [chapter2_action/discrete_tutorial.py:1-16]()

## Understanding Discrete Action Spaces

In reinforcement learning, discrete action spaces represent scenarios where an agent must choose from a finite set of distinct actions. This is in contrast to continuous action spaces, where actions are represented as real-valued vectors within certain ranges.

Discrete action spaces are modeled using categorical distributions, essentially treating action selection as a classification problem. The policy network outputs logits (unnormalized scores) for each possible action, which are then converted to probabilities using a softmax function.

```mermaid
graph TD
    A["Environment State s<sub>t</sub>"] --> B["Policy Network π<sub>θ</sub>"]
    B --> C["Action Logits"]
    C --> D["Softmax"]
    D --> E["Action Probabilities"]
    E --> F["Categorical Distribution"]
    F --> G["Sampled Action a<sub>t</sub>"]
    G --> H["Environment"]
    H --> I["Next State s<sub>t+1</sub>"]
    H --> J["Reward r<sub>t</sub>"]
```
**Discrete Action Processing Flow**

Sources: [chapter2_action/discrete_tutorial.py:94-110]()

## Policy Network Architecture for Discrete Actions

The PPOxFamily implementation provides two main policy network architectures for discrete actions:

1. `DiscretePolicyNetwork`: For standard discrete action spaces
2. `MultiDiscretePolicyNetwork`: For multi-dimensional discrete action spaces

Both networks follow a similar architecture pattern, consisting of:
- An encoder that transforms the observation into a feature vector
- One or more heads that output action logits

```mermaid
classDiagram
    class DiscretePolicyNetwork {
        +encoder: nn.Sequential
        +head: nn.Linear
        +forward(x: Tensor): Tensor
    }
    
    class MultiDiscretePolicyNetwork {
        +encoder: nn.Sequential
        +head: nn.ModuleList
        +forward(x: Tensor): List[Tensor]
    }
    
    class sample_action {
        +sample_action(logit: Tensor): Tensor
    }
    
    DiscretePolicyNetwork --> sample_action: "provides logits to"
    MultiDiscretePolicyNetwork --> sample_action: "provides logits to"
```
**Code Structure for Discrete Actions**

Sources: [chapter2_action/discrete_tutorial.py:23-55](), [chapter2_action/discrete_tutorial.py:59-92]()

### Standard Discrete Policy Network

The `DiscretePolicyNetwork` class implements a policy for environments where the agent must select a single action from a set of discrete choices.

```python
# Simplified structure
class DiscretePolicyNetwork(nn.Module):
    def __init__(self, obs_shape: int, action_shape: int):
        self.encoder = nn.Sequential(...)  # State encoder
        self.head = nn.Linear(...)         # Action logit output

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.encoder(x)       # (B, *) -> (B, N)
        logit = self.head(x)      # (B, N) -> (B, A)
        return logit
```

The network takes an observation as input and outputs logits for each possible action. These logits are then processed by the `sample_action` function to produce a discrete action.

Sources: [chapter2_action/discrete_tutorial.py:23-55]()

### Multi-Discrete Policy Network

The `MultiDiscretePolicyNetwork` extends the concept to handle multi-dimensional discrete action spaces, where the agent must make multiple discrete choices simultaneously.

```mermaid
graph TD
    A["State Input"] --> B["Shared Encoder"]
    B --> C1["Head 1"]
    B --> C2["Head 2"]
    B --> C3["Head 3"]
    C1 --> D1["Logits for Action Dimension 1"]
    C2 --> D2["Logits for Action Dimension 2"]
    C3 --> D3["Logits for Action Dimension 3"]
    D1 --> E1["sample_action()"]
    D2 --> E2["sample_action()"]
    D3 --> E3["sample_action()"]
    E1 --> F1["Action Component 1"]
    E2 --> F2["Action Component 2"]
    E3 --> F3["Action Component 3"]
```
**Multi-Discrete Action Processing Flow**

Sources: [chapter2_action/discrete_tutorial.py:59-92](), [chapter2_action/discrete_tutorial.py:134-154]()

Instead of having a single head that outputs logits for one set of actions, `MultiDiscretePolicyNetwork` has multiple heads, each handling a separate action dimension:

```python
# Simplified structure
class MultiDiscretePolicyNetwork(nn.Module):
    def __init__(self, obs_shape: int, action_shape: List[int]):
        self.encoder = nn.Sequential(...)  # Shared state encoder
        self.head = nn.ModuleList()        # Multiple action heads
        for size in action_shape:
            self.head.append(nn.Linear(32, size))

    def forward(self, x: torch.Tensor) -> List[torch.Tensor]:
        x = self.encoder(x)                # (B, *) -> (B, N)
        logit = [h(x) for h in self.head]  # (B, N) -> [(B, A_1), ..., (B, A_N)]
        return logit
```

Sources: [chapter2_action/discrete_tutorial.py:59-92]()

## Action Sampling

The `sample_action` function is responsible for converting logits from the policy network into actual discrete actions:

1. Convert logits to probabilities using softmax
2. Create a categorical distribution with these probabilities
3. Sample an action from this distribution

```python
def sample_action(logit: torch.Tensor) -> torch.Tensor:
    # Convert logits to probabilities
    prob = torch.softmax(logit, dim=-1)
    # Create categorical distribution
    dist = torch.distributions.Categorical(probs=prob)
    # Sample and return an action
    return dist.sample()
```

This function is used for both standard discrete and multi-discrete action spaces.

Sources: [chapter2_action/discrete_tutorial.py:96-110]()

## Usage Examples

### Standard Discrete Actions

```python
# Set dimensions
B, obs_shape, action_shape = 4, 10, 6  # Batch size, observation dims, action choices

# Create state input
state = torch.rand(B, obs_shape)

# Create policy network
policy_network = DiscretePolicyNetwork(obs_shape, action_shape)

# Get action logits
logit = policy_network(state)         # Shape: (B, action_shape)

# Sample discrete actions
action = sample_action(logit)         # Shape: (B,)
```

Sources: [chapter2_action/discrete_tutorial.py:114-131]()

### Multi-Discrete Actions

```python
# Set dimensions
B, obs_shape, action_shape = 4, 10, [4, 5, 6]  # Batch size, obs dims, action dimensions

# Create state input
state = torch.rand(B, obs_shape)

# Create multi-discrete policy network
policy_network = MultiDiscretePolicyNetwork(obs_shape, action_shape)

# Get action logits for each dimension
logit = policy_network(state)         # List of tensors with shapes [(B, 4), (B, 5), (B, 6)]

# Sample actions for each dimension
actions = []
for i in range(len(logit)):
    action_i = sample_action(logit[i])  # Shape: (B,)
    actions.append(action_i)
```

Sources: [chapter2_action/discrete_tutorial.py:134-154]()

## Applications and Considerations

Discrete action spaces are ideal for:

- Games with a finite set of commands (e.g., move left/right, jump, shoot)
- Task scheduling with a limited number of options
- Any environment where actions are naturally categorical

When implementing PPO with discrete actions, consider:

1. The number of discrete actions affects the exploration/exploitation tradeoff
2. Large action spaces may require more training data for effective learning
3. In multi-discrete scenarios, consider whether dimensions are truly independent

For environments where actions have both discrete and continuous components, refer to [Hybrid Actions](#3.2).

Sources: [chapter2_action/discrete_tutorial.py:9-16]()

---

