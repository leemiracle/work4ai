<!-- source: DeepWiki mcp.deepwiki.com · repo vmayoral/basic_reinforcement_learning · page 4 Implementation Guide · fetched 2026-12-07 -->

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial11/code/enjoy_mountaincar_continuous_ppo1.py](tutorial11/code/enjoy_mountaincar_continuous_ppo1.py)
- [tutorial11/code/random_pendulum.py](tutorial11/code/random_pendulum.py)
- [tutorial11/code/train_mountaincar_continuous_ppo1.py](tutorial11/code/train_mountaincar_continuous_ppo1.py)
- [tutorial12/code/train_pendulum_pg.py](tutorial12/code/train_pendulum_pg.py)
- [tutorial14/code/benchmark_mountaincar.sh](tutorial14/code/benchmark_mountaincar.sh)
- [tutorial14/code/benchmark_pendulum.sh](tutorial14/code/benchmark_pendulum.sh)
- [tutorial14/code/train_ddpg.py](tutorial14/code/train_ddpg.py)
- [tutorial14/code/train_deepqnaf.py](tutorial14/code/train_deepqnaf.py)
- [tutorial14/code/train_ppo1.py](tutorial14/code/train_ppo1.py)
- [tutorial14/code/train_ppo2.py](tutorial14/code/train_ppo2.py)
- [tutorial14/code/train_trpo.py](tutorial14/code/train_trpo.py)
- [tutorial14/code/train_vpg.py](tutorial14/code/train_vpg.py)

</details>



This document provides practical guidance for implementing, training, and evaluating reinforcement learning algorithms in this repository. It covers the training scripts, environment setup, and benchmarking tools necessary to run experiments and compare algorithm performance.

For theoretical background on the algorithms themselves, see [Core Algorithms](#2). For step-by-step learning tutorials, see [Tutorials](#3). For robotics-specific implementation details, see [Robotics Integration](#5).

## Training Scripts

The repository provides standardized training scripts for each major RL algorithm, designed to work with OpenAI Gym environments and the OpenAI Baselines library. All training scripts follow a consistent pattern of command-line argument parsing, environment creation, and algorithm-specific configuration.

### Script Architecture

```mermaid
graph TD
    subgraph "Training Script Pattern"
        ARG["argparse.ArgumentParser()"]
        ENV["gym.make(environment)"]
        ALG["Algorithm-specific setup"]
        TRAIN["Training loop"]
        LOG["Logging & model saving"]
    end
    
    subgraph "Common Arguments"
        ENV_ARG["--environment"]
        TIME_ARG["--num_timesteps"] 
        SEED_ARG["--seed"]
    end
    
    subgraph "Algorithm Implementations"
        VPG_SCRIPT["train_vpg.py"]
        PPO1_SCRIPT["train_ppo1.py"]
        PPO2_SCRIPT["train_ppo2.py"]
        DDPG_SCRIPT["train_ddpg.py"]
        TRPO_SCRIPT["train_trpo.py"]
    end
    
    ARG --> ENV_ARG
    ARG --> TIME_ARG
    ARG --> SEED_ARG
    
    ENV_ARG --> ENV
    ENV --> ALG
    ALG --> TRAIN
    TRAIN --> LOG
    
    VPG_SCRIPT --> ARG
    PPO1_SCRIPT --> ARG
    PPO2_SCRIPT --> ARG
    DDPG_SCRIPT --> ARG
    TRPO_SCRIPT --> ARG
```

Sources: [tutorial14/code/train_vpg.py:6-10](), [tutorial14/code/train_ppo1.py:6-10](), [tutorial14/code/train_ppo2.py:11-16](), [tutorial14/code/train_ddpg.py:17-26](), [tutorial14/code/train_trpo.py:12-17]()

### Policy Gradient Methods

The policy gradient training scripts utilize the OpenAI Baselines implementations with consistent interfaces:

**Vanilla Policy Gradient (VPG)**
- Script: `train_vpg.py`
- Uses `baselines.vpg` module with `PolicyEstimator` and `ValueEstimator` classes
- Configuration: [tutorial14/code/train_vpg.py:16-17]()
- Training call: [tutorial14/code/train_vpg.py:21-25]()

**Proximal Policy Optimization (PPO1)**
- Script: `train_ppo1.py` 
- Uses `baselines.ppo1.mlp_policy.MlpPolicy` and `pposgd_simple.learn`
- Policy function factory: [tutorial14/code/train_ppo1.py:17-19]()
- Training configuration: [tutorial14/code/train_ppo1.py:20-34]()

**Proximal Policy Optimization (PPO2)**
- Script: `train_ppo2.py`
- Uses vectorized environments with `DummyVecEnv` and `VecNormalize`
- Environment setup: [tutorial14/code/train_ppo2.py:24-32]()
- Training call: [tutorial14/code/train_ppo2.py:36-42]()

### Actor-Critic Methods

**Deep Deterministic Policy Gradients (DDPG)**
- Script: `train_ddpg.py`
- Complex configuration with noise types and MPI support
- Memory buffer: [tutorial14/code/train_ddpg.py:94]()
- Actor/Critic models: [tutorial14/code/train_ddpg.py:95-96]()
- Training call: [tutorial14/code/train_ddpg.py:117-141]()

**Trust Region Policy Optimization (TRPO)**
- Script: `train_trpo.py`
- Uses MPI for distributed training
- Policy function: [tutorial14/code/train_trpo.py:32-34]()
- Training call: [tutorial14/code/train_trpo.py:40-46]()

### Output Directory Structure

All training scripts save outputs to `/tmp/experiments/{environment}/{algorithm}/` with the following structure:

| Directory | Contents |
|-----------|----------|
| `/tmp/experiments/` | Root experiments directory |
| `/{environment}/` | Environment-specific subdirectory |
| `/{algorithm}/` | Algorithm-specific results |
| `/models/` | Saved model checkpoints |
| `/logs/` | Tensorboard logs |

Sources: [tutorial14/code/train_vpg.py:25](), [tutorial14/code/train_ppo1.py:34](), [tutorial14/code/train_ppo2.py:42]()

## Environments

The repository supports multiple environment types through standardized interfaces, primarily using OpenAI Gym environments with some custom cellular world implementations.

### Environment Types and Usage

```mermaid
graph LR
    subgraph "Environment Categories"
        CONTINUOUS["Continuous Control"]
        DISCRETE["Discrete Control"]
        CUSTOM["Custom Environments"]
    end
    
    subgraph "Continuous Environments"
        MOUNTAIN["MountainCarContinuous-v0"]
        PENDULUM["Pendulum-v0"]
    end
    
    subgraph "Algorithm Compatibility"
        POLICY_METHODS["Policy Gradient Methods"]
        VALUE_METHODS["Value-Based Methods"]
        ACTOR_CRITIC["Actor-Critic Methods"]
    end
    
    CONTINUOUS --> MOUNTAIN
    CONTINUOUS --> PENDULUM
    
    MOUNTAIN --> POLICY_METHODS
    PENDULUM --> POLICY_METHODS
    MOUNTAIN --> ACTOR_CRITIC
    PENDULUM --> ACTOR_CRITIC
    
    POLICY_METHODS --> VPG_ALG["vpg.learn()"]
    POLICY_METHODS --> PPO_ALG["pposgd_simple.learn()"]
    ACTOR_CRITIC --> DDPG_ALG["training.train()"]
```

Sources: [tutorial14/code/train_vpg.py:8](), [tutorial14/code/train_ppo1.py:8](), [tutorial12/code/train_pendulum_pg.py:5]()

### Environment Configuration

**Default Environment Settings**
- Most scripts default to `MountainCarContinuous-v0`
- Default timesteps: 10,000 (configurable via `--num_timesteps`)
- Environment creation: [tutorial14/code/train_ppo1.py:12]()

**Environment Validation**
Some scripts include environment validation for continuous spaces:
- Observation space check: [tutorial14/code/train_deepqnaf.py:18-19]()
- Action space check: [tutorial14/code/train_deepqnaf.py:20-21]()

**Environment Wrapping**
PPO2 uses vectorized and normalized environments:
- Vectorization: [tutorial14/code/train_ppo2.py:31]()
- Normalization: [tutorial14/code/train_ppo2.py:32]()
- Monitoring: [tutorial14/code/train_ppo2.py:27]()

## Evaluation and Benchmarking

The repository provides comprehensive evaluation and benchmarking tools to assess algorithm performance and compare different approaches.

### Evaluation Scripts

**Model Loading and Evaluation**
The `enjoy_*` scripts demonstrate trained model evaluation:
- Model restoration: [tutorial11/code/enjoy_mountaincar_continuous_ppo1.py:20]()
- Policy definition: [tutorial11/code/enjoy_mountaincar_continuous_ppo1.py:8-10]()
- Evaluation loop: [tutorial11/code/enjoy_mountaincar_continuous_ppo1.py:24-31]()

**Random Baseline Testing**
Simple random policy evaluation for comparison:
- Random action sampling: [tutorial11/code/random_pendulum.py:9]()
- Episode reward tracking: [tutorial11/code/random_pendulum.py:6,11]()

### Benchmark Infrastructure

```mermaid
graph TD
    subgraph "Benchmark Execution"
        BENCH_SCRIPT["benchmark_*.sh"]
        ENV_VAR["ENVIRONMENT variable"]
        TIME_VAR["TIMESTEPS variable"]
        ALGO_LIST["Algorithm list"]
    end
    
    subgraph "Supported Algorithms"
        PPO1_BENCH["train_ppo1.py"]
        VPG_BENCH["train_vpg.py"]
        PPO2_BENCH["train_ppo2.py"]
        TRPO_BENCH["train_trpo.py"]
        DDPG_BENCH["train_ddpg.py"]
    end
    
    subgraph "Benchmark Environments"
        MOUNTAIN_BENCH["MountainCarContinuous-v0"]
        PENDULUM_BENCH["Pendulum-v0"]
    end
    
    BENCH_SCRIPT --> ENV_VAR
    BENCH_SCRIPT --> TIME_VAR
    BENCH_SCRIPT --> ALGO_LIST
    
    ALGO_LIST --> PPO1_BENCH
    ALGO_LIST --> VPG_BENCH
    ALGO_LIST --> PPO2_BENCH
    ALGO_LIST --> TRPO_BENCH
    ALGO_LIST --> DDPG_BENCH
    
    ENV_VAR --> MOUNTAIN_BENCH
    ENV_VAR --> PENDULUM_BENCH
```

Sources: [tutorial14/code/benchmark_mountaincar.sh:1-15](), [tutorial14/code/benchmark_pendulum.sh:1-15]()

### Benchmark Configuration

**Mountain Car Benchmark**
- Environment: `MountainCarContinuous-v0`
- Timesteps: 100,000
- Algorithms: PPO1, VPG, PPO2, TRPO, DDPG
- Execution: [tutorial14/code/benchmark_mountaincar.sh:4-14]()

**Pendulum Benchmark** 
- Environment: `Pendulum-v0`
- Timesteps: 100,000
- Same algorithm suite as Mountain Car
- Execution: [tutorial14/code/benchmark_pendulum.sh:4-14]()

### Performance Monitoring

**Logging Integration**
- Tensorboard logging enabled by default
- Logger configuration: [tutorial14/code/train_ppo2.py:26]()
- Benchmark monitoring: [tutorial14/code/train_ppo2.py:27]()

**Model Checkpointing**
- Automatic model saving during training
- Checkpoint naming: [tutorial14/code/train_ppo1.py:33]()
- Output directory specification: [tutorial14/code/train_ddpg.py:141]()

## Running Experiments

### Basic Training

To train a single algorithm:
```bash
python3 train_ppo1.py --environment MountainCarContinuous-v0 --num_timesteps 10000
```

### Benchmarking Multiple Algorithms

To run comprehensive benchmarks:
```bash
./benchmark_mountaincar.sh  # For Mountain Car environment
./benchmark_pendulum.sh     # For Pendulum environment
```

### Evaluation

To evaluate a trained model:
```bash
python3 enjoy_mountaincar_continuous_ppo1.py
```

The evaluation scripts automatically load saved models and run episodes with rendering enabled for visual assessment.

Sources: [tutorial14/code/benchmark_mountaincar.sh:6-14](), [tutorial11/code/enjoy_mountaincar_continuous_ppo1.py:24-31]()

---

