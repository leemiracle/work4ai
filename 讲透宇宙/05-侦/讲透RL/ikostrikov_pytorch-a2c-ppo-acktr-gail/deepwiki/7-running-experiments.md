<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a2c-ppo-acktr-gail · page 7 Running Experiments · fetched 2026-12-07 -->

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [a2c_ppo_acktr/arguments.py](a2c_ppo_acktr/arguments.py)
- [generate_tmux_yaml.py](generate_tmux_yaml.py)
- [run_all.yaml](run_all.yaml)

</details>



This page provides a comprehensive guide on configuring and executing training runs using the various reinforcement learning algorithms (A2C, PPO, ACKTR) and GAIL imitation learning in this codebase. It covers basic usage patterns, command-line arguments, and techniques for running multiple experiments in parallel. For information about evaluating trained agents, see [Evaluation and Visualization](#8).

## Basic Usage

The main entry point for training reinforcement learning agents is the `main.py` script. This script initializes the environment, sets up the policy network, and executes the training loop according to the specified command-line arguments.

### Basic Command Structure

```bash
python main.py --env-name <ENV_NAME> --algo <ALGORITHM> [additional options]
```

Here's a basic workflow diagram showing how experiments are configured and executed:

```mermaid
flowchart TD
    A["Arguments Parser (arguments.py)"] --> B["main.py"]
    B --> C["Environment Setup (envs.py)"]
    B --> D["Policy Network (model.py)"]
    B --> E["Storage (storage.py)"]
    B --> F["Algorithm (a2c/ppo/acktr)"]
    
    C --> G["Training Loop"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Evaluation (optional)"]
    G --> I["Model Saving (optional)"]
    
    subgraph "User Input"
        J["Command Line Arguments"] --> A
    end
```

Sources: [main.py](), [a2c_ppo_acktr/arguments.py]()

### Example Commands

Here are some example commands for running common experiments:

#### A2C with Atari Environment

```bash
python main.py --env-name "PongNoFrameskip-v4"
```

#### PPO with Atari Environment

```bash
python main.py --env-name "PongNoFrameskip-v4" --algo ppo --use-gae --lr 2.5e-4 --clip-param 0.1 --value-loss-coef 0.5 --num-processes 8 --num-steps 128 --num-mini-batch 4 --log-interval 1 --use-linear-lr-decay --entropy-coef 0.01
```

#### PPO with MuJoCo Environment

```bash
python main.py --env-name "Reacher-v2" --algo ppo --use-gae --log-interval 1 --num-steps 2048 --num-processes 1 --lr 3e-4 --entropy-coef 0 --value-loss-coef 0.5 --ppo-epoch 10 --num-mini-batch 32 --gamma 0.99 --gae-lambda 0.95 --num-env-steps 1000000 --use-linear-lr-decay --use-proper-time-limits
```

Sources: [README.md:82-116]()

## Command-Line Arguments

The framework offers a wide range of command-line arguments to configure experiments. These arguments control everything from the algorithm selection to hyperparameters and logging settings.

### Key Arguments by Category

```mermaid
flowchart LR
    subgraph "Algorithm Selection"
        A1["--algo (a2c/ppo/acktr)"]
        A2["--gail (flag)"]
    end
    
    subgraph "Environment Configuration"
        B1["--env-name"]
        B2["--num-processes"]
        B3["--num-env-steps"]
        B4["--use-proper-time-limits"]
    end
    
    subgraph "Training Parameters"
        C1["--lr"]
        C2["--gamma"]
        C3["--entropy-coef"]
        C4["--value-loss-coef"]
        C5["--num-steps"]
    end
    
    subgraph "Algorithm-Specific"
        D1["--use-gae"]
        D2["--gae-lambda"]
        D3["--ppo-epoch"]
        D4["--num-mini-batch"]
        D5["--clip-param"]
    end
    
    subgraph "Logging and Saving"
        E1["--log-dir"]
        E2["--save-dir"]
        E3["--log-interval"]
        E4["--save-interval"]
        E5["--eval-interval"]
    end
    
    subgraph "Hardware Options"
        F1["--no-cuda"]
        F2["--cuda-deterministic"]
    end
```

Sources: [a2c_ppo_acktr/arguments.py:6-161]()

### Common Arguments Table

The following table describes the most commonly used arguments:

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--algo` | RL algorithm to use (a2c, ppo, acktr) | a2c |
| `--env-name` | Environment ID | PongNoFrameskip-v4 |
| `--lr` | Learning rate | 7e-4 |
| `--gamma` | Discount factor | 0.99 |
| `--num-processes` | Number of parallel environments | 16 |
| `--num-steps` | Number of forward steps in A2C | 5 |
| `--num-env-steps` | Total environment steps to train | 10e6 |
| `--seed` | Random seed | 1 |
| `--log-dir` | Directory for logs | /tmp/gym/ |
| `--save-dir` | Directory for saving models | ./trained_models/ |

Sources: [a2c_ppo_acktr/arguments.py:6-161]()

### Algorithm-Specific Arguments

#### PPO-Specific Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--clip-param` | PPO clip parameter | 0.2 |
| `--ppo-epoch` | Number of PPO epochs | 4 |
| `--num-mini-batch` | Number of batches for PPO | 32 |
| `--use-gae` | Use Generalized Advantage Estimation | False |
| `--gae-lambda` | GAE lambda parameter | 0.95 |

#### GAIL-Specific Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--gail` | Use GAIL | False |
| `--gail-experts-dir` | Directory with expert demonstrations | ./gail_experts |
| `--gail-batch-size` | GAIL batch size | 128 |
| `--gail-epoch` | GAIL epochs | 5 |

Sources: [a2c_ppo_acktr/arguments.py:11-25](), [a2c_ppo_acktr/arguments.py:86-99]()

## Environment-Specific Configurations

Different environments require different hyperparameters for optimal performance. Here are recommended configurations for common environment types:

### Atari Environments

```bash
# A2C
python main.py --env-name "PongNoFrameskip-v4"

# PPO
python main.py --env-name "PongNoFrameskip-v4" --algo ppo --use-gae --lr 2.5e-4 --clip-param 0.1 --value-loss-coef 0.5 --num-processes 8 --num-steps 128 --num-mini-batch 4 --log-interval 1 --use-linear-lr-decay --entropy-coef 0.01

# ACKTR
python main.py --env-name "PongNoFrameskip-v4" --algo acktr --num-processes 32 --num-steps 20
```

### MuJoCo Environments

```bash
python main.py --env-name "Reacher-v2" --algo ppo --use-gae --log-interval 1 --num-steps 2048 --num-processes 1 --lr 3e-4 --entropy-coef 0 --value-loss-coef 0.5 --ppo-epoch 10 --num-mini-batch 32 --gamma 0.99 --gae-lambda 0.95 --num-env-steps 1000000 --use-linear-lr-decay --use-proper-time-limits
```

Sources: [README.md:82-116]()

## Logging and Monitoring

The framework provides several options for logging training progress and saving trained models:

- `--log-dir`: Directory for storing tensorboard logs
- `--log-interval`: Frequency of logging (in number of updates)
- `--save-interval`: Frequency of saving the model (in number of updates)
- `--eval-interval`: Frequency of evaluating the model (in number of updates)

The logs include metrics such as:
- Episode rewards
- Value loss
- Action loss
- Entropy
- Learning rate

Sources: [a2c_ppo_acktr/arguments.py:100-114]()

## Running Parallel Experiments

For comprehensive benchmarking, it's often necessary to run multiple experiments with different seeds or hyperparameters. This repository provides tools for running parallel experiments using tmux.

### Using generate_tmux_yaml.py

The `generate_tmux_yaml.py` script generates a YAML configuration for running multiple experiments in parallel using tmux:

```bash
python generate_tmux_yaml.py --num-seeds 4 --env-names "Reacher-v2;HalfCheetah-v2;Walker2d-v2;Hopper-v2"
```

This generates a YAML file (`run_all.yaml`) that can be used with tmuxp to create a tmux session with multiple panes, each running a different experiment.

```mermaid
flowchart TD
    A["generate_tmux_yaml.py"] -- "generates" --> B["run_all.yaml"]
    B -- "executed by" --> C["tmuxp"]
    C -- "creates" --> D["tmux session"]
    
    D -- "pane 1" --> E1["Experiment 1 (seed 0, env 1)"]
    D -- "pane 2" --> E2["Experiment 2 (seed 0, env 2)"]
    D -- "pane n" --> E3["Experiment n (seed m, env p)"]
    
    subgraph "Command-line Arguments"
        F1["--num-seeds"]
        F2["--env-names"]
    end
    
    F1 --> A
    F2 --> A
```

Sources: [generate_tmux_yaml.py:1-37](), [run_all.yaml:1-193]()

### Workflow for Parallel Experiments

1. Generate the YAML configuration:
   ```bash
   python generate_tmux_yaml.py --num-seeds <NUM_SEEDS> --env-names <ENV_NAMES>
   ```

2. Install tmuxp if not already installed:
   ```bash
   pip install tmuxp
   ```

3. Start the tmux session:
   ```bash
   tmuxp load run_all.yaml
   ```

This will create a tmux session with multiple panes, each running a different experiment with a different seed and/or environment.

Sources: [generate_tmux_yaml.py:1-37](), [run_all.yaml:1-193]()

## Reproducibility Considerations

Reinforcement learning experiments are often sensitive to initialization and can be difficult to reproduce. To ensure reproducibility:

1. Always set a specific seed with `--seed <SEED>`
2. For deterministic GPU operations, use `--cuda-deterministic` (note: this may slow down training)
3. Run multiple seeds to establish statistical significance
4. Use the exact hyperparameters recommended in the README for each environment/algorithm combination

The repository follows these best practices to maintain reproducibility across experiments.

Sources: [README.md:67-69](), [a2c_ppo_acktr/arguments.py:69-74]()

## Environment Types Support

The framework supports various environment types:

1. Atari Learning Environment (e.g., `PongNoFrameskip-v4`)
2. MuJoCo physics simulation (e.g., `Reacher-v2`, `HalfCheetah-v2`)
3. PyBullet (alternative to MuJoCo)
4. DeepMind Control Suite via dm_control2gym

To use DeepMind Control Suite environments, use the format:
```bash
python main.py --env-name dm.<domain_name>.<task_name> --algo ppo [other options]
```

Sources: [README.md:30-40]()

## Next Steps

After running your experiments and training models, you may want to:

1. Evaluate the trained models using the `enjoy.py` script (see [Evaluation and Visualization](#8))
2. Visualize training results using the `visualize.ipynb` notebook
3. Compare performance across different algorithms and environments

Each of these is covered in other sections of this documentation.

---

