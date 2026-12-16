<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/seed_rl · page 1 SEED RL Overview · fetched 2026-11-24 -->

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

