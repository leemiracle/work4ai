<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · extra page MLP Policies · fetched 2026-11-13 -->

# MLP Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/policies/gaussian_gru_policy.py](rllab/policies/gaussian_gru_policy.py)
- [rllab/policies/gaussian_mlp_policy.py](rllab/policies/gaussian_mlp_policy.py)
- [rllab/regressors/categorical_mlp_regressor.py](rllab/regressors/categorical_mlp_regressor.py)
- [rllab/regressors/gaussian_mlp_regressor.py](rllab/regressors/gaussian_mlp_regressor.py)
- [sandbox/rocky/tf/policies/deterministic_mlp_policy.py](sandbox/rocky/tf/policies/deterministic_mlp_policy.py)
- [sandbox/rocky/tf/q_functions/__init__.py](sandbox/rocky/tf/q_functions/__init__.py)
- [sandbox/rocky/tf/q_functions/base.py](sandbox/rocky/tf/q_functions/base.py)
- [sandbox/rocky/tf/q_functions/continuous_mlp_q_function.py](sandbox/rocky/tf/q_functions/continuous_mlp_q_function.py)

</details>



## Purpose and Scope

This document describes Multilayer Perceptron (MLP) policies in rllab, which are neural network-based policies that map observations to actions using feedforward architectures. For information about recurrent neural network policies (LSTM/GRU), see [Recurrent Policies](#3.2.2).

MLP policies in rllab come in two main variants:
1. Stochastic policies (primarily Gaussian)
2. Deterministic policies

These policies form a core part of the rllab Policy System, providing the backbone for many reinforcement learning algorithms.

## MLP Policy Architecture

MLP policies implement a basic feedforward neural network architecture that transforms observations into actions. The implementation supports various configurations including different hidden layer sizes, activation functions, and output distributions.

### General Architecture

```mermaid
graph TD
    subgraph "MLP Policy Architecture"
        IN["Input Layer<br>(Observation Space)"] --> H1["Hidden Layer 1"]
        H1 --> H2["Hidden Layer 2"]
        H2 --> H3["..."]
        H3 --> OUT["Output Layer<br>(Action Space)"]
        
        subgraph "Stochastic Policy"
            OUT --> MEAN["Mean"]
            OUT --> STD["Log Standard Deviation"]
            MEAN --> DIST["Distribution"]
            STD --> DIST
            DIST --> SAMP["Sample Action"]
        end
        
        subgraph "Deterministic Policy"
            OUT --> ACTION["Action"]
        end
    end
```

Sources: [rllab/policies/gaussian_mlp_policy.py:20-112](), [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:17-55]()

## Gaussian MLP Policy

The `GaussianMLPPolicy` is a stochastic policy that outputs a Gaussian distribution over actions. It inherits from `StochasticPolicy` and is implemented using Lasagne (Theano-based).

### Class Structure

```mermaid
classDiagram
    class StochasticPolicy {
        +get_action()
        +get_actions()
    }
    class LasagnePowered {
        +get_param_values()
        +set_param_values()
    }
    class GaussianMLPPolicy {
        -_mean_network
        -_l_log_std
        -_dist
        +get_action()
        +get_actions()
        +dist_info_sym()
        +log_diagnostics()
    }
    StochasticPolicy <|-- GaussianMLPPolicy
    LasagnePowered <|-- GaussianMLPPolicy
```

Sources: [rllab/policies/gaussian_mlp_policy.py:20-112]()

### Key Parameters

The `GaussianMLPPolicy` accepts various parameters to configure its behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env_spec` | `EnvSpec` | required | Specification of the environment |
| `hidden_sizes` | tuple | `(32, 32)` | Sizes of hidden layers |
| `learn_std` | bool | `True` | Whether standard deviation is trainable |
| `init_std` | float | `1.0` | Initial standard deviation |
| `adaptive_std` | bool | `False` | Whether std is state-dependent |
| `std_share_network` | bool | `False` | Whether mean and std share network |
| `std_hidden_sizes` | tuple | `(32, 32)` | Sizes of std hidden layers |
| `min_std` | float | `1e-6` | Minimum standard deviation |
| `hidden_nonlinearity` | function | `tanh` | Activation for hidden layers |
| `output_nonlinearity` | function | `None` | Activation for output layer |

Sources: [rllab/policies/gaussian_mlp_policy.py:21-53]()

### Implementation Details

The policy uses a `MLP` (Multi-Layer Perceptron) network from the `rllab.core.network` module to map observations to action distribution parameters. For Gaussian policies, the network outputs:

1. **Mean vector**: The expected action values
2. **Log standard deviation vector**: Determines action variability

These outputs parameterize a `DiagonalGaussian` distribution, which is used to sample actions.

```mermaid
graph TD
    subgraph "GaussianMLPPolicy Internal Architecture"
        OBS["Observation"] --> FLAT["Flattened Observation"]
        FLAT --> MLP["Mean Network (MLP)"]
        
        subgraph "Standard Deviation Calculation"
            direction LR
            ADAPT{{"adaptive_std?"}}
            ADAPT -->|"Yes"| STD_NET["Std Network (MLP)"]
            ADAPT -->|"No"| PARAM["Parameter Layer<br>(Fixed or Trainable)"]
        end
        
        MLP --> MEAN["Mean Vector"]
        STD_NET --> LOG_STD["Log Std Vector"]
        PARAM --> LOG_STD
        
        MEAN --> SAMPLE["Sample Action"]
        LOG_STD --> SAMPLE
        
        RND["Random Normal"] --> SAMPLE
    end
```

Sources: [rllab/policies/gaussian_mlp_policy.py:60-102](), [rllab/policies/gaussian_mlp_policy.py:118-137]()

### Action Generation

The policy generates actions by:
1. Flattening the observation
2. Passing it through the neural network to get mean and log std
3. Sampling from the resulting Gaussian distribution:
   ```
   action = random_normal * exp(log_std) + mean
   ```

Sources: [rllab/policies/gaussian_mlp_policy.py:124-130]()

## Deterministic MLP Policy

The `DeterministicMLPPolicy` is implemented in TensorFlow and provides a deterministic mapping from observations to actions. It inherits from `Policy` and `LayersPowered`.

### Class Structure

```mermaid
classDiagram
    class Policy {
        +get_action()
        +get_actions()
    }
    class LayersPowered {
        +get_param_values()
        +set_param_values()
    }
    class Serializable {
        +quick_init()
    }
    class DeterministicMLPPolicy {
        -prob_network
        -_l_prob
        -_l_obs
        -_f_prob
        +get_action()
        +get_actions()
        +get_action_sym()
    }
    Policy <|-- DeterministicMLPPolicy
    LayersPowered <|-- DeterministicMLPPolicy
    Serializable <|-- DeterministicMLPPolicy
```

Sources: [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:17-74]()

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | string | required | Name of the policy |
| `env_spec` | `EnvSpec` | required | Specification of the environment |
| `hidden_sizes` | tuple | `(32, 32)` | Sizes of hidden layers |
| `hidden_nonlinearity` | function | `tf.nn.relu` | Activation for hidden layers |
| `output_nonlinearity` | function | `tf.nn.tanh` | Activation for output layer |
| `prob_network` | `MLP` | `None` | Custom network (if provided) |
| `bn` | bool | `False` | Whether to use batch normalization |

Sources: [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:18-26]()

### Implementation Details

The `DeterministicMLPPolicy` uses a TensorFlow implementation of `MLP` that directly outputs action values without a distribution layer. Key components include:

1. A probability network (`prob_network`) that maps observations to actions
2. Compiled TensorFlow functions for efficient action prediction

Actions are generated deterministically without sampling, making this policy suitable for algorithms like DDPG that require deterministic policies.

Sources: [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:29-46](), [sandbox/rocky/tf/policies/deterministic_mlp_policy.py:61-71]()

## Usage Examples

### Creating a Gaussian MLP Policy

To create a Gaussian MLP policy for a continuous action space:

```python
from rllab.policies.gaussian_mlp_policy import GaussianMLPPolicy

policy = GaussianMLPPolicy(
    env_spec=env.spec,
    hidden_sizes=(64, 32),
    hidden_nonlinearity=tf.nn.relu,
    learn_std=True
)
```

### Creating a Deterministic MLP Policy (TensorFlow)

For algorithms requiring deterministic policies:

```python
from sandbox.rocky.tf.policies.deterministic_mlp_policy import DeterministicMLPPolicy

policy = DeterministicMLPPolicy(
    name="deterministic_policy",
    env_spec=env.spec,
    hidden_sizes=(64, 32),
    hidden_nonlinearity=tf.nn.relu,
    output_nonlinearity=tf.nn.tanh
)
```

## Integration with Q-Functions

MLP policies can be used alongside MLP Q-functions in algorithms like DDPG:

```mermaid
graph TD
    subgraph "Actor-Critic Architecture with MLPs"
        OBS["Observation"] --> POLICY["DeterministicMLPPolicy"]
        OBS --> QFUNC["ContinuousMLPQFunction"]
        ACTION["Action"] --> QFUNC
        POLICY --> ACTION
        QFUNC --> QVAL["Q-Value"]
    end
```

Sources: [sandbox/rocky/tf/q_functions/continuous_mlp_q_function.py:16-83]()

## Advanced Features

### Adaptive Standard Deviation

Gaussian MLP policies support adaptive standard deviation, where the standard deviation depends on the state rather than being a global parameter:

```mermaid
graph TD
    subgraph "Adaptive vs Fixed Standard Deviation"
        OBS["Observation"] --> MEAN_NET["Mean Network"]
        
        OBS -->|"adaptive_std=True"| STD_NET["Std Network"]
        MEAN_NET --> MEAN["Action Mean"]
        STD_NET --> LOG_STD["Log Std"]
        
        subgraph "Fixed Std (adaptive_std=False)"
            PARAM["Global Parameters<br>(learn_std=True/False)"] --> FIXED_STD["Fixed Log Std"]
        end
    end
```

Sources: [rllab/policies/gaussian_mlp_policy.py:77-94]()

### Customizing Output Distributions

While the default implementation uses `DiagonalGaussian`, the architecture supports alternative distributions through the `dist_cls` parameter:

```python
from rllab.distributions.categorical import Categorical

# For discrete action spaces
categorical_policy = GaussianMLPPolicy(
    env_spec=env.spec,
    hidden_sizes=(64, 32),
    dist_cls=Categorical
)
```

### Shared Parameter Networks

For more complex policy architectures, the `std_share_network` parameter allows the mean and standard deviation networks to share parameters, which can be useful for smaller models or when the policy needs to capture complex state-dependent variance.

Sources: [rllab/policies/gaussian_mlp_policy.py:28-36]()

---

