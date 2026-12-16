<!-- source: DeepWiki mcp.deepwiki.com · repo denisyarats/pytorch_sac · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/sac.py](agent/sac.py)
- [train.py](train.py)

</details>



This document provides a high-level overview of the PyTorch Soft Actor-Critic (SAC) implementation's architecture and core components. It outlines the main system components, their relationships, and how they work together during the training and evaluation processes. For detailed information about the SAC algorithm implementation, see [SAC Algorithm Implementation](#2.2).

## Overview

The PyTorch SAC implementation follows a modular design that separates concerns between environment interaction, agent learning, data management, and logging. This architecture enables efficient experimentation while maintaining code readability and extensibility.

```mermaid
graph TD
    subgraph "Core Components"
        Train["Workspace Class (train.py)"]
        SACAgent["SACAgent (agent/sac.py)"]
        Environment["DMC Environment"]
        ReplayBuffer["ReplayBuffer"]
        Logger["Logger"]
        VideoRecorder["VideoRecorder"]
    end
    
    Train -->|"instantiates"| SACAgent
    Train -->|"creates"| Environment
    Train -->|"manages"| ReplayBuffer
    Train -->|"uses"| Logger
    Train -->|"uses"| VideoRecorder
    
    SACAgent -->|"selects actions for"| Environment
    Environment -->|"provides states/rewards"| ReplayBuffer
    ReplayBuffer -->|"provides training batches"| SACAgent
    SACAgent -->|"sends metrics"| Logger
    Environment -->|"renders frames"| VideoRecorder
```

Sources: [train.py:42-155](), [agent/sac.py:13-144]()

## Component Hierarchy

The implementation follows a clear hierarchical structure with the `Workspace` class as the top-level component that orchestrates all other components.

```mermaid
graph TB
    subgraph "Component Hierarchy"
        Workspace["Workspace"]
        SACAgent["SACAgent"]
        Actor["DiagGaussianActor"]
        Critic["DoubleQCritic"]
        CriticTarget["Target Critic Networks"]
        ReplayBuffer["ReplayBuffer"]
        Logger["Logger"]
        VideoRecorder["VideoRecorder"]
        Environment["DMC Environment"]
    end
    
    Workspace --> SACAgent
    Workspace --> ReplayBuffer
    Workspace --> Logger
    Workspace --> VideoRecorder
    Workspace --> Environment
    
    SACAgent --> Actor
    SACAgent --> Critic
    SACAgent --> CriticTarget
```

Sources: [train.py:42-73](), [agent/sac.py:13-37]()

## Component Details

### Workspace Class

The `Workspace` class in `train.py` serves as the central orchestrator for the entire system. It initializes all components and manages the training process:

1. **Initialization**: Creates the environment, agent, replay buffer, logger, and video recorder
2. **Training Loop**: Manages environment interactions, agent updates, and evaluation
3. **Evaluation**: Periodically evaluates the agent's performance

```mermaid
classDiagram
    class Workspace {
        +work_dir: str
        +cfg: ConfigObject
        +logger: Logger
        +device: torch.device
        +env: Environment
        +agent: SACAgent
        +replay_buffer: ReplayBuffer
        +video_recorder: VideoRecorder
        +step: int
        +__init__(cfg)
        +evaluate()
        +run()
    }
```

Sources: [train.py:42-150]()

### SAC Agent

The `SACAgent` class in `agent/sac.py` implements the Soft Actor-Critic algorithm:

1. **Networks**: Manages actor, critic, and target critic networks
2. **Temperature Parameter**: Controls the entropy regularization
3. **Optimizers**: Contains optimizers for all trainable components
4. **Update Logic**: Implements the SAC update equations

```mermaid
classDiagram
    class SACAgent {
        +actor: DiagGaussianActor
        +critic: DoubleQCritic
        +critic_target: DoubleQCritic
        +log_alpha: torch.Tensor
        +target_entropy: float
        +actor_optimizer: Optimizer
        +critic_optimizer: Optimizer
        +log_alpha_optimizer: Optimizer
        +train(training)
        +act(obs, sample)
        +update_critic(obs, action, reward, next_obs, not_done, logger, step)
        +update_actor_and_alpha(obs, logger, step)
        +update(replay_buffer, logger, step)
    }
```

Sources: [agent/sac.py:13-144]()

## Data Flow Architecture

The data flow during training follows a clear pattern:

```mermaid
flowchart LR
    subgraph "Training Data Flow"
        Agent["SACAgent"]
        Env["Environment"]
        Buffer["ReplayBuffer"]
        Logger["Logger"]
        
        Env -->|"observation"| Agent
        Agent -->|"action"| Env
        Env -->|"next_obs, reward"| Buffer
        Buffer -->|"batch data"| Agent
        Agent -->|"metrics"| Logger
    end
```

Sources: [train.py:97-149](), [agent/sac.py:130-144]()

## Training Process

The training process follows a typical reinforcement learning pattern with some SAC-specific additions:

```mermaid
flowchart TD
    Start([Start Training]) --> Init[Initialize Components]
    Init --> SeedPhase[Collect Random Experiences]
    SeedPhase --> MainLoop{Training Loop}
    
    MainLoop -->|"Each Step"| SelectAction[Agent Selects Action]
    SelectAction --> StepEnv[Step Environment]
    StepEnv --> StoreExp[Store Experience in Buffer]
    
    StoreExp --> UpdateCheck{Update Step?}
    UpdateCheck -->|"Yes"| UpdateAgent[Update Agent Networks]
    UpdateCheck -->|"No"| MainLoop
    UpdateAgent --> EvalCheck{Evaluation Step?}
    
    EvalCheck -->|"Yes"| Evaluate[Run Evaluation Episodes]
    EvalCheck -->|"No"| MainLoop
    Evaluate --> MainLoop
    
    MainLoop -->|"Done"| End([Training Complete])
```

Sources: [train.py:97-149]()

## Update Mechanism

The SAC update mechanism follows a specific sequence of updates:

```mermaid
flowchart TD
    Start([Begin Update]) --> SampleBatch[Sample Batch from Replay Buffer]
    SampleBatch --> UpdateCritic[Update Critic Networks]
    UpdateCritic --> ActorCheck{Actor Update Step?}
    
    ActorCheck -->|"Yes"| UpdateActor[Update Actor Network]
    UpdateActor --> UpdateAlpha[Update Temperature Parameter]
    
    ActorCheck -->|"No"| TargetCheck
    UpdateAlpha --> TargetCheck{Target Update Step?}
    
    TargetCheck -->|"Yes"| UpdateTarget[Soft Update Target Networks]
    TargetCheck -->|"No"| End
    UpdateTarget --> End([End Update])
```

Sources: [agent/sac.py:130-144]()

## Component Interactions

The following diagram illustrates the key interactions between components during training:

```mermaid
sequenceDiagram
    participant Workspace
    participant Environment
    participant SACAgent
    participant ReplayBuffer
    participant Logger
    
    Workspace->>Environment: reset()
    Environment-->>Workspace: initial observation
    
    loop Training Loop
        alt Seed Phase
            Workspace->>Environment: Random action
        else Training Phase
            Workspace->>SACAgent: act(obs, sample=True)
            SACAgent-->>Workspace: action
        end
        
        Workspace->>Environment: step(action)
        Environment-->>Workspace: next_obs, reward, done
        Workspace->>ReplayBuffer: add(obs, action, reward, next_obs, done)
        
        alt Update Step
            Workspace->>SACAgent: update(replay_buffer, logger, step)
            SACAgent->>ReplayBuffer: sample(batch_size)
            ReplayBuffer-->>SACAgent: batch data
            SACAgent->>SACAgent: update_critic()
            SACAgent->>SACAgent: update_actor_and_alpha()
            SACAgent->>SACAgent: soft_update_target_networks()
            SACAgent->>Logger: log metrics
        end
        
        alt Evaluation Step
            Workspace->>Workspace: evaluate()
            Workspace->>Logger: log evaluation metrics
        end
    end
```

Sources: [train.py:75-149](), [agent/sac.py:130-144]()

## Configuration System

The implementation uses Hydra for configuration management. Key configuration files and their relationship to system components:

| Configuration File | Purpose | Components Affected |
|-------------------|---------|---------------------|
| config/train.yaml | Training parameters | Workspace, evaluation settings, logging |
| config/agent/sac.yaml | SAC agent parameters | SAC agent, actor, critic networks |

Sources: [train.py:152-155](), [agent/sac.py:15-29]()

## Technical Specifications

The SAC agent implementation includes several key technical details:

1. **Automatic entropy tuning** - The temperature parameter (alpha) is automatically adjusted
2. **Double Q-learning** - Uses two critic networks to mitigate overestimation bias
3. **Target networks** - Employs soft target updates for improved stability
4. **Reparameterization trick** - Uses the reparameterization trick for backpropagation through stochastic actions

For more detailed information about specific components:
- For details on the actor network, see [Actor Network](#3.1)
- For details on the critic network, see [Critic Network](#3.2)
- For details on the temperature parameter, see [Temperature Parameter](#3.3)
- For details on the replay buffer, see [Replay Buffer](#4.1)

Sources: [agent/sac.py:64-144]()

---

