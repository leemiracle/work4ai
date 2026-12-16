<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/jumanji · page 4 Training System · fetched 2026-11-13 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jumanji/__init__.py](jumanji/__init__.py)
- [jumanji/environments/__init__.py](jumanji/environments/__init__.py)
- [jumanji/environments/routing/lbf/viewer.py](jumanji/environments/routing/lbf/viewer.py)
- [jumanji/training/configs/config.yaml](jumanji/training/configs/config.yaml)
- [jumanji/training/evaluator.py](jumanji/training/evaluator.py)
- [jumanji/training/loggers.py](jumanji/training/loggers.py)
- [jumanji/training/networks/__init__.py](jumanji/training/networks/__init__.py)
- [jumanji/training/networks/connector/actor_critic.py](jumanji/training/networks/connector/actor_critic.py)
- [jumanji/training/setup_train.py](jumanji/training/setup_train.py)
- [jumanji/training/train.py](jumanji/training/train.py)
- [jumanji/training/utils.py](jumanji/training/utils.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The Training System in Jumanji provides a comprehensive infrastructure for training and evaluating reinforcement learning agents on Jumanji environments. It includes components for agent setup, environment configuration, logging, evaluation, and neural network architectures tailored for specific environment categories.

This document covers how the training system is structured, how to configure and use it, and explains the key components that make up the training pipeline.

Sources: [jumanji/training/setup_train.py:1-498](), [jumanji/training/train.py:1-116]()

## Architecture Overview

The Training System is built with a modular design that allows for flexible configuration of training experiments. It's optimized for JAX-based environments and leverages parallelization to scale across multiple devices.

```mermaid
flowchart TD
    A["Configuration (OmegaConf)"] --> B["Training Setup"]
    B --> C["Environment Setup"]
    B --> D["Agent Setup"]
    B --> E["Logger Setup"] 
    B --> F["Evaluator Setup"]
    B --> G["Training State Setup"]
    
    C --> H["Training Loop"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    D --> D1["A2C Agent"]
    D --> D2["Random Agent"]
    
    D1 --> N["Networks"]
    D2 --> RP["Random Policies"]
    
    N --> N1["Actor Network"]
    N --> N2["Critic Network"]
    
    H --> H1["Learner Steps"]
    H --> H2["Evaluation"]
    H --> H3["Logging"]
    
    E --> E1["TensorboardLogger"]
    E --> E2["NeptuneLogger"]
    E --> E3["TerminalLogger"]
    
    F --> F1["Stochastic Evaluator"]
    F --> F2["Greedy Evaluator"]
```

Sources: [jumanji/training/setup_train.py:40-161](), [jumanji/training/train.py:38-67]()

## Setup Process

The training system is initialized through a series of setup functions defined in `setup_train.py`. These functions create and configure all necessary components for training.

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Setup as "Setup Functions"
    participant Env as "Environment"
    participant Agent as "Agent"
    participant Logger as "Logger"
    participant Evaluator as "Evaluator"
    participant State as "Training State"
    
    Config->>Setup: Hydra Config
    Setup->>Env: setup_env(cfg)
    Note over Env: Wrapped with VmapAutoResetWrapper
    
    Setup->>Agent: setup_agent(cfg, env)
    Note over Agent: A2C or Random Agent
    
    Setup->>Logger: setup_logger(cfg)
    Note over Logger: Tensorboard, Neptune or Terminal
    
    Setup->>Evaluator: setup_evaluators(cfg, agent)
    Note over Evaluator: Stochastic and Greedy evaluators
    
    Setup->>State: setup_training_state(env, agent, key)
    Note over State: Initialized params and environment state
    
    State-->>Setup: TrainingState object
    Env-->>Setup: Environment object
    Agent-->>Setup: Agent object
    Logger-->>Setup: Logger object
    Evaluator-->>Setup: Evaluator objects
```

Sources: [jumanji/training/setup_train.py:69-498]()

### Environment Setup

The environment setup process creates a Jumanji environment instance and applies appropriate wrappers:

```python
def setup_env(cfg: DictConfig) -> Environment:
    env = _make_raw_env(cfg)
    env = VmapAutoResetWrapper(env)
    return env
```

For multi-agent environments like Level-Based Foraging, Connector, or Search and Rescue, a `MultiToSingleWrapper` is applied to convert them to single-agent environments before vectorization.

Sources: [jumanji/training/setup_train.py:92-103]()

### Agent Setup

The agent setup process creates either a Random or A2C agent based on configuration:

```mermaid
flowchart TD
    A["setup_agent(cfg, env)"] -->|"cfg.agent == random"| B["RandomAgent"]
    A -->|"cfg.agent == a2c"| C["A2CAgent"]
    
    B --> D["_setup_random_policy(cfg, env)"]
    C --> E["_setup_actor_critic_networks(cfg, env)"]
    
    D --> D1["Environment-specific random policy"]
    E --> E1["Environment-specific actor-critic networks"]
    
    E --> F["optax.adam optimizer"]
    
    E1 --> G["Actor Network"]
    E1 --> H["Critic Network"]
```

The system provides environment-specific network architectures and random policies for all supported environments.

Sources: [jumanji/training/setup_train.py:106-134](), [jumanji/training/setup_train.py:137-217](), [jumanji/training/setup_train.py:220-438]()

### Logger Setup

The logger setup creates one of three supported logger types:

1. **TensorboardLogger** - Logs metrics to Tensorboard
2. **NeptuneLogger** - Logs metrics to the Neptune.ai platform
3. **TerminalLogger** - Logs metrics to the terminal

The logger system also supports checkpointing when configured.

Sources: [jumanji/training/setup_train.py:69-89](), [jumanji/training/loggers.py:32-247]()

### Training State Setup

The training state setup initializes the state required for training, including:
- Parameter state (agent parameters)
- Acting state (environment state, timestep, PRNGKey)
- Vectorization across devices

```python
def setup_training_state(env: Environment, agent: Agent, key: chex.PRNGKey) -> TrainingState:
    # Initialize params
    params_state = agent.init_params(params_key)
    
    # Initialize environment states
    env_state, timestep = jax.pmap(env.reset, axis_name="devices")(reset_keys_per_worker)
    
    # Initialize acting state
    acting_state = ActingState(
        state=env_state,
        timestep=timestep,
        key=acting_key_per_worker_device,
        episode_count=jnp.zeros(num_local_devices, float),
        env_step_count=jnp.zeros(num_local_devices, float),
    )
    
    # Build training state
    training_state = TrainingState(
        params_state=jax.device_put_replicated(params_state, jax.local_devices()),
        acting_state=acting_state,
    )
    return training_state
```

Sources: [jumanji/training/setup_train.py:458-498]()

## Network Architectures

The training system provides tailored neural network architectures for each supported environment. These are defined in the `jumanji/training/networks` directory.

```mermaid
flowchart TD
    A["make_actor_critic_networks_*"] --> B["ActorCriticNetworks"]
    B --> C["policy_network: FeedForwardNetwork"]
    B --> D["value_network: FeedForwardNetwork"] 
    B --> E["parametric_action_distribution"]
    
    C --> F["Haiku Transform"]
    D --> G["Haiku Transform"]
    
    F --> H["init_fn"]
    F --> I["apply_fn"]
    
    G --> J["init_fn"] 
    G --> K["apply_fn"]
    
    E --> L["Categorical"]
    E --> M["MultiCategorical"]
    E --> N["Gaussian"]
```

For each environment, specialized network architectures are provided that handle the unique observation and action spaces:

| Environment Type | Network Features |
|------------------|------------------|
| Grid-based (Snake, Maze, etc.) | Convolutional networks |
| Combinatorial (TSP, CVRP, etc.) | Transformer-based architectures |
| Puzzle games (Rubik's Cube, Sudoku) | Custom architectures |
| Multi-agent (Connector, LBF) | Specialized encodings and attention mechanisms |

Sources: [jumanji/training/networks/__init__.py:16-111](), [jumanji/training/networks/connector/actor_critic.py:40-252]()

## Training Loop

The training loop manages the iterative process of training the agent, evaluating performance, and logging results.

```mermaid
flowchart TD
    A["train.py main loop"] --> B["Evaluation Phase"]
    A --> C["Training Phase"]
    
    B --> B1["Stochastic Evaluation"]
    B --> B2["Greedy Evaluation"]
    
    B1 --> D["Log Results"]
    B2 --> D
    
    C --> C1["epoch_fn (pmapped)"]
    C1 --> C2["agent.run_epoch (scan)"]
    C2 --> C3["Multiple learner steps"]
    
    C3 --> E["Log Results"]
    
    F["Timer"] --> B
    F --> C
```

The training loop is structured around epochs, with each epoch consisting of:
1. Evaluation phase (stochastic and greedy policies)
2. Training phase (multiple learner steps)
3. Logging of metrics

The loop is optimized for JAX using `pmap` for device parallelism and `scan` for efficient looping.

Sources: [jumanji/training/train.py:38-113]()

## Configuration System

The training system uses Hydra for configuration management, allowing flexible configuration of all components:

```mermaid
flowchart TD
    A["config.yaml"] --> B["Environment Configs"]
    A --> C["Agent Selection"]
    A --> D["Logger Config"]
    
    B --> B1["Environment-specific configs"]
    B1 --> B2["Network configs"]
    B1 --> B3["Training configs"]
    B1 --> B4["Evaluation configs"]
    
    C --> C1["random"]
    C --> C2["a2c"]
    
    D --> D1["Logger type"]
    D --> D2["Checkpoint settings"]
```

The main configuration defines:
- Environment selection and parameters
- Agent type (random or a2c)
- Logging configuration
- Training hyperparameters

Sources: [jumanji/training/configs/config.yaml:1-13](), [pyproject.toml:1-114]()

## Evaluation System

The evaluation system measures agent performance during training using both stochastic and greedy policies.

```mermaid
flowchart TD
    A["Evaluator"] --> B["eval_env: Environment"]
    A --> C["agent: Agent"]
    A --> D["total_batch_size: int"]
    A --> E["stochastic: bool"]
    
    A --> F["run_evaluation()"]
    F --> G["generate_evaluations (pmapped)"]
    G --> H["_generate_evaluations"]
    H --> I["_eval_one_episode (vmapped)"]
    
    I --> J["episode_return"]
    I --> K["episode_length"]
    I --> L["environment-specific metrics"]
```

The Evaluator runs multiple environment episodes in parallel and collects performance metrics:
- Episode return (cumulative reward)
- Episode length
- Environment-specific success metrics

Sources: [jumanji/training/evaluator.py:30-157]()

## Logging System

The logging system tracks and records metrics throughout the training process.

```mermaid
flowchart TD
    A["Logger (Abstract Base Class)"] --> B["write()"]
    A --> C["close()"]
    A --> D["upload_checkpoint()"]
    
    A --> E["NoOpLogger"]
    A --> F["TerminalLogger"]
    A --> G["ListLogger"]
    A --> H["TensorboardLogger"]
    A --> I["NeptuneLogger"]
    
    F --> F1["Print to console"]
    H --> H1["Write to TensorBoard files"]
    I --> I1["Upload to Neptune.ai"]
    
    H --> J["Checkpoint saving"]
    I --> J
```

Each logger type provides different capabilities:
- **TerminalLogger**: Simple text output to the console
- **TensorboardLogger**: Visualization through TensorBoard
- **NeptuneLogger**: Remote experiment tracking with Neptune.ai

Sources: [jumanji/training/loggers.py:32-247]()

## Usage Example

To run training with the default configuration:

```bash
python -m jumanji.training.train
```

To customize configuration:

```bash
python -m jumanji.training.train env=snake agent=a2c logger.type=tensorboard
```

The training system provides a range of pre-defined configurations for different environments in the `jumanji/training/configs` directory.

Sources: [jumanji/training/train.py:39-115](), [jumanji/training/configs/config.yaml:1-13]()

---

