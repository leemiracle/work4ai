<!-- source: DeepWiki mcp.deepwiki.com · repo Denys88/rl_games · page 7 Configuration System · fetched 2026-12-07 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_games/configs/atari/ppo_gopher.yaml](rl_games/configs/atari/ppo_gopher.yaml)
- [rl_games/configs/atari/ppo_pacman_torch.yaml](rl_games/configs/atari/ppo_pacman_torch.yaml)
- [rl_games/configs/atari/ppo_space_invaders_resnet.yaml](rl_games/configs/atari/ppo_space_invaders_resnet.yaml)
- [rl_games/configs/ppo_lunar.yaml](rl_games/configs/ppo_lunar.yaml)
- [rl_games/configs/ppo_walker.yaml](rl_games/configs/ppo_walker.yaml)
- [rl_games/configs/ppo_walker_hardcore.yaml](rl_games/configs/ppo_walker_hardcore.yaml)
- [rl_games/configs/test/test_rnn.yaml](rl_games/configs/test/test_rnn.yaml)
- [rl_games/configs/test/test_rnn_multidiscrete.yaml](rl_games/configs/test/test_rnn_multidiscrete.yaml)

</details>



The Configuration System in RL Games provides a comprehensive YAML-based approach to defining training experiments, network architectures, and environment settings. This system serves as the primary interface for configuring all aspects of reinforcement learning training, from algorithm selection to hyperparameter tuning.

This page covers the structure and usage of YAML configuration files. For information about specific training orchestration, see [Training Orchestration](#3.1). For details about neural network implementations referenced in configurations, see [Neural Networks and Models](#5).

## Configuration File Structure

RL Games uses a hierarchical YAML configuration format with four main sections under the top-level `params` key:

```mermaid
graph TB
    YAML["Configuration YAML"]
    Params["params"]
    
    Algo["algo<br/>Algorithm Selection"]
    Model["model<br/>Model Type"]
    Network["network<br/>Architecture Definition"]
    Config["config<br/>Training Parameters"]
    LoadPath["load_checkpoint<br/>load_path<br/>Model Loading"]
    
    YAML --> Params
    Params --> Algo
    Params --> Model  
    Params --> Network
    Params --> Config
    Params --> LoadPath
    
    AlgoName["name: a2c_continuous<br/>name: a2c_discrete"]
    ModelName["name: continuous_a2c_logstd<br/>name: discrete_a2c<br/>name: multi_discrete_a2c"]
    
    NetworkName["name: actor_critic<br/>name: resnet_actor_critic"]
    NetworkSpace["space: continuous/discrete<br/>multi_discrete"]
    NetworkMLP["mlp: layer configuration"]
    NetworkCNN["cnn: convolutional layers"]
    NetworkRNN["rnn: recurrent layers"]
    
    ConfigEnv["env_name, env_config"]
    ConfigHyper["learning_rate, gamma, tau"]
    ConfigTrain["num_actors, horizon_length"]
    ConfigPlayer["player: inference settings"]
    
    Algo --> AlgoName
    Model --> ModelName
    Network --> NetworkName
    Network --> NetworkSpace
    Network --> NetworkMLP
    Network --> NetworkCNN
    Network --> NetworkRNN
    Config --> ConfigEnv
    Config --> ConfigHyper
    Config --> ConfigTrain
    Config --> ConfigPlayer
```

Sources: [rl_games/configs/ppo_walker_hardcore.yaml:1-66](), [rl_games/configs/test/test_rnn.yaml:1-67](), [rl_games/configs/ppo_walker.yaml:1-67]()

## Algorithm and Model Selection

The `algo` and `model` sections work together to specify which algorithm implementation and model architecture to use:

| Algorithm Name | Model Name | Action Space | Description |
|---|---|---|---|
| `a2c_continuous` | `continuous_a2c_logstd` | Continuous | A2C for continuous control tasks |
| `a2c_discrete` | `discrete_a2c` | Discrete | A2C for discrete action spaces |
| `a2c_discrete` | `multi_discrete_a2c` | Multi-discrete | A2C for multiple discrete action spaces |

```mermaid
graph LR
    AlgoConfig["algo:<br/>name: a2c_continuous"]
    ModelConfig["model:<br/>name: continuous_a2c_logstd"]
    
    A2CContinuous["a2c_continuous.py<br/>A2CContinuousAlgo"]
    ModelBuilder["model_builder.py<br/>ModelBuilder"]
    ContinuousModel["models.py<br/>ModelA2CContinuousLogStd"]
    
    AlgoConfig --> A2CContinuous
    ModelConfig --> ModelBuilder
    ModelBuilder --> ContinuousModel
    A2CContinuous --> ContinuousModel
```

Sources: [rl_games/configs/ppo_walker_hardcore.yaml:2-7](), [rl_games/configs/test/test_rnn.yaml:2-7](), [rl_games/configs/ppo_walker.yaml:3-8]()

## Network Architecture Configuration

The `network` section defines the neural network architecture through several subsections:

### Basic Network Structure

```yaml
network:
  name: actor_critic
  separate: true  # Separate networks for actor and critic
  space:
    continuous:   # Action space configuration
      mu_activation: None
      sigma_activation: None
```

### MLP Configuration

The `mlp` subsection configures fully-connected layers:

| Parameter | Description | Example Values |
|---|---|---|
| `units` | Layer sizes | `[256, 128, 64]` |
| `activation` | Activation function | `relu`, `elu`, `tanh` |
| `initializer` | Weight initialization | `default`, `glorot_normal_initializer` |
| `regularizer` | Regularization method | `None`, `l2_regularizer` |
| `d2rl` | D2RL architecture | `true`, `false` |

### CNN Configuration

For image-based environments, the `cnn` subsection defines convolutional layers:

```yaml
cnn:
  type: conv2d
  activation: relu
  convs:
    - filters: 32
      kernel_size: 8
      strides: 4
      padding: 0
    - filters: 64
      kernel_size: 4
      strides: 2
      padding: 0
```

### RNN Configuration

For sequential processing, the `rnn` subsection enables recurrent layers:

```yaml
rnn:
  name: lstm
  units: 64
  layers: 1
  before_mlp: false
  layer_norm: false
```

Sources: [rl_games/configs/ppo_walker_hardcore.yaml:8-27](), [rl_games/configs/test/test_rnn.yaml:8-27](), [rl_games/configs/atari/ppo_pacman_torch.yaml:10-46]()

## Training Configuration Parameters

The `config` section contains training hyperparameters and environment settings:

### Core Training Parameters

```mermaid
graph TB
    ConfigSection["config"]
    
    Environment["Environment<br/>env_name<br/>env_config"]
    Hyperparams["Hyperparameters<br/>learning_rate<br/>gamma, tau<br/>entropy_coef"]
    Training["Training Loop<br/>num_actors<br/>horizon_length<br/>minibatch_size<br/>mini_epochs"]
    Optimization["Optimization<br/>grad_norm<br/>lr_schedule<br/>weight_decay"]
    Normalization["Normalization<br/>normalize_advantage<br/>normalize_input<br/>normalize_value"]
    Clipping["Clipping<br/>e_clip<br/>clip_value<br/>truncate_grads"]
    Rewards["Reward Shaping<br/>reward_shaper<br/>scale_value<br/>min_val, max_val"]
    
    ConfigSection --> Environment
    ConfigSection --> Hyperparams
    ConfigSection --> Training
    ConfigSection --> Optimization
    ConfigSection --> Normalization
    ConfigSection --> Clipping
    ConfigSection --> Rewards
```

### Key Training Parameters

| Category | Parameters | Description |
|---|---|---|
| **Learning** | `learning_rate`, `lr_schedule` | Learning rate and scheduling |
| **Discount** | `gamma`, `tau` | Discount factor and GAE lambda |
| **Parallelization** | `num_actors`, `horizon_length` | Number of parallel actors and rollout length |
| **Batching** | `minibatch_size`, `mini_epochs` | Batch size and training epochs per update |
| **Regularization** | `entropy_coef`, `grad_norm` | Entropy regularization and gradient clipping |
| **Clipping** | `e_clip`, `clip_value` | PPO clipping parameters |

### Environment Configuration

```yaml
config:
  env_name: BipedalWalker-v3
  env_config:
    skip: 4
    name: 'MsPacmanNoFrameskip-v4'
    episode_life: true
```

### Player Configuration

The `player` subsection configures inference and evaluation:

```yaml
player:
  render: true
  games_num: 200
  deterministic: true
  render_sleep: 0.05
```

Sources: [rl_games/configs/ppo_walker_hardcore.yaml:30-66](), [rl_games/configs/atari/ppo_pacman_torch.yaml:47-84]()

## Advanced Configuration Features

### Reward Shaping

The reward shaper modifies environment rewards during training:

```yaml
reward_shaper:
  scale_value: 0.1
  min_val: -1
  max_val: 1
```

### Central Value Networks

For multi-agent environments, a separate central value configuration can be specified:

```yaml
central_value_config:
  minibatch_size: 512
  mini_epochs: 4
  learning_rate: 5e-4
  network:
    name: actor_critic
    central_value: true
    mlp:
      units: [64, 64]
    rnn1:
      name: lstm
      units: 64
      layers: 1
```

### Checkpoint Loading

Models can be loaded from checkpoints:

```yaml
load_checkpoint: true
load_path: './nn/walker_hc.pth'
```

Sources: [rl_games/configs/test/test_rnn_multidiscrete.yaml:69-92](), [rl_games/configs/ppo_walker_hardcore.yaml:27-28]()

## Configuration to Code Entity Mapping

The configuration system maps directly to code entities in the RL Games framework:

```mermaid
graph TB
    YAMLConfig["YAML Configuration"]
    
    AlgoSection["algo.name"]
    ModelSection["model.name"] 
    NetworkSection["network"]
    ConfigSection["config"]
    
    AlgoFactory["algos_torch.py<br/>Algorithm Factory"]
    ModelBuilder["model_builder.py<br/>ModelBuilder.load()"]
    NetworkBuilder["network_builder.py<br/>NetworkBuilder"]
    Runner["torch_runner.py<br/>Runner.load_config()"]
    
    A2CAlgo["a2c_continuous.py<br/>A2CContinuous"]
    ModelClass["models.py<br/>ModelA2CContinuousLogStd"]
    ActorCritic["network_builder.py<br/>ActorCriticBuilder"]
    
    YAMLConfig --> AlgoSection
    YAMLConfig --> ModelSection
    YAMLConfig --> NetworkSection
    YAMLConfig --> ConfigSection
    
    AlgoSection --> AlgoFactory
    ModelSection --> ModelBuilder
    NetworkSection --> NetworkBuilder
    ConfigSection --> Runner
    
    AlgoFactory --> A2CAlgo
    ModelBuilder --> ModelClass
    NetworkBuilder --> ActorCritic
    
    A2CAlgo --> ModelClass
    ModelClass --> ActorCritic
```

The configuration loading process follows this flow:

1. `Runner.load_config()` parses the YAML file
2. Algorithm factory instantiates the specified algorithm class
3. `ModelBuilder.load()` creates the model based on `model.name`
4. `NetworkBuilder` constructs networks from `network` configuration
5. Training parameters from `config` are passed to the algorithm

Sources: [rl_games/configs/ppo_walker_hardcore.yaml:1-66](), [rl_games/configs/test/test_rnn.yaml:1-67]()

---

