<!-- source: DeepWiki mcp.deepwiki.com · repo edbeeching/godot_rl_agents · page 5 Training with RL Frameworks · fetched 2026-12-07 -->

# Training with RL Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADV_CLEAN_RL.md](docs/ADV_CLEAN_RL.md)
- [docs/ADV_RLLIB.md](docs/ADV_RLLIB.md)
- [docs/ADV_SAMPLE_FACTORY.md](docs/ADV_SAMPLE_FACTORY.md)
- [docs/ADV_STABLE_BASELINES_3.md](docs/ADV_STABLE_BASELINES_3.md)
- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)

</details>



This document provides comprehensive guides for training agents using each of the supported reinforcement learning frameworks in Godot RL Agents. Each framework offers unique capabilities and training workflows suited for different use cases.

## Overview

Godot RL Agents supports training through four major RL frameworks, each adapted via dedicated wrapper classes that bridge the `GodotEnv` core communication layer with framework-specific APIs:

1. **Stable Baselines3 (SB3)** - Reliable PyTorch implementations with a simple API, ideal for beginners and rapid prototyping
2. **Ray RLlib** - Highly scalable framework with multi-agent support and distributed training capabilities
3. **Sample Factory** - High-throughput PPO implementation optimized for maximum training efficiency
4. **CleanRL** - Clean, educational single-file implementations for learning and customization

All frameworks communicate with Godot through the core `GodotEnv` class which handles TCP socket connections, JSON message passing, and action/observation space conversion via `ActionSpaceProcessor`.

Sources: [godot_rl/main.py:58-94](), [godot_rl/core/godot_env.py:18-95](), [godot_rl/wrappers/stable_baselines_wrapper.py:13-17](), [godot_rl/wrappers/ray_wrapper.py:15-16](), [godot_rl/wrappers/sample_factory_wrapper.py:15-19]()
</thinking>

## Training Architecture Overview

```mermaid
graph TB
    subgraph "Framework Training Scripts"
        SB3Script["stable_baselines3_example.py"]
        RLlibScript["rllib_example.py"]
        SFScript["sample_factory_wrapper.py"]
        CleanRLScript["clean_rl_example.py"]
    end
    
    subgraph "Framework Wrappers"
        SB3Wrapper["StableBaselinesGodotEnv\n(VecEnv)"]
        RayWrapper["RayVectorGodotEnv\n(VectorEnv)"]
        SFWrapper["SampleFactoryEnvWrapper\n(Batched/NonBatched)"]
        CleanRLWrapper["CleanRLGodotEnv\n(Gymnasium)"]
    end
    
    subgraph "Core Communication"
        GodotEnv["GodotEnv\nTCP Socket Port 11008+\nActionSpaceProcessor"]
    end
    
    subgraph "Godot Process"
        SyncNode["Sync Node"]
        AIController["AIController Instances"]
    end
    
    SB3Script --> SB3Wrapper
    RLlibScript --> RayWrapper
    SFScript --> SFWrapper
    CleanRLScript --> CleanRLWrapper
    
    SB3Wrapper --> GodotEnv
    RayWrapper --> GodotEnv
    SFWrapper --> GodotEnv
    CleanRLWrapper --> GodotEnv
    
    GodotEnv <-->|"JSON Messages\nobs/actions/rewards"| SyncNode
    SyncNode --> AIController
```

Sources: [godot_rl/core/godot_env.py:18-95](), [godot_rl/wrappers/stable_baselines_wrapper.py:13-153](), [godot_rl/wrappers/ray_wrapper.py:15-63](), [godot_rl/wrappers/sample_factory_wrapper.py:15-98](), [examples/stable_baselines3_example.py:1-229]()

## Framework Selection Guide

### Selection Criteria

| Criterion | Stable Baselines3 | Ray RLlib | Sample Factory | CleanRL |
|-----------|------------------|-----------|----------------|---------|
| **Learning Curve** | Low | Medium | Medium | Low |
| **Multi-Agent** | No | Yes | Yes (multi-policy) | No |
| **Distributed Training** | No | Yes | No | No |
| **Throughput** | Medium | Medium | Very High | Medium |
| **Algorithms** | PPO, DQN, SAC, A2C | Many algorithms | PPO (optimized) | PPO, PQN |
| **Parallelization** | Multiple processes (`n_parallel`) | Workers + envs per worker | Workers + envs per worker | Multiple processes (`n_parallel`) |
| **Best For** | Prototyping, beginners | Large-scale, multi-agent | High-performance training | Learning, customization |

Sources: [docs/ADV_STABLE_BASELINES_3.md:1-23](), [docs/ADV_RLLIB.md:1-12](), [docs/ADV_SAMPLE_FACTORY.md:1-24](), [docs/ADV_CLEAN_RL.md:1-16]()

### Compatibility Notes

**Important**: Stable Baselines3 and Ray RLlib have conflicting dependencies with `gymnasium` and cannot coexist in the same Python environment. Create separate virtual environments for each:

```bash
# For SB3 and CleanRL
python -m venv venv_sb3
source venv_sb3/bin/activate
pip install godot-rl[sb3]

# For RLlib (separate environment)
python -m venv venv_rllib
source venv_rllib/bin/activate
pip install godot-rl
pip uninstall -y stable-baselines3 gymnasium
pip install ray[rllib]
```

Sources: [docs/ADV_STABLE_BASELINES_3.md:24-27](), [docs/ADV_RLLIB.md:10-21]()

## Stable Baselines3 Training

Stable Baselines3 provides the most straightforward training workflow with extensive documentation and a simple API. The `StableBaselinesGodotEnv` wrapper implements the `VecEnv` interface and manages multiple `GodotEnv` instances for parallelization.

### Installation

```bash
pip install godot-rl[sb3]
```

Sources: [docs/ADV_STABLE_BASELINES_3.md:24-27]()

### Training Workflow Architecture

```mermaid
sequenceDiagram
    participant Script as "stable_baselines3_example.py"
    participant SB3 as "PPO Model"
    participant Wrapper as "StableBaselinesGodotEnv"
    participant Env as "GodotEnv (n_parallel instances)"
    participant Godot as "Godot Processes"
    
    Script->>Wrapper: Initialize (env_path, n_parallel=4)
    Wrapper->>Env: Create 4 GodotEnv instances
    Env->>Godot: Launch 4 processes on ports 11008-11011
    
    Script->>SB3: PPO("MultiInputPolicy", env)
    Script->>SB3: model.learn(total_timesteps)
    
    loop Training Loop
        SB3->>Wrapper: step(actions)
        Wrapper->>Env: step_send() to all instances
        Env->>Godot: Send actions via JSON
        Godot->>Env: Return obs, rewards, dones
        Wrapper->>Wrapper: lod_to_dol() conversion
        Wrapper->>SB3: Return batched data
        SB3->>SB3: Update policy
    end
    
    Script->>SB3: model.save("model.zip")
```

Sources: [godot_rl/wrappers/stable_baselines_wrapper.py:57-90](), [examples/stable_baselines3_example.py:160-229]()

### Basic Training Commands

**In-Editor Training** (single environment, Godot Editor open):
```bash
python stable_baselines3_example.py
```

**Exported Environment Training** (headless, single process):
```bash
python stable_baselines3_example.py --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64
```

**Parallel Training** (4 environment processes):
```bash
python stable_baselines3_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --n_parallel=4
```

**Accelerated Training** (8x speedup):
```bash
python stable_baselines3_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --speedup=8 \
    --n_parallel=4
```

**Visualized Training** (show one environment window):
```bash
python stable_baselines3_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --viz
```

Sources: [docs/ADV_STABLE_BASELINES_3.md:38-67](), [examples/stable_baselines3_example.py:20-109]()

### Training Configuration Options

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--env_path` | str | None | Path to exported Godot binary. Omit for in-editor training |
| `--n_parallel` | int | 1 | Number of parallel environment processes (requires `--env_path`) |
| `--timesteps` | int | 1,000,000 | Total environment steps to train |
| `--speedup` | int | 1 | Physics speedup factor (e.g., 8 = 8x faster) |
| `--viz` | flag | False | Display one environment window during training |
| `--seed` | int | 0 | Random seed for reproducibility |
| `--experiment_dir` | str | "logs/sb3" | Directory for TensorBoard logs |
| `--experiment_name` | str | "experiment" | Experiment name for TensorBoard |
| `--linear_lr_schedule` | flag | False | Use linear learning rate decay to 0 |

Sources: [examples/stable_baselines3_example.py:20-109]()

### Checkpoint Management

**Save Periodic Checkpoints** (every 50,000 steps):
```bash
python stable_baselines3_example.py \
    --experiment_name=experiment1 \
    --timesteps=2_000_000 \
    --save_checkpoint_frequency=50_000
```

Checkpoints are saved to `logs/sb3/{experiment_name}_checkpoints/`. Each checkpoint file is named `{experiment_name}_{step}_steps.zip`.

**Resume from Checkpoint**:
```bash
python stable_baselines3_example.py \
    --resume_model_path=logs/sb3/experiment1_checkpoints/experiment1_100000_steps.zip \
    --timesteps=100_000
```

**Save Final Model**:
```bash
python stable_baselines3_example.py \
    --timesteps=1_000_000 \
    --save_model_path=trained_model.zip
```

Sources: [docs/ADV_STABLE_BASELINES_3.md:82-101](), [examples/stable_baselines3_example.py:56-65, 142-152, 211-219]()

### Model Export and Inference

**Export to ONNX** (for Godot inference):
```bash
python stable_baselines3_example.py \
    --timesteps=100_000 \
    --onnx_export_path=model.onnx \
    --save_model_path=model.zip
```

**Run Inference on Trained Model**:
```bash
python stable_baselines3_example.py \
    --resume_model_path=model.zip \
    --inference \
    --timesteps=10_000 \
    --viz
```

The `--inference` flag runs the model in evaluation mode without training updates. Trained models (`.zip` files) can be loaded with `PPO.load()`, and ONNX exports can be deployed to Godot's Sync node for local inference.

Sources: [docs/ADV_STABLE_BASELINES_3.md:74-107](), [examples/stable_baselines3_example.py:66-86, 112-119, 205-209]()

### Training Monitoring

**TensorBoard Logging**: Training metrics are automatically logged to the directory specified by `--experiment_dir`:
```bash
tensorboard --logdir=logs/sb3
```

**Success Rate Tracking**: To track episode success rates, implement `get_info()` in your `AIController`:

```gdscript
var is_success := false

func get_info() -> Dictionary:
    if done:
        return {"is_success": is_success}
    return {}
```

Set `is_success = true` when the agent successfully completes the task. SB3 will automatically track and report success rates in TensorBoard.

Sources: [docs/ADV_STABLE_BASELINES_3.md:116-165]()

## Ray RLlib Training

Ray RLlib offers distributed training capabilities and native multi-agent support through the `RayVectorGodotEnv` wrapper, which implements RLlib's `VectorEnv` interface. Configuration is managed through YAML files.

### Installation

```bash
# Create separate environment (conflicts with SB3)
python -m venv venv_rllib
source venv_rllib/bin/activate
pip install godot-rl
pip uninstall -y stable-baselines3 gymnasium
pip install ray[rllib]
```

Sources: [docs/ADV_RLLIB.md:10-21]()

### Configuration File Structure

RLlib training is configured via YAML files. Example `ppo_test.yaml`:

```yaml
algorithm: "PPO"

config:
  env: "godot"
  env_config:
    env_path: null  # Set via command line
    show_window: false
    action_repeat: 1
    speedup: 1
  
  num_workers: 4
  num_envs_per_worker: 1
  train_batch_size: 4000
  sgd_minibatch_size: 128
  num_sgd_iter: 10
  lr: 0.0003
  gamma: 0.99
  lambda: 0.95
  
  framework: "torch"
  num_gpus: 0

stop:
  training_iteration: 1000
```

The `register_env()` function in [godot_rl/wrappers/ray_wrapper.py:66-74]() registers the `RayVectorGodotEnv` with RLlib, assigning unique ports to each worker: `port = worker_index + DEFAULT_PORT + 10`.

Sources: [godot_rl/wrappers/ray_wrapper.py:66-92]()

### Basic Training Commands

**Train with Custom Configuration**:
```bash
gdrl --trainer=rllib \
    --config_file=ppo_test.yaml \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --speedup=8 \
    --experiment_name=BallChase_Experiment
```

**Train with Visualization** (shows first worker):
```bash
gdrl --trainer=rllib \
    --config_file=ppo_test.yaml \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --viz
```

**In-Editor Training** (limited to 1 worker):
```bash
gdrl --trainer=rllib \
    --config_file=ppo_test.yaml
# Press PLAY in Godot Editor
```

Sources: [docs/ADV_RLLIB.md:24-42](), [godot_rl/wrappers/ray_wrapper.py:80-142]()

### Distributed Training Configuration

RLlib's distributed architecture spawns multiple workers, each running a `GodotEnv` instance on a unique port:

```mermaid
graph TB
    subgraph "Ray Head Node"
        Tune["tune.run()"]
    end
    
    subgraph "Worker 0"
        W0Env["RayVectorGodotEnv\nPort 11018"]
        W0Godot["Godot Process"]
        W0Env --> W0Godot
    end
    
    subgraph "Worker 1"
        W1Env["RayVectorGodotEnv\nPort 11019"]
        W1Godot["Godot Process"]
        W1Env --> W1Godot
    end
    
    subgraph "Worker 2"
        W2Env["RayVectorGodotEnv\nPort 11020"]
        W2Godot["Godot Process"]
        W2Env --> W2Godot
    end
    
    subgraph "Worker 3"
        W3Env["RayVectorGodotEnv\nPort 11021"]
        W3Godot["Godot Process"]
        W3Env --> W3Godot
    end
    
    Tune --> W0Env
    Tune --> W1Env
    Tune --> W2Env
    Tune --> W3Env
```

Key configuration parameters:
- `num_workers`: Number of parallel workers (default: 4)
- `num_envs_per_worker`: Environments per worker (default: 1)
- `num_gpus`: GPUs for training (default: 0)
- `train_batch_size`: Total samples per training iteration

Sources: [godot_rl/wrappers/ray_wrapper.py:66-74, 94-99]()

### Multi-Agent Training

For multi-agent scenarios, RLlib supports the `env_is_multiagent` flag and policy mapping. See [Multi-Agent and Multi-Policy Training](#6.2) for detailed configuration.

Sources: [docs/ADV_RLLIB.md:1-12]()

### Checkpoint Management

**Resume from Checkpoint**:
```bash
gdrl --trainer=rllib \
    --config_file=ppo_test.yaml \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --restore=logs/rllib/PPO_godot_2024-01-01_12-00-00/checkpoint_000100
```

Checkpoints are saved to `logs/rllib/{algorithm}_{env}_{timestamp}/` every `checkpoint_freq` iterations (default: 10).

Sources: [godot_rl/wrappers/ray_wrapper.py:101-137]()

### Training Monitoring

RLlib automatically logs metrics to TensorBoard:
```bash
tensorboard --logdir=logs/rllib
```

Key metrics:
- `episode_reward_mean`: Average episode reward
- `episode_len_mean`: Average episode length
- `policy_loss`: Policy network loss
- `vf_loss`: Value function loss

Sources: [godot_rl/wrappers/ray_wrapper.py:120-137]()

## Sample Factory Training

Sample Factory is optimized for maximum throughput with efficient asynchronous PPO implementation. It offers two wrapper modes: `SampleFactoryEnvWrapperBatched` (for batched sampling) and `SampleFactoryEnvWrapperNonBatched`, both inheriting from `GodotEnv` and implementing the Gymnasium `Env` interface.

### Installation

```bash
pip install godot-rl[sf]
```

**Note**: Sample Factory is not designed for in-editor training. Always use exported executables.

Sources: [docs/ADV_SAMPLE_FACTORY.md:25-31](), [godot_rl/main.py:91-92]()

### Training Architecture

```mermaid
graph TB
    subgraph "Sample Factory Training Process"
        Main["sample_factory_training()"]
        Register["register_gdrl_env()"]
        Parse["parse_gdrl_args()"]
        Run["run_rl(cfg)"]
    end
    
    subgraph "Environment Factory"
        MakeEnv["make_godot_env_func()"]
        Batched["SampleFactoryEnvWrapperBatched"]
        NonBatched["SampleFactoryEnvWrapperNonBatched"]
    end
    
    subgraph "Worker Pool"
        W0["Worker 0\nPort 11009"]
        W1["Worker 1\nPort 11010"]
        W2["Worker 2\nPort 11011"]
        Wn["Worker N\nPort 11008+N+1"]
    end
    
    Main --> Register
    Register --> MakeEnv
    Main --> Parse
    Main --> Run
    
    MakeEnv --> Batched
    MakeEnv --> NonBatched
    
    Run --> W0
    Run --> W1
    Run --> W2
    Run --> Wn
```

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:75-103, 179-184]()

### Basic Training Commands

**Standard Training** (batched mode, 10 workers):
```bash
gdrl --trainer=sf \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --num_workers=10 \
    --experiment_name=BallChase \
    --speedup=8 \
    --batched_sampling=True
```

**High-Throughput Training** (80+ workers):
```bash
gdrl --trainer=sf \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --num_workers=80 \
    --worker_num_splits=2 \
    --num_envs_per_worker=2 \
    --speedup=8 \
    --batched_sampling=True
```

**Visualized Training** (shows first worker):
```bash
gdrl --trainer=sf \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --num_workers=10 \
    --viz \
    --speedup=8 \
    --batched_sampling=True
```

Sources: [docs/ADV_SAMPLE_FACTORY.md:45-49]()

### Configuration Parameters

Sample Factory uses command-line arguments for configuration. Key parameters defined in `gdrl_override_defaults()`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--num_workers` | 1 | Number of parallel worker processes |
| `--num_envs_per_worker` | 2 | Environments per worker |
| `--worker_num_splits` | 2 | Number of policy workers per environment worker |
| `--env_agents` | 16 | Agents per environment (batched mode) |
| `--train_for_env_steps` | 1,000,000 | Total environment steps |
| `--batched_sampling` | False | Use batched environment wrapper |
| `--batch_size` | 2048 | Rollout batch size |
| `--num_epochs` | 2 | PPO epochs per batch |
| `--learning_rate` | 0.00025 | Learning rate |
| `--use_rnn` | False | Use recurrent policy |
| `--recurrence` | 32 | LSTM sequence length if `use_rnn=True` |

The `make_godot_env_func()` assigns unique ports: `port = cfg.base_port + 1 + env_config.env_id`.

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:75-98, 106-149]()

### Population-Based Training (PBT)

Sample Factory supports PBT for hyperparameter optimization:

```bash
gdrl --trainer=sf \
    --env_path=examples/godot_rl_Racer/bin/Racer.x86_64 \
    --num_workers=40 \
    --num_policies=4 \
    --with_pbt=True \
    --pbt_period_env_steps=1_000_000 \
    --pbt_start_mutation=1_000_000 \
    --batch_size=2048 \
    --speedup=8
```

PBT trains multiple policies simultaneously, periodically replacing underperforming policies with mutated versions of better-performing ones.

Sources: [docs/ADV_SAMPLE_FACTORY.md:92-117]()

### Model Evaluation

**Evaluation Mode**:
```bash
gdrl --trainer=sf \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --experiment_name=BallChase \
    --eval \
    --viz \
    --speedup=1
```

Evaluation mode sets `lr=0`, `explore=False`, and runs without training updates.

Sources: [godot_rl/wrappers/ray_wrapper.py:106-117]()

### Training Monitoring

Sample Factory logs to TensorBoard and WandB:
```bash
tensorboard --logdir=logs/sf
```

Key metrics:
- `true_objective`: Episode reward (primary metric)
- `fps`: Interactions per second (throughput)
- `sample_throughput`: Samples per second
- `policy_loss`: PPO policy loss
- `value_loss`: Value function loss

Sources: [docs/ADV_SAMPLE_FACTORY.md:5-24]()

## CleanRL Training

CleanRL provides single-file implementations of RL algorithms with minimal abstractions, making it ideal for learning and customization. The `CleanRLGodotEnv` wrapper handles parallel environment management similar to `StableBaselinesGodotEnv`.

### Installation

```bash
pip install godot-rl[cleanrl]
```

Sources: [docs/ADV_CLEAN_RL.md:18-21]()

### Training Script Structure

CleanRL example scripts (`clean_rl_example.py`, `clean_rl_pqn_example.py`) contain all algorithm logic in a single file:

```mermaid
graph TB
    subgraph "clean_rl_example.py Single File"
        Args["Args Dataclass\nConfiguration"]
        EnvSetup["CleanRLGodotEnv\nEnvironment Setup"]
        Network["Actor-Critic Network\nDefinition"]
        Storage["Rollout Storage\nobs, actions, rewards, values"]
        TrainLoop["Training Loop\nCollect → Compute Returns → Update"]
        Export["ONNX Export\nOptional"]
    end
    
    Args --> EnvSetup
    EnvSetup --> Network
    Network --> Storage
    Storage --> TrainLoop
    TrainLoop --> Export
```

Sources: [examples/clean_rl_pqn_example.py:24-312]()

### Basic Training Commands

**In-Editor Training**:
```bash
python clean_rl_example.py
```

**Exported Environment Training**:
```bash
python clean_rl_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64
```

**Parallel Training** (4 processes):
```bash
python clean_rl_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --n_parallel=4
```

**Accelerated Training**:
```bash
python clean_rl_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --speedup=8 \
    --n_parallel=4
```

**Visualized Training**:
```bash
python clean_rl_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --viz
```

Sources: [docs/ADV_CLEAN_RL.md:28-51]()

### Configuration Options

CleanRL uses `tyro` for CLI argument parsing. Key arguments from the `Args` dataclass:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--env_path` | str | None | Path to exported Godot binary |
| `--n_parallel` | int | 1 | Number of parallel environment processes |
| `--speedup` | int | 8 | Physics speedup factor |
| `--viz` | bool | False | Display environment window |
| `--seed` | int | 1 | Random seed |
| `--total-timesteps` | int | 1,000,000 | Total training steps |
| `--learning-rate` | float | 2.5e-4 | Learning rate |
| `--num-steps` | int | 128 | Steps per environment per update |
| `--num-minibatches` | int | 4 | Number of minibatches |
| `--update-epochs` | int | 4 | PPO update epochs |
| `--anneal-lr` | bool | True | Linear learning rate decay |
| `--gamma` | float | 0.99 | Discount factor |

The `num_envs` is automatically set based on the number of agents per environment and `n_parallel`.

Sources: [examples/clean_rl_pqn_example.py:24-83]()

### Algorithm Variants

**PPO with Continuous Actions** (`clean_rl_example.py`):
- Actor-Critic architecture
- Continuous action spaces (Box)
- Advantage estimation with GAE

**PQN for Discrete Actions** (`clean_rl_pqn_example.py`):
- Q-learning with Q(λ) targets
- Discrete action spaces only
- Epsilon-greedy exploration

Sources: [docs/ADV_CLEAN_RL.md:24-27]()

### ONNX Export

**Train and Export** (100,000 steps):
```bash
python clean_rl_example.py \
    --total-timesteps=100_000 \
    --onnx_export_path=model.onnx
```

The export process wraps the policy network in an `OnnxPolicy` class and exports using `torch.onnx.export()` with dynamic batch size axes.

Sources: [docs/ADV_CLEAN_RL.md:58-61](), [examples/clean_rl_pqn_example.py:281-312]()

### Training Monitoring

**TensorBoard Logging**: Metrics are logged to `runs/{experiment_name}`:
```bash
tensorboard --logdir=runs
```

**Console Logging**: Training prints SPS (steps per second) and episode returns:
```
SPS: 5234, Epsilon (rand action prob): 0.342
Returns: 156.3
```

Episode returns are tracked using an `accum_rewards` buffer and `episode_returns` deque, as Godot environments do not return episode statistics in `info` dicts by default.

Sources: [examples/clean_rl_pqn_example.py:153-277]()

## Comparison of Framework Integrations

Each framework has its strengths and is suitable for different use cases:

| Framework | Strengths | Best For | Integration Complexity |
|-----------|-----------|----------|------------------------|
| **Stable Baselines3** | - Simple API<br>- Well-documented<br>- Easy to use | - Beginners<br>- Quick prototyping<br>- Educational projects | Low |
| **Ray RLlib** | - Highly scalable<br>- Multi-agent support<br>- Many algorithms | - Large-scale training<br>- Multi-agent scenarios<br>- Distributed computing | Medium |
| **Sample Factory** | - Very high throughput<br>- Efficient PPO implementation<br>- Population-based training | - Performance-critical applications<br>- Large-scale training | Medium |
| **CleanRL** | - Simple, clean implementations<br>- Educational value<br>- Single-file implementations | - Learning RL algorithms<br>- Research<br>- Customization | Low |

Sources: [docs/ADV_STABLE_BASELINES_3.md:1-23](), [docs/ADV_RLLIB.md:1-12](), [docs/ADV_SAMPLE_FACTORY.md:1-24](), [docs/ADV_CLEAN_RL.md:1-14]()

## Framework Selection Guide

### Framework Decision Flowchart

```mermaid
flowchart TD
    Start["Start: Choose a Framework"]
    NeedMultiAgent{"Need Multi-Agent\nTraining?"}
    ScalabilityNeeded{"Need High\nScalability?"}
    HighPerformance{"Need High\nThroughput?"}
    Learning{"Learning RL\nAlgorithms?"}
    
    Start --> NeedMultiAgent
    
    NeedMultiAgent -->|"Yes"| Ray["Ray RLlib"]
    NeedMultiAgent -->|"No"| ScalabilityNeeded
    
    ScalabilityNeeded -->|"Yes"| HighPerformance
    ScalabilityNeeded -->|"No"| Learning
    
    HighPerformance -->|"Yes"| SF["Sample Factory"]
    HighPerformance -->|"No"| SB3["Stable Baselines3"]
    
    Learning -->|"Yes"| CleanRL["CleanRL"]
    Learning -->|"No"| SB3
```

Sources: [docs/ADV_STABLE_BASELINES_3.md](), [docs/ADV_RLLIB.md](), [docs/ADV_SAMPLE_FACTORY.md](), [docs/ADV_CLEAN_RL.md]()

### Framework Selection Considerations

1. **Multi-Agent Training**:
   - If you need to train multiple agents that can interact with each other, Ray RLlib is the best choice
   - Sample Factory also supports multi-policy training

2. **Scalability**:
   - For distributed training across multiple machines, Ray RLlib excels
   - Sample Factory offers high throughput on a single machine

3. **Performance**:
   - For maximum training throughput, Sample Factory is optimized for efficiency
   - Stable Baselines3 and CleanRL are more focused on simplicity than raw performance

4. **Ease of Use**:
   - Stable Baselines3 offers the simplest API and is well-documented
   - CleanRL provides clean, educational implementations

5. **Algorithm Selection**:
   - Ray RLlib supports the widest range of algorithms
   - Sample Factory focuses on efficient PPO implementation
   - Stable Baselines3 covers the most common algorithms
   - CleanRL provides clean implementations of popular algorithms

Sources: [godot_rl/main.py:58-94]()

---

