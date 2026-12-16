<!-- source: DeepWiki mcp.deepwiki.com · repo trackmania-rl/tmrl · page 9 Library Tutorial: Building Custom Pipelines · fetched 2026-12-07 -->

# Library Tutorial: Building Custom Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [readme/tuto_library.md](readme/tuto_library.md)
- [tmrl/tuto/tuto.py](tmrl/tuto/tuto.py)

</details>



This page provides an overview of using TMRL as a Python library to build custom reinforcement learning pipelines for real-time applications such as robots, simulators, and video games. While TMRL provides a ready-to-use pipeline for TrackMania 2020, using TMRL as a library allows you to implement custom environments, algorithms, neural network architectures, and data compression schemes.

**When to use TMRL as a library:**
- Implementing RL training for custom robots or simulators
- Experimenting with novel RL algorithms beyond SAC/REDQ
- Using observation spaces not covered by the default pipeline (e.g., custom sensor data)
- Optimizing network bandwidth with application-specific compression

**For specific implementation details, see:**
- [Custom Environment Integration](#9.1) - Implementing rtgym interfaces for your robot/game
- [Custom Actor Modules](#9.2) - Building custom policy networks
- [Custom Training Agents](#9.3) - Implementing custom RL algorithms
- [Custom Memory Classes](#9.4) - Building specialized replay buffers
- [Sample Compression](#9.5) - Optimizing network bandwidth
- [Complete RC Drone Example](#9.6) - Full walkthrough of a custom pipeline

**For competition-specific customization (TrackMania only), see [Competition Submissions](#10.2) instead.**

Sources: [readme/tuto_library.md:1-19]()

## Core Architecture: Custom Pipeline Components

The TMRL distributed architecture consists of three entities (Server, Trainer, RolloutWorker) that communicate via the tlspyo protocol. When building a custom pipeline, you implement specific classes and pass them to these entities:

```mermaid
graph TB
    subgraph "Custom Implementation Layer"
        EnvInterface["RealTimeGymInterface<br/>(your robot/game)"]
        ActorMod["ActorModule subclass<br/>(policy network)"]
        SampleComp["sample_compressor function<br/>(compression logic)"]
        MemCls["TorchMemory subclass<br/>(replay buffer)"]
        AgentCls["TrainingAgent subclass<br/>(RL algorithm)"]
    end
    
    subgraph "TMRL Entity: RolloutWorker"
        WorkerInit["RolloutWorker.__init__()"]
        WorkerEnv["GenericGymEnv wrapper"]
        WorkerActor["ActorModule instance"]
        WorkerBuffer["Local sample buffer"]
    end
    
    subgraph "TMRL Entity: Server"
        ServerRelay["Server (tlspyo.Relay)"]
        ServerBuffers["Aggregated buffers"]
    end
    
    subgraph "TMRL Entity: Trainer"
        TrainerInit["Trainer.__init__()"]
        TrainingCls["TrainingOffline instance"]
        TrainerMem["Memory instance"]
        TrainerAgent["TrainingAgent instance"]
    end
    
    EnvInterface -->|"wrapped by"| WorkerEnv
    ActorMod -->|"instantiated as"| WorkerActor
    SampleComp -->|"used by"| WorkerBuffer
    
    WorkerInit -->|"env_cls arg"| WorkerEnv
    WorkerInit -->|"actor_module_cls arg"| WorkerActor
    WorkerInit -->|"sample_compressor arg"| WorkerBuffer
    
    WorkerBuffer -->|"compressed samples"| ServerBuffers
    ServerBuffers -->|"forward to"| TrainerMem
    
    MemCls -->|"memory_cls arg"| TrainingCls
    AgentCls -->|"training_agent_cls arg"| TrainingCls
    TrainingCls -->|"instantiated as"| TrainerMem
    TrainingCls -->|"instantiated as"| TrainerAgent
    
    TrainerAgent -->|"get_actor()"| ServerRelay
    ServerRelay -->|"broadcast weights"| WorkerActor
    
    style EnvInterface fill:#f9f9f9
    style ActorMod fill:#f9f9f9
    style SampleComp fill:#f9f9f9
    style MemCls fill:#f9f9f9
    style AgentCls fill:#f9f9f9
```

**Custom Pipeline Architecture**

The diagram shows how custom components integrate with TMRL entities:
- **RolloutWorker** receives `env_cls`, `actor_module_cls`, and `sample_compressor`
- **Trainer** receives a `training_cls` (usually `TorchTrainingOffline`) which itself requires `memory_cls` and `training_agent_cls`
- **Server** requires no custom implementation (pure relay)

Sources: [readme/tuto_library.md:132-163](), [readme/tuto_library.md:290-314](), [readme/tuto_library.md:630-655]()

## Key Interfaces and Classes

TMRL provides abstract base classes that define the contracts for custom components:

| Interface | Purpose | Key Methods | Implemented By |
|-----------|---------|-------------|----------------|
| `ActorModule` | Policy for action selection | `act(obs, test)` | RolloutWorker, for inference |
| `TorchActorModule` | PyTorch-based policy | `act()`, `forward()` | Extends `ActorModule` + `nn.Module` |
| `TrainingAgent` | RL training algorithm | `train(batch)`, `get_actor()` | Trainer, for policy optimization |
| `TorchMemory` | Replay buffer storage | `append_buffer()`, `get_transition()` | Trainer, for sample management |
| `RealTimeGymInterface` | Environment wrapper | `get_obs_rew_terminated_info()`, `send_control()` | RolloutWorker via rtgym |

Sources: [readme/tuto_library.md:362-433](), [readme/tuto_library.md:755-795](), [readme/tuto_library.md:1034-1073]()

## The Partial Instantiation Pattern

TMRL extensively uses `functools.partial` (via `tmrl.util.partial`) to defer class instantiation. This enables configuration-driven component selection without tight coupling:

```mermaid
graph LR
    subgraph "Configuration Time"
        PartialCall["partial(MyActorModule,<br/>hidden_sizes=(256,256))"]
        PartialObj["Partially instantiated callable"]
    end
    
    subgraph "Runtime (RolloutWorker)"
        WorkerInit["RolloutWorker.__init__()"]
        FullInit["actor_module_cls(<br/>observation_space,<br/>action_space)"]
        Instance["MyActorModule instance"]
    end
    
    PartialCall --> PartialObj
    PartialObj -->|"passed as actor_module_cls"| WorkerInit
    WorkerInit -->|"calls with obs/act spaces"| FullInit
    FullInit --> Instance
```

**Partial Instantiation Flow**

This pattern allows you to configure hyperparameters (like `hidden_sizes`) before knowing runtime details (like `observation_space` from the environment). The `RolloutWorker` and `Trainer` complete instantiation by providing the missing arguments.

Sources: [readme/tuto_library.md:64-84](), [readme/tuto_library.md:436-439]()

## Data Flow Through Custom Pipeline

Understanding how samples flow from environment to training is essential for implementing compression schemes and memory management:

```mermaid
flowchart TB
    subgraph "RolloutWorker: Sample Collection"
        EnvStep["env.step(action)"]
        RawSample["(act, obs, rew,<br/>terminated, truncated, info)"]
        Compressor["sample_compressor()<br/>removes redundant data"]
        CompSample["Compressed sample"]
        LocalBuf["Local buffer"]
    end
    
    subgraph "Network Transfer"
        SendBuf["worker.send_and_clear_buffer()"]
        TlspyoProto["tlspyo protocol<br/>serialization"]
        ServerAgg["Server aggregates<br/>from multiple workers"]
    end
    
    subgraph "Trainer: Memory Storage"
        RetrieveBuf["trainer.retrieve_buffer()"]
        AppendMem["memory.append_buffer(buffer)"]
        MemData["self.data internal storage<br/>(compressed or decompressed)"]
    end
    
    subgraph "Trainer: Sampling"
        SampleIdx["Random indices"]
        GetTrans["memory.get_transition(item)"]
        Decompress["Rebuild action buffers<br/>Handle EOE boundaries"]
        FullTrans["(last_obs, new_act,<br/>rew, new_obs,<br/>terminated, truncated, info)"]
        CollateBatch["Collate to tensors"]
        TrainBatch["agent.train(batch)"]
    end
    
    EnvStep --> RawSample
    RawSample --> Compressor
    Compressor --> CompSample
    CompSample --> LocalBuf
    
    LocalBuf --> SendBuf
    SendBuf --> TlspyoProto
    TlspyoProto --> ServerAgg
    
    ServerAgg --> RetrieveBuf
    RetrieveBuf --> AppendMem
    AppendMem --> MemData
    
    MemData --> GetTrans
    SampleIdx --> GetTrans
    GetTrans --> Decompress
    Decompress --> FullTrans
    FullTrans --> CollateBatch
    CollateBatch --> TrainBatch
```

**Sample Lifecycle in Custom Pipeline**

Key decision points when implementing custom components:
- **Compression** (optional): Remove redundant data in `sample_compressor()` before network transfer
- **Storage format**: Choose compressed vs decompressed storage in `append_buffer()`
- **Decompression timing**: Rebuild full samples in `append_buffer()` (fast sampling) or `get_transition()` (memory efficient)
- **EOE handling**: Handle episode boundaries correctly when reconstructing temporal dependencies (action buffers, frame stacks)

Sources: [readme/tuto_library.md:442-488](), [readme/tuto_library.md:819-1002]()

## Component Implementation Overview

### 1. Environment Integration

Wrap your robot/game as a Gymnasium environment via rtgym's `RealTimeGymInterface`:

```python
# Implement the interface
class MyRobotInterface(RealTimeGymInterface):
    def get_observation_space(self): ...
    def get_action_space(self): ...
    def send_control(self, control): ...
    def get_obs_rew_terminated_info(self): ...
    def reset(self, seed=None, options=None): ...

# Configure rtgym
my_config = DEFAULT_CONFIG_DICT.copy()
my_config["interface"] = MyRobotInterface
my_config["time_step_duration"] = 0.05

# Wrap as GenericGymEnv
env_cls = partial(GenericGymEnv, id="real-time-gym-ts-v1", 
                  gym_kwargs={"config": my_config})
```

**See [Custom Environment Integration](#9.1) for detailed implementation guide.**

Sources: [readme/tuto_library.md:164-279](), [readme/tuto_library.md:319-359]()

### 2. Actor Module (Policy Network)

Subclass `TorchActorModule` to implement your policy:

```python
class MyActorModule(TorchActorModule):
    def __init__(self, observation_space, action_space, hidden_sizes=(256, 256)):
        super().__init__(observation_space, action_space)
        # Build neural network architecture
        
    def forward(self, obs, test=False, with_logprob=True):
        # Compute action distribution, return action and log-prob
        
    def act(self, obs, test=False):
        # Called by RolloutWorker for inference
        with torch.no_grad():
            a, _ = self.forward(obs, test, False)
            return a.cpu().numpy()
```

The `forward()` method is used by the training algorithm, while `act()` is used by the RolloutWorker for environment interaction.

**See [Custom Actor Modules](#9.2) for architecture patterns and examples.**

Sources: [readme/tuto_library.md:362-433]()

### 3. Training Agent (RL Algorithm)

Subclass `TrainingAgent` to implement your RL algorithm:

```python
class MyTrainingAgent(TrainingAgent):
    def __init__(self, observation_space, action_space, device, **kwargs):
        super().__init__(observation_space, action_space, device)
        # Initialize networks, optimizers, hyperparameters
        
    def train(self, batch):
        # batch: (obs, act, rew, obs2, done, truncated)
        # Compute losses, perform gradient updates
        # Return dict of metrics for logging
        return {"loss_actor": ..., "loss_critic": ...}
        
    def get_actor(self):
        # Return ActorModule to broadcast to workers
        return self.model.actor
```

The `train()` method receives collated batches from memory and returns a dictionary of metrics that are automatically logged to wandb.

**See [Custom Training Agents](#9.3) for algorithm implementation patterns.**

Sources: [readme/tuto_library.md:1034-1073](), [readme/tuto_library.md:1121-1234]()

### 4. Memory (Replay Buffer)

Subclass `TorchMemory` to implement custom storage and decompression:

```python
class MyMemory(TorchMemory):
    def __init__(self, device, nb_steps, memory_size=1000000, 
                 batch_size=256, **kwargs):
        super().__init__(device, nb_steps, memory_size, batch_size, **kwargs)
        # Initialize custom storage in self.data
        
    def append_buffer(self, buffer):
        # buffer.memory is list of compressed samples
        # Decompose and store in self.data
        # Trim when len > memory_size
        
    def __len__(self):
        # Return number of valid transitions
        
    def get_transition(self, item):
        # Reconstruct full transition from storage
        # Handle episode boundaries (EOE)
        # Return (last_obs, new_act, rew, new_obs, terminated, truncated, info)
```

The memory implementation is highly application-specific. You can store samples on disk for image-based environments or decompress on-the-fly to save RAM.

**See [Custom Memory Classes](#9.4) for storage strategies and EOE handling.**

Sources: [readme/tuto_library.md:755-795](), [readme/tuto_library.md:819-1002]()

### 5. Sample Compression (Optional)

Implement a compression function to reduce network bandwidth:

```python
def my_sample_compressor(act, obs, rew, terminated, truncated, info):
    """
    Remove redundant data before network transfer.
    Must be paired with decompression in memory.get_transition()
    """
    # Example: Remove action buffer from observations
    # (will be reconstructed in memory from stored actions)
    obs_compressed = obs[:4]  # Keep only position and target
    return act, obs_compressed, rew, terminated, truncated, info
```

Compression is especially valuable for:
- Image frame stacks (4 overlapping frames → send only the new frame)
- Action buffers (stored separately, can be reconstructed)
- Large observation components that can be delta-encoded

**See [Sample Compression](#9.5) for optimization strategies and CRC debugging.**

Sources: [readme/tuto_library.md:442-488]()

## Network Security and Configuration

TMRL uses tlspyo for secure Python object transfer. In production deployments:

```python
# Development (localhost only)
security = None
password = "your_password"
server_ip = "127.0.0.1"
server_port = 6666

# Production (Internet deployment)
security = "TLS"  # Requires TLS key generation
password = "strong_random_password"
server_ip = "your.public.ip"
server_port = 55555  # Your forwarded port
```

When training over public networks, **both TLS encryption and secure passwords are strongly recommended** to prevent unauthorized access and model theft. See the tlspyo documentation for TLS key generation.

Sources: [readme/tuto_library.md:101-129]()

## Pipeline Instantiation Flow

```mermaid
graph TB
    subgraph "Step 1: Start Server"
        S1["Server(security, password, port)"]
        S2["Listens for connections"]
    end
    
    subgraph "Step 2: Configure Components"
        C1["env_cls = partial(GenericGymEnv, ...)"]
        C2["actor_module_cls = partial(MyActorModule, ...)"]
        C3["sample_compressor = my_compressor"]
        C4["memory_cls = partial(MyMemory, ...)"]
        C5["training_agent_cls = partial(MyAgent, ...)"]
        C6["training_cls = partial(TorchTrainingOffline, ...)"]
    end
    
    subgraph "Step 3: Instantiate Worker"
        W1["RolloutWorker(env_cls, actor_module_cls,<br/>sample_compressor, server_ip, ...)"]
        W2["Connects to Server"]
        W3["worker.run() collects samples"]
    end
    
    subgraph "Step 4: Instantiate Trainer"
        T1["Trainer(training_cls, server_ip, ...)"]
        T2["Connects to Server"]
        T3["trainer.run() trains policy"]
    end
    
    S1 --> S2
    S2 --> W2
    S2 --> T2
    
    C1 --> W1
    C2 --> W1
    C3 --> W1
    
    C1 --> C6
    C4 --> C6
    C5 --> C6
    C6 --> T1
    
    W1 --> W2
    W2 --> W3
    
    T1 --> T2
    T2 --> T3
    
    W3 -.->|"samples"| T3
    T3 -.->|"weights"| W3
```

**Pipeline Initialization Sequence**

In practice, Server, RolloutWorker(s), and Trainer typically run in separate processes or machines. For testing, you can use Python threads to run them in a single script.

Sources: [readme/tuto_library.md:146-160](), [readme/tuto_library.md:570-597](), [tmrl/tuto/tuto.py:37-38](), [tmrl/tuto/tuto.py:177-191](), [tmrl/tuto/tuto.py:570-577](), [tmrl/tuto/tuto.py:591-597]()

## CRC Debugging for Pipeline Validation

CRC (Cyclic Redundancy Check) debugging is a critical tool for validating compression/decompression correctness:

```python
# Enable CRC debugging
CRC_DEBUG = True

# In RolloutWorker
my_worker = RolloutWorker(
    ...,
    crc_debug=CRC_DEBUG
)

# In Memory
class MyMemory(TorchMemory):
    def __init__(self, ..., crc_debug=CRC_DEBUG):
        super().__init__(..., crc_debug=crc_debug)
```

**How CRC debugging works:**
1. RolloutWorker stores the full uncompressed transition in `info["crc_sample"]`
2. Memory reconstructs the transition from compressed data
3. Memory compares reconstructed vs original as strings
4. If mismatch detected, prints detailed diff and raises AssertionError

**When to use:**
- After implementing custom `sample_compressor` + `memory.get_transition()`
- When adding temporal dependencies (action buffers, frame stacks)
- To verify correct EOE (end-of-episode) boundary handling

**WARNING:** CRC debugging destroys compression benefits by storing full samples. **Only enable during development/testing.**

Sources: [readme/tuto_library.md:1397-1717]()

## Tutorial Example: RC Drone Pipeline

The complete tutorial demonstrates a custom pipeline for a dummy RC drone environment with:
- **Custom rtgym interface** for simulated drone with communication delays
- **SAC algorithm** adapted from OpenAI Spinup
- **Optimized memory** that removes action buffer from observations (reconstructed on sampling)
- **CRC debugging** to validate EOE boundary handling

Key files:
- Full tutorial walkthrough: [readme/tuto_library.md:1-1733]()
- Complete working code: [tmrl/tuto/tuto.py:1-598]()

**See [Complete RC Drone Example](#9.6) for step-by-step implementation guide.**

## Development Best Practices

**Testing strategy:**
1. Implement components incrementally (environment → actor → agent → memory)
2. Test each component in isolation before integration
3. Enable CRC debugging for compression pipeline validation
4. Start with small `memory_size` and `epochs` for fast iteration

**Common pitfalls:**
- **EOE handling:** Transitions across episode boundaries require special care in real-time environments (see [Custom Memory Classes](#9.4))
- **Action buffer reconstruction:** When compressing action buffers, ensure correct temporal alignment after `reset()`
- **Device management:** Ensure tensors are on correct device in `train()` and `act()` methods
- **Partial kwargs:** When using `run_with_wandb()`, all partially instantiated classes must use kwargs only (no positional args)

**Performance optimization:**
- Compress observations before network transfer (especially images)
- Choose decompression timing based on memory vs CPU tradeoff
- Use `update_model_interval` and `update_buffer_interval` to balance communication overhead
- Consider `max_training_steps_per_env_step` to limit data staleness

Sources: [readme/tuto_library.md:557-567](), [readme/tuto_library.md:1346-1364](), [readme/tuto_library.md:1719-1733]()

## Next Steps

For detailed implementation guides on specific components:
- [Custom Environment Integration](#9.1) - Implementing rtgym interfaces
- [Custom Actor Modules](#9.2) - Building policy networks  
- [Custom Training Agents](#9.3) - Implementing RL algorithms
- [Custom Memory Classes](#9.4) - Replay buffer design
- [Sample Compression](#9.5) - Bandwidth optimization
- [Complete RC Drone Example](#9.6) - Full walkthrough

For API reference documentation:
- [Core Interfaces](#11.1) - ActorModule, TrainingAgent, Memory
- [Networking Classes](#11.2) - Server, Trainer, RolloutWorker
- [Training Classes](#11.3) - TrainingOffline, TorchTrainingOffline

Sources: [readme/tuto_library.md:33-59]()

---

