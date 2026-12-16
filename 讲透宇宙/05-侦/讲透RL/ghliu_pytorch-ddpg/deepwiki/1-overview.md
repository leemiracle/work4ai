<!-- source: DeepWiki mcp.deepwiki.com · repo ghliu/pytorch-ddpg · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [main.py](main.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the PyTorch DDPG repository, which implements the Deep Deterministic Policy Gradient reinforcement learning algorithm. This overview introduces the system architecture, core components, and main workflows. For detailed implementation specifics, see [Core DDPG Components](#3). For setup and usage instructions, see [Getting Started](#2).

## What is DDPG?

Deep Deterministic Policy Gradient (DDPG) is a model-free, off-policy reinforcement learning algorithm designed for continuous action spaces. This repository implements the algorithm described in the [Lillicrap et al. 2015 paper](https://arxiv.org/abs/1509.02971), using PyTorch as the deep learning framework and OpenAI Gym environments for testing.

The algorithm combines the actor-critic approach with deep neural networks and uses experience replay and target networks for stable learning in continuous control tasks.

Sources: [README.rst:1-7]()

## System Architecture

The repository follows a modular architecture with clear separation between algorithmic components, environment interfaces, and evaluation systems:

### High-Level Component Relationships

```mermaid
graph TB
    main["main.py<br/>Training/Testing Orchestrator"]
    ddpg["DDPG<br/>ddpg.py"]
    models["Actor/Critic Networks<br/>model.py"]
    env["NormalizedEnv<br/>normalized_env.py"]
    evaluator["Evaluator<br/>evaluator.py"]
    memory["SequentialMemory<br/>memory.py"]
    noise["OrnsteinUhlenbeck<br/>random_process.py"]
    utils["Utility Functions<br/>util.py"]
    
    main --> ddpg
    main --> env
    main --> evaluator
    ddpg --> models
    ddpg --> memory
    ddpg --> noise
    ddpg --> utils
    env --> gym["OpenAI Gym"]
    
    subgraph "Core Algorithm"
        ddpg
        models
        memory
        noise
    end
    
    subgraph "Environment Interface"
        env
        gym
    end
    
    subgraph "Training Infrastructure"
        main
        evaluator
        utils
    end
```

Sources: [main.py:1-149](), System architecture diagrams

## Core Components

The implementation consists of several key components that work together to implement the DDPG algorithm:

| Component | File | Primary Classes/Functions | Purpose |
|-----------|------|--------------------------|---------|
| Main Controller | `main.py` | `train()`, `test()` | Orchestrates training and testing workflows |
| DDPG Agent | `ddpg.py` | `DDPG` class | Implements core algorithm logic |
| Neural Networks | `model.py` | `Actor`, `Critic` classes | Function approximators for policy and value |
| Environment Wrapper | `normalized_env.py` | `NormalizedEnv` class | Action space normalization |
| Experience Replay | `memory.py` | `SequentialMemory` | Stores and samples past experiences |
| Exploration Noise | `random_process.py` | `OrnsteinUhlenbeck` | Generates exploration noise |
| Performance Monitor | `evaluator.py` | `Evaluator` class | Tracks training progress |
| Utilities | `util.py` | Various helper functions | Tensor operations, model updates |

For detailed documentation of each component, see [Core DDPG Components](#3).

Sources: [main.py:9-12](), System architecture analysis

### Code Entity Mapping

```mermaid
graph TB
    subgraph "main.py Functions"
        train_func["train(num_iterations, agent, env, evaluate, ...)"]
        test_func["test(num_episodes, agent, env, evaluate, ...)"]
        argparse_setup["ArgumentParser setup"]
    end
    
    subgraph "DDPG Agent Interface"
        ddpg_class["DDPG class"]
        select_action["agent.select_action()"]
        observe["agent.observe()"]
        update_policy["agent.update_policy()"]
        random_action["agent.random_action()"]
    end
    
    subgraph "Environment Interface"
        normalized_env["NormalizedEnv(gym.make(args.env))"]
        env_step["env.step(action)"]
        env_reset["env.reset()"]
    end
    
    subgraph "Evaluation System"
        evaluator_class["Evaluator(validate_episodes, validate_steps, ...)"]
        evaluate_func["evaluate(env, policy, debug, visualize)"]
    end
    
    train_func --> select_action
    train_func --> observe
    train_func --> update_policy
    train_func --> random_action
    train_func --> env_step
    train_func --> evaluate_func
    
    test_func --> select_action
    test_func --> evaluate_func
    
    argparse_setup --> normalized_env
    argparse_setup --> ddpg_class
    argparse_setup --> evaluator_class
```

Sources: [main.py:16-86](), [main.py:135-137]()

## Training and Testing Workflows

The system supports two primary modes of operation controlled by the `--mode` command-line argument:

### Training Workflow

The training process follows this sequence:

1. **Environment Setup**: Creates `NormalizedEnv` wrapper around OpenAI Gym environment
2. **Agent Initialization**: Instantiates `DDPG` agent with network architectures
3. **Warmup Phase**: Collects initial experiences using random actions (`args.warmup` steps)
4. **Training Loop**: Alternates between environment interaction and policy updates
5. **Periodic Evaluation**: Validates performance every `args.validate_steps` steps
6. **Model Persistence**: Saves intermediate and final models

### Testing Workflow  

The testing process:

1. **Model Loading**: Loads trained weights from specified checkpoint
2. **Evaluation Mode**: Sets agent to non-training mode with no exploration
3. **Performance Assessment**: Runs multiple episodes to measure final performance

```mermaid
flowchart TD
    start["Script Start"] --> parse["Parse Command Line<br/>args = parser.parse_args()"]
    parse --> mode_check{"`args.mode`"}
    
    mode_check -->|"'train'"| setup_train["Setup Training<br/>agent = DDPG(...)<br/>evaluate = Evaluator(...)"]
    mode_check -->|"'test'"| setup_test["Setup Testing<br/>agent.load_weights(args.resume)"]
    
    setup_train --> train_loop["train(args.train_iter, agent, env, ...)"]
    setup_test --> test_loop["test(args.validate_episodes, agent, env, ...)"]
    
    train_loop --> warmup{"`step <= args.warmup`"}
    warmup -->|"True"| random_act["action = agent.random_action()"]
    warmup -->|"False"| policy_act["action = agent.select_action(obs)"]
    
    random_act --> env_step["obs2, reward, done, info = env.step(action)"]
    policy_act --> env_step
    
    env_step --> observe["agent.observe(reward, obs2, done)"]
    observe --> update_check{"`step > args.warmup`"}
    update_check -->|"True"| policy_update["agent.update_policy()"]
    update_check -->|"False"| validate_check
    policy_update --> validate_check{"`step % validate_steps == 0`"}
    
    validate_check -->|"True"| validation["evaluate(env, policy, ...)"]
    validate_check -->|"False"| continue_check
    validation --> continue_check{"`step < num_iterations`"}
    
    continue_check -->|"True"| warmup
    continue_check -->|"False"| save_final["agent.save_model(output)"]
    
    test_loop --> test_episode["Run Test Episodes"]
    test_episode --> results["Display Results"]
    
    save_final --> end_script["End"]
    results --> end_script
```

Sources: [main.py:16-75](), [main.py:76-86](), [main.py:139-148]()

## Key Features

This implementation provides several notable features:

- **Continuous Action Spaces**: Designed for environments with continuous control (e.g., `Pendulum-v0`, `MountainCarContinuous-v0`)
- **Experience Replay**: Uses `SequentialMemory` for storing and sampling past experiences
- **Target Networks**: Implements soft updates for stable learning via `tau` parameter
- **Action Space Normalization**: `NormalizedEnv` wrapper ensures actions are properly scaled
- **Exploration Strategy**: Ornstein-Uhlenbeck noise process for temporally correlated exploration
- **Performance Monitoring**: Built-in evaluation system with plot generation
- **Model Persistence**: Automatic saving of actor/critic networks during training
- **GPU Support**: CUDA-compatible tensor operations through PyTorch

The system is configurable through extensive command-line arguments covering network architectures, hyperparameters, and training settings. For complete configuration options, see [Getting Started](#2).

Sources: [main.py:90-119](), [README.rst:17-42]()

---

