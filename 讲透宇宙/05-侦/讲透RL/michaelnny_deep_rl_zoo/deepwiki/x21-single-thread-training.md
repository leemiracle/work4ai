<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Single-Thread Training · fetched 2026-12-07 -->

# Single-Thread Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/main_loop.py](deep_rl_zoo/main_loop.py)

</details>



## Purpose and Scope

This page documents the single-thread training mode implemented in `run_single_thread_training_iterations`, which provides sequential, synchronous training for reinforcement learning agents. In this mode, a single agent interacts with a single environment instance in one process, performing environment steps and network updates in sequence.

This training mode is used by simpler algorithms that do not require distributed data collection, including DQN variants (DQN, Double DQN, Prioritized DQN), distributional Q-learning methods (C51, QR-DQN, IQN), recurrent value-based methods (DRQN), and basic policy gradient algorithms (REINFORCE, Actor-Critic, A2C). For algorithms requiring parallel actor processes with a centralized learner, see [Parallel Training](#2.3.2).

**Sources:** [deep_rl_zoo/main_loop.py:129-230]()

---

## Overview

Single-thread training follows a straightforward iteration structure where the system alternates between training phases and optional evaluation phases. Each iteration consists of:

1. Running the training agent for a fixed number of environment steps
2. Saving a checkpoint of the trained model
3. Optionally running a separate evaluation agent to measure performance

This architecture is simpler than distributed training but sufficient for many RL algorithms, particularly value-based methods that use experience replay buffers and do not require high-throughput parallel data collection.

**Sources:** [deep_rl_zoo/main_loop.py:129-230]()

---

## Training Iteration Structure

The function `run_single_thread_training_iterations` orchestrates the entire training process. It accepts two agent instances (one for training, one for evaluation) and two environment instances, allowing the training and evaluation environments to have different configurations (e.g., different exploration strategies or reward structures).

```mermaid
graph TB
    Start["Start Training"]
    Init["Initialize Resources:<br/>- CsvWriter<br/>- Training trackers<br/>- Evaluation trackers"]
    
    IterLoop["For iteration = 1 to num_iterations"]
    
    TrainPhase["Run Training Phase:<br/>run_env_steps(num_train_steps,<br/>train_agent, train_env, train_trackers)"]
    
    Checkpoint["Create Checkpoint:<br/>checkpoint.set_iteration(iteration)<br/>checkpoint.save()"]
    
    CheckEval{"Should run<br/>evaluation?"}
    
    EvalPhase["Run Evaluation Phase:<br/>run_env_steps(num_eval_steps,<br/>eval_agent, eval_env, eval_trackers)"]
    
    LogStats["Log Statistics:<br/>- Training metrics<br/>- Evaluation metrics (if applicable)<br/>- Write to CSV file"]
    
    NextIter["Next Iteration"]
    
    End["Close CSV Writer<br/>End Training"]
    
    Start --> Init
    Init --> IterLoop
    IterLoop --> TrainPhase
    TrainPhase --> Checkpoint
    Checkpoint --> CheckEval
    CheckEval -->|"num_eval_steps > 0"| EvalPhase
    CheckEval -->|"num_eval_steps = 0"| LogStats
    EvalPhase --> LogStats
    LogStats --> NextIter
    NextIter --> IterLoop
    IterLoop -->|"All iterations<br/>completed"| End
```

**Diagram: Single-Thread Training Iteration Flow**

The function signature and key parameters are:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `num_iterations` | `int` | Total number of training iterations to run |
| `num_train_steps` | `int` | Number of environment steps per training iteration |
| `num_eval_steps` | `int` | Number of environment steps per evaluation iteration |
| `train_agent` | `types_lib.Agent` | Agent instance used for training |
| `train_env` | `gym.Env` | Environment instance for training |
| `eval_agent` | `types_lib.Agent` | Agent instance used for evaluation (typically greedy policy) |
| `eval_env` | `gym.Env` | Environment instance for evaluation |
| `checkpoint` | `PyTorchCheckpoint` | Checkpoint manager for saving model weights |
| `csv_file` | `str` | Path to CSV file for logging statistics |
| `use_tensorboard` | `bool` | Whether to enable TensorBoard logging |
| `tag` | `str` | Optional tag for organizing TensorBoard runs |
| `debug_screenshots_interval` | `int` | Frequency for capturing environment screenshots (0 = disabled) |

**Sources:** [deep_rl_zoo/main_loop.py:129-165](), [deep_rl_zoo/main_loop.py:167-229]()

---

## Agent-Environment Interaction Loop

The core of the training system is the `run_env_loop` function, which implements the fundamental agent-environment interaction cycle. This generator function yields tuples of `(env, timestep, agent, action)` at each step, allowing external systems (like trackers) to observe the interaction.

```mermaid
graph TB
    Start["run_env_loop(agent, env)"]
    
    EpisodeReset["Episode Start:<br/>agent.reset()<br/>observation = env.reset()"]
    
    BuildTimestep["Build TimeStep:<br/>timestep_t = TimeStep(<br/>  observation=observation,<br/>  reward=reward,<br/>  done=done or loss_life,<br/>  first=first_step,<br/>  info=info)"]
    
    AgentStep["Agent Step:<br/>a_t = agent.step(timestep_t)"]
    
    Yield1["Yield (env, timestep_t, agent, a_t)"]
    
    EnvStep["Environment Step:<br/>observation, reward, done, info =<br/>env.step(a_t)"]
    
    CheckLossLife["Check Atari<br/>loss_life flag"]
    
    CheckDone{"Episode<br/>done?"}
    
    FinalTimestep["Build Final TimeStep:<br/>timestep_t = TimeStep(<br/>  observation=observation,<br/>  reward=reward,<br/>  done=True,<br/>  first=False,<br/>  info=info)"]
    
    FinalStep["Final Agent Step:<br/>agent.step(timestep_t)"]
    
    Yield2["Yield (env, timestep_t, agent, None)"]
    
    NextEpisode["Next Episode"]
    
    Start --> EpisodeReset
    EpisodeReset --> BuildTimestep
    BuildTimestep --> AgentStep
    AgentStep --> Yield1
    Yield1 --> EnvStep
    EnvStep --> CheckLossLife
    CheckLossLife --> CheckDone
    CheckDone -->|"done = False"| BuildTimestep
    CheckDone -->|"done = True"| FinalTimestep
    FinalTimestep --> FinalStep
    FinalStep --> Yield2
    Yield2 --> NextEpisode
    NextEpisode --> EpisodeReset
```

**Diagram: Agent-Environment Interaction Loop (run_env_loop)**

### TimeStep Structure

The interaction loop uses a `TimeStep` data structure to encapsulate all information about a single environment transition:

| Field | Type | Description |
|-------|------|-------------|
| `observation` | Array | Current environment observation/state |
| `reward` | `float` | Reward received from previous action |
| `done` | `bool` | Episode termination flag (includes loss of life in Atari) |
| `first` | `bool` | Whether this is the first step of an episode |
| `info` | `dict` | Additional metadata from environment |

### Handling Atari Life Loss

For Atari environments, the loop implements special handling for life loss events. When `info['loss_life']` is `True`, the `done` flag in the `TimeStep` is set to `True`, treating life loss as a "soft terminal" state. This allows agents to treat life loss as episode boundaries without actually resetting the environment, which is important for proper credit assignment in games with multiple lives.

**Sources:** [deep_rl_zoo/main_loop.py:43-108]()

---

## Running Environment Steps

The `run_env_steps` function wraps the `run_env_loop` generator to execute a fixed number of environment steps and collect statistics. It uses `itertools.islice` to limit the generator to exactly `num_steps` yields, then passes the sequence to the tracker system for statistics generation.

```mermaid
graph LR
    Input["run_env_steps(num_steps,<br/>agent, env, trackers)"]
    
    CreateSeq["seq = run_env_loop(agent, env)"]
    
    Truncate["seq_truncated =<br/>itertools.islice(seq, num_steps)"]
    
    Generate["stats = trackers_lib.generate_statistics(<br/>trackers, seq_truncated)"]
    
    Return["Return statistics dict"]
    
    Input --> CreateSeq
    CreateSeq --> Truncate
    Truncate --> Generate
    Generate --> Return
```

**Diagram: Environment Steps Execution with Statistics Collection**

This abstraction allows the same code to be used for both training steps and evaluation steps, with different agents, environments, and tracker configurations.

**Sources:** [deep_rl_zoo/main_loop.py:110-127]()

---

## Training and Evaluation Phases

Single-thread training separates training and evaluation into distinct phases within each iteration. The separation allows:

1. **Different agent configurations**: The training agent typically uses an exploratory policy (e.g., ε-greedy with ε=0.01), while the evaluation agent uses a greedy policy (ε=0)
2. **Different environment configurations**: Evaluation may use different reward clipping, frame skipping, or other preprocessing
3. **Independent statistics tracking**: Training and evaluation metrics are logged separately to TensorBoard and CSV files

### Training Phase

During the training phase, the training agent interacts with the training environment for `num_train_steps` steps. The agent performs both environment interaction and learning updates:

- For value-based methods: stores transitions in replay buffer, samples batches, performs Q-learning updates
- For policy gradient methods: collects trajectories, computes advantages, performs policy optimization

Training statistics tracked include:
- Mean episode return
- Number of episodes completed
- Step rate (steps per second)
- Training duration

### Evaluation Phase

The evaluation phase is optional (only runs if `num_eval_steps > 0`). It uses a separate agent instance that typically:
- Shares the same network weights as the training agent (synchronized before evaluation)
- Uses a greedy policy without exploration
- Does not perform learning updates or modify replay buffers

This provides an unbiased estimate of the agent's current performance without the confounding effects of exploration.

**Sources:** [deep_rl_zoo/main_loop.py:187-224]()

---

## Statistics Tracking and Logging

The system uses two parallel logging mechanisms:

### Tracker System

Trackers observe the sequence of `(env, timestep, agent, action)` tuples yielded by `run_env_loop` and compute statistics. The function `make_default_trackers` creates a standard set of trackers:

- `EpisodeTracker`: Tracks episode returns, lengths, and counts
- `StepRateTracker`: Measures environment steps per second
- `AgentStatisticsTracker`: Records agent-specific metrics (losses, learning rates, etc.)

Trackers can optionally write to TensorBoard using a log prefix constructed by `get_tb_log_prefix`:

```
{env_id}-{agent_name}-{tag}-{suffix}
```

For example: `Pong-NoFrameskip-v4-DQN-train` or `CartPole-v1-A2C-eval`

### CSV Logging

A `CsvWriter` instance logs structured data to a CSV file for each iteration. The logged fields include:

**Training Metrics:**
- `iteration`: Current iteration number
- `train_step`: Total training steps (iteration * num_train_steps)
- `train_episode_return`: Mean return over episodes in this iteration
- `train_num_episodes`: Number of episodes completed
- `train_step_rate`: Steps per second
- `train_duration`: Wall-clock time in seconds

**Evaluation Metrics (if evaluation is enabled):**
- `eval_step`: Total evaluation steps
- `eval_episode_return`: Mean return during evaluation
- `eval_num_episodes`: Number of evaluation episodes
- `eval_step_rate`: Evaluation steps per second
- `eval_duration`: Evaluation wall-clock time

**Sources:** [deep_rl_zoo/main_loop.py:168-228](), [deep_rl_zoo/main_loop.py:652-659]()

---

## Checkpointing

After each training iteration (and before evaluation), the system creates a checkpoint using the `PyTorchCheckpoint` object. The checkpoint process:

1. `checkpoint.set_iteration(iteration)` updates the iteration counter
2. `checkpoint.save()` saves the current state, which may include:
   - Network parameters (policy network, Q-network, target network)
   - Optimizer state
   - Replay buffer state (for some implementations)
   - Training metadata

The checkpoint system automatically manages checkpoint files, typically keeping only the most recent checkpoints to save disk space. The saved checkpoint path is logged when successful.

**Sources:** [deep_rl_zoo/main_loop.py:193-197]()

---

## Data Flow Through Single-Thread Training

The following diagram maps the complete data flow from function calls through code entities to outputs:

```mermaid
graph TB
    subgraph "Entry Point"
        RunScript["run_atari.py / run_classic.py<br/>main() function"]
    end
    
    subgraph "Initialization"
        CreateEnv["gym_env.create_*_environment()"]
        CreateAgent["Agent class instantiation<br/>(DQN, A2C, etc.)"]
        CreateCheckpoint["PyTorchCheckpoint()"]
        CreateWriter["CsvWriter(csv_file)"]
    end
    
    subgraph "Training Orchestration"
        MainFunc["run_single_thread_training_iterations()"]
        
        IterLoop["for iteration in range(1, num_iterations + 1)"]
    end
    
    subgraph "Training Phase"
        TrainCall["run_env_steps(num_train_steps,<br/>train_agent, train_env, train_trackers)"]
        
        EnvLoop["run_env_loop(agent, env)"]
        
        AgentReset["agent.reset()"]
        EnvReset["env.reset()"]
        BuildTS["TimeStep construction"]
        AgentStep["agent.step(timestep)"]
        EnvStep["env.step(action)"]
        
        Trackers["trackers_lib.generate_statistics()"]
    end
    
    subgraph "Checkpoint Phase"
        SetIter["checkpoint.set_iteration(iteration)"]
        SaveCkpt["checkpoint.save()"]
    end
    
    subgraph "Evaluation Phase"
        EvalCall["run_env_steps(num_eval_steps,<br/>eval_agent, eval_env, eval_trackers)"]
        
        EvalLoop["run_env_loop(eval_agent, eval_env)"]
    end
    
    subgraph "Logging Phase"
        BuildLog["Build log_output list with<br/>iteration, steps, returns, etc."]
        LogInfo["logging.info(log_output_str)"]
        WriteCSV["writer.write(OrderedDict)"]
    end
    
    subgraph "Outputs"
        TensorBoard["TensorBoard logs<br/>via trackers"]
        CSVFile["CSV file<br/>training_logs.csv"]
        CheckpointFile["Checkpoint files<br/>.pt or .ckpt"]
    end
    
    RunScript --> CreateEnv
    RunScript --> CreateAgent
    RunScript --> CreateCheckpoint
    RunScript --> CreateWriter
    
    CreateEnv --> MainFunc
    CreateAgent --> MainFunc
    CreateCheckpoint --> MainFunc
    CreateWriter --> MainFunc
    
    MainFunc --> IterLoop
    
    IterLoop --> TrainCall
    TrainCall --> EnvLoop
    EnvLoop --> AgentReset
    EnvLoop --> EnvReset
    EnvLoop --> BuildTS
    EnvLoop --> AgentStep
    EnvLoop --> EnvStep
    AgentStep --> EnvStep
    EnvLoop --> Trackers
    Trackers --> TensorBoard
    
    TrainCall --> SetIter
    SetIter --> SaveCkpt
    SaveCkpt --> CheckpointFile
    
    SaveCkpt --> EvalCall
    EvalCall --> EvalLoop
    
    EvalLoop --> BuildLog
    BuildLog --> LogInfo
    BuildLog --> WriteCSV
    WriteCSV --> CSVFile
    
    BuildLog --> IterLoop
```

**Diagram: Complete Data Flow Through Single-Thread Training System**

**Sources:** [deep_rl_zoo/main_loop.py:129-230](), [deep_rl_zoo/main_loop.py:43-127]()

---

## Algorithms Using Single-Thread Training

The following table lists RL algorithms implemented in Deep RL Zoo that use single-thread training:

| Algorithm | Category | Key Features | Typical Use Case |
|-----------|----------|--------------|------------------|
| **DQN** | Value-based | Q-learning, target network, uniform replay | Basic Atari/Classic Control |
| **Double DQN** | Value-based | Double Q-learning to reduce overestimation | Atari games with high action values |
| **Prioritized DQN** | Value-based | Prioritized experience replay | Environments with sparse rewards |
| **DRQN** | Value-based | LSTM for partial observability | Partially observable Atari |
| **C51 DQN** | Distributional | Categorical distribution over returns | Tasks requiring return distribution modeling |
| **QR-DQN** | Distributional | Quantile regression | Distributional RL with fixed quantiles |
| **IQN** | Distributional | Implicit quantile networks | Continuous quantile sampling |
| **REINFORCE** | Policy gradient | Monte Carlo policy gradient | Simple policy gradient baseline |
| **Actor-Critic** | Policy gradient | Policy gradient with value baseline | Classic control tasks |
| **A2C** | Policy gradient | Advantage actor-critic with N-step returns | Synchronous policy optimization |

Advanced algorithms that use distributed actor-learner architecture (PPO, IMPALA, R2D2, NGU, Agent57) are documented in [Parallel Training](#2.3.2).

**Sources:** [deep_rl_zoo/main_loop.py:129-145]()

---

## Function Reference

### Core Functions

**`run_single_thread_training_iterations`**
- Location: [deep_rl_zoo/main_loop.py:129-230]()
- Purpose: Main training orchestration for single-thread mode
- Key responsibilities:
  - Initialize logging and tracking systems
  - Execute training iterations
  - Manage checkpointing
  - Coordinate training and evaluation phases

**`run_env_loop`**
- Location: [deep_rl_zoo/main_loop.py:43-108]()
- Purpose: Generator that yields agent-environment interaction tuples
- Key responsibilities:
  - Handle episode resets
  - Construct `TimeStep` objects
  - Manage agent stepping and environment stepping
  - Handle Atari life loss as soft terminals
  - Yield final timestep with reward at episode end

**`run_env_steps`**
- Location: [deep_rl_zoo/main_loop.py:110-127]()
- Purpose: Execute a fixed number of environment steps and collect statistics
- Key responsibilities:
  - Wrap `run_env_loop` with step limit
  - Generate statistics via tracker system
  - Return statistics dictionary

**`get_tb_log_prefix`**
- Location: [deep_rl_zoo/main_loop.py:652-659]()
- Purpose: Construct TensorBoard log directory prefix
- Format: `{env_id}-{agent_name}-{tag}-{suffix}`

**Sources:** [deep_rl_zoo/main_loop.py:43-230](), [deep_rl_zoo/main_loop.py:652-659]()

---

