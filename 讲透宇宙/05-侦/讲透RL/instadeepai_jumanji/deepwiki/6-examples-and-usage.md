<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/jumanji · page 6 Examples and Usage · fetched 2026-11-13 -->

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/load_checkpoints.ipynb](examples/load_checkpoints.ipynb)
- [jumanji/training/configs/env/cleaner.yaml](jumanji/training/configs/env/cleaner.yaml)
- [jumanji/training/configs/env/game_2048.yaml](jumanji/training/configs/env/game_2048.yaml)
- [jumanji/training/configs/env/job_shop.yaml](jumanji/training/configs/env/job_shop.yaml)
- [jumanji/training/configs/env/maze.yaml](jumanji/training/configs/env/maze.yaml)
- [jumanji/training/configs/env/rubiks_cube.yaml](jumanji/training/configs/env/rubiks_cube.yaml)
- [jumanji/training/configs/env/snake.yaml](jumanji/training/configs/env/snake.yaml)
- [jumanji/training/configs/env/sudoku.yaml](jumanji/training/configs/env/sudoku.yaml)
- [jumanji/training/configs/env/tetris.yaml](jumanji/training/configs/env/tetris.yaml)

</details>



This page provides a comprehensive guide to using the Jumanji library, from basic environment interactions to advanced training and evaluation workflows. It demonstrates how to leverage Jumanji's JAX-based implementation for efficient reinforcement learning research and applications. For technical details about the core architecture, refer to [Core Architecture](#2).

## Basic Usage

Getting started with Jumanji is straightforward. The library follows a familiar API inspired by both OpenAI Gym and DeepMind Environment interfaces.

```mermaid
flowchart TD
    A["User Code"] -->|"import jumanji"| B["jumanji Package"]
    A -->|"jumanji.make('Snake-v1')"| C["Environment Registry"]
    C -->|"Returns"| D["Environment Instance"]
    A -->|"jax.random.PRNGKey(0)"| E["PRNG Key"]
    A -->|"env.reset(key)"| F["Environment Reset"]
    F -->|"Returns"| G["state, timestep Tuple"]
    A -->|"env.render(state)"| H["Visualization"]
    A -->|"env.action_spec.generate_value()"| I["Action Generation"]
    A -->|"env.step(state, action)"| J["Environment Step"]
    J -->|"Returns"| K["Next state, timestep"]
```

Sources: [README.md:162-186]()

Here's a basic example of how to interact with a Jumanji environment:

1. Import necessary packages and create an environment:
   ```python
   import jax
   import jumanji
   
   # Instantiate a Jumanji environment
   env = jumanji.make('Snake-v1')
   ```

2. Reset the environment to get the initial state:
   ```python
   key = jax.random.PRNGKey(0)
   state, timestep = jax.jit(env.reset)(key)
   ```

3. Visualize the environment state:
   ```python
   env.render(state)
   ```

4. Take actions in the environment:
   ```python
   action = env.action_spec.generate_value()  # Dummy action
   state, timestep = jax.jit(env.step)(state, action)
   ```

Note that Jumanji environments use two key components:
- `state`: The internal state of the environment (not directly observed by the agent)
- `timestep`: A structure containing observation, reward, discount, and other information accessible to the agent

Sources: [README.md:162-186]()

## Advanced Usage with JAX

Jumanji leverages JAX's powerful features for efficient environment execution, including just-in-time (JIT) compilation, vectorization, and parallelization.

```mermaid
flowchart LR
    A["Environment API"] --> B["JAX Integration"]
    B --> C1["jax.jit: Compilation"]
    B --> C2["jax.vmap: Vectorization"]
    B --> C3["jax.pmap: Parallelization"]
    
    C1 --> D["Faster Execution"]
    C2 --> E["Batched Environments"]
    C3 --> F["Multi-device Execution"]
    
    subgraph "user_code"
    G["vmap(jitted_reset)"]
    H["vmap(jitted_step)"]
    end
    
    C1 -.-> G
    C2 -.-> G
    C1 -.-> H
    C2 -.-> H
```

JIT-compilation can significantly speed up environment execution:

```python
# JIT-compile environment functions
reset_fn = jax.jit(env.reset)
step_fn = jax.jit(env.step)

# Use compiled functions
state, timestep = reset_fn(key)
state, timestep = step_fn(state, action)
```

Vectorization allows running multiple environments in parallel:

```python
# Create a batch of random keys
batch_size = 32
keys = jax.random.split(key, batch_size)

# Vectorize reset and step functions
batch_reset = jax.vmap(jax.jit(env.reset))
batch_step = jax.vmap(jax.jit(env.step))

# Reset multiple environments at once
states, timesteps = batch_reset(keys)

# Take steps in all environments simultaneously
batch_actions = jax.vmap(env.action_spec.generate_value)(jax.random.split(key, batch_size))
states, timesteps = batch_step(states, batch_actions)
```

Sources: [README.md:192-199]()

## Training System

Jumanji provides a training system to demonstrate how to implement reinforcement learning algorithms for the environments. The primary example agents are:

1. Random agent - for baseline performance
2. A2C (Advantage Actor-Critic) agent - a simple but effective policy gradient method

```mermaid
flowchart TD
    A["Training Entry Point"] -->|"hydra.compose()"| B["Configuration Loading"]
    B -->|"setup_env(cfg)"| C["Environment Setup"]
    B -->|"setup_agent(cfg, env)"| D["Agent Setup"]
    B -->|"setup_logger(cfg)"| E["Logger Setup"]
    
    C --> F["Training Loop"]
    D --> F
    E --> F
    
    F -->|"Agent-Environment<br>Interaction"| G["Policy Updates"]
    F -->|"evaluation.py"| H["Periodic Evaluation"]
    F -->|"checkpointing"| I["Model Saving"]
    
    subgraph "jumanji/training/"
    J["setup_train.py"]
    K["train.py"]
    L["agents/"]
    M["networks/"]
    end
    
    B -.-> J
    F -.-> K
    D -.-> L
    D -.-> M
```

Sources: [README.md:210-228](), [examples/load_checkpoints.ipynb:97-110]()

### Configuring Training

Training runs are configured using YAML files in the `jumanji/training/configs/` directory:

1. Base configuration: `config.yaml`
2. Environment-specific configurations: `env/{environment_name}.yaml`

Example configuration for the Snake environment:

```yaml
name: snake
registered_version: Snake-v1

network:
    num_channels: 32
    policy_layers: [64, 64]
    value_layers: [128, 128]

training:
    num_epochs: 200
    num_learner_steps_per_epoch: 500
    n_steps: 20
    total_batch_size: 128

evaluation:
    eval_total_batch_size: 1024
    greedy_eval_total_batch_size: 1024

a2c:
    normalize_advantage: False
    discount_factor: 0.997
    bootstrapping_factor: 0.95
    l_pg: 1.0
    l_td: 1.0
    l_en: 0.01
    learning_rate: 3e-4
```

Sources: [jumanji/training/configs/env/snake.yaml:1-27]()

### Running Training

To run training with the provided configurations:

```python
from hydra import compose, initialize
from jumanji.training.setup_train import setup_env, setup_agent, setup_logger, setup_evaluator
from jumanji.training.train import train

# Load configuration
with initialize(version_base=None, config_path="configs"):
    cfg = compose(config_name="config.yaml", overrides=["env=snake", "agent=a2c"])

# Set up components
env = setup_env(cfg)
agent = setup_agent(cfg, env)
logger = setup_logger(cfg)
evaluator = setup_evaluator(cfg, env, agent)

# Run training
train(cfg, env, agent, logger, evaluator)
```

Sources: [examples/load_checkpoints.ipynb:186-199]()

## Using Pre-trained Models

Jumanji provides pre-trained models on the Hugging Face Hub. These models can be downloaded and used for evaluation or as a starting point for further training.

```mermaid
sequenceDiagram
    participant User as User Code
    participant HF as Hugging Face Hub
    participant Env as Jumanji Environment
    participant Agent as Policy Function
    
    User->>HF: hf_hub_download(REPO_ID, FILENAME)
    HF->>User: Return model checkpoint file
    User->>User: pickle.load(checkpoint)
    User->>User: Extract params from training_state
    User->>Env: setup_env(cfg)
    User->>Agent: setup_agent(cfg, env)
    User->>Agent: agent.make_policy(params)
    
    loop Evaluation
        User->>Env: env.reset(key)
        Env->>User: state, timestep
        loop Episode
            User->>Agent: policy(observation, key)
            Agent->>User: action
            User->>Env: env.step(state, action)
            Env->>User: next_state, next_timestep
        end
    end
```

Sources: [examples/load_checkpoints.ipynb:221-286]()

### Loading Checkpoints

The following example demonstrates how to load a pre-trained model from the Hugging Face Hub:

```python
import pickle
import jax
from huggingface_hub import hf_hub_download
from hydra import compose, initialize

from jumanji.training.setup_train import setup_env, setup_agent
from jumanji.training.utils import first_from_device

# Choose environment and agent
env_name = "snake"
agent_type = "a2c"

# Load configuration
with initialize(version_base=None, config_path="configs"):
    cfg = compose(config_name="config.yaml", overrides=[f"env={env_name}", f"agent={agent_type}"])

# Download checkpoint from Hugging Face
REPO_ID = f"InstaDeepAI/jumanji-benchmark-a2c-{cfg.env.registered_version}"
FILENAME = f"{cfg.env.registered_version}_training_state"
model_checkpoint = hf_hub_download(repo_id=REPO_ID, filename=FILENAME)

# Load the checkpoint
with open(model_checkpoint, "rb") as f:
    training_state = pickle.load(f)

# Extract parameters and create policy
params = first_from_device(training_state.params_state.params)
env = setup_env(cfg).unwrapped
agent = setup_agent(cfg, env)
policy = jax.jit(agent.make_policy(params.actor, stochastic=False))
```

Sources: [examples/load_checkpoints.ipynb:221-248]()

### Running Evaluation

After loading a checkpoint, you can evaluate the model by running episodes with the trained policy:

```python
# Set up environment functions
reset_fn = jax.jit(env.reset)
step_fn = jax.jit(env.step)

# Initialize
key = jax.random.PRNGKey(0)
key, reset_key = jax.random.split(key)
state, timestep = reset_fn(reset_key)

# Run an episode
states = [state]  # Store states for visualization
while not timestep.last():
    key, action_key = jax.random.split(key)
    # Prepare observation for the policy (add batch dimension)
    observation = jax.tree_util.tree_map(lambda x: x[None], timestep.observation)
    # Get action from policy
    action, _ = policy(observation, action_key)
    # Take a step in the environment
    state, timestep = step_fn(state, action.squeeze(axis=0))
    states.append(state)
```

Sources: [examples/load_checkpoints.ipynb:261-285]()

## Available Environments and Configurations

Jumanji provides a diverse range of environments across different categories:

| Category | Environments |
|----------|--------------|
| Logic    | Game2048, GraphColoring, Minesweeper, RubiksCube, SlidingTilePuzzle, Sudoku |
| Packing  | BinPack, FlatPack, JobShop, Knapsack, Tetris |
| Routing  | Cleaner, Connector, CVRP, MultiCVRP, Maze, RobotWarehouse, Snake, TSP, MMST, PacMan, Sokoban, LevelBasedForaging |
| Swarms   | SearchAndRescue |

Each environment has specialized network architectures and training configurations available in the `jumanji/training/configs/env/` directory:

```python
# Example configurations for different environments
configurations = {
    "Game2048": {
        "network": {"num_channels": 32, "policy_layers": [128, 128], "value_layers": [256, 256]},
        "training": {"num_epochs": 100, "n_steps": 50}
    },
    "RubiksCube": {
        "network": {"cube_embed_dim": 4, "dense_layer_dims": [256, 256]},
        "training": {"num_epochs": 1000, "n_steps": 10}
    },
    "Snake": {
        "network": {"num_channels": 32, "policy_layers": [64, 64]},
        "training": {"num_epochs": 200, "n_steps": 20}
    },
    "Tetris": {
        "network": {"conv_num_channels": 64, "tetromino_layers": [16, 16]},
        "training": {"num_epochs": 500, "n_steps": 30}
    }
}
```

Sources: [jumanji/training/configs/env/game_2048.yaml:1-27](), [jumanji/training/configs/env/rubiks_cube.yaml:1-27](), [jumanji/training/configs/env/snake.yaml:1-27](), [jumanji/training/configs/env/tetris.yaml:1-27](), [README.md:97-127]()

## Summary

Jumanji provides a flexible, efficient framework for reinforcement learning research with JAX-based environments. This page has covered:

1. Basic usage for interacting with Jumanji environments
2. Advanced usage leveraging JAX's capabilities
3. Training system for implementing RL algorithms
4. Using pre-trained models from Hugging Face
5. Available environments and configurations

The combination of JAX's performance optimizations with Jumanji's well-designed environment API makes it an excellent tool for both research and application development in reinforcement learning.

For more detailed information about specific environments, refer to [Environments](#3) and its subpages.

---

