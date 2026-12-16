<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Contra-PPO-pytorch · page 4 Usage Guide · fetched 2026-12-07 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [test.py](test.py)
- [train.py](train.py)

</details>



This document provides practical instructions for using the Contra-PPO-pytorch system to train and test PPO agents. It covers the primary workflows, command-line interfaces, and configuration options needed to operate the system effectively.

For detailed environment setup instructions, see [Environment Setup](#2.1). For in-depth technical details about the training pipeline, see [Training Pipeline](#3.3). For information about generated artifacts, see [Artifacts & Output](#5).

## Overview

The system provides two primary execution modes through Python scripts:

| Mode | Script | Purpose |
|------|--------|---------|
| Training | `train.py` | Train a PPO agent on specified game level |
| Testing | `test.py` | Evaluate a trained model and generate performance video |

Both scripts support command-line arguments for configuration and can be executed within Docker containers for consistent environments.

## Basic Usage Patterns

### Training Workflow

The training workflow involves running the `train.py` script with appropriate parameters:

```bash
python train.py --level 1 --lr 1e-4
```

**Training Usage Workflow**
```mermaid
graph LR
    START["Start Training"] --> ARGS["Parse Arguments"]
    ARGS --> ENV["Initialize MultipleEnvironments"]
    ENV --> MODEL["Create PPO Model"]
    MODEL --> PROCESS["Launch Test Process"]
    PROCESS --> LOOP["Training Loop"]
    LOOP --> SAVE["Save Model Checkpoint"]
    SAVE --> LOOP
    LOOP --> END["Training Complete"]
```

### Testing Workflow

The testing workflow evaluates a trained model and generates video output:

```bash
python test.py --level 1
```

**Testing Usage Workflow**
```mermaid
graph LR
    START["Start Testing"] --> ARGS["Parse Arguments"]
    ARGS --> ENV["Create Test Environment"]
    ENV --> LOAD["Load Trained Model"]
    LOAD --> EVAL["Evaluation Loop"]
    EVAL --> VIDEO["Generate MP4 Video"]
    VIDEO --> END["Testing Complete"]
```

Sources: [README.md:19-24](), [test.py:1-51](), [train.py:1-153]()

## Command Line Interface

### Training Parameters

The `train.py` script accepts multiple configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--level` | int | 1 | Game level to train on |
| `--lr` | float | 1e-4 | Learning rate for optimizer |
| `--gamma` | float | 0.9 | Discount factor for rewards |
| `--tau` | float | 1.0 | Parameter for GAE calculation |
| `--beta` | float | 0.01 | Entropy coefficient |
| `--epsilon` | float | 0.2 | Clipped surrogate objective parameter |
| `--batch_size` | int | 128 | Training batch size |
| `--num_epochs` | int | 10 | Training epochs per update |
| `--num_local_steps` | int | 128 | Steps before model update |
| `--num_processes` | int | 32 | Number of parallel environments |
| `--save_interval` | int | 200 | Episodes between model saves |

### Testing Parameters

The `test.py` script uses a simpler parameter set:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--level` | int | 1 | Game level to test |
| `--saved_path` | str | "trained_models" | Directory containing saved models |
| `--output_path` | str | "output" | Directory for output videos |

**Command Line Argument Processing**
```mermaid
graph TD
    CLI["Command Line Input"] --> PARSER["argparse.ArgumentParser"]
    PARSER --> TRAIN_ARGS["Training Arguments"]
    PARSER --> TEST_ARGS["Testing Arguments"]
    
    TRAIN_ARGS --> LEVEL["--level"]
    TRAIN_ARGS --> LR["--lr"]
    TRAIN_ARGS --> GAMMA["--gamma"]
    TRAIN_ARGS --> PROCESSES["--num_processes"]
    TRAIN_ARGS --> SAVE_INT["--save_interval"]
    
    TEST_ARGS --> TEST_LEVEL["--level"]
    TEST_ARGS --> SAVED_PATH["--saved_path"]
    TEST_ARGS --> OUTPUT_PATH["--output_path"]
```

Sources: [train.py:20-42](), [test.py:12-19]()

## Execution Modes

### Direct Python Execution

Both scripts can be executed directly in environments with proper dependencies:

```bash
# Training example
python train.py --level 1 --lr 1e-4 --num_processes 16

# Testing example  
python test.py --level 1 --saved_path trained_models --output_path output
```

### Docker Execution

For consistent environments, use the provided Docker container:

```bash
# Build Docker image
sudo docker build --network=host -t ppo .

# Run container with GPU support
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Contra-PPO-pytorch:/Contra-PPO-pytorch --gpus device=0 ppo

# Execute scripts within container
python train.py --level 1 --lr 1e-4
python test.py --level 1
```

**Docker Execution Flow**
```mermaid
graph TD
    BUILD["docker build -t ppo ."] --> IMAGE["PPO Docker Image"]
    IMAGE --> RUN["docker run --runtime=nvidia"]
    RUN --> CONTAINER["Running Container"]
    CONTAINER --> TRAIN_SCRIPT["python train.py"]
    CONTAINER --> TEST_SCRIPT["python test.py"]
    TRAIN_SCRIPT --> MODELS["trained_models/"]
    TEST_SCRIPT --> VIDEOS["output/video_*.mp4"]
```

Sources: [README.md:26-42]()

## File System Integration

### Model Persistence

Training automatically saves model checkpoints to the `trained_models/` directory:

- **Filename pattern**: `ppo_contra_level{level_number}`
- **Save frequency**: Every 200 episodes (configurable via `--save_interval`)
- **Format**: PyTorch state dictionary

### Video Output

Testing generates performance videos in the `output/` directory:

- **Filename pattern**: `video_{level_number}.mp4`
- **Content**: Agent gameplay recording
- **Purpose**: Visual evaluation of model performance

**File System Usage Pattern**
```mermaid
graph LR
    subgraph "Input Files"
        TRAIN_PY["train.py"]
        TEST_PY["test.py"]
        CONFIG["Command Line Args"]
    end
    
    subgraph "Runtime Artifacts"
        MODELS["trained_models/ppo_contra_level1"]
        LOGS["tensorboard/ppo_contra/"]
        VIDEOS["output/video_1.mp4"]
    end
    
    TRAIN_PY --> MODELS
    TRAIN_PY --> LOGS
    TEST_PY --> VIDEOS
    CONFIG --> TRAIN_PY
    CONFIG --> TEST_PY
    MODELS --> TEST_PY
```

Sources: [train.py:71-73](), [test.py:24-31](), [README.md:23-24]()

## Process Management

### Concurrent Evaluation

During training, the system launches a separate evaluation process:

```python
# From train.py
process = mp.Process(target=test, args=(opt, model, envs.num_states, envs.num_actions))
process.start()
```

This enables real-time monitoring of training progress without interrupting the main training loop.

### Multi-Environment Processing

Training utilizes multiple parallel environments managed by the `MultipleEnvironments` class:

```python
# From train.py
envs = MultipleEnvironments(opt.level, opt.num_processes)
```

**Process Architecture**
```mermaid
graph TD
    MAIN["Main Training Process"] --> MULTI_ENV["MultipleEnvironments"]
    MAIN --> TEST_PROCESS["Concurrent Test Process"]
    
    MULTI_ENV --> ENV1["Environment 1"]
    MULTI_ENV --> ENV2["Environment 2"]
    MULTI_ENV --> ENVN["Environment N"]
    
    TEST_PROCESS --> EVAL["Model Evaluation"]
    TEST_PROCESS --> VIDEO_GEN["Video Generation"]
```

Sources: [train.py:54-62](), [train.py:61-62]()

## Common Usage Scenarios

### Quick Start Training

For immediate results with default settings:

```bash
python train.py --level 1
```

### Production Training

For longer, more thorough training:

```bash
python train.py --level 1 --lr 1e-4 --num_processes 32 --save_interval 100
```

### Model Evaluation

After training completion:

```bash
python test.py --level 1
```

### Docker-based Workflow

For reproducible environments:

```bash
# Setup
sudo docker build --network=host -t ppo .
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Contra-PPO-pytorch:/Contra-PPO-pytorch --gpus device=0 ppo

# Inside container
python train.py --level 1 --lr 1e-4
python test.py --level 1
```

Sources: [README.md:19-42](), [train.py:1-153](), [test.py:1-51]()

---

