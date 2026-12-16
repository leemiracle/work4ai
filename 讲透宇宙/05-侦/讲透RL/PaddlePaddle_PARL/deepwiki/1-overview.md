<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PARL · page 1 Overview · fetched 2026-11-13 -->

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

