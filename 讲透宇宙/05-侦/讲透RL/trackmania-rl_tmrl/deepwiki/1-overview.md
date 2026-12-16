<!-- source: DeepWiki mcp.deepwiki.com · repo trackmania-rl/tmrl · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [readme/competition.md](readme/competition.md)
- [setup.py](setup.py)
- [tmrl/config/config_constants.py](tmrl/config/config_constants.py)
- [tmrl/config/config_objects.py](tmrl/config/config_objects.py)
- [tmrl/networking.py](tmrl/networking.py)
- [tmrl/tuto/competition/competition_eval.py](tmrl/tuto/competition/competition_eval.py)
- [tmrl/tuto/competition/custom_actor_module.py](tmrl/tuto/competition/custom_actor_module.py)

</details>



This document provides a high-level introduction to the TMRL (TrackMania Reinforcement Learning) framework architecture, its distributed training system, and core abstractions. TMRL is a Python library designed to facilitate distributed reinforcement learning training in real-time environments, with a readily-implemented example pipeline for the TrackMania 2020 video game.

For installation instructions, see [Installation and Setup](#2). For detailed configuration options, see [Configuration System](#4). For information about using TMRL as a library for custom pipelines, see [Library Tutorial: Building Custom Pipelines](#9).

## Purpose and Scope

TMRL serves two primary audiences:

**ML Developers and Roboticists**: A distributed RL framework that handles the complexities of real-time training, network communication, sample collection, and policy deployment across multiple machines. The framework provides clean abstractions for implementing custom RL algorithms, memory buffers, actor modules, and environments.

**TrackMania Enthusiasts**: A ready-to-use training pipeline featuring state-of-the-art algorithms (SAC, REDQ-SAC) that can train autonomous driving policies from raw screenshots or LIDAR observations. Includes pre-trained weights and a competition leaderboard for benchmarking approaches.

The framework is built on a distributed client-server architecture that separates concerns: data collection happens on `RolloutWorker` instances (typically running alongside the environment), training happens on a `Trainer` instance (typically on GPU hardware), and coordination happens through a central `Server` instance.

Sources: [README.md:1-127](), [setup.py:1-170]()

## System Architecture

### Distributed Training Topology

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Entry Point<br/>python -m tmrl --server|--trainer|--worker"]
        ConfigJSON["config.json<br/>TmrlData/config/"]
    end
    
    subgraph "Network Layer (tlspyo)"
        Server["Server<br/>tmrl.networking.Server<br/>Relay on port 55555"]
    end
    
    subgraph "Training Side"
        Trainer["Trainer<br/>tmrl.networking.Trainer"]
        TrainerInterface["TrainerInterface<br/>tmrl.networking.TrainerInterface"]
        TrainingOffline["TrainingOffline<br/>tmrl.training_offline.TrainingOffline"]
        TrainingAgent["TrainingAgent<br/>tmrl.training.TrainingAgent<br/>(SAC/REDQ implementations)"]
        Memory["Memory<br/>tmrl.memory.Memory<br/>(replay buffer)"]
    end
    
    subgraph "Worker Side"
        Worker1["RolloutWorker<br/>tmrl.networking.RolloutWorker"]
        Worker2["RolloutWorker<br/>(additional workers)"]
        ActorModule["ActorModule<br/>tmrl.actor.ActorModule<br/>(policy network)"]
        GenericGymEnv["GenericGymEnv<br/>tmrl.envs.GenericGymEnv"]
        RTGymInterface["rtgym.RealTimeGymInterface<br/>(TM2020Interface variants)"]
    end
    
    CLI -->|instantiates| Server
    CLI -->|instantiates| Trainer
    CLI -->|instantiates| Worker1
    ConfigJSON -.->|configures| Server
    ConfigJSON -.->|configures| Trainer
    ConfigJSON -.->|configures| Worker1
    
    Trainer -->|wraps| TrainerInterface
    TrainerInterface <-->|samples/weights<br/>tlspyo protocol| Server
    
    Worker1 <-->|samples/weights<br/>tlspyo protocol| Server
    Worker2 <-->|samples/weights<br/>tlspyo protocol| Server
    
    Trainer -->|instantiates| TrainingOffline
    TrainingOffline -->|uses| TrainingAgent
    TrainingOffline -->|manages| Memory
    
    Worker1 -->|deploys| ActorModule
    Worker1 -->|interacts with| GenericGymEnv
    GenericGymEnv -->|wraps| RTGymInterface
```

**TMRL Three-Entity Architecture**

TMRL implements a star topology with three types of entities:

1. **Server** ([tmrl/networking.py:106-144]()): Central hub running `tlspyo.Relay` that coordinates communication between trainers and workers. Accepts one trainer connection and multiple worker connections, aggregating experience samples and broadcasting policy updates.

2. **Trainer** ([tmrl/networking.py:332-428]()): Training entity that consumes samples and produces updated policies. Wraps `TrainerInterface` to handle network I/O and `TrainingOffline` to orchestrate the training loop.

3. **RolloutWorker** ([tmrl/networking.py:434-801]()): Actor entity that deploys policies in environments, collects experience samples, and sends them to the server. Can run in standalone mode for deployment without training.

Sources: [tmrl/networking.py:1-801](), [README.md:476-498]()

### Configuration-Driven Instantiation

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigJSON["config.json<br/>User-editable JSON"]
        ConfigConstants["config_constants.py<br/>tmrl.config.config_constants"]
        ConfigObjects["config_objects.py<br/>tmrl.config.config_objects"]
    end
    
    subgraph "PRAGMA Flags (Conditional Logic)"
        PRAGMA_LIDAR["PRAGMA_LIDAR<br/>True if RTGYM_INTERFACE ends with 'LIDAR'"]
        PRAGMA_RNN["PRAGMA_RNN<br/>False (RNN support disabled)"]
        PRAGMA_PROGRESS["PRAGMA_PROGRESS<br/>True if 'LIDARPROGRESS'"]
        ALG_NAME["ALG_NAME<br/>'SAC' or 'REDQSAC'"]
    end
    
    subgraph "Partial Objects (functools.partial)"
        ENV_CLS["ENV_CLS<br/>partial(GenericGymEnv)"]
        MEMORY["MEMORY<br/>partial(MemoryTM*)"]
        AGENT["AGENT<br/>partial(SAC_Agent/REDQ_Agent)"]
        POLICY["POLICY<br/>SquashedGaussian*Actor"]
        TRAINER["TRAINER<br/>partial(TorchTrainingOffline)"]
    end
    
    subgraph "Runtime Instantiation"
        TrainerInstance["Trainer Instance<br/>calls TRAINER()"]
        WorkerInstance["RolloutWorker Instance<br/>calls ENV_CLS(), POLICY()"]
    end
    
    ConfigJSON -->|parsed by| ConfigConstants
    ConfigConstants -->|defines| PRAGMA_LIDAR
    ConfigConstants -->|defines| PRAGMA_RNN
    ConfigConstants -->|defines| PRAGMA_PROGRESS
    ConfigConstants -->|defines| ALG_NAME
    
    PRAGMA_LIDAR -->|selects interface| ConfigObjects
    PRAGMA_RNN -->|selects model| ConfigObjects
    PRAGMA_PROGRESS -->|selects memory| ConfigObjects
    ALG_NAME -->|selects algorithm| ConfigObjects
    
    ConfigObjects -->|creates| ENV_CLS
    ConfigObjects -->|creates| MEMORY
    ConfigObjects -->|creates| AGENT
    ConfigObjects -->|creates| POLICY
    ConfigObjects -->|creates| TRAINER
    
    ENV_CLS -->|instantiated by| WorkerInstance
    POLICY -->|instantiated by| WorkerInstance
    MEMORY -->|instantiated by| TrainerInstance
    AGENT -->|instantiated by| TrainerInstance
    TRAINER -->|instantiated by| TrainerInstance
```

**Configuration System Design**

The configuration system uses a two-layer architecture to enable declarative model/algorithm selection:

- **config_constants.py** ([tmrl/config/config_constants.py:1-131]()): Loads and parses `config.json`, defines PRAGMA flags (e.g., `PRAGMA_LIDAR`, `PRAGMA_RNN`), and computes derived paths for checkpoints, weights, and datasets.

- **config_objects.py** ([tmrl/config/config_objects.py:1-191]()): Uses PRAGMA flags to conditionally construct `functools.partial` objects that defer instantiation. This enables switching between MLP/CNN actors, SAC/REDQ algorithms, and LIDAR/image environments without code changes.

For example, if `RTGYM_INTERFACE="TM20LIDAR"`, then `PRAGMA_LIDAR=True`, which causes `POLICY` to be set to `SquashedGaussianMLPActor` and `MEMORY` to be set to `MemoryTMLidar`. At runtime, when `RolloutWorker` is instantiated, it calls `POLICY(observation_space, action_space)` to create the actual actor.

Sources: [tmrl/config/config_constants.py:1-131](), [tmrl/config/config_objects.py:1-191]()

## Core Components and Data Flow

### Sample Collection Pipeline

```mermaid
flowchart LR
    subgraph "Environment Interaction (RolloutWorker)"
        Reset["reset()<br/>tmrl/networking.py:553-588"]
        Step["step()<br/>tmrl/networking.py:590-629"]
        Act["act()<br/>ActorModule.act_()"]
        EnvStep["env.step(action)<br/>GenericGymEnv"]
    end
    
    subgraph "Sample Processing"
        ObsPreprocess["obs_preprocessor<br/>(extract action buffers)"]
        Compressor["sample_compressor<br/>get_local_buffer_sample_*"]
        LocalBuffer["Buffer.append_sample()<br/>tmrl/networking.py:74-82"]
    end
    
    subgraph "Network Transfer (tlspyo)"
        SendBuffer["send_and_clear_buffer()<br/>tmrl/networking.py:751-759"]
        Endpoint["Endpoint.send()<br/>tlspyo protocol"]
        ServerBuffer["Server aggregation<br/>Relay groups"]
    end
    
    subgraph "Trainer Consumption"
        RetrieveBuffer["retrieve_buffer()<br/>tmrl/networking.py:195-204"]
        AppendMemory["Memory.append_buffer()<br/>decompress samples"]
    end
    
    Reset -->|"obs, info"| ObsPreprocess
    Step -->|action| EnvStep
    EnvStep -->|"obs, rew, terminated, truncated, info"| ObsPreprocess
    ObsPreprocess -->|preprocessed obs| Act
    Act -->|action| Step
    
    ObsPreprocess -->|sample tuple| Compressor
    Compressor -->|compressed sample| LocalBuffer
    LocalBuffer -->|periodic| SendBuffer
    SendBuffer -->|tlspyo.send()| Endpoint
    Endpoint -->|network| ServerBuffer
    ServerBuffer -->|polled by| RetrieveBuffer
    RetrieveBuffer -->|List[Buffer]| AppendMemory
```

**Sample Lifecycle**

1. **Collection** ([tmrl/networking.py:590-629]()): `RolloutWorker.step()` executes `act()` to get an action from `ActorModule`, passes it to `env.step()`, and receives `(obs, rew, terminated, truncated, info)`.

2. **Preprocessing** ([tmrl/config/config_objects.py:69-76]()): `obs_preprocessor` extracts action buffers from observations (real-time RL requires action history in observations due to delays).

3. **Compression** ([tmrl/config/config_objects.py:60-67]()): `sample_compressor` (e.g., `get_local_buffer_sample_lidar`) compresses observations to reduce network overhead. Images are compressed via `cv2.imencode()`, LIDAR arrays are left uncompressed.

4. **Buffering** ([tmrl/networking.py:48-101]()): Samples accumulate in `Buffer.memory` (a Python list) until `send_and_clear_buffer()` is called.

5. **Transfer** ([tmrl/networking.py:751-759]()): Worker sends `Buffer` to server via `tlspyo.Endpoint.send()`. Server aggregates buffers from all workers.

6. **Training** ([tmrl/networking.py:195-204]()): Trainer polls server with `retrieve_buffer()`, which decompresses samples and appends them to replay memory.

Sources: [tmrl/networking.py:434-801](), [tmrl/config/config_objects.py:60-76]()

### Training Loop Architecture

```mermaid
graph TB
    subgraph "Orchestration (TrainingOffline)"
        RunEpoch["run_epoch()<br/>tmrl/training_offline.py:120-213"]
        UpdateBuffer["update_buffer()<br/>retrieve samples from server"]
        TrainStep["train()<br/>call agent.train(batch)"]
        BroadcastModel["update_model()<br/>send weights to server"]
    end
    
    subgraph "Algorithm (TrainingAgent)"
        Train["train(batch)<br/>compute losses, optimize"]
        GetActor["get_actor()<br/>return ActorModule copy"]
    end
    
    subgraph "Memory (TorchMemory)"
        AppendBuffer["append_buffer(buffer)<br/>decompress and store"]
        Sample["sample(batch_size)<br/>random indices"]
        GetTransition["get_transition(item)<br/>reconstruct sample"]
    end
    
    subgraph "Model Components"
        Actor["Actor Network<br/>policy π(a|s)"]
        Critic1["Critic Q1<br/>value function"]
        Critic2["Critic Q2<br/>value function"]
        TargetCritic["Target Critics<br/>Polyak averaged"]
    end
    
    RunEpoch -->|"every update_buffer_interval steps"| UpdateBuffer
    RunEpoch -->|"every step"| TrainStep
    RunEpoch -->|"every update_model_interval steps"| BroadcastModel
    
    UpdateBuffer -->|"Buffer"| AppendBuffer
    TrainStep -->|"request batch"| Sample
    Sample -->|"list of indices"| GetTransition
    GetTransition -->|"batch of transitions"| Train
    
    Train -->|"optimize"| Actor
    Train -->|"optimize"| Critic1
    Train -->|"optimize"| Critic2
    Train -->|"compute targets"| TargetCritic
    
    BroadcastModel -->|"extract weights"| GetActor
```

**Training Orchestration**

The `TrainingOffline` class ([tmrl/training_offline.py:18-213]()) orchestrates the training loop:

1. **Epochs** ([tmrl/training_offline.py:120-213]()): Top-level iteration. After each epoch, the trainer is checkpointed and training metrics can be logged to wandb.

2. **Rounds** ([tmrl/training_offline.py:134-177]()): Within each epoch, multiple rounds execute. Metrics are printed to terminal after each round.

3. **Steps** ([tmrl/training_offline.py:151-164]()): Within each round, multiple training steps call `agent.train(batch)`. Each step samples a batch from memory, computes gradients, and updates the policy/critic networks.

4. **Flow Control** ([tmrl/training_offline.py:143-149]()): Training is throttled by `max_training_steps_per_env_step` to prevent the trainer from consuming all samples before workers can collect more. If ratio is exceeded, training sleeps until new samples arrive.

5. **Model Broadcasting** ([tmrl/training_offline.py:164-172]()): Every `update_model_interval` steps, `interface.broadcast_model()` sends updated `ActorModule` weights to server, which broadcasts to all workers.

Sources: [tmrl/training_offline.py:18-213](), [tmrl/networking.py:236-428]()

## Key Abstractions

### ActorModule Interface

```mermaid
classDiagram
    class ActorModule {
        <<abstract>>
        +observation_space
        +action_space
        +act(obs, test) ndarray
        +act_(obs, test) ndarray
        +save(path)
        +load(path, device)
    }
    
    class TorchActorModule {
        +device
        +to_device(device)
        +act_(obs, test) ndarray
    }
    
    class SquashedGaussianMLPActor {
        +net: MLP
        +mu_layer: Linear
        +log_std_layer: Linear
        +forward(obs, test)
        +act(obs, test)
    }
    
    class SquashedGaussianVanillaCNNActor {
        +net: VanillaCNN
        +mu_layer: Linear
        +log_std_layer: Linear
        +forward(obs, test)
        +act(obs, test)
    }
    
    class MyActorModule {
        +net: VanillaCNN
        +mu_layer: Linear
        +log_std_layer: Linear
        +save(path) JSON
        +load(path, device) MyActorModule
        +forward(obs, test, compute_logprob)
        +act(obs, test) ndarray
    }
    
    ActorModule <|-- TorchActorModule
    TorchActorModule <|-- SquashedGaussianMLPActor
    TorchActorModule <|-- SquashedGaussianVanillaCNNActor
    TorchActorModule <|-- MyActorModule
```

**ActorModule Abstraction**

`ActorModule` ([tmrl/actor.py]()) is the central policy abstraction in TMRL. It defines the interface that workers use to compute actions from observations:

- **act(obs, test)** ([tmrl/actor.py]()): Main inference method. Takes an observation, returns a `numpy.ndarray` action. The `test` flag enables deterministic vs. stochastic behavior.

- **save(path)** and **load(path, device)**: Serialization methods. Default implementation uses `torch.save()`/`torch.load()`, but custom implementations can use JSON (as required by competition rules to avoid pickle security risks).

- **TorchActorModule** ([tmrl/actor.py]()): PyTorch-specific subclass that handles device management and automatic tensor conversion in `act_()`.

Implementations include `SquashedGaussianMLPActor` for LIDAR observations ([tmrl/custom/custom_models.py]()) and `SquashedGaussianVanillaCNNActor` for image observations ([tmrl/custom/custom_models.py]()). Competition participants implement custom `ActorModule` subclasses ([tmrl/tuto/competition/custom_actor_module.py:425-570]()).

Sources: [tmrl/actor.py](), [tmrl/custom/custom_models.py](), [tmrl/tuto/competition/custom_actor_module.py:425-570]()

### TrainingAgent Interface

```mermaid
classDiagram
    class TrainingAgent {
        <<abstract>>
        +observation_space
        +action_space
        +device
        +train(batch) dict
        +get_actor() ActorModule
    }
    
    class SpinupSacAgent {
        +model: ActorCritic
        +model_target: ActorCritic
        +gamma: float
        +polyak: float
        +alpha: float
        +q_params: Iterator
        +pi_optimizer: Adam
        +q_optimizer: Adam
        +train(batch) dict
        +get_actor() ActorModule
    }
    
    class REDQSACAgent {
        +model: ActorCritic
        +model_target: ActorCritic
        +gamma: float
        +polyak: float
        +alpha: float
        +n: int
        +m: int
        +q_updates_per_policy_update: int
        +train(batch) dict
        +get_actor() ActorModule
    }
    
    class SACTrainingAgent {
        +model: VanillaCNNActorCritic
        +model_target: VanillaCNNActorCritic
        +model_nograd: ActorCritic
        +pi_optimizer: Adam
        +q_optimizer: Adam
        +train(batch) dict
        +get_actor() MyActorModule
    }
    
    TrainingAgent <|-- SpinupSacAgent
    TrainingAgent <|-- REDQSACAgent
    TrainingAgent <|-- SACTrainingAgent
```

**TrainingAgent Abstraction**

`TrainingAgent` ([tmrl/training.py]()) encapsulates RL training algorithms. Required methods:

- **train(batch)** ([tmrl/training.py]()): Takes a batch of transitions `(obs, act, rew, obs2, terminated, truncated)`, computes losses, performs gradient descent, and returns a dictionary of metrics for logging.

- **get_actor()** ([tmrl/training.py]()): Returns a copy of the current `ActorModule` without gradients, suitable for broadcasting to workers.

TMRL provides `SpinupSacAgent` ([tmrl/custom/custom_algorithms.py]()) implementing Soft Actor-Critic and `REDQSACAgent` ([tmrl/custom/custom_algorithms.py]()) implementing REDQ-SAC. The competition tutorial shows how to implement a custom `SACTrainingAgent` ([tmrl/tuto/competition/custom_actor_module.py:646-790]()).

Sources: [tmrl/training.py](), [tmrl/custom/custom_algorithms.py](), [tmrl/tuto/competition/custom_actor_module.py:646-790]()

### Memory and Replay Buffer

```mermaid
classDiagram
    class Memory {
        <<abstract>>
        +__len__()
        +append(buffer)
        +sample() Tuple
    }
    
    class TorchMemory {
        <<abstract>>
        +memory_size: int
        +batch_size: int
        +sample_preprocessor: callable
        +device: str
        +data: List[List]
        +append_buffer(buffer)
        +sample() Tuple
        +get_transition(item) Tuple
        +collate_torch(batch) Tuple
    }
    
    class MemoryTM {
        +imgs_obs: int
        +act_buf_len: int
        +min_samples: int
        +__load_data(data)
        +sample_indices(batch_size) List
        +append_buffer(buffer)
        +get_transition(item) Tuple
    }
    
    class MemoryTMLidar {
        +get_transition(item) Tuple
    }
    
    class MemoryTMLidarProgress {
        +get_transition(item) Tuple
    }
    
    class MemoryTMFull {
        +get_transition(item) Tuple
    }
    
    Memory <|-- TorchMemory
    TorchMemory <|-- MemoryTM
    MemoryTM <|-- MemoryTMLidar
    MemoryTM <|-- MemoryTMLidarProgress
    MemoryTM <|-- MemoryTMFull
```

**Memory Abstraction**

`Memory` ([tmrl/memory.py]()) manages replay buffers for experience storage and sampling:

- **append(buffer)** ([tmrl/memory.py]()): Adds samples from a `Buffer` to the replay memory. Decompresses observations (reverses the compression applied by workers).

- **sample()** ([tmrl/memory.py]()): Returns a batch of transitions for training. Samples random indices, reconstructs samples via `get_transition()`, applies optional `sample_preprocessor` for data augmentation, and converts to device tensors via `collate_torch()`.

- **TorchMemory** ([tmrl/memory.py]()): PyTorch-specific base class that stores data as lists of lists (`self.data[0]` for indices, `self.data[1]` for actions, etc.) enabling efficient FIFO eviction by slicing.

- **MemoryTM** ([tmrl/custom/custom_memories.py]()): TrackMania-specific base class that handles action/image history reconstruction and Episode-Of-Episode (EOE) boundary detection to prevent invalid cross-episode transitions.

Specialized implementations include `MemoryTMLidar` for LIDAR observations, `MemoryTMLidarProgress` for LIDAR with track progress, and `MemoryTMFull` for raw screenshots.

Sources: [tmrl/memory.py](), [tmrl/custom/custom_memories.py]()

## TrackMania Integration

The TrackMania example pipeline integrates with the game through several layers:

| Layer | Component | Description | Files |
|-------|-----------|-------------|-------|
| **Game** | TrackMania 2020 | Racing game providing visual environment | External |
| **Plugin** | OpenPlanet TMRL_GrabData.op | Socket server on port 9000 extracting game state (position, velocity) | [setup.py:97-100]() |
| **Client** | TM2020OpenPlanetClient | Parses JSON from socket, provides `retrieve_data()` | [tmrl/custom/tm/tm_gym_interfaces.py]() |
| **Interface** | TM2020Interface / TM2020InterfaceLidar / TM2020InterfaceLidarProgress | Implements `rtgym.RealTimeGymInterface`, defines observation/action spaces, reward computation | [tmrl/custom/tm/tm_gym_interfaces.py]() |
| **Wrapper** | GenericGymEnv | Wraps rtgym interface as standard Gymnasium environment | [tmrl/envs.py]() |
| **Control** | vgamepad | Virtual gamepad for analog action execution | External library |

The `TM2020Interface` variants provide different observation modes:
- **TM20FULL**: Full screenshots (64x64 grayscale by default) + speed, gear, RPM
- **TM20LIDAR**: 19-beam LIDAR computed from black border detection + speed
- **TM20LIDARPROGRESS**: LIDAR + speed + track completion percentage

The reward function uses demonstration-based learning: a `reward.pkl` file contains an array of 3D checkpoints spaced 0.1m apart along a recorded trajectory. At each timestep, reward equals the distance to the nearest forward checkpoint, incentivizing progress along the track.

Sources: [README.md:154-451](), [tmrl/custom/tm/tm_gym_interfaces.py](), [setup.py:77-108]()

---

