<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · page 2 Core Infrastructure · fetched 2026-12-07 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/gym_env.py](deep_rl_zoo/gym_env.py)
- [deep_rl_zoo/main_loop.py](deep_rl_zoo/main_loop.py)
- [deep_rl_zoo/networks/common.py](deep_rl_zoo/networks/common.py)
- [deep_rl_zoo/networks/curiosity.py](deep_rl_zoo/networks/curiosity.py)
- [deep_rl_zoo/networks/policy.py](deep_rl_zoo/networks/policy.py)
- [deep_rl_zoo/trackers.py](deep_rl_zoo/trackers.py)
- [deep_rl_zoo/types.py](deep_rl_zoo/types.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the foundational systems that support all reinforcement learning algorithms in Deep RL Zoo. The core infrastructure provides modular, reusable components for environment processing, network architectures, training orchestration, and performance monitoring. These components are algorithm-agnostic and designed to support both single-threaded sequential training and distributed actor-learner architectures.

For specific algorithm implementations, see [Value-Based Algorithms](#3), [Policy-Based Algorithms](#4), and [Exploration-Enhanced Algorithms](#5). For usage guidance on running experiments, see [Training and Evaluation](#6).

## Core Infrastructure Components

The infrastructure consists of five primary systems:

| Component | Module | Primary Purpose |
|-----------|--------|-----------------|
| **Environment System** | `gym_env.py` | Environment creation, preprocessing, and wrapper chains |
| **Neural Networks** | `networks/` | Policy, value, and curiosity network architectures |
| **Training Loop** | `main_loop.py` | Single-thread and parallel training orchestration |
| **Statistics & Monitoring** | `trackers.py` | Episode tracking, TensorBoard logging, performance metrics |
| **Type System** | `types.py` | Common interfaces (`Agent`, `Learner`, `TimeStep`) |

Additional supporting systems include experience replay buffers ([Experience Replay Systems](#7.2)) and model checkpointing ([Checkpointing and Model Management](#6.4)).

**Sources:** [deep_rl_zoo/types.py:1-90](), [deep_rl_zoo/main_loop.py:1-683](), [deep_rl_zoo/gym_env.py:1-650](), [deep_rl_zoo/trackers.py:1-398]()

## Type System and Interfaces

### Core Type Definitions

The type system defines three fundamental abstractions that all algorithms implement:

```python
# From types.py
class TimeStep(NamedTuple):
    observation: Optional[np.ndarray]
    reward: Optional[float]
    done: Optional[bool]
    first: Optional[bool]
    info: Optional[Mapping[Text, Any]]

class Agent(abc.ABC):
    agent_name: str
    step_t: int
    
    @abc.abstractmethod
    def step(self, timestep: TimeStep) -> Action
    
    @abc.abstractmethod
    def reset(self) -> None
    
    @property
    @abc.abstractmethod
    def statistics(self) -> Mapping[Text, float]

class Learner(abc.ABC):
    agent_name: str
    step_t: int
    
    @abc.abstractmethod
    def step(self) -> Iterable[Mapping[Text, float]]
    
    @abc.abstractmethod
    def reset(self) -> None
    
    @abc.abstractmethod
    def received_item_from_queue(self, item: Any) -> None
```

**TimeStep** encapsulates environment state transitions. The `observation` field contains preprocessed state (potentially frame-stacked), `reward` is the (possibly clipped) reward signal, `done` indicates episode termination or life loss in Atari, and `info` contains metadata like raw unclipped rewards.

**Agent** is the interface for single-threaded training agents and actors in distributed systems. The `step()` method receives a `TimeStep` and returns an action, potentially performing learning updates. The `reset()` method is called at episode boundaries to clear episodic state.

**Learner** is the interface for centralized learners in distributed actor-learner architectures. The `step()` method performs network updates when sufficient data is available, yielding statistics dictionaries. The `received_item_from_queue()` method processes transitions sent by actors via multiprocessing queues.

**Sources:** [deep_rl_zoo/types.py:20-90]()

## Component Architecture

### Module Organization and Key Classes

```mermaid
graph TB
    subgraph "types.py"
        TimeStep["TimeStep<br/>(NamedTuple)"]
        Agent["Agent<br/>(ABC)"]
        Learner["Learner<br/>(ABC)"]
    end
    
    subgraph "gym_env.py"
        CreateAtari["create_atari_environment()"]
        CreateClassic["create_classic_environment()"]
        CreateContinuous["create_continuous_environment()"]
        NoopReset["NoopReset"]
        FrameStack["FrameStack"]
        ResizeGrayscale["ResizeAndGrayscaleFrame"]
        ObsChannelFirst["ObservationChannelFirst"]
    end
    
    subgraph "main_loop.py"
        RunEnvLoop["run_env_loop()"]
        RunSingleThread["run_single_thread_training_iterations()"]
        RunParallel["run_parallel_training_iterations()"]
        RunActor["run_actor()"]
        RunLearner["run_learner()"]
        RunLearnerLoop["run_learner_loop()"]
    end
    
    subgraph "trackers.py"
        EpisodeTracker["EpisodeTracker"]
        StepRateTracker["StepRateTracker"]
        TBEpisodeTracker["TensorboardEpisodeTracker"]
        TBLearnerTracker["TensorboardLearnerStatisticsTracker"]
        MakeDefaultTrackers["make_default_trackers()"]
    end
    
    subgraph "networks/policy.py"
        ActorMlpNet["ActorMlpNet"]
        CriticMlpNet["CriticMlpNet"]
        ActorCriticMlpNet["ActorCriticMlpNet"]
        ActorConvNet["ActorConvNet"]
        ActorCriticConvNet["ActorCriticConvNet"]
        ImpalaActorCriticConvNet["ImpalaActorCriticConvNet"]
    end
    
    subgraph "networks/common.py"
        NatureCnnBackbone["NatureCnnBackboneNet"]
        NoisyLinear["NoisyLinear"]
        InitWeights["initialize_weights()"]
    end
    
    Agent -->|"implements"| RunSingleThread
    Agent -->|"implements"| RunActor
    Learner -->|"implements"| RunLearner
    
    TimeStep -->|"used by"| Agent
    TimeStep -->|"used by"| RunEnvLoop
    
    CreateAtari -->|"applies"| NoopReset
    CreateAtari -->|"applies"| FrameStack
    CreateAtari -->|"applies"| ResizeGrayscale
    CreateAtari -->|"applies"| ObsChannelFirst
    
    RunParallel -->|"spawns"| RunActor
    RunParallel -->|"spawns thread"| RunLearner
    RunLearner -->|"calls"| RunLearnerLoop
    
    RunEnvLoop -->|"yields to"| MakeDefaultTrackers
    MakeDefaultTrackers -->|"creates"| EpisodeTracker
    MakeDefaultTrackers -->|"creates"| TBEpisodeTracker
    
    ActorConvNet -->|"uses"| NatureCnnBackbone
    ActorCriticConvNet -->|"uses"| NatureCnnBackbone
    ImpalaActorCriticConvNet -->|"uses"| InitWeights
```

**Sources:** [deep_rl_zoo/types.py:20-90](), [deep_rl_zoo/gym_env.py:421-650](), [deep_rl_zoo/main_loop.py:43-683](), [deep_rl_zoo/trackers.py:34-380](), [deep_rl_zoo/networks/policy.py:66-675](), [deep_rl_zoo/networks/common.py:23-166]()

## Training Execution Patterns

### Single-Thread vs Parallel Training

The infrastructure supports two execution modes controlled by `main_loop.py`:

**Single-Thread Mode** (`run_single_thread_training_iterations`): Sequential execution where the same process alternates between environment interaction and learning. Used by simpler algorithms like DQN, REINFORCE, A2C.

```mermaid
sequenceDiagram
    participant Main as "main_loop"
    participant Agent as "Agent"
    participant Env as "gym.Env"
    participant Trackers as "trackers"
    
    Main->>Main: "run_single_thread_training_iterations()"
    loop "for each iteration"
        Main->>Main: "run_env_steps()"
        Main->>Agent: "reset()"
        loop "for N steps"
            Main->>Env: "reset() / step()"
            Env-->>Main: "observation, reward, done"
            Main->>Agent: "step(timestep)"
            Agent-->>Main: "action"
            Main->>Trackers: "step()"
        end
        Main->>Main: "checkpoint.save()"
    end
```

**Parallel Mode** (`run_parallel_training_iterations`): Distributed actor-learner architecture where multiple actor processes collect experience while a centralized learner performs network updates. Used by advanced algorithms like PPO, IMPALA, R2D2, NGU, Agent57.

```mermaid
sequenceDiagram
    participant Main as "main process"
    participant ActorProcs as "actor processes"
    participant DataQueue as "multiprocessing.Queue"
    participant LearnerThread as "learner thread"
    participant SharedParams as "manager.dict"
    
    Main->>Main: "run_parallel_training_iterations()"
    Main->>ActorProcs: "spawn processes"
    Main->>LearnerThread: "start thread"
    
    loop "for each iteration"
        Main->>Main: "start_iteration_event.set()"
        
        par "Actors collect data"
            ActorProcs->>ActorProcs: "run_actor()"
            ActorProcs->>DataQueue: "put(transition)"
            ActorProcs->>DataQueue: "put('PROCESS_DONE')"
        and "Learner updates"
            LearnerThread->>LearnerThread: "run_learner_loop()"
            LearnerThread->>DataQueue: "get(transition)"
            LearnerThread->>LearnerThread: "learner.step()"
            LearnerThread->>SharedParams: "update parameters"
        end
        
        ActorProcs->>SharedParams: "sync weights"
        Main->>Main: "checkpoint.save()"
    end
```

**Sources:** [deep_rl_zoo/main_loop.py:129-230](), [deep_rl_zoo/main_loop.py:232-349](), [deep_rl_zoo/main_loop.py:351-430](), [deep_rl_zoo/main_loop.py:432-541]()

### Core Training Loop: run_env_loop

The `run_env_loop()` function implements the fundamental agent-environment interaction cycle:

```mermaid
graph LR
    Start["Episode Start"] --> Reset["env.reset()"]
    Reset --> AgentReset["agent.reset()"]
    AgentReset --> CreateTimestep["Create TimeStep<br/>(first=True)"]
    CreateTimestep --> AgentStep["action = agent.step(timestep)"]
    AgentStep --> Yield1["yield (env, timestep, agent, action)"]
    Yield1 --> EnvStep["env.step(action)"]
    EnvStep --> CheckDone{"done?"}
    CheckDone -->|"No"| CreateTimestep2["Create TimeStep<br/>(first=False)"]
    CreateTimestep2 --> AgentStep
    CheckDone -->|"Yes"| FinalTimestep["Create final TimeStep<br/>(done=True)"]
    FinalTimestep --> FinalAgentStep["agent.step(final_timestep)"]
    FinalAgentStep --> Yield2["yield (env, final_timestep, agent, None)"]
    Yield2 --> Start
```

This generator yields `(env, timestep, agent, action)` tuples that are consumed by tracker objects to collect statistics. The special handling of life loss in Atari games occurs at [deep_rl_zoo/main_loop.py:91-94](), where `loss_life` info is used to signal soft terminal states without ending the episode.

**Sources:** [deep_rl_zoo/main_loop.py:43-108]()

## Environment Processing Pipeline

The environment system in `gym_env.py` provides three factory functions that apply appropriate wrapper chains:

**Atari Environments** (`create_atari_environment`): Applies Nature DQN preprocessing pipeline including frame skipping (default 4), frame stacking (default 4), grayscale conversion, resizing to 84×84, reward clipping to [-1, 1], and channel-first transformation for PyTorch.

**Classic Control** (`create_classic_environment`): Minimal processing for discrete state spaces like CartPole-v1 and LunarLander-v2, with optional reward clipping.

**Continuous Control** (`create_continuous_environment`): Applies normalization wrappers for continuous state/action spaces like robotic control tasks, including `ClipAction`, `NormalizeObservation`, and `NormalizeReward`.

### Wrapper Chain Example (Atari)

```mermaid
graph TD
    Raw["gym.make('PongNoFrameskip-v4')"] --> TimeLimit["TimeLimit wrapper<br/>(108,000 steps)"]
    TimeLimit --> Noop["NoopReset<br/>(random initial no-ops)"]
    Noop --> Sticky["StickyAction<br/>(0.25 repeat probability)"]
    Sticky --> MaxSkip["MaxAndSkip<br/>(frame_skip=4)"]
    MaxSkip --> LifeLoss["LifeLoss<br/>(optional, for end-on-life-loss)"]
    LifeLoss --> Resize["ResizeAndGrayscaleFrame<br/>(84×84 grayscale)"]
    Resize --> Record["RecordRawReward<br/>(add raw reward to info)"]
    Record --> Clip["ClipRewardWithBound<br/>(clip to [-1, 1])"]
    Clip --> Stack["FrameStack<br/>(stack 4 frames)"]
    Stack --> Channel["ObservationChannelFirst<br/>(HWC → CHW for PyTorch)"]
    Channel --> Final["Preprocessed env"]
```

The `LazyFrames` class at [deep_rl_zoo/gym_env.py:269-306]() optimizes memory by storing only unique frames between stacked observations, crucial for replay buffers storing millions of transitions.

**Sources:** [deep_rl_zoo/gym_env.py:421-506](), [deep_rl_zoo/gym_env.py:508-548](), [deep_rl_zoo/gym_env.py:550-589]()

## Network Architecture Organization

Neural networks are organized into three modules under `networks/`:

| Module | Purpose | Key Classes |
|--------|---------|-------------|
| `policy.py` | Policy and value networks for policy gradient methods | `ActorCriticMlpNet`, `ActorCriticConvNet`, `ImpalaActorCriticConvNet` |
| `value.py` | Q-networks for value-based methods | `DqnConvNet`, `DrqnConvNet`, `R2d2DqnConvNet` (not shown in files) |
| `curiosity.py` | Intrinsic motivation networks | `IcmNatureConvNet`, `RndConvNet`, `NguEmbeddingConvNet` |
| `common.py` | Shared components | `NatureCnnBackboneNet`, `NoisyLinear`, `ResNetBlock` |

### Shared Components

**NatureCnnBackboneNet** at [deep_rl_zoo/networks/common.py:45-72]() implements the standard DQN Nature paper architecture (3 conv layers followed by flatten), used as the feature extractor for most Atari agents. It computes output dimensions automatically based on input shape.

**NoisyLinear** at [deep_rl_zoo/networks/common.py:117-166]() implements factorized Gaussian noise for exploration, used by Rainbow and its variants.

### Network Output Types

Networks return NamedTuples for structured outputs:

```python
# From policy.py
ActorCriticNetworkOutputs(pi_logits, value)
ImpalaActorCriticNetworkOutputs(pi_logits, value, hidden_s)  # includes LSTM state
RndActorCriticNetworkOutputs(pi_logits, int_baseline, ext_baseline)  # dual value heads

# From curiosity.py
IcmNetworkOutput(pi_logits, features, pred_features)  # ICM forward/inverse models
```

This pattern provides type safety and clarity about what each network produces.

**Sources:** [deep_rl_zoo/networks/policy.py:26-60](), [deep_rl_zoo/networks/common.py:45-166](), [deep_rl_zoo/networks/curiosity.py:29-35]()

## Statistics and Monitoring System

The `trackers.py` module provides a composable tracking system for training metrics:

### Tracker Classes

**EpisodeTracker** at [deep_rl_zoo/trackers.py:34-116]() accumulates episode returns and steps. It uses `raw_reward` from the info dict when available to report unclipped statistics, while the agent trains on clipped rewards.

**StepRateTracker** at [deep_rl_zoo/trackers.py:118-148]() measures environment interaction throughput (steps per second).

**TensorboardEpisodeTracker** at [deep_rl_zoo/trackers.py:150-182]() extends `EpisodeTracker` to write metrics to TensorBoard at episode boundaries. It maintains cumulative step and episode counts for the x-axis.

**TensorboardLearnerStatisticsTracker** at [deep_rl_zoo/trackers.py:278-324]() tracks learner-specific metrics (loss, gradients, learning rate) for distributed training, logging every 100 learner steps.

### Tracker Usage Pattern

```mermaid
graph LR
    Create["make_default_trackers(log_dir)"] --> Trackers["List[Tracker]"]
    Trackers --> Reset["tracker.reset()"]
    Reset --> Loop["for env, timestep, agent, action in sequence"]
    Loop --> Step["tracker.step(env, timestep, agent, action)"]
    Step --> Loop
    Loop --> Get["stats = tracker.get()"]
    Get --> Aggregate["dict(ChainMap(*stats))"]
```

The `generate_statistics()` function at [deep_rl_zoo/trackers.py:382-398]() coordinates multiple trackers, merging their statistics dictionaries.

**Sources:** [deep_rl_zoo/trackers.py:34-324](), [deep_rl_zoo/trackers.py:326-398]()

## Data Flow: Training Iteration

### Complete Single-Thread Training Flow

```mermaid
graph TB
    Start["run_single_thread_training_iterations()"] --> CreateTrackers["make_default_trackers()<br/>EpisodeTracker, StepRateTracker, etc."]
    CreateTrackers --> IterLoop["for iteration in 1..N"]
    
    IterLoop --> RunEnvSteps["run_env_steps(num_train_steps)"]
    RunEnvSteps --> EnvLoop["run_env_loop()<br/>yields (env, timestep, agent, action)"]
    
    EnvLoop --> TrackersStep["trackers.step()"]
    TrackersStep --> AgentStep["agent.step(timestep)"]
    AgentStep --> CheckUpdate{"agent performs<br/>learning update?"}
    CheckUpdate -->|"Yes (e.g., DQN)"| ReplayBuffer["Sample from replay buffer"]
    CheckUpdate -->|"Yes (e.g., A2C)"| OnPolicyData["Use trajectory data"]
    CheckUpdate -->|"No"| EnvLoop
    
    ReplayBuffer --> NetworkUpdate["Compute loss, backward(), optimizer.step()"]
    OnPolicyData --> NetworkUpdate
    NetworkUpdate --> EnvLoop
    
    EnvLoop --> StepsComplete{"num_train_steps<br/>reached?"}
    StepsComplete -->|"No"| EnvLoop
    StepsComplete -->|"Yes"| GetStats["stats = generate_statistics(trackers)"]
    
    GetStats --> Checkpoint["checkpoint.save()"]
    Checkpoint --> Eval{"num_eval_steps > 0?"}
    Eval -->|"Yes"| RunEval["run_env_steps(num_eval_steps, eval_agent)"]
    Eval -->|"No"| LogCSV
    RunEval --> LogCSV["Write to CSV"]
    LogCSV --> NextIter{"iteration < N?"}
    NextIter -->|"Yes"| IterLoop
    NextIter -->|"No"| End["Training complete"]
```

This flow is implemented in [deep_rl_zoo/main_loop.py:129-230](). The agent's `step()` method encapsulates all learning logic, keeping the main loop algorithm-agnostic.

**Sources:** [deep_rl_zoo/main_loop.py:129-230](), [deep_rl_zoo/main_loop.py:110-127](), [deep_rl_zoo/main_loop.py:43-108]()

## Design Patterns and Abstractions

### Separation of Concerns

The infrastructure employs clear separation:

1. **Environment processing** is isolated in `gym_env.py` wrappers, completely decoupled from learning algorithms
2. **Network architectures** are pure PyTorch modules that return structured outputs, unaware of training logic  
3. **Training orchestration** (`main_loop.py`) only knows the `Agent`/`Learner` interface, not specific algorithm details
4. **Statistics tracking** is observer-pattern based, pluggable without modifying training code

### Composability

Components compose cleanly:
- Environment wrappers chain via standard `gym.Wrapper` composition
- Trackers are list-based, merged via `ChainMap` 
- Networks use shared backbones (`NatureCnnBackboneNet`) composed into algorithm-specific architectures
- Training modes (single/parallel) use the same agent interface

### Extensibility Points

To add a new algorithm:
1. Implement `Agent` or `Learner` interface from `types.py`
2. Create network architectures in `networks/` using existing backbones
3. Use `create_*_environment()` for preprocessing
4. Call `run_single_thread_training_iterations()` or `run_parallel_training_iterations()`

No modifications to infrastructure code required.

**Sources:** [deep_rl_zoo/types.py:41-90](), [deep_rl_zoo/main_loop.py:129-349]()

## Subsystem Documentation

The following pages provide detailed documentation for each subsystem:

- **[Environment System](#2.1)** - Environment creation functions, wrapper implementations, and preprocessing pipelines
  - [Environment Wrappers](#2.1.1) - Detailed wrapper reference
  - [Atari Environment Setup](#2.1.2) - Atari-specific configuration
  - [Classic and Continuous Control Setup](#2.1.3) - Non-Atari environments

- **[Neural Network Architectures](#2.2)** - Network module organization and architecture patterns
  - [Policy Networks](#2.2.1) - Actor-critic and policy gradient networks
  - [Value Networks](#2.2.2) - Q-networks for value-based methods
  - [Curiosity Networks](#2.2.3) - Intrinsic motivation architectures

- **[Training Loop System](#2.3)** - Training orchestration and execution modes
  - [Single-Thread Training](#2.3.1) - Sequential training implementation
  - [Parallel Training](#2.3.2) - Distributed actor-learner architecture

- **[Statistics and Monitoring](#2.4)** - Tracking system, TensorBoard integration, and performance metrics

**Sources:** [deep_rl_zoo/gym_env.py:1-650](), [deep_rl_zoo/networks/policy.py:1-743](), [deep_rl_zoo/main_loop.py:1-683](), [deep_rl_zoo/trackers.py:1-398]()

---

