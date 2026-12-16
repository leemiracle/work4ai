<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · extra page Policy Network Architectures · fetched 2026-11-13 -->

# Policy Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This document describes the neural network architectures used for policy and value function approximation in policy-based deep reinforcement learning algorithms. Specifically, it covers three fully-connected network architectures: `FCDAP` for discrete action spaces (used in REINFORCE, VPG, A3C, A2C), `FCDP` for continuous deterministic policies (used in DDPG, TD3), and `FCQV` for critic networks (used in all actor-critic methods). For the overall algorithms that use these networks, see [4.2.1](#4.2.1) for REINFORCE/VPG, [4.2.2](#4.2.2) for actor-critic methods, [4.2.3](#4.2.3) for DDPG/TD3, and [4.2.4](#4.2.4) for SAC/PPO.

---

## Network Architecture Types and Usage

The codebase implements three primary policy network architectures, each designed for specific action space types and algorithm requirements:

```mermaid
graph TB
    subgraph "Discrete Action Space"
        FCDAP["FCDAP<br/>Fully Connected Discrete Action Policy"]
    end
    
    subgraph "Continuous Action Space"
        FCDP["FCDP<br/>Fully Connected Deterministic Policy"]
        FCQV["FCQV<br/>Fully Connected Q-Value Critic"]
    end
    
    subgraph "Chapter 11 Algorithms"
        REINFORCE["REINFORCE"]
        VPG["VPG"]
        A3C["A3C"]
        A2C["A2C"]
    end
    
    subgraph "Chapter 12 Algorithms"
        DDPG["DDPG"]
        TD3["TD3"]
        SAC["SAC"]
        PPO["PPO"]
    end
    
    FCDAP --> REINFORCE
    FCDAP --> VPG
    FCDAP --> A3C
    FCDAP --> A2C
    
    FCDP --> DDPG
    FCDP --> TD3
    
    FCQV --> DDPG
    FCQV --> TD3
    FCQV --> A3C
    FCQV --> A2C
```

**Network Selection by Action Space:**

| Network | Action Space | Output | Algorithms | Location |
|---------|--------------|--------|------------|----------|
| `FCDAP` | Discrete | Logits over actions | REINFORCE, VPG, A3C, A2C | [chapter_11:342-391]() |
| `FCDP` | Continuous | Deterministic action | DDPG, TD3 | [chapter_12:371-428]() |
| `FCQV` | Continuous (critic) | Q-value estimate | DDPG, TD3, SAC | [chapter_12:307-363]() |

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:342-391](), [notebooks/chapter_12/chapter-12.ipynb:307-428]()

---

## FCDAP: Discrete Action Policy Network

### Architecture Overview

`FCDAP` (Fully Connected Discrete Action Policy) is a feedforward neural network that outputs action logits for discrete action spaces. It uses a categorical distribution over the logits to enable stochastic policy gradient methods.

```mermaid
graph LR
    subgraph "FCDAP Network Flow"
        Input["State<br/>shape: (nS,)"]
        InputLayer["nn.Linear<br/>input_layer"]
        ReLU1["activation_fc<br/>(default: F.relu)"]
        
        Hidden1["nn.Linear<br/>hidden_layers[0]"]
        ReLU2["activation_fc"]
        
        HiddenN["nn.Linear<br/>hidden_layers[n-1]"]
        ReLUN["activation_fc"]
        
        OutputLayer["nn.Linear<br/>output_layer"]
        Logits["Action Logits<br/>shape: (nA,)"]
        
        Input --> InputLayer
        InputLayer --> ReLU1
        ReLU1 --> Hidden1
        Hidden1 --> ReLU2
        ReLU2 --> HiddenN
        HiddenN --> ReLUN
        ReLUN --> OutputLayer
        OutputLayer --> Logits
    end
```

### Key Components

**Constructor Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `input_dim` | int | State space dimensionality (nS) |
| `output_dim` | int | Action space dimensionality (nA) |
| `hidden_dims` | tuple | Hidden layer sizes (default: (32, 32)) |
| `activation_fc` | function | Activation function (default: F.relu) |

**Core Methods:**

```mermaid
graph TD
    subgraph "FCDAP Methods"
        Init["__init__<br/>Construct layers"]
        Format["_format(state)<br/>Convert to tensor"]
        Forward["forward(state)<br/>Compute logits"]
        FullPass["full_pass(state)<br/>Sample action + log_prob + entropy"]
        SelectAction["select_action(state)<br/>Sample action"]
        SelectGreedy["select_greedy_action(state)<br/>Argmax action"]
    end
    
    Init --> Format
    Format --> Forward
    Forward --> FullPass
    Forward --> SelectAction
    Forward --> SelectGreedy
```

### Network Construction

The network is constructed with a configurable number of hidden layers:

```python
# From notebooks/chapter_11/chapter-11.ipynb:342-391
def __init__(self, input_dim, output_dim, hidden_dims=(32,32), activation_fc=F.relu):
    self.input_layer = nn.Linear(input_dim, hidden_dims[0])
    self.hidden_layers = nn.ModuleList()
    for i in range(len(hidden_dims)-1):
        hidden_layer = nn.Linear(hidden_dims[i], hidden_dims[i+1])
        self.hidden_layers.append(hidden_layer)
    self.output_layer = nn.Linear(hidden_dims[-1], output_dim)
```

### Action Selection Mechanisms

**1. Full Pass (Training):** Returns action, exploration flag, log probability, and entropy for policy gradient updates.

```mermaid
graph LR
    State["State Input"] --> Forward["forward(state)"]
    Forward --> Logits["Logits"]
    Logits --> Dist["Categorical(logits)"]
    Dist --> Sample["dist.sample()"]
    Dist --> LogProb["dist.log_prob(action)"]
    Dist --> Entropy["dist.entropy()"]
    Sample --> Action["Action"]
    LogProb --> LP["Log Probability"]
    Entropy --> Ent["Entropy"]
```

**2. Stochastic Selection (Evaluation):** Samples from the learned distribution.

**3. Greedy Selection (Testing):** Returns the action with maximum probability (`argmax`).

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:342-391]()

---

## FCDP: Continuous Deterministic Policy Network

### Architecture Overview

`FCDP` (Fully Connected Deterministic Policy) outputs deterministic continuous actions. It uses tanh activation on the output layer and rescales the output to match the environment's action bounds.

```mermaid
graph LR
    subgraph "FCDP Network Flow with Rescaling"
        Input["State<br/>shape: (nS,)"]
        InputLayer["nn.Linear<br/>input_layer"]
        Act1["activation_fc"]
        
        Hidden["nn.Linear<br/>hidden_layers"]
        ActN["activation_fc"]
        
        OutputLayer["nn.Linear<br/>output_layer<br/>size: len(action_space)"]
        Tanh["out_activation_fc<br/>(F.tanh)"]
        Rescale["rescale_fn<br/>(nn_min, nn_max)<br/>→ (env_min, env_max)"]
        Action["Continuous Action<br/>shape: (nA,)"]
        
        Input --> InputLayer
        InputLayer --> Act1
        Act1 --> Hidden
        Hidden --> ActN
        ActN --> OutputLayer
        OutputLayer --> Tanh
        Tanh --> Rescale
        Rescale --> Action
    end
```

### Action Rescaling Mechanism

The network performs a critical rescaling step to map tanh outputs ([-1, 1]) to the environment's action bounds:

| Stage | Range | Computation |
|-------|-------|-------------|
| Pre-activation | (-∞, ∞) | Linear layer output |
| Post-tanh | [-1, 1] | `tanh(output)` |
| Rescaled | [env_min, env_max] | Linear interpolation |

**Rescaling Formula:**

```
rescale_fn = (x - nn_min) * (env_max - env_min) / (nn_max - nn_min) + env_min

where:
    nn_min = tanh(-∞) = -1
    nn_max = tanh(+∞) = +1
    env_min, env_max = environment action bounds
```

### Device Management

Both `FCDP` and `FCQV` include automatic GPU device selection:

```python
# From notebooks/chapter_12/chapter-12.ipynb:390-394, 326-330
device = "cpu"
if torch.cuda.is_available():
    device = "cuda:0"
self.device = torch.device(device)
self.to(self.device)
```

The action bounds are also transferred to the appropriate device:

```python
self.env_min = torch.tensor(self.env_min, device=self.device, dtype=torch.float32)
self.env_max = torch.tensor(self.env_max, device=self.device, dtype=torch.float32)
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:371-428]()

---

## FCQV: Critic Network Architecture

### Architecture Overview

`FCQV` (Fully Connected Q-Value) implements a critic network for continuous control. Unlike the policy networks, it takes both state and action as inputs and outputs a scalar Q-value estimate.

```mermaid
graph LR
    subgraph "FCQV Network Flow with Action Concatenation"
        State["State<br/>shape: (nS,)"]
        Action["Action<br/>shape: (nA,)"]
        
        InputLayer["nn.Linear<br/>input_layer<br/>size: nS → hidden[0]"]
        Act1["activation_fc"]
        
        Concat["torch.cat<br/>(state_features, action)"]
        
        Hidden1["nn.Linear<br/>hidden_layers[0]<br/>size: hidden[0]+nA → hidden[1]"]
        Act2["activation_fc"]
        
        HiddenN["nn.Linear<br/>hidden_layers[n-1]"]
        ActN["activation_fc"]
        
        OutputLayer["nn.Linear<br/>output_layer<br/>size: hidden[-1] → 1"]
        QValue["Q-Value<br/>shape: (1,)"]
        
        State --> InputLayer
        InputLayer --> Act1
        Act1 --> Concat
        Action --> Concat
        Concat --> Hidden1
        Hidden1 --> Act2
        Act2 --> HiddenN
        HiddenN --> ActN
        ActN --> OutputLayer
        OutputLayer --> QValue
    end
```

### Action Integration Strategy

The critic uses **late action concatenation**, where actions are concatenated after the first hidden layer rather than at the input:

```python
# From notebooks/chapter_12/chapter-12.ipynb:346-353
def forward(self, state, action):
    x, u = self._format(state, action)
    x = self.activation_fc(self.input_layer(x))  # Process state first
    for i, hidden_layer in enumerate(self.hidden_layers):
        if i == 0:
            x = torch.cat((x, u), dim=1)  # Concatenate action after first layer
        x = self.activation_fc(hidden_layer(x))
    return self.output_layer(x)
```

**Architectural Rationale:**

| Approach | Layer Sizes | Advantages |
|----------|-------------|------------|
| Early concat (input) | `[nS+nA, h1, h2, 1]` | Simpler structure |
| Late concat (after layer 1) | `[nS, h1] → [h1+nA, h2, 1]` | Better state feature extraction |

The late concatenation approach allows the network to first extract meaningful state features before combining them with action information.

### Experience Loading

`FCQV` includes a `load` method to prepare batched experiences for training:

```python
# From notebooks/chapter_12/chapter-12.ipynb:355-362
def load(self, experiences):
    states, actions, new_states, rewards, is_terminals = experiences
    states = torch.from_numpy(states).float().to(self.device)
    actions = torch.from_numpy(actions).float().to(self.device)
    new_states = torch.from_numpy(new_states).float().to(self.device)
    rewards = torch.from_numpy(rewards).float().to(self.device)
    is_terminals = torch.from_numpy(is_terminals).float().to(self.device)
    return states, actions, new_states, rewards, is_terminals
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:307-363]()

---

## Network Architecture Patterns

### Common Design Elements

All three network architectures share several design patterns:

```mermaid
graph TD
    subgraph "Shared Architecture Patterns"
        ModularLayers["Modular Layer Construction<br/>nn.ModuleList for hidden layers"]
        Format["_format Method<br/>Tensor conversion + device placement"]
        Activation["Configurable Activation<br/>activation_fc parameter"]
        Device["Automatic Device Selection<br/>CPU vs CUDA"]
    end
    
    subgraph "Network-Specific Features"
        FCDAP_Dist["FCDAP: Categorical Distribution"]
        FCDP_Rescale["FCDP: Action Rescaling"]
        FCQV_Concat["FCQV: Late Action Concatenation"]
    end
    
    ModularLayers --> FCDAP_Dist
    ModularLayers --> FCDP_Rescale
    ModularLayers --> FCQV_Concat
    
    Format --> Device
    Activation --> ModularLayers
```

### Hidden Layer Construction Pattern

All networks use a consistent pattern for constructing variable-depth architectures:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Input layer | `nn.Linear(input_dim, hidden_dims[0])` | First transformation |
| Hidden layers | `nn.ModuleList([nn.Linear(h[i], h[i+1]) for i in ...])` | Intermediate processing |
| Output layer | `nn.Linear(hidden_dims[-1], output_dim)` | Final projection |

### Tensor Formatting

Each network implements a `_format` method that handles:

1. **Type checking:** Converts numpy arrays to PyTorch tensors
2. **Device placement:** Moves tensors to CPU or GPU
3. **Batch dimension:** Adds batch dimension if needed (`unsqueeze(0)`)
4. **Data type:** Ensures `float32` precision

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:342-391](), [notebooks/chapter_12/chapter-12.ipynb:307-428]()

---

## Integration with Algorithms

### FCDAP Usage in Policy Gradient Methods

```mermaid
graph TB
    subgraph "REINFORCE/VPG/A3C/A2C Training Loop"
        State["Environment State"]
        Policy["FCDAP.full_pass(state)"]
        Action["action, is_exploratory, logpa, entropy"]
        Step["env.step(action)"]
        Reward["reward, next_state"]
        
        Collect["Collect Episode"]
        Optimize["Compute Returns<br/>Policy Gradient Loss<br/>= -(discounts * returns * logpas).mean()"]
        Update["policy_optimizer.step()"]
    end
    
    State --> Policy
    Policy --> Action
    Action --> Step
    Step --> Reward
    Reward --> Collect
    Collect --> Optimize
    Optimize --> Update
```

**Policy Gradient Loss Computation:**
```python
# From notebooks/chapter_11/chapter-11.ipynb:405-417
policy_loss = -(discounts * returns * self.logpas).mean()
self.policy_optimizer.zero_grad()
policy_loss.backward()
self.policy_optimizer.step()
```

### FCDP and FCQV Usage in DDPG

```mermaid
graph TB
    subgraph "DDPG Actor-Critic Update"
        States["Batch of States"]
        Actions["Batch of Actions"]
        
        subgraph "Critic Update"
            FCQV_Online["FCQV online_value_model"]
            FCQV_Target["FCQV target_value_model"]
            QValues["Q(s, a)"]
            TargetQ["Target Q-values"]
            ValueLoss["Value Loss<br/>= MSE(Q, Target)"]
        end
        
        subgraph "Actor Update"
            FCDP_Online["FCDP online_policy_model"]
            ArgmaxA["argmax_a = policy(states)"]
            MaxQ["max_Q = value(states, argmax_a)"]
            PolicyLoss["Policy Loss<br/>= -max_Q.mean()"]
        end
    end
    
    States --> FCQV_Online
    Actions --> FCQV_Online
    FCQV_Online --> QValues
    
    States --> FCQV_Target
    FCQV_Target --> TargetQ
    
    QValues --> ValueLoss
    TargetQ --> ValueLoss
    
    States --> FCDP_Online
    FCDP_Online --> ArgmaxA
    ArgmaxA --> FCQV_Online
    FCQV_Online --> MaxQ
    MaxQ --> PolicyLoss
```

**Critic Loss:**
```python
# From notebooks/chapter_12/chapter-12.ipynb:575-585
argmax_a_q_sp = self.target_policy_model(next_states)
max_a_q_sp = self.target_value_model(next_states, argmax_a_q_sp)
target_q_sa = rewards + self.gamma * max_a_q_sp * (1 - is_terminals)
q_sa = self.online_value_model(states, actions)
td_error = q_sa - target_q_sa.detach()
value_loss = td_error.pow(2).mul(0.5).mean()
```

**Actor Loss:**
```python
# From notebooks/chapter_12/chapter-12.ipynb:587-594
argmax_a_q_s = self.online_policy_model(states)
max_a_q_s = self.online_value_model(states, argmax_a_q_s)
policy_loss = -max_a_q_s.mean()
```

### Instantiation Examples

**FCDAP for CartPole:**
```python
# From notebooks/chapter_11/chapter-11.ipynb:680-681
policy_model_fn = lambda nS, nA: FCDAP(nS, nA, hidden_dims=(128,64))
policy_optimizer_fn = lambda net, lr: optim.Adam(net.parameters(), lr=lr)
policy_optimizer_lr = 0.0005
```

**FCDP and FCQV for Continuous Control:**
```python
# Usage pattern from chapter 12 training code
nS = env.observation_space.shape[0]
nA = env.action_space.shape[0]
action_bounds = env.action_space.low, env.action_space.high

online_policy_model = FCDP(nS, action_bounds, hidden_dims=(256, 256))
online_value_model = FCQV(nS, nA, hidden_dims=(256, 256))

target_policy_model = FCDP(nS, action_bounds, hidden_dims=(256, 256))
target_value_model = FCQV(nS, nA, hidden_dims=(256, 256))
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:399-609, 669-699](), [notebooks/chapter_12/chapter-12.ipynb:536-626, 627-789]()

---

