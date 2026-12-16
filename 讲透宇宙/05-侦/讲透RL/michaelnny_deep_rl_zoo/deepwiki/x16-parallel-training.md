<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Parallel Training · fetched 2026-12-07 -->

# Parallel Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/main_loop.py](deep_rl_zoo/main_loop.py)

</details>



This document describes the distributed actor-learner training architecture implemented in `deep_rl_zoo/main_loop.py`. This system enables high-throughput experience collection through parallel actor processes while maintaining centralized learning.

For single-threaded training suitable for simpler algorithms, see [Single-Thread Training](#2.3.1). For algorithm-specific implementations that use parallel training (PPO, IMPALA, R2D2, NGU, Agent57), see [Policy-Based Algorithms](#4) and [Exploration-Enhanced Algorithms](#5).

## Architecture Overview

The parallel training system separates data collection from learning by running multiple actor processes concurrently with a single learner thread. This architecture maximizes environment interaction throughput while ensuring stable, centralized parameter updates.

```mermaid
graph TB
    subgraph "Main Process"
        Main["run_parallel_training_iterations<br/>(main_loop.py:232)"]
        IterCount["iteration_count<br/>(multiprocessing.Value)"]
        StartEvent["start_iteration_event<br/>(multiprocessing.Event)"]
        StopEvent["stop_event<br/>(multiprocessing.Event)"]
    end
    
    subgraph "Actor Processes (multiprocessing.Process)"
        Actor1["run_actor Process 1<br/>(main_loop.py:351)"]
        Actor2["run_actor Process 2<br/>(main_loop.py:351)"]
        ActorN["run_actor Process N<br/>(main_loop.py:351)"]
        
        Env1["actor_envs[0]<br/>(gym.Env)"]
        Env2["actor_envs[1]<br/>(gym.Env)"]
        EnvN["actor_envs[N-1]<br/>(gym.Env)"]
    end
    
    subgraph "Learner Thread (threading.Thread)"
        LearnerThread["run_learner<br/>(main_loop.py:432)"]
        LearnerLoop["run_learner_loop<br/>(main_loop.py:543)"]
        LearnerAgent["learner_agent<br/>(types_lib.Learner)"]
    end
    
    subgraph "Logger Thread (threading.Thread)"
        LoggerThread["run_logger<br/>(main_loop.py:583)"]
        CsvWriter["CsvWriter"]
    end
    
    subgraph "Communication Channels"
        DataQueue["data_queue<br/>(multiprocessing.Queue)"]
        LogQueue["log_queue<br/>(multiprocessing.SimpleQueue)"]
    end
    
    Main --> IterCount
    Main --> StartEvent
    Main --> StopEvent
    Main --> Actor1
    Main --> Actor2
    Main --> ActorN
    Main --> LearnerThread
    Main --> LoggerThread
    
    Actor1 --> Env1
    Actor2 --> Env2
    ActorN --> EnvN
    
    Actor1 -->|"transitions"| DataQueue
    Actor2 -->|"transitions"| DataQueue
    ActorN -->|"transitions"| DataQueue
    
    Actor1 -->|"statistics"| LogQueue
    Actor2 -->|"statistics"| LogQueue
    ActorN -->|"statistics"| LogQueue
    
    DataQueue --> LearnerThread
    LearnerThread --> LearnerLoop
    LearnerLoop --> LearnerAgent
    
    LearnerThread -->|"eval stats"| LogQueue
    LogQueue --> LoggerThread
    LoggerThread --> CsvWriter
    
    StartEvent -.->|"signal"| Actor1
    StartEvent -.->|"signal"| Actor2
    StartEvent -.->|"signal"| ActorN
    StopEvent -.->|"signal"| Actor1
    StopEvent -.->|"signal"| Actor2
    StopEvent -.->|"signal"| ActorN
    
    IterCount -.->|"read"| Actor1
    IterCount -.->|"read"| Actor2
    IterCount -.->|"read"| ActorN
```

**Sources:** [deep_rl_zoo/main_loop.py:232-349]()

## Entry Point

The `run_parallel_training_iterations` function coordinates the entire parallel training system. It creates shared synchronization primitives, spawns actor processes and threads, and manages the training lifecycle.

### Function Signature

The entry point accepts the following key parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `num_iterations` | `int` | Total training iterations to execute |
| `num_train_steps` | `int` | Environment steps per actor per iteration |
| `num_eval_steps` | `int` | Evaluation steps per iteration |
| `learner_agent` | `types_lib.Learner` | Centralized learning agent |
| `eval_agent` | `types_lib.Agent` | Greedy evaluation agent |
| `eval_env` | `gym.Env` | Evaluation environment |
| `actors` | `List[types_lib.Agent]` | Actor instances |
| `actor_envs` | `List[gym.Env]` | Per-actor environments |
| `data_queue` | `multiprocessing.Queue` | Transition data channel |
| `checkpoint` | `PyTorchCheckpoint` | Model persistence |

**Sources:** [deep_rl_zoo/main_loop.py:232-267]()

### Initialization

The entry point creates three shared synchronization primitives:

```mermaid
graph LR
    IterCount["iteration_count<br/>multiprocessing.Value('i', 0)"]
    StartEvent["start_iteration_event<br/>multiprocessing.Event()"]
    StopEvent["stop_event<br/>multiprocessing.Event()"]
    LogQueue["log_queue<br/>multiprocessing.SimpleQueue()"]
    
    IterCount -->|"shared counter"| Processes["Actor Processes<br/>Learner Thread"]
    StartEvent -->|"begin iteration"| Processes
    StopEvent -->|"terminate training"| Processes
    LogQueue -->|"statistics"| Logger["Logger Thread"]
```

**Sources:** [deep_rl_zoo/main_loop.py:273-278]()

## Actor Processes

Each actor runs in an independent process via `run_actor`, continuously interacting with its environment and sending experience to the learner.

### Actor Lifecycle

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Actor as run_actor
    participant Env as actor_env
    participant DataQ as data_queue
    participant LogQ as log_queue
    
    Main->>Actor: spawn Process
    Actor->>Actor: init_absl_logging()
    Actor->>Actor: handle_exit_signal()
    
    loop Each Iteration
        Actor->>Actor: wait for start_iteration_event
        Main->>Actor: set start_iteration_event
        
        Actor->>Actor: run_env_steps(num_train_steps)
        Actor->>Env: step() x num_train_steps
        Env-->>Actor: observations, rewards
        Actor->>DataQ: put(transitions)
        
        Actor->>DataQ: put('PROCESS_DONE')
        Actor->>LogQ: put(statistics)
        Actor->>Actor: clear start_iteration_event (first done)
    end
    
    Main->>Actor: set stop_event
    Actor->>Actor: exit process
```

**Sources:** [deep_rl_zoo/main_loop.py:351-430]()

### Actor Implementation Details

The `run_actor` function implements the following key behaviors:

1. **Initialization** [deep_rl_zoo/main_loop.py:391-396]()
   - Initializes absl logging for the subprocess
   - Registers signal handlers for graceful shutdown
   - Creates trackers for statistics collection

2. **Iteration Loop** [deep_rl_zoo/main_loop.py:398-430]()
   - Waits for `start_iteration_event` signal
   - Executes `num_train_steps` environment steps
   - Sends collected transitions to `data_queue`
   - Sends completion marker `'PROCESS_DONE'`
   - Logs statistics to `log_queue`

3. **Event Coordination** [deep_rl_zoo/main_loop.py:414-415]()
   - The first actor to complete clears `start_iteration_event`
   - Prevents other actors from starting a new iteration prematurely

**Sources:** [deep_rl_zoo/main_loop.py:351-430]()

## Learner Thread

The learner runs in a separate thread via `run_learner`, coordinating iterations, consuming actor data, updating network parameters, and performing evaluation.

### Learner Responsibilities

```mermaid
graph TB
    RunLearner["run_learner<br/>(main_loop.py:432)"]
    
    subgraph "Per Iteration"
        UpdateIter["Update iteration_count"]
        SetEvent["Set start_iteration_event"]
        ResetLearner["learner.reset()"]
        RunLoop["run_learner_loop()"]
        ClearEvent["Clear start_iteration_event"]
        SaveCkpt["checkpoint.save()"]
        RunEval["run_env_steps(eval)"]
    end
    
    RunLearner --> UpdateIter
    UpdateIter --> SetEvent
    SetEvent --> ResetLearner
    ResetLearner --> RunLoop
    RunLoop --> ClearEvent
    ClearEvent --> SaveCkpt
    SaveCkpt --> RunEval
    RunEval --> UpdateIter
```

**Sources:** [deep_rl_zoo/main_loop.py:432-541]()

### Learner Loop

The `run_learner_loop` function implements the core training loop:

```mermaid
graph TB
    Start["Start run_learner_loop"]
    Init["num_done_actors = 0"]
    GetItem["data_queue.get()"]
    CheckType{"item type?"}
    IsDone["'PROCESS_DONE'"]
    IsData["transition data"]
    IncrDone["num_done_actors++"]
    Process["learner.received_item_from_queue(item)"]
    Step["learner.step()"]
    Track["Update learner_trackers"]
    CheckAll{"num_done_actors<br/>== num_actors?"}
    End["Return"]
    
    Start --> Init
    Init --> GetItem
    GetItem --> CheckType
    CheckType --> IsDone
    CheckType --> IsData
    IsDone --> IncrDone
    IsData --> Process
    IncrDone --> CheckAll
    Process --> Step
    Step --> Track
    Track --> CheckAll
    CheckAll -->|No| GetItem
    CheckAll -->|Yes| End
```

**Sources:** [deep_rl_zoo/main_loop.py:543-581]()

### Learner Implementation Details

1. **Queue Consumption** [deep_rl_zoo/main_loop.py:558-567]()
   - Continuously pulls items from `data_queue`
   - Handles `'PROCESS_DONE'` markers to track actor completion
   - Passes transition data to `learner.received_item_from_queue(item)`
   - Handles `queue.Empty` and `EOFError` exceptions gracefully

2. **Network Updates** [deep_rl_zoo/main_loop.py:574-580]()
   - Calls `learner.step()` to perform gradient updates
   - Handles multiple updates per step (e.g., PPO's multiple epochs)
   - Updates learner trackers with training statistics

3. **Iteration Control** [deep_rl_zoo/main_loop.py:569-571]()
   - Breaks loop when all actors signal completion
   - Ensures synchronized iteration boundaries

**Sources:** [deep_rl_zoo/main_loop.py:543-581]()

## Logger Thread

The `run_logger` function runs in a separate thread, consuming statistics from `log_queue` and writing them to CSV and console.

### Logger Flow

```mermaid
graph LR
    Actors["Actor Processes"] -->|"put(statistics)"| LogQueue["log_queue<br/>(SimpleQueue)"]
    Learner["Learner Thread"] -->|"put(eval_stats)"| LogQueue
    LogQueue -->|"get()"| Logger["run_logger"]
    Logger --> Write["CsvWriter.write()"]
    Logger --> Log["logging.info()"]
    Learner -->|"put('PROCESS_DONE')"| LogQueue
    LogQueue --> Stop["Break Loop"]
```

**Sources:** [deep_rl_zoo/main_loop.py:583-602]()

### Statistics Format

Actors send log entries as lists of tuples:

```python
log_output = [
    ('iteration', iteration, '%3d'),
    ('role', actor.agent_name, '%2s'),
    ('step', iteration * num_train_steps, '%5d'),
    ('episode_return', train_stats['mean_episode_return'], '% 2.2f'),
    ('num_episodes', train_stats['num_episodes'], '%3d'),
    ('step_rate', train_stats['step_rate'], '%4.0f'),
    ('duration', train_stats['duration'], '%.2f'),
]
```

**Sources:** [deep_rl_zoo/main_loop.py:418-426]()

## Communication Channels

The system uses two distinct queues for different types of inter-process communication.

### Data Queue

```mermaid
graph LR
    Actor1["Actor 1"] -->|"put(transition)"| DQ["data_queue<br/>multiprocessing.Queue"]
    Actor2["Actor 2"] -->|"put(transition)"| DQ
    ActorN["Actor N"] -->|"put(transition)"| DQ
    Actor1 -->|"put('PROCESS_DONE')"| DQ
    Actor2 -->|"put('PROCESS_DONE')"| DQ
    ActorN -->|"put('PROCESS_DONE')"| DQ
    DQ -->|"get()"| Learner["run_learner_loop"]
```

The `data_queue` is a `multiprocessing.Queue` used for high-throughput transition data transfer:
- Actors put experience tuples during environment interaction
- Actors put `'PROCESS_DONE'` marker after completing iteration
- Learner continuously gets items in `run_learner_loop`
- Queue is closed after all actors terminate [deep_rl_zoo/main_loop.py:348]()

**Sources:** [deep_rl_zoo/main_loop.py:241](), [deep_rl_zoo/main_loop.py:354](), [deep_rl_zoo/main_loop.py:411](), [deep_rl_zoo/main_loop.py:558-567]()

### Log Queue

The `log_queue` is a `multiprocessing.SimpleQueue` for statistics:
- Lighter-weight than `Queue` (no internal thread)
- Actors send training statistics [deep_rl_zoo/main_loop.py:429]()
- Learner sends evaluation statistics [deep_rl_zoo/main_loop.py:533]()
- Logger thread consumes and writes to CSV [deep_rl_zoo/main_loop.py:592]()
- Terminated with `'PROCESS_DONE'` marker [deep_rl_zoo/main_loop.py:540]()

**Sources:** [deep_rl_zoo/main_loop.py:278](), [deep_rl_zoo/main_loop.py:355](), [deep_rl_zoo/main_loop.py:583-602]()

## Synchronization Primitives

The system uses three shared primitives to coordinate actor and learner execution.

### Iteration Count

```python
iteration_count = multiprocessing.Value('i', 0)
```

- Shared integer counter updated by learner [deep_rl_zoo/main_loop.py:501]()
- Read by actors to log current iteration [deep_rl_zoo/main_loop.py:404]()
- Type `'i'` indicates signed integer

**Sources:** [deep_rl_zoo/main_loop.py:273](), [deep_rl_zoo/main_loop.py:357]()

### Start Iteration Event

```python
start_iteration_event = multiprocessing.Event()
```

Coordination mechanism for iteration boundaries:

| Phase | Action | Line Reference |
|-------|--------|----------------|
| Learner sets | Signals actors to begin | [deep_rl_zoo/main_loop.py:504]() |
| Actors wait | Block until set | [deep_rl_zoo/main_loop.py:400]() |
| First actor clears | Prevents duplicate iterations | [deep_rl_zoo/main_loop.py:414-415]() |
| Learner clears | Prepares for next iteration | [deep_rl_zoo/main_loop.py:509]() |

**Sources:** [deep_rl_zoo/main_loop.py:274](), [deep_rl_zoo/main_loop.py:358-359]()

### Stop Event

```python
stop_event = multiprocessing.Event()
```

- Set by learner when training completes [deep_rl_zoo/main_loop.py:538]()
- Checked by actors in main loop [deep_rl_zoo/main_loop.py:398]()
- Causes actors to exit gracefully

**Sources:** [deep_rl_zoo/main_loop.py:275](), [deep_rl_zoo/main_loop.py:359]()

## Training Flow

The complete training flow across all processes and threads follows this sequence:

```mermaid
sequenceDiagram
    participant M as Main Process
    participant L as Learner Thread
    participant A1 as Actor 1
    participant A2 as Actor 2
    participant DQ as data_queue
    participant LogQ as log_queue
    participant Log as Logger Thread
    
    M->>L: start thread
    M->>Log: start thread
    M->>A1: spawn process
    M->>A2: spawn process
    
    loop Each Iteration
        L->>M: iteration_count.value = i
        L->>A1: start_iteration_event.set()
        L->>A2: start_iteration_event.set()
        L->>L: learner.reset()
        
        par Actor 1 Collection
            A1->>A1: run_env_steps(num_train_steps)
            A1->>DQ: put(transitions...)
            A1->>DQ: put('PROCESS_DONE')
            A1->>LogQ: put(statistics)
            A1->>A1: clear start_iteration_event
        and Actor 2 Collection
            A2->>A2: run_env_steps(num_train_steps)
            A2->>DQ: put(transitions...)
            A2->>DQ: put('PROCESS_DONE')
            A2->>LogQ: put(statistics)
        and Learner Updates
            loop Until All Done
                L->>DQ: get() item
                L->>L: learner.received_item_from_queue()
                L->>L: learner.step()
            end
        end
        
        L->>L: checkpoint.save()
        L->>L: run_env_steps(eval)
        L->>LogQ: put(eval_statistics)
        
        par Logging
            Log->>LogQ: get() actor stats
            Log->>LogQ: get() eval stats
            Log->>Log: write to CSV
        end
    end
    
    L->>A1: stop_event.set()
    L->>A2: stop_event.set()
    L->>LogQ: put('PROCESS_DONE')
    
    M->>A1: join()
    M->>A2: join()
    M->>Log: join()
```

**Sources:** [deep_rl_zoo/main_loop.py:232-349]()

## Process and Thread Management

The system spawns multiple processes and threads with specific lifecycle management.

### Actor Process Spawning

```python
processes = []
for actor, actor_env, tb_log_prefix in zip(actors, actor_envs, actor_tb_log_prefixes):
    p = multiprocessing.Process(
        target=run_actor,
        args=(
            actor,
            actor_env,
            data_queue,
            log_queue,
            num_train_steps,
            iteration_count,
            start_iteration_event,
            stop_event,
            tb_log_prefix,
            debug_screenshots_interval,
        ),
    )
    p.start()
    processes.append(p)
```

**Sources:** [deep_rl_zoo/main_loop.py:319-337]()

### Thread Creation

Two threads are created for the learner and logger:

| Thread | Target Function | Purpose |
|--------|----------------|---------|
| `learner` | `run_learner` | Network updates and evaluation |
| `logger` | `run_logger` | Statistics writing |

Both use `threading.Thread` and are started immediately after creation [deep_rl_zoo/main_loop.py:281-307]().

**Sources:** [deep_rl_zoo/main_loop.py:281-307]()

### Process Termination

```python
# Wait for all actors to finish
for p in processes:
    p.join()
    p.close()

# Logger thread joins automatically
logger.join()

# Close data queue
data_queue.close()
```

**Sources:** [deep_rl_zoo/main_loop.py:340-348]()

## Signal Handling

Actors register signal handlers for graceful shutdown:

```python
def handle_exit_signal():
    """Listen to exit signal like ctrl-c or kill from os and try to exit the process forcefully."""
    def shutdown(signal_code, frame):
        del frame
        logging.info(f'Received signal {signal_code}: terminating process...')
        sys.exit(128 + signal_code)
    
    signal.signal(signal.SIGHUP, shutdown)
    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)
```

This allows actors to respond to OS signals (SIGHUP, SIGINT, SIGTERM) and terminate cleanly.

**Sources:** [deep_rl_zoo/main_loop.py:669-682]()

## TensorBoard Logging

TensorBoard logging is selectively enabled to avoid overwhelming the system with too many writers.

### Log Prefix Generation

```python
def get_tb_log_prefix(env_id: str, agent_name: str, tag: str, suffix: str) -> str:
    """Returns the composed tensorboard log prefix,
    which is in the format {env_id}-{agent_name}-{tag}-{suffix}."""
    tb_log_prefix = f'{env_id}-{agent_name}'
    if tag is not None and tag != '':
        tb_log_prefix += f'-{tag}'
    tb_log_prefix += f'-{suffix}'
    return tb_log_prefix
```

**Sources:** [deep_rl_zoo/main_loop.py:652-659]()

### Actor Logging Throttling

To maintain performance, only a subset of actors log to TensorBoard:

```python
# To get better performance, we only log a maximum of 8 actor statistics to tensorboard
_step = 1 if num_actors <= 8 else math.ceil(num_actors / 8)
for i in range(0, num_actors, _step):
    actor_tb_log_prefixes[i] = get_tb_log_prefix(actor_envs[i].spec.id, actors[i].agent_name, tag, 'train')
```

With more than 8 actors, only every `ceil(N/8)`-th actor logs statistics.

**Sources:** [deep_rl_zoo/main_loop.py:312-317]()

## Usage in Algorithms

The parallel training system is used by algorithms that benefit from high-throughput data collection:

| Algorithm | Module | Actors | Learner |
|-----------|--------|--------|---------|
| PPO | `ppo_agent.py` | `Actor` | `Learner` |
| PPO-ICM | `ppo_icm_agent.py` | `Actor` | `Learner` |
| PPO-RND | `ppo_rnd_agent.py` | `Actor` | `Learner` |
| IMPALA | `impala_agent.py` | `Actor` | `Learner` |
| R2D2 | `r2d2_agent.py` | `Actor` | `Learner` |
| NGU | `ngu_agent.py` | `Actor` | `Learner` |
| Agent57 | `agent57_agent.py` | `Actor` | `Learner` |

Each algorithm implements the `types_lib.Agent` interface for actors and `types_lib.Learner` interface for learners. For algorithm-specific details, see [Policy-Based Algorithms](#4) and [Exploration-Enhanced Algorithms](#5).

**Sources:** [deep_rl_zoo/main_loop.py:232-267]()

## Error Handling

The system implements robust error handling for multiprocessing edge cases:

### Queue Exception Handling

```python
try:
    item = data_queue.get()
    if item == 'PROCESS_DONE':
        num_done_actors += 1
    else:
        learner.received_item_from_queue(item)
except queue.Empty:
    pass
except EOFError:
    pass
```

- `queue.Empty`: Raised when queue is empty with timeout
- `EOFError`: Raised when queue is closed by another process

**Sources:** [deep_rl_zoo/main_loop.py:558-567](), [deep_rl_zoo/main_loop.py:591-601]()

### Actor Validation

```python
if not isinstance(actor, types_lib.Agent):
    raise RuntimeError('Expect actor to be a instance of types_lib.Agent.')
```

**Sources:** [deep_rl_zoo/main_loop.py:387-388]()

### Learner Validation

```python
if not isinstance(learner, types_lib.Learner):
    raise RuntimeError('Expect learner to be a instance of types_lib.Learner.')
```

**Sources:** [deep_rl_zoo/main_loop.py:477-478]()

## Design Considerations

The parallel training architecture makes several important design choices:

### Learner as Thread vs Process

The learner runs as a thread (not a process) because:
- It needs to share memory with the main process for checkpoint saving
- PyTorch CUDA operations work better in threads
- Parameter synchronization is simpler within the same process

**Sources:** [deep_rl_zoo/main_loop.py:281-300]()

### Actor Process Independence

Each actor runs in a separate process to:
- Enable true parallelism (bypass Python GIL)
- Isolate environment state across actors
- Allow independent actor restarts on crashes
- Support heterogeneous actor configurations

**Sources:** [deep_rl_zoo/main_loop.py:319-337]()

### Event-Based Coordination

The system uses `multiprocessing.Event` rather than busy-waiting:
- More CPU-efficient than polling
- Provides clear synchronization semantics
- Supports multiple waiters (all actors)

**Sources:** [deep_rl_zoo/main_loop.py:274-275](), [deep_rl_zoo/main_loop.py:400]()

### Completion Detection

The `'PROCESS_DONE'` marker pattern ensures:
- Learner knows when all actors finish an iteration
- Prevents premature iteration completion
- Avoids race conditions in actor completion ordering

**Sources:** [deep_rl_zoo/main_loop.py:411](), [deep_rl_zoo/main_loop.py:560-561]()

---

