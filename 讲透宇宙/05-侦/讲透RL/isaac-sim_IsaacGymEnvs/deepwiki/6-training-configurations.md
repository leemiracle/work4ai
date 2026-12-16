<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacGymEnvs · page 6 Training Configurations · fetched 2026-11-13 -->

# Training Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/urdf/franka_description/robots/franka_panda_gripper.urdf](assets/urdf/franka_description/robots/franka_panda_gripper.urdf)
- [isaacgymenvs/cfg/config.yaml](isaacgymenvs/cfg/config.yaml)
- [isaacgymenvs/cfg/task/Ant.yaml](isaacgymenvs/cfg/task/Ant.yaml)
- [isaacgymenvs/cfg/task/AntSAC.yaml](isaacgymenvs/cfg/task/AntSAC.yaml)
- [isaacgymenvs/cfg/task/FrankaCubeStack.yaml](isaacgymenvs/cfg/task/FrankaCubeStack.yaml)
- [isaacgymenvs/cfg/task/HumanoidSAC.yaml](isaacgymenvs/cfg/task/HumanoidSAC.yaml)
- [isaacgymenvs/cfg/train/AllegroHandPPO.yaml](isaacgymenvs/cfg/train/AllegroHandPPO.yaml)
- [isaacgymenvs/cfg/train/AntSAC.yaml](isaacgymenvs/cfg/train/AntSAC.yaml)
- [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml](isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml)
- [isaacgymenvs/cfg/train/HumanoidSAC.yaml](isaacgymenvs/cfg/train/HumanoidSAC.yaml)
- [isaacgymenvs/tasks/amp/humanoid_amp_base.py](isaacgymenvs/tasks/amp/humanoid_amp_base.py)
- [isaacgymenvs/train.py](isaacgymenvs/train.py)
- [isaacgymenvs/utils/rlgames_utils.py](isaacgymenvs/utils/rlgames_utils.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the training configuration system used in IsaacGymEnvs. It covers how to configure RL algorithms, network architectures, and training hyperparameters for training agents in Isaac Gym environments. For information on domain randomization techniques during training, see [Domain Randomization](#5), and for details on extending training configurations with custom tasks, see [Extending the Framework](#7).

## Overview of Training Configuration System

IsaacGymEnvs uses [Hydra](https://hydra.cc/) to manage configurations for both environment tasks and training algorithms. Training configurations define all aspects of the reinforcement learning process, including:

- The RL algorithm to use (PPO, SAC)
- Neural network architecture
- Learning hyperparameters
- Training process settings (checkpointing, evaluation, etc.)

```mermaid
flowchart TD
    A["config.yaml"] --> B["task config"]
    A --> C["train config"]
    A --> D["other settings"]
    
    B --> B1["environment parameters"]
    B --> B2["simulation parameters"]
    B --> B3["randomization"]
    
    C --> C1["algorithm selection"]
    C --> C2["network architecture"]
    C --> C3["training hyperparameters"]
    
    D --> D1["device selection"]
    D --> D2["seed"]
    D --> D3["checkpointing"]
```

Sources: [isaacgymenvs/cfg/config.yaml:1-74](), [isaacgymenvs/train.py:70-99]()

## Configuration Loading Process

When you run training with `train.py`, the configurations are loaded and processed in the following sequence:

```mermaid
sequenceDiagram
    participant User
    participant Hydra
    participant TrainPy as "train.py"
    participant RLGames as "RL Games"
    participant Task as "Task Environment"
    
    User->>TrainPy: python train.py task=TaskName
    TrainPy->>Hydra: Load configurations
    Hydra-->>TrainPy: Return merged config
    TrainPy->>TrainPy: Process training config
    TrainPy->>RLGames: Initialize Runner with config
    TrainPy->>Task: Create environment
    RLGames->>Task: Train agent
    TrainPy->>User: Return trained model
```

Sources: [isaacgymenvs/train.py:71-219](), [isaacgymenvs/utils/rlgames_utils.py:53-127]()

The command-line arguments override the default configurations specified in the YAML files. For example, to train an Ant task with PPO:

```
python train.py task=Ant
```

Or to use a different algorithm (SAC):

```
python train.py task=AntSAC train=AntSAC
```

## Supported RL Algorithms

IsaacGymEnvs primarily supports two reinforcement learning algorithms through integration with the RL Games library:

### PPO (Proximal Policy Optimization)

PPO is the default algorithm used for most tasks. It's an on-policy algorithm that balances exploration and stability.

```mermaid
classDiagram
    class PPOConfig {
        algo: a2c_continuous
        model: continuous_a2c_logstd
        network: actor_critic
        learning_rate: float
        horizon_length: int
        minibatch_size: int
        mini_epochs: int
        clip_value: bool
        e_clip: float
        normalize_advantage: bool
        gamma: float
        tau: float
    }
```

Sources: [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:1-79](), [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:1-72]()

### SAC (Soft Actor-Critic)

SAC is an off-policy algorithm that is particularly suited for continuous control tasks with large action spaces.

```mermaid
classDiagram
    class SACConfig {
        algo: sac
        model: soft_actor_critic
        network: soft_actor_critic
        replay_buffer_size: int
        batch_size: int
        gamma: float
        init_alpha: float
        learnable_temperature: bool
        critic_tau: float
        num_steps_per_episode: int
        actor_lr: float
        critic_lr: float
        alpha_lr: float
    }
```

Sources: [isaacgymenvs/cfg/train/AntSAC.yaml:1-50](), [isaacgymenvs/cfg/train/HumanoidSAC.yaml:1-50]()

## Common Configuration Parameters

The following table lists common parameters found in training configurations:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `seed` | Random seed for reproducibility | `${...seed}` (inherited from main config) |
| `normalize_input` | Whether to normalize observations | `True` |
| `normalize_value` | Whether to normalize value function | `True` |
| `gamma` | Discount factor | `0.99` |
| `learning_rate` | Learning rate for optimization | `5e-4` |
| `max_epochs` | Maximum number of training epochs | `10000` |
| `save_frequency` | How often to save checkpoints | `100` |
| `num_actors` | Number of parallel environments | `${....task.env.numEnvs}` |

Sources: [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:1-72](), [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:1-79](), [isaacgymenvs/cfg/train/AntSAC.yaml:1-50]()

## PPO-Specific Configuration

PPO configurations include parameters specific to the PPO algorithm:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `e_clip` | PPO clipping parameter | `0.2` |
| `horizon_length` | Number of steps to collect before updating | `8`, `32` |
| `minibatch_size` | Size of minibatches for updates | `16384` |
| `mini_epochs` | Number of epochs per data collection | `5` |
| `critic_coef` | Weight for critic loss | `4` |
| `entropy_coef` | Weight for entropy bonus | `0.0` |
| `bounds_loss_coef` | Weight for action bounds loss | `0.0001` |
| `value_bootstrap` | Whether to bootstrap value estimates | `True` |

Sources: [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:36-71](), [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:36-73]()

## SAC-Specific Configuration

SAC configurations include parameters specific to the SAC algorithm:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `replay_buffer_size` | Size of experience replay buffer | `1000000` |
| `batch_size` | Batch size for training | `4096` |
| `init_alpha` | Initial temperature parameter | `1.0` |
| `learnable_temperature` | Whether alpha is learnable | `true` |
| `critic_tau` | Target network update rate | `0.005` |
| `num_steps_per_episode` | Steps per training episode | `8` |
| `num_seed_steps` | Initial steps to fill replay buffer | `5` |
| `num_warmup_steps` | Steps before starting training | `10` |

Sources: [isaacgymenvs/cfg/train/AntSAC.yaml:25-49](), [isaacgymenvs/cfg/train/HumanoidSAC.yaml:25-49]()

## Network Architecture Configuration

The network architecture is specified in the training configuration and can be customized based on task requirements.

```mermaid
flowchart TD
    A["network configuration"] --> B["network type"]
    A --> C["architecture parameters"]
    
    B --> B1["actor_critic (PPO)"]
    B --> B2["soft_actor_critic (SAC)"]
    
    C --> C1["MLP parameters"]
    C --> C2["CNN parameters (if applicable)"]
    C --> C3["LSTM parameters (if applicable)"]
    
    C1 --> D1["units: layer sizes"]
    C1 --> D2["activation: activation function"]
    C1 --> D3["initializer/regularizer"]
```

Sources: [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:10-33](), [isaacgymenvs/cfg/train/AntSAC.yaml:11-22]()

Example MLP configuration for PPO (AllegroHand):

```yaml
network:
  name: actor_critic
  separate: False
  space:
    continuous:
      mu_activation: None
      sigma_activation: None
      mu_init:
        name: default
      sigma_init:
        name: const_initializer
        val: 0
      fixed_sigma: True
  mlp:
    units: [512, 256, 128]
    activation: elu
    d2rl: False
    initializer:
      name: default
    regularizer:
      name: None
```

Source: [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:10-33]()

## Task-Specific Training Configurations

Different tasks often require specific hyperparameters for effective training. The framework provides task-specific configurations that are optimized for each environment.

```mermaid
flowchart LR
    A["Default config.yaml"] --"task=Ant"--> B["Ant task config"]
    A --"train=${task}PPO"--> C["AntPPO training config"]
    
    A --"task=AntSAC"--> D["AntSAC task config"]
    A --"train=AntSAC"--> E["AntSAC training config"]
    
    A --"task=FrankaCubeStack"--> F["FrankaCubeStack task config"]
    A --"train=FrankaCubeStackPPO"--> G["FrankaCubeStackPPO training config"]
```

Sources: [isaacgymenvs/cfg/config.yaml:60-66](), [isaacgymenvs/cfg/task/Ant.yaml:1-102](), [isaacgymenvs/cfg/task/AntSAC.yaml:1-8](), [isaacgymenvs/cfg/task/FrankaCubeStack.yaml:1-62]()

For example, FrankaCubeStack uses different network architecture and training parameters compared to Ant:

| Task | Network Architecture | Horizon Length | Minibatch Size |
|------|---------------------|----------------|----------------|
| FrankaCubeStack | `[256, 128, 64]` | 32 | 16384 |
| AllegroHand | `[512, 256, 128]` | 8 | 32768 |

Sources: [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:23-25](), [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:26-28](), [isaacgymenvs/cfg/train/FrankaCubeStackPPO.yaml:65-66](), [isaacgymenvs/cfg/train/AllegroHandPPO.yaml:67-68]()

## Advanced Network Architectures

For more complex tasks, especially those involving memory or hierarchical control, advanced network architectures can be configured.

### AMP (Adversarial Motion Priors)

For tasks like HumanoidAMP that involve learning from motion data, special network architectures are registered:

```mermaid
flowchart TD
    A["build_runner"] --> B["Register AMP components"]
    B --> C1["Register AMPAgent"]
    B --> C2["Register AMPPlayerContinuous"]
    B --> C3["Register ModelAMPContinuous"]
    B --> C4["Register AMPBuilder network"]
```

Sources: [isaacgymenvs/train.py:186-193](), [isaacgymenvs/tasks/amp/humanoid_amp_base.py:49-457]()

## Integration with RL Games

IsaacGymEnvs integrates with the RL Games library for implementing reinforcement learning algorithms. The integration is handled through the following process:

```mermaid
flowchart TD
    A["train.py"] --> B["preprocess_train_config"]
    A --> C["create_isaacgym_env"]
    A --> D["register environment with RL Games"]
    A --> E["build_runner"]
    E --> F["Runner execution"]
    
    B --> B1["Add device settings"]
    B --> B2["Configure model size"]
    
    C --> C1["Create VecTask environment"]
    
    D --> D1["Register RLGPUEnv"]
    D --> D2["Register ComplexObsRLGPUEnv"]
    
    F --> F1["Load config"]
    F --> F2["Train or test"]
```

Sources: [isaacgymenvs/train.py:38-68](), [isaacgymenvs/train.py:120-146](), [isaacgymenvs/train.py:147-167](), [isaacgymenvs/train.py:186-215]()

## Monitoring and Logging

Training progress can be monitored through several logging mechanisms:

1. Console output showing training statistics
2. TensorBoard integration through RL Games
3. Optional WandB (Weights and Biases) integration

The `RLGPUAlgoObserver` class is responsible for collecting and logging metrics during training:

```mermaid
classDiagram
    class RLGPUAlgoObserver {
        +after_init(algo)
        +process_infos(infos, done_indices)
        +after_print_stats(frame, epoch_num, total_time)
        -ep_infos: list
        -direct_info: dict
        -episode_cumulative: dict
        -episode_cumulative_avg: dict
    }
```

Sources: [isaacgymenvs/utils/rlgames_utils.py:130-209](), [isaacgymenvs/train.py:172-197]()

## Running Training

To run training with a specific configuration:

```
python train.py task=TaskName
```

Additional parameters can be specified to override configuration defaults:

```
python train.py task=Ant seed=42 train.params.config.max_epochs=5000
```

To resume training from a checkpoint:

```
python train.py task=Ant checkpoint=runs/Ant/nn/Ant.pth
```

For testing a trained policy:

```
python train.py task=Ant checkpoint=runs/Ant/nn/Ant.pth test=True
```

Sources: [isaacgymenvs/train.py:71-219](), [isaacgymenvs/cfg/config.yaml:35-41]()

## Conclusion

This page provided an overview of the training configuration system in IsaacGymEnvs, covering the supported RL algorithms, configuration parameters, and how to customize training for different tasks. For more detailed information about specific algorithms, refer to [PPO Configurations](#6.1) and [SAC Configurations](#6.2), or for advanced network architectures, see [Advanced Network Architectures](#6.3).

---

