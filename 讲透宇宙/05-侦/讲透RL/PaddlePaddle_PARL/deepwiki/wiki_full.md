# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [.teamcity/CHANGELOG.md](.teamcity/CHANGELOG.md)
- [.teamcity/Dockerfile](.teamcity/Dockerfile)
- [.teamcity/action_build.sh](.teamcity/action_build.sh)
- [.teamcity/build.sh](.teamcity/build.sh)
- [.teamcity/requirements.txt](.teamcity/requirements.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [parl/__init__.py](parl/__init__.py)
- [parl/remote/tests/log_server_test.py](parl/remote/tests/log_server_test.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page provides a high-level introduction to PARL (PArallel Reinforcement Learning), a flexible and high-efficiency reinforcement learning framework developed by PaddlePaddle. The document covers PARL's key features, core architectural principles, main system components, and how they integrate to support both single-machine and large-scale distributed RL training.

For detailed information on specific subsystems:
- Core three-layer abstractions: see [Core Architecture](#2)
- Distributed computing capabilities: see [Distributed Computing with XPARL](#3)
- Built-in algorithms: see [Reinforcement Learning Algorithms](#4)
- Installation instructions: see [Installation and Setup](#7)

## What is PARL?

PARL is a reinforcement learning framework that provides two primary capabilities:

1. **Framework-agnostic RL development**: A three-layer abstraction (Model, Algorithm, Agent) that separates neural network architecture, learning logic, and environment interaction, enabling algorithm implementations that work across multiple deep learning backends (PaddlePaddle, PyTorch, Fluid).

2. **Distributed computing infrastructure**: The XPARL system enables massive parallelization of RL training across CPU/GPU clusters through a simple decorator-based API, similar to Python's multiprocessing but distributed across machines.

**Sources**: [README.md:9-10](), [README.md:28-56](), [parl/__init__.py:1-55]()

## Key Features

PARL is designed around four core principles:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Reproducible** | Stable implementations of influential RL algorithms with verified benchmark results | Built-in algorithms in `parl/algorithms/` with example implementations in `examples/` |
| **Large Scale** | Support for high-performance parallelization with thousands of CPUs and multi-GPUs | XPARL distributed system in `parl/remote/` with Master-Worker-Job architecture |
| **Reusable** | Algorithms can be directly adapted to new tasks by defining only the forward network | Abstract base classes (`parl.Model`, `parl.Algorithm`, `parl.Agent`) allow drop-in algorithm usage |
| **Extensible** | Quick development of new algorithms by inheriting framework base classes | Clear separation of concerns through layered abstractions |

**Sources**: [README.md:29-36](), [README.cn.md:30-37]()

## Core Architecture

PARL's architecture consists of two independent but complementary pillars:

### Three-Layer RL Abstraction

```mermaid
graph TB
    subgraph "User Implementation"
        UserModel["User Model<br/>(inherits parl.Model)<br/>Neural network architecture"]
        UserAlg["User Algorithm<br/>(inherits parl.Algorithm)<br/>Learning logic: loss, optimization"]
        UserAgent["User Agent<br/>(inherits parl.Agent)<br/>Environment interaction"]
        TrainScript["train.py<br/>Training loop orchestration"]
    end
    
    subgraph "PARL Base Classes"
        ModelBase["parl/core/{backend}/model.py<br/>parl.Model base class"]
        AlgBase["parl/core/{backend}/algorithm.py<br/>parl.Algorithm base class"]
        AgentBase["parl/core/{backend}/agent.py<br/>parl.Agent base class"]
    end
    
    subgraph "Backend Implementations"
        PaddleBackend["parl/core/paddle/*<br/>PaddlePaddle ops"]
        TorchBackend["parl/core/torch/*<br/>PyTorch ops"]
        FluidBackend["parl/core/fluid/*<br/>Fluid ops"]
    end
    
    UserModel -.->|"inherits"| ModelBase
    UserAlg -.->|"inherits"| AlgBase
    UserAgent -.->|"inherits"| AgentBase
    
    UserAgent -->|"wraps"| UserAlg
    UserAlg -->|"uses"| UserModel
    TrainScript -->|"instantiates"| UserAgent
    
    ModelBase -.->|"backend selected via<br/>PARL_BACKEND env var"| PaddleBackend
    ModelBase -.->|"or"| TorchBackend
    ModelBase -.->|"or"| FluidBackend
```

**Separation of Concerns**:
- **Model** (`parl.Model`): Defines the neural network architecture (policy network, value function). Implemented as forward pass computation.
- **Algorithm** (`parl.Algorithm`): Defines the learning mechanism (loss functions, optimization steps). Contains one or more Models.
- **Agent** (`parl.Agent`): Manages environment interaction (action sampling, data collection, preprocessing). Wraps an Algorithm.

**Sources**: [README.md:39-53](), [parl/__init__.py:23-51]()

### Backend Selection Mechanism

PARL dynamically loads backend implementations at import time:

```mermaid
graph LR
    Import["import parl<br/>(parl/__init__.py:19-51)"]
    CheckEnv{"PARL_BACKEND<br/>environment variable<br/>set?"}
    AutoDetect{"Auto-detect<br/>installed frameworks"}
    
    PaddleLoad["from parl.core.paddle import *"]
    TorchLoad["from parl.core.torch import *"]
    FluidLoad["from parl.core.fluid import *"]
    
    Import --> CheckEnv
    CheckEnv -->|"Yes: 'paddle'"| PaddleLoad
    CheckEnv -->|"Yes: 'torch'"| TorchLoad
    CheckEnv -->|"Yes: 'fluid'"| FluidLoad
    CheckEnv -->|"No"| AutoDetect
    AutoDetect -->|"_HAS_PADDLE==True"| PaddleLoad
    AutoDetect -->|"_HAS_TORCH==True"| TorchLoad
    AutoDetect -->|"_HAS_FLUID==True"| FluidLoad
```

The backend determines which neural network framework is used for tensor operations. Algorithm implementations in `parl/algorithms/{backend}/` are backend-specific, but use the same API.

**Sources**: [parl/__init__.py:23-51]()

## System Components

### Distributed Computing System (XPARL)

The XPARL system enables transparent distributed execution through the `@parl.remote_class` decorator:

```mermaid
graph TB
    subgraph "Client Process"
        ClientScript["user_script.py<br/>parl.connect('master:port')"]
        RemoteDecorator["@parl.remote_class<br/>(parl/remote/remote_decorator.py)"]
        GlobalClient["GLOBAL_CLIENT singleton<br/>(parl/remote/client.py)"]
    end
    
    subgraph "Master Node"
        MasterServer["Master process<br/>(parl/remote/master.py)<br/>Port management, resource allocation"]
        WorkerMgr["WorkerManager<br/>Tracks available CPU/GPU resources"]
        MonitorServer["Monitor web server<br/>(parl/remote/monitor.py)<br/>Dashboard on monitor_port"]
    end
    
    subgraph "Worker Nodes (Cluster)"
        Worker1["Worker process<br/>(parl/remote/worker.py)<br/>Pre-initialized job pool"]
        Worker2["Worker process<br/>Pre-initialized job pool"]
        JobProcess["Job processes<br/>(parl/remote/job.py)<br/>Execute remote class instances"]
    end
    
    subgraph "CLI Tool"
        XparlCLI["xparl command<br/>(parl/remote/scripts.py)<br/>start, stop, connect, status"]
    end
    
    ClientScript -->|"uses"| RemoteDecorator
    RemoteDecorator -->|"creates proxies via"| GlobalClient
    GlobalClient <-->|"ZMQ socket"| MasterServer
    MasterServer --> WorkerMgr
    MasterServer --> MonitorServer
    MasterServer <-->|"ZMQ sockets"| Worker1
    MasterServer <-->|"ZMQ sockets"| Worker2
    Worker1 --> JobProcess
    Worker2 --> JobProcess
    GlobalClient <-.->|"Direct ZMQ connection<br/>for method calls"| JobProcess
    XparlCLI -->|"manages"| MasterServer
    XparlCLI -->|"manages"| Worker1
```

**XPARL Architecture**:
- **Master**: Resource coordinator that tracks workers and allocates jobs
- **Worker**: Maintains a pool of pre-initialized job processes with specified CPU/GPU resources
- **Job**: Executes remote class instances, receiving method invocations from clients
- **Client**: User code that connects to master and creates remote class instances via decorators

Communication uses two channels:
1. **Control plane**: Client ↔ Master ↔ Worker via ZMQ for resource allocation
2. **Data plane**: Client ↔ Job via direct ZMQ for high-throughput method invocation

**Sources**: [README.md:55-81](), [parl/__init__.py:53-54](), [parl/remote/]()

### Algorithm Implementations

PARL provides built-in implementations of standard RL algorithms:

```mermaid
graph TB
    subgraph "Algorithm Categories"
        ValueBased["Value-based<br/>DQN, DQN variants"]
        PolicyGrad["Policy Gradient<br/>PPO, REINFORCE"]
        ActorCritic["Actor-Critic<br/>DDPG, TD3, SAC, A2C"]
        MultiAgent["Multi-Agent<br/>MADDPG"]
        Distributed["Distributed<br/>IMPALA, ES"]
    end
    
    subgraph "Backend-Specific Implementations"
        PaddleAlg["parl/algorithms/paddle/<br/>dqn.py, ppo.py, ddpg.py, td3.py,<br/>sac.py, maddpg.py, impala.py"]
        TorchAlg["parl/algorithms/torch/<br/>dqn.py, ppo.py, ddpg.py, td3.py,<br/>sac.py, maddpg.py"]
    end
    
    subgraph "Example Usage"
        Examples["examples/<br/>DQN/, PPO/, DDPG/, TD3/, SAC/,<br/>MADDPG/, IMPALA/, A2C/"]
    end
    
    ValueBased --> PaddleAlg
    PolicyGrad --> PaddleAlg
    ActorCritic --> PaddleAlg
    MultiAgent --> PaddleAlg
    Distributed --> PaddleAlg
    
    ValueBased --> TorchAlg
    PolicyGrad --> TorchAlg
    ActorCritic --> TorchAlg
    MultiAgent --> TorchAlg
    
    PaddleAlg --> Examples
    TorchAlg --> Examples
```

Each algorithm is implemented as a subclass of `parl.Algorithm` and can be used with any compatible Model.

**Sources**: [README.md:105-120](), [parl/algorithms/]()

### Supporting Utilities

```mermaid
graph LR
    subgraph "Logging and Visualization"
        Logger["parl.utils.logger<br/>(parl/utils/logger.py)<br/>Colored console output"]
        Summary["parl.utils.summary<br/>(parl/utils/summary.py)<br/>TensorBoard/VisualDL integration"]
        CSVLogger["parl.utils.csv_logger<br/>(parl/utils/csv_logger.py)<br/>CSV metric logging"]
    end
    
    subgraph "Data Structures"
        ReplayMemory["parl.utils.ReplayMemory<br/>(parl/utils/replay_memory.py)<br/>Experience replay buffer"]
        Scheduler["parl.utils.scheduler<br/>(parl/utils/scheduler.py)<br/>Learning rate schedulers"]
    end
    
    subgraph "System Utilities"
        MachineInfo["parl.utils.machine_info<br/>(parl/utils/machine_info.py)<br/>GPU/XPU detection, IP resolution"]
        WindowsUtils["parl.utils.win_utils<br/>(parl/utils/win_utils.py)<br/>Windows compatibility"]
    end
```

**Sources**: [parl/utils/](), [README.md:53]()

## Package Structure

The PARL repository is organized as follows:

```
parl/
├── __init__.py              # Entry point: backend selection, exports
├── core/                    # Backend-specific implementations
│   ├── paddle/             # PaddlePaddle: Model, Algorithm, Agent
│   ├── torch/              # PyTorch: Model, Algorithm, Agent
│   └── fluid/              # Fluid (deprecated): Model, Algorithm, Agent
├── algorithms/             # Built-in algorithm implementations
│   ├── paddle/            # Paddle algorithms: DQN, PPO, DDPG, TD3, SAC, MADDPG, IMPALA
│   └── torch/             # Torch algorithms: DQN, PPO, DDPG, TD3, SAC, MADDPG
├── remote/                # Distributed computing system (XPARL)
│   ├── master.py          # Master node: resource management
│   ├── worker.py          # Worker node: job pool management
│   ├── job.py             # Job process: remote execution
│   ├── client.py          # Client interface: GLOBAL_CLIENT singleton
│   ├── remote_decorator.py # @parl.remote_class decorator
│   ├── monitor.py         # Web dashboard for cluster monitoring
│   └── scripts.py         # xparl CLI: start, stop, connect, status
├── utils/                 # Supporting utilities
│   ├── logger.py          # Logging utilities
│   ├── summary.py         # TensorBoard/VisualDL integration
│   ├── replay_memory.py   # Experience replay buffer
│   ├── scheduler.py       # Learning rate schedulers
│   ├── machine_info.py    # Hardware detection utilities
│   └── csv_logger.py      # CSV logging
└── env/                   # Environment wrappers
    └── multiagent_env.py  # Multi-agent environment wrapper

examples/                  # Example implementations and tutorials
├── QuickStart/           # Basic tutorial
├── DQN/, PPO/, SAC/, TD3/, DDPG/ # Single-agent algorithms
├── MADDPG/               # Multi-agent algorithm
├── IMPALA/, A2C/         # Distributed algorithms
└── tutorials/            # Beginner tutorials
```

**Sources**: [README.md:1-143](), [setup.py:62-101]()

## Installation and Dependencies

### Core Dependencies

PARL requires the following Python packages (from [setup.py:72-89]()):

- **Communication**: `pyzmq` (version-specific), `grpcio==1.37.0`, `protobuf>=3.14.0, <=3.20.0`
- **Serialization**: `cloudpickle` (version-specific)
- **Logging**: `tensorboardX==2.5`, `tensorboard<=2.11.0`, `flask>=1.0.4`, `flask_cors`
- **Utilities**: `scipy>=1.0.0`, `psutil>=5.6.2`, `pynvml`, `termcolor>=1.1.0`

### Backend Framework (Optional)

One of the following deep learning frameworks:
- **PaddlePaddle**: `paddlepaddle>=2.3.1` (recommended)
- **PyTorch**: `torch` (version flexible)
- **Fluid**: Legacy PaddlePaddle interface (deprecated)

PARL can be used for distributed computing alone without installing any deep learning framework.

### Installation

```bash
pip install parl
```

For detailed installation instructions, including environment configuration, see [Installation and Setup](#7).

**Sources**: [setup.py:72-89](), [README.md:84-94]()

## Usage Patterns

### Single-Machine Training

Basic RL training using PARL's three-layer abstraction:

```mermaid
sequenceDiagram
    participant Train as "train.py"
    participant Agent as "Agent instance"
    participant Algorithm as "Algorithm instance"
    participant Model as "Model instance"
    participant Env as "gym.Environment"
    
    Train->>Model: "Instantiate (network architecture)"
    Train->>Algorithm: "Instantiate (model, hyperparams)"
    Train->>Agent: "Instantiate (algorithm)"
    
    loop "Training episodes"
        Train->>Env: "env.reset()"
        Env-->>Train: "initial observation"
        
        loop "Episode steps"
            Train->>Agent: "agent.sample(obs) or predict(obs)"
            Agent->>Algorithm: "Forward pass"
            Algorithm->>Model: "model(obs)"
            Model-->>Algorithm: "network output"
            Algorithm-->>Agent: "action (with exploration)"
            Agent-->>Train: "action"
            
            Train->>Env: "env.step(action)"
            Env-->>Train: "next_obs, reward, done"
            
            Train->>Agent: "agent.learn(batch)"
            Agent->>Algorithm: "algorithm.learn()"
            Algorithm->>Model: "Backward pass, update parameters"
        end
    end
```

**Sources**: [README.md:39-53](), [README.cn.md:40-52]()

### Distributed Training

Using XPARL for parallel environment sampling:

```python
# Decorate a class to make it remotely executable
@parl.remote_class
class Actor(object):
    def __init__(self):
        # Initialize on remote worker
        pass
    
    def sample(self):
        # Execute on remote worker CPU
        return experience

# Connect to cluster
parl.connect('localhost:8037')

# Create remote actors (executed on worker machines)
actors = [Actor() for _ in range(10)]

# Collect experiences in parallel
experiences = [actor.sample() for actor in actors]  # No local computation
```

The `@parl.remote_class` decorator ([parl/remote/remote_decorator.py]()) transforms the class into a proxy that executes on cluster workers. Method calls are serialized and sent to remote job processes via ZMQ sockets.

**Sources**: [README.md:55-81](), [README.cn.md:55-80]()

## Testing and CI/CD

PARL uses a comprehensive testing infrastructure:

### Test Categories

The test suite is organized into multiple categories (defined in [CMakeLists.txt:20-27]()):

- **Unit tests**: Core functionality tests (`*_test.py`)
- **Backend-specific tests**: `*_test_paddle.py`, `*_test_torch.py`, `*_test_fluid.py`
- **Distributed tests**: `*_test.py` in `parl/remote/tests/`
- **Serial tests**: Tests that cannot run in parallel (`*_test_alone.py`)
- **Import tests**: Verify package imports work correctly (`parl/tests/import_test.py`)
- **Example tests**: Validate example implementations ([.teamcity/build.sh:32-90]())

### CI Pipeline

GitHub Actions workflows ([.github/workflows/unittest.yml]()):

1. **CheckStyle**: Code formatting and style verification
2. **PaddleTest**: Unit tests with PaddlePaddle backend (Python 3.8, 3.9)
3. **TorchTest**: Unit tests with PyTorch backend (Python 3.8)
4. **ExampleTest**: Integration tests running actual training examples

**Sources**: [CMakeLists.txt:1-125](), [.github/workflows/unittest.yml:1-114](), [.teamcity/build.sh:1-283]()

## Security Considerations

### XPARL Security Model

XPARL enables arbitrary code execution on cluster machines by design. The `@parl.remote_class` decorator uses `pickle` serialization to transfer class definitions and method invocations across machines, allowing remote workers to execute any Python code sent by clients.

**This is a feature, not a vulnerability**: RL environments require flexible execution capabilities for diverse environment wrappers and custom logic.

### Deployment Best Practices

When deploying XPARL clusters:

1. **Trust boundary**: Only allow trusted machines to join the cluster
2. **Network isolation**: Do not expose xparl ports to public internet
3. **Code trust**: Only execute trusted code on the cluster
4. **Monitoring**: Use the cluster monitor ([parl/remote/monitor.py]()) to track active connections

For detailed security considerations, see [Security Considerations](#9).

**Sources**: [README.md:130-142](), [README.cn.md:129-141]()

## Next Steps

- Learn the core abstractions in detail: [Core Architecture](#2)
- Set up a distributed cluster: [Getting Started with XPARL](#3.1)
- Explore built-in algorithms: [Reinforcement Learning Algorithms](#4)
- Follow beginner tutorials: [Tutorial Examples](#5)
- Install and configure PARL: [Installation and Setup](#7)

**Sources**: [README.md:96-101](), [README.cn.md:95-100]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/TD3/train.py](examples/TD3/train.py)
- [parl/__init__.py](parl/__init__.py)
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)

</details>



The Core Architecture section explains the fundamental design pattern that forms the foundation of PARL (PaddlePaddle Reinforcement Learning). This framework is built around a three-tier architecture that separates concerns in reinforcement learning algorithms, making them more reusable, maintainable, and modular.

## Overview of the Model-Algorithm-Agent Pattern

PARL's core architecture is centered around a three-tier design pattern that separates neural network definition, reinforcement learning algorithms, and environment interaction:

```mermaid
graph TD
    subgraph "PARL Core Architecture"
        direction TB
        Model["Model<br>(Neural Network Definition)"] --> |defines network structure| Algorithm["Algorithm<br>(Learning Method)"]
        Algorithm --> |provides learning capability| Agent["Agent<br>(Environment Interaction)"]
        Agent --> |updates parameters| Algorithm
        Algorithm --> |updates weights| Model
    end
    
    Environment["Environment"] <--> |actions/observations/rewards| Agent
```

This separation of concerns allows developers to:
1. Reuse neural network architectures across different algorithms
2. Apply the same algorithm with different network architectures 
3. Create agents with various exploration strategies while reusing algorithms
4. Swap components independently without affecting the entire system

Sources: [README.md:38-51](), [docs/tutorial/getting_started.rst:22-52](), [docs/zh_CN/tutorial/module.md:1-45]()

## Model Component

### Purpose and Requirements

The `Model` class is responsible for defining the neural network architecture (policy network or value function) that takes the environment state as input. Models must:

1. Inherit from `parl.Model`
2. Initialize network layers in the `__init__` method
3. Implement a `forward` method that defines the computation flow

```mermaid
classDiagram
    class Model {
        +__init__(self, *args, **kwargs)
        +forward(self, obs) : output
        +get_weights() : dict
        +set_weights(weights: dict) : None
        +sync_weights_to(target_model, decay=1.0) : None
    }
    
    class CustomModel {
        +Layer1
        +Layer2
        +LayerN
        +__init__(self, obs_dim, act_dim)
        +forward(self, x) : output
    }
    
    Model <|-- CustomModel : inherits
```

**Example Implementation:**

```python
class CartpoleModel(parl.Model):
    def __init__(self, obs_dim, act_dim):
        super(CartpoleModel, self).__init__()
        hid1_size = act_dim * 10
        self.fc1 = nn.Linear(obs_dim, hid1_size)
        self.fc2 = nn.Linear(hid1_size, act_dim)

    def forward(self, x):
        out = paddle.tanh(self.fc1(x))
        prob = F.softmax(self.fc2(out), axis=-1)
        return prob
```

Sources: [examples/QuickStart/cartpole_agent.py:14-81](), [docs/zh_CN/tutorial/module.md:16-36]()

## Algorithm Component

### Purpose and Requirements

The `Algorithm` class defines how to update the parameters of the `Model` based on data collected from the environment. It contains:

1. At least one `Model` object
2. Learning rate and other hyperparameters
3. Methods for learning from data and predicting actions

```mermaid
classDiagram
    class Algorithm {
        +model
        +__init__(self, model, *args, **kwargs)
        +predict(self, obs) : action
        +learn(self, *args, **kwargs) : loss
    }
    
    class PolicyGradient {
        +model
        +__init__(self, model, lr)
        +predict(self, obs) : action_probs
        +learn(self, obs, actions, rewards) : loss
    }
    
    class DQN {
        +model
        +target_model
        +__init__(self, model, gamma, lr)
        +predict(self, obs) : q_values
        +learn(self, obs, action, reward, next_obs, terminal) : loss
        +sync_target() : None
    }
    
    Algorithm <|-- PolicyGradient : inherits
    Algorithm <|-- DQN : inherits
```

PARL provides many algorithm implementations (DQN, DDPG, TD3, SAC, PPO, etc.) that can be imported directly. For most use cases, you don't need to implement your own algorithm.

**Example Usage:**

```python
model = CartpoleModel(obs_dim=obs_dim, act_dim=act_dim)
algorithm = parl.algorithms.PolicyGradient(model, lr=LEARNING_RATE)
```

Sources: [examples/DQN/train.py:96-97](), [docs/zh_CN/tutorial/module.md:39-49](), [examples/QuickStart/train.py:86-89]()

## Agent Component

### Purpose and Requirements

The `Agent` class is responsible for:
- Interacting with the environment to generate training data
- Preprocessing data before feeding it to the algorithm
- Providing exploration and exploitation strategies

Every agent must:
1. Inherit from `parl.Agent`
2. Call `super(AgentClassName, self).__init__(algorithm)` in `__init__`
3. Implement three core methods:
   - `predict`: Return deterministic actions for evaluation
   - `sample`: Return exploratory actions for training
   - `learn`: Process data and call algorithm's learn method

```mermaid
classDiagram
    class AgentBase {
        +alg
        +__init__(self, algorithm)
        +predict(self, *args, **kwargs)* : action
        +sample(self, *args, **kwargs)* : action
        +learn(self, *args, **kwargs)* : loss
        +get_weights() : dict
        +set_weights(weights) : None
        +save(save_path) : None
        +restore(save_path) : None
        +train() : None
        +eval() : None
    }
    
    class CustomAgent {
        +alg
        +__init__(self, algorithm, *args, **kwargs)
        +predict(self, obs) : action
        +sample(self, obs) : action
        +learn(self, obs, action, reward, *args) : loss
    }
    
    AgentBase <|-- CustomAgent : inherits
```

**Example Implementation:**

```python
class CartpoleAgent(parl.Agent):
    def __init__(self, algorithm):
        super(CartpoleAgent, self).__init__(algorithm)

    def sample(self, obs):
        obs = paddle.to_tensor(obs, dtype='float32')
        prob = self.alg.predict(obs)
        prob = prob.numpy()
        act = np.random.choice(len(prob), 1, p=prob)[0]
        return act

    def predict(self, obs):
        obs = paddle.to_tensor(obs, dtype='float32')
        prob = self.alg.predict(obs)
        act = int(prob.argmax())
        return act

    def learn(self, obs, act, reward):
        act = np.expand_dims(act, axis=-1)
        reward = np.expand_dims(reward, axis=-1)
        obs = paddle.to_tensor(obs, dtype='float32')
        act = paddle.to_tensor(act, dtype='int32')
        reward = paddle.to_tensor(reward, dtype='float32')
        loss = self.alg.learn(obs, act, reward)
        return float(loss)
```

Sources: [examples/QuickStart/cartpole_agent.py:14-81](), [parl/core/agent_base.py:14-89](), [docs/zh_CN/tutorial/module.md:52-108]()

## Data Flow and Component Integration

The following diagram illustrates how the components interact during a training cycle:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent
    participant Alg as Algorithm
    participant Model
    
    Agent->>Env: action = agent.sample(obs)
    Env->>Agent: next_obs, reward, done = env.step(action)
    Agent->>Agent: Store experience in replay memory
    
    loop Training
        Agent->>Agent: Retrieve batch from replay memory
        Agent->>Agent: Preprocess data (convert to tensor, etc.)
        Agent->>Alg: loss = alg.learn(obs, action, reward, ...)
        Alg->>Model: predictions = model(obs)
        Model-->>Alg: Return predictions
        Alg->>Alg: Calculate loss based on predictions
        Alg->>Model: Update model parameters
        Model-->>Alg: Updated model
        Alg-->>Agent: Return loss
    end
    
    note over Agent,Model: For evaluation (no updates)
    Agent->>Alg: action = alg.predict(obs)
    Alg->>Model: predictions = model(obs)
    Model-->>Alg: Return predictions
    Alg-->>Agent: Return best action
```

Sources: [examples/DQN/train.py:35-56](), [examples/QuickStart/train.py:28-42](), [examples/DDPG/train.py:36-66]()

## Parameter Management

PARL provides several methods for managing model parameters:

### Saving and Loading

Agents provide methods to save and load model parameters:

```python
# Save parameters
agent.save('./model_dir')

# Load parameters
agent.restore('./model_dir')
```

### Weight Synchronization 

For algorithms requiring target networks (like DQN, DDPG):

```python
# Common pattern in DQN agents
if self.global_step % self.update_target_steps == 0:
    self.alg.sync_target()
```

### Weight Transfer (for Distributed Training)

For parallel training and actor-critic architectures:

```python
# Get weights from learner
weights = agent.get_weights()

# Set weights on remote actors
actor.set_weights(weights)
```

### Exporting for Inference

PARL provides a way to export models for deployment:

```python
# Save inference model (full model)
agent.save_inference_model(
    './inference_model', 
    [[None, obs_dim]], 
    ['float32']
)

# For actor-critic models, save only the actor
agent.save_inference_model(
    './inference_model',
    [[None, obs_dim]],
    ['float32'],
    agent.alg.model.actor_model
)
```

Sources: [parl/core/paddle/agent.py:91-209](), [docs/zh_CN/tutorial/param.md:1-36](), [examples/DQN/train.py:121-128]()

## Deep Learning Framework Support

PARL supports multiple deep learning frameworks as backends:

```mermaid
graph TD
    subgraph "Backend Framework Selection"
        Start["PARL Initialization"] --> EnvVar{"PARL_BACKEND<br>environment variable<br>set?"}
        EnvVar -->|Yes| UseEnvVar["Use specified backend:<br>paddle, fluid, or torch"]
        EnvVar -->|No| CheckFrameworks{"Check installed<br>frameworks"}
        CheckFrameworks -->|PaddlePaddle found| UsePaddle["Use paddle backend"]
        CheckFrameworks -->|Only Fluid found| UseFluid["Use fluid backend"]
        CheckFrameworks -->|Only PyTorch found| UseTorch["Use torch backend"]
        CheckFrameworks -->|Multiple found| UseDefault["Use paddle by default<br>(with warning)"]
    end
```

When creating custom models, algorithms, and agents, the base classes are automatically imported from the appropriate backend module, making the code backend-agnostic.

Sources: [parl/__init__.py:23-51](), [parl/algorithms/__init__.py:15-39]()

## Training Loop Example

Here's how the components work together in a typical training loop:

```python
# Initialize components
model = CartpoleModel(obs_dim=obs_dim, act_dim=act_dim)
algorithm = parl.algorithms.PolicyGradient(model, lr=LEARNING_RATE)
agent = CartpoleAgent(algorithm)

# Training loop
for episode in range(num_episodes):
    obs = env.reset()
    episode_reward = 0
    
    # Collect episode data
    obs_list, action_list, reward_list = [], [], []
    while True:
        obs_list.append(obs)
        action = agent.sample(obs)  # Exploration
        action_list.append(action)
        
        obs, reward, done, _ = env.step(action)
        reward_list.append(reward)
        episode_reward += reward
        
        if done:
            break
    
    # Process rewards (e.g., calculate discounted returns)
    processed_rewards = calculate_returns(reward_list)
    
    # Learn from collected data
    agent.learn(
        np.array(obs_list),
        np.array(action_list),
        np.array(processed_rewards)
    )
    
    # Periodically evaluate
    if episode % eval_interval == 0:
        evaluate(agent, env)
```

Sources: [examples/QuickStart/train.py:77-125](), [examples/DQN/train.py:97-129]()

## Key Features of Model-Algorithm-Agent Pattern

1. **Clear Separation of Concerns**:
   - Model: Neural network architecture
   - Algorithm: Learning method
   - Agent: Environment interaction and exploration

2. **Composability**:
   - Same model can be used with different algorithms
   - Same algorithm can be used with different models and agents
   - Same agent structure can be used with different algorithm-model pairs

3. **Reusability**:
   - Basic building blocks can be reused across different RL tasks
   - Implementations of standard algorithms can be reused with custom models

4. **Extensibility**:
   - New models, algorithms, and agents can be added by inheriting from base classes
   - Custom components can be integrated with existing ones

Sources: [README.md:38-51](), [docs/tutorial/getting_started.rst:22-52](), [README.cn.md:39-51]()

The Core Architecture of PARL provides a solid foundation for implementing reinforcement learning algorithms in a structured and modular way. By following this pattern, developers can focus on specific aspects of their implementation without having to rebuild everything from scratch.

---

# Page: Model, Algorithm, and Agent Abstractions

# Model, Algorithm, and Agent Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [benchmark/torch/maddpg/README.md](benchmark/torch/maddpg/README.md)
- [benchmark/torch/maddpg/simple_agent.py](benchmark/torch/maddpg/simple_agent.py)
- [benchmark/torch/maddpg/simple_model.py](benchmark/torch/maddpg/simple_model.py)
- [benchmark/torch/maddpg/train.py](benchmark/torch/maddpg/train.py)
- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/MADDPG/README.md](examples/MADDPG/README.md)
- [examples/MADDPG/simple_agent.py](examples/MADDPG/simple_agent.py)
- [examples/MADDPG/simple_model.py](examples/MADDPG/simple_model.py)
- [examples/MADDPG/train.py](examples/MADDPG/train.py)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/TD3/train.py](examples/TD3/train.py)
- [parl/__init__.py](parl/__init__.py)
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)
- [parl/algorithms/paddle/maddpg.py](parl/algorithms/paddle/maddpg.py)
- [parl/algorithms/torch/maddpg.py](parl/algorithms/torch/maddpg.py)
- [parl/env/multiagent_env.py](parl/env/multiagent_env.py)
- [parl/env/multiagent_simple_env.py](parl/env/multiagent_simple_env.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of PARL's three-layer abstraction pattern: **Model**, **Algorithm**, and **Agent**. These abstractions form the core architectural design that enables framework-agnostic reinforcement learning development, code reusability, and clear separation of concerns.

This page focuses on the conceptual design and practical implementation of these abstractions. For information about how PARL supports multiple deep learning backends (PaddlePaddle, PyTorch), see [Backend Framework Support](#2.2). For built-in algorithm implementations, see [Reinforcement Learning Algorithms](#4).

---

## Architecture Overview

PARL enforces a strict hierarchical abstraction where each layer has a well-defined responsibility. The three layers are composed recursively: **Agent** wraps **Algorithm**, which wraps **Model**.

```mermaid
graph TB
    subgraph "Layer 3: Agent"
        Agent["parl.Agent<br/>Environment Interaction"]
    end
    
    subgraph "Layer 2: Algorithm"
        Algorithm["parl.Algorithm<br/>Learning Logic"]
    end
    
    subgraph "Layer 1: Model"
        Model["parl.Model<br/>Neural Networks"]
    end
    
    subgraph "External Systems"
        Env["gym.Environment<br/>obs, reward, done"]
        Backend["Deep Learning Backend<br/>PaddlePaddle / PyTorch"]
    end
    
    Agent -->|"wraps"| Algorithm
    Algorithm -->|"wraps"| Model
    Model -->|"uses"| Backend
    Agent <-->|"interacts"| Env
    
    Agent -->|"sample(obs)<br/>predict(obs)<br/>learn(batch)"| Agent
    Algorithm -->|"predict(obs)<br/>learn(data)<br/>sync_target()"| Algorithm
    Model -->|"policy(obs)<br/>value(obs, act)"| Model
```

**Sources:** [README.md:39-53](), [parl/__init__.py:23-51]()

---

## Model Abstraction

### Purpose

The `Model` layer defines the **neural network architecture** used for policy and/or value estimation. A Model represents the forward computation graph that maps observations to actions (policy network) or state-action pairs to values (critic network).

### Responsibilities

| Responsibility | Description |
|----------------|-------------|
| **Network Definition** | Define neural network layers and parameters |
| **Forward Pass** | Implement forward computation for policy and/or value functions |
| **Backend Abstraction** | Use backend-specific tensor operations (Paddle or PyTorch) |
| **Parameter Access** | Provide methods to retrieve network parameters for optimization |

### Base Class API

Models inherit from `parl.Model` and typically implement the following methods:

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +policy(obs) tensor
        +value(obs, action) tensor
        +get_actor_params() list
        +get_critic_params() list
        +sync_weights_to(target_model, decay) void
    }
    
    class CartpoleModel {
        +fc1: Linear
        +fc2: Linear
        +policy(obs) logits
    }
    
    class MujocoModel {
        +actor_model: Actor
        +critic_model: Critic
        +policy(obs) action
        +value(obs, action) Q_value
        +get_actor_params() list
        +get_critic_params() list
    }
    
    class MAModel {
        +actor_model: ActorModel
        +critic_model: CriticModel
        +policy(obs) action_distribution
        +value(obs_n, act_n) Q_value
        +get_actor_params() list
        +get_critic_params() list
    }
    
    Model <|-- CartpoleModel
    Model <|-- MujocoModel
    Model <|-- MAModel
```

### Implementation Examples

#### Simple Policy Network (DQN)

The simplest model only requires a `policy()` method that outputs action logits or Q-values:

```python
# Conceptual example - actual implementation in user code
class CartpoleModel(parl.Model):
    def __init__(self, obs_dim, act_dim):
        super(CartpoleModel, self).__init__()
        self.fc1 = nn.Linear(obs_dim, 128)
        self.fc2 = nn.Linear(128, act_dim)
    
    def policy(self, obs):
        # Forward pass: obs -> Q-values
        x = F.relu(self.fc1(obs))
        return self.fc2(x)
```

**Sources:** [examples/DQN/train.py:96]()

#### Actor-Critic Model (DDPG)

More complex models separate actor (policy) and critic (value) networks:

[examples/DDPG/mujoco_model.py:25-70]()

Key structure:
- **Actor network**: `policy(obs)` returns continuous actions
- **Critic network**: `value(obs, action)` returns Q-value
- **Parameter accessors**: `get_actor_params()` and `get_critic_params()` enable separate optimization

**Sources:** [examples/DDPG/mujoco_model.py:1-70]()

#### Multi-Agent Model (MADDPG)

Multi-agent scenarios may require centralized critics that observe all agents' states:

[examples/MADDPG/simple_model.py:21-112]()

Key features:
- **ActorModel**: Per-agent policy network (decentralized execution)
- **CriticModel**: Centralized critic taking all observations and actions as input
- **Continuous vs Discrete**: Actor returns mean/std for continuous or logits for discrete actions

**Sources:** [examples/MADDPG/simple_model.py:1-112]()

---

## Algorithm Abstraction

### Purpose

The `Algorithm` layer implements the **learning logic** for parameter updates. Algorithms define how to compute loss functions and update model parameters based on training data. This layer is backend-agnostic at the API level, though implementations are backend-specific.

### Responsibilities

| Responsibility | Description |
|----------------|-------------|
| **Loss Computation** | Define loss functions (TD error, policy gradient, etc.) |
| **Parameter Updates** | Configure optimizers and perform gradient descent |
| **Target Networks** | Manage target network synchronization (if applicable) |
| **Action Sampling** | Provide methods for exploration during training |
| **Prediction** | Provide methods for exploitation during evaluation |

### Base Class API

```mermaid
classDiagram
    class Algorithm {
        <<abstract>>
        +model: Model
        +target_model: Model
        +predict(obs) action
        +sample(obs) action
        +learn(batch_data) loss
        +sync_target(decay) void
    }
    
    class DQN {
        +model: Model
        +target_model: Model
        +gamma: float
        +lr: float
        +predict(obs) action
        +learn(obs, act, reward, next_obs, terminal) loss
        +sync_target(decay) void
    }
    
    class DDPG {
        +model: Model
        +target_model: Model
        +gamma: float
        +tau: float
        +actor_optimizer: Optimizer
        +critic_optimizer: Optimizer
        +predict(obs) action
        +sample(obs) action
        +learn(obs, act, reward, next_obs, terminal) critic_loss, actor_loss
        +sync_target(decay) void
    }
    
    class MADDPG {
        +model: Model
        +target_model: Model
        +agent_index: int
        +continuous_actions: bool
        +predict(obs) action
        +sample(obs, use_target_model) action
        +Q(obs_n, act_n, use_target_model) Q_value
        +learn(obs_n, act_n, target_q) cost
    }
    
    Algorithm <|-- DQN
    Algorithm <|-- DDPG
    Algorithm <|-- MADDPG
```

### Algorithm-Model Relationship

Algorithms wrap Models and are responsible for:
1. Creating optimizers for model parameters
2. Calling model forward passes (`policy()`, `value()`)
3. Computing loss from model outputs
4. Updating model parameters via backpropagation

```mermaid
sequenceDiagram
    participant Alg as Algorithm
    participant Model as Model
    participant Opt as Optimizer
    participant Backend as DL Backend
    
    Note over Alg,Backend: Training Step
    Alg->>Model: policy(obs)
    Model->>Backend: forward pass
    Backend-->>Model: action_logits
    Model-->>Alg: action_logits
    
    Alg->>Model: value(obs, action)
    Model->>Backend: forward pass
    Backend-->>Model: Q_value
    Model-->>Alg: Q_value
    
    Alg->>Alg: compute_loss(Q_value, target)
    
    Alg->>Opt: zero_grad()
    Alg->>Backend: loss.backward()
    Alg->>Opt: step()
    Opt->>Model: update parameters
```

**Sources:** [parl/algorithms/paddle/maddpg.py:25-196]()

### Implementation Examples

#### Value-Based Algorithm (DQN)

DQN uses a single Q-network and target network for stability:

```python
# Conceptual structure from parl.algorithms.DQN
class DQN(parl.Algorithm):
    def __init__(self, model, gamma=0.99, lr=0.001):
        self.model = model
        self.target_model = deepcopy(model)
        self.gamma = gamma
        self.optimizer = Adam(parameters=model.parameters(), lr=lr)
    
    def predict(self, obs):
        # Greedy action selection
        Q_values = self.model.policy(obs)
        return argmax(Q_values)
    
    def learn(self, obs, action, reward, next_obs, terminal):
        # Compute TD error and update Q-network
        pred_Q = self.model.policy(obs)
        next_Q = self.target_model.policy(next_obs)
        target_Q = reward + (1 - terminal) * self.gamma * max(next_Q)
        loss = mse_loss(pred_Q[action], target_Q)
        
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()
        return loss
```

**Sources:** [examples/DQN/train.py:97]()

#### Actor-Critic Algorithm (DDPG, TD3, SAC)

Actor-critic methods maintain separate optimizers for policy and value:

[parl/algorithms/paddle/maddpg.py:73-80]()

Key methods:
- **`predict(obs)`**: Uses policy network for deterministic action
- **`sample(obs)`**: Adds exploration noise to action
- **`learn()`**: Updates both actor and critic networks
- **`_actor_learn()`**: Policy gradient update
- **`_critic_learn()`**: TD error minimization

**Sources:** [examples/DDPG/train.py:101-102](), [parl/algorithms/paddle/maddpg.py:147-184]()

#### Multi-Agent Algorithm (MADDPG)

MADDPG extends DDPG to multi-agent settings with centralized training:

[parl/algorithms/paddle/maddpg.py:25-196]()

Key features:
- **Agent Index**: Each algorithm instance represents one agent
- **Centralized Critic**: `Q(obs_n, act_n)` takes all agents' observations/actions
- **Decentralized Actor**: `policy(obs)` only uses local observation
- **Action Space Handling**: Supports both continuous and discrete actions

**Sources:** [parl/algorithms/paddle/maddpg.py:1-196](), [parl/algorithms/torch/maddpg.py:1-196]()

---

## Agent Abstraction

### Purpose

The `Agent` layer serves as the **interface between the environment and the algorithm**. Agents handle data I/O, preprocessing, and manage the training/evaluation loop. This is where environment-specific logic resides.

### Responsibilities

| Responsibility | Description |
|----------------|-------------|
| **Environment Interaction** | Receive observations, output actions |
| **Data Preprocessing** | Normalize observations, clip rewards, etc. |
| **Experience Storage** | Interface with replay memory (if applicable) |
| **Action Selection** | Choose between exploration and exploitation |
| **Training Coordination** | Batch data and trigger algorithm updates |
| **Model Persistence** | Save and restore trained models |

### Base Class API

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +algorithm: Algorithm
        +sample(obs) action
        +predict(obs) action
        +learn(batch) loss
        +save(path) void
        +restore(path) void
    }
    
    class CartpoleAgent {
        +alg: DQN
        +e_greed: float
        +sample(obs) action
        +predict(obs) action
        +learn(obs, act, reward, next_obs, terminal) loss
    }
    
    class MujocoAgent {
        +alg: DDPG/TD3/SAC
        +act_dim: int
        +expl_noise: float
        +sample(obs) action
        +predict(obs) action
        +learn(obs, act, reward, next_obs, terminal) loss
    }
    
    class MAAgent {
        +alg: MADDPG
        +agent_index: int
        +rpm: ReplayMemory
        +sample(obs) action
        +predict(obs) action
        +learn(agents) critic_cost
        +add_experience(obs, act, reward, next_obs, terminal) void
    }
    
    Agent <|-- CartpoleAgent
    Agent <|-- MujocoAgent
    Agent <|-- MAAgent
```

### Agent-Algorithm Relationship

Agents wrap Algorithms and coordinate the training workflow:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent as Agent
    participant RPM as ReplayMemory
    participant Alg as Algorithm
    
    Note over Env,Alg: Episode Loop
    
    Env->>Agent: obs = reset()
    
    loop Each Step
        Agent->>Alg: sample(obs)
        Alg-->>Agent: action (with exploration)
        Agent->>Env: step(action)
        Env-->>Agent: next_obs, reward, done
        
        Agent->>RPM: append(obs, action, reward, next_obs, done)
        
        alt Memory Sufficient
            Agent->>RPM: sample_batch(batch_size)
            RPM-->>Agent: batch_data
            Agent->>Alg: learn(batch_data)
            Alg-->>Agent: loss
        end
    end
    
    Note over Env,Alg: Evaluation
    Agent->>Alg: predict(obs)
    Alg-->>Agent: action (greedy)
```

**Sources:** [examples/DQN/train.py:35-56](), [examples/DDPG/train.py:36-66]()

### Implementation Examples

#### Simple Agent (DQN)

Basic agents handle epsilon-greedy exploration:

```python
# Conceptual example
class CartpoleAgent(parl.Agent):
    def __init__(self, algorithm, act_dim, e_greed=0.1):
        super(CartpoleAgent, self).__init__(algorithm)
        self.act_dim = act_dim
        self.e_greed = e_greed
    
    def sample(self, obs):
        # Epsilon-greedy exploration
        if random.random() < self.e_greed:
            return random.randint(0, self.act_dim - 1)
        else:
            return self.predict(obs)
    
    def predict(self, obs):
        # Greedy action selection
        obs = to_tensor(obs)
        action = self.alg.predict(obs)
        return action.numpy()
    
    def learn(self, obs, action, reward, next_obs, terminal):
        # Forward to algorithm
        return self.alg.learn(obs, action, reward, next_obs, terminal)
```

**Sources:** [examples/DQN/train.py:98-99]()

#### Continuous Control Agent (DDPG)

Agents for continuous action spaces add Gaussian noise for exploration:

[examples/DDPG/mujoco_agent.py:20-54]()

Key methods:
- **`sample(obs)`**: Adds exploration noise to predicted action
- **`predict(obs)`**: Returns deterministic action from policy
- **`learn()`**: Converts numpy data to tensors and calls algorithm

**Sources:** [examples/DDPG/mujoco_agent.py:1-54]()

#### Multi-Agent Agent (MADDPG)

Multi-agent scenarios require coordinated learning across agents:

[examples/MADDPG/simple_agent.py:21-125]()

Key features:
- **Replay Memory**: Each agent maintains its own experience buffer
- **Coordinated Sampling**: Uses shared indices to sample aligned experiences
- **Target Q Computation**: Computes targets using all agents' target policies
- **Batch Learning**: Updates every 100 steps instead of every step

**Sources:** [examples/MADDPG/simple_agent.py:1-125]()

---

## Instantiation and Usage Flow

### Standard Training Pattern

The typical workflow follows this pattern:

```mermaid
graph LR
    A["1. Define Model"] --> B["2. Create Algorithm"]
    B --> C["3. Create Agent"]
    C --> D["4. Training Loop"]
    
    D --> E["agent.sample(obs)"]
    E --> F["env.step(action)"]
    F --> G["rpm.append(transition)"]
    G --> H["agent.learn(batch)"]
    H --> D
    
    D --> I["5. Evaluation"]
    I --> J["agent.predict(obs)"]
```

### Code Example: Single-Agent RL

Complete instantiation from DQN example:

[examples/DQN/train.py:84-123]()

**Step-by-step breakdown:**

1. **Model instantiation** (line 96):
   ```python
   model = CartpoleModel(obs_dim=obs_dim, act_dim=act_dim)
   ```

2. **Algorithm instantiation** (line 97):
   ```python
   alg = DQN(model, gamma=GAMMA, lr=LEARNING_RATE)
   ```

3. **Agent instantiation** (lines 98-99):
   ```python
   agent = CartpoleAgent(alg, act_dim=act_dim, e_greed=0.1, e_greed_decrement=1e-6)
   ```

4. **Training loop** (lines 111-113):
   ```python
   action = agent.sample(obs)
   next_obs, reward, done, _ = env.step(action)
   agent.learn(batch_obs, batch_action, batch_reward, batch_next_obs, batch_done)
   ```

5. **Evaluation** (line 116):
   ```python
   eval_reward = run_evaluate_episodes(agent, render=False)
   ```

**Sources:** [examples/DQN/train.py:84-142]()

### Code Example: Multi-Agent RL

Multi-agent instantiation from MADDPG example:

[examples/MADDPG/train.py:96-169]()

**Key differences:**
- Multiple Model/Algorithm/Agent instances (one per agent)
- Agents share experiences through coordinated replay sampling
- Learning requires passing all agents for centralized training

**Sources:** [examples/MADDPG/train.py:96-169]()

---

## Benefits of the Three-Layer Design

### Separation of Concerns

| Layer | What It Knows | What It Doesn't Know |
|-------|---------------|---------------------|
| **Model** | Network architecture, forward pass | Loss functions, optimization, environments |
| **Algorithm** | Loss computation, optimization | Environment details, action selection strategies |
| **Agent** | Environment interaction, data flow | Neural network architectures, loss functions |

### Code Reusability

```mermaid
graph TB
    subgraph "Same Algorithm, Different Models"
        ModelA["CartPole Model<br/>(2 FC layers)"]
        ModelB["Atari Model<br/>(CNN layers)"]
        DQN["DQN Algorithm"]
        ModelA --> DQN
        ModelB --> DQN
    end
    
    subgraph "Same Model, Different Algorithms"
        Model["Mujoco Model<br/>(Actor-Critic)"]
        DDPG["DDPG Algorithm"]
        TD3["TD3 Algorithm"]
        SAC["SAC Algorithm"]
        Model --> DDPG
        Model --> TD3
        Model --> SAC
    end
    
    subgraph "Same Agent Logic, Different Algorithms"
        AgentLogic["Mujoco Agent<br/>(Gaussian noise)"]
        DDPG2["DDPG"]
        TD32["TD3"]
        SAC2["SAC"]
        DDPG2 --> AgentLogic
        TD32 --> AgentLogic
        SAC2 --> AgentLogic
    end
```

### Backend Agnosticism

The abstraction enables switching backends without changing algorithm/agent code:

| Component | Backend Dependency | Location |
|-----------|-------------------|----------|
| **Model** | ✓ High | Implementation uses backend-specific operations |
| **Algorithm** | ✓ Medium | Uses backend tensor types, but logic is abstract |
| **Agent** | ✗ None | Works with numpy arrays at environment boundary |

Backend selection happens at import time:

[parl/__init__.py:23-51]()

**Sources:** [parl/__init__.py:1-55](), [parl/algorithms/__init__.py:15-39]()

### Extensibility

To implement a new algorithm:

1. **Define Model**: Inherit from `parl.Model`, implement required methods
2. **Define Algorithm**: Inherit from `parl.Algorithm`, implement loss computation
3. **Define Agent**: Inherit from `parl.Agent`, implement action selection
4. **Use Built-ins**: Mix custom models with built-in algorithms, or vice versa

Example: Using built-in DDPG with custom model:

[examples/DDPG/train.py:100-103]()

---

## Summary Table

| Abstraction | File Location | Key Methods | Primary Responsibility |
|-------------|---------------|-------------|----------------------|
| **Model** | User-defined or `parl.core.{backend}` | `policy()`, `value()`, `get_actor_params()` | Neural network architecture |
| **Algorithm** | `parl/algorithms/{backend}/*.py` | `predict()`, `sample()`, `learn()`, `sync_target()` | Loss computation and optimization |
| **Agent** | User-defined or examples | `sample()`, `predict()`, `learn()`, `save()`, `restore()` | Environment interaction and data flow |

**Sources:** [README.md:39-53](), [examples/DQN/train.py:96-99](), [examples/DDPG/train.py:100-103](), [examples/MADDPG/train.py:106-124]()

---

# Page: Backend Framework Support

# Backend Framework Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)
- [docs/zh_CN/Overview.md](docs/zh_CN/Overview.md)
- [docs/zh_CN/tutorial/csv_logger.md](docs/zh_CN/tutorial/csv_logger.md)
- [docs/zh_CN/xparl/example1.md](docs/zh_CN/xparl/example1.md)
- [docs/zh_CN/xparl/example2.md](docs/zh_CN/xparl/example2.md)
- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/TD3/train.py](examples/TD3/train.py)
- [parl/__init__.py](parl/__init__.py)
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)
- [parl/utils/csv_logger.py](parl/utils/csv_logger.py)
- [parl/utils/tests/csv_logger_test.py](parl/utils/tests/csv_logger_test.py)
- [parl/utils/tests/not_import_dl_framework_test.py](parl/utils/tests/not_import_dl_framework_test.py)
- [parl/utils/utils.py](parl/utils/utils.py)

</details>



## Purpose and Scope

This document explains how PARL supports multiple deep learning frameworks (backends) and performs runtime backend selection. PARL's core abstractions—Model, Algorithm, and Agent—remain consistent across all backends, enabling users to write framework-agnostic reinforcement learning code while leveraging their preferred deep learning library.

For information about the three-layer abstraction design itself, see [Model, Algorithm, and Agent Abstractions](#2.1). For details on algorithm implementations in specific backends, see [Reinforcement Learning Algorithms](#4).

## Supported Deep Learning Backends

PARL supports three deep learning frameworks as backends:

| Backend | Description | Minimum Version | Status |
|---------|-------------|----------------|--------|
| **paddle** | PaddlePaddle 2.x (dynamic graph mode) | 2.3.1 | Primary, actively maintained |
| **fluid** | PaddlePaddle 1.x (static graph mode) | 1.8.5 | Legacy support for paddle < 2.0.0 |
| **torch** | PyTorch | Compatible versions | Fully supported |

The backend system enables users to switch between frameworks without rewriting algorithm code, as the Model/Algorithm/Agent abstractions provide a unified interface.

Sources: [README.md:85-88](), [parl/__init__.py:24-36]()

## Backend Selection Architecture

### Backend Selection Flow

```mermaid
flowchart TD
    Start["import parl"]
    CheckIgnore{"XPARL_igonre_core<br/>env var set?"}
    SkipCore["Skip core module loading<br/>(parallel computation only)"]
    CheckEnv{"PARL_BACKEND<br/>env var set?"}
    ValidateEnv["Validate: must be<br/>'paddle', 'fluid', or 'torch'"]
    LoadPaddleEnv["from parl.core.paddle import *"]
    LoadFluidEnv["from parl.core.fluid import *"]
    LoadTorchEnv["from parl.core.torch import *"]
    AutoDetect["check_installed_framework()"]
    CheckPaddle{"_HAS_PADDLE<br/>== True?"}
    CheckFluid{"_HAS_FLUID<br/>== True?"}
    CheckTorch{"_HAS_TORCH<br/>== True?"}
    LoadPaddleAuto["from parl.core.paddle import *<br/>paddle.disable_signal_handler()"]
    LoadFluidAuto["from parl.core.fluid import *"]
    LoadTorchAuto["from parl.core.torch import *"]
    LoadAlgo["from parl import algorithms"]
    LoadRemote["from parl.remote import<br/>remote_class, connect"]
    CheckWindows{"_IS_WINDOWS?"}
    End["Backend ready"]

    Start --> CheckIgnore
    CheckIgnore -->|Yes| SkipCore
    CheckIgnore -->|No| CheckEnv
    CheckEnv -->|Yes| ValidateEnv
    ValidateEnv -->|paddle| LoadPaddleEnv
    ValidateEnv -->|fluid| LoadFluidEnv
    ValidateEnv -->|torch| LoadTorchEnv
    CheckEnv -->|No| AutoDetect
    AutoDetect --> CheckPaddle
    CheckPaddle -->|Yes| LoadPaddleAuto
    CheckPaddle -->|No| CheckFluid
    CheckFluid -->|Yes| LoadFluidAuto
    CheckFluid -->|No| CheckTorch
    CheckTorch -->|Yes| LoadTorchAuto
    CheckTorch -->|No| LoadAlgo
    LoadPaddleEnv --> LoadAlgo
    LoadFluidEnv --> LoadAlgo
    LoadTorchEnv --> LoadAlgo
    LoadPaddleAuto --> LoadAlgo
    LoadFluidAuto --> LoadAlgo
    LoadTorchAuto --> LoadAlgo
    LoadAlgo --> CheckWindows
    SkipCore --> CheckWindows
    CheckWindows -->|No| LoadRemote
    CheckWindows -->|Yes| End
    LoadRemote --> End
```

**Backend Selection Flow Diagram**: Shows how PARL determines which backend to load at import time.

The backend selection happens in two stages:

1. **Core Module Selection** ([parl/\_\_init\_\_.py:23-51]()): Determines which backend implementation to load for Model, Algorithm, and Agent base classes
2. **Algorithm Module Selection** ([parl/algorithms/\_\_init\_\_.py:20-39]()): Loads backend-specific algorithm implementations (DQN, PPO, etc.)

Both stages follow the same selection logic, ensuring consistency throughout the framework.

Sources: [parl/__init__.py:23-51](), [parl/algorithms/__init__.py:20-39]()

## Backend Detection Mechanism

### Framework Detection Process

PARL automatically detects which deep learning frameworks are installed using a multiprocessing-based approach to safely isolate framework imports:

```mermaid
flowchart TD
    Start["check_installed_framework()"]
    CreateManager["mp.Manager()<br/>shared dict"]
    CreateProcess["mp.Process(target=check)"]
    ProcessStart["Process starts"]
    
    TryPaddle["try: import paddle"]
    GetVersion["paddle.__version__"]
    CheckVersion{"version < 200<br/>&& version != 0?"}
    SetFluid["_HAS_FLUID = True"]
    SetPaddle["_HAS_PADDLE = True"]
    PaddleError["_HAS_FLUID = False<br/>_HAS_PADDLE = False"]
    
    TryTorch["try: import torch"]
    SetTorch["_HAS_TORCH = True"]
    TorchError["_HAS_TORCH = False"]
    
    ProcessJoin["Process joins"]
    UpdateGlobals["Update global<br/>_HAS_FLUID, _HAS_PADDLE,<br/>_HAS_TORCH"]
    End["Detection complete"]
    
    Start --> CreateManager
    CreateManager --> CreateProcess
    CreateProcess --> ProcessStart
    ProcessStart --> TryPaddle
    TryPaddle -->|Success| GetVersion
    TryPaddle -->|ImportError| PaddleError
    GetVersion --> CheckVersion
    CheckVersion -->|Yes| SetFluid
    CheckVersion -->|No| SetPaddle
    SetFluid --> TryTorch
    SetPaddle --> TryTorch
    PaddleError --> TryTorch
    TryTorch -->|Success| SetTorch
    TryTorch -->|ImportError| TorchError
    SetTorch --> ProcessJoin
    TorchError --> ProcessJoin
    ProcessJoin --> UpdateGlobals
    UpdateGlobals --> End
```

**Framework Detection Process Diagram**: Illustrates the multiprocessing-based detection mechanism.

The detection uses a separate process ([parl/utils/utils.py:96-148]()) to prevent framework initialization side effects from affecting the main process. This is critical because:

- Framework imports can modify global state
- Some frameworks register signal handlers or allocate resources
- Import failures should not crash the main process

On Windows, a simplified detection mechanism is used ([parl/utils/utils.py:69-94]()) due to platform-specific multiprocessing limitations.

Sources: [parl/utils/utils.py:96-157]()

## Backend-Specific Implementation Structure

### Package Organization

```mermaid
graph TB
    subgraph "Entry Points"
        Init["parl/__init__.py<br/>(Backend selector)"]
        AlgInit["parl/algorithms/__init__.py<br/>(Algorithm selector)"]
    end
    
    subgraph "Core Abstractions"
        CorePaddle["parl/core/paddle/<br/>- agent.py<br/>- model.py<br/>- algorithm.py"]
        CoreTorch["parl/core/torch/<br/>- agent.py<br/>- model.py<br/>- algorithm.py"]
        CoreFluid["parl/core/fluid/<br/>- agent.py<br/>- model.py<br/>- algorithm.py"]
    end
    
    subgraph "Algorithm Implementations"
        AlgPaddle["parl/algorithms/paddle/<br/>- dqn.py<br/>- ppo.py<br/>- ddpg.py<br/>- td3.py<br/>- sac.py<br/>- maddpg.py"]
        AlgTorch["parl/algorithms/torch/<br/>- dqn.py<br/>- ppo.py<br/>- ddpg.py<br/>- td3.py<br/>- sac.py"]
        AlgFluid["parl/algorithms/fluid/<br/>- dqn.py<br/>- ppo.py<br/>- ddpg.py"]
    end
    
    subgraph "User Code"
        UserModel["class MyModel(parl.Model)"]
        UserAlg["alg = parl.algorithms.DQN(model)"]
        UserAgent["class MyAgent(parl.Agent)"]
    end
    
    Init -->|"PARL_BACKEND=paddle"| CorePaddle
    Init -->|"PARL_BACKEND=torch"| CoreTorch
    Init -->|"PARL_BACKEND=fluid"| CoreFluid
    
    AlgInit -->|"PARL_BACKEND=paddle"| AlgPaddle
    AlgInit -->|"PARL_BACKEND=torch"| AlgTorch
    AlgInit -->|"PARL_BACKEND=fluid"| AlgFluid
    
    UserModel -.->|"inherits"| CorePaddle
    UserModel -.->|"inherits"| CoreTorch
    UserModel -.->|"inherits"| CoreFluid
    
    UserAlg -.->|"uses"| AlgPaddle
    UserAlg -.->|"uses"| AlgTorch
    UserAlg -.->|"uses"| AlgFluid
    
    UserAgent -.->|"inherits"| CorePaddle
    UserAgent -.->|"inherits"| CoreTorch
    UserAgent -.->|"inherits"| CoreFluid
```

**Backend Package Structure Diagram**: Shows how backend-specific code is organized in separate directories.

Each backend has its own implementation of:

1. **Core abstractions** in `parl/core/<backend>/`:
   - `Model`: Base class for neural network definitions
   - `Algorithm`: Base class for learning algorithms
   - `Agent`: Base class for environment interaction

2. **Algorithm implementations** in `parl/algorithms/<backend>/`:
   - DQN, PPO, DDPG, TD3, SAC, and other algorithms
   - Each algorithm has backend-specific tensor operations

The directory structure ensures complete isolation between backends, preventing namespace collisions and allowing independent development.

Sources: [parl/__init__.py:29-51](), [parl/algorithms/__init__.py:22-35]()

## Controlling Backend Selection

### Method 1: Environment Variable (Explicit Selection)

Users can explicitly specify the backend before importing PARL:

```bash
# Use PaddlePaddle 2.x
export PARL_BACKEND=paddle
python train.py

# Use PyTorch
export PARL_BACKEND=torch
python train.py

# Use PaddlePaddle 1.x (Fluid)
export PARL_BACKEND=fluid
python train.py
```

When `PARL_BACKEND` is set, PARL validates it must be one of `['fluid', 'paddle', 'torch']` and loads only that backend ([parl/\_\_init\_\_.py:24-36]()).

### Method 2: Automatic Detection (Default Behavior)

If `PARL_BACKEND` is not set, PARL auto-detects available frameworks with the following priority:

1. **PaddlePaddle 2.x (paddle)** - Preferred if installed
2. **PaddlePaddle 1.x (fluid)** - Legacy support
3. **PyTorch (torch)** - Alternative if PaddlePaddle not available

When multiple frameworks are available, PARL logs an informational message:

```
PARL detects two backend frameworks: paddle, torch. Use paddle by default.
To use torch as backend, `export PARL_BACKEND=torch` before running the scripts.
```

This message appears in the console when PARL detects multiple backends ([parl/\_\_init\_\_.py:43-45]()).

### Method 3: No Backend (Parallel Computation Only)

For users who only need PARL's distributed computing capabilities without any deep learning functionality:

```bash
export XPARL_igonre_core=true
python parallel_script.py
```

This skips loading any backend framework ([parl/\_\_init\_\_.py:23](), [parl/utils/tests/not_import_dl_framework_test.py:23-29]()), allowing:
- `@parl.remote_class` decorator for parallel computation
- `parl.connect()` for cluster connection
- No import of paddle, torch, or any deep learning framework

Sources: [parl/__init__.py:23-54](), [README.md:85-88](), [parl/utils/tests/not_import_dl_framework_test.py:20-32]()

## Framework-Agnostic User API

### Unified Interface Across Backends

The key benefit of PARL's backend system is that user code remains identical regardless of which backend is selected:

```python
import parl
import numpy as np

# Define Model - backend-agnostic code
class CartpoleModel(parl.Model):
    def __init__(self, obs_dim, act_dim):
        super(CartpoleModel, self).__init__()
        # Backend-specific tensor operations happen internally
        self.fc1 = nn.Linear(obs_dim, 128)
        self.fc2 = nn.Linear(128, act_dim)
    
    def forward(self, obs):
        # Backend handles tensor ops automatically
        out = F.relu(self.fc1(obs))
        return self.fc2(out)

# Use built-in algorithm - same API across backends
model = CartpoleModel(obs_dim=4, act_dim=2)
alg = parl.algorithms.DQN(model, gamma=0.99, lr=0.001)

# Agent inherits backend-specific implementation
class CartpoleAgent(parl.Agent):
    def __init__(self, algorithm, act_dim):
        super(CartpoleAgent, self).__init__(algorithm)
        self.act_dim = act_dim
    
    def sample(self, obs):
        # Backend handles tensor conversion internally
        return self.alg.predict(obs)

agent = CartpoleAgent(alg, act_dim=2)
```

The code above works identically with `PARL_BACKEND=paddle` or `PARL_BACKEND=torch`. The backend selection only affects:

- Which tensor library is used internally (`paddle.Tensor` vs `torch.Tensor`)
- Which optimizer implementations are used
- Which low-level operations are called

The Model/Algorithm/Agent abstractions remain the same across all backends.

Sources: [examples/DQN/train.py:96-99](), [examples/QuickStart/train.py:86-89](), [README.md:44-51]()

## Backend-Specific Neural Network Layers

While the high-level API is unified, the actual neural network definitions use backend-specific layer classes:

### PaddlePaddle Backend

```python
import paddle
import paddle.nn as nn
import paddle.nn.functional as F

class ActorModel(parl.Model):
    def __init__(self, obs_dim, action_dim):
        super(ActorModel, self).__init__()
        self.l1 = nn.Linear(obs_dim, 400)      # paddle.nn.Linear
        self.l2 = nn.Linear(400, 300)
        self.l3 = nn.Linear(300, action_dim)
    
    def forward(self, obs):
        a = F.relu(self.l1(obs))                # paddle.nn.functional.relu
        a = F.relu(self.l2(a))
        return paddle.tanh(self.l3(a))          # paddle.tanh
```

### PyTorch Backend

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class ActorModel(parl.Model):
    def __init__(self, obs_dim, action_dim):
        super(ActorModel, self).__init__()
        self.l1 = nn.Linear(obs_dim, 400)      # torch.nn.Linear
        self.l2 = nn.Linear(400, 300)
        self.l3 = nn.Linear(300, action_dim)
    
    def forward(self, obs):
        a = F.relu(self.l1(obs))                # torch.nn.functional.relu
        a = F.relu(self.l2(a))
        return torch.tanh(self.l3(a))          # torch.tanh
```

Users must import the correct framework's modules in their Model definitions, but the Algorithm and Agent layers remain framework-agnostic.

Sources: [examples/DDPG/mujoco_model.py:15-69]()

## Version Compatibility and Validation

### PaddlePaddle Version Detection

PARL distinguishes between PaddlePaddle 1.x (Fluid) and 2.x (Paddle) using version parsing:

```python
def get_fluid_version():
    import paddle
    paddle_version = int(paddle.__version__.replace('.', '').split('-')[0])
    return paddle_version

# Version < 200 → Fluid (1.x)
# Version >= 200 → Paddle (2.x)
if paddle_version < 200 and paddle_version != 0:
    assert paddle_version >= 185, "PARL requires paddle >= 1.8.5 and paddle < 2.0.0"
    _HAS_FLUID = True
else:
    _HAS_PADDLE = True
```

The version detection logic ([parl/utils/utils.py:57-60](), [parl/utils/utils.py:78-84]()) ensures:
- PaddlePaddle 1.x users get the `fluid` backend
- PaddlePaddle 2.x users get the `paddle` backend
- Minimum version requirements are enforced

### Special Platform Considerations

**Windows Platform**: Uses simplified framework detection without multiprocessing due to Windows-specific spawn behavior ([parl/utils/utils.py:150-156]()).

**Signal Handling**: When PaddlePaddle is selected, PARL disables paddle's signal handler to prevent conflicts with xparl's job control:

```python
if _HAS_PADDLE:
    import paddle
    paddle.disable_signal_handler()  # Prevents interference with xparl
    from parl.core.paddle import *
```

This is necessary because xparl needs to manage process signals for distributed job termination ([parl/\_\_init\_\_.py:39-42]()).

Sources: [parl/utils/utils.py:57-156](), [parl/__init__.py:39-42]()

## Usage Examples from the Codebase

### DQN Example with Automatic Backend Selection

```python
# examples/DQN/train.py
import parl
from parl.algorithms import DQN

# PARL automatically selects available backend
model = CartpoleModel(obs_dim=obs_dim, act_dim=act_dim)
alg = DQN(model, gamma=GAMMA, lr=LEARNING_RATE)
agent = CartpoleAgent(alg, act_dim=act_dim)
```

The DQN algorithm works with both paddle and torch backends. The actual backend is determined at import time based on environment variable or auto-detection.

Sources: [examples/DQN/train.py:96-99](), [examples/DQN/train.py:24]()

### DDPG Example with Paddle Backend

```python
# examples/DDPG/train.py
from parl.algorithms import DDPG

# Works with paddle backend (default if installed)
model = MujocoModel(obs_dim, action_dim)
algorithm = DDPG(
    model, gamma=GAMMA, tau=TAU, 
    actor_lr=ACTOR_LR, critic_lr=CRITIC_LR
)
agent = MujocoAgent(algorithm, action_dim)
```

Sources: [examples/DDPG/train.py:100-103]()

### Multi-Backend Testing in CI/CD

The continuous integration system tests PARL against multiple backends to ensure API consistency:

```bash
# .teamcity/scripts (conceptual)
# Test with PaddlePaddle
export PARL_BACKEND=paddle
python -m pytest tests/

# Test with PyTorch  
export PARL_BACKEND=torch
python -m pytest tests/
```

This ensures that algorithm implementations maintain identical behavior across backends.

Sources: [README.md:85-88]()

## Backend System Summary

### Key Design Principles

| Principle | Implementation |
|-----------|----------------|
| **Runtime Selection** | Backend chosen at `import parl` time, not compile time |
| **Graceful Degradation** | Automatic fallback to available backends if preferred not installed |
| **Framework Isolation** | Separate directories for each backend prevent conflicts |
| **Unified API** | Model/Algorithm/Agent abstractions identical across backends |
| **Optional Deep Learning** | Can use xparl parallel features without any DL framework |

### Backend Selection Priority

```mermaid
flowchart LR
    Check["Backend Selection"]
    Explicit["Explicit via<br/>PARL_BACKEND"]
    Auto["Automatic Detection"]
    Priority1["1. paddle (2.x)"]
    Priority2["2. fluid (1.x)"]
    Priority3["3. torch"]
    None["No Backend<br/>(parallel only)"]
    
    Check --> Explicit
    Check --> Auto
    Explicit --> Priority1
    Explicit --> Priority2
    Explicit --> Priority3
    Auto --> Priority1
    Priority1 -->|Not found| Priority2
    Priority2 -->|Not found| Priority3
    Priority3 -->|Not found| None
```

**Backend Priority Diagram**: Shows the order PARL tries backends during automatic detection.

The backend system enables PARL to support diverse user environments while maintaining a simple, consistent API for reinforcement learning development.

Sources: [parl/__init__.py:23-54](), [parl/algorithms/__init__.py:15-40](), [parl/utils/utils.py:64-157]()

---

# Page: Distributed Computing with XPARL

# Distributed Computing with XPARL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)
- [docs/zh_CN/Overview.md](docs/zh_CN/Overview.md)
- [docs/zh_CN/tutorial/csv_logger.md](docs/zh_CN/tutorial/csv_logger.md)
- [docs/zh_CN/xparl/example1.md](docs/zh_CN/xparl/example1.md)
- [docs/zh_CN/xparl/example2.md](docs/zh_CN/xparl/example2.md)
- [parl/__init__.py](parl/__init__.py)
- [parl/remote/client.py](parl/remote/client.py)
- [parl/remote/cluster_monitor.py](parl/remote/cluster_monitor.py)
- [parl/remote/job.py](parl/remote/job.py)
- [parl/remote/master.py](parl/remote/master.py)
- [parl/remote/remote_constants.py](parl/remote/remote_constants.py)
- [parl/remote/remote_decorator.py](parl/remote/remote_decorator.py)
- [parl/remote/scripts.py](parl/remote/scripts.py)
- [parl/remote/tests/remote_class_test.py](parl/remote/tests/remote_class_test.py)
- [parl/remote/tests/utils_test.py](parl/remote/tests/utils_test.py)
- [parl/remote/utils.py](parl/remote/utils.py)
- [parl/remote/worker.py](parl/remote/worker.py)
- [parl/utils/csv_logger.py](parl/utils/csv_logger.py)
- [parl/utils/tests/csv_logger_test.py](parl/utils/tests/csv_logger_test.py)
- [parl/utils/tests/not_import_dl_framework_test.py](parl/utils/tests/not_import_dl_framework_test.py)
- [parl/utils/utils.py](parl/utils/utils.py)

</details>



XPARL is the distributed computing component of the PARL framework, designed to enable efficient parallel execution of reinforcement learning algorithms across multiple machines. It provides a seamless interface for distributing computation tasks without requiring users to handle the complexities of networking, job scheduling, or resource management.

For information about the core architecture of PARL, see [Core Architecture](#2). For specific details about how to use remote class execution, see [Remote Class Execution](#3.1). For more information about the master-worker architecture, see [Master-Worker Architecture](#3.2).

## Architecture Overview

```mermaid
graph TD
    subgraph "Client Side"
        Client["Client Code"] --> Connect["parl.connect()"]
        Client --> RemoteClass["@parl.remote_class\nDecorator"]
        RemoteClass --> RemoteObj["Remote Object"]
    end
    
    subgraph "Server Side"
        Master["Master Node"] --> WorkerMgr["Worker Manager"]
        WorkerMgr --> Workers["Worker Nodes"]
        Workers --> Jobs["Jobs"]
    end
    
    Connect --> Master
    RemoteObj -.-> Master
    Master --> JobAssignment["Job Assignment"]
    JobAssignment --> Jobs
    
    subgraph "Communication"
        Heartbeat["Heartbeat System"]
    end
    
    Master <--> Heartbeat
    Workers <--> Heartbeat
    RemoteObj <--> Heartbeat
    Jobs <--> Heartbeat
```

XPARL employs a master-worker architecture where:
- **Master Node**: Coordinates workers and manages job assignments
- **Worker Nodes**: Provide computing resources (CPU/GPU)
- **Jobs**: Execute actual tasks on workers
- **Client**: User interface for submitting tasks to the cluster

Sources: [parl/remote/master.py:32-109](parl/remote/master.py), [parl/remote/worker.py:41-73](parl/remote/worker.py), [parl/remote/job.py:55-107](parl/remote/job.py), [parl/remote/client.py:34-51](parl/remote/client.py)

## Key Components

### Master Node

The master node serves as the central coordinator for the XPARL cluster:
- Manages worker registration and resource allocation
- Receives job requests from clients
- Assigns jobs to workers based on available resources
- Monitors the health of workers through heartbeat mechanisms
- Maintains a queue of pending jobs when resources are limited

Sources: [parl/remote/master.py:32-112](parl/remote/master.py)

### Worker Node

Workers are nodes that provide computational resources to the cluster:
- Connect to the master and register their available resources (CPU/GPU)
- Create and manage job processes
- Monitor job health through heartbeats
- Replace failed jobs automatically
- Report resource usage and status to the master

Sources: [parl/remote/worker.py:41-71](parl/remote/worker.py)

### Job

Jobs are the actual processes that execute remote code:
- Run in separate processes on worker nodes
- Receive and execute commands from clients
- Send results back to clients
- Support loading of user-defined Python modules
- Enforce memory limits

Sources: [parl/remote/job.py:55-107](parl/remote/job.py)

### Client

The client provides an interface for users to interact with the cluster:
- Connects to the master node
- Sends job requests when users create instances of remote classes
- Transfers code and data to remote jobs
- Handles communication between user code and remote jobs

Sources: [parl/remote/client.py:34-51](parl/remote/client.py)

## Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant Master
    participant Worker
    participant Job
    
    User->>Client: parl.connect(master_address)
    Client->>Master: Connect request
    Master-->>Client: Connection established
    
    User->>Client: Create @remote_class instance
    Client->>Master: Request job allocation
    Master->>Worker: Allocate job
    Worker->>Job: Create job process
    Worker-->>Master: Job created
    Master-->>Client: Job address
    
    Client->>Job: Send class code & initialize
    Job-->>Client: Initialization complete
    
    User->>Client: Call remote method
    Client->>Job: Method call request
    Job->>Job: Execute method
    Job-->>Client: Method result
    Client-->>User: Return result
```

Sources: [parl/remote/client.py:318-384](parl/remote/client.py), [parl/remote/job.py:230-283](parl/remote/job.py), [parl/remote/job.py:297-326](parl/remote/job.py)

## Setting Up and Using XPARL

### Starting a Cluster

XPARL provides a command-line interface to set up and manage a cluster:

```bash
# Start a master node on port 6006
xparl start --port 6006

# Start a master node with 4 CPUs
xparl start --port 6006 --cpu_num 4

# Start a GPU cluster
xparl start --port 6006 --gpu_cluster
```

Sources: [parl/remote/scripts.py:104-196](parl/remote/scripts.py)

### Connecting Workers to a Cluster

To add computing resources to an existing cluster:

```bash
# Connect a worker with all available CPUs
xparl connect --address master_ip:6006

# Connect a worker with 8 CPUs
xparl connect --address master_ip:6006 --cpu_num 8

# Connect a worker with GPUs
xparl connect --address master_ip:6006 --gpu 0,1,2,3
```

Sources: [parl/remote/scripts.py:263-301](parl/remote/scripts.py)

### Connecting to a Cluster from Code

To use a cluster from your Python code:

```python
import parl

# Connect to the master node
parl.connect('master_ip:6006')

# Connect and distribute additional local files
parl.connect('master_ip:6006', distributed_files=['config.json', './models/*.py'])
```

Sources: [parl/remote/client.py:390-449](parl/remote/client.py)

## Remote Class Execution

The core feature of XPARL is the ability to execute classes remotely through the `@parl.remote_class` decorator:

```python
import parl

parl.connect('master_ip:6006')

@parl.remote_class
class Calculator:
    def add(self, a, b):
        return a + b

# This instance will be created on a remote worker
calc = Calculator()

# This method call will be executed remotely
result = calc.add(3, 4)
```

Sources: [parl/remote/remote_decorator.py:25-113](parl/remote/remote_decorator.py)

### Resource Allocation for Remote Classes

XPARL allows specifying resource requirements for remote classes:

```python
# Limit memory usage to 300MB
@parl.remote_class(max_memory=300)
class MemoryLimitedActor:
    ...

# Request 2 GPUs
@parl.remote_class(n_gpu=2)
class GPUActor:
    ...
```

Sources: [parl/remote/remote_decorator.py:25-113](parl/remote/remote_decorator.py)

### Synchronous vs Asynchronous Execution

XPARL supports both synchronous (wait) and asynchronous (no-wait) execution modes:

```python
# Synchronous execution (default)
@parl.remote_class
class SyncActor:
    ...

# Asynchronous execution
@parl.remote_class(wait=False)
class AsyncActor:
    ...

actor = AsyncActor()
# Returns immediately with a future object
future = actor.some_method()
# Later, block until the result is ready
result = future.get()
```

Sources: [parl/remote/remote_decorator.py:83-90](parl/remote/remote_decorator.py)

## File Distribution

XPARL automatically distributes Python files from the client's working directory to the workers. Additional files can be distributed using the `distributed_files` parameter:

```python
# Distribute specific files
parl.connect('master_ip:6006', 
            distributed_files=['config.json', 'model_weights.npy'])

# Distribute files using glob patterns
parl.connect('master_ip:6006', 
            distributed_files=['./*.npy', './models/*'])
```

Sources: [parl/remote/client.py:107-168](parl/remote/client.py)

## Heartbeat Mechanism

XPARL implements a robust heartbeat mechanism to detect and handle component failures:

```mermaid
graph TD
    subgraph "Heartbeat System"
        Client["Client"] -->|"Sends heartbeat"| JobHB["Job Heartbeat Server"]
        Master["Master"] -->|"Sends heartbeat"| WorkerHB["Worker Heartbeat Server"]
        Worker["Worker"] -->|"Sends heartbeat"| MasterHB["Master Heartbeat Server"]
        Job["Job"] -->|"Sends heartbeat"| ClientHB["Client Heartbeat Server"]
        
        JobHB -->|"Failure Detection"| Job
        WorkerHB -->|"Failure Detection"| Worker
        MasterHB -->|"Failure Detection"| Master
        ClientHB -->|"Failure Detection"| Client
    end
    
    style Client fill:#f9f,stroke:#333,stroke-width:1px
    style Master fill:#f9f,stroke:#333,stroke-width:1px
    style Worker fill:#f9f,stroke:#333,stroke-width:1px
    style Job fill:#f9f,stroke:#333,stroke-width:1px
```

Key features of the heartbeat system:
- Bidirectional heartbeats between components to detect failures
- Automatic cleanup of failed components
- Replacement of failed jobs with new ones
- Client notification when remote objects become unavailable

Sources: [parl/remote/client.py:217-226](parl/remote/client.py), [parl/remote/worker.py:209-223](parl/remote/worker.py), [parl/remote/job.py:137-141](parl/remote/job.py)

## Cluster Monitoring

XPARL provides a web-based monitoring interface to track cluster status:

- Resource usage (CPU, memory, GPU)
- Worker status and health
- Client connections and jobs
- Live logs from workers and jobs

The monitor URL is displayed when starting the cluster with `xparl start`.

Sources: [parl/remote/cluster_monitor.py:21-146](parl/remote/cluster_monitor.py)

## Common Use Cases

### Parallel Computation

XPARL excels at parallelizing CPU-bound tasks across multiple machines:

```python
import parl
import threading

parl.connect('master_ip:6006')

@parl.remote_class
class Counter:
    def count(self):
        sum = 0
        for i in range(100000000):
            sum += i
        return sum

# Create multiple instances and run in parallel
counters = [Counter() for _ in range(5)]
threads = []

for counter in counters:
    t = threading.Thread(target=counter.count)
    t.start()
    threads.append(t)

for t in threads:
    t.join()
```

Sources: [docs/zh_CN/xparl/example1.md:11-68](docs/zh_CN/xparl/example1.md)

### Non-Blocking Parallel Computation

XPARL also supports non-blocking parallel computation without threads:

```python
import parl

parl.connect('master_ip:6006')

@parl.remote_class(wait=False)
class Counter:
    def count(self):
        sum = 0
        for i in range(100000000):
            sum += i
        return sum

# Create multiple instances
counters = [Counter() for _ in range(5)]

# Start all computations (non-blocking)
futures = [counter.count() for counter in counters]

# Wait for results when needed
results = [future.get() for future in futures]
```

Sources: [docs/zh_CN/xparl/example2.md:30-52](docs/zh_CN/xparl/example2.md)

## Debugging Remote Code

Debugging remote code can be challenging since it runs on worker nodes. XPARL provides two approaches:

1. **Comment out the remote decorator** - Run the code locally first for debugging, then add the decorator back for distributed execution
2. **Use XPARL's log service** - Access remote logs through the web monitor provided by XPARL

Sources: [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:33-57](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)

## Performance Considerations

### Serialization

XPARL uses `cloudpickle` for serialization by default, but can use `pyarrow` for better performance with large NumPy arrays:

| Data Type | Recommended Serialization |
|-----------|---------------------------|
| Small objects | `cloudpickle` (default) |
| Large NumPy arrays | `pyarrow` (optional) |
| Python 3.8+ | Protocol 5 pickle (improved performance) |

Sources: [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:298-352](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)

### Data Types

For best performance, use native Python data types when passing data between local and remote objects:
- Integers, floats, strings
- Lists, dictionaries, tuples
- NumPy arrays
- Avoid custom classes that may have serialization issues

Sources: [docs/questions/distributed_training.rst:1-6](docs/questions/distributed_training.rst)

## Conclusion

XPARL provides a powerful and flexible framework for distributed computing that simplifies the process of running code across multiple machines. It is particularly well-suited for reinforcement learning tasks that can benefit from parallelization, but can be used for any CPU or GPU-intensive computation.

The combination of simple client interface (`@parl.remote_class` decorator), robust infrastructure (master-worker architecture), and effective resource management makes XPARL an excellent choice for scaling computation beyond a single machine.

---

# Page: Getting Started with XPARL

# Getting Started with XPARL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)
- [docs/zh_CN/Overview.md](docs/zh_CN/Overview.md)
- [docs/zh_CN/tutorial/csv_logger.md](docs/zh_CN/tutorial/csv_logger.md)
- [docs/zh_CN/xparl/example1.md](docs/zh_CN/xparl/example1.md)
- [docs/zh_CN/xparl/example2.md](docs/zh_CN/xparl/example2.md)
- [examples/IMPALA/actor.py](examples/IMPALA/actor.py)
- [examples/IMPALA/atari_agent.py](examples/IMPALA/atari_agent.py)
- [examples/IMPALA/atari_model.py](examples/IMPALA/atari_model.py)
- [examples/IMPALA/impala_config.py](examples/IMPALA/impala_config.py)
- [examples/IMPALA/train.py](examples/IMPALA/train.py)
- [parl/__init__.py](parl/__init__.py)
- [parl/algorithms/paddle/__init__.py](parl/algorithms/paddle/__init__.py)
- [parl/algorithms/paddle/impala/__init__.py](parl/algorithms/paddle/impala/__init__.py)
- [parl/algorithms/paddle/impala/impala.py](parl/algorithms/paddle/impala/impala.py)
- [parl/algorithms/paddle/impala/tests/vtrace_test_paddle.py](parl/algorithms/paddle/impala/tests/vtrace_test_paddle.py)
- [parl/algorithms/paddle/impala/vtrace.py](parl/algorithms/paddle/impala/vtrace.py)
- [parl/utils/csv_logger.py](parl/utils/csv_logger.py)
- [parl/utils/tests/csv_logger_test.py](parl/utils/tests/csv_logger_test.py)
- [parl/utils/tests/not_import_dl_framework_test.py](parl/utils/tests/not_import_dl_framework_test.py)
- [parl/utils/utils.py](parl/utils/utils.py)

</details>



This document provides a practical tutorial on using XPARL for distributed computing in reinforcement learning. It covers cluster setup, the `@parl.remote_class` decorator, and basic usage patterns. For detailed information about the internal architecture, see [Master-Worker Architecture](#3.3). For comprehensive CLI documentation, see [XPARL Command-Line Interface](#3.6).

## What is XPARL?

XPARL is PARL's distributed computing system that enables parallel execution of reinforcement learning workloads across multiple machines. It allows users to convert local Python code into distributed code by simply adding a decorator, without dealing with multiprocessing or network communication complexity.

**Key Features:**
- **Zero-copy parallelization**: Add `@parl.remote_class` to convert a class into a remotely-executable class
- **True multi-threading**: Breaks Python's Global Interpreter Lock (GIL) limitation by running tasks on remote CPUs
- **Transparent networking**: Automatically handles serialization, communication, and resource allocation
- **Dynamic scaling**: Add or remove compute resources at runtime without restarting

Sources: [README.md:55-81](), [parl/__init__.py:53-54]()

## Cluster Architecture Overview

```mermaid
graph TB
    subgraph "Local Machine"
        UserScript["User Script<br/>(train.py)"]
        RemoteClass["@parl.remote_class<br/>decorated class"]
        Connect["parl.connect()<br/>connects to master"]
    end
    
    subgraph "Master Node (localhost:port)"
        Master["Master Process<br/>started by xparl start"]
        WorkerMgr["WorkerManager<br/>tracks resources"]
    end
    
    subgraph "Worker Nodes"
        W1["Worker 1<br/>CPUs available"]
        W2["Worker 2<br/>CPUs available"]
        W3["Worker N<br/>CPUs available"]
    end
    
    UserScript --> RemoteClass
    RemoteClass --> Connect
    Connect -->|"ZMQ connection"| Master
    Master --> WorkerMgr
    WorkerMgr -.->|"allocates jobs to"| W1
    WorkerMgr -.->|"allocates jobs to"| W2
    WorkerMgr -.->|"allocates jobs to"| W3
    
    RemoteClass -.->|"executes on"| W1
    RemoteClass -.->|"executes on"| W2
    RemoteClass -.->|"executes on"| W3
```

**Diagram: XPARL Cluster Structure**

The user script connects to the Master node, which manages a pool of Worker nodes. When a remote class is instantiated, the Master allocates it to an available Worker.

Sources: [README.md:55-81](), [examples/IMPALA/train.py:147-163]()

## Setting Up a Cluster

### Step 1: Start the Master Node

On the machine that will serve as the master node, run:

```bash
xparl start --port 6006
```

This command:
- Starts a Master process on port 6006
- Automatically adds the local machine's CPUs to the cluster
- Launches a web monitoring dashboard (accessible at `http://localhost:6006`)

You can specify the number of CPUs to contribute with `--cpu_num`:

```bash
xparl start --port 6006 --cpu_num 10
```

Sources: [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:387-401]()

### Step 2: Add More Workers (Optional)

To add CPUs from other machines to the cluster:

```bash
xparl connect --address localhost:6006
```

Replace `localhost:6006` with the actual master address (IP:port). By default, this adds all available CPUs on the machine. To specify a number:

```bash
xparl connect --address localhost:6006 --cpu_num 20
```

Workers can be added at any time, even while training is running.

Sources: [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:407-433]()

### Step 3: Verify Cluster Status

Check the cluster status with:

```bash
xparl status
```

This displays the number of connected workers and available CPUs.

Sources: [README.md:99]()

### Step 4: Stop the Cluster

When finished, stop the cluster on the master machine:

```bash
xparl stop
```

This terminates the Master process and all connected Workers exit automatically.

Sources: [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:447-456]()

## Basic Usage Pattern

### The Remote Class Decorator

The `@parl.remote_class` decorator transforms a regular Python class into one that executes remotely on the cluster.

**Basic Syntax:**

```python
import parl

@parl.remote_class
class MyClass(object):
    def compute(self, x):
        # This runs on a remote CPU
        return x * x
```

Sources: [README.md:58-77](), [parl/__init__.py:54]()

### Connecting to the Cluster

Before creating remote objects, connect to the master node:

```python
parl.connect('localhost:6006')
```

This establishes communication with the Master and enables remote class instantiation.

Sources: [README.md:69](), [examples/IMPALA/train.py:150]()

### Creating and Using Remote Objects

Once connected, instantiate the remote class normally:

```python
# Create a remote instance (runs on cluster)
my_obj = MyClass()

# Call methods (executed remotely)
result = my_obj.compute(5)  # Returns 25
```

The object instance is created on a remote worker, and method calls are transparently executed there.

Sources: [README.md:70-72]()

## Hello World Example

```mermaid
sequenceDiagram
    participant Script as "train.py"
    participant Master as "Master Node"
    participant Worker as "Worker CPU"
    
    Script->>Master: parl.connect('localhost:6006')
    Master-->>Script: Connection established
    
    Script->>Master: Create MyClass instance
    Master->>Worker: Allocate and initialize
    Worker-->>Master: Instance ready
    Master-->>Script: Remote reference
    
    Script->>Worker: my_obj.say_hello()
    Worker->>Worker: Execute method
    Worker-->>Script: Return result
    
    Script->>Worker: my_obj.sum(1, 5)
    Worker->>Worker: Compute 1 + 5
    Worker-->>Script: Return 6
```

**Diagram: Remote Method Execution Flow**

Here's a complete working example:

```python
# hello_world.py
import parl

@parl.remote_class
class Agent(object):
    def say_hello(self):
        print("Hello World!")
        
    def sum(self, a, b):
        return a + b

# Connect to the cluster
parl.connect('localhost:6006')

# Create remote instance
agent = Agent()

# Call remote methods
agent.say_hello()  # Prints on remote worker
result = agent.sum(1, 5)  # Returns 6
print(f"Result: {result}")
```

**Execution Steps:**

1. Start cluster: `xparl start --port 6006`
2. Run script: `python hello_world.py`
3. Stop cluster: `xparl stop`

Sources: [README.md:58-73](), [README.cn.md:58-73]()

## Breaking Python's GIL: Multi-threading with XPARL

### The Problem: Python's GIL

Python's Global Interpreter Lock (GIL) prevents true parallel execution in multi-threaded programs. Here's a demonstration:

**Serial Execution (17.46 seconds):**

```python
class A(object):
    def run(self):
        ans = 0
        for i in range(100000000):
            ans += i

a = A()
for _ in range(5):
    a.run()  # Takes 17.46 seconds total
```

**Native Multi-threading (41.35 seconds - slower!):**

```python
import threading

class A(object):
    def run(self):
        ans = 0
        for i in range(100000000):
            ans += i

threads = []
for _ in range(5):
    a = A()
    th = threading.Thread(target=a.run)
    th.start()
    threads.append(th)
    
for th in threads:
    th.join()  # Takes 41.35 seconds - worse than serial!
```

The GIL forces threads to compete for a single CPU core, actually degrading performance.

Sources: [docs/zh_CN/xparl/example1.md:10-44](), [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:193-230]()

### The Solution: XPARL with Multi-threading

By adding two lines, XPARL enables true parallel execution:

```python
import threading
import parl

@parl.remote_class  # Line 1: Add decorator
class A(object):
    def run(self):
        ans = 0
        for i in range(100000000):
            ans += i

threads = []
parl.connect("localhost:6006")  # Line 2: Connect to cluster

for _ in range(5):
    a = A()
    th = threading.Thread(target=a.run)
    th.start()
    threads.append(th)
    
for th in threads:
    th.join()  # Takes only 3.74 seconds!
```

**Performance Comparison:**

| Method | Time (seconds) | Speedup |
|--------|---------------|---------|
| Serial execution | 17.46 | 1.0x |
| Python threading | 41.35 | 0.42x (slower!) |
| XPARL threading | 3.74 | 4.67x |

Each thread now runs on a separate CPU in the cluster, achieving true parallelism.

Sources: [docs/zh_CN/xparl/example1.md:46-74](), [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:232-241]()

## Non-blocking Mode: wait=False

For simpler code without manual thread management, use `wait=False`:

```python
import parl

@parl.remote_class(wait=False)  # Non-blocking mode
class A(object):
    def run(self):
        ans = 0
        for i in range(100000000):
            ans += i
        return ans

parl.connect("localhost:6006")

# Create 5 actors
actors = [A() for _ in range(5)]

# Start all jobs (returns immediately)
jobs = [actor.run() for actor in actors]

# Wait for all results
results = [job.get() for job in jobs]

# Verify results
expected = sum(range(100000000))
for result in results:
    assert result == expected
```

**Key Differences:**

| Feature | Default Mode | wait=False Mode |
|---------|-------------|-----------------|
| Method call returns | Result value | Future object |
| Blocking behavior | Blocks until complete | Returns immediately |
| Getting results | Direct return | Call `job.get()` |
| Thread management | Manual | Not needed |

The `wait=False` mode is useful when:
- You want to launch multiple tasks and wait for all results later
- You don't need the immediate result of each call
- You want cleaner code without explicit threading

Sources: [docs/zh_CN/xparl/example2.md:1-59](), [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:249-296]()

## Running a Distributed RL Example: IMPALA

PARL includes production-ready distributed RL algorithms. Here's how IMPALA uses XPARL:

```mermaid
graph TB
    subgraph "Learner (GPU)"
        Train["train.py<br/>Learner process"]
        Algorithm["IMPALA Algorithm<br/>gradient updates"]
        Queue["sample_data_queue<br/>experience buffer"]
    end
    
    subgraph "Cluster (32+ CPUs)"
        Master["Master Node<br/>resource manager"]
        Actor1["@parl.remote_class Actor 1<br/>env sampling"]
        Actor2["@parl.remote_class Actor 2<br/>env sampling"]
        ActorN["@parl.remote_class Actor N<br/>env sampling"]
    end
    
    Train -->|"parl.connect()"| Master
    Train -->|"creates"| Actor1
    Train -->|"creates"| Actor2
    Train -->|"creates"| ActorN
    
    Actor1 -->|"sample() experience"| Queue
    Actor2 -->|"sample() experience"| Queue
    ActorN -->|"sample() experience"| Queue
    
    Queue --> Algorithm
    Algorithm -->|"updated weights"| Actor1
    Algorithm -->|"updated weights"| Actor2
    Algorithm -->|"updated weights"| ActorN
```

**Diagram: IMPALA Distributed Architecture**

### Key Components

**1. Remote Actor Class** [examples/IMPALA/actor.py:27-106]():

```python
@parl.remote_class
class Actor(object):
    def __init__(self, config):
        # Initialize environments and agent
        self.envs = [create_env() for _ in range(config['env_num'])]
        self.agent = AtariAgent(algorithm)
    
    def sample(self):
        # Collect experience from environments
        return sample_data
    
    def set_weights(self, weights):
        # Update agent parameters
        self.agent.set_weights(weights)
```

**2. Learner Process** [examples/IMPALA/train.py:34-88]():

```python
class Learner(object):
    def __init__(self, config):
        # Connect to cluster
        parl.connect(config['master_address'])
        
        # Create remote actors
        for i in range(config['actor_num']):
            remote_thread = threading.Thread(target=self.run_remote_sample)
            remote_thread.start()
    
    def run_remote_sample(self):
        # Create remote actor
        remote_actor = Actor(self.config)
        
        while True:
            # Sample experience remotely
            batch = remote_actor.sample()
            self.sample_data_queue.put(batch)
            
            # Update actor weights
            remote_actor.set_weights(self.cache_params)
```

**3. Configuration** [examples/IMPALA/impala_config.py:15-46]():

```python
config = {
    'master_address': 'localhost:8010',
    'actor_num': 32,  # 32 remote actors
    'env_num': 5,     # 5 environments per actor
    'sample_batch_steps': 50,
    'train_batch_size': 1000,
    # ... other hyperparameters
}
```

### Running IMPALA

**Setup:**

1. Start cluster with sufficient CPUs (160+ recommended for 32 actors × 5 envs):
   ```bash
   xparl start --port 8010 --cpu_num 40
   # On other machines:
   xparl connect --address <master_ip>:8010 --cpu_num 40
   ```

2. Launch training:
   ```bash
   python train.py
   ```

**What Happens:**

1. Learner connects to cluster via `parl.connect('localhost:8010')`
2. Creates 32 remote Actor instances distributed across workers
3. Each Actor samples experience from 5 parallel environments
4. Experience is sent to Learner's queue via direct ZMQ connections
5. Learner performs gradient updates on GPU
6. Updated weights are broadcast back to Actors every N steps

Sources: [examples/IMPALA/train.py:34-194](), [examples/IMPALA/actor.py:27-106](), [examples/IMPALA/impala_config.py:15-46]()

## Common Patterns and Best Practices

### Pattern 1: Environment-Only Remote Execution

Only parallelize environment interactions, keeping learning local:

```python
@parl.remote_class
class RemoteEnv(object):
    def __init__(self, env_name):
        self.env = gym.make(env_name)
    
    def step(self, action):
        return self.env.step(action)
    
    def reset(self):
        return self.env.reset()

parl.connect('localhost:6006')
envs = [RemoteEnv('CartPole-v1') for _ in range(10)]

# Collect experience in parallel
for env in envs:
    obs = env.reset()
    # ... interact with environment
```

### Pattern 2: Actor-Learner Separation

Separate data collection (Actors) from learning (Learner):

```python
@parl.remote_class
class Actor(object):
    def __init__(self):
        self.agent = create_agent()
    
    def collect_experience(self, num_steps):
        # Run environment interactions
        return experience_batch
    
    def update_policy(self, weights):
        self.agent.set_weights(weights)

# Learner runs locally on GPU
parl.connect('localhost:6006')
actors = [Actor() for _ in range(32)]

while training:
    # Collect in parallel
    experiences = [actor.collect_experience(100) for actor in actors]
    
    # Learn locally
    batch = merge(experiences)
    new_weights = learner.learn(batch)
    
    # Update actors
    for actor in actors:
        actor.update_policy(new_weights)
```

### Pattern 3: Parameter Server

Centralized parameter storage with distributed workers:

```python
@parl.remote_class
class ParameterServer(object):
    def __init__(self):
        self.params = initialize_params()
    
    def get_params(self):
        return self.params
    
    def apply_gradients(self, grads):
        self.params = update(self.params, grads)

@parl.remote_class
class Worker(object):
    def compute_gradients(self, params, batch):
        return gradients

parl.connect('localhost:6006')
ps = ParameterServer()
workers = [Worker() for _ in range(10)]

# Asynchronous parameter updates
for batch in data_loader:
    params = ps.get_params()
    grads = [w.compute_gradients(params, batch) for w in workers]
    ps.apply_gradients(merge(grads))
```

## Troubleshooting and Debugging

### Viewing Remote Logs

XPARL provides a log server accessible via web browser. When you run `parl.connect()`, the script outputs:

```
[XPARL] Log server: http://localhost:6006/logs
```

Navigate to this URL to view real-time logs from all remote tasks, including print statements and exceptions.

Sources: [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:20-58]()

### Local Testing Strategy

Before deploying to cluster, test locally by commenting out the decorator:

```python
# @parl.remote_class  # Comment out for local testing
class Actor(object):
    def compute(self):
        print("Debug output")  # Will show in console
        return result

# For local testing, don't connect
# parl.connect('localhost:6006')

actor = Actor()  # Runs locally
result = actor.compute()
```

Once debugged locally, uncomment the decorator and add `parl.connect()` for cluster deployment.

**Note:** This approach may not work with static-graph deep learning frameworks due to graph redefinition issues.

Sources: [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:37-47]()

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `ConnectionRefusedError` | Master not running | Start master with `xparl start` |
| Slow initialization | Not enough CPUs | Add workers with `xparl connect` |
| "No available CPUs" | All workers busy | Wait or add more workers |
| Remote exceptions | Code error in remote class | Check log server for traceback |
| Import errors | Missing files on workers | Use `distributed_files` parameter |

## File Distribution

By default, XPARL distributes all `.py` files in the same directory as your script. To include additional files:

```python
parl.connect(
    'localhost:6006',
    distributed_files=['config.yaml', 'models/*.py', 'data/*.json']
)
```

The `distributed_files` parameter accepts:
- Individual file paths
- Directory paths (distributes all files)
- Glob patterns (e.g., `*.yaml`, `models/*.py`)

This ensures remote workers have access to necessary configuration files, model definitions, and data files.

Sources: [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:59-94]()

## Environment Variables

XPARL respects several environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `XPARL_igonre_core` | Skip importing deep learning frameworks | Not set |
| `PARL_BACKEND` | Select backend (paddle/torch/fluid) | Auto-detect |

Example: Using XPARL without deep learning frameworks:

```bash
export XPARL_igonre_core=true
python distributed_script.py
```

This is useful when only parallelization features are needed, without RL algorithms.

Sources: [parl/__init__.py:23-54](), [parl/utils/tests/not_import_dl_framework_test.py:20-32]()

## Next Steps

Now that you understand basic XPARL usage, explore:

- **[Remote Class Execution](#3.2)**: Deep dive into serialization, RemoteWrapper, and method invocation
- **[Master-Worker Architecture](#3.3)**: Internal communication patterns and job scheduling
- **[Cluster Monitoring](#3.4)**: Using the web dashboard to monitor cluster health
- **[Resource Management](#3.5)**: CPU/GPU allocation, memory limits, and heartbeat system
- **[XPARL CLI](#3.6)**: Complete command reference for cluster management
- **[Distributed Algorithm Implementations](#4.3)**: Study production algorithms like IMPALA, A2C, ES

For algorithm examples using XPARL, see:
- [examples/IMPALA](https://github.com/PaddlePaddle/PARL/tree/develop/examples/IMPALA)
- [examples/A2C](https://github.com/PaddlePaddle/PARL/tree/develop/examples/A2C)
- [examples/ES](https://github.com/PaddlePaddle/PARL/tree/develop/examples/ES)

Sources: [README.md:96-101](), [README.cn.md:95-100]()

---

# Page: Remote Class Execution

# Remote Class Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [docs/requirements.txt](docs/requirements.txt)
- [parl/__init__.py](parl/__init__.py)
- [parl/remote/grpc_heartbeat/heartbeat.proto](parl/remote/grpc_heartbeat/heartbeat.proto)
- [parl/remote/grpc_heartbeat/heartbeat_pb2.py](parl/remote/grpc_heartbeat/heartbeat_pb2.py)
- [parl/remote/grpc_heartbeat/heartbeat_server.py](parl/remote/grpc_heartbeat/heartbeat_server.py)
- [parl/remote/message.py](parl/remote/message.py)
- [parl/remote/remote_class_serialization.py](parl/remote/remote_class_serialization.py)
- [parl/remote/remote_wrapper.py](parl/remote/remote_wrapper.py)
- [parl/remote/test_utils.py](parl/remote/test_utils.py)
- [parl/remote/tests/actor_status_test.py](parl/remote/tests/actor_status_test.py)
- [parl/remote/tests/actor_status_wait_mode_test.py](parl/remote/tests/actor_status_wait_mode_test.py)
- [parl/remote/tests/cluster_monitor_2_test.py](parl/remote/tests/cluster_monitor_2_test.py)
- [parl/remote/tests/cluster_monitor_3_test.py](parl/remote/tests/cluster_monitor_3_test.py)
- [parl/remote/tests/cluster_monitor_test.py](parl/remote/tests/cluster_monitor_test.py)
- [parl/remote/tests/cluster_notebook_2_test.py](parl/remote/tests/cluster_notebook_2_test.py)
- [parl/remote/tests/cluster_notebook_test.py](parl/remote/tests/cluster_notebook_test.py)
- [parl/remote/tests/cluster_test.py](parl/remote/tests/cluster_test.py)
- [parl/remote/tests/get_set_attribute_notebook_test.py](parl/remote/tests/get_set_attribute_notebook_test.py)
- [parl/remote/tests/mocking_env_test.py](parl/remote/tests/mocking_env_test.py)
- [parl/remote/tests/reset_job_test.py](parl/remote/tests/reset_job_test.py)
- [parl/remote/tests/reset_job_test_alone.py](parl/remote/tests/reset_job_test_alone.py)
- [parl/utils/test_utils.py](parl/utils/test_utils.py)

</details>



Remote Class Execution is a key feature of PARL's distributed computing framework (XPARL) that enables classes and their methods to be executed on remote worker nodes. It allows developers to leverage distributed computing resources without significantly changing their code, providing an elegant solution for scaling reinforcement learning algorithms.

## Overview and Architecture

Remote Class Execution works by allowing any Python class to be decorated with `@parl.remote_class`, which transforms class instances to execute their methods on remote worker nodes rather than locally. This system is built on a client-master-worker architecture.

```mermaid
graph TD
    subgraph "Remote Class Execution Flow"
        Client["Client Application"] -->|"1. @parl.remote_class"| DecoratedClass["Decorated Class"]
        Client -->|"2. parl.connect()"| MasterNode["Master Node"]
        DecoratedClass -->|"3. Create instance"| RemoteWrapper["Remote Wrapper"]
        RemoteWrapper -->|"4. Submit job"| MasterNode
        MasterNode -->|"5. Allocate job"| Worker["Worker Node"]
        Worker -->|"6. Create job"| Job["Job Process"]
        Job -->|"7. Run class"| RemoteInstance["Remote Class Instance"]
        RemoteWrapper -->|"8. Call method"| Job
        Job -->|"9. Return result"| RemoteWrapper
    end
```

Sources: [parl/remote/client.py:34-89](), [parl/remote/remote_decorator.py:25-113](), [parl/remote/remote_wrapper.py:33-228]()

The flow operates as follows:
1. A class is decorated with `@parl.remote_class`
2. The client connects to a master node using `parl.connect()`
3. When an instance of the decorated class is created, a RemoteWrapper is created
4. The client submits a job request to the master
5. The master allocates the job to an available worker
6. The worker creates a job process
7. The job process instantiates the actual class
8. When methods are called on the remote instance, they are sent to the job process
9. Results are returned back to the client

## Key Components

```mermaid
classDiagram
    class Client {
        +submit_job()
        +read_local_files()
        +check_env_consistency()
    }
    
    class RemoteWrapper {
        +__init__()
        +get_remote_attr()
        +set_remote_attr()
        +request_resource()
        +send_file()
    }
    
    class Job {
        +wait_for_files()
        +wait_for_connection()
        +single_task()
        +_reply_ping()
    }
    
    class Master {
        +_receive_message()
        +run()
    }
    
    class Worker {
        +_create_jobs()
        +_init_jobs()
        +_fill_job_buffer()
    }
    
    Client --> RemoteWrapper : creates
    RemoteWrapper --> Master : submits job to
    Master --> Worker : allocates job to
    Worker --> Job : creates
    RemoteWrapper --> Job : communicates with
```

Sources: [parl/remote/client.py:34-89](), [parl/remote/remote_wrapper.py:33-228](), [parl/remote/job.py:55-159](), [parl/remote/master.py:33-148](), [parl/remote/worker.py:41-105]()

### Client

The client is the entry point for remote class execution. It connects to the master node, submits jobs, and manages communication with remote jobs.

Key responsibilities:
- Establish connection with the master node
- Package and send local Python files to remote jobs
- Submit jobs to the master node
- Maintain heartbeat communication

Sources: [parl/remote/client.py:34-434]()

### Remote Class Decorator

The `@parl.remote_class` decorator transforms a regular class into a remote class. It creates a proxy wrapper that handles serialization and communication with the remote job.

```python
@parl.remote_class(max_memory=None, wait=True, n_gpu=0)
class MyClass:
    def __init__(self):
        pass
        
    def my_method(self):
        return result
```

Parameters:
- `max_memory`: Maximum memory (MB) allowed for each remote instance
- `wait`: Whether to wait for method calls to complete (synchronous mode)
- `n_gpu`: Number of GPUs required for the remote instance

Sources: [parl/remote/remote_decorator.py:25-113]()

### Remote Wrapper

The RemoteWrapper is created when an instance of a remote class is instantiated. It handles:
- Requesting resources from the master node
- Sending class definition and initialization arguments to the job
- Sending local Python files to the job
- Proxying method calls to the remote job
- Handling returns and exceptions

Sources: [parl/remote/remote_wrapper.py:33-228]()

### Job

Each remote class instance runs in a separate job process on a worker node. The job:
- Receives Python files from the client
- Creates an instance of the actual class
- Executes method calls
- Returns results back to the client
- Monitors resource usage (e.g., memory)

Sources: [parl/remote/job.py:55-471]()

## Communication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Master
    participant Worker
    participant Job
    
    Client->>Master: Connect (CLIENT_CONNECT_TAG)
    Master->>Client: Acknowledge
    
    Note over Client: Create remote object
    Client->>Master: Submit job (CLIENT_SUBMIT_TAG)
    Master->>Worker: Allocate job
    Worker->>Job: Start job process
    Job->>Worker: Send job address
    Worker->>Master: Send job information
    Master->>Client: Return job information
    
    Client->>Job: Send Python files (SEND_FILE_TAG)
    Client->>Job: Initialize object (INIT_OBJECT_TAG)
    Job->>Job: Create object instance
    Job->>Client: Return initialization status
    
    Note over Client,Job: Method invocation
    Client->>Job: Call method (CALL_TAG)
    Job->>Job: Execute method
    Job->>Client: Return result
    
    Note over Client,Job: Cleanup
    Client->>Job: Kill job (KILLJOB_TAG)
    Job->>Worker: Remove job
    Worker->>Job: Start new job
```

Sources: [parl/remote/client.py:318-384](), [parl/remote/remote_wrapper.py:95-111](), [parl/remote/remote_wrapper.py:162-227](), [parl/remote/job.py:231-458]()

## Using Remote Class Execution

### Basic Usage

1. Connect to a master node:

```python
import parl

# Connect to a master node
parl.connect("localhost:8000")
```

2. Decorate a class with `@parl.remote_class`:

```python
@parl.remote_class
class Agent:
    def __init__(self, model, algorithm):
        self.model = model
        self.algorithm = algorithm
        
    def predict(self, obs):
        return self.algorithm.predict(obs)
        
    def learn(self, obs, action, reward, next_obs, terminal):
        return self.algorithm.learn(obs, action, reward, next_obs, terminal)
```

3. Create instances and use them normally:

```python
agent = Agent(model, algorithm)
action = agent.predict(observation)
loss = agent.learn(obs, action, reward, next_obs, terminal)
```

Sources: [parl/remote/remote_decorator.py:25-113](), [parl/remote/client.py:390-419]()

### Specifying Resource Requirements

You can specify memory and GPU requirements for remote instances:

```python
# Limit memory usage to 1000MB
@parl.remote_class(max_memory=1000)
class MemoryLimitedAgent:
    def __init__(self):
        pass

# Require 1 GPU
@parl.remote_class(n_gpu=1)
class GPUAgent:
    def __init__(self):
        pass
```

Sources: [parl/remote/remote_decorator.py:58-62](), [parl/remote/remote_wrapper.py:58-64]()

### Non-blocking Mode

By default, method calls on remote instances are blocking. You can enable non-blocking mode to improve parallelism:

```python
@parl.remote_class(wait=False)
class NonBlockingAgent:
    def compute_expensive_operation(self, data):
        # Perform computation
        return result

agent = NonBlockingAgent()
# Returns immediately with a future object
future = agent.compute_expensive_operation(data)
# Do other work here
# Get the result when needed
result = future.get()
```

Sources: [parl/remote/remote_decorator.py:97-98](), [parl/remote/tests/actor_status_wait_mode_test.py:20-42]()

## Distributing Files

When a remote class is created, PARL automatically distributes necessary Python files to remote workers. You can also specify additional files to distribute:

```python
# Distribute all Python files in current directory and config.json
parl.connect("localhost:8000", distributed_files=["*.py", "config.json"])
```

This ensures all required files are available in the remote execution environment.

Sources: [parl/remote/client.py:107-167](), [parl/remote/client.py:390-405]()

## Error Handling and Resource Management

Remote Class Execution includes several mechanisms for handling errors and managing resources:

1. **Memory Monitoring**: Jobs monitor memory usage and terminate if they exceed specified limits
2. **Heartbeat Mechanism**: Ensures all components remain connected and cleans up resources for disconnected jobs
3. **Exception Propagation**: Exceptions in remote jobs are serialized and raised in the client
4. **Resource Cleanup**: Jobs are automatically terminated when the client disconnects or remote objects are deleted

Sources: [parl/remote/job.py:170-192](), [parl/remote/client.py:86-96](), [parl/remote/remote_wrapper.py:114-124]()

## Integration with Cluster Management

Remote Class Execution integrates with PARL's cluster management tools, which allow you to:

1. Start a master node with `xparl start`
2. Connect workers to the cluster with `xparl connect`
3. View cluster status with `xparl status`
4. Stop the cluster with `xparl stop`

This makes it easy to set up and manage distributed computation environments for reinforcement learning.

Sources: [parl/remote/scripts.py:104-121](), [parl/remote/scripts.py:263-300]()

## Limitations and Best Practices

### Data Type Limitations

Not all Python objects can be easily serialized for remote execution. It's recommended to use:
- Basic Python types (int, float, str, bool)
- Standard containers (list, dict, tuple)
- NumPy arrays
- Custom objects that can be pickled

Avoid passing large amounts of data or complex objects that can't be easily serialized.

Sources: [docs/questions/distributed_training.rst:1-5]()

### Performance Considerations

- Use non-blocking mode (`wait=False`) for parallel execution of multiple tasks
- Minimize communication by batching operations when possible
- Balance load across workers by considering job sizes

Sources: [docs/parallel_training/recommended_practice1.rst:1-77](), [docs/parallel_training/recommended_practice2.rst:1-59]()

## Conclusion

Remote Class Execution provides a powerful yet easy-to-use approach for distributed computing in reinforcement learning. By simply decorating classes with `@parl.remote_class` and connecting to a cluster, you can leverage distributed resources without significantly changing your code structure.

For more information about the underlying distributed computing architecture in PARL, see [Master-Worker Architecture](#3.2).

---

# Page: Master-Worker Architecture

# Master-Worker Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements.txt](docs/requirements.txt)
- [parl/remote/client.py](parl/remote/client.py)
- [parl/remote/cluster_monitor.py](parl/remote/cluster_monitor.py)
- [parl/remote/grpc_heartbeat/heartbeat.proto](parl/remote/grpc_heartbeat/heartbeat.proto)
- [parl/remote/grpc_heartbeat/heartbeat_pb2.py](parl/remote/grpc_heartbeat/heartbeat_pb2.py)
- [parl/remote/grpc_heartbeat/heartbeat_server.py](parl/remote/grpc_heartbeat/heartbeat_server.py)
- [parl/remote/job.py](parl/remote/job.py)
- [parl/remote/master.py](parl/remote/master.py)
- [parl/remote/message.py](parl/remote/message.py)
- [parl/remote/remote_constants.py](parl/remote/remote_constants.py)
- [parl/remote/remote_decorator.py](parl/remote/remote_decorator.py)
- [parl/remote/remote_wrapper.py](parl/remote/remote_wrapper.py)
- [parl/remote/scripts.py](parl/remote/scripts.py)
- [parl/remote/tests/actor_status_test.py](parl/remote/tests/actor_status_test.py)
- [parl/remote/tests/actor_status_wait_mode_test.py](parl/remote/tests/actor_status_wait_mode_test.py)
- [parl/remote/tests/remote_class_test.py](parl/remote/tests/remote_class_test.py)
- [parl/remote/tests/utils_test.py](parl/remote/tests/utils_test.py)
- [parl/remote/utils.py](parl/remote/utils.py)
- [parl/remote/worker.py](parl/remote/worker.py)

</details>



## Purpose and Scope

This document details the internal architecture of XPARL's distributed computing system, focusing on the Master-Worker-Job hierarchy and their communication patterns. It explains how the master node coordinates resource allocation, how workers manage job pools, and how jobs execute remote class instances.

For information about using XPARL from a user perspective, see [Getting Started with XPARL](#3.1). For details on the `@parl.remote_class` decorator and client-side API, see [Remote Class Execution](#3.2). For cluster monitoring capabilities, see [Cluster Monitoring](#3.4).

---

## Architectural Overview

XPARL's distributed system uses a three-tier hierarchy:

1. **Master**: Single centralized coordinator managing cluster resources
2. **Worker**: Resource provider nodes that create and manage job pools
3. **Job**: Individual process instances that execute remote class objects

The architecture separates the **control plane** (Master ↔ Worker/Client coordination) from the **data plane** (Client ↔ Job direct communication), minimizing latency for computation-intensive operations.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Master Node"
        Master["Master<br/>parl.remote.master.Master"]
        WorkerManager["WorkerManager<br/>Resource Tracking"]
        ClusterMonitor["ClusterMonitor<br/>Status Recording"]
    end
    
    subgraph "Worker Node 1"
        W1["Worker<br/>parl.remote.worker.Worker"]
        W1_Buffer["job_buffer<br/>queue.Queue"]
        W1_J1["Job Process 1"]
        W1_J2["Job Process 2"]
        W1_JN["Job Process N"]
    end
    
    subgraph "Worker Node 2"
        W2["Worker"]
        W2_Buffer["job_buffer"]
        W2_J1["Job Process 1"]
        W2_J2["Job Process 2"]
    end
    
    subgraph "Client Application"
        Client["Client<br/>parl.remote.client.Client"]
        RemoteWrapper["RemoteWrapper<br/>Proxy Object"]
    end
    
    Master --> WorkerManager
    Master --> ClusterMonitor
    
    Client -->|"1. Submit Job<br/>CLIENT_SUBMIT_TAG"| Master
    Master -->|"2. Allocate Job"| WorkerManager
    WorkerManager -->|"3. Return job_info"| Master
    Master -->|"4. Send job_address"| Client
    
    W1 -->|"WORKER_INITIALIZED_TAG"| Master
    W2 -->|"WORKER_INITIALIZED_TAG"| Master
    
    W1_Buffer --> W1_J1
    W1_Buffer --> W1_J2
    W1_Buffer --> W1_JN
    W2_Buffer --> W2_J1
    W2_Buffer --> W2_J2
    
    W1 --> W1_Buffer
    W2 --> W2_Buffer
    
    RemoteWrapper -.->|"5. Direct ZMQ<br/>CALL_TAG"| W1_J1
    RemoteWrapper -.->|"Direct ZMQ"| W2_J1
    
    Client --> RemoteWrapper
```

**Sources:** [parl/remote/master.py:33-66](), [parl/remote/worker.py:41-73](), [parl/remote/job.py:55-63](), [parl/remote/client.py:34-50]()

---

## Master Node

The `Master` class serves as the central coordinator, managing all cluster resources and routing job requests.

### Master Responsibilities

| Responsibility | Implementation | Code Reference |
|----------------|----------------|----------------|
| Worker Registration | Accepts worker connections and tracks resources | [parl/remote/master.py:130-166]() |
| Client Connection | Registers clients and provides log URLs | [parl/remote/master.py:169-196]() |
| Job Allocation | Routes job requests to available workers | [parl/remote/master.py:207-229]() |
| Resource Tracking | Maintains CPU/GPU availability via `WorkerManager` | [parl/remote/master.py:80]() |
| Status Monitoring | Aggregates cluster status via `ClusterMonitor` | [parl/remote/master.py:81]() |
| Heartbeat Management | Monitors worker/client liveness | [parl/remote/master.py:149-165](), [parl/remote/master.py:187-193]() |

### Master Initialization

The master node initializes with the following key components:

```python
# From parl/remote/master.py:67-84
- ctx: zmq.Context for socket management
- client_socket: zmq.REP socket bound to the specified port
- worker_manager: WorkerManager instance for resource allocation
- cluster_monitor: ClusterMonitor for status tracking
- device: CPU or GPU cluster mode
```

**Sources:** [parl/remote/master.py:67-84]()

### Master Communication Protocol

```mermaid
sequenceDiagram
    participant W as Worker
    participant M as Master
    participant C as Client
    
    Note over W,M: Worker Registration
    W->>M: WORKER_CONNECT_TAG
    M->>W: NORMAL_TAG
    W->>M: WORKER_INITIALIZED_TAG<br/>+InitializedWorker
    M->>M: WorkerManager.add_worker()
    M->>W: NORMAL_TAG or REJECT_*_TAG
    
    Note over M,C: Client Connection
    C->>M: CLIENT_CONNECT_TAG<br/>+heartbeat_address
    M->>M: Start HeartbeatClientThread
    M->>C: NORMAL_TAG + log_monitor_url
    
    Note over M,C: Job Submission
    C->>M: CLIENT_SUBMIT_TAG<br/>+n_cpu, n_gpu
    M->>M: WorkerManager.request_job()
    alt Resources Available
        M->>C: NORMAL_TAG + job_info
    else No Resources
        M->>C: CPU_TAG or GPU_TAG
    end
    
    Note over W,M: Worker Update
    W->>M: NEW_JOB_TAG<br/>+new_job, old_job_address
    M->>M: WorkerManager.update_job()
    M->>W: NORMAL_TAG
```

**Sources:** [parl/remote/master.py:109-273](), [parl/remote/remote_constants.py:15-61]()

### Master Message Handling

The master's main loop processes seven message types:

1. **WORKER_CONNECT_TAG**: Initial worker handshake [parl/remote/master.py:118-120]()
2. **WORKER_INITIALIZED_TAG**: Worker sends job pool [parl/remote/master.py:130-166]()
3. **CLIENT_CONNECT_TAG**: Client registration [parl/remote/master.py:169-196]()
4. **CLIENT_SUBMIT_TAG**: Job request from client [parl/remote/master.py:207-229]()
5. **NEW_JOB_TAG**: Worker updates job after replacement [parl/remote/master.py:232-243]()
6. **CLIENT_STATUS_UPDATE_TAG**: Periodic client status [parl/remote/master.py:246-252]()
7. **WORKER_STATUS_UPDATE_TAG**: Periodic worker status [parl/remote/master.py:255-266]()

**Sources:** [parl/remote/master.py:109-273]()

---

## Worker Node

The `Worker` class manages computation resources on a single machine, creating and maintaining a pool of job processes.

### Worker Initialization Flow

```mermaid
graph TB
    Start["Worker.__init__()"] --> SetResources["_set_cpu_num()<br/>_set_gpu_num()"]
    SetResources --> CreateSockets["_create_sockets()<br/>4 ZMQ sockets"]
    CreateSockets --> CheckEnv["check_env_consistency()<br/>Version verification"]
    CheckEnv --> LogServer["_create_log_server()<br/>Flask web server"]
    LogServer --> CreateJobs["_create_jobs()<br/>Initialize device_count jobs"]
    CreateJobs --> SendToMaster["Send InitializedWorker<br/>to Master"]
    SendToMaster --> StartThreads["Start Threads:<br/>_fill_job_buffer()<br/>_update_worker_status_to_master()<br/>_reply_remove_job()"]
    StartThreads --> End["Worker.run()<br/>Wait for master"]
```

**Sources:** [parl/remote/worker.py:74-113]()

### Worker Socket Architecture

The worker maintains four ZMQ sockets:

| Socket | Type | Purpose | Binding |
|--------|------|---------|---------|
| `request_master_socket` | REQ | Sends job addresses and status to master | Connects to master address |
| `reply_job_socket` | REP | Receives job initialization from subprocess | Binds to random port |
| `remove_job_socket` | REP | Receives immediate job removal requests | Binds to random port |
| `reply_log_server_socket` | REP | Receives log server heartbeat address | Binds to random port |

**Sources:** [parl/remote/worker.py:156-194]()

### Job Buffer Management

Workers maintain a `job_buffer` (Queue) that pre-initializes jobs for fast allocation:

```mermaid
graph LR
    FillThread["_fill_job_buffer()<br/>Background Thread"] -->|"Put"| Buffer["job_buffer<br/>Queue(maxsize=device_count)"]
    Buffer -->|"Get"| RemoveJob["_remove_job()<br/>When old job dies"]
    
    InitJobs["_init_jobs(job_num)<br/>Launch job.py subprocesses"] -->|"Creates"| NewJobs["InitializedJob objects"]
    NewJobs -->|"Enqueue"| FillThread
    
    RemoveJob -->|"Send NEW_JOB_TAG"| Master["Master Node"]
```

The buffer ensures jobs are pre-initialized and ready, minimizing latency when clients request resources. The `_fill_job_buffer()` thread continuously monitors the buffer and replenishes jobs as needed.

**Sources:** [parl/remote/worker.py:253-265](), [parl/remote/worker.py:274-318](), [parl/remote/worker.py:320-343]()

### Worker-Job Communication

```mermaid
sequenceDiagram
    participant W as Worker
    participant J as Job Subprocess
    participant M as Master
    
    W->>W: subprocess.Popen(job.py)
    J->>J: Create reply_socket<br/>Bind to random port
    J->>W: job_address via Pipe
    W->>J: NORMAL_TAG + remove_job_address
    J->>J: Initialize heartbeat servers
    J->>W: InitializedJob via socket
    W->>M: WORKER_INITIALIZED_TAG<br/>or NEW_JOB_TAG
    
    Note over W,J: Heartbeat Monitoring
    W->>J: gRPC heartbeat (periodic)
    J->>W: Heartbeat response
    
    Note over W,J: Job Failure Detected
    J--xW: Heartbeat timeout
    W->>W: heartbeat_exit_callback_func()<br/>job.is_alive = False
    W->>W: _remove_job(job_address)
    W->>M: NEW_JOB_TAG + new_job
```

**Sources:** [parl/remote/worker.py:274-318](), [parl/remote/worker.py:302-314](), [parl/remote/job.py:92-107]()

---

## Job Process

Each `Job` is an independent Python process that executes a single remote class instance. Jobs are created by workers and communicate directly with clients.

### Job Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialized: Worker launches job.py
    Initialized --> WaitingForFiles: Send job_address to worker
    WaitingForFiles --> WaitingForConnection: Receive pyfiles from client
    WaitingForConnection --> Running: Initialize remote object
    Running --> Running: Process CALL_TAG/GET_ATTRIBUTE_TAG
    Running --> Dead: KILLJOB_TAG or Exception
    Dead --> [*]: Exit process
```

**Sources:** [parl/remote/job.py:329-368](), [parl/remote/job.py:370-459]()

### Job Socket Architecture

Jobs create three sockets in the main process thread:

1. **job_socket**: Sends `InitializedJob` to worker [parl/remote/job.py:128]()
2. **reply_client_ping_socket**: Accepts ping from client to establish connection [parl/remote/job.py:131-135]()
3. **remove_job_socket**: Requests worker to remove this job [parl/remote/job.py:166-168]()

The actual work happens in a separate process, where a `reply_socket` is created to receive commands from the client [parl/remote/job.py:338-342]().

**Sources:** [parl/remote/job.py:109-168](), [parl/remote/job.py:336-352]()

### Job Execution Loop

The job's `single_task()` method runs an infinite loop processing client commands:

```mermaid
graph TB
    Start["single_task(obj, reply_socket)"] --> Receive["recv_multipart()"]
    Receive --> CheckTag{Tag Type?}
    
    CheckTag -->|CALL_TAG| Call["Execute getattr(obj, function_name)"]
    CheckTag -->|GET_ATTRIBUTE_TAG| GetAttr["Return getattr(obj, attribute_name)"]
    CheckTag -->|SET_ATTRIBUTE_TAG| SetAttr["Execute setattr(obj, attribute_name, value)"]
    CheckTag -->|KILLJOB_TAG| Exit["Send NORMAL_TAG<br/>Break loop"]
    
    Call --> Serialize["dumps_return(ret)"]
    GetAttr --> Serialize
    SetAttr --> Serialize
    
    Serialize --> SendResult["send_multipart([NORMAL_TAG, ret])"]
    SendResult --> Receive
    
    Call -.->|Exception| Error["send_multipart([EXCEPTION_TAG, error])"]
    GetAttr -.->|Exception| Error
    SetAttr -.->|Exception| Error
    Error --> Break["Break loop"]
    
    Exit --> End["os._exit(0)"]
    Break --> End
```

**Sources:** [parl/remote/job.py:370-459]()

### Job Memory Monitoring

Jobs monitor their memory usage to prevent resource exhaustion:

```mermaid
sequenceDiagram
    participant C as Client
    participant J as Job
    participant MT as Memory Monitor Thread
    
    C->>J: Ping with max_memory parameter
    J->>J: Store self.max_memory
    J->>MT: Start _check_used_memory() thread
    
    loop Every 10 seconds
        MT->>MT: Check process memory
        alt Memory > max_memory + init_memory
            MT->>J: Stop client heartbeat<br/>OUT_OF_MEMORY_TAG
            MT->>J: Request job removal
            MT->>MT: os._exit(1)
        end
    end
```

**Sources:** [parl/remote/job.py:194-228](), [parl/remote/job.py:170-192]()

---

## Communication Patterns

### Control Plane vs Data Plane

XPARL separates control and data communication for efficiency:

| Plane | Participants | Protocol | Purpose |
|-------|-------------|----------|---------|
| **Control Plane** | Client ↔ Master | ZMQ REQ-REP | Job submission, resource allocation |
| **Control Plane** | Worker ↔ Master | ZMQ REQ-REP | Resource registration, status updates |
| **Data Plane** | Client ↔ Job | Direct ZMQ | Remote method calls, data transfer |
| **Heartbeat Plane** | All | gRPC | Liveness detection |

**Sources:** [parl/remote/client.py:170-180](), [parl/remote/master.py:74-76](), [parl/remote/remote_wrapper.py:75-80]()

### Job Allocation Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant M as Master
    participant WM as WorkerManager
    participant W as Worker
    participant J as Job
    
    C->>M: CLIENT_SUBMIT_TAG<br/>{n_cpu, n_gpu}
    M->>WM: request_job(n_cpu, n_gpu)
    WM->>WM: Find worker with available resources
    WM->>WM: Allocate job from worker's pool
    WM-->>M: job_info (InitializedJob)
    M-->>C: NORMAL_TAG + job_info
    
    C->>C: _check_job(job_ping_address)
    C->>J: HEARTBEAT_TAG + job_heartbeat_server_addr
    J-->>C: Ping response
    C->>C: Store instance_id → job_is_alive mapping
    
    C->>J: SEND_FILE_TAG + pyfiles
    J-->>C: NORMAL_TAG
    C->>J: INIT_OBJECT_TAG + cls + args
    J->>J: Create remote object instance
    J-->>C: NORMAL_TAG + remote_attributes
```

**Sources:** [parl/remote/client.py:318-384](), [parl/remote/master.py:207-229](), [parl/remote/job.py:231-282](), [parl/remote/job.py:284-327]()

### Resource Request Retry Logic

Clients retry resource requests when no resources are available:

```python
# From parl/remote/remote_wrapper.py:139-149
def request_resource(self, global_client, max_memory, n_gpu):
    """Try to request cpu resource for 1 second/time for 300 times."""
    cnt = 300
    while cnt > 0:
        job_info = global_client.submit_job(max_memory, n_gpu, self.job_is_alive)
        if job_info is not None:
            return job_info
        if cnt % 30 == 0:
            logger.warning("No vacant cpu/gpu resources...")
        cnt -= 1
    return None
```

The client waits for resources with exponential backoff, logging warnings every 30 attempts.

**Sources:** [parl/remote/remote_wrapper.py:139-149](), [parl/remote/client.py:318-384]()

---

## Resource Management

### WorkerManager

The `WorkerManager` class (referenced but not shown in provided files) maintains the mapping of workers to available resources and handles job allocation requests from the master.

Key operations:
- `add_worker(initialized_worker)`: Register new worker and its job pool
- `request_job(n_cpu, n_gpu)`: Find and allocate a job matching resource requirements
- `update_job(old_job_address, new_job, worker_address)`: Replace dead job with new one
- `remove_worker(worker_address)`: Unregister worker when it disconnects

**Sources:** [parl/remote/master.py:80](), [parl/remote/master.py:133](), [parl/remote/master.py:219](), [parl/remote/master.py:237](), [parl/remote/master.py:150]()

### Resource Allocation Strategy

```mermaid
graph TB
    Request["Client requests job<br/>(n_cpu=1, n_gpu=0)"] --> CheckMode{Cluster Mode}
    CheckMode -->|GPU Cluster| RejectCPU["Reject CPU request<br/>REJECT_CPU_JOB_TAG"]
    CheckMode -->|CPU Cluster + GPU request| RejectGPU["Reject GPU request<br/>REJECT_GPU_JOB_TAG"]
    CheckMode -->|Compatible| CheckAvail{Resources<br/>Available?}
    
    CheckAvail -->|Yes| Allocate["WorkerManager.request_job()"]
    CheckAvail -->|No| Wait["Return CPU_TAG or GPU_TAG<br/>Client waits and retries"]
    
    Allocate --> FindWorker["Find worker with<br/>available resources"]
    FindWorker --> PopJob["Pop job from worker pool"]
    PopJob --> Return["Return job_info to client"]
```

**Sources:** [parl/remote/master.py:207-229](), [parl/remote/client.py:359-380]()

### CPU vs GPU Allocation

Workers report either CPU or GPU resources, not both:

```python
# From parl/remote/worker.py:115-134
def _set_cpu_num(self, cpu_num=None):
    if cpu_num is not None:
        self.cpu_num = cpu_num
    else:
        self.cpu_num = mp.cpu_count()

def _set_gpu_num(self, gpu=''):
    self.gpu_num = 0
    if gpu:
        self.gpu_num = len(gpu.split(','))
        # Validate GPU IDs against device_count
```

The master enforces cluster homogeneity: CPU clusters reject GPU workers and vice versa.

**Sources:** [parl/remote/worker.py:115-134](), [parl/remote/master.py:135-140](), [parl/remote/master.py:243-248]()

---

## Heartbeat and Fault Tolerance

### Multi-Level Heartbeat System

XPARL implements heartbeat detection at three levels:

| Level | Monitored By | Monitors | Failure Action |
|-------|-------------|----------|----------------|
| Master ↔ Worker | Master | Worker liveness | Remove worker from pool |
| Master ↔ Client | Master | Client liveness | Drop client status |
| Worker ↔ Job | Worker | Job liveness | Replace with new job |
| Client ↔ Job | Job | Client liveness | Exit job process |

**Sources:** [parl/remote/master.py:157-165](), [parl/remote/master.py:187-193](), [parl/remote/worker.py:302-314](), [parl/remote/job.py:207-223]()

### Heartbeat Implementation

The heartbeat system uses gRPC for efficient bidirectional communication:

```mermaid
graph TB
    subgraph "Heartbeat Server (Receiver)"
        HBS["HeartbeatServerThread<br/>or HeartbeatServerProcess"]
        GRPC_S["gRPC Server<br/>GrpcHeartbeatServicer"]
        Timer["timeout_timer()<br/>Check last_heartbeat_time"]
    end
    
    subgraph "Heartbeat Client (Sender)"
        HBC["HeartbeatClientThread"]
        GRPC_C["gRPC Stub"]
        Loop["Periodic Send Loop"]
    end
    
    Loop -->|"Every 10s"| GRPC_C
    GRPC_C -->|"Send(client_id)"| GRPC_S
    GRPC_S -->|"Reply(HEARTBEAT_TAG)"| GRPC_C
    GRPC_S --> Timer
    
    Timer -->|"Timeout > 30s"| Callback["heartbeat_exit_callback_func()"]
    Callback -->|"Triggers"| Action["Cleanup Action<br/>(remove worker/job/client)"]
```

**Sources:** [parl/remote/grpc_heartbeat/heartbeat_server.py:28-83](), [parl/remote/grpc_heartbeat/heartbeat_client.py]() (referenced but not provided), [parl/remote/remote_constants.py:54-56]()

### Heartbeat Timing Constants

```python
# From parl/remote/remote_constants.py:54-56
HEARTBEAT_INTERVAL_S = 10       # Send heartbeat every 10 seconds
HEARTBEAT_TIMEOUT_S = 10        # Wait 10 seconds for response
HEARTBEAT_RCVTIMEO_S = 30       # Declare dead after 30 seconds
```

The system allows for network jitter: heartbeats are sent every 10 seconds, but a component is only declared dead after missing 3 consecutive heartbeats (30 seconds).

**Sources:** [parl/remote/remote_constants.py:54-56]()

### Job Replacement on Failure

When a job dies, the worker automatically replaces it:

```mermaid
sequenceDiagram
    participant W as Worker
    participant HB as HeartbeatClientThread
    participant J as Dead Job
    participant NJ as New Job
    participant M as Master
    
    HB->>J: Heartbeat
    J--xHB: No response (timeout)
    HB->>HB: heartbeat_exit_callback_func()
    HB->>W: job.is_alive = False
    HB->>W: _remove_job(job_address)
    
    W->>W: worker_status.remove_job()
    W->>W: job_buffer.get()
    W->>W: worker_status.add_job(new_job)
    W->>M: NEW_JOB_TAG<br/>{new_job, old_job_address}
    M->>M: WorkerManager.update_job()
    M-->>W: NORMAL_TAG
```

**Sources:** [parl/remote/worker.py:302-314](), [parl/remote/worker.py:320-343]()

---

## Message Types and Tags

XPARL uses byte tags to identify message types in ZMQ communication:

### Control Tags

| Tag | Value | Direction | Purpose |
|-----|-------|-----------|---------|
| `WORKER_CONNECT_TAG` | `b'[WORKER_CONNECT]'` | Worker → Master | Initial handshake |
| `WORKER_INITIALIZED_TAG` | `b'[WORKER_INITIALIZED]'` | Worker → Master | Send job pool |
| `CLIENT_CONNECT_TAG` | `b'[CLIENT_CONNECT]'` | Client → Master | Register client |
| `CLIENT_SUBMIT_TAG` | `b'[CLIENT_SUBMIT]'` | Client → Master | Request job |
| `NEW_JOB_TAG` | `b'[NEW_JOB]'` | Worker → Master | Update job |

### Execution Tags

| Tag | Value | Direction | Purpose |
|-----|-------|-----------|---------|
| `SEND_FILE_TAG` | `b'[SEND_FILE]'` | Client → Job | Send Python files |
| `INIT_OBJECT_TAG` | `b'[INIT_OBJECT]'` | Client → Job | Initialize remote object |
| `CALL_TAG` | `b'[CALL]'` | Client → Job | Call method |
| `GET_ATTRIBUTE_TAG` | `b'[GET_ATTRIBUTE]'` | Client → Job | Get attribute |
| `SET_ATTRIBUTE_TAG` | `b'[SET_ATTRIBUTE]'` | Client → Job | Set attribute |
| `KILLJOB_TAG` | `b'[KILLJOB]'` | Client → Job | Terminate job |

### Response Tags

| Tag | Value | Purpose |
|-----|-------|---------|
| `NORMAL_TAG` | `b'[NORMAL]'` | Success |
| `CPU_TAG` | `b'[CPU]'` | No CPU resources |
| `GPU_TAG` | `b'[GPU]'` | No GPU resources |
| `EXCEPTION_TAG` | `b'[EXCEPTION]'` | Execution error |
| `REJECT_GPU_JOB_TAG` | `b'[REJECT_GPU_JOB]'` | CPU cluster rejects GPU request |
| `REJECT_CPU_JOB_TAG` | `b'[REJECT_CPU_JOB]'` | GPU cluster rejects CPU request |

**Sources:** [parl/remote/remote_constants.py:15-61]()

---

## Initialization Sequence

### Complete System Startup

```mermaid
sequenceDiagram
    participant User
    participant Master
    participant Worker
    participant Job1
    participant Job2
    participant Client
    
    User->>Master: xparl start --port 8010
    activate Master
    Master->>Master: Bind to port 8010
    Master->>Master: Create WorkerManager
    Master->>Master: Create ClusterMonitor
    
    User->>Worker: xparl connect --address localhost:8010
    activate Worker
    Worker->>Worker: Set cpu_num, gpu_num
    Worker->>Worker: Create 4 ZMQ sockets
    Worker->>Master: WORKER_CONNECT_TAG
    Master-->>Worker: NORMAL_TAG
    Worker->>Job1: Launch job.py subprocess
    Worker->>Job2: Launch job.py subprocess
    activate Job1
    activate Job2
    
    Job1->>Job1: Create reply_socket
    Job1->>Worker: job_address via Pipe
    Job2->>Job2: Create reply_socket
    Job2->>Worker: job_address via Pipe
    
    Worker->>Job1: NORMAL_TAG + remove_job_address
    Worker->>Job2: NORMAL_TAG + remove_job_address
    Job1->>Worker: InitializedJob
    Job2->>Worker: InitializedJob
    
    Worker->>Master: WORKER_INITIALIZED_TAG<br/>+InitializedWorker{jobs=[Job1, Job2]}
    Master->>Master: WorkerManager.add_worker()
    Master-->>Worker: NORMAL_TAG
    
    Worker->>Worker: Start _fill_job_buffer() thread
    Worker->>Worker: Start status update thread
    
    User->>Client: parl.connect("localhost:8010")
    activate Client
    Client->>Master: CLIENT_CONNECT_TAG
    Master->>Master: Start HeartbeatClientThread
    Master-->>Client: log_monitor_url
    
    Client->>Client: Start status update thread
    Client->>Client: Start job status monitor
    deactivate Client
    deactivate Job2
    deactivate Job1
    deactivate Worker
    deactivate Master
```

**Sources:** [parl/remote/scripts.py:121-261](), [parl/remote/master.py:67-84](), [parl/remote/worker.py:74-113](), [parl/remote/job.py:64-99](), [parl/remote/client.py:51-84]()

---

## Version Consistency Check

To prevent version mismatches, the system validates PARL and Python versions during connection:

```mermaid
sequenceDiagram
    participant C as Client/Worker
    participant M as Master
    
    C->>M: CHECK_VERSION_TAG
    M-->>C: NORMAL_TAG<br/>+ parl.__version__<br/>+ sys.version_info.major<br/>+ sys.version_info.minor
    C->>C: Compare versions
    alt Versions Match
        C->>C: Continue
    else Version Mismatch
        C->>C: Raise AssertionError<br/>"Version mismatch: ..."
    end
```

This check is performed by both workers and clients during initialization.

**Sources:** [parl/remote/client.py:227-245](), [parl/remote/worker.py:136-154](), [parl/remote/master.py:198-204]()

---

## Key Design Decisions

### 1. Pre-initialized Job Pools

Workers maintain a buffer of pre-initialized jobs rather than spawning them on-demand. This design:
- **Reduces latency**: Jobs are ready immediately when clients request resources
- **Amortizes startup cost**: Process creation happens in background threads
- **Maintains availability**: Buffer is continuously refilled

**Trade-off**: Uses more memory by keeping idle processes, but significantly improves response time.

**Sources:** [parl/remote/worker.py:93](), [parl/remote/worker.py:253-265]()

### 2. Direct Client-Job Communication

Clients communicate directly with jobs via ZMQ, bypassing the master for method calls:
- **Reduces master load**: Master only handles control messages
- **Lowers latency**: No routing through intermediate nodes
- **Enables scalability**: Master isn't a bottleneck for data transfer

**Trade-off**: More complex connection management, but enables horizontal scaling.

**Sources:** [parl/remote/remote_wrapper.py:75-80](), [parl/remote/client.py:272-298]()

### 3. Separate Heartbeat Plane

Using gRPC for heartbeats separate from ZMQ for data transfer:
- **Protocol specialization**: gRPC optimized for bidirectional streaming
- **Independent timeouts**: Heartbeat failures don't affect in-flight data
- **Concurrent detection**: Multiple heartbeat threads run independently

**Trade-off**: Increased complexity with two communication protocols, but more robust failure detection.

**Sources:** [parl/remote/grpc_heartbeat/heartbeat_server.py:28-48](), [parl/remote/master.py:157-164]()

### 4. Job Process Isolation

Each remote object runs in its own process rather than threads:
- **True parallelism**: No GIL contention
- **Memory isolation**: One job's memory leak doesn't affect others
- **Clean termination**: Can kill process without cleanup concerns

**Trade-off**: Higher memory overhead, but safer and more performant.

**Sources:** [parl/remote/worker.py:274-293](), [parl/remote/job.py:64-99]()

---

# Page: Cluster Monitoring

# Cluster Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [parl/remote/client.py](parl/remote/client.py)
- [parl/remote/cluster_monitor.py](parl/remote/cluster_monitor.py)
- [parl/remote/job.py](parl/remote/job.py)
- [parl/remote/master.py](parl/remote/master.py)
- [parl/remote/monitor.py](parl/remote/monitor.py)
- [parl/remote/remote_constants.py](parl/remote/remote_constants.py)
- [parl/remote/remote_decorator.py](parl/remote/remote_decorator.py)
- [parl/remote/scripts.py](parl/remote/scripts.py)
- [parl/remote/static/favicon.ico](parl/remote/static/favicon.ico)
- [parl/remote/static/js/parl.js](parl/remote/static/js/parl.js)
- [parl/remote/templates/workers.html](parl/remote/templates/workers.html)
- [parl/remote/tests/actor_max_memory_test.py](parl/remote/tests/actor_max_memory_test.py)
- [parl/remote/tests/cluster_status_test.py](parl/remote/tests/cluster_status_test.py)
- [parl/remote/tests/remote_class_test.py](parl/remote/tests/remote_class_test.py)
- [parl/remote/tests/utils_test.py](parl/remote/tests/utils_test.py)
- [parl/remote/utils.py](parl/remote/utils.py)
- [parl/remote/worker.py](parl/remote/worker.py)

</details>



## Purpose and Overview

The PARL Cluster Monitoring system provides real-time visibility into distributed XPARL clusters, allowing users to monitor resource utilization, track job execution, and diagnose performance issues. This document explains how to use and understand the monitoring system integrated into PARL's distributed computing architecture.

For information about the overall distributed computing architecture, see [Distributed Computing with XPARL](#3) and [Master-Worker Architecture](#3.2).

## Architecture Overview

The PARL Cluster Monitoring system uses a two-tier architecture:

1. **Master-side ClusterMonitor** ([parl/remote/cluster_monitor.py]()): Thread-safe data structure running within the Master process that maintains cluster status
2. **Web-based Monitor Process** ([parl/remote/monitor.py]()): Separate Flask application that polls the Master and serves a web dashboard

The monitoring flow follows this pattern:

```mermaid
flowchart TD
    subgraph "Data Collection (Master Process)"
        Workers["Worker Nodes"] -->|"WORKER_STATUS_UPDATE_TAG\n(every 10s)"| Master["Master.client_socket"]
        Clients["Client Nodes"] -->|"CLIENT_STATUS_UPDATE_TAG\n(every 10s)"| Master
        Master --> MasterCM["ClusterMonitor\n(cluster_monitor.py)"]
        MasterCM --> StatusDict["status dict:\nworkers, clients,\nclient_jobs"]
    end
    
    subgraph "Web Dashboard (Separate Process)"
        MonitorCM["ClusterMonitor\n(monitor.py)"] -->|"ZMQ MONITOR_TAG\n(every 10s)"| Master
        Master -->|"cloudpickle.dumps(status)"| MonitorCM
        MonitorCM --> FlaskApp["Flask App"]
        FlaskApp --> Routes["/workers, /clients,\n/cluster, /logs"]
    end
    
    Users["Web Browser"] --> FlaskApp
```

The Master process maintains real-time cluster state via the `ClusterMonitor` class in [parl/remote/cluster_monitor.py](), while the separate monitor process queries this state and presents it via a web interface.

Sources:
- [parl/remote/cluster_monitor.py:21-147]()
- [parl/remote/monitor.py:40-106]()
- [parl/remote/master.py:80-86]()
- [parl/remote/master.py:121-123]()

## Implementation Details

### Master-Side ClusterMonitor (cluster_monitor.py)

The `ClusterMonitor` class in [parl/remote/cluster_monitor.py]() is a thread-safe data structure that runs within the Master process. It maintains the `status` dictionary containing real-time cluster information:

```python
status = {
    'workers': defaultdict(dict),      # Worker metrics indexed by worker_address
    'clients': defaultdict(dict),      # Client info indexed by client_address  
    'client_jobs': defaultdict(dict),  # Job mappings indexed by client_id
}
```

**Key Methods:**

| Method | Purpose | Called By |
|--------|---------|-----------|
| `add_worker_status()` | Record new worker connection | Master on `WORKER_INITIALIZED_TAG` |
| `update_worker_status()` | Update worker metrics | Master on `WORKER_STATUS_UPDATE_TAG` |
| `update_client_status()` | Update client info | Master on `CLIENT_STATUS_UPDATE_TAG` |
| `add_client_job()` | Track job allocation | Master on `CLIENT_SUBMIT_TAG` |
| `drop_worker_status()` | Remove disconnected worker | Heartbeat failure callback |
| `get_status()` | Serialize status for monitor | Monitor process via ZMQ |

Sources:
- [parl/remote/cluster_monitor.py:21-147]()
- [parl/remote/master.py:80-86]()
- [parl/remote/master.py:130-166]()

### Web Monitor Process (monitor.py)

The monitor process runs a separate Flask application that polls the Master and serves the web dashboard. The `ClusterMonitor` class in [parl/remote/monitor.py:40-106]() handles the polling logic:

```mermaid
classDiagram
    class ClusterMonitor_monitor {
        +socket: ZMQ.REQ
        +data: dict
        +gpu_cluster: bool
        +run() void
        +get_data() dict
    }
    
    class FlaskApp {
        <<singleton>>
        +worker() HTML
        +clients() HTML
        +cluster() JSON
        +logs() HTML
        +get_jobs() JSON
    }
    
    ClusterMonitor_monitor --> FlaskApp: provides data
    
    note for ClusterMonitor_monitor "Runs in daemon thread\nPolls every 10 seconds"
```

The `run()` method continuously polls the Master:

1. Sends `[MONITOR_TAG]` via ZMQ REQ socket
2. Receives pickled status from Master
3. Processes data (formats timestamps, calculates totals, reorganizes workers)
4. Stores in `self.data` for Flask routes to access

Sources:
- [parl/remote/monitor.py:40-106]()
- [parl/remote/monitor.py:27-140]()
- [parl/remote/master.py:121-123]()

### Web Interface Components

The monitoring system provides a web interface with two primary views served by Flask routes:

**Flask Routes:**

| Route | Template | Purpose |
|-------|----------|---------|
| `/` or `/workers` | `workers.html` or `gpu-workers.html` | Worker resource visualization |
| `/clients` | `clients.html` | Client connections table |
| `/cluster` | JSON response | Real-time cluster data API |
| `/logs?client_id=X` | `jobs.html` | Job log links for a client |
| `/get-jobs?client_id=X` | JSON response | Job information for a client |

Sources:
- [parl/remote/monitor.py:27-140]()

#### Worker View

The Worker View ([parl/remote/templates/workers.html]()) displays dynamic visualizations using ECharts library:

```mermaid
graph LR
    subgraph "Worker Card (per worker)"
        CPUChart["CPU Pie Chart\n(used/vacant cores)"]
        MemChart["Memory Pie Chart\n(used/vacant MB)"]
        LoadChart["Load Line Chart\n(average % over time)"]
    end
    
    JavaScript["parl.js"] -->|"$.get('/cluster')\nevery 10s"| CPUChart
    JavaScript --> MemChart
    JavaScript --> LoadChart
```

The JavaScript functions in [parl/remote/static/js/parl.js]():

- `createDivs(res, divs)` - Dynamically creates worker cards based on worker count
- `addPlots(res, record, imgHandle, begin, end)` - Updates ECharts visualizations
- Implements lazy loading: only renders visible workers, loads more on scroll

Each worker displays three metrics:
1. **CPU Usage**: Pie chart comparing `used_cpus` vs `vacant_cpus`
2. **Memory Usage**: Pie chart comparing `used_memory` vs `vacant_memory` (in GB)
3. **System Load**: Line chart showing `load_value` over `load_time` (average CPU %)

Sources:
- [parl/remote/static/js/parl.js:1-193]()
- [parl/remote/templates/workers.html:33-76]()

#### Client View

The Client View displays a table generated by `autoTable(res)` in [parl/remote/static/js/parl.js:177-192]():

| Column | Data Source | Description |
|--------|-------------|-------------|
| # | Row index | Sequential client number |
| File Path | `client.file_path` | Executable path of client script |
| Hostname | `client.client_hostname` | Machine hostname |
| Actor Count | `client.actor_num` | Number of active remote actors |
| Connection Time | `client.time` | Elapsed time since connection |
| Log Monitor | `client.log_monitor_url` | Link to `/logs?client_id=X` |

Sources:
- [parl/remote/static/js/parl.js:177-192]()
- [parl/remote/cluster_monitor.py:61-71]()

#### Client View Data

The Client View displays a table with information about each connected client:

| Column | Description |
|--------|-------------|
| Client ID | Sequential identifier for the client |
| File Path | Source code file of the client application |
| Hostname | Client's machine hostname |
| Actor Count | Number of actors created by this client |
| Connection Time | When the client connected to the cluster |
| Log Monitor | Link to view job logs for this client |

Sources:
- [parl/remote/static/js/parl.js:177-192]()

### Data Collection and Flow

The complete data flow involves multiple processes and communication channels:

```mermaid
sequenceDiagram
    participant Worker as Worker Process
    participant Client as Client Process
    participant Master as Master Process
    participant MasterCM as Master.cluster_monitor
    participant MonitorProc as Monitor Process
    participant Browser as Web Browser

    Note over Worker,Client: Status Updates (every 10s)
    Worker->>Master: WORKER_STATUS_UPDATE_TAG<br/>worker_status dict
    Client->>Master: CLIENT_STATUS_UPDATE_TAG<br/>client_status dict
    Master->>MasterCM: update_worker_status()
    Master->>MasterCM: update_client_status()
    
    Note over MonitorProc,Browser: Monitor Polling (every 10s)
    loop Daemon thread in Monitor
        MonitorProc->>Master: ZMQ MONITOR_TAG
        Master->>MasterCM: get_status()
        MasterCM->>Master: cloudpickle.dumps(status)
        Master->>MonitorProc: Serialized status
        MonitorProc->>MonitorProc: Process & format data
    end
    
    Note over Browser: User Interface
    Browser->>MonitorProc: GET /workers
    MonitorProc->>Browser: Render workers.html
    
    loop JavaScript polling (every 10s)
        Browser->>MonitorProc: GET /cluster (AJAX)
        MonitorProc->>Browser: JSON data
        Browser->>Browser: Update ECharts
    end
```

**Status Update Sources:**

Workers send status via [parl/remote/worker.py:397-414]():
- `vacant_memory`, `used_memory` - From `psutil.virtual_memory()`
- `vacant_gpu_memory`, `used_gpu_memory` - From `pynvml` library
- `load_value` - CPU utilization or GPU utilization percentage
- `load_time` - Timestamp of measurement

Clients send status via [parl/remote/client.py:247-270]():
- `file_path` - Executable path from `sys.modules['__main__']`
- `actor_num` - Shared value updated by heartbeat server
- `time` - Elapsed time since `parl.connect()`
- `log_monitor_url` - URL to view job logs

Sources:
- [parl/remote/worker.py:362-414]()
- [parl/remote/client.py:247-270]()
- [parl/remote/master.py:245-266]()
- [parl/remote/monitor.py:56-97]()
- [parl/remote/static/js/parl.js:48-73]()

## Starting and Using the Monitoring System

### Automatic Start with xparl

The monitoring system is **automatically started** when you start a Master node using `xparl start`:

```bash
xparl start --port 8010
```

The CLI automatically:
1. Starts the Master process on the specified port
2. Calculates a monitor port (default: `master_port + 100`, or finds a free port)
3. Launches the monitor process via subprocess

The monitor URL is displayed in the startup message:

```
# The Parl cluster is started at localhost:8010.

## If you want to check cluster status, please view:

    http://MASTER_IP:MONITOR_PORT
```

Sources:
- [parl/remote/scripts.py:104-257]()
- [parl/remote/scripts.py:141-177]()

### Manual Start

To manually start the monitor process:

```bash
python -m parl.remote.monitor --address MASTER_ADDRESS --monitor_port PORT [--gpu_cluster]
```

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `--address` | Yes | Master address (format: `hostname:port`) |
| `--monitor_port` | Yes | Port for web interface |
| `--gpu_cluster` | No | Enable GPU-specific monitoring |

Example:
```bash
python -m parl.remote.monitor --address localhost:8010 --monitor_port 1234
```

Sources:
- [parl/remote/monitor.py:143-155]()
- [parl/remote/scripts.py:155-177]()

### Programmatic Usage

You can also use the `ClusterMonitor` class programmatically:

```python
from parl.remote.monitor import ClusterMonitor

# Create a monitor instance
monitor = ClusterMonitor('localhost:8010')

# Access monitoring data
data = monitor.get_data()
print(f"Total CPUs: {data['total_cpus']}")
print(f"Vacant CPUs: {data['total_vacant_cpus']}")
print(f"Workers: {len(data['workers'])}")
print(f"Clients: {len(data['clients'])}")
```

Sources:
- [parl/remote/tests/cluster_monitor_test.py:25-66]()
- [parl/remote/tests/cluster_monitor_2_test.py:55-74]()

### Accessing the Web Interface

Once the monitoring system is running, open your browser to:

**Primary Views:**
- Worker dashboard: `http://MASTER_IP:MONITOR_PORT/` or `/workers`
- Client table: `http://MASTER_IP:MONITOR_PORT/clients`

**API Endpoints:**
- Cluster data (JSON): `http://MASTER_IP:MONITOR_PORT/cluster`
- Job logs page: `http://MASTER_IP:MONITOR_PORT/logs?client_id=CLIENT_ID`
- Job list (JSON): `http://MASTER_IP:MONITOR_PORT/get-jobs?client_id=CLIENT_ID`

**Command-line Status:**

You can also check cluster status from the command line:

```bash
xparl status
```

This queries the Master via ZMQ `STATUS_TAG` and displays a text summary.

Sources:
- [parl/remote/monitor.py:27-140]()
- [parl/remote/scripts.py:311-367]()
- [parl/remote/master.py:126-128]()

## Understanding Monitoring Metrics

### Worker Metrics

Worker metrics are collected by [parl/remote/worker.py:362-414]() and stored in the Master's `ClusterMonitor`:

| Metric | Source | Description |
|--------|--------|-------------|
| `hostname` | `socket.gethostname()` | Worker machine hostname |
| `used_cpus` | Calculated: `total_cpus - vacant_cpus` | Allocated CPU cores |
| `vacant_cpus` | `WorkerManager.get_vacant_cpu()` | Available CPU cores |
| `used_memory` | `psutil.virtual_memory()[3] / (1024**3)` | Memory in use (GB) |
| `vacant_memory` | `total - used` | Available memory (GB) |
| `used_gpu_memory` | `pynvml.nvmlDeviceGetMemoryInfo().used` | GPU memory in use (MB) |
| `vacant_gpu_memory` | `pynvml.nvmlDeviceGetMemoryInfo().free` | GPU memory available (MB) |
| `load_time` | `datetime.now().strftime('%H:%M:%S')` | Timestamp (deque of last 10) |
| `load_value` | `os.getloadavg()[0]` or GPU utilization | System load % (deque of last 10) |

**Cluster-wide Aggregations** (computed by monitor process):
- `total_cpus` = sum of all workers' `used_cpus + vacant_cpus`
- `total_vacant_cpus` = sum of all workers' `vacant_cpus`
- `total_gpus` = sum of all workers' `used_gpus + vacant_gpus` (GPU mode)
- `total_vacant_gpus` = sum of all workers' `vacant_gpus` (GPU mode)

Sources:
- [parl/remote/worker.py:362-414]()
- [parl/remote/cluster_monitor.py:36-99]()
- [parl/remote/monitor.py:64-93]()

### Client Metrics

Client metrics are collected by [parl/remote/client.py:247-270]():

| Metric | Source | Description |
|--------|--------|-------------|
| `file_path` | `sys.modules['__main__'].__file__` | Executable script path |
| `client_hostname` | Sent during `CLIENT_CONNECT_TAG` | Machine hostname |
| `actor_num` | `self.actor_num.value` (shared memory) | Active remote actor count |
| `time` | `datetime.timedelta(seconds=int(time.time() - start_time))` | Connection elapsed time |
| `log_monitor_url` | `{monitor_url}/logs?client_id={client_id}` | URL to job logs page |

**Job Mappings** (in `client_jobs`):

Stores a dictionary mapping `client_id` → `{job_id: log_server_address}` for all jobs allocated to each client. This enables the log viewing functionality.

Sources:
- [parl/remote/client.py:247-270]()
- [parl/remote/cluster_monitor.py:56-59]()
- [parl/remote/master.py:222-223]()

## Job Log Monitoring

The monitoring system provides access to stdout logs from remote job processes.

### Log Server Architecture

Each Worker runs a log server process ([parl/remote/log_server.py]()) that:

1. Monitors log files in `~/.parl_data/job/`
2. Serves logs via Flask on a dynamically allocated port
3. Reports its address to the Master during job allocation

```mermaid
flowchart LR
    subgraph "Worker Machine"
        Job["Job Process"] -->|"writes to"| LogFile["~/.parl_data/job/{job_id}/stdout.log"]
        LogServer["log_server.py\n(Flask)"] -->|"reads"| LogFile
    end
    
    subgraph "Master Machine"
        Master["Master"] -->|"stores"| JobMapping["client_jobs:\n{client_id: {job_id: log_server_addr}}"]
        Monitor["Monitor Process"] -->|"queries"| JobMapping
    end
    
    Browser["Web Browser"] -->|"/logs?client_id=X"| Monitor
    Monitor -->|"renders links"| Browser
    Browser -.->|"click link"| LogServer
```

### Accessing Job Logs

**Via Web Interface:**

1. Navigate to the Client view: `http://MASTER_IP:MONITOR_PORT/clients`
2. Click the "link" in the "Log Monitor" column for a client
3. This opens `/logs?client_id=X` which displays a table of all jobs for that client
4. Each job has links to:
   - View log: `http://LOG_SERVER_ADDR/get-log?job_id=JOB_ID`
   - Download log: `http://LOG_SERVER_ADDR/download-log?job_id=JOB_ID`

**Log Information Retrieved:**

The `/get-jobs` endpoint returns JSON with job details:

```json
[
  {
    "id": 0,
    "job_id": "192.168.1.5_8080_1234567890",
    "log_url": "http://worker-ip:port/get-log?job_id=...",
    "download_url": "http://worker-ip:port/download-log?job_id=..."
  }
]
```

**Connection Info Propagation:**

When a client connects, the Master returns `log_monitor_url`:

```python
log_monitor_address = "{}/logs?client_id={}".format(self.monitor_url, client_id)
```

This URL is displayed to the user via [parl/remote/client.py:419]():

```python
logger.info("Remote actors log url: {}".format(GLOBAL_CLIENT.log_monitor_url))
```

Sources:
- [parl/remote/monitor.py:114-140]()
- [parl/remote/worker.py:416-460]()
- [parl/remote/job.py:343-350]()
- [parl/remote/master.py:195-196]()
- [parl/remote/client.py:195-196]()

## Common Use Cases

### Resource Utilization Monitoring

Track cluster-wide resource consumption to optimize allocation:

**Identifying Issues:**
- **Underutilized workers**: High `vacant_cpus`, low `load_value` → Add more jobs or remove worker
- **Overloaded workers**: Low `vacant_memory`, high `load_value` → Add more workers
- **Memory leaks**: Steadily increasing `used_memory` without job count increase
- **Imbalanced GPU usage**: Some workers have `vacant_gpus` while others are saturated

**Monitoring Commands:**

```bash
# Check overall status
xparl status

# Expected output:
# Cluster localhost:8010 has 4 used cpus, 8 vacant cpus, 0 used_gpus, 0 vacant_gpus.
```

Sources:
- [parl/remote/cluster_monitor.py:122-139]()
- [parl/remote/master.py:126-128]()

### Debugging Actor Lifecycle

Use the Client view to debug actor creation and cleanup:

**Scenarios:**
- **Excessive actor creation**: `actor_num` continuously increases → Check for actor leaks
- **Failed actor initialization**: `actor_num` remains 0 → Check job logs for errors
- **Unexpected disconnections**: Client disappears from list → Check heartbeat logs

**Programmatic Monitoring:**

```python
from parl.remote.client import get_global_client

client = get_global_client()
print(f"Active actors: {client.actor_num.value}")
```

The `actor_num` shared value is maintained by the heartbeat server process and incremented/decremented as jobs connect/disconnect.

Sources:
- [parl/remote/client.py:304-306]()
- [parl/remote/tests/actor_max_memory_test.py:42-47]()

### Cluster Scaling

Monitor worker count and utilization to guide scaling decisions:

```mermaid
flowchart TD
    Monitor["Check Worker View"] --> HighUtil{High Utilization?}
    HighUtil -->|"vacant_cpus < 20%"| AddWorkers["xparl connect\n--address master:port"]
    HighUtil -->|"vacant_cpus > 80%"| CheckJobs{Active Jobs?}
    CheckJobs -->|"No"| RemoveWorkers["Stop idle workers"]
    CheckJobs -->|"Yes"| Continue["Continue monitoring"]
    AddWorkers --> Monitor
    RemoveWorkers --> Monitor
    Continue --> Monitor
```

**Adding Workers Dynamically:**

```bash
# On a new machine
xparl connect --address master-ip:8010 --cpu_num 16
```

The worker will appear in the monitoring dashboard within 10 seconds. The Master's `add_worker_status()` method records it in the cluster monitor.

Sources:
- [parl/remote/scripts.py:263-300]()
- [parl/remote/cluster_monitor.py:36-54]()

## Troubleshooting

### Common Issues

1. **Stale data**: If the monitoring system shows stale data, check that the Master node is still running and accessible.

2. **Missing workers**: Workers may not appear in the monitoring interface if they have disconnected or if heartbeat monitoring has marked them as inactive.

3. **High memory usage**: If workers show high memory usage, check for memory leaks in your actor implementations, particularly in classes decorated with `@parl.remote_class`.

4. **Connection issues**: If the monitoring system fails to connect to the Master, verify the address and port are correct and that there are no firewall issues.

Sources:
- [parl/remote/tests/reset_job_test.py:65-89]()
- [parl/remote/monitor.py:99-101]()

---

# Page: Resource Management and Heartbeat System

# Resource Management and Heartbeat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements.txt](docs/requirements.txt)
- [parl/remote/client.py](parl/remote/client.py)
- [parl/remote/cluster_monitor.py](parl/remote/cluster_monitor.py)
- [parl/remote/grpc_heartbeat/heartbeat.proto](parl/remote/grpc_heartbeat/heartbeat.proto)
- [parl/remote/grpc_heartbeat/heartbeat_pb2.py](parl/remote/grpc_heartbeat/heartbeat_pb2.py)
- [parl/remote/grpc_heartbeat/heartbeat_server.py](parl/remote/grpc_heartbeat/heartbeat_server.py)
- [parl/remote/job.py](parl/remote/job.py)
- [parl/remote/master.py](parl/remote/master.py)
- [parl/remote/message.py](parl/remote/message.py)
- [parl/remote/remote_constants.py](parl/remote/remote_constants.py)
- [parl/remote/remote_decorator.py](parl/remote/remote_decorator.py)
- [parl/remote/remote_wrapper.py](parl/remote/remote_wrapper.py)
- [parl/remote/scripts.py](parl/remote/scripts.py)
- [parl/remote/tests/actor_status_test.py](parl/remote/tests/actor_status_test.py)
- [parl/remote/tests/actor_status_wait_mode_test.py](parl/remote/tests/actor_status_wait_mode_test.py)
- [parl/remote/tests/remote_class_test.py](parl/remote/tests/remote_class_test.py)
- [parl/remote/tests/utils_test.py](parl/remote/tests/utils_test.py)
- [parl/remote/utils.py](parl/remote/utils.py)
- [parl/remote/worker.py](parl/remote/worker.py)
- [parl/utils/__init__.py](parl/utils/__init__.py)
- [parl/utils/globvars.py](parl/utils/globvars.py)
- [parl/utils/machine_info.py](parl/utils/machine_info.py)
- [parl/utils/path_utils.py](parl/utils/path_utils.py)
- [parl/utils/tests/globvar_test.py](parl/utils/tests/globvar_test.py)

</details>



This document describes XPARL's resource management and heartbeat mechanisms, which enable reliable distributed execution through dynamic resource allocation and automatic failure detection. Resource management handles CPU/GPU allocation, memory limits, and job scheduling across the cluster, while the heartbeat system monitors the health of all cluster components and triggers recovery actions when failures occur.

For information about the overall cluster architecture, see [Master-Worker Architecture](#3.3). For details on cluster monitoring and web dashboard, see [Cluster Monitoring](#3.4).

---

## Overview

XPARL's resource management and heartbeat system provides:

| Component | Purpose |
|-----------|---------|
| **Resource Allocation** | CPU/GPU allocation per job, memory limit enforcement, job pool management |
| **Heartbeat Monitoring** | Liveness detection via gRPC, failure detection, automatic cleanup |
| **Job Scheduling** | Pre-initialized job buffers, dynamic job replacement, resource-aware allocation |

The system operates on two principles:
1. **Proactive Resource Management**: Workers maintain pools of pre-initialized jobs ready for immediate allocation
2. **Bidirectional Heartbeat**: All connections use bidirectional heartbeat to detect failures on either end

---

## Resource Allocation System

### CPU and GPU Management

Workers report their available CPU and GPU resources to the Master, which tracks these resources and allocates jobs based on client requests.

```mermaid
graph TB
    subgraph Worker["Worker Process"]
        SetCPU["_set_cpu_num()"]
        SetGPU["_set_gpu_num()"]
        JobBuffer["job_buffer<br/>Queue(maxsize=device_count)"]
        FillBuffer["_fill_job_buffer()<br/>Thread"]
        InitJobs["_init_jobs(job_num)"]
    end
    
    subgraph Master["Master Process"]
        WorkerMgr["WorkerManager"]
        RequestJob["request_job(n_cpu, n_gpu)"]
        AllocateCPU["Allocated CPU"]
        AllocateGPU["Allocated GPU"]
    end
    
    subgraph Client["Client Process"]
        SubmitJob["submit_job(max_memory, n_gpu)"]
        CheckJob["_check_job(job_ping_address)"]
    end
    
    SetCPU --> JobBuffer
    SetGPU --> JobBuffer
    FillBuffer --> InitJobs
    InitJobs --> JobBuffer
    
    JobBuffer --> WorkerMgr
    WorkerMgr --> AllocateCPU
    WorkerMgr --> AllocateGPU
    
    SubmitJob --> RequestJob
    RequestJob --> WorkerMgr
    RequestJob --> CheckJob
```

**Sources:** [parl/remote/worker.py:115-135](), [parl/remote/master.py:207-230](), [parl/remote/client.py:318-384]()

#### Worker Resource Configuration

Workers determine available resources during initialization:

| Method | Description | Location |
|--------|-------------|----------|
| `_set_cpu_num(cpu_num)` | Set CPU count (default: all CPUs via `multiprocessing.cpu_count()`) | [parl/remote/worker.py:115-121]() |
| `_set_gpu_num(gpu)` | Parse GPU list, validate against `pynvml` device count | [parl/remote/worker.py:123-134]() |
| `device_count` | Total CPUs + GPUs, determines job buffer size | [parl/remote/worker.py:92]() |

**Sources:** [parl/remote/worker.py:74-93]()

#### Master Resource Tracking

The Master uses `WorkerManager` to track resources across all workers:

```mermaid
graph LR
    InitWorker["InitializedWorker"]
    AllocatedCPU["AllocatedCpu<br/>worker_address<br/>n_cpu"]
    AllocatedGPU["AllocatedGpu<br/>worker_address<br/>gpu"]
    
    WorkerMgr["WorkerManager"]
    
    InitWorker --> AllocatedCPU
    InitWorker --> AllocatedGPU
    AllocatedCPU --> WorkerMgr
    AllocatedGPU --> WorkerMgr
    
    WorkerMgr --> VacantCPU["get_vacant_cpu()"]
    WorkerMgr --> VacantGPU["get_vacant_gpu()"]
    WorkerMgr --> RequestJob["request_job(n_cpu, n_gpu)"]
```

**Sources:** [parl/remote/master.py:130-147](), [parl/remote/message.py:18-36]()

#### Resource Request Flow

When a client creates a remote object, it requests resources:

```mermaid
sequenceDiagram
    participant Client
    participant Master
    participant WorkerManager
    participant Worker
    participant Job
    
    Client->>Master: CLIENT_SUBMIT_TAG<br/>n_cpu, n_gpu
    Master->>WorkerManager: request_job(n_cpu, n_gpu)
    
    alt Resources Available
        WorkerManager-->>Master: job_info
        Master-->>Client: NORMAL_TAG + job_info
        Client->>Job: Connect to job_address
    else No CPU Resources
        Master-->>Client: CPU_TAG
    else No GPU Resources
        Master-->>Client: GPU_TAG
    else Invalid Request
        Master-->>Client: REJECT_GPU_JOB_TAG /<br/>REJECT_CPU_JOB_TAG /<br/>REJECT_INVALID_GPU_JOB_TAG
    end
```

**Sources:** [parl/remote/client.py:318-384](), [parl/remote/master.py:207-230]()

The Master enforces resource constraints:

| Response Tag | Meaning | Location |
|--------------|---------|----------|
| `NORMAL_TAG` | Job allocated successfully | [parl/remote/master.py:221]() |
| `CPU_TAG` | No vacant CPU resources | [parl/remote/master.py:229]() |
| `GPU_TAG` | No vacant GPU resources | [parl/remote/master.py:227]() |
| `REJECT_GPU_JOB_TAG` | GPU request to CPU cluster | [parl/remote/master.py:212]() |
| `REJECT_CPU_JOB_TAG` | CPU request to GPU cluster | [parl/remote/master.py:214]() |
| `REJECT_INVALID_GPU_JOB_TAG` | Requesting more than `MAX_N_GPU` (8) GPUs | [parl/remote/master.py:216]() |

**Sources:** [parl/remote/remote_constants.py:47-61]()

---

### Memory Limit Enforcement

Jobs monitor their memory usage and terminate if they exceed configured limits.

#### Memory Monitoring Mechanism

```mermaid
graph TB
    JobInit["Job __init__"]
    InitMemory["init_memory<br/>= process.memory_info()[0] / (1024**2)"]
    
    ReplyPing["_reply_ping()"]
    MaxMemory["Receive max_memory<br/>from client"]
    
    MemThread["memory_monitor_thread"]
    CheckMemory["_check_used_memory()"]
    
    JobInit --> InitMemory
    ReplyPing --> MaxMemory
    MaxMemory --> MemThread
    MemThread --> CheckMemory
    
    CheckMemory -->|Every 10s| CurrentMem["used_memory = process.memory_info()[0] / (1024**2)"]
    CurrentMem -->|Check| Condition{used_memory ><br/>max_memory + init_memory?}
    
    Condition -->|No| CheckMemory
    Condition -->|Yes| StopHeartbeat["client_heartbeat_client_thread.stop(<br/>OUT_OF_MEMORY_TAG)"]
    StopHeartbeat --> SendKill["Send KILLJOB_TAG to worker"]
    SendKill --> Exit["os._exit(1)"]
```

**Sources:** [parl/remote/job.py:96-98](), [parl/remote/job.py:170-192](), [parl/remote/job.py:225-227]()

#### Memory Configuration

When decorating a remote class, users specify `max_memory`:

```python
@parl.remote_class(max_memory=300)  # 300 MB limit
class LimitedActor(object):
    ...
```

The `max_memory` parameter is passed through the following chain:

| Component | Parameter | Location |
|-----------|-----------|----------|
| `@parl.remote_class` decorator | `max_memory` keyword argument | [parl/remote/remote_decorator.py:97]() |
| `RemoteWrapper.__init__` | `_xparl_remote_class_max_memory` | [parl/remote/remote_wrapper.py:57]() |
| `Client.submit_job()` | `max_memory` argument | [parl/remote/client.py:318]() |
| `Client._check_job()` | Sent in ping message to job | [parl/remote/client.py:287]() |
| `Job._reply_ping()` | Received and stored as `self.max_memory` | [parl/remote/job.py:200-202]() |

**Sources:** [parl/remote/remote_decorator.py:58-60](), [parl/remote/client.py:272-298](), [parl/remote/job.py:194-228]()

---

### Job Scheduling and Buffer Management

Workers maintain a buffer of pre-initialized jobs to minimize job allocation latency.

#### Job Buffer Architecture

```mermaid
graph TB
    subgraph Worker["Worker Process"]
        BufferThread["_fill_job_buffer()<br/>Thread"]
        JobBuffer["job_buffer<br/>Queue(maxsize=device_count)"]
        InitJobs["_init_jobs(job_num)"]
        
        BufferThread -->|Check periodically| IsFull{job_buffer.full()?}
        IsFull -->|No| CalcNeeded["job_num = device_count - qsize()"]
        CalcNeeded --> InitJobs
        InitJobs --> AddToBuffer["job_buffer.put(job)"]
        AddToBuffer --> JobBuffer
        IsFull -->|Yes| Sleep["time.sleep(0.02)"]
        Sleep --> BufferThread
    end
    
    subgraph JobCreation["Job Initialization"]
        LaunchCmd["cmd_queue.put(command)"]
        JobProcess["Job Process<br/>job.py"]
        ReplySocket["reply_job_socket.recv()"]
        
        InitJobs --> LaunchCmd
        LaunchCmd --> JobProcess
        JobProcess --> ReplySocket
        ReplySocket --> NewJob["InitializedJob"]
        NewJob --> HeartbeatThread["HeartbeatClientThread<br/>to job"]
    end
```

**Sources:** [parl/remote/worker.py:253-265](), [parl/remote/worker.py:274-318]()

#### Job Replacement on Failure

When a job fails (detected via heartbeat), the worker replaces it:

```mermaid
sequenceDiagram
    participant Heartbeat as HeartbeatClientThread
    participant Callback as heartbeat_exit_callback_func
    participant Worker
    participant Buffer as job_buffer
    participant Master
    
    Heartbeat->>Callback: Heartbeat timeout
    Callback->>Callback: job.is_alive = False
    Callback->>Worker: _remove_job(job_address)
    
    Worker->>Worker: worker_status.remove_job(job_address)
    
    loop Until alive job found
        Worker->>Buffer: job_buffer.get()
        Buffer-->>Worker: initialized_job
        alt Job is alive
            Worker->>Worker: worker_status.add_job(initialized_job)
            Worker->>Master: NEW_JOB_TAG + initialized_job
            Master-->>Worker: NORMAL_TAG
        else Job is dead
            Worker->>Worker: Continue loop
        end
    end
```

**Sources:** [parl/remote/worker.py:302-306](), [parl/remote/worker.py:320-343]()

#### Job Launch Process

Jobs are launched via a separate subprocess to avoid blocking the worker:

| Component | Purpose | Location |
|-----------|---------|----------|
| `cmd_queue` | Multiprocessing queue for launching commands | [parl/remote/worker.py:76]() |
| `_launch_cmd()` subprocess | Executes job launch commands | [parl/remote/worker.py:267-272]() |
| `job.py` | Job process entry point | [parl/remote/worker.py:280-283]() |
| `reply_job_socket` | Job sends initialization info back to worker | [parl/remote/worker.py:297-299]() |

**Sources:** [parl/remote/worker.py:76-79](), [parl/remote/worker.py:267-318]()

---

## Heartbeat System

The heartbeat system provides bidirectional liveness detection between all cluster components using gRPC.

### Heartbeat Architecture Overview

```mermaid
graph TB
    subgraph "Master Node"
        Master["Master Process"]
        MasterHBClients["HeartbeatClientThreads<br/>to Workers & Clients"]
    end
    
    subgraph "Worker Node"
        Worker["Worker Process"]
        WorkerHBServer["HeartbeatServerThread<br/>from Master"]
        WorkerHBClients["HeartbeatClientThreads<br/>to Jobs"]
    end
    
    subgraph "Client Application"
        Client["Client Process"]
        ClientHBServer["HeartbeatServerThread<br/>from Master"]
        ClientHBProcess["HeartbeatServerProcess<br/>from Jobs"]
    end
    
    subgraph "Job Process"
        Job["Job Process"]
        JobHBServer["HeartbeatServerThread<br/>from Worker"]
        JobHBClient["HeartbeatClientThread<br/>to Client"]
    end
    
    MasterHBClients -.->|gRPC Send| WorkerHBServer
    MasterHBClients -.->|gRPC Send| ClientHBServer
    WorkerHBClients -.->|gRPC Send| JobHBServer
    JobHBClient -.->|gRPC Send| ClientHBProcess
```

**Sources:** [parl/remote/master.py:158-164](), [parl/remote/worker.py:218-222](), [parl/remote/client.py:188-193](), [parl/remote/job.py:142-145]()

### Heartbeat Channels

XPARL establishes four primary heartbeat channels:

| Channel | Direction | Server Location | Client Location | Purpose |
|---------|-----------|-----------------|-----------------|---------|
| Master → Worker | Master sends | Worker: `HeartbeatServerThread` | Master: `HeartbeatClientThread` | Detect worker failure |
| Master → Client | Master sends | Client: `HeartbeatServerThread` | Master: `HeartbeatClientThread` | Detect client disconnection |
| Worker → Job | Worker sends | Job: `HeartbeatServerThread` | Worker: `HeartbeatClientThread` | Detect job failure |
| Job → Client | Job sends | Client: `HeartbeatServerProcess` | Job: `HeartbeatClientThread` | Detect client/job disconnection |

**Sources:** [parl/remote/master.py:158-164](), [parl/remote/master.py:187-193](), [parl/remote/worker.py:218-222](), [parl/remote/worker.py:309-314](), [parl/remote/client.py:188-193](), [parl/remote/job.py:142-145](), [parl/remote/job.py:217-223]()

### Heartbeat Implementation

#### gRPC Protocol

The heartbeat system uses gRPC with a simple request-response protocol defined in `heartbeat.proto`:

```protobuf
message Request {
  string client_id = 1;
  bytes tag = 2;
  string instance_id = 4;
  string extra_msg = 8;
}

message Reply {
  bytes tag = 1;
}
```

**Sources:** [parl/remote/grpc_heartbeat/heartbeat.proto:23-33]()

#### Server Implementation

`GrpcHeartbeatServer` receives heartbeat requests and tracks last heartbeat times:

```mermaid
graph TB
    subgraph "HeartbeatServerThread"
        GrpcServer["grpc.server<br/>GrpcHeartbeatServer"]
        Send["Send(request) RPC"]
        UpdateTime["last_heartbeat_time = time.time()"]
        Reply["Return HEARTBEAT_TAG"]
        
        Send --> UpdateTime
        UpdateTime --> Reply
        
        TimerThread["timeout_timer()<br/>Thread"]
        CheckTimeout{time.time() - last_heartbeat_time<br/>> HEARTBEAT_RCVTIMEO_S?}
        
        TimerThread -->|Every 10s| CheckTimeout
        CheckTimeout -->|Yes| ExitCallback["Call heartbeat_exit_callback_func"]
        CheckTimeout -->|No| TimerThread
    end
```

**Sources:** [parl/remote/grpc_heartbeat/heartbeat_server.py:28-62](), [parl/remote/grpc_heartbeat/heartbeat_server.py:84-147]()

For clients that manage multiple jobs, `HeartbeatServerProcess` runs in a separate process and tracks multiple client connections:

```python
self.heartbeat_server = GrpcHeartbeatServer(client_count, host_is_alive, dead_job_queue)
```

The server maintains `last_heartbeat_table[client_id]` for each connection and adds timed-out clients to `dead_job_queue`.

**Sources:** [parl/remote/grpc_heartbeat/heartbeat_server.py:148-182](), [parl/remote/grpc_heartbeat/heartbeat_server.py:69-83]()

#### Client Implementation

`HeartbeatClientThread` sends periodic heartbeat signals (implementation in `parl/remote/grpc_heartbeat/heartbeat_client.py`, not provided but referenced):

```mermaid
graph TB
    Thread["HeartbeatClientThread"]
    SendLoop["Infinite Loop"]
    SendHeartbeat["Send gRPC Request"]
    Wait["time.sleep(HEARTBEAT_INTERVAL_S)"]
    
    Thread --> SendLoop
    SendLoop --> SendHeartbeat
    SendHeartbeat --> Wait
    Wait --> SendLoop
```

**Sources:** Referenced in [parl/remote/master.py:158](), [parl/remote/worker.py:309](), [parl/remote/job.py:218]()

### Heartbeat Configuration

Timing parameters are defined in `remote_constants.py`:

| Constant | Value | Purpose |
|----------|-------|---------|
| `HEARTBEAT_INTERVAL_S` | 10 seconds | Frequency of heartbeat signals |
| `HEARTBEAT_TIMEOUT_S` | 10 seconds | gRPC timeout for heartbeat RPC |
| `HEARTBEAT_RCVTIMEO_S` | 30 seconds | Total timeout before declaring failure (INTERVAL + TIMEOUT × 2) |

**Sources:** [parl/remote/remote_constants.py:54-56]()

These constants are used throughout the system:

| Usage | Location |
|-------|----------|
| Server timeout check | [parl/remote/grpc_heartbeat/heartbeat_server.py:59]() |
| Client socket timeout | [parl/remote/client.py:179]() |
| Worker socket timeout | [parl/remote/worker.py:207]() |
| Job check memory interval | [parl/remote/job.py:178]() |
| Status update interval | [parl/remote/worker.py:414](), [parl/remote/client.py:270]() |

**Sources:** [parl/remote/client.py:179](), [parl/remote/worker.py:207](), [parl/remote/job.py:178](), [parl/remote/grpc_heartbeat/heartbeat_server.py:59]()

### Failure Detection and Recovery

Each heartbeat connection has an associated callback function that executes when heartbeat fails:

#### Master-Worker Heartbeat Failure

```python
def heartbeat_exit_callback_func(worker_address):
    self.worker_manager.remove_worker(worker_address)
    self.cluster_monitor.drop_worker_status(worker_address)
    logger.warning("[Master] Cannot connect to the worker {}".format(worker_address))
```

**Sources:** [parl/remote/master.py:149-155]()

#### Master-Client Heartbeat Failure

```python
def heartbeat_exit_callback_func(client_heartbeat_address):
    self.cluster_monitor.drop_client_status(client_heartbeat_address)
    logger.warning("[Master] cannot connect to the client {}".format(client_heartbeat_address))
```

**Sources:** [parl/remote/master.py:179-184]()

#### Worker-Job Heartbeat Failure

```python
def heartbeat_exit_callback_func(job):
    job.is_alive = False
    logger.warning("[Worker] lost connection with the job:{}".format(job.job_address))
    if self.master_is_alive and self.worker_is_alive:
        self._remove_job(job.job_address)
```

The worker removes the failed job and replaces it with a new one from the job buffer.

**Sources:** [parl/remote/worker.py:302-306]()

#### Job-Worker Heartbeat Failure

```python
def worker_heartbeat_exit_callback_func():
    logger.warning("[Job]lost connection with the worker, will exit")
    os._exit(1)
```

**Sources:** [parl/remote/job.py:138-140]()

#### Job-Client Heartbeat Failure

```python
def client_heartbeat_exit_callback_func():
    with self.lock:
        self.remove_job_socket.send_multipart([remote_constants.KILLJOB_TAG, to_byte(self.job_address)])
    logger.warning("[Job] lost connection with the client. This job will exit.")
    os._exit(1)
```

The job notifies the worker to remove it before exiting.

**Sources:** [parl/remote/job.py:207-215]()

---

## Liveness Detection

Beyond heartbeat, XPARL employs additional liveness detection mechanisms.

### Process ID Monitoring

Heartbeat servers can monitor their parent process to detect unclean terminations:

```python
def timeout_timer(self):
    while True:
        time.sleep(remote_constants.HEARTBEAT_INTERVAL_S)
        
        if (self.host_pid is not None) and (not psutil.pid_exists(self.host_pid)):
            self.exit()
```

The `host_pid` is set via `set_host_pid()` to monitor a specific process (e.g., worker monitoring job parent process).

**Sources:** [parl/remote/grpc_heartbeat/heartbeat_server.py:49-57](), [parl/remote/grpc_heartbeat/heartbeat_server.py:142-143](), [parl/remote/job.py:165]()

### Parent Process Monitoring in Multiprocessing

For `HeartbeatServerProcess` running in a subprocess:

```python
def _parent_process_is_running(self):
    if not self.host_is_alive.value:
        return False
    ppid = os.getppid()
    return ppid != 1
```

The process checks if:
1. `host_is_alive` shared value is still True
2. Parent process ID (ppid) is not 1 (indicating parent has exited)

**Sources:** [parl/remote/grpc_heartbeat/heartbeat_server.py:63-68](), [parl/remote/grpc_heartbeat/heartbeat_server.py:71]()

### Dead Job Queue

The client maintains a queue to track dead jobs detected by heartbeat:

```mermaid
graph LR
    HBProcess["HeartbeatServerProcess"]
    DeadQueue["dead_job_queue<br/>mp.Queue"]
    UpdateThread["_update_job_status()<br/>Thread"]
    
    HBProcess -->|Heartbeat timeout| AddToQueue["dead_job_queue.put(instance_id)"]
    AddToQueue --> DeadQueue
    DeadQueue --> UpdateThread
    UpdateThread --> SetFlag["job_is_alive.value = False"]
    
    RemoteWrapper["RemoteWrapper"]
    CheckFlag{job_is_alive.value?}
    
    SetFlag -.-> RemoteWrapper
    RemoteWrapper --> CheckFlag
    CheckFlag -->|False| RaiseError["Raise RemoteError"]
```

**Sources:** [parl/remote/client.py:60-65](), [parl/remote/client.py:217-225](), [parl/remote/grpc_heartbeat/heartbeat_server.py:80-82](), [parl/remote/remote_wrapper.py:174-175]()

### Job Ping Verification

Before establishing a full connection to a job, the client pings it to verify it's alive:

```python
def _check_job(self, job_ping_address, max_memory, gpu):
    job_ping_socket = self.ctx.socket(zmq.REQ)
    job_ping_socket.setsockopt(zmq.RCVTIMEO, int(0.9 * 1000))  # 900ms timeout
    try:
        job_ping_socket.send_multipart([...])
        job_ping_socket.recv_multipart()
        return instance_id
    except zmq.error.Again:
        logger.error("[Client] connects to a finished job, will try again")
        return -1
```

If ping fails, the client requests another job from the master.

**Sources:** [parl/remote/client.py:272-298](), [parl/remote/client.py:350-357]()

---

## Status Reporting

Workers and clients periodically report their status to the master for cluster monitoring (see [Cluster Monitoring](#3.4)).

### Worker Status Updates

```mermaid
sequenceDiagram
    participant Thread as _update_worker_status_to_master
    participant Worker
    participant Master
    participant ClusterMonitor
    
    loop Every 10 seconds
        Thread->>Worker: _get_worker_status()
        Worker-->>Thread: vacant_memory, used_memory,<br/>load_average, timestamp
        Thread->>Master: WORKER_STATUS_UPDATE_TAG +<br/>worker_address + status
        Master->>ClusterMonitor: update_worker_status()
        Master-->>Thread: NORMAL_TAG
    end
```

**Sources:** [parl/remote/worker.py:397-414](), [parl/remote/worker.py:362-395](), [parl/remote/master.py:255-266]()

Status information collected:

| Metric | Source | Location |
|--------|--------|----------|
| Memory | `psutil.virtual_memory()` | [parl/remote/worker.py:364-367]() |
| GPU Memory | `pynvml` API | [parl/remote/worker.py:370-380]() |
| Load Average | `os.getloadavg()` or GPU utilization | [parl/remote/worker.py:379-385]() |
| Vacant/Used CPUs | `WorkerManager` | [parl/remote/master.py:259-260]() |
| Vacant/Used GPUs | `WorkerManager` | [parl/remote/master.py:261-262]() |

**Sources:** [parl/remote/worker.py:362-395]()

### Client Status Updates

```mermaid
sequenceDiagram
    participant Thread as _update_client_status_to_master
    participant Client
    participant Master
    participant ClusterMonitor
    
    loop Every 10 seconds
        Thread->>Thread: elapsed_time = time.time() - start_time
        Thread->>Master: CLIENT_STATUS_UPDATE_TAG +<br/>client_address + status
        Master->>ClusterMonitor: update_client_status()
        Master-->>Thread: NORMAL_TAG
    end
```

Client status includes:

- `file_path`: Executable path of the client script
- `actor_num`: Number of active remote actors
- `time`: Elapsed time since client started
- `log_monitor_url`: URL for viewing job logs

**Sources:** [parl/remote/client.py:247-270](), [parl/remote/master.py:246-252]()

---

## Summary

XPARL's resource management and heartbeat system provides robust distributed execution through:

| Feature | Implementation | Benefit |
|---------|---------------|---------|
| **Pre-initialized Job Buffers** | Workers maintain ready-to-use job pools | Minimizes allocation latency |
| **Memory Limit Enforcement** | Jobs monitor their own memory usage | Prevents OOM crashes |
| **Bidirectional Heartbeat** | gRPC-based liveness detection on all connections | Early failure detection |
| **Automatic Job Replacement** | Workers replace failed jobs from buffer | Self-healing without user intervention |
| **Multi-level Liveness Detection** | Heartbeat + PID monitoring + shared state | Reliable failure detection even in edge cases |
| **Status Reporting** | Periodic updates to master | Real-time cluster visibility |

The system operates continuously with configured timeouts (`HEARTBEAT_INTERVAL_S=10s`, `HEARTBEAT_RCVTIMEO_S=30s`) to ensure reliable operation while minimizing overhead.

**Sources:** [parl/remote/remote_constants.py:54-56](), [parl/remote/worker.py:253-265](), [parl/remote/job.py:170-192](), [parl/remote/grpc_heartbeat/heartbeat_server.py:49-83](), [parl/remote/worker.py:302-343]()

---

# Page: XPARL Command-Line Interface

# XPARL Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [.teamcity/CHANGELOG.md](.teamcity/CHANGELOG.md)
- [.teamcity/Dockerfile](.teamcity/Dockerfile)
- [.teamcity/action_build.sh](.teamcity/action_build.sh)
- [.teamcity/build.sh](.teamcity/build.sh)
- [.teamcity/requirements.txt](.teamcity/requirements.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [parl/__init__.py](parl/__init__.py)
- [parl/remote/client.py](parl/remote/client.py)
- [parl/remote/cluster_monitor.py](parl/remote/cluster_monitor.py)
- [parl/remote/job.py](parl/remote/job.py)
- [parl/remote/master.py](parl/remote/master.py)
- [parl/remote/remote_constants.py](parl/remote/remote_constants.py)
- [parl/remote/remote_decorator.py](parl/remote/remote_decorator.py)
- [parl/remote/scripts.py](parl/remote/scripts.py)
- [parl/remote/tests/log_server_test.py](parl/remote/tests/log_server_test.py)
- [parl/remote/tests/remote_class_test.py](parl/remote/tests/remote_class_test.py)
- [parl/remote/tests/utils_test.py](parl/remote/tests/utils_test.py)
- [parl/remote/utils.py](parl/remote/utils.py)
- [parl/remote/worker.py](parl/remote/worker.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the `xparl` command-line interface (CLI), which provides tools for managing PARL's distributed computing cluster. The CLI enables users to start master nodes, connect worker nodes, monitor cluster status, and shutdown clusters without writing code.

For information about programmatic cluster interaction from Python code, see [Getting Started with XPARL](#3.1). For details on the underlying architecture, see [Master-Worker Architecture](#3.3) and [Cluster Monitoring](#3.4).

**Sources:** [parl/remote/scripts.py:1-382](), [setup.py:100](), [README.md:52-99]()

---

## Command Overview

The `xparl` CLI provides four primary commands for cluster lifecycle management:

| Command | Purpose | Typical Usage |
|---------|---------|---------------|
| `xparl start` | Initialize a master node and optionally a local worker | Starting a new cluster |
| `xparl connect` | Add worker nodes to an existing cluster | Scaling up resources |
| `xparl status` | Query information about running clusters | Monitoring and debugging |
| `xparl stop` | Terminate all cluster processes | Cleanup after training |

The CLI is registered as a console script entry point during package installation, mapping the command `xparl` to `parl.remote.scripts:main`.

**Sources:** [parl/remote/scripts.py:99-378](), [setup.py:100]()

---

## xparl start: Starting a Master Node

### Command Signature

```bash
xparl start --port <port> [options]
```

### Required Arguments

- `--port`: The TCP port for the master node to bind to

### Optional Arguments

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--cpu_num` | int | all CPUs | Number of CPUs for the local worker |
| `--gpu` | str | "" | Comma-separated GPU IDs (e.g., "0,1,2") |
| `--gpu_cluster` | flag | False | Start as a GPU-only cluster |
| `--monitor_port` | str | port+100 | Port for the web dashboard |
| `--log_server_port_range` | str | "8000-9000" | Port range for log servers |
| `--debug` | flag | False | Enable debug logging |

### Behavior

The `start` command performs the following operations:

1. **Validation**: Checks if the specified ports are available
2. **Master Initialization**: Spawns a master process via `parl/remote/start.py`
3. **Worker Startup** (if resources specified): Launches a local worker with the requested CPU/GPU allocation
4. **Monitor Launch**: Starts a web dashboard via `parl/remote/monitor.py`
5. **Status Output**: Displays cluster information and access URLs

```mermaid
graph TB
    UserCommand["User executes<br/>xparl start --port 8080"]
    
    Validate["Validate port availability<br/>is_port_available()"]
    
    StartMaster["Spawn master process<br/>subprocess.Popen<br/>remote/start.py --name master"]
    
    StartWorker["Spawn worker process (if cpu/gpu)<br/>subprocess.Popen<br/>remote/start.py --name worker"]
    
    StartMonitor["Spawn monitor process<br/>subprocess.Popen<br/>remote/monitor.py"]
    
    CheckMonitor["Check monitor started<br/>ps -ef | grep monitor.py"]
    
    DisplayInfo["Display cluster info<br/>URLs and commands"]
    
    UserCommand --> Validate
    Validate -->|Port OK| StartMaster
    Validate -->|Port in use| Error["Raise Exception"]
    StartMaster --> StartWorker
    StartWorker --> StartMonitor
    StartMonitor --> CheckMonitor
    CheckMonitor --> DisplayInfo
```

**Diagram: xparl start Command Flow**

### Example Usage

```bash
# Start a CPU cluster with 8 CPUs
xparl start --port 8010 --cpu_num 8

# Start a GPU cluster with GPUs 0,1,2,3
xparl start --port 8020 --gpu_cluster --gpu 0,1,2,3

# Start master only (no local worker)
xparl start --port 8030 --cpu_num 0
```

### Output

When successful, the command displays:

```
# The Parl cluster is started at localhost:8010.
# A local worker with 8 CPUs is connected to the cluster.
# Starting the cluster monitor...
## If you want to check cluster status, please view:
    http://192.168.1.100:8110
or call:
    xparl status
## If you want to add more CPU resources, please call:
    xparl connect --address 192.168.1.100:8010
...
```

**Sources:** [parl/remote/scripts.py:104-262](), [parl/remote/scripts.py:121-213]()

---

## xparl connect: Adding Worker Nodes

### Command Signature

```bash
xparl connect --address <master_address> [options]
```

### Required Arguments

- `--address`: IP address and port of the master node (format: `ip:port`)

### Optional Arguments

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--cpu_num` | int | all CPUs | Number of CPUs to contribute |
| `--gpu` | str | "" | Comma-separated GPU IDs |
| `--log_server_port_range` | str | "8000-9000" | Port range for log server |

### Behavior

The `connect` command adds computation resources to an existing cluster:

1. **Master Verification**: Checks if the master is reachable using `is_master_started()`
2. **Worker Spawn**: Launches a worker process that connects to the master
3. **Log Server Check**: Verifies the log server started successfully

```mermaid
graph LR
    UserCommand["xparl connect<br/>--address master:8010<br/>--cpu_num 16"]
    
    CheckMaster["Verify master reachable<br/>is_master_started()"]
    
    SpawnWorker["subprocess.Popen<br/>start.py --name worker<br/>--address master:8010<br/>--cpu_num 16"]
    
    CheckLogServer["check_log_server_started()<br/>Poll HTTP endpoint"]
    
    Success["Worker connected<br/>Resources added to pool"]
    
    UserCommand --> CheckMaster
    CheckMaster -->|Reachable| SpawnWorker
    CheckMaster -->|Unreachable| Error["Raise Exception"]
    SpawnWorker --> CheckLogServer
    CheckLogServer --> Success
```

**Diagram: xparl connect Command Flow**

### Example Usage

```bash
# Add 32 CPUs from a remote machine
xparl connect --address 192.168.1.100:8010 --cpu_num 32

# Add GPUs 0,1 from a GPU machine
xparl connect --address 192.168.1.100:8020 --gpu 0,1

# Add all available CPUs (default)
xparl connect --address 192.168.1.100:8010
```

### Integration with Master

When a worker connects, it follows this sequence:

1. Worker sends `WORKER_CONNECT_TAG` to master
2. Worker initializes job pool (see [Job processes](#3.3))
3. Worker sends `WORKER_INITIALIZED_TAG` with job addresses
4. Master adds worker to `WorkerManager`
5. Heartbeat monitoring begins between master and worker

**Sources:** [parl/remote/scripts.py:263-301](), [parl/remote/worker.py:196-251]()

---

## xparl status: Querying Cluster Information

### Command Signature

```bash
xparl status
```

This command takes no arguments and automatically discovers all running clusters on the local machine.

### Behavior

The `status` command performs the following:

1. **Process Discovery**: Uses platform-specific commands to find running master processes
2. **Address Extraction**: Parses master addresses and monitor ports from process command lines
3. **Status Query**: Sends `STATUS_TAG` message to each master via ZMQ
4. **Display**: Shows cluster information including worker counts and resource availability

```mermaid
graph TB
    StatusCmd["xparl status"]
    
    FindProc["Find running processes<br/>ps -ef | grep start.py"]
    
    ParseAddr["Extract master addresses<br/>and monitor ports"]
    
    QueryMaster["Send STATUS_TAG via ZMQ<br/>to each master"]
    
    GetInfo["Receive cluster status<br/>worker/CPU/GPU counts"]
    
    Display["Display formatted output<br/>for each cluster"]
    
    StatusCmd --> FindProc
    FindProc --> ParseAddr
    ParseAddr --> QueryMaster
    QueryMaster --> GetInfo
    GetInfo --> Display
```

**Diagram: xparl status Command Flow**

### Example Output

```
# Cluster 192.168.1.100:8010 has 2 used cpus, 30 vacant cpus, 0 used_gpus, 0 vacant_gpus.
# If you want to check cluster status, please view: http://192.168.1.100:8110

# Cluster 192.168.1.100:8020 has 8 used_gpus, 8 vacant_gpus, 0 used cpus, 0 vacant cpus.
# If you want to check cluster status, please view: http://192.168.1.100:8120
```

### Implementation Details

The command uses different process search strategies based on the operating system:

- **Linux/macOS**: `ps -ef | grep remote/start.py\ --name\ worker\ --address`
- **Windows**: `wmic process where "commandline like '%remote\\start.py%'" get commandline`

The monitor port is extracted using regex patterns, and the status is retrieved by sending a ZMQ message directly to the master's client socket.

**Sources:** [parl/remote/scripts.py:311-368](), [parl/remote/master.py:126-128](), [parl/remote/cluster_monitor.py:122-146]()

---

## xparl stop: Terminating Clusters

### Command Signature

```bash
xparl stop
```

This command takes no arguments and terminates all cluster-related processes on the local machine.

### Behavior

The `stop` command aggressively kills all processes associated with XPARL's distributed execution system:

1. **Process Identification**: Finds processes with specific script names
2. **Termination**: Kills all matching processes using `kill_process()`

The following process types are terminated:

| Process Type | Script Name |
|--------------|-------------|
| Master nodes | `remote/start.py --name master` |
| Worker nodes | `remote/start.py --name worker` |
| Job processes | `remote/job.py` |
| Cluster monitors | `remote/monitor.py` |
| Log servers | `remote/log_server.py` |

```mermaid
graph LR
    StopCmd["xparl stop"]
    
    KillStart["kill_process<br/>'remote/start.py'"]
    KillJob["kill_process<br/>'remote/job.py'"]
    KillMonitor["kill_process<br/>'remote/monitor.py'"]
    KillLog["kill_process<br/>'remote/log_server.py'"]
    
    Cleanup["All cluster processes<br/>terminated"]
    
    StopCmd --> KillStart
    StopCmd --> KillJob
    StopCmd --> KillMonitor
    StopCmd --> KillLog
    
    KillStart --> Cleanup
    KillJob --> Cleanup
    KillMonitor --> Cleanup
    KillLog --> Cleanup
```

**Diagram: xparl stop Process Termination**

### Example Usage

```bash
# Stop all clusters and workers on this machine
xparl stop
```

### Implementation

The `kill_process()` utility function searches for processes by script name and terminates them. The implementation varies by platform:

- **Linux/macOS**: Uses `ps -ef | grep <script_name>` and `kill -9`
- **Windows**: Uses `wmic process` and `taskkill`

**Sources:** [parl/remote/scripts.py:303-309](), [parl/utils/__init__.py]()

---

## Process Lifecycle and Communication

The following diagram shows how the CLI commands interact with the cluster processes and what communication channels are established:

```mermaid
sequenceDiagram
    participant User
    participant xparl_start as xparl start
    participant MasterProc as Master Process
    participant WorkerProc as Worker Process
    participant MonitorProc as Monitor Process
    participant xparl_connect as xparl connect
    
    User->>xparl_start: xparl start --port 8010 --cpu_num 8
    xparl_start->>MasterProc: subprocess.Popen(start.py --name master)
    MasterProc->>MasterProc: Bind to port 8010<br/>Initialize WorkerManager
    
    xparl_start->>WorkerProc: subprocess.Popen(start.py --name worker)
    WorkerProc->>MasterProc: Connect via ZMQ<br/>Send WORKER_INITIALIZED_TAG
    MasterProc->>WorkerProc: Acknowledge, start heartbeat
    
    xparl_start->>MonitorProc: subprocess.Popen(monitor.py)
    MonitorProc->>MasterProc: Connect for status updates
    xparl_start->>User: Display cluster info and URLs
    
    Note over User,xparl_connect: Later, on another machine...
    
    User->>xparl_connect: xparl connect --address master:8010 --cpu_num 16
    xparl_connect->>xparl_connect: Check master reachable
    xparl_connect->>WorkerProc: subprocess.Popen(start.py --name worker)
    WorkerProc->>MasterProc: Connect and register resources
    MasterProc->>WorkerProc: Add to WorkerManager pool
```

**Diagram: CLI Command Execution and Process Communication**

**Sources:** [parl/remote/scripts.py:121-262](), [parl/remote/start.py]()

---

## Environment Variables and Configuration

### XPARL_PYTHON

Users can specify a custom Python executable for all `xparl` subprocesses by setting the `XPARL_PYTHON` environment variable. This is useful for specific compiler or library path configurations.

```bash
# Example: Use custom Python with specific library paths
export XPARL_PYTHON='/opt/compiler/gcc-10/lib/ld-linux-x86-64.so.2 --library-path /opt/compiler/gcc-10/lib:~/miniconda3/envs/py36/lib: ~/miniconda3/envs/py36/bin/python'
xparl start --port 8010
```

The `XPARL_PYTHON` variable is parsed into a list and used in all `subprocess.Popen()` calls throughout the CLI.

**Sources:** [parl/remote/utils.py:122-144](), [parl/remote/scripts.py:155-170]()

### DEBUG Mode

Setting the `--debug` flag or `DEBUG` environment variable enables verbose logging:

```bash
xparl start --port 8010 --debug
```

This sets `os.environ['DEBUG'] = 'True'`, which affects log output throughout the system.

**Sources:** [parl/remote/scripts.py:130-132]()

---

## Port Management

### Port Selection Strategy

The CLI implements intelligent port allocation to avoid conflicts:

1. **Master Port**: User-specified via `--port`
2. **Monitor Port**: Defaults to `master_port + 100`, falls back to `get_free_tcp_port()` if unavailable
3. **Log Server Port**: Randomly selected from `--log_server_port_range` (default: 8000-9000)

```mermaid
graph TB
    UserPort["User specifies --port 8010"]
    
    CheckMaster["Check port 8010 available<br/>is_port_available()"]
    
    DefaultMonitor["Try monitor port 8110<br/>(8010 + 100)"]
    
    CheckMonitorPort["is_port_available(8110)?"]
    
    UseDefault["Use port 8110"]
    FindFree["get_free_tcp_port()"]
    
    SelectLog["Select from range 8000-9000<br/>get_port_from_range()"]
    
    CheckConflict["Check conflicts with<br/>master and monitor"]
    
    AllPorts["All ports assigned"]
    
    UserPort --> CheckMaster
    CheckMaster -->|Available| DefaultMonitor
    CheckMaster -->|In use| Error["Raise Exception"]
    DefaultMonitor --> CheckMonitorPort
    CheckMonitorPort -->|Yes| UseDefault
    CheckMonitorPort -->|No| FindFree
    UseDefault --> SelectLog
    FindFree --> SelectLog
    SelectLog --> CheckConflict
    CheckConflict -->|OK| AllPorts
    CheckConflict -->|Conflict| SelectLog
```

**Diagram: Port Allocation Strategy**

The `parse_port_range()` function validates port range strings and `get_port_from_range()` randomly selects an available port within the range.

**Sources:** [parl/remote/scripts.py:68-77](), [parl/remote/scripts.py:150-153]()

---

## File Locations and Subprocesses

### Process Spawning

The CLI locates script files relative to its own location and spawns them using `subprocess.Popen()`:

| Process | Script Path Resolution |
|---------|----------------------|
| Master | `__file__.replace('scripts.py', 'start.py')` |
| Worker | `__file__.replace('scripts.py', 'start.py')` |
| Monitor | `__file__.replace('scripts.py', 'monitor.py')` |

All subprocesses are spawned with:
- `stdout=FNULL` (redirected to `/dev/null` or `tempfile` on Windows)
- `close_fds=True` to avoid file descriptor leaks

**Sources:** [parl/remote/scripts.py:140-195](), [parl/remote/scripts.py:288-298]()

### Cluster Data Storage

Cluster processes store data in `~/.parl_data/`:

```
~/.parl_data/
├── master/
│   └── <ip>_<port>/
│       └── logs...
├── worker/
│   └── <master_address>/
│       └── logs...
└── job/
    └── <job_id>/
        └── stdout.log
```

**Sources:** [parl/remote/master.py:73](), [parl/remote/worker.py:224-225](), [parl/remote/job.py:345-346]()

---

## Error Handling and Validation

### Pre-flight Checks

Before starting cluster components, the CLI performs several validation checks:

1. **Port Availability**: `is_port_available()` checks if TCP ports are free
2. **Master Reachability**: `is_master_started()` sends a test message via ZMQ
3. **Resource Limits**: Validates CPU/GPU counts against hardware availability
4. **Version Consistency**: Master checks that all workers have compatible PARL versions

```mermaid
graph TB
    StartRequest["xparl start/connect request"]
    
    CheckPorts["Validate port availability"]
    CheckMaster["Check master reachable<br/>(connect only)"]
    CheckResources["Validate CPU/GPU counts"]
    
    SpawnProcess["Spawn subprocess"]
    
    VersionCheck["Master: CHECK_VERSION_TAG"]
    
    CheckVersion["Compare PARL version,<br/>Python major.minor"]
    
    Success["Process running"]
    
    StartRequest --> CheckPorts
    CheckPorts -->|Pass| CheckMaster
    CheckPorts -->|Fail| PortError["Exception: Port in use"]
    CheckMaster -->|Pass| CheckResources
    CheckMaster -->|Fail| ConnError["Exception: Cannot connect"]
    CheckResources -->|Pass| SpawnProcess
    CheckResources -->|Fail| ResError["Exception: Invalid resources"]
    SpawnProcess --> VersionCheck
    VersionCheck --> CheckVersion
    CheckVersion -->|Match| Success
    CheckVersion -->|Mismatch| VerError["Exception: Version mismatch"]
```

**Diagram: CLI Validation and Error Handling**

**Sources:** [parl/remote/scripts.py:52-66](), [parl/remote/scripts.py:133-137](), [parl/remote/scripts.py:284-286](), [parl/remote/worker.py:136-155](), [parl/remote/client.py:227-245]()

---

## Integration with CI/CD

The `xparl` CLI is used extensively in PARL's continuous integration pipeline to test distributed functionality:

```bash
# From CI test scripts
xparl start --port 8837 --cpu_num 24
python ./examples/ES/train.py --train_steps 2 --actor_num 24
xparl stop

xparl start --port 8110 --cpu_num 5
python ./examples/A2C/train.py --max_sample_steps 50000
xparl stop
```

The CLI's ability to start and stop clusters programmatically enables automated testing of distributed algorithms across multiple Python versions and backends.

**Sources:** [.teamcity/build.sh:75-85](), [.teamcity/action_build.sh:78-91](), [.github/workflows/unittest.yml:1-114]()

---

# Page: Reinforcement Learning Algorithms

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/A2C/README.md](examples/A2C/README.md)
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/DQN_variant/README.md](examples/DQN_variant/README.md)
- [examples/ES/README.md](examples/ES/README.md)
- [examples/IMPALA/README.md](examples/IMPALA/README.md)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/PPO/README.md](examples/PPO/README.md)
- [examples/QuickStart/README.md](examples/QuickStart/README.md)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/TD3/README.md](examples/TD3/README.md)
- [examples/TD3/train.py](examples/TD3/train.py)
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)

</details>



This page provides an overview of the various reinforcement learning (RL) algorithms implemented in PARL, their classifications, use cases, and implementation details. For information about the core architecture of PARL, see [Core Architecture](#2), and for details on distributed computing capabilities, refer to [Distributed Computing with XPARL](#3).

## Algorithm Overview

PARL implements a wide range of state-of-the-art reinforcement learning algorithms, supporting various types of environments with both discrete and continuous action spaces. These algorithms leverage the Model-Algorithm-Agent pattern of PARL (described in [Core Architecture](#2)) to provide a consistent interface while accommodating different learning approaches.

```mermaid
flowchart TD
    subgraph "PARL Reinforcement Learning Algorithms"
        RL["Reinforcement Learning Algorithms"]
        
        RL --> ValueBased["Value-Based Methods"]
        RL --> PolicyBased["Policy-Based Methods"]
        RL --> ActorCritic["Actor-Critic Methods"]
        RL --> Evolution["Evolutionary Methods"]
        RL --> MultiAgent["Multi-Agent Methods"]
        RL --> Distributed["Distributed Methods"]

        ValueBased --> DQN["DQN"]
        
        PolicyBased --> PG["Policy Gradient"]
        
        ActorCritic --> A2C["A2C"]
        ActorCritic --> DDPG["DDPG"]
        ActorCritic --> PPO["PPO"]
        ActorCritic --> TD3["TD3"]
        ActorCritic --> SAC["SAC"]
        ActorCritic --> OAC["OAC"]
        
        Evolution --> ES["Evolution Strategies"]
        
        MultiAgent --> MADDPG["MADDPG"]
        
        Distributed --> IMPALA["IMPALA"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: 
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/A2C/README.md](examples/A2C/README.md)
- [examples/PPO/README.md](examples/PPO/README.md)
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/TD3/README.md](examples/TD3/README.md)
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/OAC/README.md](examples/OAC/README.md)
- [examples/ES/README.md](examples/ES/README.md)
- [examples/MADDPG/README.md](examples/MADDPG/README.md)
- [examples/IMPALA/README.md](examples/IMPALA/README.md)

## Algorithm Selection Guide

Choosing the right algorithm depends on the problem characteristics, particularly action space type and learning requirements.

| Algorithm | Action Space | Key Characteristics | Best Used For |
|-----------|--------------|---------------------|--------------|
| DQN | Discrete | Value-based, Off-policy | Simple environments with discrete actions |
| A2C | Discrete/Continuous | Actor-critic, On-policy | Environments requiring exploration balance |
| PPO | Discrete/Continuous | Actor-critic, On-policy | Stable learning, better sample efficiency than A2C |
| DDPG | Continuous | Actor-critic, Off-policy | Continuous control problems |
| TD3 | Continuous | Actor-critic, Off-policy | Handles overestimation bias better than DDPG |
| SAC | Continuous | Actor-critic, Off-policy | Problems requiring exploration, high-dimensional spaces |
| OAC | Continuous | Actor-critic, Off-policy | Improves SAC with optimistic exploration |
| ES | Continuous | Blackbox optimization | Problems where gradient computation is difficult |
| MADDPG | Discrete/Continuous | Multi-agent, Actor-critic | Cooperative/competitive multi-agent scenarios |
| IMPALA | Discrete/Continuous | Distributed, Actor-critic | Large-scale distributed training |

Sources:
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/A2C/README.md](examples/A2C/README.md)
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/TD3/README.md](examples/TD3/README.md)
- [examples/OAC/README.md](examples/OAC/README.md)
- [examples/ES/README.md](examples/ES/README.md)
- [examples/MADDPG/README.md](examples/MADDPG/README.md)
- [examples/IMPALA/README.md](examples/IMPALA/README.md)

## Action Space and Algorithm Mapping

```mermaid
flowchart TD
    subgraph "Action Space Type"
        Discrete["Discrete Action Space<br>(e.g., Atari, CartPole)"]
        Continuous["Continuous Action Space<br>(e.g., MuJoCo)"]
    end
    
    subgraph "Algorithm Selection"
        DQN["DQN<br>parl.algorithms.DQN"]
        PG["Policy Gradient<br>parl.algorithms.PolicyGradient"]
        A2C["A2C<br>parl.algorithms.A2C"]
        PPO["PPO<br>parl.algorithms.PPO"]
        DDPG["DDPG<br>parl.algorithms.DDPG"]
        TD3["TD3<br>parl.algorithms.TD3"]
        SAC["SAC<br>parl.algorithms.SAC"]
        OAC["OAC<br>parl.algorithms.OAC"]
        ES["ES<br>parl.algorithms.ES"]
        MADDPG["MADDPG<br>parl.algorithms.MADDPG"]
        IMPALA["IMPALA<br>parl.algorithms.IMPALA"]
    end
    
    Discrete --> DQN
    Discrete --> PG
    Discrete --> A2C
    Discrete --> PPO
    Discrete --> IMPALA
    Discrete -.-> MADDPG
    
    Continuous --> DDPG
    Continuous --> TD3
    Continuous --> SAC
    Continuous --> OAC
    Continuous --> ES
    Continuous --> PPO
    Continuous -.-> MADDPG
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/TD3/README.md](examples/TD3/README.md)
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/OAC/README.md](examples/OAC/README.md) 
- [examples/ES/README.md](examples/ES/README.md)
- [examples/MADDPG/README.md](examples/MADDPG/README.md)

## Value-Based Methods

### DQN (Deep Q-Network)

DQN is a value-based algorithm that learns a Q-function to estimate the expected return of taking an action in a given state. It uses a neural network as a function approximator and introduces experience replay and target networks to stabilize learning.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.DQN`
- **Action Space**: Discrete
- **Policy Type**: Value-based, Off-policy
- **Key hyperparameters**: 
  - Learning rate
  - Discount factor (gamma)
  - Replay memory size
  - Exploration rate (epsilon)

#### Usage Example:

```python
# Initialize the DQN algorithm
model = CartpoleModel(obs_dim=obs_dim, act_dim=act_dim)
algorithm = DQN(model, gamma=GAMMA, lr=LEARNING_RATE)
agent = CartpoleAgent(algorithm, act_dim=act_dim, e_greed=0.1)
```

DQN has several variants available in PARL, including Double DQN and Dueling DQN, which can be found in the examples/DQN_variant directory.

Sources:
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/DQN/train.py](examples/DQN/train.py)

## Policy-Based Methods

### Policy Gradient

Policy Gradient methods directly optimize the policy by performing gradient ascent on the expected return. The simplest form is implemented in the QuickStart example of PARL.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.PolicyGradient`
- **Action Space**: Typically discrete, but can be adapted for continuous
- **Policy Type**: Policy-based, On-policy
- **Key hyperparameters**: 
  - Learning rate

#### Usage Example:

```python
# Initialize the Policy Gradient algorithm
model = CartpoleModel(obs_dim=obs_dim, act_dim=act_dim)
algorithm = parl.algorithms.PolicyGradient(model, lr=LEARNING_RATE)
agent = CartpoleAgent(algorithm)
```

Sources:
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/QuickStart/README.md](examples/QuickStart/README.md)

## Actor-Critic Methods

Actor-Critic methods combine policy-based and value-based approaches using both an actor (policy) and a critic (value function).

### A2C (Advantage Actor-Critic)

A2C is an on-policy actor-critic algorithm that uses multiple workers to collect experience in parallel.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.A2C`
- **Action Space**: Discrete (common in Atari environments)
- **Policy Type**: Actor-critic, On-policy
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)

#### Usage Example:

```python
# A2C is typically used with distributed training
# First start xparl cluster
# xparl start --port 8110 --cpu_num 5

# Then initialize the A2C algorithm in your training script
python train.py  # Using the A2C implementation in examples/A2C
```

Sources:
- [examples/A2C/README.md](examples/A2C/README.md)

### DDPG (Deep Deterministic Policy Gradient)

DDPG is an off-policy actor-critic algorithm for continuous action spaces, combining insights from DPG (Deterministic Policy Gradient) and DQN.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.DDPG`
- **Action Space**: Continuous
- **Policy Type**: Actor-critic, Off-policy
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)
  - Soft update coefficient (tau)
  - Exploration noise

#### Usage Example:

```python
# Initialize the DDPG algorithm
model = MujocoModel(obs_dim, action_dim)
algorithm = DDPG(
    model, gamma=GAMMA, tau=TAU, actor_lr=ACTOR_LR, critic_lr=CRITIC_LR)
agent = MujocoAgent(algorithm, action_dim, expl_noise=EXPL_NOISE)
```

Sources:
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)

### PPO (Proximal Policy Optimization)

PPO is an on-policy actor-critic algorithm that constrains policy updates to improve stability while maintaining good sample efficiency.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.PPO`
- **Action Space**: Both discrete and continuous
- **Policy Type**: Actor-critic, On-policy
- **Key hyperparameters**: 
  - Learning rate
  - Discount factor (gamma)
  - GAE parameter (lambda)
  - Clipping parameter (epsilon)

#### Usage Example:

```python
# For discrete action spaces (e.g., Atari)
python train.py

# For continuous action spaces (e.g., MuJoCo)
python train.py --env 'HalfCheetah-v4' --continuous_action
```

PPO can be accelerated using distributed training with XPARL:

```bash
# Start a local cluster
xparl start --port 8010 --cpu_num 8

# Train with multiple environments in parallel
python train.py --env 'HalfCheetah-v4' --continuous_action --env_num 5 --xparl_addr 'localhost:8010'
```

Sources:
- [examples/PPO/README.md](examples/PPO/README.md)
- [benchmark/torch/ppo/README.md](benchmark/torch/ppo/README.md)

### TD3 (Twin Delayed DDPG)

TD3 is an improvement over DDPG that addresses function approximation errors by using twin critics, delayed policy updates, and target policy smoothing.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.TD3`
- **Action Space**: Continuous
- **Policy Type**: Actor-critic, Off-policy
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)
  - Soft update coefficient (tau)
  - Policy update frequency

#### Usage Example:

```python
# Initialize the TD3 algorithm
model = MujocoModel(obs_dim, action_dim)
algorithm = TD3(
    model,
    gamma=GAMMA,
    tau=TAU,
    actor_lr=ACTOR_LR,
    critic_lr=CRITIC_LR,
    policy_freq=args.policy_freq)
agent = MujocoAgent(algorithm, act_dim=action_dim, expl_noise=EXPL_NOISE)
```

Sources:
- [examples/TD3/README.md](examples/TD3/README.md)
- [examples/TD3/train.py](examples/TD3/train.py)

### SAC (Soft Actor-Critic)

SAC is an off-policy actor-critic algorithm that maximizes both the expected return and entropy, encouraging exploration while learning a policy.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.SAC`
- **Action Space**: Continuous
- **Policy Type**: Actor-critic, Off-policy
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)
  - Soft update coefficient (tau)
  - Temperature parameter (alpha)

#### Usage Example:

```python
# Initialize the SAC algorithm
model = MujocoModel(obs_dim, action_dim)
algorithm = SAC(
    model,
    gamma=GAMMA,
    tau=TAU,
    alpha=args.alpha,
    actor_lr=ACTOR_LR,
    critic_lr=CRITIC_LR)
agent = MujocoAgent(algorithm)
```

Sources:
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/SAC/train.py](examples/SAC/train.py)

### OAC (Optimistic Actor-Critic)

OAC is an improvement over SAC that adds optimistic exploration to encourage better exploration of the state space.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.OAC`
- **Action Space**: Continuous
- **Policy Type**: Actor-critic, Off-policy
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)
  - Soft update coefficient (tau)
  - Temperature parameter (alpha)
  - Beta parameter (controls importance of sigma_Q)
  - Delta parameter (controls changes in exploration's mean)

#### Usage Example:

```python
# Initialize the OAC algorithm
model = MujocoModel(obs_dim, action_dim)
algorithm = OAC(
    model,
    gamma=GAMMA,
    tau=TAU,
    alpha=args.alpha,
    beta=args.beta,
    delta=args.delta,
    actor_lr=ACTOR_LR,
    critic_lr=CRITIC_LR)
agent = MujocoAgent(algorithm)
```

Sources:
- [examples/OAC/README.md](examples/OAC/README.md)
- [examples/OAC/train.py](examples/OAC/train.py)

## Evolutionary Methods

### ES (Evolution Strategies)

ES is a blackbox optimization algorithm that uses parameter-space exploration instead of action-space exploration, making it particularly effective for certain types of problems.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.ES`
- **Action Space**: Continuous
- **Policy Type**: Population-based, Derivative-free
- **Key hyperparameters**: 
  - Learning rate
  - Noise standard deviation
  - Population size

#### Usage Example:

```bash
# First start a cluster with multiple CPUs
xparl start --port 8837 --cpu_num 24

# Then start training
python train.py
```

Sources:
- [examples/ES/README.md](examples/ES/README.md)

## Multi-Agent Methods

### MADDPG (Multi-Agent Deep Deterministic Policy Gradient)

MADDPG extends DDPG to multi-agent settings, where each agent has its own actor and critic. The critic for each agent takes as input the actions and observations of all agents to handle the non-stationarity of the environment.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.MADDPG`
- **Action Space**: Discrete or continuous
- **Policy Type**: Actor-critic, Off-policy, Multi-agent
- **Key hyperparameters**: 
  - Actor learning rate
  - Critic learning rate
  - Discount factor (gamma)
  - Soft update coefficient (tau)

#### MADDPG Implementation Structure

```mermaid
flowchart TD
    subgraph "MADDPG Algorithm Structure"
        MAenv["MAenv<br>Multi-Agent Environment"]
        
        subgraph "Agent 1"
            Model1["MAModel<br>Actor-Critic Networks"]
            Alg1["MADDPG<br>Learning Algorithm"]
            Agent1["MAAgent<br>Interface with Environment"]
        end
        
        subgraph "Agent 2"
            Model2["MAModel<br>Actor-Critic Networks"]
            Alg2["MADDPG<br>Learning Algorithm"]
            Agent2["MAAgent<br>Interface with Environment"]
        end
        
        subgraph "Agent N"
            ModelN["MAModel<br>Actor-Critic Networks"]
            AlgN["MADDPG<br>Learning Algorithm"]
            AgentN["MAAgent<br>Interface with Environment"]
        end
        
        MAenv <--> Agent1
        MAenv <--> Agent2
        MAenv <--> AgentN
        
        Model1 --> Alg1 --> Agent1
        Model2 --> Alg2 --> Agent2
        ModelN --> AlgN --> AgentN
        
        Agent1 -.-> Alg2
        Agent1 -.-> AlgN
        Agent2 -.-> Alg1
        Agent2 -.-> AlgN
        AgentN -.-> Alg1
        AgentN -.-> Alg2
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

#### Usage Example:

```python
# Initialize the MADDPG algorithm and agents
critic_in_dim = sum(env.obs_shape_n) + sum(env.act_shape_n)
agents = []
for i in range(env.n):
    model = MAModel(env.obs_shape_n[i], env.act_shape_n[i], critic_in_dim,
                    args.continuous_actions)
    algorithm = MADDPG(
        model,
        agent_index=i,
        act_space=env.action_space,
        gamma=GAMMA,
        tau=TAU,
        critic_lr=CRITIC_LR,
        actor_lr=ACTOR_LR)
    agent = MAAgent(
        algorithm,
        agent_index=i,
        obs_dim_n=env.obs_shape_n,
        act_dim_n=env.act_shape_n,
        batch_size=BATCH_SIZE)
    agents.append(agent)
```

Sources:
- [examples/MADDPG/README.md](examples/MADDPG/README.md)
- [examples/MADDPG/train.py](examples/MADDPG/train.py)
- [examples/MADDPG/simple_agent.py](examples/MADDPG/simple_agent.py)
- [examples/MADDPG/simple_model.py](examples/MADDPG/simple_model.py)
- [parl/algorithms/paddle/maddpg.py](parl/algorithms/paddle/maddpg.py)
- [parl/algorithms/torch/maddpg.py](parl/algorithms/torch/maddpg.py)
- [benchmark/torch/maddpg/README.md](benchmark/torch/maddpg/README.md)

## Distributed Methods

### IMPALA (Importance Weighted Actor-Learner Architecture)

IMPALA is a distributed actor-critic algorithm that can scale to thousands of machines. It uses a central learner and multiple actors, with importance sampling to correct for the off-policy nature of the collected data.

#### Implementation Details:

- **Algorithm class**: `parl.algorithms.IMPALA`
- **Action Space**: Typically discrete, but can be adapted for continuous
- **Policy Type**: Actor-critic, Off-policy, Distributed
- **Key hyperparameters**: 
  - Learning rate
  - Discount factor (gamma)
  - Rollout length
  - Batch size

#### Usage Example:

```bash
# First start a cluster with multiple CPUs
xparl start --port 8010 --cpu_num 32

# Then start distributed training
python train.py
```

Sources:
- [examples/IMPALA/README.md](examples/IMPALA/README.md)

## Policy Distribution Implementation

PARL provides policy distribution implementations for both discrete and continuous action spaces, which are used by the various algorithms. These distribution classes handle sampling actions, computing log probabilities, entropies, and KL-divergences.

### Discrete Action Distributions

- `CategoricalDistribution`: Basic categorical distribution for discrete actions
- `SoftCategoricalDistribution`: Categorical distribution with noise for exploration
- `SoftMultiCategoricalDistribution`: For multiple discrete action dimensions

### Continuous Action Distributions

- `DiagGaussianDistribution`: Diagonal Gaussian distribution for continuous actions

Sources:
- [parl/core/paddle/policy_distribution.py](parl/core/paddle/policy_distribution.py)
- [parl/core/torch/policy_distribution.py](parl/core/torch/policy_distribution.py)

## Typical Training Loop Flow

The following diagram shows the typical flow of a training loop when using PARL's reinforcement learning algorithms:

```mermaid
flowchart TD
    subgraph "Initialization"
        CreateEnv["Create Environment"]
        CreateModel["Create Model"]
        CreateAlg["Initialize Algorithm"]
        CreateAgent["Create Agent"]
        CreateMemory["Create Replay Memory"]
    end
    
    subgraph "Training Loop"
        ResetEnv["Reset Environment"]
        CollectExp["Collect Experience<br>(agent.sample())"]
        StoreExp["Store Experience<br>(replay_memory.append())"]
        SampleBatch["Sample Batch<br>(replay_memory.sample_batch())"]
        Learn["Learn from Batch<br>(agent.learn())"]
        Evaluate["Evaluate Agent<br>(agent.predict())"]
    end
    
    CreateEnv --> CreateModel --> CreateAlg --> CreateAgent --> CreateMemory
    CreateMemory --> ResetEnv
    
    ResetEnv --> CollectExp
    CollectExp --> StoreExp
    StoreExp --> SampleBatch
    SampleBatch --> Learn
    Learn --> CollectExp
    
    Learn -.-> Evaluate
    Evaluate -.-> ResetEnv
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/TD3/train.py](examples/TD3/train.py)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/MADDPG/train.py](examples/MADDPG/train.py)

## Backend Support

PARL algorithms support multiple deep learning frameworks as backends, with implementations available for both PaddlePaddle and PyTorch. The appropriate backend is automatically selected based on the `PARL_BACKEND` environment variable or the available frameworks.

Sources:
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)

---

# Page: Single-Agent Algorithms

# Single-Agent Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/A2C/README.md](examples/A2C/README.md)
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/DQN_variant/README.md](examples/DQN_variant/README.md)
- [examples/ES/README.md](examples/ES/README.md)
- [examples/IMPALA/README.md](examples/IMPALA/README.md)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/PPO/README.md](examples/PPO/README.md)
- [examples/QuickStart/README.md](examples/QuickStart/README.md)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/TD3/README.md](examples/TD3/README.md)
- [examples/TD3/train.py](examples/TD3/train.py)
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)

</details>



This document describes the single-agent reinforcement learning (RL) algorithms implemented in PARL. It covers the built-in algorithms, their code structure, usage patterns, hyperparameters, and performance benchmarks. The focus is on algorithms for environments with a single agent interacting with its environment, such as DQN, PPO, SAC, TD3, and DDPG.

For information about multi-agent algorithms (e.g., MADDPG), see [Multi-Agent Algorithms](#4.2). For distributed RL algorithms (e.g., IMPALA, A2C, ES), see [Distributed Algorithm Implementations](#4.3).

---

## Purpose and Scope

This page documents:

- The set of single-agent RL algorithms available in PARL.
- The code structure and main entry points for each algorithm.
- How to use these algorithms in practice, including example training scripts.
- Key hyperparameters and their typical values.
- Performance benchmarks as reported in the official examples.

This page does **not** cover multi-agent or distributed RL algorithms, nor does it explain the core abstractions of Model, Algorithm, and Agent (see [Model, Algorithm, and Agent Abstractions](#2.1) for those details).

---

## Overview of Supported Single-Agent Algorithms

PARL provides implementations of the following single-agent RL algorithms:

| Algorithm | Type                | Discrete/Continuous | Example Environments      | Key Features                        |
|-----------|---------------------|---------------------|--------------------------|-------------------------------------|
| DQN       | Value-based         | Discrete            | CartPole, Atari          | Experience replay, target network   |
| PPO       | Policy gradient     | Both                | Mujoco, Atari            | Clipped surrogate objective         |
| SAC       | Actor-critic        | Continuous          | Mujoco                   | Entropy regularization, off-policy  |
| TD3       | Actor-critic        | Continuous          | Mujoco                   | Double Q, delayed policy update     |
| DDPG      | Actor-critic        | Continuous          | Mujoco                   | Deterministic policy, off-policy    |

Sources:  
[examples/DQN/README.md:1-32](), [examples/PPO/README.md:1-70](), [examples/SAC/README.md:1-32](), [examples/TD3/README.md:1-35](), [examples/DDPG/README.md:1-29]()

---

## Code Structure and Entry Points

Single-agent algorithms in PARL are organized as follows:

- **Algorithm Implementations:** Located in `parl/algorithms/paddle/`, `parl/algorithms/torch/`, and imported via `parl.algorithms`.
- **Example Training Scripts:** Located in `examples/{ALGO}/train.py` for each algorithm.
- **Model and Agent Definitions:** Each example provides a `*_model.py` and `*_agent.py` file, implementing the neural network and agent logic.

### Diagram: Code Structure for Single-Agent Algorithms

```mermaid
flowchart TD
    subgraph "examples/DQN"
        DQNtrain["train.py"]
        DQNmodel["cartpole_model.py"]
        DQNagent["cartpole_agent.py"]
    end
    subgraph "parl/algorithms"
        DQNimpl["DQN (paddle/torch)"]
        PPOimpl["PPO (paddle/torch)"]
        SACimpl["SAC (paddle/torch)"]
        TD3impl["TD3 (paddle/torch)"]
        DDPGimpl["DDPG (paddle/torch)"]
    end
    DQNtrain --> DQNmodel
    DQNtrain --> DQNagent
    DQNtrain --> DQNimpl
    DQNtrain -.->|"ReplayMemory"| ReplayMemory["parl/utils/replay_memory.py"]
    DQNagent --> DQNimpl
    DQNagent --> DQNmodel
    DQNmodel -->|"inherits"| ModelBase["parl.Model"]
    DQNagent -->|"inherits"| AgentBase["parl.Agent"]
```
Sources:  
[examples/DQN/train.py:15-142](), [parl/algorithms/__init__.py:17-40]()

---

## Algorithm Usage Patterns

All single-agent algorithms in PARL follow a similar usage pattern:

1. **Define the Model:** Subclass `parl.Model` to specify the neural network.
2. **Instantiate the Algorithm:** Use the built-in algorithm class (e.g., `DQN`, `PPO`, `SAC`, `TD3`, `DDPG`) with the model and hyperparameters.
3. **Create the Agent:** Subclass `parl.Agent` to wrap the algorithm and handle environment interaction.
4. **Training Loop:** Use a training script to interact with the environment, collect experience, and update the agent.

### Example: DQN Training Loop

The following pseudocode summarizes the DQN training process as implemented in [examples/DQN/train.py:34-142]():

```text
Initialize environment, model, algorithm, agent, and replay memory.
Warm up replay memory with random actions.
For each episode:
    For each step:
        - Select action using agent.sample(obs)
        - Step environment, store transition in replay memory
        - If enough samples, sample batch and call agent.learn(...)
    Periodically evaluate agent performance.
Save trained model.
```

Sources:  
[examples/DQN/train.py:34-142]()

---

## Key Hyperparameters

The following table summarizes important hyperparameters for each algorithm, as used in the official examples:

| Algorithm | Learning Rate | Batch Size | Gamma | Replay Memory Size | Exploration | Other Notable Params |
|-----------|--------------|------------|-------|-------------------|-------------|---------------------|
| DQN       | 0.0005       | 64         | 0.99  | 200,000           | ε-greedy    | LEARN_FREQ=5        |
| PPO       | 3e-4         | 64         | 0.99  | N/A               | N/A         | clip_param=0.2      |
| SAC       | 3e-4         | 256        | 0.99  | 1,000,000         | Gaussian    | alpha=0.2           |
| TD3       | 3e-4         | 256        | 0.99  | 1,000,000         | Gaussian    | policy_freq=2       |
| DDPG      | 1e-3         | 100        | 0.99  | 1,000,000         | Gaussian    | tau=0.005           |

Sources:  
[examples/DQN/train.py:26-31](), [examples/PPO/README.md:23-45](), [examples/SAC/train.py:27-32](), [examples/TD3/train.py:27-32](), [examples/DDPG/train.py:27-32]()

---

## Example Training Scripts

Each algorithm is accompanied by an example training script. These scripts demonstrate:

- Environment setup (e.g., Gym, Mujoco, Atari)
- Model and agent instantiation
- Training and evaluation loops
- Logging and checkpointing

### Diagram: Training Script Flow for DQN

```mermaid
sequenceDiagram
    participant "train.py" as TrainScript
    participant "CartpoleAgent" as Agent
    participant "DQN" as Algorithm
    participant "CartpoleModel" as Model
    participant "ReplayMemory" as ReplayMemory
    participant "gym.Env" as Env

    TrainScript->>Model: Instantiate CartpoleModel
    TrainScript->>Algorithm: Instantiate DQN(model, gamma, lr)
    TrainScript->>Agent: Instantiate CartpoleAgent(alg, act_dim, e_greed, ...)
    TrainScript->>ReplayMemory: Create buffer
    loop Training
        Agent->>Env: sample(obs)
        Env-->>Agent: next_obs, reward, done
        Agent->>ReplayMemory: append(obs, action, reward, next_obs, done)
        Agent->>Algorithm: learn(batch_obs, batch_action, ...)
    end
    TrainScript->>Agent: save(path)
```
Sources:  
[examples/DQN/train.py:34-142]()

---

## Performance Benchmarks

PARL provides benchmark results for each algorithm on standard environments. The following summarizes reported results:

| Algorithm | Environment         | Reported Performance (Reward) | Notes                        |
|-----------|--------------------|-------------------------------|------------------------------|
| DQN       | CartPole-v0        | ~200                          | Solves CartPole in seconds   |
| PPO       | Mujoco/Atari       | Comparable to paper           | See [PPO README](examples/PPO/README.md) |
| SAC       | Mujoco             | Comparable to paper           | See [SAC README](examples/SAC/README.md) |
| TD3       | Mujoco             | Comparable to paper           | See [TD3 README](examples/TD3/README.md) |
| DDPG      | Mujoco             | Comparable to paper           | See [DDPG README](examples/DDPG/README.md) |

For detailed plots and environment-specific results, refer to the respective `README.md` files in each example directory.

Sources:  
[examples/DQN/README.md:6-13](), [examples/PPO/README.md:9-21](), [examples/SAC/README.md:9-14](), [examples/TD3/README.md:15-18](), [examples/DDPG/README.md:9-13]()

---

## Mapping Algorithms to Code Entities

The following diagram maps algorithm names to their main code entry points in the repository.

### Diagram: Algorithm Name to Code Entity Mapping

```mermaid
graph TD
    "DQN" -->|"parl.algorithms.DQN"| "parl/algorithms/paddle/dqn.py"
    "PPO" -->|"parl.algorithms.PPO"| "parl/algorithms/paddle/ppo.py"
    "SAC" -->|"parl.algorithms.SAC"| "parl/algorithms/paddle/sac.py"
    "TD3" -->|"parl.algorithms.TD3"| "parl/algorithms/paddle/td3.py"
    "DDPG" -->|"parl.algorithms.DDPG"| "parl/algorithms/paddle/ddpg.py"
    "examples/DQN/train.py" -->|"uses"| "parl.algorithms.DQN"
    "examples/PPO/train.py" -->|"uses"| "parl.algorithms.PPO"
    "examples/SAC/train.py" -->|"uses"| "parl.algorithms.SAC"
    "examples/TD3/train.py" -->|"uses"| "parl.algorithms.TD3"
    "examples/DDPG/train.py" -->|"uses"| "parl.algorithms.DDPG"
```
Sources:  
[parl/algorithms/__init__.py:17-40](), [examples/DQN/train.py:24-97](), [examples/PPO/README.md:22-45](), [examples/SAC/train.py:22-107](), [examples/TD3/train.py:22-108](), [examples/DDPG/train.py:22-103]()

---

## Additional Notes

- All algorithms are backend-agnostic and can be used with either PaddlePaddle or PyTorch, depending on the `PARL_BACKEND` environment variable. See [Backend Framework Support](#2.2) for details.
- Replay memory (`parl.utils.ReplayMemory`) is used for off-policy algorithms (DQN, DDPG, TD3, SAC).
- Logging and experiment tracking are handled via `parl.utils.logger` and `parl.utils.summary`. See [Logging and Visualization](#6.1).

---

## References

- [DQN Example](examples/DQN/README.md)
- [PPO Example](examples/PPO/README.md)
- [SAC Example](examples/SAC/README.md)
- [TD3 Example](examples/TD3/README.md)
- [DDPG Example](examples/DDPG/README.md)

---

**Sources:**  
[examples/DQN/README.md](), [examples/DQN/train.py](), [examples/PPO/README.md](), [examples/SAC/README.md](), [examples/SAC/train.py](), [examples/TD3/README.md](), [examples/TD3/train.py](), [examples/DDPG/README.md](), [examples/DDPG/train.py](), [parl/algorithms/__init__.py]()

---

# Page: Multi-Agent Algorithms

# Multi-Agent Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [benchmark/torch/maddpg/README.md](benchmark/torch/maddpg/README.md)
- [benchmark/torch/maddpg/simple_agent.py](benchmark/torch/maddpg/simple_agent.py)
- [benchmark/torch/maddpg/simple_model.py](benchmark/torch/maddpg/simple_model.py)
- [benchmark/torch/maddpg/train.py](benchmark/torch/maddpg/train.py)
- [examples/MADDPG/README.md](examples/MADDPG/README.md)
- [examples/MADDPG/simple_agent.py](examples/MADDPG/simple_agent.py)
- [examples/MADDPG/simple_model.py](examples/MADDPG/simple_model.py)
- [examples/MADDPG/train.py](examples/MADDPG/train.py)
- [parl/algorithms/paddle/maddpg.py](parl/algorithms/paddle/maddpg.py)
- [parl/algorithms/torch/maddpg.py](parl/algorithms/torch/maddpg.py)
- [parl/env/multiagent_env.py](parl/env/multiagent_env.py)
- [parl/env/multiagent_simple_env.py](parl/env/multiagent_simple_env.py)

</details>



This page documents the multi-agent reinforcement learning (MARL) algorithms implemented in PARL, with a focus on the MADDPG (Multi-Agent Deep Deterministic Policy Gradient) algorithm. It covers the algorithmic structure, code-level architecture, and practical usage within the PARL framework. For single-agent algorithms, see page 4.1. For distributed algorithm implementations, see page 4.3.

## Overview and Scope

Multi-agent reinforcement learning (MARL) extends standard RL to settings with multiple agents interacting in a shared environment. This introduces challenges such as:

- Non-stationarity: Each agent's policy changes the environment for others.
- Coordination: Agents may need to cooperate or compete.
- Credit assignment: Determining each agent's contribution to outcomes.
- Partial observability: Agents may have limited information.

PARL provides a modular implementation of multi-agent algorithms, primarily through MADDPG, supporting both cooperative and competitive scenarios.

Sources: [parl/algorithms/paddle/maddpg.py:25-66](), [parl/algorithms/torch/maddpg.py:25-68]()

## MADDPG Algorithm: Centralized Training, Decentralized Execution

MADDPG (Multi-Agent Deep Deterministic Policy Gradient) is an actor-critic algorithm for multi-agent environments. It extends DDPG to the multi-agent case by using centralized critics (with access to all agents' observations and actions) during training, while actors operate using only local observations during execution.

### Key Principles

- **Centralized Training**: Each agent's critic network receives the observations and actions of all agents.
- **Decentralized Execution**: Each agent's actor network uses only its own observation to select actions.
- **Policy Gradient Updates**: Actor networks are updated using gradients from their respective critics.
- **Experience Replay**: Each agent maintains a replay buffer for stable learning.
- **Support for Mixed Scenarios**: Handles cooperative, competitive, and mixed environments.

### MADDPG System and Code Entity Mapping

**Diagram: MADDPG System Architecture and Code Entities**

```mermaid
flowchart TD
    subgraph "examples/MADDPG/train.py"
        TrainLoop["main()"] --> AgentsInit["MAAgent (per agent)"]
        AgentsInit --> AlgInit["MADDPG (per agent)"]
        AlgInit --> ModelInit["MAModel (per agent)"]
    end

    subgraph "parl/algorithms/paddle/maddpg.py"
        MADDPGClass["MADDPG"]
        MADDPGClass --> Critic["Critic Network"]
        MADDPGClass --> Actor["Actor Network"]
    end

    subgraph "parl/env/multiagent_env.py"
        MAenv["MAenv"]
    end

    subgraph "Environment"
        MAenv --> EnvStep["step()"]
        EnvStep --> AgentsInit
    end

    MADDPGClass -.->|used by| AlgInit
    ModelInit -.->|used by| MADDPGClass
```

Sources: [parl/algorithms/paddle/maddpg.py:25-196](), [examples/MADDPG/train.py:95-124](), [examples/MADDPG/simple_model.py:21-111](), [examples/MADDPG/simple_agent.py:21-126](), [parl/env/multiagent_env.py:35-144]()

## MADDPG Implementation Structure

PARL implements MADDPG as a subclass of `parl.Algorithm`, supporting both PaddlePaddle and PyTorch backends with consistent APIs.

### Core Classes and Relationships

**Diagram: MADDPG Class Relationships and Code Entities**

```mermaid
classDiagram
    class "parl.algorithms.paddle.maddpg.MADDPG" {
        +model
        +target_model
        +agent_index
        +act_space
        +gamma
        +tau
        +continuous_actions
        +predict(obs)
        +sample(obs, use_target_model)
        +Q(obs_n, act_n, use_target_model)
        +learn(obs_n, act_n, target_q)
        +_actor_learn(obs_n, act_n)
        +_critic_learn(obs_n, act_n, target_q)
        +sync_target(decay)
    }

    class "examples/MADDPG/simple_model.MAModel" {
        +actor_model
        +critic_model
        +policy(obs)
        +value(obs, act)
        +get_actor_params()
        +get_critic_params()
    }

    class "examples/MADDPG/simple_agent.MAAgent" {
        +algorithm
        +agent_index
        +obs_dim_n
        +act_dim_n
        +batch_size
        +rpm
        +predict(obs)
        +sample(obs, use_target_model)
        +learn(agents)
        +add_experience(obs, act, reward, next_obs, terminal)
    }

    "MAAgent" --> "MADDPG" : uses
    "MADDPG" --> "MAModel" : updates
```

Sources: [parl/algorithms/paddle/maddpg.py:25-196](), [examples/MADDPG/simple_model.py:21-111](), [examples/MADDPG/simple_agent.py:21-126]()

### MADDPG Algorithm Class: Key Methods

The `MADDPG` class implements the following core methods:

| Method | Description |
|--------|-------------|
| `__init__` | Initializes actor/critic networks, target networks, optimizers, and hyperparameters |
| `predict(obs)` | Returns deterministic action for evaluation |
| `sample(obs, use_target_model)` | Samples action with exploration noise (for training) |
| `Q(obs_n, act_n, use_target_model)` | Computes Q-value for given observations and actions |
| `learn(obs_n, act_n, target_q)` | Updates actor and critic networks using a batch of experience |
| `_actor_learn(obs_n, act_n)` | Updates actor network via policy gradient |
| `_critic_learn(obs_n, act_n, target_q)` | Updates critic network via TD error minimization |
| `sync_target(decay)` | Softly updates target networks for stability |

These methods are implemented in both PaddlePaddle and PyTorch backends with nearly identical logic.

Sources: [parl/algorithms/paddle/maddpg.py:31-195](), [parl/algorithms/torch/maddpg.py:31-195]()

### Model Architecture: Actor and Critic

The MADDPG model architecture consists of:

- **Actor Model**: Maps an agent's observation to an action (mean and optionally standard deviation for continuous actions).
- **Critic Model**: Receives all agents' observations and actions, and outputs a Q-value for the agent.

**Diagram: MAModel, ActorModel, and CriticModel Structure**

```mermaid
flowchart TD
    subgraph "examples/MADDPG/simple_model.py"
        subgraph "MAModel"
            obs["Observation"] --> ActorModel["ActorModel"]
            ActorModel --> action["Action"]
            obs_n["All Observations"] --> CriticModel["CriticModel"]
            act_n["All Actions"] --> CriticModel
            CriticModel --> Qvalue["Q-value"]
        end
    end
```

Sources: [examples/MADDPG/simple_model.py:21-111](), [benchmark/torch/maddpg/simple_model.py:28-92]()

### Agent Implementation: MAAgent

The `MAAgent` class is responsible for:

- Collecting and storing experiences in a replay buffer (`ReplayMemory`)
- Sampling batches for learning
- Computing target Q-values using other agents' target policies
- Coordinating learning updates with other agents

Key methods include `predict`, `sample`, `learn`, and `add_experience`.

Sources: [examples/MADDPG/simple_agent.py:21-126](), [benchmark/torch/maddpg/simple_agent.py:21-126]()

## Multi-Agent Training Process

The training process for MADDPG in PARL consists of the following phases:

### Initialization

1. Create a multi-agent environment (`MAenv`).
2. For each agent:
   - Instantiate a `MAModel`, `MADDPG` algorithm, and `MAAgent`.
   - Set up replay memory.

### Training Loop

1. Reset the environment to obtain initial observations.
2. For each step in the episode:
   - Each agent samples an action using its policy.
   - Actions are executed in the environment.
   - Next observations, rewards, and done flags are collected.
   - Each agent stores its experience in replay memory.
   - Each agent samples a batch and performs learning, using other agents' target policies for target Q-value computation.
   - Target networks are softly updated.

**Diagram: Multi-Agent Training and Learning Flow**

```mermaid
sequenceDiagram
    participant "MAenv" as "parl.env.multiagent_env.MAenv"
    participant "MAAgent[0]" as "examples/MADDPG/simple_agent.MAAgent[0]"
    participant "MAAgent[1]" as "examples/MADDPG/simple_agent.MAAgent[1]"
    participant "ReplayMemory" as "parl.utils.ReplayMemory"

    "MAenv"->>"MAAgent[0]": Initial obs[0]
    "MAenv"->>"MAAgent[1]": Initial obs[1]

    loop "Each step"
        "MAAgent[0]"->>"MAAgent[0]": sample(obs[0])
        "MAAgent[1]"->>"MAAgent[1]": sample(obs[1])
        "MAAgent[0]"->>"MAenv": action[0]
        "MAAgent[1]"->>"MAenv": action[1]
        "MAenv"->>"MAAgent[0]": next_obs[0], reward[0]
        "MAenv"->>"MAAgent[1]": next_obs[1], reward[1]
        "MAAgent[0]"->>"ReplayMemory": add_experience(...)
        "MAAgent[1]"->>"ReplayMemory": add_experience(...)
    end

    loop "Each learning iteration"
        "MAAgent[0]"->>"ReplayMemory": sample batch
        "MAAgent[1]"->>"ReplayMemory": sample batch
        "MAAgent[0]"->>"MAAgent[1]": get target actions
        "MAAgent[1]"->>"MAAgent[0]": get target actions
        "MAAgent[0]"->>"MAAgent[0]": learn()
        "MAAgent[1]"->>"MAAgent[1]": learn()
    end
```

Sources: [examples/MADDPG/train.py:62-93](), [examples/MADDPG/train.py:137-147](), [examples/MADDPG/simple_agent.py:67-121]()

## Supported Multi-Agent Environments

PARL supports a range of multi-agent environments, primarily via PettingZoo's MPE (Multi-Particle Environment) suite. These environments are accessible through `parl.env.multiagent_env.MAenv`.

| Environment              | Description                                         | Agents | Type         |
|--------------------------|-----------------------------------------------------|--------|--------------|
| simple                   | Basic movement and collision                        | 3      | Cooperative  |
| simple_adversary         | Two agents cooperate against adversary              | 3      | Mixed        |
| simple_crypto            | Communication between allies, adversary intercepts  | 3      | Mixed        |
| simple_push              | Agent must push adversary away from goal            | 2      | Competitive  |
| simple_speaker_listener  | One agent communicates goal to another              | 2      | Cooperative  |
| simple_spread            | Agents must cover landmarks without collisions      | 3      | Cooperative  |
| simple_tag               | Predator agents chase prey agent                    | 4      | Competitive  |
| simple_world_comm        | Complex world with obstacles, goals, communication  | 8      | Mixed        |

Both discrete and continuous action spaces are supported (configurable via the `continuous_actions` argument).

Sources: [parl/env/multiagent_env.py:36-82](), [examples/MADDPG/README.md:6-8]()

## Using MADDPG in PARL: Workflow

The typical workflow for using MADDPG in PARL is as follows:

1. **Initialize the environment** using `MAenv` from `parl.env.multiagent_env`.
2. **Create a model, algorithm, and agent** for each participant using `MAModel`, `MADDPG`, and `MAAgent`.
3. **Run the training loop**:
   - Reset the environment.
   - For each step, sample actions, execute them, store experiences, and perform learning updates.

For detailed code structure, refer to:
- [examples/MADDPG/train.py:96-147]()
- [benchmark/torch/maddpg/train.py:96-169]()

## Example Scenarios and Benchmark Results

MADDPG has been benchmarked in PARL across multiple multi-agent scenarios from the Particle Environment suite, including:

- **simple_speaker_listener**: Communication and navigation.
- **simple_spread**: Cooperative coverage of landmarks.
- **simple_tag**: Predator-prey pursuit.
- **simple_adversary**: Mixed cooperative-competitive goal seeking.

Training is typically performed for 25,000 episodes, with 25 steps per episode. Performance is measured by mean episode reward, which increases as agents learn.

Sources: [examples/MADDPG/README.md:15-54](), [benchmark/torch/maddpg/README.md:15-52]()

## Backend Framework Support

PARL's MADDPG implementation supports both:

- **PaddlePaddle backend**: [parl/algorithms/paddle/maddpg.py]()
- **PyTorch backend**: [parl/algorithms/torch/maddpg.py]()

Both backends provide the same API, allowing users to switch frameworks with minimal code changes.

Sources: [parl/algorithms/paddle/maddpg.py:25-196](), [parl/algorithms/torch/maddpg.py:25-196]()

## Conclusion

MADDPG is PARL's primary algorithm for multi-agent reinforcement learning, supporting both cooperative and competitive scenarios. The implementation follows PARL's Model-Algorithm-Agent pattern, with added mechanisms for agent coordination during learning. The algorithm can handle both discrete and continuous action spaces and has been validated across various multi-agent particle environments.

For hands-on experience, explore the examples in [examples/MADDPG]() which provide complete training pipelines for different scenarios.

---

# Page: Distributed Algorithm Implementations

# Distributed Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/A2C/README.md](examples/A2C/README.md)
- [examples/DDPG/README.md](examples/DDPG/README.md)
- [examples/DQN/README.md](examples/DQN/README.md)
- [examples/DQN_variant/README.md](examples/DQN_variant/README.md)
- [examples/ES/README.md](examples/ES/README.md)
- [examples/IMPALA/README.md](examples/IMPALA/README.md)
- [examples/IMPALA/actor.py](examples/IMPALA/actor.py)
- [examples/IMPALA/atari_agent.py](examples/IMPALA/atari_agent.py)
- [examples/IMPALA/atari_model.py](examples/IMPALA/atari_model.py)
- [examples/IMPALA/impala_config.py](examples/IMPALA/impala_config.py)
- [examples/IMPALA/train.py](examples/IMPALA/train.py)
- [examples/PPO/README.md](examples/PPO/README.md)
- [examples/QuickStart/README.md](examples/QuickStart/README.md)
- [examples/SAC/README.md](examples/SAC/README.md)
- [examples/TD3/README.md](examples/TD3/README.md)
- [parl/algorithms/paddle/__init__.py](parl/algorithms/paddle/__init__.py)
- [parl/algorithms/paddle/impala/__init__.py](parl/algorithms/paddle/impala/__init__.py)
- [parl/algorithms/paddle/impala/impala.py](parl/algorithms/paddle/impala/impala.py)
- [parl/algorithms/paddle/impala/tests/vtrace_test_paddle.py](parl/algorithms/paddle/impala/tests/vtrace_test_paddle.py)
- [parl/algorithms/paddle/impala/vtrace.py](parl/algorithms/paddle/impala/vtrace.py)

</details>



## Purpose and Scope

This document describes the distributed reinforcement learning algorithms implemented in PARL that are specifically designed for large-scale parallel training. Unlike single-agent algorithms that can run on a single machine, these algorithms leverage PARL's XPARL distributed computing system to parallelize computation across multiple machines and CPU cores. The three main distributed algorithms are:

1. **IMPALA (Importance Weighted Actor-Learner Architecture)** - Decouples acting from learning with off-policy correction
2. **A2C (Advantage Actor-Critic)** - Synchronous actor-critic with parallel environment sampling  
3. **ES (Evolution Strategies)** - Parallelizes fitness evaluations across multiple workers

For details on the distributed computing framework that enables these implementations, see [Distributed Computing with XPARL](#3). For non-distributed algorithms, see [Single-Agent Algorithms](#4.1) and [Multi-Agent Algorithms](#4.2).

Sources:
- [examples/IMPALA/README.md:1-4]()
- [examples/A2C/README.md:1-2]()
- [examples/ES/README.md:1-5]()

## Algorithm Overview and Comparison

The three distributed algorithms in PARL use different parallelization strategies optimized for different use cases:

| Algorithm | Parallelization Strategy | Communication Pattern | Update Type | Primary Use Case |
|-----------|-------------------------|----------------------|-------------|------------------|
| IMPALA | Actor-Learner separation | Asynchronous, off-policy | Continuous | High-throughput Atari, complex environments |
| A2C | Parallel environment sampling | Synchronous batching | Synchronous | Atari, faster convergence |
| ES | Parallel fitness evaluation | Parameter perturbations | Population-based | Derivative-free optimization, Mujoco |

**Distributed Algorithm Parallelization Patterns**

```mermaid
graph TB
    subgraph "IMPALA: Asynchronous Actor-Learner"
        IL[Learner<br/>train.py] 
        IA1[@parl.remote_class<br/>Actor]
        IA2[@parl.remote_class<br/>Actor]
        IAN[@parl.remote_class<br/>Actor N]
        
        IA1 -->|experiences| IL
        IA2 -->|experiences| IL
        IAN -->|experiences| IL
        IL -.->|params async| IA1
        IL -.->|params async| IA2
        IL -.->|params async| IAN
    end
    
    subgraph "A2C: Synchronous Parallel Sampling"
        AL[Learner<br/>CPU/GPU]
        AA1[Actor 1<br/>VectorEnv]
        AA2[Actor 2<br/>VectorEnv]
        AAN[Actor N<br/>VectorEnv]
        
        AL -->|broadcast params| AA1
        AL -->|broadcast params| AA2
        AL -->|broadcast params| AAN
        AA1 -->|batch samples| AL
        AA2 -->|batch samples| AL
        AAN -->|batch samples| AL
    end
    
    subgraph "ES: Parallel Perturbation Evaluation"
        EM[Master<br/>aggregates gradients]
        EW1[Worker 1<br/>evaluates θ + ε1]
        EW2[Worker 2<br/>evaluates θ + ε2]
        EWN[Worker N<br/>evaluates θ + εN]
        
        EM -->|θ + perturbations| EW1
        EM -->|θ + perturbations| EW2
        EM -->|θ + perturbations| EWN
        EW1 -->|fitness scores| EM
        EW2 -->|fitness scores| EM
        EWN -->|fitness scores| EM
    end
```

Sources:
- [examples/IMPALA/README.md:1-17]()
- [examples/A2C/README.md:1-49]()
- [examples/ES/README.md:1-45]()
- [parl/algorithms/paddle/__init__.py:22-27]()

## IMPALA (Importance Weighted Actor-Learner Architecture)

### Algorithm Overview

IMPALA is a distributed actor-critic algorithm that decouples acting from learning. It enables efficient training by using many parallel actors to generate experiences while a centralized learner performs parameter updates. The algorithm uses V-trace, an off-policy correction method, to account for the lag between the behavior policy (actors generating data) and the target policy (learner updating parameters).

**Key characteristics:**
- **Asynchronous**: Actors send experiences without waiting for parameter updates
- **Off-policy**: V-trace corrects for policy lag between actors and learner
- **High throughput**: Designed for environments requiring massive parallelization (32+ actors)
- **Continuous learning**: Learner updates parameters without waiting for specific actors

Sources:
- [examples/IMPALA/README.md:1-4]()
- [parl/algorithms/paddle/impala/impala.py:82-99]()

### System Architecture

The IMPALA implementation consists of several key components working together:

```mermaid
classDiagram
    class Learner {
        -sample_data_queue
        -AtariAgent agent
        -cache_params
        -params_lock
        -total_loss_stat
        +create_actors()
        +run_remote_sample()
        +run_learn()
        +log_metrics()
    }
    class Actor {
        -VectorEnv vector_env
        -AtariAgent agent
        +sample()
        +get_metrics()
        +set_weights()
    }
    class AtariModel {
        +policy(obs)
        +value(obs)
    }
    class IMPALA {
        -model
        -optimizer
        +learn()
        +sample()
    }
    class VTraceReturns {
        +vs
        +pg_advantages
    }
    
    Learner *-- "n" Actor : creates
    Learner --> AtariAgent : uses
    Actor --> AtariAgent : uses
    AtariAgent --> IMPALA : uses algorithm
    IMPALA --> VTraceReturns : computes returns
    IMPALA --> AtariModel : updates
```

Sources:
- [examples/IMPALA/train.py:34-87]()
- [examples/IMPALA/actor.py:27-52]()
- [parl/algorithms/paddle/impala/impala.py:82-114]()

### IMPALA Components

#### 1. Learner

The Learner is the central component that orchestrates the training process:

- Maintains the model and optimizer
- Creates and manages remote actors
- Collects and processes experiences from actors
- Runs a dedicated learning thread for parameter updates
- Distributes updated parameters to actors
- Tracks metrics and training progress

The Learner uses a queue to collect samples from actors and batches them for training:

```mermaid
flowchart TD
    subgraph "Learner Internal Flow"
        SampleQueue["sample_data_queue"] --> BatchBuffer["batch_buffer"]
        BatchBuffer --> DataLoader["paddle.io.DataLoader"]
        DataLoader --> LearnThread["learn_thread"]
        LearnThread --> Agent["agent.learn()"]
        Agent --> ModelUpdate["Update Model Parameters"]
        ModelUpdate --> ParamsCache["cache_params"]
        ParamsCache --> Actors["Remote Actors"]
    end
```

Sources:
- [examples/IMPALA/train.py:34-87]()
- [examples/IMPALA/train.py:90-125]()
- [examples/IMPALA/train.py:126-146]()

#### 2. Actor

Actors run on remote machines and are responsible for generating experiences:

- Run multiple environments in parallel using VectorEnv
- Execute the current policy to collect experiences
- Send batches of experiences back to the Learner
- Periodically receive updated model parameters
- Track environment metrics (rewards, episode lengths)

Each Actor is created as a `@parl.remote_class`, allowing it to run on a separate machine or process:

Sources:
- [examples/IMPALA/actor.py:27-52]()
- [examples/IMPALA/actor.py:54-91]()

#### 3. IMPALA Algorithm

The core algorithm implementation handles the learning process:

- Implements V-trace for off-policy correction
- Computes policy gradients and value function updates
- Balances policy optimization, value learning, and exploration
- Handles batching and preprocessing of experiences

Sources:
- [parl/algorithms/paddle/impala/impala.py:82-114]()
- [parl/algorithms/paddle/impala/impala.py:134-215]()

#### 4. V-trace

V-trace is a key component that enables off-policy learning by correcting for the difference between behavior and target policies:

- Calculates importance sampling weights (rhos)
- Clips these weights to reduce variance
- Computes corrected value targets and policy gradients
- Helps stabilize learning across distributed actors

Sources:
- [parl/algorithms/paddle/impala/vtrace.py:36-139]()

## Data Flow and Communication Pattern

The IMPALA implementation follows a specific data flow pattern for efficient distributed training:

```mermaid
sequenceDiagram
    participant L as Learner
    participant A as Actors
    participant E as Environments
    
    Note over L: Initialize model
    L->>A: Create remote actors
    L->>A: Send initial parameters
    
    loop Continuous training
        A->>E: Reset environments
        loop Sample batch steps
            A->>E: Take actions
            E->>A: Return observations, rewards, dones
        end
        A->>L: Send experience batch
        
        Note over L: Process experiences
        Note over L: Update model with V-trace
        
        L->>A: Send updated parameters
    end
```

This asynchronous actor-learner pattern enables high throughput data collection and efficient learning:

1. Multiple actors generate experiences in parallel
2. The learner processes batches without waiting for any specific actor
3. Parameter updates happen asynchronously
4. Actors periodically receive updated parameters

Sources:
- [examples/IMPALA/train.py:165-195]()
- [examples/IMPALA/train.py:126-146]()

## V-trace Algorithm Details

V-trace is the core mathematical component that enables efficient off-policy learning in IMPALA. It addresses the distribution shift that occurs when the behavior policy (actors generating data) differs from the target policy (learner updating parameters).

The key equations implemented in V-trace are:

1. Importance weights calculation: ρ = π(a|x) / μ(a|x)
2. Clipping of importance weights to reduce variance
3. V-trace targets computation for value function updates
4. Corrected advantage estimation for policy gradient updates

```mermaid
flowchart TD
    LogProbs["behavior_actions_log_probs<br>target_actions_log_probs"] --> LogRhos["log_rhos = target - behavior"]
    LogRhos --> Rhos["rhos = exp(log_rhos)"]
    Rhos --> ClippedRhos["clipped_rhos = clip(rhos, threshold)"]
    
    ClippedRhos --> Deltas["deltas = clipped_rhos * (rewards + discount*V_next - V)"]
    Deltas --> VSTargets["V-trace targets (vs)"]
    
    VSTargets --> PGAdvantages["Policy gradient advantages"]
    
    PGAdvantages --> TotalLoss["Total loss = pi_loss + vf_loss_coeff * vf_loss + entropy_coeff * entropy"]
```

Sources:
- [parl/algorithms/paddle/impala/vtrace.py:36-139]()
- [parl/algorithms/paddle/impala/impala.py:25-81]()

### Configuration and Tuning

The IMPALA implementation offers several configuration options:

| Parameter | Description | Default/Example |
|-----------|-------------|-----------------|
| `actor_num` | Number of parallel actors | 32 |
| `env_num` | Environments per actor | 5 |
| `sample_batch_steps` | Steps per batch from each actor | 50 |
| `train_batch_size` | Batch size for learner updates | 1000 |
| `gamma` | Discount factor | 0.99 |
| `clip_rho_threshold` | Threshold for clipping importance weights | 1.0 |
| `clip_pg_rho_threshold` | Threshold for clipping policy gradient weights | 1.0 |
| `vf_loss_coeff` | Value function loss coefficient | 0.5 |
| `lr_scheduler` | Learning rate schedule | [(0, 0.001), (20000, 0.0005), (40000, 0.0001)] |
| `entropy_coeff_scheduler` | Entropy coefficient schedule | [(0, -0.01)] |

These settings can be found and modified in the configuration file:

Sources:
- [examples/IMPALA/impala_config.py:15-46]()

### Implementation Example: Atari Games

The IMPALA implementation for Atari games demonstrates the complete system:

```mermaid
graph TD
    subgraph "IMPALA Atari Implementation"
        Config["impala_config.py<br>Configuration"]
        Train["train.py<br>Learner implementation"]
        Actor["actor.py<br>Remote actor implementation"]
        AtariAgent["atari_agent.py<br>Agent implementation"]
        AtariModel["atari_model.py<br>Neural network model"]
        
        Config --> Train
        Train --> Actor
        Train --> AtariAgent
        Actor --> AtariAgent
        AtariAgent --> AtariModel
    end
```

This implementation includes:

1. A convolutional neural network for processing Atari game frames
2. Support for multiple parallel environments
3. Distributed actor-learner architecture
4. Comprehensive monitoring and logging

Sources:
- [examples/IMPALA/train.py:255-264]()
- [examples/IMPALA/atari_model.py:21-90]()
- [examples/IMPALA/atari_agent.py:21-74]()

### Usage and Setup

To run IMPALA distributed training:

```bash
# Start xparl cluster with 32 CPUs
xparl start --port 8010 --cpu_num 32

# Run training (connects to localhost:8010 by default)
python train.py
```

The configuration in [examples/IMPALA/impala_config.py:15-46]() specifies the master address and number of actors to spawn.

Sources:
- [examples/IMPALA/README.md:26-42]()
- [examples/IMPALA/impala_config.py:15-46]()

## A2C (Advantage Actor-Critic)

### Algorithm Overview

A2C is a synchronous variant of the A3C algorithm that uses parallel environment sampling for efficient data collection. Unlike IMPALA's asynchronous approach, A2C waits for all actors to complete their sampling before performing a synchronous parameter update.

**Key characteristics:**
- **Synchronous updates**: All actors sample in parallel, then learner updates once
- **On-policy**: Uses experiences from the current policy only
- **Simpler than IMPALA**: No V-trace correction needed
- **Batched sampling**: Naturally batches data from parallel environments

Sources:
- [examples/A2C/README.md:1-2]()
- [parl/algorithms/paddle/__init__.py:22]()

### Distributed Architecture

A2C in PARL uses the `@parl.remote_class` decorator to parallelize environment sampling:

**A2C Distributed Training Flow**

```mermaid
sequenceDiagram
    participant L as Learner<br/>(train.py)
    participant X as XPARL Cluster
    participant A as Remote Actors<br/>(@remote_class)
    participant E as Environments
    
    L->>X: parl.connect(master_address)
    L->>A: Create remote actors
    
    loop Training Episodes
        L->>A: Broadcast current policy parameters
        
        par Parallel Sampling
            A->>E: Sample trajectories
            E-->>A: (obs, actions, rewards, dones)
        end
        
        A->>L: Return experience batches
        
        Note over L: Aggregate all batches
        Note over L: Compute A2C loss
        Note over L: Update policy synchronously
    end
```

Sources:
- [examples/A2C/README.md:27-43]()

### Configuration and Usage

A2C distributed training configuration:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `actor_num` | Number of parallel actors | 5 |
| `env_num` | Environments per actor | Multiple per actor |
| `sample_batch_steps` | Steps collected per update | Varies by task |

**Setup and execution:**

```bash
# Start local cluster with 5 CPUs
xparl start --port 8110 --cpu_num 5

# Run A2C training
python train.py
```

The A2C implementation connects to the cluster via [examples/A2C/README.md:32-33]() and spawns remote actors for parallel sampling.

Sources:
- [examples/A2C/README.md:18-43]()

### Comparison with IMPALA

| Aspect | A2C | IMPALA |
|--------|-----|--------|
| Update Style | Synchronous | Asynchronous |
| Policy Type | On-policy | Off-policy |
| Complexity | Simpler | More complex (V-trace) |
| Throughput | Lower | Higher |
| Stability | More stable | Requires tuning |

A2C is simpler and more stable but has lower throughput compared to IMPALA. Choose A2C when simpler implementation and on-policy guarantees are preferred over maximum parallelization.

Sources:
- [examples/A2C/README.md:1-49]()
- [examples/IMPALA/README.md:1-48]()

## ES (Evolution Strategies)

### Algorithm Overview

Evolution Strategies is a derivative-free optimization method that estimates gradients through finite differences of policy evaluations. Instead of backpropagating through the policy network, ES perturbs parameters and evaluates fitness, then aggregates results to compute gradient estimates.

**Key characteristics:**
- **Derivative-free**: Does not require backpropagation
- **Highly parallelizable**: Each perturbation evaluated independently
- **Noise-based exploration**: Adds Gaussian noise to parameters
- **Population-based**: Aggregates fitness across multiple evaluations

Sources:
- [examples/ES/README.md:1-5]()

### Distributed Architecture

ES achieves parallelization by distributing parameter perturbation evaluations across workers:

**ES Parallelization Strategy**

```mermaid
graph TB
    subgraph "Master Process (train.py)"
        M[Master Controller]
        P[Policy Parameters θ]
        G[Gradient Estimator]
        O[Optimizer]
    end
    
    subgraph "Worker 1"
        W1P[θ + ε1]
        W1E[Evaluate in Environment]
        W1F[Return Fitness F1]
    end
    
    subgraph "Worker 2"
        W2P[θ + ε2]
        W2E[Evaluate in Environment]
        W2F[Return Fitness F2]
    end
    
    subgraph "Worker N"
        WNP[θ + εN]
        WNE[Evaluate in Environment]
        WNF[Return Fitness FN]
    end
    
    M --> P
    P -->|Send θ + perturbations| W1P
    P -->|Send θ + perturbations| W2P
    P -->|Send θ + perturbations| WNP
    
    W1P --> W1E --> W1F
    W2P --> W2E --> W2F
    WNP --> WNE --> WNF
    
    W1F -->|Fitness scores| G
    W2F -->|Fitness scores| G
    WNF -->|Fitness scores| G
    
    G -->|Compute ∇θ ≈ Σ εi * Fi| O
    O -->|Update parameters| P
```

The algorithm:
1. Master generates parameter perturbations θ + εᵢ
2. Workers evaluate fitness in parallel
3. Master aggregates fitness scores to estimate gradients
4. Parameters updated using gradient estimate

Sources:
- [examples/ES/README.md:1-45]()

### Configuration and Usage

ES distributed training setup:

```bash
# Start cluster with 24 CPUs for parallel evaluations
xparl start --port 8837 --cpu_num 24

# Run ES training
python train.py
```

**Typical configuration:**

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `worker_num` | Number of parallel workers | 24-48 |
| `population_size` | Perturbations per generation | Multiple |
| `noise_std` | Standard deviation of parameter noise | Tuned per task |
| `learning_rate` | Step size for parameter updates | Tuned per task |

ES works well on continuous control tasks (Mujoco) where derivative-free optimization is beneficial.

Sources:
- [examples/ES/README.md:24-39]()

### When to Use ES

ES is particularly effective for:
- Tasks where backpropagation is difficult or unstable
- Policies with non-differentiable components
- Environments with sparse or noisy rewards
- Parallelizable evaluations with independent workers

However, ES typically requires more samples than gradient-based methods for the same performance level.

Sources:
- [examples/ES/README.md:1-45]()

## Comparison of Parallelization Strategies

### Computational Patterns

**Communication and Synchronization**

```mermaid
graph LR
    subgraph "IMPALA: Asynchronous"
        I1[Actor 1] -.->|anytime| IL[Learner]
        I2[Actor 2] -.->|anytime| IL
        I3[Actor N] -.->|anytime| IL
        IL -.->|periodic| I1
        IL -.->|periodic| I2
        IL -.->|periodic| I3
    end
    
    subgraph "A2C: Synchronous Batch"
        A1[Actor 1] -->|wait for all| AL[Learner]
        A2[Actor 2] -->|wait for all| AL
        A3[Actor N] -->|wait for all| AL
        AL -->|broadcast| A1
        AL -->|broadcast| A2
        AL -->|broadcast| A3
    end
    
    subgraph "ES: Population Evaluation"
        E1[Worker 1] -->|fitness| EM[Master]
        E2[Worker 2] -->|fitness| EM
        E3[Worker N] -->|fitness| EM
        EM -->|new θ| E1
        EM -->|new θ| E2
        EM -->|new θ| E3
    end
```

### Resource Requirements

| Algorithm | CPU Requirements | GPU Requirements | Network Bandwidth | Memory per Worker |
|-----------|-----------------|------------------|-------------------|-------------------|
| IMPALA | High (32+ actors) | Learner GPU | High (continuous) | Moderate |
| A2C | Moderate (5-10 actors) | Learner GPU | Moderate (batch) | Moderate |
| ES | High (24-48 workers) | Optional | Low (scores only) | Low |

### Use Case Guidelines

**Choose IMPALA when:**
- Maximum throughput is critical
- Environment simulation is the bottleneck
- You have many CPU cores available
- You can tune off-policy correction parameters

**Choose A2C when:**
- Simpler implementation is preferred
- On-policy guarantees are important
- Moderate parallelization (5-10 workers) is sufficient
- You want stable, predictable training

**Choose ES when:**
- Derivative-free optimization is beneficial
- Policy contains non-differentiable components
- Massive parallelization is available
- Sample efficiency is less critical than wall-clock time

Sources:
- [examples/IMPALA/README.md:10-16]()
- [examples/A2C/README.md:8-15]()
- [examples/ES/README.md:10-13]()

## Practical Considerations

When using distributed algorithms in PARL:

1. **Cluster Setup**: Use `xparl start --port <PORT> --cpu_num <N>` to create clusters before training
2. **Connection**: Configure `master_address` in training scripts to point to the xparl cluster
3. **Resource Allocation**: Match CPU allocation to algorithm requirements (IMPALA: 32+, A2C: 5-10, ES: 24-48)
4. **Monitoring**: Use the web dashboard (localhost:PORT) to monitor cluster status
5. **Synchronization**: IMPALA requires tuning `params_broadcast_interval` for parameter updates

For production deployments:
- Monitor worker utilization to ensure balanced load
- Track queue sizes (IMPALA) to prevent bottlenecks
- Validate KL divergence (IMPALA) to detect policy lag
- Scale worker count based on environment simulation cost

Sources:
- [examples/IMPALA/train.py:196-252]()
- [examples/A2C/README.md:27-43]()
- [examples/ES/README.md:24-39]()

## Summary

IMPALA provides an efficient framework for large-scale parallel reinforcement learning in PARL. Its actor-learner architecture and V-trace correction mechanism enable stable learning with many distributed actors, making it suitable for complex environments that require substantial computational resources. The implementation in PARL offers a flexible, configurable system that can be adapted to various reinforcement learning tasks.

---

# Page: Tutorial Examples

# Tutorial Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/TD3/train.py](examples/TD3/train.py)
- [examples/tutorials/README.md](examples/tutorials/README.md)
- [examples/tutorials/homework/lesson2/q_learning_frozenlake/train.py](examples/tutorials/homework/lesson2/q_learning_frozenlake/train.py)
- [examples/tutorials/homework/lesson2/sarsa_frozenlake/train.py](examples/tutorials/homework/lesson2/sarsa_frozenlake/train.py)
- [examples/tutorials/homework/lesson3/dqn_mountaincar/train.py](examples/tutorials/homework/lesson3/dqn_mountaincar/train.py)
- [examples/tutorials/homework/lesson4/policy_gradient_pong/train.py](examples/tutorials/homework/lesson4/policy_gradient_pong/train.py)
- [examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py](examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py)
- [examples/tutorials/lesson1/gridworld.py](examples/tutorials/lesson1/gridworld.py)
- [examples/tutorials/lesson2/q_learning/train.py](examples/tutorials/lesson2/q_learning/train.py)
- [examples/tutorials/lesson2/sarsa/train.py](examples/tutorials/lesson2/sarsa/train.py)
- [examples/tutorials/lesson3/dqn/train.py](examples/tutorials/lesson3/dqn/train.py)
- [examples/tutorials/lesson4/policy_gradient/train.py](examples/tutorials/lesson4/policy_gradient/train.py)
- [examples/tutorials/lesson5/ddpg/train.py](examples/tutorials/lesson5/ddpg/train.py)
- [examples/tutorials/parl2_dygraph/README.md](examples/tutorials/parl2_dygraph/README.md)
- [examples/tutorials/parl2_dygraph/requirements.txt](examples/tutorials/parl2_dygraph/requirements.txt)
- [examples/tutorials/requirements.txt](examples/tutorials/requirements.txt)
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)

</details>



## Purpose and Scope

The Tutorial Examples are a structured collection of reinforcement learning implementations designed to help practitioners gain hands-on experience with the PARL framework. These examples progress from basic tabular methods to complex deep reinforcement learning algorithms, serving as both educational material and practical reference implementations.

For information about the PARL Core Architecture that these examples build upon, see [Core Architecture](#2). For details on the distributed computing capabilities used in some advanced examples, see [Distributed Computing with XPARL](#3).

## Tutorial Structure

PARL's tutorial examples are organized as a progressive learning path, structured in five lessons that gradually build in complexity:

```mermaid
flowchart TD
    subgraph "Tutorial Progression"
        direction TB
        L1["Lesson 1: RL Introduction"] --> L2["Lesson 2: Tabular Methods"]
        L2 --> L3["Lesson 3: Neural Network Methods"]
        L3 --> L4["Lesson 4: Policy Gradient Methods"]
        L4 --> L5["Lesson 5: Continuous Action Methods"]
        
        L1 -.- E1["GridWorld Environment"]
        L2 -.- E2["Sarsa & Q-learning<br>CliffWalking/FrozenLake"]
        L3 -.- E3["DQN<br>CartPole/MountainCar"]
        L4 -.- E4["Policy Gradient<br>CartPole/Pong"]
        L5 -.- E5["DDPG<br>Continuous CartPole/Quadrotor"]
    end
```

Sources: [examples/tutorials/README.md:9-22]()

Each lesson contains:
- Core examples demonstrating the main algorithm
- Homework assignments that apply the same algorithm to more challenging environments

## Framework Versions

The tutorial examples are available in two framework versions:

| Version | Description | Required Dependencies |
|---------|-------------|----------------------|
| Static Graph | Original tutorial version | paddlepaddle==1.8.5, parl==1.3.1/1.4 |
| Dynamic Graph | Updated version (lessons 3-5) | paddlepaddle==2.2.0, parl==2.0.3 |

```mermaid
flowchart LR
    subgraph "PARL Versions"
        SG["Static Graph<br>Original Version<br>(All Lessons)"] 
        DG["Dynamic Graph<br>Updated Version<br>(Lessons 3-5)"]
    end
    
    SG --- L1_SG["Lesson 1-2:<br>Tabular Methods<br>(No Neural Networks)"]
    SG --- L3_SG["Lesson 3-5:<br>DQN, PG, DDPG<br>(Static Graph)"]
    
    DG --- L3_DG["Lesson 3-5:<br>DQN, PG, DDPG<br>(Dynamic Graph)"]
    
    L1_SG --- CommonEnv["Common Environments:<br>GridWorld, CartPole, etc."]
    L3_SG --- CommonEnv
    L3_DG --- CommonEnv
```

Sources: [examples/tutorials/README.md:5-6](), [examples/tutorials/parl2_dygraph/README.md:1-13]()

## Example Implementation Structure

Each algorithm example follows a consistent implementation pattern that mirrors PARL's core Model-Algorithm-Agent architecture:

```mermaid
flowchart TB
    subgraph "Example Structure"
        direction TB
        Model["model.py<br>(Neural Network)"] --> Algorithm["algorithm.py<br>(Learning Method)"]
        Algorithm --> Agent["agent.py<br>(Environment Interface)"]
        Agent --> Train["train.py<br>(Main Script)"]
        
        ReplayMemory["replay_memory.py<br>(For Experience Replay)"] --> Train
        Environment["Environment<br>(Gym/Custom)"] --> Train
        
        Train --> Run["run_episode()"]
        Train --> Evaluate["evaluate()"]
    end
```

Sources: [examples/tutorials/lesson3/dqn/train.py:31-35](), [examples/tutorials/lesson4/policy_gradient/train.py:30-32](), [examples/tutorials/lesson5/ddpg/train.py:30-34]()

## Key Examples Overview

### Tabular Methods (Lesson 2)

Lesson 2 introduces fundamental RL algorithms that use tabular representations (Q-tables):

| Algorithm | Example | Environment | Key Features |
|-----------|---------|-------------|-------------|
| Q-learning | lesson2/q_learning | CliffWalking | Off-policy learning |
| Sarsa | lesson2/sarsa | CliffWalking | On-policy learning |
| Q-learning (homework) | homework/lesson2/q_learning_frozenlake | FrozenLake | Different environment |
| Sarsa (homework) | homework/lesson2/sarsa_frozenlake | FrozenLake | Different environment |

The tabular methods follow an episodic training pattern:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    
    Agent->>Environment: reset()
    Environment->>Agent: initial observation
    
    loop Until episode ends
        Agent->>Agent: sample(obs) or predict(obs)
        Agent->>Environment: step(action)
        Environment->>Agent: next_obs, reward, done
        Agent->>Agent: learn(obs, action, reward, next_obs, done)
    end
```

Sources: [examples/tutorials/lesson2/q_learning/train.py:24-43](), [examples/tutorials/lesson2/sarsa/train.py:24-45]()

### DQN Examples (Lesson 3)

Lesson 3 introduces Deep Q-Networks (DQN), replacing the Q-table with a neural network:

| Example | Environment | Key Components |
|---------|-------------|----------------|
| lesson3/dqn | CartPole-v0 | ReplayMemory, Model, Algorithm, Agent |
| homework/lesson3/dqn_mountaincar | MountainCar-v0 | Same algorithm with different environment |

The DQN implementation includes:

```mermaid
flowchart TD
    subgraph "DQN Implementation"
        ReplayMemory["ReplayMemory<br>MEMORY_SIZE=20000"] --> Sample["Sample Batch<br>BATCH_SIZE=32"]
        Sample --> Learn["agent.learn()"]
        
        Model["Model<br>Neural Network Q-Function"] --> Algorithm["DQN Algorithm<br>γ=0.99"]
        Algorithm --> Agent["Agent<br>e-greedy Policy"]
        
        Agent --> Sample["sample(obs)<br>Exploration/Exploitation"]
        Agent --> Predict["predict(obs)<br>Greedy Policy"]
        
        Learn --> QUpdate["Update Q-Values<br>Based on TD Target"]
    end
```

Sources: [examples/tutorials/lesson3/dqn/train.py:45-68](), [examples/tutorials/lesson3/dqn/train.py:89-107]()

### Policy Gradient Examples (Lesson 4)

Lesson 4 covers policy gradient methods, which directly optimize the policy:

| Example | Environment | Key Features |
|---------|-------------|--------------|
| lesson4/policy_gradient | CartPole-v0 | Direct policy learning, episodic updates |
| homework/lesson4/policy_gradient_pong | Pong-v0 | Image preprocessing, more complex environment |

The Policy Gradient approach follows this pattern:

```mermaid
flowchart TD
    subgraph "Policy Gradient Process"
        Episode["Run Episode"] --> CollectExp["Collect Experiences<br>(obs_list, action_list, reward_list)"]
        CollectExp --> CalcReward["Calculate reward-to-go<br>γ=0.99"]
        CalcReward --> Learn["agent.learn()<br>Update Policy Parameters"]
        
        Model["Model<br>Neural Network Policy"] --> Algorithm["PolicyGradient<br>Algorithm"]
        Algorithm --> Agent["Agent"]
        
        Agent --> Sample["agent.sample()<br>Stochastic Policy"]
        Agent --> Predict["agent.predict()<br>Deterministic Policy"]
        
        Learn --> GradUpdate["Update Policy<br>Maximize Expected Return"]
    end
```

Sources: [examples/tutorials/lesson4/policy_gradient/train.py:39-53](), [examples/tutorials/lesson4/policy_gradient/train.py:74-79](), [examples/tutorials/lesson4/policy_gradient/train.py:100-116]()

### DDPG Examples (Lesson 5)

Lesson 5 introduces Deep Deterministic Policy Gradient (DDPG) for continuous action spaces:

| Example | Environment | Key Features |
|---------|-------------|--------------|
| lesson5/ddpg | ContinuousCartPoleEnv | Actor-critic architecture, continuous actions |
| homework/lesson5/ddpg_quadrotor | Quadrotor (hovering control) | Complex physics simulation |

The DDPG implementation structure:

```mermaid
flowchart TD
    subgraph "DDPG Architecture"
        RPM["ReplayMemory<br>MEMORY_SIZE=1e6"] --> Sample["Sample Batch<br>BATCH_SIZE=128"]
        
        Model["Model<br>Actor & Critic Networks"] --> Algorithm["DDPG Algorithm<br>γ=0.99, τ=0.001"]
        Algorithm --> Agent["Agent"]
        
        Agent --> Predict["agent.predict()<br>Deterministic Policy"]
        Predict --> AddNoise["Add Exploration Noise<br>NOISE=0.05"]
        AddNoise --> Clip["Clip Actions<br>[-1.0, 1.0]"]
        
        Sample --> Learn["agent.learn()<br>Update Actor & Critic"]
        Learn --> SoftUpdate["Soft Update<br>Target Networks"]
    end
```

Sources: [examples/tutorials/lesson5/ddpg/train.py:48-77](), [examples/tutorials/lesson5/ddpg/train.py:107-117]()

## Running the Examples

All examples follow a consistent execution pattern:

1. Install dependencies:
   ```bash
   # For static graph version
   pip install -r examples/tutorials/requirements.txt
   
   # For dynamic graph version
   pip install -r examples/tutorials/parl2_dygraph/requirements.txt
   ```

2. Navigate to an example directory and run:
   ```bash
   python train.py
   ```

3. The main script will:
   - Initialize the environment
   - Create the agent using the PARL Model-Algorithm-Agent pattern
   - Train for a specified number of episodes
   - Periodically evaluate and display progress
   - Save the final model

Sources: [examples/tutorials/README.md:42-47](), [examples/tutorials/parl2_dygraph/README.md:34-37]()

## Dependencies

Each version requires specific library versions:

### Static Graph Version

```
paddlepaddle==1.8.5
parl==1.3.1 or parl==1.4
gym==0.18.0
atari-py==0.2.6 (for Atari environments in lesson 4 homework)
rlschool==0.3.1 (for Quadrotor environment in lesson 5 homework)
```

### Dynamic Graph Version

```
paddlepaddle==2.2.0
parl==2.0.3
gym==0.18.0
atari-py==0.2.6 (for Atari environments in lesson 4 homework)
rlschool==0.3.1 (for Quadrotor environment in lesson 5 homework)
```

Sources: [examples/tutorials/requirements.txt:1-6](), [examples/tutorials/parl2_dygraph/requirements.txt:1-6]()

The tutorial examples provide a comprehensive path for learning reinforcement learning implementation with PARL, starting from basic tabular methods and progressing to state-of-the-art deep reinforcement learning algorithms for both discrete and continuous action spaces.

---

# Page: Beginner Tutorials

# Beginner Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tutorials/README.md](examples/tutorials/README.md)
- [examples/tutorials/homework/lesson2/q_learning_frozenlake/train.py](examples/tutorials/homework/lesson2/q_learning_frozenlake/train.py)
- [examples/tutorials/homework/lesson2/sarsa_frozenlake/train.py](examples/tutorials/homework/lesson2/sarsa_frozenlake/train.py)
- [examples/tutorials/homework/lesson3/dqn_mountaincar/train.py](examples/tutorials/homework/lesson3/dqn_mountaincar/train.py)
- [examples/tutorials/homework/lesson4/policy_gradient_pong/train.py](examples/tutorials/homework/lesson4/policy_gradient_pong/train.py)
- [examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py](examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py)
- [examples/tutorials/lesson1/gridworld.py](examples/tutorials/lesson1/gridworld.py)
- [examples/tutorials/lesson2/q_learning/train.py](examples/tutorials/lesson2/q_learning/train.py)
- [examples/tutorials/lesson2/sarsa/train.py](examples/tutorials/lesson2/sarsa/train.py)
- [examples/tutorials/lesson3/dqn/train.py](examples/tutorials/lesson3/dqn/train.py)
- [examples/tutorials/lesson4/policy_gradient/train.py](examples/tutorials/lesson4/policy_gradient/train.py)
- [examples/tutorials/lesson5/ddpg/train.py](examples/tutorials/lesson5/ddpg/train.py)
- [examples/tutorials/parl2_dygraph/README.md](examples/tutorials/parl2_dygraph/README.md)
- [examples/tutorials/parl2_dygraph/requirements.txt](examples/tutorials/parl2_dygraph/requirements.txt)
- [examples/tutorials/requirements.txt](examples/tutorials/requirements.txt)

</details>



## Purpose and Scope

This document covers the beginner-level tutorial examples in PARL, designed to introduce fundamental reinforcement learning concepts through hands-on implementation. These tutorials progress from basic tabular methods to neural network-based algorithms, covering discrete and continuous action spaces. The tutorials are located in [examples/tutorials/]() and provide complete, runnable examples for five core lessons.

For advanced topics including distributed training, multi-agent scenarios, and complex algorithms, see [Advanced Algorithm Tutorials](#5.2). For documentation on the underlying PARL framework abstractions used in these tutorials, see [Model, Algorithm, and Agent Abstractions](#2.1).

## Tutorial Structure Overview

The beginner tutorials follow a pedagogical progression through five lessons, each building on concepts from the previous one:

```mermaid
graph TB
    L1["Lesson 1: Environment Setup<br/>gridworld.py"]
    L2["Lesson 2: Tabular Methods<br/>Sarsa, Q-learning"]
    L3["Lesson 3: Neural Network RL<br/>DQN"]
    L4["Lesson 4: Policy Gradient<br/>REINFORCE"]
    L5["Lesson 5: Continuous Control<br/>DDPG"]
    
    L1 -->|"Foundation"| L2
    L2 -->|"Add neural networks"| L3
    L3 -->|"Value-based → Policy-based"| L4
    L4 -->|"Discrete → Continuous"| L5
    
    subgraph "Complexity Progression"
        TB1["Tabular RL<br/>No neural networks"]
        TB2["Deep RL<br/>Function approximation"]
        TB3["Actor-Critic<br/>Continuous actions"]
        
        TB1 -.-> TB2
        TB2 -.-> TB3
    end
    
    L2 -.-> TB1
    L3 -.-> TB2
    L4 -.-> TB2
    L5 -.-> TB3
```

**Sources:** [examples/tutorials/README.md:1-48]()

## Prerequisites and Installation

### Framework Versions

PARL provides two versions of the tutorial code to support different backend frameworks:

| Version | Location | PaddlePaddle | PARL | Python | Notes |
|---------|----------|--------------|------|--------|-------|
| Static Graph | `examples/tutorials/` | 1.8.5 | 1.3.1 or 1.4 | 3.6/3.7 | Original course version |
| Dynamic Graph | `examples/tutorials/parl2_dygraph/` | 2.2.0 | 2.0.3 | 3.6/3.7/3.8 | Updated modern version |

**Sources:** [examples/tutorials/README.md:28-36](), [examples/tutorials/parl2_dygraph/README.md:18-30]()

### Installation Steps

For static graph version (Fluid):
```bash
cd examples/tutorials
pip install -r requirements.txt
```

For dynamic graph version (recommended for new users):
```bash
cd examples/tutorials/parl2_dygraph
pip install -r requirements.txt
```

**Dependencies:**
- `gym==0.18.0` - OpenAI Gym environments
- `atari-py==0.2.6` - Atari game environments (lesson 4 homework only)
- `rlschool==0.3.1` - Quadrotor environment (lesson 5 homework only)

**Sources:** [examples/tutorials/requirements.txt:1-7](), [examples/tutorials/parl2_dygraph/requirements.txt:1-7]()

## Lesson 1: Environment Setup

### Overview

Lesson 1 establishes the foundation by introducing grid-world environments and rendering capabilities. No RL algorithms are implemented; the focus is on understanding the environment interface and visualization.

### Key Components

```mermaid
graph LR
    subgraph "Environment Wrappers"
        GW["GridWorld()<br/>Factory function"]
        FL["FrozenLakeWapper<br/>gym.Wrapper"]
        CW["CliffWalkingWapper<br/>gym.Wrapper"]
    end
    
    subgraph "Gym Environments"
        FLE["gym.make('FrozenLake-v0')"]
        CLE["gym.make('CliffWalking-v0')"]
    end
    
    subgraph "Rendering System"
        TR["turtle.Turtle<br/>Graphics"]
        DB["draw_box()"]
        MP["move_player()"]
    end
    
    FLE --> FL
    CLE --> CW
    GW --> FL
    
    FL --> TR
    CW --> TR
    TR --> DB
    TR --> MP
```

**Core Classes:**
- `FrozenLakeWapper` - Wraps FrozenLake environment with turtle graphics rendering [examples/tutorials/lesson1/gridworld.py:33-91]()
- `CliffWalkingWapper` - Wraps CliffWalking environment with custom rendering [examples/tutorials/lesson1/gridworld.py:93-169]()

**Environment Interface:**
```python
obs = env.reset()           # Initialize episode
obs, reward, done, info = env.step(action)  # Take action
env.render()                # Display current state
```

**Sources:** [examples/tutorials/lesson1/gridworld.py:1-197](), [examples/tutorials/README.md:11]()

## Lesson 2: Tabular Methods

### Overview

Lesson 2 introduces tabular reinforcement learning algorithms that maintain Q-value tables without neural networks. Two on-policy and off-policy algorithms are covered: Sarsa and Q-learning.

### Algorithm Comparison

| Algorithm | Type | Update Rule | Environment |
|-----------|------|-------------|-------------|
| Sarsa | On-policy | Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)] | CliffWalking-v0 |
| Q-learning | Off-policy | Q(s,a) ← Q(s,a) + α[r + γmax Q(s',a') - Q(s,a)] | CliffWalking-v0 |

### Sarsa Implementation Structure

```mermaid
graph TB
    subgraph "Training Script: train.py"
        Main["main()"]
        RE["run_episode(env, agent)"]
        TE["test_episode(env, agent)"]
    end
    
    subgraph "Agent: agent.py"
        SA["SarsaAgent"]
        Sample["sample(obs)<br/>ε-greedy"]
        Predict["predict(obs)<br/>greedy"]
        Learn["learn(obs, action, reward,<br/>next_obs, next_action, done)"]
        QTable["Q-table: dict"]
    end
    
    Main --> RE
    RE --> Sample
    Sample --> QTable
    RE --> Learn
    Learn --> QTable
    Main --> TE
    TE --> Predict
    Predict --> QTable
```

**Key Training Loop:**
[examples/tutorials/lesson2/sarsa/train.py:24-45]() implements the Sarsa training loop:
1. Reset environment and sample initial action
2. Execute action, observe next state and reward
3. Sample next action from next state
4. Update Q-table using Sarsa rule: `Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]`
5. Advance to next state and action

**Q-learning Difference:**
[examples/tutorials/lesson2/q_learning/train.py:24-43]() shows Q-learning updates the Q-table using the maximum Q-value of the next state, making it off-policy:
- Sarsa: Uses actual next action `a'` sampled from policy
- Q-learning: Uses `max_a Q(s', a)` regardless of policy

**Homework Assignments:**
- Apply Sarsa to FrozenLake environment: [examples/tutorials/homework/lesson2/sarsa_frozenlake/train.py]()
- Apply Q-learning to FrozenLake environment: [examples/tutorials/homework/lesson2/q_learning_frozenlake/train.py]()

**Sources:** [examples/tutorials/lesson2/sarsa/train.py:1-94](), [examples/tutorials/lesson2/q_learning/train.py:1-92](), [examples/tutorials/README.md:12-14]()

## Lesson 3: Deep Q-Network (DQN)

### Overview

Lesson 3 introduces neural network function approximation with DQN, the first deep RL algorithm. This lesson demonstrates PARL's three-layer abstraction (Model-Algorithm-Agent) for the first time.

### PARL Framework Integration

```mermaid
graph TB
    subgraph "Training Script: train.py"
        TS["main()"]
        RP["ReplayMemory(MEMORY_SIZE)"]
        RE["run_episode(env, agent, rpm)"]
        Eval["evaluate(env, agent)"]
    end
    
    subgraph "Agent: agent.py"
        A["Agent(algorithm, obs_dim, act_dim)"]
        AS["sample(obs)<br/>ε-greedy exploration"]
        AP["predict(obs)<br/>greedy action"]
        AL["learn(obs, action, reward,<br/>next_obs, done)"]
    end
    
    subgraph "Algorithm: algorithm.py or parl.algorithms.DQN"
        DQN["DQN(model, gamma, lr)"]
        DQNLearn["learn()<br/>Compute TD loss"]
        DQNPredict["predict()<br/>Forward pass"]
        DQNSync["sync_target()<br/>Update target network"]
    end
    
    subgraph "Model: model.py"
        M["Model(act_dim)"]
        MV["value(obs)<br/>Q-network forward"]
    end
    
    TS --> RP
    TS --> RE
    RE --> AS
    AS --> AP
    RE --> AL
    AL --> DQNLearn
    
    A --> DQN
    DQN --> M
    DQNLearn --> MV
    DQNPredict --> MV
    
    RP -.->|"sample batch"| AL
```

**Three-Layer Abstraction:**

1. **Model Layer** [examples/tutorials/lesson3/dqn/model.py]() - Defines the neural network architecture:
   - Inherits from `parl.Model`
   - Implements `value(obs)` method that returns Q-values for all actions

2. **Algorithm Layer** [examples/tutorials/lesson3/dqn/algorithm.py]() - Implements DQN learning logic:
   - Can use custom implementation or `parl.algorithms.DQN`
   - Manages target network synchronization
   - Computes TD error: `(r + γ·max Q_target(s', a) - Q(s, a))²`

3. **Agent Layer** [examples/tutorials/lesson3/dqn/agent.py]() - Handles environment interaction:
   - Implements ε-greedy exploration
   - Manages exploration decay
   - Interfaces between algorithm and environment

**Sources:** [examples/tutorials/lesson3/dqn/train.py:1-138](), [examples/tutorials/README.md:15-17]()

### Training Configuration

Key hyperparameters from [examples/tutorials/lesson3/dqn/train.py:37-42]():

```
LEARN_FREQ = 5              # Train every 5 steps
MEMORY_SIZE = 20000         # Replay buffer capacity
MEMORY_WARMUP_SIZE = 200    # Pre-fill buffer before training
BATCH_SIZE = 32             # Batch size for learning
LEARNING_RATE = 0.001       # Optimizer learning rate
GAMMA = 0.99                # Discount factor
```

### Experience Replay Mechanism

```mermaid
sequenceDiagram
    participant E as Environment
    participant A as Agent
    participant R as ReplayMemory
    participant Alg as DQN Algorithm
    
    Note over E,Alg: Episode Execution
    E->>A: obs
    A->>A: sample(obs) → action
    A->>E: step(action)
    E->>A: next_obs, reward, done
    A->>R: append((obs, action, reward, next_obs, done))
    
    alt len(rpm) > MEMORY_WARMUP_SIZE
        Note over A,Alg: Training Step
        A->>R: sample(BATCH_SIZE)
        R->>A: batch experiences
        A->>Alg: learn(batch_obs, batch_action, batch_reward, batch_next_obs, batch_done)
        Alg->>Alg: Compute TD loss
        Alg->>Alg: Backpropagate gradients
    end
```

The `ReplayMemory` class [examples/tutorials/lesson3/dqn/replay_memory.py]() stores transitions and samples random batches, breaking temporal correlations in training data.

**Homework Assignment:**
Apply DQN to MountainCar-v0 environment: [examples/tutorials/homework/lesson3/dqn_mountaincar/train.py]()

**Sources:** [examples/tutorials/lesson3/dqn/train.py:46-68](), [examples/tutorials/lesson3/dqn/train.py:89-133]()

## Lesson 4: Policy Gradient

### Overview

Lesson 4 shifts from value-based methods (DQN) to policy-based methods using the REINFORCE algorithm (also called vanilla Policy Gradient). This directly optimizes the policy rather than learning action values.

### Policy Gradient Architecture

```mermaid
graph TB
    subgraph "train.py"
        Main["main()"]
        RunEp["run_episode(env, agent)<br/>Collect trajectory"]
        CalcRTG["calc_reward_to_go(reward_list)<br/>Compute returns"]
        Evaluate["evaluate(env, agent)<br/>Test performance"]
    end
    
    subgraph "Agent"
        PGAgent["Agent(algorithm, obs_dim, act_dim)"]
        AgentSample["sample(obs)<br/>Sample from policy"]
        AgentPredict["predict(obs)<br/>Argmax action"]
        AgentLearn["learn(batch_obs, batch_action, batch_reward)"]
    end
    
    subgraph "Algorithm"
        PGAlg["PolicyGradient(model, lr)<br/>parl.algorithms or custom"]
        PGLearn["learn()<br/>Policy gradient update"]
    end
    
    subgraph "Model"
        PGModel["Model(act_dim)"]
        Policy["policy(obs)<br/>Output action probabilities"]
    end
    
    Main --> RunEp
    RunEp --> AgentSample
    RunEp --> CalcRTG
    Main --> AgentLearn
    AgentLearn --> PGLearn
    PGLearn --> Policy
    
    PGAgent --> PGAlg
    PGAlg --> PGModel
```

**Key Concepts:**

1. **Trajectory Collection** [examples/tutorials/lesson4/policy_gradient/train.py:40-53]():
   - Collect complete episode: observations, actions, rewards
   - No experience replay (on-policy algorithm)
   - Sample actions from stochastic policy

2. **Return Calculation** [examples/tutorials/lesson4/policy_gradient/train.py:74-78]():
   - Compute discounted return-to-go: `G_t = r_t + γ·r_{t+1} + γ²·r_{t+2} + ...`
   - Backward pass through rewards: `G_i = r_i + γ·G_{i+1}`

3. **Policy Gradient Update**:
   - Loss: `-log π(a|s) · G_t` for each (state, action, return) triple
   - Maximizes expected return by increasing probability of high-return actions

**Training Loop Pattern:**
[examples/tutorials/lesson4/policy_gradient/train.py:99-113]() shows the policy gradient training pattern:
```python
for episode in range(1000):
    # Collect trajectory
    obs_list, action_list, reward_list = run_episode(env, agent)
    
    # Compute returns
    batch_reward = calc_reward_to_go(reward_list)
    
    # Update policy
    agent.learn(batch_obs, batch_action, batch_reward)
    
    # Periodic evaluation
    if episode % 100 == 0:
        evaluate(env, agent)
```

**Homework Assignment:**
Apply Policy Gradient to Atari Pong with image preprocessing: [examples/tutorials/homework/lesson4/policy_gradient_pong/train.py]()

This homework demonstrates image preprocessing [examples/tutorials/homework/lesson4/policy_gradient_pong/train.py:75-82]():
- Crop to region of interest: `[35:195]`
- Downsample by 2x
- Convert to binary (background vs. objects)
- Flatten to 1D vector

**Sources:** [examples/tutorials/lesson4/policy_gradient/train.py:1-120](), [examples/tutorials/README.md:18-20](), [examples/tutorials/homework/lesson4/policy_gradient_pong/train.py:39-53]()

## Lesson 5: Continuous Control with DDPG

### Overview

Lesson 5 introduces continuous action spaces using Deep Deterministic Policy Gradient (DDPG), an actor-critic algorithm that combines policy gradients with Q-learning principles.

### DDPG Architecture

```mermaid
graph TB
    subgraph "Model Components"
        ActorModel["Actor Network<br/>policy(obs)"]
        CriticModel["Critic Network<br/>value(obs, action)"]
        TargetActor["Target Actor<br/>τ soft update"]
        TargetCritic["Target Critic<br/>τ soft update"]
    end
    
    subgraph "DDPG Algorithm"
        DDPGAlg["DDPG(model, gamma, tau, actor_lr, critic_lr)"]
        PredictAction["predict(obs)<br/>Deterministic policy"]
        LearnCritic["learn() - Critic Update<br/>Minimize (r + γQ_target(s',μ(s')) - Q(s,a))²"]
        LearnActor["learn() - Actor Update<br/>Maximize Q(s, μ(s))"]
        SyncTarget["sync_target()<br/>Soft update: θ' ← τθ + (1-τ)θ'"]
    end
    
    subgraph "Agent"
        DDPGAgent["Agent(algorithm, obs_dim, act_dim)"]
        AddNoise["predict() + noise<br/>Exploration"]
    end
    
    DDPGAgent --> DDPGAlg
    DDPGAlg --> ActorModel
    DDPGAlg --> CriticModel
    DDPGAlg --> TargetActor
    DDPGAlg --> TargetCritic
    
    AddNoise --> PredictAction
    LearnCritic --> CriticModel
    LearnActor --> ActorModel
```

**Key Differences from DQN:**

| Aspect | DQN | DDPG |
|--------|-----|------|
| Action Space | Discrete | Continuous |
| Architecture | Single Q-network | Actor + Critic networks |
| Policy | Derived from Q-values | Explicit policy network |
| Exploration | ε-greedy | Gaussian noise on actions |
| Target Networks | Single target Q-network | Target actor + target critic |

**Sources:** [examples/tutorials/lesson5/ddpg/train.py:1-137](), [examples/tutorials/README.md:21-22]()

### Training Configuration

Key hyperparameters from [examples/tutorials/lesson5/ddpg/train.py:36-45]():

```
ACTOR_LR = 1e-3         # Actor network learning rate
CRITIC_LR = 1e-3        # Critic network learning rate
GAMMA = 0.99            # Discount factor
TAU = 0.001             # Soft update coefficient
MEMORY_SIZE = 1e6       # Larger replay buffer for continuous control
MEMORY_WARMUP_SIZE = MEMORY_SIZE // 20
BATCH_SIZE = 128        # Larger batch size
REWARD_SCALE = 0.1      # Scale rewards for stability
NOISE = 0.05            # Action noise variance
```

### Action Noise and Exploration

[examples/tutorials/lesson5/ddpg/train.py:56-59]() shows exploration through additive Gaussian noise:
```python
action = agent.predict(batch_obs)
# Add exploration noise, clip to [-1.0, 1.0]
action = np.clip(np.random.normal(action, NOISE), -1.0, 1.0)
```

The noise is removed during evaluation [examples/tutorials/lesson5/ddpg/train.py:89-90]():
```python
action = agent.predict(batch_obs)
action = np.clip(action, -1.0, 1.0)  # No noise
```

### Continuous CartPole Environment

The tutorial uses a custom continuous version of CartPole [examples/tutorials/lesson5/ddpg/env.py]() where:
- Action space: continuous force in `[-1, 1]`
- Original CartPole has discrete actions (left/right)
- Demonstrates action space modification

**Homework Assignment:**
Apply DDPG to quadrotor hovering control: [examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py]()

This homework uses the RLSchool library [examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py:34]():
```python
from rlschool import make_env
env = make_env("Quadrotor", task="hovering_control")
```

It also demonstrates action mapping [examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py:51-66]() from model output `[-1, 1]` to environment action bounds.

**Sources:** [examples/tutorials/lesson5/ddpg/train.py:48-77](), [examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py:69-97]()

## Common Training Patterns

### Episode Execution Pattern

All tutorials follow a consistent episode execution pattern:

```mermaid
flowchart TD
    Start["Episode Start<br/>obs = env.reset()"]
    Sample["Sample Action<br/>agent.sample(obs) or agent.predict(obs)"]
    Step["Environment Step<br/>next_obs, reward, done, _ = env.step(action)"]
    Store["Store Experience<br/>(obs, action, reward, next_obs, done)"]
    Learn{"Train Condition<br/>buffer size, frequency"}
    Update["Update Model<br/>agent.learn(batch)"]
    Advance["Advance State<br/>obs = next_obs"]
    Done{"Episode Done?"}
    
    Start --> Sample
    Sample --> Step
    Step --> Store
    Store --> Learn
    Learn -->|Yes| Update
    Learn -->|No| Advance
    Update --> Advance
    Advance --> Done
    Done -->|No| Sample
    Done -->|Yes| End["Episode End<br/>Return total_reward"]
```

### Evaluation Pattern

All tutorials implement similar evaluation functions [examples/tutorials/lesson3/dqn/train.py:72-86](), [examples/tutorials/lesson4/policy_gradient/train.py:57-71](), [examples/tutorials/lesson5/ddpg/train.py:81-103]():

```python
def evaluate(env, agent, render=False):
    eval_reward = []
    for i in range(5):  # Run 5 test episodes
        obs = env.reset()
        episode_reward = 0
        while True:
            action = agent.predict(obs)  # No exploration
            obs, reward, done, _ = env.step(action)
            episode_reward += reward
            if render:
                env.render()
            if done:
                break
        eval_reward.append(episode_reward)
    return np.mean(eval_reward)  # Average reward
```

**Sources:** [examples/tutorials/lesson3/dqn/train.py:72-86](), [examples/tutorials/lesson4/policy_gradient/train.py:57-71](), [examples/tutorials/lesson5/ddpg/train.py:81-103]()

## Framework Version Comparison

### Static Graph (Fluid) vs Dynamic Graph

| Aspect | Static Graph Version | Dynamic Graph Version |
|--------|---------------------|----------------------|
| Directory | `examples/tutorials/` | `examples/tutorials/parl2_dygraph/` |
| PaddlePaddle | 1.8.5 (Fluid API) | 2.2.0 (Imperative) |
| PARL | 1.3.1 or 1.4 | 2.0.3 |
| Graph Construction | Define-then-run | Define-by-run |
| Debugging | More difficult | Easier (Pythonic) |
| Code Style | Requires `fluid.layers` | Native Python operations |
| Recommended For | Legacy projects | New projects |

**Migration Notes:**
- Lesson 1 and 2 (tabular methods) are identical in both versions - no neural networks involved
- Lessons 3-5 have separate implementations for static and dynamic graph
- Dynamic graph version is more intuitive for beginners [examples/tutorials/parl2_dygraph/README.md:1-2]()

**Sources:** [examples/tutorials/README.md:1-6](), [examples/tutorials/parl2_dygraph/README.md:1-14]()

## Running the Examples

### Basic Execution

All examples follow the same execution pattern:
```bash
cd examples/tutorials/lesson<N>/<algorithm>
python train.py
```

For example:
```bash
cd examples/tutorials/lesson3/dqn
python train.py
```

### Version Checking

All training scripts include version assertions [examples/tutorials/lesson3/dqn/train.py:17-23]() to prevent compatibility issues:
```python
assert paddle.__version__ == "1.8.5", "[Version WARNING] ..."
assert parl.__version__ == "1.3.1" or parl.__version__ == "1.4", "[Version WARNING] ..."
assert gym.__version__ == "0.18.0", "[Version WARNING] ..."
```

### Model Persistence

Examples demonstrate model saving and loading [examples/tutorials/lesson3/dqn/train.py:132-133]():
```python
# Save after training
agent.save('./dqn_model.ckpt')

# Load for inference
agent.restore('./dqn_model.ckpt')
```

**Sources:** [examples/tutorials/lesson3/dqn/train.py:17-23](), [examples/tutorials/lesson3/dqn/train.py:108-110](), [examples/tutorials/lesson3/dqn/train.py:132-133]()

## Summary of Tutorial Progression

The beginner tutorials provide a complete learning path:

1. **Lesson 1** - Environment interface and rendering foundations
2. **Lesson 2** - Tabular RL without neural networks (Sarsa, Q-learning)
3. **Lesson 3** - First deep RL algorithm (DQN), introduces Model-Algorithm-Agent abstraction
4. **Lesson 4** - Policy-based methods (Policy Gradient), on-policy learning
5. **Lesson 5** - Actor-critic methods (DDPG), continuous action spaces

Each lesson includes:
- Main example solving a standard environment
- Homework assignment applying the algorithm to a different environment
- Complete runnable code with hyperparameter configurations
- Version checks and dependency management

For more complex scenarios including distributed training, multi-agent coordination, and advanced algorithms like PPO, SAC, and TD3, proceed to [Advanced Algorithm Tutorials](#5.2).

**Sources:** [examples/tutorials/README.md:8-23]()

---

# Page: Advanced Algorithm Tutorials

# Advanced Algorithm Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/IMPALA/actor.py](examples/IMPALA/actor.py)
- [examples/IMPALA/atari_agent.py](examples/IMPALA/atari_agent.py)
- [examples/IMPALA/atari_model.py](examples/IMPALA/atari_model.py)
- [examples/IMPALA/impala_config.py](examples/IMPALA/impala_config.py)
- [examples/IMPALA/train.py](examples/IMPALA/train.py)
- [examples/tutorials/README.md](examples/tutorials/README.md)
- [examples/tutorials/homework/lesson2/q_learning_frozenlake/train.py](examples/tutorials/homework/lesson2/q_learning_frozenlake/train.py)
- [examples/tutorials/homework/lesson2/sarsa_frozenlake/train.py](examples/tutorials/homework/lesson2/sarsa_frozenlake/train.py)
- [examples/tutorials/homework/lesson3/dqn_mountaincar/train.py](examples/tutorials/homework/lesson3/dqn_mountaincar/train.py)
- [examples/tutorials/homework/lesson4/policy_gradient_pong/train.py](examples/tutorials/homework/lesson4/policy_gradient_pong/train.py)
- [examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py](examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py)
- [examples/tutorials/lesson1/gridworld.py](examples/tutorials/lesson1/gridworld.py)
- [examples/tutorials/lesson2/q_learning/train.py](examples/tutorials/lesson2/q_learning/train.py)
- [examples/tutorials/lesson2/sarsa/train.py](examples/tutorials/lesson2/sarsa/train.py)
- [examples/tutorials/lesson3/dqn/train.py](examples/tutorials/lesson3/dqn/train.py)
- [examples/tutorials/lesson4/policy_gradient/train.py](examples/tutorials/lesson4/policy_gradient/train.py)
- [examples/tutorials/lesson5/ddpg/train.py](examples/tutorials/lesson5/ddpg/train.py)
- [examples/tutorials/parl2_dygraph/README.md](examples/tutorials/parl2_dygraph/README.md)
- [examples/tutorials/parl2_dygraph/requirements.txt](examples/tutorials/parl2_dygraph/requirements.txt)
- [examples/tutorials/requirements.txt](examples/tutorials/requirements.txt)
- [parl/algorithms/paddle/__init__.py](parl/algorithms/paddle/__init__.py)
- [parl/algorithms/paddle/impala/__init__.py](parl/algorithms/paddle/impala/__init__.py)
- [parl/algorithms/paddle/impala/impala.py](parl/algorithms/paddle/impala/impala.py)
- [parl/algorithms/paddle/impala/tests/vtrace_test_paddle.py](parl/algorithms/paddle/impala/tests/vtrace_test_paddle.py)
- [parl/algorithms/paddle/impala/vtrace.py](parl/algorithms/paddle/impala/vtrace.py)

</details>



## Purpose and Scope

This page provides tutorials for advanced reinforcement learning algorithms that go beyond basic tabular methods and simple value-based approaches. The material assumes familiarity with the fundamentals covered in [Beginner Tutorials](#5.1) and focuses on three key areas:

1. **Continuous Control** - Algorithms for environments with continuous action spaces using DDPG
2. **Distributed Training** - Scalable actor-learner architectures using IMPALA with XPARL
3. **Multi-Agent Scenarios** - Coordinated learning with multiple agents (see [Multi-Agent Algorithms](#4.2) for implementation details)

These tutorials demonstrate production-level patterns including experience replay, soft target updates, distributed sampling, and V-trace off-policy correction.

---

## Tutorial Organization

The advanced tutorials are organized into lessons that progressively introduce complex concepts:

| Lesson | Topic | Environment | Algorithm | Key Concepts |
|--------|-------|-------------|-----------|--------------|
| Lesson 5 | Continuous Control | ContinuousCartPole | DDPG | Actor-critic, continuous actions, target networks |
| Lesson 5 Homework | Quadrotor Control | RLSchool Quadrotor | DDPG | High-dimensional continuous control, action mapping |
| IMPALA Example | Distributed RL | Atari (Pong) | IMPALA | Actor-learner separation, V-trace, remote execution |

**Sources:** [examples/tutorials/README.md:1-48](), [examples/tutorials/parl2_dygraph/README.md:1-38]()

---

## Continuous Control with DDPG (Lesson 5)

### Algorithm Overview

Deep Deterministic Policy Gradient (DDPG) extends actor-critic methods to continuous action spaces. The algorithm maintains four networks:

```mermaid
graph LR
    subgraph "DDPG Components"
        ActorNet["Actor Network<br/>π(s) → a"]
        CriticNet["Critic Network<br/>Q(s,a) → value"]
        TargetActor["Target Actor<br/>π'(s) → a"]
        TargetCritic["Target Critic<br/>Q'(s,a) → value"]
    end
    
    ActorNet -.->|"soft update (τ)"| TargetActor
    CriticNet -.->|"soft update (τ)"| TargetCritic
    
    ActorNet -->|"deterministic action"| Env["Environment"]
    Env -->|"s, r, s'"| ReplayMemory["ReplayMemory"]
    ReplayMemory -->|"batch sample"| CriticNet
    CriticNet -->|"TD error"| ActorNet
```

**Diagram: DDPG Network Architecture**

The actor produces deterministic actions, which are perturbed with noise during training for exploration. The critic evaluates state-action pairs using temporal difference learning with soft target updates.

**Sources:** [examples/tutorials/lesson5/ddpg/train.py:1-137](), [examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py:1-164]()

### Lesson 5 Structure: ContinuousCartPole

The basic DDPG tutorial in `examples/tutorials/lesson5/ddpg/` demonstrates continuous control on a modified CartPole environment:

```mermaid
graph TB
    subgraph "Training Loop"
        Train["train.py<br/>Main script"]
        Agent["agent.Agent<br/>Environment interaction"]
        Algorithm["algorithm.DDPG<br/>Learning logic"]
        Model["model.Model<br/>Actor + Critic networks"]
    end
    
    subgraph "Environment"
        Env["env.ContinuousCartPoleEnv<br/>Continuous action version"]
    end
    
    subgraph "Experience Management"
        RPM["replay_memory.ReplayMemory<br/>Experience buffer"]
    end
    
    Train -->|"instantiates"| Agent
    Agent -->|"wraps"| Algorithm
    Algorithm -->|"uses"| Model
    
    Train -->|"creates"| RPM
    Train -->|"interacts"| Env
    
    Agent <-->|"obs, action"| Env
    Train -->|"stores transitions"| RPM
    RPM -->|"sample batch"| Agent
```

**Diagram: DDPG Tutorial Code Structure**

#### Key Implementation Details

The training script [examples/tutorials/lesson5/ddpg/train.py:1-137]() follows this pattern:

1. **Hyperparameters** [examples/tutorials/lesson5/ddpg/train.py:36-45]():
   - `ACTOR_LR = 1e-3` - Actor network learning rate
   - `CRITIC_LR = 1e-3` - Critic network learning rate
   - `TAU = 0.001` - Soft update coefficient
   - `NOISE = 0.05` - Action noise variance for exploration
   - `REWARD_SCALE = 0.1` - Reward scaling factor

2. **Episode Execution** [examples/tutorials/lesson5/ddpg/train.py:48-77]():
   - Action selection with exploration noise: `action = np.clip(np.random.normal(action, NOISE), -1.0, 1.0)`
   - Experience storage: `rpm.append((obs, action, REWARD_SCALE * reward, next_obs, done))`
   - Periodic learning every 5 steps when replay memory is sufficiently populated

3. **Evaluation** [examples/tutorials/lesson5/ddpg/train.py:81-103]():
   - Deterministic policy (no noise)
   - 5 episodes averaged for stability

**Sources:** [examples/tutorials/lesson5/ddpg/train.py:36-137]()

### Lesson 5 Homework: Quadrotor Control

The homework extends DDPG to a more challenging continuous control task using the RLSchool quadrotor environment:

#### Action Mapping

The quadrotor task requires mapping model outputs from `[-1, 1]` to the environment's action bounds:

```python
# From examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py:51-66
def action_mapping(model_output_act, low_bound, high_bound):
    """ Map model output from [-1,1] to [low_bound, high_bound] """
    assert high_bound > low_bound
    action = low_bound + (model_output_act - (-1.0)) * (
        (high_bound - low_bound) / 2.0)
    action = np.clip(action, low_bound, high_bound)
    return action
```

This pattern is critical for continuous control tasks where different actuators have different ranges.

#### Training Configuration

The quadrotor task uses different hyperparameters [examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py:39-48]():

| Parameter | Value | Reason |
|-----------|-------|--------|
| `GAMMA` | 0.99 | Standard discount for long-horizon tasks |
| `TAU` | 0.001 | Slow target network updates for stability |
| `BATCH_SIZE` | 256 | Larger batches for high-dimensional state |
| `MEMORY_SIZE` | 1e6 | Large replay buffer for diverse experiences |
| `REWARD_SCALE` | 0.01 | Smaller scaling for sensitive flight control |

**Sources:** [examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py:39-164]()

---

## Distributed Training with IMPALA

### Actor-Learner Architecture

IMPALA (Importance Weighted Actor-Learner Architecture) separates experience generation (Actors) from learning (Learner) to enable massive parallelization:

```mermaid
graph TB
    subgraph "Learner Process (GPU)"
        Learner["Learner<br/>train.py"]
        LearnThread["Learn Thread<br/>run_learn()"]
        LogMetrics["Log Thread<br/>log_metrics()"]
        SampleQueue["sample_data_queue<br/>Queue(maxsize=8)"]
    end
    
    subgraph "Remote Actors (CPUs) via XPARL"
        Actor1["@parl.remote_class<br/>Actor 1"]
        Actor2["@parl.remote_class<br/>Actor 2"]
        ActorN["@parl.remote_class<br/>Actor N"]
        
        VectorEnv1["VectorEnv<br/>5 envs"]
        VectorEnv2["VectorEnv<br/>5 envs"]
        VectorEnvN["VectorEnv<br/>5 envs"]
    end
    
    subgraph "Parameter Synchronization"
        CacheParams["cache_params<br/>Learner weights"]
        ParamsLock["params_lock<br/>Threading lock"]
    end
    
    Actor1 --> VectorEnv1
    Actor2 --> VectorEnv2
    ActorN --> VectorEnvN
    
    VectorEnv1 -.->|"sample()"| Actor1
    VectorEnv2 -.->|"sample()"| Actor2
    VectorEnvN -.->|"sample()"| ActorN
    
    Actor1 -->|"batch data"| SampleQueue
    Actor2 -->|"batch data"| SampleQueue
    ActorN -->|"batch data"| SampleQueue
    
    SampleQueue -->|"training batch"| LearnThread
    LearnThread -->|"update"| CacheParams
    
    CacheParams -.->|"set_weights()"| Actor1
    CacheParams -.->|"set_weights()"| Actor2
    CacheParams -.->|"set_weights()"| ActorN
    
    ParamsLock -->|"protects"| CacheParams
```

**Diagram: IMPALA Distributed Architecture**

The key insight is that Actors use slightly stale parameters to generate experiences, while the Learner continuously updates on GPU. V-trace correction handles the off-policy nature of this setup.

**Sources:** [examples/IMPALA/train.py:1-265](), [examples/IMPALA/actor.py:1-106]()

### Configuration and Setup

The IMPALA configuration [examples/IMPALA/impala_config.py:15-46]() defines the distributed setup:

```python
config = {
    'experiment_name': 'Pong',
    'master_address': 'localhost:8010',      # XPARL master
    'env_name': 'PongNoFrameskip-v4',
    'env_dim': 42,                            # Downsampled image size
    'actor_num': 32,                          # Parallel actors
    'env_num': 5,                             # Envs per actor
    'sample_batch_steps': 50,                 # Steps per sample
    'train_batch_size': 1000,                 # Learner batch size
    'gamma': 0.99,
    'lr_scheduler': [(0, 0.001), (20000, 0.0005), (40000, 0.0001)],
    'entropy_coeff_scheduler': [(0, -0.01)],
    'params_broadcast_interval': 5,           # Update actors every N samples
}
```

This configuration creates **32 actors × 5 environments = 160 parallel environments**, generating experiences at high throughput.

**Sources:** [examples/IMPALA/impala_config.py:15-46]()

### Learner Implementation

The `Learner` class [examples/IMPALA/train.py:34-253]() orchestrates distributed training:

```mermaid
graph LR
    subgraph "Learner Initialization"
        Init["__init__()"]
        CreateAgent["Create AtariAgent<br/>with IMPALA algorithm"]
        CreateSchedulers["Create PiecewiseScheduler<br/>for LR and entropy"]
        StartLearnThread["Start learn thread<br/>run_learn()"]
        CreateActors["create_actors()<br/>Connect to XPARL cluster"]
    end
    
    subgraph "Actor Sampling Threads"
        RunRemote["run_remote_sample()<br/>Per-actor thread"]
        RemoteActor["remote_actor.sample()"]
        SetWeights["remote_actor.set_weights()"]
    end
    
    subgraph "Learning Thread"
        DataLoader["paddle.io.DataLoader<br/>from queue"]
        AgentLearn["agent.learn()<br/>IMPALA update"]
        UpdateParams["Update cache_params"]
    end
    
    Init --> CreateAgent
    Init --> CreateSchedulers
    Init --> StartLearnThread
    Init --> CreateActors
    
    CreateActors --> RunRemote
    RunRemote --> RemoteActor
    RemoteActor --> SetWeights
    RemoteActor -.->|"enqueue"| DataLoader
    
    DataLoader --> AgentLearn
    AgentLearn --> UpdateParams
    UpdateParams -.->|"broadcast"| SetWeights
```

**Diagram: Learner Thread Coordination**

#### Key Components

1. **Sample Data Queue** [examples/IMPALA/train.py:37-38]():
   - Thread-safe queue with max size 8
   - Buffers experiences from remote actors
   - Prevents memory overflow from fast sampling

2. **Learn Thread** [examples/IMPALA/train.py:126-145]():
   - Runs continuously in background
   - Uses PaddlePaddle DataLoader for efficient batching
   - Aggregates samples until `train_batch_size` is reached

3. **Remote Sampling Threads** [examples/IMPALA/train.py:165-194]():
   - One thread per remote actor
   - Continuously samples and enqueues data
   - Periodically updates actor parameters with `params_broadcast_interval`

4. **Parameter Synchronization** [examples/IMPALA/train.py:182-194]():
   ```python
   # Simplified synchronization logic
   self.params_lock.acquire()
   if self.params_updated and self.cache_params_sent_cnt >= broadcast_interval:
       self.cache_params = self.agent.get_weights()
       self.cache_params_sent_cnt = 0
   self.cache_params_sent_cnt += 1
   self.params_lock.release()
   
   remote_actor.set_weights(self.cache_params)
   ```
   Uses a lock to safely update cached parameters every `broadcast_interval` samples.

**Sources:** [examples/IMPALA/train.py:34-253]()

### Actor Implementation

The `Actor` class [examples/IMPALA/actor.py:27-106]() is decorated with `@parl.remote_class` for distributed execution:

#### VectorEnv Integration

Actors use `VectorEnv` [examples/IMPALA/actor.py:32-37]() to batch multiple environments:

```python
self.envs = []
for _ in range(config['env_num']):
    env = gym.make(config['env_name'])
    env = wrap_deepmind(env, dim=config['env_dim'], obs_format='NCHW')
    self.envs.append(env)
self.vector_env = VectorEnv(self.envs)
```

This enables vectorized stepping across multiple environments in a single process.

#### Sampling Logic

The `sample()` method [examples/IMPALA/actor.py:54-91]() collects trajectories:

```python
def sample(self):
    env_sample_data = {}
    for env_id in range(self.config['env_num']):
        env_sample_data[env_id] = defaultdict(list)
    
    for i in range(self.config['sample_batch_steps']):
        actions, behaviour_logits = self.agent.sample(np.stack(self.obs_batch))
        next_obs_batch, reward_batch, done_batch, info_batch = \
                self.vector_env.step(actions)
        
        for env_id in range(self.config['env_num']):
            env_sample_data[env_id]['obs'].append(self.obs_batch[env_id])
            env_sample_data[env_id]['actions'].append(actions[env_id])
            env_sample_data[env_id]['behaviour_logits'].append(
                behaviour_logits[env_id])
            env_sample_data[env_id]['rewards'].append(reward_batch[env_id])
            env_sample_data[env_id]['dones'].append(done_batch[env_id])
```

Returns a batch of shape `[env_num * sample_batch_steps, ...]`, which is sent to the Learner.

**Sources:** [examples/IMPALA/actor.py:27-106]()

### V-trace Off-Policy Correction

IMPALA uses V-trace [parl/algorithms/paddle/impala/vtrace.py:35-139]() to correct for the policy lag between actors and learner:

```mermaid
graph TB
    subgraph "V-trace Computation"
        LogRhos["log ρ = log π_target(a|s) - log π_behaviour(a|s)"]
        ClipRho["ρ̄ = clip(ρ, threshold)"]
        ClipC["c = clip(ρ, 1.0)"]
    end
    
    subgraph "Value Target Calculation"
        Delta["δ_s = ρ̄_s(r_s + γV(s') - V(s))"]
        Accumulate["v_s = V(s) + Σ γ^(t-s) Π c_i δ_t"]
    end
    
    subgraph "Policy Gradient Advantage"
        PGAdvantage["A^PG = clip(ρ, pg_threshold) * (r + γv' - V)"]
    end
    
    LogRhos --> ClipRho
    LogRhos --> ClipC
    ClipRho --> Delta
    Delta --> Accumulate
    Accumulate --> PGAdvantage
```

**Diagram: V-trace Importance Sampling Correction**

The V-trace algorithm computes:
- **ρ (rho)**: Importance sampling ratio between target and behaviour policies
- **c**: Clipped importance weights for value function updates (max 1.0)
- **ρ̄ (rho-bar)**: Clipped importance weights for temporal difference updates

**Sources:** [parl/algorithms/paddle/impala/vtrace.py:35-139](), [parl/algorithms/paddle/impala/impala.py:25-80]()

### Training Execution Flow

```mermaid
sequenceDiagram
    participant Main as train.py<br/>Main Thread
    participant Learn as Learn Thread
    participant ActorThread as Actor Threads
    participant RemoteActor as Remote Actor<br/>(XPARL)
    participant Queue as sample_data_queue
    
    Main->>Learn: Start run_learn()
    Main->>ActorThread: Create actor threads
    ActorThread->>RemoteActor: Create remote Actor
    ActorThread->>RemoteActor: set_weights(cache_params)
    
    loop Continuous Sampling
        RemoteActor->>RemoteActor: sample() in VectorEnv
        RemoteActor-->>ActorThread: batch data
        ActorThread->>Queue: enqueue batch
        
        alt Every N samples
            ActorThread->>RemoteActor: get_metrics()
        end
        
        alt params_broadcast_interval reached
            ActorThread->>ActorThread: Lock, update cache_params
        end
        
        ActorThread->>RemoteActor: set_weights(cache_params)
    end
    
    loop Continuous Learning
        Queue->>Learn: DataLoader yields batch
        Learn->>Learn: agent.learn() with V-trace
        Learn->>Learn: Mark params_updated
    end
    
    loop Every 10 seconds
        Main->>Main: log_metrics()
    end
```

**Diagram: IMPALA Training Execution Sequence**

**Sources:** [examples/IMPALA/train.py:126-265](), [examples/IMPALA/actor.py:54-106]()

### Running the IMPALA Example

To run distributed IMPALA training:

1. **Start XPARL Cluster**:
   ```bash
   xparl start --port 8010
   ```

2. **Connect Workers** (on same or different machines):
   ```bash
   xparl connect --address localhost:8010
   ```

3. **Start Learner**:
   ```bash
   cd examples/IMPALA
   python train.py
   ```

The learner will wait for the configured number of actors (`actor_num = 32`) to connect before beginning training.

**Sources:** [examples/IMPALA/impala_config.py:19](), [examples/IMPALA/train.py:150-153]()

---

## Multi-Agent Reinforcement Learning

Multi-agent scenarios involve multiple agents learning simultaneously in shared or competitive environments. The primary algorithm for this is MADDPG (Multi-Agent DDPG).

For detailed coverage of multi-agent algorithms including centralized training with decentralized execution, see [Multi-Agent Algorithms](#4.2).

Key concepts include:
- **Centralized Critic**: Access to global state during training
- **Decentralized Actors**: Each agent uses only local observations during execution
- **Joint Action Spaces**: Critic conditions on actions of all agents

**Sources:** [parl/algorithms/paddle/__init__.py:24]()

---

## Comparison: Beginner vs Advanced Tutorials

| Aspect | Beginner Tutorials ([5.1](#5.1)) | Advanced Tutorials (This Page) |
|--------|-----------------------------------|--------------------------------|
| Action Space | Discrete (tabular, DQN) | Continuous (DDPG), Discrete distributed (IMPALA) |
| Network Architecture | Single Q-network or policy network | Actor-critic with target networks |
| Experience Replay | Simple buffer (DQN) | Large-scale distributed sampling |
| Scalability | Single process | Multi-process actor-learner |
| Environments | CartPole, GridWorld | ContinuousCartPole, Quadrotor, Atari |
| Key Algorithms | Q-learning, Sarsa, DQN, Policy Gradient | DDPG, IMPALA, MADDPG |

---

## Prerequisites and Dependencies

### For DDPG Tutorials

Required packages [examples/tutorials/requirements.txt:1-6]():
- `paddlepaddle==1.8.5` (static graph version)
- `parl==1.3.1` or `parl==1.4`
- `gym==0.18.0`
- `rlschool==0.3.1` (for quadrotor homework)

Dynamic graph versions available in [examples/tutorials/parl2_dygraph/]() with updated dependencies [examples/tutorials/parl2_dygraph/requirements.txt:1-6]().

### For IMPALA Tutorial

- PaddlePaddle 2.x with dynamic graph support
- PARL 2.x with XPARL distributed features
- `atari-py` for Atari environments
- Multiple machines or CPU cores for actors

**Sources:** [examples/tutorials/requirements.txt:1-6](), [examples/tutorials/parl2_dygraph/requirements.txt:1-6]()

---

## Next Steps

After completing these advanced tutorials, explore:

- **Distributed Algorithm Implementations** ([4.3](#4.3)) - A2C, ES, and other distributed methods
- **Production Deployment** - Scaling to hundreds of actors for large-scale training
- **Custom Environments** - Adapting these patterns to domain-specific problems
- **Hyperparameter Tuning** - Using schedulers and automatic tuning for optimal performance

For distributed system details, see [Distributed Computing with XPARL](#3).

---

# Page: Utilities and Support Features

# Utilities and Support Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)
- [docs/zh_CN/Overview.md](docs/zh_CN/Overview.md)
- [docs/zh_CN/tutorial/csv_logger.md](docs/zh_CN/tutorial/csv_logger.md)
- [docs/zh_CN/xparl/example1.md](docs/zh_CN/xparl/example1.md)
- [docs/zh_CN/xparl/example2.md](docs/zh_CN/xparl/example2.md)
- [parl/utils/csv_logger.py](parl/utils/csv_logger.py)
- [parl/utils/logger.py](parl/utils/logger.py)
- [parl/utils/summary.py](parl/utils/summary.py)
- [parl/utils/tensorboard.py](parl/utils/tensorboard.py)
- [parl/utils/tests/csv_logger_test.py](parl/utils/tests/csv_logger_test.py)
- [parl/utils/tests/logger_test.py](parl/utils/tests/logger_test.py)
- [parl/utils/tests/not_import_dl_framework_test.py](parl/utils/tests/not_import_dl_framework_test.py)
- [parl/utils/utils.py](parl/utils/utils.py)
- [parl/utils/visualdl.py](parl/utils/visualdl.py)

</details>



PARL provides a comprehensive set of utility modules that enhance the development, monitoring, and debugging of reinforcement learning applications. These utilities complement the core three-layer architecture (Model, Algorithm, Agent) and the distributed XPARL system by providing essential infrastructure for logging, visualization, data management, and system information access.

## Overview

The PARL utilities are organized into three main categories, each documented in detail on dedicated child pages:

**Utility Categories:**

| Category | Purpose | Key Components | Documentation |
|----------|---------|----------------|---------------|
| **Logging and Visualization** | Track training progress, debug issues, visualize metrics | `logger`, `CSVLogger`, `summary` (TensorBoard/VisualDL) | See page [6.1](#6.1) |
| **Data Structures and Helpers** | Manage experience replay, schedule parameters, wrap environments | `ReplayMemory`, schedulers, environment wrappers | See page [6.2](#6.2) |
| **System Utilities** | Access hardware info, manage network resources, configure globals | `machine_info`, `GlobalConfig`, process management | See page [6.3](#6.3) |

### Architecture Overview

**Diagram: PARL Utilities in System Context**

```mermaid
graph TB
    subgraph "User Application Layer"
        TrainScript["Training Script<br/>(train.py)"]
    end
    
    subgraph "PARL Core Framework"
        Agent["parl.Agent"]
        Algorithm["parl.Algorithm"]
        Model["parl.Model"]
    end
    
    subgraph "Utilities Layer (parl.utils)"
        subgraph "Logging & Visualization"
            Logger["logger<br/>(logger.py)"]
            CSVLogger["CSVLogger<br/>(csv_logger.py)"]
            Summary["summary<br/>(summary.py)"]
            Tensorboard["tensorboard<br/>(tensorboard.py)"]
            VisualDL["visualdl<br/>(visualdl.py)"]
        end
        
        subgraph "Data Structures"
            ReplayMemory["ReplayMemory<br/>(replay_memory.py)"]
            Schedulers["Schedulers<br/>(scheduler.py)"]
            EnvWrappers["Environment Wrappers"]
        end
        
        subgraph "System Utilities"
            MachineInfo["machine_info<br/>(machine_info.py)"]
            GlobalConfig["GlobalConfig<br/>(globvars.py)"]
            Utils["utils<br/>(utils.py)"]
            PathUtils["path_utils<br/>(path_utils.py)"]
        end
    end
    
    subgraph "External Systems"
        FileSystem["File System<br/>(logs, checkpoints)"]
        TensorBoardUI["TensorBoard/VisualDL<br/>(Web UI)"]
        GPUDevices["GPU/XPU Devices"]
        NetworkPorts["Network Ports"]
    end
    
    TrainScript --> Agent
    TrainScript --> Logger
    TrainScript --> CSVLogger
    TrainScript --> ReplayMemory
    TrainScript --> GlobalConfig
    
    Agent --> Algorithm
    Agent --> Logger
    Agent --> ReplayMemory
    
    Algorithm --> Model
    Algorithm --> Summary
    
    Summary -.->|"tries first"| VisualDL
    Summary -.->|"falls back to"| Tensorboard
    
    Logger --> FileSystem
    CSVLogger --> FileSystem
    Tensorboard --> TensorBoardUI
    VisualDL --> TensorBoardUI
    
    MachineInfo --> GPUDevices
    MachineInfo --> NetworkPorts
    
    Utils -.->|"checks"| Model
    
    style Logger fill:#e1f5ff
    style CSVLogger fill:#e1f5ff
    style Summary fill:#e1f5ff
    style ReplayMemory fill:#fff4e1
    style MachineInfo fill:#ffe1f5
    style GlobalConfig fill:#ffe1f5
```

Sources: [parl/utils/logger.py:1-243](), [parl/utils/csv_logger.py:1-89](), [parl/utils/summary.py:1-18](), [parl/utils/tensorboard.py:1-47](), [parl/utils/visualdl.py:1-47](), [parl/utils/machine_info.py:1-175](), [parl/utils/globvars.py:1-46](), [parl/utils/utils.py:1-247]()

## Utility Module Organization

**Diagram: PARL Utils Module Structure**

```mermaid
graph TB
    subgraph "parl.utils Package"
        Init["__init__.py<br/>(Public API)"]
        
        subgraph "Logging & Visualization Modules"
            Logger["logger.py<br/>Logger, set_dir, auto_set_dir"]
            CSVLogger["csv_logger.py<br/>CSVLogger"]
            Summary["summary.py<br/>Unified visualization API"]
            Tensorboard["tensorboard.py<br/>TensorboardX wrapper"]
            VisualDL["visualdl.py<br/>VisualDL wrapper"]
        end
        
        subgraph "Data Structure Modules"
            ReplayMemory["replay_memory.py<br/>ReplayMemory"]
            Scheduler["scheduler.py<br/>Parameter schedulers"]
        end
        
        subgraph "System Utility Modules"
            MachineInfo["machine_info.py<br/>GPU, IP, port functions"]
            GlobalVars["globvars.py<br/>GlobalConfig"]
            Utils["utils.py<br/>has_func, check_version_*, kill_process"]
            PathUtils["path_utils.py<br/>format_uniform_path"]
        end
    end
    
    Init -.->|"exports"| Logger
    Init -.->|"exports"| CSVLogger
    Init -.->|"exports"| Summary
    Init -.->|"exports"| ReplayMemory
    Init -.->|"exports"| MachineInfo
    Init -.->|"exports"| GlobalVars
    
    Summary -.->|"try: import"| VisualDL
    Summary -.->|"except: import"| Tensorboard
    
    Tensorboard -.->|"uses"| Logger
    VisualDL -.->|"uses"| Logger
    Tensorboard -.->|"uses"| MachineInfo
    VisualDL -.->|"uses"| MachineInfo
```

Sources: [parl/utils/logger.py:1-243](), [parl/utils/csv_logger.py:1-89](), [parl/utils/summary.py:1-18](), [parl/utils/tensorboard.py:1-47](), [parl/utils/visualdl.py:1-47](), [parl/utils/machine_info.py:1-175](), [parl/utils/globvars.py:1-46](), [parl/utils/utils.py:1-247](), [parl/utils/path_utils.py:1-27]()

### Key Utility Modules

The `parl.utils` package exposes utility functions and classes through its public API. Below is a high-level overview of each module category:

#### Logging and Visualization

**Module Files:** [parl/utils/logger.py:1-243](), [parl/utils/csv_logger.py:1-89](), [parl/utils/summary.py:1-18]()

- **`logger`**: Thread-safe logger with colored output, automatic directory management, and level-based filtering
- **`CSVLogger`**: Export experiment metrics to CSV files for external analysis
- **`summary`**: Unified API that automatically selects between VisualDL and TensorBoard

The summary module implements a try-except fallback pattern: it attempts to import VisualDL first [parl/utils/summary.py:15-18](), and if that fails, falls back to TensorBoard integration.

**For detailed documentation, see [Logging and Visualization](#6.1)**

#### Data Structures and Helpers

- **`ReplayMemory`**: Experience replay buffer for off-policy algorithms
- **Schedulers**: Parameter scheduling utilities (e.g., learning rate decay)
- **Environment Wrappers**: Utilities for preprocessing observations and rewards

These utilities are essential for implementing RL algorithms efficiently, particularly for managing experience replay and environment interactions.

**For detailed documentation, see [Data Structures and Helpers](#6.2)**

#### System Utilities

**Module Files:** [parl/utils/machine_info.py:1-175](), [parl/utils/utils.py:1-247](), [parl/utils/globvars.py:1-46]()

- **`machine_info`**: Hardware detection (GPU count, XPU availability) and network utilities (IP address, free ports)
- **`utils`**: Framework version checking, process management, environment detection
- **`GlobalConfig`**: Global configuration management with argparse integration
- **`path_utils`**: Cross-platform path formatting

These utilities provide low-level system access needed for distributed training and resource management.

**For detailed documentation, see [System Utilities](#6.3)**

## Integration with Core PARL Components

**Diagram: Utilities Supporting Core Framework**

```mermaid
graph LR
    subgraph "Training Loop"
        TrainScript["train.py"]
    end
    
    subgraph "Core RL Components"
        Agent["parl.Agent"]
        Algorithm["parl.Algorithm"]
        Model["parl.Model"]
    end
    
    subgraph "Utility Support"
        Logger["logger"]
        Summary["summary"]
        ReplayMemory["ReplayMemory"]
        Utils["utils"]
    end
    
    TrainScript -->|"instantiates"| Agent
    TrainScript -->|"logs progress"| Logger
    TrainScript -->|"plots metrics"| Summary
    
    Agent -->|"wraps"| Algorithm
    Agent -->|"stores experience"| ReplayMemory
    
    Algorithm -->|"uses"| Model
    Algorithm -->|"logs loss"| Summary
    
    Utils -.->|"check_model_method"| Model
    Logger -.->|"provides logdir"| Summary
```

Sources: [parl/utils/logger.py:1-243](), [parl/utils/summary.py:1-18](), [parl/utils/utils.py:220-247]()

### Usage in Training Scripts

Utilities are typically imported and used at the beginning of training scripts:

```python
from parl.utils import logger, summary, CSVLogger
from parl.utils import ReplayMemory

# Setup logging
logger.set_dir('./train_log')

# Initialize data structures
rpm = ReplayMemory(max_size=100000)

# Training loop with logging
for episode in range(1000):
    # ... training code ...
    logger.info(f'Episode {episode}, Reward: {total_reward}')
    summary.add_scalar('train/reward', total_reward, episode)
```

For complete examples of utility usage in training scenarios, see the tutorial pages under [Tutorial Examples](#5).

## Integration with XPARL Distributed System

The utilities play a crucial role in supporting XPARL's distributed training capabilities.

**Diagram: Utilities in Distributed Training**

```mermaid
graph TB
    subgraph "Client Node"
        ClientScript["Client Script"]
        ClientLogger["logger"]
        ClientSummary["summary"]
    end
    
    subgraph "Master Node"
        Master["Master Process"]
        MasterLogger["logger"]
        MachineInfo["machine_info"]
    end
    
    subgraph "Worker Nodes"
        Worker1["Worker 1"]
        Worker2["Worker 2"]
        WorkerLogger["logger"]
        WorkerMachineInfo["machine_info"]
    end
    
    ClientScript -->|"parl.connect(ip:port)"| Master
    ClientScript -->|"writes to"| ClientLogger
    ClientScript -->|"plots metrics"| ClientSummary
    
    Master -->|"allocates resources using"| MachineInfo
    Master -->|"logs cluster status"| MasterLogger
    
    Worker1 -->|"reports resources via"| WorkerMachineInfo
    Worker2 -->|"reports resources via"| WorkerMachineInfo
    Worker1 -->|"logs task output"| WorkerLogger
    Worker2 -->|"logs task output"| WorkerLogger
    
    MachineInfo -.->|"get_ip_address()"| Master
    MachineInfo -.->|"get_free_tcp_port()"| Master
    WorkerMachineInfo -.->|"get_gpu_count()"| Worker1
    WorkerMachineInfo -.->|"get_gpu_count()"| Worker2
```

Sources: [parl/utils/machine_info.py:1-175](), [parl/utils/logger.py:1-243](), [docs/zh_CN/xparl/example1.md:1-74](), [docs/zh_CN/xparl/example2.md:1-59]()

### Key Utility Functions for Distributed Training

The utilities provide essential functionality for the XPARL distributed system:

| Utility | Function | Purpose in XPARL |
|---------|----------|------------------|
| `machine_info.get_ip_address()` | Get machine IP | Node identification and communication setup |
| `machine_info.get_free_tcp_port()` | Find available port | Avoid port conflicts when starting workers |
| `machine_info.get_gpu_count()` | Count GPUs | Resource allocation and job scheduling |
| `logger` | Logging system | Track distributed task execution and debugging |
| `summary` | Visualization | Monitor training metrics across distributed workers |
| `utils.kill_process()` | Process management | Clean up worker processes on shutdown |

For detailed information on distributed training with XPARL, refer to the [Distributed Computing with XPARL](#3) page.

## Framework Detection and Backend Selection

The utilities include framework detection mechanisms that support PARL's multi-backend architecture.

**Diagram: Framework Detection Flow**

```mermaid
graph TB
    ImportPARL["import parl"]
    
    CheckFrameworks["check_installed_framework()<br/>(utils.py)"]
    
    ImportPaddle["Try: import paddle"]
    ImportTorch["Try: import torch"]
    
    SetFlags["Set global flags:<br/>_HAS_PADDLE<br/>_HAS_FLUID<br/>_HAS_TORCH"]
    
    BackendSelection["Backend Selection<br/>(PARL_BACKEND env var)"]
    
    LoadCore["Load backend-specific<br/>core modules"]
    
    ImportPARL --> CheckFrameworks
    CheckFrameworks --> ImportPaddle
    CheckFrameworks --> ImportTorch
    CheckFrameworks --> SetFlags
    SetFlags --> BackendSelection
    BackendSelection --> LoadCore
```

Sources: [parl/utils/utils.py:69-156]()

The framework detection process:
1. **Check installed frameworks**: [parl/utils/utils.py:96-148]() - Uses multiprocessing to safely detect PaddlePaddle and PyTorch
2. **Set global flags**: [parl/utils/utils.py:64-66]() - Sets `_HAS_PADDLE`, `_HAS_FLUID`, `_HAS_TORCH`
3. **Select backend**: Based on `PARL_BACKEND` environment variable or auto-detection
4. **Load appropriate core**: Import backend-specific Model, Algorithm, Agent implementations

This allows PARL to adapt to whatever deep learning framework the user has installed, or to run without any framework (useful for XPARL-only usage).

## Summary

PARL's utility and support features provide a comprehensive toolkit for reinforcement learning development, offering:

1. **Logging and Visualization**: Record training progress and visualize metrics
2. **System Information**: Access hardware and network details
3. **Configuration Management**: Maintain application settings
4. **Path Handling**: Deal with cross-platform file paths
5. **General Utilities**: Support various framework features

These utilities form the infrastructure that supports the core reinforcement learning algorithms, enabling efficient development, monitoring, and debugging of PARL applications.

For more specific information about logging and monitoring in PARL, see the [Logging and Monitoring](#6.1) page.

---

# Page: Logging and Visualization

# Logging and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)
- [docs/zh_CN/Overview.md](docs/zh_CN/Overview.md)
- [docs/zh_CN/tutorial/csv_logger.md](docs/zh_CN/tutorial/csv_logger.md)
- [docs/zh_CN/xparl/example1.md](docs/zh_CN/xparl/example1.md)
- [docs/zh_CN/xparl/example2.md](docs/zh_CN/xparl/example2.md)
- [parl/utils/csv_logger.py](parl/utils/csv_logger.py)
- [parl/utils/logger.py](parl/utils/logger.py)
- [parl/utils/summary.py](parl/utils/summary.py)
- [parl/utils/tensorboard.py](parl/utils/tensorboard.py)
- [parl/utils/tests/csv_logger_test.py](parl/utils/tests/csv_logger_test.py)
- [parl/utils/tests/logger_test.py](parl/utils/tests/logger_test.py)
- [parl/utils/tests/not_import_dl_framework_test.py](parl/utils/tests/not_import_dl_framework_test.py)
- [parl/utils/utils.py](parl/utils/utils.py)
- [parl/utils/visualdl.py](parl/utils/visualdl.py)

</details>



## Purpose and Scope

This page documents PARL's logging and visualization utilities, which provide facilities for tracking experiments, recording metrics, and monitoring training progress. The system consists of three main components:

1. **Logger System** - Colored console and file logging with automatic directory management
2. **Visualization Integration** - TensorBoard/VisualDL support for plotting training curves
3. **CSV Logger** - Structured metric output to CSV files

For information about cluster monitoring and distributed system debugging, see [Cluster Monitoring](#3.4).

---

## System Architecture

The logging and visualization system provides a unified interface for experiment tracking across different output formats:

```mermaid
graph TB
    subgraph "User Code"
        TrainScript["Training Script"]
    end
    
    subgraph "Logging System parl/utils/logger.py"
        LoggerAPI["Logger API<br/>info, warning, error, debug"]
        LogDir["LOG_DIR<br/>Global Directory"]
        FileHandler["_FILE_HANDLER<br/>File Writer"]
        StdoutHandler["StreamHandler<br/>Console Output"]
        Formatter["_Formatter<br/>Colored Output"]
    end
    
    subgraph "Visualization System parl/utils/summary.py"
        SummaryAPI["Summary API<br/>add_scalar, add_histogram"]
        BackendSelector["Import Strategy<br/>VisualDL → TensorBoard"]
        VisualDL["parl/utils/visualdl.py<br/>LogWriter"]
        TensorBoard["parl/utils/tensorboard.py<br/>SummaryWriter"]
    end
    
    subgraph "CSV Logging parl/utils/csv_logger.py"
        CSVLogger["CSVLogger<br/>log_dict"]
        CSVFile["CSV File<br/>Structured Output"]
    end
    
    subgraph "Output Destinations"
        Console["Console<br/>Colored Text"]
        LogFile["log.log<br/>Plain Text"]
        TBFiles["TensorBoard Files<br/>Binary Format"]
        VDLFiles["VisualDL Files<br/>Binary Format"]
        CSVOutput["CSV Files<br/>Tabular Data"]
    end
    
    TrainScript --> LoggerAPI
    TrainScript --> SummaryAPI
    TrainScript --> CSVLogger
    
    LoggerAPI --> LogDir
    LogDir --> FileHandler
    LoggerAPI --> StdoutHandler
    FileHandler --> Formatter
    StdoutHandler --> Formatter
    
    SummaryAPI --> BackendSelector
    BackendSelector --> VisualDL
    BackendSelector --> TensorBoard
    
    CSVLogger --> CSVFile
    
    Formatter --> Console
    FileHandler --> LogFile
    VisualDL --> VDLFiles
    TensorBoard --> TBFiles
    CSVFile --> CSVOutput
```

**Sources:** [parl/utils/logger.py](), [parl/utils/summary.py:1-19](), [parl/utils/tensorboard.py:1-47](), [parl/utils/visualdl.py:1-47](), [parl/utils/csv_logger.py:1-89]()

---

## Logger System

The logger system provides colored, thread-safe logging to both console and files. It is implemented as a singleton global logger instance.

### Basic Usage

The logger is imported and used directly via module-level functions:

```python
from parl.utils import logger

# Basic logging
logger.info("Training started")
logger.warning("Learning rate is very high")
logger.error("Failed to load checkpoint")
logger.debug("Network output: {}".format(output))
```

All standard logging methods are available: `info()`, `warning()`, `error()`, `critical()`, `debug()`, and `exception()`.

**Sources:** [parl/utils/logger.py:100-109]()

### Directory Management

The logger automatically creates and manages a log directory where `log.log` files are written:

| Function | Description | Behavior |
|----------|-------------|----------|
| `auto_set_dir(action)` | Automatically sets log directory based on script name | Default path: `./train_log/{scriptname}` |
| `set_dir(dirname)` | Manually sets log directory | Deletes existing directory and recreates |
| `get_dir()` | Returns current log directory | Returns `LOG_DIR` global variable |

The `auto_set_dir()` function provides interactive directory management:

```python
# Automatically create log directory based on main script name
logger.auto_set_dir(action='d')  # 'd': delete existing
logger.auto_set_dir(action='k')  # 'k': keep existing
logger.auto_set_dir(action='n')  # 'n': create new with timestamp
```

**Implementation Flow:**

```mermaid
flowchart TD
    Start["User calls auto_set_dir or set_dir"]
    GetScriptName["Extract basename from __main__.__file__"]
    ConstructPath["dirname = train_log/scriptname"]
    CheckExists{"Directory exists<br/>and non-empty?"}
    PromptUser["Prompt user for action<br/>k/d/q"]
    ActionD["Delete directory<br/>shutil.rmtree"]
    ActionK["Keep directory"]
    ActionN["Append timestamp<br/>dirname + _get_time_str"]
    CreateDir["_makedirs(dirname)"]
    SetGlobal["LOG_DIR = dirname"]
    CreateHandler["_set_file<br/>os.path.join(dirname, 'log.log')"]
    End["Return dirname"]
    
    Start --> GetScriptName
    GetScriptName --> ConstructPath
    ConstructPath --> CheckExists
    CheckExists -->|Yes| PromptUser
    CheckExists -->|No| CreateDir
    PromptUser -->|action='d'| ActionD
    PromptUser -->|action='k'| ActionK
    PromptUser -->|action='n'| ActionN
    ActionD --> CreateDir
    ActionK --> CreateDir
    ActionN --> CreateDir
    CreateDir --> SetGlobal
    SetGlobal --> CreateHandler
    CreateHandler --> End
```

**Sources:** [parl/utils/logger.py:140-223]()

### Log Levels and Formatting

The logger supports standard Python logging levels with colored output:

| Level | Color | Format | Use Case |
|-------|-------|--------|----------|
| `DEBUG` | Blue | `[timestamp threadName @file:line] DEBUG message` | Detailed diagnostics |
| `INFO` | Green | `[timestamp threadName @file:line] message` | General information |
| `WARNING` | Yellow (blinking) | `[timestamp threadName @file:line] WRN message` | Warning conditions |
| `ERROR` | Red (blinking, underlined) | `[timestamp threadName @file:line] ERR message` | Error conditions |
| `CRITICAL` | Red (blinking, underlined) | `[timestamp threadName @file:line] ERR message` | Critical failures |

The log level can be set using:

```python
logger.set_level(logger.INFO)   # Only INFO and above
logger.set_level(logger.DEBUG)  # All messages including DEBUG
```

**Sources:** [parl/utils/logger.py:49-81](), [parl/utils/logger.py:132-138]()

### Global Logger Instance

The logger is implemented as a singleton through module-level state:

```mermaid
graph LR
    subgraph "Module State parl/utils/logger.py"
        GlobalLogger["_logger<br/>Global Logger Instance"]
        GlobalDir["LOG_DIR<br/>Current Directory"]
        GlobalHandler["_FILE_HANDLER<br/>Current File Handler"]
    end
    
    subgraph "Initialization"
        GetLogger["_getlogger()"]
        CreateStream["StreamHandler(sys.stdout)"]
        SetFormatter["_Formatter(datefmt)"]
    end
    
    subgraph "Exported Functions"
        Info["info()"]
        Warning["warning()"]
        Error["error()"]
        Debug["debug()"]
        SetDir["set_dir()"]
        AutoSet["auto_set_dir()"]
    end
    
    GetLogger --> CreateStream
    CreateStream --> SetFormatter
    SetFormatter --> GlobalLogger
    
    GlobalLogger --> Info
    GlobalLogger --> Warning
    GlobalLogger --> Error
    GlobalLogger --> Debug
    
    SetDir --> GlobalDir
    SetDir --> GlobalHandler
    AutoSet --> GlobalDir
    AutoSet --> GlobalHandler
```

**Sources:** [parl/utils/logger.py:83-116]()

---

## Visualization with TensorBoard and VisualDL

PARL provides a unified interface for visualization that automatically selects between VisualDL and TensorBoard based on availability.

### Backend Selection Strategy

The visualization system attempts to import backends in the following order:

```mermaid
flowchart TD
    Import["from parl.utils import summary"]
    TryVisualDL["Try: from parl.utils.visualdl import *"]
    VDLSuccess{"VisualDL<br/>import successful?"}
    UseVDL["Use VisualDL Backend<br/>visualdl.LogWriter"]
    TryTensorBoard["Except: from parl.utils.tensorboard import *"]
    UseTB["Use TensorBoard Backend<br/>tensorboardX.SummaryWriter"]
    
    Import --> TryVisualDL
    TryVisualDL --> VDLSuccess
    VDLSuccess -->|Yes| UseVDL
    VDLSuccess -->|No| TryTensorBoard
    TryTensorBoard --> UseTB
```

**Sources:** [parl/utils/summary.py:15-19]()

### Recording Metrics

Both backends expose the same API through lazy initialization:

```python
from parl.utils import summary

# Record scalar metrics (e.g., loss, reward)
summary.add_scalar('train/loss', loss_value, global_step)
summary.add_scalar('eval/reward', episode_reward, episode_num)

# Record histograms (e.g., weight distributions)
summary.add_histogram('model/weights', weight_tensor, global_step)

# Flush to disk
summary.flush()

# Close writer
summary.close()
```

The writer is created lazily on the first call to any recording function:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Summary as summary.add_scalar
    participant LazyInit as create_file_after_first_call
    participant Logger as logger
    participant Writer as _writer (LogWriter/SummaryWriter)
    participant Disk as Log Files
    
    User->>Summary: add_scalar('loss', 0.5, 100)
    Summary->>LazyInit: Check _writer == None?
    
    alt First Call
        LazyInit->>Logger: get_dir()
        Logger-->>LazyInit: None
        LazyInit->>Logger: auto_set_dir(action='d')
        Logger-->>LazyInit: logdir path
        LazyInit->>Writer: Create LogWriter/SummaryWriter(logdir)
        Writer-->>LazyInit: _writer instance
    end
    
    LazyInit->>Writer: _writer.add_scalar('loss', 0.5, 100)
    LazyInit->>Writer: _writer.flush()
    Writer->>Disk: Write event file
```

**Sources:** [parl/utils/tensorboard.py:25-46](), [parl/utils/visualdl.py:25-46]()

### Viewing Results

After recording metrics, visualization dashboards can be launched:

**For TensorBoard:**
```bash
tensorboard --logdir=./train_log/train --host=<ip_address>
```

**For VisualDL:**
```bash
visualdl --logdir=./train_log/train --host=<ip_address>
```

The system automatically suggests the appropriate command when initializing the writer without an explicit log directory.

**Sources:** [parl/utils/tensorboard.py:31-34](), [parl/utils/visualdl.py:31-34]()

### Implementation Details: Lazy Initialization

Both backends use identical lazy initialization patterns through higher-order functions:

```mermaid
graph TB
    subgraph "Function Factory Pattern"
        Factory["create_file_after_first_call(func_name)"]
        Closure["Closure function call(*args, **kwargs)"]
        CheckWriter{"_writer<br/>is None?"}
        InitWriter["Initialize _writer"]
        GetFunc["getattr(_writer, func_name)"]
        CallFunc["func(*args, **kwargs)"]
        Flush["_writer.flush()"]
    end
    
    subgraph "Exported API"
        AddScalar["add_scalar()"]
        AddHist["add_histogram()"]
        Close["close()"]
        FlushAPI["flush()"]
    end
    
    Factory --> Closure
    Closure --> CheckWriter
    CheckWriter -->|Yes| InitWriter
    CheckWriter -->|No| GetFunc
    InitWriter --> GetFunc
    GetFunc --> CallFunc
    CallFunc --> Flush
    
    Factory -.->|"for func_name in _WRITTER_METHOD"| AddScalar
    Factory -.->|"for func_name in _WRITTER_METHOD"| AddHist
    Factory -.->|"for func_name in _WRITTER_METHOD"| Close
    Factory -.->|"for func_name in _WRITTER_METHOD"| FlushAPI
```

The global writer methods are generated programmatically at module import time:

```python
# From tensorboard.py and visualdl.py
_WRITTER_METHOD = ['add_scalar', 'add_histogram', 'close', 'flush']

for func_name in _WRITTER_METHOD:
    locals()[func_name] = create_file_after_first_call(func_name)
    __all__.append(func_name)
```

**Sources:** [parl/utils/tensorboard.py:21-46](), [parl/utils/visualdl.py:21-46]()

---

## CSV Logging

The `CSVLogger` class provides thread-safe logging of metrics to CSV files, useful for post-processing or creating custom visualizations.

### Basic Usage

```python
from parl.utils import CSVLogger

csv_logger = CSVLogger("results.csv")

# Log metrics as dictionaries
csv_logger.log_dict({"episode": 1, "reward": 150.5, "loss": 0.03})
csv_logger.log_dict({"episode": 2, "reward": 175.2, "loss": 0.02})

csv_logger.flush()  # Force write to disk
csv_logger.close()  # Close file
```

**Output file `results.csv`:**
```
episode,reward,loss
1,150.5,0.03
2,175.2,0.02
```

**Sources:** [parl/utils/csv_logger.py:22-41](), [docs/zh_CN/tutorial/csv_logger.md:1-39]()

### Key Features and Constraints

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Thread Safety** | Multiple threads can log concurrently | Uses `threading.Lock()` around all operations |
| **Auto Header** | CSV header created from first dict keys | Extracts keys on first `log_dict()` call |
| **Key Validation** | Ensures consistent keys across all logs | Raises `AssertionError` if keys don't match |
| **Lazy Initialization** | CSV writer created on first write | `csv_writer` is None until first call |

### Implementation Structure

```mermaid
classDiagram
    class CSVLogger {
        -file output_file
        -DictWriter csv_writer
        -Lock lock
        -set keys_set
        +__init__(output_file)
        +log_dict(result)
        +flush()
        +close()
    }
    
    class DictWriter {
        <<csv.DictWriter>>
        +writeheader()
        +writerow(rowdict)
    }
    
    class Lock {
        <<threading.Lock>>
        +__enter__()
        +__exit__()
    }
    
    CSVLogger --> DictWriter : creates on first write
    CSVLogger --> Lock : protects all operations
    
    note for CSVLogger "First log_dict call:<br/>1. Create csv_writer<br/>2. Write header<br/>3. Store keys_set<br/><br/>Subsequent calls:<br/>1. Validate keys match<br/>2. Write row"
```

**Sources:** [parl/utils/csv_logger.py:21-89]()

### Thread Safety Guarantee

All public methods acquire the lock before execution:

```python
def log_dict(self, result):
    with self.lock:
        # Validate and write
        assert isinstance(result, dict)
        if self.csv_writer is None:
            self.csv_writer = csv.DictWriter(self.output_file, result.keys())
            self.csv_writer.writeheader()
            self.keys_set = set(result.keys())
        assert set(result.keys()) == self.keys_set
        self.csv_writer.writerow(result)
```

**Sources:** [parl/utils/csv_logger.py:50-75]()

---

## Integration Example: Training Loop

Complete example showing integrated use of all logging facilities:

```python
import parl
from parl.utils import logger, summary, CSVLogger
import numpy as np

# Setup logging directory
logger.auto_set_dir(action='d')

# Initialize CSV logger
csv_logger = CSVLogger(logger.get_dir() + "/metrics.csv")

logger.info("Starting training with config: {}".format(config))

for episode in range(num_episodes):
    episode_reward = 0
    obs = env.reset()
    
    for step in range(max_steps):
        action = agent.predict(obs)
        obs, reward, done, _ = env.step(action)
        episode_reward += reward
        
        # Store transition
        agent.learn(obs, action, reward, obs, done)
        
        if step % 100 == 0:
            loss = agent.get_loss()
            # TensorBoard/VisualDL
            summary.add_scalar('train/loss', loss, global_step)
            # Console
            logger.debug(f"Step {step}: loss={loss:.4f}")
    
    # Log episode metrics
    logger.info(f"Episode {episode}: reward={episode_reward:.2f}")
    summary.add_scalar('eval/episode_reward', episode_reward, episode)
    csv_logger.log_dict({
        "episode": episode,
        "reward": episode_reward,
        "steps": step
    })
    
    if episode % 10 == 0:
        # Checkpoint
        agent.save(logger.get_dir() + f"/model_{episode}.ckpt")

csv_logger.close()
summary.close()
logger.info("Training completed")
```

This creates the following directory structure:
```
train_log/
└── train/
    ├── log.log                    # Logger output
    ├── events.out.tfevents.*      # TensorBoard files
    ├── metrics.csv                # CSV logger output
    └── model_*.ckpt               # Model checkpoints
```

**Sources:** [docs/zh_CN/tutorial/csv_logger.md:22-28](), [parl/utils/logger.py:154-218]()

---

## Configuration and Environment Variables

### Logger Configuration

The logger behavior can be modified through environment variables:

| Variable | Effect | Default |
|----------|--------|---------|
| `DEBUG` | Creates `parl_debug.log` instead of console output | Not set |
| `XPARL` | Suppresses automatic argv logging | Not set |

When `DEBUG` environment variable is set, logs are written to `parl_debug.log` in the current directory instead of stdout.

**Sources:** [parl/utils/logger.py:88-92](), [parl/utils/logger.py:240-242]()

### Summary Backend Selection

The visualization backend is determined at import time based on package availability:

1. If `visualdl` package is installed → Use VisualDL
2. If `visualdl` not available but `tensorboardX` is → Use TensorBoard
3. If neither available → Import error

To explicitly control which backend is used:
```python
# Force TensorBoard
from parl.utils import tensorboard as summary

# Force VisualDL  
from parl.utils import visualdl as summary
```

**Sources:** [parl/utils/summary.py:15-19]()

---

## Best Practices

### 1. Directory Management

Always call `logger.auto_set_dir()` or `logger.set_dir()` at the start of training scripts to ensure logs are properly organized:

```python
# At the beginning of train.py
logger.auto_set_dir(action='d')  # Delete old logs
# or
logger.set_dir(f'./experiments/{experiment_name}')
```

### 2. Consistent Metric Keys

When using `CSVLogger`, maintain consistent dictionary keys across all logging calls:

```python
# Good: Same keys every time
csv_logger.log_dict({"episode": 1, "reward": 100})
csv_logger.log_dict({"episode": 2, "reward": 150})

# Bad: Will raise AssertionError
csv_logger.log_dict({"episode": 1, "reward": 100})
csv_logger.log_dict({"episode": 2, "total_reward": 150})  # Different key!
```

### 3. Periodic Flushing

Call `summary.flush()` periodically during long training runs to ensure metrics are written to disk:

```python
if episode % 100 == 0:
    summary.flush()
    csv_logger.flush()
```

### 4. Log Levels in Production

Use appropriate log levels to control output verbosity:

```python
# Development
logger.set_level(logger.DEBUG)

# Production
logger.set_level(logger.INFO)
logger.debug("This won't be printed")
logger.info("This will be printed")
```

**Sources:** [parl/utils/logger.py:132-138](), [parl/utils/csv_logger.py:76-78]()

---

# Page: Data Structures and Helpers

# Data Structures and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)
- [docs/zh_CN/Overview.md](docs/zh_CN/Overview.md)
- [docs/zh_CN/tutorial/csv_logger.md](docs/zh_CN/tutorial/csv_logger.md)
- [docs/zh_CN/xparl/example1.md](docs/zh_CN/xparl/example1.md)
- [docs/zh_CN/xparl/example2.md](docs/zh_CN/xparl/example2.md)
- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/TD3/train.py](examples/TD3/train.py)
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)
- [parl/utils/csv_logger.py](parl/utils/csv_logger.py)
- [parl/utils/tests/csv_logger_test.py](parl/utils/tests/csv_logger_test.py)
- [parl/utils/tests/not_import_dl_framework_test.py](parl/utils/tests/not_import_dl_framework_test.py)
- [parl/utils/utils.py](parl/utils/utils.py)

</details>



This page documents the data structures and helper utilities provided by PARL to support reinforcement learning development. These include experience replay buffers, environment wrappers for compatibility, and various utility functions for framework detection, type conversion, and validation.

For logging and visualization utilities (Logger, CSVLogger, Summary), see [Logging and Visualization](#6.1). For system-level utilities (GPU detection, machine info, port allocation), see [System Utilities](#6.3).

---

## Overview

PARL provides several categories of helper components:

| Category | Components | Purpose |
|----------|-----------|---------|
| Data Structures | `ReplayMemory` | Experience buffer for off-policy algorithms |
| Environment Wrappers | `CompatWrapper`, `ActionMappingWrapper` | Normalize environment interfaces across versions |
| Validation Utilities | `check_model_method`, `has_func` | Verify model/class implementations |
| Framework Detection | `_HAS_PADDLE`, `_HAS_TORCH`, `_HAS_FLUID` | Runtime detection of available backends |
| Type Conversion | `to_str`, `to_byte` | Python 2/3 compatibility helpers |
| Platform Detection | `_IS_WINDOWS`, `_IS_MAC`, `isnotebook` | Detect execution environment |
| Process Management | `kill_process` | Terminate processes by pattern matching |

Sources: [parl/utils/utils.py:1-247](), [examples/DQN/train.py:1-142](), [examples/DDPG/train.py:1-153]()

---

## ReplayMemory

### Purpose

`ReplayMemory` is a circular buffer that stores experience tuples (observation, action, reward, next_observation, terminal) for off-policy reinforcement learning algorithms. It enables experience replay, a technique where agents sample random batches from past experiences to break temporal correlations and improve learning stability.

### Architecture

```mermaid
graph TB
    subgraph "ReplayMemory Structure"
        Init["ReplayMemory(max_size, obs_dim, act_dim)"]
        Storage["Circular Buffer Storage"]
        ObsBuffer["obs: np.array[max_size, obs_dim]"]
        ActionBuffer["action: np.array[max_size, act_dim]"]
        RewardBuffer["reward: np.array[max_size]"]
        NextObsBuffer["next_obs: np.array[max_size, obs_dim]"]
        TerminalBuffer["terminal: np.array[max_size]"]
        Index["_curr_pos: current write position"]
        Size["_curr_size: current buffer size"]
    end
    
    subgraph "Core Operations"
        Append["append(obs, action, reward, next_obs, terminal)"]
        Sample["sample_batch(batch_size)"]
        SizeCheck["size() / len()"]
    end
    
    Init --> Storage
    Storage --> ObsBuffer
    Storage --> ActionBuffer
    Storage --> RewardBuffer
    Storage --> NextObsBuffer
    Storage --> TerminalBuffer
    Storage --> Index
    Storage --> Size
    
    Append -->|"writes to _curr_pos"| Storage
    Sample -->|"random sample"| Storage
    SizeCheck -->|"returns _curr_size"| Storage
    
    style Init fill:#f9f9f9
    style Storage fill:#f0f0f0
    style Append fill:#e8f4f8
    style Sample fill:#e8f4f8
```

**ReplayMemory Internal Structure**: The buffer maintains separate numpy arrays for each component of experience tuples, using a circular write pointer that overwrites oldest experiences when full.

Sources: [examples/DQN/train.py:20-56](), [examples/DDPG/train.py:18-66]()

### Initialization

The `ReplayMemory` class is initialized with three parameters:

```python
from parl.utils import ReplayMemory

# For discrete action spaces (e.g., DQN on Atari/CartPole)
rpm = ReplayMemory(max_size=200000, obs_dim=4, act_dim=0)

# For continuous action spaces (e.g., DDPG on MuJoCo)
rpm = ReplayMemory(max_size=1000000, obs_dim=17, act_dim=6)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_size` | int | Maximum number of transitions to store before overwriting |
| `obs_dim` | int | Dimensionality of observation space |
| `act_dim` | int | Dimensionality of action space (use 0 for discrete actions) |

**Note**: For discrete action spaces, set `act_dim=0` and pass scalar action values. For continuous action spaces, pass action vectors.

Sources: [examples/DQN/train.py:93](), [examples/DDPG/train.py:104-105]()

### Core Methods

#### append()

Stores a single experience tuple in the buffer:

```python
rpm.append(obs, action, reward, next_obs, terminal)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `obs` | np.array | Current observation |
| `action` | int/np.array | Action taken (scalar for discrete, vector for continuous) |
| `reward` | float | Reward received |
| `next_obs` | np.array | Next observation after taking action |
| `terminal` | float/bool | Whether episode terminated (0.0 for truncated, 1.0 for done) |

**Terminal Flag Convention**: Many implementations use `float(done)` but override to `0.0` when episode is truncated by time limit rather than naturally terminated. This prevents bootstrapping errors.

Sources: [examples/DQN/train.py:43](), [examples/DDPG/train.py:52-55]()

#### sample_batch()

Randomly samples a batch of experiences for training:

```python
batch_obs, batch_action, batch_reward, batch_next_obs, batch_terminal = rpm.sample_batch(batch_size)
```

Returns five numpy arrays of shape `[batch_size, ...]` containing randomly sampled transitions.

Sources: [examples/DQN/train.py:47-48](), [examples/DDPG/train.py:61-62]()

#### size()

Returns the current number of stored experiences:

```python
current_size = rpm.size()  # or len(rpm)
```

Commonly used to check if enough experiences have been collected before training:

```python
WARMUP_STEPS = 10000
if rpm.size() < WARMUP_STEPS:
    # Collect more experiences with random actions
    action = np.random.uniform(-1, 1, size=action_dim)
else:
    # Start training
    batch = rpm.sample_batch(BATCH_SIZE)
```

Sources: [examples/DQN/train.py:45](), [examples/DDPG/train.py:45]()

### Usage Pattern

```mermaid
sequenceDiagram
    participant Env as "gym.Environment"
    participant Agent as "RL Agent"
    participant RPM as "ReplayMemory"
    participant Algo as "Algorithm"
    
    Note over RPM: Initialize with max_size
    
    loop Warmup Phase (rpm.size() < WARMUP_STEPS)
        Env->>Agent: obs
        Agent->>Agent: random action
        Agent->>Env: action
        Env->>Agent: next_obs, reward, done
        Agent->>RPM: append(obs, action, reward, next_obs, done)
    end
    
    loop Training Phase
        Env->>Agent: obs
        Agent->>Algo: sample(obs)
        Algo->>Agent: action
        Agent->>Env: action
        Env->>Agent: next_obs, reward, done
        Agent->>RPM: append(obs, action, reward, next_obs, done)
        
        alt Training Step (every LEARN_FREQ steps)
            Agent->>RPM: sample_batch(BATCH_SIZE)
            RPM->>Agent: batch experiences
            Agent->>Algo: learn(batch)
            Algo->>Algo: update networks
        end
    end
```

**Typical ReplayMemory Workflow**: Experience collection alternates with learning. The warmup phase fills the buffer with random experiences, then training samples random batches while continuing to collect new experiences.

Sources: [examples/DQN/train.py:35-56](), [examples/DDPG/train.py:36-66]()

### Example: DQN Training Loop

```python
from parl.utils import ReplayMemory

MEMORY_SIZE = 200000
MEMORY_WARMUP_SIZE = 200
BATCH_SIZE = 64
LEARN_FREQ = 5

# Initialize replay memory
rpm = ReplayMemory(MEMORY_SIZE, obs_dim, 0)  # 0 for discrete actions

# Warmup: fill buffer with random experiences
while len(rpm) < MEMORY_WARMUP_SIZE:
    run_train_episode(agent, env, rpm)

# Training: collect and learn
step = 0
while True:
    step += 1
    action = agent.sample(obs)
    next_obs, reward, done, _ = env.step(action)
    rpm.append(obs, action, reward, next_obs, done)
    
    # Learn from random batch every LEARN_FREQ steps
    if (len(rpm) > MEMORY_WARMUP_SIZE) and (step % LEARN_FREQ == 0):
        batch_obs, batch_action, batch_reward, batch_next_obs, batch_done = rpm.sample_batch(BATCH_SIZE)
        train_loss = agent.learn(batch_obs, batch_action, batch_reward, batch_next_obs, batch_done)
```

Sources: [examples/DQN/train.py:26-56](), [examples/DDPG/train.py:24-66]()

---

## Environment Wrappers

PARL provides environment wrappers to handle compatibility issues across different versions of OpenAI Gym and to normalize action spaces for continuous control.

### Wrapper Chain Architecture

```mermaid
graph LR
    Base["gym.make('HalfCheetah-v4')"]
    Compat["CompatWrapper(env)"]
    ActionMap["ActionMappingWrapper(env)"]
    Final["Normalized Environment"]
    
    Base -->|"Version compatibility"| Compat
    Compat -->|"Action scaling"| ActionMap
    ActionMap --> Final
    
    Base2["gym.make('CartPole-v1')"]
    Compat2["CompatWrapper(env)"]
    Final2["Compatible Environment"]
    
    Base2 -->|"Version compatibility"| Compat2
    Compat2 --> Final2
    
    Note1["Discrete actions:<br/>Only CompatWrapper needed"]
    Note2["Continuous actions:<br/>Both wrappers needed"]
    
    Compat2 -.-> Note1
    ActionMap -.-> Note2
```

**Environment Wrapper Chain**: Different environment types require different wrapper combinations. Discrete action environments only need CompatWrapper, while continuous action environments also use ActionMappingWrapper.

Sources: [examples/DQN/train.py:85-88](), [examples/DDPG/train.py:90-93]()

### CompatWrapper

**Purpose**: Ensures compatibility across different versions of OpenAI Gym (particularly gym >= 0.26.0 which changed the API).

**Location**: `parl.env.CompatWrapper`

**Usage**:
```python
from parl.env import CompatWrapper

env = gym.make('CartPole-v1')
env = CompatWrapper(env)  # Normalize interface
```

**Functionality**: 
- Normalizes `reset()` return values (handling tuple vs single observation)
- Normalizes `step()` return values (handling 5-tuple vs 4-tuple)
- Provides consistent interface regardless of gym version

Sources: [examples/DQN/train.py:87](), [examples/QuickStart/train.py:20-80]()

### ActionMappingWrapper

**Purpose**: Rescales actions from `[-1, 1]` range to the environment's native action bounds for continuous control tasks.

**Location**: `parl.env.ActionMappingWrapper`

**Usage**:
```python
from parl.env import ActionMappingWrapper, CompatWrapper

env = gym.make('HalfCheetah-v4')
env = CompatWrapper(env)
env = ActionMappingWrapper(env)  # Maps [-1,1] to env bounds
```

**Functionality**:
- Accepts actions in normalized `[-1, 1]` range
- Automatically scales to environment's `[action_space.low, action_space.high]`
- Simplifies agent implementation (agents always output `[-1, 1]`)

Sources: [examples/DDPG/train.py:19-93](), [examples/TD3/train.py:19-94]()

### Standard Wrapping Pattern

```python
from parl.env import CompatWrapper, ActionMappingWrapper

# For discrete action spaces (e.g., CartPole, Atari)
env = gym.make('CartPole-v1')
env = CompatWrapper(env)

# For continuous action spaces (e.g., MuJoCo)
env = gym.make('HalfCheetah-v4')
env = CompatWrapper(env)
env = ActionMappingWrapper(env)
```

**Order matters**: Always apply `CompatWrapper` first, then `ActionMappingWrapper` if needed.

Sources: [examples/DQN/train.py:85-88](), [examples/DDPG/train.py:90-93](), [examples/TD3/train.py:91-94]()

---

## Utility Functions

The `parl.utils.utils` module provides a collection of helper functions organized by purpose.

### Type Conversion and Compatibility

#### to_str() / to_byte()

Convert between bytes and strings with Python 2/3 compatibility:

```python
from parl.utils import to_str, to_byte

string = to_str(byte_data)  # byte -> str
byte_data = to_byte(string)  # str -> byte
```

Sources: [parl/utils/utils.py:45-54]()

### Framework Detection

PARL automatically detects which deep learning frameworks are installed at import time and sets global flags:

| Flag | Description |
|------|-------------|
| `_HAS_PADDLE` | PaddlePaddle >= 2.0.0 is available |
| `_HAS_FLUID` | PaddlePaddle < 2.0.0 (Fluid API) is available |
| `_HAS_TORCH` | PyTorch is available |

```python
from parl.utils import _HAS_PADDLE, _HAS_TORCH, _HAS_FLUID

if _HAS_PADDLE:
    from parl.algorithms.paddle import DQN
elif _HAS_TORCH:
    from parl.algorithms.torch import DQN
```

**Detection Process**: The framework detection runs in a separate process to avoid import side effects. On Windows, it uses a simpler synchronous check.

Sources: [parl/utils/utils.py:64-157](), [parl/algorithms/__init__.py:17-39]()

#### check_installed_framework()

Detects available frameworks in a separate process (Unix-like systems):

```python
# Called automatically at module import
check_installed_framework()
```

Sets global `_HAS_PADDLE`, `_HAS_FLUID`, and `_HAS_TORCH` flags.

Sources: [parl/utils/utils.py:96-148]()

#### check_installed_framework_in_windows()

Windows-specific framework detection (runs synchronously):

```python
# Called automatically on Windows systems
check_installed_framework_in_windows()
```

Sources: [parl/utils/utils.py:69-94]()

### Platform Detection

#### Platform Flags

```python
from parl.utils import _IS_WINDOWS, _IS_MAC

if _IS_WINDOWS:
    # Windows-specific code
elif _IS_MAC:
    # macOS-specific code
else:
    # Linux/Unix code
```

- `_IS_WINDOWS`: `True` if running on Windows (`sys.platform == 'win32'`)
- `_IS_MAC`: `True` if running on macOS (`sys.platform == 'darwin'`)

Sources: [parl/utils/utils.py:150-157]()

#### isnotebook()

Detects if code is running in Jupyter Notebook or IPython:

```python
from parl.utils import isnotebook

if isnotebook():
    # Running in Jupyter - use widgets, rich display
    from IPython.display import display
else:
    # Running in terminal - use plain text output
    print("Progress: ...")
```

**Returns**: `True` if running in Jupyter/IPython notebook, `False` otherwise.

Sources: [parl/utils/utils.py:180-194]()

### Model Validation

#### has_func()

Checks if an object has a callable method:

```python
from parl.utils import has_func

if has_func(model, 'forward'):
    output = model.forward(input)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `obj` | object | The object to check |
| `fun` | str | Function name to look for |

**Returns**: `True` if `obj` has a callable attribute named `fun`, `False` otherwise.

Sources: [parl/utils/utils.py:32-42]()

#### check_model_method()

Validates that a model implements required methods for an algorithm:

```python
from parl.utils import check_model_method

# Ensure model has 'forward' method for DQN
check_model_method(model, 'forward', 'DQN')

# Ensure model has 'value' method for A3C
check_model_method(model, 'value', 'A3C')
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | parl.Model | Model instance to validate |
| `method` | str | Required method name |
| `algo` | str | Algorithm name (for error messages) |

**Special Case**: For `'forward'`, it checks that the subclass actually overrides the base `Model.forward` method rather than just inheriting it.

**Raises**: `AssertionError` if the method is not properly implemented.

Sources: [parl/utils/utils.py:220-246]()

### Version Checking

#### get_fluid_version()

Extracts PaddlePaddle version as an integer:

```python
from parl.utils import get_fluid_version

version = get_fluid_version()  # e.g., 200 for v2.0.0, 185 for v1.8.5
```

**Returns**: Integer version code (e.g., `200` for PaddlePaddle 2.0.0, `185` for 1.8.5).

Sources: [parl/utils/utils.py:57-61]()

#### check_version_for_xpu()

Validates PaddlePaddle version for XPU (Kunlun chip) support:

```python
from parl.utils import check_version_for_xpu

check_version_for_xpu()  # Asserts paddle >= 2.0.0
```

**Raises**: `AssertionError` if PaddlePaddle version is < 2.0.0.

Sources: [parl/utils/utils.py:196-206]()

#### check_version_for_fluid()

Validates PaddlePaddle version for Fluid API examples:

```python
from parl.utils import check_version_for_fluid

check_version_for_fluid()  # Asserts 1.8.5 <= paddle < 2.0.0
```

**Raises**: `AssertionError` if PaddlePaddle version is outside the range [1.8.5, 2.0.0).

Sources: [parl/utils/utils.py:208-218]()

### Process Management

#### kill_process()

Terminates processes whose command line matches a regex pattern:

```python
from parl.utils import kill_process

# Kill all processes containing 'xparl' in command line
kill_process('xparl')

# Kill specific worker processes
kill_process('xparl.*worker')
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `regex_pattern` | str | Regex pattern to match against process command lines |

**Platform-specific**:
- **Windows**: Uses `wmic` and `taskkill` commands, replaces `/` with `\\` in pattern
- **Unix/Linux/macOS**: Uses `ps aux | grep` pipeline with `kill -9`

**Warning**: This forcefully terminates processes (SIGKILL on Unix, /F /T on Windows). Use with caution.

Sources: [parl/utils/utils.py:159-178]()

### Constants

#### MAX_INT32

Maximum value for 32-bit signed integers:

```python
from parl.utils import MAX_INT32

# MAX_INT32 = 0x7fffffff = 2147483647

# Often used for seeding or range limits
random_seed = np.random.randint(0, MAX_INT32)
```

Sources: [parl/utils/utils.py:63]()

---

## Utility Function Categories

```mermaid
graph TB
    subgraph "parl.utils.utils Module"
        TypeConv["Type Conversion"]
        FrameworkDet["Framework Detection"]
        PlatformDet["Platform Detection"]
        ModelVal["Model Validation"]
        VersionCheck["Version Checking"]
        ProcessMgmt["Process Management"]
        Constants["Constants"]
    end
    
    subgraph "Type Conversion Functions"
        ToStr["to_str(byte)"]
        ToByte["to_byte(string)"]
    end
    
    subgraph "Framework Detection Functions"
        CheckFramework["check_installed_framework()"]
        CheckFrameworkWin["check_installed_framework_in_windows()"]
        HasPaddle["_HAS_PADDLE flag"]
        HasFluid["_HAS_FLUID flag"]
        HasTorch["_HAS_TORCH flag"]
    end
    
    subgraph "Platform Detection Functions"
        IsWindows["_IS_WINDOWS flag"]
        IsMac["_IS_MAC flag"]
        IsNotebook["isnotebook()"]
    end
    
    subgraph "Model Validation Functions"
        HasFunc["has_func(obj, fun)"]
        CheckMethod["check_model_method(model, method, algo)"]
    end
    
    subgraph "Version Checking Functions"
        GetVersion["get_fluid_version()"]
        CheckXPU["check_version_for_xpu()"]
        CheckFluid["check_version_for_fluid()"]
    end
    
    subgraph "Process Management Functions"
        KillProc["kill_process(regex_pattern)"]
    end
    
    subgraph "Constants"
        MaxInt["MAX_INT32 = 0x7fffffff"]
    end
    
    TypeConv --> ToStr
    TypeConv --> ToByte
    
    FrameworkDet --> CheckFramework
    FrameworkDet --> CheckFrameworkWin
    FrameworkDet --> HasPaddle
    FrameworkDet --> HasFluid
    FrameworkDet --> HasTorch
    
    PlatformDet --> IsWindows
    PlatformDet --> IsMac
    PlatformDet --> IsNotebook
    
    ModelVal --> HasFunc
    ModelVal --> CheckMethod
    
    VersionCheck --> GetVersion
    VersionCheck --> CheckXPU
    VersionCheck --> CheckFluid
    
    ProcessMgmt --> KillProc
    
    Constants --> MaxInt
```

**Utility Function Organization**: The `parl.utils.utils` module provides seven categories of helper functions, each serving a distinct purpose in the PARL ecosystem.

Sources: [parl/utils/utils.py:24-29](), [parl/utils/utils.py:32-246]()

---

## Integration Example

Here is a complete example showing how the data structures and helpers work together in a typical training script:

```python
import gym
import parl
from parl.utils import logger, ReplayMemory
from parl.env import CompatWrapper, ActionMappingWrapper
from parl.algorithms import DDPG

# Environment setup with wrappers
env = gym.make('HalfCheetah-v4')
env = CompatWrapper(env)              # Version compatibility
env = ActionMappingWrapper(env)       # Action space normalization

# Extract dimensions
obs_dim = env.observation_space.shape[0]
action_dim = env.action_space.shape[0]

# Initialize replay memory
MEMORY_SIZE = 1000000
rpm = ReplayMemory(max_size=MEMORY_SIZE, obs_dim=obs_dim, act_dim=action_dim)

# Build agent
model = MujocoModel(obs_dim, action_dim)
algorithm = DDPG(model, gamma=0.99, tau=0.005, actor_lr=1e-3, critic_lr=1e-3)
agent = MujocoAgent(algorithm, action_dim, expl_noise=0.1)

# Training loop
WARMUP_STEPS = 10000
BATCH_SIZE = 100

while total_steps < max_steps:
    obs = env.reset()
    done = False
    
    while not done:
        # Sample action
        if rpm.size() < WARMUP_STEPS:
            action = np.random.uniform(-1, 1, size=action_dim)  # Random warmup
        else:
            action = agent.sample(obs)  # Policy sampling
        
        # Environment step
        next_obs, reward, done, _ = env.step(action)
        terminal = float(done) if episode_steps < env._max_episode_steps else 0
        
        # Store experience
        rpm.append(obs, action, reward, next_obs, terminal)
        
        # Learn from batch
        if rpm.size() >= WARMUP_STEPS:
            batch_obs, batch_action, batch_reward, batch_next_obs, batch_terminal = rpm.sample_batch(BATCH_SIZE)
            agent.learn(batch_obs, batch_action, batch_reward, batch_next_obs, batch_terminal)
        
        obs = next_obs
```

Sources: [examples/DDPG/train.py:15-153](), [examples/TD3/train.py:15-155]()

---

## Summary

The data structures and helpers in PARL provide essential building blocks for RL development:

- **ReplayMemory**: Efficient circular buffer for off-policy algorithms with `append()` and `sample_batch()` operations
- **Environment Wrappers**: `CompatWrapper` and `ActionMappingWrapper` ensure consistent environment interfaces
- **Utility Functions**: Framework detection, type conversion, model validation, and platform-specific helpers
- **Integration**: These components work seamlessly together in typical training workflows

These utilities abstract away compatibility concerns and common data handling patterns, allowing developers to focus on algorithm implementation rather than boilerplate code.

Sources: [parl/utils/utils.py:1-247](), [examples/DQN/train.py:1-142](), [examples/DDPG/train.py:1-153]()

---

# Page: System Utilities

# System Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)
- [docs/zh_CN/Overview.md](docs/zh_CN/Overview.md)
- [docs/zh_CN/tutorial/csv_logger.md](docs/zh_CN/tutorial/csv_logger.md)
- [docs/zh_CN/xparl/example1.md](docs/zh_CN/xparl/example1.md)
- [docs/zh_CN/xparl/example2.md](docs/zh_CN/xparl/example2.md)
- [parl/utils/__init__.py](parl/utils/__init__.py)
- [parl/utils/csv_logger.py](parl/utils/csv_logger.py)
- [parl/utils/globvars.py](parl/utils/globvars.py)
- [parl/utils/machine_info.py](parl/utils/machine_info.py)
- [parl/utils/path_utils.py](parl/utils/path_utils.py)
- [parl/utils/tests/csv_logger_test.py](parl/utils/tests/csv_logger_test.py)
- [parl/utils/tests/globvar_test.py](parl/utils/tests/globvar_test.py)
- [parl/utils/tests/not_import_dl_framework_test.py](parl/utils/tests/not_import_dl_framework_test.py)
- [parl/utils/utils.py](parl/utils/utils.py)

</details>



This page documents the system-level utility functions and classes provided by PARL that support debugging, configuration, monitoring, and general operations. These utilities help researchers and developers set up experiments, monitor system resources, handle networking, manage processes, and log experiment results efficiently.

For information about logging and visualization utilities specifically, see [Logging and Monitoring](#6.1).

## Overview of System Utilities

PARL provides a wide range of utility functions that handle common system-level tasks, making it easier to develop, debug, and deploy reinforcement learning applications. These utilities are organized into several categories:

```mermaid
graph LR
    subgraph "PARL System Utilities"
        MachineInfo["Machine Information<br>Utilities"]
        NetworkUtils["Network<br>Utilities"]
        FrameworkUtils["Framework Detection<br>Utilities"]
        ProcessMgmt["Process<br>Management"]
        LoggingUtils["Logging<br>Utilities"]
        ConfigUtils["Configuration<br>Utilities"]
        PathUtils["Path<br>Utilities"]
    end
    
    MachineInfo --> |"get_gpu_count()"|SysInfo["System<br>Information"]
    MachineInfo --> |"is_gpu_available()"|SysInfo
    MachineInfo --> |"is_xpu_available()"|SysInfo
    
    NetworkUtils --> |"get_ip_address()"|Network["Network<br>Operations"]
    NetworkUtils --> |"get_free_tcp_port()"|Network
    NetworkUtils --> |"is_port_available()"|Network
    
    FrameworkUtils --> |"_HAS_FLUID,<br>_HAS_PADDLE,<br>_HAS_TORCH"|Framework["Framework<br>Detection"]
    
    ProcessMgmt --> |"kill_process()"|Processes["Process<br>Management"]
    
    LoggingUtils --> |"CSVLogger"|DataLogging["Data<br>Logging"]
    
    ConfigUtils --> |"global_config"|Configuration["Configuration<br>Management"]
    
    PathUtils --> |"format_uniform_path()"|PathOps["Path<br>Operations"]
```

Sources: [parl/utils/utils.py](parl/utils/utils.py), [parl/utils/machine_info.py](parl/utils/machine_info.py), [parl/utils/csv_logger.py](parl/utils/csv_logger.py), [parl/utils/globvars.py](parl/utils/globvars.py), [parl/utils/path_utils.py](parl/utils/path_utils.py)

## Machine Information Utilities

These utilities provide functions to query system hardware information, particularly GPU availability and count.

### GPU and XPU Detection

The following functions help determine whether GPUs or XPUs (special accelerators) are available on the system:

```mermaid
flowchart LR
    subgraph "Hardware Detection Flow"
        Start["Program<br>Start"] --> Check["Check<br>GPU/XPU"]
        Check --> |"get_gpu_count()"|GPUCount["Determine<br>GPU Count"]
        Check --> |"is_gpu_available()"|GPUAvailable["Check GPU<br>Availability"]
        Check --> |"is_xpu_available()"|XPUAvailable["Check XPU<br>Availability"]
        
        GPUCount --> Environment["Check<br>Environment<br>Variables"]
        GPUCount --> Command["Run<br>nvidia-smi"]
        
        GPUAvailable --> FrameworkCheck["Check Framework<br>CUDA Support"]
        XPUAvailable --> FrameworkCheck
        
        Environment --> Results["Return<br>Result"]
        Command --> Results
        FrameworkCheck --> Results
    end
```

Sources: [parl/utils/machine_info.py:28-145](parl/utils/machine_info.py)

Key functions include:

- `get_gpu_count()`: Returns the number of available GPUs by checking the `CUDA_VISIBLE_DEVICES` environment variable or running the `nvidia-smi` command.
- `is_gpu_available()`: Checks if GPUs are available and if the deep learning framework (Paddle/Fluid) was compiled with CUDA support.
- `is_xpu_available()`: Checks if XPUs are available and if the framework supports them.

Example usage:

```python
from parl.utils import is_gpu_available, get_gpu_count

if is_gpu_available():
    print(f"Found {get_gpu_count()} GPUs available for training")
else:
    print("No GPUs available, using CPU for training")
```

## Network Utilities

PARL provides utilities for handling network-related tasks, which are particularly useful for distributed training.

### IP and Port Management

The following functions help manage network connections:

- `get_ip_address()`: Tries different methods to get the machine's IP address, adapting to different operating systems.
- `get_free_tcp_port()`: Returns an available TCP port that can be used for services.
- `is_port_available(port)`: Checks if a specific port is available for use.
- `get_port_from_range(start, end)`: Finds an available port within a specified range.

```mermaid
flowchart TD
    subgraph "Network Utilities Usage"
        Start["Application<br>Start"] --> |"1. Get IP"|GetIP["get_ip_address()"]
        Start --> |"2. Find Port"|GetPort["get_free_tcp_port()<br>or<br>get_port_from_range()"]
        GetIP --> |"IP Address"|Connection["Network<br>Connection"]
        GetPort --> |"Available Port"|Connection
        Connection --> |"3. Check"|CheckPort["is_port_available()"]
        CheckPort --> |"Port Status"|Decision["Start Service or<br>Find Another Port"]
    end
```

Sources: [parl/utils/machine_info.py:28-58](parl/utils/machine_info.py), [parl/utils/machine_info.py:148-174](parl/utils/machine_info.py)

Example usage for starting a service:

```python
from parl.utils import get_ip_address, get_free_tcp_port

ip = get_ip_address()
port = get_free_tcp_port()
address = f"{ip}:{port}"
print(f"Starting service at {address}")
```

## Framework Detection Utilities

PARL supports multiple deep learning frameworks and provides utilities to check which ones are available in the current environment.

### Framework Availability Flags

The following flags can be used to check which frameworks are available:

- `_HAS_FLUID`: Indicates if PaddlePaddle's Fluid (older version) is available.
- `_HAS_PADDLE`: Indicates if PaddlePaddle (2.0+) is available.
- `_HAS_TORCH`: Indicates if PyTorch is available.

PARL also provides utilities to check the compatibility of installed frameworks:

- `get_fluid_version()`: Gets the version number of the installed PaddlePaddle.
- `check_version_for_xpu()`: Checks if the PaddlePaddle version supports XPU.
- `check_version_for_fluid()`: Checks if the code requires fluid-based implementation.

Sources: [parl/utils/utils.py:57-70](parl/utils/utils.py), [parl/utils/utils.py:196-217](parl/utils/utils.py)

Example usage:

```python
from parl.utils import _HAS_PADDLE, _HAS_TORCH

if _HAS_PADDLE:
    # Use PaddlePaddle-specific code
    pass
elif _HAS_TORCH:
    # Use PyTorch-specific code
    pass
else:
    raise ImportError("No supported deep learning framework found")
```

## Process Management

PARL provides utilities for managing processes, which is especially useful for distributed training and cleanup operations.

### Process Control Functions

- `kill_process(regex_pattern)`: Kills all processes whose command line matches the provided regex pattern. This works across different operating systems (Windows/Linux/Mac).

Sources: [parl/utils/utils.py:159-177](parl/utils/utils.py)

Example usage:

```python
from parl.utils import kill_process

# Kill all python processes running a specific script
kill_process("my_training_script.py")
```

## Logging Utilities

PARL provides utilities for logging experiment data, which helps track and analyze training progress.

### CSV Logger

The `CSVLogger` class is a thread-safe utility for writing experiment metrics to CSV files:

```mermaid
flowchart LR
    subgraph "CSVLogger Workflow"
        Start["Training<br>Loop"] --> |"Calculate<br>Metrics"|Metrics["Episode<br>Results"]
        Metrics --> |"log_dict()"|CSVLogger["CSVLogger"]
        CSVLogger --> |"Thread-Safe<br>Write"|CSV["result.csv"]
        Start --> |"Next<br>Episode"|Metrics
    end
```

Sources: [parl/utils/csv_logger.py](parl/utils/csv_logger.py)

Main methods:
- `__init__(output_file)`: Initializes a CSV logger with the specified output file.
- `log_dict(result)`: Logs a dictionary of values to the CSV file. The keys are used as column headers.
- `flush()`: Flushes the output buffer to ensure data is written to disk.
- `close()`: Closes the file properly.

Example usage:

```python
from parl.utils import CSVLogger

# Initialize logger
csv_logger = CSVLogger("training_results.csv")

# During training
for episode in range(num_episodes):
    # Run episode
    loss, reward = run_episode()
    
    # Log results
    csv_logger.log_dict({"episode": episode, "loss": loss, "reward": reward})
    
    # Optionally flush periodically
    if episode % 10 == 0:
        csv_logger.flush()

# Close when done
csv_logger.close()
```

## Configuration Utilities

PARL provides utilities for managing global configuration, which helps maintain consistent settings across different components.

### Global Configuration

The `GlobalConfig` class provides a convenient namespace for storing global variables and loading arguments:

Sources: [parl/utils/globvars.py](parl/utils/globvars.py)

Key features:
- Access configuration values as attributes
- Load configuration from `argparse.Namespace` objects
- Thread-safe configuration management

Example usage:

```python
import argparse
from parl.utils import global_config as config

# Set configuration values directly
config.batch_size = 64
config.learning_rate = 3e-4

# Parse command line arguments and add them to config
parser = argparse.ArgumentParser()
parser.add_argument('--embed_dim', type=int, default=128)
parser.add_argument('--n_head', type=int, default=1)
args = parser.parse_args()

# Load arguments into config
config.load_argument(args)

# Use configuration values
print(f"Using embedding dimension: {config.embed_dim}")
```

## Path Utilities

PARL provides utilities for handling file paths across different operating systems.

### Path Functions

- `format_uniform_path(path)`: Formats paths to use the correct path separator for the current operating system. This ensures path compatibility across Windows, Linux, and macOS.

Sources: [parl/utils/path_utils.py](parl/utils/path_utils.py)

Example usage:

```python
from parl.utils import format_uniform_path

# Input path with mixed separators
mixed_path = "models/dqn/checkpoints//model_1000.ckpt"

# Format to use correct separators for current OS
correct_path = format_uniform_path(mixed_path)
print(f"Formatted path: {correct_path}")
```

## Integration with PARL Framework

The system utilities integrate with other parts of the PARL framework to support the core reinforcement learning algorithms and distributed training capabilities:

```mermaid
flowchart TD
    subgraph "PARL Framework"
        CoreComponents["Core<br>Components"]
        XPARLSystem["XPARL<br>Distributed System"]
        Algorithms["RL<br>Algorithms"]
        SystemUtils["System<br>Utilities"]
    end
    
    SystemUtils --> |"Machine Info"|XPARLSystem
    SystemUtils --> |"Network Utils"|XPARLSystem
    SystemUtils --> |"Framework Detection"|CoreComponents
    SystemUtils --> |"Logging"|Algorithms
    SystemUtils --> |"Configuration"|Algorithms
    SystemUtils --> |"Path Utils"|CoreComponents
    
    subgraph "Application Workflow"
        Config["1. Configure<br>Environment"] --> Setup["2. Setup<br>Training"]
        Setup --> Train["3. Train<br>Model"]
        Train --> Log["4. Log<br>Results"]
    end
    
    Config --> |"Uses"|SystemUtils
    Setup --> |"Uses"|SystemUtils
    Train --> |"Uses"|SystemUtils
    Log --> |"Uses"|SystemUtils
```

Sources: All files combined

## Summary

PARL's system utilities provide essential functionality for reinforcement learning research and development by:

1. Offering hardware detection to optimize resource usage (GPU/XPU)
2. Providing network utilities for distributed training
3. Detecting available frameworks for cross-framework compatibility
4. Managing processes for clean operation
5. Logging experiment data for analysis
6. Managing configuration for consistent settings
7. Handling paths for cross-platform compatibility

These utilities work together to create a robust foundation for the PARL framework's reinforcement learning algorithms and distributed training capabilities.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [.teamcity/CHANGELOG.md](.teamcity/CHANGELOG.md)
- [.teamcity/Dockerfile](.teamcity/Dockerfile)
- [.teamcity/action_build.sh](.teamcity/action_build.sh)
- [.teamcity/build.sh](.teamcity/build.sh)
- [.teamcity/requirements.txt](.teamcity/requirements.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [parl/__init__.py](parl/__init__.py)
- [parl/remote/tests/log_server_test.py](parl/remote/tests/log_server_test.py)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing PARL and configuring your environment. It covers system requirements, package installation, dependency management, backend framework selection, and environment configuration.

For information about using PARL's distributed computing features after installation, see [Getting Started with XPARL](#3.1). For algorithm-specific dependencies, see [Single-Agent Algorithms](#4.1) and [Multi-Agent Algorithms](#4.2).

---

## System Requirements

PARL supports multiple platforms and Python versions with the following requirements:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Python Version** | 3.6+ | Python 3.8+ recommended for distributed training |
| **Operating System** | Linux, macOS, Windows | Remote features unavailable on Windows |
| **Deep Learning Backend** | PaddlePaddle or PyTorch | Optional for parallelization-only usage |
| **Memory** | 4GB+ RAM | More for complex environments |
| **Disk Space** | 1GB+ | Additional space for frameworks |

### Platform-Specific Considerations

**Windows**: The remote execution system (`xparl`) is not available on Windows platforms due to process forking limitations. Local training and algorithm development are fully supported.

**Linux/macOS**: Full feature support including distributed training capabilities.

Sources: [README.md:86-87](), [parl/__init__.py:53-54]()

---

## Package Installation

### Installation via pip

The simplest installation method is using pip:

```bash
pip install parl
```

This installs PARL version 2.2.1 with all core dependencies. The package is distributed through PyPI and includes the `xparl` command-line tool.

Sources: [README.md:91](), [setup.py:62-64]()

### Installing from Source

For development or to use the latest unreleased features:

```bash
git clone https://github.com/PaddlePaddle/PARL
cd PARL
pip install -e .
```

The `-e` flag installs in editable mode, allowing you to modify the source code without reinstalling.

Sources: [setup.py:62-101]()

### Package Structure

```mermaid
graph TB
    subgraph "PARL Package"
        EntryPoint["parl/__init__.py<br/>Version 2.2.1<br/>Entry point"]
        Core["parl/core/*<br/>Backend implementations"]
        Algorithms["parl/algorithms/*<br/>RL algorithms"]
        Remote["parl/remote/*<br/>Distributed execution"]
        Utils["parl/utils/*<br/>Utilities"]
    end
    
    subgraph "Installation Targets"
        SitePackages["site-packages/parl/"]
        CLI["xparl command<br/>(console_scripts)"]
    end
    
    EntryPoint --> SitePackages
    Core --> SitePackages
    Algorithms --> SitePackages
    Remote --> SitePackages
    Utils --> SitePackages
    
    Remote -.->|installs| CLI
    
    style EntryPoint fill:#f9f9f9
    style CLI fill:#f9f9f9
```

The installation creates the `xparl` command-line entry point via `console_scripts`, pointing to `parl.remote.scripts:main`.

Sources: [setup.py:100](), [parl/__init__.py:15]()

---

## Core Dependencies

PARL's dependencies are automatically installed via pip. Understanding them helps diagnose installation issues.

### Required Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| **termcolor** | ≥1.1.0 | Colored terminal output |
| **pyzmq** | 18.1.1 (Python <3.9)<br/>22.3.0 (Python ≥3.9) | ZeroMQ messaging for distributed system |
| **scipy** | ≥1.0.0 | Scientific computing utilities |
| **cloudpickle** | 1.3.0 (Python 2)<br/>1.6.0 (Python 3+) | Serialization for remote execution |
| **tensorboardX** | 2.5 | TensorBoard logging support |
| **tensorboard** | ≤2.11.0 | Visualization backend |
| **flask** | ≥1.0.4 | Web server for cluster monitor |
| **flask_cors** | Latest | CORS support for monitor API |
| **click** | Latest | CLI framework for xparl |
| **psutil** | ≥5.6.2 | System resource monitoring |
| **requests** | Latest | HTTP client for monitor |
| **grpcio** | 1.37.0 | gRPC for heartbeat system |
| **protobuf** | ≥3.14.0, ≤3.20.0 | Protocol buffers |
| **pynvml** | Latest | NVIDIA GPU monitoring |

Sources: [setup.py:72-89]()

### Optional Dependencies: Deep Learning Backends

PARL requires at least one deep learning backend for RL algorithm usage:

**PaddlePaddle** (Recommended):
```bash
pip install paddlepaddle>=2.3.1
# Or for GPU support:
pip install paddlepaddle-gpu>=2.3.1
```

**PyTorch**:
```bash
pip install torch
```

**Using parallelization only**: If you only use `@parl.remote_class` and distributed features without RL algorithms, no backend is required.

Sources: [README.md:87](), [parl/__init__.py:23-51]()

### Development and Testing Dependencies

For running tests or contributing to PARL:

```bash
# Core testing requirements
pip install -r .teamcity/requirements.txt
```

This includes:
- `rarfile==3.1`
- `opencv-python<=4.3.0.34` (Python 3) or `4.2.0.32` (Python 2)
- `gym` (OpenAI Gym environments)
- `details` (Test utilities)
- `parameterized` (Parameterized tests)

For PyTorch testing:
```bash
pip install -r .teamcity/requirements_torch.txt
```

Sources: [.teamcity/requirements.txt:1-8](), [.teamcity/build.sh:207]()

### System-Level Dependencies (Linux)

For building from source or running tests, install these system packages:

```bash
sudo apt-get update
sudo apt-get install -y cmake libgflags-dev libgoogle-glog-dev libomp-dev unzip
sudo apt-get install -y libgtest-dev
```

Sources: [.github/workflows/unittest.yml:46-50](), [.teamcity/Dockerfile:20-22]()

---

## Backend Framework Selection

PARL supports multiple deep learning frameworks through a runtime backend selection mechanism implemented in [parl/__init__.py:23-51]().

### Backend Selection Flow

```mermaid
graph TB
    Start["Import parl"]
    CheckEnv{"PARL_BACKEND<br/>environment variable<br/>set?"}
    EnvValue{"PARL_BACKEND<br/>value"}
    
    AutoDetect["Automatic<br/>backend detection"]
    CheckPaddle{"paddlepaddle<br/>installed?"}
    CheckFluid{"fluid<br/>installed?"}
    CheckTorch{"torch<br/>installed?"}
    
    LoadPaddle["from parl.core.paddle import *<br/>paddle.disable_signal_handler()"]
    LoadFluid["from parl.core.fluid import *<br/>from parl.core.fluid.plutils.compiler import compile"]
    LoadTorch["from parl.core.torch import *"]
    
    WarnMulti["Logger: Multiple backends<br/>detected, using paddle"]
    LogEnv["Logger: Using backend from<br/>PARL_BACKEND variable"]
    
    LoadAlgorithms["from parl import algorithms"]
    LoadRemote{"Platform == Windows?"}
    SkipRemote["Skip remote imports"]
    ImportRemote["from parl.remote import<br/>remote_class, connect"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| EnvValue
    CheckEnv -->|No| AutoDetect
    
    EnvValue -->|"paddle"| LogEnv
    EnvValue -->|"fluid"| LogEnv
    EnvValue -->|"torch"| LogEnv
    LogEnv --> LoadPaddle
    LogEnv --> LoadFluid
    LogEnv --> LoadTorch
    
    AutoDetect --> CheckPaddle
    CheckPaddle -->|Yes| CheckTorch
    CheckTorch -->|Yes| WarnMulti
    CheckTorch -->|No| LoadPaddle
    WarnMulti --> LoadPaddle
    
    CheckPaddle -->|No| CheckFluid
    CheckFluid -->|Yes| LoadFluid
    CheckFluid -->|No| CheckTorch
    CheckTorch -->|No| LoadTorch
    
    LoadPaddle --> LoadAlgorithms
    LoadFluid --> LoadAlgorithms
    LoadTorch --> LoadAlgorithms
    
    LoadAlgorithms --> LoadRemote
    LoadRemote -->|Yes| SkipRemote
    LoadRemote -->|No| ImportRemote
    
    style Start fill:#f9f9f9
    style LoadPaddle fill:#f9f9f9
    style LoadFluid fill:#f9f9f9
    style LoadTorch fill:#f9f9f9
```

Sources: [parl/__init__.py:23-54]()

### Explicit Backend Selection

Set the `PARL_BACKEND` environment variable before importing PARL:

```bash
# Use PaddlePaddle backend
export PARL_BACKEND=paddle
python your_script.py

# Use PyTorch backend
export PARL_BACKEND=torch
python your_script.py

# Use Fluid backend (legacy)
export PARL_BACKEND=fluid
python your_script.py
```

The value must be one of: `paddle`, `torch`, or `fluid`.

Sources: [parl/__init__.py:24-36]()

### Automatic Backend Detection

If `PARL_BACKEND` is not set, PARL automatically detects available backends in this priority order:

1. **PaddlePaddle** - If `paddlepaddle` package is installed
2. **Fluid** - If legacy fluid is available (fallback)
3. **PyTorch** - If `torch` package is installed

When both PaddlePaddle and PyTorch are installed, PARL defaults to PaddlePaddle and logs:
```
PARL detects two backend frameworks: paddle, torch. Use paddle by default.
To use torch as backend, `export PARL_BACKEND=torch` before running the scripts.
```

Sources: [parl/__init__.py:38-50]()

### Backend-Specific Code Loading

The backend selection imports different module implementations:

| Backend | Core Module | Additional Imports |
|---------|-------------|-------------------|
| **paddle** | `parl.core.paddle.*` | Signal handler disabled via `paddle.disable_signal_handler()` |
| **fluid** | `parl.core.fluid.*` | `parl.core.fluid.plutils.compiler.compile` |
| **torch** | `parl.core.torch.*` | Requires assertion `_HAS_TORCH` |

Each backend provides implementations of:
- `Model` base class
- `Algorithm` base class  
- `Agent` base class

Backend-specific algorithms are loaded from `parl.algorithms.paddle.*` or `parl.algorithms.torch.*`.

Sources: [parl/__init__.py:29-50]()

### Special Configuration: Parallelization-Only Mode

To use only PARL's distributed execution features without loading RL frameworks:

```bash
export XPARL_igonre_core=1
python your_script.py
```

This skips all core module loading and only imports `parl.remote` functionality.

Sources: [parl/__init__.py:23]()

---

## Verification and Testing

### Basic Installation Verification

After installation, verify PARL is correctly installed:

```python
import parl
print(parl.__version__)  # Should print: 2.2.1
```

Check which backend is loaded:
```python
import parl
# Look for log messages indicating backend selection
# Or check if backend-specific classes are available:
from parl import Model, Algorithm, Agent
```

Sources: [parl/__init__.py:15]()

### Testing Remote Features (Non-Windows)

Verify the distributed system is available:

```python
import parl
from parl import remote_class, connect

@remote_class
class TestActor:
    def hello(self):
        return "Hello from remote actor"

# This should work without error
print("Remote features available")
```

On Windows, this import will be skipped:
```python
import sys
if sys.platform != 'win32':
    from parl import remote_class, connect
else:
    print("Remote features not available on Windows")
```

Sources: [parl/__init__.py:53-54]()

### Running Unit Tests

The project uses CMake for test orchestration. Key test categories:

```bash
# Standard unit tests (excludes remote tests)
mkdir build && cd build
cmake ..
ctest --output-on-failure -j20

# Serial tests (cannot run in parallel)
cmake .. -DIS_TESTING_SERIALLY=ON
ctest --output-on-failure

# Remote/distributed tests
cmake .. -DIS_TESTING_REMOTE=ON
ctest --output-on-failure

# PyTorch-specific tests
cmake .. -DIS_TESTING_TORCH=ON
ctest --output-on-failure

# Import-only test
cmake .. -DIS_TESTING_IMPORT=ON
ctest --output-on-failure
```

Sources: [CMakeLists.txt:20-27](), [.teamcity/build.sh:146-169]()

### CI/CD Test Pipeline

```mermaid
graph LR
    subgraph "GitHub Actions Workflow"
        CheckStyle["CheckStyle<br/>Python 3.7"]
        PaddleTest["UnitTestPaddle<br/>Python 3.8, 3.9"]
        TorchTest["UnitTestTorch<br/>Python 3.8"]
        ExampleTest["TestExamples<br/>Python 3.8"]
    end
    
    subgraph "Test Stages"
        Style["pre-commit hooks<br/>Code formatting"]
        Import["Import test<br/>pip install + import parl"]
        CoreTests["Core tests<br/>DIS_TESTING_SERIALLY<br/>DIS_TESTING_REMOTE"]
        Examples["Example scripts<br/>QuickStart, DQN, PPO, etc."]
    end
    
    CheckStyle --> Style
    PaddleTest --> Import
    PaddleTest --> CoreTests
    TorchTest --> Import
    TorchTest --> CoreTests
    ExampleTest --> Examples
    
    style CheckStyle fill:#f9f9f9
    style PaddleTest fill:#f9f9f9
    style TorchTest fill:#f9f9f9
    style ExampleTest fill:#f9f9f9
```

The CI pipeline validates:
- Code style compliance
- Package installation across Python 3.8 and 3.9
- Core functionality with both PaddlePaddle and PyTorch backends
- Example scripts execution
- Distributed features (when applicable)

Sources: [.github/workflows/unittest.yml:1-114](), [.teamcity/action_build.sh:175-224]()

---

## Environment Configuration

### Critical Environment Variables

| Variable | Purpose | Values | Default |
|----------|---------|--------|---------|
| `PARL_BACKEND` | Select deep learning backend | `paddle`, `torch`, `fluid` | Auto-detect |
| `XPARL_igonre_core` | Skip loading RL frameworks | `1` (any value) | Not set |
| `CUDA_VISIBLE_DEVICES` | Control GPU visibility | GPU indices (e.g., `0,1`) | All GPUs |
| `FLAGS_fraction_of_gpu_memory_to_use` | Limit GPU memory (PaddlePaddle) | Float 0.0-1.0 | 1.0 |
| `LC_ALL`, `LANG` | Character encoding | `C.UTF-8` | System default |
| `LD_LIBRARY_PATH` | Library search path | Colon-separated paths | System default |

Sources: [parl/__init__.py:24](), [.teamcity/build.sh:26-29,126]()

### GPU Configuration

**Setting visible GPUs:**
```bash
# Use only GPU 0
export CUDA_VISIBLE_DEVICES=0
python train.py

# Use GPUs 0 and 2
export CUDA_VISIBLE_DEVICES=0,2
python train.py

# CPU-only mode
export CUDA_VISIBLE_DEVICES=""
python train.py
```

**Limiting GPU memory usage (PaddlePaddle):**
```bash
# Use only 5% of GPU memory per process
export FLAGS_fraction_of_gpu_memory_to_use=0.05
python train.py
```

This is particularly useful when running multiple processes or tests.

Sources: [.teamcity/build.sh:126]()

### Python Path Configuration

For development installations or when PaddlePaddle is in a non-standard location:

```bash
export PYTHONPATH=/path/to/parl:$PYTHONPATH
export PADDLE_PYTHON_PATH=/path/to/paddlepaddle
```

The `PADDLE_PYTHON_PATH` is used by CMake tests.

Sources: [CMakeLists.txt:29]()

---

## Platform-Specific Installation

### Linux Installation

Standard installation process. Ensure system dependencies are installed:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y cmake libgflags-dev libgoogle-glog-dev libomp-dev

# Install PARL
pip install parl

# Install backend
pip install paddlepaddle>=2.3.1
# Or for GPU
pip install paddlepaddle-gpu>=2.3.1
```

Sources: [.github/workflows/unittest.yml:46-50]()

### macOS Installation

```bash
# Install via pip (no system dependencies required for basic usage)
pip install parl

# Install backend
pip install paddlepaddle>=2.3.1
```

macOS supports all features except GPU acceleration (unless using eGPU).

### Windows Installation

```bash
# Install PARL
pip install parl

# Install backend
pip install paddlepaddle>=2.3.1
```

**Important Windows Limitations:**
- `xparl` distributed features are **not available**
- `@parl.remote_class` decorator is not imported
- `parl.connect()` function is not available
- Local training and algorithm development work normally

The remote module is conditionally imported only on non-Windows platforms:
```python
if not _IS_WINDOWS:
    from parl.remote import remote_class, connect
```

Sources: [parl/__init__.py:53-54]()

---

## Installation Workflow Summary

```mermaid
graph TB
    Start["Installation<br/>Decision"]
    
    CheckPlatform{"Platform?"}
    Linux["Linux/macOS"]
    Windows["Windows"]
    
    SystemDeps["Install system dependencies<br/>cmake, libgflags, etc.<br/>(Linux only)"]
    
    InstallMethod{"Installation<br/>Method?"}
    PipInstall["pip install parl"]
    SourceInstall["git clone && pip install -e ."]
    
    SelectBackend["Choose Backend:<br/>paddlepaddle or torch"]
    InstallBackend["pip install paddlepaddle>=2.3.1<br/>or<br/>pip install torch"]
    
    SetEnv["Optional: Set environment<br/>export PARL_BACKEND=paddle"]
    
    Verify["Verification:<br/>import parl<br/>print(parl.__version__)"]
    
    TestRemote{"Need distributed<br/>features?"}
    WindowsNote["Note: Not available<br/>on Windows"]
    StartXparl["Test with xparl:<br/>xparl start --port 8080"]
    
    Done["Installation Complete"]
    
    Start --> CheckPlatform
    CheckPlatform --> Linux
    CheckPlatform --> Windows
    
    Linux --> SystemDeps
    Windows --> InstallMethod
    SystemDeps --> InstallMethod
    
    InstallMethod --> PipInstall
    InstallMethod --> SourceInstall
    
    PipInstall --> SelectBackend
    SourceInstall --> SelectBackend
    
    SelectBackend --> InstallBackend
    InstallBackend --> SetEnv
    SetEnv --> Verify
    
    Verify --> TestRemote
    TestRemote -->|Yes + Windows| WindowsNote
    TestRemote -->|Yes + Linux/macOS| StartXparl
    TestRemote -->|No| Done
    
    WindowsNote --> Done
    StartXparl --> Done
    
    style Start fill:#f9f9f9
    style Done fill:#f9f9f9
```

Sources: [README.md:84-94](), [parl/__init__.py:23-54](), [setup.py:62-101]()

---

## Common Installation Issues

### Issue: Import Error - No Module Named 'parl'

**Symptom:**
```python
>>> import parl
ModuleNotFoundError: No module named 'parl'
```

**Solution:**
Ensure PARL is installed in the current Python environment:
```bash
pip install parl
# Verify installation
pip show parl
```

### Issue: Backend Not Detected

**Symptom:**
```
No backend framework found (paddle/torch)
```

**Solution:**
Install at least one backend:
```bash
pip install paddlepaddle>=2.3.1
# Or
pip install torch
```

Verify detection:
```python
import parl
# Check for log messages about backend selection
```

### Issue: Remote Features Not Available on Windows

**Symptom:**
```python
>>> from parl import remote_class
ImportError: cannot import name 'remote_class'
```

**Solution:**
Remote features are not supported on Windows. Use Linux or macOS for distributed training, or use Windows for local development only.

Sources: [parl/__init__.py:53-54]()

### Issue: PyZMQ Version Conflict

**Symptom:**
```
ERROR: pyzmq X.X.X does not match required version
```

**Solution:**
PARL requires specific PyZMQ versions based on Python version:
```bash
# For Python < 3.9
pip install pyzmq==18.1.1

# For Python >= 3.9
pip install pyzmq==22.3.0
```

Sources: [setup.py:74-75]()

### Issue: gRPC Protobuf Version Conflict

**Symptom:**
```
TypeError: Descriptors cannot not be created directly
```

**Solution:**
Ensure protobuf version is compatible:
```bash
pip install "protobuf>=3.14.0,<=3.20.0"
```

Sources: [setup.py:87]()

### Issue: TensorBoard Import Error

**Symptom:**
```
ImportError: cannot import name 'SummaryWriter'
```

**Solution:**
Reinstall TensorBoard dependencies:
```bash
pip install tensorboardX==2.5
pip install "tensorboard<=2.11.0"
```

Sources: [setup.py:79-80]()

---

## Next Steps

After successful installation:

1. **For local RL development**: See [Tutorial Examples](#5) for beginner and advanced tutorials
2. **For distributed training**: See [Getting Started with XPARL](#3.1) to set up a cluster
3. **For specific algorithms**: See [Single-Agent Algorithms](#4.1) or [Multi-Agent Algorithms](#4.2)
4. **For contributing**: See [Development and Testing](#8) for development environment setup

The installation provides access to all PARL features appropriate for your platform and chosen backend framework.

---

# Page: Package Installation

# Package Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [.teamcity/CHANGELOG.md](.teamcity/CHANGELOG.md)
- [.teamcity/Dockerfile](.teamcity/Dockerfile)
- [.teamcity/action_build.sh](.teamcity/action_build.sh)
- [.teamcity/build.sh](.teamcity/build.sh)
- [.teamcity/requirements.txt](.teamcity/requirements.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [parl/remote/tests/log_server_test.py](parl/remote/tests/log_server_test.py)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for installing the PARL package, including core dependencies, backend-specific requirements, and platform-specific considerations. For information about configuring PARL after installation, see [Environment Configuration](#7.2). For system requirements related to distributed training, see [Getting Started with XPARL](#3.1).

## Overview

PARL can be installed through pip or from source. The package has a modular dependency structure where core components are always installed, but deep learning backend frameworks (PaddlePaddle or PyTorch) must be installed separately based on your needs.

## Installation Methods

### Standard Installation via pip

The simplest installation method is using pip:

```bash
pip install parl
```

This installs the PARL package with all core dependencies but does not include any deep learning backend framework. You must separately install either PaddlePaddle or PyTorch based on your requirements.

**Sources:** [setup.py:62-101]()

### Development Installation from Source

For contributors or users who need the latest development version:

```bash
git clone https://github.com/PaddlePaddle/PARL.git
cd PARL
pip install -e .
```

The `-e` flag installs the package in editable mode, allowing modifications to take effect without reinstalling.

**Sources:** [.teamcity/action_build.sh:182-183](), [.teamcity/action_build.sh:204-205](), [.teamcity/build.sh:204]()

## Core Dependencies

PARL's core installation includes the following required packages, as specified in [setup.py:72-89]():

| Package | Version Requirement | Purpose |
|---------|-------------------|---------|
| `termcolor` | ≥1.1.0 | Console output colorization |
| `pyzmq` | 18.1.1 (Python <3.9)<br/>22.3.0 (Python ≥3.9) | ZeroMQ messaging for distributed system |
| `scipy` | ≥1.0.0 | Scientific computing utilities |
| `cloudpickle` | 1.3.0 (Python 2)<br/>1.6.0 (Python 3) | Serialization for remote execution |
| `tensorboardX` | 2.5 | TensorBoard logging interface |
| `tensorboard` | ≤2.11.0 | Visualization backend |
| `flask` | ≥1.0.4 | Web server for cluster monitor |
| `click` | (any) | CLI framework for xparl command |
| `psutil` | ≥5.6.2 | System resource monitoring |
| `flask_cors` | (any) | CORS support for web dashboard |
| `requests` | (any) | HTTP client for monitoring |
| `grpcio` | 1.37.0 | gRPC for heartbeat system |
| `protobuf` | ≥3.14.0, ≤3.20.0 | Protocol buffers |
| `pynvml` | (any) | NVIDIA GPU monitoring |

### Dependency Installation Flow

```mermaid
graph TB
    subgraph "User Installation"
        UserCmd["pip install parl"]
    end
    
    subgraph "Core Dependencies"
        CorePkgs["Core Packages<br/>(termcolor, scipy, click, etc.)"]
        RemotePkgs["Remote Execution<br/>(pyzmq, cloudpickle, grpcio)"]
        MonitorPkgs["Monitoring & Logging<br/>(flask, tensorboard, psutil)"]
        GPUPkgs["GPU Support<br/>(pynvml)"]
    end
    
    subgraph "Backend Selection"
        NoneBackend["No Backend<br/>(Core only)"]
        PaddleBackend["PaddlePaddle<br/>(separate install)"]
        TorchBackend["PyTorch<br/>(separate install)"]
    end
    
    subgraph "Entry Points"
        XparlCLI["xparl CLI<br/>console script"]
    end
    
    UserCmd --> CorePkgs
    UserCmd --> RemotePkgs
    UserCmd --> MonitorPkgs
    UserCmd --> GPUPkgs
    UserCmd --> XparlCLI
    
    CorePkgs -.->|"user must install"| PaddleBackend
    CorePkgs -.->|"user must install"| TorchBackend
    CorePkgs -.->|"or run without backend"| NoneBackend
```

**Sources:** [setup.py:72-89](), [setup.py:100]()

## Backend Framework Installation

PARL supports multiple deep learning backends. You must install at least one backend to use PARL's RL algorithms.

### PaddlePaddle Backend

For CPU-only training:

```bash
pip install paddlepaddle==2.3.1
```

For GPU training (CUDA 10.2):

```bash
pip install paddlepaddle-gpu==2.3.1
```

The CI/CD pipeline uses PaddlePaddle 2.3.1 as the reference version. Other versions may work but are not officially tested.

**Sources:** [.teamcity/action_build.sh:187-188](), [.teamcity/build.sh:208](), [.teamcity/build.sh:235]()

### PyTorch Backend

For PyTorch support:

```bash
pip install torch
```

PARL is tested with PyTorch versions compatible with Python 3.7+. Refer to [PyTorch's official installation guide](https://pytorch.org/get-started/locally/) for specific version and CUDA compatibility.

**Sources:** [.teamcity/action_build.sh:216](), [.teamcity/build.sh:223]()

### Backend Selection at Runtime

PARL selects the backend via the `PARL_BACKEND` environment variable. If not set, it attempts to auto-detect available frameworks. See [Environment Configuration](#7.2) for details.

## System Dependencies for Building from Source

When building from source or running tests, additional system libraries are required on Linux:

### Ubuntu/Debian

```bash
sudo apt-get update
sudo apt-get install -y cmake
sudo apt-get install -y libgflags-dev libgoogle-glog-dev libomp-dev unzip
sudo apt-get install -y libgtest-dev
```

For GPU support, TensorRT libraries may be required:

```bash
export LD_LIBRARY_PATH="/usr/local/TensorRT-6.0.1.5/lib:$LD_LIBRARY_PATH"
```

**Sources:** [.github/workflows/unittest.yml:46-51](), [.teamcity/Dockerfile:20-22](), [.teamcity/build.sh:27]()

### System Dependencies Mapping

| Library | Purpose | Required For |
|---------|---------|--------------|
| `cmake` | Build system | Testing, building C++ extensions |
| `libgflags-dev` | Command-line flag parsing | C++ testing utilities |
| `libgoogle-glog-dev` | Logging for C++ components | C++ testing utilities |
| `libomp-dev` | OpenMP parallelization | Performance optimization |
| `libgtest-dev` | Google Test framework | Unit testing |
| `unzip` | Archive extraction | Example dependencies |

**Sources:** [.teamcity/Dockerfile:20-22]()

## Additional Dependencies for Examples and Testing

Different examples require specific environment packages:

### For Testing

```bash
pip install -r .teamcity/requirements.txt
```

Contents of `.teamcity/requirements.txt`:
- `rarfile==3.1` - Archive handling
- `opencv-python` (version depends on Python version) - Image processing for Atari environments
- `gym` - OpenAI Gym environments
- `details` - Testing utilities
- `parameterized` - Parameterized testing

**Sources:** [.teamcity/requirements.txt:1-8]()

### For PyTorch Testing

```bash
pip install -r .teamcity/requirements_torch.txt
```

**Sources:** [.teamcity/action_build.sh:215]()

### Example-Specific Requirements

Each example directory contains its own `requirements.txt` files:

```
examples/
├── QuickStart/requirements.txt
├── DQN/requirements.txt
├── PPO/requirements_atari.txt
├── PPO/requirements_mujoco.txt
├── SAC/requirements.txt
├── TD3/requirements.txt
├── DDPG/requirements.txt
├── MADDPG/requirements.txt
├── ES/requirements.txt
└── A2C/requirements.txt
```

The CI system automatically strips `paddlepaddle` and `parl` entries from these files during testing to avoid version conflicts.

**Sources:** [.teamcity/build.sh:33-41](), [.teamcity/action_build.sh:35-39]()

## Python Version Compatibility

PARL officially supports Python 3.5 through 3.9:

```mermaid
graph LR
    subgraph "Supported Python Versions"
        Py35["Python 3.5"]
        Py36["Python 3.6"]
        Py37["Python 3.7"]
        Py38["Python 3.8"]
        Py39["Python 3.9"]
    end
    
    subgraph "CI Testing Matrix"
        CI36["CI: Python 3.6"]
        CI37["CI: Python 3.7"]
        CI38["CI: Python 3.8"]
        CI39["CI: Python 3.9"]
    end
    
    subgraph "Version-Specific Dependencies"
        PyZMQ1["pyzmq==18.1.1<br/>(Python <3.9)"]
        PyZMQ2["pyzmq==22.3.0<br/>(Python ≥3.9)"]
        CloudPickle1["cloudpickle==1.3.0<br/>(Python 2)"]
        CloudPickle2["cloudpickle==1.6.0<br/>(Python 3)"]
    end
    
    Py36 -.-> CI36
    Py37 -.-> CI37
    Py38 -.-> CI38
    Py39 -.-> CI39
    
    Py35 --> PyZMQ1
    Py36 --> PyZMQ1
    Py37 --> PyZMQ1
    Py38 --> PyZMQ1
    Py39 --> PyZMQ2
```

**Sources:** [setup.py:90-99](), [.teamcity/build.sh:192-196](), [.github/workflows/unittest.yml:32-33]()

### Version-Specific Considerations

1. **Python 3.9+**: Requires `pyzmq==22.3.0` due to compatibility issues with earlier versions
2. **Python 3.8**: Used as the default testing environment for examples
3. **Python 3.7**: Used for testing PyTorch backend compatibility
4. **Python <3.9**: Uses `pyzmq==18.1.1`

**Sources:** [setup.py:74-78](), [.teamcity/build.sh:214-228]()

## Platform-Specific Considerations

### Linux

Linux is the primary development and deployment platform. All features are fully supported.

- Distributed training (XPARL) is fully functional
- GPU support is available with appropriate CUDA installation
- Pre-commit hooks and style checking require Linux-compatible tools

**Sources:** [.teamcity/build.sh:27-30]()

### Windows

Windows support is limited:

- The `remote` module is disabled on Windows platforms due to multiprocessing limitations
- The `xparl` CLI may not function correctly
- Core RL algorithms (Model, Algorithm, Agent) work normally
- Package finding logic uses backslash-to-dot conversion for Windows paths

**Sources:** [setup.py:34-36]()

### macOS

macOS should work similarly to Linux for core features, though distributed training functionality may have limitations depending on the system configuration.

## Installation Verification

After installation, verify your setup:

### Basic Import Test

```bash
python -c "import parl; print(parl.__version__)"
```

This test is part of the CI pipeline via [CMakeLists.txt:72-73]():

```bash
cmake .. -DIS_TESTING_IMPORT=ON
ctest --output-on-failure
```

**Sources:** [.teamcity/action_build.sh:157-173](), [CMakeLists.txt:71-73]()

### Backend Verification

For PaddlePaddle:

```python
import parl
from parl.core.paddle import Model
print("PaddlePaddle backend loaded successfully")
```

For PyTorch:

```python
import os
os.environ['PARL_BACKEND'] = 'torch'
import parl
from parl.core.torch import Model
print("PyTorch backend loaded successfully")
```

### XPARL Verification

Verify the command-line tool is installed:

```bash
xparl --help
```

This should display the available commands. The `xparl` entry point is registered via [setup.py:100]():

```python
entry_points={"console_scripts": ["xparl=parl.remote.scripts:main"]}
```

**Sources:** [setup.py:100]()

## Complete Installation Examples

### Example 1: Basic Installation for PaddlePaddle

```bash
# Install PARL
pip install parl

# Install PaddlePaddle backend
pip install paddlepaddle==2.3.1

# Verify installation
python -c "import parl; print(parl.__version__)"
xparl --help
```

### Example 2: Development Setup with PyTorch

```bash
# Clone repository
git clone https://github.com/PaddlePaddle/PARL.git
cd PARL

# Install in editable mode
pip install -e .

# Install PyTorch backend
pip install torch

# Install testing dependencies
pip install -r .teamcity/requirements.txt

# Set backend preference
export PARL_BACKEND=torch

# Run tests
python -m pytest parl/tests/
```

### Example 3: GPU Training Setup on Ubuntu

```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install -y cmake libgflags-dev libgoogle-glog-dev libomp-dev

# Install PARL
pip install parl

# Install PaddlePaddle GPU version
pip install paddlepaddle-gpu==2.3.1

# Verify GPU availability
python -c "import paddle; print(paddle.device.get_device())"
```

**Sources:** [.teamcity/action_build.sh:175-194](), [.github/workflows/unittest.yml:44-55]()

## Troubleshooting Common Installation Issues

### Issue: `pyzmq` Installation Fails

If `pyzmq` installation fails, ensure you have the correct version for your Python version:

- Python <3.9: `pip install pyzmq==18.1.1`
- Python ≥3.9: `pip install pyzmq==22.3.0`

### Issue: `protobuf` Version Conflicts

PARL requires `protobuf>=3.14.0, <=3.20.0`. If you have conflicts with other packages:

```bash
pip install "protobuf>=3.14.0,<=3.20.0"
```

### Issue: Remote Module Not Available on Windows

On Windows, the remote module is not imported due to platform limitations. If you need distributed training, use Linux or WSL.

**Sources:** [setup.py:72-89]()

---

**Sources:** [setup.py:1-102](), [.teamcity/build.sh:1-283](), [.teamcity/action_build.sh:1-259](), [CMakeLists.txt:1-125](), [.teamcity/requirements.txt:1-8](), [.github/workflows/unittest.yml:1-114](), [.teamcity/Dockerfile:1-25]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [parl/__init__.py](parl/__init__.py)
- [parl/utils/__init__.py](parl/utils/__init__.py)
- [parl/utils/globvars.py](parl/utils/globvars.py)
- [parl/utils/machine_info.py](parl/utils/machine_info.py)
- [parl/utils/path_utils.py](parl/utils/path_utils.py)
- [parl/utils/tests/globvar_test.py](parl/utils/tests/globvar_test.py)

</details>



This document explains PARL's runtime configuration mechanisms, including backend framework selection, GPU/XPU device configuration, and global variable management. For information about installing PARL and its dependencies, see [Package Installation](#7.1).

## Overview

PARL's behavior can be configured through environment variables and global configuration objects. The primary configuration mechanisms are:

1. **Backend Selection**: Choose between PaddlePaddle, Fluid, or PyTorch implementations
2. **Device Configuration**: Control GPU/XPU visibility and allocation
3. **Global Configuration**: Store application-specific settings
4. **System Variables**: Control specific features like remote execution

---

## Backend Selection via PARL_BACKEND

PARL supports multiple deep learning backends that are selected at runtime through the `PARL_BACKEND` environment variable. The backend selection occurs during module initialization and determines which implementation of core abstractions (Model, Algorithm, Agent) will be loaded.

### Backend Selection Flow

```mermaid
graph TB
    Start["Import parl"]
    CheckEnv{"PARL_BACKEND<br/>environment<br/>variable set?"}
    ValidateBackend{"Backend value<br/>in ['fluid', 'paddle', 'torch']?"}
    HasPaddle{"_HAS_PADDLE<br/>==True?"}
    HasFluid{"_HAS_FLUID<br/>==True?"}
    HasTorch{"_HAS_TORCH<br/>==True?"}
    
    LoadPaddle["from parl.core.paddle import *<br/>paddle.disable_signal_handler()"]
    LoadFluid["from parl.core.fluid import *<br/>from parl.core.fluid.plutils.compiler import compile"]
    LoadTorch["from parl.core.torch import *"]
    WarnMultiple["logger.info: paddle and torch detected,<br/>using paddle by default"]
    Error["AssertionError:<br/>Invalid backend"]
    
    End["Backend loaded"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| ValidateBackend
    ValidateBackend -->|No| Error
    ValidateBackend -->|Yes, 'paddle'| LoadPaddle
    ValidateBackend -->|Yes, 'fluid'| LoadFluid
    ValidateBackend -->|Yes, 'torch'| LoadTorch
    
    CheckEnv -->|No| HasPaddle
    HasPaddle -->|Yes| HasTorch
    HasTorch -->|Yes| WarnMultiple
    WarnMultiple --> LoadPaddle
    HasTorch -->|No| LoadPaddle
    
    HasPaddle -->|No| HasFluid
    HasFluid -->|Yes| LoadFluid
    HasFluid -->|No| HasTorch
    
    LoadPaddle --> End
    LoadFluid --> End
    LoadTorch --> End
```

**Backend Selection Logic**

Sources: [parl/__init__.py:24-50]()

### Supported Backends

| Backend | Environment Value | Requirements | Core Module Path |
|---------|------------------|--------------|------------------|
| PaddlePaddle | `paddle` | `paddlepaddle>=2.3.1` | `parl.core.paddle` |
| Fluid (Legacy) | `fluid` | PaddlePaddle with Fluid API | `parl.core.fluid` |
| PyTorch | `torch` | `torch` installed | `parl.core.torch` |

### Usage Examples

**Explicit Backend Selection:**
```bash
# Use PyTorch backend
export PARL_BACKEND=torch
python train.py

# Use PaddlePaddle backend
export PARL_BACKEND=paddle
python train.py

# Use Fluid backend (legacy)
export PARL_BACKEND=fluid
python train.py
```

**Default Backend Selection:**
When `PARL_BACKEND` is not set, PARL automatically selects a backend based on availability:
1. If PaddlePaddle is installed, use `paddle` (default)
2. If only Fluid is available, use `fluid`
3. If only PyTorch is available, use `torch`
4. If both PaddlePaddle and PyTorch are installed, use `paddle` and log a warning

Sources: [parl/__init__.py:37-50](), [README.md:86-88]()

### Backend-Specific Initialization

The initialization process performs backend-specific setup:

- **PaddlePaddle**: Disables signal handlers to prevent conflicts with xparl job termination [parl/__init__.py:39-42]()
- **Fluid**: Imports compiler utilities for graph optimization [parl/__init__.py:33]()
- **PyTorch**: Validates that PyTorch is installed before loading [parl/__init__.py:35-36]()

Sources: [parl/__init__.py:23-51]()

---

## GPU Configuration

PARL provides utilities to detect and configure GPU usage through environment variables and runtime checks. GPU configuration affects both local training and distributed worker resource allocation.

### GPU Detection System

```mermaid
graph TB
    GetGPUCount["get_gpu_count()"]
    CheckEnv{"CUDA_VISIBLE_DEVICES<br/>set?"}
    ParseEnv["Parse comma-separated<br/>device IDs"]
    CountDevices["gpu_count = len(valid_ids)"]
    TryNvidiaSMI["Execute 'nvidia-smi -L'"]
    CountUUID["gpu_count = count('UUID')"]
    NoGPU["gpu_count = 0<br/>Log warning"]
    
    IsGPUAvail["is_gpu_available()"]
    CheckCount{"gpu_count > 0?"}
    CheckPaddle{"Backend compiled<br/>with CUDA?"}
    ReturnTrue["Return True"]
    ReturnFalse["Return False<br/>Log warning"]
    
    GetGPUCount --> CheckEnv
    CheckEnv -->|Yes| ParseEnv
    ParseEnv --> CountDevices
    CheckEnv -->|No| TryNvidiaSMI
    TryNvidiaSMI -->|Success| CountUUID
    TryNvidiaSMI -->|Failure| NoGPU
    CountDevices --> IsGPUAvail
    CountUUID --> IsGPUAvail
    NoGPU --> IsGPUAvail
    
    IsGPUAvail --> CheckCount
    CheckCount -->|Yes| CheckPaddle
    CheckCount -->|No| ReturnFalse
    CheckPaddle -->|Yes| ReturnTrue
    CheckPaddle -->|No| ReturnFalse
```

**GPU Detection and Validation Flow**

Sources: [parl/utils/machine_info.py:60-118]()

### CUDA_VISIBLE_DEVICES

The `CUDA_VISIBLE_DEVICES` environment variable controls which GPUs are visible to PARL and the underlying deep learning framework.

**Configuration Format:**
- Empty string: No GPUs available (forces CPU mode)
- Comma-separated integers: Specific GPU device IDs
- Not set: All GPUs visible, detected via `nvidia-smi`

**Examples:**
```bash
# Use GPU 0 only
export CUDA_VISIBLE_DEVICES=0
python train.py

# Use GPUs 1 and 3
export CUDA_VISIBLE_DEVICES=1,3
python train.py

# Force CPU mode
export CUDA_VISIBLE_DEVICES=""
python train.py

# Use all available GPUs (default)
unset CUDA_VISIBLE_DEVICES
python train.py
```

**Detection Logic:**

The `get_gpu_count()` function first checks `CUDA_VISIBLE_DEVICES`:
- If set, parses the comma-separated list and counts valid device IDs [parl/utils/machine_info.py:69-83]()
- If not set, executes `nvidia-smi -L` and counts UUIDs [parl/utils/machine_info.py:85-93]()
- Returns 0 if neither method succeeds

Sources: [parl/utils/machine_info.py:60-94]()

### GPU Availability Validation

The `is_gpu_available()` function performs additional validation beyond device detection:

1. **Device Count Check**: Verifies `get_gpu_count() > 0`
2. **Backend Compilation Check**: Ensures the selected backend was compiled with CUDA support
   - For PaddlePaddle: `paddle.is_compiled_with_cuda()` [parl/utils/machine_info.py:104-110]()
   - For Fluid: `fluid.is_compiled_with_cuda()` [parl/utils/machine_info.py:111-117]()
3. **Warning on Mismatch**: Logs a warning if GPUs are detected but backend lacks CUDA support

This prevents runtime errors when `CUDA_VISIBLE_DEVICES` is set but the backend cannot utilize GPUs.

Sources: [parl/utils/machine_info.py:97-118]()

---

## XPU Configuration

PARL supports Baidu Kunlun XPU devices for hardware-accelerated training. XPU configuration is controlled through PaddlePaddle-specific environment variables.

### FLAGS_selected_xpus

The `FLAGS_selected_xpus` environment variable specifies which XPU devices to use:

```bash
# Use XPU device 0
export FLAGS_selected_xpus=0
python train.py

# Use multiple XPU devices
export FLAGS_selected_xpus=0,1
python train.py
```

**XPU Detection Logic:**

```mermaid
graph TB
    IsXPUAvail["is_xpu_available()"]
    GetEnv["xpu_count = FLAGS_selected_xpus"]
    CheckCount{"xpu_count >= 0?"}
    CheckBackend{"Backend compiled<br/>with XPU?"}
    ReturnTrue["Return True"]
    ReturnFalse["Return False<br/>Log warning"]
    
    IsXPUAvail --> GetEnv
    GetEnv --> CheckCount
    CheckCount -->|No| ReturnFalse
    CheckCount -->|Yes| CheckBackend
    CheckBackend -->|Yes| ReturnTrue
    CheckBackend -->|No| ReturnFalse
```

**XPU Availability Check Flow**

The `is_xpu_available()` function:
1. Reads `FLAGS_selected_xpus` (default: `-1` if not set) [parl/utils/machine_info.py:127-129]()
2. Returns `False` if value is negative
3. Validates backend compilation:
   - For Fluid: `fluid.is_compiled_with_xpu()` [parl/utils/machine_info.py:132-137]()
   - For PaddlePaddle: `paddle.is_compiled_with_xpu()` [parl/utils/machine_info.py:138-144]()

Sources: [parl/utils/machine_info.py:121-145]()

---

## Global Configuration System

PARL provides a global configuration namespace for storing application-specific settings that need to be accessed across modules.

### GlobalConfig Class

```mermaid
classDiagram
    class SimpleNamespace {
        <<types.SimpleNamespace>>
    }
    
    class GlobalConfig {
        +load_argument(args: Namespace)
        +**custom_attributes
    }
    
    class global_config {
        <<singleton instance>>
        batch_size
        learning_rate
        ...custom_fields
    }
    
    SimpleNamespace <|-- GlobalConfig
    GlobalConfig --> global_config : "instantiates"
```

**Global Configuration Class Hierarchy**

Sources: [parl/utils/globvars.py:18-45]()

### Usage Pattern

The `global_config` singleton provides a namespace for storing arbitrary configuration values:

**Setting Configuration Values:**
```python
from parl.utils import global_config as config

# Direct attribute assignment
config.batch_size = 18
config.learning_rate = 3e-4
config.hidden_dim = 256
```

**Loading from argparse:**
```python
import argparse
from parl.utils import global_config as config

parser = argparse.ArgumentParser()
parser.add_argument('--embed_dim', type=int, default=128)
parser.add_argument('--n_head', type=int, default=1)

args = parser.parse_args()
config.load_argument(args)  # Copies all args attributes to config

# Now accessible as:
print(config.embed_dim)  # 128
print(config.n_head)     # 1
```

The `load_argument()` method transfers all attributes from an `argparse.Namespace` to the global config, logging a warning if any attribute would be overwritten [parl/utils/globvars.py:33-43]().

Sources: [parl/utils/globvars.py:23-45](), [parl/utils/tests/globvar_test.py:22-25]()

### Design Rationale

The global configuration system provides:
- **Centralized Access**: Configuration values accessible from any module via `from parl.utils import global_config`
- **Type Flexibility**: Supports arbitrary Python types as attributes
- **argparse Integration**: Seamless conversion from command-line arguments
- **No Boilerplate**: Avoids passing configuration objects through function signatures

Sources: [parl/utils/globvars.py:1-45]()

---

## Network Utilities

PARL provides utilities for network configuration in distributed training scenarios.

### Network Information Functions

| Function | Purpose | Return Type | Implementation |
|----------|---------|-------------|----------------|
| `get_ip_address()` | Get host IP address | `str` or `None` | [parl/utils/machine_info.py:28-57]() |
| `get_free_tcp_port()` | Find available TCP port | `str` | [parl/utils/machine_info.py:148-153]() |
| `is_port_available(port)` | Check if port is unused | `int` (0=used) | [parl/utils/machine_info.py:156-165]() |
| `get_port_from_range(start, end)` | Get random available port in range | `int` | [parl/utils/machine_info.py:168-174]() |

### IP Address Detection

The `get_ip_address()` function uses platform-specific methods:

**Linux/MacOS:**
1. Primary method: Create UDP socket to `8.8.8.8:80` and read local socket name [parl/utils/machine_info.py:39-44]()
2. Fallback: Use `socket.gethostbyname(socket.gethostname())` [parl/utils/machine_info.py:47-49]()

**Windows:**
- Directly use `socket.gethostbyname(socket.gethostname())` [parl/utils/machine_info.py:34-35]()

**Validation:**
- Returns `None` with warning if detected IP is `127.0.0.1` or `127.0.1.1` [parl/utils/machine_info.py:52-55]()

Sources: [parl/utils/machine_info.py:28-57]()

---

## Additional Environment Variables

### XPARL_ignore_core

When set, prevents loading of core PARL modules, useful for running xparl cluster utilities without importing deep learning frameworks:

```bash
export XPARL_ignore_core=1
xparl start --port 8037
```

This is used internally by xparl CLI tools to avoid unnecessary framework initialization.

Sources: [parl/__init__.py:23]()

### Platform-Specific Behavior

**Windows:**
- Remote execution features (`@remote_class`, `connect`) are disabled on Windows [parl/__init__.py:53-54]()
- Only local training mode is supported

**Linux/MacOS:**
- Full remote execution support available

Sources: [parl/__init__.py:53-54](), [README.md:86]()

---

## Configuration Summary

### Environment Variables Reference

| Variable | Purpose | Valid Values | Default Behavior |
|----------|---------|--------------|------------------|
| `PARL_BACKEND` | Select deep learning backend | `paddle`, `fluid`, `torch` | Auto-detect available framework |
| `CUDA_VISIBLE_DEVICES` | Control GPU visibility | Comma-separated GPU IDs or empty | All GPUs via `nvidia-smi` |
| `FLAGS_selected_xpus` | Control XPU device selection | Non-negative integer | `-1` (disabled) |
| `XPARL_ignore_core` | Skip core module loading | Any value | Load all modules |

### Configuration Precedence

```mermaid
graph LR
    Env["Environment<br/>Variables"]
    AutoDetect["Auto-Detection<br/>(nvidia-smi, etc.)"]
    Defaults["Framework<br/>Defaults"]
    Runtime["Runtime<br/>Configuration"]
    
    Env -->|"Highest<br/>Priority"| AutoDetect
    AutoDetect --> Defaults
    Defaults --> Runtime
    
    style Env fill:#f9f9f9
    style AutoDetect fill:#f9f9f9
    style Defaults fill:#f9f9f9
    style Runtime fill:#f9f9f9
```

**Configuration Priority Order**

1. **Environment Variables**: Explicit settings via `PARL_BACKEND`, `CUDA_VISIBLE_DEVICES`, etc.
2. **Auto-Detection**: System probing via `nvidia-smi`, framework availability checks
3. **Framework Defaults**: Built-in defaults when no configuration provided
4. **Runtime Configuration**: Dynamic settings via `global_config` or framework APIs

Sources: [parl/__init__.py:24-51](), [parl/utils/machine_info.py:60-145]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [.teamcity/CHANGELOG.md](.teamcity/CHANGELOG.md)
- [.teamcity/Dockerfile](.teamcity/Dockerfile)
- [.teamcity/action_build.sh](.teamcity/action_build.sh)
- [.teamcity/build.sh](.teamcity/build.sh)
- [.teamcity/requirements.txt](.teamcity/requirements.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [parl/remote/remote_class_serialization.py](parl/remote/remote_class_serialization.py)
- [parl/remote/test_utils.py](parl/remote/test_utils.py)
- [parl/remote/tests/cluster_monitor_2_test.py](parl/remote/tests/cluster_monitor_2_test.py)
- [parl/remote/tests/cluster_monitor_3_test.py](parl/remote/tests/cluster_monitor_3_test.py)
- [parl/remote/tests/cluster_monitor_test.py](parl/remote/tests/cluster_monitor_test.py)
- [parl/remote/tests/cluster_notebook_2_test.py](parl/remote/tests/cluster_notebook_2_test.py)
- [parl/remote/tests/cluster_notebook_test.py](parl/remote/tests/cluster_notebook_test.py)
- [parl/remote/tests/cluster_test.py](parl/remote/tests/cluster_test.py)
- [parl/remote/tests/get_set_attribute_notebook_test.py](parl/remote/tests/get_set_attribute_notebook_test.py)
- [parl/remote/tests/log_server_test.py](parl/remote/tests/log_server_test.py)
- [parl/remote/tests/mocking_env_test.py](parl/remote/tests/mocking_env_test.py)
- [parl/remote/tests/reset_job_test.py](parl/remote/tests/reset_job_test.py)
- [parl/remote/tests/reset_job_test_alone.py](parl/remote/tests/reset_job_test_alone.py)
- [parl/utils/test_utils.py](parl/utils/test_utils.py)
- [setup.py](setup.py)

</details>



This page provides an overview of PARL's development infrastructure, including the testing framework, CI/CD pipeline, and coding standards. Detailed information about specific topics can be found in the sub-pages:

- **Page 8.1: Testing Framework** - Comprehensive guide to the test infrastructure
- **Page 8.2: CI/CD Pipeline** - Detailed CI/CD configuration and workflows

## Development Environment Setup

PARL requires specific dependencies and tools for development and testing.

### Core Dependencies

The package dependencies are defined in [setup.py:72-89]() and include:

| Dependency Category | Packages | Purpose |
|-------------------|----------|---------|
| Deep Learning | PaddlePaddle or PyTorch | Backend framework |
| Distributed | pyzmq, grpcio, protobuf | Remote execution system |
| Logging | termcolor, tensorboardX, tensorboard | Visualization and logging |
| Web | flask, flask_cors | Cluster monitoring dashboard |
| System | psutil, pynvml | Resource monitoring |
| Serialization | cloudpickle, scipy | Data serialization |

### Development Installation

For development with immediate code reflection:

```bash
git clone https://github.com/PaddlePaddle/PARL.git
cd PARL
pip install -e .
```

The `-e` flag creates an editable installation where code changes take effect without reinstalling.

Sources: [setup.py:62-89]()

## Build and Package System

### Build System Architecture

PARL uses setuptools with custom package discovery implemented in [setup.py:28-40](). The build process integrates version management, dependency resolution, and CLI tool registration.

**Build System Components**

```mermaid
graph TB
    setup["setup.py"] --> findPkg["_find_packages()<br/>Lines 28-40"]
    setup --> findVer["find_version()<br/>Lines 49-59"]
    setup --> instReq["install_requires<br/>Lines 72-89"]
    setup --> entryPts["entry_points<br/>Line 100"]
    
    findPkg --> pkgList["Package List<br/>parl.*, parl.core.*, etc"]
    findVer --> version["__version__ from<br/>parl/__init__.py"]
    instReq --> deps["Dependencies:<br/>pyzmq, grpcio, flask, etc"]
    entryPts --> xparlCLI["xparl CLI<br/>parl.remote.scripts:main"]
    
    pkgList --> setupFunc["setuptools.setup()"]
    version --> setupFunc
    deps --> setupFunc
    xparlCLI --> setupFunc
    
    setupFunc --> wheel["Distribution Package<br/>.whl or .tar.gz"]
```

### Key Build Functions

- **`_find_packages()`** [setup.py:28-40](): Recursively discovers all Python packages by locating `__init__.py` files, supporting both Windows and Unix path formats
- **`find_version()`** [setup.py:49-59](): Extracts version string from `parl/__init__.py` using regex pattern matching
- **Entry Point Registration** [setup.py:100](): Registers `xparl` as a console script pointing to `parl.remote.scripts:main`

Sources: [setup.py:28-101]()

## Testing Infrastructure Overview

PARL uses a CMake-based testing system with CTest as the test runner. Tests are organized by category and can be executed in different configurations. See **Page 8.1: Testing Framework** for comprehensive details.

### Test Organization

**CMake Test Configuration System**

```mermaid
graph TB
    CMakeLists["CMakeLists.txt"] --> TestOpts["Test Options<br/>Lines 20-27"]
    TestOpts --> WithTesting["WITH_TESTING"]
    TestOpts --> IsTorchTest["IS_TESTING_TORCH"]
    TestOpts --> IsRemoteTest["IS_TESTING_REMOTE"]
    TestOpts --> IsSerialTest["IS_TESTING_SERIALLY"]
    TestOpts --> IsGPUTest["IS_TESTING_REMOTE_WITH_GPU"]
    
    TestOpts --> pyTestFunc["py_test()<br/>Lines 31-50"]
    pyTestFunc --> testDiscovery["GLOB_RECURSE *_test.py<br/>Lines 111-122"]
    testDiscovery --> ctestExec["ctest Execution"]
    
    buildSh[".teamcity/build.sh"] --> runTestCPU["run_test_with_cpu()<br/>Lines 146-169"]
    buildSh --> runTestGPU["run_test_with_gpu()<br/>Lines 124-144"]
    buildSh --> runExamples["run_example_test()<br/>Lines 32-90"]
    
    runTestCPU --> ctestExec
    runTestGPU --> ctestExec
```

### Test Categories and Patterns

| Category | File Pattern | CMake Flag | Description |
|----------|--------------|------------|-------------|
| Unit Tests | `*_test.py` | Default | Core functionality tests |
| Torch Tests | `*_test_torch.py` | `IS_TESTING_TORCH` | PyTorch backend tests |
| Paddle Tests | `*_test_paddle.py` | Default | PaddlePaddle backend tests |
| Remote Tests | `*remote*_test.py` | `IS_TESTING_REMOTE` | Distributed system tests |
| Serial Tests | `*_test_alone.py` | `IS_TESTING_SERIALLY` | Non-parallel tests |
| GPU Tests | `*remote*gpu*_test.py` | `IS_TESTING_REMOTE_WITH_GPU` | GPU-specific tests |

### Test Utility Classes

PARL provides specialized test utilities in [parl/utils/test_utils.py]():

- **`XparlTestCase`** [parl/utils/test_utils.py:30-86](): Base class for remote/distributed tests
  - `add_master()`: Starts a Master node on a free port
  - `add_worker(n_cpu)`: Spawns Worker processes via `xparl connect`
  - `remove_all_workers()`: Cleanly terminates all workers
  - Automatic cleanup in `tearDown()`

Example test structure from [parl/remote/tests/cluster_test.py:55-76]():

```python
class TestCluster(XparlTestCase):
    def test_actor_exception(self):
        self.add_master()
        self.add_worker(n_cpu=1)
        parl.connect('localhost:{}'.format(self.port))
        
        actor = Actor()  # @parl.remote_class decorated
        # Test logic here
```

### Running Tests Locally

```bash
# Basic test execution
mkdir build && cd build
cmake ..
ctest --output-on-failure -j20

# Category-specific tests
cmake .. -DIS_TESTING_TORCH=ON        # PyTorch tests only
cmake .. -DIS_TESTING_REMOTE=ON       # Remote module tests
cmake .. -DIS_TESTING_SERIALLY=ON     # Serial tests

# Via build script
bash .teamcity/build.sh test          # All tests
bash .teamcity/build.sh test py38     # Python 3.8 environment
```

Sources: [CMakeLists.txt:15-124](), [parl/utils/test_utils.py:30-86](), [parl/remote/tests/cluster_test.py:55-76](), [.teamcity/build.sh:124-169]()

## CI/CD Pipeline Overview

PARL uses dual CI systems for comprehensive testing: GitHub Actions for PR validation and TeamCity for extended testing. See **Page 8.2: CI/CD Pipeline** for detailed configuration.

### Multi-Platform CI Architecture

**CI System Integration**

```mermaid
graph TB
    PR["Pull Request to develop"] --> GHA["GitHub Actions<br/>.github/workflows/unittest.yml"]
    PR --> TC["TeamCity<br/>.teamcity/build.sh"]
    
    GHA --> CheckStyleJob["CheckStyle Job<br/>Lines 9-26"]
    GHA --> PaddleJob["PaddleTest Job<br/>Lines 28-55"]
    GHA --> TorchJob["TorchTest Job<br/>Lines 57-84"]
    GHA --> ExampleJob["ExampleTest Job<br/>Lines 86-113"]
    
    CheckStyleJob --> checkStyleFunc["check_style()<br/>.teamcity/action_build.sh:116-130"]
    PaddleJob --> testPaddle["test_paddle command<br/>Lines 175-195"]
    TorchJob --> testTorch["test_torch command<br/>Lines 197-224"]
    ExampleJob --> exampleFunc["example command<br/>Lines 34-96"]
    
    TC --> buildShMain["main() function<br/>Lines 243-282"]
    buildShMain --> testCmd["test command"]
    buildShMain --> checkCmd["check_style command"]
    buildShMain --> exampleCmd["example command"]
    
    testCmd --> runAllTest["run_all_test_with_pyenv()<br/>Lines 189-240"]
    runAllTest --> py36["Python 3.6 env"]
    runAllTest --> py37["Python 3.7 env"]
    runAllTest --> py38["Python 3.8 env"]
    runAllTest --> py39["Python 3.9 env"]
```

### GitHub Actions Workflows

GitHub Actions configuration in [.github/workflows/unittest.yml:1-114]() defines four parallel jobs:

1. **CheckStyle** [Lines 9-26](): Validates code formatting with pre-commit
2. **PaddleTest** [Lines 28-55](): Runs unit tests with PaddlePaddle (Python 3.8, 3.9)
3. **TorchTest** [Lines 57-84](): Runs unit tests with PyTorch (Python 3.8)
4. **ExampleTest** [Lines 86-113](): Validates all example implementations (Python 3.8)

### TeamCity Testing Matrix

TeamCity orchestrated by [.teamcity/build.sh:189-240]() tests multiple configurations:

| Python Version | PaddlePaddle Tests | PyTorch Tests | GPU Tests | Remote Tests |
|----------------|-------------------|---------------|-----------|--------------|
| 3.6 | ✓ | - | - | ✓ |
| 3.7 | ✓ | ✓ | - | ✓ |
| 3.8 | ✓ | - | ✓ | ✓ |
| 3.9 | ✓ | - | - | ✓ |

Key functions in the TeamCity build system:

- **`run_all_test_with_pyenv()`** [.teamcity/build.sh:189-240](): Main test orchestrator for each Python environment
- **`run_test_with_cpu()`** [.teamcity/build.sh:146-169](): Executes CPU-only tests via CTest
- **`run_test_with_gpu()`** [.teamcity/build.sh:124-144](): Executes GPU tests with GPU resources
- **`run_example_test()`** [.teamcity/build.sh:32-90](): Validates all example code

Sources: [.github/workflows/unittest.yml:1-114](), [.teamcity/build.sh:124-240](), [.teamcity/Dockerfile:16-24]()

## Code Style and Standards

PARL enforces consistent code style through automated checks integrated into the CI pipeline.

### Style Checking System

**Pre-commit Hook Integration**

```mermaid
graph TB
    preCommit["pre-commit Framework"] --> preCommitCfg[".pre-commit-config.yaml"]
    
    checkStyleFunc["check_style()<br/>.teamcity/action_build.sh:116-130"] --> installHooks["pre-commit install"]
    installHooks --> runChecks["pre-commit run -a"]
    
    runChecks --> pyStyle["Python Style Checks<br/>PEP 8 compliance"]
    runChecks --> cppStyle["C++ Style Checks<br/>clang-format"]
    
    pyStyle --> abort["abort() on failure<br/>Lines 110-114"]
    cppStyle --> abort
    
    abort --> gitDiff["Display git diff"]
    abort --> exitOne["exit 1"]
```

### Setting Up Style Checks

Install and configure pre-commit hooks:

```bash
# Install pre-commit tool
pip install pre-commit

# Install git hooks
pre-commit install

# Run all checks manually
pre-commit run -a
```

The `check_style()` function in [.teamcity/action_build.sh:116-130]() enforces style compliance:
- Installs pre-commit hooks
- Runs all configured checks
- Displays diffs for violations
- Exits with error code 1 on failure via `abort()` [Lines 110-114]()

### Style Check Execution Flow

1. **Local Development**: Pre-commit hooks run automatically on `git commit`
2. **CI Validation**: GitHub Actions CheckStyle job [.github/workflows/unittest.yml:21-26]() runs `check_style` command
3. **Failure Handling**: Style violations block merge until resolved

Sources: [.teamcity/action_build.sh:110-130](), [.github/workflows/unittest.yml:9-26]()

## Development Workflow

### Standard Contribution Process

**Development and Review Workflow**

```mermaid
graph TB
    fork["Fork Repository<br/>github.com/PaddlePaddle/PARL"] --> clone["Clone Locally<br/>git clone"]
    clone --> branch["Create Feature Branch<br/>git checkout -b feature-name"]
    branch --> develop["Implement Changes"]
    
    develop --> addTests["Write Unit Tests<br/>*_test.py files"]
    addTests --> localTest["Run Tests Locally<br/>ctest or build.sh"]
    localTest --> styleCheck["Run Style Checks<br/>pre-commit run -a"]
    
    styleCheck --> commit["Commit Changes<br/>git commit"]
    commit --> push["Push to Fork<br/>git push origin feature-name"]
    push --> pr["Create Pull Request<br/>Target: develop branch"]
    
    pr --> ciRun["CI Validation Runs"]
    ciRun --> ghActions["GitHub Actions<br/>4 parallel jobs"]
    ciRun --> teamcity["TeamCity<br/>Full test matrix"]
    
    ghActions --> ciPass{CI Pass?}
    teamcity --> ciPass
    
    ciPass -->|No| fixIssues["Fix Issues"]
    fixIssues --> commit
    
    ciPass -->|Yes| review["Code Review"]
    review --> changes{Changes<br/>Requested?}
    changes -->|Yes| fixIssues
    changes -->|No| merge["Merge to develop"]
```

### Test Development Guidelines

When adding new features, follow these testing practices:

1. **Test Location**: Place tests in appropriate test directories
   - Core tests: `parl/tests/`
   - Remote tests: `parl/remote/tests/`
   - Algorithm tests: alongside algorithm implementation

2. **Test Naming Convention**:
   - Unit tests: `*_test.py`
   - PyTorch tests: `*_test_torch.py`
   - PaddlePaddle tests: `*_test_paddle.py`
   - Serial tests: `*_test_alone.py`

3. **Use Test Utilities**: Inherit from `XparlTestCase` [parl/utils/test_utils.py:30]() for distributed tests

4. **Example Test Structure**:
```python
from parl.utils.test_utils import XparlTestCase
import parl

@parl.remote_class
class TestActor(object):
    def method(self):
        return "value"

class TestFeature(XparlTestCase):
    def test_basic_functionality(self):
        self.add_master()
        self.add_worker(n_cpu=1)
        parl.connect('localhost:{}'.format(self.port))
        
        actor = TestActor()
        result = actor.method()
        self.assertEqual(result, "value")
```

Sources: [.github/workflows/unittest.yml:1-114](), [parl/utils/test_utils.py:30-86](), [parl/remote/tests/cluster_test.py:25-66]()

## Example Development and Testing

PARL maintains comprehensive examples that are validated in CI. When contributing new examples, follow the established structure.

### Example Repository Structure

Standard example organization:

```
examples/AlgorithmName/
├── train.py               # Main training script
├── model.py              # Neural network model definition  
├── agent.py              # Agent implementation (optional)
├── requirements.txt      # Algorithm-specific dependencies
└── README.md             # Usage documentation
```

### Example Testing in CI

The `run_example_test()` function [.teamcity/build.sh:32-90]() validates examples:

**Example Test Execution Flow**

```mermaid
graph TB
    runExTest["run_example_test()<br/>Line 32"] --> modifyReqs["Remove PARL from requirements<br/>Lines 35-37"]
    
    modifyReqs --> quickstart["QuickStart Example<br/>Lines 39-41"]
    modifyReqs --> dqn["DQN Example<br/>Lines 43-45"]
    modifyReqs --> ppo["PPO Examples<br/>Lines 51-57"]
    modifyReqs --> sac["SAC Example<br/>Lines 59-61"]
    modifyReqs --> td3["TD3 Example<br/>Lines 63-65"]
    modifyReqs --> ddpg["DDPG Example<br/>Lines 71-73"]
    
    modifyReqs --> distES["ES with xparl cluster<br/>Lines 75-79"]
    modifyReqs --> distA2C["A2C with xparl cluster<br/>Lines 81-85"]
    modifyReqs --> maddpg["MADDPG Multi-Agent<br/>Lines 87-89"]
    
    distES --> xparlStart["xparl start --port 8837<br/>--cpu_num 24"]
    distA2C --> xparlStart2["xparl start --port 8110<br/>--cpu_num 5"]
    
    xparlStart --> trainScript["Run training script"]
    xparlStart2 --> trainScript
    quickstart --> trainScript
    dqn --> trainScript
    ppo --> trainScript
    sac --> trainScript
    td3 --> trainScript
    ddpg --> trainScript
    maddpg --> trainScript
    
    trainScript --> xparlStop["xparl stop"]
```

### Tested Example Algorithms

| Algorithm | Type | Cluster Required | Test Line |
|-----------|------|------------------|-----------|
| QuickStart | Simple RL | No | [39-41]() |
| DQN | Value-based | No | [43-45]() |
| DQN_variant | Value-based | No | [47-49]() |
| PPO | Policy-gradient | No | [51-57]() |
| SAC | Actor-critic | No | [59-61]() |
| TD3 | Actor-critic | No | [63-65]() |
| OAC | Actor-critic | No | [67-69]() |
| DDPG | Actor-critic | No | [71-73]() |
| ES | Evolution strategy | Yes (24 CPUs) | [75-79]() |
| A2C | Actor-critic | Yes (5 CPUs) | [81-85]() |
| MADDPG | Multi-agent | No | [87-89]() |

### Example Validation Process

Before each example test:
1. Remove `paddlepaddle` and `parl` from requirements [Lines 35-37]()
2. Install example-specific dependencies
3. Execute training script with limited steps/episodes
4. Uninstall dependencies to avoid conflicts

Distributed examples additionally:
- Start xparl cluster with specified CPU count
- Execute distributed training
- Stop cluster after completion

Sources: [.teamcity/build.sh:32-90](), [.teamcity/action_build.sh:34-96]()

## Test Infrastructure Details

### CMake Test Configuration

The [CMakeLists.txt:15-124]() file defines the test infrastructure with build options controlling test categories:

| CMake Option | Default | Purpose |
|--------------|---------|---------|
| `WITH_TESTING` | ON | Enable test build system |
| `IS_TESTING_SERIALLY` | OFF | Run non-parallel tests |
| `IS_TESTING_IMPORT` | OFF | Test package import |
| `IS_TESTING_TORCH` | OFF | Run PyTorch-specific tests |
| `IS_TESTING_FLUID` | OFF | Run Fluid backend tests |
| `IS_TESTING_REMOTE` | OFF | Run remote module tests |
| `IS_TESTING_REMOTE_WITH_GPU` | OFF | Run GPU remote tests |

### Test Discovery and Execution

The `py_test()` function [CMakeLists.txt:31-50]() wraps Python test files for CTest:

```cmake
function(py_test TARGET_NAME)
    # Extract file name and working directory
    get_filename_component(WORKING_DIR ${py_test_SRCS} DIRECTORY)
    get_filename_component(FILE_NAME ${py_test_SRCS} NAME)
    
    # Add CTest target
    add_test(NAME ${TARGET_NAME}
        COMMAND python -u ${FILE_NAME} ${py_test_ARGS}
        WORKING_DIRECTORY ${COMBINED_PATH})
    
    # Set 500 second timeout
    set_tests_properties(${TARGET_NAME} PROPERTIES TIMEOUT 500)
endfunction()
```

Test discovery patterns [Lines 77-122]():
- Default: `*_test.py` (excluding remote)
- Serial: `*_test_alone.py`
- Torch: `*_test_torch.py`
- Remote: `*remote*_test.py` (excluding GPU)
- GPU Remote: `*remote*gpu*_test.py`

Sources: [CMakeLists.txt:15-124]()

## Troubleshooting Common Development Issues

### Python Environment Issues

If you encounter issues with Python environments during testing:

1. Use separate virtual environments for different Python versions
2. Make sure to install the correct version of PaddlePaddle/PyTorch for your environment
3. Run tests with specific Python versions using the TeamCity build script:
   ```bash
   bash .teamcity/build.sh test py38  # Test with Python 3.8
   ```

### CUDA/GPU Testing Issues

For GPU-related testing issues:

1. Ensure CUDA is properly installed and visible
2. Verify that the appropriate GPU drivers are installed
3. Run GPU-specific tests:
   ```bash
   # In build directory
   cmake .. -DIS_TESTING_REMOTE_WITH_GPU=ON
   ctest --output-on-failure
   ```

Sources: [.teamcity/build.sh:124-244]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [.teamcity/CHANGELOG.md](.teamcity/CHANGELOG.md)
- [.teamcity/Dockerfile](.teamcity/Dockerfile)
- [.teamcity/action_build.sh](.teamcity/action_build.sh)
- [.teamcity/build.sh](.teamcity/build.sh)
- [.teamcity/requirements.txt](.teamcity/requirements.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [parl/remote/remote_class_serialization.py](parl/remote/remote_class_serialization.py)
- [parl/remote/test_utils.py](parl/remote/test_utils.py)
- [parl/remote/tests/cluster_monitor_2_test.py](parl/remote/tests/cluster_monitor_2_test.py)
- [parl/remote/tests/cluster_monitor_3_test.py](parl/remote/tests/cluster_monitor_3_test.py)
- [parl/remote/tests/cluster_monitor_test.py](parl/remote/tests/cluster_monitor_test.py)
- [parl/remote/tests/cluster_notebook_2_test.py](parl/remote/tests/cluster_notebook_2_test.py)
- [parl/remote/tests/cluster_notebook_test.py](parl/remote/tests/cluster_notebook_test.py)
- [parl/remote/tests/cluster_test.py](parl/remote/tests/cluster_test.py)
- [parl/remote/tests/get_set_attribute_notebook_test.py](parl/remote/tests/get_set_attribute_notebook_test.py)
- [parl/remote/tests/log_server_test.py](parl/remote/tests/log_server_test.py)
- [parl/remote/tests/mocking_env_test.py](parl/remote/tests/mocking_env_test.py)
- [parl/remote/tests/reset_job_test.py](parl/remote/tests/reset_job_test.py)
- [parl/remote/tests/reset_job_test_alone.py](parl/remote/tests/reset_job_test_alone.py)
- [parl/utils/test_utils.py](parl/utils/test_utils.py)
- [setup.py](setup.py)

</details>



This document describes the testing framework and infrastructure used in the PARL codebase. It covers the structure, conventions, and utilities for writing and running tests, including both unit and integration tests. The focus is on the mechanisms that ensure code correctness and reliability across the core RL framework and the distributed XPARL system.

For information about the continuous integration (CI) pipeline and automation, see [CI/CD Pipeline](#8.2). For details on coding standards and development practices, see [Development and Testing](#8).

---

## Purpose and Scope

This page explains:

- The organization and execution of tests in PARL.
- The use of custom test utilities, especially `XparlTestCase`.
- How tests are run across different environments (CPU, GPU, PaddlePaddle, PyTorch).
- The integration of the test framework with build tools (CMake, shell scripts).
- How to write, extend, and run tests for both local and distributed components.

---

## Overview of the Testing Infrastructure

PARL's testing framework is designed to support:

- **Unit tests** for core modules and distributed components.
- **Integration tests** for end-to-end scenarios, including distributed clusters.
- **Mocking and environment patching** for simulating different hardware and runtime conditions.
- **Multi-backend testing** (PaddlePaddle, PyTorch).
- **Automated test discovery and execution** via CMake and shell scripts.

### Diagram: High-Level Test Infrastructure

```mermaid
flowchart TB
    subgraph "Test Entry Points"
        A["CMakeLists.txt"]
        B[".teamcity/build.sh"]
        C[".teamcity/action_build.sh"]
        D[".github/workflows/unittest.yml"]
    end

    subgraph "Test Utilities"
        E["parl/utils/test_utils.py"]
        F["parl/remote/test_utils.py"]
    end

    subgraph "Test Suites"
        G["parl/remote/tests/"]
        H["examples/*/train.py"]
    end

    A --> G
    B --> A
    C --> A
    D --> B
    D --> C
    G --> E
    G --> F
    H --> B
    H --> C
```
Sources: [CMakeLists.txt:1-125](), [.teamcity/build.sh:1-283](), [.teamcity/action_build.sh:1-259](), [.github/workflows/unittest.yml:1-114](), [parl/utils/test_utils.py:1-86](), [parl/remote/test_utils.py:1-47]()

---

## Test Utilities and Base Classes

### XparlTestCase

The primary base class for distributed system tests is `XparlTestCase`, defined in `parl/utils/test_utils.py`. It extends `unittest.TestCase` and provides helper methods for:

- Spawning and managing master and worker processes.
- Allocating free TCP ports for test isolation.
- Cleaning up resources after tests.
- Adding and removing workers dynamically.

#### Key Methods

| Method                | Purpose                                                      |
|-----------------------|--------------------------------------------------------------|
| `setUp()`             | Initializes test context, allocates port, sets up processes. |
| `tearDown()`          | Cleans up all spawned processes and disconnects clients.     |
| `add_master()`        | Starts a master node process for distributed tests.          |
| `add_worker(n_cpu)`   | Starts a worker process with specified CPU count.            |
| `remove_all_workers()`| Terminates all worker processes.                             |

#### Example Usage

Most distributed tests in `parl/remote/tests/` inherit from `XparlTestCase` to ensure proper setup and teardown of cluster resources.

Sources: [parl/utils/test_utils.py:1-86](), [parl/remote/tests/cluster_test.py:22-80](), [parl/remote/tests/cluster_monitor_test.py:23-70]()

---

### Mocking and Parameterized Environments

For tests that require simulating different hardware or runtime environments (e.g., GPU presence, notebook execution), the framework provides:

- `MockingEnv` base class in `parl/remote/test_utils.py`
- `parameterized_class` decorators for generating test cases with different configurations

This allows tests to be run under various mocked conditions without changing the actual environment.

#### Example

```python
from parl.remote.test_utils import MockingEnv, env_config_for_test

@env_config_for_test
class TestMockingEnv(MockingEnv):
    def test_gpu_env(self):
        ret = parl.utils.machine_info.is_gpu_available()
        assert ret == self.return_value
```

Sources: [parl/remote/test_utils.py:1-47](), [parl/remote/tests/mocking_env_test.py:14-29]()

---

## Test Discovery and Execution

### Test File Naming Conventions

- **Unit tests**: Files ending with `_test.py`, `_test_paddle.py`, `_test_torch.py`, etc.
- **Serial/Isolated tests**: Files ending with `_test_alone.py` (run serially to avoid interference).
- **Import tests**: Special tests for importability, e.g., `import_test.py`.

### Test Collection and Execution

Test discovery and execution are managed by a combination of:

- **CMake**: Defines test targets and options for different test categories.
- **Shell scripts**: `.teamcity/build.sh` and `.teamcity/action_build.sh` orchestrate environment setup, dependency installation, and test execution.
- **GitHub Actions**: `.github/workflows/unittest.yml` triggers tests on pull requests and merges.

#### Diagram: Test Execution Flow

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        A["GitHub Actions"]
        B[".teamcity/build.sh"]
        C[".teamcity/action_build.sh"]
    end

    subgraph "Build System"
        D["CMakeLists.txt"]
    end

    subgraph "Test Runner"
        E["ctest"]
        F["python unittest"]
    end

    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    E --> F
```
Sources: [.github/workflows/unittest.yml:1-114](), [.teamcity/build.sh:1-283](), [.teamcity/action_build.sh:1-259](), [CMakeLists.txt:1-125]()

---

### CMake Test Options

CMake provides fine-grained control over which tests to run via options:

| Option                        | Description                                      |
|-------------------------------|--------------------------------------------------|
| `WITH_TESTING`                | Enable/disable all tests                         |
| `IS_TESTING_SERIALLY`         | Run serial/isolated tests                        |
| `IS_TESTING_IMPORT`           | Run importability tests                          |
| `IS_TESTING_DOCS`             | Run documentation build tests                    |
| `IS_TESTING_TORCH`            | Run tests for PyTorch backend                    |
| `IS_TESTING_FLUID`            | Run tests for Fluid backend                      |
| `IS_TESTING_REMOTE`           | Run distributed/remote tests                     |
| `IS_TESTING_REMOTE_WITH_GPU`  | Run remote tests with GPU                        |

Test files are discovered using `file(GLOB_RECURSE ...)` and added as test targets.

Sources: [CMakeLists.txt:15-125]()

---

## Example: Distributed Test Case Structure

Most distributed tests follow this structure:

1. Inherit from `XparlTestCase`.
2. Use `add_master()` and `add_worker()` to set up a test cluster.
3. Use `parl.connect()` to connect to the cluster.
4. Instantiate remote classes and perform assertions.
5. Rely on `tearDown()` for cleanup.

#### Example Test Skeleton

```python
class TestCluster(XparlTestCase):
    def test_actor_exception(self):
        self.add_master()
        self.add_worker(n_cpu=1)
        parl.connect('localhost:{}'.format(self.port))
        # ... test logic ...
```

Sources: [parl/remote/tests/cluster_test.py:55-80]()

---

## Mapping: Test Utilities to Code Entities

### Diagram: Test Utility Classes and Their Usage

```mermaid
classDiagram
    class "unittest.TestCase" {
        <<Python class>>
    }
    class "parl.utils.test_utils.XparlTestCase" {
        +setUp()
        +tearDown()
        +add_master()
        +add_worker()
        +remove_all_workers()
    }
    class "parl.remote.test_utils.MockingEnv" {
        +patch()
        +setUp()
    }
    class "TestCluster" {
        +test_actor_exception()
    }
    class "TestMockingEnv" {
        +test_gpu_env()
    }

    "parl.utils.test_utils.XparlTestCase" --|> "unittest.TestCase"
    "TestCluster" --|> "parl.utils.test_utils.XparlTestCase"
    "parl.remote.test_utils.MockingEnv" --|> "unittest.TestCase"
    "TestMockingEnv" --|> "parl.remote.test_utils.MockingEnv"
```
Sources: [parl/utils/test_utils.py:30-86](), [parl/remote/test_utils.py:28-47](), [parl/remote/tests/cluster_test.py:55-80](), [parl/remote/tests/mocking_env_test.py:20-25]()

---

## Running Tests Locally

To run all tests locally:

1. **Install dependencies** as specified in `setup.py` and `.teamcity/requirements.txt`.
2. **Build and run tests** using CMake and ctest, or directly via shell scripts.

Example commands:

```bash
# Install dependencies
pip install -r .teamcity/requirements.txt
pip install paddlepaddle==2.3.1  # or torch

# Build and run tests
mkdir build && cd build
cmake ..
ctest --output-on-failure
```

Alternatively, use the provided shell scripts:

```bash
bash .teamcity/build.sh test
# or
bash .teamcity/action_build.sh test_paddle
```

Sources: [setup.py:62-101](), [.teamcity/requirements.txt:1-8](), [.teamcity/build.sh:243-280](), [.teamcity/action_build.sh:226-256]()

---

## Summary

- The PARL testing framework is built on top of `unittest` with custom utilities for distributed and backend-agnostic testing.
- `XparlTestCase` and `MockingEnv` are the main base classes for writing robust, isolated, and environment-aware tests.
- Test discovery and execution are automated via CMake, shell scripts, and CI workflows.
- Tests cover both local and distributed scenarios, ensuring reliability across all supported backends and deployment modes.

For more on CI automation, see [CI/CD Pipeline](#8.2).

---

**Sources:**  
[CMakeLists.txt:1-125](), [.teamcity/build.sh:1-283](), [.teamcity/action_build.sh:1-259](), [.github/workflows/unittest.yml:1-114](), [parl/utils/test_utils.py:1-86](), [parl/remote/test_utils.py:1-47](), [parl/remote/tests/cluster_test.py:22-80](), [parl/remote/tests/cluster_monitor_test.py:23-70](), [parl/remote/tests/mocking_env_test.py:14-29](), [setup.py:62-101](), [.teamcity/requirements.txt:1-8]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [.teamcity/CHANGELOG.md](.teamcity/CHANGELOG.md)
- [.teamcity/Dockerfile](.teamcity/Dockerfile)
- [.teamcity/action_build.sh](.teamcity/action_build.sh)
- [.teamcity/build.sh](.teamcity/build.sh)
- [.teamcity/requirements.txt](.teamcity/requirements.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [parl/remote/tests/log_server_test.py](parl/remote/tests/log_server_test.py)
- [setup.py](setup.py)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the PARL codebase. It covers the automated processes for code style checking, unit testing, backend compatibility, and example validation, as implemented via GitHub Actions and supporting scripts. The focus is on the technical structure, workflow, and code-level integration of the CI/CD system.

For information about the local and integration testing framework, see [Testing Framework](#8.1). For developer setup and environment configuration, see [Installation and Setup](#7).

---

## Purpose and Scope

The CI/CD pipeline ensures that all code changes to PARL are automatically validated for:

- Code style compliance
- Correctness across supported Python versions
- Compatibility with both PaddlePaddle and PyTorch backends
- Functionality of example scripts
- Reproducibility and reliability of distributed and multi-agent features

This page details the workflow orchestration, key scripts, and code entities involved in the CI/CD process.

---

## High-Level CI/CD Workflow

The CI/CD pipeline is orchestrated using GitHub Actions, which triggers jobs on pull requests to the `develop` branch. The workflow is defined in `.github/workflows/unittest.yml` and delegates build and test logic to shell scripts in `.teamcity/`.

### Diagram: "CI/CD Workflow and Code Entities"

```mermaid
flowchart TB
    subgraph "GitHub Actions"
        GH[".github/workflows/unittest.yml"]
    end
    subgraph "Build Scripts"
        ActionBuild[".teamcity/action_build.sh"]
        BuildSh[".teamcity/build.sh"]
    end
    subgraph "Test Infrastructure"
        CMake["CMakeLists.txt"]
        Dockerfile[".teamcity/Dockerfile"]
        ReqTxt[".teamcity/requirements.txt"]
    end
    subgraph "PARL Codebase"
        SetupPy["setup.py"]
        ExampleScripts["examples/*/train.py"]
        ParlTests["parl/tests/*"]
        RemoteTests["parl/remote/tests/*"]
    end

    GH -->|triggers| ActionBuild
    GH -->|triggers| BuildSh
    ActionBuild -->|calls| CMake
    BuildSh -->|calls| CMake
    ActionBuild -->|installs| ReqTxt
    BuildSh -->|installs| ReqTxt
    ActionBuild -->|runs| ExampleScripts
    ActionBuild -->|runs| ParlTests
    ActionBuild -->|runs| RemoteTests
    BuildSh -->|runs| ExampleScripts
    CMake -->|configures| ParlTests
    CMake -->|configures| RemoteTests
    Dockerfile -->|provides| BuildEnv["Build Environment"]
    SetupPy -->|package install| ActionBuild
    SetupPy -->|package install| BuildSh
```
Sources:  
- [.github/workflows/unittest.yml:1-114]()
- [.teamcity/action_build.sh:1-259]()
- [.teamcity/build.sh:1-283]()
- [CMakeLists.txt:1-125]()
- [setup.py:1-102]()
- [.teamcity/requirements.txt:1-8]()
- [.teamcity/Dockerfile:1-25]()

---

## GitHub Actions Workflow

The main workflow file is `.github/workflows/unittest.yml`. It defines four jobs:

| Job Name      | Purpose                                 | Python Versions | Key Script Called                |
|---------------|-----------------------------------------|----------------|----------------------------------|
| CheckStyle    | Code style check using pre-commit       | 3.7            | `.teamcity/action_build.sh check_style` |
| PaddleTest    | Unit tests with PaddlePaddle backend    | 3.8, 3.9       | `.teamcity/action_build.sh test_paddle` |
| TorchTest     | Unit tests with PyTorch backend         | 3.8            | `.teamcity/action_build.sh test_torch`  |
| ExampleTest   | Run example scripts for smoke testing   | 3.8            | `.teamcity/action_build.sh example`     |

Each job sets up the environment, installs dependencies, and invokes the appropriate shell script.

Sources:  
- [.github/workflows/unittest.yml:1-114]()

---

## Build and Test Scripts

### `.teamcity/action_build.sh`

This is the main entry point for CI jobs. It provides functions for:

- Code style checking (`check_style`)
- Running all PaddlePaddle-based tests (`run_all_test_with_paddle`)
- Running all PyTorch-based tests (`run_all_test_with_torch`)
- Running example scripts (`run_example_test`)
- Import and CPU test orchestration

It uses CMake to configure and run Python-based tests, and manages environment setup and teardown.

### `.teamcity/build.sh`

This script is similar in function but is more focused on running example tests and style checks, and supports running tests across multiple Python environments.

### Diagram: "Key Shell Script Functions and Test Flow"

```mermaid
flowchart TD
    ActionBuild[".teamcity/action_build.sh"]
    BuildSh[".teamcity/build.sh"]
    CMake["CMakeLists.txt"]
    PreCommit["pre-commit"]
    ExampleTest["run_example_test"]
    PaddleTest["run_all_test_with_paddle"]
    TorchTest["run_all_test_with_torch"]
    ImportTest["run_import_test"]
    CPUtest["run_test_with_cpu"]
    ExampleScripts["examples/*/train.py"]
    ParlTests["parl/tests/*"]
    RemoteTests["parl/remote/tests/*"]

    ActionBuild -->|calls| PreCommit
    ActionBuild -->|calls| PaddleTest
    ActionBuild -->|calls| TorchTest
    ActionBuild -->|calls| ExampleTest
    ActionBuild -->|calls| ImportTest
    ActionBuild -->|calls| CPUtest
    PaddleTest -->|calls| ImportTest
    PaddleTest -->|calls| CPUtest
    TorchTest -->|calls| CPUtest
    ExampleTest -->|runs| ExampleScripts
    CPUtest -->|runs| ParlTests
    CPUtest -->|runs| RemoteTests
    BuildSh -->|calls| ExampleTest
    BuildSh -->|calls| PreCommit
    CMake -->|configures| ParlTests
    CMake -->|configures| RemoteTests
```
Sources:  
- [.teamcity/action_build.sh:1-259]()
- [.teamcity/build.sh:1-283]()
- [CMakeLists.txt:1-125]()

---

## Test Categories and Coverage

The CI/CD pipeline covers the following test categories:

| Test Category         | Description                                                                 | Triggered By                | Code Reference                |
|----------------------|-----------------------------------------------------------------------------|-----------------------------|-------------------------------|
| Code Style           | Checks code formatting and linting using pre-commit                         | CheckStyle job              | `.teamcity/action_build.sh`, `pre-commit` |
| PaddlePaddle Tests   | Unit and integration tests with PaddlePaddle backend                        | PaddleTest job              | `.teamcity/action_build.sh`, `CMakeLists.txt` |
| PyTorch Tests        | Unit and integration tests with PyTorch backend                             | TorchTest job               | `.teamcity/action_build.sh`, `CMakeLists.txt` |
| Example Scripts      | Runs selected example scripts for smoke testing                             | ExampleTest job             | `.teamcity/action_build.sh`, `examples/*` |
| Import Tests         | Verifies that the package can be imported in various environments           | All test jobs               | `.teamcity/action_build.sh`, `CMakeLists.txt` |
| Distributed/Remote   | Tests distributed features and remote execution (via xparl)                 | PaddleTest, TorchTest jobs  | `parl/remote/tests/*`, `CMakeLists.txt` |

Sources:  
- [.teamcity/action_build.sh:1-259]()
- [CMakeLists.txt:1-125]()
- [parl/remote/tests/log_server_test.py:1-176]()

---

## Test Execution and Environment Matrix

The pipeline tests across multiple Python versions and backends. The matrix is defined in the workflow YAML and implemented in the shell scripts.

| Backend        | Python Versions Tested | Example Scripts | Distributed Features | Code Path(s)                |
|----------------|-----------------------|-----------------|---------------------|-----------------------------|
| PaddlePaddle   | 3.8, 3.9              | Yes             | Yes                 | `.teamcity/action_build.sh`, `CMakeLists.txt` |
| PyTorch        | 3.8                   | Yes             | Yes                 | `.teamcity/action_build.sh`, `CMakeLists.txt` |

Sources:  
- [.github/workflows/unittest.yml:1-114]()
- [.teamcity/action_build.sh:1-259]()

---

## CMake-Based Python Test Discovery

The `CMakeLists.txt` file defines custom functions (`py_test`, `import_test`, etc.) to discover and run Python test scripts. It uses file globbing to find test files matching patterns such as `*_test.py`, `*_test_torch.py`, and `*_test_alone.py`, and configures them as CTest targets.

### Table: CMake Test Options

| CMake Option                | Purpose                                      |
|-----------------------------|----------------------------------------------|
| WITH_TESTING                | Enable/disable all testing                   |
| IS_TESTING_SERIALLY         | Run tests that cannot be parallelized        |
| IS_TESTING_IMPORT           | Test package importability                   |
| IS_TESTING_TORCH            | Test PyTorch-specific code                   |
| IS_TESTING_REMOTE           | Test distributed/remote features             |
| IS_TESTING_REMOTE_WITH_GPU  | Test distributed features with GPU           |

Sources:  
- [CMakeLists.txt:1-125]()

---

## Example Test Execution

The example test functions in the build scripts (`run_example_test`) install dependencies, run training scripts for each example, and uninstall dependencies after each run. This ensures that example scripts are always tested in a clean environment.

### Table: Example Scripts Tested

| Example Name   | Script Path                        | Tested By Function      |
|----------------|-----------------------------------|------------------------|
| QuickStart     | `examples/QuickStart/train.py`     | `run_example_test`     |
| DQN            | `examples/DQN/train.py`            | `run_example_test`     |
| PPO            | `examples/PPO/train.py`            | `run_example_test`     |
| SAC            | `examples/SAC/train.py`            | `run_example_test`     |
| TD3            | `examples/TD3/train.py`            | `run_example_test`     |
| OAC            | `examples/OAC/train.py`            | `run_example_test`     |
| DDPG           | `examples/DDPG/train.py`           | `run_example_test`     |
| MADDPG         | `examples/MADDPG/train.py`         | `run_example_test`     |
| ES             | `examples/ES/train.py`             | `run_example_test`     |
| A2C            | `examples/A2C/train.py`            | `run_example_test`     |

Sources:  
- [.teamcity/action_build.sh:34-96]()
- [.teamcity/build.sh:32-90]()

---

## Docker and Build Environment

The `.teamcity/Dockerfile` defines a development image based on a PaddlePaddle production image, installing system dependencies required for building and testing (e.g., `libgtest-dev`, `libgflags-dev`). This ensures a consistent environment for CI jobs.

Sources:  
- [.teamcity/Dockerfile:1-25]()

---

## Artifact and Package Management

The `setup.py` file defines the package metadata, dependencies, and entry points. It is used by the build scripts to install the local package before running tests, ensuring that the installed version matches the source.

Sources:  
- [setup.py:1-102]()

---

## Summary Table: Key CI/CD Code Entities

| Entity/Script                       | Role in CI/CD Pipeline                        |
|-------------------------------------|-----------------------------------------------|
| `.github/workflows/unittest.yml`    | Defines CI workflow and job matrix            |
| `.teamcity/action_build.sh`         | Main build and test orchestration script      |
| `.teamcity/build.sh`                | Additional build/test script for TeamCity     |
| `CMakeLists.txt`                    | Test discovery and configuration              |
| `.teamcity/requirements.txt`        | Python dependencies for tests                 |
| `.teamcity/Dockerfile`              | Build environment definition                  |
| `setup.py`                          | Package installation and dependency control   |
| `examples/*/train.py`               | Example scripts for smoke testing             |
| `parl/tests/*`, `parl/remote/tests/*` | Unit and integration tests                   |

Sources:  
- All files referenced above

---

## CI/CD Pipeline in the Context of PARL System Architecture

The CI/CD pipeline validates all major system components and deployment modes described in the [System Architecture diagrams](#1), including:

- Core RL abstractions (Model, Algorithm, Agent)
- Backend support (PaddlePaddle, PyTorch)
- Distributed execution (xparl)
- Example and application scripts

This ensures that changes to any subsystem are automatically checked for correctness, compatibility, and reproducibility.

---

## Additional Resources

- For details on the test framework and how to write or run tests locally, see [Testing Framework](#8.1).
- For information on cluster and distributed system testing, see [Distributed Computing with XPARL](#3).

---

---

# Page: Security Considerations

# Security Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [parl/__init__.py](parl/__init__.py)
- [parl/remote/client.py](parl/remote/client.py)
- [parl/remote/cluster_monitor.py](parl/remote/cluster_monitor.py)
- [parl/remote/job.py](parl/remote/job.py)
- [parl/remote/master.py](parl/remote/master.py)
- [parl/remote/remote_constants.py](parl/remote/remote_constants.py)
- [parl/remote/remote_decorator.py](parl/remote/remote_decorator.py)
- [parl/remote/scripts.py](parl/remote/scripts.py)
- [parl/remote/tests/remote_class_test.py](parl/remote/tests/remote_class_test.py)
- [parl/remote/tests/utils_test.py](parl/remote/tests/utils_test.py)
- [parl/remote/utils.py](parl/remote/utils.py)
- [parl/remote/worker.py](parl/remote/worker.py)

</details>



This document describes the security implications of using PARL's distributed computing system (XPARL), with a focus on the risks and best practices associated with arbitrary code execution in a cluster environment. It is intended for system administrators, cluster operators, and advanced users deploying PARL in multi-user or multi-machine settings.

This page does **not** cover general installation or development security (see [Installation and Setup](#7) and [Development and Testing](#8)), nor does it address algorithmic robustness or adversarial RL topics.

---

## Purpose and Scope

- **Purpose:**  
  To explain the security model of XPARL, highlight the risks of arbitrary code execution, and provide actionable recommendations for secure cluster deployment.

- **Scope:**  
  - Security risks inherent to XPARL's design (arbitrary code execution, file transfer, network exposure).
  - Best practices for cluster isolation and user access control.
  - Code-level mechanisms that enable or mitigate these risks.

---

## 1. Security Model of XPARL

### 1.1. Arbitrary Code Execution by Design

XPARL enables users to execute arbitrary Python code on remote machines in a cluster. This is a core feature, not a vulnerability, and is necessary to support the wide variety of RL environments and user-defined logic.

- **Mechanism:**  
  - User code is serialized (using `pickle`/`cloudpickle`) and sent to remote workers for execution.
  - Remote workers execute this code with the same privileges as the worker process.

- **Implications:**  
  - Any user with access to the cluster can run code that reads, modifies, or deletes files, accesses network resources, or otherwise controls the remote machine.
  - There is no sandboxing or privilege separation between user code and the worker process.

#### Code Entities Involved

| Component         | Code Entity / File Path                | Role                                      |
|-------------------|----------------------------------------|-------------------------------------------|
| Client            | `parl/remote/client.py:34-385`         | Submits jobs, serializes code/files       |
| Worker            | `parl/remote/worker.py:41-473`         | Receives jobs, executes user code         |
| Job               | `parl/remote/job.py:55-472`            | Executes user code in subprocess          |
| Remote Decorator  | `parl/remote/remote_decorator.py:25-114` | Enables remote execution via `@remote_class` |

**Sources:**  
[README.md:130-143](), [parl/remote/client.py:34-385](), [parl/remote/worker.py:41-473](), [parl/remote/job.py:55-472](), [parl/remote/remote_decorator.py:25-114]()

---

### 1.2. Security Model Diagram

**Title:** "XPARL Security Model: Code Execution Flow"

```mermaid
flowchart TD
    subgraph "User Code"
        A["train.py"]
        B["@parl.remote_class"]
    end
    subgraph "Client Process"
        C["Client (parl/remote/client.py)"]
    end
    subgraph "Master Node"
        D["Master (parl/remote/master.py)"]
    end
    subgraph "Worker Node"
        E["Worker (parl/remote/worker.py)"]
        F["Job (parl/remote/job.py)"]
    end

    A --> B
    B --> C
    C -- "pickle code/files" --> D
    D -- "allocate job" --> E
    E -- "start job process" --> F
    C -- "send code/files" --> F
    F -- "execute arbitrary user code" --> F
```

**Sources:**  
[parl/remote/client.py:34-385](), [parl/remote/worker.py:41-473](), [parl/remote/job.py:55-472](), [README.md:130-143]()

---

## 2. Risks and Threats

### 2.1. Arbitrary Code Execution

- **Description:**  
  Any code submitted by a user is executed with the privileges of the worker process. This includes:
  - File system access (read/write/delete)
  - Network access (open sockets, download/upload data)
  - Process control (spawn/kill processes)
  - System calls

- **No Sandboxing:**  
  There is no built-in sandboxing, chroot, or containerization in XPARL.

- **Serialization Risks:**  
  Use of `pickle`/`cloudpickle` for code and data transfer means that deserialization itself can trigger code execution.

**Sources:**  
[README.md:130-143](), [parl/remote/client.py:34-385](), [parl/remote/job.py:55-472]()

---

### 2.2. Network Exposure

- **Cluster Communication:**  
  - XPARL uses ZeroMQ and gRPC for communication between clients, master, and workers.
  - By default, cluster ports are bound to all interfaces (`tcp://*`), unless otherwise configured.

- **Risks:**  
  - If cluster ports are exposed to untrusted networks (e.g., public internet), attackers can connect and submit arbitrary jobs.
  - There is no authentication or encryption on the control or data planes.

**Sources:**  
[parl/remote/master.py:67-312](), [parl/remote/worker.py:41-473](), [parl/remote/client.py:34-385]()

---

### 2.3. File Transfer and Data Leakage

- **Mechanism:**  
  - User code and additional files are transferred from client to worker using `cloudpickle` and sent over the network.
  - Files may include sensitive data or credentials.

- **Risks:**  
  - Files are transferred in plaintext.
  - Malicious code can exfiltrate data from the worker node.

**Sources:**  
[parl/remote/client.py:107-169](), [parl/remote/job.py:231-283]()

---

## 3. Best Practices for Secure Deployment

### 3.1. Cluster Isolation

| Recommendation | Description |
|----------------|-------------|
| **Restrict Network Access** | Bind XPARL ports to private interfaces only. Use firewalls to block external access. |
| **Private Networks** | Deploy clusters on isolated, trusted networks (e.g., VPN, VPC). |
| **No Public Exposure** | Never expose XPARL ports to the public internet. |

**Sources:**  
[README.md:140-141]()

---

### 3.2. User and Machine Trust

| Recommendation | Description |
|----------------|-------------|
| **Trusted Machines Only** | Only allow machines you control to join the cluster as workers. |
| **Trusted Users Only** | Only allow users you trust to submit jobs or connect as clients. |
| **No Untrusted Code** | Do not execute code from untrusted sources on the cluster. |

**Sources:**  
[README.md:139-142]()

---

### 3.3. Operating System and User Privileges

| Recommendation | Description |
|----------------|-------------|
| **Run as Non-Root** | Run XPARL worker processes as non-root users with minimal privileges. |
| **Filesystem Permissions** | Limit worker process access to only necessary directories. |
| **Containerization** | Consider running workers in containers (e.g., Docker) for additional isolation. |

**Sources:**  
[README.md:139-142]()

---

### 3.4. Monitoring and Auditing

| Recommendation | Description |
|----------------|-------------|
| **Enable Cluster Monitoring** | Use the built-in web dashboard to monitor active jobs and resource usage. |
| **Log Access** | Regularly review logs for suspicious activity. |
| **Audit File Transfers** | Track which files are distributed to workers. |

**Sources:**  
[parl/remote/cluster_monitor.py:21-147](), [parl/remote/scripts.py:100-374]()

---

### 3.5. Security Checklist Table

| Security Aspect         | Recommendation                                      | Code/Config Location                |
|------------------------|-----------------------------------------------------|-------------------------------------|
| Network Exposure       | Bind to private IPs, firewall cluster ports         | `xparl start --port`, OS firewall   |
| User Trust             | Restrict cluster access to trusted users/machines   | Cluster deployment policy           |
| Code Execution         | Never run untrusted code                            | User policy                         |
| Privilege Separation   | Run as non-root, use containers if possible         | OS user management, Docker          |
| Monitoring             | Use web dashboard, review logs                      | `parl/remote/cluster_monitor.py`    |

---

## 4. Code Entities and Security-Relevant Flows

### 4.1. Code Entities Involved in Remote Execution

**Title:** "Mapping: XPARL Security-Relevant Code Entities"

```mermaid
flowchart TD
    subgraph "Client Side"
        A["parl/remote/client.py:Client"]
        B["parl/remote/remote_decorator.py:remote_class"]
    end
    subgraph "Master Node"
        C["parl/remote/master.py:Master"]
    end
    subgraph "Worker Node"
        D["parl/remote/worker.py:Worker"]
        E["parl/remote/job.py:Job"]
    end

    B -- "decorates user class" --> A
    A -- "submits job" --> C
    C -- "allocates job" --> D
    D -- "spawns" --> E
    A -- "sends code/files" --> E
    E -- "executes user code" --> E
```

**Sources:**  
[parl/remote/client.py:34-385](), [parl/remote/remote_decorator.py:25-114](), [parl/remote/master.py:67-312](), [parl/remote/worker.py:41-473](), [parl/remote/job.py:55-472]()

---

### 4.2. File Transfer and Execution Flow

**Title:** "File Transfer and Execution Path"

```mermaid
sequenceDiagram
    participant "Client" as "parl/remote/client.py:Client"
    participant "Master" as "parl/remote/master.py:Master"
    participant "Worker" as "parl/remote/worker.py:Worker"
    participant "Job" as "parl/remote/job.py:Job"

    "Client"->>"Master": "Submit job (ZeroMQ)"
    "Master"->>"Worker": "Allocate job"
    "Worker"->>"Job": "Spawn job process"
    "Client"->>"Job": "Send code/files (cloudpickle)"
    "Job"->>"Job": "Deserialize and execute user code"
```

**Sources:**  
[parl/remote/client.py:107-169](), [parl/remote/job.py:231-283](), [parl/remote/job.py:329-472]()

---

## 5. Summary of Security Recommendations

- **Never expose XPARL cluster ports to untrusted networks.**
- **Only allow trusted users and machines to connect to the cluster.**
- **Do not execute untrusted code on the cluster.**
- **Run worker processes with minimal privileges.**
- **Monitor and audit cluster activity regularly.**

For more information on cluster setup and configuration, see [Getting Started with XPARL](#3.1) and [XPARL Command-Line Interface](#3.6).

---

## References

- [README.md:130-143]()
- [parl/remote/client.py:34-385]()
- [parl/remote/worker.py:41-473]()
- [parl/remote/job.py:55-472]()
- [parl/remote/remote_decorator.py:25-114]()
- [parl/remote/master.py:67-312]()
- [parl/remote/cluster_monitor.py:21-147]()
- [parl/remote/scripts.py:100-374]()

---