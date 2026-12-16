<!-- source: DeepWiki mcp.deepwiki.com · repo alex-petrenko/sample-factory · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [setup.py](setup.py)

</details>



This document provides an overview of Sample Factory and guides you through the essential steps to begin training reinforcement learning agents. It covers the basic workflow, system requirements, and fundamental usage patterns to get you productive quickly.

For detailed installation instructions, see [Installation and Setup](#2.1). For a comprehensive step-by-step tutorial, see [Quick Start Tutorial](#2.2). For understanding the underlying architecture, see [Core Architecture](#3).

## What is Sample Factory?

Sample Factory is a high-throughput reinforcement learning framework designed for efficient training of policy gradient agents, particularly PPO (Proximal Policy Optimization). It achieves exceptional performance through its distributed architecture that separates environment sampling, policy inference, and learning into parallel processes.

**Core Workflow: User Commands to Training Pipeline**

```mermaid
graph TD
    User["👤 User"] --> CMD["🖥️ Command Line Interface"]
    CMD --> TrainScript["📄 train_*.py scripts"]
    CMD --> EnjoyScript["📄 enjoy_*.py scripts"] 
    CMD --> EvalScript["📄 fast_eval_*.py scripts"]
    
    TrainScript --> ParseArgs["🔧 arguments.py"]
    ParseArgs --> RunRL["⚙️ run_rl()"]
    RunRL --> Runner["🎯 Runner"]
    
    Runner --> Sampler["🎲 sampling workers"]
    Runner --> Learner["🧠 learner workers"] 
    Runner --> Batcher["📦 batcher workers"]
    
    Sampler --> Envs["🎮 Environments"]
    Learner --> Models["🤖 Neural Networks"]
    
    EnjoyScript --> EvalAPI["📊 EvalSamplingAPI"]
    EvalScript --> EvalAPI
    EvalAPI --> Envs
    
    subgraph "Core Framework"
        RunRL
        Runner  
        Sampler
        Learner
        Batcher
    end
    
    subgraph "User Interface"
        TrainScript
        EnjoyScript
        EvalScript
    end
```

Sources: [README.md:79-111](), [setup.py:41-95]()

## System Requirements

Sample Factory supports Linux and macOS environments. Windows is not currently supported. The framework requires Python 3.8 or later and has been tested across various hardware configurations from single CPU machines to multi-GPU clusters.

**Dependencies and Installation Options**

| Component | Installation Command | Purpose |
|-----------|---------------------|---------|
| Core Framework | `pip install sample-factory` | Basic RL training capabilities |
| Atari Environments | `pip install sample-factory[atari]` | Classic arcade game environments |
| Mujoco Environments | `pip install sample-factory[mujoco]` | Physics simulation environments |
| VizDoom Environments | `pip install sample-factory[vizdoom]` | 3D FPS game environments |
| NetHack Environment | `pip install sample-factory[nethack]` | Text-based dungeon crawler |
| Development Tools | `pip install sample-factory[dev]` | Testing, formatting, documentation |

Sources: [setup.py:56-95](), [README.md:70-78]()

## Basic Usage Pattern

Sample Factory follows a consistent command-line interface pattern across all supported environments. The framework uses a modular approach where environment-specific scripts handle setup while the core framework manages training.

**Command Structure Mapping**

```mermaid
graph LR
    subgraph "User Commands"
        TrainCmd["python -m sf_examples.ENV.train_ENV"]
        EnjoyCmd["python -m sf_examples.ENV.enjoy_ENV"] 
        EvalCmd["python -m sf_examples.ENV.fast_eval_ENV"]
    end
    
    subgraph "Script Modules"
        TrainModule["sf_examples/ENV/train_ENV.py"]
        EnjoyModule["sf_examples/ENV/enjoy_ENV.py"]
        EvalModule["sf_examples/ENV/fast_eval_ENV.py"]
    end
    
    subgraph "Core Functions"
        RunRL["sample_factory.train()"]
        EvalAPI["sample_factory.enjoy()"]
        FastEval["sample_factory.evaluate()"]
    end
    
    subgraph "Configuration"
        ArgParser["add_extra_params_func()"]
        EnvRegistry["register_env()"]
        ModelRegistry["register_model()"]
    end
    
    TrainCmd --> TrainModule
    EnjoyCmd --> EnjoyModule
    EvalCmd --> EvalModule
    
    TrainModule --> RunRL
    EnjoyModule --> EvalAPI
    EvalModule --> FastEval
    
    TrainModule --> ArgParser
    TrainModule --> EnvRegistry
    TrainModule --> ModelRegistry
```

Sources: [README.md:81-101](), [sf_examples structure referenced in setup.py:92]()

## Essential Training Workflow

The typical Sample Factory workflow involves three main phases: training, evaluation, and monitoring. Each phase uses specific command patterns and produces distinct outputs.

**Training Session Lifecycle**

```mermaid
sequenceDiagram
    participant User
    participant TrainScript as "train_*.py"
    participant Runner
    participant Workers as "Sampling/Learning Workers"
    participant Storage as "Checkpoints & Logs"
    
    User->>TrainScript: "python -m sf_examples.ENV.train_ENV --env=ENV_NAME --experiment=EXP_NAME"
    TrainScript->>Runner: "Initialize training components"
    Runner->>Workers: "Start parallel processes"
    
    loop Training Loop
        Workers->>Workers: "Environment interaction & learning"
        Workers->>Storage: "Save periodic checkpoints"
        Workers->>Storage: "Log training metrics"
    end
    
    User->>TrainScript: "Ctrl+C (stop training)"
    TrainScript->>Storage: "Save final checkpoint"
    
    User->>TrainScript: "python -m sf_examples.ENV.enjoy_ENV --experiment=EXP_NAME"
    TrainScript->>Storage: "Load trained model"
    TrainScript->>User: "Visualize agent performance"
```

Sources: [README.md:81-94](), [README.md:103-108]()

## Common Parameters and Configuration

Sample Factory uses a hierarchical configuration system where command-line arguments override default values. Key parameters control training behavior, resource allocation, and experiment organization.

**Essential Configuration Parameters**

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `--env` | Environment identifier | `mujoco_ant`, `doom_basic` |
| `--experiment` | Experiment name for organization | `Ant_v1`, `DoomBasic_test` |
| `--train_dir` | Directory for checkpoints and logs | `./train_dir`, `./experiments` |
| `--num_workers` | Number of sampling processes | `16`, `32` |
| `--num_envs_per_worker` | Environments per worker process | `2`, `10` |
| `--train_for_env_steps` | Total environment interactions | `1000000`, `10000000` |

Sources: [README.md:84-100]()

## Monitoring and Evaluation

Sample Factory provides built-in monitoring through Tensorboard and optional WandB integration. The framework automatically logs training metrics and supports custom metric collection.

```bash
# Monitor training progress
tensorboard --logdir=./train_dir

# Evaluate trained agent with visualization  
python -m sf_examples.mujoco.enjoy_mujoco --env=mujoco_ant --experiment=Ant --train_dir=./train_dir

# Fast evaluation without rendering
python -m sf_examples.mujoco.fast_eval_mujoco --env=mujoco_ant --experiment=Ant --train_dir=./train_dir
```

Sources: [README.md:103-108]()

## Next Steps

Once you have Sample Factory installed, proceed to:

- [Installation and Setup](#2.1) for detailed installation instructions and environment-specific setup
- [Quick Start Tutorial](#2.2) for a hands-on walkthrough of training your first agent
- [Environment Integration](#5) to learn about supported environments and how to add custom ones
- [Configuration](#7) for comprehensive parameter tuning and advanced configuration options

The framework is designed to be extensible, allowing you to integrate custom environments, models, and training algorithms while leveraging the high-performance distributed training infrastructure.

Sources: [README.md:110-111](), [mkdocs.yml:120-184]()

---

