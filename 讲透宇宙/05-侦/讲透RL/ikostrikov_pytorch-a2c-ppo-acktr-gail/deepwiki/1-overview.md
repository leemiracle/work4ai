<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a2c-ppo-acktr-gail · page 1 Overview · fetched 2026-12-07 -->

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

