# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conda_env.yml](conda_env.yml)

</details>



This guide provides detailed instructions for setting up the PyTorch Soft Actor-Critic (SAC) implementation environment. It covers system requirements, installation steps, and verification procedures to ensure a working development environment. For information about running training processes, see [Training Process](#2.1).

## System Requirements

Before beginning the installation process, ensure your system meets the following requirements:

```mermaid
graph TD
    subgraph "Hardware Requirements"
        GPU["GPU with CUDA 9.2 Support"]
    end
    
    subgraph "Software Prerequisites"
        Conda["Anaconda/Miniconda"]
        Git["Git"]
        PythonKnowledge["Python Knowledge"]
    end
    
    GPU --> Installation["Installation Process"]
    Conda --> Installation
    Git --> Installation
    PythonKnowledge --> Installation
```

**Diagram: System Requirements for PyTorch SAC**

Sources: [README.md:17-22](), [conda_env.yml:1-17]()

### Hardware Requirements

* **GPU**: CUDA 9.2 compatible GPU
* **Memory**: Sufficient RAM for environment simulation (8GB+ recommended)
* **Storage**: Approximately 5GB for code, dependencies, and experiment outputs

### Software Prerequisites

* **Operating System**: Linux (recommended) or macOS
* **Package Management**: Anaconda or Miniconda
* **Version Control**: Git (for cloning repository and dependencies)

## Installation Procedure

Follow these step-by-step instructions to set up the PyTorch SAC implementation.

```mermaid
flowchart TD
    start["Start Installation"] --> clone["1. Clone Repository"]
    clone --> conda_env["2. Create Conda Environment"]
    conda_env --> activate_env["3. Activate Environment"]
    activate_env --> ready["4. Environment Ready"]
    
    subgraph "Key Dependencies Installed"
        python["Python 3.6"]
        pytorch["PyTorch"]
        cuda["CUDA Toolkit 9.2"]
        dm_control["DeepMind Control Suite"]
        dmc2gym["DMC2Gym"]
        hydra["Hydra 0.11"]
        tb["TensorBoard"]
    end
    
    conda_env --> python
    conda_env --> pytorch
    conda_env --> cuda
    conda_env --> dm_control
    conda_env --> dmc2gym
    conda_env --> hydra
    conda_env --> tb
```

**Diagram: Installation Process and Dependencies**

Sources: [README.md:17-22](), [conda_env.yml:3-17]()

### 1. Clone the Repository

```bash
git clone https://github.com/denisyarats/pytorch_sac.git
cd pytorch_sac
```

### 2. Create Conda Environment

The repository includes a `conda_env.yml` file that contains all necessary dependencies:

```bash
conda env create -f conda_env.yml
```

This command creates a conda environment named `pytorch_sac` with the following key components:

| Category | Components |
|----------|------------|
| **Core** | Python 3.6, PyTorch, CUDA Toolkit 9.2 |
| **RL Environment** | DeepMind Control Suite (dm_control), dmc2gym |
| **Configuration** | Hydra 0.11 branch |
| **Logging & Visualization** | TensorBoard, imageio, imageio-ffmpeg |
| **Utilities** | absl-py, pyparsing, termcolor |

Sources: [conda_env.yml:4-17]()

### 3. Activate the Environment

Once the environment is created, activate it using:

```bash
conda activate pytorch_sac
```

## Environment Components

The installation process sets up all necessary components that integrate with the PyTorch SAC system architecture.

```mermaid
graph TD
    subgraph "Installed Components"
        PyTorch["PyTorch Framework"]
        DMControl["DeepMind Control Suite"]
        DMC2Gym["DMC2Gym Wrapper"]
        Hydra["Hydra Configuration"]
        TensorBoard["TensorBoard Logging"]
    end
    
    subgraph "System Integration"
        SACAgent["agent/sac.py - SAC Agent"]
        Train["train.py - Training Loop"]
        Config["Configuration Files"]
        Logger["logger.py - Logging System"]
    end
    
    PyTorch --> SACAgent
    PyTorch --> Train
    DMControl --> DMC2Gym
    DMC2Gym --> Train
    Hydra --> Config
    Config --> Train
    TensorBoard --> Logger
    Logger --> Train
```

**Diagram: Integration of Installed Components with System Architecture**

Sources: [README.md:17-32](), [conda_env.yml:3-17]()

## Verification

After installation, verify your setup with these steps:

### 1. Verify Environment Activation

Confirm the environment is correctly activated:

```bash
conda env list
```

The `pytorch_sac` environment should be marked as active.

### 2. Verify CUDA Availability

Check that PyTorch recognizes your GPU:

```python
python -c "import torch; print('CUDA Available:', torch.cuda.is_available()); print('Device Count:', torch.cuda.device_count())"
```

This should show `CUDA Available: True` if your GPU is properly configured.

### 3. Run a Simple Training Test

To confirm the entire system works, run a short training session on a simple environment:

```bash
python train.py env=cheetah_run num_train_steps=1000
```

This will run a minimal training job and generate outputs in an `exp` folder, confirming that all components are functioning correctly.

Sources: [README.md:24-32]()

## Monitoring Training

After starting training, you can monitor progress using TensorBoard:

```bash
tensorboard --logdir exp
```

This command launches a TensorBoard server, allowing you to visualize training metrics through your web browser.

Sources: [README.md:29-32]()

## Common Issues

### CUDA Not Found

If PyTorch cannot detect your CUDA installation, ensure:
- Your CUDA drivers match the version specified (9.2)
- Your GPU is supported by CUDA 9.2
- The environment was activated properly

### DeepMind Control Suite Installation Failures

The DeepMind Control Suite has several system dependencies. If installation fails, you may need to install:
- OpenGL libraries (`apt-get install libgl1-mesa-glx`)
- MuJoCo dependencies (`apt-get install libosmesa6-dev`)

### Hydra Configuration Issues

If you encounter errors related to Hydra configuration:
- Confirm the Hydra installation from the 0.11 branch was successful
- Check that configuration files are in the expected location

## Next Steps

Once your environment is set up, you can:
- Run training with custom configurations
- Create your own environment wrappers
- Modify the SAC implementation

For details on the training process, see [Training Process](#2.1) and for information about the SAC algorithm implementation, see [SAC Algorithm Implementation](#2.2).

---

# Page: Results & Benchmarks

# Results & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/sac.csv](data/sac.csv)
- [figures/dm_control.png](figures/dm_control.png)

</details>



## Purpose and Scope

This document outlines the performance results and benchmarking methodology for the PyTorch SAC implementation. It explains how the implementation is evaluated on DeepMind Control Suite tasks and compares its performance to other state-of-the-art reinforcement learning algorithms, particularly D4PG (Distributed Distributional Deterministic Policy Gradients).

For details on the SAC algorithm implementation itself, see [SAC Algorithm Implementation](#2.2).

## Benchmarking Methodology

According to the project documentation, the PyTorch SAC implementation follows a rigorous benchmarking approach on the DeepMind Control Suite:

- Performance is averaged over 3 random seeds to account for variability
- Results are presented with 95% confidence intervals 
- Hyperparameters remain fixed across all tested tasks, demonstrating algorithm robustness
- Comparisons are made against D4PG results reported after 10^8 steps (from the original D4PG paper)

### Evaluation Process

The evaluation process is managed through the training loop in `train.py`, which periodically assesses agent performance:

```mermaid
flowchart TD
    A["train.py - Training Loop"] --> B["utils.make_env() - Environment Creation"]
    B --> C["agent/sac.py - SACAgent"]
    
    C --> D["Training Phase"]
    D --> E["Periodic Evaluation (every eval_frequency steps)"]
    
    E --> F["utils.evaluate() - Run Evaluation Episodes"]
    F --> G["video.py - VideoRecorder"]
    F --> H["logger.py - Log Metrics"]
    
    G --> I["Record First Evaluation Episode"]
    H --> J["Log Episode Returns"]
    
    I --> K["Save Videos to exp/videos/"]
    J --> L["Save Metrics to TensorBoard and CSV"]
```

Sources: [README.md:34-36]()

## Benchmark Results

The SAC implementation was extensively benchmarked on the DeepMind Control Suite, with results compared against D4PG as documented in the README. The results visualization is referenced as `figures/dm_control.png`.

Key findings from the benchmarking include:
- SAC demonstrates competitive or superior performance compared to D4PG across many tasks
- Results confirm SAC's sample efficiency, achieving strong performance with fewer environment interactions than D4PG's 10^8 steps
- Consistent performance across different tasks with fixed hyperparameters demonstrates the algorithm's robustness

### Evaluation Metrics Collection

The evaluation metrics are captured through a structured process:

```mermaid
graph TD
    subgraph "Performance Metrics Collection"
        Training["train.py - Training Loop"]
        Agent["agent/sac.py - SACAgent"]
        Environment["DeepMind Control Environment"]
        Evaluation["utils.evaluate() Function"]
        Logger["logger.py - Logger"]
        
        Training --> |"Periodic calls"| Evaluation
        Evaluation --> |"Uses"| Agent
        Evaluation --> |"Interacts with"| Environment
        Evaluation --> |"Records via"| Logger
        
        Environment --> |"States"| Agent
        Agent --> |"Actions"| Environment
        Environment --> |"Rewards"| Evaluation
        
        Logger --> |"Stores"| EpisodeReturns["Episode Returns"]
        Logger --> |"Stores"| TrainingMetrics["Training Metrics"]
    end
```

Sources: [README.md:34-36]()

## Benchmark Tasks

The benchmarking was performed on standard DeepMind Control Suite tasks, including:

| Task | Description |
|------|-------------|
| Cheetah Run | Control a cheetah robot to run forward |
| Walker Walk | Make a bipedal walker move forward |
| Ball In Cup Catch | Catch a ball in a cup |
| Fish Swim | Control a fish to swim in a desired direction |
| Walker Stand | Make a bipedal walker stand upright |
| Finger Spin | Spin an object using a finger |

Each task presents different challenges in continuous control and serves as a benchmark for algorithm performance.

Sources: [README.md:34-36]()

## Implementation Components Contributing to Performance

The SAC implementation's performance is influenced by several key components in the codebase:

```mermaid
flowchart TB
    subgraph "Key Performance Components"
        SAC["agent/sac.py - SACAgent"]
        Actor["agent/actor.py - DiagGaussianActor"]
        Critic["agent/critic.py - DoubleQCritic"]
        Buffer["replay_buffer.py - ReplayBuffer"]
        
        SAC --> |"Contains"| Actor
        SAC --> |"Contains"| Critic
        SAC --> |"Uses"| Buffer
        
        SAC --> AlphaTuning["Automatic Temperature (α) Tuning"]
        SAC --> TargetNetworks["Soft Target Network Updates"]
        Actor --> GaussianPolicy["Squashed Gaussian Policy"]
        Critic --> DoubleQ["Double Q-Learning Technique"]
        Buffer --> ExperienceReplay["Experience Replay Storage"]
    end
```

Sources: [README.md:3]()

## Performance Impact of Implementation Features

Several specific implementation details contribute to the strong benchmark performance:

| Feature | Implementation | Performance Impact |
|---------|----------------|-------------------|
| Double Q-Learning | `agent/critic.py` DoubleQCritic | Reduces overestimation bias in Q-values |
| Automatic Entropy Tuning | `agent/sac.py` update_alpha method | Optimizes exploration/exploitation balance |
| Target Network Updates | `agent/sac.py` _soft_update_targets method | Stabilizes training by reducing divergence |
| Replay Buffer | `replay_buffer.py` ReplayBuffer | Enables efficient sample utilization |
| Diagonal Gaussian Policy | `agent/actor.py` DiagGaussianActor | Provides effective exploration in continuous action spaces |

For more details on the temperature parameter implementation, see [Temperature Parameter](#3.3).

## Conclusion

The PyTorch SAC implementation demonstrates strong performance across a range of continuous control tasks in the DeepMind Control Suite. According to the benchmarking reported in the README, the implementation shows competitive or superior performance compared to D4PG, with results demonstrating the robustness of the algorithm across different environments while maintaining fixed hyperparameters.

The modular design of the codebase, with separate components for the actor, critic, replay buffer, and core SAC logic, contributes to the implementation's effectiveness while maintaining clarity and extensibility.

Sources: [README.md:34-36]()

---

# Page: System Architecture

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

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [replay_buffer.py](replay_buffer.py)
- [train.py](train.py)
- [video.py](video.py)

</details>



This document provides a detailed explanation of the training loop and how the Soft Actor-Critic (SAC) agent interacts with the environment in the PyTorch SAC implementation. The training process coordinates data collection, agent updates, and evaluation in a structured workflow.

For details on the specific SAC algorithm implementation, see [SAC Algorithm Implementation](#2.2). For information about environment integration, see [Environment Integration](#2.3).

## Training Components

The training process is implemented in the `Workspace` class in `train.py`, which orchestrates several key components:

```mermaid
graph TD
    subgraph "Training Components"
        Workspace["Workspace\n(Main training coordinator)"]
        Agent["SACAgent\n(Learning agent)"]
        Env["Environment\n(DeepMind Control Suite)"]
        ReplayBuffer["ReplayBuffer\n(Experience storage)"]
        Logger["Logger\n(Metrics tracking)"]
        VideoRecorder["VideoRecorder\n(Agent visualization)"]
    end
    
    Workspace --> Agent: "instantiates & updates"
    Workspace --> Env: "interacts with"
    Workspace --> ReplayBuffer: "stores transitions in"
    Workspace --> Logger: "records metrics via"
    Workspace --> VideoRecorder: "records episodes with"
    
    Agent <--> ReplayBuffer: "learns from samples"
    Env --> ReplayBuffer: "provides transitions"
    Agent --> Env: "selects actions for"
    Agent --> Logger: "reports performance metrics"
    Env --> VideoRecorder: "renders frames for"
```

Sources: [train.py:42-73]()

## Initialization Process

Before training begins, the `Workspace` initializes all necessary components:

```mermaid
sequenceDiagram
    participant Main as "Main Script"
    participant Workspace as "Workspace"
    participant Env as "Environment"
    participant Agent as "SAC Agent"
    participant Buffer as "Replay Buffer"
    participant Logger as "Logger"
    participant Video as "Video Recorder"
    
    Main->>Workspace: "create(cfg)"
    Workspace->>Logger: "initialize()"
    Workspace->>Env: "make_env(cfg)"
    Note over Env: "DeepMind Control environment created"
    Workspace->>Agent: "instantiate(cfg.agent)"
    Note over Agent: "SAC agent created with environment dimensions"
    Workspace->>Buffer: "initialize(obs_shape, action_shape, capacity)"
    Workspace->>Video: "initialize(work_dir)"
```

Sources: [train.py:42-73]()

## Training Loop Phases

The training process consists of three distinct phases:

1. **Seed Phase**: Initial collection of random experiences
2. **Main Training Loop**: Agent-driven data collection and learning
3. **Periodic Evaluation**: Assessment of agent performance

### Seed Phase

The seed phase populates the replay buffer with initial experiences using random actions before learning begins:

```mermaid
flowchart TD
    Start["Begin Seed Phase"] --> CheckStep{"step < num_seed_steps?"}
    CheckStep -->|"Yes"| RandomAction["Sample random action\nfrom action space"]
    RandomAction --> StepEnv["Step environment"]
    StepEnv --> StoreTransition["Store transition in replay buffer"]
    StoreTransition --> IncrementStep["Increment step counter"]
    IncrementStep --> CheckStep
    CheckStep -->|"No"| EndSeed["End Seed Phase\nBegin main training"]
```

Sources: [train.py:127-129](), [train.py:137-145]()

### Main Training Loop

After the seed phase, the agent enters the main training loop where it selects actions and learns from experiences:

```mermaid
flowchart TD
    Start["Begin Main Training"] --> AgentAction["Agent selects action\nwith exploration"]
    AgentAction --> UpdateAgent["Update agent networks\nusing replay buffer samples"]
    UpdateAgent --> StepEnv["Step environment with action"]
    StepEnv --> StoreTransition["Store transition in replay buffer"]
    StoreTransition --> CheckDone{"Episode done?"}
    CheckDone -->|"Yes"| ResetEnv["Reset environment\nLog episode results"]
    CheckDone -->|"No"| IncrementStep["Increment step counter"]
    ResetEnv --> CheckEval{"Evaluation time?\n(step % eval_frequency == 0)"}
    IncrementStep --> CheckTermination{"Training complete?\n(step >= num_train_steps)"}
    CheckEval -->|"Yes"| RunEval["Run evaluation episodes"]
    CheckEval -->|"No"| AgentAction
    RunEval --> AgentAction
    CheckTermination -->|"Yes"| End["End Training"]
    CheckTermination -->|"No"| AgentAction
```

Sources: [train.py:97-149]()

## Agent Update Process

During each step of the main training loop, the agent samples a batch of transitions from the replay buffer and updates its networks:

```mermaid
flowchart TD
    Start["Agent Update"] --> Sample["Sample batch from\nreplay buffer"]
    Sample --> UpdateCritic["Update critic networks\nCompute TD error"]
    UpdateCritic --> UpdateActor["Update actor network\nMaximize expected return"]
    UpdateActor --> UpdateAlpha["Update temperature parameter\n(if auto-tuning enabled)"]
    UpdateAlpha --> UpdateTargets["Soft update of\ntarget critic networks"]
```

Sources: [train.py:135]()

## Replay Buffer Operations

The replay buffer is a critical component that stores transitions and provides random batches for learning:

```mermaid
flowchart LR
    subgraph "ReplayBuffer"
        Add["add(obs, action, reward,\nnext_obs, done, done_no_max)"]
        Sample["sample(batch_size)"]
        Storage["Storage Arrays:\nobses, actions, rewards,\nnext_obses, not_dones"]
    end
    
    Env["Environment\nStep"] --> Add
    Add --> Storage
    Storage --> Sample
    Sample --> Agent["Agent\nUpdate"]
```

Sources: [replay_buffer.py:5-52](), [train.py:144-145]()

## Evaluation Process

Periodically, the agent is evaluated without exploration to assess its performance:

```mermaid
flowchart TD
    Start["Begin Evaluation"] --> ResetEnv["Reset environment"]
    ResetEnv --> InitVideo["Initialize video recorder\n(for first episode only)"]
    InitVideo --> Loop["Loop until episode ends"]
    Loop --> AgentAct["Agent selects action\n(without exploration)"]
    AgentAct --> StepEnv["Step environment"]
    StepEnv --> RecordVideo["Record frame for video"]
    RecordVideo --> AddReward["Accumulate episode reward"]
    AddReward --> CheckDone{"Episode done?"}
    CheckDone -->|"No"| AgentAct
    CheckDone -->|"Yes"| CheckMoreEpisodes{"More evaluation\nepisodes?"}
    CheckMoreEpisodes -->|"Yes"| ResetEnv
    CheckMoreEpisodes -->|"No"| SaveVideo["Save video\nLog average reward"]
```

Sources: [train.py:75-95](), [video.py:8-32]()

## Key Configuration Parameters

The training process is controlled by several important configuration parameters:

| Parameter | Description | Default | Impact |
|-----------|-------------|---------|--------|
| `num_seed_steps` | Initial random exploration steps | 1000 | Controls how much random data is collected before learning starts |
| `num_train_steps` | Total training steps | 1000000 | Determines the total duration of training |
| `eval_frequency` | Steps between evaluations | 10000 | Controls how often the agent is evaluated |
| `num_eval_episodes` | Number of episodes per evaluation | 10 | Affects the reliability of evaluation metrics |
| `replay_buffer_capacity` | Size of replay buffer | 1000000 | Determines how many transitions can be stored |
| `batch_size` | Batch size for updates | 256 | Affects learning stability and speed |

Sources: [train.py:97-100](), [train.py:110-112](), [train.py:127-136]()

## Data Flow During Training

The following diagram illustrates the flow of data through the system during training:

```mermaid
flowchart TD
    Env["Environment\n(DMC Suite)"] -->|"Observation (state)"| Agent
    Agent -->|"Action"| Env
    Env -->|"Reward, Next State, Done"| ReplayBuffer["Replay Buffer"]
    ReplayBuffer -->|"Batches of transitions"| Agent
    Agent -->|"Loss values, gradient updates"| Agent
    Agent -->|"Performance metrics"| Logger
    Env -->|"Render frames"| VideoRecorder
    VideoRecorder -->|"MP4 files"| Filesystem
    Logger -->|"Metrics"| TensorBoard
    Logger -->|"CSV data"| Filesystem
```

Sources: [train.py:97-149](), [replay_buffer.py:5-52]()

## Episode Lifecycle

Each training episode follows this lifecycle:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Agent as "SAC Agent"
    participant Buffer as "Replay Buffer"
    participant Logger as "Logger"
    
    Note over Env,Logger: Episode Start
    Env->>Env: reset()
    Agent->>Agent: reset()
    
    loop Until episode ends
        Agent->>Agent: act(obs, sample=True)
        Agent->>Env: step(action)
        Env->>Agent: next_obs, reward, done
        Agent->>Buffer: add(obs, action, reward, next_obs, done)
        Agent->>Agent: update(replay_buffer)
    end
    
    Note over Env,Logger: Episode End
    Logger->>Logger: log('episode_reward', reward)
    Logger->>Logger: log('duration', time)
```

Sources: [train.py:97-149]()

This documentation provides a detailed understanding of the training process implemented in the PyTorch SAC repository, covering the initialization, main training loop, agent update mechanism, and evaluation process.

---

# Page: SAC Algorithm Implementation

# SAC Algorithm Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/__init__.py](agent/__init__.py)
- [agent/sac.py](agent/sac.py)
- [config/agent/sac.yaml](config/agent/sac.yaml)

</details>



This document explains the implementation of the Soft Actor-Critic (SAC) algorithm in the PyTorch SAC repository. It covers the core algorithm logic, update mechanisms, and how various components interact to enable sample-efficient reinforcement learning. For information about the actor and critic network architectures, see [Actor Network](#3.1) and [Critic Network](#3.2). For details about the training process that uses this implementation, see [Training Process](#2.1).

## SAC Algorithm Overview

The Soft Actor-Critic algorithm is an off-policy, maximum entropy reinforcement learning algorithm that combines the benefits of both value-based and policy-based methods. This implementation follows the SAC paper with automatic temperature (entropy coefficient) adjustment.

### SAC Update Process

```mermaid
flowchart TD
    subgraph "SAC Update Flow"
        A["Sample Batch from Replay Buffer"] --> B["Update Critic Networks"]
        B --> C{"Update Actor?<br>(step % frequency == 0)"}
        C -->|"Yes"| D["Update Actor"]
        D --> E["Update Temperature (α)"]
        C -->|"No"| F
        E --> F{"Update Target Networks?<br>(step % frequency == 0)"}
        F -->|"Yes"| G["Soft Update Target Critic"]
        F -->|"No"| H["End Update"]
        G --> H
    end
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
```

Sources: [agent/sac.py:130-144]()

## SAC Agent Architecture

The SAC implementation is built as a class (`SACAgent`) that inherits from a base `Agent` class. It combines several neural networks and optimization processes to learn both a policy and value function.

### Core Components

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +reset()
        +train(training)
        +update(replay_buffer, logger, step)
        +act(obs, sample)
    }
    
    class SACAgent {
        -critic: DoubleQCritic
        -critic_target: DoubleQCritic
        -actor: DiagGaussianActor
        -log_alpha
        -action_range
        -discount
        -target_entropy
        -optimizers
        +train(training)
        +act(obs, sample)
        +update(replay_buffer, logger, step)
        -update_critic(...)
        -update_actor_and_alpha(...)
        +alpha: property
    }
    
    Agent <|-- SACAgent
    
    class DoubleQCritic {
        +forward(obs, action)
    }
    
    class DiagGaussianActor {
        +forward(obs)
    }
    
    SACAgent --> DoubleQCritic: contains
    SACAgent --> DiagGaussianActor: contains
```

Sources: [agent/sac.py:13-56](), [agent/__init__.py:4-19]()

### SAC Agent Initialization

The `SACAgent` is initialized with several parameters:
- Observation and action dimensions
- Action range for clamping actions
- Device for computation (CPU/GPU)
- Configuration for critic and actor networks
- Various hyperparameters for optimization

During initialization, the agent:
1. Creates critic and target critic networks (same architecture, but target network's weights are periodically updated)
2. Creates the actor network
3. Initializes the temperature parameter (alpha)
4. Sets up separate optimizers for the actor, critic, and temperature

Sources: [agent/sac.py:13-56](), [config/agent/sac.yaml:1-40]()

## Algorithm Implementation Details

### Action Selection

The `act` method implements the policy for selecting actions given an observation:

```mermaid
flowchart TD
    A["act(obs, sample)"] --> B["Convert obs to tensor"]
    B --> C["Pass through actor network"]
    C --> D{"sample parameter?"}
    D -->|"True"| E["Sample from distribution"]
    D -->|"False"| F["Take mean of distribution"]
    E --> G["Clamp action to range"]
    F --> G
    G --> H["Return numpy array"]

    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
```

This method implements the stochastic policy during training (when `sample=True`) and the deterministic policy during evaluation (when `sample=False`).

Sources: [agent/sac.py:68-75]()

### Critic Update Process

The critic update is a key part of the SAC algorithm:

```mermaid
flowchart TD
    A["update_critic(obs, action, reward, next_obs, not_done, ...)"] --> B["Get next action from actor"]
    B --> C["Calculate log probability"]
    C --> D["Get Q-values from target critics"]
    D --> E["Calculate target value with entropy bonus"]
    E --> F["Calculate target Q-value with reward and discount"]
    F --> G["Get current Q estimates"]
    G --> H["Calculate MSE loss for both critics"]
    H --> I["Backpropagate and optimize"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
```

Key steps in the critic update:
1. The actor proposes the next action for the next state
2. The target critics evaluate this next action
3. A soft value is calculated by subtracting the entropy term from the min Q-value
4. The target Q-value is calculated using the reward and discounted next value
5. Current critics are updated to minimize the MSE between current and target Q-values

Sources: [agent/sac.py:77-100]()

### Actor and Alpha Update

The actor and temperature (α) updates are performed together:

```mermaid
flowchart TD
    A["update_actor_and_alpha(obs, ...)"] --> B["Get action distribution from actor"]
    B --> C["Sample action and calculate log probability"]
    C --> D["Get Q-values from critic"]
    D --> E["Calculate minimum Q-value"]
    E --> F["Calculate actor loss"]
    F --> G["Backpropagate and optimize actor"]
    
    C --> H{"learnable_temperature?"}
    H -->|"True"| I["Calculate alpha loss"]
    I --> J["Backpropagate and optimize alpha"]
    H -->|"False"| K["Skip alpha update"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
    style J fill:#f5f5f5,stroke:#333
    style K fill:#f5f5f5,stroke:#333
```

The actor update aims to maximize the expected return and entropy:
1. Sample actions from the current policy
2. Evaluate these actions with the critics
3. Compute the policy loss (balancing entropy and Q-value)
4. Update the actor to minimize this loss

If temperature is learnable, it's adjusted to keep the entropy close to a target value.

Sources: [agent/sac.py:101-129]()

### Main Update Loop

The `update` method ties everything together, executing the full SAC update procedure:

```mermaid
flowchart LR
    A["update(replay_buffer, logger, step)"] --> B["Sample batch from replay buffer"]
    B --> C["Update critics"]
    C --> D{"Actor update time?<br>(step % frequency)"}
    D -->|"Yes"| E["Update actor and alpha"]
    D -->|"No"| F{"Target update time?<br>(step % frequency)"}
    E --> F
    F -->|"Yes"| G["Soft update target networks"]
    F -->|"No"| H["End update"]
    G --> H
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
```

The update process manages:
1. Getting samples from the replay buffer
2. Always updating the critic
3. Periodically updating the actor and temperature (based on `actor_update_frequency`)
4. Periodically updating the target critic networks (based on `critic_target_update_frequency`)

Sources: [agent/sac.py:130-144]()

## Configuration Parameters

The SAC implementation is configured through a YAML file with several key parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `discount` | Discount factor for future rewards | 0.99 |
| `init_temperature` | Initial temperature (entropy coefficient) | 0.1 |
| `alpha_lr` | Learning rate for temperature parameter | 1e-4 |
| `actor_lr` | Learning rate for actor network | 1e-4 |
| `critic_lr` | Learning rate for critic networks | 1e-4 |
| `actor_update_frequency` | How often to update actor (in steps) | 1 |
| `critic_target_update_frequency` | How often to update target critics (in steps) | 2 |
| `critic_tau` | Soft update coefficient for target networks | 0.005 |
| `batch_size` | Number of samples per batch | 1024 |
| `learnable_temperature` | Whether temperature is automatically adjusted | true |

The configuration also specifies the actor and critic network architectures:
- The critic is a `DoubleQCritic` with two Q-networks
- The actor is a `DiagGaussianActor` that parameterizes a diagonal Gaussian distribution

Sources: [config/agent/sac.yaml:1-40]()

## SAC Algorithm Mathematical Formulation

The SAC algorithm maximizes both the expected return and entropy, expressed as:

```
π* = arg max_π E_τ~π [∑_t γ^t (R(s_t, a_t) + α H(π(·|s_t)))]
```

Where:
- π is the policy
- γ is the discount factor
- R is the reward
- α is the temperature parameter
- H is the entropy

The implementation follows these key update equations:

1. **Critic update**: Minimizes the squared Bellman error:
   ```
   J(Q) = E[(Q(s_t, a_t) - (r_t + γ(min_j Q'_j(s_{t+1}, a_{t+1}) - α log π(a_{t+1}|s_{t+1}))))²]
   ```

2. **Actor update**: Maximizes expected Q-value minus entropy cost:
   ```
   J(π) = E_s[E_a~π[α log π(a|s) - Q(s,a)]]
   ```

3. **Temperature update**: Adjusts α to maintain target entropy:
   ```
   J(α) = E_a~π[-α log π(a|s) - α H_target]
   ```

Sources: [agent/sac.py:77-129]()

## Code-to-Algorithm Mapping

The following table maps SAC algorithm components to specific code implementations:

| Algorithm Component | Implementation Location |
|---------------------|-------------------------|
| Action sampling (using policy) | `act()` method [agent/sac.py:68-75]() |
| Q-function evaluation | `critic` and `critic_target` [agent/sac.py:31-34]() |
| Policy distribution | `actor` [agent/sac.py:36]() |
| Entropy coefficient (α) | `log_alpha` and `alpha` property [agent/sac.py:38-66]() |
| Critic loss calculation | `update_critic()` [agent/sac.py:77-100]() |
| Actor loss calculation | `update_actor_and_alpha()` [agent/sac.py:101-129]() |
| Target network updates | Soft update in `update()` [agent/sac.py:142-144]() |

This implementation closely follows the standard SAC algorithm with automatic temperature adjustment, leveraging PyTorch for efficient computation and gradient-based optimization.

---

# Page: Environment Integration

# Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/dm_control.png](figures/dm_control.png)
- [train.py](train.py)
- [utils.py](utils.py)

</details>



This document explains how the PyTorch SAC implementation integrates with the DeepMind Control Suite (DMC) environments. It covers the environment creation process, configuration, and how the agent interacts with these environments during training and evaluation.

## DeepMind Control Suite Overview

The DeepMind Control Suite is a set of continuous control tasks implemented using the MuJoCo physics engine. It provides a standardized set of challenging control problems for reinforcement learning research.

In this implementation, environments from the DeepMind Control Suite are used for training and evaluating the SAC agent. Some examples of tasks include:

- `walker_walk`: A planar walker that must move forward
- `cheetah_run`: A 2D cheetah that must run forward
- `ball_in_cup_catch`: A cup that must catch a ball on a string
- `finger_spin`: A finger that must spin a body on an unactuated hinge
- `cartpole_swingup`: A cart with a pole that must be swung up and balanced

![DMC Example Tasks](figures/dm_control.png)

Sources: [figures/dm_control.png]()

## DMC to Gym Wrapper

The codebase uses the `dmc2gym` library which provides a wrapper that converts DeepMind Control Suite environments into OpenAI Gym-compatible interfaces. This allows the SAC implementation to interact with the environment using the standard Gym API.

```mermaid
graph LR
    subgraph "Environment Integration"
        DMC["DeepMind Control Suite"]
        dmc2gym["dmc2gym Wrapper"]
        GymEnv["Gym-compatible Environment"]
        
        DMC --> dmc2gym
        dmc2gym --> GymEnv
    end
    
    subgraph "SAC Algorithm"
        Agent["SAC Agent"]
        Agent --> GymEnv
        GymEnv --> Agent
    end
```

Sources: [utils.py:13-32](), [train.py:18-39]()

## Environment Creation Process

The environment creation process is handled by the `make_env` function, which is defined in both `train.py` and `utils.py`. This function takes a configuration object and creates a DMC environment based on specified parameters.

```mermaid
flowchart TD
    subgraph "make_env Function"
        A["Input: config"]
        B["Parse domain_name and task_name"]
        C["Create environment with dmc2gym"]
        D["Set environment seed"]
        E["Verify action space"]
        F["Return environment"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
    
    config["Configuration Object"] --> A
    F --> env["Gym-compatible Environment"]
```

The `make_env` function performs the following steps:

1. Parse the environment name to extract domain and task names
2. Create the environment using `dmc2gym.make()`
3. Set the environment seed for reproducibility
4. Verify that the action space is properly bounded
5. Return the created environment

Sources: [utils.py:15-32](), [train.py:22-39]()

### Implementation Details

The `make_env` function handles special cases like `ball_in_cup_catch` where the domain and task names need to be separated differently:

```python
def make_env(cfg):
    """Helper function to create dm_control environment"""
    if cfg.env == 'ball_in_cup_catch':
        domain_name = 'ball_in_cup'
        task_name = 'catch'
    else:
        domain_name = cfg.env.split('_')[0]
        task_name = '_'.join(cfg.env.split('_')[1:])

    env = dmc2gym.make(domain_name=domain_name,
                       task_name=task_name,
                       seed=cfg.seed,
                       visualize_reward=True)
    env.seed(cfg.seed)
    assert env.action_space.low.min() >= -1
    assert env.action_space.high.max() <= 1

    return env
```

Sources: [utils.py:15-32](), [train.py:22-39]()

## Environment Configuration in the Workspace

The `Workspace` class in `train.py` is responsible for integrating all components of the system including the environment. The initialization of the `Workspace` sets up the environment and configures it for use by the agent.

```mermaid
flowchart TD
    subgraph "Workspace Initialization"
        A["Create workspace"]
        B["Set up logger"]
        C["Set seed everywhere"]
        D["Create environment"]
        E["Configure agent parameters based on environment"]
        F["Instantiate agent"]
        G["Create replay buffer"]
        H["Initialize video recorder"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        G --> H
    end
```

The environment is integrated into the workspace through these steps:

1. The environment is created using `utils.make_env(cfg)`
2. Environment properties (observation and action dimensions, action range) are extracted and passed to the agent configuration
3. The agent is instantiated with these parameters using Hydra's instantiation mechanism

Sources: [train.py:42-73]()

### Key Environment Properties

The environment provides several key properties that are used to configure the agent:

- `obs_dim`: Dimension of the observation space
- `action_dim`: Dimension of the action space
- `action_range`: Min and max values for actions

These properties are extracted from the environment and passed to the agent:

```python
cfg.agent.params.obs_dim = self.env.observation_space.shape[0]
cfg.agent.params.action_dim = self.env.action_space.shape[0]
cfg.agent.params.action_range = [
    float(self.env.action_space.low.min()),
    float(self.env.action_space.high.max())
]
```

Sources: [train.py:58-63]()

## Environment-Agent Interaction

The environment and agent interact during both training and evaluation phases. This interaction follows the standard reinforcement learning loop:

1. Agent receives observation from environment
2. Agent selects an action based on the observation
3. Environment executes the action and returns next observation, reward, and done flag
4. Experience is stored in replay buffer for later training
5. Agent updates its policy based on stored experiences

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent as SAC Agent
    participant Buffer as Replay Buffer
    
    Note over Env,Buffer: Training Loop
    
    Env->>Agent: Initial observation
    loop For each step
        alt Early training (seed steps)
            Agent->>Agent: Sample random action
        else Normal training
            Agent->>Agent: Select action using policy
        end
        Agent->>Env: Execute action
        Env->>Agent: Next observation, reward, done
        Agent->>Buffer: Store experience
        opt If training step
            Agent->>Buffer: Sample batch
            Agent->>Agent: Update networks
        end
        opt If episode done
            Env->>Agent: Reset environment
        end
    end
    
    Note over Env,Buffer: Evaluation Loop
    
    Env->>Agent: Initial observation
    loop For each eval episode
        Agent->>Agent: Select deterministic action
        Agent->>Env: Execute action
        Env->>Agent: Next observation, reward, done
        opt If episode done
            Env->>Agent: Reset environment
        end
    end
```

Sources: [train.py:75-149]()

### Training Interaction

During training, the interaction between the agent and environment is handled in the `run` method of the `Workspace` class. The key components of this interaction are:

1. **Initial Data Collection**: For the first `num_seed_steps`, random actions are sampled to fill the replay buffer
2. **Policy-Based Data Collection**: After the initial phase, actions are selected using the agent's policy
3. **Agent Updates**: The agent is updated with experiences from the replay buffer
4. **Episode Management**: Episodes are tracked and reset when they complete

Sources: [train.py:97-149]()

### Evaluation Interaction

During evaluation, the agent interacts with the environment in a deterministic way (no exploration):

1. The environment is reset at the start of each evaluation episode
2. The agent selects actions without adding exploration noise
3. Episode rewards are tracked and averaged across multiple evaluation episodes
4. The first evaluation episode is recorded as a video (if configured)

Sources: [train.py:75-95]()

## Complete Environment Integration Flow

This diagram shows the complete flow of environment integration in the PyTorch SAC implementation:

```mermaid
flowchart TD
    subgraph "Configuration"
        config["Hydra Configuration"]
    end
    
    subgraph "Environment Creation"
        make_env["make_env Function"]
        dmc2gym["dmc2gym.make()"]
        env["Gym-compatible Environment"]
        
        make_env --> dmc2gym
        dmc2gym --> env
    end
    
    subgraph "Workspace Setup"
        workspace["Workspace Instance"]
        agent_config["Agent Configuration"]
        agent["SAC Agent"]
        buffer["Replay Buffer"]
        logger["Logger"]
        video["Video Recorder"]
        
        workspace --> agent_config
        agent_config --> agent
        workspace --> buffer
        workspace --> logger
        workspace --> video
    end
    
    subgraph "Training Loop"
        seed_steps["Random Action Sampling"]
        policy_steps["Policy-based Action Selection"]
        env_step["Environment Step"]
        buffer_add["Add to Replay Buffer"]
        agent_update["Agent Update"]
        
        seed_steps --> env_step
        policy_steps --> env_step
        env_step --> buffer_add
        buffer_add --> agent_update
        agent_update --> policy_steps
    end
    
    subgraph "Evaluation"
        eval_reset["Reset Environment"]
        eval_act["Deterministic Action Selection"]
        eval_step["Environment Step"]
        eval_record["Record Video"]
        eval_log["Log Results"]
        
        eval_reset --> eval_act
        eval_act --> eval_step
        eval_step --> eval_record
        eval_record --> eval_log
    end
    
    config --> make_env
    env --> workspace
    workspace --> seed_steps
    workspace --> policy_steps
    workspace --> eval_reset
    agent --> policy_steps
    agent --> eval_act
    env --> env_step
    env --> eval_step
    buffer --> agent_update
```

Sources: [train.py:22-155](), [utils.py:15-32]()

## Implementation Note on Action Space Compatibility

The environment integration includes verification that the action space is compatible with the SAC algorithm. Specifically, it checks that:

1. The minimum action value is at least -1
2. The maximum action value is at most 1

This ensures that the action space aligns with the tanh activation used in the SAC policy network, which outputs values in the range [-1, 1].

```python
assert env.action_space.low.min() >= -1
assert env.action_space.high.max() <= 1
```

Sources: [utils.py:28-30](), [train.py:36-37]()

## Additional Environment Utilities

The codebase includes several utility functions that help with environment integration:

### Evaluation Mode

The `eval_mode` context manager temporarily sets an agent to evaluation mode during environment interaction:

```python
class eval_mode(object):
    def __init__(self, *models):
        self.models = models

    def __enter__(self):
        self.prev_states = []
        for model in self.models:
            self.prev_states.append(model.training)
            model.train(False)

    def __exit__(self, *args):
        for model, state in zip(self.models, self.prev_states):
            model.train(state)
        return False
```

This is used during both training (when selecting actions) and evaluation to ensure deterministic behavior.

Sources: [utils.py:35-48]()

### Setting Seeds for Reproducibility

The `set_seed_everywhere` function ensures reproducibility by setting random seeds for the environment, PyTorch, NumPy, and Python's random module:

```python
def set_seed_everywhere(seed):
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    random.seed(seed)
```

Sources: [utils.py:72-77]()

## Summary

The environment integration in this PyTorch SAC implementation:

1. Uses `dmc2gym` to provide a standardized interface to DeepMind Control Suite environments
2. Creates environments with configurable domains and tasks
3. Handles environment-agent interaction during both training and evaluation
4. Ensures reproducibility through seed management
5. Provides utilities for managing model evaluation modes

This integration allows the SAC agent to be trained and evaluated on a variety of continuous control tasks from the DeepMind Control Suite.

---

# Page: Agent Components

# Agent Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/sac.py](agent/sac.py)

</details>



This page provides an overview of the core components that make up the Soft Actor-Critic (SAC) agent in this implementation. For specific details about individual components, see [Actor Network](#3.1), [Critic Network](#3.2), and [Temperature Parameter](#3.3).

## Overview

The SAC agent is composed of several interrelated components that work together to implement the Soft Actor-Critic algorithm. The agent architecture follows the actor-critic reinforcement learning paradigm, with additional mechanisms specific to SAC such as the temperature parameter (α) that controls the trade-off between exploration and exploitation.

```mermaid
graph TD
    subgraph "SAC Agent"
        Actor["Actor Network\n(DiagGaussianActor)"]
        Critic["Critic Network\n(DoubleQCritic)"]
        TargetCritic["Target Critic Network\n(DoubleQCritic copy)"]
        Alpha["Temperature Parameter\n(alpha)"]
        
        ActorOpt["Actor Optimizer"]
        CriticOpt["Critic Optimizer"]
        AlphaOpt["Alpha Optimizer"]
    end
    
    Actor --- ActorOpt
    Critic --- CriticOpt
    Alpha --- AlphaOpt
    Critic -..-> |"Soft Update\n(tau)"| TargetCritic
    
    Environment["Environment"] --> |"State"| Actor
    Actor --> |"Action Distribution"| ActionSample["Action Sampling"]
    ActionSample --> |"Action"| Environment
    
    ReplayBuffer["Replay Buffer"] --> |"Experience Batch"| Learning["Learning Process"]
    Learning --> Actor
    Learning --> Critic
    Learning --> Alpha
    
    style Actor fill:#f5f5f5
    style Critic fill:#f5f5f5
    style TargetCritic fill:#f5f5f5
    style Alpha fill:#f5f5f5
```

Sources: [agent/sac.py:13-145]()

## Core Components

The SAC agent consists of the following key components:

1. **Actor Network**: Implements the policy that maps states to action distributions
2. **Critic Network**: Implements the Q-function that estimates state-action values
3. **Target Critic Network**: Stable copy of the critic used for learning target values
4. **Temperature Parameter (α)**: Controls the balance between maximizing rewards and entropy

Let's examine each of these components in more detail:

### Actor Network

The actor network implements a stochastic policy that outputs a probability distribution over actions. In this implementation, it's a diagonal Gaussian distribution where the network outputs the mean and standard deviation for each action dimension.

**Key characteristics:**
- Instantiated via Hydra configuration ([agent/sac.py:36]())
- Produces a distribution over actions rather than deterministic actions
- Supports both sampling actions and extracting mean actions
- Includes methods for calculating log probabilities and entropy

### Critic Network

The SAC implementation uses a double Q-network architecture for the critic, consisting of two separate Q-networks that help reduce overestimation bias.

**Key characteristics:**
- Instantiated via Hydra configuration ([agent/sac.py:31-33]())
- Comprises two separate Q-networks (Q1 and Q2)
- Both networks estimate Q-values for state-action pairs
- The minimum Q-value between Q1 and Q2 is used for updates

### Target Critic Network

The target critic network is a copy of the critic network that is updated slowly via soft updates. It provides stable target values for learning.

**Key characteristics:**
- Initialized as a copy of the critic network ([agent/sac.py:34]())
- Updated using soft update with parameter τ ([agent/sac.py:143-144]())
- Updated at a fixed frequency defined by `critic_target_update_frequency`

### Temperature Parameter (α)

The temperature parameter α controls the entropy regularization term in the SAC objective. Higher values encourage more exploration, while lower values focus more on exploitation.

**Key characteristics:**
- Initialized with a provided value ([agent/sac.py:38]())
- Can be fixed or learnable based on configuration ([agent/sac.py:29]())
- When learnable, it's automatically adjusted to maintain a target entropy level
- Accessed through a property that converts log_alpha to alpha ([agent/sac.py:64-66]())

Sources: [agent/sac.py:31-54](), [agent/sac.py:64-66]()

## Component Interaction Diagram

The following diagram shows how the components interact during the learning process:

```mermaid
sequenceDiagram
    participant RB as "Replay Buffer"
    participant SAC as "SAC Agent"
    participant Actor as "Actor Network"
    participant Critic as "Critic Network"
    participant Target as "Target Critic"
    participant Alpha as "Temperature (α)"
    
    RB ->> SAC: Sample batch of experiences
    Note over SAC: update() method
    
    SAC ->> SAC: update_critic()
    
    SAC ->> Actor: Forward next states
    Actor ->> SAC: Return action distributions
    SAC ->> SAC: Sample next actions & log probs
    
    SAC ->> Target: Forward next states & actions
    Target ->> SAC: Return target Q-values
    
    Note over SAC: Calculate target value with entropy bonus
    
    SAC ->> Critic: Forward current states & actions
    Critic ->> SAC: Return current Q-values
    
    Note over SAC: Calculate critic loss & update
    
    SAC ->> Critic: Update weights
    
    Note over SAC: Actor & alpha update (periodic)
    
    alt Actor update frequency reached
        SAC ->> Actor: Forward states
        Actor ->> SAC: Return action distributions
        SAC ->> Critic: Forward states & sampled actions
        Critic ->> SAC: Return Q-values
        Note over SAC: Calculate actor loss
        SAC ->> Actor: Update weights
        
        alt Learnable temperature
            Note over SAC: Calculate alpha loss
            SAC ->> Alpha: Update value
        end
    end
    
    alt Target update frequency reached
        SAC ->> Target: Soft update from critic
    end
```

Sources: [agent/sac.py:130-144]()

## Component Initialization and Configuration

The SAC agent is initialized with a comprehensive set of parameters that configure its components:

```mermaid
graph LR
    subgraph "Configuration Parameters"
        obs_dim["Observation Dimension"]
        action_dim["Action Dimension"]
        action_range["Action Range"]
        device["Device (CPU/GPU)"]
        
        subgraph "Network Configurations"
            critic_cfg["Critic Configuration"]
            actor_cfg["Actor Configuration"]
        end
        
        subgraph "Learning Parameters"
            discount["Discount Factor"]
            init_temperature["Initial Temperature"]
            learnable_temperature["Learnable Temperature Flag"]
        end
        
        subgraph "Optimizer Settings"
            alpha_lr["Alpha Learning Rate"]
            alpha_betas["Alpha Betas"]
            actor_lr["Actor Learning Rate"]
            actor_betas["Actor Betas"]
            critic_lr["Critic Learning Rate"]
            critic_betas["Critic Betas"]
        end
        
        subgraph "Update Settings"
            actor_update_frequency["Actor Update Frequency"]
            critic_tau["Critic Tau"]
            critic_target_update_frequency["Target Update Frequency"]
            batch_size["Batch Size"]
        end
    end
    
    Configuration --> SACAgent["SACAgent Class"]
    
    subgraph "Component Initialization"
        SACAgent --> Actor["Actor Network"]
        SACAgent --> Critic["Critic Network"]
        SACAgent --> TargetCritic["Target Critic"]
        SACAgent --> Alpha["Temperature Parameter"]
        SACAgent --> Optimizers["Optimizers"]
    end
    
    critic_cfg -..-> Critic
    actor_cfg -..-> Actor
    
    Critic -..-> TargetCritic
    
    init_temperature -..-> Alpha
    learnable_temperature -..-> Alpha
    
    alpha_lr -..-> Optimizers
    actor_lr -..-> Optimizers
    critic_lr -..-> Optimizers
```

Sources: [agent/sac.py:13-56]()

## Key Methods and Their Roles

The SAC agent implements several key methods that define how components interact:

| Method | Description | Key Components Used |
|--------|-------------|---------------------|
| `act(obs, sample=False)` | Selects an action given an observation | Actor |
| `update_critic(...)` | Updates critic networks using TD learning | Critic, Target Critic, Actor |
| `update_actor_and_alpha(...)` | Updates actor and temperature parameter | Actor, Critic, Alpha |
| `update(...)` | Main update method that orchestrates the learning process | All components |

### Action Selection Process

```mermaid
flowchart TD
    Start["act(obs, sample)"] --> ProcessObs["Convert observation to tensor"]
    ProcessObs --> ForwardActor["Forward through actor network\nself.actor(obs)"]
    ForwardActor --> Distribution["Get action distribution"]
    
    Distribution --> Decision{"sample parameter?"}
    Decision -- "True" --> SampleAction["Sample from distribution\ndist.sample()"]
    Decision -- "False" --> MeanAction["Take distribution mean\ndist.mean"]
    
    SampleAction --> ClampAction["Clamp action to valid range"]
    MeanAction --> ClampAction
    
    ClampAction --> ReturnAction["Return action as numpy array"]
    ReturnAction --> End["End"]
```

Sources: [agent/sac.py:68-75]()

### Critic Update Process

The critic is updated using temporal difference (TD) learning. The process involves:

1. Computing target Q-values using the target critic network and actor
2. Computing current Q-values using the critic network
3. Calculating the TD error as the difference between target and current Q-values
4. Updating the critic network to minimize this error

```mermaid
flowchart TD
    Start["update_critic(...)"] --> GetNextAction["Get next actions from actor\ndist = self.actor(next_obs)"]
    GetNextAction --> SampleAction["Sample actions\nnext_action = dist.rsample()"]
    SampleAction --> CalcLogProb["Calculate log probabilities\nlog_prob = dist.log_prob(next_action)"]
    
    CalcLogProb --> GetTargetQ["Get target Q-values\ntarget_Q1, target_Q2 = self.critic_target(next_obs, next_action)"]
    GetTargetQ --> CalcTargetV["Calculate target value\ntarget_V = min(Q1,Q2) - alpha * log_prob"]
    CalcTargetV --> CalcTargetQ["Calculate target Q\ntarget_Q = reward + discount * target_V"]
    
    CalcTargetQ --> GetCurrentQ["Get current Q-values\ncurrent_Q1, Q2 = self.critic(obs, action)"]
    GetCurrentQ --> CalcLoss["Calculate critic loss\nF.mse_loss(Q1, target_Q) + F.mse_loss(Q2, target_Q)"]
    
    CalcLoss --> Optimize["Optimize critic\nself.critic_optimizer.step()"]
    Optimize --> End["End"]
```

Sources: [agent/sac.py:77-99]()

### Actor and Alpha Update Process

The actor is updated to maximize expected Q-values while also maximizing entropy (weighted by alpha):

```mermaid
flowchart TD
    Start["update_actor_and_alpha(...)"] --> GetDist["Get action distribution\ndist = self.actor(obs)"]
    GetDist --> SampleAction["Sample actions\naction = dist.rsample()"]
    SampleAction --> CalcLogProb["Calculate log probabilities\nlog_prob = dist.log_prob(action)"]
    
    CalcLogProb --> GetQ["Get Q-values\nactor_Q1, actor_Q2 = self.critic(obs, action)"]
    GetQ --> MinQ["Take minimum Q-value\nactor_Q = min(Q1, Q2)"]
    
    MinQ --> CalcLoss["Calculate actor loss\nactor_loss = (alpha * log_prob - actor_Q).mean()"]
    CalcLoss --> UpdateActor["Update actor\nself.actor_optimizer.step()"]
    
    UpdateActor --> CheckLearnable{"learnable_temperature?"}
    CheckLearnable -- "True" --> CalcAlphaLoss["Calculate alpha loss\nalpha_loss = (alpha * (-log_prob - target_entropy)).mean()"]
    CalcAlphaLoss --> UpdateAlpha["Update alpha\nself.log_alpha_optimizer.step()"]
    
    CheckLearnable -- "False" --> End["End"]
    UpdateAlpha --> End
```

Sources: [agent/sac.py:101-128]()

## Conclusion

The SAC agent is composed of interrelated components that work together to implement the Soft Actor-Critic algorithm. The actor network learns a stochastic policy, the critic network estimates Q-values, and the temperature parameter balances exploration and exploitation. These components are updated through carefully designed update rules that balance policy improvement with entropy maximization.

For more detailed information about specific components, refer to the dedicated pages on [Actor Network](#3.1), [Critic Network](#3.2), and [Temperature Parameter](#3.3).

---

# Page: Actor Network

# Actor Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/actor.py](agent/actor.py)
- [agent/sac.py](agent/sac.py)
- [config/agent/sac.yaml](config/agent/sac.yaml)

</details>



## Purpose and Scope

This documentation covers the actor network component within the Soft Actor-Critic (SAC) implementation. The actor network is responsible for learning the policy that maps states to actions in a continuous action space. It generates stochastic actions using a squashed Gaussian distribution to enable both exploration and exploitation while maintaining bounded action outputs.

For information about the critic network that evaluates these actions, see [Critic Network](#3.2). For details about the temperature parameter that balances exploration and exploitation, see [Temperature Parameter](#3.3).

Sources: [agent/actor.py:58-94](), [agent/sac.py:36-37]()

## Architecture Overview

The actor network in this implementation is called `DiagGaussianActor` and follows a Multi-Layer Perceptron (MLP) architecture that outputs parameters of a diagonal Gaussian distribution. This distribution is then transformed using a tanh function to ensure actions remain within the specified range.

```mermaid
flowchart LR
    subgraph "DiagGaussianActor"
        Observation["Observation Input"] --> MLP["MLP Trunk"]
        MLP --> OutputLayer["Output Layer (2*action_dim)"]
        OutputLayer --> Split["Split Outputs"]
        Split --> Mean["Mean (μ)"]
        Split --> LogStd["Log Std (log σ)"]
        LogStd --> ConstrainLogStd["Constrain log_std using tanh"]
        ConstrainLogStd --> Std["Standard Deviation (σ)"]
        Mean --> SquashedNormal["SquashedNormal Distribution"]
        Std --> SquashedNormal
        SquashedNormal --> ActionDist["Action Distribution"]
    end
```

Sources: [agent/actor.py:58-94](), [agent/sac.py:36-37]()

## Implementation Details

### DiagGaussianActor Class

The actor is implemented as the `DiagGaussianActor` class, which derives from `nn.Module`:

```mermaid
classDiagram
    class DiagGaussianActor {
        +log_std_bounds
        +trunk
        +outputs
        +__init__(obs_dim, action_dim, hidden_dim, hidden_depth, log_std_bounds)
        +forward(obs) SquashedNormal
        +log(logger, step)
    }
```

The actor network:
- Takes observation as input
- Processes it through a multi-layer perceptron (MLP)
- Outputs mean (μ) and log standard deviation (log σ) for each action dimension
- Constrains the log standard deviation to be within specified bounds
- Returns a `SquashedNormal` distribution that represents the policy

Sources: [agent/actor.py:58-94]()

### Action Distribution

The actor uses the `SquashedNormal` distribution, which applies a tanh transformation to a normal distribution:

```mermaid
classDiagram
    class SquashedNormal {
        +loc
        +scale
        +base_dist
        +transforms
        +__init__(loc, scale)
        +mean
    }
    
    class TanhTransform {
        +domain
        +codomain
        +bijective
        +sign
        +__init__(cache_size)
        +atanh(x)
        +_call(x)
        +_inverse(y)
        +log_abs_det_jacobian(x, y)
    }
    
    SquashedNormal --> TanhTransform : uses
```

The `SquashedNormal` distribution:
- Starts with a normal distribution with mean (μ) and standard deviation (σ)
- Applies a tanh transformation to constrain outputs to [-1, 1]
- Properly accounts for this transformation when computing log probabilities

Sources: [agent/actor.py:11-56]()

## Network Initialization and Structure

The actor network is built with the following components:

1. **Trunk Network**: An MLP with configurable hidden dimensions and depth
2. **Output Layer**: Produces 2 × action_dim outputs (for mean and log std)
3. **Weight Initialization**: Uses orthogonal initialization for better training stability

The trunk network is created using the utility function `utils.mlp()`, which constructs a sequence of linear layers with ReLU activations.

Sources: [agent/actor.py:64-66](), [agent/actor.py:69]()

## Forward Pass and Action Generation

During the forward pass:

1. The observation is processed through the trunk network to get raw outputs
2. These outputs are split into mean (μ) and log standard deviation (log σ)
3. The log standard deviation is constrained using tanh and bounded scaling
4. The standard deviation is computed as the exponential of the log standard deviation
5. Mean and standard deviation are used to create a `SquashedNormal` distribution

```mermaid
flowchart TD
    ObsInput["Observation Input"] --> Trunk["trunk(obs)"]
    Trunk --> Split["Split into mu and log_std"]
    Split --> Mu["mu"]
    Split --> LogStd["log_std"]
    LogStd --> ConstrainLogStd["Constrain with tanh and bounds"]
    ConstrainLogStd --> Exp["exp(log_std)"]
    Exp --> Std["std"]
    Mu --> CreateDist["Create SquashedNormal(mu, std)"]
    Std --> CreateDist
    CreateDist --> ReturnDist["Return Distribution"]
```

Sources: [agent/actor.py:71-86]()

## Usage in the SAC Agent

### Action Selection

The SAC agent uses the actor network to select actions during both training and evaluation:

```mermaid
flowchart LR
    subgraph "SAC act() method"
        Observation["Observation"] --> ProcessObs["Convert to tensor"]
        ProcessObs --> Forward["actor(obs)"]
        Forward --> Distribution["Action Distribution"]
        Distribution --> Decision{"sample?"}
        Decision -->|Yes| Sample["dist.sample()"]
        Decision -->|No| Mean["dist.mean"]
        Sample --> Clamp["Clamp to action range"]
        Mean --> Clamp
        Clamp --> ReturnAction["Return action"]
    end
```

The `act` method:
- Converts the observation to a tensor
- Passes it through the actor network to get a distribution
- Either samples from the distribution (for exploration) or takes the mean (for exploitation)
- Clamps the action to ensure it stays within the allowed range

Sources: [agent/sac.py:68-75]()

### Actor Training

The actor is trained to maximize the expected Q-value of its actions minus the entropy term:

```mermaid
flowchart TD
    subgraph "SAC update_actor_and_alpha() method"
        Obs["Observation Batch"] --> Actor["actor(obs)"]
        Actor --> Dist["Distribution"]
        Dist --> Sample["action = dist.rsample()"]
        Dist --> LogProb["log_prob = dist.log_prob(action)"]
        Sample --> Critic["critic(obs, action)"]
        Critic --> MinQ["min(Q1, Q2)"]
        LogProb --> Loss["actor_loss = (alpha * log_prob - Q).mean()"]
        MinQ --> Loss
        Loss --> Backprop["Backpropagate and optimize"]
    end
```

The actor training process:
1. Get action distribution from the current policy
2. Sample actions using the reparameterization trick (rsample)
3. Compute log probabilities of these actions
4. Evaluate actions with the critic to get Q-values
5. Compute actor loss: (alpha * log_prob - Q).mean()
6. Update actor parameters to minimize this loss

The reparameterization trick allows gradients to flow through the sampling process, which is necessary for policy optimization.

Sources: [agent/sac.py:101-119]()

## Configuration

The actor network is configured in the YAML configuration file:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `obs_dim` | Observation dimension | (Environment dependent) |
| `action_dim` | Action dimension | (Environment dependent) |
| `hidden_depth` | Number of hidden layers | 2 |
| `hidden_dim` | Size of each hidden layer | 1024 |
| `log_std_bounds` | Bounds for log standard deviation | [-5, 2] |

These configuration parameters allow for flexible tuning of the actor network architecture:
- Larger `hidden_dim` provides more representational capacity
- Greater `hidden_depth` enables learning more complex policies
- `log_std_bounds` control the range of stochasticity in the policy

Sources: [config/agent/sac.yaml:33-40]()

## Integration with SAC

The actor network is a key component of the SAC algorithm:

```mermaid
flowchart TB
    subgraph "SAC Agent Components"
        SACAgent["SACAgent"] --> Actor["DiagGaussianActor"]
        SACAgent --> Critic["DoubleQCritic"]
        SACAgent --> Alpha["Temperature Parameter"]
        
        subgraph "Actor Usage"
            Actor --> ActionSelection["Action Selection\n(act method)"]
            Actor --> PolicyOptimization["Policy Optimization\n(update_actor_and_alpha)"]
        end
        
        subgraph "Training Flow"
            ReplayBuffer["Replay Buffer"] --> BatchSampling["Sample Batch"]
            BatchSampling --> CriticUpdate["Update Critic"]
            CriticUpdate --> ActorUpdate["Update Actor"]
            ActorUpdate --> AlphaUpdate["Update Alpha"]
        end
    end
```

The SAC agent instantiates the actor in its constructor using Hydra's configuration system, which provides a flexible way to configure the network architecture and other hyperparameters.

Sources: [agent/sac.py:13-37](), [config/agent/sac.yaml:1-40]()

---

# Page: Critic Network

# Critic Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/critic.py](agent/critic.py)
- [agent/sac.py](agent/sac.py)
- [config/agent/sac.yaml](config/agent/sac.yaml)

</details>



This document provides a detailed explanation of the Critic Network implementation in the PyTorch SAC repository. The critic is a fundamental component of the Soft Actor-Critic (SAC) algorithm, responsible for estimating state-action values (Q-values). For information about the actor network, see [Actor Network](#3.1), and for details about the temperature parameter, see [Temperature Parameter](#3.3).

## Purpose and Role

The critic network in SAC evaluates the quality of actions in given states by approximating the Q-function. This implementation uses a double Q-critic approach, where two separate Q-networks are maintained to mitigate overestimation bias, a common problem in Q-learning.

Sources: [agent/critic.py:9-11](). [agent/sac.py:13-14]()

## Architecture

The critic network is implemented through the `DoubleQCritic` class which maintains two separate Q-networks (Q1 and Q2). Each network is a multi-layer perceptron (MLP) that processes the concatenation of observation and action vectors to produce a scalar Q-value estimate.

```mermaid
flowchart TD
    subgraph "DoubleQCritic"
        subgraph "Q1 Network"
            Q1_1["FC Layer 1"] --> Q1_2["FC Layer 2"] --> Q1_out["Output (1)"]
        end
        
        subgraph "Q2 Network"
            Q2_1["FC Layer 1"] --> Q2_2["FC Layer 2"] --> Q2_out["Output (1)"]
        end
    end
    
    Input["Observation + Action"] --> Q1_1
    Input --> Q2_1
    Q1_out --> "Q1 Value"
    Q2_out --> "Q2 Value"
```

Key characteristics:
- Each Q-network has the same architecture (specified by `hidden_dim` and `hidden_depth`)
- Both networks process the same input (concatenated observation and action)
- Independent parameters allow the networks to learn different estimates
- During learning, the minimum of the two Q-values is used to reduce overestimation bias

Sources: [agent/critic.py:9-31](). [config/agent/sac.yaml:25-31]()

## Implementation Details

### Class Definition and Initialization

The `DoubleQCritic` class is defined in `agent/critic.py` and inherits from PyTorch's `nn.Module`. During initialization, it creates two separate MLPs with identical architectures:

```mermaid
classDiagram
    class DoubleQCritic {
        +Q1: MLP
        +Q2: MLP
        +outputs: dict
        +__init__(obs_dim, action_dim, hidden_dim, hidden_depth)
        +forward(obs, action)
        +log(logger, step)
    }
    
    DoubleQCritic --|> nn.Module
```

The constructor takes the following parameters:
- `obs_dim`: Dimension of the observation space
- `action_dim`: Dimension of the action space
- `hidden_dim`: Number of units in each hidden layer
- `hidden_depth`: Number of hidden layers

Both Q1 and Q2 networks are created using the `utils.mlp` utility function, which constructs a sequence of linear layers with ReLU activations.

Sources: [agent/critic.py:11-19]()

### Forward Pass

The forward method takes observation and action tensors as inputs, concatenates them, and passes the result through both Q-networks:

```mermaid
flowchart LR
    obs["Observation\n(batch_size, obs_dim)"]
    action["Action\n(batch_size, action_dim)"]
    concat["Concatenated Input\n(batch_size, obs_dim+action_dim)"]
    
    obs --> concat
    action --> concat
    
    concat --> Q1["Q1 Network"] --> q1["Q1 values\n(batch_size, 1)"]
    concat --> Q2["Q2 Network"] --> q2["Q2 values\n(batch_size, 1)"]
```

The outputs of both networks are stored in the `outputs` dictionary for logging purposes and returned as a tuple `(q1, q2)`.

Sources: [agent/critic.py:20-30]()

### Logging Functionality

The `DoubleQCritic` class includes a logging method that records:
- Histograms of Q1 and Q2 values
- Parameters of the linear layers in both networks

This information is useful for monitoring the learning process and diagnosing issues.

Sources: [agent/critic.py:32-41]()

## Integration with SAC Agent

The critic network is a core component of the SAC agent, which uses it for both policy evaluation and policy improvement.

```mermaid
flowchart TD
    subgraph "SAC Agent"
        Critic["DoubleQCritic"] --> CriticTarget["Target DoubleQCritic"]
        Actor["DiagGaussianActor"]
        Alpha["Temperature α"]
    end
    
    BatchData["Batch from Replay Buffer"] --> Critic
    BatchData --> Actor
    
    Actor --> |"next_action"| CriticTarget
    CriticTarget --> |"target_Q1, target_Q2"| TargetV["Target Value Computation"]
    Alpha --> TargetV
    TargetV --> |"target_Q"| CriticLoss["Critic Loss"]
    Critic --> |"current_Q1, current_Q2"| CriticLoss
    
    CriticLoss --> |"backpropagation"| CriticUpdate["Critic Update"]
    CriticUpdate --> Critic
    
    Critic --> |"soft update"| CriticTarget
```

### Critic Initialization in SAC

The SAC agent initializes both the critic and the target critic networks:

1. The main critic is instantiated based on the configuration provided in `critic_cfg`
2. The target critic is created as a copy of the main critic
3. Both networks are moved to the specified device (CPU or GPU)

Sources: [agent/sac.py:31-34]()

### Critic Update Process

The critic update process occurs in the `update_critic` method of the SAC agent:

1. The agent computes actions for the next observations using the actor
2. The target critic evaluates these next actions to get target Q-values
3. The minimum of the two target Q-values is used, minus an entropy term
4. This minimum is used to compute the target Q-value using the Bellman equation
5. The main critic evaluates the current observations and actions
6. The critic loss is computed as the mean squared error between current and target Q-values
7. The loss is backpropagated to update the critic's parameters

Sources: [agent/sac.py:77-99]()

### Soft Target Updates

The target critic network is periodically updated using a soft update mechanism:

```
target_params = (1 - τ) * target_params + τ * params
```

Where:
- `target_params` are the parameters of the target critic
- `params` are the parameters of the main critic
- `τ` (tau) is a small value (default: 0.005) controlling the update rate

This approach stabilizes learning by slowing down the target network updates.

Sources: [agent/sac.py:142-144]()

## Configuration Options

The critic network is configured in `config/agent/sac.yaml` under the `double_q_critic` section:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `class` | The critic class to instantiate | `agent.critic.DoubleQCritic` |
| `obs_dim` | Dimension of observation space | Environment-dependent |
| `action_dim` | Dimension of action space | Environment-dependent |
| `hidden_dim` | Size of hidden layers | 1024 |
| `hidden_depth` | Number of hidden layers | 2 |

The SAC agent also defines critic-related hyperparameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `critic_lr` | Learning rate for the critic optimizer | 1e-4 |
| `critic_betas` | Beta parameters for Adam optimizer | [0.9, 0.999] |
| `critic_tau` | Soft update coefficient | 0.005 |
| `critic_target_update_frequency` | Steps between target network updates | 2 |

Sources: [config/agent/sac.yaml:25-31](). [config/agent/sac.yaml:18-21]()

## Role in Actor Updates

The critic network is also crucial for updating the actor. During the actor update:

1. The actor generates actions for the current observations
2. The critic evaluates these actions to get Q-values
3. The minimum of the two Q-values is used in the actor's loss function
4. The actor is updated to maximize this Q-value minus an entropy term

This process encourages the actor to select actions that are both high-value (according to the critic) and high-entropy (to promote exploration).

Sources: [agent/sac.py:101-119]()

## Comparison with Traditional Q-Learning

The double Q-critic approach differs from traditional Q-learning in several key ways:

| Aspect | Double Q-Critic | Traditional Q-Learning |
|--------|----------------|------------------------|
| Networks | Two separate Q-networks | Single Q-network |
| Value Selection | Minimum of two Q-values | Single Q-value |
| Overestimation | Reduced by taking minimum | Prone to overestimation |
| Update Target | Based on both networks | Based on single network |
| Stability | Generally more stable | Less stable |

The use of two networks helps mitigate the overestimation bias that single Q-networks often suffer from, leading to more stable and efficient learning.

Sources: [agent/critic.py:9-11](). [agent/sac.py:82-84]()

---

# Page: Temperature Parameter

# Temperature Parameter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/sac.py](agent/sac.py)
- [config/agent/sac.yaml](config/agent/sac.yaml)

</details>



The temperature parameter (α or alpha) is a critical component of the Soft Actor-Critic (SAC) algorithm that balances exploration and exploitation. This page details how the temperature parameter is implemented, automatically tuned, and configured in the PyTorch SAC implementation.

For information about the actor and critic networks that interact with this parameter, see [Actor Network](#3.1) and [Critic Network](#3.2).

## Overview

In SAC, the temperature parameter controls the trade-off between maximizing expected return and maximizing entropy (randomness in the policy). Higher temperature values encourage more exploration, while lower values prioritize exploitation of known high-reward actions.

The temperature parameter is represented as `log_alpha` in the code and accessed through an `alpha` property that returns `exp(log_alpha)`. This ensures the temperature always remains positive, which is necessary for proper entropy regularization.

## Implementation Details

### Initialization

The temperature parameter is initialized in the `SACAgent` constructor:

```python
self.log_alpha = torch.tensor(np.log(init_temperature)).to(self.device)
self.log_alpha.requires_grad = True
# set target entropy to -|A|
self.target_entropy = -action_dim
```

Key points:
- The parameter is stored as the logarithm of alpha (`log_alpha`)
- It's initialized using the value from `init_temperature` (default: 0.1)
- The `target_entropy` is set to the negative of the action space dimension
- `log_alpha` is marked as requiring gradients, enabling automatic learning during training

Sources: [agent/sac.py:38-41]()

### Usage in Training

The temperature parameter affects two critical parts of the SAC algorithm:

1. **Critic Target Value Calculation**: 
   ```python
   target_V = torch.min(target_Q1, target_Q2) - self.alpha.detach() * log_prob
   ```

2. **Actor Loss Calculation**:
   ```python
   actor_loss = (self.alpha.detach() * log_prob - actor_Q).mean()
   ```

The `detach()` method is used to prevent gradients from flowing back to alpha during these calculations, as alpha is updated separately.

Sources: [agent/sac.py:84](), [agent/sac.py:108]()

## Temperature Parameter Architecture

```mermaid
graph TD
    subgraph "SACAgent"
        LogAlpha["log_alpha: Tensor"] --> Alpha["alpha(): Tensor"]
        TargetEntropy["target_entropy: -action_dim"]
        AlphaOpt["log_alpha_optimizer: Adam"]
        
        LogAlpha --> AlphaOpt
        LearnableFlag["learnable_temperature: bool"] --> AlphaUpdateCondition
    end
    
    subgraph "UpdateProcess"
        AlphaUpdateCondition{"learnable_temperature?"}
        AlphaLoss["alpha_loss computation"]
        AlphaUpdateCondition -->|"Yes"| AlphaLoss
        AlphaLoss --> AlphaOpt
        AlphaUpdateCondition -->|"No"| Skip["Skip alpha update"]
    end
    
    Alpha --> CriticTargetComputation["target_V = min(Q1,Q2) - α * log_prob"]
    Alpha --> ActorLossComputation["actor_loss = α * log_prob - Q"]
```

Sources: [agent/sac.py:38-40](), [agent/sac.py:52-54](), [agent/sac.py:64-66](), [agent/sac.py:121-128]()

## Automatic Temperature Tuning

One of the key features of modern SAC implementations is the automatic tuning of the temperature parameter. When enabled (`learnable_temperature: true`), the algorithm automatically adjusts alpha to maintain a target level of entropy.

The temperature update logic is:

```python
if self.learnable_temperature:
    self.log_alpha_optimizer.zero_grad()
    alpha_loss = (self.alpha * (-log_prob - self.target_entropy).detach()).mean()
    logger.log('train_alpha/loss', alpha_loss, step)
    logger.log('train_alpha/value', self.alpha, step)
    alpha_loss.backward()
    self.log_alpha_optimizer.step()
```

This mechanism:
1. Computes the current entropy (`-log_prob`)
2. Compares it to the target entropy
3. Adjusts alpha to minimize the difference

Sources: [agent/sac.py:121-128]()

## Temperature Update Flow

```mermaid
sequenceDiagram
    participant RB as "ReplayBuffer"
    participant Agent as "SACAgent"
    participant Actor as "Actor Network"
    participant Critic as "Critic Networks"
    participant Alpha as "Temperature (log_alpha)"
    
    RB->>Agent: "Sample batch"
    Agent->>Critic: "Update critic"
    
    Note over Agent,Actor: "Every actor_update_frequency steps"
    Agent->>Actor: "Get action distribution"
    Actor->>Agent: "Return actions & log_probs"
    Agent->>Actor: "Update actor"
    
    Note over Agent,Alpha: "If learnable_temperature==true"
    Agent->>Alpha: "Compute alpha_loss"
    Note over Alpha: "alpha_loss = α * (-log_prob - target_entropy)"
    Agent->>Alpha: "Update log_alpha"
```

Sources: [agent/sac.py:101-128](), [agent/sac.py:130-144]()

## Temperature's Effect on Training

```mermaid
graph TD
    HighTemp["High Temperature (large α)"] --> HighEntropy["High Entropy Policy"]
    HighEntropy --> MoreExploration["More Exploration"]
    MoreExploration --> SlowerConvergence["Slower Convergence"]
    
    LowTemp["Low Temperature (small α)"] --> LowEntropy["Low Entropy Policy"]
    LowEntropy --> MoreExploitation["More Exploitation"]
    MoreExploitation --> FasterConvergence["Faster Convergence"]
    MoreExploitation --> PotentialLocalOptima["Potential Local Optima"]
    
    AutoTuning["Automatic Tuning"] --> AdaptiveBalance["Adaptive Balance"]
    AdaptiveBalance --> OptimalPerformance["Optimal Performance"]
```

Sources: [agent/sac.py:101-128]()

## Configuration Options

The temperature parameter can be configured in the agent configuration file:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `init_temperature` | Initial value of alpha | 0.1 |
| `alpha_lr` | Learning rate for alpha optimization | 1e-4 |
| `alpha_betas` | Adam optimizer betas for alpha | [0.9, 0.999] |
| `learnable_temperature` | Whether to automatically tune alpha | true |

Sources: [config/agent/sac.yaml:12-14](), [config/agent/sac.yaml:23]()

## Monitoring During Training

The temperature parameter's value and loss are logged during training:

```python
logger.log('train_alpha/loss', alpha_loss, step)
logger.log('train_alpha/value', self.alpha, step)
```

This allows monitoring of how the temperature changes throughout training:
- Decreasing alpha indicates the policy is becoming more deterministic (more exploitation)
- Increasing alpha indicates more randomness is being encouraged (more exploration)

Sources: [agent/sac.py:125-126]()

## Relationship with Other Components

The temperature parameter interacts with several key components in the SAC implementation:

```mermaid
graph TD
    LogAlpha["log_alpha"] --> Alpha["alpha = exp(log_alpha)"]
    
    subgraph "Actor"
        Alpha --> ActorLoss["actor_loss = α * log_prob - Q"]
        ActorLoss --> BackProp["Backpropagation"]
        BackProp --> ActorNetwork["Actor Network Parameters"]
    end
    
    subgraph "Critic"
        Alpha --> TargetValue["target_V = min(Q1,Q2) - α * log_prob"]
        TargetValue --> TD["TD Error"]
        TD --> CriticUpdate["Critic Update"]
    end
    
    subgraph "Alpha"
        TargetEntropy["target_entropy = -action_dim"]
        LogProb["Policy log_prob"] 
        TargetEntropy --> AlphaLoss["alpha_loss = α * (-log_prob - target_entropy)"]
        LogProb --> AlphaLoss
        AlphaLoss --> AlphaUpdate["Alpha Update"]
        AlphaUpdate --> LogAlpha
    end
```

Sources: [agent/sac.py:64-66](), [agent/sac.py:77-100](), [agent/sac.py:101-128]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)
- [video.py](video.py)

</details>



This page documents the utility functions and helper components that support the PyTorch SAC implementation. These utilities provide essential infrastructure for environment setup, model management, neural network construction, video recording, and other common operations used throughout the codebase.

For information about the replay buffer implementation, see [Replay Buffer](#4.1). For details on the logging system, see [Logging System](#4.2). For more specific information about video recording, see [Video Recording](#4.3).

## Overview of Utility Components

The utilities in this codebase can be categorized into several functional groups:

```mermaid
graph TD
    subgraph "PyTorch SAC Utilities"
        ENV["Environment Utilities"]
        NNU["Neural Network Utilities"]
        GU["General Utilities"]
        VR["Video Recording"]
    end
    
    ENV --> |"makes"| DMC["DeepMind Control Environment"]
    NNU --> |"provides"| MLP["MLP Architecture"]
    NNU --> |"enables"| MODES["Model Mode Management"]
    NNU --> |"supports"| PARAMS["Parameter Updates"]
    GU --> |"manages"| DIRS["Directory Creation"]
    GU --> |"ensures"| REPROD["Reproducibility"]
    GU --> |"converts"| TENSORS["Tensor Conversions"]
    VR --> |"captures"| VIDEOS["Agent Behavior"]
```

Sources: [utils.py](), [video.py]()

## Environment Utilities

The environment utilities handle the creation and configuration of DeepMind Control (DMC) environments.

### Environment Creation

The `make_env` function creates and configures DMC environments for training and evaluation.

```mermaid
flowchart TD
    A["make_env()"] --> B{"Is env 'ball_in_cup_catch'?"}
    B -->|"Yes"| C["Set domain_name = 'ball_in_cup'\nSet task_name = 'catch'"]
    B -->|"No"| D["Parse domain_name and task_name\nfrom env string"]
    C --> E["Create environment with dmc2gym.make()"]
    D --> E
    E --> F["Set environment seed"]
    F --> G["Validate action space bounds"]
    G --> H["Return environment"]
```

Sources: [utils.py:15-32]()

## Neural Network Utilities

The codebase provides several utilities for creating and managing neural networks.

### Multi-Layer Perceptron Implementation

The `MLP` class and `mlp` function facilitate the creation of multi-layer perceptron networks used in the actor and critic components.

```mermaid
flowchart TD
    subgraph "MLP Network Construction"
        A["MLP Class"] --> B["mlp() function"]
        B --> C{"hidden_depth == 0?"}
        C -->|"Yes"| D["Single linear layer"]
        C -->|"No"| E["Create hidden layers"]
        E --> F["Add ReLU activations"]
        F --> G["Add output layer"]
        G --> H{"output_mod provided?"}
        H -->|"Yes"| I["Apply output modification"]
        H -->|"No"| J["Return network as is"]
        I --> K["Return network"]
        J --> K
        D --> K
    end
    
    subgraph "Weight Initialization"
        L["weight_init() function"]
        L --> M{"Is nn.Linear?"}
        M -->|"Yes"| N["Orthogonal weight init"]
        N --> O{"Has bias?"}
        O -->|"Yes"| P["Zero bias initialization"]
    end
    
    A --> |"applies"| L
```

Sources: [utils.py:88-123]()

### Model Mode Management

Two context managers facilitate switching PyTorch models between training and evaluation modes:

```mermaid
graph TD
    subgraph "Model Mode Context Managers"
        EM["eval_mode"] -->|"__enter__"| EME["Set model.train(False)"]
        EM -->|"__exit__"| EMEX["Restore previous state"]
        
        TM["train_mode"] -->|"__enter__"| TME["Set model.train(True)"]
        TM -->|"__exit__"| TMEX["Restore previous state"]
    end
    
    AGENT["SAC Agent"] -->|"uses"| EM
    AGENT -->|"uses"| TM
```

Sources: [utils.py:35-64]()

### Parameter Update Utilities

The `soft_update_params` function implements the soft update mechanism for target networks:

```python
def soft_update_params(net, target_net, tau):
    for param, target_param in zip(net.parameters(), target_net.parameters()):
        target_param.data.copy_(tau * param.data + (1 - tau) * target_param.data)
```

This function is critical for the SAC algorithm, gradually updating target critic networks with a blending factor τ.

Sources: [utils.py:67-70]()

## General Utilities

### Directory Management

The `make_dir` function creates directories for storing outputs such as logs and videos:

```python
def make_dir(*path_parts):
    dir_path = os.path.join(*path_parts)
    try:
        os.mkdir(dir_path)
    except OSError:
        pass
    return dir_path
```

Sources: [utils.py:80-86]()

### Reproducibility

The `set_seed_everywhere` function ensures reproducibility by setting consistent random seeds:

```python
def set_seed_everywhere(seed):
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    random.seed(seed)
```

Sources: [utils.py:72-77]()

### Tensor Conversion

The `to_np` function converts PyTorch tensors to NumPy arrays, handling edge cases:

```python
def to_np(t):
    if t is None:
        return None
    elif t.nelement() == 0:
        return np.array([])
    else:
        return t.cpu().detach().numpy()
```

Sources: [utils.py:125-131]()

## Video Recording

The `VideoRecorder` class in `video.py` provides functionality to record the agent's behavior during evaluation.

```mermaid
classDiagram
    class VideoRecorder {
        +save_dir: str
        +height: int
        +width: int
        +camera_id: int
        +fps: int
        +frames: list
        +enabled: bool
        +init(enabled)
        +record(env)
        +save(file_name)
    }
    
    class TrainingLoop {
        +evaluate()
    }
    
    TrainingLoop --> VideoRecorder: uses
    VideoRecorder --> Environment: renders
    VideoRecorder --> "ImageIO": saves video
```

The video recording process follows this flow:

```mermaid
sequenceDiagram
    participant Training as "Training Loop"
    participant VR as "VideoRecorder"
    participant Env as "Environment"
    participant FS as "File System"
    
    Training->>VR: init(enabled=True)
    Note over VR: Reset frames array
    
    loop For each step in evaluation episode
        Training->>Env: step(action)
        Training->>VR: record(env)
        VR->>Env: render(mode='rgb_array')
        Env-->>VR: frame
        VR->>VR: frames.append(frame)
    end
    
    Training->>VR: save(file_name)
    VR->>FS: imageio.mimsave(path, frames, fps)
```

Sources: [video.py:8-33]()

## Integration with Training Pipeline

The following diagram illustrates how the utilities integrate with the main training pipeline:

```mermaid
graph TD
    subgraph "Training Pipeline Integration"
        Train["train.py"]
        SACAgent["agent/sac.py"]
        Environment["DMC Environment"]
        
        Train -->|"calls"| MakeEnv["make_env()"]
        MakeEnv -->|"creates"| Environment
        
        Train -->|"uses"| SetSeed["set_seed_everywhere()"]
        Train -->|"creates"| Dirs["make_dir()"]
        
        SACAgent -->|"contains"| Networks["Actor/Critic Networks"]
        Networks -->|"built with"| MLP["MLP Class"]
        
        SACAgent -->|"updates via"| SoftUpdate["soft_update_params()"]
        
        Train -->|"evaluates with"| Eval["Evaluation Loop"]
        Eval -->|"records using"| Video["VideoRecorder"]
    end
```

Sources: [utils.py](), [video.py]()

## Summary of Utility Functions

| Utility Function/Class | File | Purpose |
|------------------------|------|---------|
| `make_env` | utils.py | Creates and configures DMC environments |
| `eval_mode` | utils.py | Context manager for evaluation mode |
| `train_mode` | utils.py | Context manager for training mode |
| `soft_update_params` | utils.py | Performs soft updates on target networks |
| `set_seed_everywhere` | utils.py | Sets random seeds for reproducibility |
| `make_dir` | utils.py | Creates directories |
| `weight_init` | utils.py | Initializes neural network weights |
| `MLP` | utils.py | Multi-layer perceptron implementation |
| `mlp` | utils.py | Helper function for creating MLP architecture |
| `to_np` | utils.py | Converts tensors to NumPy arrays |
| `VideoRecorder` | video.py | Records agent behavior as videos |

Sources: [utils.py](), [video.py]()

These utilities provide the infrastructure that enables the SAC algorithm's implementation to be modular, maintainable, and easy to use. They handle common tasks like environment setup, neural network construction, and video recording, allowing the core algorithm implementation to focus on SAC-specific logic.

---

# Page: Replay Buffer

# Replay Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [replay_buffer.py](replay_buffer.py)
- [train.py](train.py)

</details>



## Purpose and Overview

The Replay Buffer is a critical component of the off-policy reinforcement learning implementation in PyTorch SAC. It serves as a memory mechanism that stores transitions (experiences) from agent-environment interactions and enables the agent to learn from past experiences through random sampling. This page details the implementation, functionality, and integration of the replay buffer within the SAC architecture.

The replay buffer is particularly important for the Soft Actor-Critic algorithm as it:
- Improves sample efficiency by reusing past experiences
- Reduces correlation between samples by providing randomly selected batches
- Stabilizes learning by breaking temporal correlations in the training data

For information on the SAC agent that uses this buffer, see [SAC Algorithm Implementation](#2.2).

Sources: [replay_buffer.py:5-7]()`

## Implementation Details

### Class Structure

The `ReplayBuffer` class is implemented as a simple yet efficient data storage mechanism that manages environment transitions.

```mermaid
classDiagram
    class ReplayBuffer {
        +capacity: int
        +device: torch.device
        +obses: numpy.ndarray
        +next_obses: numpy.ndarray
        +actions: numpy.ndarray
        +rewards: numpy.ndarray
        +not_dones: numpy.ndarray
        +not_dones_no_max: numpy.ndarray
        +idx: int
        +full: bool
        +__init__(obs_shape, action_shape, capacity, device)
        +__len__()
        +add(obs, action, reward, next_obs, done, done_no_max)
        +sample(batch_size)
    }
```

Sources: [replay_buffer.py:5-53]()

### Data Storage

The replay buffer uses NumPy arrays for efficient storage of transition elements:

| Array | Purpose | Data Type | Shape |
|-------|---------|-----------|-------|
| `obses` | Current observations | `float32` or `uint8` | `(capacity, *obs_shape)` |
| `next_obses` | Next observations | `float32` or `uint8` | `(capacity, *obs_shape)` |
| `actions` | Agent actions | `float32` | `(capacity, *action_shape)` |
| `rewards` | Environment rewards | `float32` | `(capacity, 1)` |
| `not_dones` | Inverse of done flags | `float32` | `(capacity, 1)` |
| `not_dones_no_max` | Done flags ignoring episode length limits | `float32` | `(capacity, 1)` |

The observation data type is determined based on the observation shape:
- 1D observations (proprioceptive data) use `float32`
- Multi-dimensional observations (e.g., pixels) use `uint8`

Sources: [replay_buffer.py:11-19]()

### Buffer Management

The buffer implements a circular queue structure:
- New transitions are added at position `idx`
- `idx` is incremented and wraps around when reaching capacity
- The `full` flag tracks whether the buffer has been filled at least once

The effective size of the buffer is tracked through the `__len__` method, which returns the capacity if the buffer is full, or the current index otherwise.

Sources: [replay_buffer.py:25-37]()

## Key Operations

### Adding Transitions

The `add` method stores a complete transition in the buffer:

```mermaid
flowchart TD
    Start["add(obs, action, reward, next_obs, done, done_no_max)"] --> A["Store obs at obses[idx]"]
    A --> B["Store action at actions[idx]"]
    B --> C["Store reward at rewards[idx]"]
    C --> D["Store next_obs at next_obses[idx]"]
    D --> E["Store (not done) at not_dones[idx]"]
    E --> F["Store (not done_no_max) at not_dones_no_max[idx]"]
    F --> G["Increment idx (with wrap-around)"]
    G --> H["Update full flag if needed"]
    H --> End
```

The buffer stores the negated done flags (`not_dones` and `not_dones_no_max`) for convenience in later computations.

Sources: [replay_buffer.py:28-37]()

### Sampling Batches

The `sample` method retrieves random batches of transitions for training:

```mermaid
flowchart TD
    Start["sample(batch_size)"] --> A["Generate random indices"]
    A --> B["Retrieve arrays using indices"]
    B --> C["Convert to PyTorch tensors"]
    C --> D["Move tensors to specified device"]
    D --> E["Return batch components"]
    E --> End["Return (obses, actions, rewards, next_obses, not_dones, not_dones_no_max)"]
```

Key aspects of sampling:
- Indices are randomly selected from the valid range (0 to capacity-1 if full, or 0 to idx-1 if not)
- NumPy arrays are converted to PyTorch tensors
- Tensors are moved to the specified device (CPU or GPU)
- Observations are explicitly converted to float type for model compatibility

Sources: [replay_buffer.py:39-52]()

## Integration with Training Process

### Initialization

The replay buffer is initialized in the training workspace with parameters from the environment:

```mermaid
flowchart TB
    A["Workspace.__init__"] --> B["Create environment"]
    B --> C["Get observation and action shapes"]
    C --> D["Initialize ReplayBuffer with:
    - obs_shape
    - action_shape
    - capacity (from config)
    - device (CPU/GPU)"]
```

Sources: [train.py:66-69]()

### Data Flow

The training process interacts with the replay buffer in two primary ways:

```mermaid
flowchart TD
    subgraph "Adding Transitions"
        Add1["Execute action in environment"] --> Add2["Receive next_obs, reward, done"]
        Add2 --> Add3["replay_buffer.add(obs, action, reward, next_obs, done, done_no_max)"]
    end
    
    subgraph "Training Updates"
        Train1["agent.update(replay_buffer, logger, step)"] --> Train2["Agent samples batch from buffer"]
        Train2 --> Train3["Update actor and critic networks"]
    end
```

Sources: [train.py:134-145]()

### Buffer Filling Phase

Before actual training begins, the buffer is partially filled with random transitions:

```mermaid
flowchart LR
    Start["Start training"] --> A["Random action phase
    (num_seed_steps)"]
    A --> B["Sample random actions"]
    B --> C["Add resulting transitions to buffer"]
    C --> D["Buffer partially filled"]
    D --> E["Begin policy-based actions
    and agent training"]
```

This initial exploration phase helps build sufficient diversity in the buffer before policy updates begin.

Sources: [train.py:127-129](), [train.py:134-145]()

## Performance Considerations

The replay buffer implementation includes several design choices for performance:

1. **Memory Efficiency**: Uses NumPy arrays for compact storage, especially important for high-dimensional observations
2. **Device Management**: Stores data in CPU memory, only transferring to GPU during sampling
3. **Data Type Handling**: Adapts storage type based on observation structure (float32 for vectors, uint8 for images)
4. **Efficient Updates**: Uses `np.copyto` for fast in-place updates to arrays

Sources: [replay_buffer.py:11-19](), [replay_buffer.py:29-34]()

## Replay Buffer in SAC Architecture

The following diagram illustrates how the replay buffer integrates into the overall SAC architecture:

```mermaid
graph TD
    Env["Environment"] -->|"observations,\n rewards"| RB["ReplayBuffer"]
    Agent["SAC Agent"] -->|"actions"| Env
    
    subgraph "Replay Buffer Internal Structure"
        RB -->|"contains"| OBS["obses array"]
        RB -->|"contains"| ACT["actions array"]
        RB -->|"contains"| REW["rewards array"]
        RB -->|"contains"| NOBS["next_obses array"]
        RB -->|"contains"| ND["not_dones array"]
        RB -->|"contains"| NDNM["not_dones_no_max array"]
    end
    
    RB -->|"sampled batches"| Agent
    Agent -->|"update"| Actor["Actor Network"]
    Agent -->|"update"| Critic["Critic Networks"]
```

Sources: [replay_buffer.py:5-53](), [train.py:66-69](), [train.py:134-145]()

## Notes on Infinite Bootstrapping

The implementation includes a special handling of terminal states with the `done_no_max` flag, which distinguishes between:
- True terminal states (task failures or successes)
- Artificial terminations due to maximum episode length

This distinction allows for "infinite bootstrapping" - continuing value estimates beyond episode boundaries when the episode is artificially truncated due to time limits rather than actual task completion or failure.

Sources: [train.py:140-141](), [replay_buffer.py:33-34]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logger.py](logger.py)
- [train.py](train.py)

</details>



## Overview

The logging system in the PyTorch SAC implementation provides comprehensive tracking and visualization of training and evaluation metrics. It captures performance data, agent parameters, and visual episodes, making it possible to monitor, debug, and analyze the reinforcement learning process. This system supports multiple output formats including console logs, CSV files, and TensorBoard.

For information about video recording capabilities, see [Video Recording](#4.3).

Sources: [logger.py:117-205]()

## Architecture

The logging system consists of three main components, organized hierarchically:

```mermaid
classDiagram
    class Logger {
        -_log_dir
        -_log_frequency
        -_sw: SummaryWriter
        -_train_mg: MetersGroup
        -_eval_mg: MetersGroup
        +log(key, value, step)
        +log_param(key, param, step)
        +log_video(key, frames, step)
        +log_histogram(key, histogram, step)
        +dump(step, save, ty)
    }
    
    class MetersGroup {
        -_csv_file_name
        -_formating
        -_meters: dict
        -_csv_file
        -_csv_writer
        +log(key, value, n)
        +dump(step, prefix, save)
    }
    
    class AverageMeter {
        -_sum
        -_count
        +update(value, n)
        +value()
    }
    
    Logger --> "2" MetersGroup : contains
    MetersGroup --> "many" AverageMeter : contains
```

### Component Descriptions

1. **AverageMeter** - A simple utility class that tracks a running average of values by maintaining a sum and count.

2. **MetersGroup** - Manages a collection of metrics and handles logging to CSV files and the console. It maintains separate meters for different metrics and formats them according to predefined specifications.

3. **Logger** - The main interface used throughout the codebase. It coordinates both training and evaluation logging and connects to TensorBoard when enabled.

Sources: [logger.py:37-116](), [logger.py:117-205]()

## Data Flow

The following diagram illustrates how data flows through the logging system:

```mermaid
flowchart TD
    Agent["Agent (SAC)"] -->|"Training metrics\n(losses, entropy, alpha)"| Logger["Logger"]
    Training["Training Loop"] -->|"Episode rewards,\nduration, steps"| Logger
    Evaluation["Evaluation Process"] -->|"Evaluation metrics"| Logger
    
    Logger -->|"Scalar values"| TB["TensorboardWriter"]
    Logger -->|"Training metrics"| TMG["Train MetersGroup"]
    Logger -->|"Evaluation metrics"| EMG["Eval MetersGroup"]
    Logger -->|"Network params\nand gradients"| TB
    Logger -->|"Episode videos"| TB
    
    TMG -->|"Formatted data"| CSV1["train.csv"]
    TMG -->|"Formatted metrics"| Console["Console Output\n(yellow color)"]
    
    EMG -->|"Formatted data"| CSV2["eval.csv"]
    EMG -->|"Formatted metrics"| Console["Console Output\n(green color)"]
```

Sources: [logger.py:162-194](), [train.py:94-116]()

## Metric Types and Formats

The logger handles several types of metrics, each with specific formatting:

### Common Metrics

```
Training Metrics:
- episode (E): int
- step (S): int  
- episode_reward (R): float
- duration (D): time (seconds)

Evaluation Metrics:
- episode (E): int
- step (S): int
- episode_reward (R): float
```

### Agent-Specific Metrics (SAC)

```
- batch_reward (BR): float
- actor_loss (ALOSS): float  
- critic_loss (CLOSS): float
- alpha_loss (TLOSS): float
- alpha_value (TVAL): float
- actor_entropy (AENT): float
```

Sources: [logger.py:11-34]()

## Storage and Output Formats

The logging system provides three main types of output:

| Output Format | Purpose | Contains |
|---------------|---------|----------|
| Console | Real-time feedback | Formatted metrics with abbreviations |
| CSV Files | Permanent record | All logged metrics with full precision |
| TensorBoard | Visualization | Scalars, histograms, videos, parameter distributions |

### Console Output Example

```
| train          | E: 10 | S: 5000 | R: 231.4521 | D: 132.3 s | BR: 198.4218 | ALOSS: 7.2431 | CLOSS: 4.5612 | TLOSS: 0.3421 | TVAL: 0.0534 | AENT: 1.3215 |
| eval           | E: 10 | S: 5000 | R: 245.5634 |
```

Sources: [logger.py:87-104]()

## Integration with TensorBoard

When enabled, the logger creates a TensorBoard writer to store:

1. **Scalar metrics** - Training and evaluation performance metrics
2. **Histograms** - Network parameter distributions
3. **Videos** - Recordings of agent behavior during evaluation
4. **Parameter gradients** - Visualization of network updates

```mermaid
flowchart LR
    subgraph "Logger Methods"
        log["log(key, value, step)"]
        log_param["log_param(key, param, step)"]
        log_histogram["log_histogram(key, histogram, step)"]
        log_video["log_video(key, frames, step)"]
    end
    
    subgraph "TensorBoard Methods"
        add_scalar["add_scalar()"]
        add_histogram["add_histogram()"]
        add_video["add_video()"]
    end
    
    log --> add_scalar
    log_param --> add_histogram
    log_histogram --> add_histogram
    log_video --> add_video
    
    subgraph "TensorBoard UI Categories"
        scalars["Scalars"]
        distributions["Distributions"]
        histograms["Histograms"]
        videos["Videos"]
    end
    
    add_scalar --> scalars
    add_histogram --> distributions
    add_histogram --> histograms
    add_video --> videos
```

Sources: [logger.py:148-160](), [logger.py:183-193]()

## Usage in Training Loop

The logging system is used extensively throughout the training process:

1. **Initialization** at the start of training
   ```python
   logger = Logger(work_dir, save_tb=cfg.log_save_tb, 
                  log_frequency=cfg.log_frequency, agent=cfg.agent.name)
   ```

2. **Regular logging** of metrics during training
   ```python
   # Log episode reward
   logger.log('train/episode_reward', episode_reward, step)
   
   # Log training duration
   logger.log('train/duration', time.time() - start_time, step)
   
   # Agent updates log their internal metrics
   agent.update(replay_buffer, logger, step)
   ```

3. **Periodic dumping** of logged metrics
   ```python
   # Save metrics at certain intervals
   logger.dump(step, save=(step > num_seed_steps))
   ```

4. **Evaluation logging**
   ```python
   # Log evaluation metrics
   logger.log('eval/episode_reward', average_episode_reward, step)
   logger.dump(step)
   ```

Sources: [train.py:49-52](), [train.py:93-95](), [train.py:103-107](), [train.py:114-124]()

## Frequency Control

The logging system has mechanisms to control how often metrics are logged and saved:

1. **Log frequency** - Determines how often metrics are logged to TensorBoard and meters
   ```python
   def _should_log(self, step, log_frequency):
       log_frequency = log_frequency or self._log_frequency
       return step % log_frequency == 0
   ```

2. **Dump frequency** - In the training loop, metrics are dumped after each episode
   ```python
   # Dump metrics at the end of each episode
   logger.dump(step, save=(step > cfg.num_seed_steps))
   ```

3. **Evaluation frequency** - Controlled by the training configuration
   ```python
   # Evaluate and log every eval_frequency steps
   if step > 0 and step % cfg.eval_frequency == 0:
       logger.log('eval/episode', episode, step)
       evaluate()
   ```

Sources: [logger.py:144-146](), [train.py:106-107](), [train.py:110-112]()

## Customizing the Logger

The logging system can be customized for different agents by providing agent-specific format specifications:

```python
AGENT_TRAIN_FORMAT = {
    'sac': [
        ('batch_reward', 'BR', 'float'),
        ('actor_loss', 'ALOSS', 'float'),
        ('critic_loss', 'CLOSS', 'float'),
        ('alpha_loss', 'TLOSS', 'float'),
        ('alpha_value', 'TVAL', 'float'),
        ('actor_entropy', 'AENT', 'float')
    ]
}
```

To add a new agent's format, you would extend the `AGENT_TRAIN_FORMAT` dictionary with agent-specific metrics.

Sources: [logger.py:25-34](), [logger.py:137-139]()

## Code Entity Relationships

This diagram shows how the logger interfaces with various components of the codebase:

```mermaid
graph TD
    subgraph "Workspace Class"
        workspace["Workspace.run()"]
        eval["Workspace.evaluate()"]
    end
    
    subgraph "Training Components"
        agent["SACAgent"]
        train_loop["Training Loop"]
        eval_loop["Evaluation Loop"]
    end
    
    subgraph "Logger Components"
        logger["Logger"]
        train_mg["Train MetersGroup"]
        eval_mg["Eval MetersGroup"]
        tb_writer["TensorBoard SummaryWriter"]
    end
    
    subgraph "Output Files"
        train_csv["train.csv"]
        eval_csv["eval.csv"]
        tb_logs["TensorBoard Files"]
    end
    
    workspace -->|"Calls logger.log() &\nlogger.dump()"| logger
    eval -->|"Calls logger.log() &\nlogger.dump()"| logger
    
    agent -->|"Logs losses, entropy, alpha"| logger
    train_loop -->|"Logs rewards, duration"| logger
    eval_loop -->|"Logs evaluation rewards"| logger
    
    logger -->|"Creates & uses"| train_mg
    logger -->|"Creates & uses"| eval_mg
    logger -->|"Creates & uses"| tb_writer
    
    train_mg -->|"Writes to"| train_csv
    eval_mg -->|"Writes to"| eval_csv
    tb_writer -->|"Writes to"| tb_logs
```

Sources: [logger.py:117-142](), [train.py:49-52](), [train.py:93-124]()

---

# Page: Video Recording

# Video Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [video.py](video.py)

</details>



## Purpose and Scope

The video recording subsystem provides a mechanism to visually capture and save the agent's behavior during evaluation episodes. This documentation covers the `VideoRecorder` class implementation, its integration with the training process, and how it enables visualization of the agent's performance at different stages of training.

For information about general utilities in the codebase, see [Utilities](#4). For details about logging metrics, see [Logging System](#4.2).

## Overview

The video recording functionality is implemented through the `VideoRecorder` class in `video.py`. This lightweight utility captures environment renderings as frames and compiles them into MP4 videos, allowing researchers to visually inspect agent behavior without manually watching the environment during training.

```mermaid
graph TD
    subgraph "Video Recording System"
        VR["VideoRecorder"]
        Init["init() - Reset frames"]
        Record["record() - Capture frame"]
        Save["save() - Write video file"]
        Frames["frames[] - Store frames"]
    end
    
    subgraph "Training Process"
        WS["Workspace"]
        Eval["evaluate() - Run evaluation episodes"]
        Train["run() - Training loop"]
    end
    
    subgraph "Environment"
        Env["DMC Environment"]
        Render["env.render(mode='rgb_array')"]
    end
    
    WS -->|"creates"| VR
    Eval -->|"initializes before episode"| Init
    Eval -->|"calls after each step"| Record
    Eval -->|"calls after episode"| Save
    
    Record -->|"requests frame from"| Render
    Record -->|"stores in"| Frames
    Save -->|"compiles from"| Frames
    
    Train -->|"calls periodically\n(every eval_frequency steps)"| Eval
```

Sources: [video.py:8-32](), [train.py:71-72](), [train.py:75-95]()

## VideoRecorder Class

The `VideoRecorder` class is responsible for capturing frames from environment rendering and saving them as video files.

### Class Structure

```mermaid
classDiagram
    class VideoRecorder {
        +String save_dir
        +int height
        +int width
        +int camera_id
        +int fps
        +List frames
        +bool enabled
        +__init__(root_dir, height, width, camera_id, fps)
        +init(enabled)
        +record(env)
        +save(file_name)
    }
```

Sources: [video.py:8-15]()

### Initialization Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `root_dir` | Directory where videos will be saved (if None, recording is disabled) | - |
| `height` | Frame height in pixels | 256 |
| `width` | Frame width in pixels | 256 |
| `camera_id` | Camera ID for environment rendering | 0 |
| `fps` | Frames per second for the output video | 30 |

During initialization, the class creates a 'video' subdirectory in the provided root directory using the utility function `utils.make_dir()`. If `root_dir` is None, recording is effectively disabled.

Sources: [video.py:9-14]()

### Key Methods

The `VideoRecorder` class provides three main methods:

1. **init(enabled=True)**:
   - Resets the frames list to start a new video
   - Sets the `enabled` flag based on whether the save directory exists and the `enabled` parameter

2. **record(env)**:
   - If recording is enabled, renders the environment as an RGB array with specified dimensions and camera ID
   - Appends the rendered frame to the frames list

3. **save(file_name)**:
   - If recording is enabled, saves the accumulated frames as an MP4 video file
   - Uses imageio's `mimsave` function to create the video with the specified FPS

Sources: [video.py:17-32]()

## Integration with Training Process

The video recorder is integrated into the SAC training process through the `Workspace` class in `train.py`.

### Initialization in Workspace

```python
self.video_recorder = VideoRecorder(
    self.work_dir if cfg.save_video else None)
```

The `VideoRecorder` is initialized during `Workspace` construction. If the configuration parameter `save_video` is False, `None` is passed as the root directory, which disables recording.

Sources: [train.py:71-72]()

### Recording During Evaluation

```mermaid
sequenceDiagram
    participant WS as "Workspace"
    participant Ag as "Agent"
    participant Env as "Environment"
    participant VR as "VideoRecorder"
    
    Note over WS: evaluate() method called
    
    loop for episode in range(num_eval_episodes)
        WS->>Env: reset()
        WS->>Ag: reset()
        WS->>VR: init(enabled=(episode == 0))
        Note right of VR: Only record first episode
        
        loop while not done
            WS->>Ag: act(obs, sample=False)
            Ag-->>WS: action
            WS->>Env: step(action)
            Env-->>WS: obs, reward, done, _
            WS->>VR: record(env)
            Note right of VR: Capture current frame
        end
        
        WS->>VR: save(f'{self.step}.mp4')
        Note right of VR: Save video with step number as filename
    end
```

The `evaluate()` method in `Workspace` is responsible for evaluation episodes and video recording:

1. The agent performs multiple evaluation episodes (set by `num_eval_episodes`)
2. Video recording is only enabled for the first episode (`episode == 0`)
3. For each step in the episode:
   - The agent selects an action (deterministically, with `sample=False`)
   - The environment executes the action
   - The `record()` method captures the current frame
4. After the episode, the video is saved with the current training step as the filename

Sources: [train.py:75-95]()

### Evaluation Trigger

Videos are recorded at regular intervals throughout training:

```python
if self.step > 0 and self.step % self.cfg.eval_frequency == 0:
    self.logger.log('eval/episode', episode, self.step)
    self.evaluate()
```

The `evaluate()` method (which handles video recording) is called every `eval_frequency` steps during training, allowing the creation of videos that show the agent's progress over time.

Sources: [train.py:110-112]()

## Video Output and File Management

### File Structure

Videos are saved in the `<work_dir>/video/` directory with filenames based on the training step (e.g., `10000.mp4`). This naming convention makes it easy to track the agent's progress over time.

For example, with a work directory of `/path/to/experiment`, videos would be saved as:
- `/path/to/experiment/video/0.mp4`
- `/path/to/experiment/video/10000.mp4`
- `/path/to/experiment/video/20000.mp4`
- etc.

The video files use the MP4 format and are created using the `imageio.mimsave()` function, which compiles individual frames into a video with the specified frame rate.

Sources: [video.py:10](), [video.py:30-32]()

## Usage in Training Pipeline

Within the overall training pipeline, the video recording system serves as a visualization tool that integrates with the evaluation process:

```mermaid
flowchart TD
    Start["Training Start"] --> Seed["Seed Phase\n(Random Actions)"]
    Seed --> TrainLoop["Main Training Loop"]
    
    TrainLoop --> Action["Agent Selects Action"]
    Action --> Step["Environment Step"]
    Step --> Buffer["Store in Replay Buffer"]
    Buffer --> Update["Update Agent Networks"]
    Update --> Metrics["Log Training Metrics"]
    
    Metrics --> EvalCheck{"Evaluation Time?\n(step % eval_frequency == 0)"}
    EvalCheck -->|"No"| Action
    
    EvalCheck -->|"Yes"| Eval["Run Evaluation Episodes"]
    Eval --> VideoInit["Initialize VideoRecorder\nfor first episode"]
    VideoInit --> EvalLoop["Run Evaluation Episode"]
    EvalLoop --> RecordFrame["Record Frame"]
    RecordFrame --> EvalDone{"Episode Done?"}
    EvalDone -->|"No"| EvalLoop
    EvalDone -->|"Yes"| SaveVideo["Save Video as {step}.mp4"]
    
    SaveVideo --> TrainLoop
```

Sources: [train.py:97-149]()

## Configuration

The video recording system can be controlled through the following configuration options:

| Configuration | Description | Location |
|---------------|-------------|----------|
| `save_video` | Enable/disable video recording | train.yaml |
| `eval_frequency` | How often to evaluate agent and record videos | train.yaml |
| `num_eval_episodes` | Number of evaluation episodes (only first one recorded) | train.yaml |

When `save_video` is set to `False`, the `VideoRecorder` is initialized with a `root_dir` of `None`, which prevents any recording or file operations.

Sources: [train.py:71-72](), [train.py:110-112]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/agent/sac.yaml](config/agent/sac.yaml)
- [config/train.yaml](config/train.yaml)

</details>



This page provides a comprehensive overview of the configuration system used in the PyTorch SAC implementation. The project uses Hydra, a powerful configuration framework that enables modular, composable, and hierarchical configuration management. For specific details about training parameters or agent configuration options, see [Training Configuration](#5.1) and [Agent Configuration](#5.2) respectively.

## Configuration System Overview

The PyTorch SAC implementation uses YAML-based configuration files that define all parameters for training runs and agent behavior. The configuration system serves several key purposes:

- Defines hyperparameters for the SAC algorithm
- Specifies environment settings
- Controls training loop behavior
- Configures logging and output directories
- Enables reproducible experiments through consistent parameter management

```mermaid
graph TD
    subgraph "Configuration System"
        ConfigFiles["Configuration Files"]
        HydraCore["Hydra Core"]
        CommandLine["Command Line Overrides"]
        ConfigObject["Composed Config Object"]
    end
    
    subgraph "Code Components"
        Train["train.py"]
        SACAgent["agent/sac.py"]
        Environment["Environment Setup"]
        ReplayBuffer["replay_buffer.py"]
        Logger["logger.py"]
    end
    
    ConfigFiles --> HydraCore
    CommandLine --> HydraCore
    HydraCore --> ConfigObject
    
    ConfigObject --> Train
    ConfigObject --> SACAgent
    ConfigObject --> Environment
    ConfigObject --> ReplayBuffer
    ConfigObject --> Logger
```

Sources: [config/train.yaml:1-34](), [config/agent/sac.yaml:1-40]()

## Configuration Files Structure

The configuration is organized into multiple YAML files with a hierarchical relationship:

```mermaid
graph TD
    subgraph "Configuration Files"
        TrainYAML["config/train.yaml"]
        AgentFolder["config/agent/"]
        SACYaml["config/agent/sac.yaml"]
    end
    
    TrainYAML -->|"imports via defaults: [agent: sac]"| SACYaml
    AgentFolder -->|"contains"| SACYaml
    
    subgraph "Configuration Components"
        TrainConfig["Training Parameters"]
        EnvConfig["Environment Settings"]
        LogConfig["Logging Settings"]
        HydraConfig["Hydra Output Settings"]
        
        AgentConfig["Agent Parameters"]
        CriticConfig["Critic Network Params"]
        ActorConfig["Actor Network Params"]
    end
    
    TrainYAML --> TrainConfig
    TrainYAML --> EnvConfig
    TrainYAML --> LogConfig
    TrainYAML --> HydraConfig
    
    SACYaml --> AgentConfig
    SACYaml --> CriticConfig
    SACYaml --> ActorConfig
```

Sources: [config/train.yaml:1-34](), [config/agent/sac.yaml:1-40]()

### Main Configuration Files

The configuration system consists of two primary files:

1. **Training Configuration** (`config/train.yaml`): Contains high-level training parameters, environment settings, evaluation settings, and output directory configuration.

2. **Agent Configuration** (`config/agent/sac.yaml`): Contains parameters specific to the SAC agent, including network architectures, learning rates, and algorithm-specific parameters.

## Key Configuration Parameters

The following tables summarize the most important configuration parameters in each file:

### Training Configuration Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `env` | `cheetah_run` | Environment name to use for training |
| `num_train_steps` | `1e6` | Total number of training steps |
| `replay_buffer_capacity` | `${num_train_steps}` | Size of replay buffer (references num_train_steps) |
| `num_seed_steps` | `5000` | Initial random steps to fill replay buffer |
| `eval_frequency` | `10000` | How often to run evaluation episodes |
| `num_eval_episodes` | `10` | Number of episodes for each evaluation |
| `device` | `cuda` | Device to use for training (cuda or cpu) |
| `log_frequency` | `10000` | How often to log training metrics |
| `seed` | `1` | Random seed for reproducibility |

Sources: [config/train.yaml:4-27]()

### Agent Configuration Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `agent.name` | `sac` | Name identifier for the agent |
| `agent.class` | `agent.sac.SACAgent` | Python class path for the agent |
| `discount` | `0.99` | Discount factor for future rewards |
| `init_temperature` | `0.1` | Initial entropy temperature parameter |
| `batch_size` | `1024` | Batch size for training updates |
| `actor_lr` | `1e-4` | Learning rate for actor network |
| `critic_lr` | `1e-4` | Learning rate for critic networks |
| `alpha_lr` | `1e-4` | Learning rate for temperature parameter |
| `critic_tau` | `0.005` | Soft update coefficient for target networks |

Sources: [config/agent/sac.yaml:1-23]()

### Network Configuration Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `hidden_dim` | `1024` | Hidden dimension for both actor and critic networks |
| `hidden_depth` | `2` | Number of hidden layers in networks |
| `log_std_bounds` | `[-5, 2]` | Min/max bounds for the log standard deviation in actor |

Sources: [config/agent/sac.yaml:25-40]()

## Configuration Flow and Parameter Resolution

The configuration system uses Hydra's parameter interpolation to reference values defined elsewhere in the configuration. This diagram illustrates how parameters flow through the system:

```mermaid
flowchart TD
    subgraph "Parameter Resolution"
        CLI["Command Line Arguments"]
        YAML["YAML Files"]
        Hydra["Hydra Configuration Engine"]
        Config["Resolved Configuration Object"]
        
        YAML --> Hydra
        CLI -->|"Overrides"| Hydra
        Hydra -->|"Resolves Interpolations\n${...}"| Config
    end
    
    subgraph "Key Interpolations"
        ReplayBuffer["replay_buffer_capacity: ${num_train_steps}"]
        DeviceInterp["device: ${device}"]
        ObsDimInterp["obs_dim: ${agent.params.obs_dim}"]
        ActionDimInterp["action_dim: ${agent.params.action_dim}"]
        OutputDir["dir: ./exp/${now:%Y.%m.%d}/${now:%H%M}_${agent.name}_${experiment}"]
    end
    
    Config -->|"Contains resolved values of"| ReplayBuffer
    Config -->|"Contains resolved values of"| DeviceInterp
    Config -->|"Contains resolved values of"| ObsDimInterp
    Config -->|"Contains resolved values of"| ActionDimInterp
    Config -->|"Contains resolved values of"| OutputDir
```

Sources: [config/train.yaml:10](), [config/train.yaml:31-34](), [config/agent/sac.yaml:8](), [config/agent/sac.yaml:28-29](), [config/agent/sac.yaml:36-37]()

## Dynamic Parameters

Some parameters are marked with `???` in the configuration files and are populated dynamically at runtime:

- `obs_dim`: Observation dimension, determined from the environment
- `action_dim`: Action dimension, determined from the environment
- `action_range`: Min/max action values, determined from the environment

These parameters are set by the training script after environment initialization and before agent creation.

Sources: [config/agent/sac.yaml:5-7]()

## Hydra Features Used

The configuration system leverages several Hydra features:

1. **Defaults**: The main configuration includes the agent configuration through the `defaults` directive
   ```yaml
   defaults:
       - agent: sac
   ```

2. **Interpolation**: References to other configuration values using `${...}` syntax
   ```yaml
   replay_buffer_capacity: ${num_train_steps}
   ```

3. **Structured Output Directories**: Automatic creation of timestamped experiment directories
   ```yaml
   hydra:
       name: ${env}
       run:
           dir: ./exp/${now:%Y.%m.%d}/${now:%H%M}_${agent.name}_${experiment}
   ```

4. **Command Line Overrides**: The ability to override any configuration parameter from the command line

Sources: [config/train.yaml:1-2](), [config/train.yaml:10](), [config/train.yaml:31-34]()

## Configuration Usage in Training Loop

The following diagram illustrates how the configuration parameters are used throughout the training process:

```mermaid
sequenceDiagram
    participant Train as "train.py"
    participant Environment
    participant SAC as "SACAgent"
    participant Replay as "ReplayBuffer"
    participant Logger
    
    Note over Train: Load Configuration
    
    Train->>Environment: Create(env_name=config.env)
    Environment-->>Train: Return environment instance
    
    Train->>Train: Populate dynamic parameters<br>(obs_dim, action_dim, action_range)
    
    Train->>SAC: Create(agent_cfg=config.agent)
    Train->>Replay: Create(capacity=config.replay_buffer_capacity)
    Train->>Logger: Create(logdir=hydra.run.dir, log_frequency=config.log_frequency)
    
    Note over Train: Start Training Loop
    
    loop For num_seed_steps
        Train->>Environment: Take random actions
        Train->>Replay: Add experiences
    end
    
    loop For remaining num_train_steps
        Train->>SAC: Select action(obs)
        Train->>Environment: Step(action)
        Train->>Replay: Add experience
        
        Train->>Replay: Sample batch(batch_size=config.agent.batch_size)
        Train->>SAC: Update(batch)
        
        critical Evaluation (every eval_frequency steps)
            Train->>Environment: Run eval_episodes
            Train->>Logger: Log eval metrics
        end
    end
```

Sources: [config/train.yaml:4-15](), [config/agent/sac.yaml:22]()

## Customizing Configuration

To customize the configuration for your own experiments, you can:

1. **Modify Configuration Files**: Edit the YAML files directly to change default parameters
2. **Command Line Overrides**: Override parameters when launching training, for example:
   ```bash
   python train.py env=humanoid_walk seed=42 agent.params.batch_size=512
   ```
3. **Create New Configuration Files**: Create specialized configurations for different experiments or environments

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/train.yaml](config/train.yaml)
- [train.py](train.py)

</details>



This document details the training configuration options available in the PyTorch SAC implementation. It covers how to configure the training process, including environment settings, training parameters, evaluation settings, and logging options. For information about SAC agent-specific configuration, see [Agent Configuration](#5.2).

## Overview

The PyTorch SAC implementation uses [Hydra](https://hydra.cc/) for configuration management. Training configuration parameters are defined in YAML files and are used to control all aspects of the training process. The configuration system allows for flexible experimentation with different training settings.

```mermaid
flowchart TB
    subgraph "Configuration System"
        train_yaml["config/train.yaml"]
        agent_yaml["config/agent/sac.yaml"]
        Hydra["Hydra Framework"]
    end
    
    subgraph "Training Components"
        Workspace["Workspace Class"]
        Env["Environment"]
        Agent["SAC Agent"]
        Buffer["ReplayBuffer"]
        Logger["Logger"]
        Video["VideoRecorder"]
    end
    
    train_yaml --> Hydra
    agent_yaml --> Hydra
    Hydra --> Workspace
    
    Workspace --> Env: "configures"
    Workspace --> Agent: "configures"
    Workspace --> Buffer: "configures"
    Workspace --> Logger: "configures"
    Workspace --> Video: "configures"
```

**Diagram: Configuration System Flow**

Sources: [config/train.yaml](), [train.py:152-155]()

## Main Configuration Parameters

The primary training configuration is defined in `config/train.yaml`, which controls the overall training process parameters.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env` | string | `cheetah_run` | Environment name (DMC task) |
| `experiment` | string | `test_exp` | Experiment name (must be manually specified) |
| `num_train_steps` | int | `1e6` | Total number of training steps |
| `replay_buffer_capacity` | int | `${num_train_steps}` | Capacity of the replay buffer |
| `num_seed_steps` | int | `5000` | Steps of random actions before training begins |
| `eval_frequency` | int | `10000` | Steps between evaluations |
| `num_eval_episodes` | int | `10` | Number of episodes per evaluation |
| `device` | string | `cuda` | Device for tensor operations (cuda/cpu) |
| `log_frequency` | int | `10000` | Steps between logging events |
| `log_save_tb` | bool | `true` | Whether to save TensorBoard logs |
| `save_video` | bool | `true` | Whether to save evaluation videos |
| `seed` | int | `1` | Random seed for reproducibility |

Sources: [config/train.yaml:4-27]()

## Configuration Usage in Training Loop

The configuration parameters directly influence the training process in the Workspace class, controlling the main training loop behavior.

```mermaid
sequenceDiagram
    participant H as "Hydra Main"
    participant W as "Workspace"
    participant E as "Environment"
    participant A as "Agent"
    participant RB as "ReplayBuffer"
    participant L as "Logger"
    
    H->>W: Create with config
    W->>E: Create with env name, seed
    W->>A: Create with obs_dim, action_dim
    W->>RB: Create with replay_buffer_capacity
    
    Note over W: Training Loop (num_train_steps)
    
    loop For each step
        alt step < num_seed_steps
            W->>E: Sample random action
        else step >= num_seed_steps
            W->>A: Get action from policy
            W->>A: Update networks
        end
        
        W->>E: Take action
        E->>W: Return next_obs, reward, done
        W->>RB: Add experience
        
        alt step % eval_frequency == 0
            W->>W: Evaluate agent (num_eval_episodes)
            W->>L: Log evaluation metrics
        end
        
        alt done == True
            W->>L: Log episode metrics
            W->>E: Reset environment
        end
    end
```

**Diagram: Training Loop Configuration Flow**

Sources: [train.py:97-149]()

## Environment Configuration

The environment configuration determines which DeepMind Control (DMC) task to run. The environment is created using the `make_env` utility function.

```mermaid
flowchart LR
    subgraph "Environment Creation"
        config_env["env: cheetah_run"]
        make_env["make_env()"]
        domain["domain_name: cheetah"]
        task["task_name: run"]
        dmc2gym["dmc2gym.make()"]
        env["DMC Environment"]
    end
    
    config_env --> make_env
    make_env --> domain: "Extracts domain"
    make_env --> task: "Extracts task"
    domain --> dmc2gym
    task --> dmc2gym
    dmc2gym --> env
```

**Diagram: Environment Configuration Process**

Sources: [train.py:22-39](), [config/train.yaml:4]()

The environment name in the configuration follows the format `{domain}_{task}`. For example, `cheetah_run` creates a cheetah environment with the run task. There's a special case for `ball_in_cup_catch`, which is handled explicitly.

## Replay Buffer Configuration

The replay buffer is configured primarily through its capacity, which is typically set to match the total number of training steps.

| Configuration | Description |
|---------------|-------------|
| `replay_buffer_capacity` | Maximum number of transitions stored (default: same as `num_train_steps`) |
| `Buffer structure` | Stores observation, action, reward, next observation, done flag, and done_no_max flag |

Sources: [train.py:66-69](), [config/train.yaml:10]()

## Training Phases

The training process is divided into distinct phases controlled by configuration parameters:

```mermaid
flowchart TB
    Start["Start Training"] -->|"Initialize with seed"| Seed["Seed Phase"]
    Seed -->|"num_seed_steps (5000)"| Training["Training Phase"]
    Training -->|"Every eval_frequency steps"| Eval["Evaluation Phase"]
    Eval --> Training
    Training -->|"num_train_steps reached"| End["End Training"]
    
    subgraph "Phase Details"
        direction LR
        Seed_Detail["Random actions to\nfill replay buffer"]
        Training_Detail["Agent selects actions,\nupdates networks"]
        Eval_Detail["Run num_eval_episodes\nRecord videos if save_video=true"]
    end
    
    Seed -.-> Seed_Detail
    Training -.-> Training_Detail
    Eval -.-> Eval_Detail
```

**Diagram: Training Phases Controlled by Configuration**

Sources: [train.py:97-149](), [config/train.yaml:9-15]()

## Logging and Evaluation Configuration

The logging and evaluation settings control how training progress is monitored and recorded.

| Parameter | Description |
|-----------|-------------|
| `log_frequency` | How often (in steps) to log training data |
| `log_save_tb` | Whether to save TensorBoard logs |
| `eval_frequency` | How often (in steps) to evaluate the agent |
| `num_eval_episodes` | Number of episodes to run during evaluation |
| `save_video` | Whether to record videos during evaluation |

During evaluation, the agent runs without exploration noise (using `sample=False` in the actor), and metrics are logged to TensorBoard if enabled.

Sources: [train.py:75-95](), [config/train.yaml:14-24]()

## Hydra Configuration

The implementation uses Hydra for configuration management, which provides several benefits:

1. **Hierarchical Configuration**: Organizes settings into logical groups
2. **Configuration Composition**: Composes configurations from multiple files
3. **Command-line Overrides**: Allows changing parameters via command line arguments
4. **Automatic Experiment Directory**: Creates directories for experiment outputs

```mermaid
flowchart LR
    subgraph "Hydra Configuration"
        direction TB
        Main["train.yaml"]
        Agent["agent/sac.yaml"]
        
        CMD["Command-line\nOverrides"]
        
        Output["Output Directory:\n./exp/{date}/{time}_{agent}_{experiment}"]
    end
    
    Main --> Hydra["Hydra Framework"]
    Agent --> Hydra
    CMD --> Hydra
    
    Hydra --> Output
    Output --> Logs["Training Logs"]
    Output --> Videos["Evaluation Videos"]
```

**Diagram: Hydra Configuration System**

Sources: [config/train.yaml:30-34](), [train.py:152-155]()

## Modifying Configuration Parameters

To modify configuration parameters, you can:

1. Edit the YAML files directly
2. Use command-line overrides when launching training
3. Create new configuration files for different experiments

Example command-line override:

```
python train.py env=walker_run seed=42 num_train_steps=500000
```

Sources: [train.py:152-155](), [config/train.yaml]()

## Configuration Inheritance

The main training configuration inherits agent-specific configuration using Hydra's defaults system:

```yaml
defaults:
    - agent: sac
```

This means that the SAC agent configuration is loaded from `config/agent/sac.yaml` and merged with the training configuration. This separation allows for clean organization of parameters related to different components of the system.

Sources: [config/train.yaml:1-2]()

---

# Page: Agent Configuration

# Agent Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/sac.py](agent/sac.py)
- [config/agent/sac.yaml](config/agent/sac.yaml)

</details>



This page documents the configuration options for the Soft Actor-Critic (SAC) agent in the PyTorch SAC implementation. It covers how to configure the agent's parameters, critic network, and actor network through YAML configuration files. For information about the general training configuration, see [Training Configuration](#5.1).

## Configuration Overview

The SAC agent configuration is defined in YAML files using Hydra, a hierarchical configuration system. The main configuration file for the agent is located at `config/agent/sac.yaml`, which defines the parameters for the agent itself as well as its components (actor and critic networks).

```mermaid
graph TD
    subgraph "Agent Configuration"
        AC["agent (SACAgent)"] --> C1["critic_cfg (DoubleQCritic)"]
        AC --> A1["actor_cfg (DiagGaussianActor)"]
        AC --> P1["Learning Parameters"]
        AC --> P2["Update Frequencies"]
        AC --> P3["Temperature Settings"]
    end
    
    subgraph "Network Configurations"
        C1 --> CP1["Hidden Dimensions"]
        C1 --> CP2["Network Depth"]
        A1 --> AP1["Hidden Dimensions"]
        A1 --> AP2["Network Depth"]
        A1 --> AP3["Log Std Bounds"]
    end
    
    AC --> ENV["Environment Parameters"]
    ENV --> E1["obs_dim"]
    ENV --> E2["action_dim"]
    ENV --> E3["action_range"]
```

Sources: [config/agent/sac.yaml:1-24](), [agent/sac.py:13-56]()

## Agent Configuration Parameters

The SAC agent configuration consists of three main sections:

1. **Agent parameters**: Core settings for the SAC algorithm
2. **Critic network configuration**: Parameters for the double Q-critic
3. **Actor network configuration**: Parameters for the diagonal Gaussian actor

### Core Agent Parameters

These parameters control the fundamental aspects of the SAC algorithm:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `discount` | float | 0.99 | Discount factor (γ) for future rewards |
| `init_temperature` | float | 0.1 | Initial temperature (α) value |
| `learnable_temperature` | bool | true | Whether to automatically adjust temperature |
| `batch_size` | int | 1024 | Number of samples per batch during training |
| `device` | string | ${device} | Device to run the agent on (inherited from global config) |

#### Optimizer Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `actor_lr` | float | 1e-4 | Learning rate for actor network |
| `actor_betas` | list[float] | [0.9, 0.999] | Adam optimizer betas for actor |
| `critic_lr` | float | 1e-4 | Learning rate for critic network |
| `critic_betas` | list[float] | [0.9, 0.999] | Adam optimizer betas for critic |
| `alpha_lr` | float | 1e-4 | Learning rate for temperature parameter |
| `alpha_betas` | list[float] | [0.9, 0.999] | Adam optimizer betas for temperature |

#### Update Frequency Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `actor_update_frequency` | int | 1 | How often to update actor network (in steps) |
| `critic_target_update_frequency` | int | 2 | How often to update target critic network (in steps) |
| `critic_tau` | float | 0.005 | Soft update coefficient for target networks |

Sources: [config/agent/sac.yaml:4-23](), [agent/sac.py:13-30](), [agent/sac.py:38-54]()

## Network Configurations

### Critic Network Configuration

The critic network in SAC is implemented as a double Q-network:

```mermaid
graph TD
    subgraph "double_q_critic Configuration"
        CritClass["class: agent.critic.DoubleQCritic"]
        CritParams["params"]
        CritParams --> ObsDim["obs_dim: ${agent.params.obs_dim}"]
        CritParams --> ActDim["action_dim: ${agent.params.action_dim}"]
        CritParams --> HidDim["hidden_dim: 1024"]
        CritParams --> HidDepth["hidden_depth: 2"]
    end
    
    subgraph "SACAgent Implementation"
        CriticInst["self.critic = hydra.utils.instantiate(critic_cfg)"]
        CriticTarget["self.critic_target"]
        CriticOpt["self.critic_optimizer"]
    end
    
    CritClass --> CriticInst
    CritParams --> CriticInst
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hidden_dim` | int | 1024 | Number of neurons in each hidden layer |
| `hidden_depth` | int | 2 | Number of hidden layers in the network |

Sources: [config/agent/sac.yaml:25-31](), [agent/sac.py:31-34]()

### Actor Network Configuration

The actor network implements a multivariate Gaussian policy with a diagonal covariance matrix:

```mermaid
graph TD
    subgraph "diag_gaussian_actor Configuration"
        ActorClass["class: agent.actor.DiagGaussianActor"]
        ActorParams["params"]
        ActorParams --> ObsDim["obs_dim: ${agent.params.obs_dim}"]
        ActorParams --> ActDim["action_dim: ${agent.params.action_dim}"]
        ActorParams --> HidDim["hidden_dim: 1024"]
        ActorParams --> HidDepth["hidden_depth: 2"]
        ActorParams --> LogStd["log_std_bounds: [-5, 2]"]
    end
    
    subgraph "SACAgent Implementation"
        ActorInst["self.actor = hydra.utils.instantiate(actor_cfg)"]
        ActorOpt["self.actor_optimizer"]
    end
    
    ActorClass --> ActorInst
    ActorParams --> ActorInst
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hidden_dim` | int | 1024 | Number of neurons in each hidden layer |
| `hidden_depth` | int | 2 | Number of hidden layers in the network |
| `log_std_bounds` | list[float] | [-5, 2] | Min/max bounds for log standard deviation of the policy |

Sources: [config/agent/sac.yaml:33-40](), [agent/sac.py:36]()

## Configuration Flow

The following diagram illustrates how configuration parameters flow through the SAC agent implementation:

```mermaid
flowchart TD
    subgraph "Configuration Process"
        YamlConfig["config/agent/sac.yaml"]
        TrainScript["train.py"]
        Hydra["Hydra Configuration System"]
        SACAgent["agent.sac.SACAgent"]
        
        Actor["DiagGaussianActor"]
        Critic["DoubleQCritic"]
        TargetCritic["Target Critic Networks"]
        
        Optimizers["Optimizers:
        - actor_optimizer
        - critic_optimizer
        - log_alpha_optimizer"]
    end
    
    YamlConfig --> Hydra
    Hydra --> TrainScript
    TrainScript -->|"instantiate"| SACAgent
    
    SACAgent -->|"hydra.utils.instantiate(critic_cfg)"| Critic
    SACAgent -->|"hydra.utils.instantiate(actor_cfg)"| Actor
    SACAgent -->|"critic.load_state_dict()"| TargetCritic
    
    SACAgent -->|"Create with LRs and betas"| Optimizers
```

Sources: [agent/sac.py:31-54](), [config/agent/sac.yaml:1-40]()

## Environment-Dependent Parameters

Several parameters in the agent configuration depend on the environment:

| Parameter | Description | How It's Set |
|-----------|-------------|--------------|
| `obs_dim` | Dimension of observation space | Set dynamically based on environment |
| `action_dim` | Dimension of action space | Set dynamically based on environment |
| `action_range` | Min/max values for actions | Set dynamically based on environment |

These parameters are marked with `???` in the configuration file and are set programmatically when the agent is instantiated in the training script. The actor and critic networks reference these values using Hydra's interpolation syntax:

```yaml
critic_cfg:
  params:
    obs_dim: ${agent.params.obs_dim}
    action_dim: ${agent.params.action_dim}
```

Sources: [config/agent/sac.yaml:5-7](), [config/agent/sac.yaml:28-29](), [config/agent/sac.yaml:36-37]()

## Temperature Parameter (Alpha)

The temperature parameter α controls the trade-off between exploration (maximizing entropy) and exploitation (maximizing reward). In SAC, the temperature can be fixed or learned during training:

- `init_temperature`: Initial value for α (default: 0.1)
- `learnable_temperature`: Whether α should be learned automatically (default: true)
- `target_entropy`: Set automatically to -action_dim (negative dimension of action space)

When `learnable_temperature` is true, α is adjusted to maintain the policy entropy close to the target entropy value, balancing exploration and exploitation automatically.

Sources: [agent/sac.py:38-41](), [agent/sac.py:121-128](), [config/agent/sac.yaml:12-13]()

## Update Mechanism

The agent's update mechanism uses the configured parameters to control how frequently different components are updated:

```mermaid
graph TD
    subgraph "Update Process"
        Update["agent.update()"]
        CriticUpdate["update_critic()"]
        ActorUpdate["update_actor_and_alpha()"]
        TargetUpdate["soft_update_params()"]
        
        Update --> CriticUpdate
        Update -->|"if step % actor_update_frequency == 0"| ActorUpdate
        Update -->|"if step % critic_target_update_frequency == 0"| TargetUpdate
    end
    
    subgraph "Configuration Parameters"
        ActorFreq["actor_update_frequency: 1"]
        CriticFreq["critic_target_update_frequency: 2"]
        Tau["critic_tau: 0.005"]
    end
    
    ActorFreq --> ActorUpdate
    CriticFreq --> TargetUpdate
    Tau --> TargetUpdate
```

Sources: [agent/sac.py:130-144](), [config/agent/sac.yaml:17-21]()

## Common Configuration Modifications

Here are some common modifications to the agent configuration that might be useful:

1. **Adjusting exploration-exploitation trade-off**:
   - Increase `init_temperature` for more exploration
   - Decrease `init_temperature` for more exploitation
   - Set `learnable_temperature: false` to use a fixed temperature

2. **Modifying network capacity**:
   - Change `hidden_dim` to increase/decrease network capacity
   - Adjust `hidden_depth` to add/remove layers

3. **Changing learning dynamics**:
   - Adjust learning rates (`actor_lr`, `critic_lr`, `alpha_lr`)
   - Modify update frequencies (`actor_update_frequency`, `critic_target_update_frequency`)
   - Change `critic_tau` to adjust how quickly target networks track learned networks

4. **Modifying policy constraints**:
   - Adjust `log_std_bounds` to change the minimum/maximum standard deviation of the policy

Sources: [config/agent/sac.yaml:1-40](), [agent/sac.py:13-56]()

---

# Page: Examples & Tutorials

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/sac.ipynb](data/sac.ipynb)
- [train.py](train.py)

</details>



This page provides practical guidance on using the PyTorch SAC implementation for training and evaluating reinforcement learning agents. You'll find step-by-step examples and useful tutorials for getting started with the codebase. For details about the underlying SAC algorithm, see [SAC Algorithm Implementation](#2.2), and for configuration options, refer to [Configuration](#5).

## Basic Training Example

The simplest way to start training an agent is by using the default configuration with a specific environment. Let's walk through a basic example of training a SAC agent on the cheetah run task.

### Quickstart Command

```bash
python train.py env=cheetah_run
```

This command initializes training with the following default flow:

```mermaid
flowchart TD
    A["Initialize Training"] --> B["Create cheetah_run environment"]
    B --> C["Initialize SAC agent"]
    C --> D["Create replay buffer"]
    D --> E["Begin training loop"]
    E --> F["Collect initial random experiences"]
    F --> G["Train agent through environment interaction"]
    G --> H["Periodically evaluate & record videos"]
    H --> I["Store logs and metrics"]

    style A stroke-width:1px
    style G stroke-width:2px
    style H stroke-width:2px
```

Sources: [README.md:24-28](), [train.py:152-159]()

### What Happens During Training

When you run the training command, the system performs these steps:

1. Creates a workspace that initializes the environment, agent, and replay buffer
2. Fills the replay buffer with initial random experiences (seed steps)
3. Runs the training loop where the agent learns by interacting with the environment
4. Periodically evaluates the agent's performance and records videos
5. Saves logs to the experiment directory

The training progress can be monitored through TensorBoard:

```bash
tensorboard --logdir exp
```

Sources: [README.md:24-32](), [train.py:97-149]()

## Configuring Different Environments

The codebase supports various environments from the DeepMind Control Suite (DMC). You can specify the environment by changing the `env` parameter.

### Available Environments

| Environment Name | Description | Command |
|------------------|-------------|---------|
| cheetah_run | Cheetah running task | `python train.py env=cheetah_run` |
| walker_walk | Walker walking task | `python train.py env=walker_walk` |
| ball_in_cup_catch | Ball-in-cup catching task | `python train.py env=ball_in_cup_catch` |
| finger_spin | Finger spinning task | `python train.py env=finger_spin` |
| cartpole_swingup | Cartpole swingup task | `python train.py env=cartpole_swingup` |

The environment setup process is handled by the `make_env` helper function:

```mermaid
flowchart LR
    A["Environment Name"] --> B["make_env()"]
    B --> C["Parse domain & task names"]
    C --> D["Initialize dmc2gym environment"]
    D --> E["Apply seed"]
    E --> F["Validate action space"]
    F --> G["Return ready-to-use environment"]

    style B stroke-width:2px
    style D stroke-width:2px
```

Sources: [train.py:22-39]()

## Customizing Training Parameters

You can customize various aspects of the training process using Hydra's configuration system. Here are some useful parameters you can modify:

### Common Training Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| seed | Random seed for reproducibility | `python train.py seed=42` |
| num_train_steps | Total number of training steps | `python train.py num_train_steps=1000000` |
| num_seed_steps | Steps to fill replay buffer before training | `python train.py num_seed_steps=5000` |
| eval_frequency | Steps between evaluations | `python train.py eval_frequency=10000` |
| num_eval_episodes | Episodes per evaluation | `python train.py num_eval_episodes=10` |
| device | Device to run on (cuda/cpu) | `python train.py device=cuda` |

You can combine multiple parameters:

```bash
python train.py env=cheetah_run seed=42 num_train_steps=2000000 device=cuda
```

For detailed information about all available configuration options, see [Training Configuration](#5.1) and [Agent Configuration](#5.2).

Sources: [train.py:42-65](), [README.md:24-28]()

## Evaluation and Visualization

The system automatically evaluates the agent at regular intervals and can record videos of the agent's performance.

### Evaluation Process

During training, evaluations occur every `eval_frequency` steps. The evaluation process:

1. Runs `num_eval_episodes` episodes with deterministic policy (no exploration)
2. Records video of the first evaluation episode
3. Calculates and logs the average episode reward

```mermaid
flowchart TD
    A["evaluate() method called"] --> B["Run num_eval_episodes"]
    B --> C["For each episode:"]
    C --> D["Reset environment"]
    D --> E["Run episode with deterministic policy"]
    E --> F["Record video if first episode"]
    F --> G["Calculate episode reward"]
    G --> C
    C --> H["Log average episode reward"]
    H --> I["Save video as {step}.mp4"]
    
    style A stroke-width:1px
    style E stroke-width:2px
    style F stroke-width:2px
```

Sources: [train.py:75-95]()

### Enabling Video Recording

Video recording is enabled by default. Videos are saved in the experiment directory with filenames corresponding to the training step. You can control video recording with:

```bash
# Disable video recording
python train.py save_video=False

# Enable video recording (default)
python train.py save_video=True
```

The recorded videos show the agent's behavior at different stages of training, allowing you to visually assess its learning progress.

Sources: [train.py:71-73](), [train.py:87-91]()

## Advanced Usage Examples

This section covers more advanced usage scenarios for the PyTorch SAC implementation.

### Training Process Visualization

The following diagram illustrates the full training process including the agent's interaction with the environment and the update cycle:

```mermaid
sequenceDiagram
    participant Train as "Training Loop"
    participant Agent as "SAC Agent"
    participant Env as "DMC Environment"
    participant Buffer as "Replay Buffer"
    participant Logger as "Logger"
    participant Video as "VideoRecorder"
    
    Note over Train: Start training
    
    loop Until num_seed_steps
        Train->>Env: Reset environment
        Env-->>Train: Initial observation
        Train->>Env: Random action
        Env-->>Train: next_obs, reward, done
        Train->>Buffer: Store experience
    end
    
    loop Until num_train_steps
        Train->>Env: Reset if episode done
        Env-->>Train: Observation
        Train->>Agent: act(obs, sample=True)
        Agent-->>Train: Action
        Train->>Env: Step(action)
        Env-->>Train: next_obs, reward, done
        Train->>Buffer: Store experience
        Train->>Agent: update(replay_buffer)
        Agent->>Buffer: Sample batch
        Buffer-->>Agent: Experiences
        Agent->>Agent: Update networks
        Agent->>Logger: Log metrics
        
        alt Every eval_frequency steps
            Train->>Agent: Evaluate
            loop num_eval_episodes
                Train->>Env: Reset
                Env-->>Train: Initial observation
                loop Until done
                    Train->>Agent: act(obs, sample=False)
                    Agent-->>Train: Action
                    Train->>Env: Step(action)
                    Env-->>Train: next_obs, reward, done
                    Train->>Video: Record frame
                end
            end
            Train->>Logger: Log evaluation metrics
            Train->>Video: Save video
        end
    end
```

Sources: [train.py:97-149](), [train.py:75-95]()

### Code Structure for Experimentation

When experimenting with the codebase, it's helpful to understand the relationship between the main components:

```mermaid
graph TD
    subgraph "Experimentation Flow"
        Train["train.py:Workspace"]
        Config["config/train.yaml"]
        Agent["agent/sac.py:SACAgent"]
        AgentConfig["config/agent/sac.yaml"]
        Env["DMC Environment"]
        Buffer["replay_buffer.py:ReplayBuffer"]
        Log["logger.py:Logger"]
        Video["video.py:VideoRecorder"]
    end
    
    Config -->|"configures"| Train
    Train -->|"instantiates"| Agent
    AgentConfig -->|"configures"| Agent
    Train -->|"creates"| Env
    Train -->|"initializes"| Buffer
    Train -->|"sets up"| Log
    Train -->|"sets up"| Video
    Agent -->|"samples from"| Buffer
    Agent -->|"logs to"| Log
    Env -->|"recorded by"| Video
    
    style Train stroke-width:2px
    style Agent stroke-width:2px
    style Config stroke-width:1px
    style AgentConfig stroke-width:1px
```

Sources: [train.py:42-73]()

### Output Directory Structure

After running an experiment, you'll find the following directory structure:

```
exp/
├── ${date}_${time}_${env}/
│   ├── .hydra/
│   │   ├── config.yaml
│   │   ├── hydra.yaml
│   │   └── overrides.yaml
│   ├── tb/                    # TensorBoard logs
│   ├── videos/                # Evaluation videos
│   │   ├── 10000.mp4
│   │   ├── 20000.mp4
│   │   └── ...
│   └── train.log              # Training log
```

You can examine the training results using TensorBoard:

```bash
tensorboard --logdir exp
```

Sources: [README.md:29-32]()

## Common Workflow Patterns

Here are some common workflow patterns when working with this codebase:

1. **Experiment with different environments**:
   ```bash
   python train.py env=cheetah_run
   python train.py env=walker_walk
   python train.py env=ball_in_cup_catch
   ```

2. **Compare different random seeds**:
   ```bash
   python train.py env=cheetah_run seed=1
   python train.py env=cheetah_run seed=2
   python train.py env=cheetah_run seed=3
   ```

3. **Modify network architecture**:
   ```bash
   python train.py agent.params.hidden_dim=512
   ```

4. **Adjust learning rates**:
   ```bash
   python train.py agent.params.actor_lr=1e-4 agent.params.critic_lr=1e-4
   ```

5. **Change temperature parameter behavior**:
   ```bash
   python train.py agent.params.init_temperature=0.1
   python train.py agent.params.learn_temperature=False
   ```

Sources: [README.md:24-32](), [train.py:152-159]()

## Troubleshooting

Here are some common issues you might encounter and how to resolve them:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| CUDA out of memory | Model too large for GPU | Reduce `agent.params.hidden_dim` or use smaller batch size |
| Poor performance | Insufficient training | Increase `num_train_steps` |
| Unstable learning | Learning rate too high | Decrease actor and critic learning rates |
| Environment errors | Missing dependencies | Make sure all dependencies in `conda_env.yml` are installed |
| High entropy/randomness | Temperature too high | Decrease `agent.params.init_temperature` |

If you continue to experience issues, refer to the [SAC Algorithm Implementation](#2.2) for deeper understanding of the algorithm components.

Sources: [README.md:17-22]()