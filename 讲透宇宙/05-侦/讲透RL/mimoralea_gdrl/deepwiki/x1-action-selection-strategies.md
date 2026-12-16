<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · extra page Action Selection Strategies · fetched 2026-11-13 -->

# Action Selection Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)

</details>



## Purpose and Scope

This document describes the action selection strategies used in value-based deep reinforcement learning algorithms. These strategies control the exploration-exploitation tradeoff during training by determining how actions are selected based on Q-values from the neural network. The implementations covered are `GreedyStrategy`, `EGreedyStrategy`, `EGreedyLinearStrategy`, `EGreedyExpStrategy`, and `SoftMaxStrategy`.

For information about the neural network architectures that produce Q-values, see [Neural Network Architectures](#4.1.1). For the training loop that uses these strategies, see [DQN and Double DQN](#4.1.2).

---

## Strategy Interface

All action selection strategies implement a common interface centered around the `select_action` method. Each strategy maintains an `exploratory_action_taken` attribute to track whether exploration occurred.

**Common Interface Pattern:**
- `select_action(model, state)` → returns integer action
- `exploratory_action_taken` → boolean attribute indicating if last action was exploratory

The `model` parameter is a PyTorch neural network (typically `FCQ` or `FCDuelingQ`) that outputs Q-values for each action given a state. Strategies use these Q-values to make action selection decisions, either greedily or with exploration.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:342-375](), [notebooks/chapter_10/chapter-10.ipynb:343-493]()

---

## Strategy Architecture

```mermaid
graph TB
    subgraph "Strategy Interface"
        SI["select_action(model, state)"]
        EA["exploratory_action_taken"]
    end
    
    subgraph "Greedy Strategies"
        GS["GreedyStrategy"]
        GS -->|"implements"| SI
        GS -->|"sets"| EA
    end
    
    subgraph "Epsilon-Greedy Family"
        EG["EGreedyStrategy<br/>fixed epsilon"]
        EGL["EGreedyLinearStrategy<br/>linear decay"]
        EGE["EGreedyExpStrategy<br/>exponential decay"]
        
        EG -->|"implements"| SI
        EGL -->|"implements"| SI
        EGE -->|"implements"| SI
        
        EG -->|"sets"| EA
        EGL -->|"sets"| EA
        EGE -->|"sets"| EA
    end
    
    subgraph "Temperature-Based"
        SMS["SoftMaxStrategy<br/>Boltzmann exploration"]
        SMS -->|"implements"| SI
        SMS -->|"sets"| EA
    end
    
    Model["PyTorch Model<br/>FCQ or FCDuelingQ"]
    Model -->|"Q-values"| SI
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:342-436](), [notebooks/chapter_10/chapter-10.ipynb:343-493]()

---

## GreedyStrategy

The simplest strategy that always selects the action with the highest Q-value. This is a pure exploitation strategy with no exploration.

**Implementation Location:** [notebooks/chapter_09/chapter-09.ipynb:342-350]()

**Key Characteristics:**
- Always selects `argmax(Q(s, a))`
- `exploratory_action_taken` is always `False`
- Used during evaluation, not training
- No parameters to configure

**Pseudocode:**
```python
def select_action(model, state):
    q_values = model(state).detach().numpy()
    return argmax(q_values)
```

**Usage:** This strategy is typically assigned to the `evaluation_strategy` in agent configurations, ensuring that performance evaluations use deterministic, optimal action selection.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:342-350](), [notebooks/chapter_10/chapter-10.ipynb:343-351]()

---

## Epsilon-Greedy Strategies

Epsilon-greedy strategies form the core exploration approach in DQN variants. With probability ε, they select a random action (explore); otherwise, they select the greedy action (exploit).

### EGreedyStrategy (Fixed Epsilon)

Uses a constant epsilon value throughout training.

**Implementation Location:** [notebooks/chapter_09/chapter-09.ipynb:358-375]()

**Parameters:**
- `epsilon` (default: 0.1) - Probability of random action selection

**Behavior:**
```python
def select_action(model, state):
    q_values = model(state).detach().numpy()
    if random() > epsilon:
        action = argmax(q_values)  # exploit
    else:
        action = random_int(num_actions)  # explore
    exploratory_action_taken = (action != argmax(q_values))
    return action
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:358-375](), [notebooks/chapter_10/chapter-10.ipynb:359-376]()

---

### EGreedyLinearStrategy (Linear Decay)

Linearly decreases epsilon from an initial value to a minimum over a specified number of steps.

**Implementation Location:** [notebooks/chapter_09/chapter-09.ipynb:407-436]()

**Parameters:**
- `init_epsilon` (default: 1.0) - Starting exploration rate
- `min_epsilon` (default: 0.1) - Minimum exploration rate
- `decay_steps` (default: 20000) - Steps over which to decay

**Decay Formula:**
```
epsilon(t) = (init_epsilon - min_epsilon) * (1 - t/decay_steps) + min_epsilon
epsilon(t) = clip(epsilon(t), min_epsilon, init_epsilon)
```

**Key Features:**
- Maintains internal timestep counter `self.t`
- Updates epsilon after each action via `_epsilon_update()`
- Epsilon reaches `min_epsilon` at step `decay_steps` and remains constant

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:407-436](), [notebooks/chapter_10/chapter-10.ipynb:384-413]()

---

### EGreedyExpStrategy (Exponential Decay)

Uses exponential decay to decrease epsilon more rapidly in early training, then more slowly later.

**Implementation Location:** [notebooks/chapter_10/chapter-10.ipynb:421-450]()

**Parameters:**
- `init_epsilon` (default: 1.0) - Starting exploration rate  
- `min_epsilon` (default: 0.1) - Minimum exploration rate
- `decay_steps` (default: 20000) - Steps over which to decay

**Decay Implementation:**
```python
# Pre-compute epsilon values
epsilons = 0.01 / logspace(-2, 0, decay_steps, endpoint=False) - 0.01
epsilons = epsilons * (init_epsilon - min_epsilon) + min_epsilon
```

**Key Features:**
- Pre-computes entire decay schedule using `np.logspace`
- Provides faster initial decay than linear schedule
- More gradual decay in later training phases
- Epsilon lookup is O(1) after initialization

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:421-450]()

---

## SoftMaxStrategy (Boltzmann Exploration)

Uses a temperature-based probability distribution over actions instead of epsilon-greedy selection. Higher Q-values receive higher probabilities, with temperature controlling the randomness.

**Implementation Location:** [notebooks/chapter_10/chapter-10.ipynb:458-493]()

**Parameters:**
- `init_temp` (default: 1.0) - Initial temperature
- `min_temp` (default: 0.3) - Minimum temperature  
- `exploration_ratio` (default: 0.8) - Fraction of max_steps used for decay
- `max_steps` (default: 25000) - Total training steps

**Temperature Decay:**
```
temp(t) = (init_temp - min_temp) * (1 - t/(max_steps * exploration_ratio)) + min_temp
temp(t) = clip(temp(t), min_temp, init_temp)
```

**Action Selection:**
```python
def select_action(model, state):
    q_values = model(state).detach().numpy()
    temp = _update_temp()
    
    # Compute softmax probabilities
    scaled_qs = q_values / temp
    norm_qs = scaled_qs - scaled_qs.max()  # numerical stability
    exp_qs = exp(norm_qs)
    probs = exp_qs / sum(exp_qs)
    
    # Sample action from distribution
    action = random_choice(actions, p=probs)
    return action
```

**Key Features:**
- High temperature → more uniform distribution (more exploration)
- Low temperature → peaked distribution (more exploitation)
- Naturally handles action preference based on Q-value magnitudes
- No hard cutoff between exploration and exploitation

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:458-493]()

---

## Integration with Training Loop

Action selection strategies are integrated into the agent's `interaction_step` method, which is called repeatedly during training episodes.

```mermaid
graph LR
    subgraph "Training Episode Loop"
        State["Current State"]
        Strategy["training_strategy<br/>select_action"]
        Env["Environment<br/>env.step"]
        NextState["Next State"]
        Buffer["ReplayBuffer<br/>store"]
        
        State -->|"state"| Strategy
        Model["online_model<br/>Q-values"] -->|"q_values"| Strategy
        Strategy -->|"action"| Env
        Env -->|"next_state,<br/>reward,<br/>done"| NextState
        State -->|"experience"| Buffer
        NextState -->|"loop"| State
    end
    
    subgraph "Strategy Types"
        Train["training_strategy<br/>EGreedy variants<br/>SoftMax"]
        Eval["evaluation_strategy<br/>GreedyStrategy"]
    end
    
    Train -.->|"used during<br/>interaction_step"| Strategy
    Eval -.->|"used during<br/>evaluate"| Strategy
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:39-116](), [notebooks/chapter_10/chapter-10.ipynb:657-667]()

---

## DQN Agent Integration

The following table shows how strategies are configured in DQN-based agents:

| Agent Method | Strategy Parameter | Typical Value |
|--------------|-------------------|---------------|
| `__init__` | `training_strategy_fn` | Lambda returning `EGreedyLinearStrategy()` or `EGreedyExpStrategy()` |
| `__init__` | `evaluation_strategy_fn` | Lambda returning `GreedyStrategy()` |
| `train` | `self.training_strategy` | Instantiated from `training_strategy_fn` |
| `train` | `self.evaluation_strategy` | Instantiated from `evaluation_strategy_fn` |
| `interaction_step` | Uses `self.training_strategy` | Called on each environment step |
| `evaluate` | Uses `self.evaluation_strategy` | Called during periodic evaluation |

**Code Example from DQN Agent:**

[notebooks/chapter_10/chapter-10.ipynb:657-667]() shows the `interaction_step` method:
```python
def interaction_step(self, state, env):
    action = self.training_strategy.select_action(self.online_model, state)
    new_state, reward, is_terminal, info = env.step(action)
    # ... store experience ...
    self.episode_exploration[-1] += int(self.training_strategy.exploratory_action_taken)
    return new_state, is_terminal
```

The `exploratory_action_taken` attribute is used to track exploration statistics during training.

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:615-865]()

---

## Decay Schedule Comparison

The different epsilon-greedy variants produce distinct exploration schedules. Understanding these differences helps in selecting the appropriate strategy for a given problem.

```mermaid
graph TB
    subgraph "Decay Characteristics"
        Fixed["EGreedyStrategy<br/>Constant: ε = 0.1<br/>No decay"]
        Linear["EGreedyLinearStrategy<br/>Linear: ε(t) = 1.0 - 0.9*(t/20000)<br/>Uniform decay rate"]
        Exp["EGreedyExpStrategy<br/>Exponential: ε(t) via logspace<br/>Fast early, slow late"]
    end
    
    subgraph "Training Phases"
        Early["Early Training<br/>t < 5000"]
        Mid["Mid Training<br/>5000 ≤ t < 15000"]
        Late["Late Training<br/>t ≥ 15000"]
    end
    
    Exp -->|"High exploration"| Early
    Linear -->|"Medium exploration"| Early
    Fixed -->|"Low exploration"| Early
    
    Exp -->|"Medium exploration"| Mid
    Linear -->|"Medium exploration"| Mid
    Fixed -->|"Low exploration"| Mid
    
    Exp -->|"Low exploration"| Late
    Linear -->|"Low exploration"| Late
    Fixed -->|"Low exploration"| Late
```

**Typical Epsilon Values at Different Steps:**

| Strategy | Step 0 | Step 5000 | Step 10000 | Step 20000+ |
|----------|--------|-----------|------------|-------------|
| EGreedyStrategy | 0.10 | 0.10 | 0.10 | 0.10 |
| EGreedyLinearStrategy | 1.00 | 0.55 | 0.10 | 0.10 |
| EGreedyExpStrategy | 1.00 | ~0.15 | ~0.10 | 0.10 |

**Visualization Example:** [notebooks/chapter_09/chapter-09.ipynb:394-398]() demonstrates plotting epsilon values over time for `EGreedyStrategy`.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:394-398](), [notebooks/chapter_09/chapter-09.ipynb:407-436](), [notebooks/chapter_10/chapter-10.ipynb:421-450]()

---

## Temperature vs Epsilon Comparison

SoftMaxStrategy uses temperature instead of epsilon, providing a fundamentally different exploration mechanism:

| Aspect | Epsilon-Greedy | SoftMax (Boltzmann) |
|--------|----------------|---------------------|
| **Selection Method** | Binary: random or greedy | Probabilistic over all actions |
| **Parameter** | ε ∈ [0, 1] | τ (temperature) ∈ (0, ∞) |
| **Exploration Type** | Uniform random over actions | Weighted by Q-values |
| **Action Preferences** | All non-greedy actions equal | Higher Q → higher probability |
| **Greedy Limit** | ε → 0 | τ → 0 |
| **Random Limit** | ε → 1 | τ → ∞ |

**SoftMax Probability Formula:**
```
P(a|s) = exp(Q(s,a)/τ) / Σ_a' exp(Q(s,a')/τ)
```

Where τ is temperature. As τ decreases, the distribution becomes more peaked around the highest Q-value.

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:458-493]()

---

## Practical Usage Examples

### Configuration for DQN Training

Typical configuration when instantiating a DQN agent:

```python
# Training strategy with linear decay
training_strategy_fn = lambda: EGreedyLinearStrategy(
    init_epsilon=1.0,
    min_epsilon=0.1,
    decay_steps=20000
)

# Evaluation strategy (always greedy)
evaluation_strategy_fn = lambda: GreedyStrategy()

# Agent initialization
agent = DDQN(
    # ... other parameters ...
    training_strategy_fn=training_strategy_fn,
    evaluation_strategy_fn=evaluation_strategy_fn,
    # ...
)
```

### Exploration Rate Tracking

The training loop tracks exploration statistics:

[notebooks/chapter_10/chapter-10.ipynb:752-755]() shows exploration ratio calculation:
```python
lst_100_exp_rat = np.array(
    self.episode_exploration[-100:]) / np.array(self.episode_timestep[-100:])
mean_100_exp_rat = np.mean(lst_100_exp_rat)
```

This computes the fraction of actions that were exploratory in the last 100 episodes, providing insight into the exploration-exploitation balance.

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:678-787]()

---

## Strategy Selection Guidelines

| Use Case | Recommended Strategy | Rationale |
|----------|---------------------|-----------|
| **Fast prototyping** | `EGreedyStrategy(epsilon=0.1)` | Simple, no hyperparameters to tune |
| **Standard training** | `EGreedyLinearStrategy()` | Balanced exploration schedule |
| **Sample-efficient learning** | `EGreedyExpStrategy()` | Rapid early exploration, careful late exploitation |
| **Continuous control** | `SoftMaxStrategy()` | Smooth probability distributions |
| **Evaluation/testing** | `GreedyStrategy()` | Deterministic, optimal behavior |

**Key Hyperparameters to Tune:**
- **Decay steps**: Should roughly match total training steps divided by 2-4
- **Min epsilon**: Typically 0.01-0.1 for continued exploration
- **Init epsilon**: Usually 1.0 to ensure thorough early exploration
- **Temperature ratio**: For SoftMax, adjust based on Q-value scales

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:342-436](), [notebooks/chapter_10/chapter-10.ipynb:343-493]()

---

