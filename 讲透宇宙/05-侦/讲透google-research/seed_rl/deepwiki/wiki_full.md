# Page: SEED RL Overview

# SEED RL Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/run.sh](docker/run.sh)
- [docs/architecture.gif](docs/architecture.gif)
- [gcp/train_mujoco.sh](gcp/train_mujoco.sh)
- [run_local.sh](run_local.sh)

</details>



SEED RL (Scalable, Efficient, and Effective Deep-RL) is a distributed reinforcement learning framework designed for high-performance training of agents across a variety of environments. This page provides an overview of the system's architecture, components, and capabilities. For detailed information about specific components, see the corresponding section pages linked throughout this document.

## Purpose and Scope

SEED RL implements a distributed actor-learner architecture where both training and inference are performed on the learner, with actors dedicated to environment interaction and experience collection. The framework is designed to maximize computational efficiency, particularly when using accelerators like TPUs and GPUs.

For detailed information about the architecture, see [Architecture](#1.1)

Sources: [README.md:3-4]()

## High-Level Architecture

**Title: SEED RL Architecture Overview**
```mermaid
graph TD
    subgraph "Distributed Architecture"
        Actors["Actors"] <-->|"gRPC Communication"| Learner["Learner"]
        Actors -->|"Interact with"| Environments["Environments"]
        Environments -->|"Observations, Rewards"| Actors
        Actors -->|"Actions"| Environments
    end
    
    subgraph "Learner Components"
        InferenceService["Inference Service"] <-- "Policy Inference" --> AgentNetwork["Agent Network"]
        AgentNetwork <-- "Updates" --> TrainingLoop["Training Loop"]
        TrainingLoop <-- "Samples" --> ExperienceReplay["Experience Replay"]
        InferenceService --> ExperienceReplay["Experience Collection"]
    end
    
    Actors <-->|"Policy Inference Requests"| InferenceService
```

The SEED RL architecture consists of two main components:

1. **Actors**: Responsible for interacting with environments and collecting experience. Actors don't perform any training but request action decisions from the learner.

2. **Learner**: Maintains the agent networks, performs training, and serves inference requests from actors. The learner centralizes both the policy execution and training.

Sources: [README.md:3-4](), [README.md:8]()

## Core Components

**Title: SEED RL Detailed Component Diagram**
```mermaid
flowchart TD
    subgraph "Actor Process"
        actor_loop["actor_loop()"] -->|"creates"| BatchedEnv["BatchedEnvironment"]
        BatchedEnv -->|"observations,\nrewards,\ndone flags"| actor_loop
        actor_loop -->|"inference\nrequests"| GrpcClient["gRPC Client"]
        GrpcClient -->|"actions"| actor_loop
        actor_loop -->|"applies actions"| BatchedEnv
    end
    
    subgraph "Learner Process"
        GrpcServer["gRPC Server/\nTensorService"] -->|"stores\nexperiences"| UnrollStore["UnrollStore"]
        UnrollStore -->|"completed\nunrolls"| TrainingBuffer["Training Buffer\n(PrioritizedReplay/\nUnrollStorage)"]
        TrainingBuffer -->|"samples batches"| TrainingLoop["Training Loop"]
        TrainingLoop -->|"updates"| AgentNetwork["Agent Network\n(V-trace/SAC/R2D2/PPO)"]
        AgentNetwork -->|"inference"| GrpcServer
    end
    
    GrpcClient <-->|"inference(obs, rewards, etc.)"| GrpcServer
```

The system consists of these key components:

1. **Actor Loop**: The main execution flow for actors, responsible for environment interaction and communication with the learner.

2. **BatchedEnvironment**: Manages multiple environment instances in parallel for efficient data collection.

3. **gRPC Client/Server**: Facilitates communication between actors and learners.

4. **UnrollStore**: Collects sequential experience data from actors.

5. **Training Buffer**: Stores experience for training (using different mechanisms depending on the algorithm).

6. **Agent Network**: The neural network architecture used by the reinforcement learning algorithm.

7. **Training Loop**: Executes the learning algorithm's update steps.

Sources: [docker/run.sh:32-33](), [README.md:10-23]()

## Supported Algorithms

SEED RL implements four main reinforcement learning agent types:

1. **IMPALA (V-trace)**: Importance Weighted Actor-Learner Architecture using V-trace for off-policy correction.

2. **R2D2 (Recurrent Replay Distributed DQN)**: A distributed variant of DQN with recurrent networks and prioritized experience replay.

3. **SAC (Soft Actor-Critic)**: An off-policy algorithm for continuous control tasks balancing exploration and exploitation.

4. **Configurable On-Policy Agent**: A framework supporting multiple on-policy algorithms:
   - Vanilla Policy Gradient (VPG)
   - Proximal Policy Optimization (PPO)
   - V-trace (on-policy variant)
   - Advantage-Weighted Regression (AWR)
   - V-MPO (On-Policy Maximum a Posteriori Policy Optimization)

Sources: [README.md:10-23]()

## Supported Environments

The framework interfaces with various reinforcement learning environments:

| Environment | Description | Typical Use Cases |
|-------------|-------------|-------------------|
| ATARI Games | Classic arcade games via OpenAI's atari-py | Discrete control problems |
| DeepMind Lab | 3D navigation and puzzle-solving tasks | Complex perception and navigation |
| Google Research Football | Football (soccer) simulation | Multi-agent coordination |
| MuJoCo | Physics-based simulation | Continuous control problems |

Additionally, SEED RL can work with any environment that follows the OpenAI Gym API.

Sources: [README.md:25-36]()

## Deployment Options

**Title: SEED RL Deployment Options**
```mermaid
flowchart LR
    subgraph "Local Deployment"
        run_local["run_local.sh"] -->|"launches"| docker_container["Docker Container"]
        docker_container -->|"creates"| learner_process["Learner Process"]
        docker_container -->|"creates"| actor_processes["Actor Processes (1..N)"]
        docker_container -->|"launches"| tensorboard["TensorBoard"]
    end
    
    subgraph "Cloud Deployment (GCP)"
        train_script["gcp/train_*.sh"] -->|"submits"| ai_platform["AI Platform Job"]
        ai_platform -->|"schedules"| master_node["Master Node (Learner)"]
        ai_platform -->|"schedules"| worker_nodes["Worker Nodes (Actors)"]
    end
```

SEED RL can be deployed in two main ways:

1. **Local Deployment**: Using Docker for single-machine training:
   - Uses the `run_local.sh` script to build and run a Docker container
   - Launches learner and actor processes in separate tmux windows
   - Starts TensorBoard for monitoring
   - Configurable number of actors and environments per actor

2. **Cloud Deployment**: Using Google Cloud Platform AI Platform:
   - Uses scripts like `gcp/train_mujoco.sh` to submit training jobs
   - Creates a cluster with a master node (learner) and worker nodes (actors)
   - Supports hyperparameter tuning
   - Scales to many more actors than local deployment

Sources: [run_local.sh:15-49](), [docker/run.sh:15-69](), [gcp/train_mujoco.sh:1-109]()

## Getting Started

To run SEED RL locally, use the `run_local.sh` script with the following parameters:

```
./run_local.sh [Environment] [Agent] [number of actors] [number of envs. per actor]
```

Example commands:
- `./run_local.sh atari r2d2 4 4` - Run R2D2 on Atari with 4 actors, each handling 4 environments
- `./run_local.sh football vtrace 4 1` - Run V-trace on Football with 4 actors, each with 1 environment
- `./run_local.sh dmlab vtrace 4 4` - Run V-trace on DeepMind Lab with 4 actors, each handling 4 environments
- `./run_local.sh mujoco ppo 4 32 --gin_config=/seed_rl/mujoco/gin/ppo.gin` - Run PPO on MuJoCo with 4 actors, each handling 32 environments

For more detailed information on specific components or deployment options, see the related pages in this wiki.

Sources: [README.md:85-113](), [run_local.sh:15-49]()

## Monitoring and Visualization

During training, TensorBoard is automatically launched and can be accessed at http://localhost:6006. It provides visualization of training metrics, network architecture, and other useful information for monitoring the learning progress.

Sources: [docker/run.sh:66-67]()

## Project Status

Note that SEED RL is now an archived research project. There will be no further updates to the codebase, but it remains available for reference and educational purposes.

Sources: [README.md:6]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agents/sac/learner.py](agents/sac/learner.py)
- [agents/vtrace/learner.py](agents/vtrace/learner.py)
- [common/actor.py](common/actor.py)
- [common/common_flags.py](common/common_flags.py)
- [common/env_wrappers.py](common/env_wrappers.py)
- [docs/architecture.gif](docs/architecture.gif)
- [run_local.sh](run_local.sh)

</details>



This page describes the core distributed architecture of SEED RL (Scalable, Efficient, and Effective Deep Reinforcement Learning), explaining how the system components interact with each other. For information about supported environments and algorithms, see [Supported Environments and Algorithms](#1.2).

## Overview

SEED RL implements a distributed actor-learner architecture where experience collection (actors) is separated from policy learning (learners). Unlike traditional RL systems that distribute training but perform inference locally, SEED centralizes both training and inference on accelerator hardware (TPUs/GPUs) to maximize throughput.

```mermaid
flowchart TB
    subgraph "Distributed Architecture"
        direction LR
        subgraph Actors["Actor Processes"]
            direction TB
            A1["Actor 1"]
            A2["Actor 2"]
            A3["Actor N"]
            
            subgraph BatchedEnvs["Batched Environments"]
                direction LR
                E1["Environment 1"]
                E2["Environment 2"]
                E3["Environment N"]
            end
            
            A1 --> E1
            A2 --> E2
            A3 --> E3
        end
        
        subgraph Learner["Learner Process"]
            direction TB
            GS["gRPC Server"]
            IC["Inference Components"]
            TC["Training Components"]
            
            GS --> IC
            IC --> TC
            TC --> IC
        end
        
        Actors <--"Observations"--> Learner
        Learner --"Actions"--> Actors
    end
```

Sources: [README.md:1-16](), [common/actor.py:45-48](), [agents/vtrace/learner.py:170-187]()

## Key Components

The SEED RL architecture consists of two primary components:

1. **Actors**: Processes that manage environments and collect experience data
2. **Learner**: Central process that performs both inference and training

These components communicate via gRPC, a high-performance RPC framework.

### Actor System

Actors are lightweight processes responsible for:
- Running multiple environment instances
- Collecting observations
- Requesting actions from the learner
- Applying actions to environments
- Reporting rewards and done signals

```mermaid
flowchart TB
    subgraph "Actor Process"
        direction TB
        ActorLoop["actor_loop()"]
        BatchedEnv["BatchedEnvironment"]
        gRPCClient["gRPC Client"]
        
        ActorLoop --> BatchedEnv
        ActorLoop --> gRPCClient
        
        subgraph "Environment Batch"
            EnvInstance1["Env 1"]
            EnvInstance2["Env 2"]
            EnvInstanceN["Env N"]
        end
        
        BatchedEnv --> EnvInstance1
        BatchedEnv --> EnvInstance2
        BatchedEnv --> EnvInstanceN
    end
    
    LearnerProcess["Learner Process"] <-- "gRPC" --> gRPCClient
```

Sources: [common/actor.py:45-186](), [common/env_wrappers.py:130-215]()

The actor implementation follows this sequence:
1. Instantiate a gRPC client connected to the learner
2. Create a batch of environments
3. Run a loop that:
   - Collects observations from environments
   - Sends observations to the learner via gRPC
   - Receives actions from the learner
   - Applies actions to environments
   - Processes rewards and done signals

Environment batching is managed through the `BatchedEnvironment` class, which handles multiple environment instances as a single unit for efficient processing.

### Learner System

The learner is a central process responsible for:
- Serving inference requests from actors
- Storing experience data
- Training neural network policies
- Updating target networks
- Logging and checkpointing

SEED RL implements different learners based on the algorithm:
- V-trace learner for on-policy methods like IMPALA
- SAC learner for off-policy continuous control
- R2D2 learner for off-policy discrete control

```mermaid
flowchart TB
    subgraph "Learner Process"
        direction TB
        LearnerLoop["learner_loop()"]
        
        subgraph "gRPC Server"
            InferenceEndpoint["inference()"]
        end
        
        subgraph "Storage Components"
            UnrollStore["UnrollStore"]
            ReplayBuffer["PrioritizedReplay/HER"]
        end
        
        subgraph "Training Components"
            AgentNetwork["Agent Network"]
            Optimizer["Optimizer"]
            ComputeLoss["compute_loss()"]
        end
        
        LearnerLoop --> InferenceEndpoint
        InferenceEndpoint --> UnrollStore
        UnrollStore --> ReplayBuffer
        ReplayBuffer --> ComputeLoss
        ComputeLoss --> Optimizer
        Optimizer --> AgentNetwork
        AgentNetwork --> InferenceEndpoint
    end
    
    Actors["Actor Processes"] <-- "Observations/Actions" --> InferenceEndpoint
```

Sources: [agents/vtrace/learner.py:170-187](), [agents/sac/learner.py:324-341]()

The learner implementation follows this pattern:
1. Initialize agent networks, optimizers, and storage components
2. Start a gRPC server to handle inference requests
3. Set up data processing pipelines for experience data
4. Run a training loop that:
   - Collects experience from actors
   - Updates neural network policies
   - Periodically synchronizes target networks
   - Saves checkpoints

### Data Flow

The data flow in SEED RL follows a cyclical pattern:

```mermaid
sequenceDiagram
    participant Actor
    participant Environment as Environment
    participant GRPCClient as gRPC Client
    participant GRPCServer as gRPC Server
    participant Agent as Agent Network
    participant Training as Training Loop
    
    Actor->>Environment: reset()
    Environment->>Actor: initial observation
    
    loop For each step
        Actor->>GRPCClient: inference(env_id, run_id, env_output, raw_reward)
        GRPCClient->>GRPCServer: gRPC request
        GRPCServer->>Agent: Forward pass
        Agent->>GRPCServer: action
        GRPCServer->>GRPCClient: gRPC response
        GRPCClient->>Actor: action
        Actor->>Environment: step(action)
        Environment->>Actor: observation, reward, done, info
        
        GRPCServer->>Training: Store experience
        
        alt if training batch ready
            Training->>Agent: Update policy
        end
    end
```

Sources: [agents/vtrace/learner.py:315-406](), [agents/sac/learner.py:538-602](), [common/actor.py:100-177]()

## Key Data Structures

### EnvOutput

The core data structure for environment information:

```
EnvOutput:
- reward: Reward value (float32)
- done: Episode termination flag (bool)
- observation: Environment observation (varies by environment)
- abandoned: Flag for abandoned episodes (bool)
- episode_step: Current step in episode (int32)
```

Sources: [common/actor.py:105-106](), [agents/vtrace/learner.py:195-201]()

### Unroll

The data structure for storing experience trajectories:

```
Unroll:
- agent_state: Internal state of the agent
- prev_actions: Previous actions taken
- env_outputs: Environment outputs (rewards, observations, etc.)
- agent_outputs/agent_actions: Actions from the agent
```

Sources: [agents/vtrace/learner.py:162-163](), [agents/sac/learner.py:224-225]()

## gRPC Communication

The communication between actors and learners is handled via gRPC:

```mermaid
flowchart LR
    subgraph "Actor"
        ActorLoop["actor_loop()"]
        GRPCClient["gRPC.Client"]
        
        ActorLoop --> GRPCClient
    end
    
    subgraph "Learner"
        LearnerLoop["learner_loop()"]
        GRPCServer["gRPC.Server"]
        InferenceFn["inference() function"]
        
        LearnerLoop --> GRPCServer
        GRPCServer --> InferenceFn
    end
    
    GRPCClient <-- "inference(env_id, run_id, env_output, raw_reward)" --> GRPCServer
```

Sources: [common/actor.py:73-75](), [agents/vtrace/learner.py:316-317](), [agents/sac/learner.py:484-485]()

The key gRPC interaction:
1. Actors call `inference()` with environment observations
2. The learner processes these observations through the policy network
3. The learner returns actions to be taken in the environments
4. The learner also stores the experience data for training

## Local and Distributed Deployment

SEED RL supports both local and distributed training:

```mermaid
flowchart TB
    subgraph "Deployment Options"
        direction LR
        
        subgraph "Local Training"
            RunLocal["run_local.sh"]
            DockerImage["Docker Container"]
            
            RunLocal --> DockerImage
        end
        
        subgraph "Cloud Training"
            GCPTrain["gcp/train_*.sh"]
            AICluster["AI Platform Cluster"]
            
            GCPTrain --> AICluster
        end
    end
```

Sources: [run_local.sh:15-49](), [README.md:85-143]()

Local training is facilitated through Docker, allowing the entire system to run on a single machine with actors and learners communicating via localhost. Distributed training leverages cloud platforms like Google AI Platform for scaling to many actors.

## Conclusion

SEED RL's architecture provides:
1. **Scalability**: Separation of actors and learners allows scaling to many environments
2. **Efficiency**: Centralized inference on accelerators maximizes hardware utilization
3. **Flexibility**: Support for multiple algorithms and environments through a common infrastructure

For more details on the specific RL algorithms implemented, see [Reinforcement Learning Algorithms](#3).

Sources: [README.md:8-26]()

---

# Page: Supported Environments and Algorithms

# Supported Environments and Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [atari/r2d2_main.py](atari/r2d2_main.py)
- [dmlab/vtrace_main.py](dmlab/vtrace_main.py)
- [docs/architecture.gif](docs/architecture.gif)
- [football/vtrace_main.py](football/vtrace_main.py)
- [gcp/train_atari.sh](gcp/train_atari.sh)
- [gcp/train_dmlab_rooms_watermaze.sh](gcp/train_dmlab_rooms_watermaze.sh)
- [gcp/train_football_checkpoints.sh](gcp/train_football_checkpoints.sh)
- [gcp/train_football_scoring.sh](gcp/train_football_scoring.sh)
- [run_local.sh](run_local.sh)

</details>



This page provides a comprehensive overview of the environments and reinforcement learning algorithms supported by SEED RL. It details which environments and algorithms are available in the framework, how they're implemented, and how they can be used together.

For information about the overall architecture of SEED RL, see [Architecture](#1.1).

## Environments

SEED RL integrates with four major reinforcement learning environments, each with dedicated implementation files:

### Environment Overview Diagram

```mermaid
graph LR
    SEED["SEED_RL_System"]
    
    SEED --> Atari["Atari Games"]
    SEED --> DMLab["DeepMind Lab"]
    SEED --> Football["Google Research Football"]
    SEED --> MuJoCo["MuJoCo Physics"]
    
    Atari --> AtariEnv["atari/env.py"]
    DMLab --> DMLEnv["dmlab/env.py"]
    Football --> FootEnv["football/env.py"]
    MuJoCo --> MujocoEnv["mujoco/env.py"]
    
    AtariEnv -.-> BatchedEnv["common/env_wrappers.py\nBatchedEnvironment"]
    DMLEnv -.-> BatchedEnv
    FootEnv -.-> BatchedEnv
    MujocoEnv -.-> BatchedEnv
```

Sources: [README.md:25-36](), [run_local.sh:22]()

### Atari Games
- **Implementation**: `atari/env.py`
- **Description**: Classic arcade games from the Atari 2600 console
- **Characteristics**: Pixel-based observations, discrete action spaces
- **Common Tasks**: Games like Pong, Breakout, Space Invaders

### DeepMind Lab
- **Implementation**: `dmlab/env.py`
- **Description**: 3D first-person navigation and puzzle-solving environment
- **Characteristics**: 3D rendered observations, complex state spaces
- **Common Tasks**: Navigation, collection, memory tasks (e.g., "rooms_watermaze")

### Google Research Football
- **Implementation**: `football/env.py`
- **Description**: Football (soccer) simulation environment
- **Characteristics**: Multi-agent cooperation and competition
- **Common Tasks**: Various football scenarios including 11 vs 11 matches

### MuJoCo Physics
- **Implementation**: `mujoco/env.py`
- **Description**: Physics-based continuous control tasks
- **Characteristics**: Continuous state and action spaces
- **Common Tasks**: Robotic control problems like HalfCheetah, Humanoid

All environments are wrapped with `BatchedEnvironment` from `common/env_wrappers.py` to support batched operations for improved efficiency.

## Algorithms

SEED RL implements several state-of-the-art reinforcement learning algorithms:

### Algorithm Implementation Diagram

```mermaid
graph TD
    Algorithms["SEED_RL_Algorithms"]
    
    Algorithms --> Vtrace["V-trace (IMPALA)"]
    Algorithms --> R2D2["R2D2"]
    Algorithms --> SAC["Soft Actor-Critic"]
    Algorithms --> OnPolicy["Configurable On-Policy"]
    
    Vtrace --> VtraceImpl["agents/vtrace/learner.py"]
    R2D2 --> R2D2Impl["agents/r2d2/learner.py"]
    SAC --> SACImpl["agents/sac/learner.py"]
    OnPolicy --> OnPolicyImpl["agents/ppo/learner.py"]
    
    OnPolicy --> VPG["Vanilla Policy Gradient"]
    OnPolicy --> PPO["Proximal Policy Optimization"]
    OnPolicy --> VtraceOP["V-trace (On-Policy)"]
    OnPolicy --> AWR["Advantage-Weighted Regression"]
    OnPolicy --> VMPO["V-MPO"]
```

Sources: [README.md:10-23]()

### V-trace (IMPALA)
- **Implementation**: `agents/vtrace/learner.py`
- **Description**: Off-policy correction method for distributed reinforcement learning
- **Key Features**: Supports distributed training with many actors, corrects for off-policy data
- **Best For**: Environments with discrete action spaces (Atari, DMLab, Football)
- **Paper Reference**: [IMPALA: Scalable Distributed Deep-RL with Importance Weighted Actor-Learner Architectures](https://arxiv.org/abs/1802.01561)

### R2D2 (Recurrent Experience Replay in Distributed RL)
- **Implementation**: `agents/r2d2/learner.py`
- **Description**: Extends DQN with recurrent networks and distributed training
- **Key Features**: Uses LSTM for handling partial observability, distributed replay buffer
- **Best For**: Partially observable environments like Atari
- **Paper Reference**: [R2D2 (Recurrent Experience Replay in Distributed Reinforcement Learning)](https://openreview.net/forum?id=r1lyTjAqYX)

### SAC (Soft Actor-Critic)
- **Implementation**: `agents/sac/learner.py`
- **Description**: Off-policy actor-critic algorithm with entropy regularization
- **Key Features**: Stochastic policy with maximum entropy, sample efficiency
- **Best For**: Continuous control tasks like MuJoCo
- **Paper Reference**: [SAC: Soft Actor-Critic](https://arxiv.org/abs/1801.01290)

### Configurable On-Policy Agent
- **Implementation**: Various files in `agents/ppo/`
- **Description**: Framework supporting multiple on-policy algorithms:
  - **Vanilla Policy Gradient (VPG)**: Basic policy gradient approach
  - **Proximal Policy Optimization (PPO)**: Constrains policy updates for stability
  - **V-trace (On-Policy)**: On-policy version of V-trace
  - **Advantage-Weighted Regression (AWR)**: Regression-based policy improvement
  - **V-MPO (On-Policy Maximum a Posteriori Policy Optimization)**: Policy optimization with KL constraints
- **Best For**: Works across most environments, particularly effective for MuJoCo
- **Paper Reference**: [Configurable On-Policy Agent](https://arxiv.org/abs/2006.05990)

## Environment-Algorithm Integration

The following diagram shows how environments and algorithms are integrated in the SEED RL framework:

### Integration Architecture Diagram

```mermaid
flowchart TD
    subgraph "Environments"
        Atari["atari/env.py"]
        DMLab["dmlab/env.py"]
        Football["football/env.py"]
        MuJoCo["mujoco/env.py"]
    end
    
    subgraph "Algorithms"
        Vtrace["agents/vtrace/learner.py"]
        R2D2["agents/r2d2/learner.py"]
        SAC["agents/sac/learner.py"]
        OnPolicy["agents/ppo/learner.py"]
    end
    
    subgraph "Networks"
        AtariNet["atari/networks.py"]
        DMLNet["dmlab/networks.py"]
        FootballNet["football/networks.py\nGFootball"]
        MuJocoNet["mujoco/networks.py"]
    end
    
    Atari --> BatchedEnv["common/env_wrappers.py\nBatchedEnvironment"]
    DMLab --> BatchedEnv
    Football --> BatchedEnv
    MuJoCo --> BatchedEnv
    
    BatchedEnv --> ActorLoop["common/actor.py\nactor_loop()"]
    
    ActorLoop --> gRPC["grpc/ops/grpc.cc\nTensorService"]
    
    gRPC --> Vtrace
    gRPC --> R2D2
    gRPC --> SAC
    gRPC --> OnPolicy
    
    Vtrace --> DMLNet
    Vtrace --> FootballNet
    
    R2D2 --> AtariNet
    
    SAC --> MuJocoNet
    
    OnPolicy --> AtariNet
    OnPolicy --> DMLNet
    OnPolicy --> FootballNet
    OnPolicy --> MuJocoNet
```

Sources: [dmlab/vtrace_main.py](), [football/vtrace_main.py](), [atari/r2d2_main.py]()

Each environment connects to the SEED RL system through its specialized environment module. These environment implementations all use the `BatchedEnvironment` wrapper for efficient batch processing. The `actor_loop()` function coordinates environment interactions and communicates with learners via gRPC. Each algorithm then uses appropriate neural network architectures optimized for specific environments.

## Environment-Algorithm Compatibility

Not all algorithms work optimally with all environments. The following table shows recommended combinations:

| Environment | V-trace | R2D2 | SAC | On-Policy Agent |
|-------------|---------|------|-----|----------------|
| Atari       | ✓       | ✓    | ✗   | ✓             |
| DeepMind Lab| ✓       | ✗    | ✗   | ✓             |
| Football    | ✓       | ✗    | ✗   | ✓             |
| MuJoCo      | ✗       | ✗    | ✓   | ✓             |

Sources: [run_local.sh:22-38](), [README.md:91-97]()

## Running Different Environment-Algorithm Combinations

The following diagram illustrates how different environment-algorithm combinations are executed:

### Execution Flow Diagram

```mermaid
flowchart LR
    RunLocal["run_local.sh"] --> DockerBuild["docker/build.sh"]
    
    DockerBuild --> AtariContainer["seed_rl:atari"]
    DockerBuild --> DMLContainer["seed_rl:dmlab"]
    DockerBuild --> FootballContainer["seed_rl:football"]
    DockerBuild --> MuJocoContainer["seed_rl:mujoco"]
    
    AtariContainer --> AtariR2D2["atari/r2d2_main.py"]
    AtariContainer --> AtariVtrace["atari/vtrace_main.py"]
    
    DMLContainer --> DMLVtrace["dmlab/vtrace_main.py"]
    
    FootballContainer --> FootballVtrace["football/vtrace_main.py"]
    
    MuJocoContainer --> MuJocoSAC["mujoco/sac_main.py"]
    MuJocoContainer --> MuJocoPPO["mujoco/ppo_main.py"]
    
    RunLocal --> RunViaDocker["docker run ...\nseed_rl:<env>"]
```

Sources: [run_local.sh:40-49]()

### Local Execution

The `run_local.sh` script provides a convenient way to run different environment-algorithm combinations:

```bash
./run_local.sh [Environment] [Agent] [Num actors] [Envs per actor]
```

Example commands:

```bash
# Train on Atari with R2D2 using 4 actors, each running 4 environments
./run_local.sh atari r2d2 4 4

# Train on Football with V-trace using 4 actors, each running 1 environment
./run_local.sh football vtrace 4 1

# Train on DeepMind Lab with V-trace using 4 actors, each running 4 environments
./run_local.sh dmlab vtrace 4 4

# Train on MuJoCo with PPO using 4 actors, each running 32 environments
./run_local.sh mujoco ppo 4 32 --gin_config=/seed_rl/mujoco/gin/ppo.gin
```

Sources: [README.md:92-97](), [run_local.sh:15-49]()

### Cloud Execution

For distributed training in the cloud, the scripts in the `gcp/` directory can be used:

```bash
# Example: Train on DeepMind Lab rooms_watermaze environment
./gcp/train_dmlab_rooms_watermaze.sh

# Example: Train on Atari (Pong by default)
./gcp/train_atari.sh

# Example: Train on Football with scoring reward
./gcp/train_football_scoring.sh

# Example: Train on Football with checkpoints reward
./gcp/train_football_checkpoints.sh
```

Sources: [gcp/train_dmlab_rooms_watermaze.sh](), [gcp/train_atari.sh](), [gcp/train_football_scoring.sh](), [gcp/train_football_checkpoints.sh]()

## Algorithm-Environment Configuration

Each algorithm has specific hyperparameters that can be tuned for particular environments. Example configurations can be found in the GCP training scripts. Key hyperparameters include:

### V-trace
- `learning_rate`: Typically around 0.00048 for Atari and DMLab, varies for Football
- `entropy_cost`: Controls exploration, varies by environment
- `lambda_`: Trace parameter, typically 0.9-1.0

### R2D2
- `learning_rate`: Typically 0.00048
- `replay_buffer_size`: Determines memory usage, important for performance
- `unroll_length`: Length of sequences for recurrent processing
- `burn_in`: Initial sequence length for warming up LSTM state

### SAC
- `learning_rate`: Typically environment-dependent
- `batch_size`: Number of transitions per update
- `entropy_regularization`: Controls exploration vs. exploitation

### PPO and other On-Policy Agents
- `learning_rate`: Environment-dependent
- `unroll_length`: Trajectory segment length
- Various policy and value loss parameters

For detailed information on each algorithm's implementation, refer to their respective wiki pages:
- [V-trace](#3.1)
- [Soft Actor-Critic (SAC)](#3.2)
- [R2D2](#3.3)

For environment-specific details, see:
- [Atari Integration](#5.1)
- [DeepMind Lab Integration](#5.2)
- [Football Integration](#5.3)
- [MuJoCo Integration](#5.4)

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/sac/learner.py](agents/sac/learner.py)
- [agents/vtrace/learner.py](agents/vtrace/learner.py)
- [common/actor.py](common/actor.py)
- [common/common_flags.py](common/common_flags.py)
- [common/env_wrappers.py](common/env_wrappers.py)
- [common/utils.py](common/utils.py)

</details>



This document provides a comprehensive overview of the core components that form the foundation of the SEED RL (Scalable, Efficient, and Effective Deep Reinforcement Learning) framework. These components work together to enable distributed reinforcement learning across multiple environments and algorithms. For information about specific algorithms implemented in SEED RL, see [Reinforcement Learning Algorithms](#3).

## Architectural Overview

SEED RL follows a distributed actor-learner architecture that separates environment interaction from policy learning. This design allows for efficient parallelization and scaling of reinforcement learning workloads.

```mermaid
flowchart TB
    subgraph "Core Architecture"
        direction TB
        
        subgraph "Actor System"
            Actor["Actor"]
            BatchedEnv["BatchedEnvironment"]
            EnvOutput["EnvOutput"]
            Actor -->|"creates and interacts with"| BatchedEnv
            BatchedEnv -->|"produces"| EnvOutput
        end
        
        subgraph "Communication Layer"
            gRPC["gRPC Client/Server"]
        end
        
        subgraph "Learner System"
            Learner["Learner"]
            UnrollStore["UnrollStore"]
            ReplayBuffer["PrioritizedReplay"]
            AgentNetwork["Agent Network"]
            
            UnrollStore -->|"completed unrolls"| ReplayBuffer
            ReplayBuffer -->|"training samples"| Learner
            Learner -->|"updates"| AgentNetwork
        end
        
        Actor -->|"sends observations"| gRPC
        gRPC -->|"delivers actions"| Actor
        gRPC -->|"sends experience data"| UnrollStore
        AgentNetwork -->|"generates actions"| gRPC
    end
```

Sources: [common/actor.py:45-181](), [agents/vtrace/learner.py:170-483](), [agents/sac/learner.py:324-650](), [common/utils.py:119-257]()

## Actor System

The Actor system is responsible for interacting with environments, collecting experiences, and communicating with the Learner system.

```mermaid
flowchart TB
    subgraph "Actor System"
        direction TB
        actor_loop["actor_loop()"]
        BatchedEnv["BatchedEnvironment"]
        EnvOutput["EnvOutput(reward, done, observation, abandoned, episode_step)"]
        gRPC_Client["gRPC Client"]
        
        actor_loop -->|"creates"| BatchedEnv
        actor_loop -->|"collects"| EnvOutput
        actor_loop -->|"connects to"| gRPC_Client
        gRPC_Client -->|"sends observations"| Learner["Learner"]
        Learner -->|"returns actions"| gRPC_Client
        gRPC_Client -->|"delivers actions"| actor_loop
        actor_loop -->|"applies actions"| BatchedEnv
    end
```

The Actor's main components include:

1. **actor_loop**: The main function that orchestrates environment interaction, implemented in `actor.py`.
   - Creates and manages BatchedEnvironment instances
   - Handles the interaction loop with environments
   - Communicates with the Learner through gRPC

2. **BatchedEnvironment**: A wrapper that manages multiple environment instances as a batch.
   - Supports step, reset, and render operations across multiple environments
   - Maintains environment state and provides batched observations

3. **EnvOutput**: A data structure that encapsulates environment state information.
   - Contains reward, done flag, observation, abandoned flag, and episode step information
   - Used for exchanging data between actors and learners

Sources: [common/actor.py:45-181](), [common/env_wrappers.py:130-214](), [common/utils.py:41-42]()

## Learner System

The Learner system processes experience data and updates agent policies through reinforcement learning algorithms.

```mermaid
flowchart TB
    subgraph "Learner System"
        direction TB
        learner_loop["learner_loop()"]
        gRPC_Server["gRPC Server"]
        UnrollStore["UnrollStore"]
        ReplayBuffer["PrioritizedReplay or HER"]
        Training["Training Loop"]
        Agent["Agent Network"]
        Optimizer["Optimizer"]
        
        learner_loop -->|"creates"| gRPC_Server
        gRPC_Server -->|"stores experiences"| UnrollStore
        UnrollStore -->|"completed unrolls"| ReplayBuffer
        ReplayBuffer -->|"samples batches"| Training
        Training -->|"updates"| Agent
        Training -->|"uses"| Optimizer
        Agent -->|"inference"| gRPC_Server
    end
```

Key components of the Learner system:

1. **learner_loop**: The main function orchestrating the learning process.
   - Creates agents, replay buffers, and the training infrastructure
   - Handles training iterations and model updates
   - Manages checkpointing and logging

2. **Agent Network**: The neural network model for a specific algorithm.
   - Varies based on the algorithm (V-trace, SAC, R2D2, etc.)
   - Contains policy and value functions
   - Processes observations and generates actions

3. **Training Loop**: The core learning process that:
   - Samples experience from replay buffers
   - Computes losses for policy, value functions, entropy, etc.
   - Updates the agent's parameters

4. **Target Network**: In some algorithms (like SAC), a copy of the agent network used for stable learning.
   - Updated with polyak averaging (soft updates)
   - Reduces training instability

Sources: [agents/vtrace/learner.py:170-483](), [agents/sac/learner.py:324-650]()

## gRPC Communication

The gRPC system enables efficient communication between Actor and Learner components, allowing for distributed operation across different machines.

```mermaid
sequenceDiagram
    participant Actor
    participant gRPC_Client as "gRPC Client"
    participant gRPC_Server as "gRPC Server"
    participant Learner
    
    Actor->>gRPC_Client: EnvOutput(observations, rewards, etc.)
    gRPC_Client->>gRPC_Server: inference(env_id, run_id, env_output, raw_reward)
    gRPC_Server->>Learner: Process observation
    Learner->>Learner: Run inference on agent network
    Learner->>gRPC_Server: Return action
    gRPC_Server->>gRPC_Client: Return action
    gRPC_Client->>Actor: Deliver action
    Actor->>Actor: Apply action to environment
```

The communication system consists of:

1. **gRPC Client**: On the Actor side, sends observations and receives actions.
   - Serializes environment outputs for network transmission
   - Handles communication failures gracefully

2. **gRPC Server**: On the Learner side, receives observations and sends actions.
   - Processes incoming requests from multiple actors
   - Organizes experience data into unrolls for training

Sources: [common/actor.py:74-108](), [agents/vtrace/learner.py:304-416](), [agents/sac/learner.py:484-606]()

## Utilities and Data Structures

SEED RL includes several critical data structures and utilities that manage the flow of data between components.

### Core Data Structures

```mermaid
classDiagram
    class EnvOutput {
        +reward
        +done
        +observation
        +abandoned
        +episode_step
    }
    
    class UnrollStore {
        +append(env_ids, values)
        +reset(env_ids)
        +_complete_unrolls(env_ids)
    }
    
    class PrioritizedReplay {
        +insert(values, priorities)
        +sample(num_samples, priority_exp)
        +update_priorities(indices, priorities)
    }
    
    class HindsightExperienceReplay {
        +insert(values, priorities)
        +sample(num_samples, priority_exp)
    }
    
    class Aggregator {
        +reset(env_ids)
        +add(env_ids, values)
        +read(env_ids)
        +replace(env_ids, values)
    }
    
    PrioritizedReplay <|-- HindsightExperienceReplay
```

1. **EnvOutput**: A named tuple that encapsulates environment state.
   - Contains: reward, done flag, observation, abandoned flag, episode step
   - Used to standardize environment interactions

2. **UnrollStore**: Combines individual environment steps into unrolls (trajectories).
   - Maintains a buffer of recent environment steps
   - Assembles complete unrolls when enough steps are collected
   - Supports overlapping unrolls for efficiency

3. **PrioritizedReplay**: A replay buffer with importance sampling.
   - Stores experience data for off-policy learning
   - Supports prioritized sampling based on TD-error or other metrics
   - Manages buffer capacity with FIFO replacement

4. **HindsightExperienceReplay**: Extends PrioritizedReplay with hindsight goals.
   - Implements Hindsight Experience Replay for sparse reward environments
   - Substitutes goals to create additional learning signals
   - Used in multi-goal environments like robotics tasks

5. **Aggregator**: Keeps state for individual environments.
   - Maintains per-environment data like agent states
   - Supports batch operations on subsets of environments
   - Used to efficiently track stateful information

Sources: [common/utils.py:41-42](), [common/utils.py:119-257](), [common/utils.py:260-370](), [common/utils.py:373-457](), [common/utils.py:461-543]()

### Utility Functions

SEED RL includes several utility functions that facilitate data manipulation and system operations:

1. **batch_apply**: Folds time into batch dimension, applies a function, and unfolds the result.
   - Used for efficient batch processing of temporal data

2. **make_time_major**: Transposes batch and time dimensions of tensors.
   - Rearranges data for more efficient processing in some operations

3. **tpu_encode/tpu_decode**: Optimizes tensor encoding for TPU processing.
   - Improves performance for TPU-based training

4. **split_structure**: Splits nested tensor structures along a specified axis.
   - Useful for breaking unrolls into training segments

Sources: [common/utils.py:714-732](), [common/utils.py:735-761](), [common/utils.py:862-944](), [common/utils.py:947-956]()

## Environment System

The environment system provides a standardized interface for interacting with various reinforcement learning environments.

```mermaid
flowchart TB
    subgraph "Environment System"
        BatchedEnvironment["BatchedEnvironment"]
        EnvWrappers["Environment Wrappers"]
        
        subgraph "Environments"
            Atari["Atari Games"]
            DMLab["DeepMind Lab"]
            Football["Google Research Football"]
            MuJoCo["MuJoCo Physics"]
        end
        
        BatchedEnvironment -->|"manages multiple"| EnvWrappers
        EnvWrappers -->|"standardizes"| Environments
    end
```

The environment system includes:

1. **BatchedEnvironment**: Manages multiple environment instances as a batch.
   - Handles step, reset, and render operations across environments
   - Maintains environment state and provides batched observations
   - Manages environment IDs and tracking

2. **Environment Wrappers**: Adapts different environments to a standard interface.
   - **UniformBoundActionSpaceWrapper**: Rescales actions to a standardized range [-1, 1]
   - **DiscretizeEnvWrapper**: Discretizes continuous action spaces

The SEED RL framework supports various environments including Atari games, DeepMind Lab, Google Research Football, and MuJoCo physics simulations, each with specific integrations described in their respective wiki pages.

Sources: [common/env_wrappers.py:130-214](), [common/env_wrappers.py:45-69](), [common/env_wrappers.py:72-125]()

## Configuration System

SEED RL uses a flags-based configuration system to control various aspects of training and execution.

```mermaid
flowchart TB
    subgraph "Configuration System"
        CommonFlags["Common Flags"]
        LearnerFlags["Learner-Specific Flags"]
        ActorFlags["Actor-Specific Flags"]
        
        CommonFlags -->|"shared by"| LearnerFlags
        CommonFlags -->|"shared by"| ActorFlags
    end
```

Key configuration groups include:

1. **Common Flags**: Shared between actors and learners.
   - Server address for communication
   - Logging directory
   - Environment settings (number, batch size, action repeats)

2. **Learner-Specific Flags**: Control learner behavior.
   - Training parameters (batch size, unroll length)
   - Algorithm hyperparameters (entropy cost, discounting)
   - Replay buffer settings
   - Checkpoint frequency

3. **Actor-Specific Flags**: Control actor behavior.
   - Task ID
   - Rendering settings
   - Logging frequency

The configuration system uses TensorFlow's flags module to define and parse command-line arguments, making it easy to customize training runs.

Sources: [common/common_flags.py:14-44](), [agents/vtrace/learner.py:37-69](), [agents/sac/learner.py:47-103](), [common/actor.py:31-38]()

## Data Flow Between Components

The following diagram illustrates how data flows between the core components of SEED RL:

```mermaid
flowchart LR
    subgraph "Data Flow"
        direction LR
        
        Actor["Actor"]
        Env["Environment"]
        UnrollStore["UnrollStore"]
        ReplayBuffer["Replay Buffer"]
        Learner["Learner"]
        Agent["Agent Network"]
        
        Actor -->|"step(action)"| Env
        Env -->|"observation, reward, done"| Actor
        Actor -->|"inference request"| Learner
        Learner -->|"store experience"| UnrollStore
        UnrollStore -->|"completed unrolls"| ReplayBuffer
        ReplayBuffer -->|"training batches"| Learner
        Learner -->|"update"| Agent
        Agent -->|"action"| Actor
    end
```

The data flow process:

1. Actors interact with environments, receiving observations and rewards
2. Actors send observations to learners via gRPC
3. Learners process observations through agent networks to produce actions
4. Actions are returned to actors, which apply them to environments
5. Experiences are collected into unrolls by the UnrollStore
6. Completed unrolls are placed in the replay buffer
7. The learner samples from the replay buffer for training
8. The agent network is updated based on the training samples

This distributed architecture allows for efficient separation of environment interaction and learning, enabling high throughput and scalability.

Sources: [common/actor.py:45-181](), [agents/vtrace/learner.py:170-483](), [agents/sac/learner.py:324-650](), [common/utils.py:119-257]()

---

# Page: Actor System

# Actor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/env.py](atari/env.py)
- [atari/r2d2_main.py](atari/r2d2_main.py)
- [common/actor.py](common/actor.py)
- [common/common_flags.py](common/common_flags.py)
- [common/env_wrappers.py](common/env_wrappers.py)
- [dmlab/env.py](dmlab/env.py)
- [dmlab/vtrace_main.py](dmlab/vtrace_main.py)
- [football/env.py](football/env.py)
- [football/vtrace_main.py](football/vtrace_main.py)

</details>



The Actor System is a core component of the SEED RL (Scalable, Efficient, and Effective Deep Reinforcement Learning) framework that handles environment interaction and experience collection. It operates as part of SEED RL's distributed architecture, working alongside the [Learner System](#2.2) which processes the collected experiences and updates policies.

Sources: [common/actor.py:15-18]()

## Architecture Overview

The Actor System implements multiple actor processes, each responsible for running one or more environment instances, collecting experience data, and communicating with a centralized learner. The system is designed for scalability, allowing many actors to run in parallel across multiple machines.

```mermaid
flowchart TD
    subgraph "Actor System"
        actor_loop["actor_loop()"]
        BatchedEnv["BatchedEnvironment"]
        GrpcClient["gRPC Client"]
        
        actor_loop -->|"creates"| BatchedEnv
        actor_loop -->|"creates"| GrpcClient
        BatchedEnv -->|"observations,\nrewards, done"| actor_loop
        actor_loop -->|"sends EnvOutput"| GrpcClient
        GrpcClient -->|"receives actions"| actor_loop
        actor_loop -->|"applies actions"| BatchedEnv
    end
    
    subgraph "External Components"
        LearnerSystem["Learner System"]
        Environments["Environment Instances\n(Atari/DMLab/Football/MuJoCo)"]
    end
    
    GrpcClient <-->|"inference() RPC"| LearnerSystem
    BatchedEnv <-->|"step()/reset()"| Environments
```

Sources: [common/actor.py:45-86](), [common/env_wrappers.py:130-159]()

## Actor Loop

The core of the Actor System is the `actor_loop` function, which implements the main interaction loop between environments and the learner. This function is called by the entry point of each environment-specific main file when running in actor mode.

```mermaid
sequenceDiagram
    participant AL as actor_loop
    participant BE as BatchedEnvironment
    participant GC as gRPC Client
    participant LS as Learner System
    
    Note over AL: Initialize statistics
    AL->>BE: create(env_batch_size)
    AL->>BE: reset()
    BE-->>AL: initial observations
    
    loop Until training ends
        AL->>AL: create EnvOutput(reward, done, observation, abandoned, episode_step)
        AL->>GC: inference(env_id, run_id, env_output, raw_reward)
        GC->>LS: Send environment data
        LS->>GC: Return action
        GC-->>AL: action
        AL->>BE: step(action)
        BE-->>AL: observation, reward, done, info
        
        Note over AL: Update episode statistics
        
        alt if any environments are done
            AL->>BE: reset_if_done(done)
            BE-->>AL: new initial observations for reset environments
        end
        
        Note over AL: Log statistics periodically
    end
```

Sources: [common/actor.py:45-186]()

## BatchedEnvironment

The `BatchedEnvironment` class manages multiple environment instances as a batch, allowing actors to efficiently interact with multiple environments in parallel. It provides a unified interface to step through all environments, reset them when needed, and collect observations.

### Key Functions:

- **step(action_batch)**: Applies actions to all environments and returns the observations, rewards, done flags, and info dictionaries
- **reset()**: Resets all environments and returns initial observations
- **reset_if_done(done)**: Selectively resets environments that have reached terminal states
- **render()**: Renders the first environment (used for visualization)

Sources: [common/env_wrappers.py:130-214]()

## Environment Integration

The Actor System is environment-agnostic, using a factory pattern to create environments based on the specific domain. Each environment implementation provides a `create_environment` function that instantiates the appropriate environment:

| Environment | File Path | Description |
|-------------|-----------|-------------|
| Atari       | `atari/env.py` | Creates Atari game environments with appropriate preprocessing |
| DeepMind Lab | `dmlab/env.py` | Creates 3D navigation environments with appropriate configuration |
| Football    | `football/env.py` | Creates Google Research Football environments |

Sources: [atari/env.py:42-60](), [dmlab/env.py:135-147](), [football/env.py:35-49]()

## Actor Communication

Actors communicate with the Learner System using gRPC. The communication flow is:

1. The actor collects an environment state (`EnvOutput`)
2. The actor sends this state to the learner using the `inference()` method
3. The learner processes the state, computes an action, and returns it
4. The actor applies the action to the environment

The `EnvOutput` contains:
- Current reward
- Done flag (whether the episode has terminated)
- Current observation
- Abandoned flag (for special handling of abandoned episodes)
- Episode step counter

Sources: [common/actor.py:105-108]()

## Environment Batch Handling

The Actor System can manage multiple environments in a single actor through the `env_batch_size` parameter. This allows for more efficient use of computational resources, as a single actor process can handle multiple environment instances.

```mermaid
flowchart TD
    subgraph "BatchedEnvironment"
        direction LR
        env_ids["env_ids\n(task_id * batch_size + [0...batch_size-1])"]
        envs["Multiple Environment Instances"]
        obs["_obs (Stored Observations)"]
        
        env_ids -->|"create with"| envs
        envs -->|"store in"| obs
    end
    
    subgraph "Actor Interaction"
        step["step(action_batch)"]
        reset["reset()"]
        reset_if_done["reset_if_done(done)"]
        
        step -->|"apply actions to all"| envs
        reset -->|"reset all"| envs
        reset_if_done -->|"selectively reset"| envs
    end
    
    envs -->|"_mapped_obs()"| output["Batched Observations"]
```

Sources: [common/env_wrappers.py:130-159](), [common/env_wrappers.py:174-206]()

## Actor Configuration

The Actor System is configured through command-line flags. Key configuration options include:

| Flag | Description |
|------|-------------|
| `--task` | Task ID, used to assign a unique ID to each actor |
| `--num_actors_with_summaries` | Number of actors that will log debug/profiling TF summaries |
| `--render` | Whether the first actor should render the environment |
| `--env_batch_size` | How many environments to operate on together in a batch |
| `--server_address` | Address of the learner server |

Sources: [common/actor.py:31-38](), [common/common_flags.py:32-44]()

## Error Handling and Robustness

The Actor System includes error handling to gracefully manage connection issues with the Learner System. If the inference call fails (typically when training ends), the actor closes the environment instances and can be restarted when needed.

```python
try:
    # Actor loop implementation
except (tf.errors.UnavailableError, tf.errors.CancelledError):
    logging.info('Inference call failed. This is normal at the end of training.')
    batched_env.close()
```

Sources: [common/actor.py:182-185]()

## Special Cases: Abandoned Episodes

The Actor System has special handling for abandoned episodes. When an episode is flagged as abandoned in the environment's info dictionary, the actor:

1. Reports the final transition as if the episode has not terminated
2. Allows the learner to process this transition
3. Then processes the episode termination normally

This ensures that valuable experience near the end of abandoned episodes is not lost.

Sources: [common/actor.py:119-143]()

---

# Page: Learner System

# Learner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/r2d2/learner.py](agents/r2d2/learner.py)
- [agents/sac/learner.py](agents/sac/learner.py)
- [agents/sac/networks.py](agents/sac/networks.py)
- [agents/vtrace/learner.py](agents/vtrace/learner.py)

</details>



The Learner System is a core component of the SEED RL (Scalable, Efficient, and Effective Deep Reinforcement Learning) framework responsible for processing experience data collected by actors and updating agent policies. The learner implements the training algorithms, maintains neural network parameters, and serves actors with the latest policy for collecting experiences.

For information about the Actor System that collects experience data, see [Actor System](#2.1). For details on how the actor and learner communicate via gRPC, see [gRPC Communication](#2.3).

## Overview

The Learner System runs a continuous cycle of receiving experience data from actors, training models, and providing updated policies back to actors. It supports multiple reinforcement learning algorithms including V-trace, Soft Actor-Critic (SAC), and Recurrent Replay Distributed DQN (R2D2).

```mermaid
flowchart TD
    subgraph "Learner System"
        direction LR
        grpcServer["gRPC Server"]
        unrollStore["UnrollStore"]
        replayBuffer["Replay Buffer / PrioritizedReplay"]
        trainingLoop["Training Loop"]
        agent["Agent Network"]
        targetAgent["Target Network"]
        checkpoint["Checkpoint Manager"]
        
        grpcServer -->|"Store Experience"| unrollStore
        unrollStore -->|"Complete Unrolls"| replayBuffer
        replayBuffer -->|"Sample Batch"| trainingLoop
        trainingLoop -->|"Update Weights"| agent
        agent -->|"Polyak Update"| targetAgent
        agent -->|"Serve Policy"| grpcServer
        trainingLoop -->|"Save Model"| checkpoint
    end
    
    actor["Actors"] <-->|"gRPC Communication"| grpcServer
```

Sources: [agents/vtrace/learner.py:162-483](), [agents/sac/learner.py:224-649](), [agents/r2d2/learner.py:95-909]()

## Learner Components

The learner system consists of several key components:

### gRPC Server

Each learner hosts a gRPC server that actors connect to for requesting actions and submitting experience data. The server handles inference requests from multiple actors in parallel.

```mermaid
sequenceDiagram
    participant Actor
    participant gRPCServer as "gRPC Server"
    participant Agent as "Agent Network"
    participant Store as "UnrollStore"
    
    Actor->>gRPCServer: inference(env_id, run_id, env_outputs)
    gRPCServer->>Agent: Run forward pass
    Agent->>gRPCServer: Return action
    gRPCServer->>Store: Store (action, env_output, agent_output)
    Store->>gRPCServer: Return completed unrolls
    gRPCServer->>Actor: Return action
```

Sources: [agents/vtrace/learner.py:304-405](), [agents/sac/learner.py:485-602](), [agents/r2d2/learner.py:657-834]()

### Experience Storage

The learner uses different data structures to store and process experience data:

1. **UnrollStore**: Collects sequences of transitions from multiple environments, forming complete "unrolls" of a specified length.

2. **Replay Buffers**:
   - **PrioritizedReplay**: Used by SAC and R2D2 for importance sampling based on TD errors.
   - **HindsightExperienceReplay (HER)**: Used by SAC to learn from achieved goals.

```mermaid
flowchart LR
    subgraph "Experience Storage"
        direction TD
        actors["Actors"]
        unrollStore["UnrollStore
        get_num_envs() × unroll_length"]
        
        subgraph "Replay Buffer Types"
            standardReplay["Unroll Queue (V-trace)"]
            prioritizedReplay["PrioritizedReplay (SAC, R2D2)"]
            herReplay["HindsightExperienceReplay (SAC with goals)"]
        end
        
        learner["Training Loop"]
        
        actors --> unrollStore
        unrollStore --> standardReplay
        unrollStore --> prioritizedReplay
        unrollStore --> herReplay
        
        standardReplay --> learner
        prioritizedReplay --> learner
        herReplay --> learner
    end
```

Sources: [agents/vtrace/learner.py:314-321](), [agents/sac/learner.py:486-523](), [agents/r2d2/learner.py:669-695]()

### Training Loop

The training loop is the core of the learner:

1. Samples batches from the experience storage
2. Computes losses using the agent policy
3. Updates network weights
4. Periodically updates target networks (for off-policy algorithms)
5. Logs metrics and saves checkpoints

```mermaid
flowchart TD
    subgraph "Training Loop"
        dataset["Create Dataset from Experience"]
        sample["Sample Batch"]
        forward["Forward Pass through Networks"]
        loss["Compute Loss"]
        gradients["Compute & Apply Gradients"]
        targetUpdate["Update Target Network (SAC, R2D2)"]
        checkpoint["Save Checkpoint"]
        
        dataset --> sample
        sample --> forward
        forward --> loss
        loss --> gradients
        gradients --> targetUpdate
        targetUpdate --> checkpoint
    end
```

Sources: [agents/vtrace/learner.py:255-280](), [agents/sac/learner.py:437-463](), [agents/r2d2/learner.py:572-634]()

## Algorithm-Specific Implementations

The learner system supports three main RL algorithms with different loss functions and training methods:

### V-trace Learner

Implements on-policy learning with V-trace for correcting off-policy data:

```mermaid
flowchart TD
    subgraph "V-trace Learning Process"
        vtrace["V-trace Returns Calculation"]
        policyLoss["Policy Loss Computation"]
        valueLoss["Value Function Loss"]
        entropyLoss["Entropy Loss"]
        totalLoss["Total Loss"]
        
        vtrace --> policyLoss
        vtrace --> valueLoss
        policyLoss --> totalLoss
        valueLoss --> totalLoss
        entropyLoss --> totalLoss
    end
```

Key operations:
- Compute importance sampling ratios between target and behavior policies
- Calculate V-trace returns for advantage estimation
- Optimize policy, value function, and entropy simultaneously

Sources: [agents/vtrace/learner.py:73-159]()

### Soft Actor-Critic (SAC) Learner

Implements maximum entropy off-policy learning with actor-critic structure:

```mermaid
flowchart TD
    subgraph "SAC Learning Process"
        critic["Critic Q-Networks"]
        actor["Actor Policy Network"]
        target["Target Q-Networks"]
        
        critic -->|"Q-values"| actorLoss["Actor Loss"]
        critic -->|"TD Error"| criticLoss["Critic Loss"]
        target -->|"Target Q-values"| criticLoss
        
        actorLoss --> totalLoss["Total Loss"]
        criticLoss --> totalLoss
        entropy["Entropy Adjustment"] --> totalLoss
        
        optimizer["Optimizer"] --> actor
        optimizer --> critic
        critic -->|"Polyak Update"| target
    end
```

Key features:
- Dual Q-networks for reduced overestimation bias
- Automatic entropy tuning via Lagrange multipliers
- Optional hindsight experience replay for goal-based tasks

Sources: [agents/sac/learner.py:110-221](), [agents/sac/networks.py:32-141](), [agents/sac/networks.py:224-382]()

### R2D2 Learner

Implements recurrent deep Q-learning with prioritized experience replay:

```mermaid
flowchart TD
    subgraph "R2D2 Learning Process"
        burnIn["Burn-in RNN State"]
        doubleQ["Double Q-Learning"]
        targetQ["Target Q-Network"]
        nStep["n-Step Returns"]
        
        burnIn --> doubleQ
        doubleQ --> tdError["TD Error Calculation"]
        targetQ --> tdError
        nStep --> tdError
        
        tdError --> loss["Loss Computation"]
        tdError --> priorities["Update Priorities"]
        
        loss --> clip["Gradient Clipping"]
        clip --> update["Network Update"]
    end
```

Key features:
- Recurrent state handling with burn-in
- Double Q-learning to reduce overestimation
- n-step returns for faster learning
- Prioritized experience replay with importance sampling correction

Sources: [agents/r2d2/learner.py:258-383](), [agents/r2d2/learner.py:195-256]()

## Data Flow Through the Learner System

The following diagram shows how data flows through the learner system:

```mermaid
sequenceDiagram
    participant Actors
    participant Server as "gRPC Server"
    participant Store as "UnrollStore/ReplayBuffer"
    participant Learner as "Training Loop"
    participant Agent as "Agent Network"
    participant Target as "Target Network"
    
    Actors->>Server: Send environment data
    Server->>Store: Store experience
    Store->>Learner: Sample batches
    Learner->>Agent: Forward pass
    
    alt Off-policy algorithms (SAC, R2D2)
        Learner->>Target: Forward pass for targets
        Target-->>Learner: Return target values
    end
    
    Agent-->>Learner: Return predictions
    Learner->>Learner: Compute loss
    Learner->>Agent: Update weights
    
    alt Off-policy algorithms (SAC, R2D2)
        Learner->>Target: Periodic update
    end
    
    Actors->>Server: Request actions
    Server->>Agent: Forward pass
    Agent-->>Server: Return actions
    Server-->>Actors: Return actions
```

Sources: [agents/vtrace/learner.py:304-483](), [agents/sac/learner.py:485-649](), [agents/r2d2/learner.py:657-909]()

## Configuration and Parameters

The learner system is highly configurable through command-line flags. Key parameters include:

| Parameter | Description | Algorithm |
|-----------|-------------|-----------|
| `batch_size` | Number of sequences per training batch | All |
| `unroll_length` | Length of environment steps in one sequence | All |
| `num_training_tpus` | Number of TPUs used for training | All |
| `save_checkpoint_secs` | Seconds between saving checkpoints | All |
| `total_environment_frames` | Total frames to train for | All |
| `entropy_cost` | Weight of entropy bonus | V-trace, SAC |
| `target_entropy` | Target entropy for automatic adjustment | SAC |
| `replay_buffer_size` | Number of transitions in replay buffer | SAC, R2D2 |
| `priority_exponent` | Exponent for prioritized replay | R2D2 |
| `burn_in` | Steps to unroll RNN before computing loss | R2D2 |
| `n_steps` | Number of steps for n-step returns | R2D2 |
| `polyak` | Coefficient for soft target network update | SAC |

Sources: [agents/vtrace/learner.py:37-68](), [agents/sac/learner.py:47-102](), [agents/r2d2/learner.py:43-93]()

## Inference Process

The inference process handles how the learner responds to actors requesting actions:

```mermaid
flowchart TD
    subgraph "Inference Process"
        request["Actor Requests Action"]
        envCheck["Check Environment State"]
        resetCheck["Reset If New Environment"]
        forward["Forward Pass Through Network"]
        explorCheck["Apply Exploration (ε-greedy)"]
        updateState["Update Agent State"]
        returnAction["Return Action to Actor"]
        
        request --> envCheck
        envCheck --> resetCheck
        resetCheck --> forward
        forward --> explorCheck
        explorCheck --> updateState
        updateState --> returnAction
    end
```

Sources: [agents/vtrace/learner.py:349-406](), [agents/sac/learner.py:537-602](), [agents/r2d2/learner.py:708-834]()

## Integration with TensorFlow

The learner system leverages TensorFlow's distributed training capabilities:

1. **Distribution Strategies**: Uses `tf.distribute.Strategy` for multi-device training
2. **Function Decoration**: Heavy use of `@tf.function` for performance
3. **Checkpoint Management**: Uses `tf.train.CheckpointManager` for model saving/loading
4. **Summary Writing**: Uses `tf.summary` for TensorBoard logging

Sources: [agents/vtrace/learner.py:189-191](), [agents/sac/learner.py:343-345](), [agents/r2d2/learner.py:500-502]()

## Relationship to Other System Components

The learner system interacts with other SEED RL components:

```mermaid
flowchart LR
    subgraph "SEED RL System"
        direction TB
        actor["Actor System (#2.1)"]
        learner["Learner System (#2.2)"]
        grpc["gRPC Communication (#2.3)"]
        utils["Utilities (#2.4)"]
        algorithms["RL Algorithms (#3)"]
        networks["Network Architectures (#4)"]
        
        actor <-->|"Experience/Actions"| grpc
        learner <-->|"Experience/Actions"| grpc
        grpc <-->|"Connects"| actor
        grpc <-->|"Connects"| learner
        learner -->|"Uses"| utils
        learner -->|"Implements"| algorithms
        learner -->|"Uses"| networks
    end
```

Sources: [agents/vtrace/learner.py:26-30](), [agents/sac/learner.py:37-41](), [agents/r2d2/learner.py:38-40]()

---

# Page: gRPC Communication

# gRPC Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.grpc](docker/Dockerfile.grpc)
- [docker/build.sh](docker/build.sh)
- [grpc/README.md](grpc/README.md)
- [grpc/build.sh](grpc/build.sh)
- [grpc/grpc_cc.so](grpc/grpc_cc.so)
- [grpc/ops/grpc.cc](grpc/ops/grpc.cc)
- [grpc/python/ops.py](grpc/python/ops.py)
- [grpc/python/ops_test.py](grpc/python/ops_test.py)
- [grpc/service.proto](grpc/service.proto)

</details>



This document explains how the gRPC communication system in SEED RL enables efficient communication between actors and learners in the distributed reinforcement learning architecture. It covers the implementation details, usage patterns, and performance considerations of the gRPC-based communication layer.

For information about the Actor System, see [Actor System](#2.1). For information about the Learner System, see [Learner System](#2.2).

## Overview

SEED RL's actor-learner architecture requires a fast and efficient communication mechanism between actors (which interact with environments) and learners (which update policies). gRPC (Google Remote Procedure Call) provides this functionality, allowing actors to send environment observations to learners and receive action decisions without Python's Global Interpreter Lock (GIL) constraints.

### gRPC Communication in SEED RL Architecture

```mermaid
flowchart TD
    subgraph "Actor Process"
        actor_loop["actor_loop()"]
        BatchedEnv["BatchedEnvironment"]
        actor_loop -->|"creates"| BatchedEnv
        BatchedEnv -->|"returns"| EnvOutput["EnvOutput\n(obs, reward, done)"]
        actor_loop -->|"connects to"| GrpcClient["gRPC Client"]
        EnvOutput -->|"sent via"| GrpcClient
        GrpcClient -->|"receives"| Actions
        Actions -->|"applied to"| BatchedEnv
    end
    
    subgraph "Learner Process"
        learner_loop["learner_loop()"]
        learner_loop -->|"initializes"| GrpcServer["gRPC Server"]
        UnrollStore["UnrollStore"]
        GrpcServer -->|"stores experiences in"| UnrollStore
        AgentNetwork["Agent Network\n(V-trace/SAC/R2D2)"]
        AgentNetwork -->|"inference"| GrpcServer
    end
    
    GrpcClient <-->|"inference(env_output)"| GrpcServer
    GrpcServer -->|"returns"| Actions
```

Sources: 
- [grpc/python/ops.py:37-116]()
- [grpc/python/ops.py:118-167]()

## gRPC Components

SEED RL implements a custom gRPC system with deep TensorFlow integration that allows:
1. Registration of TensorFlow functions on a server
2. Remote execution without Python GIL constraints
3. High-throughput communication (up to a million QPS)
4. Unix domain socket support for multi-processing on a single machine

### Python Interface

The Python interface consists of two main classes:

```mermaid
classDiagram
    class Server {
        +__init__(server_addresses)
        +bind(fn)
        +start()
        +shutdown()
    }
    
    class Client {
        +__init__(server_address)
        +dynamically_added_methods()
    }
    
    Server <--> Client: "communicates via gRPC"
```

Sources:
- [grpc/python/ops.py:37-116]()
- [grpc/python/ops.py:118-167]()

#### Server Class

The `Server` class creates a gRPC server that can bind TensorFlow functions and serve them to clients.

Key methods:
- `__init__(server_addresses)`: Create a server with one or more addresses.
- `bind(fn)`: Bind a `tf.function` (or list of functions) to the server.
- `start()`: Start the server.
- `shutdown()`: Shutdown the server.

#### Client Class

The `Client` class connects to a gRPC server and dynamically creates methods that correspond to the functions bound on the server.

Key methods:
- `__init__(server_address)`: Connect to a server at the specified address.
- Dynamically added methods: Methods are added to the client that match the names of functions bound on the server.

## Implementation Details

### C++ Backend

The core implementation of the gRPC system is in C++, exposed to Python through TensorFlow ops.

```mermaid
flowchart TD
    subgraph "Python Layer"
        PyServer["ops.Server"]
        PyClient["ops.Client"]
    end
    
    subgraph "C++ Layer"
        GrpcServerResource["GrpcServerResource"]
        GrpcClientResource["GrpcClientResource"]
        TensorHandler["TensorHandler"]
        GrpcOps["TensorFlow Custom Ops"]
    end
    
    PyServer --> GrpcOps
    PyClient --> GrpcOps
    GrpcOps --> GrpcServerResource
    GrpcOps --> GrpcClientResource
    GrpcServerResource --> TensorHandler
```

Sources:
- [grpc/ops/grpc.cc:366-475]()
- [grpc/ops/grpc.cc:1026-1076]()
- [grpc/ops/grpc.cc:141-233]()

### Protocol Definition

The communication protocol uses Protocol Buffers with four main message types:

| Message Type | Description |
|-------------|-------------|
| `InitRequest` | Initial request from client to server |
| `InitResponse` | Server responds with available methods |
| `CallRequest` | Client request with function name and arguments |
| `CallResponse` | Server response with results or error |

Sources:
- [grpc/service.proto:28-57]()

### Function Binding and Execution Process

```mermaid
sequenceDiagram
    participant Actor
    participant Client
    participant Server
    participant TFFunction as "TensorFlow Function"
    
    Note over Server: Server creation and function binding
    Server->>Server: Bind tf.function
    
    Note over Actor,TFFunction: Runtime execution
    Actor->>Client: Call method(args)
    Client->>Server: CallRequest(function, tensors)
    Server->>TFFunction: Execute with arguments
    TFFunction->>Server: Return result tensors
    Server->>Client: CallResponse(tensors)
    Client->>Actor: Return unpacked result
```

Sources:
- [grpc/python/ops.py:61-110]()
- [grpc/ops/grpc.cc:154-198]()

## Key Features

### Batching

The gRPC system supports server-side batching, which allows multiple client requests to be processed in a single batch for improved performance:

```mermaid
flowchart LR
    subgraph "Client Side"
        C1["Client 1"]
        C2["Client 2"]
        C3["Client 3"]
        C4["Client 4"]
        C5["Client 5"]
    end
    
    subgraph "Server Side"
        BatchProcessor["Batch Processor (batch_size=5)"]
        TFFunction["@tf.function(input_signature=[tf.TensorSpec([5], ...)])"]
    end
    
    C1 --> BatchProcessor
    C2 --> BatchProcessor
    C3 --> BatchProcessor
    C4 --> BatchProcessor
    C5 --> BatchProcessor
    
    BatchProcessor -->|"Batched Input"| TFFunction
    TFFunction -->|"Batched Output"| BatchProcessor
    
    BatchProcessor --> C1
    BatchProcessor --> C2
    BatchProcessor --> C3
    BatchProcessor --> C4
    BatchProcessor --> C5
```

Sources:
- [grpc/ops/grpc.cc:591-787]()
- [grpc/README.md:15-21]()

### Supporting Both TCP and Unix Domain Sockets

The system supports both TCP socket connections (for distributed deployment) and Unix domain sockets (for efficient local communication):

```mermaid
flowchart TD
    subgraph "Unix Domain Socket"
        L1["Learner"]
        A1["Actor 1"]
        A2["Actor 2"]
        L1 <-->|"unix:/tmp/socket"| A1
        L1 <-->|"unix:/tmp/socket"| A2
    end
    
    subgraph "TCP Socket"
        L2["Learner"]
        A3["Actor 3"]
        A4["Actor 4"]
        L2 <-->|"localhost:8000"| A3
        L2 <-->|"localhost:8000"| A4
    end
```

Sources:
- [grpc/README.md:7-9]()
- [grpc/README.md:16]()
- [grpc/python/ops_test.py:38-39]()

### Asynchronous Streaming

The gRPC implementation uses asynchronous streaming for high-throughput communication:

```mermaid
sequenceDiagram
    participant Client
    participant CompletionQueue as "Completion Queue"
    participant Server
    
    Client->>Server: Connect (stream)
    loop Asynchronous Communication
        Client->>Server: Write(CallRequest)
        Server->>CompletionQueue: Queue processing
        CompletionQueue->>Server: Process when ready
        Server->>Client: Write(CallResponse)
    end
```

Sources:
- [grpc/ops/grpc.cc:322-365]() 
- [grpc/ops/grpc.cc:428-447]()

## Usage Examples

### Server Creation and Function Binding

```python
# Create a server
server = ops.Server(['unix:/tmp/seed_rl', 'localhost:8000'])

# Define and bind a TensorFlow function
@tf.function(input_signature=[tf.TensorSpec([None], tf.float32)])
def inference(env_output):
    # Process environment output
    return policy_network(env_output)
    
server.bind(inference)
server.start()
```

Sources:
- [grpc/README.md:15-33]()
- [grpc/python/ops_test.py:42-54]()

### Client Creation and Function Calling

```python
# Create a client connecting to the server
client = ops.Client('unix:/tmp/seed_rl')

# Call the remote function (automatically added to client)
action = client.inference(env_output)
```

Sources:
- [grpc/README.md:39-45]()
- [grpc/python/ops_test.py:52-53]()

## Performance Considerations

### High-Throughput Communication

- The implementation can achieve up to a million QPS through:
  - Asynchronous gRPC streaming
  - Non-blocking I/O with completion queues
  - Server-side batching for efficient processing

Sources:
- [grpc/README.md:5-7]()
- [grpc/ops/grpc.cc:428-447]()

### Efficient Local Communication

- Unix domain sockets provide lower-latency communication than TCP sockets when processes are on the same machine
- Server-side batching reduces overhead for processing multiple requests

Sources:
- [grpc/README.md:7-9]()
- [grpc/ops/grpc.cc:591-787]()

### Error Handling

The gRPC system includes comprehensive error handling mechanisms:

```mermaid
flowchart TD
    Call["Client Call"] --> Success["Successful Execution"]
    Call --> Error["Error Occurred"]
    
    Error --> ServerError["Server Error\n(function execution)"]
    Error --> CommunicationError["Communication Error\n(server down)"]
    Error --> ArgumentError["Argument Error\n(type/shape mismatch)"]
    
    ServerError --> Client["Return error to client"]
    CommunicationError --> Exception["Raise UnavailableError"]
    ArgumentError --> Exception2["Raise InvalidArgumentError"]
```

Sources:
- [grpc/ops/grpc.cc:158-168]()
- [grpc/python/ops_test.py:384-398]()
- [grpc/python/ops_test.py:303-318]()

## Integration in SEED RL

In SEED RL, the gRPC communication system forms the backbone of the distributed actor-learner architecture:

1. **Actor Process**: Creates a gRPC client to connect to the learner
2. **Learner Process**: Sets up a gRPC server and binds agent functions
3. **Communication Flow**: Actors send environment observations to the learner and receive policy decisions

This architecture allows for scalable reinforcement learning training by distributing the environment interaction and policy learning components across multiple processes or machines.

Sources:
- [grpc/python/ops.py:37-167]()
- [grpc/README.md:1-45]()

---

# Page: Utilities and Data Structures

# Utilities and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/sac/networks_test.py](agents/sac/networks_test.py)
- [common/normalizer.py](common/normalizer.py)
- [common/parametric_distribution.py](common/parametric_distribution.py)
- [common/parametric_distribution_test.py](common/parametric_distribution_test.py)
- [common/utils.py](common/utils.py)
- [tests/normalizer_test.py](tests/normalizer_test.py)
- [tests/utils_test.py](tests/utils_test.py)
- [tests/vtrace_test.py](tests/vtrace_test.py)

</details>



## Overview

This page documents the core utilities and data structures used throughout the SEED RL framework. These components provide essential functionality for managing environment interactions, processing experiences, and supporting distributed training. While the reinforcement learning algorithms (covered in [Reinforcement Learning Algorithms](#3)) define the learning approach, the utilities and data structures described here form the infrastructure that enables efficient implementation and scaling.

Sources: [common/utils.py:15-15]()

## Environment Interaction Data Structures

### EnvOutput

`EnvOutput` is a named tuple that encapsulates the result of an environment step. It contains all the essential information returned from an environment after taking an action.

```python
EnvOutput = collections.namedtuple(
    'EnvOutput', 'reward done observation abandoned episode_step')
```

- `reward`: The reward received from the environment
- `done`: Boolean indicating if the episode has terminated
- `observation`: The observation after the transition
- `abandoned`: Boolean indicating if the episode was abandoned (e.g., due to a timeout)
- `episode_step`: Integer counting steps within the current episode

Sources: [common/utils.py:41-42]()

## Experience Management

### UnrollStore

The `UnrollStore` is a key data structure that combines individual environment steps into trajectory segments of fixed length called "unrolls." These unrolls form the training data for reinforcement learning algorithms.

```mermaid
classDiagram
    class UnrollStore {
        -_state: variables
        -_index: variable
        -_full_length: int
        -_unroll_length: int
        -_num_overlapping_steps: int
        +append(env_ids, values)
        +reset(env_ids)
        -_complete_unrolls(env_ids)
    }
```

Key features of `UnrollStore`:
- Maintains a buffer of environment transitions
- Supports overlapping unrolls for efficient processing
- Tracks which environments have completed unrolls
- Returns completed unrolls for training

When an environment completes an unroll, the last transitions are preserved and used as the start of the next unroll, creating overlapping sequences that maintain temporal continuity.

Sources: [common/utils.py:119-257]()

### Experience Flow in SEED RL

```mermaid
flowchart TD
    subgraph "Actor Process"
        actor["Actor Loop"] -->|"Step"| envs["Environments"]
        envs -->|"EnvOutput"| actor
    end
    
    subgraph "Learner Process"
        actor -->|"Send EnvOutputs"| store["UnrollStore"]
        store -->|"Complete Unrolls"| replay["Experience Replay"]
        replay -->|"Sample Batches"| training["Training Loop"]
    end
    
    subgraph "Experience Buffers"
        replay_types["Experience Replay Types"]
        replay_types ---|"Standard"| basic["PrioritizedReplay"]
        replay_types ---|"Goal-oriented tasks"| her["HindsightExperienceReplay"]
    end
```

Sources: [common/utils.py:119-257](), [common/utils.py:260-458]()

## Experience Replay Buffers

Experience replay is a critical component for off-policy reinforcement learning algorithms, allowing for efficient reuse of past experiences.

### PrioritizedReplay

`PrioritizedReplay` implements a prioritized experience replay buffer that samples experiences based on their importance, giving higher probability to experiences that the agent can learn more from.

```mermaid
classDiagram
    class PrioritizedReplay {
        -_priorities: variable
        -_buffer: variables
        -num_inserted: variable
        -_importance_sampling_exponent: float
        +insert(values, priorities)
        +sample(num_samples, priority_exp)
        +update_priorities(indices, priorities)
    }
```

Key features:
- Stores experiences with associated priorities
- Samples experiences with probability proportional to priority
- Applies importance sampling correction to account for the sampling bias
- Supports updating priorities based on TD errors

The sampling formula gives experiences with higher priority (`p`) a higher probability of being sampled:
- Sampling probability ∝ `p^priority_exp`
- Importance weights = `(1/N * 1/P)^importance_sampling_exponent`

Sources: [common/utils.py:260-371]()

### HindsightExperienceReplay

`HindsightExperienceReplay` extends `PrioritizedReplay` by implementing Hindsight Experience Replay, a technique that improves learning in goal-oriented tasks by retroactively generating additional goals and rewards.

```mermaid
classDiagram
    PrioritizedReplay <|-- HindsightExperienceReplay
    class HindsightExperienceReplay {
        -_compute_reward_fn: function
        -_unroll_length: int
        -_substitution_probability: float
        +sample(num_samples, priority_exp)
    }
```

Key features:
- Substitutes goals in failed episodes with achieved states
- Recalculates rewards based on the new goals
- Enables learning from failures by turning them into successes with respect to different goals
- Uses the "future" strategy, sampling achieved states from the same trajectory

Sources: [common/utils.py:373-458]()

## State Management

### Aggregator

The `Aggregator` class provides a mechanism for tracking and updating state for individual environments, essential for handling batched environments in SEED RL.

```mermaid
classDiagram
    class Aggregator {
        -_state: variables
        +reset(env_ids)
        +add(env_ids, values)
        +read(env_ids)
        +replace(env_ids, values)
    }
```

Key features:
- Maintains state variables for multiple environments
- Supports reading, adding, and replacing state for specific environments
- Handles batched operations efficiently

Sources: [common/utils.py:461-544]()

## Performance Monitoring

### ProgressLogger

The `ProgressLogger` class simplifies the process of logging training metrics during reinforcement learning experiments.

```mermaid
classDiagram
    class ProgressLogger {
        -summary_writer: SummaryWriter
        -period: float
        -period_factor: float
        -max_period: float
        -log_keys: list
        -step_cnt: variable
        -ready_values: variable
        +log_session()
        +log(session, name, value)
        +step_end(session)
        -_log()
        -_logging_loop()
    }
```

Key features:
- Logs metrics to TensorBoard
- Uses exponential backoff to reduce logging frequency over time
- Runs a separate thread for logging to avoid blocking training
- Supports distributed training by handling strategy.run() outputs

Sources: [common/utils.py:546-677]()

## TPU Optimization

SEED RL includes several utilities to optimize performance on TPUs, which don't natively support certain data types like `uint8` and `uint16`.

```mermaid
flowchart TD
    subgraph "TPU Encoding Process"
        input["Input Tensors"] -->|"tpu_encode()"| encoded["Encoded Tensors"]
        encoded -->|"Send to TPU"| tpu["TPU Computation"]
        tpu -->|"Results"| decoded["Decoded Tensors"]
        encoded -->|"tpu_decode()"| decoded
    end

    subgraph "Encoding Classes"
        tpu_uint8["TPUEncodedUInt8"]
        tpu_f32["TPUEncodedF32"]
    end
```

Key components:
- `TPUEncodedUInt8` and `TPUEncodedF32`: Composite tensor classes for efficient encoding
- `tpu_encode()`: Converts tensors to TPU-compatible formats
- `tpu_decode()`: Restores original tensor formats after TPU processing
- Optimizations include packing `uint8` values into `uint32` and reshaping tensors for better performance

Sources: [common/utils.py:764-944]()

## Parametric Distributions

SEED RL uses parametric distributions to model action spaces in reinforcement learning, converting neural network outputs into probability distributions over actions.

```mermaid
classDiagram
    class ParametricDistribution {
        -_param_size: int
        -_create_dist: function
        +sample(parameters)
        +log_prob(parameters, actions)
        +entropy(parameters)
        +kl_divergence(parameters_a, parameters_b)
    }
    
    ParametricDistribution <|-- CategoricalDist
    ParametricDistribution <|-- MultiCategoricalDist
    ParametricDistribution <|-- NormalTanhDist
    ParametricDistribution <|-- JointDist
    
    class CategoricalDist["categorical_distribution()"]
    class MultiCategoricalDist["multi_categorical_distribution()"]
    class NormalTanhDist["normal_tanh_distribution()"]
    class JointDist["joint_distribution()"]
```

Key distribution types:
- `categorical_distribution`: For discrete action spaces
- `multi_categorical_distribution`: For multi-dimensional discrete action spaces
- `normal_tanh_distribution`: For continuous action spaces bounded to [-1, 1]
- `normal_clipped_distribution`: Alternative for continuous action spaces
- `joint_distribution`: For combining multiple distributions for mixed action spaces

The `get_parametric_distribution_for_action_space()` function automatically selects the appropriate distribution based on the environment's action space.

Sources: [common/parametric_distribution.py:31-80](), [common/parametric_distribution.py:83-332]()

## Observation Normalization

Observation normalization is important for stabilizing learning in reinforcement learning by ensuring inputs to neural networks have consistent scales.

```mermaid
classDiagram
    class Normalizer {
        -eps: float
        -clip_range: tuple
        -steps: variable
        -sum: variable
        -sumsq: variable
        -mean: variable
        -std: variable
        +update(input_, only_accumulate)
        +finish_update()
        +__call__(input_)
    }
    
    class NormalizeObservationsWrapper {
        -policy: Policy
        -normalizer: Normalizer
        +__call__(prev_actions, env_outputs, ...)
        -_norm_env_output(env_outputs)
    }
    
    NormalizeObservationsWrapper --> Normalizer
```

The `Normalizer` class:
- Tracks running statistics (mean and variance) of input features
- Normalizes inputs to have zero mean and unit variance
- Supports distributed training with local accumulators

The `NormalizeObservationsWrapper` wraps an existing policy and applies normalization to observations before passing them to the policy.

Sources: [common/normalizer.py:21-153](), [common/normalizer.py:155-211]()

## Utility Functions

SEED RL includes numerous utility functions that support the system's operation:

| Function | Purpose |
|----------|---------|
| `init_learner_multi_host` | Initializes learner in multi-host TPU settings |
| `init_learner` | Simplified initialization for single-host cases |
| `batch_apply` | Applies a function to batched data with time dimension |
| `make_time_major` | Transposes batch and time dimensions |
| `split_structure` | Splits nested tensor structures along first axis |
| `tensor_spec_from_gym_space` | Creates TensorFlow specs from gym spaces |
| `validate_learner_config` | Validates learner configuration parameters |
| `get_non_dying_envs` | Handles environment preemptions and resets |

Sources: [common/utils.py:53-116](), [common/utils.py:714-761](), [common/utils.py:947-1059]()

## Relationship to Overall System Architecture

```mermaid
flowchart TB
    subgraph "SEED RL Architecture"
        direction TB
        
        actors["Actor System<br>(Page 2.1)"] --> utils["Utilities & Data Structures<br>(This Page)"]
        learners["Learner System<br>(Page 2.2)"] --> utils
        grpc["gRPC Communication<br>(Page 2.3)"] --> utils
        
        subgraph "Key Components"
            direction LR
            env_output["EnvOutput"]
            unroll_store["UnrollStore"]
            replay["Experience Replay"]
            distributions["Parametric Distributions"]
            normalizer["Observation Normalization"]
            tpu_utils["TPU Utilities"]
        end
        
        utils --> env_output
        utils --> unroll_store
        utils --> replay
        utils --> distributions
        utils --> normalizer
        utils --> tpu_utils
        
        algorithms["RL Algorithms<br>(Page 3)"] --> replay
        algorithms --> distributions
    end
```

The utilities and data structures described on this page serve as the foundation for the SEED RL system, enabling efficient implementation of reinforcement learning algorithms in a distributed setting. They form the bridge between the actor system that collects experiences and the learner system that updates policies.

Sources: [common/utils.py](), [common/parametric_distribution.py](), [common/normalizer.py]()

---

# Page: Reinforcement Learning Algorithms

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/r2d2/learner.py](agents/r2d2/learner.py)
- [agents/sac/learner.py](agents/sac/learner.py)
- [agents/vtrace/learner.py](agents/vtrace/learner.py)
- [atari/r2d2_main.py](atari/r2d2_main.py)
- [dmlab/vtrace_main.py](dmlab/vtrace_main.py)
- [football/vtrace_main.py](football/vtrace_main.py)

</details>



This page documents the reinforcement learning algorithms implemented in the SEED RL framework. It covers the theoretical background, implementation details, and practical usage of each algorithm. For information about the overall SEED RL architecture and how these algorithms fit into it, see [SEED RL Overview](#1) and [Architecture](#1.1).

## Overview of SEED RL Algorithms

SEED RL implements three primary reinforcement learning algorithms, each optimized for different types of learning problems:

1. **V-trace (IMPALA)**: An on-policy algorithm designed for distributed training with correction for policy lag
2. **Soft Actor-Critic (SAC)**: An off-policy algorithm optimized for continuous control tasks with maximum entropy reinforcement learning
3. **Recurrent Replay Distributed DQN (R2D2)**: An off-policy value-based algorithm extending DQN with recurrent networks for partially observable environments

Each algorithm is implemented within SEED RL's actor-learner architecture, where multiple actors collect experience in parallel while a centralized learner updates the policy.

```mermaid
flowchart LR
    subgraph "SEED RL Algorithm Framework"
        direction TB
        
        actors["Actors"]
        learner["Learner"]
        
        subgraph "Algorithms"
            vtrace["V-trace\n(On-policy)"]
            sac["Soft Actor-Critic\n(Off-policy)"]
            r2d2["R2D2\n(Off-policy)"]
        end
        
        actors -->|"Environment Interactions"| learner
        learner --> vtrace & sac & r2d2
        vtrace & sac & r2d2 -->|"Policy Updates"| actors
    end
```

Sources: [agents/vtrace/learner.py](), [agents/sac/learner.py](), [agents/r2d2/learner.py]()

## V-trace Algorithm

V-trace is an on-policy actor-critic algorithm designed for distributed reinforcement learning. It addresses the challenge of policy lag in distributed systems by using importance sampling to correct for differences between the behavior policy (used by actors) and the target policy (being learned).

### Core Components and Flow

```mermaid
flowchart TD
    subgraph "V-trace Algorithm"
        direction TB
        
        envData["Environment Data"] --> targetLogProbs["Target Action Log Probs"]
        envData --> behaviorLogProbs["Behavior Action Log Probs"]
        
        targetLogProbs & behaviorLogProbs & rewards["Rewards"] & discounts["Discounts"] & values["Values"] -->|"vtrace.from_importance_weights()"| vtraceReturns["V-trace Returns"]
        
        vtraceReturns --> policyLoss["Policy Loss\n-log_probs * pg_advantages"]
        vtraceReturns --> valueLoss["Value Function Loss\n0.5 * (vs - baseline)²"]
        
        policyLoss & valueLoss & entropyLoss["Entropy Loss"] & klLoss["KL Divergence Loss"] --> totalLoss["Total Loss"]
        
        totalLoss -->|"optimizer.apply_gradients()"| policyUpdate["Policy Update"]
    end
```

V-trace calculates target values using importance sampling ratios to correct for the off-policy data while maintaining stability. In SEED RL, the implementation follows these key steps:

1. **Calculate importance sampling ratios**: Compute the ratio between target policy probabilities and behavior policy probabilities
2. **Compute V-trace returns**: Apply truncated importance sampling to calculate advantage estimates
3. **Update the policy**: Using policy gradient with the calculated advantages
4. **Update the value function**: Using the V-trace returns as targets

### Key Implementation Details

The V-trace algorithm in SEED RL is implemented in `compute_loss()` function in the vtrace learner:

```python
# Calculate importance ratios
target_action_log_probs = parametric_action_distribution.log_prob(
    learner_outputs.policy_logits, agent_outputs.action)
behaviour_action_log_probs = parametric_action_distribution.log_prob(
    agent_outputs.policy_logits, agent_outputs.action)

# Compute V-trace returns
vtrace_returns = vtrace.from_importance_weights(
    target_action_log_probs=target_action_log_probs,
    behaviour_action_log_probs=behaviour_action_log_probs,
    discounts=discounts,
    rewards=rewards,
    values=learner_outputs.baseline,
    bootstrap_value=bootstrap_value,
    lambda_=FLAGS.lambda_)

# Policy loss based on Policy Gradients
policy_loss = -tf.reduce_mean(target_action_log_probs * 
                             tf.stop_gradient(vtrace_returns.pg_advantages))
```

Main configurable parameters include:
- `entropy_cost`: Controls exploration through entropy regularization
- `lambda_`: Controls the bias-variance tradeoff in advantage estimation
- `discounting`: Standard RL discount factor
- `baseline_cost`: Weight for the value function loss

Sources: [agents/vtrace/learner.py:73-159](), [football/vtrace_main.py](), [dmlab/vtrace_main.py]()

## Soft Actor-Critic (SAC) Algorithm

Soft Actor-Critic is an off-policy actor-critic algorithm based on the maximum entropy reinforcement learning framework. It is particularly effective for continuous control tasks, adding an entropy maximization term to the standard RL objective to encourage exploration.

### Core Components and Flow

```mermaid
flowchart TD
    subgraph "Soft Actor-Critic Algorithm"
        direction TB
        
        envOutputs["Environment Outputs"] --> actionParams["Action Parameters"]
        actionParams -->|"parametric_action_distribution.sample()"| action["Action"]
        
        action & envOutputs -->|"agent.get_Q()"| qAction["Q-Values for Action"]
        actionParams -->|"parametric_distribution.log_prob()"| logpAction["Log Prob of Action"]
        
        qAction & logpAction -->|"min_q - entropy_cost * logp_action"| actorObjective["Actor Objective"]
        
        subgraph "Critic Updates"
            rewards["Rewards"] & discounts["Discounts"] & nextV["Next State Value\n(from target network)"] -->|"rewards + discounts * next_v"| targetQ["Target Q-Values"]
            qOldAction["Current Q Prediction"] & targetQ -->|"MSE Loss"| qLoss["Q-Function Loss"]
        end
        
        subgraph "Value Updates"
            actorObjective -->|"stop_gradient"| targetV["Target V-Values"]
            v["V-Function Prediction"] & targetV -->|"MSE Loss"| vLoss["V-Function Loss"]
        end
        
        actorObjective -->|"Policy Gradients or\nReparameterization Trick"| actorLoss["Actor Loss"]
        
        qLoss & vLoss & actorLoss & entropyAdjustment["Entropy Adjustment Loss"] --> totalLoss["Total Loss"]
        
        totalLoss -->|"optimizer.apply_gradients()"| policyUpdate["Policy Update"]
    end
```

### Key Implementation Details

SAC in SEED RL supports both continuous and discrete action spaces and includes several advanced features:

1. **Twin Q-functions**: Mitigates overestimation bias common in value-based methods
2. **Automatic entropy tuning**: Adjusts the entropy weight automatically to achieve a desired entropy level
3. **Support for both reparameterizable and non-reparameterizable distributions**: Enables SAC to be used with various action spaces
4. **Flexible bootstrapping**: Can bootstrap from either Q-values or V-values
5. **Optional Hindsight Experience Replay (HER)**: Improves sample efficiency in sparse reward settings

Core SAC components in the implementation:

```python
# Actor loss calculation
min_q = tf.reduce_min(q_action, axis=-1)  # min over 2 critics
actor_objective = (min_q - tf.stop_gradient(agent.entropy_cost()) * logp_action)

if parametric_action_distribution.reparametrizable:  # DDPG-style gradient
    grad_action = tape.gradient(min_q, action)
    actor_loss = -tf.reduce_mean(tf.stop_gradient(grad_action) * action)
    actor_loss -= (tf.stop_gradient(agent.entropy_cost()) * tf.reduce_mean(entropy))
else:  # policy gradients
    advantage = tf.stop_gradient(actor_objective - v)
    advantage -= tf.reduce_mean(advantage)
    advantage /= tf.math.reduce_std(advantage) + 0.001
    actor_loss = -tf.reduce_mean(advantage * logp_action)
```

Main configurable parameters include:
- `entropy_cost`: Weight for the entropy term in the objective
- `target_entropy`: Target entropy level for automatic entropy tuning
- `bootstrap_net`: Whether to bootstrap from Q-values ('q') or V-values ('v')
- `polyak`: Coefficient for soft target network updates

Sources: [agents/sac/learner.py:110-221](), [agents/sac/learner.py:301-307]()

## Recurrent Replay Distributed DQN (R2D2) Algorithm

R2D2 is an off-policy value-based algorithm that combines several advances in deep reinforcement learning. It extends DQN with recurrent networks to handle partial observability and implements distributed training for improved efficiency.

### Core Components and Flow

```mermaid
flowchart TD
    subgraph "R2D2 Algorithm"
        direction TB
        
        envData["Environment Data"] --> burnIn["Burn-in Phase\n(Update RNN state)"]
        burnIn --> trainingOutput["Training Network\nQ-Values"]
        burnIn --> targetOutput["Target Network\nQ-Values"]
        
        trainingOutput -->|"argmax_a Q(s,a)"| bestActions["Best Actions"]
        bestActions & targetOutput -->|"Q_target(s, argmax_a Q(s,a))"| targetQ["Target Q-Values"]
        
        targetQ & rewards["Rewards"] & discounts["Discounts"] -->|"n_step_bellman_target()"| bellmanTarget["n-step Bellman Targets"]
        
        qPrediction["Q-Value Predictions"] & bellmanTarget -->|"MSE Loss"| tdErrors["TD Errors"]
        
        tdErrors -->|"eta * max(errors) + (1-eta) * mean(errors)"| priorities["Sample Priorities"]
        
        tdErrors -->|"Squared Loss"| loss["Loss Function"]
        
        loss -->|"optimizer.apply_gradients()"| networkUpdate["Network Update"]
    end
```

### Key Implementation Details

R2D2 incorporates multiple improvements over standard DQN:

1. **Double Q-learning**: Reduces overestimation by using separate networks for action selection and evaluation
2. **Dueling network architecture**: Separate estimation of state values and action advantages
3. **Prioritized replay**: Samples important transitions more frequently based on TD error
4. **Value function rescaling**: Stabilizes learning with large reward scales
5. **Recurrent state handling**: Stores and processes RNN states for handling partial observability
6. **n-step returns**: Uses multi-step targets for faster reward propagation
7. **Distributed training**: Parallelized experience collection and learning

The implementation applies value function rescaling to handle large reward scales:

```python
def value_function_rescaling(x):
  """Value function rescaling per R2D2 paper, table 2."""
  eps = FLAGS.value_function_rescaling_epsilon
  return tf.math.sign(x) * (tf.math.sqrt(tf.math.abs(x) + 1.) - 1.) + eps * x

def inverse_value_function_rescaling(x):
  """See Proposition A.2 in paper "Observe and Look Further"."""
  eps = FLAGS.value_function_rescaling_epsilon
  return tf.math.sign(x) * (
      tf.math.square(((tf.math.sqrt(
          1. + 4. * eps * (tf.math.abs(x) + 1. + eps))) - 1.) / (2. * eps)) -
      1.)
```

R2D2 also features epsilon-greedy exploration with per-environment epsilon values:

```python
def get_envs_epsilon(env_ids, num_training_envs, num_eval_envs, eval_epsilon):
  """Per-environment epsilon as in Apex and R2D2."""
  # <float32>[num_training_envs + num_eval_envs]
  epsilons = tf.concat(
      [tf.math.pow(0.4, tf.linspace(1., 8., num=num_training_envs)),
       tf.constant([eval_epsilon] * num_eval_envs)],
      axis=0)
  return tf.gather(epsilons, env_ids)
```

Main configurable parameters include:
- `n_steps`: Number of steps for n-step returns
- `burn_in`: Length of the RNN burn-in prefix
- `priority_exponent`: Used when sampling from the replay buffer
- `importance_sampling_exponent`: For correcting priority bias
- `value_function_rescaling_epsilon`: Controls rescaling of value function

Sources: [agents/r2d2/learner.py:179-193](), [agents/r2d2/learner.py:129-149](), [agents/r2d2/learner.py:195-255](), [atari/r2d2_main.py]()

## Algorithm Selection Guide

The SEED RL framework provides multiple algorithms suited for different types of environments and learning challenges. Here's a guide to help select the appropriate algorithm:

```mermaid
flowchart TD
    start["Start"] --> actionSpaceQ["What is the action space?"]
    
    actionSpaceQ -->|"Continuous"| sacRecommended["SAC Recommended"]
    actionSpaceQ -->|"Discrete"| observabilityQ["Is the environment\npartially observable?"]
    
    observabilityQ -->|"Yes"| r2d2Recommended["R2D2 Recommended"]
    observabilityQ -->|"No"| distributedQ["Is distributed\ntraining critical?"]
    
    distributedQ -->|"Yes"| vtraceRecommended["V-trace Recommended"]
    distributedQ -->|"No"| furtherConsiderations["Consider other factors:\n- Sample efficiency\n- Stability requirements\n- Exploration needs"]
    
    furtherConsiderations --> finalDecision["Final Algorithm Selection"]
```

### Algorithm Comparison Table

| Feature | V-trace | SAC | R2D2 |
|---------|---------|-----|------|
| **Type** | On-policy | Off-policy | Off-policy |
| **Action Space** | Discrete/Continuous | Primarily Continuous | Discrete |
| **Architecture** | Actor-Critic | Actor-Critic | Value-based |
| **Key Strength** | Distributed training, policy lag correction | Sample efficiency, exploration, stability | Handling partial observability |
| **Suitable Environments** | DeepMind Lab, Google Research Football | MuJoCo, continuous control tasks | Atari, sequential decision problems |
| **Experience Replay** | No | Yes | Yes (Prioritized) |
| **Recurrent Networks** | Optional | Optional | Core component |
| **Implementation File** | `agents/vtrace/learner.py` | `agents/sac/learner.py` | `agents/r2d2/learner.py` |

Sources: [agents/vtrace/learner.py](), [agents/sac/learner.py](), [agents/r2d2/learner.py]()

## Integration with SEED RL Framework

The algorithms are tightly integrated with SEED RL's distributed architecture, sharing common components while maintaining algorithm-specific logic.

```mermaid
flowchart LR
    subgraph "SEED RL Framework Integration"
        direction TB
        
        subgraph "Actor System"
            actorLoop["actor_loop()"] --> envInteractions["Environment Interactions"]
            envInteractions --> grpcClient["gRPC Client"]
        end
        
        subgraph "Common Components"
            unrollStore["UnrollStore"] 
            prioritizedReplay["PrioritizedReplay"]
            her["HER (optional)"]
            parametricDist["ParametricDistributions"]
        end
        
        subgraph "Algorithm-Specific Learners"
            vTraceLearner["agents/vtrace/learner.py\nlearner_loop()"]
            sacLearner["agents/sac/learner.py\nlearner_loop()"]
            r2d2Learner["agents/r2d2/learner.py\nlearner_loop()"]
        end
        
        grpcClient <--> vTraceLearner & sacLearner & r2d2Learner
        
        vTraceLearner & sacLearner & r2d2Learner --> parametricDist
        vTraceLearner --> unrollStore
        sacLearner --> unrollStore --> prioritizedReplay & her
        r2d2Learner --> unrollStore --> prioritizedReplay
    end
```

Sources: [agents/vtrace/learner.py:170-481](), [agents/sac/learner.py:324-650](), [agents/r2d2/learner.py:480-896]()

## Conclusion

SEED RL implements three powerful reinforcement learning algorithms (V-trace, SAC, and R2D2), each with specific strengths for different learning scenarios. The framework provides a flexible architecture that allows these algorithms to be used with various environments, from Atari games to continuous control tasks. By selecting the appropriate algorithm and configuring its parameters, users can effectively tackle a wide range of reinforcement learning problems.

For detailed information about the neural network architectures used with these algorithms, see [Neural Network Architectures](#4), and for environment-specific integrations, see [Environments](#5).

---

# Page: V-trace

# V-trace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/sac/learner.py](agents/sac/learner.py)
- [agents/vtrace/learner.py](agents/vtrace/learner.py)
- [atari/r2d2_main.py](atari/r2d2_main.py)
- [dmlab/networks.py](dmlab/networks.py)
- [dmlab/vtrace_main.py](dmlab/vtrace_main.py)
- [football/vtrace_main.py](football/vtrace_main.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the V-trace algorithm implementation in SEED RL. V-trace is an off-policy correction method that enables efficient distributed reinforcement learning by handling policy lag between actors and learners. This page covers the algorithm's theoretical foundation, implementation details in SEED RL, and its integration with the actor-learner architecture.

For information about other RL algorithms in SEED RL, see:
- [Soft Actor-Critic (SAC)](#3.2)
- [Recurrent Replay Distributed DQN (R2D2)](#3.3)

Sources: [agents/vtrace/learner.py:15-16]()

## Algorithm Overview

V-trace is an importance sampling-based algorithm introduced in the IMPALA (Importance Weighted Actor-Learner Architecture) paper. It enables stable and efficient off-policy learning by correcting for the discrepancy between the target policy (policy being learned) and behavior policy (policy generating the data).

The key advantages of V-trace include:
- Handling policy lag in distributed settings
- Efficient off-policy correction through importance sampling
- Stability in learning from experience generated by multiple actors

### V-trace Algorithm Mechanics

```mermaid
flowchart TD
    subgraph "V-trace Algorithm"
        direction LR
        Experience["Experience Data\n(s, a, r, s')"] --> ImportanceSampling["Importance Sampling\nRatio Calculation"]
        ImportanceSampling --> VTraceReturns["V-trace Returns Calculation"]
        VTraceReturns --> PolicyGradient["Policy Gradient\nAdvantage Calculation"]
        VTraceReturns --> ValueEstimation["Value Function\nTarget Calculation"]
        PolicyGradient --> PolicyLoss["Policy Loss"]
        ValueEstimation --> ValueLoss["Value Loss"]
        PolicyLoss --> TotalLoss["Total Loss"]
        ValueLoss --> TotalLoss
        EntropyTerm["Entropy Term"] --> TotalLoss
        
        TotalLoss --> NetworkUpdate["Network Update"]
    end
```

Sources: [agents/vtrace/learner.py:73-159]()

## Implementation in SEED RL

The V-trace implementation in SEED RL consists of several key components that work together within the distributed actor-learner architecture.

```mermaid
graph TD
    subgraph "V-trace Architecture in SEED RL"
        direction TB
        subgraph "Actors"
            actor_loop["actor_loop()"] -->|"interacts with"| Environments["Environments"]
            Environments -->|"observations, rewards"| actor_loop
            actor_loop -->|"sends experience"| gRPC_Client["gRPC Client"]
        end
        
        subgraph "Learner"
            gRPC_Server["gRPC Server"] -->|"receives experience"| UnrollStore["UnrollStore"]
            UnrollStore -->|"completed unrolls"| VtraceComputation["V-trace Computation"]
            VtraceComputation -->|"returns, advantages"| LossComputation["Loss Computation"]
            LossComputation -->|"gradients"| Optimizer["Optimizer"]
            Optimizer -->|"updates"| Agent["Agent Network"]
            Agent -->|"updated policy"| gRPC_Server
        end
        
        gRPC_Client <-->|"inference and experience"| gRPC_Server
    end
```

Sources: [agents/vtrace/learner.py:170-484](), [football/vtrace_main.py:16-58](), [dmlab/vtrace_main.py:16-63]()

### Key Components

1. **Learner Loop**: The central component that processes experience data and updates the policy
2. **Unroll Store**: Collects and organizes experience from actors
3. **gRPC Communication**: Facilitates communication between actors and learners
4. **V-trace Returns Calculation**: Computes corrected returns using importance sampling

## V-trace Loss Computation

The V-trace loss computation is the core of the algorithm, implemented in the `compute_loss` function. This function calculates several components that contribute to the overall loss.

```mermaid
flowchart TD
    subgraph "V-trace Loss Computation"
        direction TB
        inputs["Inputs:\n- Agent state\n- Previous actions\n- Environment outputs\n- Agent outputs"] --> ImportanceWeights["Calculate Importance Weights:\n- target_action_log_probs\n- behaviour_action_log_probs"]
        
        ImportanceWeights --> VTraceReturns["Compute V-trace Returns:\nvtrace.from_importance_weights()"]
        
        VTraceReturns -->|"pg_advantages"| PolicyLoss["Policy Loss:\n-target_action_log_probs * pg_advantages"]
        VTraceReturns -->|"vs - baseline"| ValueLoss["Value Loss:\n0.5 * (vs - baseline)²"]
        
        Agent -->|"policy_logits"| EntropyLoss["Entropy Loss:\n-entropy_cost * entropy"]
        
        ImportanceWeights -->|"log prob difference"| KLLoss["KL Loss:\nkl_cost * KL(behaviour||target)"]
        
        EntropyTarget["Target Entropy\n(if specified)"] --> EntropyAdjustment["Entropy Cost Adjustment:\nentropy_cost * (entropy - target_entropy)"]
        
        PolicyLoss --> TotalLoss["Total Loss"]
        ValueLoss --> TotalLoss
        EntropyLoss --> TotalLoss
        KLLoss --> TotalLoss
        EntropyAdjustment --> TotalLoss
    end
```

Sources: [agents/vtrace/learner.py:73-159]()

### V-trace Returns Calculation

The core of the V-trace algorithm is the returns calculation function `vtrace.from_importance_weights()`, which takes the following inputs:

1. **Target policy log probabilities**: Log probabilities of actions under the current policy
2. **Behavior policy log probabilities**: Log probabilities of actions under the policy that generated the data
3. **Discounts**: Discount factors for future rewards (adjusted by episode termination)
4. **Rewards**: Immediate rewards received
5. **Values**: Value function estimates
6. **Bootstrap value**: Value estimate for the final state
7. **Lambda**: Controls the bias-variance trade-off in the return estimate

The function returns:
- **vs**: V-trace value estimates
- **pg_advantages**: Policy gradient advantages for policy optimization

Sources: [agents/vtrace/learner.py:101-108]()

## Configuration Parameters

The V-trace implementation in SEED RL can be configured with various parameters defined as flags:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `entropy_cost` | Entropy cost multiplier | 0.00025 |
| `target_entropy` | Target entropy level for adjustment | None |
| `baseline_cost` | Baseline (value function) cost multiplier | 0.5 |
| `kl_cost` | KL divergence cost multiplier | 0.0 |
| `discounting` | Discount factor for future rewards | 0.99 |
| `lambda_` | V-trace lambda parameter | 1.0 |
| `max_abs_reward` | Maximum absolute reward for clipping | 0.0 (disabled) |
| `unroll_length` | Length of experience unrolls | 100 |
| `batch_size` | Batch size for training | 32 |

Sources: [agents/vtrace/learner.py:37-62]()

## Integration with Environments

V-trace is integrated with multiple environments in SEED RL, each with specific network architectures and configurations.

```mermaid
flowchart LR
    subgraph "V-trace Environment Integration"
        VtraceAlgorithm["V-trace Algorithm"] -->|"used with"| Environments
        
        subgraph "Environments"
            DMLab["DeepMind Lab\nImpalaDeep network"]
            Football["Google Research Football\nGFootball network"]
            Atari["Atari Games"]
            Mujoco["MuJoCo Physics"]
        end
        
        DMLab -->|"dmlab/vtrace_main.py"| EnvironmentConfig["Environment-specific\nconfigurations"]
        Football -->|"football/vtrace_main.py"| EnvironmentConfig
    end
```

Sources: [dmlab/vtrace_main.py:16-68](), [football/vtrace_main.py:16-62](), [dmlab/networks.py:63-171]()

### DeepMind Lab Integration

For DeepMind Lab environments, V-trace uses the `ImpalaDeep` network architecture, which consists of:
- Multiple stacks of convolutional layers with residual connections
- LSTM core for handling partial observability
- Policy and value heads for action selection and value estimation

Sources: [dmlab/networks.py:63-171](), [dmlab/vtrace_main.py:41-44]()

### Google Research Football Integration

For Football environments, V-trace uses the `GFootball` network architecture, which is specifically designed for the football environment.

Sources: [football/vtrace_main.py:37-40]()

## Training Process

The V-trace training process in SEED RL follows these steps:

1. **Actor Data Collection**:
   - Actors interact with environments
   - Experience data is sent to the learner via gRPC

2. **Learner Processing**:
   - Receives experience data from actors
   - Computes V-trace returns and advantages
   - Calculates losses and updates the policy

3. **Policy Distribution**:
   - Updated policy is distributed back to actors
   - Actors continue collecting experience with the updated policy

The process continues iteratively until the specified number of environment frames is reached.

```mermaid
sequenceDiagram
    participant Actor
    participant Environment
    participant Learner
    
    Actor->>Environment: Take action
    Environment->>Actor: Return observation, reward, done
    Actor->>Learner: Send experience (s, a, r, s', log_probs)
    
    loop For each batch
        Learner->>Learner: Compute V-trace returns
        Learner->>Learner: Calculate policy and value losses
        Learner->>Learner: Update policy and value networks
    end
    
    Learner->>Actor: Send updated policy
    
    Note over Actor,Learner: Process repeats
```

Sources: [agents/vtrace/learner.py:170-484]()

## Conclusion

V-trace is a key algorithm in the SEED RL framework that enables efficient distributed reinforcement learning. Its implementation includes:

1. An off-policy correction mechanism using importance sampling
2. Integration with the actor-learner distributed architecture
3. Support for multiple environments with specialized network architectures
4. Various configurable parameters for tuning performance

The V-trace algorithm forms the foundation for training agents in complex environments while efficiently utilizing distributed computing resources.

---

# Page: Soft Actor-Critic (SAC)

# Soft Actor-Critic (SAC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/sac/learner.py](agents/sac/learner.py)
- [agents/sac/networks.py](agents/sac/networks.py)
- [agents/sac/networks_test.py](agents/sac/networks_test.py)
- [agents/vtrace/learner.py](agents/vtrace/learner.py)
- [common/parametric_distribution.py](common/parametric_distribution.py)
- [common/parametric_distribution_test.py](common/parametric_distribution_test.py)
- [tests/vtrace_test.py](tests/vtrace_test.py)

</details>



Soft Actor-Critic (SAC) is an off-policy reinforcement learning algorithm designed for continuous control tasks in the SEED RL framework. This page covers the implementation details of SAC, including its architecture, network design, and training process.

For information about other reinforcement learning algorithms in SEED RL, see [V-trace](#3.1) or [R2D2](#3.3).

## Algorithm Overview

SAC extends traditional actor-critic methods by incorporating entropy maximization, encouraging exploration while maximizing expected return. The algorithm optimizes a maximum entropy objective that balances reward maximization and policy entropy:

```
J(π) = E[∑ γᵗ(r(sₜ,aₜ) + αH(π(·|sₜ)))]
```

Where α is the temperature parameter controlling the importance of entropy.

```mermaid
flowchart TD
    subgraph "SAC Algorithm Components"
        Actor["Actor Network (Policy)"] --> ActionDist["Action Distribution"]
        ActionDist --> Action["Sampled Action a"]
        State["State s"] --> Actor
        State --> QFunctions["Q-Functions (Critics)"]
        Action --> QFunctions
        QFunctions --> QValues["Q-Values Q(s,a)"]
        State --> VFunction["V-Function (optional)"]
        VFunction --> VValue["State Value V(s)"]
        ActionDist --> Entropy["Entropy H(π)"]
        QValues --> Losses["Loss Computation"]
        VValue --> Losses
        Entropy --> Losses
        Losses --> Networks["Network Updates"]
        Networks --> Actor
        Networks --> QFunctions
        Networks --> VFunction
    end
```

Sources: [agents/sac/learner.py:15-26]()

## Implementation Architecture

The SAC implementation in SEED RL follows a distributed actor-learner architecture, where multiple actors collect experience data, and a central learner processes this data to update the policy.

```mermaid
flowchart TD
    subgraph "SEED RL SAC Implementation"
        LearnerLoop["learner_loop()"] --> Experience["Experience Collection"]
        LearnerLoop --> Training["Training Process"]
        
        subgraph "Experience Collection"
            Actors["Actors"] --> Envs["Environments"]
            Envs --> ObsRewards["Observations & Rewards"]
            ObsRewards --> Actors
            Actors --> Actions["Actions"]
            Actions --> Envs
            Actors --> UnrollStore["UnrollStore"]
            UnrollStore --> ReplayBuffer["Replay Buffer"]
        end
        
        subgraph "Training Process"
            ReplayBuffer --> BatchSampling["Batch Sampling"]
            BatchSampling --> LossComputation["compute_loss()"]
            LossComputation --> ActorLoss["Actor Loss"]
            LossComputation --> CriticLoss["Critic Losses"]
            LossComputation --> VLoss["V-Function Loss"]
            LossComputation --> EntropyAdjustment["Entropy Adjustment"]
            ActorLoss --> Optimization["Optimizer"]
            CriticLoss --> Optimization
            VLoss --> Optimization
            EntropyAdjustment --> Optimization
            Optimization --> TargetUpdate["Target Network Update"]
        end
    end
```

Sources: [agents/sac/learner.py:324-650]()

## Key Components

### Learner

The SAC learner is responsible for processing collected experiences and updating the agent's policy. The `learner_loop` function in `agents/sac/learner.py` coordinates the training process:

1. Initializes the agent and replay buffer
2. Sets up the gRPC server for actor communication
3. Creates a dataset for sampling from the replay buffer
4. Executes the training loop:
   - Sample batches of experience
   - Compute losses
   - Update networks
   - Update target networks periodically

Sources: [agents/sac/learner.py:324-387](), [agents/sac/learner.py:634-650]()

### Actor & Critic Networks

SAC uses an actor-critic architecture with the following components:

1. **Actor Network**: Outputs action distribution parameters
2. **Q-Networks**: Two critic networks estimating Q-values
3. **V-Network**: Estimates state values (optional depending on bootstrap_net config)

SEED RL provides two network architectures for SAC:

1. `ActorCriticMLP`: A simple feedforward network
2. `ActorCriticLSTM`: An LSTM-based network with feedforward branches

```mermaid
classDiagram
    class ActorCriticMLP {
        +_actor_mlp
        +_q_mlp[n_critics]
        +_v_mlp
        +get_Q()
        +get_V()
        +get_action_params()
        +get_action()
    }
    
    class ActorCriticLSTM {
        +_actor_net: LSTMwithFeedForwardBranch
        +_q_nets[n_critics]: LSTMwithFeedForwardBranch
        +_v_net: LSTMwithFeedForwardBranch
        +get_Q()
        +get_V()
        +get_action_params()
        +get_action()
    }
    
    class LSTMwithFeedForwardBranch {
        +_pre_mlp
        +_post_mlp
        +_ff_mlp
        +_core: StackedRNNCells
        +initial_state()
    }
```

Sources: [agents/sac/networks.py:32-141](), [agents/sac/networks.py:224-382]()

### Action Distribution

SAC uses parameterized distributions to generate actions, supporting various distribution types:

- `normal_tanh_distribution`: Normal distribution with tanh squashing (default for continuous spaces)
- `normal_clipped_distribution`: Normal distribution with clipped identity
- Other distributions for discrete spaces

The `ParametricDistribution` class provides methods for sampling, computing log probabilities, and entropy:

```python
def sample(self, parameters):
    return self._create_dist(parameters).sample()

def log_prob(self, parameters, actions):
    return self._create_dist(parameters).log_prob(actions)

def entropy(self, parameters):
    return self._create_dist(parameters).entropy()
```

Sources: [common/parametric_distribution.py:31-80](), [common/parametric_distribution.py:191-202]()

## Training Process

### Loss Computation

The `compute_loss` function in `agents/sac/learner.py` calculates the various components of the SAC loss:

1. **Actor Loss**: Based on the policy gradient or the reparameterization trick
2. **Q-Function Loss**: Mean squared error between current Q-values and target values
3. **V-Function Loss**: Mean squared error between V-values and expected Q-values under the policy
4. **Entropy Adjustment Loss**: For automatic adjustment of the entropy coefficient (when `target_entropy` is set)

```
actor_loss = -E[min(Q1(s,a), Q2(s,a)) - α * log π(a|s)]
q_loss = MSE(Q(s,a), r + γ * V(s'))  # when bootstrap_net='v'
q_loss = MSE(Q(s,a), r + γ * (min(Q1(s',a'), Q2(s',a')) + α * H(π(·|s'))))  # when bootstrap_net='q'
v_loss = MSE(V(s), E_a~π[min(Q1(s,a), Q2(s,a)) - α * log π(a|s)])
entropy_adjustment_loss = α * (H(π) - target_entropy)
```

Sources: [agents/sac/learner.py:110-221]()

### Replay Buffer

SAC uses an experience replay buffer to store and sample transitions. SEED RL supports two types of replay buffers:

1. **PrioritizedReplay**: Standard replay buffer with prioritized sampling
2. **HindsightExperienceReplay**: For goal-based environments, allowing learning from failed attempts by substituting achieved goals

```python
if FLAGS.her_window_length:
    replay_buffer = utils.HindsightExperienceReplay(
        FLAGS.replay_buffer_size,
        unroll_specs,
        compute_reward_fn=env.compute_reward,
        unroll_length=FLAGS.unroll_length,
        importance_sampling_exponent=0.,
        substitution_probability=FLAGS.her_substitution_probability)
else:
    replay_buffer = utils.PrioritizedReplay(FLAGS.replay_buffer_size,
                                        unroll_specs,
                                        importance_sampling_exponent=0.)
```

Sources: [agents/sac/learner.py:512-523]()

### Target Network Updates

SAC uses target networks for stable learning, updating them using a polyak averaging approach:

```python
@tf.function
def update_target_agent(polyak):
    """Synchronizes training and target agent variables."""
    variables = agent.variables
    target_variables = target_agent.variables
    for target_var, source_var in zip(target_variables, variables):
        target_var.assign(polyak * target_var + (1. - polyak) * source_var)
```

The update frequency is controlled by `update_target_every_n_step` flag (default=1).

Sources: [agents/sac/learner.py:402-413](), [agents/sac/learner.py:635-636]()

### Entropy Adjustment

SAC can automatically tune the entropy coefficient to maintain a target level of entropy:

```python
if FLAGS.target_entropy:
    entropy_adjustment_loss = agent.entropy_cost() * tf.stop_gradient(
        tf.reduce_mean(entropy) - FLAGS.target_entropy)
else:
    entropy_adjustment_loss = 0. * agent.entropy_cost()  # to avoid None in grad
```

The entropy coefficient is stored as a trainable variable and adjusted during training:

```python
if not hasattr(agent, 'entropy_cost'):
    mul = FLAGS.entropy_cost_adjustment_speed
    agent.entropy_cost_param = tf.Variable(
        tf.math.log(FLAGS.entropy_cost) / mul,
        # Without the constraint, the param gradient may get rounded to 0
        # for very small values.
        constraint=lambda v: tf.clip_by_value(v, -20 / mul, 20 / mul),
        trainable=True,
        dtype=tf.float32)
    agent.entropy_cost = lambda: tf.exp(mul * agent.entropy_cost_param)
```

Sources: [agents/sac/learner.py:192-196](), [agents/sac/learner.py:382-390]()

## Configuration Parameters

SEED RL provides many configuration options for SAC through command-line flags:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `entropy_cost` | 0.01 | Initial entropy regularization coefficient |
| `target_entropy` | None | Target entropy for automatic adjustment |
| `entropy_cost_adjustment_speed` | 1.0 | Speed of entropy coefficient adjustment |
| `discounting` | 0.99 | Discount factor for future rewards |
| `bootstrap_net` | 'v' | Network used for bootstrapping ('v' or 'q') |
| `polyak` | 0.9 | Coefficient for soft target network update (1=hard update) |
| `replay_buffer_size` | 1,000,000 | Size of the replay buffer |
| `batch_size` | 256 | Batch size for training |
| `replay_ratio` | 4 | Average number of times each observation is replayed |
| `her_window_length` | None | Window size for Hindsight Experience Replay |
| `her_substitution_probability` | 0.8 | Probability of substituting goals in HER |
| `max_abs_reward` | 0.0 | Maximum absolute reward (0=no clipping) |

Sources: [agents/sac/learner.py:47-102]()

## SAC Execution Flow

The following sequence diagram illustrates the execution flow in SEED RL's SAC implementation:

```mermaid
sequenceDiagram
    participant Actor
    participant Environment
    participant ReplayBuffer
    participant Learner
    participant Agent
    
    Actor->>Environment: Step(action)
    Environment->>Actor: observation, reward, done
    Actor->>ReplayBuffer: Store experience
    ReplayBuffer->>Learner: Sample batch
    Learner->>Agent: get_action_params()
    Agent->>Learner: action_params
    Learner->>Agent: get_Q()
    Agent->>Learner: q_values
    Learner->>Agent: get_V()
    Agent->>Learner: v_values
    Learner->>Learner: Compute actor_loss
    Learner->>Learner: Compute critic_loss
    Learner->>Learner: Compute v_loss
    Learner->>Learner: Compute entropy_adjustment_loss
    Learner->>Agent: Update parameters
    Learner->>Agent: Update target network
    Actor->>Agent: Get action for next step
    Agent->>Actor: next_action
```

Sources: [agents/sac/learner.py:437-462](), [agents/sac/learner.py:110-221]()

## Summary

The Soft Actor-Critic implementation in SEED RL provides a flexible, distributed framework for continuous control tasks. It incorporates modern features such as automatic entropy adjustment, dual critics for reduced overestimation bias, and support for Hindsight Experience Replay. The modular design allows for using either MLP or LSTM-based networks depending on the requirements of the environment.

Sources: [agents/sac/learner.py:15-26](), [agents/sac/networks.py:32-382]()

---

# Page: R2D2

# R2D2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/r2d2/learner.py](agents/r2d2/learner.py)
- [agents/r2d2/learner_test.py](agents/r2d2/learner_test.py)
- [atari/networks.py](atari/networks.py)
- [atari/networks_test.py](atari/networks_test.py)
- [football/observation_test.py](football/observation_test.py)

</details>



This document describes the Recurrent Replay Distributed DQN (R2D2) implementation in SEED RL. R2D2 is a distributed deep reinforcement learning algorithm that enhances the DQN algorithm with recurrent neural networks, prioritized experience replay, and several other improvements for more efficient learning on sequential decision-making tasks. This page focuses on the implementation details, core components, and theoretical underpinnings of the R2D2 algorithm. For information on how R2D2 is used with specific environments, see the environment integration pages: [Atari Integration](#5.1).

## 1. Overview

R2D2 extends the Deep Q-Network (DQN) algorithm by incorporating recurrent networks and a distributed architecture. It addresses the limitations of previous DQN variants by handling partially observable environments through recurrence and scaling effectively through distributed computing.

```mermaid
flowchart TB
    subgraph "R2D2 Architecture"
        direction TB
        subgraph Actor["Actor Process"]
            direction LR
            env["Environment"]
            agent_inference["Agent Inference"]
            env --> agent_inference
            agent_inference --> env
        end

        subgraph Learner["Learner Process"]
            direction TB
            unroll_store["UnrollStore"]
            replay_buffer["Prioritized Replay Buffer"]
            training_agent["Training Network"]
            target_agent["Target Network"]
            
            unroll_store --> replay_buffer
            replay_buffer --> training_agent
            training_agent -- "Periodic updates" --> target_agent
        end

        Actor -- "Experiences\n(gRPC)" --> unroll_store
        target_agent -- "Policy updates\n(gRPC)" --> agent_inference
    end
```

Sources: [agents/r2d2/learner.py:16-29](), [agents/r2d2/learner.py:481-498]()

The R2D2 algorithm includes the following key features:

- **Recurrent neural network architecture**: Uses LSTM cells to maintain state information over time
- **Double Q-learning**: Reduces overestimation bias in Q-value updates
- **Dueling network architecture**: Separate value and advantage streams
- **Prioritized replay buffer**: Focuses learning on important transitions
- **Value function re-scaling**: Improves numerical stability
- **Burn-in for recurrent state**: Properly initializes recurrent state during training
- **n-step Bellman targets**: Propagates rewards more efficiently

Sources: [agents/r2d2/learner.py:16-29]()

## 2. Network Architecture

R2D2 employs a dueling LSTM-based network architecture to process observations and predict Q-values.

```mermaid
flowchart TB
    subgraph "DuelingLSTMDQNNet"
        direction TB
        input["Input Observation"] --> preprocess["Preprocess/Stack Frames"]
        preprocess --> cnn["CNN Torso\n(3 Convolutional Layers + Flatten)"]
        cnn --> concat["Concatenate\n(CNN Output + Reward + One-hot Action)"]
        concat --> lstm["LSTM Cell\n(512 units)"]
        
        lstm --> value["Value Stream\n(Dense 512 → Dense 1)"]
        lstm --> advantage["Advantage Stream\n(Dense 512 → Dense num_actions)"]
        
        value --> combine["Q(s,a) = V(s) + A(s,a) - mean(A(s))"]
        advantage --> combine
        
        combine --> qvalues["Q-Values"]
        qvalues --> action["Action\n(argmax Q-Values)"]
    end
```

Sources: [atari/networks.py:221-228](), [atari/networks.py:233-252]()

### 2.1 Core Network Components

The network architecture consists of several key components:

1. **Convolutional Backbone**:
   - Three convolutional layers process input observations
   - Conv2D with 32 filters (8x8, stride 4)
   - Conv2D with 64 filters (4x4, stride 2)
   - Conv2D with 64 filters (3x3, stride 1)
   - Flattening and a Dense layer with 512 units

2. **Recurrent Core**:
   - LSTM cell with 512 units
   - Maintains state information across time steps

3. **Dueling Architecture**:
   - Value stream: Dense layer with 512 units followed by single output
   - Advantage stream: Dense layer with 512 units followed by outputs for each action
   - Combined using Q(s,a) = V(s) + A(s,a) - mean(A(s))

Sources: [atari/networks.py:233-252](), [atari/networks.py:273-285]()

### 2.2 Frame Stacking

R2D2 supports frame stacking to provide temporal context, even without recurrence:

- Stacks up to 4 consecutive frames as input to the network
- Implements efficient bit-packing for frame storage
- Handles episode boundaries by zeroing out frames that cross episodes

Sources: [atari/networks.py:57-173]()

## 3. Training Process

The R2D2 training process follows the distributed actor-learner architecture with several R2D2-specific enhancements.

```mermaid
sequenceDiagram
    participant Actor
    participant UnrollStore
    participant ReplayBuffer
    participant TrainingAgent
    participant TargetAgent
    
    Actor->>UnrollStore: Collect experiences with recurrent state
    UnrollStore->>ReplayBuffer: Store completed unrolls with priorities
    loop Training Loop
        ReplayBuffer->>TrainingAgent: Sample batch with importance weights
        TrainingAgent->>TrainingAgent: Burn-in recurrent state
        TrainingAgent->>TrainingAgent: Compute n-step returns
        TrainingAgent->>TrainingAgent: Apply double Q-learning
        TrainingAgent->>TrainingAgent: Compute loss and update weights
        TrainingAgent->>ReplayBuffer: Update transition priorities
        TrainingAgent-->>TargetAgent: Periodically sync weights
    end
```

Sources: [agents/r2d2/learner.py:333-385](), [agents/r2d2/learner.py:584-613](), [agents/r2d2/learner.py:856-858]()

### 3.1 Experience Collection

Experience collection in R2D2 is handled through the following process:

1. Actors interact with environments and collect observations
2. The inference function processes observations through the network
3. Experiences are stored in UnrollStore with recurrent states
4. Complete unrolls are added to a prioritized replay buffer

Sources: [agents/r2d2/learner.py:709-834]()

### 3.2 Epsilon-Greedy Exploration

R2D2 implements a sophisticated epsilon-greedy exploration strategy:

- Different epsilon values for different environments
- Training environments use a range of epsilon values (from 0.4 to 0.4^8)
- Evaluation environments use a fixed small epsilon (default: 0.001)
- This diversity in exploration helps with better policy learning

Sources: [agents/r2d2/learner.py:129-177]()

### 3.3 Value Function Rescaling

To improve numerical stability and learning, R2D2 implements value function rescaling:

- Applies a non-linear transform to Q-values: sign(x) * (sqrt(|x| + 1) - 1) + εx
- Inverse transform ensures correct Bellman updates
- Reduces the scale of large Q-values while preserving their relative ordering

Sources: [agents/r2d2/learner.py:180-191](), [agents/r2d2/learner_test.py:114-140]()

### 3.4 n-Step Bellman Targets

R2D2 uses n-step returns to accelerate learning:

```mermaid
flowchart LR
    subgraph "n-Step Bellman Target Calculation"
        direction LR
        r1["r₁"] --> plus1["+"]
        gamma1["γ"] --> times1["×"]
        q2["Q(s₂,a₂*)"] --> times1
        times1 --> plus1
        plus1 --> target1["1-step target"]
        
        r1 --> plus2["+"]
        gamma1 --> times2["×"]
        r2["r₂"] --> times2
        times2 --> plus2
        gamma2["γ²"] --> times3["×"]
        q3["Q(s₃,a₃*)"] --> times3
        times3 --> plus2
        plus2 --> target2["2-step target"]
        
        dot["..."]
        
        r1 --> plusn["+"]
        gamma1 --> timesn1["×"]
        r2 --> timesn1
        timesn1 --> plusn
        dot --> plusn
        gamman["γⁿ"] --> timesn["×"]
        qn1["Q(sₙ₊₁,aₙ₊₁*)"] --> timesn
        timesn --> plusn
        plusn --> targetn["n-step target"]
    end
```

The algorithm computes n-step targets by:
1. Accumulating discounted rewards over n steps
2. Adding the discounted estimated value of the n-th next state
3. Handling episode terminations by zeroing out future rewards
4. Using shorter step returns for transitions near sequence ends

Sources: [agents/r2d2/learner.py:195-255](), [agents/r2d2/learner_test.py:142-198]()

### 3.5 Double Q-Learning

R2D2 uses double Q-learning to reduce overestimation bias:

1. The training network selects the best action for the next state
2. The target network evaluates the value of that action
3. This separation prevents the positive bias that comes from using the same network for both selection and evaluation

Sources: [agents/r2d2/learner.py:296-305]()

### 3.6 Priority Computation

R2D2 uses a combination of maximum and mean TD errors to compute priorities:

- Priority = η * max(|TD errors|) + (1-η) * mean(|TD errors|)
- Default η value is 0.9
- This balances focusing on the largest errors with considering the overall sequence error

Sources: [agents/r2d2/learner.py:323-325]()

## 4. Implementation Details

### 4.1 Key Configuration Parameters

R2D2 has several important hyperparameters that affect its performance:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `batch_size` | 64 | Batch size for training |
| `replay_ratio` | 1.5 | Average number of times each observation is replayed |
| `unroll_length` | 100 | Length of sequences for training |
| `burn_in` | 40 | Length of RNN burn-in prefix |
| `n_steps` | 5 | Number of steps for n-step returns |
| `priority_exponent` | 0.9 | Priority exponent for sampling |
| `importance_sampling_exponent` | 0.6 | Exponent for importance sampling correction |
| `update_target_every_n_step` | 2500 | Frequency of target network updates |
| `clip_norm` | 40 | Gradient norm clipping value |
| `discounting` | 0.997 | Reward discount factor |
| `eval_epsilon` | 0.001 | Epsilon for evaluation environments |

Sources: [agents/r2d2/learner.py:43-91]()

### 4.2 Burn-in and Recurrent State Management

A key feature of R2D2 is its handling of recurrent state:

1. The first part of each sequence (burn-in) is used to initialize the recurrent state
2. Loss is only computed on the remainder of the sequence after burn-in
3. This ensures that the LSTM state is properly initialized before making predictions
4. Recurrent states are reset at episode boundaries

Sources: [agents/r2d2/learner.py:362-375](), [agents/r2d2/learner.py:71-76]()

### 4.3 Learning Loop Structure

The main learning loop follows this structure:

1. Initialize network and target network
2. Fill replay buffer with initial experiences
3. Loop until reaching the specified frame count:
   - Sample batches from replay buffer
   - Compute loss using n-step returns and double Q-learning
   - Update network weights
   - Update priorities in replay buffer
   - Periodically synchronize target network

Sources: [agents/r2d2/learner.py:840-895]()

## 5. Integration with SEED RL

R2D2 integrates with the SEED RL framework through the following mechanisms:

```mermaid
flowchart TB
    subgraph "SEED RL with R2D2"
        direction TB
        env_wrapper["BatchedEnvironment"]
        grpc_client["gRPC Client"]
        grpc_server["gRPC Server"]
        unroll_store["UnrollStore"]
        replay["PrioritizedReplay"]
        r2d2["R2D2 Learner"]
        dueling_net["DuelingLSTMDQNNet"]
        
        env_wrapper --> grpc_client
        grpc_client --> grpc_server
        grpc_server --> unroll_store
        unroll_store --> replay
        replay --> r2d2
        r2d2 --> dueling_net
        dueling_net -- "Policy Updates" --> grpc_server
        grpc_server -- "Actions" --> grpc_client
        grpc_client -- "Actions" --> env_wrapper
    end
```

Sources: [agents/r2d2/learner.py:656-701](), [agents/r2d2/learner.py:836-839]()

### 5.1 Actor-Learner Communication

- Actors and learners communicate via gRPC
- Actors send environment observations to learners
- Learners return actions to actors
- Experiences are collected in UnrollStore and then added to the replay buffer
- Complete episodes are tracked for logging and evaluation

Sources: [agents/r2d2/learner.py:709-834]()

### 5.2 Data Flow

1. Environment outputs (observations, rewards, done flags) are sent from actors to learners
2. The learner applies the network to obtain actions
3. Actions are returned to actors and applied to environments
4. Experiences are stored in the replay buffer
5. The learner samples batches for training
6. Updated network parameters affect future inference

Sources: [agents/r2d2/learner.py:387-469]()

## 6. Performance Considerations

- R2D2 is designed for distributed training across multiple devices
- The algorithm supports both CPU and TPU training
- Frame stacking is optimized with bit-packing for efficient memory usage
- Prioritized replay balances between focusing on important transitions and maintaining diversity

Sources: [agents/r2d2/learner.py:526-563](), [atari/networks.py:88-93]()

## 7. Example Usage

R2D2 is particularly well-suited for partially observable environments like Atari games, where temporal information is important. The implementation in SEED RL allows for efficient training on large-scale environments with recurrent networks and distributed computation.

For specific details on how to deploy R2D2 for training, refer to the [Local Training](#6.1) and [Cloud Training](#6.2) pages.

---

# Page: Neural Network Architectures

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/sac/networks.py](agents/sac/networks.py)
- [agents/vtrace/networks.py](agents/vtrace/networks.py)
- [dmlab/networks.py](dmlab/networks.py)
- [football/networks.py](football/networks.py)

</details>



This document provides a technical overview of the neural network architectures implemented in the SEED RL (Scalable, Efficient, and Effective Deep Reinforcement Learning) framework. These architectures serve as the function approximators that underpin the various reinforcement learning algorithms used throughout the system. 

For information about how these architectures are integrated with specific RL algorithms, see [Reinforcement Learning Algorithms](#3).

## Architecture Overview

SEED RL implements several neural network architectures designed for different environments and tasks:

```mermaid
flowchart TD
    subgraph "Neural Network Architectures"
        direction LR
        MLPandLSTM["MLPandLSTM\n(agents/vtrace)"] 
        GFootball["GFootball\n(football)"]
        ImpalaDeep["ImpalaDeep\n(dmlab)"]
        ActorCriticMLP["ActorCriticMLP\n(agents/sac)"]
        ActorCriticLSTM["ActorCriticLSTM\n(agents/sac)"]
    end
    
    subgraph "Components"
        direction TB
        Stack["Stack Module"] --> ResBlocks["Residual Blocks"]
        LSTM["LSTM Cells"]
        MLP["MLP Layers"]
        LSTMwithFF["LSTMwithFeedForwardBranch"]
    end
    
    Stack --> GFootball
    Stack --> ImpalaDeep
    LSTM --> MLPandLSTM
    LSTM --> ImpalaDeep
    LSTM --> LSTMwithFF
    MLP --> MLPandLSTM
    MLP --> ActorCriticMLP
    MLP --> LSTMwithFF
    LSTMwithFF --> ActorCriticLSTM
```

Sources: [agents/vtrace/networks.py](), [football/networks.py](), [dmlab/networks.py](), [agents/sac/networks.py]()

## Core Architectures

### MLPandLSTM Architecture

The MLPandLSTM architecture is a general-purpose neural network that combines multilayer perceptrons (MLPs) with Long Short-Term Memory (LSTM) cells. This architecture is primarily used with the V-trace algorithm.

```mermaid
flowchart TD
    subgraph "MLPandLSTM Architecture"
        Input["Environment Outputs"] --> MLP["MLP Layers\n(self._mlp)"]
        MLP --> LSTM["Stacked LSTM Cells\n(self._core)"]
        LSTM --> Head["Network Head\n(self._head)"]
        Head --> PolicyLogits["Policy Logits\n(self._policy_logits)"]
        Head --> Baseline["Baseline Value\n(self._baseline)"]
        PolicyLogits --> Action["Action Sample\n(parametric_action_distribution.sample)"]
    end
```

**Key Components:**
- **MLP**: Processes raw observations
- **Stacked LSTM**: Handles temporal dependencies
- **Policy and Value Heads**: Generate action distributions and state value estimates

The class accepts configurable MLP and LSTM layer sizes, making it adaptable to different environments.

Sources: [agents/vtrace/networks.py:25-121]()

### GFootball Architecture

The GFootball architecture is a deep residual network specifically designed for the Google Research Football environment.

```mermaid
flowchart TD
    subgraph "GFootball Architecture"
        Input["Frame"] --> Unpackbits["Unpackbits\n(observation.unpackbits)"]
        Unpackbits --> Normalize["Normalize (÷ 255)"]
        Normalize --> Stack1["Stack 1\n(16 channels, 2 blocks)"]
        Stack1 --> Stack2["Stack 2\n(32 channels, 2 blocks)"]
        Stack2 --> Stack3["Stack 3\n(32 channels, 2 blocks)"]
        Stack3 --> Stack4["Stack 4\n(32 channels, 2 blocks)"]
        Stack4 --> ReLU["ReLU Activation"]
        ReLU --> Flatten["Flatten"]
        Flatten --> Dense["Dense Layer\n(256 units)"]
        Dense --> Head["Network Head"]
        Head --> PolicyLogits["Policy Logits\n(self._policy_logits)"]
        Head --> Baseline["Baseline Value\n(self._baseline)"]
        PolicyLogits --> Action["Action Sample"]
    end
```

**Key Features:**
- Four residual stacks with increasing channel counts
- Special observation unpacking for football state representation
- No recurrent state (purely convolutional/residual architecture)

Sources: [football/networks.py:68-150]()

### ImpalaDeep Architecture

The ImpalaDeep architecture is based on the deep residual network described in the IMPALA paper, designed for DeepMind Lab environments.

```mermaid
flowchart TD
    subgraph "ImpalaDeep Architecture"
        Input["Frame"] --> Normalize["Normalize (÷ 255)"]
        Normalize --> Stack1["Stack 1\n(16 channels, 2 blocks)"]
        Stack1 --> Stack2["Stack 2\n(32 channels, 2 blocks)"]
        Stack2 --> Stack3["Stack 3\n(32 channels, 2 blocks)"]
        Stack3 --> ReLU["ReLU Activation"]
        ReLU --> Flatten["Flatten"]
        Flatten --> Dense["Dense Layer\n(256 units)"]
        Dense --> ReLU2["ReLU Activation"]
        RewardClip["Clipped Reward\n(-1 to 1)"] --> Concat["Concatenate"]
        OneHotAction["One-Hot Previous Action"] --> Concat
        ReLU2 --> Concat
        Concat --> LSTM["LSTM Core\n(256 units)"]
        LSTM --> Head["Network Head"]
        Head --> PolicyLogits["Policy Logits"]
        Head --> Baseline["Baseline Value"]
        PolicyLogits --> Action["Action Sample"]
    end
```

**Notable Features:**
- Three residual stacks for visual processing
- Incorporation of reward clipping and one-hot encoded previous actions
- LSTM core with 256 units for temporal processing

Sources: [dmlab/networks.py:63-171]()

### Actor-Critic Architectures for SAC

The Soft Actor-Critic (SAC) algorithm uses two specialized architectures for continuous control tasks:

#### ActorCriticMLP

A pure feed-forward architecture for environments without temporal dependencies:

```mermaid
flowchart TD
    subgraph "ActorCriticMLP Architecture"
        Input["Observation"] --> ConcatObs["Concatenate Observation Fields\n(self._concat_obs)"]
        ConcatObs --> ActorMLP["Actor MLP\n(self._actor_mlp)"]
        ConcatObs --> VMLP["Value MLP\n(self._v_mlp)"]
        
        Action["Action"] --> ConcatActionObs["Concat Action & Observation"]
        ConcatObs --> ConcatActionObs
        ConcatActionObs --> QMLPs["Q-value MLPs\n(self._q_mlp)"]
        
        ActorMLP --> ActionParams["Action Parameters"]
        ActionParams --> ActionDist["Action Distribution"]
        ActionDist --> SampleAction["Sampled Action"]
        
        VMLP --> StateValue["State Value"]
        QMLPs --> QValues["Q-Values"]
    end
```

Sources: [agents/sac/networks.py:32-141]()

#### ActorCriticLSTM

A recurrent architecture for environments with temporal dependencies:

```mermaid
flowchart TD
    subgraph "ActorCriticLSTM Architecture"
        Input["Observation"] --> ConcatObs["Concatenate Observation Fields"]
        PrevAction["Previous Action"] --> RecurrentInput["Recurrent Input"]
        ConcatObs --> RecurrentInput
        
        RecurrentInput --> ActorNet["Actor Network\n(LSTMwithFeedForwardBranch)"]
        ConcatObs --> ActorNet
        
        RecurrentInput --> VNet["Value Network\n(LSTMwithFeedForwardBranch)"]
        ConcatObs --> VNet
        
        RecurrentInput --> QNets["Q Networks\n(LSTMwithFeedForwardBranch)"]
        Action["Action"] --> QInput["Q Input"]
        ConcatObs --> QInput
        QInput --> QNets
        
        ActorNet --> ActionParams["Action Parameters"]
        ActionParams --> SampleAction["Sampled Action"]
        
        VNet --> StateValue["State Value"]
        QNets --> QValues["Q-Values"]
    end
```

Sources: [agents/sac/networks.py:224-382]()

## Network Components

### Stack Module

The Stack module is a key building block used in both the ImpalaDeep and GFootball architectures. It implements convolutional processing with residual connections.

```mermaid
flowchart LR
    subgraph "Stack Module"
        Input["Input"] --> Conv["Conv2D\n(3x3, stride=1)"]
        Conv --> MaxPool["MaxPool2D\n(3x3, stride=2)"]
        MaxPool --> ResBlocks["Residual Blocks"]
        ResBlocks --> Output["Output"]
    end
    
    subgraph "Residual Block"
        BlockInput["Block Input"] --> ReLU1["ReLU"]
        ReLU1 --> ResConv0["Conv2D\n(3x3, stride=1)"]
        ResConv0 --> ReLU2["ReLU"]
        ReLU2 --> ResConv1["Conv2D\n(3x3, stride=1)"]
        ResConv1 --> Add["Add"]
        BlockInput --> Add
        Add --> BlockOutput["Block Output"]
    end
```

The Stack module provides downscaling through convolution and max pooling, followed by residual blocks that maintain spatial dimensions while processing features.

Sources: 
- [dmlab/networks.py:26-60]()
- [football/networks.py:27-65]()

### LSTMwithFeedForwardBranch

Used in the SAC architecture, this component processes input through parallel recurrent and feed-forward paths:

```mermaid
flowchart LR
    subgraph "LSTMwithFeedForwardBranch"
        FFInput["Feed-Forward Input"] --> FFMLP["FF MLP\n(self._ff_mlp)"]
        RecInput["Recurrent Input"] --> PreMLP["Pre LSTM MLP\n(self._pre_mlp)"]
        PreMLP --> LSTM["Stacked LSTM\n(self._core)"]
        LSTM --> LSTMOut["LSTM Output"]
        FFMLP --> FFOut["FF Output"]
        FFOut --> Concat["Concatenate"]
        LSTMOut --> Concat
        Concat --> PostMLP["Post MLP\n(self._post_mlp)"]
        PostMLP --> Output["Output"]
    end
```

This architecture enables both temporal processing through the LSTM path and direct feature processing through the feed-forward path.

Sources: [agents/sac/networks.py:143-221]()

## Network Outputs and Interfaces

All neural network architectures in SEED RL implement a consistent interface:

| Method | Purpose |
|--------|---------|
| `initial_state(batch_size)` | Returns the initial state for recurrent networks |
| `__call__(prev_actions, env_outputs, core_state, unroll, is_training)` | Main forward pass method |
| `get_action(...)` | Function-decorated version of `__call__` |
| `_unroll(prev_actions, env_outputs, core_state)` | Processes sequences of inputs (when unroll=True) |

For V-trace networks, outputs are returned as an `AgentOutput` namedtuple:

```python
AgentOutput = collections.namedtuple('AgentOutput',
                                     'action policy_logits baseline')
```

For SAC networks, separate methods provide access to different network outputs:
- `get_action_params`: Returns action distribution parameters
- `get_Q`: Returns state-action values (Q-values)
- `get_V`: Returns state values (V-values)

## Integration with RL Algorithms

| Architecture | Primary Algorithm | Environment Types |
|--------------|-------------------|-------------------|
| MLPandLSTM | V-trace | General-purpose |
| ImpalaDeep | V-trace | DeepMind Lab |
| GFootball | V-trace | Google Research Football |
| ActorCriticMLP | SAC | Continuous control without temporal dependencies |
| ActorCriticLSTM | SAC | Continuous control with temporal dependencies |

## Environment-Specific Features

### DeepMind Lab (ImpalaDeep)
- Frame normalization (dividing by 255)
- Three residual stacks for visual processing
- Incorporation of clipped rewards and one-hot encoded previous actions

### Google Research Football (GFootball)
- Specialized observation unpacking using `observation.unpackbits`
- Four deeper residual stacks for complex visual processing
- Direct mapping to action distribution without recurrence

### Continuous Control Environments (SAC networks)
- Support for both MLP and LSTM-based processing
- Multiple critic networks for ensemble Q-learning
- Special handling for goal-based environments (`gym.GoalEnv`)
- Separate networks for actor, critics, and value function

Sources: [agents/sac/networks.py](), [dmlab/networks.py](), [football/networks.py]()

## Implementation Details

For each architecture, the SEED RL framework implements:

1. Efficient state handling for recurrent networks
2. Episode boundary detection to reset recurrent states
3. Proper shape handling for batched operations
4. TensorFlow function decoration for performance
5. Consistent interfaces for integration with RL algorithms

The network implementations also manage batch and time dimensions appropriately for both single-step inference and unrolled sequence processing.

Sources: [agents/vtrace/networks.py](), [agents/sac/networks.py](), [dmlab/networks.py](), [football/networks.py]()

---

# Page: MLPandLSTM Architecture

# MLPandLSTM Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/sac/networks_test.py](agents/sac/networks_test.py)
- [agents/vtrace/networks.py](agents/vtrace/networks.py)
- [common/parametric_distribution.py](common/parametric_distribution.py)
- [common/parametric_distribution_test.py](common/parametric_distribution_test.py)
- [football/networks.py](football/networks.py)
- [tests/vtrace_test.py](tests/vtrace_test.py)

</details>



## Purpose and Overview

This document describes the MLPandLSTM architecture used in SEED RL, which combines Multi-Layer Perceptron (MLP) and Long Short-Term Memory (LSTM) neural network components. It serves as the general-purpose network architecture for agents, particularly those using the V-trace algorithm. For information about environment-specific network architectures, see [Environment-Specific Networks](#4.2).

## Architecture Definition

```mermaid
flowchart TD
    subgraph "MLPandLSTM Architecture"
        Input["Environment Observations"] --> MLP["_mlp\nSequential MLP Layers"]
        MLP --> LSTM["_core\nStackedRNNCells"]
        LSTM --> CoreOutput["Core Output"]
        CoreOutput --> PolicyLogits["_policy_logits\nDense Layer"]
        CoreOutput --> Baseline["_baseline\nDense Layer"]
        PolicyLogits --> ParamDist["_parametric_action_distribution.sample()"]
        ParamDist --> Action["Action"]
    end
```

Sources: [agents/vtrace/networks.py:25-49]()

## Component Implementation

The `MLPandLSTM` class is defined in `agents/vtrace/networks.py` and inherits from `tf.Module`. Its core components include:

### 1. `AgentOutput` Structure
```python
AgentOutput = collections.namedtuple('AgentOutput', 'action policy_logits baseline')
```

This namedtuple defines the structure of the network's output, containing:
- `action`: The sampled action to take in the environment
- `policy_logits`: Parameters for the action distribution
- `baseline`: Value function estimate (scalar)

Sources: [agents/vtrace/networks.py:21-22]()

### 2. Neural Network Components

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| MLP Module | `tf.keras.Sequential` with Dense+ReLU layers | Processes raw observations into features |
| LSTM Module | `tf.keras.layers.StackedRNNCells` with multiple LSTM cells | Maintains temporal state information |
| Policy Head | `tf.keras.layers.Dense` | Outputs action distribution parameters |
| Value Head | `tf.keras.layers.Dense` | Outputs state value estimate |

The network is initialized with configuration parameters defining:
- `parametric_action_distribution`: Object specifying the action distribution type
- `mlp_sizes`: List of integers defining MLP hidden layer dimensions
- `lstm_sizes`: List of integers defining LSTM layer dimensions

Sources: [agents/vtrace/networks.py:28-49]()

## Network Operation and Data Flow

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant MLPandLSTM as "MLPandLSTM Agent"
    participant MLP as "_mlp (Sequential)"
    participant LSTM as "_core (StackedRNNCells)"
    participant Head as "_head (Policy & Value)"
    participant Dist as "Parametric Distribution"
    
    Env->>MLPandLSTM: env_outputs (observation, reward, done)
    MLPandLSTM->>MLP: observation
    Note over MLP: Process through Dense layers with ReLU
    MLP->>MLPandLSTM: processed features
    
    Note over MLPandLSTM: Reset state if episode done
    
    MLPandLSTM->>LSTM: features + core_state
    LSTM->>MLPandLSTM: new core_state, core_output
    MLPandLSTM->>Head: core_output
    Head->>MLPandLSTM: policy_logits, baseline
    MLPandLSTM->>Dist: policy_logits
    Dist->>MLPandLSTM: sampled action
    MLPandLSTM->>Env: action
```

Sources: [agents/vtrace/networks.py:73-101](), [agents/vtrace/networks.py:103-121]()

## Implementation Details

### State Management

The LSTM component maintains state across time steps, which is crucial for environments requiring memory. Key methods for state handling include:

1. **State Initialization**:
```python
def initial_state(self, batch_size):
  return self._core.get_initial_state(batch_size=batch_size, dtype=tf.float32)
```

2. **State Reset Logic** (simplified from the `_unroll` method):
```python
# Reset core state when episode is done
core_state = tf.nest.map_structure(
    lambda x, y, d=d: tf.where(tf.reshape(d, [d.shape[0]] + [1] * (x.shape.rank - 1)), x, y),
    initial_core_state,
    core_state)
```

Sources: [agents/vtrace/networks.py:51-53](), [agents/vtrace/networks.py:112-116]()

### Forward Pass and Inference

The network's forward pass occurs in three main functions:

1. `__call__`: Entry point that handles both single and multi-step inputs
2. `_unroll`: Processes sequences of observations through MLP and LSTM
3. `_head`: Generates policy logits and baseline from LSTM outputs

The tensorflow-decorated function `get_action` provides an inference interface:

```python
@tf.function
def get_action(self, *args, **kwargs):
  return self.__call__(*args, **kwargs)
```

Sources: [agents/vtrace/networks.py:69-72](), [agents/vtrace/networks.py:73-101]()

## Integration with Parametric Distributions

```mermaid
flowchart LR
    subgraph "MLPandLSTM"
        PolicyLogits["_policy_logits Output"] --> PolicyOutput["policy_logits"]
    end
    
    subgraph "ParametricDistribution"
        PolicyOutput --> DistributionCreation["create_dist(parameters)"]
        DistributionCreation --> SampleAction["sample()"]
    end
    
    SampleAction --> Action["Agent Action"]
```

The MLPandLSTM architecture interfaces with the parametric distribution system defined in `common/parametric_distribution.py`, which supports:

1. **Discrete Action Spaces**:
   - `categorical_distribution`: For environments with discrete actions

2. **Continuous Action Spaces**:
   - `normal_tanh_distribution`: For continuous control with tanh-squashed outputs
   - `normal_clipped_distribution`: For continuous control with clipped outputs

3. **Multi-Discrete and Mixed Action Spaces**:
   - `multi_categorical_distribution`: For multi-dimensional discrete actions
   - `joint_distribution`: For hybrid action spaces

Sources: [common/parametric_distribution.py:83-97](), [common/parametric_distribution.py:191-202](), [common/parametric_distribution.py:252-275]()

## Usage in SEED RL

The MLPandLSTM architecture is primarily used in the V-trace agent implementation. It provides:

1. Feature extraction from environment observations (MLP component)
2. Memory for temporal dependencies (LSTM component)
3. Policy and value function outputs (dual-headed architecture)
4. Support for various action spaces through the parametric distribution system

This architecture serves as a general-purpose network that can be configured with different MLP and LSTM layer sizes to adapt to different environment complexities.

Sources: [agents/vtrace/networks.py:25-121]()

---

# Page: Environment-Specific Networks

# Environment-Specific Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/sac/networks.py](agents/sac/networks.py)
- [agents/vtrace/networks.py](agents/vtrace/networks.py)
- [dmlab/networks.py](dmlab/networks.py)
- [football/networks.py](football/networks.py)

</details>



This page documents the specialized neural network architectures designed for specific environments in SEED RL. While SEED RL provides a general-purpose architecture (see [MLPandLSTM Architecture](#4.1)), certain environments benefit from custom network architectures tailored to their unique observation spaces and learning challenges.

## Overview

SEED RL implements environment-specific network architectures that follow a common pattern but with customizations for each environment. These networks process environment observations, maintain internal state when needed, and output policy logits and value estimates.

```mermaid
flowchart TD
    subgraph "Network Architecture Pattern"
        Observation["Environment Observation"]
        Torso["_torso() - Environment-specific\nprocessing layers"]
        Core["Core (LSTM/RNN) - Optional"]
        Head["_head() - Policy and value outputs"]
        
        Observation --> Torso
        Torso --> Core
        Core --> Head
        Head --> Output["AgentOutput\n(action, policy_logits, baseline)"]
    end
```

Sources: [agents/vtrace/networks.py:15-121](), [football/networks.py:15-150](), [dmlab/networks.py:15-171]()

Each environment-specific network follows this pattern but differs in how observations are processed and the specific architecture used for the torso.

## Common Interface

All environment-specific networks in SEED RL adhere to a common interface to ensure compatibility with the actor-learner architecture:

```mermaid
classDiagram
    class EnvironmentSpecificNetwork {
        +initial_state(batch_size)
        +__call__(prev_actions, env_outputs, core_state, unroll, is_training)
        +get_action(prev_actions, env_outputs, core_state)
        -_torso(prev_action, env_output)
        -_head(core_output)
        -_unroll(prev_actions, env_outputs, core_state)
    }
    
    EnvironmentSpecificNetwork <|-- GFootball
    EnvironmentSpecificNetwork <|-- ImpalaDeep
    
    class AgentOutput {
        +action
        +policy_logits
        +baseline
    }
    
    EnvironmentSpecificNetwork --> AgentOutput : returns
```

Sources: [agents/vtrace/networks.py:21-22](), [football/networks.py:23-24](), [dmlab/networks.py:22-23]()

## Google Research Football Network: GFootball

The `GFootball` network is specifically designed for the Google Research Football environment, which provides rich visual observations of football (soccer) gameplay.

### Architecture

```mermaid
flowchart TD
    subgraph "GFootball Network"
        Input["Football Observation"]
        Unpack["Unpack bits (binary features)"]
        Normalize["Normalize (divide by 255)"]
        
        Stack1["Stack 1: 16 channels, 2 blocks"]
        Stack2["Stack 2: 32 channels, 2 blocks"]
        Stack3["Stack 3: 32 channels, 2 blocks"]
        Stack4["Stack 4: 32 channels, 2 blocks"]
        
        Flatten["Flatten spatial dimensions"]
        Linear["Dense layer (256 units)"]
        ReLU["ReLU activation"]
        
        PolicyLogits["Policy logits dense layer"]
        Baseline["Baseline dense layer"]
        
        Input --> Unpack
        Unpack --> Normalize
        Normalize --> Stack1
        Stack1 --> Stack2
        Stack2 --> Stack3
        Stack3 --> Stack4
        Stack4 --> Flatten
        Flatten --> Linear
        Linear --> ReLU
        ReLU --> PolicyLogits
        ReLU --> Baseline
    end
    
    subgraph "Stack Module"
        StackInput["Input"]
        Conv["Conv2D (3x3, stride 1)"]
        MaxPool["MaxPool2D (3x3, stride 2)"]
        
        Res1In["Block input"]
        Res1ReLU1["ReLU"]
        Res1Conv1["Conv2D (3x3, stride 1)"]
        Res1ReLU2["ReLU"]
        Res1Conv2["Conv2D (3x3, stride 1)"]
        Res1Add["Add (residual connection)"]
        
        Res2In["Block input"]
        Res2ReLU1["ReLU"]
        Res2Conv1["Conv2D (3x3, stride 1)"]
        Res2ReLU2["ReLU"]
        Res2Conv2["Conv2D (3x3, stride 1)"]
        Res2Add["Add (residual connection)"]
        
        StackInput --> Conv
        Conv --> MaxPool
        
        MaxPool --> Res1In
        Res1In --> Res1ReLU1
        Res1ReLU1 --> Res1Conv1
        Res1Conv1 --> Res1ReLU2
        Res1ReLU2 --> Res1Conv2
        Res1Conv2 --> Res1Add
        Res1In --> Res1Add
        
        Res1Add --> Res2In
        Res2In --> Res2ReLU1
        Res2ReLU1 --> Res2Conv1
        Res2Conv1 --> Res2ReLU2
        Res2ReLU2 --> Res2Conv2
        Res2Conv2 --> Res2Add
        Res2In --> Res2Add
    end
```

Sources: [football/networks.py:27-65](), [football/networks.py:68-150]()

Key components:

1. **Input Processing**:
   - Unpacks bits from binary features
   - Normalizes pixel values by dividing by 255

2. **Convolutional Stack**:
   - Uses 4 stacks of residual blocks (compared to 3 in other environments)
   - Stack channel sizes: 16, 32, 32, 32
   - Each stack has 2 residual blocks

3. **Processing Pipeline**:
   - Takes observation frames
   - Passes through convolutional stacks
   - Flattens and passes through dense layer with 256 units
   - Outputs policy logits and baseline (value function)

4. **Implementation Details**:
   - Uses `lecun_normal` weight initialization for all layers
   - Does not maintain recurrent state (no LSTM/RNN)

## DeepMind Lab Network: ImpalaDeep

The `ImpalaDeep` network is designed for DeepMind Lab environments, based on the architecture described in the IMPALA paper.

### Architecture

```mermaid
flowchart TD
    subgraph "ImpalaDeep Network"
        Input["DMLab Observation"]
        Normalize["Normalize (divide by 255)"]
        
        Stack1["Stack 1: 16 channels, 2 blocks"]
        Stack2["Stack 2: 32 channels, 2 blocks"]
        Stack3["Stack 3: 32 channels, 2 blocks"]
        
        Flatten["Flatten spatial dimensions"]
        Linear["Dense layer (256 units)"]
        ReLU["ReLU activation"]
        
        Concat["Concatenate with reward & prev action"]
        LSTM["LSTM Cell (256 units)"]
        
        PolicyLogits["Policy logits dense layer"]
        Baseline["Baseline dense layer"]
        
        Input --> Normalize
        Normalize --> Stack1
        Stack1 --> Stack2
        Stack2 --> Stack3
        Stack3 --> Flatten
        Flatten --> Linear
        Linear --> ReLU
        ReLU --> Concat
        Concat --> LSTM
        LSTM --> PolicyLogits
        LSTM --> Baseline
    end
```

Sources: [dmlab/networks.py:26-61](), [dmlab/networks.py:63-171]()

Key components:

1. **Input Processing**:
   - Normalizes pixel values by dividing by 255

2. **Convolutional Stack**:
   - Uses 3 stacks of residual blocks (compared to 4 in Football)
   - Stack channel sizes: 16, 32, 32
   - Each stack has 2 residual blocks

3. **Core LSTM**:
   - Uses a single LSTM cell with 256 units
   - Maintains state across timesteps
   - Resets state when episode is done

4. **Additional Inputs**:
   - Appends clipped reward (between -1 and 1)
   - Appends one-hot encoded previous action
   - These additional inputs provide temporal context

5. **Major Differences from GFootball**:
   - Includes an LSTM core for temporal reasoning
   - Uses 3 stacks instead of 4
   - Incorporates previous action and reward

## Network Selection

The environment-specific networks are selected based on the target environment:

| Environment | Network Architecture | File Path |
|-------------|----------------------|-----------|
| Google Research Football | GFootball | football/networks.py |
| DeepMind Lab | ImpalaDeep | dmlab/networks.py |
| General Purpose/Other Environments | MLPandLSTM | agents/vtrace/networks.py |

Sources: [football/networks.py:68-150](), [dmlab/networks.py:63-171](), [agents/vtrace/networks.py:25-121]()

## Integration with SEED RL

Environment-specific networks integrate with the SEED RL architecture through a common interface that all networks implement:

1. **Interface Methods**:
   - `initial_state(batch_size)`: Returns initial state for recurrent networks
   - `__call__(prev_actions, env_outputs, core_state, unroll, is_training)`: Main forward pass
   - `get_action(prev_actions, env_outputs, core_state)`: Wrapper around `__call__`

2. **Output Structure**:
   - All networks return an `AgentOutput` namedtuple with:
     - `action`: Selected action to take
     - `policy_logits`: Raw policy distribution parameters
     - `baseline`: Value function estimate

```mermaid
flowchart TD
    subgraph "SEED RL System"
        Actor["Actor Process"]
        Learner["Learner Process"]
        Env["Environment Interface"]
        
        Actor <-->|"Observations, Actions"| Env
        Actor <-->|"gRPC Communication"| Learner
        
        subgraph "Network Integration"
            EnvSpecific["Environment-Specific Network"]
            Learner -->|"Updates Parameters"| EnvSpecific
            EnvSpecific -->|"Policy & Value Outputs"| Learner
            Actor -->|"Inference Request"| EnvSpecific
            EnvSpecific -->|"Actions"| Actor
        end
    end
```

Sources: [football/networks.py:129-150](), [dmlab/networks.py:131-171]()

## Summary

Environment-specific networks in SEED RL provide tailored neural architectures for different environments:

1. **GFootball**: Designed for Google Research Football with 4 stacks of residual blocks and no recurrent component.
2. **ImpalaDeep**: Designed for DeepMind Lab with 3 stacks of residual blocks and an LSTM core for temporal reasoning.

These specialized architectures help improve learning efficiency and final performance by incorporating inductive biases appropriate for each environment's observation space and dynamics. All networks maintain a consistent interface to work seamlessly with the SEED RL actor-learner architecture.

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/env.py](atari/env.py)
- [dmlab/env.py](dmlab/env.py)
- [docker/Dockerfile.atari](docker/Dockerfile.atari)
- [docker/Dockerfile.dmlab](docker/Dockerfile.dmlab)
- [docker/Dockerfile.football](docker/Dockerfile.football)
- [football/env.py](football/env.py)
- [grpc/BUILD.bazel](grpc/BUILD.bazel)

</details>



This document explains how SEED RL integrates with different reinforcement learning environments. It covers the environment abstraction layer, supported environment types, and how these environments interface with the SEED RL actor-learner architecture. For information about the actor and learner systems that use these environments, see [Core Components](#2).

## Environment Integration Architecture

SEED RL provides a common interface for interacting with various simulation environments, enabling the same agent code to work with different environments. Each environment implements a standard gym-compatible interface and is integrated into the actor system for experience collection.

```mermaid
flowchart TD
    subgraph "Environment Integration"
        Actor["Actor Process"] --> |"creates"| EnvFactory["Environment Factory\ncreate_environment()"]
        EnvFactory --> |"instantiates"| Environment["Environment\n(Gym Interface)"]
        Environment --> |"produces"| Observations["Observations"]
        Actor --> |"sends actions"| Environment
        Environment --> |"returns rewards"| Actor
        
        subgraph "Environment Types"
            Environment --> Atari["Atari\natari/env.py"]
            Environment --> DMLab["DeepMind Lab\ndmlab/env.py"]
            Environment --> Football["Football\nfootball/env.py"]
            Environment --> MuJoCo["MuJoCo\nmujoco/env.py"]
        end
    end
```

Sources: [atari/env.py](), [dmlab/env.py](), [football/env.py]()

## Common Environment Interface

All environments in SEED RL follow the OpenAI Gym interface, providing a consistent way for agents to interact with them:

```mermaid
classDiagram
    class EnvironmentInterface {
        +reset() Observation
        +step(action) Tuple~Observation, Reward, Done, Info~
        +observation_space Space
        +action_space Space
        +close() void
    }
    
    EnvironmentInterface <|-- AtariEnv
    EnvironmentInterface <|-- DmLab
    EnvironmentInterface <|-- FootballEnv
    EnvironmentInterface <|-- MuJoCoEnv
    
    class AtariEnv {
        +AtariPreprocessing preprocessing
    }
    
    class DmLab {
        +_action_set Action[]
        +_random_state RandomState
        +_env LabEnvironment
        +_observation() Observation
    }
    
    class FootballEnv {
        +PackedBitsObservation wrapper
    }
    
    class MuJoCoEnv {
        +physics_client PhysicsClient
    }
```

Sources: [atari/env.py](), [dmlab/env.py](), [football/env.py]()

## Environment Creation Process

Each environment module provides a `create_environment` function that instantiates and configures the environment based on task ID and configuration parameters:

| Environment | Factory Function | Configuration Parameters |
|-------------|------------------|--------------------------|
| Atari | `atari/env.py:create_environment` | game, max_random_noops, sticky_actions, num_action_repeats |
| DeepMind Lab | `dmlab/env.py:create_environment` | game, width, height, num_action_repeats, level_cache_dir |
| Football | `football/env.py:create_environment` | game, reward_experiment, smm_size, num_action_repeats |
| MuJoCo | (Not shown in provided files) | - |

Sources: [atari/env.py:42-60](), [dmlab/env.py:135-147](), [football/env.py:35-49]()

## Supported Environment Types

### Atari Games

SEED RL supports Atari games through the OpenAI Gym interface with customized preprocessing to standardize observations.

Key characteristics:
- Uses `AtariPreprocessing` wrapper for frame skipping and observation processing
- Configurable random no-ops for exploration
- Optional sticky actions for adding stochasticity
- Default episode length of 108,000 steps (30 minutes of gameplay)

```python
# Example of Atari environment creation
env = create_environment(task_id, config)  # From atari/env.py
```

Sources: [atari/env.py:42-60](), [docker/Dockerfile.atari:16-32]()

### DeepMind Lab

DeepMind Lab provides 3D navigation and puzzle-solving environments with rich visual observations.

Key characteristics:
- Custom `DmLab` class extending the Gym interface
- Default action set mapping discrete actions to continuous controls
- Level caching system for faster loading
- Support for various DMLab30 tasks and custom levels

```python
# Example of DeepMind Lab environment creation
env = DmLab(
    game="explore_goal_locations_small",
    num_action_repeats=4,
    seed=task+1,
    is_test=False,
    config={'width': 96, 'height': 72}
)
```

Sources: [dmlab/env.py:83-132](), [docker/Dockerfile.dmlab:48-63]()

### Google Research Football

The Football environment provides a realistic football (soccer) simulation with multiple levels of complexity.

Key characteristics:
- Uses the `gfootball` package with Super Mini Map (SMM) observations
- Different game scenarios (e.g., 11_vs_11_easy_stochastic)
- Configurable reward structures (scoring, checkpoints)
- Observation wrapped in `PackedBitsObservation` for efficiency

Sources: [football/env.py:35-49](), [docker/Dockerfile.football:42]()

### MuJoCo Physics Simulation

SEED RL also supports MuJoCo physics environments, though details aren't shown in the provided files.

## Environment Dependencies and Setup

Each environment has specific dependencies which are managed through Docker containers:

```mermaid
flowchart LR
    subgraph "Environment Containers"
        BaseImage["TensorFlow 2.4.1 GPU"] --> AtariContainer["Atari Container\nDockerfile.atari"]
        BaseImage --> DMLContainer["DeepMind Lab Container\nDockerfile.dmlab"]
        BaseImage --> FootballContainer["Football Container\nDockerfile.football"]
        BaseImage --> MuJoCoContainer["MuJoCo Container\n(not shown)"]
        
        AtariContainer --> |"contains"| AtariDeps["- gym[atari]\n- atari-py\n- ROM files"]
        DMLContainer --> |"contains"| DMLDeps["- DeepMind Lab\n- SDL2\n- Lua dependencies\n- Dataset"]
        FootballContainer --> |"contains"| FootballDeps["- gfootball 2.0.4\n- SDL2\n- OpenGL dependencies"]
    end
```

Sources: [docker/Dockerfile.atari](), [docker/Dockerfile.dmlab](), [docker/Dockerfile.football]()

## Custom Environment Integration

To add support for a new environment type to SEED RL, you need to:

1. Create an environment module with a `create_environment(task, config)` function
2. Ensure the environment follows the Gym interface
3. Provide appropriate preprocessing and observation formatting
4. Create a Docker container with necessary dependencies

Each environment module should handle:
- Environment creation with appropriate configuration
- Action space and observation space definition
- Observation preprocessing to match the format expected by agents
- Episode termination and reset logic

Sources: [atari/env.py](), [dmlab/env.py](), [football/env.py]()

---

# Page: Atari Integration

# Atari Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/r2d2/learner_test.py](agents/r2d2/learner_test.py)
- [atari/environment_test.py](atari/environment_test.py)
- [atari/networks.py](atari/networks.py)
- [atari/networks_test.py](atari/networks_test.py)
- [dmlab/environment_test.py](dmlab/environment_test.py)
- [docker/Dockerfile.atari](docker/Dockerfile.atari)
- [football/environment_test.py](football/environment_test.py)
- [grpc/BUILD.bazel](grpc/BUILD.bazel)

</details>



This page documents how SEED RL integrates with Atari games as reinforcement learning environments. Atari games serve as a standard benchmark for evaluating reinforcement learning algorithms, providing a diverse range of tasks with visual inputs and discrete action spaces.

## Environment Setup and Integration

The SEED RL framework interfaces with Atari games through the OpenAI Gym API, using the `atari-py` package. The environment is created using a factory function that initializes an Atari environment with appropriate wrappers.

```mermaid
flowchart LR
    subgraph "Atari Environment Creation"
        create_environment["create_environment()"] --> make_env["gym.make()"]
        make_env --> wrap["Environment Wrappers"]
        wrap --> |"return"| AtariEnv["AtariEnvironment\n- Observation: [84,84,1]\n- Actions: Discrete"]
    end
    
    subgraph "Actor Process"
        actor["actor_loop()"] --> |"creates"| BatchedEnv["BatchedEnvironment"]
        BatchedEnv --> |"contains"| AtariEnv
        BatchedEnv --> |"returns"| EnvOutput["EnvOutput\n(obs, reward, done)"]
    end
```

Sources: [atari/environment_test.py:28-32]()

The Atari environments in SEED RL provide:
- **Observations**: Grayscale 84x84 pixel frames
- **Actions**: Game-specific discrete action space
- **Rewards**: Game score changes
- **Done signals**: Episode termination flags

## Network Architecture for Atari

SEED RL uses a dueling LSTM-based DQN network architecture specifically designed for Atari games. This architecture is implemented in the `DuelingLSTMDQNNet` class.

```mermaid
flowchart TD
    subgraph "DuelingLSTMDQNNet Architecture"
        Input["Game Frame\n[84, 84, 1]"] --> |"Stack frames"| Stacked["Stacked Frames\n[84, 84, stack_size]"]
        Stacked --> |"/255 normalization"| Conv1["Conv2D\n32 filters, 8x8, stride 4\nReLU"]
        Conv1 --> Conv2["Conv2D\n64 filters, 4x4, stride 2\nReLU"]
        Conv2 --> Conv3["Conv2D\n64 filters, 3x3, stride 1\nReLU"]
        Conv3 --> Flatten["Flatten"]
        Flatten --> Dense["Dense\n512 units, ReLU"]
        
        Dense --> Concat["Concatenate\n[conv_out, reward, one_hot_action]"]
        Concat --> LSTM["LSTM Cell\n512 units"]
        
        LSTM --> ValueStream["Value Stream\nDense 512 → Dense 1"]
        LSTM --> AdvStream["Advantage Stream\nDense 512 → Dense num_actions"]
        
        ValueStream --> |"V(s)"| QValues["Q-Values\nQ(s,a) = V(s) + A(s,a) - mean(A(s))"]
        AdvStream --> |"A(s,a)"| QValues
        QValues --> |"argmax"| Action["Action"]
    end
```

Sources: [atari/networks.py:221-286]()

Key components:
- **Convolutional layers**: Process the visual input
- **LSTM cell**: Maintains temporal context across frames
- **Dueling architecture**: Separate value and advantage streams
  - Value stream estimates state value V(s)
  - Advantage stream estimates action advantages A(s,a)
  - Q-values calculated as Q(s,a) = V(s) + A(s,a) - mean(A(s))

## Frame Stacking Mechanism

Atari agents require temporal context to understand dynamics like motion. SEED RL implements an efficient frame stacking mechanism that handles episode boundaries properly.

```mermaid
sequenceDiagram
    participant Actor
    participant FrameStack as Frame Stacking Module
    participant Network as DuelingLSTMDQNNet
    
    Actor->>FrameStack: New frame t
    alt First frame or after done=True
        FrameStack->>FrameStack: Initialize empty stack state
    end
    FrameStack->>FrameStack: stack_frames(frame, frame_stacking_state, done, stack_size)
    FrameStack->>FrameStack: Pack previous frames using bit operations
    FrameStack->>Network: Stacked frames [t, t-1, t-2, t-3]
    Network->>Actor: Action
```

Sources: [atari/networks.py:57-173]()

The frame stacking implementation:
- Supports stack sizes up to 4 frames
- Uses bit-packing for memory efficiency
- Properly handles episode boundaries by zeroing out frames from previous episodes
- Returns stacked frames with newest frame first in the channel dimension

## R2D2 Agent for Atari

SEED RL provides specialized reinforcement learning algorithms for Atari, with R2D2 (Recurrent Replay Distributed DQN) being particularly effective. The R2D2 implementation includes several key algorithmic components:

```mermaid
flowchart TD
    subgraph "R2D2 Agent Components"
        EpsilonGreedy["apply_epsilon_greedy()"] --> |"Environment-specific exploration"| ActionSelection["Action Selection"]
        
        QTarget["n_step_bellman_target()"] --> |"Computes multi-step returns"| LossComputation["Loss Computation"]
        
        ValueRescaling["value_function_rescaling()"] --> |"Stabilizes learning with large returns"| LossComputation
        
        LossComputation --> |"Updates"| DuelingLSTMDQNNet["DuelingLSTMDQNNet"]
        
        DuelingLSTMDQNNet --> ActionSelection
    end
```

Sources: [agents/r2d2/learner_test.py:32-140]()

Key features of the R2D2 implementation:
- **Epsilon-greedy exploration**: With per-environment epsilon scheduling
- **N-step returns**: Computing multi-step Bellman targets for more efficient learning
- **Value function rescaling**: Stabilizing learning with large or varied reward scales
- **Burn-in period**: Initial unrolls for establishing recurrent state

## Docker Deployment for Atari

SEED RL provides a Docker configuration specifically for Atari environments to ensure consistent setup across different machines.

| Component | Description |
|-----------|-------------|
| Base Image | tensorflow/tensorflow:2.4.1-gpu |
| Dependencies | gym[atari], atari-py, tensorflow_probability |
| ROM Installation | Downloads and installs Atari ROMs |
| Entrypoint | python3 gcp/run.py |

Sources: [docker/Dockerfile.atari:14-38]()

The Docker setup:
1. Installs dependencies including OpenAI Gym with Atari support
2. Automatically downloads and installs Atari ROMs
3. Configures the environment for GPU training
4. Sets up SEED RL code and GRPC binaries

To run Atari training using the Docker container:
1. Build the container using the Dockerfile.atari
2. Run the container with appropriate parameters for the specific Atari game

## Integration with SEED RL Architecture

The Atari integration fits into the broader SEED RL architecture as one of the supported environments.

```mermaid
flowchart LR
    subgraph "SEED RL Architecture"
        direction TB
        
        Actor["Actor Process"] --> |"Creates"| AtariEnv["Atari Environment"]
        Actor --> |"Sends observations to"| Learner["Learner Process"]
        
        subgraph "Learner Components"
            direction TB
            Learner --> R2D2["R2D2 Algorithm"]
            R2D2 --> DuelingNet["DuelingLSTMDQNNet"]
            DuelingNet --> FrameStack["Frame Stacking"]
        end
        
        Learner --> |"Returns actions to"| Actor
        Actor --> |"Applies actions to"| AtariEnv
    end
```

Sources: [atari/networks.py:221-286](), [agents/r2d2/learner_test.py:32-140]()

The Atari integration is designed to work with the actor-learner architecture of SEED RL:
- Actors create and interact with Atari environments
- Observations are processed through frame stacking
- The DuelingLSTMDQNNet network produces Q-values
- Actions are selected using epsilon-greedy policy
- Experiences are used to update the network using R2D2 algorithm

For information about other environments supported by SEED RL, see the following pages:
- [DeepMind Lab Integration](#5.2)
- [Football Integration](#5.3)
- [MuJoCo Integration](#5.4)

---

# Page: DeepMind Lab Integration

# DeepMind Lab Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/env.py](atari/env.py)
- [dmlab/env.py](dmlab/env.py)
- [dmlab/networks.py](dmlab/networks.py)
- [docker/Dockerfile.dmlab](docker/Dockerfile.dmlab)
- [docker/Dockerfile.football](docker/Dockerfile.football)
- [football/env.py](football/env.py)

</details>



This document explains how SEED RL integrates with DeepMind Lab, a 3D learning environment based on id Software's Quake III Arena via ioquake3 and other open source software. This integration allows SEED RL to train agents in DeepMind Lab's rich 3D environments with visually diverse, procedurally generated worlds.

For information about other environment integrations, see [Atari Integration](#5.1), [Football Integration](#5.3), and [MuJoCo Integration](#5.4).

## 1. DeepMind Lab Integration Architecture

The integration of DeepMind Lab with SEED RL involves several components that work together to provide a seamless experience for reinforcement learning experiments.

```mermaid
flowchart TD
    subgraph "SEED RL Framework"
        ActorLoop["actor_loop()"]
        LearnerLoop["learner_loop()"]
    end
    
    subgraph "DeepMind Lab Integration"
        DmLabEnv["DmLab class"]
        CreateEnv["create_environment()"]
        LevelCache["LevelCache class"]
        ImpalaDeep["ImpalaDeep network"]
    end
    
    subgraph "DeepMind Lab"
        DeepMindLab["deepmind_lab.Lab"]
        ObservationRGB["RGB_INTERLEAVED observations"]
        ActionSet["Default action set"]
    end
    
    ActorLoop -->|creates environment| CreateEnv
    CreateEnv -->|instantiates| DmLabEnv
    DmLabEnv -->|uses| LevelCache
    DmLabEnv -->|wraps| DeepMindLab
    DeepMindLab -->|provides| ObservationRGB
    DeepMindLab -->|accepts| ActionSet
    LearnerLoop -->|uses| ImpalaDeep
    DmLabEnv -->|feeds observations to| ActorLoop
    ActorLoop -->|sends actions to| DmLabEnv
```

Sources: [dmlab/env.py:83-133](), [dmlab/env.py:135-147]()

## 2. Environment Setup

### 2.1 Docker Configuration

SEED RL provides a dedicated Docker container for DeepMind Lab experiments. The Docker setup includes:

1. Building DeepMind Lab from source and installing it as a Python package
2. Installing required dependencies like Lua, SDL, and OSMesa
3. Downloading and setting up the dataset needed for psychlab tasks

```mermaid
flowchart LR
    subgraph "Docker Setup Process"
        direction TB
        TFBase["tensorflow/tensorflow:2.4.1-gpu"]
        InstallDeps["Install dependencies\n(Lua, SDL, etc.)"]
        InstallBazel["Install Bazel"]
        CloneLab["Clone DeepMind Lab repository"]
        BuildLab["Build Lab pip package"]
        InstallDataset["Install brady_konkle_oliva2008 dataset"]
        AddSeedRL["Add SEED RL codebase"]
    end
    
    TFBase --> InstallDeps
    InstallDeps --> InstallBazel
    InstallBazel --> CloneLab
    CloneLab --> BuildLab
    BuildLab --> InstallDataset
    InstallDataset --> AddSeedRL
```

Sources: [docker/Dockerfile.dmlab:14-81]()

### 2.2 Configuration Options

DeepMind Lab in SEED RL can be configured using the following flags:

| Flag | Description | Default |
|------|-------------|---------|
| `--homepath` | Path to DeepMind Lab runfiles | `''` |
| `--dataset_path` | Path to dataset needed for psychlab tasks | `''` |
| `--game` | Game/level name | `'explore_goal_locations_small'` |
| `--width` | Width of observation | 96 |
| `--height` | Height of observation | 72 |
| `--level_cache_dir` | Global level cache directory | None |

Sources: [dmlab/env.py:33-41]()

## 3. DeepMind Lab Environment Wrapper

The `DmLab` class in `dmlab/env.py` wraps DeepMind Lab as a Gym environment, making it compatible with the SEED RL framework.

### 3.1 Core Components

```mermaid
classDiagram
    class DmLab {
        +__init__(game, num_action_repeats, seed, is_test, config, action_set, level_cache_dir)
        +reset()
        +step(action)
        +close()
        -_observation()
        -_env
        -_action_set
        -_num_action_repeats
        -_random_state
    }
    
    class LevelCache {
        +__init__(cache_dir)
        +get_path(key)
        +fetch(key, pk3_path)
        +write(key, pk3_path)
        -_cache_dir
    }
    
    class create_environment {
        +create_environment(task, config)
    }
    
    create_environment --> DmLab: creates
    DmLab --> LevelCache: uses
```

Sources: [dmlab/env.py:57-147]()

### 3.2 Default Action Set

DeepMind Lab uses a 7-dimensional action space representing different movement combinations. SEED RL defines a default action set with 9 discrete actions:

```
DEFAULT_ACTION_SET = (
    (0, 0, 0, 1, 0, 0, 0),    # Forward
    (0, 0, 0, -1, 0, 0, 0),   # Backward
    (0, 0, -1, 0, 0, 0, 0),   # Strafe Left
    (0, 0, 1, 0, 0, 0, 0),    # Strafe Right
    (-20, 0, 0, 0, 0, 0, 0),  # Look Left
    (20, 0, 0, 0, 0, 0, 0),   # Look Right
    (-20, 0, 0, 1, 0, 0, 0),  # Look Left + Forward
    (20, 0, 0, 1, 0, 0, 0),   # Look Right + Forward
    (0, 0, 0, 0, 1, 0, 0),    # Fire
)
```

Sources: [dmlab/env.py:44-54]()

### 3.3 Environment Creation Flow

The environment creation process follows these steps:

1. `create_environment` function is called with task ID and configuration
2. A `DmLab` instance is created with the specified game and parameters
3. The `DmLab` wrapper initializes the DeepMind Lab environment
4. Level caching is set up if a cache directory is specified
5. The environment is wrapped with the Gym interface

```mermaid
sequenceDiagram
    participant Actor as "Actor Process"
    participant CreateEnv as "create_environment()"
    participant DmLab as "DmLab class"
    participant DMLab as "deepmind_lab.Lab"
    participant LevelCache as "LevelCache"
    
    Actor->>CreateEnv: call with task ID and config
    CreateEnv->>DmLab: create with game name, seed, etc.
    DmLab->>LevelCache: initialize if cache_dir provided
    DmLab->>DMLab: initialize with level, observations, config
    DMLab-->>DmLab: return initialized environment
    DmLab-->>CreateEnv: return gym-compatible environment
    CreateEnv-->>Actor: return environment
```

Sources: [dmlab/env.py:135-147](), [dmlab/env.py:83-116]()

## 4. Neural Network Architecture for DeepMind Lab

SEED RL uses a specialized neural network architecture called `ImpalaDeep` for DeepMind Lab environments. This architecture is based on the deep model from the IMPALA paper.

### 4.1 ImpalaDeep Architecture

```mermaid
flowchart TD
    subgraph "ImpalaDeep Network"
        Input["Input (RGB frame)"]
        Normalize["Normalize frame"]
        ResidualStacks["3 Residual Stacks\n(16x2, 32x2, 32x2)"]
        Flatten["Flatten"]
        Linear["Linear layer (256 units)"]
        RewardAction["Append reward & prev action"]
        LSTM["LSTM Cell (256 units)"]
        PolicyLogits["Policy logits layer"]
        Baseline["Baseline value layer"]
        Output["Output (action, policy_logits, baseline)"]
    end
    
    Input --> Normalize
    Normalize --> ResidualStacks
    ResidualStacks --> Flatten
    Flatten --> Linear
    Linear --> RewardAction
    RewardAction --> LSTM
    LSTM --> PolicyLogits
    LSTM --> Baseline
    PolicyLogits --> Output
    Baseline --> Output
    
    subgraph "Residual Stack"
        Conv["Conv2D"]
        MaxPool["MaxPool2D"]
        ResBlock["Residual Blocks"]
    end
    
    Conv --> MaxPool
    MaxPool --> ResBlock
```

Sources: [dmlab/networks.py:62-171]()

### 4.2 Components of ImpalaDeep

The `ImpalaDeep` network consists of several key components:

1. **_Stack class**: Creates stacks of pooling and convolutional blocks with residual connections
2. **_torso method**: Processes the observation and previous action
3. **_head method**: Produces policy logits and baseline value
4. **_unroll method**: Handles sequential processing with the LSTM core

```mermaid
classDiagram
    class ImpalaDeep {
        +__init__(num_actions)
        +initial_state(batch_size)
        +_torso(prev_action, env_output)
        +_head(core_output)
        +_unroll(prev_actions, env_outputs, core_state)
        +__call__(prev_actions, env_outputs, core_state, unroll, is_training)
        +get_action(prev_actions, env_outputs, core_state, unroll, is_training)
    }
    
    class _Stack {
        +__init__(num_ch, num_blocks)
        +__call__(conv_out)
        -_conv
        -_max_pool
        -_res_convs0
        -_res_convs1
    }
    
    class AgentOutput {
        action
        policy_logits
        baseline
    }
    
    ImpalaDeep --> _Stack: uses
    ImpalaDeep --> AgentOutput: returns
```

Sources: [dmlab/networks.py:26-60](), [dmlab/networks.py:62-171](), [dmlab/networks.py:22-23]()

## 5. Integration with SEED RL Framework

The DeepMind Lab integration fits into the SEED RL framework through the actor-learner architecture. The actor collects experiences by interacting with the DeepMind Lab environment, while the learner updates the policy based on these experiences.

```mermaid
flowchart TD
    subgraph "Actor Process"
        ActorLoop["actor_loop()"]
        CreateEnv["create_environment()"]
        DmLabEnv["DmLab environment"]
        EnvStep["Environment step"]
        GrpcClient["gRPC Client"]
    end
    
    subgraph "Learner Process"
        LearnerLoop["learner_loop()"]
        ImpalaDeep["ImpalaDeep network"]
        UpdatePolicy["Update policy"]
        GrpcServer["gRPC Server"]
    end
    
    ActorLoop -->|creates| CreateEnv
    CreateEnv -->|returns| DmLabEnv
    ActorLoop -->|steps through| EnvStep
    DmLabEnv -->|returns observation| EnvStep
    EnvStep -->|sends via| GrpcClient
    GrpcClient <-->|communicates| GrpcServer
    GrpcServer -->|feeds data to| LearnerLoop
    LearnerLoop -->|updates| ImpalaDeep
    ImpalaDeep -->|provides policy| GrpcServer
    GrpcServer -->|sends actions via| GrpcClient
    GrpcClient -->|provides actions to| ActorLoop
    ActorLoop -->|applies actions to| DmLabEnv
```

Sources: [dmlab/env.py:135-147](), [dmlab/networks.py:62-171]()

## 6. Example Usage

To run experiments with DeepMind Lab, SEED RL provides the necessary scripts and configurations. Here's an example of the workflow:

1. Build the Docker image using `docker/Dockerfile.dmlab`
2. Run the training script with the appropriate parameters
3. Monitor the training progress

### 6.1 Available DeepMind Lab Games

DeepMind Lab provides a wide range of environments through the `contributed/dmlab30` package. Some examples include:

- `explore_goal_locations_small`
- `explore_obstructed_goals_small`
- `nav_maze_static_01`
- `psychlab_visual_search`

Sources: [dmlab/env.py:94-95]()

## 7. Level Caching System

DeepMind Lab can generate procedural levels, which can be computationally expensive. SEED RL implements a level caching system to improve performance.

```mermaid
flowchart TD
    subgraph "Level Caching System"
        DmLab["DmLab class"]
        LevelCache["LevelCache class"]
        FetchCache["fetch() method"]
        WriteCache["write() method"]
        GetPath["get_path() method"]
        CacheDir["Cache directory"]
    end
    
    DmLab -->|uses| LevelCache
    LevelCache -->|stores levels in| CacheDir
    LevelCache -->|retrieves with| FetchCache
    LevelCache -->|saves with| WriteCache
    FetchCache -->|uses| GetPath
    WriteCache -->|uses| GetPath
```

Sources: [dmlab/env.py:57-81](), [dmlab/env.py:106-107]()

The level cache works by:
1. Hashing the level key to create a unique identifier
2. Organizing the cache in a directory structure based on the hash
3. Fetching cached levels when available
4. Writing new levels to the cache when they are generated

This caching mechanism significantly improves performance when running multiple experiments with the same levels or when restarting training.

---

# Page: Football Integration

# Football Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/r2d2_main.py](atari/r2d2_main.py)
- [dmlab/vtrace_main.py](dmlab/vtrace_main.py)
- [football/observation_test.py](football/observation_test.py)
- [football/vtrace_main.py](football/vtrace_main.py)
- [gcp/train_football_checkpoints.sh](gcp/train_football_checkpoints.sh)
- [gcp/train_football_scoring.sh](gcp/train_football_scoring.sh)

</details>



## Purpose and Scope

This document explains how SEED RL integrates with Google Research Football (GFootball), a reinforcement learning environment that simulates football (soccer) matches. The integration allows training agents to play football using the distributed actor-learner architecture of SEED RL. This page covers the environment setup, network architecture, observation handling, and training configuration specifically for the Football environment. For information about other environments supported by SEED RL, see [Atari Integration](#5.1), [DeepMind Lab Integration](#5.2), and [MuJoCo Integration](#5.4).

## Overview

SEED RL integrates with Google Research Football using the V-trace (IMPALA) algorithm to train football-playing agents in a distributed setting. The integration involves specialized environment wrappers, neural network architectures designed for football tasks, and optimized observation handling mechanisms.

Sources: [football/vtrace_main.py:16-18]()

## Architecture Overview

The following diagram illustrates how SEED RL integrates with Google Research Football:

```mermaid
flowchart TD
    subgraph "Actor Process"
        actor_loop["actor_loop()"]
        FootballEnv["Football Environment"]
        actor_loop -->|"creates"| FootballEnv
        FootballEnv -->|"observations"| PackedBitsObs["PackedBitsObservation"]
        PackedBitsObs -->|"encoded observations"| actor_loop
        actor_loop -->|"sends to"| gRPC["gRPC Client"]
        gRPC -->|"receives"| Actions["Actions"]
        Actions -->|"applied to"| FootballEnv
    end
    
    subgraph "Learner Process"
        learner_loop["learner_loop()"]
        GFootballNetwork["GFootball Network"]
        VtraceLearner["V-trace Learner"]
        
        learner_loop -->|"creates"| GFootballNetwork
        learner_loop -->|"runs"| VtraceLearner
        VtraceLearner -->|"updates"| GFootballNetwork
        GFootballNetwork -->|"inference"| Actions
    end
    
    actor_loop <-->|"communication via gRPC"| learner_loop
```

Sources: [football/vtrace_main.py:37-39](), [football/vtrace_main.py:48-58]()

## Environment Integration

The Football environment is created through the `create_environment` function which wraps Google Research Football with the necessary interfaces for SEED RL. The environment supports different game modes, most notably the `11_vs_11_hard_stochastic` scenario used in training scripts.

### Key Configuration Parameters

The following parameters are commonly configured for Football training:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| game | Football game scenario | 11_vs_11_hard_stochastic |
| reward_experiment | Reward shaping configuration | scoring, scoring,checkpoints |
| inference_batch_size | Batch size for inference | 64 |
| batch_size | Batch size for training | 32 |
| unroll_length | Length of unrolled sequences | 32 |
| discounting | Discount factor for future rewards | 0.997 |
| entropy_cost | Cost coefficient for entropy regularization | 0.000032 - 0.00073 |
| lambda_ | TD(λ) parameter for V-trace | 0.9 - 1.0 |

Sources: [gcp/train_football_scoring.sh:44-92](), [gcp/train_football_checkpoints.sh:44-92]()

## Network Architecture

The Football integration uses a specialized neural network architecture called `GFootball` defined in the football networks module.

```mermaid
classDiagram
    class GFootball {
        +__init__(parametric_action_distribution)
        +initial_state(batch_size)
        +__call__(inputs, core_state)
    }
    
    class create_agent {
        +unused_action_space
        +unused_env_observation_space
        +parametric_action_distribution
        +return GFootball(parametric_action_distribution)
    }
    
    create_agent --> GFootball: creates
```

The `create_agent` function in `vtrace_main.py` instantiates the `GFootball` network with the appropriate parametric action distribution. This network processes the observations from the Football environment and outputs action probabilities.

Sources: [football/vtrace_main.py:37-39]()

## Observation Handling

The Football integration includes a specialized observation handling mechanism called `PackedBitsObservation`. This mechanism optimizes the encoding of observations from the Football environment, particularly for TPU-based training.

### Packed Bits Observation Flow

```mermaid
sequenceDiagram
    participant Env as "Football Environment"
    participant Packer as "PackedBitsObservation"
    participant TPU as "TPU Processing"
    
    Env->>Packer: Raw observation
    Packer->>Packer: observation() packs bits
    Packer->>TPU: Packed observation
    TPU->>TPU: tpu_encode()
    TPU->>TPU: unpackbits()
    TPU->>TPU: Process observation
```

The observation handling process:
1. The Football environment generates raw observations
2. `PackedBitsObservation.observation()` packs these observations into a bitwise format
3. For TPU processing, the observations are further encoded with `tpu_encode()`
4. During processing, the observations are unpacked with `unpackbits()`
5. The neural network processes the unpacked observations

This optimization allows for more efficient handling of the visual observations from the Football environment.

Sources: [football/observation_test.py:25-54]()

## Training Configuration

The Football integration supports distributed training using the V-trace algorithm. The training process uses a distributed actor-learner architecture where multiple actors collect experience data and a centralized learner updates the policy.

### Training Process Flow

```mermaid
flowchart TD
    subgraph "vtrace_main.py"
        main["main()"]
        main -->|"FLAGS.run_mode == 'actor'"| actor["actor_loop()"]
        main -->|"FLAGS.run_mode == 'learner'"| learner["learner_loop()"]
        
        learner -->|"calls"| create_agent["create_agent()"]
        learner -->|"calls"| create_optimizer["create_optimizer()"]
        
        create_agent -->|"creates"| GFootball["GFootball network"]
        create_optimizer -->|"creates"| Adam["Adam optimizer"]
    end
    
    subgraph "Distributed Training"
        actor -->|"multiple instances"| Experience["Experience Collection"]
        Experience -->|"via gRPC"| learner
        learner -->|"policy updates"| actor
    end
```

The main components of the training process:
1. The `main()` function in `vtrace_main.py` determines whether to run in actor or learner mode
2. In actor mode, it calls `actor_loop()` to collect experiences
3. In learner mode, it calls `learner_loop()` to update the policy
4. The `create_agent()` function instantiates the `GFootball` network
5. The `create_optimizer()` function creates an Adam optimizer with a specified learning rate

Sources: [football/vtrace_main.py:48-58](), [football/vtrace_main.py:42-45]()

## Deployment for Training

SEED RL supports deploying Football training on Google Cloud Platform using predefined configuration scripts.

### GCP Deployment Configuration

```mermaid
flowchart TD
    subgraph "GCP Training Configuration"
        TrainingScript["train_football_*.sh"]
        TrainingScript -->|"configures"| Workers["25 Workers"]
        TrainingScript -->|"configures"| ActorsPerWorker["8 Actors per Worker"]
        TrainingScript -->|"creates"| ConfigYAML["config.yaml"]
        
        ConfigYAML -->|"defines"| MasterNode["Master (P100 GPU)"]
        ConfigYAML -->|"defines"| WorkerNodes["Worker Nodes"]
        ConfigYAML -->|"defines"| Hyperparameters["Hyperparameters"]
        
        MasterNode -->|"runs"| Learner["Learner Process"]
        WorkerNodes -->|"run"| Actors["Actor Processes"]
    end
```

The deployment configuration:
1. Training scripts like `train_football_scoring.sh` and `train_football_checkpoints.sh` set up the training environment
2. The configuration typically involves 25 workers with 8 actors per worker
3. The master node runs on a standard P100 GPU instance
4. Worker nodes run on standard instances
5. The configuration includes hyperparameters optimized for Football training

Sources: [gcp/train_football_scoring.sh:21-95](), [gcp/train_football_checkpoints.sh:21-95]()

## Common Reward Experiments

The Football integration supports different reward shaping experiments to guide the learning process:

1. **Scoring**: Rewards are primarily based on scoring goals
2. **Checkpoints**: Additional rewards for moving the ball closer to the opponent's goal

These reward experiments influence the agent's behavior and can be configured through the `reward_experiment` parameter in the training scripts.

Sources: [gcp/train_football_scoring.sh:49-52](), [gcp/train_football_checkpoints.sh:49-52]()

## Conclusion

The Football integration in SEED RL provides a complete pipeline for training agents to play football using distributed reinforcement learning. The integration leverages the V-trace algorithm, specialized network architectures, and optimized observation handling to enable efficient training on complex football scenarios. The flexible configuration options allow for experimenting with different reward structures and hyperparameters to optimize agent performance.

---

# Page: MuJoCo Integration

# MuJoCo Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [agents/policy_gradient/learner.py](agents/policy_gradient/learner.py)
- [docker/Dockerfile.mujoco](docker/Dockerfile.mujoco)
- [mujoco/what_matters_in_on_policy_rl.ipynb](mujoco/what_matters_in_on_policy_rl.ipynb)

</details>



This document explains how SEED RL integrates with MuJoCo (Multi-Joint dynamics with Contact) physics simulation for continuous control reinforcement learning tasks. It covers the setup process, available environments, limitations, and how MuJoCo environments interact with the SEED RL architecture. For information about other environments, see [Atari Integration](#5.1), [DeepMind Lab Integration](#5.2), or [Football Integration](#5.3).

## Environment Setup

SEED RL provides a specialized Docker configuration for MuJoCo environments. This configuration installs MuJoCo 1.50 (mjpro150) and sets up the necessary libraries and dependencies.

```mermaid
flowchart TD
    subgraph "MuJoCo Docker Environment"
        tf["TensorFlow 2.4.1-GPU Base Image"]
        mujoco["MuJoCo 1.50 Library<br>/root/.mujoco/mjpro150"]
        gym["OpenAI Gym with MuJoCo<br>Integration"]
        seedrl["SEED RL Codebase"]
        
        tf --> libs["System Libraries<br>libgl1-mesa-dev<br>libglew-dev<br>libosmesa6-dev"]
        tf --> mujoco
        mujoco --> license["MuJoCo License Key<br>mjkey.txt"]
        mujoco --> gym
        gym --> seedrl
    end
```

Sources: [docker/Dockerfile.mujoco:1-46]()

The Docker setup handles several key requirements:

1. **MuJoCo Installation**: Downloads and installs MuJoCo 1.50
2. **License Key**: Copies a MuJoCo license key (you must provide this)
3. **Environment Setup**: Configures necessary environment variables
4. **Dependencies**: Installs required system libraries and Python packages

To use this setup, you must:
- Have a valid MuJoCo license (`mjkey.txt`)
- Build the Docker container using the provided Dockerfile

## MuJoCo Environments

SEED RL integrates with standard MuJoCo environments from OpenAI Gym. These environments provide continuous control tasks for reinforcement learning research.

```mermaid
flowchart TD
    subgraph "MuJoCo Environment Integration"
        env_factory["MuJoCo Environment Factory"]
        
        env_factory --> cheetah["HalfCheetah-v1<br>Run fast"]
        env_factory --> hopper["Hopper-v1<br>Hop forward on one leg"]
        env_factory --> walker["Walker2d-v1<br>Bipedal walking"]
        env_factory --> ant["Ant-v1<br>Four-legged locomotion"]
        env_factory --> humanoid["Humanoid-v1<br>Complex bipedal agent"]
        
        agent["SEED RL Agent"] <--> env_factory
    end
```

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:538-545]()

The environments feature:

| Environment | Description | Action Space | Observation Space | Default Reward |
|-------------|-------------|--------------|-------------------|----------------|
| HalfCheetah-v1 | 2D cheetah robot running forward | Continuous | Joint angles & velocities | Forward velocity |
| Hopper-v1 | 2D one-legged robot hopping forward | Continuous | Joint angles & velocities | Forward velocity |
| Walker2d-v1 | 2D bipedal robot walking | Continuous | Joint angles & velocities | Forward velocity |
| Ant-v1 | 3D four-legged robot | Continuous | Joint angles & velocities | Forward velocity |
| Humanoid-v1 | Complex 3D humanoid robot | Continuous | Joint angles & velocities | Forward velocity |

## Integration with SEED RL

The MuJoCo environments integrate with SEED RL's actor-learner architecture, with some specific considerations unique to these environments.

```mermaid
flowchart TD
    subgraph "MuJoCo-SEED RL Integration"
        direction LR
        
        actor["Actor Process"]
        learner["Learner Process"]
        
        subgraph "MuJoCo Environment"
            env["OpenAI Gym MuJoCo Environment"]
            physics["MuJoCo Physics Engine"]
            env --> physics
        end
        
        actor <--> |"Observations<br>Actions"| env
        actor <--> |"Experience Data<br>Policy Updates"| learner
        
        learner --> parametric_dist["Parametric Distribution<br>For Continuous Actions"]
        learner --> algorithm["RL Algorithm<br>(SAC, PPO, etc.)"]
    end
```

Sources: [agents/policy_gradient/learner.py:164-169]()

### Key Integration Points:

1. **Action Repeat Limitation**: SEED MuJoCo environment factory only supports `num_action_repeats = 1`. This constraint is explicitly handled in the learner initialization.

2. **Continuous Action Space**: MuJoCo environments use continuous action spaces, requiring appropriate parametric distributions for actions:
   ```python
   if action_distribution_config is None:
       action_distribution_config = parametric_distribution.continuous_action_config()
   ```

3. **Deterministic Inference**: The framework checks whether deterministic inference (using the mean of the action distribution) is supported for the environment.

## Training Configuration

When training with MuJoCo environments, several specific configurations are important:

```mermaid
sequenceDiagram
    participant Actor
    participant Environment as MuJoCo Environment
    participant Learner
    
    Actor->>Environment: Reset environment
    Environment->>Actor: Initial observation
    
    loop For each step
        Actor->>Learner: Send observation
        Learner->>Learner: Compute action via policy
        Learner->>Actor: Return action
        Actor->>Environment: Execute action
        Environment->>Environment: Run physics simulation
        Environment->>Actor: Return observation, reward, done
        
        alt if episode complete
            Actor->>Environment: Reset environment
            Environment->>Actor: New initial observation
        end
        
        Actor->>Learner: Send transition for training
    end
```

Sources: [agents/policy_gradient/learner.py:101-183]()

### Important Configuration Aspects:

1. **Observation Normalization**: Input normalization is particularly important for MuJoCo environments due to varying scales of state variables.

2. **Action Distributions**: Continuous control tasks require appropriate action distributions, typically Gaussian distributions with learnable means and standard deviations.

3. **Reward Scale**: MuJoCo environments have different reward scales, which may require normalization techniques like Popart.

## Experimental Studies

The codebase includes analytical tools for evaluating algorithm performance on MuJoCo environments, particularly for the study "What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study" (https://arxiv.org/abs/2006.05990).

The notebook `mujoco/what_matters_in_on_policy_rl.ipynb` provides tools for analyzing:
- Performance across different environments
- Impact of various algorithmic choices
- Training curves and percentile performance

These tools enable systematic evaluation of algorithm components to identify which design choices matter most for on-policy RL in continuous control tasks.

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:1-16]()

## Limitations and Considerations

When working with MuJoCo environments in SEED RL, be aware of these important considerations:

1. **MuJoCo License**: A valid MuJoCo license is required to use these environments.

2. **Action Repeat Constraint**: As mentioned, the environment only supports `num_action_repeats = 1`.

3. **Compute Requirements**: MuJoCo physics simulation can be compute-intensive, especially for complex environments like Humanoid.

4. **Hyperparameter Sensitivity**: Performance in MuJoCo environments can be highly sensitive to hyperparameters such as learning rate, network architecture, and normalization techniques.

Sources: [agents/policy_gradient/learner.py:164-169]()

## Running MuJoCo Experiments

To run MuJoCo experiments with SEED RL:

1. Build the Docker container with your MuJoCo license
2. Select an appropriate algorithm (SAC works well for continuous control)
3. Configure the environment parameters
4. Start the training process

The Docker container provides all necessary dependencies and configurations for running MuJoCo experiments with minimal setup effort.

Sources: [docker/Dockerfile.mujoco:14-45]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/push.sh](docker/push.sh)
- [docker/run.sh](docker/run.sh)
- [docs/architecture.gif](docs/architecture.gif)
- [gcp/run.py](gcp/run.py)
- [gcp/train_mujoco.sh](gcp/train_mujoco.sh)
- [run_local.sh](run_local.sh)

</details>



This document explains how to deploy and run training for SEED RL (Scalable, Efficient, and Effective Deep Reinforcement Learning). It covers both local machine deployment using Docker and distributed training on Google Cloud Platform (GCP). For information about the architecture and core components of SEED RL, see [SEED RL Overview](#1) and [Core Components](#2).

## Overview of Deployment Options

SEED RL provides two primary deployment paths:

1. **Local Training** - Run everything on a single machine using Docker
2. **Cloud Training** - Run distributed training using Google Cloud Platform's AI Platform

Both options use Docker containers to ensure consistent environments across deployments.

```mermaid
flowchart TD
    Start["SEED RL Repository"] --> DeploymentChoice{"Deployment Choice"}
    DeploymentChoice -->|"Local Training"| Local["Docker Container\n(Single Machine)"]
    DeploymentChoice -->|"Cloud Training"| Cloud["GCP AI Platform\n(Distributed)"]
    
    Local --> LocalComponents["Multiple Components in Docker Container\n- 1 Learner\n- N Actors\n- TensorBoard"]
    Cloud --> CloudComponents["Distributed Components\n- Master Node (Learner)\n- Worker Nodes (Actors)"]
```

Sources: [README.md:85-113](), [README.md:114-154]()

## Prerequisites

Before deploying SEED RL, you need to set up the following:

### For Local Training
- Docker (version 19.03 or later for GPU support)
- Docker must be configured to work as a non-root user
- Git
- GPU with CUDA support (recommended but not required)

### For Cloud Training
- Google Cloud SDK
- A Google Cloud project with billing enabled
- AI Platform ("Cloud Machine Learning Engine") and Compute Engine APIs enabled
- Appropriate access rights to GCP services

Sources: [README.md:60-83](), [README.md:119-133]()

## Local Machine Training

The local training option runs both the learner and actors on a single machine inside a Docker container. It uses tmux to manage multiple processes.

### Local Deployment Architecture

```mermaid
graph TD
    subgraph "Docker Container"
        tmux["tmux Session"] --> MainWindow["Main Window\n(Instructions)"]
        tmux --> LearnerWindow["Learner Window\n(Training Process)"]
        tmux --> ActorWindows["Actor Windows\n(Environment Interaction)"]
        tmux --> TBWindow["TensorBoard Window\n(Monitoring)"]
        
        LearnerProcess["learner_loop()"] <-->|"gRPC"| ActorProcess["actor_loop()"]
        LearnerProcess --> Logs["/tmp/agent/\n(TensorBoard Logs)"]
        ActorProcess -->|"Interacts with"| BatchedEnv["BatchedEnvironment"]
    end
    
    User["User"] -->|"http://localhost:6006"| TBWindow
```

Sources: [docker/run.sh:37-69](), [run_local.sh:43-49]()

### Running Local Training

To start local training, use the `run_local.sh` script with the following arguments:

```bash
./run_local.sh [environment] [agent] [number of actors] [environments per actor] [additional flags]
```

Where:
- `environment` - One of: `atari`, `football`, `dmlab`, or `mujoco`
- `agent` - One of: `r2d2`, `vtrace`, `sac`, or `ppo`
- `number of actors` - Number of actor processes to run
- `environments per actor` - Number of environments each actor will manage in parallel

Example commands:

```bash
./run_local.sh atari r2d2 4 4
./run_local.sh football vtrace 4 1
./run_local.sh dmlab vtrace 4 4
./run_local.sh mujoco ppo 4 32 --gin_config=/seed_rl/mujoco/gin/ppo.gin
```

Sources: [run_local.sh:16-49](), [README.md:85-97]()

### Local Training Process

When you run the `run_local.sh` script, the following happens:

1. A Docker image is built specifically for the requested environment
2. A Docker container is started with appropriate port mappings for TensorBoard
3. Inside the container, a tmux session is created with separate windows for:
   - Main window with instructions
   - Learner process
   - Actor processes (one window per actor)
   - TensorBoard monitoring
4. The learner and actor binaries are executed with the specified parameters
5. TensorBoard is started and bound to all interfaces on port 6006

You can navigate between tmux windows with `CTRL+b` followed by the window number. Training progress can be monitored in real-time through TensorBoard at `http://localhost:6006`.

```mermaid
sequenceDiagram
    participant User
    participant RunLocalSh as run_local.sh
    participant Docker
    participant DockerRunSh as docker/run.sh
    participant Tmux
    participant Components as "Learner/Actors/TensorBoard"

    User->>RunLocalSh: ./run_local.sh [args]
    RunLocalSh->>Docker: Build image
    RunLocalSh->>Docker: Run container
    Docker->>DockerRunSh: Execute docker/run.sh
    DockerRunSh->>Tmux: Create tmux session
    DockerRunSh->>Tmux: Create windows
    DockerRunSh->>Components: Start learner
    DockerRunSh->>Components: Start actors
    DockerRunSh->>Components: Start TensorBoard
    DockerRunSh->>Tmux: Attach session
    Tmux->>User: Interactive session
```

Sources: [run_local.sh:16-49](), [docker/run.sh:16-69]()

### Example Configuration for MuJoCo

SEED RL also provides an example script for running MuJoCo training with optimized hyperparameters:

```bash
./mujoco/local_baseline_HalfCheetah-v2.sh
```

This script runs training with 8 actors and 32 environments per actor (256 parallel environments total), which speeds up training at the cost of increased resource usage.

Sources: [README.md:106-113]()

## Distributed Training on Google Cloud Platform

For training at scale, SEED RL supports distributed deployment on Google Cloud Platform using AI Platform. This setup consists of a master node running the learner and multiple worker nodes running the actors.

### Cloud Deployment Architecture

```mermaid
graph TD
    subgraph "Google Cloud Platform"
        subgraph "Master Node"
            LearnerProcess["learner_loop()\n(With GPU)"]
            TensorBoard["TensorBoard"]
            LearnerProcess -->|"Writes logs"| GCS["Google Cloud Storage"]
            TensorBoard -->|"Reads logs"| GCS
        end
        
        subgraph "Worker Node 1"
            Actor1["actor_loop()"]
            Actor1 -->|"Batch of environments"| Envs1["Environment Batch"]
        end
        
        subgraph "Worker Node 2"
            Actor2["actor_loop()"]
            Actor2 -->|"Batch of environments"| Envs2["Environment Batch"]
        end
        
        subgraph "Worker Node N"
            ActorN["actor_loop()"]
            ActorN -->|"Batch of environments"| EnvsN["Environment Batch"]
        end
        
        LearnerProcess <-->|"gRPC"| Actor1
        LearnerProcess <-->|"gRPC"| Actor2
        LearnerProcess <-->|"gRPC"| ActorN
    end
    
    User["User"] -->|"View training progress"| TensorBoard
```

Sources: [gcp/run.py:15-93](), [README.md:116-144]()

### Setting Up GCP for Training

Before running distributed training, you need to configure your GCP environment:

1. Install the Google Cloud SDK and authenticate:
   ```bash
   gcloud auth login
   gcloud config set project [YOUR_PROJECT]
   ```

2. Enable the required APIs in your GCP project:
   - AI Platform ("Cloud Machine Learning Engine")
   - Compute Engine API

3. Grant appropriate access to AI Platform service accounts for accessing Cloud Storage.

Sources: [README.md:119-132]()

### Running Cloud Training

SEED RL provides scripts in the `gcp/` directory to start training on GCP. Each script is configured for a specific environment:

```bash
# Start training for a specific environment
gcp/train_atari.sh
gcp/train_dmlab.sh
gcp/train_football.sh
gcp/train_mujoco.sh
```

These scripts perform the following steps:

1. Build a Docker image for the specified environment
2. Push the image to Google Container Registry
3. Generate a configuration file for AI Platform
4. Submit a training job to AI Platform

Sources: [README.md:134-143](), [gcp/train_mujoco.sh:16-109]()

### Cloud Training Configuration

The cloud training configuration is specified through a YAML file. Here's an example configuration for MuJoCo:

```yaml
trainingInput:
  scaleTier: CUSTOM
  masterType: standard_p100
  masterConfig:
    imageUri: ${IMAGE_URI}:${CONFIG}
  workerCount: ${WORKERS}
  workerType: standard
  workerConfig:
    imageUri: ${IMAGE_URI}:${CONFIG}
  parameterServerCount: 0
  hyperparameters:
    goal: MAXIMIZE
    hyperparameterMetricTag: episode_return
    maxTrials: 1
    maxParallelTrials: 1
    # ... additional hyperparameters ...
```

Key configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `masterType` | VM type for the learner (e.g., `standard_p100` for GPU) |
| `workerCount` | Number of worker VMs to run actors |
| `workerType` | VM type for the actors |
| `imageUri` | Docker image to use for both master and workers |
| `hyperparameters` | Training hyperparameters and environment settings |

Sources: [gcp/train_mujoco.sh:27-107]()

### How Cloud Deployment Works

The distributed deployment is orchestrated through the following components:

1. **Master Node** (Learner):
   - Runs the learner process with GPU support
   - Hosts the gRPC server for actor communication
   - Updates policy networks and handles inference

2. **Worker Nodes** (Actors):
   - Run multiple actor processes
   - Each actor handles a batch of environments
   - Send experience data to the learner
   - Receive updated policies from the learner

The `gcp/run.py` script determines whether to run as a learner or actor based on the `TF_CONFIG` environment variable injected by AI Platform.

```mermaid
sequenceDiagram
    participant User
    participant TrainScript as "gcp/train_*.sh"
    participant GCP as "Google Cloud Platform"
    participant RunPy as "gcp/run.py"
    participant Master as "Master Node"
    participant Worker as "Worker Nodes"

    User->>TrainScript: Execute train script
    TrainScript->>TrainScript: Build and push Docker image
    TrainScript->>TrainScript: Create config.yaml
    TrainScript->>GCP: Submit training job
    GCP->>Master: Create master VM
    GCP->>Worker: Create worker VMs
    GCP->>Master: Set TF_CONFIG=master
    GCP->>Worker: Set TF_CONFIG=worker
    
    Master->>RunPy: Execute with master config
    Worker->>RunPy: Execute with worker config
    RunPy->>Master: Start learner process
    RunPy->>Worker: Start actor processes
    
    Worker->>Master: Connect via gRPC
    Master->>Worker: Send policy updates
    Worker->>Master: Send experience data
```

Sources: [gcp/run.py:40-68](), [gcp/train_mujoco.sh:16-109]()

## Advanced Deployment Topics

### Environment-Specific Optimizations

#### DeepMind Lab Level Cache

For DeepMind Lab environments, you can enable level caching to reduce CPU usage:

1. For local training, set the `level_cache_dir` flag in `dmlab/config.py`
2. For cloud training, add `--level_cache_dir=gs://${BUCKET_NAME}/dmlab_cache` to the parameters

This significantly improves performance by avoiding repeatedly generating the same levels.

Sources: [README.md:145-155]()

### Monitoring Training Progress

#### Local Training

For local training, TensorBoard is automatically started and accessible at `http://localhost:6006`.

#### Cloud Training

For cloud training, logs and TensorBoard events are stored in Google Cloud Storage. You can:

1. Monitor job status in the GCP Console: `https://console.cloud.google.com/ml/jobs`
2. Connect to TensorBoard by pointing it to your GCS bucket path

Sources: [docker/run.sh:66-67](), [README.md:141-143]()

## Troubleshooting Deployment

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Docker permission errors | Ensure Docker is configured to run as non-root user |
| GCP authentication errors | Run `gcloud auth login` and check project configuration |
| Insufficient resources | Reduce the number of actors or environments per actor |
| GPU not detected | Check Docker version (19.03+ needed for `--gpus all` flag) |
| tmux navigation issues | Use `CTRL+b` followed by tab number to switch windows |

Sources: [README.md:67-70](), [docker/run.sh:37-44]()

## Conclusion

SEED RL provides flexible deployment options for both local experimentation and large-scale distributed training. Local training is suitable for testing and smaller experiments, while cloud deployment enables scaling to many actors for faster training on complex environments.

When deciding which deployment option to use, consider:
1. The computational requirements of your environment
2. The number of parallel actors needed
3. Cost considerations (local vs. cloud)
4. Training time requirements

For most research and development purposes, local training is sufficient. For production-scale training or when using large neural network architectures, cloud deployment offers better scaling capabilities.

Sources: [README.md:85-155]()

---

# Page: Local Training

# Local Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.atari](docker/Dockerfile.atari)
- [docker/Dockerfile.dmlab](docker/Dockerfile.dmlab)
- [docker/Dockerfile.football](docker/Dockerfile.football)
- [docker/run.sh](docker/run.sh)
- [gcp/train_mujoco.sh](gcp/train_mujoco.sh)
- [grpc/BUILD.bazel](grpc/BUILD.bazel)

</details>



This document explains how to run SEED RL training locally using Docker containers. Local training allows you to run reinforcement learning experiments on your own machine, making it easier to debug and test algorithms. For information on running SEED RL at scale in the cloud, see [Cloud Training](#6.2).

## Prerequisites

To run SEED RL locally, you need:

1. Docker installed on your system
2. GPU with CUDA support (recommended but not required)
3. Sufficient disk space for Docker images (4-8GB per environment)
4. `tmux` for managing multiple terminal sessions

## Docker Environment Setup

SEED RL provides Docker configurations for different environments:

| Environment | Dockerfile | Description |
|-------------|------------|-------------|
| Atari | `Dockerfile.atari` | Classic Atari games |
| DeepMind Lab | `Dockerfile.dmlab` | 3D navigation and puzzle tasks |
| Football | `Dockerfile.football` | Google Research Football environment |
| MuJoCo | `Dockerfile.mujoco` | Physics-based continuous control tasks |

Each Dockerfile installs the necessary dependencies for the corresponding environment along with TensorFlow and other required packages.

```mermaid
flowchart TD
    subgraph "Docker Environment Setup"
        direction TB
        DockerFiles["Docker Files"]
        DockerFiles --> Atari["Dockerfile.atari\n- TensorFlow\n- Gym with Atari\n- ROMs"]
        DockerFiles --> DMLab["Dockerfile.dmlab\n- TensorFlow\n- DeepMind Lab\n- Python deps"]
        DockerFiles --> Football["Dockerfile.football\n- TensorFlow\n- GFootball\n- Rendering deps"]
        DockerFiles --> MuJoCo["Dockerfile.mujoco\n- TensorFlow\n- MuJoCo\n- Physics deps"]
    end
```

Sources: [docker/Dockerfile.atari](), [docker/Dockerfile.football](), [docker/Dockerfile.dmlab]()

## Running Local Training

SEED RL uses a distributed actor-learner architecture for training, where multiple actor processes collect experience and a single learner process updates the policy. The `run.sh` script sets this up locally using tmux.

### Command Syntax

The basic command to start local training is:

```bash
./run.sh ENVIRONMENT AGENT NUM_ACTORS ENV_BATCH_SIZE [additional_args]
```

Where:
- `ENVIRONMENT`: Environment to use (atari, dmlab, football, mujoco)
- `AGENT`: Agent to use (vtrace, sac, r2d2, ppo)
- `NUM_ACTORS`: Number of actor processes
- `ENV_BATCH_SIZE`: Number of environments per actor
- `[additional_args]`: Additional arguments passed to the agent

### How Local Training Works

```mermaid
flowchart TD
    subgraph "Local Training Architecture"
        direction TB
        RunScript["run.sh"]
        RunScript -->|"starts"| TmuxSession["Tmux Session"]
        
        TmuxSession -->|"creates"| LearnerWindow["Learner Window\nruns learner_binary"]
        TmuxSession -->|"creates"| ActorWindows["Actor Windows\nruns actor_binary"]
        TmuxSession -->|"creates"| TensorBoard["TensorBoard Window\nmonitors training"]
        
        LearnerWindow -->|"uses"| LearnerCmd["Python command\n{ENVIRONMENT}/{AGENT}_main.py\n--run_mode=learner"]
        ActorWindows -->|"uses"| ActorCmd["Python command\n{ENVIRONMENT}/{AGENT}_main.py\n--run_mode=actor"]
        
        ActorWindows -->|"send experiences"| LearnerWindow
        LearnerWindow -->|"send policy updates"| ActorWindows
    end
```

Sources: [docker/run.sh:32-33](), [docker/run.sh:56-58](), [docker/run.sh:60-64]()

The local training setup:

1. Initializes a tmux session named `seed_rl`
2. Creates a learner window running the main learning process
3. Creates actor windows (one for each requested actor)
4. Creates a TensorBoard window for monitoring
5. Sets up communication between actors and learner via gRPC

### Training Process Flow

```mermaid
sequenceDiagram
    participant RunSh as "run.sh"
    participant Tmux as "Tmux Session"
    participant Learner as "Learner Process"
    participant Actor as "Actor Process(es)"
    participant Env as "Environment"
    participant TB as "TensorBoard"
    
    RunSh->>Tmux: Create new session
    RunSh->>Tmux: Create learner window
    RunSh->>Tmux: Create actor windows
    RunSh->>Tmux: Create TensorBoard window
    
    Tmux->>Learner: Start learner_binary
    Tmux->>Actor: Start actor_binary (for each actor)
    Tmux->>TB: Start tensorboard --logdir /tmp/agent/
    
    loop Training Loop
        Actor->>Env: Collect experiences
        Env->>Actor: Return observations, rewards
        Actor->>Learner: Send experiences via gRPC
        Learner->>Learner: Update policy
        Learner->>Actor: Send updated policy via gRPC
        Learner->>TB: Log metrics
    end
```

Sources: [docker/run.sh:38-68]()

## Implementation Details

The `run.sh` script sets up the necessary environment and commands for running the training:

1. Calculates the total number of environments: `NUM_ACTORS * ENV_BATCH_SIZE`
2. Sets up the binary commands for both actors and learner
3. Creates the tmux session with instructions
4. Launches the learner with proper arguments
5. Launches the actor processes, each with its own task ID
6. Starts TensorBoard for monitoring training progress

The script handles the coordination between the different components, ensuring they can communicate properly.

```mermaid
graph TD
    subgraph "Docker run.sh Workflow"
        ParseArgs["Parse Arguments\nENVIRONMENT, AGENT, NUM_ACTORS, ENV_BATCH_SIZE"]
        CalcNumEnvs["Calculate NUM_ENVS = NUM_ACTORS * ENV_BATCH_SIZE"]
        SetupCommands["Setup actor_binary and learner_binary commands"]
        CreateTmux["Create tmux session seed_rl"]
        LaunchLearner["Launch learner process"]
        LaunchActors["Launch actor processes (for each actor)"]
        LaunchTensorboard["Launch TensorBoard"]
        
        ParseArgs --> CalcNumEnvs
        CalcNumEnvs --> SetupCommands
        SetupCommands --> CreateTmux
        CreateTmux --> LaunchLearner
        LaunchLearner --> LaunchActors
        LaunchActors --> LaunchTensorboard
    end
```

Sources: [docker/run.sh:24-36](), [docker/run.sh:38-69]()

## Navigating the Training Environment

The `run.sh` script creates a tmux session with multiple windows:

1. Main window with instructions and control commands
2. Learner window showing the learning process output
3. Actor windows (one for each actor) showing actor process output
4. TensorBoard window for monitoring metrics

To navigate between windows:
- Press `CTRL+b` followed by the window number
- Use `stop_seed` command to gracefully terminate all processes

## Monitoring Training Progress

TensorBoard automatically launches as part of the training setup and is accessible from the dedicated tmux window. It serves metrics from the `/tmp/agent/` directory where the learner saves training data.

You can also access TensorBoard through your browser at `http://localhost:6006` (by default).

Key metrics to monitor include:
- Episode returns
- Policy loss
- Value loss
- Learning rate
- Environment steps

## Example Commands

Here are some examples of launching local training for different environments:

```bash
# Train on Atari with V-trace agent, 2 actors, batch size 32
./run.sh atari vtrace 2 32 --num_envs=64 --logdir=/tmp/agent

# Train on DeepMind Lab with R2D2 agent, 4 actors, batch size 16
./run.sh dmlab r2d2 4 16 --num_envs=64 --logdir=/tmp/agent

# Train on Football with PPO agent, 2 actors, batch size 8
./run.sh football ppo 2 8 --num_envs=16 --logdir=/tmp/agent
```

Sources: [docker/run.sh:24-36](), [docker/run.sh:56-64]()

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| GPU not detected | Ensure CUDA is properly installed and visible to Docker |
| Out of memory | Reduce `NUM_ACTORS` or `ENV_BATCH_SIZE` |
| Docker build fails | Check environment-specific dependencies |
| gRPC communication errors | Ensure nothing is using the default ports |
| Actor crashes | Check logs in the corresponding tmux window |

If training seems stuck, you can check the learner logs for errors or warnings. The actors should show continuous interaction with environments if working correctly.

---

# Page: Cloud Training

# Cloud Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/push.sh](docker/push.sh)
- [gcp/run.py](gcp/run.py)
- [gcp/train_atari.sh](gcp/train_atari.sh)
- [gcp/train_dmlab_explore_goal_locations_small.sh](gcp/train_dmlab_explore_goal_locations_small.sh)
- [gcp/train_dmlab_lasertag_three_opponents_small.sh](gcp/train_dmlab_lasertag_three_opponents_small.sh)
- [gcp/train_dmlab_rooms_keys_doors_puzzle.sh](gcp/train_dmlab_rooms_keys_doors_puzzle.sh)
- [gcp/train_dmlab_rooms_watermaze.sh](gcp/train_dmlab_rooms_watermaze.sh)

</details>



This document explains how to deploy and run SEED RL training on Google Cloud Platform (GCP). It covers the configuration, deployment, and monitoring of distributed reinforcement learning jobs in the cloud. For information about running training locally, see [Local Training](#6.1).

## Architecture Overview

SEED RL's distributed architecture maps naturally to cloud-based training. The system uses a master-worker setup in GCP, where:

- **Master node**: Runs the learner component, which processes experiences and updates policies
- **Worker nodes**: Run multiple actor processes that interact with environments and collect experience data

This separation allows for efficient scaling of actors while centralizing the learning process.

```mermaid
flowchart TD
    subgraph "Google Cloud Platform"
        subgraph "Master Node"
            Learner["Learner Process\nruns learner_loop()"]
            gRPC_Server["gRPC Server"]
            Learner --- gRPC_Server
        end
        
        subgraph "Worker Nodes"
            Worker1["Worker 1\n(Multiple Actors)"]
            Worker2["Worker 2\n(Multiple Actors)"]
            WorkerN["Worker N\n(Multiple Actors)"]
        end
        
        Worker1 -->|"Send experiences\nRequest actions"| gRPC_Server
        Worker2 -->|"Send experiences\nRequest actions"| gRPC_Server
        WorkerN -->|"Send experiences\nRequest actions"| gRPC_Server
        
        gRPC_Server -->|"Send policy updates\nReturn actions"| Worker1
        gRPC_Server -->|"Send policy updates\nReturn actions"| Worker2
        gRPC_Server -->|"Send policy updates\nReturn actions"| WorkerN
    end
```

Sources: [gcp/run.py:40-51]()), [gcp/run.py:54-68]()

## Deployment Process

### Prerequisites

Before starting cloud training, you need:

1. A Google Cloud Platform account with AI Platform Training enabled
2. Google Cloud SDK installed and configured
3. Docker installed for building container images
4. Container Registry set up to store your Docker images

### Building and Pushing Docker Images

SEED RL uses Docker containers to ensure consistent environments for both the learner and actors. Each environment (Atari, DMLab, Football, MuJoCo) has its own Dockerfile.

```mermaid
flowchart LR
    Build["Build Docker Image\nseed_rl:CONFIG"]
    Push["Push to Container Registry\nIMAGE_URI:CONFIG"]
    Deploy["Deploy to GCP\nAI Platform Training"]
    
    Build --> Push --> Deploy
```

The Docker image is tagged and pushed to GCP Container Registry using the script:

Sources: [docker/push.sh:15-29]()

### Configuration File

Cloud training jobs are configured using YAML files that specify:

1. Machine types for master and worker nodes
2. Docker image URIs
3. Worker count and configuration
4. Hyperparameters for the training job

Here's a sample configuration structure:

```mermaid
flowchart TD
    Config["/tmp/config.yaml"]
    
    subgraph "trainingInput"
        MachineConfig["scaleTier & masterType\nworkerType & count"]
        ContainerConfig["imageUri specifications"]
        HyperParams["hyperparameters\n- game\n- batch_size\n- learning_rate\n- etc."]
    end
    
    Config --> MachineConfig
    Config --> ContainerConfig
    Config --> HyperParams
```

Sources: [gcp/train_atari.sh:27-111](), [gcp/train_dmlab_rooms_watermaze.sh:27-84]()

## Running Training Jobs

### Job Launcher Script

The `setup.sh` script (imported by training scripts) contains common configuration and a `start_training` function that launches the job on GCP using the `gcloud ai-platform jobs submit training` command.

### Environment-Specific Training Scripts

SEED RL provides several training scripts for different environments:

| Script | Environment | Agent | Configuration |
|--------|------------|-------|---------------|
| train_atari.sh | Atari | R2D2 | 32 workers, 20 actors per worker |
| train_dmlab_rooms_watermaze.sh | DMLab | V-trace | 50 workers, 8 actors per worker |
| train_dmlab_explore_goal_locations_small.sh | DMLab | V-trace | 50 workers, 8 actors per worker |
| train_dmlab_lasertag_three_opponents_small.sh | DMLab | V-trace | 50 workers, 8 actors per worker |
| train_dmlab_rooms_keys_doors_puzzle.sh | DMLab | V-trace | 50 workers, 8 actors per worker |

Sources: [gcp/train_atari.sh:21-26](), [gcp/train_dmlab_rooms_watermaze.sh:21-26](), [gcp/train_dmlab_explore_goal_locations_small.sh:21-26](), [gcp/train_dmlab_lasertag_three_opponents_small.sh:21-26](), [gcp/train_dmlab_rooms_keys_doors_puzzle.sh:21-26]()

## Runtime Process Flow

When a SEED RL training job starts on GCP, the following process occurs:

```mermaid
sequenceDiagram
    participant GCP as GCP AI Platform
    participant Master as Master Node
    participant Worker as Worker Nodes
    
    GCP->>Master: Start master with TF_CONFIG
    GCP->>Worker: Start workers with TF_CONFIG
    
    Master->>Master: Parse TF_CONFIG
    Master->>Master: Start learner process
    
    Worker->>Worker: Parse TF_CONFIG
    Worker->>Worker: Start actor processes (multiple)
    
    Worker->>Master: Connect via gRPC
    
    loop Training
        Worker->>Master: Send experiences
        Master->>Master: Update policy
        Worker->>Master: Request actions
        Master->>Worker: Return actions
        Worker->>Worker: Step environment
    end
```

The `run.py` script is the entry point for both master and worker nodes. It:

1. Parses the `TF_CONFIG` environment variable to determine the job type (master or worker)
2. Launches the appropriate process (learner or actor)
3. Sets up communication channels between processes

Sources: [gcp/run.py:34-89]()

## Code Structure and Execution

The `run.py` script contains two main functions:

1. `run_learner()`: Executes on the master node to start the learner process
2. `run_actor()`: Executes on worker nodes to start actor processes

The script uses a `ThreadPoolExecutor` to manage multiple actor processes on each worker:

```mermaid
flowchart TD
    subgraph "run.py main function"
        TF_Config["Parse TF_CONFIG"]
        JobType["Determine job_type\n(master or worker)"]
        
        TF_Config --> JobType
        
        JobType -->|"job_type == master"| RunLearner["run_learner()\nStart learner process"]
        JobType -->|"job_type == worker"| RunActors["Start multiple actor processes\nvia ThreadPoolExecutor"]
    end
```

Sources: [gcp/run.py:71-89](), [gcp/run.py:40-51](), [gcp/run.py:54-68]()

## Configuration Parameters

The training scripts provide various configuration parameters that can be adjusted:

### Common Parameters:

- `ENVIRONMENT`: Target environment (atari, dmlab, football, mujoco)
- `CONFIG`: Configuration name matching Docker image tag
- `AGENT`: Agent algorithm (vtrace, r2d2, sac)
- `WORKERS`: Number of worker nodes
- `ACTORS_PER_WORKER`: Number of actors per worker node

### Environment-Specific Parameters:

These are defined in the hyperparameters section of each training script:

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| game | Specific environment/game | Pong, rooms_watermaze, etc. |
| batch_size | Training batch size | 32, 64 |
| learning_rate | Learning rate for optimization | 0.0001 |
| entropy_cost | Cost coefficient for entropy regularization | 0.00001 |
| inference_batch_size | Batch size for inference | 32, 64 |
| replay_buffer_size | Size of experience replay buffer | 100000 |
| max_abs_reward | Maximum absolute reward value | 1.0 |

Sources: [gcp/train_atari.sh:45-106](), [gcp/train_dmlab_rooms_watermaze.sh:38-83]()

## Machine Types and Scaling

The training scripts specify different machine types based on the environment requirements:

- **Atari**: Uses n1-highmem-32 for master (with 2 P100 GPUs) to accommodate large replay buffers
- **DMLab**: Uses standard_p100 for master and standard workers
- **Number of workers**: Can be adjusted in each script (typically 32-50)
- **Actors per worker**: Can be adjusted (typically 8-20)

Scaling is achieved by increasing the number of workers and/or actors per worker.

Sources: [gcp/train_atari.sh:30-44](), [gcp/train_dmlab_rooms_watermaze.sh:28-36]()

## Monitoring and Results

Training progress can be monitored:

1. Through the GCP AI Platform UI
2. By examining logs in Cloud Logging
3. Through TensorBoard if configured

The hyperparameter metrics specified in the configuration (e.g., `episode_return` or `eval/episode_return`) are used to track performance.

Sources: [gcp/train_atari.sh:45-48](), [gcp/train_dmlab_rooms_watermaze.sh:38-41]()

---

# Page: Performance and Analysis

# Performance and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [agents/policy_gradient/learner.py](agents/policy_gradient/learner.py)
- [common/normalizer.py](common/normalizer.py)
- [mujoco/what_matters_in_on_policy_rl.ipynb](mujoco/what_matters_in_on_policy_rl.ipynb)
- [tests/normalizer_test.py](tests/normalizer_test.py)
- [tests/utils_test.py](tests/utils_test.py)

</details>



This document covers the performance evaluation, analysis tools, and optimization capabilities in SEED RL. It explains how to measure and analyze agent performance and provides information about the tools for empirical research. For details on specific RL algorithms, see [Reinforcement Learning Algorithms](#3).

## 1. Performance Evaluation Framework

SEED RL includes a comprehensive evaluation framework that allows you to measure agent performance during and after training. The evaluation system enables:

- Periodic evaluation of agents during training
- Running dedicated evaluation episodes
- Collection and analysis of performance metrics

```mermaid
flowchart TD
    subgraph "Evaluation Flow"
        runEval["run_eval(num_episodes)"]
        startActor["start_actor_loops()"]
        evalProcess["evaluator.process()"]
        stats["Performance Statistics"]
        
        runEval --> |"Configure eval settings"| setDeterministic["set deterministic_inference"]
        setDeterministic --> |"Disable unroll storing"| startActor
        startActor --> evalProcess
        evalProcess --> stats
    end
    
    subgraph "Metrics Collection"
        evalLoop["evaluation loop"]
        envSteps["environment steps"]
        episodeStats["episode statistics"]
        summaries["TensorBoard summaries"]
        
        evalLoop --> envSteps
        envSteps --> |"collect"| episodeStats
        episodeStats --> |"write"| summaries
    end
    
    runEval -.-> evalLoop
```

Sources: [agents/policy_gradient/learner.py:472-514]()

### 1.1 Evaluator Configuration

The Evaluator in SEED RL handles metrics collection and reporting during training and evaluation. It can be configured with:

| Parameter | Description |
|-----------|-------------|
| `print_episode_summaries` | Whether to print summaries to the console |
| `log_episode_frequency` | How frequently to log complete episodes |
| `deterministic_inference` | Whether to use mean of action distribution instead of sampling |

The evaluator is initialized in the Learner constructor:

```python
self.evaluator = eval_utils.Evaluator(config.print_episode_summaries,
                                      config.log_episode_frequency)
```

Sources: [agents/policy_gradient/learner.py:304-305]()

## 2. Analysis Tools

SEED RL includes analysis tools for understanding agent performance and conducting empirical research studies.

### 2.1 On-Policy RL Analysis Notebook

The repository includes a Jupyter notebook for analyzing on-policy reinforcement learning algorithm performance. This notebook supports the paper "What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study" and allows visualization of experiment results.

```mermaid
flowchart TD
    subgraph "Analysis Pipeline"
        data["JSON Data"] --> dataLoad["load_data()"]
        dataLoad --> dataFrame["pandas DataFrame"]
        dataFrame --> |"process"| visualization["Visualizations"]
        
        subgraph "Visualization Methods"
            primaryPlot["primary_plot95()"]
            perfPlot["plot95()"]
            topPlot["plot_top_90()"]
            corrPlot["plot95correlation()"]
        end
        
        visualization --> primaryPlot
        visualization --> perfPlot
        visualization --> topPlot
        visualization --> corrPlot
    end
```

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:52-155](), [mujoco/what_matters_in_on_policy_rl.ipynb:328-405]()

The notebook allows researchers to:

1. Load and process experimental data from Google Cloud Storage
2. Generate performance distribution visualizations
3. Analyze the impact of different hyperparameters
4. Compare algorithm configurations across environments

Example performance analysis plots include:
- Overall performance percentiles across environments
- Performance conditioned on specific hyperparameter choices
- Correlation between different hyperparameter choices

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:405-455]()

## 3. Normalization for Training Stability

Normalization is a crucial component for improving training stability and performance in SEED RL. The framework includes a configurable normalization system that adaptively normalizes observations and other inputs.

### 3.1 Normalizer Architecture

```mermaid
classDiagram
    class Normalizer {
        +eps: float
        +clip_range: tuple
        +steps: Variable
        +mean: Variable
        +std: Variable
        +build(input_shape)
        +update(input_, only_accumulate)
        +finish_update()
        +__call__(input_)
        +get_logs()
    }
    
    class NormalizeObservationsWrapper {
        +policy: Policy
        +normalizer: Normalizer
        +_norm_env_output(env_outputs)
        +__call__(prev_actions, env_outputs, ...)
        +end_of_training_step_callback()
    }
    
    NormalizeObservationsWrapper --> Normalizer: uses
```

The normalizer tracks running statistics (mean and standard deviation) of input features and uses these to normalize inputs to have zero mean and unit variance. This significantly improves training stability, especially for environments with varying scales of observations.

Sources: [common/normalizer.py:21-153]()

### 3.2 Distributed Normalization

SEED RL supports distributed training, and the normalizer is designed to work efficiently in this context:

1. Each replica maintains local accumulators for statistics
2. These statistics are periodically aggregated across replicas
3. The aggregated statistics are used to update the normalization parameters

```mermaid
sequenceDiagram
    participant Replica1 as "Replica 1"
    participant Replica2 as "Replica 2"
    participant Central as "Aggregated Statistics"
    
    Replica1->>Replica1: update(data, only_accumulate=True)
    Replica2->>Replica2: update(data, only_accumulate=True)
    
    Replica1->>Central: all_reduce(SUM)
    Replica2->>Central: all_reduce(SUM)
    
    Central->>Central: finish_update()
    Central->>Replica1: update mean and std
    Central->>Replica2: update mean and std
```

Sources: [common/normalizer.py:71-123](), [tests/normalizer_test.py:37-71]()

## 4. Performance Testing and Validation

SEED RL includes testing infrastructure to ensure proper functioning of performance-critical components.

### 4.1 Testing Framework

The testing framework leverages TensorFlow's testing utilities and includes tests for:

- Utility functions that support efficient data handling
- Normalization components
- Unroll store and experience collection mechanisms 

```mermaid
flowchart TD
    subgraph "Testing Components"
        utilsTest["UtilsTest"]
        normalTest["NormalizerTest"]
        
        utilsTest --> |"tests"| nonDying["NonDyingEnvs"]
        utilsTest --> |"tests"| unrollStore["UnrollStore"]
        utilsTest --> |"tests"| aggregator["Aggregator"]
        utilsTest --> |"tests"| prioritizedReplay["PrioritizedReplay"]
        utilsTest --> |"tests"| her["HindsightExperienceReplay"]
        
        normalTest --> |"tests"| normalization["Normalization"]
        normalTest --> |"tests"| distNormalization["Distributed Normalization"]
    end
```

Sources: [tests/utils_test.py:26-68](), [tests/utils_test.py:70-190](), [tests/utils_test.py:274-287](), [tests/utils_test.py:304-352](), [tests/normalizer_test.py:22-71]()

### 4.2 Performance Components Testing

Key performance-related components that are tested include:

1. **UnrollStore**: Efficiently stores experience trajectories used for training
2. **Aggregator**: Manages distributed state across environments
3. **PrioritizedReplay**: Implements prioritized experience replay for off-policy learning
4. **Normalizer**: Tests both single-device and multi-device normalization

These tests ensure that the performance-critical components work correctly and efficiently, particularly in distributed training settings.

Sources: [tests/utils_test.py:70-272](), [tests/normalizer_test.py:22-71]()

## 5. Performance Optimization Techniques

SEED RL incorporates several optimizations to improve training and inference performance.

### 5.1 TPU-Specific Optimizations

The framework includes optimizations for efficient tensor processing unit (TPU) execution:

```mermaid
flowchart TD
    subgraph "TPU Optimizations"
        encode["tpu_encode()"]
        decode["tpu_decode()"]
        uint8Handling["TPUEncodedUInt8"]
        strategyInt["TPUStrategy Integration"]
        
        encode --> uint8Handling
        uint8Handling --> decode
        encode --> strategyInt
        decode --> strategyInt
    end
```

TPU-specific optimizations include:
- Custom encoding/decoding of unsupported data types (like uint8)
- Efficient cross-replica communication
- Batch dimension handling optimizations

Sources: [tests/utils_test.py:487-536](), [agents/policy_gradient/learner.py:146-147]()

### 5.2 Distributed Training Performance

SEED RL uses TensorFlow's distribution strategies for efficient multi-device training:

1. **Device Assignment**: Explicit device assignment for training and inference
2. **Cross-Replica Coordination**: Efficient weight synchronization between training and inference
3. **Per-Replica Variables**: Optimized variable handling with ON_READ synchronization

```mermaid
flowchart TD
    subgraph "Training Strategy"
        train["training_strategy"]
        inference["strategy"]
        
        train --> |"optimize policy"| trainVars["training_agent.variables"]
        trainVars --> |"copy_to_temp_per_replica_variables"| tempVars["temp_per_replica_variables"]
    end
    
    subgraph "Inference Strategy"
        tempVars --> |"copy_to_inference_variables"| inferenceVars["inference_agent.variables"]
        inferenceVars --> |"inference"| actionOutput["actions"]
    end
```

Sources: [agents/policy_gradient/learner.py:734-769]()

## 6. Progress Monitoring

SEED RL includes a progress monitoring system that enables real-time tracking of training:

```python
self.logger = utils.ProgressLogger()
```

The ProgressLogger allows:
- Tracking of training iterations
- Real-time monitoring of loss values and other metrics
- Periodic reporting of training progress

Sources: [agents/policy_gradient/learner.py:162](), [tests/utils_test.py:653-673]()

This system integrates with TensorBoard for visualizing training metrics and aids in monitoring the training process for long-running experiments.

---

# Page: On-Policy RL Analysis

# On-Policy RL Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [agents/policy_gradient/learner.py](agents/policy_gradient/learner.py)
- [mujoco/what_matters_in_on_policy_rl.ipynb](mujoco/what_matters_in_on_policy_rl.ipynb)

</details>



## Purpose and Scope

This document describes the analysis tools and methodologies used for evaluating on-policy reinforcement learning algorithms in the SEED RL framework. The primary focus is on the analysis notebook `mujoco/what_matters_in_on_policy_rl.ipynb`, which implements visualization and statistical tools for analyzing experimental data from the paper "[What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study](https://arxiv.org/abs/2006.05990)". This page covers how to interpret and use the notebook to understand performance characteristics of on-policy RL algorithms in SEED.

For information about the actual implementation of on-policy algorithms, see [V-trace Algorithm](#3.1) and [Reinforcement Learning Algorithms](#3).

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:1-15]()

## Analysis Framework Overview

The notebook provides tools for analyzing large-scale experiment results across multiple environments, algorithms, and hyperparameter configurations. It focuses on answering the question: which components and design choices matter most for on-policy RL performance?

### Experiment Structure and Data Flow

```mermaid
flowchart TD
    subgraph "Experimental Process"
        direction LR
        ExpDesign["Experiment Design"]
        Training["Policy Gradient Training"]
        DataCollection["Result Collection"]
        Analysis["Performance Analysis"]
        Visualize["Visualization"]
        
        ExpDesign --> Training
        Training --> DataCollection
        DataCollection --> Analysis
        Analysis --> Visualize
    end
    
    subgraph "Analysis Components"
        DataLoader["Data Loading\nGCS Bucket"]
        PerformanceMetrics["Performance Metrics\n- 90th/95th/99th Percentiles\n- Training Curves"]
        FactorAnalysis["Factor Analysis\n- Algorithm Components\n- Hyperparameters"]
        StatisticalTesting["Statistical Analysis\n- Confidence Intervals\n- Correlation"]
        
        DataLoader --> PerformanceMetrics
        PerformanceMetrics --> FactorAnalysis
        PerformanceMetrics --> StatisticalTesting
    end
    
    DataCollection --> DataLoader
```

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:8-14](), [mujoco/what_matters_in_on_policy_rl.ipynb:52-83]()

## Data Structure and Loading

The analysis notebook loads experimental data from a Google Cloud Storage bucket. The data represents thousands of training runs across multiple MuJoCo environments (HalfCheetah-v1, Hopper-v1, Walker2d-v1, Ant-v1, Humanoid-v1) with systematic variations in algorithm design and hyperparameters.

```mermaid
classDiagram
    class ExperimentData {
        environment_name: string
        hyperparameters: dict
        evaluation_metrics: Series
        training_curve: Series
        wid: int
    }
    
    class AnalysisFramework {
        load_data()
        compute_statistics()
        generate_plots()
        analyze_factors()
    }
    
    ExperimentData "many" --> AnalysisFramework: analyzed by
```

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:64-83]()

## Analysis Methods

The notebook implements several analysis methods to evaluate on-policy RL performance:

1. **Performance Percentiles**: Computing performance distributions across different algorithm configurations using 90th, 95th, and 99th percentiles
2. **Confidence Intervals**: Calculating binomial-based confidence intervals for robust comparison
3. **Factor Analysis**: Systematically examining the impact of individual algorithm components and hyperparameters
4. **Training Curve Analysis**: Comparing learning dynamics across different configurations

### Key Analysis Functions

| Function | Purpose |
|----------|---------|
| `primary_plot95` | Generates overall performance summary across environments |
| `plot95` | Creates plots of performance conditioned on specific hyperparameters |
| `plot_top_90` | Analyzes distribution of hyperparameter values in top-performing configurations |
| `plot_training_curves` | Compares learning curves across configurations |
| `plot95correlation` | Examines interactions between pairs of hyperparameters |
| `plot_ecdf_curves` | Creates empirical cumulative distribution function plots |

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:336-355](), [mujoco/what_matters_in_on_policy_rl.ipynb:405-455](), [mujoco/what_matters_in_on_policy_rl.ipynb:458-528]()

## Key Parameters Analyzed

The notebook analyzes the impact of various on-policy RL design choices, including:

### Policy Losses

The analysis covers multiple policy gradient loss functions implemented in SEED RL:

```mermaid
flowchart TD
    subgraph "Policy Losses"
        direction LR
        PPO["PPO\n(Proximal Policy Optimization)"]
        VTrace["V-trace"]
        VMPO["V-MPO"]
        AWR["AWR\n(Advantage-Weighted Regression)"]
        RPA["RPA\n(Repeat Positive Advantages)"]
    end
    
    subgraph "Implementation in SEED RL"
        PolicyLosses["policy_losses.py"]
        GeneralizedLoss["generalized_onpolicy_loss.py"]
        LearnerConfig["learner_config.py"]
        
        PolicyLosses --> GeneralizedLoss
        GeneralizedLoss --> LearnerConfig
    end
    
    PPO --> PolicyLosses
    VTrace --> PolicyLosses
    VMPO --> PolicyLosses
    AWR --> PolicyLosses
    RPA --> PolicyLosses
```

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:101-107](), [agents/policy_gradient/learner.py:33-36]()

### Advantage Estimation

The analysis examines different advantage estimation methods:

| Method | Parameters Analyzed |
|--------|---------------------|
| GAE (Generalized Advantage Estimation) | `gae_lambda` |
| n-step | `n` |
| V-trace advantage | `lambda`, `max_importance_weight` |

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:126-132](), [agents/policy_gradient/learner.py:31-32]()

### Neural Network Architecture

The analysis covers various neural network architecture decisions:

- Shared vs. separate policy and value networks
- Network width and depth
- Activation functions
- Weight initialization methods
- Action distribution parameterization

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:162-199]()

### Optimization

Optimization parameters analyzed include:

- Optimizer choice (Adam, RMSprop)
- Learning rate
- Batch handling methods
- Normalization techniques
- Gradient clipping

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:150-161](), [agents/policy_gradient/learner.py:246-254]()

## Implementation Connection to Policy Gradient Learner

The notebook analysis connects to the on-policy implementation in SEED RL, which is primarily defined in the `policy_gradient` module:

```mermaid
flowchart TD
    subgraph "On-Policy Analysis Notebook"
        AnalyzeFunction["analyze_parameters()"]
        PlotFunction["plot_performance()"]
        StatisticsFunction["compute_statistics()"]
    end
    
    subgraph "SEED RL Implementation"
        Learner["Learner Class"]
        LossFn["GeneralizedOnPolicyLoss"]
        Advantages["Advantage Estimators"]
        PolicyLosses["Policy Loss Functions"]
        Regularizers["Policy Regularizers"]
        
        Learner --> LossFn
        LossFn --> Advantages
        LossFn --> PolicyLosses
        LossFn --> Regularizers
    end
    
    AnalyzeFunction --> Learner
    PlotFunction --> LossFn
```

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:304-317](), [agents/policy_gradient/learner.py:100-217]()

## Key Findings Visualizations

The notebook allows for systematic visualization of algorithm performance. Here are the types of visualizations it produces:

### Performance Distribution

Bar charts showing the 95th percentile performance across different environments for various algorithm components.

### Hyperparameter Sensitivity 

Visualizations of performance conditioned on specific hyperparameter values, helping identify optimal ranges.

### Training Dynamics

Comparison of learning curves for different algorithm configurations, showing mean performance for overall population, top 10%, top 5%, and top 1% of configurations.

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:694-716](), [mujoco/what_matters_in_on_policy_rl.ipynb:336-355]()

## Using the Notebook

The notebook follows this workflow:

1. Authenticate to access data from Google Cloud Storage
2. Load experimental data (pre-generated from large-scale training runs)
3. Process and organize the data for analysis
4. Generate visualizations for different analysis dimensions
5. Produce statistical summaries and reports

To run your own analysis, you would:

1. Modify the parameters being analyzed (if needed)
2. Adjust the visualization settings
3. Run the cells to produce the desired analysis

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:18-28](), [mujoco/what_matters_in_on_policy_rl.ipynb:51-63]()

## Connection to On-Policy RL Implementation

The core on-policy RL implementation in SEED is found in the `policy_gradient/learner.py` file, which defines the `Learner` class. This class implements the distributed training of on-policy RL algorithms with the following key components:

1. **Training and Inference Agents**: Separate model instances for collecting experience and training
2. **Loss Function**: The flexible `GeneralizedOnPolicyLoss` which can be configured for different algorithms
3. **Training Loop**: Implementation of PPO-style training with epochs and batches
4. **Unroll Store**: Collection and management of environment trajectories
5. **Distributed Communication**: Using gRPC for actor-learner communication

The `minimize` method in the `Learner` class implements the key PPO training step using the `ppo_training_step` utility function, which processes batches of experience data through multiple optimization epochs.

Sources: [agents/policy_gradient/learner.py:838-889]()

## Summary

The On-Policy RL Analysis notebook provides a comprehensive toolkit for examining the performance characteristics of on-policy reinforcement learning algorithms in SEED RL. It allows researchers to understand which components and hyperparameters have the greatest impact on algorithm performance across different environments, providing valuable insights for algorithm design and tuning.

The analysis reveals the relative importance of different design choices like policy loss functions, neural network architectures, and optimization strategies, helping guide the development of more efficient and effective on-policy RL algorithms.

Sources: [mujoco/what_matters_in_on_policy_rl.ipynb:1-15](), [agents/policy_gradient/learner.py:15-17]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/r2d2/learner_test.py](agents/r2d2/learner_test.py)
- [atari/environment_test.py](atari/environment_test.py)
- [atari/networks.py](atari/networks.py)
- [atari/networks_test.py](atari/networks_test.py)
- [common/normalizer.py](common/normalizer.py)
- [dmlab/environment_test.py](dmlab/environment_test.py)
- [football/environment_test.py](football/environment_test.py)
- [tests/normalizer_test.py](tests/normalizer_test.py)
- [tests/utils_test.py](tests/utils_test.py)

</details>



This page documents the testing and validation framework used in SEED RL. It explains how the codebase ensures correctness through unit tests, component validation, and system verification for both core utilities and environment-specific implementations.

## Overview of Testing Framework

SEED RL uses TensorFlow's built-in test framework (`tf.test`) to validate its components. The testing strategy follows a hierarchical approach from testing low-level utilities to validating complete agent-environment interactions.

```mermaid
flowchart TD
    subgraph "Testing Hierarchy"
        direction TB
        L1["Unit Tests"]
        L2["Component Tests"] 
        L3["Integration Tests"]
        L4["Environment Tests"]
        
        L1 --> L2
        L2 --> L3
        L3 --> L4
    end
    
    subgraph "Test Categories"
        U1["Core Utilities"]
        U2["Normalization"]
        U3["Neural Networks"]
        U4["RL Algorithms"]
        U5["Environments"]
    end
    
    L1 --- U1
    L2 --- U2
    L2 --- U3
    L3 --- U4
    L4 --- U5
```

Sources: [tests/utils_test.py](), [tests/normalizer_test.py](), [atari/networks_test.py](), [agents/r2d2/learner_test.py]()

## Core Utilities Testing

The foundation of SEED RL's testing is the validation of core utilities and data structures that support the distributed RL architecture.

```mermaid
classDiagram
    class UnrollStoreTest {
        +test_duplicate_actor_id()
        +test_full()
        +test_structure()
        +test_overlap_2()
    }
    
    class PrioritizedReplayTest {
        +test_simple()
        +test_nests()
        +test_update_priorities()
        +test_initial_priorities()
        +test_importance_sampling_weights1()
        +test_importance_sampling_weights2()
    }
    
    class HindsightExperienceReplayTest {
        +test_subsampling()
        +test_goal_substitution()
    }
    
    class TPUEncodeTest {
        +test_simple()
        +test_dataset()
        +test_strategy()
    }
    
    class NonDyingEnvsTest {
        +test_basic()
        +test_has_resets()
        +test_has_dying_env()
        +test_repeated_dying_envs()
        +test_multiple_new_transitions()
    }
```

Sources: [tests/utils_test.py:26-67](), [tests/utils_test.py:70-272](), [tests/utils_test.py:274-287](), [tests/utils_test.py:289-302](), [tests/utils_test.py:304-405](), [tests/utils_test.py:410-485](), [tests/utils_test.py:487-566]()

### UnrollStore Testing

The `UnrollStore` class is critical for managing experience data in SEED RL. Its tests verify:

1. Detection of duplicate actor IDs
2. Correct accumulation of experience data
3. Proper structuring of nested data
4. Handling of overlapping experiences

The tests ensure that experience collection is reliable, which is fundamental for correct learning.

Sources: [tests/utils_test.py:70-272]()

### Prioritized Replay Testing

Tests for the `PrioritizedReplay` class validate:

1. Insertion and sampling mechanics
2. Handling of nested data structures
3. Priority updates that affect sampling probabilities
4. Importance sampling weight calculations

These tests are crucial for ensuring proper implementation of prioritized experience replay, which significantly impacts learning efficiency in algorithms like R2D2.

Sources: [tests/utils_test.py:304-405]()

### TPU Support Testing

SEED RL heavily utilizes TPUs for training, and the `TPUEncodeTest` class ensures that tensor encoding and decoding work correctly across TPU devices. The tests specifically verify:

1. Basic encoding/decoding of tensor data
2. Integration with TensorFlow datasets
3. Compatibility with TPU distribution strategies

Sources: [tests/utils_test.py:487-566]()

## Observation Processing and Normalization

Proper preprocessing of observations is critical for stable learning in reinforcement learning algorithms.

```mermaid
flowchart TD
    subgraph "Normalizer Testing"
        direction TB
        NT1["Normalization Statistics"]
        NT2["Multi-Replica Normalization"]
        NT3["Test on TPU"]
    end
    
    subgraph "Frame Stacking Testing"
        direction TB
        FS1["Stack Frames Basic"]
        FS2["Stack Frames with Done Signal"]
        FS3["Unrolling Cell"]
    end
    
    NT1 --> NT2 --> NT3
    FS1 --> FS2 --> FS3
```

Sources: [tests/normalizer_test.py](), [atari/networks_test.py]()

### Observation Normalization

The `Normalizer` class is tested to ensure it:

1. Correctly computes running statistics (mean and standard deviation)
2. Properly normalizes input data
3. Works across multiple TPU replicas

Normalization is important for ensuring that neural networks receive observations in a consistent range, improving training stability.

```python
# Example assertion from normalization test
tf.debugging.assert_near(tf.reduce_mean(normalized, axis=0),
                         tf.zeros(32),
                         atol=1e-4)
tf.debugging.assert_near(tf.math.reduce_std(normalized, axis=0),
                         tf.ones(32),
                         atol=1e-4)
```

Sources: [tests/normalizer_test.py:24-36](), [tests/normalizer_test.py:37-70]()

### Frame Stacking

Frame stacking tests ensure that temporal information is correctly preserved, especially for visual observations in environments like Atari:

1. Proper stacking of consecutive frames
2. Correct handling of episode boundaries (done signals)
3. Time-sequence unrolling with recurrent cells

Validating frame stacking is particularly important for algorithms that rely on implicit temporal information in the observations.

Sources: [atari/networks_test.py:40-185](), [atari/networks_test.py:186-248]()

## Algorithm-Specific Testing

SEED RL implements several reinforcement learning algorithms, each with specific testing requirements.

```mermaid
classDiagram
    class R2D2LearnerTest {
        +test_apply_epsilon_greedy()
        +test_get_envs_epsilon()
        +test_compute_loss_basic()
        +test_value_function_rescaling()
        +test_n_step_bellman_target_one_step()
        +test_n_step_bellman_target_one_step_with_done()
        +test_n_step_bellman_target_two_steps()
        +test_n_step_bellman_target_three_steps_done()
    }
```

Sources: [agents/r2d2/learner_test.py]()

### R2D2 Algorithm Testing

Tests for the R2D2 algorithm focus on critical components:

1. Epsilon-greedy exploration strategy with appropriate decay
2. Value function rescaling for numerical stability
3. N-step Bellman target computation for temporal difference learning
4. Loss function calculation

These tests ensure that the algorithm's mathematical foundation is correctly implemented, which is essential for learning optimal policies.

For example, the n-step Bellman target tests verify bootstrapping calculations with varying horizons:

```python
# Validating n-step targets with episode termination
targets = tf.function(learner.n_step_bellman_target)(
    rewards=np.array([[1., 2., 3., 4., 5., 6., 7.]], np.float32).T,
    done=np.array([[False, False, False, True, False, False, False]]).T,
    q_target=np.array([[100, 200, 300, 400, 500, 600, 700]], np.float32).T,
    gamma=0.9,
    n_steps=3)
```

Sources: [agents/r2d2/learner_test.py:32-59](), [agents/r2d2/learner_test.py:60-72](), [agents/r2d2/learner_test.py:96-113](), [agents/r2d2/learner_test.py:114-141](), [agents/r2d2/learner_test.py:142-199]()

## Environment Testing

SEED RL supports multiple environments (Atari, DeepMind Lab, Google Research Football), and each has basic integration tests to ensure proper functionality.

```mermaid
flowchart LR
    subgraph "Environment Testing"
        direction TB
        E1["Create Environment"]
        E2["Reset Environment"]
        E3["Step Environment"]
        E4["Close Environment"]
        
        E1 --> E2 --> E3 --> E4
    end
    
    subgraph "Supported Environments"
        direction TB
        Atari["Atari"]
        DMLab["DeepMind Lab"]
        Football["Google Research Football"]
        
        Atari --- DMLab --- Football
    end
    
    E1 --> Atari
    E1 --> DMLab
    E1 --> Football
```

Sources: [atari/environment_test.py](), [dmlab/environment_test.py](), [football/environment_test.py]()

Environment tests follow a standard pattern across all supported environments:

1. Create the environment
2. Reset to initialize state
3. Perform a step with a dummy action
4. Close the environment

These basic tests ensure that environment interfaces are working correctly and that the environment integration with the agent architecture is functional.

Sources: [atari/environment_test.py:26-32](), [dmlab/environment_test.py:26-33](), [football/environment_test.py:26-30]()

## TPU Testing Infrastructure

SEED RL is designed for distributed training on TPUs, and several test components specifically validate TPU compatibility.

```mermaid
flowchart TD
    subgraph "TPU Test Components"
        direction TB
        Encode["TPU Encoding/Decoding"]
        Distribute["Distribution Strategies"]
        Minimize["Optimization"]
        Normalize["Multi-Replica Normalization"]
    end
    
    subgraph "TPU-Specific Code Paths"
        direction TB
        NormAcc["Normalizer Accumulators"]
        ReplicaSync["Cross-Replica Synchronization"]
        DeviceAssign["Device Assignment"]
    end
    
    Encode --> NormAcc
    Distribute --> ReplicaSync
    Minimize --> DeviceAssign
    Normalize --> ReplicaSync
```

Sources: [tests/utils_test.py:487-566](), [tests/utils_test.py:609-651](), [tests/normalizer_test.py:37-70]()

The TPU testing focuses on:

1. Proper encoding and decoding of tensor data types not natively supported on TPUs
2. Correct functioning of distribution strategies for parallel computation
3. Appropriate synchronization between replicas
4. Gradient calculation and application across multiple TPU cores

This ensures that the distributed architecture works efficiently on TPU hardware, which is a key performance feature of SEED RL.

Sources: [tests/utils_test.py:487-566](), [tests/normalizer_test.py:37-70]()

## Test Execution Workflow

The testing workflow in SEED RL follows standard TensorFlow testing patterns, using the `tf.test` framework.

```mermaid
sequenceDiagram
    participant TestRunner as "Test Runner"
    participant TestModule as "Test Module"
    participant Component as "SEED RL Component"
    participant TFTest as "tf.test Framework"
    
    TestRunner->>TestModule: Import test module
    TestModule->>TFTest: Register test cases
    TestRunner->>TFTest: Run tests
    
    loop For each test case
        TFTest->>TestModule: Call test method
        TestModule->>Component: Create and configure component
        TestModule->>Component: Execute test operations
        Component-->>TestModule: Return results
        TestModule->>TFTest: Make assertions
        TFTest-->>TestModule: Report success/failure
    end
    
    TFTest-->>TestRunner: Return test results
```

Sources: [tests/utils_test.py:676-677](), [agents/r2d2/learner_test.py:201-202](), [tests/normalizer_test.py:73-74](), [atari/networks_test.py:250-251]()

## Summary

The testing and validation framework in SEED RL ensures correctness across multiple layers:

1. **Core utilities** are thoroughly tested to ensure reliable data handling
2. **Observation processing** components are validated for consistent preprocessing
3. **Algorithm implementations** are tested for mathematical correctness
4. **Environment integrations** are verified for proper interaction
5. **TPU compatibility** is ensured through specialized tests

This comprehensive testing approach helps maintain the reliability and performance of the SEED RL framework across different environments and algorithm implementations.