<!-- source: DeepWiki mcp.deepwiki.com · repo trackmania-rl/tmrl · page 5 Distributed Training Architecture · fetched 2026-12-07 -->

# Distributed Training Architecture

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



## Purpose and Scope

This page describes TMRL's distributed training architecture, which enables asynchronous reinforcement learning training across multiple machines. The architecture separates data collection (workers) from training computation (trainer) through a central communication hub (server).

This page covers the three core distributed components (`Server`, `Trainer`, `RolloutWorker`), their communication protocol, and deployment patterns. For environment integration details, see [TrackMania Environment Integration](#7). For the training loop orchestration within the `Trainer`, see [Training System](#6). For configuration of distributed settings, see [Network and Distributed Training Configuration](#4.4).

## Architecture Overview

TMRL implements a star topology where a central `Server` coordinates communication between one `Trainer` and multiple `RolloutWorkers`. This design decouples sample collection from training computation, enabling distributed deployment across heterogeneous hardware.

**Star Topology Architecture**

```mermaid
graph TB
    subgraph Workers["RolloutWorker Instances"]
        W1["RolloutWorker 1<br/>worker group"]
        W2["RolloutWorker 2<br/>worker group"]
        W3["RolloutWorker N<br/>worker group"]
    end
    
    subgraph Central["Central Server"]
        S["Server<br/>tlspyo.Relay<br/>Port: cfg.PORT"]
        SB["Server Buffers<br/>Aggregate samples"]
    end
    
    subgraph Training["Trainer Instance"]
        T["Trainer<br/>trainers group"]
        TI["TrainerInterface<br/>Network I/O"]
    end
    
    W1 -->|"send Buffer<br/>receive weights"| S
    W2 -->|"send Buffer<br/>receive weights"| S
    W3 -->|"send Buffer<br/>receive weights"| S
    
    S --> SB
    SB -->|"aggregated samples"| TI
    TI --> T
    T -->|"broadcast ActorModule"| TI
    TI -->|"weights to all workers"| S
    
    S -->|broadcast| W1
    S -->|broadcast| W2
    S -->|broadcast| W3
```

**Sources:** [tmrl/networking.py:1-783](), [README.md:476-498]()

## Core Components

### Server Component

The `Server` class wraps a `tlspyo.Relay` to create a central communication hub. It accepts connections from two groups: `trainers` (maximum 1) and `workers` (configurable maximum via `cfg.NB_WORKERS`).

**Server Class Structure**

```mermaid
classDiagram
    class Server {
        -Relay __relay
        +__init__(port, password, security, max_workers)
    }
    
    class Relay {
        +accepted_groups dict
        +port int
        +password str
        +security str
    }
    
    Server *-- Relay : wraps
    
    note for Server "Entry point: tmrl/networking.py:106-144"
    note for Relay "tlspyo external library"
```

The `Server` configures two accepted groups with different connection limits:

| Group Name | Max Count | Purpose |
|------------|-----------|---------|
| `trainers` | 1 | Single trainer connection |
| `workers` | `cfg.NB_WORKERS` | Multiple worker connections |

**Configuration:**
- `port` - Public port for incoming connections (default: `cfg.PORT`)
- `password` - Authentication credential (default: `cfg.PASSWORD`)
- `security` - Security mode: `None` or `"TLS"` (default: `cfg.SECURITY`)
- `keys_dir` - TLS credentials directory (default: `cfg.CREDENTIALS_DIRECTORY`)
- `max_workers` - Maximum simultaneous workers (default: `cfg.NB_WORKERS`)

The server runs passively once instantiated, with `tlspyo` handling all message routing automatically.

**Sources:** [tmrl/networking.py:106-144](), [tmrl/config/config_constants.py:115-131]()

### Trainer Component

The `Trainer` class orchestrates the training process. It consists of a `TrainerInterface` for network communication and a training loop that processes samples and updates the policy.

**Trainer Architecture**

```mermaid
graph TB
    subgraph Trainer_Entity["Trainer Entity"]
        T["Trainer<br/>Main orchestrator"]
        TI["TrainerInterface<br/>Network interface"]
        TC["training_cls<br/>TrainingOffline instance"]
    end
    
    subgraph Network["Network Layer"]
        EP["tlspyo.Endpoint<br/>trainers group"]
    end
    
    subgraph Training_Loop["Training Loop"]
        IL["iterate_epochs()<br/>Main loop"]
        RE["run_epoch()<br/>TrainingOffline"]
    end
    
    subgraph Persistence["Checkpointing"]
        CP["checkpoint_path<br/>pkl file"]
        MP["model_path<br/>tmod file"]
    end
    
    T --> TI
    T --> TC
    TI --> EP
    T --> IL
    IL --> RE
    RE --> TC
    
    IL -->|"dump_run_instance_fn"| CP
    IL -->|"load_run_instance_fn"| CP
    TI -->|"broadcast_model()"| MP
    TI -->|"retrieve_buffer()"| EP
    EP -->|"samples from server"| TI
```

**TrainerInterface Methods:**

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `broadcast_model(model)` | Serialize `ActorModule` and broadcast to all workers | [tmrl/networking.py:185-193]() |
| `retrieve_buffer()` | Fetch aggregated samples from server | [tmrl/networking.py:195-204]() |

The `Trainer.run()` method invokes `iterate_epochs()`, which:
1. Loads or initializes the training instance from `checkpoint_path`
2. Calls `run_instance.run_epoch(interface=interface)` repeatedly
3. Checkpoints the training instance every `epochs_between_checkpoints` epochs
4. Yields statistics for logging (e.g., to wandb via `run_with_wandb()`)

**Sources:** [tmrl/networking.py:332-428](), [tmrl/networking.py:236-284](), [tmrl/networking.py:150-204]()

### RolloutWorker Component

The `RolloutWorker` deploys the current policy in the environment, collects experience samples, and sends them to the server. It can operate in two modes:
- **Networked mode** (`standalone=False`): Connects to server, sends samples, receives weight updates
- **Standalone mode** (`standalone=True`): Runs independently for testing/deployment

**RolloutWorker Architecture**

```mermaid
graph TB
    subgraph RolloutWorker_Class["RolloutWorker Class"]
        RW["RolloutWorker<br/>Main actor"]
        ENV["self.env<br/>GenericGymEnv instance"]
        ACTOR["self.actor<br/>ActorModule instance"]
        BUF["self.buffer<br/>Buffer instance"]
    end
    
    subgraph Episode_Collection["Episode Collection"]
        RESET["reset()<br/>Episode start"]
        STEP["step()<br/>RL transition"]
        CTE["collect_train_episode()<br/>Full episode"]
    end
    
    subgraph Network_Ops["Network Operations"]
        SEND["send_and_clear_buffer()<br/>Send samples"]
        UPDATE["update_actor_weights()<br/>Receive weights"]
        EP["tlspyo.Endpoint<br/>workers group"]
    end
    
    subgraph Run_Modes["Execution Modes"]
        RUN["run()<br/>Continuous training"]
        RUN_EP["run_episode()<br/>Single episode test"]
    end
    
    RW --> ENV
    RW --> ACTOR
    RW --> BUF
    
    CTE --> RESET
    CTE --> STEP
    STEP -->|"append_sample()"| BUF
    
    RUN --> CTE
    RUN --> SEND
    RUN --> UPDATE
    
    SEND --> EP
    UPDATE --> EP
    EP -->|"send to server"| SEND
    EP -->|"receive from server"| UPDATE
    UPDATE -->|"load weights"| ACTOR
```

**Key Methods:**

| Method | Parameters | Purpose |
|--------|------------|---------|
| `act(obs, test)` | obs, test flag | Compute action from observation via `ActorModule` |
| `reset(collect_samples)` | collection flag | Start new episode, optionally buffer initial transition |
| `step(obs, test, collect_samples, last_step)` | obs, flags | Execute action, receive transition, optionally buffer |
| `collect_train_episode(max_samples)` | max samples | Collect full training episode and store in buffer |
| `run_episode(max_samples, train)` | max samples, train flag | Collect single episode without buffering (for testing) |
| `send_and_clear_buffer()` | - | Send buffered samples to server and clear buffer |
| `update_actor_weights()` | - | Retrieve and load latest weights from server |
| `run(test_episode_interval, nb_episodes)` | intervals, count | Main loop: collect, send, update continuously |

**Sample Compression:**

The `sample_compressor` callable compresses samples before network transfer:
```python
sample = sample_compressor(act, new_obs, rew, terminated, truncated, info)
```

The corresponding decompression happens in the `Memory` class on the trainer side.

**Sources:** [tmrl/networking.py:434-783](), [README.md:482-494]()

## Communication Protocol and Data Flow

### tlspyo Integration

TMRL uses the `tlspyo` library for secure Python object transfer. Each component creates a `Relay` (server) or `Endpoint` (client):

**tlspyo Components**

```mermaid
graph LR
    subgraph Server_Side["Server Machine"]
        R["tlspyo.Relay<br/>Central hub"]
    end
    
    subgraph Trainer_Side["Trainer Machine"]
        ET["tlspyo.Endpoint<br/>group: trainers<br/>local_com_port: cfg.LOCAL_PORT_TRAINER"]
    end
    
    subgraph Worker_Side["Worker Machines"]
        EW1["tlspyo.Endpoint<br/>group: workers<br/>local_com_port: cfg.LOCAL_PORT_WORKER"]
        EW2["tlspyo.Endpoint<br/>group: workers"]
    end
    
    ET <-->|"ip: cfg.SERVER_IP_FOR_TRAINER<br/>port: cfg.PORT<br/>password: cfg.PASSWORD"| R
    EW1 <-->|"ip: cfg.SERVER_IP_FOR_WORKER<br/>port: cfg.PORT"| R
    EW2 <-->|"ip: cfg.SERVER_IP_FOR_WORKER<br/>port: cfg.PORT"| R
```

**Network Parameters:**

| Parameter | Config Key | Purpose |
|-----------|------------|---------|
| `ip_server` | `cfg.SERVER_IP_FOR_TRAINER` / `cfg.SERVER_IP_FOR_WORKER` | IP address of server machine |
| `port` | `cfg.PORT` | Public port (default: requires port forwarding for Internet) |
| `password` | `cfg.PASSWORD` | Shared authentication credential |
| `groups` | - | Group membership: `"trainers"` or `"workers"` |
| `local_com_port` | `cfg.LOCAL_PORT_*` | Local communication port for tlspyo IPC |
| `header_size` | `cfg.HEADER_SIZE` | Bytes for message headers |
| `max_buf_len` | `cfg.BUFFER_SIZE` | Maximum queued messages |
| `security` | `cfg.SECURITY` | `None` (TCP) or `"TLS"` (encrypted) |
| `keys_dir` | `cfg.CREDENTIALS_DIRECTORY` | TLS certificate directory |

**Sources:** [tmrl/networking.py:114-144](), [tmrl/networking.py:156-179](), [tmrl/networking.py:441-535](), [tmrl/config/config_constants.py:115-131]()

### Buffer Management

The `Buffer` class stores training samples and episode statistics. Each component maintains its own buffer(s):

**Buffer Class Structure**

```mermaid
classDiagram
    class Buffer {
        +list memory
        +float stat_train_return
        +float stat_test_return
        +int stat_train_steps
        +int stat_test_steps
        +int maxlen
        +append_sample(sample)
        +clear()
        +clip_to_maxlen()
        +__len__()
        +__iadd__(other)
    }
    
    note for Buffer "Sample format: (act, new_obs, rew, terminated, truncated, info)"
    note for Buffer "Location: tmrl/networking.py:48-101"
```

**Buffer Lifecycle:**

1. **Worker**: Accumulates samples during episode collection
   - `buffer.append_sample(sample)` after each `step()` call
   - Sends buffer to server via `send_and_clear_buffer()`

2. **Server**: Aggregates buffers from multiple workers
   - `tlspyo.Relay` automatically queues received buffers
   - Buffers stored up to `cfg.BUFFERS_MAXLEN` length

3. **Trainer**: Retrieves aggregated buffers and appends to replay memory
   - `retrieve_buffer()` fetches all queued buffers
   - Combines via `__iadd__` operator: `res += buf`
   - `TrainingOffline` transfers buffer to `Memory` instance

**Sample Format:**

Samples are tuples: `(act, new_obs, rew, terminated, truncated, info)`

| Field | Type | Description |
|-------|------|-------------|
| `act` | `np.array` | Action taken in previous observation |
| `new_obs` | nested structure | Observation after action execution |
| `rew` | `float` | Reward received |
| `terminated` | `bool` | Episode termination flag |
| `truncated` | `bool` | Episode truncation flag (time limit) |
| `info` | `dict` | Additional metadata |

**Sources:** [tmrl/networking.py:48-101]()

### Sample Compression and Decompression

To reduce network bandwidth, workers optionally compress samples before transmission:

**Compression Pipeline**

```mermaid
graph LR
    subgraph Worker_Side["RolloutWorker"]
        RAW["Raw Sample<br/>(act, obs, rew, terminated, truncated, info)"]
        COMP["sample_compressor()<br/>cfg_obj.SAMPLE_COMPRESSOR"]
        COMPRESSED["Compressed Sample"]
        SEND["send_and_clear_buffer()"]
    end
    
    subgraph Network["tlspyo Transfer"]
        NET["Serialized bytes"]
    end
    
    subgraph Trainer_Side["Trainer Memory"]
        RECV["retrieve_buffer()"]
        STORE["Compressed storage<br/>Memory.data"]
        DECOMP["get_transition()<br/>Decompression logic"]
        RECONSTRUCTED["Reconstructed Sample"]
    end
    
    RAW --> COMP
    COMP --> COMPRESSED
    COMPRESSED --> SEND
    SEND --> NET
    NET --> RECV
    RECV --> STORE
    STORE --> DECOMP
    DECOMP --> RECONSTRUCTED
```

**Example Compressor:**

For LIDAR environments, `get_local_buffer_sample_lidar()` extracts only necessary data:
- Speed value
- Current LIDAR measurement (not full history)
- Action
- Reward, termination signals

The `Memory` class reconstructs full observations (with history) during sampling via `get_transition()`.

**Sources:** [tmrl/custom/custom_memories.py:1-500](), [tmrl/config/config_objects.py:60-67]()

### Weight Broadcasting

The trainer broadcasts updated policy weights to all workers:

**Weight Broadcasting Flow**

```mermaid
sequenceDiagram
    participant T as Trainer
    participant TI as TrainerInterface
    participant S as Server (Relay)
    participant W1 as Worker 1
    participant W2 as Worker 2
    
    T->>T: Training step completes
    T->>TI: broadcast_model(actor_module)
    TI->>TI: actor.save(model_path)<br/>Serialize to .tmod file
    TI->>TI: Read file as bytes
    TI->>S: endpoint.broadcast(weights, "workers")
    S->>W1: Forward bytes to workers group
    S->>W2: Forward bytes to workers group
    W1->>W1: endpoint.receive_all()
    W1->>W1: Save to model_path
    W1->>W1: actor.load(model_path)
    W2->>W2: endpoint.receive_all()
    W2->>W2: Save to model_path
    W2->>W2: actor.load(model_path)
```

**Broadcasting Implementation:**

```python
def broadcast_model(self, model: ActorModule):
    model.save(self.model_path)  # Serialize ActorModule
    with open(self.model_path, 'rb') as f:
        weights = f.read()
    self.__endpoint.broadcast(weights, "workers")  # Send to all workers
```

Workers receive updates via `update_actor_weights()`:
```python
def update_actor_weights(self):
    weights = self.__endpoint.receive_all()
    if weights:
        with open(self.model_path, 'wb') as f:
            f.write(weights[0])  # First message
        self.actor = self.actor.load(self.model_path, device=self.device)
```

**Sources:** [tmrl/networking.py:185-193](), [tmrl/networking.py:739-770]()

## Complete Data Flow Sequence

**End-to-End Training Cycle**

```mermaid
sequenceDiagram
    participant W as RolloutWorker
    participant WB as Worker Buffer
    participant S as Server
    participant TI as TrainerInterface
    participant M as Memory
    participant TA as TrainingAgent
    
    rect rgb(240, 240, 240)
    note right of W: Sample Collection Phase
    W->>W: reset() - Start episode
    loop Episode steps
        W->>W: act(obs) - Compute action
        W->>W: env.step(action)
        W->>WB: append_sample(transition)
    end
    end
    
    rect rgb(240, 240, 240)
    note right of W: Sample Transfer Phase
    W->>S: send_and_clear_buffer()
    S->>S: Queue buffer in workers group
    WB->>WB: clear()
    end
    
    rect rgb(240, 240, 240)
    note right of TI: Sample Aggregation Phase
    TI->>S: retrieve_buffer()
    S->>TI: Return aggregated buffers
    TI->>M: Append samples to replay memory
    end
    
    rect rgb(240, 240, 240)
    note right of TA: Training Phase
    TA->>M: Sample batch
    M->>TA: Return batch of transitions
    TA->>TA: train(batch) - Gradient update
    end
    
    rect rgb(240, 240, 240)
    note right of TI: Weight Update Phase
    TI->>TA: get_actor()
    TA->>TI: Return updated ActorModule
    TI->>S: broadcast_model(actor)
    S->>W: Forward weights to workers
    W->>W: update_actor_weights()<br/>Load new policy
    end
```

**Sources:** [tmrl/networking.py:631-783](), [README.md:476-498]()

## Deployment Patterns

### Single-Machine Deployment

All components run on `localhost` with default ports:

**Single-Machine Configuration**

| Component | IP | Port | Process |
|-----------|----|----|---------|
| Server | 127.0.0.1 | `cfg.PORT` | `python -m tmrl --server` |
| Trainer | 127.0.0.1 | `cfg.LOCAL_PORT_TRAINER` | `python -m tmrl --trainer` |
| Worker(s) | 127.0.0.1 | `cfg.LOCAL_PORT_WORKER` | `python -m tmrl --worker` |

**config.json settings:**
```json
{
  "LOCALHOST_WORKER": true,
  "LOCALHOST_TRAINER": true,
  "PUBLIC_IP_SERVER": "127.0.0.1"
}
```

**Advantages:**
- No network configuration required
- Fastest communication (local IPC)
- Simplified debugging

**Limitations:**
- Resource contention (trainer and environment compete for CPU/GPU)
- Limited scalability

**Sources:** [tmrl/config/config_constants.py:55-60]()

### Multi-Machine Deployment (Local Network)

Components distributed across machines on same LAN:

**Local Network Topology**

```mermaid
graph TB
    subgraph LAN["Local Area Network 192.168.1.0/24"]
        subgraph Server_Machine["Server Machine<br/>192.168.1.10"]
            S["Server<br/>Port: 5555"]
        end
        
        subgraph Trainer_Machine["Trainer Machine<br/>192.168.1.20<br/>GPU available"]
            T["Trainer<br/>Connects to 192.168.1.10:5555"]
        end
        
        subgraph Worker_Machine_1["Worker Machine 1<br/>192.168.1.30"]
            W1["Worker + TrackMania<br/>Connects to 192.168.1.10:5555"]
        end
        
        subgraph Worker_Machine_2["Worker Machine 2<br/>192.168.1.31"]
            W2["Worker + TrackMania<br/>Connects to 192.168.1.10:5555"]
        end
    end
    
    W1 <--> S
    W2 <--> S
    T <--> S
```

**config.json settings:**
```json
{
  "LOCALHOST_WORKER": false,
  "LOCALHOST_TRAINER": false,
  "PUBLIC_IP_SERVER": "192.168.1.10",
  "PORT": 5555
}
```

**Advantages:**
- Dedicated hardware for each task
- Multiple workers scale data collection
- Trainer uses full GPU without environment overhead

**Requirements:**
- Machines can reach each other via network
- Same password in config.json on all machines
- Firewall allows traffic on `cfg.PORT`

**Sources:** [README.md:476-498](), [tmrl/tuto/competition/custom_actor_module.py:38-44]()

### Internet Deployment (HPC Cluster)

Trainer on remote HPC cluster, workers on local machines:

**Internet Deployment Security**

```mermaid
graph TB
    subgraph Home_Network["Home Network<br/>Public IP: 203.0.113.50"]
        subgraph NAT["NAT / Router<br/>Port forward 5555 -> 192.168.1.10:5555"]
            S["Server<br/>192.168.1.10:5555<br/>TLS enabled"]
        end
        
        W["Workers<br/>TrackMania machines"]
    end
    
    subgraph Internet["Internet"]
        FW["Firewall traversal"]
    end
    
    subgraph HPC_Cluster["HPC Cluster<br/>University / Cloud"]
        T["Trainer<br/>GPU node<br/>Connects to 203.0.113.50:5555"]
    end
    
    W <--> S
    S <--> FW
    FW <--> T
```

**config.json settings (all machines):**
```json
{
  "LOCALHOST_WORKER": false,
  "LOCALHOST_TRAINER": false,
  "PUBLIC_IP_SERVER": "203.0.113.50",
  "PORT": 5555,
  "TLS": true,
  "PASSWORD": "strong_password_here",
  "TLS_CREDENTIALS_DIRECTORY": "/path/to/tls/certs"
}
```

**Security Requirements:**
1. **Enable TLS:** Set `"TLS": true` in config.json
2. **Strong Password:** Use unique password (not reused elsewhere)
3. **TLS Certificates:**
   - Server: Generate certificate and key (see tlspyo docs)
   - Clients: Copy server certificate to credentials directory
4. **Port Forwarding:** Configure router to forward `cfg.PORT` to server machine

**Security Warning (from README):**

> THIS IS A SECURITY BREACH IF YOU START USING `tmrl` ON A PUBLIC NETWORK.

Without TLS, all data (including password) is transmitted unencrypted.

**Sources:** [README.md:129-153](), [tmrl/config/config_constants.py:115-131]()

### Cloud Deployment Pattern

Run server and trainer on cloud VMs, workers locally:

| Component | Location | Advantages |
|-----------|----------|------------|
| Server | Cloud VM (low cost) | Static public IP, always available |
| Trainer | Cloud GPU instance | High-performance training, cost-effective |
| Workers | Local machines | Avoid streaming game video over Internet |

This pattern minimizes bandwidth (only compressed samples and weights transferred) while leveraging cloud GPU resources.

**Sources:** [README.md:476-498]()

## Configuration Reference

**Key Distributed Training Parameters:**

| Parameter | Location | Default | Purpose |
|-----------|----------|---------|---------|
| `RUN_NAME` | config.json | - | Identifies this training run |
| `PORT` | config.json | - | Server public port |
| `PASSWORD` | config.json | - | Authentication credential |
| `TLS` | config.json | false | Enable TLS encryption |
| `LOCALHOST_WORKER` | config.json | true | Workers on same machine as server |
| `LOCALHOST_TRAINER` | config.json | true | Trainer on same machine as server |
| `PUBLIC_IP_SERVER` | config.json | - | Server IP address |
| `LOCAL_PORT_SERVER` | config.json | - | Server's local tlspyo port |
| `LOCAL_PORT_TRAINER` | config.json | - | Trainer's local tlspyo port |
| `LOCAL_PORT_WORKER` | config.json | - | Worker's local tlspyo port |
| `BUFFER_SIZE` | config.json | 268435456 | Socket buffer size (bytes) |
| `HEADER_SIZE` | config.json | - | tlspyo header size (bytes) |
| `BUFFERS_MAXLEN` | config.json | - | Maximum samples in buffer |
| `NB_WORKERS` | config.json | -1 | Max workers (-1 = unlimited) |

**Sources:** [tmrl/config/config_constants.py:43-131](), [README.md:142-148]()

## Advanced Topics

### Expert Mode (Data Collection Only)

Workers can run in "expert mode" to collect demonstrations without receiving weight updates:

```python
rw.run(test_episode_interval=0, nb_episodes=np.inf, expert=True)
```

This mode:
- Collects and sends samples continuously
- Ignores incoming weight updates
- Useful for human demonstrations or baseline policies

**Sources:** [tmrl/networking.py:721-733]()

### Model History Tracking

Workers can save a history of received policies:

```python
RolloutWorker(
    model_history=10,  # Save every 10th received model
    model_path_history="/path/to/weights/run_name_"
)
```

Saved as: `run_name_0.tmod`, `run_name_10.tmod`, `run_name_20.tmod`, etc.

**Sources:** [tmrl/networking.py:441-513](), [tmrl/config/config_constants.py:97]()

### CRC Debugging

Enable cyclic redundancy check for custom pipelines:

```python
RolloutWorker(crc_debug=True)
Memory(crc_debug=True)
```

Stores original samples in `info['crc_sample']` and verifies reconstruction after compression/decompression cycle. Useful for validating custom `sample_compressor` implementations.

**Sources:** [tmrl/networking.py:578-623](), [tmrl/config/config_constants.py:86]()

### Checkpoint Updating

The `updater_fn` parameter allows updating checkpoints when resuming training:

```python
def update_run_instance(run_instance, run_cls):
    # Modify checkpoint to use new hyperparameters
    run_instance.agent.lr_actor = 0.00001
    return run_instance

Trainer(
    training_cls=training_cls,
    checkpoint_path="path/to/checkpoint.tcpt",
    updater_fn=update_run_instance
)
```

Called after loading checkpoint, before training resumes. Enables hyperparameter tuning mid-training.

**Sources:** [tmrl/networking.py:354-373](), [tmrl/custom/custom_checkpoints.py:1-50]()

---

