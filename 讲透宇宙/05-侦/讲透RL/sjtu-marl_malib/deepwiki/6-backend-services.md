<!-- source: DeepWiki mcp.deepwiki.com · repo sjtu-marl/malib · page 6 Backend Services · fetched 2026-11-13 -->

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/dashboard.png](docs/imgs/dashboard.png)
- [docs/source/deployment.rst](docs/source/deployment.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [malib/agent/agent_interface.py](malib/agent/agent_interface.py)
- [malib/common/strategy_spec.py](malib/common/strategy_spec.py)
- [malib/rollout/inference/ray/server.py](malib/rollout/inference/ray/server.py)
- [malib/runner.py](malib/runner.py)

</details>



## Purpose and Scope

This page provides an overview of MALib's Ray actor-based backend services that enable distributed coordination across the training infrastructure. These services form the backbone of MALib's parallel training capabilities by providing centralized parameter storage, experience replay management, and distributed policy evaluation.

The three core backend services are:
- **ParameterServer**: Centralized weight storage and synchronization ([detailed documentation](#6.1))
- **OfflineDataset**: Experience replay and data pipeline management ([detailed documentation](#6.2))  
- **InferenceWorkerSet**: Distributed policy evaluation and action computation ([detailed documentation](#6.3))

For information about how these services are used during training, see [Training Infrastructure](#3). For details on distributed execution architecture, see [Distributed Execution with Ray](#3.2).

---

## Backend Services Architecture

Backend services are implemented as Ray actors that provide cluster-wide coordination. They are initialized at the start of training and accessed by name across all worker nodes.

**Backend Services Integration**

```mermaid
graph TB
    subgraph "Ray Cluster"
        HEAD["Ray Head Node<br/>Orchestration"]
        
        subgraph "Named Backend Actors"
            PS["ParameterServer<br/>settings.PARAMETER_SERVER_ACTOR"]
            DS["OfflineDataset<br/>settings.OFFLINE_DATASET_ACTOR"]
        end
        
        subgraph "Training Actors"
            AGENT1["AgentInterface<br/>Training Worker"]
            AGENT2["AgentInterface<br/>Training Worker"]
        end
        
        subgraph "Rollout System"
            ROLLOUT_MGR["RolloutWorkerManager"]
            INF_SET["RayInferenceWorkerSet"]
        end
    end
    
    AGENT1 -->|"create_table()<br/>set_weights()<br/>get_weights()"| PS
    AGENT2 -->|"create_table()<br/>set_weights()<br/>get_weights()"| PS
    
    AGENT1 -->|"start_consumer_pipe()<br/>end_consumer_pipe()"| DS
    AGENT2 -->|"start_consumer_pipe()<br/>end_consumer_pipe()"| DS
    
    ROLLOUT_MGR -->|"add()<br/>lock/unlock"| DS
    INF_SET -->|"get_weights()"| PS
    
    HEAD -.manages.-> PS
    HEAD -.manages.-> DS
```

**Sources**: [malib/agent/agent_interface.py:43-44](), [malib/runner.py:34-57](), [malib/rollout/inference/ray/server.py:44]()

---

## Service Initialization

Backend services are initialized by the runner before any training or rollout workers are created. The `start_servers()` function creates both backend actors as named Ray actors.

**Service Initialization Flow**

```mermaid
sequenceDiagram
    participant Runner as malib.runner
    participant Ray as Ray Cluster
    participant PS as ParameterServer
    participant DS as OfflineDataset
    participant Scenario as Scenario
    
    Runner->>Ray: ray.init()
    Runner->>Runner: start_servers()
    
    Runner->>PS: OfflineDataset.as_remote(num_cpus=0)<br/>.options(name, max_concurrency=100)<br/>.remote(table_capacity)
    PS-->>Runner: offline_dataset_server
    Runner->>PS: offline_dataset_server.start()
    
    Runner->>DS: ParameterServer.as_remote(num_cpus=1)<br/>.options(name, max_concurrency=100)<br/>.remote()
    DS-->>Runner: parameter_server
    Runner->>DS: parameter_server.start()
    
    Runner->>Scenario: scenario.parameter_server = parameter_server
    Runner->>Scenario: scenario.offline_dataset_server = offline_dataset_server
    
    Note over Scenario: Scenario execution plan can now<br/>use backend services
```

**Sources**: [malib/runner.py:34-57](), [malib/runner.py:60-94]()

The initialization logic in [malib/runner.py:34-57]() shows:

```python
def start_servers(data_table_capacity: int = 100000):
    try:
        offline_dataset_server = (
            OfflineDataset.as_remote(num_cpus=0)
            .options(name=settings.OFFLINE_DATASET_ACTOR, max_concurrency=100)
            .remote(table_capacity=data_table_capacity)
        )
        ray.get(offline_dataset_server.start.remote())
    except ValueError:
        Logger.warning("detected existing offline dataset server")
        offline_dataset_server = ray.get_actor(settings.OFFLINE_DATASET_ACTOR)
```

Both services are created with:
- **Named actors** using `settings.PARAMETER_SERVER_ACTOR` and `settings.OFFLINE_DATASET_ACTOR` for cluster-wide discovery
- **High concurrency** (`max_concurrency=100`) to handle many simultaneous requests
- **Error handling** to detect and reuse existing servers

**Sources**: [malib/runner.py:34-57]()

---

## Resource Configuration

Backend services are configured with specific resource requirements to optimize their roles:

| Service | CPUs | GPUs | Max Concurrency | Purpose |
|---------|------|------|-----------------|---------|
| `OfflineDataset` | 0 | 0 | 100 | Pure I/O operations, memory-based storage |
| `ParameterServer` | 1 | 0 | 100 | CPU for parameter serialization/deserialization |
| `RayInferenceWorkerSet` | Variable | Optional | N/A | Depends on policy evaluation needs |

The `OfflineDataset` uses 0 CPUs because it primarily performs memory operations and queue management. The `ParameterServer` uses 1 CPU to handle parameter serialization and deserialization operations efficiently.

**Sources**: [malib/runner.py:37-38](), [malib/runner.py:48-49]()

---

## Client Connection Pattern

Training and rollout workers connect to backend services by name after they are initialized. The `AgentInterface` provides a `connect()` method that establishes connections with retry logic.

**Connection Pattern**

```mermaid
graph TB
    subgraph "Agent Initialization"
        AGENT_INIT["AgentInterface.__init__()"]
        CONNECT["connect(max_tries=10)"]
    end
    
    subgraph "Service Discovery"
        GET_PS["ray.get_actor(parameter_server_ref)"]
        GET_DS["ray.get_actor(dataset_server_ref)"]
    end
    
    subgraph "Usage"
        ADD_POL["add_policies()"]
        TRAIN["train()"]
        PUSH["push() / pull()"]
    end
    
    AGENT_INIT -->|"_parameter_server = None<br/>_offline_dataset = None"| CONNECT
    CONNECT -->|"retry up to max_tries"| GET_PS
    CONNECT -->|"retry up to max_tries"| GET_DS
    
    GET_PS -->|"sets _parameter_server"| ADD_POL
    GET_DS -->|"sets _offline_dataset"| ADD_POL
    
    ADD_POL --> TRAIN
    TRAIN --> PUSH
```

**Sources**: [malib/agent/agent_interface.py:160-188](), [malib/agent/agent_interface.py:135-136]()

The connection logic in [malib/agent/agent_interface.py:160-188]() implements retry logic:

```python
def connect(
    self,
    max_tries: int = 10,
    dataset_server_ref: str = None,
    parameter_server_ref: str = None,
):
    parameter_server_ref = parameter_server_ref or settings.PARAMETER_SERVER_ACTOR
    dataset_server_ref = dataset_server_ref or settings.OFFLINE_DATASET_ACTOR

    while max_tries > 0:
        try:
            if self._parameter_server is None:
                self._parameter_server = ray.get_actor(parameter_server_ref)
            if self._offline_dataset is None:
                self._offline_dataset = ray.get_actor(dataset_server_ref)
            break
        except Exception as e:
            Logger.debug(f"{e}")
            max_tries -= 1
            time.sleep(1)
            continue
```

**Sources**: [malib/agent/agent_interface.py:160-188]()

---

## Service Integration Patterns

Backend services integrate with different components of the training infrastructure through well-defined patterns:

### Training Agent Integration

`AgentInterface` instances interact with both backend services during training:

**Parameter Server Integration**:
- [malib/agent/agent_interface.py:211-218](): Creates tables and initializes weights when adding new policies
- [malib/agent/agent_interface.py:246-260](): Pushes updated weights after training steps (`push()`)
- [malib/agent/agent_interface.py:261-277](): Pulls latest weights before evaluation (`pull()`)
- [malib/agent/agent_interface.py:309-319](): Syncs parameters after each training epoch

**Offline Dataset Integration**:
- [malib/agent/agent_interface.py:347-356](): Requests data batches via `start_consumer_pipe()`
- [malib/agent/agent_interface.py:359](): Retrieves batches from the data queue
- [malib/agent/agent_interface.py:380-382](): Closes the data pipeline via `end_consumer_pipe()`

**Sources**: [malib/agent/agent_interface.py:190-397]()

### Inference Worker Integration

`RayInferenceWorkerSet` primarily interacts with the `ParameterServer`:

- [malib/rollout/inference/ray/server.py:72](): Stores reference to parameter server during initialization
- [malib/rollout/inference/ray/server.py:135-142](): Fetches latest policy weights before computing actions
- [malib/rollout/inference/ray/server.py:178-183](): Creates new policy instances using `StrategySpec`

**Sources**: [malib/rollout/inference/ray/server.py:50-200]()

---

## Data Flow Through Backend Services

The following diagram illustrates how data flows through backend services during a typical training iteration:

**Training Iteration Data Flow**

```mermaid
sequenceDiagram
    participant Rollout as RolloutWorkerManager
    participant Inf as RayInferenceWorkerSet
    participant PS as ParameterServer
    participant DS as OfflineDataset
    participant Agent as AgentInterface
    
    Note over Rollout: Episode Collection
    Rollout->>Inf: compute_action(dataframes)
    Inf->>PS: get_weights(spec_id, spec_policy_id)
    PS-->>Inf: weights
    Inf->>Inf: policy.compute_action()
    Inf-->>Rollout: action dataframes
    
    Rollout->>Rollout: simulate environment
    Rollout->>DS: add(data_request_identifier, batch)
    
    Note over Agent: Training Loop
    Agent->>DS: start_consumer_pipe(name, batch_size)
    DS-->>Agent: (pipe_id, queue)
    
    loop Training Steps
        Agent->>DS: queue.get()
        DS-->>Agent: batch_info
        Agent->>Agent: multiagent_post_process()
        Agent->>Agent: trainer(batch)
        Agent->>PS: set_weights(spec_id, spec_policy_id, state_dict)
    end
    
    Agent->>DS: end_consumer_pipe(identifier)
```

**Sources**: [malib/agent/agent_interface.py:321-390](), [malib/rollout/inference/ray/server.py:95-176]()

---

## Named Actor Discovery

Backend services use Ray's named actor feature for cluster-wide discovery. Actor names are defined in the `settings` module:

- `settings.PARAMETER_SERVER_ACTOR`: Name for the parameter server actor
- `settings.OFFLINE_DATASET_ACTOR`: Name for the offline dataset actor

Workers discover services using `ray.get_actor(name)`, which returns a reference to the named actor regardless of which node it runs on. This enables:

1. **Location transparency**: Workers don't need to know which node hosts the service
2. **Single instance**: Only one instance of each service exists per cluster
3. **Fault detection**: `ValueError` is raised if the named actor doesn't exist

**Sources**: [malib/runner.py:34-57](), [malib/agent/agent_interface.py:174-182]()

---

## Service Lifecycle Management

Backend services follow this lifecycle:

1. **Initialization**: Created by `start_servers()` in [malib/runner.py:34-57]()
2. **Registration**: Named using Ray's actor naming feature
3. **Connection**: Workers connect via `ray.get_actor()`
4. **Operation**: Services handle concurrent requests with `max_concurrency=100`
5. **Shutdown**: Terminated when Ray cluster shuts down

Error handling ensures idempotent initialization - if services already exist, the runner reuses them rather than failing:

```python
try:
    offline_dataset_server = (
        OfflineDataset.as_remote(num_cpus=0)
        .options(name=settings.OFFLINE_DATASET_ACTOR, max_concurrency=100)
        .remote(table_capacity=data_table_capacity)
    )
except ValueError:
    Logger.warning("detected existing offline dataset server")
    offline_dataset_server = ray.get_actor(settings.OFFLINE_DATASET_ACTOR)
```

**Sources**: [malib/runner.py:34-57]()

---

## Detailed Documentation

For detailed information about each backend service:

- **[Parameter Server](#6.1)**: Weight storage, synchronization strategies, table management
- **[Offline Dataset](#6.2)**: Experience replay, data pipeline architecture, producer-consumer patterns
- **[Inference Workers](#6.3)**: Policy evaluation, action computation, distributed inference

For information about how these services are used in training workflows, see [Training Infrastructure](#3) and [Runner and Orchestration](#3.1).

---

