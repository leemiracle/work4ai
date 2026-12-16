# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate_tmux_yaml.py](generate_tmux_yaml.py)
- [main.py](main.py)
- [run_all.yaml](run_all.yaml)

</details>



This document provides a technical overview of the PyTorch implementation of multiple state-of-the-art reinforcement learning algorithms. The repository contains implementations of Advantage Actor Critic (A2C), Proximal Policy Optimization (PPO), Actor Critic using Kronecker-Factored Trust Region (ACKTR), and Generative Adversarial Imitation Learning (GAIL).

## Purpose and Scope

This codebase implements reinforcement learning algorithms in PyTorch with a unified interface. It is designed both as a research platform for reinforcement learning and as a practical implementation of algorithms that can be applied to various environments. The implementation draws inspiration from OpenAI baselines but provides a more accessible PyTorch version with equivalent functionality.

The repository supports:
- Multiple reinforcement learning algorithm implementations (A2C, PPO, ACKTR)
- Imitation learning via GAIL with expert trajectories
- Various environments including Atari games, MuJoCo physics simulations, PyBullet, and DeepMind Control Suite
- Parallel training across multiple environments
- Comprehensive evaluation and visualization tools

For details on system installation, see [Installation and Requirements](#1.1). For a deeper look at system architecture, see [System Architecture](#1.2).

Sources: [README.md:9-16](), [main.py:13-20]()

## System Architecture

### High-Level System Components

```mermaid
graph TD
    subgraph "Core Components"
        Main["main.py"]
        Agent["RL Algorithm (A2C/PPO/ACKTR)"]
        Policy["Policy Network"]
        Env["Environment Manager"]
        Storage["RolloutStorage"]
        GAIL["GAIL (Optional)"]
    end
    
    User["User"] --> |"Executes"| Main
    Main --> |"Configures"| Agent
    Main --> |"Initializes"| Policy
    Main --> |"Creates"| Env
    Main --> |"Sets up"| Storage
    Main --> |"Optional: Sets up"| GAIL
    
    Policy --> |"Provides actions"| Env
    Env --> |"Provides observations/rewards"| Storage
    Storage --> |"Provides experience data"| Agent
    Agent --> |"Updates"| Policy
    
    GAIL --> |"Modifies rewards"| Storage
```

Sources: [main.py:23-97](), [main.py:105-163]()

### Code Structure and Module Interactions

```mermaid
graph TD
    Main["main.py: main()"]
    Args["a2c_ppo_acktr/arguments.py: get_args()"]
    MakeEnv["a2c_ppo_acktr/envs.py: make_vec_envs()"]
    PolicyClass["a2c_ppo_acktr/model.py: Policy"]
    RolloutClass["a2c_ppo_acktr/storage.py: RolloutStorage"]
    AlgoA2C["a2c_ppo_acktr/algo/a2c_acktr.py: A2C_ACKTR"]
    AlgoPPO["a2c_ppo_acktr/algo/ppo.py: PPO"]
    GailModule["a2c_ppo_acktr/algo/gail.py: Discriminator"]
    EvalModule["evaluation.py: evaluate()"]
    
    Main --> |"1. Parse arguments"| Args
    Main --> |"2. Create environments"| MakeEnv
    Main --> |"3. Initialize policy"| PolicyClass
    Main --> |"4. Initialize algorithm (based on args.algo)"| AlgoSelect
    AlgoSelect["Algorithm Selection"] --> AlgoA2C
    AlgoSelect --> AlgoPPO
    Main --> |"5. Initialize rollout storage"| RolloutClass
    Main --> |"6. Optional: Setup GAIL"| GailModule
    Main --> |"7. Execute training loop"| Training
    Main --> |"8. Periodic evaluation"| EvalModule
```

Sources: [main.py:23-96](), [main.py:189-194]()

### Training Loop Workflow

```mermaid
graph TD
    TrainingLoop["Training Loop (main.py)"] 
    Act["actor_critic.act()"]
    EnvStep["envs.step(action)"]
    Insert["rollouts.insert()"]
    GailUpdate["discr.update() (if GAIL enabled)"]
    GailReward["discr.predict_reward() (if GAIL enabled)"]
    ComputeReturns["rollouts.compute_returns()"]
    AgentUpdate["agent.update(rollouts)"]
    AfterUpdate["rollouts.after_update()"]
    
    TrainingLoop --> |"1. Sample actions"| Act
    TrainingLoop --> |"2. Execute in environment"| EnvStep
    TrainingLoop --> |"3. Store experience"| Insert
    TrainingLoop --> |"4. Optional: Update GAIL"| GailUpdate
    TrainingLoop --> |"5. Optional: Modify rewards with GAIL"| GailReward
    TrainingLoop --> |"6. Compute returns"| ComputeReturns
    TrainingLoop --> |"7. Update policy"| AgentUpdate
    TrainingLoop --> |"8. Reset storage"| AfterUpdate
```

Sources: [main.py:105-163]()

## Supported Environments

The system interfaces with environments using the OpenAI Gym API and supports several major environment types:

| Environment Type | Description | Examples | Configuration |
|------------------|-------------|----------|--------------|
| Atari | Classic Atari 2600 games | PongNoFrameskip-v4, BreakoutNoFrameskip-v4 | Uses frame stacking and preprocessing |
| MuJoCo | Physics-based continuous control tasks | Reacher-v2, HalfCheetah-v2 | Requires `--use-proper-time-limits` flag |
| PyBullet | Open-source physics engine | HumanoidBulletEnv-v0 | Free alternative to MuJoCo |
| DeepMind Control Suite | DeepMind's physics-based environments | dm.hopper.stand | Requires format `dm.<domain_name>.<task_name>` |

The environment system uses vectorized environments to run multiple instances in parallel, improving training efficiency. Environment wrappers handle preprocessing, normalization, and monitoring.

Sources: [README.md:30-40](), [main.py:41-42]()

## Implemented Algorithms

### Algorithm Overview

| Algorithm | Description | Key Features | Implementation |
|-----------|-------------|--------------|---------------|
| A2C | Advantage Actor-Critic | Synchronous, deterministic version of A3C | `a2c_ppo_acktr/algo/a2c_acktr.py` |
| PPO | Proximal Policy Optimization | Clip constraint on policy updates | `a2c_ppo_acktr/algo/ppo.py` |
| ACKTR | Actor-Critic with Kronecker-Factored Trust Region | K-FAC optimizer for natural gradient updates | `a2c_ppo_acktr/algo/a2c_acktr.py` with `acktr=True` |
| GAIL | Generative Adversarial Imitation Learning | Learning from expert demonstrations | `a2c_ppo_acktr/algo/gail.py` |

For detailed explanations of each algorithm implementation, see [Reinforcement Learning Algorithms](#5).

Sources: [README.md:9-15](), [main.py:50-72](), [main.py:74-90]()

### Policy Network Architecture

```mermaid
graph TD
    Policy["Policy (model.py)"]
    Base["NNBase (abstract base)"]
    CNNBase["CNNBase (for images)"]
    MLPBase["MLPBase (for vectors)"]
    Distributions["Distribution modules"]
    Categorical["Categorical (discrete)"]
    DiagGaussian["DiagGaussian (continuous)"]
    Bernoulli["Bernoulli (binary)"]
    
    Policy --> |"Contains"| Base
    Base --> |"Visual observations"| CNNBase
    Base --> |"Vector observations"| MLPBase
    
    Policy --> |"Contains"| Distributions
    Distributions --> |"Discrete actions"| Categorical
    Distributions --> |"Continuous actions"| DiagGaussian
    Distributions --> |"Binary actions"| Bernoulli
```

The policy network (`Policy` class) serves as an actor-critic architecture that outputs both action distributions and value estimates. The network architecture automatically adapts to the observation and action spaces of the environment.

Sources: [main.py:44-48]()

## Environment System

```mermaid
graph TD
    MakeVecEnvs["make_vec_envs()"]
    MakeEnv["make_env()"]
    GymMake["gym.make()"]
    VecEnv["VecPyTorch"]
    VecNorm["VecNormalize"]
    TimeLimitMask["TimeLimitMask"]
    Monitor["Monitor"]
    AtariPreproc["AtariPreprocessing"]
    
    MakeVecEnvs --> |"Creates multiple envs"| MakeEnv
    MakeEnv --> |"Creates single env"| GymMake
    GymMake --> |"Wraps with"| TimeLimitMask
    TimeLimitMask --> |"Wraps with"| Monitor
    Monitor --> |"If Atari, adds"| AtariPreproc
    
    MakeVecEnvs --> |"Vectorizes with"| VecEnv
    MakeVecEnvs --> |"Optionally normalizes with"| VecNorm
```

The environment system wraps the underlying OpenAI Gym environments with several layers to:
1. Handle vectorization for parallel execution
2. Convert observations to PyTorch tensors
3. Apply optional normalization of observations and rewards
4. Add monitoring for logging performance
5. Apply environment-specific preprocessing (e.g., for Atari)

For more details on the environment system, see [Environment System](#3).

Sources: [main.py:41-42]()

## Running Experiments

The repository supports both single experiment runs and parallel execution across multiple environments and seeds:

- **Single runs**: Use `main.py` with appropriate command-line arguments
- **Parallel runs**: Use `generate_tmux_yaml.py` to create a YAML configuration for parallel execution with tmux

Example commands for common environments:

```
# Atari with PPO
python main.py --env-name "PongNoFrameskip-v4" --algo ppo --use-gae --lr 2.5e-4 --clip-param 0.1 --value-loss-coef 0.5 --num-processes 8 --num-steps 128 --num-mini-batch 4 --use-linear-lr-decay --entropy-coef 0.01

# MuJoCo with PPO
python main.py --env-name "Reacher-v2" --algo ppo --use-gae --log-interval 1 --num-steps 2048 --num-processes 1 --lr 3e-4 --entropy-coef 0 --value-loss-coef 0.5 --ppo-epoch 10 --num-mini-batch 32 --gamma 0.99 --gae-lambda 0.95 --num-env-steps 1000000 --use-linear-lr-decay --use-proper-time-limits
```

For detailed information on command-line arguments and experiment configuration, see [Command Line Arguments](#7.1) and [Parallel Execution](#7.2).

Sources: [README.md:82-134](), [generate_tmux_yaml.py:1-37](), [run_all.yaml]()

## Visualization and Evaluation

The repository includes functionality for visualizing trained agents and evaluating performance:

- **Visualizing agents**: Use `enjoy.py` to run a trained agent in the environment with rendering
- **Performance evaluation**: The training script performs periodic evaluation and logs performance metrics
- **Visualization notebooks**: Use `visualize.ipynb` to generate training curves and other visualizations

For more details on evaluation and visualization, see [Evaluation and Visualization](#8).

Sources: [README.md:122-134](), [main.py:189-194]()

## System Summary

This repository implements several state-of-the-art reinforcement learning algorithms with a unified, modular architecture. The system's key strengths include:

1. **Modularity**: Clear separation between environment handling, policy networks, algorithm logic, and training coordination
2. **Flexibility**: Support for multiple algorithms and environment types
3. **Efficiency**: Vectorized environments and optimized training loops
4. **Research-friendly**: Easy configuration and experiment management tools

The codebase follows reinforcement learning best practices with a clear, consistent structure that makes it accessible for both research and application.

Sources: [README.md:9-28](), [main.py]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate_tmux_yaml.py](generate_tmux_yaml.py)
- [requirements.txt](requirements.txt)
- [run_all.yaml](run_all.yaml)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for setting up the pytorch-a2c-ppo-acktr-gail repository and installing all necessary dependencies. The repository implements several reinforcement learning algorithms (A2C, PPO, ACKTR) and supports Generative Adversarial Imitation Learning (GAIL). For information about the overall system architecture, see [System Architecture](#1.2).

## System Requirements

### Hardware Requirements

While the codebase can run on standard hardware, performance will vary based on the environments and algorithms used:

- **CPU**: Multi-core processor recommended for environment parallelization
- **RAM**: 8GB minimum, 16GB+ recommended for larger environments
- **GPU**: CUDA-compatible GPU recommended for faster training, especially for CNN-based policies
- **Storage**: ~1GB for codebase and dependencies (more if installing MuJoCo)

### Software Requirements

The codebase has been developed and tested with:

- **Python**: Python 3.x (Python 2.x might work but is untested)
- **Operating System**: Compatible with Linux, macOS, and Windows

## Core Dependencies

The repository relies on the following core packages:

```mermaid
graph TD
    PyTorchA2CPPOACKTR["pytorch-a2c-ppo-acktr-gail"]
    
    PyTorch["PyTorch"]
    Gym["OpenAI Gym"]
    StableBaselines["Stable-Baselines3"]
    Matplotlib["Matplotlib"]
    PyBullet["PyBullet"]
    H5py["h5py"]
    
    PyTorchA2CPPOACKTR --> PyTorch
    PyTorchA2CPPOACKTR --> Gym
    PyTorchA2CPPOACKTR --> StableBaselines
    PyTorchA2CPPOACKTR --> Matplotlib
    PyTorchA2CPPOACKTR --> PyBullet
    PyTorchA2CPPOACKTR --> H5py
    
    EnvSub["Environment-Specific Dependencies"]
    
    EnvSub --> Atari["Atari Learning Environment"]
    EnvSub --> MuJoCo["MuJoCo"]
    EnvSub --> DMControl["DeepMind Control Suite"]
    
    PyTorchA2CPPOACKTR --> EnvSub
```

Sources: [requirements.txt:1-5](), [setup.py:3-7](), [README.md:42-46]()

## Installation Process

### Basic Installation

Follow these steps to install the repository and its basic dependencies:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install PyTorch"]
    B --> C["Install Core Dependencies"]
    C --> D["Install Environment-Specific Dependencies"]
    D --> E["Verify Installation"]
    
    B1["Conda: conda install pytorch torchvision -c soumith"]
    B2["Pip: pip install torch torchvision"]
    B --> B1
    B --> B2
    
    C1["pip install -r requirements.txt"]
    C --> C1
    
    D1["Atari: conda install -c conda-forge gym-atari"]
    D2["MuJoCo: Follow MuJoCo installation guide"]
    D3["PyBullet: Already installed via requirements.txt"]
    D4["DMControl: Install dm_control and dm_control2gym"]
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    
    E1["Run a simple example to verify functionality"]
    E --> E1
```

Sources: [README.md:48-59]()

### Step-by-Step Instructions

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/ikostrikov/pytorch-a2c-ppo-acktr-gail.git
   cd pytorch-a2c-ppo-acktr-gail
   ```

2. **Install PyTorch**:
   ```bash
   conda install pytorch torchvision -c soumith
   ```
   Alternatively, follow the official PyTorch installation instructions from the [PyTorch website](https://pytorch.org/).

3. **Install Core Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Environment-Specific Dependencies**:

   a. **For Atari Environments**:
   ```bash
   conda install -c conda-forge gym-atari
   ```

   b. **For MuJoCo Environments**:
   MuJoCo requires separate installation and licensing. However, the author recommends PyBullet as a free alternative.

   c. **For DeepMind Control Suite**:
   ```bash
   pip install git+git://github.com/deepmind/dm_control.git
   pip install git+https://github.com/martinseilair/dm_control2gym.git
   ```

Sources: [README.md:48-59](), [README.md:30-40]()

## Supported Environments

The repository supports various reinforcement learning environments through OpenAI Gym interfaces:

| Environment | Package | Installation Method | Notes |
|-------------|---------|---------------------|-------|
| Atari Games | `gym-atari` | `conda install -c conda-forge gym-atari` | Classic arcade games |
| MuJoCo | `mujoco-py` | Separate installation | Requires license, author recommends PyBullet instead |
| PyBullet | `pybullet` | Included in requirements.txt | Free alternative to MuJoCo |
| DeepMind Control Suite | `dm_control`, `dm_control2gym` | Separate installation | Accessed via custom wrapper |

Sources: [README.md:30-40]()

## Environment Setup for DeepMind Control Suite

To use DeepMind Control Suite environments, use the following naming convention:

```
--env-name dm.<domain_name>.<task_name>
```

For example, to use the hopper domain with the stand task:

```
--env-name dm.hopper.stand
```

The codebase uses [dm_control2gym](https://github.com/martinseilair/dm_control2gym) to provide a standard Gym interface for DeepMind Control Suite environments.

Sources: [README.md:40-40]()

## Dependency Management Structure

The dependencies are managed through two main files:

```mermaid
graph LR
    User["User"] --> Install["Installation Process"]
    
    Install --> Requirements["requirements.txt"]
    Install --> Setup["setup.py"]
    
    Requirements --> CoreDeps["Core Dependencies"]
    Setup --> PackageDeps["Package Dependencies"]
    
    CoreDeps --> Gym["gym"]
    CoreDeps --> Matplotlib["matplotlib"]
    CoreDeps --> PyBullet["pybullet"]
    CoreDeps --> StableBaselines["stable-baselines3"]
    CoreDeps --> H5py["h5py"]
    
    PackageDeps --> GymPkg["gym"]
    PackageDeps --> MatplotlibPkg["matplotlib"]
    PackageDeps --> PyBulletPkg["pybullet"]
    PackageDeps --> StableBaselinesPkg["stable-baselines3"]
```

Sources: [requirements.txt:1-5](), [setup.py:3-7]()

## Verification and Testing

After installation, you can verify that everything is working correctly by running a simple test:

```bash
# For Atari environments
python main.py --env-name "PongNoFrameskip-v4" --num-processes 1 --num-steps 20

# For MuJoCo/PyBullet environments
python main.py --env-name "Reacher-v2" --num-processes 1 --num-steps 20 --use-proper-time-limits
```

If these commands run without errors, your installation is successful.

Sources: [README.md:84-110]()

## Troubleshooting Common Issues

### GPU Not Detected

If your CUDA-compatible GPU is not being detected, ensure that:
1. You have installed a CUDA-compatible version of PyTorch
2. Your NVIDIA drivers are up to date
3. CUDA is properly installed on your system

To force CPU-only mode, use the `--no-cuda` flag when running:

```bash
python main.py --env-name "PongNoFrameskip-v4" --no-cuda
```

### Environment-Specific Issues

- **Atari**: Ensure you have the ROM files properly installed
- **MuJoCo**: Check that your license is valid and properly installed
- **DeepMind Control Suite**: Make sure MuJoCo is correctly set up as it's a dependency

### Package Version Conflicts

If you encounter package version conflicts, consider using a virtual environment:

```bash
# Create a new conda environment
conda create -n rl-env python=3.8
conda activate rl-env

# Then proceed with the installation steps
```

Sources: [README.md:42-59](), [run_all.yaml:19-19]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [a2c_ppo_acktr/envs.py](a2c_ppo_acktr/envs.py)
- [evaluation.py](evaluation.py)
- [generate_tmux_yaml.py](generate_tmux_yaml.py)
- [main.py](main.py)
- [run_all.yaml](run_all.yaml)

</details>



This document describes the overall system architecture of the PyTorch A2C/PPO/ACKTR/GAIL implementation. It provides a detailed overview of the core components, their interactions, and the flow of data during training. For specific details about the training loop, see [Training System](#2), and for environment management see [Environment System](#3).

## High-Level Architecture

The repository implements a modular architecture for reinforcement learning algorithms with clear separation between environment handling, policy representation, algorithm implementation, and training logistics.

```mermaid
graph TD
    subgraph "Entry Points"
        Main["main.py"]
        Enjoy["enjoy.py"]
        ParallelRun["generate_tmux_yaml.py"]
    end

    subgraph "Core Components"
        Args["Arguments Parser"] 
        Env["Environment System"]
        Policy["Policy Models"]
        Algorithms["RL Algorithms"]
        Storage["Experience Storage"]
        Eval["Evaluation"]
    end
    
    Main --> Args
    Main --> Env
    Main --> Policy
    Main --> Algorithms
    Main --> Storage
    Main --> Eval
    
    Enjoy --> Policy
    Enjoy --> Env
    
    ParallelRun --> Main
    
    Env --> Storage
    Policy --> Env
    Storage --> Algorithms
    Algorithms --> Policy
```

Sources: [main.py:23-196](), [evaluation.py:8-48](), [generate_tmux_yaml.py:1-37]()

## Core Components

The system consists of several key components that work together during training and evaluation:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| Main Training Loop | Orchestrates the training process | main.py |
| Environment System | Creates and manages environments | a2c_ppo_acktr/envs.py |
| Policy Models | Implements actor-critic networks | a2c_ppo_acktr/model.py |
| RL Algorithms | Implements A2C, PPO, ACKTR | a2c_ppo_acktr/algo/ |
| Experience Storage | Stores and processes agent experiences | a2c_ppo_acktr/storage.py |
| GAIL | Implements imitation learning | a2c_ppo_acktr/algo/gail.py |
| Evaluation | Evaluates trained policies | evaluation.py |

Sources: [main.py:14-20](), [main.py:41-194]()

## Component Interactions

### Initialization Process

The initialization process involves setting up the required components before training begins:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Args as "Arguments Parser"
    participant Envs as "Environment System"
    participant Policy as "Policy Network"
    participant Algo as "Algorithm"
    participant Storage as "RolloutStorage"
    
    Main->>Args: get_args()
    Args-->>Main: parsed arguments
    
    Main->>Envs: make_vec_envs(args)
    Envs-->>Main: vectorized environments
    
    Main->>Policy: Policy(observation_space, action_space)
    Policy-->>Main: initialized policy
    
    alt args.algo == 'a2c'
        Main->>Algo: A2C_ACKTR(actor_critic, ...)
    else args.algo == 'ppo'
        Main->>Algo: PPO(actor_critic, ...)
    else args.algo == 'acktr'
        Main->>Algo: A2C_ACKTR(actor_critic, ..., acktr=True)
    end
    
    alt args.gail
        Main->>Algo: Initialize GAIL components
    end
    
    Main->>Storage: RolloutStorage(args.num_steps, args.num_processes, ...)
    
    Main->>Envs: reset()
    Envs-->>Main: initial observations
    Main->>Storage: store initial observations
```

Sources: [main.py:23-98]()

### Data Flow During Training

The training loop showcases how data flows between components:

```mermaid
graph TD
    subgraph "Training Loop"
        Main["main.py Training Loop"]
        Act["Actor-Critic.act()"]
        EnvStep["Environment.step()"]
        Insert["RolloutStorage.insert()"]
        ComputeReturns["RolloutStorage.compute_returns()"]
        AlgoUpdate["Algorithm.update()"]
        AfterUpdate["RolloutStorage.after_update()"]
    end
    
    Main -->|1. Get actions| Act
    Act -->|2. Return actions| Main
    Main -->|3. Step environment| EnvStep
    EnvStep -->|4. Return next state, reward| Main
    Main -->|5. Store transitions| Insert
    Main -->|6. Compute returns| ComputeReturns
    Main -->|7. Update policy| AlgoUpdate
    Main -->|8. Reset storage| AfterUpdate
    
    subgraph "Optional GAIL"
        GAIL["GAIL Components"]
        Main -->|If GAIL enabled| GAIL
        GAIL -->|Modify rewards| ComputeReturns
    end
    
    subgraph "Periodic Operations"
        Evaluate["Evaluation"]
        SaveModel["Save Model"]
        Main -->|Every eval_interval| Evaluate
        Main -->|Every save_interval| SaveModel
    end
```

Sources: [main.py:105-194]()

## System Modules in Detail

### Environment Management System

The environment system is responsible for creating, wrapping, and managing reinforcement learning environments:

```mermaid
graph TD
    subgraph "Environment Creation"
        MakeVecEnvs["make_vec_envs()"]
        MakeEnv["make_env()"]
        CreateEnv["gym.make() / dmc2gym.make()"]
        Wrappers["Environment Wrappers"]
    end
    
    subgraph "Vectorization"
        DummyVec["DummyVecEnv"]
        SubprocVec["SubprocVecEnv"]
        VecNorm["VecNormalize"]
        VecPyTorch["VecPyTorch"]
        VecFrameStack["VecPyTorchFrameStack"]
    end
    
    MakeVecEnvs -->|Creates multiple envs| MakeEnv
    MakeEnv -->|Creates single env| CreateEnv
    CreateEnv --> Wrappers
    
    MakeVecEnvs -->|Single process| DummyVec
    MakeVecEnvs -->|Multiple processes| SubprocVec
    
    DummyVec --> VecNorm
    SubprocVec --> VecNorm
    
    VecNorm --> VecPyTorch
    VecPyTorch --> VecFrameStack
```

Sources: [a2c_ppo_acktr/envs.py:35-80](), [a2c_ppo_acktr/envs.py:83-114]()

### Policy Architecture

The policy architecture implements actor-critic networks for both discrete and continuous action spaces:

```mermaid
graph TD
    subgraph "Policy Module"
        Policy["Policy Class"]
        Base["NNBase"]
        CNNBase["CNNBase"]
        MLPBase["MLPBase"]
        Distributions["Distributions"]
    end
    
    Policy -->|"Uses"| Base
    Base -->|"Image input"| CNNBase
    Base -->|"Vector input"| MLPBase
    
    Policy -->|"Action distribution"| Distributions
    
    Distributions -->|"Discrete actions"| Categorical["Categorical"]
    Distributions -->|"Continuous actions"| DiagGaussian["DiagGaussian"]
    Distributions -->|"Binary actions"| Bernoulli["Bernoulli"]
    
    Policy -->|"act()"| Act["Get actions"]
    Policy -->|"get_value()"| Value["Get state values"]
    Policy -->|"evaluate_actions()"| Evaluate["Evaluate action log probs"]
```

Sources: [main.py:44-47](), [main.py:116-118](), [main.py:137-139]()

### Algorithm Implementation

The repository provides implementations for multiple RL algorithms with a consistent interface:

```mermaid
graph TD
    subgraph "Algorithm Implementations"
        A2C["A2C_ACKTR Class"]
        PPO["PPO Class"]
        ACKTR["A2C_ACKTR(acktr=True)"]
    end
    
    subgraph "Algorithm Interface"
        Update["update() method"]
    end
    
    A2C --> Update
    PPO --> Update
    ACKTR --> Update
    
    subgraph "GAIL Extension"
        GAIL["GAIL Component"]
        Discriminator["Discriminator"]
        ExpertDataset["ExpertDataset"]
        
        GAIL --> Discriminator
        GAIL --> ExpertDataset
        Discriminator -->|"update()"| DiscUpdate["Update discriminator"]
        Discriminator -->|"predict_reward()"| PredictReward["Generate rewards"]
    end
```

Sources: [main.py:50-72](), [main.py:74-90](), [main.py:141-155](), [main.py:160]()

### Experience Collection

The RolloutStorage class manages experience collection during training:

```mermaid
graph TD
    subgraph "RolloutStorage"
        Insert["insert()"]
        ComputeReturns["compute_returns()"]
        AfterUpdate["after_update()"]
        Feed["feed_forward_generator()"]
    end
    
    Insert -->|"Store transitions"| Data["Stored Experiences:
    - observations
    - actions
    - action_log_probs
    - rewards
    - value_preds
    - returns
    - masks"]
    
    ComputeReturns -->|"Calculate returns"| Data
    Data -->|"Provide batches"| Feed
    AfterUpdate -->|"Reset after update"| Data
```

Sources: [main.py:92-94](), [main.py:133-134](), [main.py:157-158](), [main.py:162]()

## Parallel Execution Architecture

The system supports running multiple experiments in parallel using tmux:

```mermaid
graph TD
    GenYAML["generate_tmux_yaml.py"]
    RunAllYAML["run_all.yaml"]
    TMUXSessions["tmux Sessions"]
    
    GenYAML -->|"Generates"| RunAllYAML
    RunAllYAML -->|"Creates"| TMUXSessions
    
    subgraph "Parallel Experiments"
        Exp1["Experiment 1: Env+Seed"]
        Exp2["Experiment 2: Env+Seed"]
        Exp3["Experiment 3: Env+Seed"]
        Exp4["Experiment N: Env+Seed"]
    end
    
    TMUXSessions -->|"Runs"| Exp1
    TMUXSessions -->|"Runs"| Exp2
    TMUXSessions -->|"Runs"| Exp3
    TMUXSessions -->|"Runs"| Exp4
```

Sources: [generate_tmux_yaml.py:1-37](), [run_all.yaml:1-193]()

## Evaluation Architecture

The evaluation system is used to assess trained policies:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Eval as "evaluate()"
    participant Envs as "eval_envs"
    participant Policy as "actor_critic"
    
    Main->>Eval: evaluate(actor_critic, obs_rms, ...)
    Eval->>Envs: make_vec_envs(eval=True)
    Envs-->>Eval: vectorized test environments
    
    loop Until 10 episodes completed
        Eval->>Policy: act(obs, deterministic=True)
        Policy-->>Eval: actions
        Eval->>Envs: step(actions)
        Envs-->>Eval: next_obs, rewards, dones, infos
        Eval->>Eval: collect episode rewards
    end
    
    Eval-->>Main: mean evaluation reward
```

Sources: [evaluation.py:8-48](), [main.py:190-194]()

## Conclusion

The system architecture follows a modular design that separates concerns between algorithm implementation, environment handling, policy representation, and training logistics. This design enables flexibility in selecting different algorithms (A2C, PPO, ACKTR) and optional components like GAIL while providing a consistent interface for experimentation.

The repository's structure prioritizes code reuse and maintainability, with clear separation between components that enables easy extension and modification. The architecture supports various environments (Atari, MuJoCo, PyBullet, DeepMind Control Suite) through a unified environment interface, making it a versatile framework for reinforcement learning research and implementation.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/storage.py](a2c_ppo_acktr/storage.py)
- [main.py](main.py)

</details>



## Purpose and Scope

The Training System is the core component of the PyTorch A2C/PPO/ACKTR/GAIL implementation that orchestrates the reinforcement learning process. This document explains the primary training loop structure, experience collection mechanisms, and how different components interact during training. For information about specific reinforcement learning algorithms, see [Reinforcement Learning Algorithms](#5).

The training system is responsible for:
1. Setting up environments and agents
2. Collecting experiences through environment interaction
3. Computing returns and advantages
4. Updating policy networks based on collected data
5. Integrating optional components like GAIL for imitation learning

## Training Process Overview

The training system follows a standard actor-critic reinforcement learning approach where agents interact with environments to collect experiences, then use these experiences to improve their policies.

```mermaid
flowchart TD
    subgraph "Training Loop"
        direction TB
        A["Initialize Environment and Policy"] --> B["Collect Experiences"]
        B --> C["Compute Returns"]
        C --> D["Update Policy"]
        D --> E["After Update Operations"]
        E --> B
    end
    
    subgraph "Experience Collection"
        direction TB
        F["Sample Actions from Policy"] --> G["Execute Actions in Environment"]
        G --> H["Store Results in RolloutStorage"]
    end
    
    subgraph "Policy Update"
        direction TB
        I["Process Collected Experiences"] --> J["Update Policy Parameters"]
    end
    
    A -.-> Init["main(): Initialize components"]
    B -.-> Collect["RolloutStorage: Store trajectories"]
    C -.-> Compute["compute_returns(): Calculate advantages"]
    D -.-> Update["agent.update(): Optimize policy"]
    E -.-> Reset["after_update(): Reset storage"]
```

Sources: [main.py:23-196](), [a2c_ppo_acktr/storage.py:9-64]()

## Training Loop Architecture

The training system is constructed as a loop that iteratively collects experiences and updates policies. Below is a detailed look at the components and their interactions:

```mermaid
flowchart TB
    subgraph "Training System Components"
        direction TB
        Args["get_args()"] --> Main["main()"]
        Main --> Envs["make_vec_envs()"]
        Main --> ActorCritic["Policy(observation_space, action_space)"]
        Main --> Agent["algo.A2C_ACKTR()/PPO()"]
        Main --> Storage["RolloutStorage"]
        Main --> |"Optional"| GAIL["gail.Discriminator()"]
        
        Storage --> ExperienceLoop["Experience Collection Loop"]
        ExperienceLoop --> ActorCritic
        ActorCritic --> |"act()"| Actions["Actions"]
        Actions --> Envs
        Envs --> |"step()"| Observations["Observations, Rewards, Dones"]
        Observations --> Storage
        
        Storage --> Returns["compute_returns()"]
        Returns --> Agent
        Agent --> |"update()"| ActorCritic
        
        GAIL --> |"Optional reward modification"| Storage
    end
```

Sources: [main.py:23-104](), [main.py:105-162]()

## Experience Collection

The experience collection process is a critical part of the training system, where the agent interacts with the environment and gathers data for learning.

### RolloutStorage System

The `RolloutStorage` class is the central data structure that manages experience collection. It stores:

- Observations
- Actions and action log probabilities
- Recurrent hidden states (if using recurrent policies)
- Value predictions
- Rewards
- Masks (for episode termination)
- Returns (computed advantages)

```mermaid
classDiagram
    class RolloutStorage {
        +obs
        +recurrent_hidden_states
        +rewards
        +value_preds
        +returns
        +action_log_probs
        +actions
        +masks
        +bad_masks
        +step
        +num_steps
        +insert()
        +after_update()
        +compute_returns()
        +feed_forward_generator()
        +recurrent_generator()
    }
```

Sources: [a2c_ppo_acktr/storage.py:9-33]()

### Experience Collection Process

The experience collection process follows these steps during each training iteration:

1. Sample actions from the current policy
2. Execute actions in the environment
3. Store transitions (state, action, reward, next state) in the RolloutStorage
4. Track episode rewards for logging

The code structure for experience collection is as follows:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Actor as "actor_critic"
    participant Env as "envs"
    participant Storage as "rollouts"
    
    loop for step in range(num_steps)
        Main->>Actor: act(obs, hidden_states, masks)
        Actor-->>Main: value, action, action_log_prob, hidden_states
        Main->>Env: step(action)
        Env-->>Main: obs, reward, done, infos
        Main->>Storage: insert(obs, hidden_states, action, action_log_prob, value, reward, masks, bad_masks)
    end
    
    Main->>Actor: get_value(final_obs)
    Actor-->>Main: next_value
    Main->>Storage: compute_returns(next_value, use_gae, gamma, gae_lambda, use_proper_time_limits)
```

Sources: [main.py:113-134](), [main.py:136-158]()

## Return Computation

The `compute_returns` method in `RolloutStorage` calculates returns and advantages from collected experiences. This is a critical step before policy updates.

Two methods are supported:
1. **Generalized Advantage Estimation (GAE)**: Provides a trade-off between bias and variance in advantage estimation
2. **Simple discounted returns**: Traditional approach using discounted rewards

The system also handles proper time limits by distinguishing between true terminal states and artificial terminations due to episode time limits.

```mermaid
flowchart TD
    Start["compute_returns()"] --> GAE{"use_gae?"}
    
    GAE -->|"Yes"| GAECalc["Calculate GAE"]
    GAE -->|"No"| SimpleCalc["Calculate Simple Returns"]
    
    GAECalc --> TimeLimits{"use_proper_time_limits?"}
    SimpleCalc --> TimeLimits
    
    TimeLimits -->|"Yes"| AdjustReturns["Adjust returns for artificial terminations"]
    TimeLimits -->|"No"| StandardReturns["Standard return calculation"]
```

Sources: [a2c_ppo_acktr/storage.py:66-105]()

## Policy Update Process

After collecting experiences and computing returns, the training system updates the policy network. The update process varies slightly depending on the algorithm (A2C, PPO, or ACKTR).

### Batch Generation

The `RolloutStorage` provides two methods for generating training batches:
- `feed_forward_generator`: For standard feed-forward networks
- `recurrent_generator`: For recurrent policies

These methods prepare mini-batches of experiences for efficient training, handling different network architectures appropriately.

| Generator | Purpose | When Used |
|-----------|---------|-----------|
| `feed_forward_generator` | Creates randomized mini-batches by flattening and shuffling experiences | Used with standard feed-forward policies |
| `recurrent_generator` | Creates mini-batches that preserve sequential information | Used with recurrent policies (LSTM, GRU) |

Sources: [a2c_ppo_acktr/storage.py:107-202]()

### Update Flow

The policy update process follows these steps:

1. Generate batches of experiences from the RolloutStorage
2. Feed the batches to the respective algorithm's update method
3. Optimize the policy and value networks
4. Reset the RolloutStorage for the next iteration

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Storage as "rollouts"
    participant Agent as "agent (A2C/PPO/ACKTR)"
    participant Policy as "actor_critic"
    
    Main->>Storage: compute_returns()
    Main->>Agent: update(rollouts)
    
    activate Agent
    Agent->>Storage: feed_forward_generator()/recurrent_generator()
    loop for each mini-batch
        Storage-->>Agent: batch data
        Agent->>Policy: evaluate_actions()
        Policy-->>Agent: action_log_probs, values, entropy
        Agent->>Agent: compute losses and update parameters
    end
    deactivate Agent
    
    Agent-->>Main: value_loss, action_loss, dist_entropy
    Main->>Storage: after_update()
```

Sources: [main.py:160-162]()

## GAIL Integration (Optional)

When GAIL (Generative Adversarial Imitation Learning) is enabled, the training system incorporates additional components for imitation learning:

1. Expert dataset loading from demonstrations
2. Discriminator network to distinguish agent behavior from expert behavior
3. Reward modification based on the discriminator's output

```mermaid
flowchart TD
    subgraph "GAIL Components"
        ExpertData["ExpertDataset: Expert Demonstrations"] --> Loader["DataLoader"]
        Loader --> Discriminator["Discriminator Network"]
        Discriminator --> RewardMod["Reward Modification"]
        RewardMod --> Rollouts["RolloutStorage.rewards"]
    end
    
    subgraph "Training Loop with GAIL"
        CollectExp["Collect Experiences"] --> UpdateDisc["Update Discriminator"]
        UpdateDisc --> ModRewards["Modify Rewards"]
        ModRewards --> ComputeReturns["Compute Returns"]
        ComputeReturns --> UpdatePolicy["Update Policy"]
        UpdatePolicy --> CollectExp
    end
```

Sources: [main.py:74-90](), [main.py:141-155]()

## Logging and Evaluation

The training system includes facilities for tracking progress and evaluating performance:

1. Regular logging of training statistics (rewards, update count, FPS)
2. Periodic policy evaluation in separate environments
3. Model saving at specified intervals

These components help monitor training progress and maintain the best models.

Sources: [main.py:165-194]()

## Complete Training Flow

The overall training flow combines all the components described above into a cohesive system:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Env as "Environments"
    participant Policy as "actor_critic"
    participant Storage as "rollouts"
    participant Agent as "RL Algorithm"
    participant GAIL as "GAIL (Optional)"
    participant Eval as "Evaluation"
    
    Main->>Env: make_vec_envs()
    Main->>Policy: initialize
    Main->>Storage: initialize
    Main->>Agent: initialize
    
    opt GAIL enabled
        Main->>GAIL: initialize
    end
    
    loop for j in range(num_updates)
        opt linear_lr_decay
            Main->>Agent: update_linear_schedule()
        end
        
        loop for step in range(num_steps)
            Main->>Policy: act()
            Policy-->>Main: actions
            Main->>Env: step(actions)
            Env-->>Main: obs, rewards, dones, infos
            Main->>Storage: insert(data)
        end
        
        Main->>Policy: get_value(final_obs)
        Policy-->>Main: next_value
        
        opt GAIL enabled
            Main->>GAIL: update(expert_data, rollouts)
            Main->>GAIL: predict_reward(rollouts)
            GAIL-->>Storage: modified rewards
        end
        
        Main->>Storage: compute_returns(next_value)
        Main->>Agent: update(rollouts)
        Agent-->>Policy: parameter updates
        Main->>Storage: after_update()
        
        opt save_interval
            Main->>Main: save model
        end
        
        opt log_interval
            Main->>Main: log progress
        end
        
        opt eval_interval
            Main->>Eval: evaluate()
            Eval-->>Main: evaluation results
        end
    end
```

Sources: [main.py:105-194]()

## Key Configuration Parameters

The training system behavior can be customized through various parameters:

| Parameter | Description | Impact on Training |
|-----------|-------------|-------------------|
| `num_steps` | Number of steps to run per update | Controls the trade-off between learning frequency and data efficiency |
| `num_processes` | Number of parallel environments | Affects experience collection speed and diversity |
| `gamma` | Discount factor | Controls the importance of future rewards |
| `use_gae` | Whether to use Generalized Advantage Estimation | Affects the bias-variance trade-off in advantage estimation |
| `gae_lambda` | GAE parameter | Controls the bias-variance trade-off when using GAE |
| `use_proper_time_limits` | Handle environment time limits properly | Prevents treating time limit terminations as true episode endings |
| `use_linear_lr_decay` | Decay learning rate linearly | Helps stabilize learning in later stages |
| `algo` | Algorithm to use (a2c, ppo, acktr) | Determines the policy update mechanism |
| `gail` | Whether to use GAIL | Enables imitation learning mode |

Sources: [main.py:24](), [main.py:103-111]()

---

# Page: Main Training Loop

# Main Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)

</details>



This page documents the main training loop in the PyTorch A2C/PPO/ACKTR/GAIL implementation. The training loop is responsible for coordinating the collection of experience, computing returns, updating policies, and monitoring progress during reinforcement learning training.

For information about specific RL algorithms, see [Reinforcement Learning Algorithms](#5), and for details about experience collection, see [Experience Collection](#2.2).

## Overview

The main training loop is implemented in [`main.py`](). It serves as the central orchestration point that coordinates:

1. Environment interactions
2. Experience collection
3. Policy updates
4. Evaluation and logging

```mermaid
flowchart TD
    subgraph "Main Training Loop"
        A["Setup Environment, Policy & Agent"]
        B["Initialize RolloutStorage"]
        C["Loop over Updates"]
        D["Collect n-step Experience"]
        E["Compute Returns"]
        F["Update Policy"]
        G["Monitor & Log"]
        H["Evaluate & Save Model"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        G --> H
        H -->|Next update| C
    end
```

Sources: [main.py:23-198]()

## Training Loop Structure

The main training loop follows this high-level structure:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Environment as "Environment"
    participant Policy as "Policy Network"
    participant Storage as "RolloutStorage"
    participant Agent as "Agent (A2C/PPO/ACKTR)"
    participant GAIL as "GAIL (Optional)"
    
    Main->>Environment: Initialize environments
    Main->>Policy: Initialize actor-critic
    Main->>Storage: Initialize rollout storage
    loop For num_updates iterations
        loop For num_steps
            Main->>Policy: Get actions
            Policy-->>Main: value, action, log_prob, hidden_state
            Main->>Environment: Step(action)
            Environment-->>Main: obs, reward, done, info
            Main->>Storage: Insert experience
        end
        Main->>Policy: Get final state value
        opt If GAIL enabled
            Main->>GAIL: Update discriminator
            Main->>GAIL: Replace rewards
        end
        Main->>Storage: Compute returns
        Main->>Agent: Update policy
        Main->>Storage: Reset after update
        opt If save interval
            Main->>Main: Save model
        end
        opt If log interval
            Main->>Main: Log statistics
        end
        opt If eval interval
            Main->>Main: Evaluate policy
        end
    end
```

Sources: [main.py:102-195]()

## Initialization Phase

Before the main loop begins, the code:

1. Parses command-line arguments
2. Sets up random seeds for reproducibility
3. Configures CUDA settings
4. Creates vectorized environments
5. Initializes the actor-critic policy network
6. Selects and initializes the RL algorithm (A2C, PPO, or ACKTR)
7. Sets up GAIL components if enabled

```mermaid
flowchart TD
    A["Parse arguments"] --> B["Set random seeds"]
    B --> C["Configure CUDA"]
    C --> D["Set up logging directories"]
    D --> E["Create vectorized environments"]
    E --> F["Initialize actor-critic policy"]
    F --> G["Initialize RL algorithm agent"]
    G --> H["Setup GAIL (if enabled)"]
    H --> I["Initialize RolloutStorage"]
    I --> J["Begin training loop"]
```

Sources: [main.py:23-98]()

## Experience Collection

For each update iteration, the training loop collects experiences by:

1. Executing the current policy in the environment
2. Storing transitions (observations, actions, rewards, etc.) in the rollout storage
3. Tracking episode rewards for monitoring

The code collects experience for `num_steps` steps across `num_processes` parallel environments:

```python
for step in range(args.num_steps):
    # Sample actions from the policy
    with torch.no_grad():
        value, action, action_log_prob, recurrent_hidden_states = actor_critic.act(...)
    
    # Execute actions in the environment
    obs, reward, done, infos = envs.step(action)
    
    # Track episode rewards
    for info in infos:
        if 'episode' in info.keys():
            episode_rewards.append(info['episode']['r'])
    
    # Handle done states and bad transitions
    masks = torch.FloatTensor([[0.0] if done_ else [1.0] for done_ in done])
    bad_masks = torch.FloatTensor([[0.0] if 'bad_transition' in info.keys() else [1.0] for info in infos])
    
    # Store experience
    rollouts.insert(obs, recurrent_hidden_states, action, action_log_prob, value, reward, masks, bad_masks)
```

Sources: [main.py:113-134]()

## Return Computation

After collecting experience, the training loop:

1. Uses the value function to estimate the value of the final state
2. Calculates returns from rewards (optionally using GAE)
3. If GAIL is enabled, replaces environment rewards with discriminator rewards

The return computation is a critical step as it determines the target values for policy updates:

```python
# Get the value of the final state for bootstrapping
with torch.no_grad():
    next_value = actor_critic.get_value(
        rollouts.obs[-1], rollouts.recurrent_hidden_states[-1],
        rollouts.masks[-1]).detach()

# For GAIL, replace environment rewards with discriminator rewards
if args.gail:
    # Update discriminator using expert data and collected experience
    # Replace rewards in rollouts with discriminator rewards
    
# Compute returns (with GAE if specified)
rollouts.compute_returns(next_value, args.use_gae, args.gamma,
                         args.gae_lambda, args.use_proper_time_limits)
```

Sources: [main.py:136-158]()

## Policy Update

Once returns are computed, the training loop updates the policy using the collected experience:

```python
# Update policy and value function
value_loss, action_loss, dist_entropy = agent.update(rollouts)

# Reset rollout storage for next update
rollouts.after_update()
```

The specific update method depends on the chosen algorithm (A2C, PPO, or ACKTR). The `update()` method returns diagnostics about the policy update, including value loss, action loss, and entropy.

Sources: [main.py:160-162]()

## Monitoring, Logging, and Evaluation

The training loop includes several monitoring and logging components:

1. **Model Saving**: Periodically saves the model and observation normalization parameters
2. **Progress Logging**: Prints training statistics including rewards and update speed
3. **Evaluation**: Optionally evaluates the current policy on a separate set of environments

```python
# Save model periodically
if (j % args.save_interval == 0 or j == num_updates - 1) and args.save_dir != "":
    # Save model code...

# Log training progress
if j % args.log_interval == 0 and len(episode_rewards) > 1:
    # Logging code...

# Evaluate policy
if (args.eval_interval is not None and len(episode_rewards) > 1 and j % args.eval_interval == 0):
    # Evaluation code...
```

Sources: [main.py:165-194]()

## Training Loop Parameters

The main training loop is configured through several key parameters:

| Parameter | Description |
|-----------|-------------|
| `num_env_steps` | Total number of environment steps to train for |
| `num_processes` | Number of parallel environments |
| `num_steps` | Number of steps to collect per update |
| `gamma` | Discount factor for returns |
| `use_gae` | Whether to use Generalized Advantage Estimation |
| `gae_lambda` | Lambda parameter for GAE |
| `log_interval` | How often to log training progress |
| `save_interval` | How often to save the model |
| `eval_interval` | How often to evaluate the policy |

Sources: [main.py:23-25](), [a2c_ppo_acktr/arguments.py]()

## Learning Rate Schedule

The training loop optionally implements a linear learning rate decay schedule:

```python
if args.use_linear_lr_decay:
    # decrease learning rate linearly
    utils.update_linear_schedule(
        agent.optimizer, j, num_updates,
        agent.optimizer.lr if args.algo == "acktr" else args.lr)
```

Sources: [main.py:107-111]()

## GAIL Integration

When GAIL is enabled, the training loop includes additional steps:

1. Update the GAIL discriminator using expert data and collected experience
2. Replace environment rewards with discriminator rewards

```python
if args.gail:
    # GAIL warm-up phase (more frequent updates at the beginning)
    if j >= 10:
        envs.venv.eval()
    
    gail_epoch = args.gail_epoch
    if j < 10:
        gail_epoch = 100  # Warm up
    
    # Update discriminator
    for _ in range(gail_epoch):
        discr.update(gail_train_loader, rollouts,
                    utils.get_vec_normalize(envs)._obfilt)
    
    # Replace rewards
    for step in range(args.num_steps):
        rollouts.rewards[step] = discr.predict_reward(
            rollouts.obs[step], rollouts.actions[step], args.gamma,
            rollouts.masks[step])
```

Sources: [main.py:141-155]()

## Complete Training Flow

The complete training flow combines all elements into a cohesive system:

```mermaid
flowchart TD
    Start["Start Training"]
    Setup["Setup Environment, Policy & Agent"]
    InitStore["Initialize RolloutStorage"]
    CalcUpdates["Calculate total number of updates"]
    
    LoopUpdates["For each update"]
    UpdateLR["Update learning rate (if enabled)"]
    
    LoopSteps["For each step"]
    GetAction["Get actions from policy"]
    StepEnv["Step environments"]
    StoreExp["Store experience"]
    
    GetValue["Get final state value"]
    GAIL["Update GAIL & replace rewards (if enabled)"]
    CompReturns["Compute returns"]
    UpdatePolicy["Update policy"]
    ResetStore["Reset rollout storage"]
    
    SaveModel["Save model (if interval)"]
    LogStats["Log statistics (if interval)"]
    EvalPolicy["Evaluate policy (if interval)"]
    
    End["End Training"]
    
    Start --> Setup
    Setup --> InitStore
    InitStore --> CalcUpdates
    CalcUpdates --> LoopUpdates
    
    LoopUpdates --> UpdateLR
    UpdateLR --> LoopSteps
    
    LoopSteps --> GetAction
    GetAction --> StepEnv
    StepEnv --> StoreExp
    StoreExp -->|Next step| LoopSteps
    
    StoreExp -->|After all steps| GetValue
    GetValue --> GAIL
    GAIL --> CompReturns
    CompReturns --> UpdatePolicy
    UpdatePolicy --> ResetStore
    
    ResetStore --> SaveModel
    SaveModel --> LogStats
    LogStats --> EvalPolicy
    
    EvalPolicy -->|Next update| LoopUpdates
    EvalPolicy --> End
```

Sources: [main.py:23-198]()

## Key Implementation Details

1. **Vectorized Environments**: The training loop uses vectorized environments to collect experience in parallel, improving training efficiency.

2. **Recurrent Policies**: The code supports recurrent policies by tracking and passing recurrent hidden states.

3. **Masks and Bad Masks**: Masks track episode termination for proper value bootstrapping, while bad masks identify invalid transitions to exclude from learning.

4. **Learning Rate Decay**: A linear learning rate decay schedule can be applied to improve training stability.

5. **Evaluation**: A separate evaluation process can be used to monitor policy performance during training.

Sources: [main.py:102-195]()

---

# Page: Experience Collection

# Experience Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/storage.py](a2c_ppo_acktr/storage.py)
- [main.py](main.py)

</details>



This document explains the experience collection system in the PyTorch A2C/PPO/ACKTR/GAIL codebase. Experience collection is a critical component of reinforcement learning algorithms, responsible for gathering and organizing agent-environment interaction data to be used by the learning algorithms. This page covers how experiences are collected during training, stored in memory, and prepared for algorithm updates.

For information about the main training loop that uses these experiences, see [Main Training Loop](#2.1).

## 1. Experience Collection in Reinforcement Learning

In reinforcement learning, an agent interacts with the environment by taking actions and observing the resulting states and rewards. These interactions generate "experiences" that are used to improve the agent's policy. In this codebase, experiences are systematically collected, stored, and processed to train the various RL algorithms.

```mermaid
graph TD
    subgraph "Experience Collection Process"
        A["Policy Network"] -->|"Produces actions"| B["Environment"]
        B -->|"Returns observations,\nrewards, done signals"| C["RolloutStorage"]
        C -->|"Provides experiences\nfor learning"| D["RL Algorithm"]
        D -->|"Updates"| A
    end
```

Sources: [main.py:113-134]()

## 2. RolloutStorage Class

The core component for experience collection is the `RolloutStorage` class, which serves as a buffer that stores and manages all experiences gathered during training.

### 2.1 Purpose and Structure

`RolloutStorage` is designed to:
1. Store trajectories (sequences of states, actions, rewards, etc.)
2. Compute returns and advantages
3. Generate mini-batches for training updates
4. Handle both feed-forward and recurrent policies

```mermaid
classDiagram
    class RolloutStorage {
        +obs: Tensor
        +recurrent_hidden_states: Tensor
        +rewards: Tensor
        +value_preds: Tensor
        +returns: Tensor
        +action_log_probs: Tensor
        +actions: Tensor
        +masks: Tensor
        +bad_masks: Tensor
        +num_steps: int
        +step: int
        +to(device)
        +insert(obs, recurrent_hidden_states, actions, ...)
        +after_update()
        +compute_returns(next_value, use_gae, gamma, gae_lambda, ...)
        +feed_forward_generator(advantages, num_mini_batch, ...)
        +recurrent_generator(advantages, num_mini_batch)
    }
```

Sources: [a2c_ppo_acktr/storage.py:9-11]()

### 2.2 Initialization and Memory Structure

When initialized, `RolloutStorage` creates tensors for storing various components of the experience:

```python
def __init__(self, num_steps, num_processes, obs_shape, action_space, recurrent_hidden_state_size):
    self.obs = torch.zeros(num_steps + 1, num_processes, *obs_shape)
    self.recurrent_hidden_states = torch.zeros(num_steps + 1, num_processes, recurrent_hidden_state_size)
    self.rewards = torch.zeros(num_steps, num_processes, 1)
    self.value_preds = torch.zeros(num_steps + 1, num_processes, 1)
    self.returns = torch.zeros(num_steps + 1, num_processes, 1)
    self.action_log_probs = torch.zeros(num_steps, num_processes, 1)
    # ... and more
```

The storage uses a 3D tensor structure:
- First dimension: Time steps (length = `num_steps` + 1)
- Second dimension: Parallel environments (length = `num_processes`)
- Third dimension: Actual data (varies depending on the type of data)

This structure allows the system to collect experiences from multiple parallel environments simultaneously, which improves training efficiency.

Sources: [a2c_ppo_acktr/storage.py:10-33]()

## 3. Experience Collection Process

The experience collection process occurs within the main training loop and follows these steps:

```mermaid
sequenceDiagram
    participant A as "main.py"
    participant B as "Policy Network"
    participant C as "Environment"
    participant D as "RolloutStorage"
    
    Note over A,D: For each step in num_steps
    A->>B: Request action (actor_critic.act)
    B-->>A: Return value, action, log_prob, hidden_state
    A->>C: Take action in environment (envs.step)
    C-->>A: Return observation, reward, done, info
    A->>D: Insert experience (rollouts.insert)
    Note over A,D: After collecting num_steps experiences
    A->>B: Get final value estimate
    A->>D: Compute returns with GAE
    A->>A: Update policy using collected experiences
    A->>D: Reset storage (rollouts.after_update)
```

### 3.1 Action Sampling and Environment Interaction

For each step in the collection process:
1. The policy network samples actions based on the current observation
2. These actions are executed in the environment
3. New observations, rewards, and termination signals are received

```python
# Sample actions
with torch.no_grad():
    value, action, action_log_prob, recurrent_hidden_states = actor_critic.act(
        rollouts.obs[step], rollouts.recurrent_hidden_states[step],
        rollouts.masks[step])

# Interact with environment
obs, reward, done, infos = envs.step(action)
```

Sources: [main.py:113-122]()

### 3.2 Inserting Experiences into Storage

After each interaction, the experiences are inserted into the `RolloutStorage`:

```python
# Create masks for episode boundaries
masks = torch.FloatTensor([[0.0] if done_ else [1.0] for done_ in done])
bad_masks = torch.FloatTensor([[0.0] if 'bad_transition' in info.keys() else [1.0]
                for info in infos])

# Insert new experience
rollouts.insert(obs, recurrent_hidden_states, action, action_log_prob, 
                value, reward, masks, bad_masks)
```

The `insert` method stores all components at the current step and increments the step counter:

```python
def insert(self, obs, recurrent_hidden_states, actions, action_log_probs,
          value_preds, rewards, masks, bad_masks):
    self.obs[self.step + 1].copy_(obs)
    self.recurrent_hidden_states[self.step + 1].copy_(recurrent_hidden_states)
    self.actions[self.step].copy_(actions)
    self.action_log_probs[self.step].copy_(action_log_probs)
    self.value_preds[self.step].copy_(value_preds)
    self.rewards[self.step].copy_(rewards)
    self.masks[self.step + 1].copy_(masks)
    self.bad_masks[self.step + 1].copy_(bad_masks)

    self.step = (self.step + 1) % self.num_steps
```

Sources: [main.py:127-134](), [a2c_ppo_acktr/storage.py:46-58]()

## 4. Processing Collected Experiences

### 4.1 Computing Returns

After collecting a fixed number of experiences, the system computes returns (discounted sum of future rewards) which are used to update the policy.

The `compute_returns` method supports two approaches:
1. Standard discounted returns
2. Generalized Advantage Estimation (GAE)

```mermaid
flowchart TD
    A["Get next_value from Policy"] --> B{"use_gae?"}
    B -->|"Yes"| C["Compute GAE"]
    B -->|"No"| D["Compute standard returns"]
    C --> E["Use returns for policy update"]
    D --> E
    
    subgraph "GAE Computation"
        C1["Initialize gae = 0"]
        C2["For each step in reverse order"]
        C3["Compute temporal difference error"]
        C4["Update gae with discounted TD error"]
        C5["Store return = gae + value_pred"]
        
        C1 --> C2 --> C3 --> C4 --> C5
    end
    
    subgraph "Standard Returns Computation"
        D1["Initialize returns[-1] = next_value"]
        D2["For each step in reverse order"]
        D3["return = reward + gamma * next_return * mask"]
        
        D1 --> D2 --> D3
    end
```

The computation handles episode terminations via masks and also has special handling for episodes that terminate due to time limits (controlled by `use_proper_time_limits`).

Sources: [a2c_ppo_acktr/storage.py:66-105](), [main.py:157-158]()

### 4.2 Reset After Update

After policy updates, the storage is reset using the `after_update` method, which copies the last entry to the first position to maintain continuity between updates:

```python
def after_update(self):
    self.obs[0].copy_(self.obs[-1])
    self.recurrent_hidden_states[0].copy_(self.recurrent_hidden_states[-1])
    self.masks[0].copy_(self.masks[-1])
    self.bad_masks[0].copy_(self.bad_masks[-1])
```

This ensures that training continues from the last observed state.

Sources: [a2c_ppo_acktr/storage.py:60-64](), [main.py:162]()

## 5. Generating Training Batches

The `RolloutStorage` provides two methods for generating batches for training the RL algorithms:

1. `feed_forward_generator` - For feed-forward policies
2. `recurrent_generator` - For recurrent policies

### 5.1 Feed-Forward Generator

The feed-forward generator flattens the collected experiences and randomly samples mini-batches for training:

```mermaid
graph TD
    A["Calculate batch_size = num_processes * num_steps"] --> B["Create random sampler"]
    B --> C["For each batch of indices"]
    C --> D["Extract corresponding observations, actions, values, etc."]
    D --> E["Yield batch for training"]
```

This generator uses `BatchSampler` and `SubsetRandomSampler` from PyTorch to randomly sample experiences, which helps reduce correlation between training examples.

Sources: [a2c_ppo_acktr/storage.py:107-143]()

### 5.2 Recurrent Generator

The recurrent generator is more complex as it needs to maintain the sequential nature of the data for recurrent policies:

```mermaid
graph TD
    A["Randomly permute environment indices"] --> B["Split into mini-batches"]
    B --> C["For each mini-batch"]
    C --> D["Extract sequences for each environment in the mini-batch"]
    D --> E["Stack and reshape tensors"]
    E --> F["Yield batch for training"]
```

The key difference is that the recurrent generator preserves the time dimension when organizing batches, which is essential for recurrent policy training.

Sources: [a2c_ppo_acktr/storage.py:145-202]()

## 6. Integration with Reinforcement Learning Algorithms

The collected and processed experiences are directly used by the reinforcement learning algorithms to update the policy network:

```python
# Compute returns
rollouts.compute_returns(next_value, args.use_gae, args.gamma, args.gae_lambda, args.use_proper_time_limits)

# Update the policy using the collected experiences
value_loss, action_loss, dist_entropy = agent.update(rollouts)

# Reset the storage for the next collection cycle
rollouts.after_update()
```

This integration is a critical part of the reinforcement learning loop, where experiences drive the improvement of the policy.

Sources: [main.py:157-162]()

## Summary

The experience collection system in this codebase efficiently gathers, stores, and processes agent-environment interactions. The `RolloutStorage` class serves as the central component that manages these experiences and prepares them for policy updates. By supporting multiple parallel environments, proper handling of episode terminations, and flexible return computation methods, the system provides a robust foundation for implementing various reinforcement learning algorithms.

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/envs.py](a2c_ppo_acktr/envs.py)
- [evaluation.py](evaluation.py)

</details>



The Environment System in the pytorch-a2c-ppo-acktr-gail repository provides a standardized interface for reinforcement learning algorithms to interact with various simulation environments. It handles environment creation, preprocessing, vectorization, observation normalization, and frame stacking to ensure that different environments can be used consistently with the implemented algorithms.

For information about how this system integrates with the training loop, see [Training System](#2).

## Environment Creation Process

The environment creation is managed through two primary functions:

1. `make_env`: Creates a single environment with appropriate wrappers
2. `make_vec_envs`: Creates multiple environments and combines them into a vectorized environment

```mermaid
graph TD
    subgraph "Environment Creation Process"
        make_vec_envs["make_vec_envs()"] -->|"Creates multiple"| make_env["make_env()"]
        make_env -->|"Returns"| thunk["_thunk() closure"]
        thunk -->|"Creates based on ID"| EnvType{"env_id type?"}
        EnvType -->|"dm.*"| DMC["dmc2gym.make()"]
        EnvType -->|"other"| GYM["gym.make()"]
        
        DMC & GYM -->|"Apply wrappers"| Wrappers["Environment Wrappers"]
        
        make_vec_envs -->|"Vectorizes using"| VecType{"num_processes > 1?"}
        VecType -->|"Yes"| SubprocVecEnv["SubprocVecEnv"]
        VecType -->|"No"| DummyVecEnv["DummyVecEnv"]
        
        SubprocVecEnv & DummyVecEnv -->|"May apply"| VecNormalize["VecNormalize"]
        VecNormalize -->|"Always applies"| VecPyTorch["VecPyTorch"]
        VecPyTorch -->|"May apply"| VecPyTorchFrameStack["VecPyTorchFrameStack"]
    end
```

Sources: [a2c_ppo_acktr/envs.py:35-80](), [a2c_ppo_acktr/envs.py:83-114]()

## Supported Environment Types

The system supports multiple environment types:

| Environment Type | Creation Method | Additional Support |
|------------------|-----------------|-------------------|
| OpenAI Gym | `gym.make()` | General environments |
| Atari Games | `gym.make()` | Special preprocessing wrappers |
| DeepMind Control Suite | `dmc2gym.make()` | Domain/task specification |
| Roboschool | `gym.make()` | Imported if available |
| PyBullet | `gym.make()` | Imported if available |

Sources: [a2c_ppo_acktr/envs.py:19-32](), [a2c_ppo_acktr/envs.py:37-42]()

## Environment Wrappers

Environment wrappers modify the behavior of environments or preprocess observations. The system uses various types of wrappers:

```mermaid
graph TD
    subgraph "Environment Wrapper Hierarchy"
        BaseWrappers["Base Gym Wrappers"] -->|"Single Env Wrappers"| TimeLimitMask["TimeLimitMask"]
        BaseWrappers -->|"Single Env Wrappers"| TransposeObs["TransposeObs"]
        BaseWrappers -->|"Single Env Wrappers"| TransposeImage["TransposeImage"]
        
        AtariWrappers["Atari-Specific Wrappers"] --> NoopResetEnv["NoopResetEnv"]
        AtariWrappers --> MaxAndSkipEnv["MaxAndSkipEnv"]
        AtariWrappers --> EpisodicLifeEnv["EpisodicLifeEnv"]
        AtariWrappers --> FireResetEnv["FireResetEnv"]
        AtariWrappers --> WarpFrame["WarpFrame"]
        AtariWrappers --> ClipRewardEnv["ClipRewardEnv"]
        
        VecWrappers["Vectorized Env Wrappers"] --> VecNormalize["VecNormalize"]
        VecWrappers --> VecPyTorch["VecPyTorch"]
        VecWrappers --> VecPyTorchFrameStack["VecPyTorchFrameStack"]
    end
```

Sources: [a2c_ppo_acktr/envs.py:118-127](), [a2c_ppo_acktr/envs.py:138-164](), [a2c_ppo_acktr/envs.py:167-190](), [a2c_ppo_acktr/envs.py:193-213](), [a2c_ppo_acktr/envs.py:218-259]()

### Basic Wrappers

- **TimeLimitMask**: Marks transitions that occur due to time limits in the environment
  - Important for correct value estimation since time-limited terminations aren't true episode ends

- **TransposeImage**: Transposes image observations to the format expected by PyTorch (BCHW)
  - Converts from environment's (H,W,C) format to PyTorch's (C,H,W) format

Sources: [a2c_ppo_acktr/envs.py:118-127](), [a2c_ppo_acktr/envs.py:146-164]()

### Atari-Specific Wrappers

For Atari environments, specialized preprocessing is applied:

| Wrapper | Purpose |
|---------|---------|
| NoopResetEnv | Performs random number of no-op actions at episode start |
| MaxAndSkipEnv | Skips frames (usually 4) to reduce computation |
| EpisodicLifeEnv | Treats loss of life as end of episode |
| FireResetEnv | Presses FIRE button to start games that require it |
| WarpFrame | Resizes frames to 84x84 and converts to grayscale |
| ClipRewardEnv | Clips rewards to {-1, 0, 1} |

Sources: [a2c_ppo_acktr/envs.py:44-66]()

### Vectorized Environment Wrappers

Vectorized environments allow running multiple environment instances in parallel:

- **VecPyTorch**: Converts observations to PyTorch tensors and handles action conversion
  - Translates between NumPy arrays and PyTorch tensors
  - Ensures proper device placement (CPU/GPU)

- **VecNormalize**: Normalizes observations and optionally rewards
  - Tracks running mean and standard deviation
  - Can be toggled between training and evaluation modes
  - Essential for stable training on environments with varying scales

- **VecPyTorchFrameStack**: Stacks multiple frames together for temporal information
  - Important for partially observable environments
  - Default of 4 frames for image observations

Sources: [a2c_ppo_acktr/envs.py:167-190](), [a2c_ppo_acktr/envs.py:193-213](), [a2c_ppo_acktr/envs.py:218-259]()

## Environment Interaction Flow

The Environment System interacts with other components in the reinforcement learning framework as follows:

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant envs as "Vectorized Environment"
    participant policy as "Policy Network"
    participant storage as "RolloutStorage"
    
    main->>envs: "reset()"
    envs-->>main: "initial observations"
    
    loop For each step in rollout
        main->>policy: "act(observations, hidden_states, masks)"
        policy-->>main: "actions, values, action_log_probs, hidden_states"
        main->>envs: "step(actions)"
        envs-->>main: "next_obs, rewards, dones, infos"
        main->>storage: "insert(obs, hidden_states, actions, values, rewards, masks)"
    end
    
    main->>policy: "get_value(final_obs)"
    policy-->>main: "final_value"
    main->>storage: "compute_returns(final_value, gamma, gae_lambda)"
```

Sources: [a2c_ppo_acktr/envs.py:83-114](), [evaluation.py:8-48]()

## Usage in Evaluation

The Environment System is also used during evaluation through the `evaluate` function:

1. Create evaluation environments using `make_vec_envs` with a different seed
2. If observation normalization is used, the statistics are shared from the training environments
3. Evaluation runs until a sufficient number of episodes are completed
4. Mean reward is calculated across completed episodes

Sources: [evaluation.py:8-48]()

## Key Implementation Details

### make_env Function

The `make_env` function creates a thunk (closure) that sets up an environment with appropriate wrappers:

1. Creates base environment based on ID
2. Applies specialized Atari preprocessing if needed
3. Sets the random seed
4. Adds `TimeLimitMask` if the environment has a time limit
5. Adds monitoring wrapper if logging is enabled
6. Applies additional Atari preprocessing if needed
7. Transposes image observations for PyTorch compatibility

Sources: [a2c_ppo_acktr/envs.py:35-80]()

### make_vec_envs Function

The `make_vec_envs` function creates multiple environments and combines them:

1. Creates multiple environment thunks using `make_env`
2. Combines them using `SubprocVecEnv` (parallel) or `DummyVecEnv` (sequential)
3. Applies `VecNormalize` for 1D observation spaces
4. Wraps with `VecPyTorch` to convert to PyTorch tensors
5. Applies `VecPyTorchFrameStack` if needed

Sources: [a2c_ppo_acktr/envs.py:83-114]()

### VecPyTorch

The `VecPyTorch` wrapper handles the conversion between NumPy arrays and PyTorch tensors:

- Converts observations from NumPy to PyTorch tensors
- Converts actions from PyTorch to NumPy for the environment
- Ensures tensors are on the correct device (CPU/GPU)

Sources: [a2c_ppo_acktr/envs.py:167-190]()

### VecNormalize

The `VecNormalize` wrapper normalizes observations and optionally rewards:

- Extends `VecNormalize_` from stable-baselines3
- Adds `train()` and `eval()` methods to control statistic updates
- Normalizes observations using running mean and variance

Sources: [a2c_ppo_acktr/envs.py:193-213]()

### VecPyTorchFrameStack

The `VecPyTorchFrameStack` wrapper stacks multiple frames along the first dimension:

- Maintains a tensor of stacked observations
- Updates the stack with each new observation
- Resets the stack when an episode ends
- Ensures proper device placement (CPU/GPU)

Sources: [a2c_ppo_acktr/envs.py:218-259]()

---

# Page: Environment Creation

# Environment Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/envs.py](a2c_ppo_acktr/envs.py)
- [evaluation.py](evaluation.py)

</details>



## Purpose and Scope

This document details the environment creation system in the PyTorch A2C/PPO/ACKTR/GAIL framework. The environment system is responsible for creating, configuring, and wrapping reinforcement learning environments from various sources (OpenAI Gym, Atari, DeepMind Control Suite, PyBullet) to make them compatible with the deep reinforcement learning algorithms implemented in this codebase.

For information about environment wrappers and preprocessing, see [Environment Wrappers](#3.2).

## Environment Creation Architecture

The environment creation system is built around two core functions:
1. `make_env` - Creates a single environment with appropriate wrappers
2. `make_vec_envs` - Creates multiple environments and vectorizes them

The following diagram illustrates the overall architecture of the environment creation system:

```mermaid
flowchart TD
    subgraph "Environment Creation System"
        make_vec_envs["make_vec_envs()"]
        make_env["make_env()"]
        
        make_vec_envs --> |"Creates N environments"| make_env
        
        make_env --> |"Creates based on env_id"| EnvTypes["Environment Types"]
        
        EnvTypes --> Gym["Standard Gym"]
        EnvTypes --> Atari["Atari"]
        EnvTypes --> DMC["DeepMind Control"]
        EnvTypes --> PyBullet["PyBullet"]
        
        make_env --> |"Adds wrappers"| SingleWrappers["Single Env Wrappers"]
        SingleWrappers --> TimeLimitMask["TimeLimitMask"]
        SingleWrappers --> Monitor["Monitor"]
        SingleWrappers --> AtariWrappers["Atari-specific wrappers"]
        SingleWrappers --> TransposeImage["TransposeImage"]
        
        make_vec_envs --> |"Vectorizes environments"| Vectorization["Vectorization"]
        Vectorization --> SubprocVecEnv["SubprocVecEnv\n(Parallel)"]
        Vectorization --> DummyVecEnv["DummyVecEnv\n(Sequential)"]
        
        make_vec_envs --> |"Adds vectorized wrappers"| VecWrappers["Vectorized Wrappers"]
        VecWrappers --> VecNormalize["VecNormalize"]
        VecWrappers --> VecPyTorch["VecPyTorch"]
        VecWrappers --> VecPyTorchFrameStack["VecPyTorchFrameStack"]
    end
```

Sources: [a2c_ppo_acktr/envs.py:35-114]()

## Creating Single Environments

The `make_env` function creates individual environments with appropriate wrappers based on the environment type (Atari, DeepMind Control Suite, etc.). It returns a thunk function (a function that will create the environment when called), which is important for parallel environment creation.

### Function Signature and Flow

```mermaid
flowchart TD
    subgraph "make_env Function Flow"
        Start["make_env(env_id, seed, rank, log_dir, allow_early_resets)"] -->
        CreateThunk["Create _thunk() function"]
        
        CreateThunk --> CreateEnv["Create environment based on env_id"]
        CreateEnv --> DMC{"DeepMind\nControl?"}
        DMC -->|Yes| DMCCreation["Create with dmc2gym\nAdd ClipAction wrapper"]
        DMC -->|No| GymCreation["gym.make(env_id)"]
        
        DMCCreation --> CheckAtari
        GymCreation --> CheckAtari{"Is Atari?"}
        
        CheckAtari -->|Yes| AtariPreprocess["Apply Atari-specific\npreprocessing wrappers"]
        CheckAtari -->|No| SetSeed["Set environment seed"]
        AtariPreprocess --> SetSeed
        
        SetSeed --> CheckTimeLimit{"Has TimeLimit?"}
        CheckTimeLimit -->|Yes| AddTimeLimitMask["Add TimeLimitMask wrapper"]
        CheckTimeLimit -->|No| CheckLogDir
        AddTimeLimitMask --> CheckLogDir{"Log dir\nprovided?"}
        
        CheckLogDir -->|Yes| AddMonitor["Add Monitor wrapper"]
        CheckLogDir -->|No| FinalCheck
        AddMonitor --> FinalCheck
        
        FinalCheck --> IsAtari{"Is Atari?"}
        IsAtari -->|Yes| AddAtariWrappers["Add additional Atari wrappers\n(EpisodicLife, FireReset, etc.)"]
        IsAtari -->|No| Check3D{"3D obs but\nnot Atari?"}
        
        Check3D -->|Yes| Error["Raise error - CNN models\nonly work for Atari"]
        Check3D -->|No| CheckImageShape{"Is image input\n(W,H,3)?"}
        AddAtariWrappers --> CheckImageShape
        
        CheckImageShape -->|Yes| AddTranspose["Add TransposeImage wrapper\nfor PyTorch (CHW format)"]
        CheckImageShape -->|No| ReturnEnv["Return environment"]
        AddTranspose --> ReturnEnv
        Error --> End
        ReturnEnv --> End
    end
```

Sources: [a2c_ppo_acktr/envs.py:35-80]()

### Environment Type Detection and Handling

The function supports multiple environment types:

1. **DeepMind Control Suite**: Environments starting with "dm" are created using the dmc2gym package
2. **Atari**: Detected automatically and given special preprocessing
3. **Standard Gym environments**: All other environments created with `gym.make()`
4. **Additional Support**: The code also imports PyBullet and RoboSchool (though doesn't explicitly handle them differently)

Sources: [a2c_ppo_acktr/envs.py:37-42](), [a2c_ppo_acktr/envs.py:19-32]()

### Atari-Specific Preprocessing

Atari environments receive special preprocessing to improve learning:

1. **NoopResetEnv**: Performs random number of no-ops on reset (up to 30)
2. **MaxAndSkipEnv**: Skips 4 frames and returns max of last 2 frames
3. **EpisodicLifeEnv**: Treats loss of life as episode termination
4. **FireResetEnv**: Presses FIRE button on reset for games that require it
5. **WarpFrame**: Resizes frames to 84x84 and converts to grayscale
6. **ClipRewardEnv**: Clips rewards to {-1, 0, 1}

Sources: [a2c_ppo_acktr/envs.py:44-66]()

## Creating Vectorized Environments

The `make_vec_envs` function creates multiple environments that run in parallel and wraps them with vectorized wrappers. It's a key component enabling efficient training across multiple environments simultaneously.

### Function Flow

```mermaid
flowchart TD
    subgraph "make_vec_envs Function Flow"
        Start["make_vec_envs(env_name, seed, num_processes, gamma, log_dir, device, allow_early_resets, num_frame_stack)"] -->
        CreateEnvs["Create multiple environments\nusing make_env"]
        
        CreateEnvs --> CheckNumEnvs{"num_processes > 1?"}
        CheckNumEnvs -->|Yes| CreateSubproc["Create SubprocVecEnv\n(parallel execution)"]
        CheckNumEnvs -->|No| CreateDummy["Create DummyVecEnv\n(sequential execution)"]
        
        CreateSubproc --> CheckObsShape
        CreateDummy --> CheckObsShape{"1D observation?"}
        
        CheckObsShape -->|Yes| CheckGamma{"gamma provided?"}
        CheckGamma -->|Yes| AddNormalizeWithGamma["Add VecNormalize\nwith gamma parameter"]
        CheckGamma -->|No| AddNormalizeNoReward["Add VecNormalize\nwith norm_reward=False"]
        
        CheckObsShape -->|No| AddPyTorch
        AddNormalizeWithGamma --> AddPyTorch
        AddNormalizeNoReward --> AddPyTorch
        
        AddPyTorch["Add VecPyTorch wrapper\n(convert obs to PyTorch tensors)"] --> 
        CheckFrameStack{"num_frame_stack\nprovided?"}
        
        CheckFrameStack -->|Yes| AddCustomFrameStack["Add VecPyTorchFrameStack\nwith num_frame_stack"]
        CheckFrameStack -->|No| Check3D{"3D observation?"}
        
        Check3D -->|Yes| AddDefault4FrameStack["Add VecPyTorchFrameStack\nwith 4 frames"]
        Check3D -->|No| ReturnEnvs["Return vectorized environments"]
        
        AddCustomFrameStack --> ReturnEnvs
        AddDefault4FrameStack --> ReturnEnvs
    end
```

Sources: [a2c_ppo_acktr/envs.py:83-114]()

### Vectorized Environment Types

The system supports two types of vectorized environments:

1. **SubprocVecEnv**: Multiple environments running in separate processes (parallel execution)
2. **DummyVecEnv**: Multiple environments running sequentially in the same process

The choice depends on `num_processes` - if greater than 1, SubprocVecEnv is used for parallel execution.

Sources: [a2c_ppo_acktr/envs.py:96-99]()

## Vectorized Environment Wrappers

After creating the vectorized environments, additional wrappers are applied:

### VecNormalize

Normalizes observations and optionally rewards. This makes learning more stable by standardizing inputs to the neural network. It's only applied to environments with 1D observation spaces (typical for non-image inputs).

Sources: [a2c_ppo_acktr/envs.py:101-105](), [a2c_ppo_acktr/envs.py:193-213]()

### VecPyTorch

Converts observations and other data to PyTorch tensors and moves them to the specified device (CPU or GPU). This wrapper is essential for compatibility with the PyTorch-based policy networks.

Sources: [a2c_ppo_acktr/envs.py:107](), [a2c_ppo_acktr/envs.py:167-190]()

### VecPyTorchFrameStack

Stacks multiple frames together along the channel dimension, which is important for environments where the current frame doesn't provide full information (partially observable environments). For image observations (3D), 4 frames are stacked by default if no custom value is provided.

Sources: [a2c_ppo_acktr/envs.py:109-112](), [a2c_ppo_acktr/envs.py:218-259]()

## Environment Wrappers

The system includes several custom environment wrappers:

| Wrapper | Purpose |
|---------|---------|
| `TimeLimitMask` | Identifies episodes that terminated due to time limits rather than failure conditions |
| `MaskGoal` | Masks goal information after the first step (for testing recurrent policies) |
| `TransposeImage` | Transposes image observations to the format expected by PyTorch (CHW) |
| `VecPyTorch` | Converts observations to PyTorch tensors and handles device placement |
| `VecNormalize` | Extends the stable-baselines3 VecNormalize with training/evaluation modes |
| `VecPyTorchFrameStack` | Stacks observations over time to handle partial observability |

Sources: [a2c_ppo_acktr/envs.py:118-259]()

## Integration with the Training System

The environment creation system is primarily used in two contexts:

1. **Training**: Called from `main.py` to create environments for collecting experience
2. **Evaluation**: Called from `evaluation.py` to create separate environments for agent evaluation

```mermaid
sequenceDiagram
    participant Main as main.py
    participant EnvSystem as Environment System
    participant Algo as RL Algorithm
    participant Storage as RolloutStorage
    
    Main->>EnvSystem: make_vec_envs(env_name, seed, num_processes, ...)
    EnvSystem-->>Main: vectorized_environments
    
    Main->>Storage: initialize(num_steps, num_processes, obs_shape, ...)
    
    loop Training Loop
        Main->>vectorized_environments: reset() or step(actions)
        vectorized_environments-->>Main: observations, rewards, dones, infos
        Main->>Storage: insert(observations, actions, rewards, ...)
        Main->>Algo: update(rollouts)
    end
```

Sources: [a2c_ppo_acktr/envs.py:83-114](), [evaluation.py:8-14]()

## Custom Environment Support

The system supports custom environments but has special handling for:

1. **Atari Environments**: Automatically detected and given specialized preprocessing
2. **DeepMind Control Suite**: Detected by "dm" prefix in the environment ID
3. **Image Observations**: Non-Atari environments with 3D observations require custom wrappers

The system will raise an error if a non-Atari environment has 3D observations without custom wrappers, as noted in the code:

```
"CNN models work only for atari,
please use a custom wrapper for a custom pixel input env.
See wrap_deepmind for an example."
```

Sources: [a2c_ppo_acktr/envs.py:67-71]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/envs.py](a2c_ppo_acktr/envs.py)
- [evaluation.py](evaluation.py)

</details>



This document details the environment wrapper system used in the PyTorch A2C/PPO/ACKTR/GAIL implementation. Environment wrappers provide a standardized way to preprocess observations, normalize rewards, convert data types, and handle environment-specific requirements. For information about environment creation, see [Environment Creation](#3.1).

## Overview of Environment Wrappers

Environment wrappers in reinforcement learning are decorator classes that modify the behavior of environments while maintaining the same interface. They serve several important purposes:

1. **Preprocessing observations** - Transforming raw observations into formats suitable for neural networks
2. **Normalizing data** - Scaling observations and rewards to improve learning stability
3. **Converting data types** - Transforming NumPy arrays to PyTorch tensors
4. **Vectorizing environments** - Running multiple environments in parallel
5. **Frame stacking** - Combining consecutive frames to capture temporal information
6. **Environment-specific adjustments** - Handling special cases for environments like Atari

The codebase implements a comprehensive environment wrapper system that combines custom wrappers with those from `stable_baselines3` and OpenAI Gym.

Sources: [a2c_ppo_acktr/envs.py:1-33]()

## Wrapper Architecture

The environment wrappers are organized in a hierarchical structure, where wrappers can be stacked on top of each other to create complex preprocessing pipelines.

```mermaid
flowchart TD
    subgraph "Environment Creation"
        make_vec_envs["make_vec_envs()"]
        make_env["make_env()"]
    end

    subgraph "Vectorized Environment Wrappers"
        VecEnv["DummyVecEnv/SubprocVecEnv"]
        VecNorm["VecNormalize"]
        VecPyTorch["VecPyTorch"]
        VecFrameStack["VecPyTorchFrameStack"]
    end

    subgraph "Single Environment Wrappers"
        AtariWrappers["Atari-specific Wrappers"]
        TimeLimitMask["TimeLimitMask"]
        TransposeImage["TransposeImage"]
        Monitor["Monitor"]
        ClipAction["ClipAction"]
    end

    make_vec_envs --> make_env
    make_env --> AtariWrappers
    make_env --> TimeLimitMask
    make_env --> Monitor
    make_env --> TransposeImage
    make_env --> ClipAction

    make_vec_envs --> VecEnv
    VecEnv --> VecNorm
    VecNorm --> VecPyTorch
    VecPyTorch --> VecFrameStack
```

Sources: [a2c_ppo_acktr/envs.py:35-114]()

## Vector Environment Wrappers

Vector environment wrappers operate on collections of environments, allowing for parallel execution and standardized preprocessing across multiple instances.

### VecPyTorch

`VecPyTorch` converts observations and actions between NumPy arrays and PyTorch tensors, facilitating the interface between environments (which use NumPy) and neural networks (which use PyTorch).

```mermaid
sequenceDiagram
    participant Agent as "Policy"
    participant VecPyTorch as "VecPyTorch"
    participant VecEnv as "Vectorized Environment"
    
    Agent->>VecPyTorch: act(observations)
    VecPyTorch->>VecPyTorch: convert PyTorch action to NumPy
    VecPyTorch->>VecEnv: step_async(actions)
    VecEnv-->>VecPyTorch: step_wait()
    VecPyTorch->>VecPyTorch: convert NumPy obs/rewards to PyTorch
    VecPyTorch-->>Agent: observations, rewards, dones, infos
```

Key Features:
- Converts NumPy observations to PyTorch tensors during `reset()` and `step_wait()`
- Converts PyTorch action tensors to NumPy arrays during `step_async()`
- Handles action dimension squeezing for discrete actions

Sources: [a2c_ppo_acktr/envs.py:167-190]()

### VecNormalize

`VecNormalize` performs running normalization of observations and rewards, which helps stabilize training. It extends the stable-baselines3 implementation with training and evaluation modes.

Key Features:
- Updates observation statistics during training
- Normalizes observations using running mean and variance
- Optionally normalizes rewards
- Can be switched between training and evaluation modes

Sources: [a2c_ppo_acktr/envs.py:193-213]()

### VecPyTorchFrameStack

`VecPyTorchFrameStack` stacks multiple consecutive observations, allowing the agent to perceive temporal patterns.

```mermaid
graph TB
    subgraph "VecPyTorchFrameStack"
        obs1["Frame t-3"]
        obs2["Frame t-2"]
        obs3["Frame t-1"]
        obs4["Frame t"]
        
        obs1 --- obs2
        obs2 --- obs3
        obs3 --- obs4
        
        stacked["Stacked Observation"]
        
        obs1 --> stacked
        obs2 --> stacked
        obs3 --> stacked
        obs4 --> stacked
    end
    
    stacked --> Policy["Policy Network"]
```

Key Features:
- Maintains a history of the last `nstack` observations
- Automatically resets history on episode termination
- Modifies the observation space shape to include the stacked frames
- Works with PyTorch tensors directly

Sources: [a2c_ppo_acktr/envs.py:218-259]()

## Single Environment Wrappers

These wrappers are applied to individual environments before they are vectorized.

### TimeLimitMask

`TimeLimitMask` adds information about whether an episode was terminated due to a time limit, which is important for proper handling of the bootstrap value in RL algorithms.

Key Features:
- Adds `'bad_transition': True` to the info dictionary when an episode terminates due to reaching the maximum timestep limit

Sources: [a2c_ppo_acktr/envs.py:118-127]()

### TransposeImage

`TransposeImage` transposes image observations to match the channel-first format expected by PyTorch's convolutional layers.

Key Features:
- Transposes image dimensions from (H, W, C) to (C, H, W) by default
- Adjusts the observation space accordingly

Sources: [a2c_ppo_acktr/envs.py:147-164]()

### Atari-Specific Wrappers

For Atari environments, the codebase applies several specialized wrappers:

| Wrapper | Purpose |
|---------|---------|
| `NoopResetEnv` | Performs random no-op actions at reset for stochasticity |
| `MaxAndSkipEnv` | Skips frames and returns max pixel values to handle flickering |
| `EpisodicLifeEnv` | Treats each life as a separate episode to improve exploration |
| `FireResetEnv` | Presses FIRE button at reset for games that require it |
| `WarpFrame` | Resizes and converts RGB observations to grayscale |
| `ClipRewardEnv` | Clips rewards to {-1, 0, 1} to improve stability |

Sources: [a2c_ppo_acktr/envs.py:44-66]()

### DeepMind Control Suite Wrappers

For environments from the DeepMind Control Suite (`dm.domain.task`):

- `ClipAction` - Ensures actions remain within the valid bounds of the action space

Sources: [a2c_ppo_acktr/envs.py:37-40]()

## Environment Creation Process

The codebase provides two key functions for creating environments with appropriate wrappers:

### make_env Function

`make_env` creates a single environment with appropriate wrappers based on environment type.

```mermaid
flowchart TD
    start["make_env()"] --> isDMC{"Is DeepMind\nControl Suite?"}
    isDMC -->|Yes| dmc["Create DMC env + ClipAction"]
    isDMC -->|No| gym["Create Gym env"]
    
    gym --> isAtari{"Is Atari?"}
    dmc --> seed["Set random seed"]
    
    isAtari -->|Yes| atariStart["NoopResetEnv + MaxAndSkipEnv"]
    isAtari -->|No| seed
    
    atariStart --> seed
    
    seed --> hasTimeLimit{"Has TimeLimit?"}
    hasTimeLimit -->|Yes| timeLimit["Apply TimeLimitMask"]
    hasTimeLimit -->|No| logDir
    
    timeLimit --> logDir{"Log directory\nprovided?"}
    logDir -->|Yes| monitor["Apply Monitor wrapper"]
    logDir -->|No| atariCheck
    
    monitor --> atariCheck{"Is Atari with\n3D observation?"}
    
    atariCheck -->|Yes| atariProcess["Apply EpisodicLifeEnv,\nFireResetEnv, WarpFrame,\nClipRewardEnv"]
    atariCheck -->|No| is3D{"Has 3D observation\n(non-Atari)?"}
    
    atariProcess --> imageCheck
    is3D -->|Yes| error["Raise NotImplementedError"]
    is3D -->|No| imageCheck{"Is image\nobservation?"}
    
    imageCheck -->|Yes| transpose["Apply TransposeImage"]
    imageCheck -->|No| finish["Return wrapped env"]
    
    transpose --> finish
    error --> finish
```

Sources: [a2c_ppo_acktr/envs.py:35-80]()

### make_vec_envs Function

`make_vec_envs` creates multiple environments with the `make_env` function and wraps them in vectorized wrappers.

Key Steps:
1. Create multiple environments using `make_env`
2. Vectorize environments with either `SubprocVecEnv` (parallel) or `DummyVecEnv` (sequential)
3. Apply `VecNormalize` for 1D observation spaces
4. Apply `VecPyTorch` to convert data to PyTorch tensors
5. Apply `VecPyTorchFrameStack` if requested or if observation space is 3D

Sources: [a2c_ppo_acktr/envs.py:83-114]()

## Wrapper Usage in Training and Evaluation

The environment wrappers are used in both training and evaluation processes. During evaluation, it's important to use the same normalization statistics as during training, but without updating them.

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant eval as "evaluation.py"
    participant envs as "make_vec_envs()"
    participant vecnorm as "VecNormalize"
    
    main->>envs: Create training environments
    envs->>vecnorm: Create with train mode
    main->>main: Train policy
    main->>eval: evaluate(policy, obs_rms, ...)
    eval->>envs: Create evaluation environments
    eval->>vecnorm: Set to eval mode
    eval->>vecnorm: Load training obs_rms
    eval->>eval: Run evaluation episodes
```

Sources: [a2c_ppo_acktr/envs.py:193-213](), [evaluation.py:8-48]()

## Summary

The environment wrapper system in this codebase provides a flexible framework for processing environment observations and rewards. The wrappers are organized hierarchically, with single environment wrappers applied first, followed by vectorized wrappers. This design allows for efficient parallel execution of environments while maintaining consistent preprocessing.

The key components are:
- **Vectorized wrappers** for running multiple environments, normalizing data, and converting to PyTorch tensors
- **Environment-specific wrappers** for handling special requirements of different environment types
- **Helper functions** for creating and configuring environments with appropriate wrappers

This wrapper system is essential for training stability and compatibility between the environments and the neural network models used by the RL algorithms.

---

# Page: Policy Models

# Policy Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/distributions.py](a2c_ppo_acktr/distributions.py)
- [a2c_ppo_acktr/model.py](a2c_ppo_acktr/model.py)

</details>



This document describes the policy model architecture used across all reinforcement learning algorithms in this codebase. The policy models implement actor-critic architectures that generate both actions (actor) and state value estimates (critic) based on environment observations. For information about the specific reinforcement learning algorithms that use these policies, see [Reinforcement Learning Algorithms](#5).

## Policy Architecture Overview

The policy architecture in this codebase follows an actor-critic design pattern with flexible network backends that adapt to different observation types. The main `Policy` class integrates a base neural network with action distribution modules to create a complete policy.

```mermaid
flowchart TD
    subgraph "Policy Architecture"
        Observation["Observation Input"] --> Policy["Policy Class"]
        Policy --> Base["Base Network\n(CNNBase or MLPBase)"]
        Base --> |"actor features"| Distribution["Action Distribution\n(Categorical/DiagGaussian/Bernoulli)"]
        Base --> |"critic output"| Value["Value Estimate"]
        Distribution --> Action["Action Output"]
        
        RNN["Recurrent State\n(optional)"] --> Base
        Masks["Episode Masks"] --> Base
    end
```

Sources: [a2c_ppo_acktr/model.py:15-79]()

## Policy Class

The main `Policy` class automatically selects the appropriate base network architecture based on the shape of observations and creates the appropriate action distribution based on the action space type.

```mermaid
classDiagram
    class Policy {
        +base: NNBase
        +dist: Distribution
        +is_recurrent
        +recurrent_hidden_state_size
        +act(inputs, rnn_hxs, masks, deterministic)
        +get_value(inputs, rnn_hxs, masks)
        +evaluate_actions(inputs, rnn_hxs, masks, action)
    }
    
    Policy --> NNBase : contains
    Policy --> Distribution : contains
    
    class NNBase {
        <<abstract>>
        #_hidden_size: int
        #_recurrent: bool
        +is_recurrent: bool
        +recurrent_hidden_state_size: int
        +output_size: int
        +forward(inputs, rnn_hxs, masks)
    }
    
    class CNNBase {
        +main: Sequential
        +critic_linear: Linear
        +forward(inputs, rnn_hxs, masks)
    }
    
    class MLPBase {
        +actor: Sequential
        +critic: Sequential
        +critic_linear: Linear
        +forward(inputs, rnn_hxs, masks)
    }
    
    NNBase <|-- CNNBase : extends
    NNBase <|-- MLPBase : extends
    
    class Distribution {
        <<interface>>
        +forward(x)
    }
    
    class Categorical {
        +linear: Linear
        +forward(x)
    }
    
    class DiagGaussian {
        +fc_mean: Linear
        +logstd: AddBias
        +forward(x)
    }
    
    class Bernoulli {
        +linear: Linear
        +forward(x)
    }
    
    Distribution <|.. Categorical : implements
    Distribution <|.. DiagGaussian : implements
    Distribution <|.. Bernoulli : implements
```

Sources: [a2c_ppo_acktr/model.py:15-79]()

The `Policy` class has three main methods:
1. `act()`: Used during rollout collection to select actions based on current observations
2. `get_value()`: Used to get state value estimates without generating actions
3. `evaluate_actions()`: Used during policy updates to evaluate previously taken actions

## Base Network Architectures

The codebase provides two main neural network architectures that serve as the backbone for the policy:

### NNBase

`NNBase` is the abstract base class that defines the common interface and recurrent functionality used by all network architectures.

Sources: [a2c_ppo_acktr/model.py:82-166]()

### CNNBase

`CNNBase` is used for image-based observations (shape length = 3) and implements a convolutional neural network:

```
Observations (N×C×H×W) → Conv2d → ReLU → Conv2d → ReLU → Conv2d → ReLU → Flatten → Linear → ReLU
```

The network outputs both a state value estimate (critic) and feature representation (actor features) used for action distribution.

Sources: [a2c_ppo_acktr/model.py:169-195]()

### MLPBase

`MLPBase` is used for vector-based observations (shape length = 1) and implements separate multilayer perceptrons for the actor and critic:

```mermaid
flowchart TD
    Input["Input (N×D)"] --> Actor["Actor MLP:\nLinear → Tanh → Linear → Tanh"]
    Input --> Critic["Critic MLP:\nLinear → Tanh → Linear → Tanh"]
    Critic --> Value["Linear → Value Estimate"]
    Actor --> Features["Actor Features"]
```

Sources: [a2c_ppo_acktr/model.py:198-229]()

## Action Distributions

The policy model supports three types of action distributions, each implemented as a PyTorch module that produces a corresponding probability distribution:

### Categorical Distribution

Used for discrete action spaces (`Discrete`). The module maps actor features to logits for a categorical distribution over discrete actions.

Sources: [a2c_ppo_acktr/distributions.py:59-73]()

### DiagGaussian Distribution

Used for continuous action spaces (`Box`). The module outputs the mean and log standard deviation for a multivariate Gaussian with diagonal covariance matrix.

Sources: [a2c_ppo_acktr/distributions.py:76-95]()

### Bernoulli Distribution

Used for binary action spaces (`MultiBinary`). The module maps actor features to logits for independent Bernoulli distributions.

Sources: [a2c_ppo_acktr/distributions.py:98-109]()

## Distribution Wrappers

The codebase extends PyTorch's standard probability distributions to provide a consistent interface:

```mermaid
flowchart TD
    subgraph "Distribution Hierarchy"
        F["Feature Vector"] --> D["Distribution Module\n(Categorical/DiagGaussian/Bernoulli)"]
        D --> PD["PyTorch Distribution\n(FixedCategorical/FixedNormal/FixedBernoulli)"]
        PD --> |"sample()"| A["Action"]
        PD --> |"log_probs()"| LP["Log Probabilities"]
        PD --> |"entropy()"| E["Entropy"]
        PD --> |"mode()"| M["Mode (Deterministic Action)"]
    end
```

Sources: [a2c_ppo_acktr/distributions.py:1-57]()

Each distribution wrapper standardizes:
- Action sampling and shape handling
- Log probability calculation
- Entropy computation
- Deterministic action selection (mode)

## Recurrent Policies

All base networks support recurrent policies through an optional GRU (Gated Recurrent Unit) layer. When enabled, the policy maintains a hidden state that is updated at each step.

The `_forward_gru()` method in `NNBase` handles both single-step and batched multi-step sequences, with special logic to correctly reset hidden states when episodes terminate.

Sources: [a2c_ppo_acktr/model.py:111-166]()

## Integration with RL Algorithms

The policy models are used by all the reinforcement learning algorithms in the codebase (A2C, PPO, ACKTR) through a common interface:

```mermaid
flowchart TD
    subgraph "Training Loop Integration"
        RL["RL Algorithm\n(A2C/PPO/ACKTR)"] --> |"evaluate_actions()"| P["Policy"]
        Env["Environment"] --> |"observations"| P
        P --> |"act()"| A["Actions"]
        A --> Env
        P --> |"get_value()"| V["Value Estimates"]
    end
```

This standardized interface allows the same policy model implementations to be reused across all the different algorithms.

Sources: [a2c_ppo_acktr/model.py:54-79]()

## Example Policy Instantiation

The policy is automatically configured based on the observation space and action space. For example:

- For Atari games: `CNNBase` + `Categorical` distribution
- For MuJoCo: `MLPBase` + `DiagGaussian` distribution

The selection happens in the `Policy` class constructor, which examines the shape of the observation space and the type of action space.

Sources: [a2c_ppo_acktr/model.py:15-40]()

---

# Page: Network Architectures

# Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/model.py](a2c_ppo_acktr/model.py)

</details>



This page documents the neural network architectures implemented in the PyTorch A2C/PPO/ACKTR/GAIL repository. These architectures form the backbone of the policy models that agents use to make decisions in various environments. For information about how action distributions are represented, see [Action Distributions](#4.2).

## Overview of Network Design

The codebase implements a modular neural network architecture system where different network types are selected based on the nature of the observation space. The system is built around a base policy class that automatically chooses the appropriate network architecture and action distribution.

```mermaid
graph TD
    subgraph "Policy Selection System"
        Policy["Policy Class"] --> |"if obs is 3D"| CNNBase["CNN Base<br>(for images)"]
        Policy --> |"if obs is 1D"| MLPBase["MLP Base<br>(for vectors)"]
        Policy --> |"connects to"| Distributions["Action Distributions"]
        
        CNNBase --> |"inherits from"| NNBase["NNBase<br>(common functionality)"]
        MLPBase --> |"inherits from"| NNBase

        NNBase --> |"optional"| GRU["GRU<br>(recurrent layer)"]
    end
```

Sources: [a2c_ppo_acktr/model.py:15-79](). [a2c_ppo_acktr/model.py:82-166]()

## Policy Class

The `Policy` class serves as the main interface for all neural network interactions. It automatically selects the appropriate network architecture based on observation shape and creates the correct action distribution based on action space type.

```mermaid
classDiagram
    class Policy {
        +base: NNBase
        +dist: Distribution
        +is_recurrent: bool
        +recurrent_hidden_state_size: int
        +act(inputs, rnn_hxs, masks, deterministic): value, action, action_log_probs, rnn_hxs
        +get_value(inputs, rnn_hxs, masks): value
        +evaluate_actions(inputs, rnn_hxs, masks, action): value, action_log_probs, dist_entropy, rnn_hxs
    }
    
    class NNBase {
        <<abstract>>
        #_hidden_size: int
        #_recurrent: bool
        +gru: GRU
        +is_recurrent: bool
        +recurrent_hidden_state_size: int
        +output_size: int
        #_forward_gru(x, hxs, masks): x, hxs
    }
    
    Policy --> NNBase : contains
```

The policy creation process follows these steps:
1. Determine the base network type based on observation shape
   - 3D observations (images) → CNNBase
   - 1D observations (vectors) → MLPBase
2. Create appropriate action distribution based on action space
   - Discrete action space → Categorical distribution
   - Continuous action space → DiagGaussian distribution
   - Binary action space → Bernoulli distribution

Sources: [a2c_ppo_acktr/model.py:15-79]()

## Base Network Architecture (NNBase)

All network architectures inherit from the `NNBase` class, which provides common functionality:

- Support for recurrent networks through GRU (Gated Recurrent Unit)
- Management of hidden states
- Interface definition for derived network classes

The recurrent mechanism handles sequences of observations efficiently by processing steps with non-zero masks together, which improves performance.

Sources: [a2c_ppo_acktr/model.py:82-166]()

## CNN Architecture

The `CNNBase` class implements a convolutional neural network designed for processing image-based observations (like Atari games).

### CNN Structure

```mermaid
graph LR
    Input["Input<br>(num_inputs channels)"] --> Conv1["Conv2D<br>(32 filters, 8×8, stride 4)"]
    Conv1 --> ReLU1["ReLU"]
    ReLU1 --> Conv2["Conv2D<br>(64 filters, 4×4, stride 2)"]
    Conv2 --> ReLU2["ReLU"]
    Conv2 --> Conv3["Conv2D<br>(32 filters, 3×3, stride 1)"]
    Conv3 --> ReLU3["ReLU"]
    ReLU3 --> Flatten["Flatten"]
    Flatten --> FC["Linear<br>(32×7×7 to hidden_size)"]
    FC --> ReLU4["ReLU"]
    ReLU4 --> |"Optional"| GRU["GRU<br>(if recurrent)"]
    ReLU4 --> Split["Actor-Critic Split"]
    Split --> Value["Value Head<br>(Linear to 1)"]
    Split --> Features["Feature Output<br>(for policy)"]
```

Key features of the CNN architecture:
- Input is normalized by dividing by 255.0
- Three convolutional layers with decreasing filter sizes and stride
- Flattened output is passed through a fully connected layer
- Default hidden size is 512 (configurable)
- Orthogonal initialization for weights

Sources: [a2c_ppo_acktr/model.py:169-195]()

## MLP Architecture

The `MLPBase` class implements a multi-layer perceptron designed for vector-based observations (like MuJoCo environments).

### MLP Structure

```mermaid
graph TD
    Input["Input<br>(num_inputs)"] --> |"Optional"| GRU["GRU<br>(if recurrent)"]
    
    subgraph "Actor Network"
        GRU --> ActorFC1["Linear<br>(num_inputs to hidden_size)"]
        ActorFC1 --> ActorTanh1["Tanh"]
        ActorTanh1 --> ActorFC2["Linear<br>(hidden_size to hidden_size)"]
        ActorFC2 --> ActorTanh2["Tanh"]
        ActorTanh2 --> ActorOutput["Actor Features"]
    end
    
    subgraph "Critic Network"
        GRU --> CriticFC1["Linear<br>(num_inputs to hidden_size)"]
        CriticFC1 --> CriticTanh1["Tanh"]
        CriticTanh1 --> CriticFC2["Linear<br>(hidden_size to hidden_size)"]
        CriticFC2 --> CriticTanh2["Tanh"]
        CriticTanh2 --> CriticOutput["Critic Features"]
    end
    
    CriticOutput --> ValueHead["Linear<br>(hidden_size to 1)"]
    ValueHead --> Value["Value Output"]
```

Key features of the MLP architecture:
- Separate actor and critic networks with identical structure
- Each network has two hidden layers with Tanh activations
- Default hidden size is 64 (smaller than CNN's default)
- Orthogonal initialization for weights
- If recurrent, inputs pass through GRU first

Sources: [a2c_ppo_acktr/model.py:198-229]()

## Network Initialization

Both network architectures use orthogonal initialization for weights, which is important for stabilizing training in reinforcement learning:

```python
init_ = lambda m: init(m, nn.init.orthogonal_, lambda x: nn.init.constant_(x, 0), nn.init.calculate_gain('relu'))
```

For the MLP, a square root of 2 scaling factor is applied:

```python
init_ = lambda m: init(m, nn.init.orthogonal_, lambda x: nn.init.constant_(x, 0), np.sqrt(2))
```

This initialization strategy helps with gradient flow and prevents vanishing/exploding gradients, which is particularly important in reinforcement learning where training can be unstable.

Sources: [a2c_ppo_acktr/model.py:173-174](), [a2c_ppo_acktr/model.py:205-206]()

## Network Architecture Selection

The following table summarizes when each network architecture is selected:

| Observation Type | Shape Dimensions | Network Selected | Default Hidden Size | Typical Use Case |
|------------------|------------------|------------------|---------------------|------------------|
| Images           | 3D (C×H×W)       | CNNBase          | 512                 | Atari games      |
| Vectors          | 1D               | MLPBase          | 64                  | MuJoCo, PyBullet |

The selection is handled automatically in the `Policy` class constructor:

```python
if len(obs_shape) == 3:
    base = CNNBase
elif len(obs_shape) == 1:
    base = MLPBase
else:
    raise NotImplementedError
```

Sources: [a2c_ppo_acktr/model.py:20-26]()

## Relationship to Other System Components

```mermaid
graph TD
    subgraph "Policy Architecture Context"
        Policy["Policy Class"] --> |"used by"| Training["Training Loop"]
        Policy --> |"used by"| A2C["A2C Algorithm"]
        Policy --> |"used by"| PPO["PPO Algorithm"]
        Policy --> |"used by"| ACKTR["ACKTR Algorithm"]
        
        Policy --> |"provides actions to"| Environment["Environment"]
        Environment --> |"provides observations to"| Policy
        
        Policy --> |"creates"| Distribution["Action Distribution"]
        Distribution --> |"produces"| Action["Actions"]
        
        Policy --> |"uses"| NetworkBase["Network Base<br>(CNN or MLP)"]
        NetworkBase --> |"computes"| Value["State Values"]
        NetworkBase --> |"computes"| Features["Actor Features"]
    end
```

Sources: [a2c_ppo_acktr/model.py:15-79]()

## Recurrent Network Support

Both network architectures can be configured to use recurrent layers (GRU). When recurrent networks are used:

1. The GRU processes the input/features, maintaining a hidden state across time steps
2. The hidden state is masked during environment resets (when episodes terminate)
3. For efficiency, time steps are processed in batches where possible

The GRU implementation handles variable-length sequences efficiently by identifying "zero mask" points (typically at episode boundaries) and processing contiguous segments of the sequence together.

Sources: [a2c_ppo_acktr/model.py:89-91](), [a2c_ppo_acktr/model.py:111-166]()

---

# Page: Action Distributions

# Action Distributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/distributions.py](a2c_ppo_acktr/distributions.py)

</details>



## Purpose and Scope

This document explains how action distributions are represented, initialized, and utilized within the PyTorch A2C/PPO/ACKTR/GAIL framework. Action distributions are a critical component of any policy-based reinforcement learning system as they define how the agent selects actions in an environment - whether deterministically or stochastically. For information about the neural network architectures that feed into these distributions, see [Network Architectures](#4.1).

## Overview of Action Distributions

In reinforcement learning, policy networks typically output parameters of probability distributions rather than direct actions. This approach enables:

1. Exploration through stochastic action selection
2. Calculation of action probabilities for policy gradients
3. Entropy calculation for encouraging exploration
4. Deterministic action selection during evaluation

The codebase provides a standardized interface for different types of probability distributions tailored to various action spaces.

```mermaid
graph TD
    subgraph "Action Distribution System"
        Policy["Policy Network"] -->|"outputs parameters for"| Distribution["Action Distribution"]
        Distribution -->|"samples"| Action["Action"]
        Distribution -->|"computes"| LogProb["Log Probability"]
        Distribution -->|"computes"| Entropy["Entropy"]
        Distribution -->|"provides"| Mode["Mode (deterministic action)"]
    end
```

Sources: [a2c_ppo_acktr/distributions.py:13-16]()

## Distribution Class Hierarchy

The codebase extends PyTorch's standard distribution classes to ensure a consistent interface across different distribution types. These extended classes standardize methods like `log_probs()`, `entropy()`, and `mode()`.

```mermaid
classDiagram
    class FixedCategorical {
        +sample()
        +log_probs(actions)
        +mode()
    }
    class FixedNormal {
        +log_probs(actions)
        +entropy()
        +mode()
    }
    class FixedBernoulli {
        +log_probs(actions)
        +entropy()
        +mode()
    }
    class Categorical {
        -linear
        +forward(x)
    }
    class DiagGaussian {
        -fc_mean
        -logstd
        +forward(x)
    }
    class Bernoulli {
        -linear
        +forward(x)
    }
    
    torch.distributions.Categorical <|-- FixedCategorical
    torch.distributions.Normal <|-- FixedNormal
    torch.distributions.Bernoulli <|-- FixedBernoulli
    
    nn.Module <|-- Categorical
    nn.Module <|-- DiagGaussian
    nn.Module <|-- Bernoulli
    
    Categorical --> FixedCategorical: creates
    DiagGaussian --> FixedNormal: creates
    Bernoulli --> FixedBernoulli: creates
```

Sources: [a2c_ppo_acktr/distributions.py:18-56]()

## Fixed Distribution Classes

These classes extend PyTorch's standard distributions to provide a consistent interface across all distribution types. This standardization simplifies the implementation of the reinforcement learning algorithms.

### FixedCategorical

Used for discrete action spaces (e.g., Atari games), this class extends `torch.distributions.Categorical`:

- `sample()`: Returns sampled actions with an added dimension
- `log_probs(actions)`: Calculates log probabilities, handling dimension reshaping
- `mode()`: Returns the most likely action (argmax of probabilities)

Sources: [a2c_ppo_acktr/distributions.py:18-32]()

### FixedNormal

Used for continuous action spaces (e.g., MuJoCo environments), this class extends `torch.distributions.Normal`:

- `log_probs(actions)`: Sums log probabilities across action dimensions
- `entropy()`: Sums entropy across action dimensions
- `mode()`: Returns the mean as the most likely action

Sources: [a2c_ppo_acktr/distributions.py:36-44]()

### FixedBernoulli

Used for binary action spaces, this class extends `torch.distributions.Bernoulli`:

- `log_probs(actions)`: Calculates log probabilities, handling dimension reshaping
- `entropy()`: Sums entropy across action dimensions
- `mode()`: Returns 1 if probability > 0.5, else 0

Sources: [a2c_ppo_acktr/distributions.py:48-56]()

## Distribution Network Modules

These neural network modules transform policy network outputs into parameters for different probability distributions:

### Categorical Distribution Module

For discrete action spaces, this module:
- Takes `num_inputs` features and outputs logits for `num_outputs` actions
- Uses orthogonal initialization with a small gain (0.01)
- Produces a `FixedCategorical` distribution from the logits

```python
# Categorical network flow
policy_features → Categorical.linear → logits → FixedCategorical
```

Sources: [a2c_ppo_acktr/distributions.py:59-73]()

### DiagGaussian Distribution Module

For continuous action spaces, this module:
- Outputs both the mean and log standard deviation for a multivariate normal distribution
- Uses orthogonal initialization for the mean network
- Initializes log standard deviation to zero
- Produces a `FixedNormal` distribution with diagonal covariance

```python
# DiagGaussian network flow
policy_features → fc_mean → action_mean
zeros → logstd → action_logstd → exp → std_dev
action_mean + std_dev → FixedNormal
```

Sources: [a2c_ppo_acktr/distributions.py:76-95]()

### Bernoulli Distribution Module

For binary action spaces, this module:
- Maps `num_inputs` features to `num_outputs` binary action logits
- Uses orthogonal initialization
- Produces a `FixedBernoulli` distribution from the logits

```python
# Bernoulli network flow
policy_features → Bernoulli.linear → logits → FixedBernoulli
```

Sources: [a2c_ppo_acktr/distributions.py:98-109]()

## Integration with Policy Networks

The action distribution modules are instantiated within policy networks based on the action space of the environment:

```mermaid
graph TD
    subgraph "Policy Forward Pass"
        Input["Input State"] -->|"through base network"| Features["Feature Representation"]
        Features -->|"if discrete action space"| Categorical["Categorical Module"]
        Features -->|"if continuous action space"| DiagGaussian["DiagGaussian Module"]
        Features -->|"if binary action space"| Bernoulli["Bernoulli Module"]
        
        Categorical --> CatDist["FixedCategorical Distribution"]
        DiagGaussian --> NormalDist["FixedNormal Distribution"]
        Bernoulli --> BernDist["FixedBernoulli Distribution"]
        
        CatDist --> Action["Sampled Action"]
        NormalDist --> Action
        BernDist --> Action
        
        CatDist --> ActionLogProb["Action Log Probability"]
        NormalDist --> ActionLogProb
        BernDist --> ActionLogProb
        
        CatDist --> DistEntropy["Distribution Entropy"]
        NormalDist --> DistEntropy
        BernDist --> DistEntropy
    end
```

Sources: [a2c_ppo_acktr/distributions.py:59-109]()

## Action Distribution Selection

The appropriate distribution is selected based on the environment's action space:

| Action Space Type | PyTorch Distribution | Distribution Module |
|-------------------|----------------------|---------------------|
| Discrete          | FixedCategorical     | Categorical         |
| Continuous        | FixedNormal          | DiagGaussian        |
| Binary            | FixedBernoulli       | Bernoulli           |

## Implementation Details

### Categorical Distribution

```python
# Instantiation
self.linear = init_(nn.Linear(num_inputs, num_outputs))

# Forward pass
x = self.linear(x)
return FixedCategorical(logits=x)
```

Sources: [a2c_ppo_acktr/distributions.py:59-73]()

### DiagGaussian Distribution

```python
# Instantiation
self.fc_mean = init_(nn.Linear(num_inputs, num_outputs))
self.logstd = AddBias(torch.zeros(num_outputs))

# Forward pass
action_mean = self.fc_mean(x)
action_logstd = self.logstd(zeros)
return FixedNormal(action_mean, action_logstd.exp())
```

The `AddBias` utility adds a learnable bias to the zeros tensor, effectively creating learnable log standard deviations for each action dimension.

Sources: [a2c_ppo_acktr/distributions.py:76-95]()

### Bernoulli Distribution

```python
# Instantiation
self.linear = init_(nn.Linear(num_inputs, num_outputs))

# Forward pass
x = self.linear(x)
return FixedBernoulli(logits=x)
```

Sources: [a2c_ppo_acktr/distributions.py:98-109]()

## Key Features of Distributions

All distribution types provide a standardized interface with these key methods:

1. **Sampling**: Generate actions randomly according to the distribution
2. **Log Probabilities**: Calculate log probabilities of actions for policy gradient calculations
3. **Entropy**: Calculate entropy for exploration regularization
4. **Mode**: Deterministic action selection (used during evaluation)

This standardization enables the reinforcement learning algorithms to work with any action space without modifying their core logic.

Sources: [a2c_ppo_acktr/distributions.py:18-56]()

---

# Page: Reinforcement Learning Algorithms

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/algo/a2c_acktr.py](a2c_ppo_acktr/algo/a2c_acktr.py)
- [a2c_ppo_acktr/algo/ppo.py](a2c_ppo_acktr/algo/ppo.py)

</details>



This page provides a technical overview of the reinforcement learning algorithms implemented in this repository: A2C (Advantage Actor-Critic), ACKTR (Actor Critic using Kronecker-Factored Trust Region), and PPO (Proximal Policy Optimization). For details on how these algorithms are used with imitation learning, see [GAIL - Generative Adversarial Imitation Learning](#6).

## Algorithm Overview

The repository implements three reinforcement learning algorithms, each with distinct optimization strategies while sharing a common interface and actor-critic architecture:

```mermaid
graph TD
    subgraph "RL Algorithms"
        A["Actor-Critic Policy Model"]
        
        subgraph "A2C/ACKTR"
            A2C["A2C_ACKTR class"]
            KFAC["KFACOptimizer"]
            RMSprop["RMSprop Optimizer"]
            A2C --> |"uses if acktr=True"| KFAC
            A2C --> |"uses if acktr=False"| RMSprop
        end
        
        subgraph "PPO"
            PPO["PPO class"]
            Adam["Adam Optimizer"]
            PPO --> Adam
        end
        
        A --> A2C
        A --> PPO
    end
    
    Storage["RolloutStorage"] --> |"provides experiences"| A2C
    Storage --> |"provides experiences"| PPO
```

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py](), [a2c_ppo_acktr/algo/ppo.py]()

## Common Implementation Features

All implemented algorithms share several key elements:

| Feature | Description |
|---------|-------------|
| Actor-Critic Architecture | Each algorithm operates on a policy model that provides both action distributions and value estimates |
| Value Loss Coefficient | Controls the weight of value function optimization (`value_loss_coef`) |
| Entropy Coefficient | Controls the weight of entropy regularization to encourage exploration (`entropy_coef`) |
| Gradient Clipping | Prevents extreme gradient values (`max_grad_norm`) |
| Update Interface | Common `update(rollouts)` method that processes collected experiences and returns loss metrics |

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:8-32](), [a2c_ppo_acktr/algo/ppo.py:7-32]()

## A2C and ACKTR Algorithm

### Implementation Details

The A2C and ACKTR algorithms are implemented in a single class that can operate in either mode based on the `acktr` parameter:

```mermaid
flowchart TD
    A["A2C_ACKTR.update()"] --> B["Evaluate collected actions\nfrom rollouts"]
    B --> C["Calculate advantages\n(returns - values)"]
    C --> D["Compute losses:\n- value_loss = advantages^2\n- action_loss = -(advantages * log_probs)\n- entropy = distribution entropy"]
    
    D --> E{"Is ACKTR enabled?"}
    
    E -->|"Yes"| F["Compute Fisher information\nfor natural gradient\n(every Ts steps)"]
    F --> G["Accumulate KFAC statistics"]
    
    E -->|"No"| H["Standard gradient computation"]
    
    G & H --> I["Backpropagate combined loss:\nvalue_loss_coef * value_loss +\naction_loss -\nentropy_coef * entropy"]
    
    I --> J{"Is ACKTR enabled?"}
    J -->|"No"| K["Clip gradients"]
    J -->|"Yes"| L["Skip gradient clipping"]
    
    K & L --> M["Optimizer step"]
    M --> N["Return loss values"]
```

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:33-80]()

Key components of the A2C/ACKTR implementation:

1. **Initialization**:
   - Takes an actor-critic model and hyperparameters
   - Sets up either KFACOptimizer (for ACKTR) or RMSprop (for A2C)

2. **Update Method**:
   - Processes collected experiences from rollouts
   - Computes advantages as the difference between returns and values
   - For ACKTR, periodically computes Fisher information for natural gradient updates
   - Applies the selected optimization algorithm (RMSprop or KFAC)

### ACKTR-Specific Elements

When operating in ACKTR mode (`acktr=True`), the algorithm:

1. Uses the KFACOptimizer which approximates the Fisher Information Matrix
2. Periodically computes Fisher information [a2c_ppo_acktr/algo/a2c_acktr.py:53-68]()
3. Skips explicit gradient clipping (handled differently by KFAC)

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:27-31](), [a2c_ppo_acktr/algo/a2c_acktr.py:53-68]()

## PPO Algorithm

### Implementation Details

PPO implements a more sample-efficient policy optimization approach using clipped surrogate objectives:

```mermaid
flowchart TD
    A["PPO.update()"] --> B["Compute & normalize advantages"]
    B --> C["For each epoch (ppo_epoch)"]
    C --> D["Generate mini-batches"]
    D --> E["For each mini-batch"]
    
    E --> F["Evaluate actions to get\nnew values & log probabilities"]
    F --> G["Compute policy ratio\nratio = exp(new_log_prob - old_log_prob)"]
    G --> H["Compute clipped surrogate objective\nsurr1 = ratio * advantage\nsurr2 = clipped_ratio * advantage\naction_loss = -min(surr1, surr2)"]
    
    F --> I["Compute value loss\n(optionally with clipping)"]
    
    H & I --> J["Combine losses and backpropagate"]
    J --> K["Clip gradients"]
    K --> L["Optimizer step"]
    
    L --> M{"More mini-batches?"}
    M -->|"Yes"| E
    M -->|"No"| N{"More epochs?"}
    N -->|"Yes"| C
    N -->|"No"| O["Return average losses"]
```

Sources: [a2c_ppo_acktr/algo/ppo.py:34-96]()

Key components of the PPO implementation:

1. **Initialization**:
   - Takes an actor-critic model and hyperparameters including:
     - `clip_param`: Limits the policy ratio change
     - `ppo_epoch`: Number of optimization passes over the same data
     - `num_mini_batch`: Number of data splits for mini-batch processing
   - Sets up Adam optimizer

2. **Update Method**:
   - Normalizes advantages for more stable learning
   - Performs multiple optimization epochs on the same batch of collected experiences
   - Implements the clipped surrogate objective to prevent too large policy updates
   - Optionally uses a clipped value function loss

### PPO-Specific Elements

The key distinguishing features of PPO include:

1. **Clipped Surrogate Objective**: Prevents excessive policy updates by clipping the probability ratio between old and new policies [a2c_ppo_acktr/algo/ppo.py:61-66]()
2. **Multiple Optimization Epochs**: Performs multiple passes over the same data for better sample efficiency
3. **Mini-Batch Processing**: Splits collected experiences into mini-batches
4. **Advantage Normalization**: Standardizes advantages for more stable training [a2c_ppo_acktr/algo/ppo.py:35-37]()

Sources: [a2c_ppo_acktr/algo/ppo.py]()

## Algorithm Comparison

The following table highlights the key differences between the implemented algorithms:

| Feature | A2C | ACKTR | PPO |
|---------|-----|-------|-----|
| **Optimization Method** | First-order (RMSprop) | Second-order (KFAC) | First-order (Adam) |
| **Update Style** | Single pass | Single pass | Multiple epochs |
| **Update Target** | Policy gradient | Natural policy gradient | Clipped policy gradient |
| **Sample Efficiency** | Lower | Medium | Higher |
| **Computational Cost** | Low | High | Medium |
| **Stability** | Medium | High | Very High |
| **Implementation Complexity** | Low | High | Medium |

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py](), [a2c_ppo_acktr/algo/ppo.py]()

## Integration with Training Loop

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Environment as "Environment"
    participant Actor_Critic as "Actor-Critic Model"
    participant Storage as "RolloutStorage"
    participant Algorithm as "RL Algorithm"
    
    Main->>Actor_Critic: Initialize
    Main->>Algorithm: Initialize with Actor-Critic
    Main->>Storage: Initialize
    
    loop Training Loop
        loop num_steps
            Main->>Actor_Critic: Get action(obs)
            Actor_Critic-->>Main: action, value, log_prob
            Main->>Environment: Step(action)
            Environment-->>Main: next_obs, reward, done, info
            Main->>Storage: Insert experience
        end
        
        Main->>Actor_Critic: Get final value(last_obs)
        Main->>Storage: Compute returns with final value
        Main->>Algorithm: update(rollouts)
        Algorithm->>Actor_Critic: Update parameters
        Main->>Storage: Reset after update
    end
```

The algorithm is selected and initialized in the main script based on command-line arguments:

1. If `--algo ppo` is specified, the PPO algorithm is used
2. If `--algo a2c` is specified, the A2C algorithm is used
3. If `--algo acktr` is specified, the ACKTR algorithm is used (A2C with `acktr=True`)

All algorithms implement the same `update()` method interface, making them interchangeable within the training loop.

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py](), [a2c_ppo_acktr/algo/ppo.py]()

## Interrelationships with Other Components

The reinforcement learning algorithms connect with several other key system components:

1. **Actor-Critic Policy Model**: All algorithms operate on the same policy model architecture (see [Policy Models](#4))
2. **RolloutStorage**: Provides collected experiences for algorithm updates (see [Experience Collection](#2.2))
3. **Environment System**: The source of observations and rewards (see [Environment System](#3))
4. **GAIL**: Can be optionally integrated for imitation learning (see [GAIL](#6))

The modular design enables easy experimentation with different algorithms while keeping other components consistent.

---

# Page: A2C and ACKTR

# A2C and ACKTR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [a2c_ppo_acktr/algo/a2c_acktr.py](a2c_ppo_acktr/algo/a2c_acktr.py)
- [a2c_ppo_acktr/algo/ppo.py](a2c_ppo_acktr/algo/ppo.py)

</details>



This page documents the implementation of Advantage Actor-Critic (A2C) and Actor Critic with Kronecker-Factored Trust Region (ACKTR) algorithms in this codebase. For information about PPO (Proximal Policy Optimization), see [PPO](#5.2). For details on the KFAC optimizer used by ACKTR, see [KFAC Optimizer](#5.3).

## Overview

A2C and ACKTR share the same fundamental actor-critic structure but differ in their optimization methods. Both are implemented in a single class in this codebase. A2C uses RMSProp as its optimizer, while ACKTR leverages the more advanced Kronecker-Factored Approximate Curvature (K-FAC) optimizer to approximate natural gradient updates.

```mermaid
graph TD
    subgraph "Algorithm Comparison"
        A2C["A2C\n(Advantage Actor-Critic)"] -->|"Uses"| RMSProp["RMSProp Optimizer"]
        ACKTR["ACKTR\n(Actor Critic with\nKronecker-Factored Trust Region)"] -->|"Uses"| KFAC["KFAC Optimizer"]
        
        A2C -->|"Shares core\nstructure with"| AC["Actor-Critic Architecture"]
        ACKTR -->|"Shares core\nstructure with"| AC
    end
```

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:8-31]()

## Implementation Architecture

In this codebase, both A2C and ACKTR are implemented through the `A2C_ACKTR` class. The algorithm type is determined by the `acktr` boolean parameter passed during initialization.

```mermaid
graph TD
    subgraph "A2C_ACKTR Class Structure"
        Init["__init__()"] -->|"Creates"| AC["A2C_ACKTR\ninstance"]
        Update["update()"] -->|"Performs training\nstep on"| AC
        
        AC -->|"Contains"| ActorCritic["actor_critic\n(Policy Network)"]
        AC -->|"Contains"| Optimizer["optimizer\n(RMSProp or KFAC)"]
        AC -->|"Contains"| Params["Hyperparameters\n- value_loss_coef\n- entropy_coef\n- max_grad_norm"]
        
        acktr{"acktr\nparameter"} -->|"true"| KFAC["Use KFACOptimizer"]
        acktr -->|"false"| RMS["Use RMSprop"]
    end
```

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:8-31]()

## Class Initialization

The `A2C_ACKTR` class constructor takes the following parameters:

| Parameter | Description |
|-----------|-------------|
| `actor_critic` | The policy network model that outputs both actions and value estimates |
| `value_loss_coef` | Coefficient for the value loss in the combined objective |
| `entropy_coef` | Coefficient for the entropy bonus in the combined objective |
| `lr` | Learning rate (for RMSProp when not using ACKTR) |
| `eps` | RMSProp epsilon parameter for numerical stability |
| `alpha` | RMSProp momentum parameter |
| `max_grad_norm` | Maximum norm for gradient clipping |
| `acktr` | Boolean flag to use ACKTR (with KFAC) instead of standard A2C |

When `acktr=True`, the KFAC optimizer is used:
```python
self.optimizer = KFACOptimizer(actor_critic)
```

Otherwise, RMSProp is used:
```python
self.optimizer = optim.RMSprop(actor_critic.parameters(), lr, eps=eps, alpha=alpha)
```

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:8-31]()

## Update Method

The core algorithm logic is in the `update()` method, which:

1. Takes collected experiences from rollouts
2. Evaluates actions to get values, log probabilities, and entropy
3. Computes advantages (returns - values)
4. Calculates value loss and action (policy) loss
5. For ACKTR, computes Fisher information matrix approximation
6. Performs gradient descent using the chosen optimizer

```mermaid
sequenceDiagram
    participant MC as "Main Training Loop"
    participant A2C as "A2C_ACKTR"
    participant AC as "actor_critic"
    participant OPT as "optimizer"
    
    MC->>A2C: update(rollouts)
    
    A2C->>AC: evaluate_actions(observations, states, masks, actions)
    AC-->>A2C: values, action_log_probs, dist_entropy
    
    A2C->>A2C: Compute advantages = returns - values
    A2C->>A2C: value_loss = advantages.pow(2).mean()
    A2C->>A2C: action_loss = -(advantages.detach() * action_log_probs).mean()
    
    alt ACKTR Mode
        A2C->>AC: zero_grad()
        A2C->>A2C: Compute pg_fisher_loss and vf_fisher_loss
        A2C->>A2C: fisher_loss = pg_fisher_loss + vf_fisher_loss
        A2C->>OPT: Set acc_stats = True
        A2C->>A2C: fisher_loss.backward(retain_graph=True)
        A2C->>OPT: Set acc_stats = False
    end
    
    A2C->>OPT: zero_grad()
    A2C->>A2C: Compute combined_loss = value_loss_coef * value_loss + action_loss - entropy_coef * dist_entropy
    A2C->>A2C: combined_loss.backward()
    
    alt Standard A2C Mode
        A2C->>A2C: Clip gradients using max_grad_norm
    end
    
    A2C->>OPT: step()
    A2C-->>MC: Return losses
```

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:33-80]()

## Standard A2C Update Flow

In standard A2C mode (`acktr=False`):

1. Compute values and action log probabilities from policy network
2. Calculate advantages as difference between returns and values
3. Compute value loss as mean squared error
4. Compute action loss as negative product of advantages and log probabilities
5. Add entropy bonus to encourage exploration
6. Backpropagate combined loss
7. Apply gradient clipping
8. Update network with RMSProp

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:33-52](), [a2c_ppo_acktr/algo/a2c_acktr.py:70-80]()

## ACKTR-Specific Components

When using ACKTR mode (`acktr=True`), the algorithm adds steps to approximate the Fisher information matrix:

1. Before the main backward pass, compute Fisher loss:
   - Policy gradient Fisher loss (`pg_fisher_loss`) from action log probabilities
   - Value function Fisher loss (`vf_fisher_loss`) using sampled noise
2. Perform a backward pass with `acc_stats=True` to accumulate Fisher information
3. Skip gradient clipping as KFAC handles optimization differently

The Fisher information accumulation happens every `Ts` steps (controlled by the KFAC optimizer).

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:53-69]()

## Loss Calculation

Both algorithms use the same core loss functions:

1. **Value Loss**: Mean squared error between state values and returns
   ```
   value_loss = advantages.pow(2).mean()
   ```

2. **Action Loss**: Negative product of advantages and log probabilities
   ```
   action_loss = -(advantages.detach() * action_log_probs).mean()
   ```

3. **Combined Loss**: Weighted sum of value loss and action loss with entropy bonus
   ```
   combined_loss = value_loss_coef * value_loss + action_loss - entropy_coef * dist_entropy
   ```

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:48-52](), [a2c_ppo_acktr/algo/a2c_acktr.py:71-72]()

## Comparison with PPO

Unlike PPO (see [PPO](#5.2)), which uses clipped surrogate objectives and multiple epochs of minibatch updates, A2C and ACKTR:

1. Perform a single pass through the collected data
2. Don't use trust region clipping of probabilities
3. Optimize directly with the calculated advantages

ACKTR achieves trust region optimization through the KFAC optimizer rather than probability clipping.

```mermaid
graph TD
    subgraph "Algorithm Comparison"
        A2C["A2C"]
        ACKTR["ACKTR"]
        PPO["PPO"]
        
        A2C -->|"Uses"| SinglePass["Single data pass"]
        ACKTR -->|"Uses"| SinglePass
        PPO -->|"Uses"| MultiPass["Multiple epochs\nover data"]
        
        A2C -->|"Uses"| DirectOptim["Direct advantage\noptimization"]
        ACKTR -->|"Uses"| TrustKFAC["Trust region via\nKFAC optimizer"]
        PPO -->|"Uses"| TrustClip["Trust region via\nprobability clipping"]
    end
```

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py](), [a2c_ppo_acktr/algo/ppo.py:34-96]()

## Typical Usage

The A2C/ACKTR algorithm is instantiated in the main training loop with:

```python
agent = A2C_ACKTR(
    actor_critic=policy,  # The policy model
    value_loss_coef=args.value_loss_coef,  # Typically around 0.5
    entropy_coef=args.entropy_coef,  # Typically around 0.01
    lr=args.lr,  # Learning rate
    eps=args.eps,  # RMSProp epsilon parameter
    alpha=args.alpha,  # RMSProp alpha parameter
    max_grad_norm=args.max_grad_norm,  # Typically 0.5
    acktr=args.use_acktr  # Boolean flag for ACKTR
)
```

Inside the training loop, the update method is called with the collected experiences:

```python
value_loss, action_loss, dist_entropy = agent.update(rollouts)
```

Sources: [a2c_ppo_acktr/algo/a2c_acktr.py:8-80]()

---

# Page: KFAC Optimizer

# KFAC Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [a2c_ppo_acktr/__init__.py](a2c_ppo_acktr/__init__.py)
- [a2c_ppo_acktr/algo/__init__.py](a2c_ppo_acktr/algo/__init__.py)
- [a2c_ppo_acktr/algo/kfac.py](a2c_ppo_acktr/algo/kfac.py)

</details>



This document details the Kronecker-Factored Approximate Curvature (KFAC) optimizer implemented in the codebase. KFAC is an advanced second-order optimization method used to speed up neural network training by approximating the Fisher Information Matrix with Kronecker products of smaller matrices. In this codebase, KFAC is specifically used with the ACKTR algorithm (Actor Critic using Kronecker-Factored Trust Region) for more efficient policy optimization. For information about how ACKTR uses this optimizer, see [A2C and ACKTR](#5.1).

## KFAC Overview and Mathematical Background

KFAC is a second-order optimization method that approximates the curvature of the loss landscape to make more informed weight updates. Unlike first-order methods like SGD that only use gradient information, KFAC leverages curvature information through an efficient approximation of the Fisher Information Matrix (FIM).

The Fisher Information Matrix is a key component in natural gradient methods, but computing and storing the full FIM is computationally prohibitive for neural networks. KFAC addresses this by:

1. Approximating the FIM using a block-diagonal structure where each block corresponds to a layer
2. Further approximating each block as a Kronecker product of two smaller matrices
3. Efficiently inverting these Kronecker products to compute the preconditioned gradient

```mermaid
graph TD
    subgraph "KFAC High-Level Operation"
        A["Neural Network Layer"] --> |"Forward Pass"| B["Activation Statistics"]
        A --> |"Backward Pass"| C["Gradient Statistics"]
        B --> D["Activation Covariance Matrix A"]
        C --> E["Gradient Covariance Matrix G"]
        D --> F["Kronecker Product A⊗G"]
        E --> F
        F --> G["Approximate Natural Gradient"]
        G --> H["Update Parameters"]
    end
```

Sources: [a2c_ppo_acktr/algo/kfac.py:87-242]()

## Implementation Components

The KFAC implementation consists of several key components:

### KFACOptimizer Class

The `KFACOptimizer` class inherits from PyTorch's `optim.Optimizer` and implements the KFAC algorithm. It maintains running estimates of the covariance matrices for activations and gradients for each layer.

```mermaid
classDiagram
    class KFACOptimizer {
        +modules: List
        +m_aa: Dict (activation covariance)
        +m_gg: Dict (gradient covariance)
        +Q_a: Dict (eigenvectors of m_aa)
        +Q_g: Dict (eigenvectors of m_gg)
        +d_a: Dict (eigenvalues of m_aa)
        +d_g: Dict (eigenvalues of m_gg)
        +_prepare_model()
        +_save_input()
        +_save_grad_output()
        +step()
    }
```

Key variables maintained by the optimizer:
- `m_aa`: Running estimates of activation covariance matrices
- `m_gg`: Running estimates of gradient covariance matrices
- `Q_a`, `Q_g`: Eigenvectors of the covariance matrices
- `d_a`, `d_g`: Eigenvalues of the covariance matrices

Sources: [a2c_ppo_acktr/algo/kfac.py:87-142]()

### Model Preparation and Hook Registration

The optimizer registers hooks on supported layers to collect statistics during forward and backward passes:

1. Forward pre-hook: Captures input activations and computes their covariance
2. Backward hook: Captures gradient outputs and computes their covariance

```mermaid
flowchart TD
    subgraph "Model Preparation Process"
        A["_prepare_model()"] --> B["Iterate through model modules"]
        B --> C{"Is module in known_modules?"}
        C -->|"Yes"| D["Register forward pre-hook (_save_input)"]
        C -->|"No"| F["Skip module"]
        D --> E["Register backward hook (_save_grad_output)"]
    end
```

The optimizer supports specific layer types stored in `known_modules`:
- Linear layers
- Convolutional layers (Conv2d)
- AddBias layers (custom bias layer)

Sources: [a2c_ppo_acktr/algo/kfac.py:144-188]()

### SplitBias Module

KFAC requires bias terms to be separate from weight terms, so the optimizer uses a `SplitBias` class to separate them:

```mermaid
classDiagram
    class SplitBias {
        +module: nn.Module
        +add_bias: AddBias
        +forward()
    }
    class AddBias {
        +bias: Tensor
        +forward()
    }
    SplitBias --> AddBias: uses
```

Sources: [a2c_ppo_acktr/algo/kfac.py:74-84]()

### Covariance Computation

The optimizer computes two types of covariance matrices:

1. **Activation Covariance (A-matrix)**: Computed from layer inputs using `compute_cov_a`
2. **Gradient Covariance (G-matrix)**: Computed from gradient outputs using `compute_cov_g`

Special handling exists for different layer types, especially convolutional layers where the computation is more complex.

Sources: [a2c_ppo_acktr/algo/kfac.py:29-64]()

## Optimization Step

The core optimization logic happens in the `step()` method, which:

1. Computes eigendecomposition of covariance matrices at specified intervals
2. Computes the preconditioned gradient using these eigendecompositions
3. Applies a trust region constraint to ensure update magnitude is controlled
4. Updates parameters using the modified gradients

```mermaid
flowchart TD
    subgraph "KFAC Step Process"
        A["step()"] --> B["Apply weight decay"]
        B --> C{"Is steps % Tf == 0?"}
        C -->|"Yes"| D["Eigendecomposition of covariance matrices"]
        C -->|"No"| E["Skip eigendecomposition"]
        D --> F["Compute preconditioned gradients for each module"]
        E --> F
        F --> G["Compute update scaling factor nu (trust region)"]
        G --> H["Scale gradients by nu"]
        H --> I["Apply updates using SGD optimizer"]
    end
```

Sources: [a2c_ppo_acktr/algo/kfac.py:190-242]()

## Configuration Parameters

The `KFACOptimizer` accepts several important parameters that control its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `lr` | Learning rate | 0.25 |
| `momentum` | Momentum factor | 0.9 |
| `stat_decay` | Decay rate for running statistics | 0.99 |
| `kl_clip` | Trust region constraint | 0.001 |
| `damping` | Damping factor to stabilize matrix inversions | 1e-2 |
| `weight_decay` | L2 weight decay | 0 |
| `fast_cnn` | Flag for faster but less accurate CNN computations | False |
| `Ts` | Frequency of updating statistics (steps) | 1 |
| `Tf` | Frequency of computing eigendecompositions (steps) | 10 |

Sources: [a2c_ppo_acktr/algo/kfac.py:87-142]()

## Integration with ACKTR

When using the ACKTR algorithm, KFAC is automatically enabled and configured. The ACKTR algorithm uses the KFAC optimizer to efficiently approximate the natural gradient, resulting in more sample-efficient learning compared to first-order methods like A2C.

The KL divergence constraint (`kl_clip`) in KFAC acts similarly to the trust region in TRPO, ensuring that policy updates don't step too far from the current policy.

## Performance Considerations

KFAC offers several performance trade-offs worth noting:

1. **Computational Overhead**: Computing and storing covariance matrices and their eigendecompositions requires more computation and memory than first-order methods.

2. **Convergence Speed**: Despite the increased per-step cost, KFAC typically reaches better solutions in fewer training steps, which can be advantageous in sample-limited reinforcement learning settings.

3. **Hyperparameter Sensitivity**: The performance of KFAC can be sensitive to hyperparameters like damping and update frequencies.

4. **Implementation Optimizations**: The code includes TODOs for potential optimizations:
   - Implementing `_extract_patches` as a single CUDA kernel
   - Computing QR decomposition in a separate process
   - Making a more general KFAC optimizer to better fit PyTorch's optimizer interface

Sources: [a2c_ppo_acktr/algo/kfac.py:10-13]()

## Limitations

The current implementation has some limitations:

1. It can only handle one parameter per module (as noted in the assertion on line 198)
2. Requires bias terms to be separated from weights
3. Only supports Linear, Conv2d, and AddBias layer types

Sources: [a2c_ppo_acktr/algo/kfac.py:198-199]()

---

# Page: GAIL - Generative Adversarial Imitation Learning

# GAIL - Generative Adversarial Imitation Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/algo/gail.py](a2c_ppo_acktr/algo/gail.py)
- [gail_experts/README.md](gail_experts/README.md)
- [gail_experts/convert_to_pytorch.py](gail_experts/convert_to_pytorch.py)
- [main.py](main.py)

</details>



## Purpose and Overview

This document describes the implementation of Generative Adversarial Imitation Learning (GAIL) within the PyTorch A2C/PPO/ACKTR/GAIL framework. GAIL is an imitation learning approach that enables agents to learn behaviors from expert demonstrations without requiring an explicit reward function. Instead, GAIL uses a discriminator network to distinguish between expert and agent behaviors, generating an implicit reward signal.

This implementation allows GAIL to be combined with any of the reinforcement learning algorithms in the framework (A2C, PPO, ACKTR). For information about these reinforcement learning algorithms, see [Reinforcement Learning Algorithms](#5).

## GAIL Architecture Overview

GAIL consists of two main components: a discriminator network that tries to distinguish between expert and agent behavior, and a mechanism to use expert demonstrations as training data.

```mermaid
graph TD
    subgraph "GAIL System"
        D["Discriminator"]
        ED["ExpertDataset"]
        R["Reward Generation"]
        
        ED -->|"expert state-action pairs"| D
        Agent -->|"policy state-action pairs"| D
        D -->|"discrimination score"| R
        R -->|"shaped rewards"| Agent
    end
    
    subgraph "RL Components"
        Agent["RL Agent (A2C/PPO/ACKTR)"]
        Env["Environment"]
        
        Agent -->|"actions"| Env
        Env -->|"observations"| Agent
    end
    
    style D stroke-width:2px
    style ED stroke-width:2px
```

Sources: [a2c_ppo_acktr/algo/gail.py](), [main.py:74-155]()

## GAIL Components

### Discriminator

The `Discriminator` class is the core component of GAIL, responsible for distinguishing between expert demonstrations and agent behavior.

```mermaid
classDiagram
    class Discriminator {
        +trunk: nn.Sequential
        +optimizer: torch.optim.Adam
        +returns: tensor
        +ret_rms: RunningMeanStd
        +__init__(input_dim, hidden_dim, device)
        +compute_grad_pen(expert_state, expert_action, policy_state, policy_action, lambda_)
        +update(expert_loader, rollouts, obsfilt)
        +predict_reward(state, action, gamma, masks, update_rms)
    }
```

#### Discriminator Architecture

The discriminator uses a simple MLP architecture with tanh activations:

```mermaid
graph LR
    Input["Input Layer\n(state+action dim)"] --> H1["Hidden Layer 1\n(hidden_dim)"]
    H1 --> Tanh1["Tanh"]
    Tanh1 --> H2["Hidden Layer 2\n(hidden_dim)"]
    H2 --> Tanh2["Tanh"]
    Tanh2 --> Output["Output Layer\n(1)"]
```

Sources: [a2c_ppo_acktr/algo/gail.py:11-27]()

#### Reward Calculation

The discriminator generates rewards by interpreting its output as a probability that the behavior came from an expert:

1. The discriminator outputs a score (logit)
2. A sigmoid function converts this to a probability
3. The log ratio between this probability and its complement becomes the reward
4. The reward is normalized using a running mean and standard deviation

The reward calculation is implemented in the `predict_reward` method:

```mermaid
graph TD
    S["State + Action"] --> D["Discriminator"]
    D --> L["Logit"]
    L --> SIG["Sigmoid"]
    SIG --> |"s"| LR["Log Ratio\nlog(s) - log(1-s)"]
    LR --> |"raw reward"| N["Normalize"]
    N --> |"final reward"| Agent["Agent Training"]
```

Sources: [a2c_ppo_acktr/algo/gail.py:97-110]()

### Expert Dataset

The `ExpertDataset` class handles loading and processing expert demonstrations:

```mermaid
classDiagram
    class ExpertDataset {
        +trajectories: dict
        +length: int
        +get_idx: list
        +__init__(file_name, num_trajectories, subsample_frequency)
        +__len__()
        +__getitem__(i)
    }
```

Expert demonstrations are stored as:
- A collection of trajectories (sequences of state-action pairs)
- Each trajectory is a valid demonstration of the desired behavior
- Trajectories are subsampled to provide more diverse training data

Sources: [a2c_ppo_acktr/algo/gail.py:113-166]()

## GAIL Training Process

The GAIL training process is integrated into the main training loop and consists of these key steps:

```mermaid
sequenceDiagram
    participant M as "Main Loop"
    participant A as "Agent (A2C/PPO/ACKTR)"
    participant D as "Discriminator"
    participant E as "Environment"
    participant ED as "Expert Dataset"
    
    M->>ED: Load expert demonstrations
    M->>D: Initialize discriminator
    
    loop For each update
        loop Collect experiences
            M->>A: Get action
            A-->>M: action
            M->>E: Step environment
            E-->>M: next_obs, rewards
            M->>M: Store in rollouts
        end
        
        loop GAIL training (gail_epoch iterations)
            M->>ED: Get batch of expert data
            M->>D: Update discriminator (expert data + rollouts)
        end
        
        loop For each step in rollouts
            M->>D: predict_reward(state, action)
            D-->>M: GAIL rewards
            M->>M: Replace environment rewards with GAIL rewards
        end
        
        M->>M: Compute returns using GAIL rewards
        M->>A: Update agent using GAIL rewards
    end
```

Sources: [main.py:74-155]()

### Discriminator Training

The discriminator is trained to classify state-action pairs as either coming from expert demonstrations or the current policy:

1. Expert demonstrations are classified with a target of 1 (expert behavior)
2. Current policy samples are classified with a target of 0 (agent behavior)
3. A gradient penalty is added for stability (WGAN-GP style)
4. The discriminator is updated more frequently in early training (warm-up period)

Sources: [a2c_ppo_acktr/algo/gail.py:57-95](), [main.py:145-150]()

## Expert Data Preparation

Before using GAIL, expert data must be converted to the appropriate format:

```mermaid
graph TD
    H5["Expert Data\n(.h5 format)"] -->|"convert_to_pytorch.py"| PT["PyTorch Format\n(.pt file)"]
    PT --> |"ExpertDataset class"| Training["GAIL Training"]
```

The framework includes a conversion script to transform demonstrations from H5 format to PyTorch format, which stores:
- States
- Actions
- Rewards
- Trajectory lengths

Sources: [gail_experts/convert_to_pytorch.py](), [gail_experts/README.md]()

## Using GAIL in Training

To enable GAIL training, you need to:

1. Prepare expert demonstrations in the correct format
2. Add the `--gail` flag to the training command
3. Optionally configure GAIL-specific parameters

The main GAIL parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--gail` | Enable GAIL | False |
| `--gail-experts-dir` | Directory containing expert trajectories | `./gail_experts` |
| `--gail-batch-size` | Batch size for discriminator training | 128 |
| `--gail-epoch` | Number of discriminator updates per agent update | 5 |

Example command to run GAIL training with PPO:

```bash
python main.py --env-name "HalfCheetah-v2" --algo ppo --use-gae --num-steps 2048 --lr 3e-4 --gail
```

Sources: [main.py:74-90](), [gail_experts/README.md]()

## GAIL Implementation Details

### Integration with Main Training Loop

GAIL is integrated into the main training loop in `main.py`:

1. The discriminator and expert dataset are initialized if `args.gail` is True
2. During training, the discriminator is updated using expert data and the agent's rollouts
3. The environment rewards are replaced with rewards predicted by the discriminator
4. These GAIL rewards are used to compute returns and update the agent

This integration allows GAIL to be used with any of the reinforcement learning algorithms implemented in the framework.

```mermaid
graph TD
    subgraph "main.py"
        Init["Initialize GAIL\nDiscriminator and ExpertDataset"]
        Train["Training Loop"]
        DiscUpdate["Update Discriminator"]
        RewCalc["Calculate GAIL Rewards"]
        AgentUpdate["Update Agent"]
        
        Init --> Train
        Train --> DiscUpdate
        DiscUpdate --> RewCalc
        RewCalc --> AgentUpdate
        AgentUpdate --> Train
    end
```

Sources: [main.py:74-155]()

### Discriminator Implementation

The discriminator uses a gradient penalty similar to WGAN-GP for more stable training. The `compute_grad_pen` method implements this penalty by:

1. Creating interpolated samples between expert and agent data
2. Computing gradients of the discriminator output with respect to the inputs
3. Penalizing gradients with norm different from 1

This technique helps prevent mode collapse and training instability common in adversarial training.

Sources: [a2c_ppo_acktr/algo/gail.py:29-55]()

### Expert Dataset Handling

The expert dataset is implemented as a PyTorch `Dataset`, making it compatible with PyTorch's data loading utilities. Key features include:

1. Loading only a subset of trajectories to reduce memory usage
2. Subsampling trajectories at a specified frequency for better diversity
3. Random starting points within trajectories for more varied training data

The dataset provides pairs of states and actions from expert demonstrations, which are fed to the discriminator during training.

Sources: [a2c_ppo_acktr/algo/gail.py:113-166]()

## Conclusion

The GAIL implementation in this framework provides a flexible approach to imitation learning that can be combined with any of the implemented reinforcement learning algorithms. By leveraging a GAN-like structure, it enables learning from demonstrations without requiring an explicit reward function, making it useful for tasks where reward design is challenging.

---

# Page: GAIL Components

# GAIL Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/algo/gail.py](a2c_ppo_acktr/algo/gail.py)
- [gail_experts/README.md](gail_experts/README.md)
- [gail_experts/convert_to_pytorch.py](gail_experts/convert_to_pytorch.py)

</details>



This page documents the components of Generative Adversarial Imitation Learning (GAIL) implementation in the codebase. It covers the discriminator network, expert dataset handling, and the interaction between these components. For information about using GAIL with the RL algorithms, see [Using GAIL with RL Algorithms](#6.2).

## Overview of GAIL

Generative Adversarial Imitation Learning (GAIL) is an imitation learning approach that enables agents to learn from expert demonstrations without explicitly recovering a reward function. The implementation in this codebase consists of two primary components:

1. A **Discriminator** that distinguishes between expert and policy behaviors
2. An **Expert Dataset** system that processes and provides demonstration data

```mermaid
graph TD
    subgraph "GAIL System"
        Discriminator["Discriminator Network"]
        ExpertData["Expert Dataset"]
        ExpertLoader["Expert Data Loader"]
        
        ExpertConversion["Expert Conversion Utility"]
        PolicyBehavior["Policy-generated Behavior"]
        
        ExpertConversion -->|"Convert h5 to pt"| ExpertData
        ExpertData -->|"Load & subsample"| ExpertLoader
        ExpertLoader -->|"Expert state-action pairs"| Discriminator
        PolicyBehavior -->|"Policy state-action pairs"| Discriminator
        Discriminator -->|"GAIL rewards"| PolicyBehavior
    end
```

Sources: [a2c_ppo_acktr/algo/gail.py](), [gail_experts/convert_to_pytorch.py]()

## Discriminator Component

The discriminator is a neural network that learns to classify state-action pairs as either coming from the expert demonstrations or the current policy. It then provides rewards to guide the policy toward expert-like behavior.

### Discriminator Architecture

```mermaid
graph TD
    subgraph "Discriminator Network"
        Input["Input: state-action pairs"]
        FC1["Linear(input_dim, hidden_dim)"]
        Tanh1["Tanh Activation"]
        FC2["Linear(hidden_dim, hidden_dim)"]
        Tanh2["Tanh Activation"]
        FC3["Linear(hidden_dim, 1)"]
        Output["Output: Expert or Policy?"]
        
        Input --> FC1
        FC1 --> Tanh1
        Tanh1 --> FC2
        FC2 --> Tanh2
        Tanh2 --> FC3
        FC3 --> Output
    end
```

The discriminator is implemented as a 3-layer MLP with tanh activations. It takes concatenated state-action pairs as input and outputs a single scalar value that, after sigmoid activation, represents the probability that the input came from expert demonstrations rather than from the policy.

Sources: [a2c_ppo_acktr/algo/gail.py:11-27]()

### Discriminator Training

The discriminator is trained using the following loss components:

1. **Expert Loss**: Binary cross-entropy loss encouraging the discriminator to classify expert data as expert (target = 1)
2. **Policy Loss**: Binary cross-entropy loss encouraging the discriminator to classify policy data as non-expert (target = 0)
3. **Gradient Penalty**: Wasserstein-GAN inspired penalty to enforce Lipschitz constraint for stability

```mermaid
sequenceDiagram
    participant P as Policy Generator
    participant D as Discriminator
    participant E as Expert Dataset
    
    P->>D: Get policy states & actions
    E->>D: Get expert states & actions
    D->>D: Apply observation filter to expert states
    D->>D: Predict discriminator values for policy data
    D->>D: Predict discriminator values for expert data
    D->>D: Calculate expert loss (target=1)
    D->>D: Calculate policy loss (target=0)
    D->>D: Calculate gradient penalty
    D->>D: Combine losses and update discriminator
```

The update method processes batches from both the expert data and the current policy rollouts, computing the combined loss and updating the discriminator's parameters with the Adam optimizer.

Sources: [a2c_ppo_acktr/algo/gail.py:57-95]()

### Reward Calculation

The discriminator provides rewards by transforming its predictions into a reward signal:

```
reward = log(D(s,a)) - log(1 - D(s,a))
```

Where D(s,a) is the sigmoid of the discriminator's output for a state-action pair. This reward is normalized using a running mean and standard deviation to stabilize training.

Sources: [a2c_ppo_acktr/algo/gail.py:97-110]()

## Expert Dataset Component

The ExpertDataset class loads and processes expert demonstrations from PyTorch (.pt) files, which contain pre-recorded trajectories of expert behavior.

### Dataset Structure

Each expert dataset consists of:
- **States**: Expert state observations
- **Actions**: Actions taken by the expert
- **Rewards**: Rewards received (not used by GAIL but stored)
- **Lengths**: Length of each trajectory

The class supports loading a subset of trajectories and subsampling them at a specified frequency to increase diversity and reduce dataset size.

```mermaid
graph TD
    subgraph "Expert Dataset Structure"
        RawFile["Expert .pt File"]
        LoadedData["Loaded Data"]
        Trajectories["Processed Trajectories"]
        IndexMap["Index Mapping System"]
        
        RawFile -->|"torch.load()"| LoadedData
        LoadedData -->|"Random selection of N trajectories"| Trajectories
        LoadedData -->|"Subsample at frequency K"| Trajectories
        Trajectories -->|"Build access indices"| IndexMap
    end
```

Sources: [a2c_ppo_acktr/algo/gail.py:113-166]()

### Trajectory Processing

The dataset processes expert trajectories by:

1. Loading all trajectories from a PyTorch file
2. Randomly selecting a subset of trajectories (controlled by `num_trajectories`)
3. Subsampling each trajectory at regular intervals (controlled by `subsample_frequency`)
4. Building an index mapping system for efficient retrieval during training

This processing helps manage large datasets and allows for controlling how much expert data is used during GAIL training.

Sources: [a2c_ppo_acktr/algo/gail.py:114-157]()

## Expert Data Conversion

Before expert data can be used, it must be converted from the original h5 format to PyTorch format. This is handled by the conversion utility in `gail_experts/convert_to_pytorch.py`.

The conversion process:
1. Loads data from an h5 file containing expert trajectories
2. Extracts states, actions, rewards, and trajectory lengths
3. Converts the data to PyTorch tensors
4. Saves the data as a PyTorch (.pt) file

| Field in h5 file | Converted to | Purpose |
|------------------|--------------|---------|
| obs_B_T_Do | states | Expert observations |
| a_B_T_Da | actions | Expert actions |
| r_B_T | rewards | Expert rewards |
| len_B | lengths | Trajectory lengths |

Sources: [gail_experts/convert_to_pytorch.py:10-48]()

## Integration with the RL Framework

The GAIL components integrate with the main reinforcement learning system through:

1. The main training loop extracts rollouts from policy execution
2. These rollouts are fed to the GAIL discriminator's update method
3. The discriminator is used to predict rewards for the policy's behaviors
4. These rewards replace or augment the environment rewards
5. The RL algorithm (A2C, PPO, or ACKTR) then uses these GAIL-generated rewards for policy optimization

```mermaid
graph TD
    subgraph "GAIL Integration with RL Framework"
        Main["Main Training Loop"]
        Policy["Policy Network"]
        Environment["Environment"]
        RolloutStorage["Rollout Storage"]
        Discriminator["GAIL Discriminator"]
        ExpertDataset["Expert Dataset"]
        Algorithm["RL Algorithm (PPO/A2C/ACKTR)"]
        
        Main -->|"Initialize"| Discriminator
        Main -->|"Load"| ExpertDataset
        
        Policy -->|"Generate actions"| Environment
        Environment -->|"Provide observations"| RolloutStorage
        RolloutStorage -->|"Supply policy rollouts"| Discriminator
        ExpertDataset -->|"Supply expert data"| Discriminator
        
        Discriminator -->|"Update discriminator"| Discriminator
        Discriminator -->|"Provide GAIL rewards"| RolloutStorage
        RolloutStorage -->|"Supply state-action-reward data"| Algorithm
        Algorithm -->|"Update policy"| Policy
    end
```

Sources: [a2c_ppo_acktr/algo/gail.py:57-110]()

## Key Implementation Details

The GAIL implementation includes several techniques to improve stability and performance:

1. **Gradient Penalty**: Wasserstein GAN-inspired gradient penalty to enforce Lipschitz constraint on the discriminator
2. **Reward Normalization**: Running statistics to normalize rewards, preventing reward scaling issues
3. **Trajectory Subsampling**: Efficient use of expert data by randomly selecting and subsampling trajectories
4. **Mini-batch Processing**: Parallel processing of expert and policy data in mini-batches

These techniques help address common challenges in GAIL, such as training instability and sample efficiency.

Sources: [a2c_ppo_acktr/algo/gail.py:29-55](), [a2c_ppo_acktr/algo/gail.py:97-110]()

---

# Page: Using GAIL with RL Algorithms

# Using GAIL with RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/algo/gail.py](a2c_ppo_acktr/algo/gail.py)
- [gail_experts/README.md](gail_experts/README.md)
- [gail_experts/convert_to_pytorch.py](gail_experts/convert_to_pytorch.py)
- [main.py](main.py)

</details>



This document explains how to use Generative Adversarial Imitation Learning (GAIL) with the reinforcement learning algorithms (A2C, PPO, ACKTR) implemented in this repository. GAIL enables agents to learn from expert demonstrations instead of reward signals, making it useful for tasks where designing reward functions is difficult. For information about the core GAIL components and implementation details, see [GAIL Components](#6.1).

## Overview of GAIL Integration

GAIL works alongside traditional RL algorithms by providing a learned reward function derived from expert demonstrations. The system uses this learned reward in place of environment rewards when training the policy.

```mermaid
graph TD
    subgraph "GAIL Integration Flow"
        ExpertData["Expert Dataset"] --> |"provides state-action pairs"| Discriminator
        PolicyRollouts["Agent Rollouts"] --> |"provides state-action pairs"| Discriminator
        Discriminator --> |"generates reward signal"| ModifiedRollouts["Modified Rollouts"]
        ModifiedRollouts --> |"used to update"| RLAlgorithm["RL Algorithm (A2C/PPO/ACKTR)"]
        RLAlgorithm --> |"improves"| Policy
        Policy --> |"generates new"| PolicyRollouts
    end
```

Sources: [main.py:74-155](), [a2c_ppo_acktr/algo/gail.py:11-111]()

## Preparing Expert Data

To use GAIL, you need expert demonstrations for your environment. These demonstrations must be processed into a format the system can use.

### Obtaining Expert Data

1. Download expert trajectories from the provided source:
   ```bash
   # Download data from the Google Drive link
   # https://drive.google.com/open?id=1Ipu5k99nwewVDG1yFetUxqtwVlgBg5su
   # Store in the gail_experts folder
   ```

2. Convert the downloaded H5 files to PyTorch format:
   ```bash
   python gail_experts/convert_to_pytorch.py --h5-file gail_experts/trajs_halfcheetah.h5
   ```

The conversion process transforms the expert trajectories into PyTorch tensors with states, actions, rewards, and episode lengths.

```mermaid
graph LR
    subgraph "Expert Data Processing"
        H5File["H5 Expert File\n(trajs_*.h5)"] --> |"convert_to_pytorch.py"| PTFile["PyTorch Expert File\n(trajs_*.pt)"]
        PTFile --> |"loaded during training"| ExpertDataset["ExpertDataset class"]
        ExpertDataset --> |"provides batches"| Discriminator["GAIL Discriminator"]
    end
```

Sources: [gail_experts/README.md:1-18](), [gail_experts/convert_to_pytorch.py:1-52](), [a2c_ppo_acktr/algo/gail.py:113-166]()

## Activating GAIL in Training

To enable GAIL when training an agent, add the `--gail` flag to your command. This integrates GAIL with any of the implemented RL algorithms (A2C, PPO, ACKTR).

### Command-line Parameters for GAIL

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--gail` | Enable GAIL | False |
| `--gail-experts-dir` | Directory containing expert demonstrations | `./gail_experts` |
| `--gail-batch-size` | Batch size for discriminator training | 128 |
| `--gail-epoch` | Number of discriminator updates per RL update | 5 |

Sources: [main.py:74-90]()

## GAIL Training Process

When GAIL is enabled, the training process integrates discriminator updates and reward modification with the standard RL algorithm.

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Policy as "Policy Network"
    participant Env as "Environment"
    participant Rollouts as "RolloutStorage"
    participant Discriminator as "GAIL Discriminator"
    participant ExpertData as "Expert Dataset"
    participant RLAlgo as "RL Algorithm"

    Main->>Discriminator: Initialize discriminator
    Main->>ExpertData: Load expert trajectories
    loop For each update j
        loop For each step in episode
            Main->>Policy: Generate actions
            Main->>Env: Execute actions
            Main->>Rollouts: Store transitions
        end
        
        alt GAIL enabled
            Note over Main,Discriminator: GAIL-specific processing
            Main->>Discriminator: Update discriminator with expert data
            loop Repeat for gail_epoch iterations
                Discriminator->>ExpertData: Get expert batch
                Discriminator->>Rollouts: Get policy batch
                Discriminator->>Discriminator: Update to distinguish expert from policy
            end
            
            Main->>Discriminator: Predict rewards
            Discriminator->>Rollouts: Replace environment rewards with GAIL rewards
        end
        
        Main->>Rollouts: Compute returns
        Main->>RLAlgo: Update policy using modified rollouts
        Main->>Rollouts: Reset for next update
    end
```

Sources: [main.py:105-162](), [a2c_ppo_acktr/algo/gail.py:57-110]()

### Discriminator Training and Reward Generation

The GAIL discriminator follows these steps during training:

1. **Warm-up Phase**: During the first 10 updates, the discriminator undergoes intensive training (100 epochs) to get a better initial reward signal
2. **Regular Training**: After warm-up, it uses the specified number of epochs per update
3. **Environment Mode**: After the warm-up phase, the environment is switched to evaluation mode
4. **Reward Calculation**: The discriminator predicts rewards based on how "expert-like" the agent's actions are

The reward formula used is:
```
reward = log(D(s,a)) - log(1 - D(s,a))
```
where D(s,a) is the discriminator's output (probability of the state-action pair being from the expert).

Sources: [main.py:141-155](), [a2c_ppo_acktr/algo/gail.py:97-110]()

## Implementation Details

### Discriminator Architecture

The discriminator is a 3-layer neural network that takes state-action pairs as input and outputs a scalar value. It uses:

- Tanh activation functions
- Hidden layer size of 100 (default)
- Adam optimizer
- Binary cross-entropy loss
- Gradient penalty for training stability

```mermaid
graph TD
    subgraph "Discriminator Network"
        Input["Input: state-action pair\n(observation_dim + action_dim)"] --> Layer1["Linear Layer 1\n(input_dim → hidden_dim)"]
        Layer1 --> Tanh1["Tanh Activation"]
        Tanh1 --> Layer2["Linear Layer 2\n(hidden_dim → hidden_dim)"]
        Layer2 --> Tanh2["Tanh Activation"]
        Tanh2 --> Layer3["Linear Layer 3\n(hidden_dim → 1)"]
        Layer3 --> Output["Output Scalar\n(expert-likeness score)"]
    end
```

Sources: [a2c_ppo_acktr/algo/gail.py:11-28]()

### Expert Dataset Sampling

The `ExpertDataset` class handles loading and subsampling of expert trajectories:

1. Randomly selects `num_trajectories` (default: 4) from all available trajectories
2. Applies `subsample_frequency` (default: 20) to reduce data density
3. Provides state-action pairs in batches during training

This subsampling strategy helps to:
- Increase data diversity
- Prevent overfitting to specific expert behaviors
- Reduce computational requirements

Sources: [a2c_ppo_acktr/algo/gail.py:113-166](), [main.py:83-90]()

## Example Usage

Here's a complete example of running PPO with GAIL on the HalfCheetah environment:

```bash
python main.py \
    --env-name "HalfCheetah-v2" \
    --algo ppo \
    --use-gae \
    --log-interval 1 \
    --num-steps 2048 \
    --num-processes 1 \
    --lr 3e-4 \
    --entropy-coef 0 \
    --value-loss-coef 0.5 \
    --ppo-epoch 10 \
    --num-mini-batch 32 \
    --gamma 0.99 \
    --gae-lambda 0.95 \
    --num-env-steps 10000000 \
    --use-linear-lr-decay \
    --use-proper-time-limits \
    --gail \
    --gail-epoch 5
```

You can adjust the GAIL-specific parameters based on your needs:
- Increase `gail-epoch` for more discriminator updates per RL update
- Adjust `gail-batch-size` based on available memory and training stability
- Change expert directory with `gail-experts-dir` if you store expert data elsewhere

Sources: [gail_experts/README.md:15-18](), [main.py:23-196]()

## Recommendations for Different RL Algorithms

### GAIL with PPO
PPO works particularly well with GAIL due to its stability during training. The trust region constraint in PPO helps prevent policy collapse when using learned rewards.

### GAIL with A2C
When using A2C with GAIL, you may need to:
- Use a lower learning rate to improve stability
- Increase the number of discriminator updates (higher `gail-epoch`)
- Consider more expert trajectories for better guidance

### GAIL with ACKTR
ACKTR's Kronecker-factored approximation provides efficient second-order optimization, which can help navigate the potentially noisy reward landscape provided by GAIL.

Sources: [main.py:50-72](), [main.py:141-155]()

## Troubleshooting

If you encounter issues with GAIL training:

1. **Instability in training**: Increase the warm-up epochs and reduce learning rate
2. **Poor imitation quality**: Use more expert trajectories or reduce subsampling frequency
3. **Discriminator collapse**: Ensure gradient penalty is working properly to enforce Lipschitz constraint
4. **Mode collapse**: Try different seeds and increase entropy coefficient to encourage exploration

Sources: [a2c_ppo_acktr/algo/gail.py:29-55](), [main.py:142-147]()

---

# Page: Running Experiments

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [a2c_ppo_acktr/arguments.py](a2c_ppo_acktr/arguments.py)
- [generate_tmux_yaml.py](generate_tmux_yaml.py)
- [run_all.yaml](run_all.yaml)

</details>



This page provides a comprehensive guide on configuring and executing training runs using the various reinforcement learning algorithms (A2C, PPO, ACKTR) and GAIL imitation learning in this codebase. It covers basic usage patterns, command-line arguments, and techniques for running multiple experiments in parallel. For information about evaluating trained agents, see [Evaluation and Visualization](#8).

## Basic Usage

The main entry point for training reinforcement learning agents is the `main.py` script. This script initializes the environment, sets up the policy network, and executes the training loop according to the specified command-line arguments.

### Basic Command Structure

```bash
python main.py --env-name <ENV_NAME> --algo <ALGORITHM> [additional options]
```

Here's a basic workflow diagram showing how experiments are configured and executed:

```mermaid
flowchart TD
    A["Arguments Parser (arguments.py)"] --> B["main.py"]
    B --> C["Environment Setup (envs.py)"]
    B --> D["Policy Network (model.py)"]
    B --> E["Storage (storage.py)"]
    B --> F["Algorithm (a2c/ppo/acktr)"]
    
    C --> G["Training Loop"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Evaluation (optional)"]
    G --> I["Model Saving (optional)"]
    
    subgraph "User Input"
        J["Command Line Arguments"] --> A
    end
```

Sources: [main.py](), [a2c_ppo_acktr/arguments.py]()

### Example Commands

Here are some example commands for running common experiments:

#### A2C with Atari Environment

```bash
python main.py --env-name "PongNoFrameskip-v4"
```

#### PPO with Atari Environment

```bash
python main.py --env-name "PongNoFrameskip-v4" --algo ppo --use-gae --lr 2.5e-4 --clip-param 0.1 --value-loss-coef 0.5 --num-processes 8 --num-steps 128 --num-mini-batch 4 --log-interval 1 --use-linear-lr-decay --entropy-coef 0.01
```

#### PPO with MuJoCo Environment

```bash
python main.py --env-name "Reacher-v2" --algo ppo --use-gae --log-interval 1 --num-steps 2048 --num-processes 1 --lr 3e-4 --entropy-coef 0 --value-loss-coef 0.5 --ppo-epoch 10 --num-mini-batch 32 --gamma 0.99 --gae-lambda 0.95 --num-env-steps 1000000 --use-linear-lr-decay --use-proper-time-limits
```

Sources: [README.md:82-116]()

## Command-Line Arguments

The framework offers a wide range of command-line arguments to configure experiments. These arguments control everything from the algorithm selection to hyperparameters and logging settings.

### Key Arguments by Category

```mermaid
flowchart LR
    subgraph "Algorithm Selection"
        A1["--algo (a2c/ppo/acktr)"]
        A2["--gail (flag)"]
    end
    
    subgraph "Environment Configuration"
        B1["--env-name"]
        B2["--num-processes"]
        B3["--num-env-steps"]
        B4["--use-proper-time-limits"]
    end
    
    subgraph "Training Parameters"
        C1["--lr"]
        C2["--gamma"]
        C3["--entropy-coef"]
        C4["--value-loss-coef"]
        C5["--num-steps"]
    end
    
    subgraph "Algorithm-Specific"
        D1["--use-gae"]
        D2["--gae-lambda"]
        D3["--ppo-epoch"]
        D4["--num-mini-batch"]
        D5["--clip-param"]
    end
    
    subgraph "Logging and Saving"
        E1["--log-dir"]
        E2["--save-dir"]
        E3["--log-interval"]
        E4["--save-interval"]
        E5["--eval-interval"]
    end
    
    subgraph "Hardware Options"
        F1["--no-cuda"]
        F2["--cuda-deterministic"]
    end
```

Sources: [a2c_ppo_acktr/arguments.py:6-161]()

### Common Arguments Table

The following table describes the most commonly used arguments:

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--algo` | RL algorithm to use (a2c, ppo, acktr) | a2c |
| `--env-name` | Environment ID | PongNoFrameskip-v4 |
| `--lr` | Learning rate | 7e-4 |
| `--gamma` | Discount factor | 0.99 |
| `--num-processes` | Number of parallel environments | 16 |
| `--num-steps` | Number of forward steps in A2C | 5 |
| `--num-env-steps` | Total environment steps to train | 10e6 |
| `--seed` | Random seed | 1 |
| `--log-dir` | Directory for logs | /tmp/gym/ |
| `--save-dir` | Directory for saving models | ./trained_models/ |

Sources: [a2c_ppo_acktr/arguments.py:6-161]()

### Algorithm-Specific Arguments

#### PPO-Specific Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--clip-param` | PPO clip parameter | 0.2 |
| `--ppo-epoch` | Number of PPO epochs | 4 |
| `--num-mini-batch` | Number of batches for PPO | 32 |
| `--use-gae` | Use Generalized Advantage Estimation | False |
| `--gae-lambda` | GAE lambda parameter | 0.95 |

#### GAIL-Specific Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--gail` | Use GAIL | False |
| `--gail-experts-dir` | Directory with expert demonstrations | ./gail_experts |
| `--gail-batch-size` | GAIL batch size | 128 |
| `--gail-epoch` | GAIL epochs | 5 |

Sources: [a2c_ppo_acktr/arguments.py:11-25](), [a2c_ppo_acktr/arguments.py:86-99]()

## Environment-Specific Configurations

Different environments require different hyperparameters for optimal performance. Here are recommended configurations for common environment types:

### Atari Environments

```bash
# A2C
python main.py --env-name "PongNoFrameskip-v4"

# PPO
python main.py --env-name "PongNoFrameskip-v4" --algo ppo --use-gae --lr 2.5e-4 --clip-param 0.1 --value-loss-coef 0.5 --num-processes 8 --num-steps 128 --num-mini-batch 4 --log-interval 1 --use-linear-lr-decay --entropy-coef 0.01

# ACKTR
python main.py --env-name "PongNoFrameskip-v4" --algo acktr --num-processes 32 --num-steps 20
```

### MuJoCo Environments

```bash
python main.py --env-name "Reacher-v2" --algo ppo --use-gae --log-interval 1 --num-steps 2048 --num-processes 1 --lr 3e-4 --entropy-coef 0 --value-loss-coef 0.5 --ppo-epoch 10 --num-mini-batch 32 --gamma 0.99 --gae-lambda 0.95 --num-env-steps 1000000 --use-linear-lr-decay --use-proper-time-limits
```

Sources: [README.md:82-116]()

## Logging and Monitoring

The framework provides several options for logging training progress and saving trained models:

- `--log-dir`: Directory for storing tensorboard logs
- `--log-interval`: Frequency of logging (in number of updates)
- `--save-interval`: Frequency of saving the model (in number of updates)
- `--eval-interval`: Frequency of evaluating the model (in number of updates)

The logs include metrics such as:
- Episode rewards
- Value loss
- Action loss
- Entropy
- Learning rate

Sources: [a2c_ppo_acktr/arguments.py:100-114]()

## Running Parallel Experiments

For comprehensive benchmarking, it's often necessary to run multiple experiments with different seeds or hyperparameters. This repository provides tools for running parallel experiments using tmux.

### Using generate_tmux_yaml.py

The `generate_tmux_yaml.py` script generates a YAML configuration for running multiple experiments in parallel using tmux:

```bash
python generate_tmux_yaml.py --num-seeds 4 --env-names "Reacher-v2;HalfCheetah-v2;Walker2d-v2;Hopper-v2"
```

This generates a YAML file (`run_all.yaml`) that can be used with tmuxp to create a tmux session with multiple panes, each running a different experiment.

```mermaid
flowchart TD
    A["generate_tmux_yaml.py"] -- "generates" --> B["run_all.yaml"]
    B -- "executed by" --> C["tmuxp"]
    C -- "creates" --> D["tmux session"]
    
    D -- "pane 1" --> E1["Experiment 1 (seed 0, env 1)"]
    D -- "pane 2" --> E2["Experiment 2 (seed 0, env 2)"]
    D -- "pane n" --> E3["Experiment n (seed m, env p)"]
    
    subgraph "Command-line Arguments"
        F1["--num-seeds"]
        F2["--env-names"]
    end
    
    F1 --> A
    F2 --> A
```

Sources: [generate_tmux_yaml.py:1-37](), [run_all.yaml:1-193]()

### Workflow for Parallel Experiments

1. Generate the YAML configuration:
   ```bash
   python generate_tmux_yaml.py --num-seeds <NUM_SEEDS> --env-names <ENV_NAMES>
   ```

2. Install tmuxp if not already installed:
   ```bash
   pip install tmuxp
   ```

3. Start the tmux session:
   ```bash
   tmuxp load run_all.yaml
   ```

This will create a tmux session with multiple panes, each running a different experiment with a different seed and/or environment.

Sources: [generate_tmux_yaml.py:1-37](), [run_all.yaml:1-193]()

## Reproducibility Considerations

Reinforcement learning experiments are often sensitive to initialization and can be difficult to reproduce. To ensure reproducibility:

1. Always set a specific seed with `--seed <SEED>`
2. For deterministic GPU operations, use `--cuda-deterministic` (note: this may slow down training)
3. Run multiple seeds to establish statistical significance
4. Use the exact hyperparameters recommended in the README for each environment/algorithm combination

The repository follows these best practices to maintain reproducibility across experiments.

Sources: [README.md:67-69](), [a2c_ppo_acktr/arguments.py:69-74]()

## Environment Types Support

The framework supports various environment types:

1. Atari Learning Environment (e.g., `PongNoFrameskip-v4`)
2. MuJoCo physics simulation (e.g., `Reacher-v2`, `HalfCheetah-v2`)
3. PyBullet (alternative to MuJoCo)
4. DeepMind Control Suite via dm_control2gym

To use DeepMind Control Suite environments, use the format:
```bash
python main.py --env-name dm.<domain_name>.<task_name> --algo ppo [other options]
```

Sources: [README.md:30-40]()

## Next Steps

After running your experiments and training models, you may want to:

1. Evaluate the trained models using the `enjoy.py` script (see [Evaluation and Visualization](#8))
2. Visualize training results using the `visualize.ipynb` notebook
3. Compare performance across different algorithms and environments

Each of these is covered in other sections of this documentation.

---

# Page: Command Line Arguments

# Command Line Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/arguments.py](a2c_ppo_acktr/arguments.py)

</details>



This document details all command line arguments available in the PyTorch A2C/PPO/ACKTR/GAIL implementation. These arguments configure the training process, algorithm selection, and experiment parameters. For information about running parallel experiments, see [Parallel Execution](#7.2).

## Overview

The command line arguments are processed in the `get_args()` function, which sets up default values and performs validation. Arguments control everything from algorithm selection to training hyperparameters and hardware utilization.

```mermaid
graph TD
    subgraph "Command Line Arguments Flow"
        CLI["Command Line"] --> |"Inputs to"| Arguments["arguments.py: get_args()"]
        Arguments --> |"Parsed args"| Main["main.py Training Script"] 
        Arguments --> |"Assertions check"| Valid["Validation Checks"]
        Main --> |"Configures"| Training["Training Loop"]
    end
```

Sources: [a2c_ppo_acktr/arguments.py:6-161]()

## Argument Categories

Command line arguments can be grouped into logical categories that control different aspects of the training process:

```mermaid
graph TD
    subgraph "Argument Categories"
        Args["Command Line Arguments"] --> AlgoArgs["Algorithm Selection"]
        Args --> OptArgs["Optimization Parameters"]
        Args --> PPOArgs["PPO-specific Parameters"]
        Args --> GAILArgs["GAIL Parameters"]
        Args --> TrainArgs["Training Control"]
        Args --> EnvArgs["Environment Configuration"]
        Args --> HWArgs["Hardware Settings"]
        Args --> LogArgs["Logging & Checkpoints"]
    end
```

Sources: [a2c_ppo_acktr/arguments.py:7-151]()

## Algorithm Selection and Configuration

These arguments control which reinforcement learning algorithm is used and its basic configuration.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--algo` | string | `'a2c'` | Algorithm to use: `a2c`, `ppo`, or `acktr` |
| `--recurrent-policy` | flag | `False` | Use a recurrent policy (not available for ACKTR) |

```mermaid
graph TD
    subgraph "Algorithm Selection"
        Algo["--algo"] --> A2C["a2c: Advantage Actor-Critic"]
        Algo --> PPO["ppo: Proximal Policy Optimization"]
        Algo --> ACKTR["acktr: Actor-Critic with Kronecker-Factored Trust Region"]
        RecurrentPolicy["--recurrent-policy"] --> RNN["Enable RNN-based Policy"]
    end
```

Sources: [a2c_ppo_acktr/arguments.py:8-9](), [a2c_ppo_acktr/arguments.py:143-151](), [a2c_ppo_acktr/arguments.py:156-159]()

## GAIL Parameters

These arguments enable and configure Generative Adversarial Imitation Learning.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--gail` | flag | `False` | Enable imitation learning with GAIL |
| `--gail-experts-dir` | string | `'./gail_experts'` | Directory with expert demonstrations |
| `--gail-batch-size` | int | `128` | GAIL batch size |
| `--gail-epoch` | int | `5` | Number of GAIL epochs |

Sources: [a2c_ppo_acktr/arguments.py:11-25]()

## Optimization Parameters

These arguments control the optimization process across all algorithms.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--lr` | float | `7e-4` | Learning rate |
| `--eps` | float | `1e-5` | RMSprop optimizer epsilon |
| `--alpha` | float | `0.99` | RMSprop optimizer alpha |
| `--gamma` | float | `0.99` | Discount factor for rewards |
| `--use-gae` | flag | `False` | Use Generalized Advantage Estimation |
| `--gae-lambda` | float | `0.95` | GAE lambda parameter |
| `--entropy-coef` | float | `0.01` | Entropy term coefficient |
| `--value-loss-coef` | float | `0.5` | Value loss coefficient |
| `--max-grad-norm` | float | `0.5` | Maximum norm of gradients |
| `--use-linear-lr-decay` | flag | `False` | Use linear learning rate decay |

Sources: [a2c_ppo_acktr/arguments.py:27-67](), [a2c_ppo_acktr/arguments.py:148-151]()

## PPO-specific Parameters

These arguments only affect the PPO algorithm.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ppo-epoch` | int | `4` | Number of PPO epochs |
| `--num-mini-batch` | int | `32` | Number of batches for PPO |
| `--clip-param` | float | `0.2` | PPO clip parameter |

Sources: [a2c_ppo_acktr/arguments.py:86-99]()

## Training Control Parameters

These arguments control the overall training process.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--num-processes` | int | `16` | Number of parallel training processes |
| `--num-steps` | int | `5` | Number of forward steps in A2C |
| `--num-env-steps` | int | `10e6` | Total number of environment steps to train |
| `--log-interval` | int | `10` | Log interval (in updates) |
| `--save-interval` | int | `100` | Save interval (in updates) |
| `--eval-interval` | int | `None` | Evaluation interval (in updates) |
| `--seed` | int | `1` | Random seed |

```mermaid
graph TD
    subgraph "Training Control Flow"
        Train["Training Loop"] --> NumProc["--num-processes: Parallel Training Processes"]
        Train --> NumSteps["--num-steps: Forward Steps in A2C"]
        Train --> TotalSteps["--num-env-steps: Total Environment Steps"]
        
        Train --> Intervals["Periodic Operations"]
        Intervals --> LogI["--log-interval: Log Statistics"]
        Intervals --> SaveI["--save-interval: Save Checkpoint"]
        Intervals --> EvalI["--eval-interval: Evaluate Agent"]
    end
```

Sources: [a2c_ppo_acktr/arguments.py:69-119]()

## Environment Configuration

These arguments configure the training environment.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--env-name` | string | `'PongNoFrameskip-v4'` | Environment to train on |
| `--use-proper-time-limits` | flag | `False` | Compute returns taking into account time limits |

Sources: [a2c_ppo_acktr/arguments.py:121-141]()

## Hardware and Implementation Settings

These arguments control hardware utilization and implementation details.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--no-cuda` | flag | `False` | Disable CUDA training |
| `--cuda-deterministic` | flag | `False` | Sets flags for determinism when using CUDA (potentially slow) |

Sources: [a2c_ppo_acktr/arguments.py:71-74](), [a2c_ppo_acktr/arguments.py:133-136](), [a2c_ppo_acktr/arguments.py:154-155]()

## Logging and Saving

These arguments control where logs and trained models are saved.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--log-dir` | string | `'/tmp/gym/'` | Directory to save agent logs |
| `--save-dir` | string | `'./trained_models/'` | Directory to save trained models |

Sources: [a2c_ppo_acktr/arguments.py:125-131]()

## Example Usage

Below are common examples of how to use these command line arguments:

### Training with A2C on Atari Pong

```bash
python main.py --algo a2c --env-name PongNoFrameskip-v4 --lr 7e-4 --num-processes 16
```

### Training with PPO on MuJoCo

```bash
python main.py --algo ppo --env-name Hopper-v2 --use-gae --lr 3e-4 --clip-param 0.1 --value-loss-coef 0.5 --num-processes 1 --num-steps 2048 --num-mini-batch 32 --log-interval 1 --use-linear-lr-decay --entropy-coef 0
```

### Imitation Learning with GAIL and PPO

```bash
python main.py --env-name Hopper-v2 --algo ppo --use-gae --log-interval 1 --num-steps 2048 --num-processes 1 --lr 3e-4 --entropy-coef 0 --value-loss-coef 0.5 --ppo-epoch 10 --num-mini-batch 32 --gamma 0.99 --gae-lambda 0.95 --num-env-steps 10000000 --use-linear-lr-decay --gail --use-proper-time-limits
```

Sources: [a2c_ppo_acktr/arguments.py:7-161]()

---

# Page: Parallel Execution

# Parallel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate_tmux_yaml.py](generate_tmux_yaml.py)
- [run_all.yaml](run_all.yaml)

</details>



This page documents the parallel execution system in the pytorch-a2c-ppo-acktr-gail repository, which enables running multiple reinforcement learning experiments simultaneously using tmux. This functionality is particularly useful for conducting reproducibility studies across different random seeds and environments, allowing for more efficient hyperparameter tuning and algorithm evaluation.

## Purpose and Overview

When evaluating reinforcement learning algorithms, it's essential to run experiments with multiple random seeds to assess the robustness and statistical significance of results. The parallel execution system automates this process by generating a tmux configuration that runs multiple instances of training scripts with different parameters.

## Components

The parallel execution system consists of two main components:

1. **Configuration Generator** (`generate_tmux_yaml.py`): A Python script that generates a YAML configuration file for tmux.
2. **tmux Configuration** (`run_all.yaml`): The generated YAML file that defines the tmux session structure with multiple windows and panes.

Sources: [generate_tmux_yaml.py](), [run_all.yaml]()

## How the System Works

The parallel execution system follows a two-step process:

1. **Generate Configuration**: First, you generate a tmux configuration using `generate_tmux_yaml.py` with your desired parameters.
2. **Execute Experiments**: Then, you load this configuration with tmux to run multiple experiments in parallel.

### Workflow Diagram

```mermaid
flowchart TD
    A["generate_tmux_yaml.py"] -->|"Generates"| B["run_all.yaml"]
    B -->|"Loaded with"| C["tmuxp load run_all.yaml"]
    C -->|"Creates"| D["tmux Session"]
    D -->|"Contains"| E["Multiple Windows (by seed)"]
    E -->|"Contains"| F["Multiple Panes (by environment)"]
    F -->|"Runs"| G["main.py (with unique args)"]
```

Sources: [generate_tmux_yaml.py](), [run_all.yaml]()

## Configuration Generator

The `generate_tmux_yaml.py` script takes command-line arguments to customize the parallel execution setup:

```
--num-seeds    Number of random seeds to generate (default: 4)
--env-names    Environment names separated by semicolons (default: "PongNoFrameskip-v4")
```

The script contains templates for different environment types:

| Environment Type | Template Variable | Purpose |
|------------------|-------------------|---------|
| MuJoCo | `ppo_mujoco_template` | Template for MuJoCo environments with appropriate hyperparameters |
| Atari | `ppo_atari_template` | Template for Atari environments with appropriate hyperparameters |

Sources: [generate_tmux_yaml.py:17-19]()

### Internal Structure

The script creates a YAML structure with:
1. A session named "run-all"
2. Multiple windows, one for each seed
3. Multiple panes in each window, one for each environment

```mermaid
graph TD
    subgraph "YAML Structure"
        SessionName["session_name: run-all"]
        Windows["windows: []"]
        SessionName --- Windows
        
        subgraph "For each seed"
            Window["window_name: seed-{i}"]
            Panes["panes: []"]
            Window --- Panes
            
            subgraph "For each environment"
                Pane["Command: python main.py ..."]
                Panes --- Pane
            end
        end
    end
```

Sources: [generate_tmux_yaml.py:23-35]()

## Generated Configuration File

The output `run_all.yaml` defines the complete tmux session structure. Each pane in the tmux session runs a command like:

```bash
python main.py --env-name <ENV> --algo ppo --use-gae ... --seed <SEED> ...
```

Where `<ENV>` is replaced with the environment name and `<SEED>` with the random seed.

### Session Structure Example

```mermaid
graph TD
    subgraph "tmux Session 'run-all'"
        subgraph "Window 'seed-0'"
            Pane0_1["Pane: Reacher-v2, Seed 0"]
            Pane0_2["Pane: HalfCheetah-v2, Seed 0"]
            Pane0_3["Pane: Walker2d-v2, Seed 0"]
            Pane0_4["Pane: Hopper-v2, Seed 0"]
        end
        
        subgraph "Window 'seed-1'"
            Pane1_1["Pane: Reacher-v2, Seed 1"]
            Pane1_2["Pane: HalfCheetah-v2, Seed 1"]
            Pane1_3["Pane: Walker2d-v2, Seed 1"]
            Pane1_4["Pane: Hopper-v2, Seed 1"]
        end
        
        subgraph "Window 'seed-n'"
            PaneN_1["..."]
        end
    end
```

Sources: [run_all.yaml:1-78]()

## Usage

Here's how to use the parallel execution system:

1. Generate the tmux configuration file:
   ```bash
   python generate_tmux_yaml.py --num-seeds 4 --env-names "Reacher-v2;HalfCheetah-v2;Walker2d-v2;Hopper-v2"
   ```

2. Run the experiments in parallel using tmuxp:
   ```bash
   tmuxp load run_all.yaml
   ```

3. This will create a tmux session with multiple windows and panes, each running a different experiment.

## Experiment Organization

Each experiment's data is saved in a structured directory format for easy analysis:

```
/tmp/gym/
├── reacher/
│   ├── reacher-0/     # Reacher environment with seed 0
│   ├── reacher-1/     # Reacher environment with seed 1
│   └── ...
├── halfcheetah/
│   ├── halfcheetah-0/ # HalfCheetah environment with seed 0
│   └── ...
└── ...
```

Sources: [run_all.yaml:4-7]()

## Command-Line Arguments in Parallel Experiments

The experiments run by the parallel execution system use specific command-line arguments tuned for each environment type:

### Common Arguments

| Argument | Description |
|----------|-------------|
| `--env-name` | The environment to run (e.g., "Reacher-v2") |
| `--algo` | The RL algorithm to use (default: ppo) |
| `--use-gae` | Enable Generalized Advantage Estimation |
| `--seed` | Random seed for reproducibility |
| `--log-dir` | Directory to save logs |

### Environment-Specific Arguments

Different environment types use different hyperparameters:

| Parameter | MuJoCo Value | Atari Value |
|-----------|-------------|------------|
| Learning rate | 3e-4 | 2.5e-4 |
| Num processes | 1 | 8 |
| Num steps | 2048 | 128 |
| Num mini-batch | 32 | 4 |

Sources: [generate_tmux_yaml.py:17-19](), [run_all.yaml:3-16]()

## Integration with the Training System

The parallel execution system integrates with the main training system by running multiple instances of `main.py`, each with different parameters. This allows the system to efficiently utilize hardware resources to test algorithm performance across different environments and random seeds.

```mermaid
graph TD
    ParallelExec["generate_tmux_yaml.py"] -->|"creates"| YamlConfig["run_all.yaml"]
    YamlConfig -->|"spawns"| Sessions["Multiple tmux panes"]
    Sessions -->|"runs instances of"| MainPy["main.py"]
    MainPy -->|"configures"| TrainingArgs["Arguments: Env, Algo, Seed, etc."]
    TrainingArgs -->|"initializes"| Training["Training Loop"]
    Training -->|"updates"| Policy["Policy Network"]
    Training -->|"collects data from"| Env["Environment"]
    Training -->|"saves to"| LogDir["/tmp/gym/{env}/{env}-{seed}"]
```

Sources: [generate_tmux_yaml.py](), [run_all.yaml]()

## Benefits of Parallel Execution

The parallel execution system provides several advantages:

1. **Efficiency**: Run multiple experiments simultaneously to significantly reduce total experiment time.
2. **Reproducibility**: Test algorithms with multiple random seeds to ensure robust results.
3. **Comparative Analysis**: Easily compare performance across different environments.
4. **Resource Utilization**: Better utilize available computing resources by running multiple experiments in parallel.

## Conclusion

The parallel execution system in the pytorch-a2c-ppo-acktr-gail repository provides an efficient way to run multiple reinforcement learning experiments simultaneously. By automating the process of launching experiments with different seeds and environments, it facilitates robust evaluation of reinforcement learning algorithms and promotes good research practices.

For information about running a single experiment with specific command-line arguments, see [Command Line Arguments](#7.1).

---

# Page: Evaluation and Visualization

# Evaluation and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [enjoy.py](enjoy.py)
- [visualize.ipynb](visualize.ipynb)

</details>



This page covers tools and methods for evaluating trained reinforcement learning agents and visualizing their performance in the PyTorch A2C/PPO/ACKTR/GAIL framework. Proper evaluation is critical for assessing how well trained agents perform, while visualization helps in understanding agent behavior and comparing different algorithms. For information about training the agents, see [Training System](#2).

## Agent Evaluation with enjoy.py

The primary tool for evaluating trained agents is `enjoy.py`, which loads a trained model and visualizes its performance in the environment. This script allows you to see how your trained agent behaves and can be used to create videos or analyze qualitative aspects of the learned policy.

```mermaid
flowchart TD
    subgraph "Agent Evaluation Flow"
        A["Parse Command Arguments"] --> B["Load Environment"]
        B --> C["Get Render Function"]
        C --> D["Load Trained Model"]
        D --> E["Initialize Agent State"]
        E --> F["Evaluation Loop"]
        
        F --> G["Agent Acts"]
        G --> H["Environment Steps"]
        H --> I["Render Environment"]
        I --> J{"Done?"}
        J -->|"No"| G
    end
```

### Command-Line Arguments

The `enjoy.py` script accepts several command-line arguments to configure the evaluation:

| Argument | Default | Description |
|----------|---------|-------------|
| `--seed` | 1 | Random seed for reproducibility |
| `--log-interval` | 10 | Log interval, one log per n updates |
| `--env-name` | 'PongNoFrameskip-v4' | Environment to evaluate on |
| `--load-dir` | './trained_models/' | Directory where trained models are stored |
| `--non-det` | False | Whether to use a non-deterministic policy |

### Basic Usage

To evaluate a trained agent, run:

```bash
python enjoy.py --env-name "PongNoFrameskip-v4"
```

This will load the trained model from `./trained_models/PongNoFrameskip-v4.pt` and run it in the environment with visualization.

### Evaluation Process

The evaluation process in `enjoy.py` follows these steps:

1. **Environment Setup**: The script first creates the environment specified by `--env-name` using the same wrappers as in training.

2. **Model Loading**: The trained actor-critic model is loaded from the specified directory:

```mermaid
flowchart LR
    A["Trained Model (.pt file)"] --> B["torch.load()"]
    B --> C["actor_critic model"]
    B --> D["obs_rms (normalization stats)"]
    D --> E["vec_norm.obs_rms"]
```

3. **Evaluation Loop**: The script enters an infinite loop where the agent interacts with the environment:
   - The agent selects actions based on the current observation
   - The environment advances one step
   - The environment is rendered to visualize the agent's behavior
   - Special handling is implemented for PyBullet environments to control the camera

Sources: [enjoy.py:1-97]()

## Visualizing Training Results

The repository includes a Jupyter notebook `visualize.ipynb` for analyzing and visualizing the performance of trained agents over time. This notebook uses functionality from OpenAI Baselines to generate learning curves from logs generated during training.

### Using visualize.ipynb

The visualization notebook provides tools to:
- Load training logs from specified directories
- Plot learning curves showing how performance evolves during training
- Average results across multiple random seeds to produce more reliable estimates

```mermaid
flowchart TD
    A["Log Files from Training"] --> B["Load Results (pu.load_results)"]
    B --> C["Process Data"]
    C --> D["Plot Results (pu.plot_results)"]
    D --> E["Visualization of Learning Curves"]
```

### Log File Structure

The visualization tool expects log directories to follow a specific format for averaging results across seeds:
- For experiment with name `name_exp0` and seeds 0 and 1, folders should be named `name_exp0-0` and `name_exp0-1`
- This allows the tool to identify which logs belong to the same experiment with different random seeds

### Plotting Options

The notebook uses `plot_results` function from Baselines with several customization options:

| Option | Description |
|--------|-------------|
| `average_group` | Whether to average results within the same group (experiments with different seeds) |
| `split_fn` | Function that splits data into different groups for plotting |
| `shaded_std` | Whether to show standard deviation as a shaded region |

### Example Usage

```python
# Load results from log directory
results = pu.load_results('logs/reacher/')

# Plot results, averaging across seeds
fig = pu.plot_results(results, average_group=True, split_fn=lambda _: '', shaded_std=False)
```

Sources: [visualize.ipynb:1-100]()

## Best Practices for Evaluation

When evaluating reinforcement learning agents and visualizing results, consider the following best practices:

### For Agent Evaluation

1. **Multiple Seeds**: Evaluate agents trained with multiple random seeds to account for variance in training.

2. **Deterministic vs. Stochastic Policies**: Use the `--non-det` flag to control whether the policy is deterministic or stochastic during evaluation:
   - Deterministic (default): Always takes the highest probability action
   - Non-deterministic: Samples from the action distribution (closer to training behavior)

3. **Environment Differences**: Note that some environments like PyBullet require special handling for visualization, which is implemented in `enjoy.py`.

4. **Normalization Consistency**: The script ensures that the same normalization statistics from training are used during evaluation.

```mermaid
flowchart LR
    subgraph "State Normalization Flow"
        A["Training"] --> B["Save obs_rms"]
        B --> C["Load obs_rms in enjoy.py"]
        C --> D["Apply Same Normalization"]
    end
```

### For Visualizing Results

1. **Log Organization**: Organize logs in a consistent format to enable proper averaging across seeds.

2. **Comparison Plot Setup**: When comparing different algorithms or hyperparameters, use the same environment and evaluation metrics.

3. **Statistical Significance**: Look at the variance across seeds to determine if differences between algorithms are significant.

4. **Render with Care**: When using `enjoy.py` for rendering, be aware that some environments require a display. For headless servers, consider using a virtual display.

Sources: [enjoy.py:35-69](), [visualize.ipynb:13-24]()

## Creating Videos of Trained Agents

You can record videos of your trained agents using the environment's built-in recording functionality. While not directly implemented in the codebase, this can be achieved with minimal modifications to `enjoy.py`.

### Steps to Record Videos:

1. **Add a monitor wrapper** to the environment creation process in `enjoy.py`:

```python
from gym.wrappers import Monitor
env = Monitor(env, './videos/', force=True)
```

2. **Run the agent** with the `enjoy.py` script as normal.

3. **Process the videos** if needed (e.g., convert to a more common format).

This approach will save video files for each episode that the agent completes during evaluation.

Sources: [enjoy.py:39-47]()

## Advanced Visualization Techniques

Beyond the basic visualization provided by `visualize.ipynb`, you might want to perform more advanced analyses of your agents' behavior.

### State Visitation Analysis

Analyzing which states the agent visits can provide insights into its exploration strategy and learned policy. This can be implemented by recording the observations during `enjoy.py` evaluation.

### Action Distribution Analysis

Understanding the distribution of actions chosen by the agent can help diagnose issues with the policy. This can be achieved by modifying `enjoy.py` to record actions taken by the agent.

### Value Function Visualization

For environments with low-dimensional state spaces, it can be helpful to visualize the learned value function. This requires extracting the value function from the trained model and plotting it across the state space.

```mermaid
flowchart TD
    subgraph "Advanced Visualization Options"
        A["Trained Agent"] --> B["State Visitation"]
        A --> C["Action Distribution"]
        A --> D["Value Function"]
        
        B --> E["Heatmaps/Plots"]
        C --> F["Histograms"]
        D --> G["Surface Plots"]
    end
```

---

# Page: Evaluating Trained Agents

# Evaluating Trained Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/envs.py](a2c_ppo_acktr/envs.py)
- [enjoy.py](enjoy.py)
- [evaluation.py](evaluation.py)

</details>



This document explains how to evaluate and visualize trained reinforcement learning agents in the PyTorch A2C/PPO/ACKTR/GAIL implementation. For information about visualizing training metrics during or after training, see [Visualizing Training Results](#8.2).

## Overview

After training an agent with one of the reinforcement learning algorithms, you'll typically want to:

1. Visualize how the agent performs in its environment 
2. Systematically evaluate the agent's performance

The codebase provides two main tools for these purposes:
- `enjoy.py` - For visualizing trained agent behavior in the environment
- `evaluation.py` - For systematically evaluating agent performance

## Agent Visualization with enjoy.py

The `enjoy.py` script loads a previously trained model and runs it in the specified environment with rendering enabled. This allows you to visually observe how the trained agent performs.

### Command Line Arguments

`enjoy.py` accepts the following arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--seed` | 1 | Random seed |
| `--env-name` | PongNoFrameskip-v4 | Environment to run the agent in |
| `--load-dir` | ./trained_models/ | Directory to load the agent model from |
| `--non-det` | False | Whether to use a non-deterministic policy |
| `--log-interval` | 10 | Log interval |

### How Agent Visualization Works

```mermaid
flowchart TD
    Start["Start enjoy.py"] --> ParseArgs["Parse command line arguments"]
    ParseArgs --> CreateEnv["Create environment with make_vec_envs()"]
    CreateEnv --> GetRenderFunc["Get render function"]
    GetRenderFunc --> LoadModel["Load actor_critic model and obs_rms"]
    LoadModel --> SetupNorm["Setup observation normalization"]
    SetupNorm --> ResetEnv["Reset environment"]
    ResetEnv --> Loop["Enter main loop"]
    
    Loop --> |"For each step"| Act["actor_critic.act() - Get actions"]
    Act --> Step["env.step(action) - Execute action"]
    Step --> Render["render_func('human') - Render environment"]
    Render --> UpdateMasks["Update masks based on done signal"]
    UpdateMasks --> Loop
```

Sources: [enjoy.py:1-97]()

The script follows these main steps:

1. Parse command-line arguments for environment name, model directory, etc.
2. Create the environment using `make_vec_envs()`
3. Load the trained model using `torch.load()`
4. Set up observation normalization if needed
5. Enter the main loop:
   - Get actions from the policy
   - Execute those actions in the environment
   - Render the environment
   - Repeat until manually stopped

### Example Usage

To run a trained Pong agent:

```bash
python enjoy.py --env-name "PongNoFrameskip-v4" --load-dir "./trained_models/"
```

## Systematic Evaluation with evaluation.py

While visual inspection is useful, systematic evaluation provides quantitative metrics about agent performance. The `evaluate()` function in `evaluation.py` runs the agent for multiple episodes and reports average rewards.

### Evaluation Process

```mermaid
flowchart TD
    Start["evaluate() function"] --> CreateEnvs["Create evaluation environments"]
    CreateEnvs --> SetupNorm["Set up observation normalization"]
    SetupNorm --> InitState["Initialize states and masks"]
    InitState --> EvalLoop["Enter evaluation loop"]
    
    EvalLoop --> |"Until enough episodes"| GetActions["Get actions from actor_critic"]
    GetActions --> ExecuteStep["Execute environment step"]
    ExecuteStep --> UpdateMasks["Update masks"]
    UpdateMasks --> CheckEpisodeEnd["Check if episodes ended"]
    CheckEpisodeEnd --> |"Episode ended"| RecordReward["Record episode reward"]
    RecordReward --> EvalLoop
    CheckEpisodeEnd --> |"Episode ongoing"| EvalLoop
    
    EvalLoop --> |"Collected enough episodes"| CalculateStats["Calculate mean reward"]
    CalculateStats --> Return["Return results"]
```

Sources: [evaluation.py:1-49]()

The evaluation process:

1. Creates environments specifically for evaluation
2. Sets up observation normalization using the same statistics as during training
3. Runs the agent through multiple episodes (default is 10)
4. Collects episode rewards and calculates statistics
5. Returns and prints the mean reward

### How to Use the Evaluation Function

The `evaluate()` function can be imported and called from your scripts:

```python
from evaluation import evaluate

mean_reward = evaluate(
    actor_critic=model,
    obs_rms=obs_rms,
    env_name="PongNoFrameskip-v4",
    seed=0,
    num_processes=1,
    eval_log_dir=None,
    device="cuda"
)
```

## Environment Setup for Evaluation

Both `enjoy.py` and `evaluation.py` use the same environment creation system as the training code, but with specific configurations for evaluation.

### Environment Setup Process

```mermaid
flowchart TD
    MakeVecEnvs["make_vec_envs()"] --> CreateEnvs["Create environments"]
    CreateEnvs --> VecEnvWrapper["Wrap in VecEnv (DummyVecEnv or SubprocVecEnv)"]
    VecEnvWrapper --> CheckVecNormalize["Apply VecNormalize if needed"]
    CheckVecNormalize --> VecPyTorch["Wrap in VecPyTorch"]
    VecPyTorch --> CheckFrameStack["Apply frame stacking if needed"]
    
    subgraph "Environment Creation Details"
    MakeEnv["make_env()"] --> CheckEnvType["Check environment type"]
    CheckEnvType --> AtariPreprocess["Apply Atari preprocessing if needed"]
    AtariPreprocess --> SetSeed["Set environment seed"]
    SetSeed --> CheckTimeLimit["Handle time limits"]
    CheckTimeLimit --> SetupMonitor["Configure monitoring"]
    SetupMonitor --> TransposeImage["Transpose image if needed"]
    end
    
    MakeVecEnvs --> MakeEnv
```

Sources: [a2c_ppo_acktr/envs.py:35-114](), [a2c_ppo_acktr/envs.py:167-260]()

Key environment setup details:

1. Environments are created using the same `make_vec_envs()` function used during training
2. For evaluation, rendering can be enabled
3. Observation normalization statistics are loaded from the trained model
4. The environment is put in evaluation mode, which disables updates to normalization statistics

### Handling Observation Normalization

For environments that use observation normalization, it's critical to use the same normalization statistics during evaluation as were used during training:

```python
vec_norm = get_vec_normalize(env)
if vec_norm is not None:
    vec_norm.eval()  # Switch to evaluation mode
    vec_norm.obs_rms = obs_rms  # Load the observation statistics
```

Sources: [enjoy.py:56-59](), [evaluation.py:13-16]()

## Visualizing Special Environments

The codebase includes special handling for different environment types:

### Bullet Physics Environments

For PyBullet environments, the camera is automatically configured to follow the agent:

```python
if args.env_name.find('Bullet') > -1:
    if torsoId > -1:
        distance = 5
        yaw = 0
        humanPos, humanOrn = p.getBasePositionAndOrientation(torsoId)
        p.resetDebugVisualizerCamera(distance, yaw, -20, humanPos)
```

Sources: [enjoy.py:70-93]()

## Best Practices

When evaluating trained agents, consider the following best practices:

1. **Use the same environment configuration** as during training (including wrappers and preprocessing)
2. **Use the same observation normalization statistics** that were used during training
3. **Use deterministic action selection** for evaluation (this is the default in both scripts)
4. **Run multiple evaluation episodes** to get reliable performance metrics

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Environment renders incorrectly | Check that the environment supports rendering and any required libraries (like PyBullet) are installed |
| Agent performs poorly | Verify you're loading the correct model and using the same environment configuration as during training |
| Observation normalization issues | Ensure you're loading and using the observation statistics (obs_rms) saved with the model |
| "Model not found" errors | Check the path to the model file and ensure the model was properly saved during training |

## Related Resources

- For training agents, see [Main Training Loop](#2.1)
- For parallel experimentation, see [Parallel Execution](#7.2)
- For visualizing training metrics, see [Visualizing Training Results](#8.2)

---

# Page: Visualizing Training Results

# Visualizing Training Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imgs/ppo_halfcheetah.png](imgs/ppo_halfcheetah.png)
- [imgs/ppo_hopper.png](imgs/ppo_hopper.png)
- [imgs/ppo_reacher.png](imgs/ppo_reacher.png)
- [imgs/ppo_walker.png](imgs/ppo_walker.png)
- [visualize.ipynb](visualize.ipynb)

</details>



This page explains how to visualize and analyze results from training reinforcement learning agents using the PyTorch A2C/PPO/ACKTR/GAIL implementation. These visualizations help you understand agent performance, compare different algorithms, and debug training issues. For information about evaluating trained agents, see [Evaluating Trained Agents](#8.1).

## Log File Structure and Organization

During training, performance metrics are automatically logged to files in a specified directory. The repository uses OpenAI Baselines' Monitor wrapper to collect and record these metrics.

```mermaid
flowchart TD
    subgraph "Training Process"
        Train["main.py Training Loop"]
        Log["Monitor Wrapper"]
        Files["Log Files (.csv or .json)"]
    end
    
    subgraph "Visualization Process"
        Load["Load Results"]
        Process["Process Data"]
        Plot["Generate Plots"]
    end
    
    Train -->|"Records metrics"| Log
    Log -->|"Writes to"| Files
    Files -->|"Input to"| Load
    Load --> Process
    Process --> Plot
```

By default, logs are stored in a `logs/` directory, but you can specify a different path with the `--log-dir` argument when running training. Each experiment creates a separate subfolder.

For experiments with multiple seeds, the naming convention is:
```
<experiment_name>-<seed_number>
```

For example:
- `reacher/ppo-0`
- `reacher/ppo-1`
- `reacher/a2c-0`

Sources: [visualize.ipynb:25-27]()

## Using the Visualization Notebook

The repository includes a Jupyter notebook (`visualize.ipynb`) that provides a simple interface for generating training curves.

### Basic Usage

1. **Set Log Directory**: Specify the path to the directory containing your experiment logs.

```python
LOG_DIRS = 'logs/reacher/'
```

2. **Load Results**: Use the `load_results` function to load all experiment data.

```python
results = pu.load_results(LOG_DIRS)
```

3. **Plot Results**: Generate plots using the `plot_results` function.

```python
fig = pu.plot_results(results, average_group=True, split_fn=lambda _: '', shaded_std=False)
```

Sources: [visualize.ipynb:9-10](), [visualize.ipynb:25-27](), [visualize.ipynb:45](), [visualize.ipynb:67]()

### Visualization Options

The `plot_results` function provides several useful parameters for customizing your visualizations:

| Parameter | Description |
|-----------|-------------|
| `average_group` | When `True`, averages results from multiple seeds of the same experiment |
| `shaded_std` | When `True`, adds shaded area representing standard deviation |
| `split_fn` | Function to determine how to split experiments into separate curves |
| `xaxis` | What to use as x-axis (default: timesteps) |
| `yaxis` | What to use as y-axis (default: reward) |

Sources: [visualize.ipynb:67]()

## Interpreting Training Curves

The visualization typically shows training progress (reward) over time (environment steps):

```mermaid
flowchart TD
    subgraph "Typical Training Curve Interpretation"
        Start["Low Initial Performance"]
        Learning["Learning Phase (Steep Slope)"]
        Convergence["Convergence/Plateau"]
        Instability["Possible Instability"]
    end
    
    Start -->|"As training begins"| Learning
    Learning -->|"Agent improves"| Convergence
    Convergence -.->|"Sometimes"| Instability
```

### Common Patterns to Look For

1. **Learning Rate**: Steeper curves indicate faster learning
2. **Final Performance**: Higher plateaus show better final policies
3. **Stability**: Lower variance (smaller shaded regions) indicates more stable learning
4. **Sample Efficiency**: How quickly the algorithm reaches good performance

Example visualizations from the repository:

- PPO on HalfCheetah: Shows steady improvement
- PPO on Walker: Shows rapid initial improvement followed by stable performance
- PPO on Reacher: Shows quick convergence to optimal policy

Sources: [imgs/ppo_halfcheetah.png](), [imgs/ppo_walker.png](), [imgs/ppo_reacher.png]()

## Comparing Multiple Algorithms or Hyperparameters

One of the most valuable uses of visualization is comparing different algorithms or hyperparameter settings.

### Organizing Experiments for Comparison

To effectively compare multiple approaches, organize your experiments with consistent naming:

```
logs/
├── environment_name/
│   ├── algorithm1-0/
│   ├── algorithm1-1/
│   ├── algorithm2-0/
│   ├── algorithm2-1/
│   └── ...
```

This structure allows the visualization tools to automatically group and average results from the same algorithm with different seeds.

```mermaid
flowchart TD
    subgraph "Experiment Organization for Comparison"
        LogDir["logs/environment_name/"]
        A1S1["algorithm1-0/"]
        A1S2["algorithm1-1/"]
        A2S1["algorithm2-0/"]
        A2S2["algorithm2-1/"]
        
        VisualizeA1["Averaged algorithm1 Curve"]
        VisualizeA2["Averaged algorithm2 Curve"]
        
        ComparisonPlot["Final Comparison Plot"]
    end
    
    LogDir --> A1S1
    LogDir --> A1S2
    LogDir --> A2S1
    LogDir --> A2S2
    
    A1S1 -->|"average_group=True"| VisualizeA1
    A1S2 -->|"average_group=True"| VisualizeA1
    
    A2S1 -->|"average_group=True"| VisualizeA2
    A2S2 -->|"average_group=True"| VisualizeA2
    
    VisualizeA1 --> ComparisonPlot
    VisualizeA2 --> ComparisonPlot
```

Sources: [visualize.ipynb:16-17]()

### Key Comparison Metrics

When comparing algorithms, focus on:

1. **Final Performance**: Which algorithm achieves the highest reward?
2. **Learning Speed**: Which algorithm learns fastest?
3. **Stability**: Which algorithm shows more consistent performance?
4. **Sample Efficiency**: Which algorithm requires fewer environment interactions?

## Advanced Visualization Techniques

### Splitting and Grouping Data

To visualize specific subsets of your experiments, you can customize the `split_fn` parameter:

```python
# Group by algorithm and environment
def custom_split(path):
    parts = path.split('/')
    return f"{parts[-2]}-{parts[-1].split('-')[0]}"

fig = pu.plot_results(results, average_group=True, split_fn=custom_split)
```

### Time Limits Analysis

The visualization notebook includes commented code to examine the effects of time limits on performance:

```python
# Uncomment below to see the effect of the time limits flag
# LOG_DIRS = 'time_limit_logs/reacher'
```

This allows you to analyze how episode termination conditions affect learning.

Sources: [visualize.ipynb:26-27]()

## Troubleshooting Common Visualization Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Empty plots | Log directory incorrect | Verify path to logs |
| Missing data | Training crashed or didn't save | Check training logs |
| High variance | Too few seeds | Run more seeds, use `average_group=True` |
| Pandas warning | Version compatibility | Safe to ignore, version difference in Pandas API |

Sources: [visualize.ipynb:35-42]()

## Integration with TensorBoard (Alternative Approach)

While the repository primarily uses the built-in visualization tool, TensorBoard is also compatible with the logging format:

1. Install TensorBoard: `pip install tensorboard`
2. Convert logs to TensorBoard format (requires custom script)
3. Launch TensorBoard: `tensorboard --logdir=logs/`

TensorBoard provides interactive visualizations with additional features like zooming, value inspection, and multiple metric tracking.

## Conclusion

Effective visualization is crucial for understanding agent performance and making informed decisions about algorithm selection and hyperparameter tuning. The `visualize.ipynb` notebook provides a straightforward way to generate these visualizations, while the flexible logging system allows for comprehensive analysis of training results.

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/utils.py](a2c_ppo_acktr/utils.py)

</details>



This document covers the various utility functions and helper classes used throughout the codebase. These utilities provide common functionality related to environment handling, neural network initialization, learning rate scheduling, and file management. For information about the core algorithms, see [Reinforcement Learning Algorithms](#5).

## Overview of Utility Functions

The utility functions in this codebase are organized into several categories:

1. Environment-related utilities
2. Neural network utilities
3. Optimization utilities
4. File management utilities

The following diagram shows how these utilities fit into the larger system:

```mermaid
graph TD
    subgraph "Utility Functions"
        direction TB
        envUtils["Environment Utilities"]
        nnUtils["Neural Network Utilities"]
        optUtils["Optimization Utilities"]
        fileUtils["File Management Utilities"]
    end
    
    subgraph "Main Components"
        training["Training Loop"]
        envs["Environment System"]
        policy["Policy Models"]
        algo["RL Algorithms"]
    end
    
    envUtils -->|"supports"| envs
    nnUtils -->|"supports"| policy
    optUtils -->|"supports"| algo
    fileUtils -->|"supports"| training
    
    envs -->|"interacts with"| training
    policy -->|"used by"| training
    algo -->|"optimizes"| policy
```

Sources: [a2c_ppo_acktr/utils.py]()

## Environment-related Utilities

These utilities help interact with and manage the environment wrappers in the system.

### get_render_func

The `get_render_func` function retrieves the render function from a potentially nested environment structure:

```mermaid
graph TD
    A["get_render_func(venv)"] -->|"if has envs attribute"| B["return venv.envs[0].render"]
    A -->|"if has venv attribute"| C["get_render_func(venv.venv)"]
    A -->|"if has env attribute"| D["get_render_func(venv.env)"]
    A -->|"otherwise"| E["return None"]
```

This function is used primarily for visualization purposes, such as in `enjoy.py` when rendering trained agents.

Sources: [a2c_ppo_acktr/utils.py:11-19]()

### get_vec_normalize

The `get_vec_normalize` function finds the `VecNormalize` wrapper in a potentially nested environment structure:

```mermaid
graph TD
    A["get_vec_normalize(venv)"] -->|"if is VecNormalize"| B["return venv"]
    A -->|"if has venv attribute"| C["get_vec_normalize(venv.venv)"]
    A -->|"otherwise"| D["return None"]
```

This function is important for accessing the normalization statistics when loading saved models, ensuring that observations and rewards are normalized consistently.

Sources: [a2c_ppo_acktr/utils.py:22-28]()

## Neural Network Utilities

These utilities assist with neural network operations and initialization.

### AddBias Class

The `AddBias` class is a custom PyTorch module that adds a bias term to input tensors:

```mermaid
classDiagram
    class AddBias {
        +__init__(bias)
        +forward(x)
        -_bias: nn.Parameter
    }
    
    nn.Module <|-- AddBias
```

The `AddBias` class handles both 2D inputs (batch, features) and 4D inputs (batch, channels, height, width), making it versatile for different network architectures. It's specifically designed for use in the KFAC optimizer implementation.

Sources: [a2c_ppo_acktr/utils.py:32-43]()

### init Function

The `init` function provides a clean way to initialize neural network modules:

```mermaid
graph LR
    A["init(module, weight_init, bias_init, gain)"] --> B["Apply weight_init to module.weight"]
    A --> C["Apply bias_init to module.bias"]
    A --> D["Return initialized module"]
```

This function is commonly used when creating policy networks to ensure proper weight initialization, which is crucial for effective training.

Sources: [a2c_ppo_acktr/utils.py:53-56]()

## Optimization Utilities

### update_linear_schedule

The `update_linear_schedule` function implements a linear learning rate decay:

```mermaid
graph TD
    A["update_linear_schedule(optimizer, epoch, total_num_epochs, initial_lr)"] --> B["Calculate new learning rate"]
    B --> C["lr = initial_lr - (initial_lr * (epoch / total_num_epochs))"]
    C --> D["Update lr in all optimizer param_groups"]
```

This function is used during training to gradually reduce the learning rate over time, which often helps with convergence and stability.

Sources: [a2c_ppo_acktr/utils.py:46-50]()

## File Management Utilities

### cleanup_log_dir

The `cleanup_log_dir` function manages the log directory for training runs:

```mermaid
graph TD
    A["cleanup_log_dir(log_dir)"] --> B["Try to create log_dir"]
    B -->|"directory already exists"| C["Find all .monitor.csv files"]
    C --> D["Remove all found monitor files"]
    B -->|"directory created"| E["Directory is ready for new logs"]
```

This function ensures that the log directory is available and clean before starting a new training run. It specifically removes monitor CSV files from previous runs to prevent data confusion.

Sources: [a2c_ppo_acktr/utils.py:59-65]()

## Integration with the Codebase

The following diagram shows how these utility functions are integrated with the main components of the codebase:

```mermaid
graph TD
    subgraph "Main Training Flow"
        main["main.py"] --> training["Training Loop"]
        training --> envSetup["Environment Setup"]
        training --> policyInit["Policy Initialization"]
        training --> optSetup["Optimizer Setup"]
        training --> logging["Logging"]
    end
    
    subgraph "Utility Functions"
        get_render_func["get_render_func()"]
        get_vec_normalize["get_vec_normalize()"]
        AddBias["AddBias class"]
        init["init()"]
        update_linear_schedule["update_linear_schedule()"]
        cleanup_log_dir["cleanup_log_dir()"]
    end
    
    envSetup -->|"uses"| get_render_func
    envSetup -->|"uses"| get_vec_normalize
    policyInit -->|"uses"| init
    policyInit -->|"uses"| AddBias
    optSetup -->|"uses"| update_linear_schedule
    logging -->|"uses"| cleanup_log_dir
```

Sources: [a2c_ppo_acktr/utils.py]()

## Usage Examples

| Utility Function | Typical Usage Context | Purpose |
|------------------|------------------------|---------|
| `get_render_func` | Agent visualization in `enjoy.py` | Retrieve the render function to display agent behavior |
| `get_vec_normalize` | Loading saved models | Access normalization statistics for consistent environment interaction |
| `AddBias` | KFAC optimizer implementation | Add bias terms to network outputs in a way that's compatible with KFAC |
| `init` | Policy network creation | Initialize network weights and biases with specified initializers |
| `update_linear_schedule` | During training | Implement learning rate decay for stable optimization |
| `cleanup_log_dir` | Before training starts | Prepare logging directory for new training run |

Sources: [a2c_ppo_acktr/utils.py]()

These utility functions, while simple individually, provide important infrastructure for the reinforcement learning algorithms in this codebase. They handle common tasks that would otherwise require repetitive code throughout the system, promoting code reuse and maintainability.