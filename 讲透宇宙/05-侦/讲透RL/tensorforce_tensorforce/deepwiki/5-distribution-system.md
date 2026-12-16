<!-- source: DeepWiki mcp.deepwiki.com · repo tensorforce/tensorforce · page 5 Distribution System · fetched 2026-11-13 -->

# Distribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorforce/core/distributions/bernoulli.py](tensorforce/core/distributions/bernoulli.py)
- [tensorforce/core/distributions/beta.py](tensorforce/core/distributions/beta.py)
- [tensorforce/core/distributions/categorical.py](tensorforce/core/distributions/categorical.py)
- [tensorforce/core/distributions/distribution.py](tensorforce/core/distributions/distribution.py)
- [tensorforce/core/distributions/gaussian.py](tensorforce/core/distributions/gaussian.py)
- [tensorforce/core/objectives/deterministic_policy_gradient.py](tensorforce/core/objectives/deterministic_policy_gradient.py)
- [tensorforce/core/objectives/policy_gradient.py](tensorforce/core/objectives/policy_gradient.py)
- [tensorforce/core/objectives/value.py](tensorforce/core/objectives/value.py)
- [tensorforce/core/policies/action_value.py](tensorforce/core/policies/action_value.py)
- [tensorforce/core/policies/parametrized_distributions.py](tensorforce/core/policies/parametrized_distributions.py)
- [tensorforce/core/policies/policy.py](tensorforce/core/policies/policy.py)

</details>



## Purpose and Overview

The Distribution System in Tensorforce handles probability distributions for action selection in reinforcement learning agents. It transforms neural network outputs into actionable decisions that can be either deterministic (when exploiting learned policies) or stochastic (when exploring the environment). This system is core to implementing various reinforcement learning algorithms, particularly policy gradient methods.

This page documents the distribution architecture, available distribution types, and how they integrate with policies and learning objectives. For information about the Policy System which uses these distributions, see the [Agent Implementations](#3) page.

## Distribution Architecture

The Distribution System consists of a base `Distribution` class and several specific implementations for different action types. Each distribution handles transforming raw network outputs into probability distributions, sampling actions from these distributions, and computing various statistical measures required for reinforcement learning algorithms.

```mermaid
classDiagram
    class Distribution {
        +parametrize(x, conditions)
        +mode(parameters, independent)
        +sample(parameters, temperature, independent)
        +log_probability(parameters, action)
        +entropy(parameters)
        +kl_divergence(parameters1, parameters2)
        +action_value(parameters, action)
        +state_value(parameters)
    }
    Distribution <|-- Categorical
    Distribution <|-- Gaussian
    Distribution <|-- Beta
    Distribution <|-- Bernoulli
    
    class Categorical {
        +temperature_mode
        +action_values
        +temperature
    }
    
    class Gaussian {
        +stddev_mode
        +bounded_transform
        +mean
        +stddev
    }
    
    class Beta {
        +alpha
        +beta
    }
    
    class Bernoulli {
        +logit
    }
```

Sources: [tensorforce/core/distributions/distribution.py](), [tensorforce/core/distributions/categorical.py](), [tensorforce/core/distributions/gaussian.py](), [tensorforce/core/distributions/beta.py](), [tensorforce/core/distributions/bernoulli.py]()

### Base Distribution Interface

All distribution implementations derive from the abstract `Distribution` base class, which defines the common interface:

```mermaid
flowchart TD
    subgraph "Distribution Interface Methods"
        A["parametrize(x, conditions)"] --> B["parameters"]
        B --> C["mode(parameters)"]
        B --> D["sample(parameters, temperature)"]
        B --> E["log_probability(parameters, action)"]
        B --> F["entropy(parameters)"]
        B --> G["kl_divergence(parameters1, parameters2)"]
        B --> H["action_value(parameters, action)"]
        B --> I["state_value(parameters)"]
    end
```

Sources: [tensorforce/core/distributions/distribution.py:19-159]()

The key methods in the `Distribution` interface include:

- **parametrize**: Transforms neural network outputs into distribution parameters
- **mode**: Returns the most likely action (used for deterministic policy execution)
- **sample**: Samples an action from the distribution (used for exploration)
- **log_probability**: Computes the log probability of a given action
- **entropy**: Calculates distribution entropy (measuring uncertainty)
- **kl_divergence**: Computes KL divergence between two distributions (used in some algorithms like TRPO)
- **action_value**: Computes action value estimate from distribution parameters
- **state_value**: Computes state value estimate from distribution parameters

## Distribution Types

The framework includes four primary distribution types for different action spaces:

### Categorical Distribution

The `Categorical` distribution handles discrete integer actions. It transforms logits into probabilities using the softmax function.

**Key characteristics:**
- Used for discrete action spaces (e.g., choosing from N discrete actions)
- Supports temperature parameter for controlling exploration
- Optional action masking for constrained action spaces

**Implementation details:**
- Network outputs are transformed into logits for each possible action
- Softmax function converts logits to probabilities
- Temperature scaling controls exploration vs. exploitation
- Sampling uses Gumbel distribution for numerical stability

Sources: [tensorforce/core/distributions/categorical.py:25-411]()

### Gaussian Distribution

The `Gaussian` distribution handles continuous unbounded actions. It parametrizes mean and standard deviation.

**Key characteristics:**
- Used for continuous unbounded action spaces
- Can be transformed for bounded action spaces using tanh or clipping
- Supports predicted or global standard deviation modes

**Implementation details:**
- Network outputs parametrize mean and (optionally) standard deviation
- Standard deviation uses softplus transformation for numerical stability
- Sampling adds scaled Gaussian noise to mean
- Bounded transformations can map unbounded Gaussian samples to bounded ranges

Sources: [tensorforce/core/distributions/gaussian.py:25-414]()

### Beta Distribution

The `Beta` distribution handles continuous bounded actions directly. It parametrizes alpha and beta shape parameters.

**Key characteristics:**
- Specifically designed for bounded continuous action spaces
- Naturally bounded between 0 and 1, then scaled to action range
- Provides more nuanced control near boundaries than transformed Gaussian

**Implementation details:**
- Network outputs parametrize alpha and beta (both ≥ 1)
- Sampling uses gamma distribution for generating beta-distributed values
- Action range scaling maps [0,1] to [min_value, max_value]

Sources: [tensorforce/core/distributions/beta.py:25-273]()

### Bernoulli Distribution

The `Bernoulli` distribution handles binary boolean actions. It parametrizes a single probability.

**Key characteristics:**
- Used for binary action spaces (true/false decisions)
- Simplest distribution type

**Implementation details:**
- Network output is transformed via sigmoid to get probability
- Sampling compares probability against uniform random value
- Mode returns true if probability ≥ 0.5

Sources: [tensorforce/core/distributions/bernoulli.py:24-231]()

## Distribution Selection Flow

The following diagram shows how distributions are selected based on action specifications:

```mermaid
flowchart TD
    A["Action Specification"] --> B{"Action Type?"}
    B -->|"bool"| C["Bernoulli Distribution"]
    B -->|"int"| D{"Discrete?"}
    D -->|"Yes"| E["Categorical Distribution"]
    B -->|"float"| F{"Bounded?"}
    F -->|"Yes"| G{"use_beta_distribution?"}
    G -->|"Yes"| H["Beta Distribution"]
    G -->|"No"| I["Gaussian Distribution\nwith bounded_transform"]
    F -->|"No"| J["Gaussian Distribution"]
```

Sources: [tensorforce/core/policies/parametrized_distributions.py:86-130]()

## Action Selection Process

The distribution system plays a central role in the action selection process, as shown in the following sequence diagram:

```mermaid
sequenceDiagram
    participant Policy as "Policy"
    participant Network as "Neural Network"
    participant Distribution as "Distribution"
    participant Environment as "Environment"
    
    Policy->>Network: Apply(states)
    Network-->>Policy: network_output
    Policy->>Distribution: parametrize(network_output)
    Distribution-->>Policy: distribution_parameters
    
    alt Deterministic (Exploitation)
        Policy->>Distribution: mode(parameters)
    else Stochastic (Exploration)
        Policy->>Distribution: sample(parameters, temperature)
    end
    
    Distribution-->>Policy: actions
    Policy->>Environment: Execute(actions)
```

Sources: [tensorforce/core/policies/parametrized_distributions.py:172-237]()

## Integration with Policies

The primary integration point for distributions is the `ParametrizedDistributions` policy class, which manages distribution instances for all action components.

```mermaid
flowchart TD
    subgraph "Policy System"
        A["ParametrizedDistributions Policy"]
        B["Network"]
        C["Distributions Registry"]
        D["Temperature Parameter"]
    end
    
    A -->|"contains"| B
    A -->|"manages"| C
    A -->|"configures"| D
    
    C -->|"creates"| E["Distribution Instances"]
    
    E -->|"includes"| F["Categorical"]
    E -->|"includes"| G["Gaussian"]
    E -->|"includes"| H["Beta"]
    E -->|"includes"| I["Bernoulli"]
    
    B -->|"outputs"| J["Network Embeddings"]
    J -->|"parameterize"| E
    E -->|"produce"| K["Actions"]
```

Sources: [tensorforce/core/policies/parametrized_distributions.py:23-441]()

The `ParametrizedDistributions` policy:
1. Creates appropriate distribution objects for each action component
2. Processes states through neural networks to get embeddings
3. Uses these embeddings to parametrize distributions
4. Gets actions by sampling from distributions or taking modes
5. Provides entropy, log probabilities, and other statistics needed for learning

## Application in Reinforcement Learning Objectives

Distributions are central to implementing various reinforcement learning objectives:

### Policy Gradient Methods

For policy gradient methods (PPO, TRPO, VPG), distributions provide:
- Action sampling for exploration
- Log probabilities for computing policy gradient
- Entropy for exploration bonus
- KL divergence for trust region methods

```python
# Example from Policy Gradient objective
log_probability = policy.log_probability(
    states=states, horizons=horizons, internals=internals, 
    auxiliaries=auxiliaries, actions=actions
)
scaled_target = log_probability * reward  # Basic policy gradient
loss = -scaled_target  # Maximize objective by minimizing negative
```

Sources: [tensorforce/core/objectives/policy_gradient.py:76-152]()

### Deterministic Policy Gradient

For DPG and DDPG, distributions (typically Gaussian) are used implicitly to execute the deterministic policy.

Sources: [tensorforce/core/objectives/deterministic_policy_gradient.py:23-91]()

### Value-Based Methods

For value-based methods (like DQN variants), categorical distributions enable action selection based on Q-values.

Sources: [tensorforce/core/objectives/value.py:22-164]()

## Distribution Parametrization Examples

The following table shows how different distributions are parametrized:

| Distribution | Network Output Transform | Parameters | Action Output |
|--------------|--------------------------|------------|--------------|
| Categorical | Linear + Softmax | Probabilities for each discrete action | Index of selected action |
| Gaussian | Linear layers for mean and stddev | Mean and standard deviation | Continuous value, optionally bounded |
| Beta | Linear transforms for alpha and beta | Alpha and beta shape parameters | Value in [min_value, max_value] range |
| Bernoulli | Linear + Sigmoid | Probability of true action | Boolean true/false |

Sources: [tensorforce/core/distributions/categorical.py:142-252](), [tensorforce/core/distributions/gaussian.py:143-186](), [tensorforce/core/distributions/beta.py:105-134](), [tensorforce/core/distributions/bernoulli.py:91-115]()

## Parameters and Customization

Distributions can be customized through various parameters. Some key configuration options:

### Categorical Distribution Parameters
- `temperature_mode`: Controls whether temperature is predicted or global
- `skip_linear`: Option to skip implicit linear layer

### Gaussian Distribution Parameters
- `stddev_mode`: How standard deviation is parametrized ("predicted" or "global")
- `bounded_transform`: How to handle bounded action spaces ("clipping" or "tanh")

### Beta Distribution
- No specific parameters beyond the base distribution parameters

### Bernoulli Distribution
- No specific parameters beyond the base distribution parameters

### Temperature Control
Temperature is a crucial parameter for controlling exploration vs. exploitation:
- Higher temperature values increase exploration
- Lower values make actions more deterministic
- Can be specified globally or per-action
- Can be annealed over time using parameter schedules

Sources: [tensorforce/core/distributions/categorical.py:25-45](), [tensorforce/core/distributions/gaussian.py:26-45]()

## Entropy and Exploration

Distributions play a key role in exploration through:

1. **Action sampling**: Stochastic action selection based on distribution parameters
2. **Entropy calculation**: Measuring the uncertainty in the policy
3. **Entropy regularization**: Adding entropy bonus to encourage exploration
4. **Temperature scaling**: Controlling the randomness of sampling

```mermaid
flowchart LR
    A["Neural Network"] --> B["Distribution Parameters"]
    B --> C["Action Sampling"]
    B --> D["Entropy Calculation"]
    E["Temperature"] --> C
    D --> F["Entropy Bonus"]
    F --> G["Learning Objective"]
    C --> H["Agent Behavior"]
```

Sources: [tensorforce/core/distributions/categorical.py:383-388](), [tensorforce/core/distributions/gaussian.py:346-354](), [tensorforce/core/distributions/beta.py:239-254](), [tensorforce/core/distributions/bernoulli.py:193-201]()

---

