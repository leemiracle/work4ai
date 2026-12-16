<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · page 6 Training and Evaluation · fetched 2026-12-07 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deep_rl_zoo/agent57/eval_agent.py](deep_rl_zoo/agent57/eval_agent.py)
- [deep_rl_zoo/c51_dqn/eval_agent.py](deep_rl_zoo/c51_dqn/eval_agent.py)
- [deep_rl_zoo/double_dqn/eval_agent.py](deep_rl_zoo/double_dqn/eval_agent.py)
- [deep_rl_zoo/main_loop.py](deep_rl_zoo/main_loop.py)

</details>



This document describes the training and evaluation infrastructure in Deep RL Zoo, including how to train agents on different environments, run evaluation with trained models, and monitor training progress. The system supports both single-threaded sequential training and distributed actor-learner parallel training architectures.

For detailed information about specific topics, see:
- [Training Workflows](#6.1) - command-line usage and configuration
- [Evaluation and Testing](#6.2) - loading checkpoints and measuring performance
- [Hyperparameter Configuration](#6.3) - tuning algorithm parameters
- [Checkpointing and Model Management](#6.4) - saving and restoring models

For information about the underlying training loop implementation, see [Training Loop System](#2.3).

---

## System Overview

The training and evaluation system consists of three main execution modes:

1. **Single-thread training** - Sequential environment interaction and learning for simpler algorithms
2. **Parallel training** - Distributed actor-learner architecture with multiple data collection processes
3. **Evaluation** - Testing trained agents from checkpoints with greedy policies

The system is organized around iterations, where each iteration consists of a fixed number of environment steps followed by checkpointing and optional evaluation.

**Training Flow Diagram**

```mermaid
graph TD
    Entry["Entry Point Scripts<br/>run_classic.py, run_atari.py,<br/>run_continuous.py"]
    ConfigEnv["Environment Configuration<br/>create_atari_environment()<br/>create_classic_environment()"]
    ConfigAgent["Agent Instantiation<br/>Agent() or Actor()+Learner()"]
    ModeChoice{"Training Mode?"}
    
    SingleThread["run_single_thread_training_iterations()"]
    ParallelThread["run_parallel_training_iterations()"]
    
    TrainLoop["Training Iteration Loop<br/>for iteration in range(num_iterations)"]
    RunSteps["run_env_steps()<br/>Execute num_train_steps"]
    
    Checkpoint["PyTorchCheckpoint.save()<br/>Save model state"]
    EvalCheck{"num_eval_steps > 0?"}
    RunEval["run_env_steps() with eval_agent<br/>Measure performance"]
    
    Metrics["Trackers & Logging<br/>TensorBoard, CSV"]
    NextIter["Next Iteration"]
    
    Entry --> ConfigEnv
    ConfigEnv --> ConfigAgent
    ConfigAgent --> ModeChoice
    
    ModeChoice -->|"Single-threaded<br/>DQN, A2C, etc."| SingleThread
    ModeChoice -->|"Distributed<br/>PPO, R2D2, etc."| ParallelThread
    
    SingleThread --> TrainLoop
    ParallelThread --> TrainLoop
    
    TrainLoop --> RunSteps
    RunSteps --> Checkpoint
    Checkpoint --> EvalCheck
    
    EvalCheck -->|Yes| RunEval
    EvalCheck -->|No| Metrics
    RunEval --> Metrics
    
    Metrics --> NextIter
    NextIter --> TrainLoop
```

**Sources:** [README.md:113-231](), [deep_rl_zoo/main_loop.py:129-230](), [deep_rl_zoo/main_loop.py:232-349]()

---

## Training Entry Points

Each algorithm provides entry point scripts for different environment types:

| Script | Purpose | Environment Type | Example Command |
|--------|---------|------------------|-----------------|
| `run_classic.py` | Train on classic control tasks | CartPole, LunarLander, MountainCar | `python3 -m deep_rl_zoo.dqn.run_classic` |
| `run_atari.py` | Train on Atari games | Pong, Breakout, MontezumaRevenge | `python3 -m deep_rl_zoo.ppo.run_atari` |
| `run_continuous.py` | Train on continuous control | Robotic manipulation tasks | `python3 -m deep_rl_zoo.ppo.run_continuous` |

Each entry point script follows a common pattern:

1. Parse command-line flags
2. Set random seeds for reproducibility
3. Create training and evaluation environments with appropriate wrappers
4. Instantiate agent(s) with neural networks
5. Create checkpoint manager and statistics trackers
6. Invoke the appropriate training loop function

**Sources:** [README.md:119-167]()

---

## Single-Thread Training Architecture

The `run_single_thread_training_iterations` function orchestrates sequential training where a single agent alternates between environment interaction and learning updates.

```mermaid
graph TB
    subgraph "main_loop.run_single_thread_training_iterations()"
        Init["Initialize<br/>- CsvWriter for logs<br/>- Trackers (episode, step rate)<br/>- TensorBoard prefix"]
        
        IterLoop["For iteration = 1 to num_iterations"]
        
        TrainPhase["Training Phase<br/>run_env_steps(num_train_steps,<br/>train_agent, train_env, train_trackers)"]
        
        EnvLoop["run_env_loop(agent, env)"]
        
        AgentStep["agent.step(timestep_t)<br/>- Forward pass<br/>- Action selection<br/>- Store transition<br/>- Perform learning update"]
        
        EnvStep["env.step(action)<br/>Return observation, reward, done"]
        
        Stats["Collect Statistics<br/>- mean_episode_return<br/>- num_episodes<br/>- step_rate"]
        
        SaveCkpt["checkpoint.save()<br/>Save iteration state"]
        
        EvalCheck{"should_run_evaluator?"}
        
        EvalPhase["Evaluation Phase<br/>run_env_steps(num_eval_steps,<br/>eval_agent, eval_env, eval_trackers)"]
        
        LogWrite["Write to CSV & TensorBoard<br/>- Training stats<br/>- Evaluation stats"]
        
        NextIter["iteration += 1"]
    end
    
    Init --> IterLoop
    IterLoop --> TrainPhase
    TrainPhase --> EnvLoop
    EnvLoop --> AgentStep
    AgentStep --> EnvStep
    EnvStep --> AgentStep
    EnvLoop --> Stats
    Stats --> SaveCkpt
    SaveCkpt --> EvalCheck
    
    EvalCheck -->|"Yes"| EvalPhase
    EvalCheck -->|"No"| LogWrite
    EvalPhase --> LogWrite
    
    LogWrite --> NextIter
    NextIter --> IterLoop
```

**Key Function Signature:**

```python
def run_single_thread_training_iterations(
    num_iterations: int,
    num_train_steps: int,
    num_eval_steps: int,
    train_agent: types_lib.Agent,
    train_env: gym.Env,
    eval_agent: types_lib.Agent,
    eval_env: gym.Env,
    checkpoint: PyTorchCheckpoint,
    csv_file: str,
    use_tensorboard: bool,
    tag: str = None,
    debug_screenshots_interval: int = 0,
) -> None
```

**Sources:** [deep_rl_zoo/main_loop.py:129-229]()

---

## Parallel Training Architecture

The `run_parallel_training_iterations` function implements distributed actor-learner training where multiple actor processes collect experience while a single learner process performs network updates.

**Parallel Training Components Diagram**

```mermaid
graph TB
    subgraph "Main Process"
        MainInit["Initialize<br/>- iteration_count (shared)<br/>- start_iteration_event<br/>- stop_event<br/>- data_queue, log_queue"]
        
        SpawnLearner["Spawn Learner Thread<br/>run_learner()"]
        SpawnLogger["Spawn Logger Thread<br/>run_logger()"]
        SpawnActors["Spawn Actor Processes<br/>run_actor() x num_actors"]
        
        Wait["Wait for all processes<br/>p.join()"]
    end
    
    subgraph "Learner Thread"
        LearnerLoop["For iteration = 1 to num_iterations"]
        
        SetEvent["start_iteration_event.set()<br/>Signal actors to start"]
        
        LearnerInner["run_learner_loop()<br/>- Pull from data_queue<br/>- learner.received_item_from_queue()<br/>- learner.step() for updates<br/>- Update shared network params"]
        
        WaitActors["Wait until all actors<br/>send PROCESS_DONE"]
        
        SaveCkpt["checkpoint.save()"]
        
        RunEval["Optional: run_env_steps()<br/>with eval_agent"]
        
        LogEval["log_queue.put(eval_stats)"]
    end
    
    subgraph "Actor Process i"
        ActorWait["Wait for start_iteration_event"]
        
        ActorRun["run_env_steps(num_train_steps)<br/>- Environment interaction<br/>- Send transitions to data_queue"]
        
        ActorDone["data_queue.put('PROCESS_DONE')"]
        
        ActorLog["log_queue.put(train_stats)"]
        
        ActorSync["Sync network params<br/>from shared_params_dict"]
    end
    
    subgraph "Logger Thread"
        LogLoop["While True"]
        LogPull["log_queue.get()"]
        LogWrite["CsvWriter.write()<br/>Write statistics to CSV"]
    end
    
    MainInit --> SpawnLearner
    MainInit --> SpawnLogger
    MainInit --> SpawnActors
    SpawnActors --> Wait
    
    LearnerLoop --> SetEvent
    SetEvent --> LearnerInner
    LearnerInner --> WaitActors
    WaitActors --> SaveCkpt
    SaveCkpt --> RunEval
    RunEval --> LogEval
    LogEval --> LearnerLoop
    
    ActorWait --> ActorRun
    ActorRun --> ActorDone
    ActorDone --> ActorLog
    ActorLog --> ActorSync
    ActorSync --> ActorWait
    
    LogLoop --> LogPull
    LogPull --> LogWrite
    LogWrite --> LogLoop
    
    SpawnLearner --> LearnerLoop
    SpawnLogger --> LogLoop
    SpawnActors --> ActorWait
```

**Key Components:**

- **Data Queue** (`multiprocessing.Queue`): Transfers transitions from actors to learner
- **Log Queue** (`multiprocessing.SimpleQueue`): Transfers statistics to logger thread
- **Iteration Count** (`multiprocessing.Value`): Shared counter updated by main process
- **Start Event** (`multiprocessing.Event`): Signals actors to begin training iteration
- **Stop Event** (`multiprocessing.Event`): Signals actors to terminate
- **Shared Parameters** (`manager.dict`): Contains latest network weights for actor synchronization

**Sources:** [deep_rl_zoo/main_loop.py:232-349](), [deep_rl_zoo/main_loop.py:351-430](), [deep_rl_zoo/main_loop.py:432-541](), [README.md:147-166]()

---

## Training Iteration Structure

Each training iteration follows this pattern:

| Phase | Single-Thread | Parallel Training |
|-------|---------------|-------------------|
| **Data Collection** | Agent runs `num_train_steps` environment steps | All actors run `num_train_steps` steps in parallel |
| **Learning** | Agent updates network during `agent.step()` | Learner performs updates in `run_learner_loop()` |
| **Checkpointing** | Save model state after iteration | Learner saves model state after all actors finish |
| **Evaluation** | Optional: run evaluation agent | Optional: learner runs evaluation agent |
| **Logging** | Write statistics to CSV and TensorBoard | Logger thread writes all statistics |

**Sources:** [deep_rl_zoo/main_loop.py:129-229](), [deep_rl_zoo/main_loop.py:432-541]()

---

## Evaluation System

Evaluation tests trained agents by loading checkpoints and running greedy policies. Each algorithm provides an `eval_agent.py` script that:

1. Parses evaluation configuration flags
2. Creates evaluation environment
3. Instantiates appropriate neural networks
4. Creates `PyTorchCheckpoint` instance with `restore_only=True`
5. Loads weights from checkpoint file
6. Creates greedy actor instance (e.g., `EpsilonGreedyActor`)
7. Calls `run_evaluation_iterations`

**Evaluation Flow Diagram**

```mermaid
graph TD
    Start["eval_agent.py script"]
    ParseFlags["Parse flags<br/>--load_checkpoint_file<br/>--num_iterations<br/>--num_eval_steps"]
    
    CreateEnv["Create eval environment<br/>create_atari_environment() or<br/>create_classic_environment()"]
    
    InstantiateNet["Instantiate network(s)<br/>DqnConvNet, ActorCriticConvNet, etc."]
    
    CreateCheckpoint["checkpoint = PyTorchCheckpoint(<br/>environment_name,<br/>agent_name,<br/>restore_only=True)"]
    
    RegisterPairs["checkpoint.register_pair()<br/>Register network(s)"]
    
    LoadWeights["checkpoint.restore(file_path)<br/>Load trained weights"]
    
    SetEval["network.eval()<br/>Set to evaluation mode"]
    
    CreateActor["Create greedy actor<br/>EpsilonGreedyActor,<br/>PolicyGreedyActor, etc."]
    
    RunEval["run_evaluation_iterations()<br/>Execute evaluation loop"]
    
    RecordVideo{"recording_video_dir?"}
    
    PlayRecord["play_and_record_video()<br/>Record agent gameplay"]
    
    End["Evaluation complete"]
    
    Start --> ParseFlags
    ParseFlags --> CreateEnv
    CreateEnv --> InstantiateNet
    InstantiateNet --> CreateCheckpoint
    CreateCheckpoint --> RegisterPairs
    RegisterPairs --> LoadWeights
    LoadWeights --> SetEval
    SetEval --> CreateActor
    CreateActor --> RunEval
    RunEval --> RecordVideo
    
    RecordVideo -->|"Yes"| PlayRecord
    RecordVideo -->|"No"| End
    PlayRecord --> End
```

**Common Evaluation Flags:**

| Flag | Purpose | Example Value |
|------|---------|---------------|
| `--load_checkpoint_file` | Path to checkpoint file | `./checkpoints/PPO_Breakout_0.ckpt` |
| `--num_iterations` | Number of evaluation runs | `1` |
| `--num_eval_steps` | Steps per iteration | `20000` |
| `--eval_exploration_epsilon` | Exploration rate for ε-greedy | `0.01` |
| `--recording_video_dir` | Directory for video recording | `recordings` |
| `--use_tensorboard` | Log to TensorBoard | `True` |

**Sources:** [deep_rl_zoo/agent57/eval_agent.py:64-141](), [deep_rl_zoo/double_dqn/eval_agent.py:57-123](), [deep_rl_zoo/c51_dqn/eval_agent.py:60-127](), [README.md:169-179]()

---

## Greedy Actors for Evaluation

The `greedy_actors.py` module provides specialized actor classes for evaluation that use greedy or near-greedy policies:

| Actor Class | Used By | Policy Behavior |
|-------------|---------|-----------------|
| `EpsilonGreedyActor` | DQN variants, C51, QR-DQN, IQN | ε-greedy with low ε (e.g., 0.01) |
| `RecurrentEpsilonGreedyActor` | DRQN, R2D2 | ε-greedy with LSTM state management |
| `PolicyGreedyActor` | PPO, A2C, IMPALA | Sample from policy (can use temperature) |
| `Agent57EpsilonGreedyActor` | Agent57 | ε-greedy with episodic memory and RND |
| `NguEpsilonGreedyActor` | NGU | ε-greedy with curiosity modules |

**Key Methods:**

- `reset()`: Initialize actor state at episode start
- `step(timestep)`: Select action given current timestep
- `statistics`: Return metrics (usually empty for greedy actors)

**Sources:** [deep_rl_zoo/greedy_actors.py](), [deep_rl_zoo/agent57/eval_agent.py:117-130]()

---

## Environment Step Loop

The `run_env_loop` function implements the core environment interaction cycle used by both training and evaluation:

```mermaid
graph TD
    Start["run_env_loop(agent, env)"]
    
    EpisodeStart["New Episode"]
    AgentReset["agent.reset()"]
    EnvReset["observation = env.reset()"]
    InitReward["reward = 0.0<br/>done = False<br/>first_step = True"]
    
    StepLoop["Step Loop"]
    
    CreateTimestep["timestep_t = TimeStep(<br/>observation, reward,<br/>done or loss_life,<br/>first, info)"]
    
    AgentStep["a_t = agent.step(timestep_t)<br/>- Select action<br/>- Store transition<br/>- Update network"]
    
    Yield["yield (env, timestep_t,<br/>agent, a_t)"]
    
    EnvStep["observation, reward,<br/>done, info = env.step(a_t)"]
    
    CheckLossLife["Check info['loss_life']<br/>for Atari"]
    
    CheckDone{"done?"}
    
    FinalStep["Final timestep_t with done=True"]
    FinalAgent["agent.step(timestep_t)"]
    YieldFinal["yield final timestep"]
    
    NextStep["first_step = False"]
    
    Start --> EpisodeStart
    EpisodeStart --> AgentReset
    AgentReset --> EnvReset
    EnvReset --> InitReward
    InitReward --> StepLoop
    
    StepLoop --> CreateTimestep
    CreateTimestep --> AgentStep
    AgentStep --> Yield
    Yield --> EnvStep
    EnvStep --> CheckLossLife
    CheckLossLife --> CheckDone
    
    CheckDone -->|"No"| NextStep
    NextStep --> StepLoop
    
    CheckDone -->|"Yes"| FinalStep
    FinalStep --> FinalAgent
    FinalAgent --> YieldFinal
    YieldFinal --> EpisodeStart
```

**TimeStep Structure:**

The `types_lib.TimeStep` namedtuple contains:
- `observation`: Current state from environment
- `reward`: Reward received from previous action
- `done`: Episode termination flag (includes life loss for Atari)
- `first`: Flag indicating first step of episode
- `info`: Additional metadata dictionary

**Sources:** [deep_rl_zoo/main_loop.py:43-107]()

---

## Statistics Tracking and Monitoring

The training system uses tracker classes from `trackers.py` to collect and log metrics:

**Tracker Classes:**

| Tracker | Metrics | Logged To |
|---------|---------|-----------|
| `EpisodeTracker` | Episode return, steps, number of episodes | TensorBoard, CSV |
| `StepRateTracker` | Steps per second | TensorBoard, CSV |
| `AgentStatisticsTracker` | Training loss, learning rate, etc. | TensorBoard only |

**TensorBoard Logging Structure:**

```
runs/
├── {env}-{agent}-{tag}-train/        # Training metrics
│   ├── performance(env_steps)/       # Episode returns, steps
│   ├── agent_statistics(env_steps)/  # Actor training metrics
│   └── learner_statistics(learner_steps)/  # Learner metrics (distributed only)
├── {env}-{agent}-{tag}-eval/         # Evaluation metrics
│   └── performance(env_steps)/
└── {env}-{agent}-{tag}-test/         # Testing metrics
    └── performance(env_steps)/
```

**Key Metrics:**

- `episode_return`: Non-discounted sum of rewards per episode
- `episode_steps`: Number of steps per episode
- `num_episodes`: Total episodes completed
- `step_rate`: Environment steps per second
- `loss`: Training loss (algorithm-specific)
- `learning_rate`: Current learning rate
- `updates`: Number of network updates performed

**Sources:** [README.md:182-214](), [deep_rl_zoo/trackers.py](), [deep_rl_zoo/main_loop.py:171-184]()

---

## Checkpointing System

The `PyTorchCheckpoint` class manages model persistence:

**Checkpoint Creation:**

```python
checkpoint = PyTorchCheckpoint(
    environment_name='Pong',
    agent_name='PPO',
    save_dir='./checkpoints',
    restore_only=False  # True for evaluation only
)

# Register network(s) and optimizer(s)
checkpoint.register_pair(('network', network))
checkpoint.register_pair(('optimizer', optimizer))

# Save during training
checkpoint.set_iteration(iteration)
saved_file = checkpoint.save()  # Returns path if saved, else None
```

**Checkpoint Restoration:**

```python
# For evaluation
checkpoint = PyTorchCheckpoint(
    environment_name='Pong',
    agent_name='PPO',
    restore_only=True
)
checkpoint.register_pair(('network', network))
checkpoint.restore('/path/to/checkpoint.ckpt')
```

**Checkpoint File Naming:**

Pattern: `{agent_name}_{environment_name}_{iteration}.ckpt`

Example: `PPO_Breakout_100.ckpt`

**Sources:** [deep_rl_zoo/checkpoint.py](), [deep_rl_zoo/main_loop.py:193-197](), [deep_rl_zoo/agent57/eval_agent.py:102-109]()

---

## Command-Line Training Examples

**Classic Control (Single-Thread):**

```bash
# DQN on CartPole
python3 -m deep_rl_zoo.dqn.run_classic --environment_name=CartPole-v1

# DQN on LunarLander
python3 -m deep_rl_zoo.dqn.run_classic --environment_name=LunarLander-v2

# A2C on MountainCar
python3 -m deep_rl_zoo.a2c.run_classic --environment_name=MountainCar-v0
```

**Atari (Single-Thread):**

```bash
# DQN on Pong
python3 -m deep_rl_zoo.dqn.run_atari --environment_name=Pong

# C51 on Breakout
python3 -m deep_rl_zoo.c51_dqn.run_atari --environment_name=Breakout
```

**Distributed Training:**

```bash
# PPO with 8 actors on CPU
python3 -m deep_rl_zoo.ppo.run_classic --num_actors=8

# PPO with 16 actors distributed on all available GPUs
python3 -m deep_rl_zoo.ppo.run_atari --num_actors=16 --actors_on_gpu

# R2D2 with 4 actors
python3 -m deep_rl_zoo.r2d2.run_atari --environment_name=Pong --num_actors=4
```

**Evaluation:**

```bash
# Evaluate trained PPO agent
python3 -m deep_rl_zoo.ppo.eval_agent \
    --environment_name=Breakout \
    --load_checkpoint_file=./checkpoints/PPO_Breakout_100.ckpt

# Evaluate with video recording
python3 -m deep_rl_zoo.dqn.eval_agent \
    --environment_name=Pong \
    --load_checkpoint_file=./checkpoints/DQN_Pong_50.ckpt \
    --recording_video_dir=./videos
```

**Sources:** [README.md:119-179]()

---

## TensorBoard Integration

**Starting TensorBoard:**

```bash
tensorboard --logdir=./runs
```

**Disabling TensorBoard:**

```bash
python3 -m deep_rl_zoo.ppo.run_atari --nouse_tensorboard
```

**Adding Custom Tags:**

Tags help compare different hyperparameter configurations:

```bash
python3 -m deep_rl_zoo.impala.run_classic \
    --use_lstm \
    --learning_rate=0.00045 \
    --tag=LSTM-LR0.00045
```

This creates log directory: `CartPole-v1-IMPALA-LSTM-LR0.00045-train`

**Debug Screenshots:**

For Atari environments, terminal state screenshots can be logged periodically:

```bash
python3 -m deep_rl_zoo.ppo_rnd.run_atari \
    --environment_name=MontezumaRevenge \
    --debug_screenshots_interval=100
```

**Sources:** [README.md:182-230]()

---

## Training Control and Logging

**CSV Logs:**

Training statistics are written to CSV files in the `logs` directory:
- `logs/{agent_name}_{environment_name}.csv`

Contains columns:
- `iteration`, `step`, `episode_return`, `num_episodes`, `step_rate`, `duration`

**Performance Considerations:**

For distributed training:
- Only up to 8 actors log to TensorBoard (controlled in `run_parallel_training_iterations`)
- Learner statistics logged every 100 steps to reduce overhead
- Actor statistics logged at end of each episode

**Graceful Shutdown:**

The system listens for termination signals (SIGHUP, SIGINT, SIGTERM) and attempts graceful shutdown:

```python
# In actor processes
signal.signal(signal.SIGINT, shutdown)
```

**Sources:** [deep_rl_zoo/main_loop.py:669-682](), [deep_rl_zoo/main_loop.py:314-317](), [README.md:192-213]()

---

## File Organization for Training

```
deep_rl_zoo/
├── {algorithm}/
│   ├── agent.py              # Agent, Actor, Learner classes
│   ├── run_classic.py        # Classic control training entry point
│   ├── run_atari.py          # Atari training entry point
│   └── eval_agent.py         # Evaluation script
│
├── main_loop.py              # Core training loop functions
├── trackers.py               # Statistics tracking
├── checkpoint.py             # Model persistence
├── greedy_actors.py          # Evaluation actors
├── gym_env.py                # Environment creation
│
├── checkpoints/              # Saved model files (created at runtime)
├── logs/                     # CSV log files (created at runtime)
├── runs/                     # TensorBoard logs (created at runtime)
└── recordings/               # Evaluation videos (created at runtime)
```

**Sources:** [README.md:76-102]()

---

