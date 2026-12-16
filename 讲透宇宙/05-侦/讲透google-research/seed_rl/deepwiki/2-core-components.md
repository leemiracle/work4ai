<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/seed_rl · page 2 Core Components · fetched 2026-11-24 -->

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

