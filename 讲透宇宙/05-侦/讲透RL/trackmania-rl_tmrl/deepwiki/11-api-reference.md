<!-- source: DeepWiki mcp.deepwiki.com · repo trackmania-rl/tmrl · page 11 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [tmrl/actor.py](tmrl/actor.py)
- [tmrl/config/config_constants.py](tmrl/config/config_constants.py)
- [tmrl/config/config_objects.py](tmrl/config/config_objects.py)
- [tmrl/memory.py](tmrl/memory.py)
- [tmrl/networking.py](tmrl/networking.py)
- [tmrl/training.py](tmrl/training.py)
- [tmrl/util.py](tmrl/util.py)
- [tmrl/wrappers.py](tmrl/wrappers.py)

</details>



This document provides a technical reference for the core TMRL classes, interfaces, and utility functions. It covers the abstract base classes that define the framework's extension points, the concrete networking and training components, and essential utilities for building custom pipelines.

For implementation tutorials, see [Building Custom Pipelines](#9). For TrackMania-specific implementations, see [Environment Classes](#11.6). For detailed training algorithm documentation, see [Training System](#6).

## API Architecture Overview

TMRL's API is organized into three layers: **abstract interfaces** that define extension points, **distributed networking components** that implement the client-server architecture, and **training components** that orchestrate the learning process.

```mermaid
graph TB
    subgraph "Abstract Interfaces Layer"
        ActorModule["ActorModule<br/>tmrl.actor"]
        TrainingAgent["TrainingAgent<br/>tmrl.training"]
        Memory["Memory<br/>tmrl.memory"]
    end
    
    subgraph "Networking Layer"
        Server["Server<br/>tmrl.networking"]
        TrainerInterface["TrainerInterface<br/>tmrl.networking"]
        RolloutWorker["RolloutWorker<br/>tmrl.networking"]
        Buffer["Buffer<br/>tmrl.networking"]
    end
    
    subgraph "Training Layer"
        TrainingOffline["TrainingOffline<br/>tmrl.training_offline"]
        TorchMemory["TorchMemory<br/>tmrl.memory"]
        TorchActorModule["TorchActorModule<br/>tmrl.actor"]
    end
    
    subgraph "Configuration Layer"
        ConfigConstants["config_constants.py<br/>Load config.json"]
        ConfigObjects["config_objects.py<br/>Instantiate partials"]
    end
    
    subgraph "Utilities"
        CollateUtil["collate_torch<br/>tmrl.util"]
        PartialUtil["partial<br/>tmrl.util"]
        SerializationUtil["dump/load<br/>tmrl.util"]
    end
    
    RolloutWorker -->|"uses"| ActorModule
    RolloutWorker -->|"sends samples to"| Server
    Server -->|"aggregates to"| TrainerInterface
    TrainerInterface -->|"provides buffers to"| Memory
    TrainerInterface -->|"broadcasts"| ActorModule
    
    TrainingOffline -->|"orchestrates"| TrainingAgent
    TrainingOffline -->|"manages"| Memory
    TrainingAgent -->|"returns"| ActorModule
    
    TorchMemory -.->|"implements"| Memory
    TorchActorModule -.->|"implements"| ActorModule
    
    ConfigObjects -->|"reads"| ConfigConstants
    ConfigObjects -->|"creates partials for"| TrainingOffline
    ConfigObjects -->|"creates partials for"| Memory
    ConfigObjects -->|"creates partials for"| ActorModule
    
    RolloutWorker -->|"uses"| PartialUtil
    Memory -->|"uses"| CollateUtil
    TrainingOffline -->|"uses"| SerializationUtil
    
    style ActorModule fill:#f9f9f9
    style TrainingAgent fill:#f9f9f9
    style Memory fill:#f9f9f9
```

**Sources:** [tmrl/actor.py:1-153](), [tmrl/training.py:1-48](), [tmrl/memory.py:1-216](), [tmrl/networking.py:1-1239](), [tmrl/config/config_objects.py:1-191]()

## Core Abstract Interfaces

TMRL defines three primary abstract base classes that serve as extension points for custom implementations:

| Interface | Purpose | Key Methods | Implementations |
|-----------|---------|-------------|-----------------|
| `ActorModule` | Policy network interface for action selection | `act()`, `save()`, `load()` | `TorchActorModule`, custom actors |
| `TrainingAgent` | Training algorithm interface | `train()`, `get_actor()` | `SpinupSacAgent`, `REDQSACAgent` |
| `Memory` | Replay buffer interface | `append_buffer()`, `sample()`, `get_transition()` | `TorchMemory`, `MemoryTM*` |

### ActorModule Interface

The `ActorModule` abstract class defines the interface for policy networks deployed by `RolloutWorker`. All implementations must provide action selection, serialization, and device management.

```mermaid
classDiagram
    class ActorModule {
        <<abstract>>
        +observation_space
        +action_space
        +__init__(observation_space, action_space)
        +act(obs, test)* abstract
        +act_(obs, test)
        +save(path)
        +load(path, device)
        +to_device(device)
    }
    
    class TorchActorModule {
        +device
        +__init__(observation_space, action_space, device)
        +save(path)
        +load(path, device)
        +act_(obs, test)
        +to(device)
        +to_device(device)
    }
    
    class CustomActor {
        +forward()
        +act(obs, test)
    }
    
    ActorModule <|-- TorchActorModule
    TorchActorModule <|-- CustomActor
    torch_nn_Module <|-- TorchActorModule
    
    note for ActorModule "RolloutWorker calls act_() which:\n1. Collates obs (TorchActorModule only)\n2. Calls act()\n3. Returns numpy action"
    note for TorchActorModule "Inherits from both ActorModule\nand torch.nn.Module\nProvides torch-specific save/load"
```

**Key Attributes:**
- `observation_space` (gymnasium.spaces.Space): Environment observation space
- `action_space` (gymnasium.spaces.Space): Environment action space

**Required Methods:**

**`act(obs, test=False)`** - [tmrl/actor.py:88-99]()
- Must compute an action from an observation
- Args: `obs` (object) - observation; `test` (bool) - True at test time
- Returns: `numpy.array` - action
- For `TorchActorModule`, receives batched torch tensors on `device`

**`save(path)`** - [tmrl/actor.py:30-46]()
- Must save the actor to a binary file
- Default implementation uses `pickle.dump()`
- For `TorchActorModule`, uses `torch.save(state_dict())`

**`load(path, device)`** - [tmrl/actor.py:48-71]()
- Must load and return an actor instance
- Default implementation uses `pickle.load()`
- For `TorchActorModule`, uses `load_state_dict(torch.load())`

**`to_device(device)`** - [tmrl/actor.py:73-85]()
- Must move relevant attributes to the specified device
- Default implementation is a no-op returning `self`
- For `TorchActorModule`, calls `torch.nn.Module.to()`

**Sources:** [tmrl/actor.py:11-153]()

### TorchActorModule

`TorchActorModule` is a partial implementation that combines `ActorModule` with `torch.nn.Module`, providing PyTorch-specific serialization and device management.

**Key Features:**
- Automatically collates observations to `device` before calling `act()`
- Implements `save()` using `torch.save(state_dict())`
- Implements `load()` using `load_state_dict()`
- Wraps `act()` calls with `torch.no_grad()` context

**Implementation Pattern:**
```python
class MyActor(TorchActorModule):
    def __init__(self, observation_space, action_space, device="cpu"):
        super().__init__(observation_space, action_space, device)
        # Define torch.nn layers here
        
    def forward(self, obs):
        # Neural network forward pass
        return action_distribution
        
    def act(self, obs, test=False):
        # obs is already a batched torch tensor on self.device
        # Must return numpy array (batch will be removed by act_())
        pi = self(obs)
        action = pi.sample() if not test else pi.mean
        return action.cpu().numpy()[0]
```

**Sources:** [tmrl/actor.py:105-153]()

### TrainingAgent Interface

The `TrainingAgent` abstract class defines the interface for training algorithms. Implementations must provide gradient updates and return the current policy.

```mermaid
classDiagram
    class TrainingAgent {
        <<abstract>>
        +observation_space
        +action_space
        +device
        +__init__(observation_space, action_space, device)
        +train(batch)* abstract
        +get_actor()* abstract
    }
    
    class SpinupSacAgent {
        +model_nograd
        +model
        +alpha
        +train(batch)
        +get_actor()
    }
    
    class REDQSACAgent {
        +q_ensemble
        +n: int
        +m: int
        +utd_ratio: int
        +train(batch)
        +get_actor()
    }
    
    TrainingAgent <|-- SpinupSacAgent
    TrainingAgent <|-- REDQSACAgent
    
    note for TrainingAgent "Called by TrainingOffline.training_step()\nReceives batch from Memory.sample()"
    note for SpinupSacAgent "SAC implementation from Spinup\nSingle actor, two Q-networks"
    note for REDQSACAgent "REDQ-SAC with N Q-networks\nSamples M for target computation"
```

**Key Attributes:**
- `observation_space` (gymnasium.spaces.Space): Environment observation space
- `action_space` (gymnasium.spaces.Space): Environment action space
- `device` (str): Device for training (e.g., "cuda:0" or "cpu")

**Required Methods:**

**`train(batch)`** - [tmrl/training.py:24-35]()
- Must execute a training step using the provided batch
- Args: `batch` - tuple of batched tensors `(prev_obs, act, rew, obs, terminated, truncated)`
- Returns: `dict` - metrics for logging (e.g., {"loss_actor": 0.5})
- Called once per training step by `TrainingOffline`

**`get_actor()`** - [tmrl/training.py:37-45]()
- Must return the current `ActorModule` to broadcast to workers
- Returns: `ActorModule` - policy to deploy
- Called every `update_model_interval` rounds by `TrainingOffline`

**Sources:** [tmrl/training.py:1-48]()

### Memory Interface

The `Memory` abstract class defines the interface for replay buffers. Implementations must handle sample storage, retrieval, and batching.

```mermaid
classDiagram
    class Memory {
        <<abstract>>
        +device: str
        +nb_steps: int
        +batch_size: int
        +memory_size: int
        +data: list
        +__init__(device, nb_steps, ...)
        +append_buffer(buffer)* abstract
        +get_transition(item)* abstract
        +collate(batch, device)* abstract
        +__len__()* abstract
        +sample()
        +sample_indices()
        +__getitem__(item)
        +__iter__()
    }
    
    class TorchMemory {
        +collate(batch, device)
    }
    
    class MemoryTM {
        +imgs_obs: int
        +act_buf_len: int
        +data: List[List]
        +append_buffer(buffer)
        +get_transition(item)
        +__len__()
    }
    
    class MemoryTMLidar {
        +get_transition(item)
    }
    
    class MemoryTMFull {
        +get_transition(item)
    }
    
    Memory <|-- TorchMemory
    TorchMemory <|-- MemoryTM
    MemoryTM <|-- MemoryTMLidar
    MemoryTM <|-- MemoryTMFull
    
    note for Memory "Stores samples in self.data\nProvides iteration via __iter__()\nYields nb_steps batches per epoch"
    note for TorchMemory "Implements collate() using\ncollate_torch utility"
    note for MemoryTM "Base for TrackMania memories\nStores decomposed samples"
```

**Key Attributes:**
- `device` (str): Device to collate batched tensors to
- `nb_steps` (int): Number of batches to yield per iteration
- `batch_size` (int): Size of each batch
- `memory_size` (int): Maximum capacity (FIFO eviction)
- `data` (list): Internal storage for samples
- `sample_preprocessor` (callable): Optional data augmentation function
- `crc_debug` (bool): Enable CRC debugging of the pipeline

**Required Methods:**

**`append_buffer(buffer)`** - [tmrl/memory.py:92-99]()
- Must append samples from a `Buffer` object to the memory
- Args: `buffer` (tmrl.networking.Buffer) - buffer of samples to append
- Typically called by `TrainingOffline` after receiving samples from `TrainerInterface`

**`get_transition(item)`** - [tmrl/memory.py:113-125]()
- Must return a single transition at index `item`
- Args: `item` (int) - index of the sample to retrieve
- Returns: tuple `(prev_obs, act, rew, obs, terminated, truncated, info)`
- Must handle history reconstruction for temporal observations
- Must handle episode boundaries (EOE flags)

**`collate(batch, device)`** - [tmrl/memory.py:128-148]()
- Must collate a list of transitions into batched tensors
- Args: `batch` (list) - list of `(prev_obs, act, rew, obs, terminated, truncated)` tuples; `device` - target device
- Returns: tuple of 6 tensors collated on `device`
- For `TorchMemory`, implemented as `collate_torch(batch, device)`

**`__len__()`** - [tmrl/memory.py:102-110]()
- Must return the current number of samples in memory
- Used by `sample_indices()` to generate random indices

**Helper Methods:**

**`sample()`** - [tmrl/memory.py:150-154]()
- Generates `batch_size` random indices, retrieves transitions, collates, and returns batch
- Used by `__iter__()` to yield batches

**`sample_indices()`** - [tmrl/memory.py:176-177]()
- Generates `batch_size` random indices in range `[0, len(self)-1]`
- Override for custom sampling strategies (e.g., prioritized replay)

**`__getitem__(item)`** - [tmrl/memory.py:164-174]()
- Retrieves transition at `item`, applies CRC debugging and preprocessing
- Converts `terminated` and `truncated` to float32

**`__iter__()`** - [tmrl/memory.py:87-89]()
- Yields `nb_steps` batches by calling `sample()` repeatedly
- Used by `TrainingOffline` to iterate over training steps

**Sources:** [tmrl/memory.py:34-216]()

### TorchMemory

`TorchMemory` is a partial implementation that provides PyTorch-specific collation using `collate_torch`.

**Key Feature:**
- Implements `collate()` by delegating to `collate_torch(batch, device)` - [tmrl/memory.py:214-215]()
- `collate_torch` recursively converts nested structures with numpy arrays into batched torch tensors

**Sources:** [tmrl/memory.py:180-216](), [tmrl/util.py:41-60]()

## Networking Components

The networking layer implements TMRL's distributed client-server architecture using the `tlspyo` library for secure Python object transfer.

### Component Relationships

```mermaid
graph LR
    subgraph "Worker Machines"
        RW1["RolloutWorker<br/>collect samples"]
        RW2["RolloutWorker<br/>collect samples"]
    end
    
    subgraph "Server Machine"
        Server["Server<br/>tlspyo.Relay<br/>port 55555"]
        ServerBuffers["buffers: List[Buffer]<br/>max BUFFERS_MAXLEN"]
    end
    
    subgraph "Trainer Machine"
        TrainerInterface["TrainerInterface<br/>tlspyo.Endpoint<br/>group: trainers"]
        Trainer["Trainer<br/>orchestrates training"]
    end
    
    RW1 -->|"send_and_clear_buffer()<br/>Buffer object"| Server
    RW2 -->|"send_and_clear_buffer()<br/>Buffer object"| Server
    Server -->|"aggregate"| ServerBuffers
    ServerBuffers -->|"retrieve_buffer()"| TrainerInterface
    TrainerInterface -->|"broadcast_model(actor)<br/>binary .tmod file"| Server
    Server -->|"broadcast to workers group"| RW1
    Server -->|"broadcast to workers group"| RW2
    RW1 -->|"update_actor_weights()"| RW1
    RW2 -->|"update_actor_weights()"| RW2
    
    TrainerInterface -->|"provides buffers to"| Trainer
    Trainer -->|"calls broadcast_model()"| TrainerInterface
```

**Sources:** [tmrl/networking.py:106-429]()

### Buffer

The `Buffer` class is a simple container for training samples used by `Server`, `RolloutWorker`, and `TrainerInterface`.

**Class Definition:** [tmrl/networking.py:48-101]()

**Attributes:**
- `memory` (list): List of samples, each a tuple `(act, obs, rew, terminated, truncated, info)`
- `maxlen` (int): Maximum buffer length (default: `cfg.BUFFERS_MAXLEN`)
- `stat_train_return` (float): Cumulative training episode return
- `stat_test_return` (float): Cumulative test episode return
- `stat_train_steps` (int): Number of steps in training episode
- `stat_test_steps` (int): Number of steps in test episode

**Key Methods:**
- `append_sample(sample)` - [tmrl/networking.py:74-82](): Appends a sample and enforces `maxlen`
- `clear()` - [tmrl/networking.py:84-88](): Clears samples but preserves statistics
- `__iadd__(other)` - [tmrl/networking.py:93-100](): Merges another buffer's samples and statistics
- `clip_to_maxlen()` - [tmrl/networking.py:68-72](): Discards oldest samples if over `maxlen`

**Sources:** [tmrl/networking.py:48-101]()

### Server

The `Server` class implements the central communication hub using `tlspyo.Relay`. It accepts connections from workers and trainers, aggregates samples, and broadcasts updated weights.

**Class Definition:** [tmrl/networking.py:106-145]()

**Constructor:** [tmrl/networking.py:114-144]()
```python
Server(
    port=cfg.PORT,
    password=cfg.PASSWORD,
    local_port=cfg.LOCAL_PORT_SERVER,
    header_size=cfg.HEADER_SIZE,
    security=cfg.SECURITY,
    keys_dir=cfg.CREDENTIALS_DIRECTORY,
    max_workers=cfg.NB_WORKERS
)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `port` | int | Public port for external connections (default: 55555) |
| `password` | str | Password for authentication |
| `local_port` | int | Port for local communication with `tlspyo` daemon |
| `header_size` | int | Header size in bytes for message framing |
| `security` | str | Security mode: `None` or `"TLS"` |
| `keys_dir` | str | Directory for TLS credentials |
| `max_workers` | int | Maximum number of accepted workers |

**Implementation:**
- Creates a `tlspyo.Relay` with two groups: `"trainers"` (max 1) and `"workers"` (max `max_workers`)
- The relay automatically handles message routing between groups
- Samples sent by workers are aggregated and forwarded to the trainer
- Models broadcast by the trainer are forwarded to all workers

**Sources:** [tmrl/networking.py:106-145]()

### TrainerInterface

The `TrainerInterface` class connects the trainer to the server using `tlspyo.Endpoint`. It retrieves aggregated sample buffers and broadcasts updated actor weights.

**Class Definition:** [tmrl/networking.py:150-205]()

**Constructor:** [tmrl/networking.py:156-184]()
```python
TrainerInterface(
    server_ip=None,
    server_port=cfg.PORT,
    password=cfg.PASSWORD,
    local_com_port=cfg.LOCAL_PORT_TRAINER,
    header_size=cfg.HEADER_SIZE,
    max_buf_len=cfg.BUFFER_SIZE,
    security=cfg.SECURITY,
    keys_dir=cfg.CREDENTIALS_DIRECTORY,
    hostname=cfg.HOSTNAME,
    model_path=cfg.MODEL_PATH_TRAINER
)
```

**Key Methods:**

**`broadcast_model(model)`** - [tmrl/networking.py:185-193]()
- Broadcasts the actor's weights to all connected workers
- Args: `model` (ActorModule) - policy to broadcast
- Implementation:
  1. Saves model to `self.model_path` using `model.save()`
  2. Reads binary file contents
  3. Broadcasts bytes to `"workers"` group via `self.__endpoint.broadcast()`

**`retrieve_buffer()`** - [tmrl/networking.py:195-204]()
- Retrieves and aggregates all available buffers from the server
- Returns: `Buffer` - aggregated buffer from all workers
- Implementation:
  1. Calls `self.__endpoint.receive_all()` to get list of buffers
  2. Aggregates buffers using `+=` operator
  3. Calls `self.__endpoint.notify()` to retrieve everything

**Sources:** [tmrl/networking.py:150-205]()

### Trainer

The `Trainer` class is the high-level training entity that orchestrates the training loop. It creates a `TrainerInterface` and runs the main training loop with checkpointing and optional wandb integration.

**Class Definition:** [tmrl/networking.py:332-429]()

**Constructor:** [tmrl/networking.py:339-389]()
```python
Trainer(
    training_cls=cfg_obj.TRAINER,
    server_ip=cfg.SERVER_IP_FOR_TRAINER,
    server_port=cfg.PORT,
    password=cfg.PASSWORD,
    checkpoint_path=cfg.CHECKPOINT_PATH,
    dump_run_instance_fn=None,
    load_run_instance_fn=None,
    updater_fn=None,
    # ... additional networking parameters
)
```

**Key Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `training_cls` | type | Training class (e.g., `partial(TorchTrainingOffline, ...)`) |
| `server_ip` | str | IP address of the central server |
| `checkpoint_path` | str | Path for checkpointing (None = no checkpointing) |
| `dump_run_instance_fn` | callable | Custom serializer (None = pickle.dump) |
| `load_run_instance_fn` | callable | Custom deserializer (None = pickle.load) |
| `updater_fn` | callable | Update checkpoints with new arguments |

**Key Methods:**

**`run()`** - [tmrl/networking.py:391-400]()
- Runs training loop without wandb
- Calls `iterate_epochs()` generator to checkpoint every epoch
- Loads checkpoint if `checkpoint_path` exists

**`run_with_wandb(entity, project, run_id, key=None)`** - [tmrl/networking.py:402-428]()
- Runs training loop with wandb logging
- Args: `entity` (str) - wandb entity; `project` (str) - wandb project; `run_id` (str) - run name; `key` (str) - wandb API key
- Initializes wandb with config from `partial_to_dict(training_cls)`
- Logs metrics from each epoch to wandb

**Training Loop:** [tmrl/networking.py:236-284]()

The `iterate_epochs()` generator implements the core training loop:
1. Load or create a `training_cls` instance from checkpoint
2. For each epoch, call `run_instance.run_epoch(interface)`
3. Checkpoint every `epochs_between_checkpoints` epochs
4. Yield statistics for logging

**Sources:** [tmrl/networking.py:207-429]()

### RolloutWorker

The `RolloutWorker` class deploys the policy in the environment, collects samples, and communicates with the server. It can run in standalone mode (no server connection) or connected mode.

**Class Definition:** [tmrl/networking.py:434-1239]()

**Constructor:** [tmrl/networking.py:441-536]()
```python
RolloutWorker(
    env_cls,
    actor_module_cls,
    sample_compressor=None,
    device="cpu",
    max_samples_per_episode=np.inf,
    model_path=cfg.MODEL_PATH_WORKER,
    obs_preprocessor=None,
    crc_debug=False,
    model_history=cfg.MODEL_HISTORY,
    standalone=False,
    server_ip=None,
    server_port=cfg.PORT,
    password=cfg.PASSWORD,
    # ... additional parameters
)
```

**Key Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `env_cls` | type | Environment class (e.g., `partial(GenericGymEnv, ...)`) |
| `actor_module_cls` | type | Actor class (e.g., `partial(SquashedGaussianMLPActor, ...)`) |
| `sample_compressor` | callable | Function to compress samples before sending |
| `device` | str | Device for inference ("cpu" or "cuda:0") |
| `obs_preprocessor` | callable | Function to preprocess observations |
| `crc_debug` | bool | Enable CRC debugging |
| `standalone` | bool | If True, do not connect to server |

**Key Attributes:**
- `env` (GenericGymEnv): Environment instance
- `actor` (ActorModule): Policy instance
- `buffer` (Buffer): Local sample buffer
- `__endpoint` (tlspyo.Endpoint): Connection to server (None if standalone)

**Core Methods:**

**`act(obs, test=False)`** - [tmrl/networking.py:537-551]()
- Selects an action using the actor
- Applies `obs_preprocessor` if provided (commented out in current implementation)
- Calls `self.actor.act_(obs, test)`

**`reset(collect_samples)`** - [tmrl/networking.py:553-588]()
- Resets the environment and collects the initial transition
- Args: `collect_samples` (bool) - whether to buffer the sample
- Returns: `(obs, info)` tuple
- Handles real-time environments with `default_action`

**`step(obs, test, collect_samples, last_step=False)`** - [tmrl/networking.py:590-629]()
- Performs a full RL transition: obs → act → new_obs, rew, terminated, truncated
- Args: `obs` - current observation; `test` (bool) - test mode; `collect_samples` (bool) - buffer sample; `last_step` (bool) - force truncation
- Returns: `(new_obs, rew, terminated, truncated, info)`
- Applies `sample_compressor` if provided

**Episode Collection Methods:**

**`collect_train_episode(max_samples=None)`** - [tmrl/networking.py:631-657]()
- Collects one training episode (reset → terminated/truncated)
- Stores samples in `self.buffer` with `collect_samples=True`
- Updates `buffer.stat_train_return` and `buffer.stat_train_steps`

**`run_episode(max_samples=None, train=False)`** - [tmrl/networking.py:676-701]()
- Collects one episode without storing samples (for testing)
- Args: `train` (bool) - if True, uses training mode (exploration)
- Updates `buffer.stat_test_return` and `buffer.stat_test_steps`

**`run_episodes(max_samples_per_episode=None, nb_episodes=np.inf, train=False)`** - [tmrl/networking.py:659-674]()
- Runs multiple episodes using `run_episode()`
- Used for deployment/evaluation

**Networking Methods:**

**`send_and_clear_buffer()`** - [tmrl/networking.py:897-911]()
- Sends `self.buffer` to the server and clears it
- No-op if standalone mode

**`update_actor_weights(verbose=True, blocking=False)`** - [tmrl/networking.py:913-960]()
- Checks for and applies updated actor weights from server
- Args: `verbose` (bool) - log messages; `blocking` (bool) - wait for update
- Returns: int - number of models received
- Saves model history if `model_history > 0`

**`ignore_actor_weights()`** - [tmrl/networking.py:962-967]()
- Discards available actor weights without applying them
- Used by expert workers

**High-Level APIs:**

**`run(test_episode_interval=0, nb_episodes=np.inf, verbose=True, expert=False)`** - [tmrl/networking.py:703-757]()
- Runs the worker for `nb_episodes` episodes
- Automatically sends buffers and updates weights between episodes
- Args: `test_episode_interval` (int) - test episode frequency; `expert` (bool) - expert mode (no weight updates)

**`run_synchronous(...)`** - [tmrl/networking.py:759-895]()
- Synchronous collection for fast-stepping environments
- Collects `initial_steps` before first model update
- Then maintains `max_steps_per_update` ratio

**Sources:** [tmrl/networking.py:434-1239]()

## Utility Functions

TMRL provides several utility functions for tensor operations, serialization, and configuration management.

### Tensor Utilities

**`collate_torch(batch, device=None)`** - [tmrl/util.py:41-60]()

Converts a batch of nested structures with numpy arrays into batched torch tensors.

```python
# Example usage:
batch = [(obs1, act1, rew1, ...), (obs2, act2, rew2, ...), ...]
batched_tensors = collate_torch(batch, device="cuda:0")
# batched_tensors has the same nested structure with batched torch tensors as leaves
```

**Implementation:**
- Recursively traverses nested structures (Sequence, Mapping)
- Converts numpy arrays to torch tensors
- Stacks tensors along a new batch dimension (dim 0)
- Moves all tensors to the specified device
- Handles `__torch_tensor__` protocol for custom types

**Sources:** [tmrl/util.py:41-60]()

### Configuration Utilities

**`partial(func, *args, **kwargs)`** - [tmrl/util.py:91-99]()

Enhanced version of `functools.partial` that supports nested partials and default value insertion.

```python
# Example usage:
from tmrl.util import partial

# Create partial with some arguments
env_cls = partial(GenericGymEnv, id="real-time-gym-v1")

# Nested partials automatically resolve defaults
trainer = partial(TorchTrainingOffline, env_cls=env_cls)
# env_cls will be instantiated with proper defaults from TorchTrainingOffline's signature
```

**Key Features:**
- If a keyword argument is itself a `partial(default)` (no function specified), the outer `partial` inserts the appropriate default from its signature
- Enables declarative configuration with deferred instantiation

**`partial_to_dict(p, version="3")`** - [tmrl/util.py:105-120]()

Converts a `partial` object to a dictionary for wandb logging.

**Output Format:**
```python
{
    "+": "module.path:ClassName",  # Function identifier
    "arg1": value1,
    "arg2": value2,
    "nested": {"+": "module:Class", "arg": val},  # Nested partials
    "__format_version__": "3"
}
```

**`partial_from_args(func, kwargs)`** - [tmrl/util.py:136-153]()

Creates a `partial` from a function and a flat dictionary of arguments (used for CLI overrides).

**Example:**
```python
kwargs = {
    "env_cls.id": "custom-env",
    "memory_cls.batch_size": "128",
    "lr_actor": "0.0001"
}
trainer = partial_from_args(TorchTrainingOffline, kwargs)
```

**Sources:** [tmrl/util.py:87-153]()

### Serialization Utilities

**`dump(obj, path)`** - [tmrl/util.py:193-199]()

Atomically pickles an object to disk.

**Implementation:**
- Writes to a temporary file first
- Uses `os.replace()` for atomic rename (prevents corruption)
- Wraps in `DelayInterrupt()` context to handle SIGINT/SIGTERM gracefully

**`load(path)`** - [tmrl/util.py:202-204]()

Loads a pickled object from disk.

**`save_json(d, path)` / `load_json(path)`** - [tmrl/util.py:207-214]()

JSON serialization with proper encoding and formatting.

**Sources:** [tmrl/util.py:193-214]()

### Git Information

**`git_info(path=None)`** - [tmrl/util.py:167-187]()

Extracts git repository information for reproducibility.

**Returns:**
```python
{
    "url": "https://github.com/...",  # GitHub commit URL
    "rev": "abc123...",               # Commit hash
    "count": 42,                      # Number of commits
    "status": "M file.py\n...",       # Uncommitted changes
    "desc": "v0.7.1-5-gabc123",       # Git describe output
    "date": "2024-01-15T10:30:00Z",   # Commit date
    "message": "..."                  # Commit message
}
```

**Sources:** [tmrl/util.py:159-187]()

### Cached Property

**`cached_property`** - [tmrl/util.py:67-83]()

A decorator similar to `@property` but caches the result and excludes it from pickling.

```python
class MyClass:
    @cached_property
    def expensive_computation(self):
        # This is only computed once and cached
        return compute_something()
```

**Implementation:**
- Stores cached values keyed by instance id
- Uses `weakref` to automatically clean up when instance is garbage collected
- Attributes are not stored in `__dict__`, so they're excluded from pickle

**Sources:** [tmrl/util.py:67-83]()

### Signal Handling

**`DelayInterrupt`** - [tmrl/util.py:220-239]()

Context manager that delays SIGINT/SIGTERM until critical sections complete.

```python
with DelayInterrupt():
    # Critical section (e.g., saving checkpoint)
    dump(obj, path)
# Raises KeyboardInterrupt here if signal was received
```

**Used by:** `dump()` to ensure atomic writes

**Sources:** [tmrl/util.py:220-239]()

## Configuration System

TMRL's configuration system loads settings from `config.json` and creates `partial` objects for deferred instantiation.

### Configuration Loading Flow

```mermaid
graph TB
    ConfigJSON["config.json<br/>~/TmrlData/config/config.json"]
    
    subgraph "config_constants.py"
        LoadJSON["json.load(CONFIG_FILE)"]
        Constants["Module-level constants:<br/>RUN_NAME<br/>CUDA_TRAINING<br/>SERVER_IP<br/>ENV_CONFIG<br/>ALG_CONFIG<br/>PRAGMA_LIDAR<br/>PRAGMA_RNN"]
    end
    
    subgraph "config_objects.py"
        ReadConstants["Read constants:<br/>cfg.PRAGMA_LIDAR<br/>cfg.IMG_HIST_LEN<br/>cfg.TMRL_CONFIG"]
        ConditionalLogic["Conditional logic:<br/>if PRAGMA_LIDAR:<br/>  TRAIN_MODEL = MLPActorCritic<br/>else:<br/>  TRAIN_MODEL = VanillaCNNActorCritic"]
        PartialObjects["Create partials:<br/>ENV_CLS = partial(GenericGymEnv)<br/>MEMORY = partial(MemoryTMLidar)<br/>AGENT = partial(SpinupSacAgent)<br/>POLICY = partial(SquashedGaussianMLPActor)<br/>TRAINER = partial(TorchTrainingOffline)"]
    end
    
    subgraph "Runtime"
        CLIOverrides["CLI: --config='{...}'"]
        Instantiation["Instantiate:<br/>env = ENV_CLS()<br/>memory = MEMORY()<br/>trainer = TRAINER()"]
    end
    
    ConfigJSON -->|"read"| LoadJSON
    LoadJSON -->|"parse"| Constants
    Constants -->|"import cfg"| ReadConstants
    ReadConstants -->|"PRAGMA flags"| ConditionalLogic
    ConditionalLogic -->|"create"| PartialObjects
    PartialObjects -->|"import cfg_obj"| CLIOverrides
    CLIOverrides -->|"merge"| Instantiation
```

**Sources:** [tmrl/config/config_constants.py:1-131](), [tmrl/config/config_objects.py:1-191]()

### config_constants.py

This module loads `config.json` and defines derived constants.

**Key Constants:**

| Constant | Source | Description |
|----------|--------|-------------|
| `TMRL_FOLDER` | Environment | `Path.home() / "TmrlData"` |
| `CONFIG_FILE` | Environment | `TMRL_FOLDER / "config" / "config.json"` |
| `TMRL_CONFIG` | File | Parsed JSON content |
| `RUN_NAME` | JSON | Name of the training run |
| `PRAGMA_LIDAR` | Derived | `True` if using LIDAR observations |
| `PRAGMA_PROGRESS` | Derived | `True` if using progress-augmented LIDAR |
| `PRAGMA_RNN` | Derived | `True` if using RNN (currently False) |
| `CUDA_TRAINING` | JSON | `True` to use GPU for training |
| `SERVER_IP_FOR_WORKER` | Derived | Public IP or localhost |
| `ENV_CONFIG` | JSON | `TMRL_CONFIG["ENV"]` dictionary |
| `ALG_CONFIG` | JSON | `TMRL_CONFIG["ALG"]` dictionary |

**File Paths:**

| Path | Value |
|------|-------|
| `MODEL_PATH_WORKER` | `{WEIGHTS_FOLDER}/{RUN_NAME}.tmod` |
| `MODEL_PATH_TRAINER` | `{WEIGHTS_FOLDER}/{RUN_NAME}_t.tmod` |
| `CHECKPOINT_PATH` | `{CHECKPOINTS_FOLDER}/{RUN_NAME}_t.tcpt` |
| `REWARD_PATH` | `{REWARD_FOLDER}/reward.pkl` |

**Sources:** [tmrl/config/config_constants.py:1-131]()

### config_objects.py

This module creates `partial` objects for the major components based on PRAGMA flags.

**Model Selection Logic:**

```python
if cfg.PRAGMA_LIDAR:
    if cfg.PRAGMA_RNN:
        TRAIN_MODEL = RNNActorCritic
        POLICY = SquashedGaussianRNNActor
    else:
        TRAIN_MODEL = MLPActorCritic  # or REDQMLPActorCritic
        POLICY = SquashedGaussianMLPActor
else:
    TRAIN_MODEL = VanillaCNNActorCritic  # or VanillaColorCNNActorCritic
    POLICY = SquashedGaussianVanillaCNNActor
```

**Key Partial Objects:**

**`ENV_CLS`** - [tmrl/config/config_objects.py:153]()
```python
ENV_CLS = partial(
    GenericGymEnv, 
    id=cfg.RTGYM_VERSION,
    gym_kwargs={"config": CONFIG_DICT}
)
```

**`MEMORY`** - [tmrl/config/config_objects.py:93-100]()
```python
MEMORY = partial(
    MEM,  # MemoryTMLidar, MemoryTMFull, etc.
    memory_size=cfg.TMRL_CONFIG["MEMORY_SIZE"],
    batch_size=cfg.TMRL_CONFIG["BATCH_SIZE"],
    sample_preprocessor=SAMPLE_PREPROCESSOR,
    dataset_path=cfg.DATASET_PATH,
    imgs_obs=cfg.IMG_HIST_LEN,
    act_buf_len=cfg.ACT_BUF_LEN,
    crc_debug=cfg.CRC_DEBUG
)
```

**`AGENT`** - [tmrl/config/config_objects.py:104-140]()
```python
AGENT = partial(
    SAC_Agent,  # or REDQ_Agent
    device='cuda' if cfg.CUDA_TRAINING else 'cpu',
    model_cls=TRAIN_MODEL,
    lr_actor=ALG_CONFIG["LR_ACTOR"],
    lr_critic=ALG_CONFIG["LR_CRITIC"],
    gamma=ALG_CONFIG["GAMMA"],
    # ... additional hyperparameters
)
```

**`TRAINER`** - [tmrl/config/config_objects.py:156-184]()
```python
TRAINER = partial(
    TorchTrainingOffline,
    env_cls=ENV_CLS,
    memory_cls=MEMORY,
    epochs=cfg.TMRL_CONFIG["MAX_EPOCHS"],
    rounds=cfg.TMRL_CONFIG["ROUNDS_PER_EPOCH"],
    steps=cfg.TMRL_CONFIG["TRAINING_STEPS_PER_ROUND"],
    training_agent_cls=AGENT,
    # ... additional parameters
)
```

**Helper Objects:**

- `SAMPLE_COMPRESSOR` - Function to compress samples before network transfer
- `OBS_PREPROCESSOR` - Function to preprocess observations from environment
- `INT` - TrackMania interface (`TM2020Interface`, `TM2020InterfaceLidar`, etc.)

**Sources:** [tmrl/config/config_objects.py:1-191]()

## Summary Tables

### Abstract Interfaces

| Class | File | Key Methods | Purpose |
|-------|------|-------------|---------|
| `ActorModule` | tmrl/actor.py | `act()`, `save()`, `load()` | Policy network interface |
| `TorchActorModule` | tmrl/actor.py | `act()`, `forward()` | PyTorch policy base class |
| `TrainingAgent` | tmrl/training.py | `train()`, `get_actor()` | Training algorithm interface |
| `Memory` | tmrl/memory.py | `append_buffer()`, `sample()`, `get_transition()` | Replay buffer interface |
| `TorchMemory` | tmrl/memory.py | `collate()` | PyTorch replay buffer base |

### Networking Classes

| Class | File | Key Methods | Purpose |
|-------|------|-------------|---------|
| `Buffer` | tmrl/networking.py | `append_sample()`, `clear()` | Sample container |
| `Server` | tmrl/networking.py | (constructor only) | Central communication hub |
| `TrainerInterface` | tmrl/networking.py | `retrieve_buffer()`, `broadcast_model()` | Trainer's network interface |
| `Trainer` | tmrl/networking.py | `run()`, `run_with_wandb()` | Training orchestration |
| `RolloutWorker` | tmrl/networking.py | `act()`, `step()`, `run()` | Sample collection entity |

### Utility Functions

| Function | File | Purpose |
|----------|------|---------|
| `collate_torch()` | tmrl/util.py | Batch nested structures into torch tensors |
| `partial()` | tmrl/util.py | Enhanced functools.partial |
| `partial_to_dict()` | tmrl/util.py | Convert partial to dict for wandb |
| `dump()` / `load()` | tmrl/util.py | Atomic pickle serialization |
| `git_info()` | tmrl/util.py | Extract git metadata |
| `cached_property` | tmrl/util.py | Cached property decorator |

### Configuration Constants

| Constant | Module | Description |
|----------|--------|-------------|
| `TMRL_CONFIG` | config_constants | Parsed config.json |
| `RUN_NAME` | config_constants | Training run name |
| `PRAGMA_LIDAR` | config_constants | Use LIDAR observations |
| `SERVER_IP_FOR_WORKER` | config_constants | Server IP for workers |
| `ENV_CONFIG` | config_constants | Environment configuration |
| `ALG_CONFIG` | config_constants | Algorithm configuration |

### Configuration Objects

| Object | Module | Type | Description |
|--------|--------|------|-------------|
| `ENV_CLS` | config_objects | partial | Environment constructor |
| `MEMORY` | config_objects | partial | Memory constructor |
| `AGENT` | config_objects | partial | Training agent constructor |
| `POLICY` | config_objects | partial | Policy constructor |
| `TRAINER` | config_objects | partial | Trainer constructor |

**Sources:** [tmrl/actor.py:1-153](), [tmrl/training.py:1-48](), [tmrl/memory.py:1-216](), [tmrl/networking.py:1-1239](), [tmrl/util.py:1-247](), [tmrl/config/config_constants.py:1-131](), [tmrl/config/config_objects.py:1-191]()

---

