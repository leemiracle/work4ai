<!-- source: DeepWiki mcp.deepwiki.com · repo hanruihua/rl_rvo_nav · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the `rl_rvo_nav` repository, which implements a reinforcement learning system for distributed multi-robot navigation using Reciprocal Velocity Obstacle (RVO) shaped rewards. The system trains neural network policies through a two-stage PPO (Proximal Policy Optimization) approach to enable multiple robots to navigate to their goals while avoiding collisions in shared environments.

The repository serves as the implementation for the paper "Reinforcement Learned Distributed Multi-Robot Navigation with Reciprocal Velocity Obstacle Shaped Rewards" published in IEEE Robotics and Automation Letters. For detailed training procedures, see [Training System](#3). For policy architecture specifics, see [Policy Architecture](#4). For environment configuration and testing, see [Environment System](#5) and [Policy Testing and Evaluation](#6).

## System Architecture

The system consists of five interconnected subsystems that handle training, evaluation, environment simulation, policy execution, and configuration management:

```mermaid
graph TB
    subgraph "Training Subsystem"
        train_process_s1["train_process_s1.py"]
        train_process["train_process.py"]
        multi_ppo["multi_ppo"]
    end
    
    subgraph "Policy Subsystem"
        rnn_ac["rnn_ac"]
        rnn_Reader["rnn_Reader"]
        GaussianActor["GaussianActor"]
        Critic["Critic"]
    end
    
    subgraph "Environment Subsystem"
        mrnav["mrnav"]
        ir_gym["ir_gym"]
        rvo_inter["rvo_inter"]
        reciprocal_vel_obs["reciprocal_vel_obs"]
    end
    
    subgraph "Evaluation Subsystem"
        policy_test["policy_test.py"]
        policy_test_pre_train["policy_test_pre_train.py"]
        post_train["post_train"]
    end
    
    subgraph "Configuration Subsystem"
        train_world_yaml["train_world.yaml"]
        test_world_configs["test_world*.yaml"]
        model_save["model_save/"]
    end
    
    train_process_s1 --> multi_ppo
    train_process --> multi_ppo
    multi_ppo --> rnn_ac
    multi_ppo --> mrnav
    
    rnn_ac --> rnn_Reader
    rnn_ac --> GaussianActor
    rnn_ac --> Critic
    
    mrnav --> ir_gym
    ir_gym --> rvo_inter
    rvo_inter --> reciprocal_vel_obs
    
    policy_test --> post_train
    policy_test_pre_train --> post_train
    post_train --> mrnav
    post_train --> rnn_ac
    
    train_world_yaml --> mrnav
    test_world_configs --> mrnav
    multi_ppo --> model_save
    model_save --> post_train
```

Sources: [README.md:1-111](), [train_process.py](), [train_process_s1.py](), [policy_test.py](), [policy_test_pre_train.py]()

## Core Components

### Training System
The training system implements a two-stage progressive learning approach where robots first learn basic navigation in simpler 4-robot scenarios, then advance to more complex 10-robot environments. The `multi_ppo` class handles distributed PPO training with experience replay and policy optimization.

### Policy Architecture
The system uses an RNN-based actor-critic architecture implemented in the `rnn_ac` class. The `rnn_Reader` processes sequential observations from multiple robots, while `GaussianActor` and `Critic` networks generate actions and estimate state values respectively.

### Environment System
Multi-robot navigation is simulated through the `mrnav` Gym environment wrapper, which integrates with `ir_gym` for core simulation and `rvo_inter` for collision avoidance. The `reciprocal_vel_obs` module implements the RVO algorithm for reward shaping.

### Evaluation System
Policy testing is handled by `policy_test.py` for custom models and `policy_test_pre_train.py` for provided pre-trained models. The `post_train` module manages test execution and result collection.

Sources: [README.md:42-85]()

## Training and Evaluation Pipeline

The system follows a structured pipeline from configuration through training to evaluation:

```mermaid
graph LR
    subgraph "Stage 1 Training"
        s1_config["train_world.yaml<br/>4 robots, circle"]
        s1_train["train_process_s1.py"]
        s1_output["model_save/<br/>stage1_checkpoints"]
    end
    
    subgraph "Stage 2 Training"
        s2_config["train_world.yaml<br/>10 robots, circle"]
        s2_train["train_process.py<br/>--con_train"]
        s2_output["model_save/<br/>final_checkpoints"]
    end
    
    subgraph "Evaluation"
        test_configs["test_world.yaml<br/>test_world_lines.yaml<br/>test_world_dyna_obs.yaml"]
        custom_test["policy_test.py"]
        pretrain_test["policy_test_pre_train.py"]
        results["Results & Metrics"]
    end
    
    s1_config --> s1_train
    s1_train --> s1_output
    s1_output --> s2_train
    s2_config --> s2_train
    s2_train --> s2_output
    
    s2_output --> custom_test
    test_configs --> custom_test
    test_configs --> pretrain_test
    custom_test --> results
    pretrain_test --> results
```

The training pipeline supports curriculum learning through progressive complexity increase. Stage 1 uses 4 robots in circle scenarios, while Stage 2 continues training with 10 robots. The `--con_train` flag enables model loading for continued training between stages.

Sources: [README.md:42-67]()

## Technology Stack and Dependencies

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| Deep Learning | PyTorch | >= 1.6.0 | Neural network training and inference |
| Environment | OpenAI Gym | - | Standardized RL environment interface |
| Simulation | intelligent-robot-simulator | v2.5 | Physics simulation and rendering |
| Language | Python | >= 3.8 | Core implementation language |
| Algorithm | PPO | Custom | Reinforcement learning algorithm |
| Architecture | RNN Actor-Critic | Custom | Policy network architecture |

The system requires the specific v2.5 branch of the `intelligent-robot-simulator` for compatibility. Installation is automated through the `setup.sh` script, which handles dependency management and environment configuration.

The codebase supports both Ubuntu (18.04, 20.04) and Windows (10, 11) platforms, with GPU acceleration available through the `--use_gpu` training flag.

Sources: [README.md:17-40](), [setup.sh]()

---

