<!-- source: DeepWiki mcp.deepwiki.com · repo denisyarats/pytorch_sac · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/dm_control.png](figures/dm_control.png)

</details>



This document provides a technical overview of the PyTorch Soft Actor-Critic (SAC) implementation developed by Denis Yarats and Ilya Kostrikov. This implementation offers a clean, modular codebase for training SAC agents on continuous control tasks from the DeepMind Control Suite.

For specific installation instructions, see [Installation & Setup](#1.1). For performance benchmarks, see [Results & Benchmarks](#1.2).

## What is Soft Actor-Critic?

Soft Actor-Critic is an off-policy maximum entropy deep reinforcement learning algorithm designed for continuous action spaces. Key characteristics include:

- Off-policy learning with a replay buffer
- Entropy maximization for exploration and robustness
- Automatic temperature (entropy coefficient) tuning
- Twin critic networks to mitigate overestimation bias
- Continuous action space with diagonal Gaussian policy

The algorithm forms the theoretical foundation for this implementation, as described in the paper "Soft Actor-Critic: Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor" (Haarnoja et al., 2018).

Sources: [README.md:3-3]()

## System Architecture

The implementation follows a modular design with clearly separated components:

```mermaid
graph TD
    subgraph "Core Components"
        Train["train.py - Training Loop"]
        SACAgent["agent/sac.py - SAC Agent"]
        Environment["DMC Environment"]
        Logger["logger.py - Logging"]
        ReplayBuffer["replay_buffer.py"]
        VideoRecorder["video.py"]
    end
    
    subgraph "Agent Components"
        Actor["actor.py - DiagGaussianActor"]
        Critic["critic.py - DoubleQCritic"]
    end
    
    subgraph "Configuration"
        HydraConfig["Hydra Configuration System"]
    end
    
    Train -->|"instantiates"| SACAgent
    Train -->|"creates"| Environment
    Train -->|"manages"| ReplayBuffer
    Train -->|"records with"| Logger
    Train -->|"records with"| VideoRecorder
    
    SACAgent -->|"contains"| Actor
    SACAgent -->|"contains"| Critic
    
    HydraConfig -->|"configures"| Train
    HydraConfig -->|"configures"| SACAgent
```

Sources: [README.md:1-3]()

## Key Components

### Training Loop

The training process is implemented in `train.py` and follows these steps:

1. Create environment and agent
2. Initialize replay buffer
3. Seed the buffer with random actions
4. Main training loop:
   - Select actions via the agent
   - Step the environment
   - Store experiences in the buffer
   - Update agent networks
   - Periodically evaluate performance

```mermaid
flowchart TD
    Start["Training Start"] --> Initialize["Initialize Environment & Agent"]
    Initialize --> SeedPhase["Seed Buffer with Random Actions"]
    SeedPhase --> TrainLoop["Main Training Loop"]
    
    subgraph "Training Loop"
        Action["Select Action"]
        Step["Step Environment"]
        Store["Store Experience"]
        Update["Update Networks"]
        Evaluate["Periodic Evaluation"]
        
        Action --> Step --> Store --> Update
        Update -->|"Every eval_frequency steps"| Evaluate
        Evaluate --> Action
    end
    
    TrainLoop --> End["Training Complete"]
```

### SAC Agent

The SAC agent (`agent/sac.py`) is the core implementation of the algorithm and consists of:

- Actor network (`DiagGaussianActor`) that outputs a diagonal Gaussian distribution
- Critic network (`DoubleQCritic`) implementing twin Q-networks
- Temperature parameter (α) with automatic tuning
- Update mechanisms for all networks including target networks

```mermaid
graph TD
    subgraph "SACAgent"
        Agent["SACAgent Class"]
        
        subgraph "Networks"
            Actor["DiagGaussianActor"]
            Critic["DoubleQCritic"]
            Target["Target Q-Networks"]
        end
        
        Parameters["Temperature α"]
        
        Agent -->|"contains"| Actor
        Agent -->|"contains"| Critic
        Agent -->|"contains"| Target
        Agent -->|"tunes"| Parameters
        
        Actor -->|"outputs"| Policy["Gaussian Policy"]
        Critic -->|"evaluates"| QValues["Q-Values"]
        Parameters -->|"controls"| Entropy["Entropy Bonus"]
    end
```

### Environment Integration

The system integrates with the DeepMind Control Suite, a collection of continuous control tasks. The environment provides states and rewards, and accepts continuous actions from the agent.

For detailed information on environment integration, see [Environment Integration](#2.3).

### Configuration System

Hydra is used for managing configurations, with separate configuration files for:
- Training parameters
- Agent hyperparameters
- Environment settings

For more details on configuration, see [Configuration](#5).

## Training Workflow

The complete training workflow illustrates how data flows through the system:

```mermaid
flowchart LR
    Environment -->|"States"| Agent
    Agent -->|"Actions"| Environment
    Environment -->|"Rewards, Next States"| ReplayBuffer
    
    ReplayBuffer -->|"Experience Batches"| Agent
    Agent -->|"Updates"| Networks["Actor & Critic Networks"]
    
    Agent -->|"Performance Metrics"| Logger
    Environment -->|"Episode Frames"| VideoRecorder
    
    Logger -->|"Logs"| Storage["TensorBoard & CSV Files"]
    VideoRecorder -->|"Videos"| Storage
```

## Getting Started

To train an SAC agent on a task like "cheetah run":

```
python train.py env=cheetah_run
```

This creates an `exp` folder containing logs, TensorBoard data, and evaluation videos.

To monitor training:

```
tensorboard --logdir exp
```

For detailed installation instructions, see [Installation & Setup](#1.1).

Sources: [README.md:17-32]()

## Performance

The implementation has been benchmarked against D4PG on the DeepMind Control Suite, demonstrating competitive performance with fixed hyperparameters across tasks.

For detailed benchmarking results, see [Results & Benchmarks](#1.2).

Sources: [README.md:34-36]()

---

