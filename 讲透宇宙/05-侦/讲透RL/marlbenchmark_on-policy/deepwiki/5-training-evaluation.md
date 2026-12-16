<!-- source: DeepWiki mcp.deepwiki.com · repo marlbenchmark/on-policy · page 5 Training & Evaluation · fetched 2026-11-13 -->

# Training & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onpolicy/scripts/eval/eval_hanabi.py](onpolicy/scripts/eval/eval_hanabi.py)
- [onpolicy/scripts/train/train_hanabi_forward.py](onpolicy/scripts/train/train_hanabi_forward.py)
- [onpolicy/scripts/train/train_mpe.py](onpolicy/scripts/train/train_mpe.py)
- [onpolicy/scripts/train/train_smac.py](onpolicy/scripts/train/train_smac.py)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide on how to train and evaluate multi-agent reinforcement learning models using the on-policy framework. It covers the training process, available scripts, configuration options, and evaluation methods. For specific training guides for individual environments, see [SMAC Training](#5.1), [MPE Training](#5.2), and [Visualization & Rendering](#5.3).

## Training Process Overview

The training process in this framework follows a standard reinforcement learning pipeline with environment interaction, experience collection, and policy updates. The framework supports multiple environments (StarCraft II, MPE, Hanabi, GRF) and algorithms (MAPPO, HAPPO, HATRPO, MAT).

### Training Workflow

```mermaid
sequenceDiagram
    participant "Training Script" as Script
    participant "Runner" as Runner
    participant "Environment" as Env
    participant "Algorithm" as Algorithm
    participant "Replay Buffer" as Buffer
    participant "Policy" as Policy

    Script->>Runner: Initialize with config
    Runner->>Env: Create environment
    Runner->>Algorithm: Initialize algorithm
    Runner->>Buffer: Create replay buffer
    
    Note over Runner: Training Loop Start
    
    Runner->>Env: Reset environment
    loop For each episode
        loop For each step
            Runner->>Policy: Get actions
            Policy-->>Runner: Actions, values, states
            Runner->>Env: Step(actions)
            Env-->>Runner: Next observations, rewards, dones
            Runner->>Buffer: Insert experience
        end
        
        Runner->>Buffer: Compute returns & advantages
        Runner->>Algorithm: Update policy
        Algorithm->>Policy: Update networks
        
        alt Evaluation interval
            Runner->>Env: Evaluate policy
        end
        
        alt Save interval
            Runner->>Runner: Save model
        end
    end
    
    Note over Runner: Training Loop End
```

Sources: [onpolicy/scripts/train/train_smac.py:214-242](), [onpolicy/scripts/train/train_mpe.py:139-159]()

## Training Scripts

The codebase provides separate training scripts for different environments, all following a similar structure but with environment-specific configurations.

### Available Training Scripts

| Environment | Script | Description |
|-------------|--------|-------------|
| StarCraft II | `train_smac.py` | Training for SMAC, SMACv2, and StarCraft2 environments |
| MPE | `train_mpe.py` | Training for Multi-Particle Environment scenarios |
| Hanabi | `train_hanabi_forward.py` | Training for Hanabi card game |
| GRF | `train_grf.py` | Training for Google Research Football (not shown in files) |

### Environment and Algorithm Selection

The training scripts automatically configure the appropriate environment and algorithm based on command-line arguments:

```mermaid
graph TD
    subgraph "Environment Selection"
        EnvSelect["--env_name parameter"]
        EnvSelect -->|"SMAC"| SMAC["SMAC Environment"]
        EnvSelect -->|"StarCraft2"| SC2["StarCraft2 Environment"]
        EnvSelect -->|"SMACv2"| SMACv2["SMACv2 Environment"]
        EnvSelect -->|"MPE"| MPE["Multi-Particle Environment"]
        EnvSelect -->|"Hanabi"| Hanabi["Hanabi Environment"]
        EnvSelect -->|"GRF"| GRF["Google Research Football"]
    end

    subgraph "Algorithm Selection"
        AlgoSelect["--algorithm_name parameter"]
        AlgoSelect -->|"rmappo"| RMAPPO["MAPPO with RNN"]
        AlgoSelect -->|"mappo"| MAPPO["MAPPO without RNN"]
        AlgoSelect -->|"ippo"| IPPO["Independent PPO"]
        AlgoSelect -->|"happo"| HAPPO["HAPPO Algorithm"]
        AlgoSelect -->|"hatrpo"| HATRPO["HATRPO Algorithm"]
        AlgoSelect -->|"mat"| MAT["Multi-Agent Transformer"]
    end

    subgraph "Training Mode"
        PolicySelect["--share_policy parameter"]
        PolicySelect -->|"True"| SharedPolicy["Shared Policy"]
        PolicySelect -->|"False"| SeparatedPolicy["Separated Policy"]
    end
```

Sources: [onpolicy/scripts/train/train_smac.py:128-153](), [onpolicy/scripts/train/train_mpe.py:68-80](), [onpolicy/scripts/train/train_hanabi_forward.py:76-88]()

## Running Training

To train a model, you need to run the appropriate training script with the desired configuration parameters. The framework uses a common configuration system across all environments.

### Basic Training Command Structure

```
python onpolicy/scripts/train/train_<environment>.py --env_name <ENV> --algorithm_name <ALGO> [options]
```

### SMAC Training Example

```
python onpolicy/scripts/train/train_smac.py --env_name SMAC --map_name 3m --algorithm_name rmappo --experiment_name test --n_training_threads 1 --n_rollout_threads 8 --num_mini_batch 1 --episode_length 100 --num_env_steps 10000000 --ppo_epoch 5 --use_value_active_masks --use_eval --eval_interval 25
```

Sources: [onpolicy/scripts/train/train_smac.py:108-245]()

### MPE Training Example

```
python onpolicy/scripts/train/train_mpe.py --env_name MPE --scenario_name simple_spread --num_agents 3 --algorithm_name mappo --experiment_name test --n_training_threads 1 --n_rollout_threads 32 --num_mini_batch 1 --episode_length 25 --num_env_steps 20000000 --ppo_epoch 10 --use_ReLU --gain 0.01 --lr 7e-4 --critic_lr 7e-4 --use_eval
```

Sources: [onpolicy/scripts/train/train_mpe.py:53-159]()

## Configuration Parameters

### Common Parameters

| Parameter | Description |
|-----------|-------------|
| `--algorithm_name` | Algorithm to use (rmappo, mappo, ippo, happo, hatrpo, mat) |
| `--experiment_name` | Experiment name for logging |
| `--seed` | Random seed |
| `--cuda` | Whether to use CUDA |
| `--n_training_threads` | Number of training threads |
| `--n_rollout_threads` | Number of parallel environments for training |
| `--n_eval_rollout_threads` | Number of parallel environments for evaluation |
| `--num_env_steps` | Total environment steps to train for |
| `--episode_length` | Maximum episode length |
| `--share_policy` | Whether to use shared policies across agents |
| `--use_centralized_V` | Whether to use centralized value function |
| `--use_eval` | Whether to perform evaluation during training |
| `--eval_interval` | How often to evaluate |

### Environment-Specific Parameters

#### SMAC Parameters

| Parameter | Description |
|-----------|-------------|
| `--map_name` | SMAC map to use (e.g., 3m, 8m, 2s3z) |
| `--units` | Units configuration for SMACv2 (e.g., 10v10) |
| `--add_move_state` | Whether to add movement state to observations |
| `--add_local_obs` | Whether to add local observations |
| `--add_distance_state` | Whether to add distance information |

Sources: [onpolicy/scripts/train/train_smac.py:108-121]()

#### MPE Parameters

| Parameter | Description |
|-----------|-------------|
| `--scenario_name` | MPE scenario to use (e.g., simple_spread) |
| `--num_landmarks` | Number of landmarks in the environment |
| `--num_agents` | Number of agents |

Sources: [onpolicy/scripts/train/train_mpe.py:53-57]()

## Evaluation

The framework supports two evaluation approaches:

1. **In-training evaluation**: Controlled by the `--use_eval` flag, which periodically evaluates the current policy during training
2. **Standalone evaluation**: Using separate evaluation scripts to evaluate saved models

### Evaluation Configuration

```mermaid
graph TD
    subgraph "Evaluation Configuration"
        EvalConfig["Evaluation Parameters"]
        EvalConfig --> UseEval["--use_eval flag"]
        EvalConfig --> EvalInterval["--eval_interval"]
        EvalConfig --> EvalEpisodes["--eval_episodes"]
        EvalConfig --> EvalThreads["--n_eval_rollout_threads"]
    end

    subgraph "Evaluation Process"
        EvalProcess["Evaluation Execution"]
        UseEval -->|"True"| PeriodicEval["Periodic Evaluation"]
        UseEval -->|"False"| NoEval["No Evaluation"]
        
        PeriodicEval --> CreateEnv["Create Evaluation Environment"]
        CreateEnv --> RunEval["Run Evaluation Episodes"]
        RunEval --> LogResults["Log Results"]
    end
```

Sources: [onpolicy/scripts/train/train_smac.py:212](), [onpolicy/scripts/train/train_mpe.py:140](), [onpolicy/scripts/eval/eval_hanabi.py:144-165]()

### Standalone Evaluation Example

For standalone evaluation (e.g., for Hanabi):

```
python onpolicy/scripts/eval/eval_hanabi.py --env_name Hanabi --hanabi_name Hanabi-Very-Small --num_agents 2 --algorithm_name mappo --experiment_name test --model_dir /path/to/model --use_eval --n_eval_rollout_threads 32
```

Sources: [onpolicy/scripts/eval/eval_hanabi.py:70-165]()

## Saving and Loading Models

During training, models are automatically saved at specified intervals (controlled by `--save_interval`). The saved models can be used for later evaluation or continued training.

### Model Save Location

Models are saved in the results directory with a structure based on environment, map/scenario, algorithm, and experiment name:

```
results/<env_name>/<map_name or scenario_name>/<algorithm_name>/<experiment_name>/run<N>/models/
```

Sources: [onpolicy/scripts/train/train_smac.py:168-199](), [onpolicy/scripts/train/train_mpe.py:99-128]()

## Training Output and Logging

The framework supports logging via TensorBoard and optionally Weights & Biases (wandb). Training metrics, including rewards, losses, and evaluation results, are automatically logged.

### Logging Configuration

| Parameter | Description |
|-----------|-------------|
| `--use_wandb` | Whether to use Weights & Biases for logging |
| `--user_name` | Username for wandb |

Sources: [onpolicy/scripts/train/train_smac.py:173-186](), [onpolicy/scripts/train/train_mpe.py:105-116]()

## Troubleshooting

Common issues and their solutions:

1. **CUDA out of memory**: Reduce `n_rollout_threads` or use smaller network sizes
2. **Slow training**: Increase `n_rollout_threads` or use more training threads
3. **Poor performance**: Adjust learning rates, PPO epochs, or environment-specific parameters
4. **NaN values in training**: Check learning rate or reduce clip parameter

Sources: [onpolicy/scripts/train/train_smac.py:156-166](), [onpolicy/scripts/train/train_mpe.py:86-96](), [onpolicy/scripts/train/train_hanabi_forward.py:91-101]()

---

