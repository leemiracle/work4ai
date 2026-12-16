<!-- source: DeepWiki mcp.deepwiki.com · repo AgileRL/AgileRL · page 9 Configuration and Benchmarking · fetched 2026-11-13 -->

# Configuration and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/training/cqn.yaml](configs/training/cqn.yaml)
- [configs/training/multi_input.yaml](configs/training/multi_input.yaml)
- [configs/training/td3.yaml](configs/training/td3.yaml)

</details>



This document covers AgileRL's configuration system and benchmarking framework. The configuration system uses YAML files to define hyperparameters, network architectures, and training settings with support for evolutionary optimization bounds. The benchmarking framework provides comprehensive scripts for evaluating different RL paradigms including on-policy, off-policy, offline, multi-agent, and contextual bandit algorithms.

For information about the actual training implementations, see [LLM Post-Training](#3). For details about the evolutionary optimization process, see [Training Framework](#4).

## Configuration Architecture

AgileRL's configuration system is built around YAML files that define three main sections: initialization hyperparameters (`INIT_HP`), mutation parameters (`MUTATION_PARAMS`), and network configurations (`NET_CONFIG`). The system integrates with the evolutionary optimization framework through the `HyperparameterConfig` and `RLParameter` classes.

```mermaid
graph TB
    subgraph "Configuration Files"
        YAML["YAML Config Files"]
        AlgorithmConfig["algorithm:"]
        EnvironmentConfig["environment:"]
        MutationConfig["mutation:"]
        NetworkConfig["network:"]
        ReplayBufferConfig["replay_buffer:"]
        SelectionStrategyConfig["selection_strategy:"]
        TrainingConfig["training:"]
    end
    
    subgraph "Configuration Classes"
        HP_CONFIG["HyperparameterConfig"]
        RL_PARAM["RLParameter"]
        REGISTRY["Algorithm Registry"]
    end
    
    subgraph "Evolutionary System"
        MUTATIONS["Mutations Class"]
        TOURNAMENT["TournamentSelection"]
        POPULATION["create_population"]
    end
    
    subgraph "Training Integration"
        TRAIN_FUNCS["Training Functions"]
        AGENTS["Agent Population"]
        BENCHMARKS["Benchmark Scripts"]
    end
    
    YAML --> AlgorithmConfig
    YAML --> EnvironmentConfig
    YAML --> MutationConfig
    YAML --> NetworkConfig
    YAML --> ReplayBufferConfig
    YAML --> SelectionStrategyConfig
    YAML --> TrainingConfig
    
    AlgorithmConfig --> HP_CONFIG
    MutationConfig --> MUTATIONS
    MutationConfig --> RL_PARAM
    NetworkConfig --> POPULATION
    
    HP_CONFIG --> RL_PARAM
    RL_PARAM --> MUTATIONS
    
    MUTATIONS --> TOURNAMENT
    TOURNAMENT --> POPULATION
    POPULATION --> AGENTS
    AGENTS --> TRAIN_FUNCS
    TRAIN_FUNCS --> BENCHMARKS
    
    REGISTRY --> POPULATION
```

Sources: [configs/training/td3.yaml:1-76](), [configs/training/cqn.yaml:1-59](), [configs/training/multi_input.yaml:1-73]()

## Benchmarking Framework Architecture

The benchmarking framework consists of specialized scripts for each RL paradigm, all following a consistent pattern of configuration loading, environment setup, population creation, and training execution. The framework supports both single-node and distributed training configurations.

```mermaid
graph TB
    subgraph "Benchmarking Scripts"
        BANDITS["benchmarking_bandits.py"]
        ON_POLICY["benchmarking_on_policy.py"]
        OFF_POLICY["benchmarking_off_policy.py"]
        OFFLINE["benchmarking_offline.py"]
        MULTI_AGENT["benchmarking_multi_agent.py"]
        MAKE_EVO["make_evolvable_benchmarking.py"]
    end
    
    subgraph "Distributed Variants"
        OFF_DIST["benchmarking_off_policy_distributed.py"]
        OFFLINE_DIST["benchmarking_offline_distributed.py"]
        ACCELERATOR["Accelerator"]
    end
    
    subgraph "Common Components"
        YAML_LOADER["yaml.safe_load"]
        ENV_SETUP["Environment Setup"]
        POP_CREATE["create_population"]
        TRAIN_EXEC["Training Execution"]
    end
    
    subgraph "Training Functions"
        TRAIN_BANDITS["train_bandits"]
        TRAIN_ON["train_on_policy"]
        TRAIN_OFF["train_off_policy"]
        TRAIN_OFFLINE["train_offline"]
        TRAIN_MA["train_multi_agent_off_policy"]
    end
    
    BANDITS --> YAML_LOADER
    ON_POLICY --> YAML_LOADER
    OFF_POLICY --> YAML_LOADER
    OFFLINE --> YAML_LOADER
    MAKE_EVO --> YAML_LOADER
    
    OFF_DIST --> ACCELERATOR
    OFFLINE_DIST --> ACCELERATOR
    
    YAML_LOADER --> ENV_SETUP
    ENV_SETUP --> POP_CREATE
    POP_CREATE --> TRAIN_EXEC
    
    TRAIN_EXEC --> TRAIN_BANDITS
    TRAIN_EXEC --> TRAIN_ON
    TRAIN_EXEC --> TRAIN_OFF
    TRAIN_EXEC --> TRAIN_OFFLINE
    TRAIN_EXEC --> TRAIN_MA
    
    ACCELERATOR --> TRAIN_OFF
    ACCELERATOR --> TRAIN_OFFLINE
```

Sources: [benchmarking/benchmarking_bandits.py:23-138](), [benchmarking/benchmarking_on_policy.py:24-143](), [benchmarking/benchmarking_off_policy_distributed.py:22-104]()

## Configuration Structure

AgileRL's configuration system uses YAML files to define various aspects of a training run. These files are typically found in the `configs/training/` directory and are structured into several top-level keys, each corresponding to a specific component or set of parameters. For details on the specific YAML layouts for different RL paradigms, see [Configuration System](#9.1).

### `algorithm` Section

The `algorithm` section defines algorithm-specific hyperparameters such as learning rates, batch sizes, and discount factors. These parameters are directly used by the chosen RL algorithm.

```yaml
algorithm:
    name: TD3
    batch_size: 128
    lr_actor: 0.0001
    lr_critic: 0.001
    learn_step: 1
    gamma: 0.99
    tau: 0.005
    policy_freq: 2
    O_U_noise: true
    expl_noise: 0.1
    mean_noise: 0.0
    theta: 0.15
    dt: 0.01
    share_encoders: true
```

Sources: [configs/training/td3.yaml:2-17](), [configs/training/cqn.yaml:2-9](), [configs/training/multi_input.yaml:2-16]()

### `environment` Section

The `environment` section specifies the environment to be used for training, including its name and the number of parallel instances. For offline RL, it can also include dataset identifiers.

```yaml
environment:
    name: LunarLanderContinuous-v3
    num_envs: 16
    # minari_dataset_id: cartpole/random-v0 # Example for offline RL
```

Sources: [configs/training/td3.yaml:19-20](), [configs/training/cqn.yaml:12-14](), [configs/training/multi_input.yaml:19-20]()

### `mutation` Section

The `mutation` section defines parameters for the evolutionary hyperparameter optimization process. This includes probabilities for different mutation types (e.g., architectural, parameter, RL hyperparameter mutations) and the bounds for RL hyperparameters that can be mutated.

```yaml
mutation:
    mutation_sd: 0.1
    rand_seed: 42
    probabilities:
        no_mut: 0.4
        arch_mut: 0.2
        new_layer: 0.2
        params_mut: 0.2
        act_mut: 0.0
        rl_hp_mut: 0.2
    rl_hp_selection:
        lr_actor:
            min: 0.0001
            max: 0.01
        lr_critic:
            min: 0.0001
            max: 0.01
        batch_size:
            min: 8
            max: 512
        learn_step:
            min: 1
            max: 16
```

Sources: [configs/training/td3.yaml:21-44](), [configs/training/cqn.yaml:15-34](), [configs/training/multi_input.yaml:21-38]()

### `network` Section

The `network` section describes the architecture of the neural networks used by the agents. This includes the latent dimension and configurations for encoders and heads, often with bounds for evolutionary architecture search.

```yaml
network:
    latent_dim: 64
    encoder_config:
        hidden_size:
            - 64
        min_mlp_nodes: 64
        max_mlp_nodes: 500
    head_config:
        hidden_size:
            - 64
        min_hidden_layers: 1
        max_hidden_layers: 2
        min_mlp_nodes: 64
        max_mlp_nodes: 500
```

Sources: [configs/training/td3.yaml:45-61](), [configs/training/cqn.yaml:36-43](), [configs/training/multi_input.yaml:42-61]()

### `replay_buffer` Section

The `replay_buffer` section specifies parameters for the agent's experience replay buffer, primarily its maximum size.

```yaml
replay_buffer:
    max_size: 100_000
```

Sources: [configs/training/td3.yaml:63-64](), [configs/training/cqn.yaml:45-46]()

### `selection_strategy` Section

The `selection_strategy` section configures the evolutionary selection process, such as the tournament size and whether elitism is applied.

```yaml
selection_strategy:
    tournament_size: 2
    elitism: true
```

Sources: [configs/training/td3.yaml:66-68](), [configs/training/cqn.yaml:48-50](), [configs/training/multi_input.yaml:63-65]()

### `training` Section

The `training` section defines overall training parameters, including the maximum number of steps, target score for early stopping, population size for evolution, and evaluation frequency.

```yaml
training:
    max_steps: 1_000_000
    target_score: 200.0
    pop_size: 4
    evo_steps: 10_000
    eval_steps:
    eval_loop: 1
    learning_delay: 1000
```

Sources: [configs/training/td3.yaml:69-76](), [configs/training/cqn.yaml:52-59](), [configs/training/multi_input.yaml:67-73]()

## Hyperparameter Configuration Classes

### HyperparameterConfig

The `HyperparameterConfig` class defines the structure for evolvable hyperparameters, specifying which parameters can be mutated and their bounds. Each hyperparameter is defined as an `RLParameter` with minimum and maximum values.

```python
hp_config = HyperparameterConfig(
    lr=RLParameter(min=MUTATION_PARAMS["MIN_LR"], max=MUTATION_PARAMS["MAX_LR"]),
    batch_size=RLParameter(
        min=MUTATION_PARAMS["MIN_BATCH_SIZE"],
        max=MUTATION_PARAMS["MAX_BATCH_SIZE"],
        dtype=int,
    ),
    learn_step=RLParameter(
        min=MUTATION_PARAMS["MIN_LEARN_STEP"],
        max=MUTATION_PARAMS["MAX_LEARN_STEP"],
        dtype=int,
    ),
)
```

Sources: [benchmarking/benchmarking_on_policy.py:78-94](), [benchmarking/benchmarking_bandits.py:73-87]()

### RLParameter

The `RLParameter` class defines individual hyperparameters with their bounds, data types, and optional scaling factors. Parameters can specify growth and shrink factors for evolutionary mutations.

```python
learn_step=RLParameter(
    min=MUTATION_PARAMS["MIN_LEARN_STEP"],
    max=MUTATION_PARAMS["MAX_LEARN_STEP"],
    dtype=int,
    grow_factor=1.5,
    shrink_factor=0.75,
)
```

Sources: [benchmarking/benchmarking_bandits.py:80-86]()

## Benchmarking Script Patterns

### Standard Benchmarking Flow

All benchmarking scripts follow a consistent pattern for setup, execution, and evaluation. The `main()` function in each script implements this standardized flow.

```mermaid
flowchart TD
    START["Script Start"] --> LOAD_CONFIG["Load YAML Configuration"]
    LOAD_CONFIG --> DEVICE_SETUP["Device Setup (CPU/CUDA)"]
    DEVICE_SETUP --> ENV_CREATE["Environment Creation"]
    ENV_CREATE --> SPACE_CONFIG["Observation/Action Space Configuration"]
    SPACE_CONFIG --> COMPONENT_SETUP["Component Setup"]
    
    subgraph "Component Setup"
        MEMORY["Memory/ReplayBuffer"]
        TOURNAMENT["TournamentSelection"]
        MUTATIONS["Mutations"]
        NETWORKS["Network Creation"]
    end
    
    COMPONENT_SETUP --> POP_CREATE["create_population"]
    POP_CREATE --> TRAINING["Training Execution"]
    TRAINING --> RESULTS["Print Results"]
    RESULTS --> CLEANUP["Cleanup Resources"]
    CLEANUP --> END["Script End"]
```

Sources: [benchmarking/benchmarking_on_policy.py:24-143](), [benchmarking/benchmarking_bandits.py:23-138]()

### Environment Setup Patterns

The benchmarking scripts handle different environment types through consistent setup patterns. Each script adapts to its specific environment requirements while maintaining the same interface.

| Environment Type | Setup Pattern | Key Components |
|------------------|---------------|----------------|
| Standard Gym | `make_vect_envs()` | Vectorized environments, observation space handling |
| Atari | `AtariPreprocessing`, `ClipReward` | Frame stacking, reward clipping |
| Multi-Agent | `pettingzoo` environments | Agent coordination, shared observation/action spaces |
| Bandit | `BanditEnv` wrapper | Context-action mapping, reward structure |

Sources: [benchmarking/benchmarking_on_policy.py:29-34](), [make_evolvable_benchmarking.py:42-45](), [benchmarking/benchmarking_bandits.py:36-37]()

## Distributed Training Configuration

### Accelerator Integration

Distributed benchmarking scripts use HuggingFace Accelerate for multi-GPU and multi-node training. The `Accelerator` class handles device management and process synchronization.

```python
accelerator = Accelerator()
accelerator.wait_for_for_everyone()
if accelerator.is_main_process:
    print("============ AgileRL Distributed ============")
accelerator.wait_for_for_everyone()
```

The accelerator is passed to key components including `Mutations`, `create_population`, and training functions to enable distributed execution.

Sources: [benchmarking/benchmarking_off_policy_distributed.py:23-28](), [benchmarking/benchmarking_offline_distributed.py:23-28]()

### Distributed Component Configuration

Components in distributed training are configured to work with the accelerator device and synchronization mechanisms. The replay buffer, mutations, and agent population all receive the accelerator instance.

```python
memory = ReplayBuffer(INIT_HP["MEMORY_SIZE"], device=accelerator.device)
mutations = Mutations(
    # ... other parameters ...
    accelerator=accelerator,
)
agent_pop = create_population(
    # ... other parameters ...
    accelerator=accelerator,
)
```

Sources: [benchmarking/benchmarking_off_policy_distributed.py:37-64](), [benchmarking/benchmarking_offline_distributed.py:39-71]()

## MakeEvolvable Benchmarking

### Custom Network Integration

The `make_evolvable_benchmarking.py` script demonstrates how to integrate custom PyTorch networks with AgileRL's evolutionary system using the `MakeEvolvable` wrapper. This approach allows users to evolve arbitrary network architectures.

```python
network_actor = BasicNetActor(state_dims[0], [64, 64], action_dims)
actor = MakeEvolvable(
    network_actor,
    input_tensor=torch.ones(state_dims[0]),
    device=device,
)
```

Sources: [make_evolvable_benchmarking.py:101-108]()

### Multi-Paradigm Support

The MakeEvolvable benchmarking script supports multiple RL paradigms and environment types within a single script, demonstrating the flexibility of the wrapper approach.

```mermaid
graph TB
    subgraph "Algorithm Support"
        DQN_ALGO["DQN"]
        PPO_ALGO["PPO"]
        DDPG_ALGO["DDPG"]
        TD3_ALGO["TD3"]
        MADDPG_ALGO["MADDPG"]
        MATD3_ALGO["MATD3"]
    end
    
    subgraph "Environment Types"
        STANDARD["Standard Gym"]
        ATARI["Atari Games"]
        MULTI_AGENT["Multi-Agent"]
    end
    
    subgraph "Network Types"
        BASIC_NET["BasicNetActor/Critic"]
        CNN_NET["SimpleCNNActor/Critic"]
        SOFTMAX_NET["SoftmaxActor"]
        EVOLVABLE_MLP["EvolvableMLP"]
    end
    
    DQN_ALGO --> STANDARD
    DQN_ALGO --> ATARI
    PPO_ALGO --> STANDARD
    PPO_ALGO --> ATARI
    DDPG_ALGO --> STANDARD
    TD3_ALGO --> STANDARD
    MADDPG_ALGO --> MULTI_AGENT
    MATD3_ALGO --> MULTI_AGENT
    
    STANDARD --> BASIC_NET
    STANDARD --> EVOLVABLE_MLP
    ATARI --> CNN_NET
    MULTI_AGENT --> SOFTMAX_NET
```

Sources: [make_evolvable_benchmarking.py:356-489]()

## Configuration Loading and Validation

### YAML Loading Pattern

All benchmarking scripts use a consistent pattern for loading and validating YAML configurations. The configuration is loaded using `yaml.safe_load()` and unpacked into the required sections.

```python
if __name__ == "__main__":
    with open("configs/training/ppo/ppo.yaml") as file:
        ppo_config = yaml.safe_load(file)
    INIT_HP = ppo_config["INIT_HP"]
    MUTATION_PARAMS = ppo_config["MUTATION_PARAMS"]
    NET_CONFIG = ppo_config["NET_CONFIG"]
    main(INIT_HP, MUTATION_PARAMS, NET_CONFIG, use_net=False)
```

Sources: [benchmarking/benchmarking_on_policy.py:136-143](), [benchmarking/benchmarking_bandits.py:131-138]()

### Parameter Validation

The benchmarking scripts include parameter validation and default value handling for optional parameters. This ensures robust execution across different configuration variations.

```python
eps_start=INIT_HP["EPS_START"] if "EPS_START" in INIT_HP else 1.0,
eps_end=INIT_HP["EPS_END"] if "EPS_END" in INIT_HP else 0.01,
eps_decay=INIT_HP["EPS_DECAY"] if "EPS_DECAY" in INIT_HP else 0.999,
```

Sources: [make_evolvable_benchmarking.py:338-340](), [benchmarking/benchmarking_off_policy_distributed.py:81-83]()

---

