<!-- source: DeepWiki mcp.deepwiki.com · repo sfujim/TD3 · page 3 Training and Experimentation · fetched 2026-11-13 -->

# Training and Experimentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [run_experiments.sh](run_experiments.sh)

</details>



This document covers the training infrastructure, experiment management, and data collection systems that enable reproducible reinforcement learning research in the TD3 repository. It explains how training runs are orchestrated, how policies are evaluated, and how experimental results are systematically collected and stored.

For detailed implementation of the core training loop, see [Training Pipeline](#3.1). For automated experiment orchestration across multiple environments and seeds, see [Experiment Management](#3.2). For information about result storage formats and data organization, see [Results and Data Format](#3.3).

## System Architecture Overview

The training and experimentation system consists of three main components that work together to enable systematic reinforcement learning research:

### Training System Architecture

```mermaid
graph TB
    subgraph "Command Line Interface"
        CLI["main.py CLI"] --> ARGS["argparse.ArgumentParser"]
        ARGS --> CONFIG["args namespace"]
    end
    
    subgraph "Policy Selection System"
        CONFIG --> POLICY_SELECT["Policy Selection Logic"]
        POLICY_SELECT --> TD3_INIT["TD3.TD3(**kwargs)"]
        POLICY_SELECT --> DDPG_INIT["DDPG.DDPG(**kwargs)"]
        POLICY_SELECT --> OURDDPG_INIT["OurDDPG.DDPG(**kwargs)"]
    end
    
    subgraph "Training Infrastructure"
        ENV_SETUP["gym.make(args.env)"] --> REPLAY["utils.ReplayBuffer"]
        REPLAY --> TRAINING_LOOP["Training Loop (t=0 to max_timesteps)"]
        TD3_INIT --> TRAINING_LOOP
        DDPG_INIT --> TRAINING_LOOP
        OURDDPG_INIT --> TRAINING_LOOP
    end
    
    subgraph "Evaluation System"
        TRAINING_LOOP --> EVAL_CHECK["(t + 1) % args.eval_freq == 0"]
        EVAL_CHECK --> EVAL_POLICY["eval_policy()"]
        EVAL_POLICY --> RESULTS_SAVE["np.save('./results/{file_name}')"]
    end
```

Sources: [main.py:35-153]()

### Core Training Components

The training system is built around several key components that handle different aspects of the reinforcement learning process:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `main.py` | [main.py:35-153]() | Main training orchestration and command-line interface |
| `eval_policy()` | [main.py:13-32]() | Policy evaluation with fixed seed environments |
| `ReplayBuffer` | [utils.py]() via [main.py:102]() | Experience storage for off-policy learning |
| Policy classes | [TD3.py](), [DDPG.py](), [OurDDPG.py]() | Algorithm implementations |
| `run_experiments.sh` | [run_experiments.sh:1-49]() | Automated experiment orchestration |

## Training Loop Implementation

The core training process follows a structured loop that balances exploration, learning, and evaluation:

### Training Loop Flow

```mermaid
flowchart TD
    START["Training Start"] --> INIT_EVAL["evaluations = [eval_policy()]"]
    INIT_EVAL --> RESET_ENV["state, done = env.reset(), False"]
    RESET_ENV --> TIMESTEP_LOOP["for t in range(max_timesteps)"]
    
    TIMESTEP_LOOP --> ACTION_SELECT{"t < start_timesteps?"}
    ACTION_SELECT -->|"Yes"| RANDOM_ACTION["action = env.action_space.sample()"]
    ACTION_SELECT -->|"No"| POLICY_ACTION["action = policy.select_action() + noise"]
    
    RANDOM_ACTION --> ENV_STEP["next_state, reward, done = env.step(action)"]
    POLICY_ACTION --> ENV_STEP
    
    ENV_STEP --> BUFFER_ADD["replay_buffer.add(state, action, next_state, reward, done_bool)"]
    BUFFER_ADD --> TRAIN_CHECK{"t >= start_timesteps?"}
    
    TRAIN_CHECK -->|"Yes"| POLICY_TRAIN["policy.train(replay_buffer, batch_size)"]
    TRAIN_CHECK -->|"No"| EPISODE_CHECK
    POLICY_TRAIN --> EPISODE_CHECK
    
    EPISODE_CHECK{"done?"} -->|"Yes"| EPISODE_RESET["Reset episode variables"]
    EPISODE_CHECK -->|"No"| EVAL_CHECK
    EPISODE_RESET --> EVAL_CHECK
    
    EVAL_CHECK{"(t + 1) % eval_freq == 0?"} -->|"Yes"| EVAL_RUN["eval_policy()"]
    EVAL_CHECK -->|"No"| CONTINUE_CHECK
    
    EVAL_RUN --> SAVE_RESULTS["np.save(f'./results/{file_name}', evaluations)"]
    SAVE_RESULTS --> MODEL_SAVE_CHECK{"save_model?"}
    MODEL_SAVE_CHECK -->|"Yes"| SAVE_MODEL["policy.save(f'./models/{file_name}')"]
    MODEL_SAVE_CHECK -->|"No"| CONTINUE_CHECK
    SAVE_MODEL --> CONTINUE_CHECK
    
    CONTINUE_CHECK{"t < max_timesteps?"} -->|"Yes"| TIMESTEP_LOOP
    CONTINUE_CHECK -->|"No"| END["Training Complete"]
```

Sources: [main.py:107-153]()

## Command-Line Interface

The system provides extensive configuration options through command-line arguments, enabling flexible experimentation:

### Key Configuration Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--policy` | "TD3" | Algorithm selection (TD3, DDPG, OurDDPG) |
| `--env` | "HalfCheetah-v2" | OpenAI Gym environment name |
| `--seed` | 0 | Random seed for reproducibility |
| `--start_timesteps` | 25000 | Initial random exploration period |
| `--eval_freq` | 5000 | Evaluation interval in timesteps |
| `--max_timesteps` | 1000000 | Total training duration |
| `--batch_size` | 256 | Training batch size |
| `--save_model` | False | Enable model checkpointing |

Sources: [main.py:37-52]()

The command-line interface supports both individual training runs and integration with automated experiment scripts. Environment-specific parameters are automatically configured based on the selected environment type.

## Policy Evaluation System

The evaluation system provides standardized performance measurement across all algorithms and environments:

### Evaluation Process

```mermaid
graph TD
    EVAL_START["eval_policy() called"] --> EVAL_ENV["eval_env = gym.make(env_name)"]
    EVAL_ENV --> SEED_SET["eval_env.seed(seed + 100)"]
    SEED_SET --> INIT_VARS["avg_reward = 0, episode_count = 0"]
    
    INIT_VARS --> EPISODE_LOOP["for _ in range(eval_episodes=10)"]
    EPISODE_LOOP --> EPISODE_RESET["state, done = eval_env.reset(), False"]
    EPISODE_RESET --> STEP_LOOP["while not done"]
    
    STEP_LOOP --> SELECT_ACTION["action = policy.select_action(state)"]
    SELECT_ACTION --> ENV_STEP["state, reward, done = eval_env.step(action)"]
    ENV_STEP --> REWARD_ACCUM["avg_reward += reward"]
    REWARD_ACCUM --> STEP_LOOP
    
    STEP_LOOP --> EPISODE_COMPLETE["Episode Complete"]
    EPISODE_COMPLETE --> MORE_EPISODES{"More episodes?"}
    MORE_EPISODES -->|"Yes"| EPISODE_LOOP
    MORE_EPISODES -->|"No"| CALC_AVG["avg_reward /= eval_episodes"]
    
    CALC_AVG --> PRINT_RESULT["Print evaluation result"]
    PRINT_RESULT --> RETURN_REWARD["return avg_reward"]
```

Sources: [main.py:13-32]()

The evaluation system ensures consistent performance measurement by:
- Using a fixed seed offset (`seed + 100`) for deterministic evaluation environments
- Running exactly 10 episodes per evaluation
- Using pure exploitation (no exploration noise) during evaluation
- Averaging rewards across all evaluation episodes

## Experiment Orchestration

The automated experiment system runs comprehensive evaluations across multiple environments and random seeds:

### Experiment Structure

```mermaid
graph TB
    SCRIPT_START["run_experiments.sh execution"] --> SEED_LOOP["for i in 0 to 9"]
    
    SEED_LOOP --> CONTINUOUS_ENVS["Continuous Control Environments"]
    CONTINUOUS_ENVS --> HALFCHEETAH["HalfCheetah-v3 (seed=$i)"]
    CONTINUOUS_ENVS --> HOPPER["Hopper-v3 (seed=$i)"]
    CONTINUOUS_ENVS --> WALKER["Walker2d-v3 (seed=$i)"]
    CONTINUOUS_ENVS --> ANT["Ant-v3 (seed=$i)"]
    CONTINUOUS_ENVS --> HUMANOID["Humanoid-v3 (seed=$i)"]
    
    SEED_LOOP --> CLASSIC_ENVS["Classic Control Environments"]
    CLASSIC_ENVS --> INV_PENDULUM["InvertedPendulum-v2 (seed=$i, start_timesteps=1000)"]
    CLASSIC_ENVS --> INV_DOUBLE["InvertedDoublePendulum-v2 (seed=$i, start_timesteps=1000)"]
    CLASSIC_ENVS --> REACHER["Reacher-v2 (seed=$i, start_timesteps=1000)"]
    
    HALFCHEETAH --> RESULTS_SAVE["Results saved to ./results/"]
    HOPPER --> RESULTS_SAVE
    WALKER --> RESULTS_SAVE
    ANT --> RESULTS_SAVE
    HUMANOID --> RESULTS_SAVE
    INV_PENDULUM --> RESULTS_SAVE
    INV_DOUBLE --> RESULTS_SAVE
    REACHER --> RESULTS_SAVE
```

Sources: [run_experiments.sh:5-49]()

The orchestration script generates 80 total experiments (8 environments × 10 seeds) and automatically handles environment-specific parameter adjustments, such as reduced `start_timesteps` for simpler control tasks.

## Data Collection and Storage

The system implements systematic data collection for scientific analysis and reproducibility:

### Results Storage Pattern

Training results are automatically saved at regular intervals following a structured naming convention:

- **File naming**: `{policy}_{environment}_{seed}.npy` (e.g., `TD3_HalfCheetah-v3_0.npy`)
- **Storage location**: `./results/` directory
- **Data format**: NumPy arrays containing evaluation scores
- **Update frequency**: Every `eval_freq` timesteps (default: 5000)

The evaluation data structure contains exactly 201 data points per experiment (initial evaluation plus 200 evaluations at 5000-timestep intervals over 1 million timesteps), enabling standardized performance analysis across different algorithms and environments.

Sources: [main.py:149-152](), [main.py:55](), [main.py:105]()

---

