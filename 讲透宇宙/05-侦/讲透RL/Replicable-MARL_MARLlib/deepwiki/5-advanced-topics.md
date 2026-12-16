<!-- source: DeepWiki mcp.deepwiki.com · repo Replicable-MARL/MARLlib · page 5 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marllib/marl/algos/hyperparams/finetuned/mpe/coma.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/coma.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/hatrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/hatrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/ia2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/ia2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/itrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/itrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/maa2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/maa2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/matrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/matrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/vda2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/vda2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml)
- [marllib/marl/algos/scripts/__init__.py](marllib/marl/algos/scripts/__init__.py)
- [marllib/marl/algos/utils/centralized_critic.py](marllib/marl/algos/utils/centralized_critic.py)
- [marllib/marl/models/zoo/encoder/base_encoder.py](marllib/marl/models/zoo/encoder/base_encoder.py)
- [marllib/marl/models/zoo/encoder/cc_encoder.py](marllib/marl/models/zoo/encoder/cc_encoder.py)
- [marllib/marl/models/zoo/mlp/base_mlp.py](marllib/marl/models/zoo/mlp/base_mlp.py)
- [marllib/marl/models/zoo/mlp/cc_mlp.py](marllib/marl/models/zoo/mlp/cc_mlp.py)
- [marllib/marl/models/zoo/mlp/jointQ_mlp.py](marllib/marl/models/zoo/mlp/jointQ_mlp.py)
- [marllib/marl/models/zoo/rnn/base_rnn.py](marllib/marl/models/zoo/rnn/base_rnn.py)
- [marllib/marl/models/zoo/rnn/cc_rnn.py](marllib/marl/models/zoo/rnn/cc_rnn.py)
- [marllib/marl/models/zoo/rnn/jointQ_rnn.py](marllib/marl/models/zoo/rnn/jointQ_rnn.py)

</details>



This page covers advanced concepts and techniques for experienced users of MARLlib. It provides guidance on customizing neural network models, tuning hyperparameters for optimal performance, and contributing to the MARLlib framework. If you're looking for basic usage information, please refer to the [Introduction to MARLlib](#1) or [Core Components](#2) pages.

## Table of Contents
- [Customizing Models](#51)
- [Hyperparameter Tuning](#52)
- [Development & Contribution](#53)

## 5.1 Customizing Models

MARLlib provides a flexible model architecture that can be customized to fit various multi-agent reinforcement learning needs. Understanding the model hierarchy and extension points is essential for implementing new model types.

### Model Architecture Hierarchy

The model architecture in MARLlib follows a hierarchical structure with base classes that can be extended for specific algorithm types.

```mermaid
classDiagram
    class "BaseMLP" {
        +p_encoder: BaseEncoder
        +vf_encoder: BaseEncoder
        +p_branch: SlimFC
        +vf_branch: SlimFC
        +forward()
        +value_function()
        +actor_parameters()
        +critic_parameters()
    }
    
    class "BaseRNN" {
        +p_encoder: BaseEncoder
        +vf_encoder: BaseEncoder
        +rnn: GRU/LSTM
        +p_branch: SlimFC
        +vf_branch: SlimFC
        +forward()
        +forward_rnn()
        +value_function()
        +get_initial_state()
    }
    
    class "CentralizedCriticMLP" {
        +cc_vf_encoder: CentralizedEncoder
        +cc_vf_branch: SlimFC
        +central_value_function()
        +link_other_agent_policy()
        +update_actor()
    }
    
    class "CentralizedCriticRNN" {
        +cc_vf_encoder: CentralizedEncoder
        +cc_vf_branch: SlimFC
        +central_value_function()
        +link_other_agent_policy()
        +update_actor()
    }
    
    class "JointQMLP" {
        +encoder: BaseEncoder
        +mlp: Linear
        +q_value: SlimFC
        +get_initial_state()
        +forward()
    }
    
    class "JointQRNN" {
        +encoder: BaseEncoder
        +rnn: GRUCell
        +q_value: SlimFC
        +get_initial_state()
        +forward()
    }
    
    class "BaseEncoder" {
        +encoder: Sequential
        +output_dim: int
        +forward()
    }
    
    class "CentralizedEncoder" {
        +encoder: Sequential
        +output_dim: int
        +forward()
    }
    
    BaseMLP --|> TorchModelV2
    BaseRNN --|> TorchRNN
    CentralizedCriticMLP --|> BaseMLP
    CentralizedCriticRNN --|> BaseRNN
    JointQMLP --|> TorchModelV2
    JointQRNN --|> TorchModelV2
    
    BaseMLP o-- BaseEncoder
    BaseRNN o-- BaseEncoder
    CentralizedCriticMLP o-- CentralizedEncoder
    CentralizedCriticRNN o-- CentralizedEncoder
    JointQMLP o-- BaseEncoder
    JointQRNN o-- BaseEncoder
```

Sources: [marllib/marl/models/zoo/mlp/base_mlp.py](), [marllib/marl/models/zoo/rnn/base_rnn.py](), [marllib/marl/models/zoo/mlp/cc_mlp.py](), [marllib/marl/models/zoo/rnn/cc_rnn.py](), [marllib/marl/models/zoo/mlp/jointQ_mlp.py](), [marllib/marl/models/zoo/rnn/jointQ_rnn.py](), [marllib/marl/models/zoo/encoder/base_encoder.py](), [marllib/marl/models/zoo/encoder/cc_encoder.py]()

### Creating Custom Models

To create a custom model in MARLlib, you need to extend the appropriate base class based on your needs:

1. For MLPs (Multi-Layer Perceptrons):
   - Extend `BaseMLP` for independent learning algorithms
   - Extend `CentralizedCriticMLP` for centralized critic algorithms
   - Extend `JointQMLP` for value decomposition algorithms

2. For RNNs (Recurrent Neural Networks):
   - Extend `BaseRNN` for independent learning algorithms
   - Extend `CentralizedCriticRNN` for centralized critic algorithms
   - Extend `JointQRNN` for value decomposition algorithms

The key components you'll need to implement include:

- **Encoders**: Process observations into feature representations
- **Network Architecture**: Define the neural network structure
- **Forward Pass**: Implement the forward pass logic
- **Value Function**: Implement critic function for algorithms that require it

### Example: Extending CentralizedCriticMLP

Here's a conceptual walkthrough of how the `CentralizedCriticMLP` class extends the base MLP model to support centralized critic algorithms:

```mermaid
flowchart TD
    A["Initialize CentralizedCriticMLP"] --> B["Call BaseMLP constructor"]
    B --> C["Create CentralizedEncoder"]
    C --> D["Create cc_vf_branch (critic network)"]
    D --> E["Define central_value_function()"]
    E --> F["Implement critic_parameters()"]
    
    G["Forward Pass"] --> H["Process input through p_encoder"]
    H --> I["Generate policy outputs through p_branch"]
    
    J["Central Value Computation"] --> K["Process state through cc_vf_encoder"]
    K --> L["Process opponent actions (if needed)"]
    L --> M["Generate value estimate through cc_vf_branch"]
```

Sources: [marllib/marl/models/zoo/mlp/cc_mlp.py:38-69](), [marllib/marl/models/zoo/mlp/cc_mlp.py:99-134]()

The central value function implementation in `CentralizedCriticMLP` illustrates how to process both state information and opponent actions to compute a centralized value estimate:

```python
# Conceptual implementation of central_value_function
def central_value_function(self, state, opponent_actions=None):
    # Encode the state
    x = self.cc_vf_encoder(state)
    
    # Process opponent actions if provided
    if opponent_actions is not None:
        # Process and concatenate opponent actions with encoded state
        opponent_actions_processed = process_opponent_actions(opponent_actions)
        x = torch.cat([x, opponent_actions_processed], 1)
    
    # Compute value estimate
    value = self.cc_vf_branch(x)
    return value
```

Sources: [marllib/marl/models/zoo/mlp/cc_mlp.py:99-134]()

## 5.2 Hyperparameter Tuning

Effective hyperparameter tuning is critical for optimal performance in multi-agent reinforcement learning algorithms. MARLlib provides a structured way to configure and tune hyperparameters for different algorithms and environments.

### Hyperparameter Configuration Structure

MARLlib organizes hyperparameters in YAML files located in the `marllib/marl/algos/hyperparams/finetuned/` directory. These files are structured by environment and algorithm type.

```mermaid
flowchart TD
    A["Hyperparameter Configuration"] --> B["Environment-specific configs"]
    B --> C["MPE environment configs"]
    B --> D["SMAC environment configs"]
    B --> E["MAMuJoCo environment configs"]
    
    C --> F["Algorithm-specific configs for MPE"]
    F --> G["IPPO config (ippo.yaml)"]
    F --> H["MAPPO config (mappo.yaml)"]
    F --> I["MADDPG config (maddpg.yaml)"]
    F --> J["HAPPO config (happo.yaml)"]
    F --> K["VDPPO config (vdppo.yaml)"]
```

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml]()

### Common Hyperparameters by Algorithm Category

Different algorithm types have distinct hyperparameters that need tuning. Here's a summary of key hyperparameters by algorithm category:

#### Policy Gradient Algorithms (PPO, A2C)

| Parameter | Description | Typical Range |
|-----------|-------------|---------------|
| `lr` | Learning rate | 0.0001 - 0.001 |
| `batch_episode` | Number of episodes per batch | 32 - 256 |
| `num_sgd_iter` | Number of SGD iterations per batch | 5 - 30 |
| `entropy_coeff` | Entropy coefficient for exploration | 0.001 - 0.05 |
| `clip_param` | PPO clipping parameter | 0.1 - 0.3 |
| `vf_loss_coeff` | Value function loss coefficient | 0.5 - 1.0 |
| `use_gae` | Whether to use GAE | True/False |
| `lambda` | GAE lambda parameter | 0.9 - 1.0 |

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml]()

#### Value-Based and Actor-Critic Algorithms (DDPG, MADDPG, FACMAC)

| Parameter | Description | Typical Range |
|-----------|-------------|---------------|
| `actor_lr` | Actor learning rate | 0.0001 - 0.001 |
| `critic_lr` | Critic learning rate | 0.0001 - 0.001 |
| `buffer_size_episode` | Replay buffer size (in episodes) | 1000 - 10000 |
| `learning_starts_episode` | Episodes before learning starts | 32 - 256 |
| `tau` | Target network update rate | 0.001 - 0.01 |
| `twin_q` | Whether to use twin Q learning | True/False |
| `n_step` | N-step returns | 1 - 5 |

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml]()

#### Trust Region Algorithms (TRPO, HATRPO)

| Parameter | Description | Typical Range |
|-----------|-------------|---------------|
| `kl_threshold` | KL divergence threshold | 0.00001 - 0.01 |
| `accept_ratio` | Acceptance ratio | 0.1 - 0.9 |
| `critic_lr` | Critic learning rate | 0.0001 - 0.001 |
| `batch_episode` | Number of episodes per batch | 32 - 256 |
| `vf_loss_coeff` | Value function loss coefficient | 0.5 - 1.0 |

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/itrpo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/hatrpo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/matrpo.yaml]()

### Algorithm-Specific Parameters

Some algorithms have unique parameters that require special attention:

#### HAPPO
```yaml
grad_clip: 10
gain: 0.01
actor_lr: 0.0000005  # Very small learning rate
min_lr_schedule: 1e-11
```

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml:30-40]()

#### Value Decomposition Algorithms (VDPPO, VDA2C, FACMAC)
```yaml
mixer: "qmix"  # Options: "qmix" or "vdn"
```

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml:39](), [marllib/marl/algos/hyperparams/finetuned/mpe/vda2c.yaml:35](), [marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml:40]()

### Hyperparameter Tuning Process

```mermaid
flowchart TD
    A["Identify key hyperparameters"] --> B["Set baseline configuration"]
    B --> C["Run baseline experiments"]
    C --> D["Identify sensitive parameters"]
    D --> E["Define parameter ranges"]
    E --> F["Run Ray Tune experiments"]
    F --> G["Analyze results"]
    G --> H["Refine parameter values"]
    H --> I["Validate final configuration"]
```

To effectively tune hyperparameters, follow these steps:

1. **Start with default configurations**: Use the provided YAML files as a starting point.
2. **Identify key parameters**: Focus on learning rates, batch sizes, and algorithm-specific parameters.
3. **Use Ray Tune**: MARLlib integrates with Ray Tune for automated hyperparameter tuning.
4. **Monitor metrics**: Track training curves, rewards, and other relevant metrics.
5. **Refine incrementally**: Make small adjustments to one or two parameters at a time.

## 5.3 Development & Contribution

Contributing to MARLlib involves understanding its architecture and following best practices for development and integration.

### Algorithm Integration Process

To add a new algorithm to MARLlib, you need to understand how algorithms are structured and integrated into the framework.

```mermaid
flowchart LR
    A["Implement algorithm script"] --> B["Create model class"]
    B --> C["Create hyperparameter config"]
    C --> D["Register algorithm in POlICY_REGISTRY"]
    D --> E["Update documentation"]
    
    subgraph "Code Structure"
        F["Algorithm Script (marllib/marl/algos/scripts/)"]
        G["Model Class (marllib/marl/models/zoo/)"]
        H["Hyperparameter Config (marllib/marl/algos/hyperparams/)"]
        I["Registry (marllib/marl/algos/scripts/__init__.py)"]
    end
```

Sources: [marllib/marl/algos/scripts/__init__.py:40-58]()

### Centralized Critic Implementation

One key pattern in MARLlib is the implementation of centralized critics for algorithms like MAPPO, MADDPG, and HAPPO. Understanding this pattern is essential for implementing new centralized critic algorithms.

```mermaid
sequenceDiagram
    participant Model as CentralizedCriticModel
    participant Critic as CentralizedValueMixin
    participant Postprocessor as CentralizedCriticPostprocessing
    participant Trainer as AlgorithmTrainer
    
    Trainer->>Model: Create model
    Model->>Critic: Initialize centralized_value_function
    Trainer->>Postprocessor: Process sample batch
    Postprocessor->>Model: Get state information
    Postprocessor->>Model: Get opponent actions
    Model->>Critic: Compute centralized value
    Critic-->>Postprocessor: Return value estimates
    Postprocessor->>Trainer: Return processed batch
    Trainer->>Model: Update policy
```

Sources: [marllib/marl/algos/utils/centralized_critic.py:42-47](), [marllib/marl/algos/utils/centralized_critic.py:48-163]()

The centralized critic architecture involves:

1. **Model Implementation**: Extend base models (like `CentralizedCriticMLP` or `CentralizedCriticRNN`)
2. **Mixin Integration**: Use the `CentralizedValueMixin` to add centralized value function capability
3. **Postprocessing**: Implement batch processing with `centralized_critic_postprocessing`
4. **Value Function**: Implement the `central_value_function` method to compute values

### Testing and Validation

When contributing new features or algorithms to MARLlib, follow these testing and validation steps:

1. **Unit Testing**: Test individual components like models and utility functions
2. **Integration Testing**: Test algorithm implementation with simple environments
3. **Performance Benchmarking**: Compare against baseline algorithms on standard environments
4. **Documentation**: Update documentation with examples and parameter descriptions
5. **Code Style**: Follow the existing code style and conventions

### Debugging Common Issues

Common issues when developing for MARLlib include:

1. **Shape Mismatches**: Ensure tensor shapes are consistent throughout the model
2. **Hyperparameter Sensitivity**: Some algorithms may be sensitive to specific parameters
3. **RNN State Handling**: Properly manage hidden states in RNN-based models
4. **Centralized Critic Updates**: Ensure critic updates use the correct state information
5. **Opponent Action Processing**: Correctly process opponent actions in centralized critics

## Conclusion

This page has covered advanced topics in MARLlib, including model customization, hyperparameter tuning, and development contributions. Understanding these concepts enables you to extend MARLlib's capabilities and implement custom solutions for your multi-agent reinforcement learning needs.

For more specific information about algorithms and environments, refer to the [Algorithms](#3) and [Environments](#4) pages.

---

