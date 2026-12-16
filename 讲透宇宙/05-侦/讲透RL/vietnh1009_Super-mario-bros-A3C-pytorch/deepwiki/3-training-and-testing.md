<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Super-mario-bros-A3C-pytorch · page 3 Training and Testing · fetched 2026-12-07 -->

# Training and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the training and testing processes for the Super Mario Bros A3C reinforcement learning system. It provides an overview of how to execute training runs, test trained models, and understand the interaction between the training and testing workflows.

For detailed information about the A3C training algorithm implementation, see [Training Process](#3.1). For comprehensive testing and evaluation procedures, see [Testing and Evaluation](#3.2).

## Purpose and Scope

The training and testing system consists of two primary entry points:
- `train.py` - Implements the A3C training algorithm with asynchronous workers
- `test.py` - Loads trained models and evaluates agent performance

This system enables users to train A3C agents from scratch or evaluate pre-trained models on the Super Mario Bros environment. The training process generates model checkpoints and demonstration videos, while testing validates performance and creates additional output videos.

## Command Line Interface

### Training Command
```bash
python train.py
```

### Testing Command  
```bash
python test.py
```

Sources: [README.md:50-51]()

## System Overview

The training and testing workflows operate on shared components but serve different purposes within the A3C system architecture.

### Training and Testing File Interaction

```mermaid
graph TB
    subgraph "Entry Points"
        TRAIN["train.py"]
        TEST["test.py"]
    end
    
    subgraph "Core Components"
        MODEL["src/model.py<br/>ActorCritic"]
        ENV["src/env.py<br/>Environment"]
    end
    
    subgraph "Shared Resources"
        WEIGHTS["Model Weights<br/>Checkpoints"]
        CONFIG["Training Config<br/>Hyperparameters"]
    end
    
    subgraph "Outputs"
        TRAIN_VID["Training Videos<br/>video_*.mp4"]
        DEMO_VID["Demo Videos<br/>demo/video_*.gif"]
        LOGS["Training Logs<br/>Performance Metrics"]
    end
    
    TRAIN --> MODEL
    TRAIN --> ENV
    TRAIN --> WEIGHTS
    TRAIN --> CONFIG
    TRAIN --> TRAIN_VID
    TRAIN --> LOGS
    
    TEST --> MODEL
    TEST --> ENV
    TEST --> WEIGHTS
    TEST --> DEMO_VID
    
    style TRAIN fill:#ffcccc
    style TEST fill:#ccffcc
```

Sources: [README.md:50-51]()

## Training Workflow

The training process implements the asynchronous A3C algorithm where multiple worker processes explore the Super Mario Bros environment in parallel while updating a shared global model.

### Training Process Flow

```mermaid
sequenceDiagram
    participant USER as "User"
    participant TRAIN as "train.py"
    participant WORKERS as "Worker Threads"
    participant GLOBAL as "Global Model"
    participant ENV as "src/env.py"
    participant OUTPUT as "Video Output"
    
    USER->>TRAIN: "python train.py"
    TRAIN->>GLOBAL: "Initialize ActorCritic"
    TRAIN->>WORKERS: "Spawn Asynchronous Workers"
    TRAIN->>OUTPUT: "Setup Video Recording"
    
    loop "Parallel Training"
        WORKERS->>ENV: "Reset Environment"
        ENV->>WORKERS: "Initial State"
        
        loop "Episode Steps"
            WORKERS->>ENV: "Execute Action"
            ENV->>WORKERS: "State, Reward, Done"
            WORKERS->>WORKERS: "Calculate Gradients"
        end
        
        WORKERS->>GLOBAL: "Update Shared Parameters"
        GLOBAL->>WORKERS: "Sync Updated Weights"
    end
    
    TRAIN->>OUTPUT: "Save Training Videos"
    TRAIN->>GLOBAL: "Save Model Checkpoints"
```

Sources: [README.md:50]()

## Testing Workflow

The testing process loads pre-trained model weights and evaluates agent performance by running episodes in the Super Mario Bros environment without parameter updates.

### Testing Process Flow

```mermaid
sequenceDiagram
    participant USER as "User"
    participant TEST as "test.py"
    participant MODEL as "ActorCritic Model"
    participant ENV as "src/env.py"
    participant DEMO as "Demo Output"
    
    USER->>TEST: "python test.py"
    TEST->>MODEL: "Load Trained Weights"
    TEST->>ENV: "Initialize Environment"
    TEST->>DEMO: "Setup Demo Recording"
    
    loop "Evaluation Episodes"
        TEST->>ENV: "Reset Environment"
        ENV->>TEST: "Initial State"
        
        loop "Episode Steps"
            TEST->>MODEL: "Get Action (No Training)"
            MODEL->>TEST: "Action Probabilities"
            TEST->>ENV: "Execute Action"
            ENV->>TEST: "State, Reward, Done"
        end
        
        TEST->>DEMO: "Record Episode"
    end
    
    TEST->>DEMO: "Save Demo Videos"
```

Sources: [README.md:51]()

## Model Persistence

The system supports saving and loading trained model weights to enable testing of pre-trained agents.

### Model Weight Management

| Operation | Component | File Location | Purpose |
|-----------|-----------|---------------|---------|
| Save Weights | `train.py` | Model checkpoints | Persist training progress |
| Load Weights | `test.py` | Saved checkpoints | Resume from trained state |
| Pre-trained Models | External | Google Drive link | Community shared models |

The training process automatically saves model checkpoints during training, while the testing process loads these weights to evaluate agent performance without further training.

Sources: [README.md:53-55]()

## Output Generation

Both training and testing generate different types of video outputs to demonstrate agent performance.

### Output File Types

```mermaid
graph TD
    subgraph "Training Outputs"
        TRAIN_MP4["video_*.mp4<br/>Training Progress"]
        METRICS["Training Metrics<br/>Loss, Rewards"]
        CHECKPOINTS["Model Checkpoints<br/>Saved Weights"]
    end
    
    subgraph "Testing Outputs"
        DEMO_GIF["demo/video_*.gif<br/>Agent Demonstrations"]
        EVAL_METRICS["Evaluation Results<br/>Performance Stats"]
    end
    
    subgraph "Shared Components"
        MARIO_ENV["Super Mario Bros<br/>Environment"]
        ACTOR_CRITIC["ActorCritic Model<br/>Neural Network"]
    end
    
    MARIO_ENV --> TRAIN_MP4
    MARIO_ENV --> DEMO_GIF
    ACTOR_CRITIC --> CHECKPOINTS
    ACTOR_CRITIC --> EVAL_METRICS
```

Sources: [README.md:6-26]()

## Requirements and Dependencies

The training and testing system requires specific Python packages and environment setup.

### System Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.6 | Runtime environment |
| gym | Latest | OpenAI Gym framework |
| cv2 | Latest | Computer vision operations |
| pytorch | Latest | Neural network framework |
| numpy | Latest | Numerical computations |

Sources: [README.md:57-63]()

## Integration Points

The training and testing systems share core components but operate in different modes:

- **Shared**: `ActorCritic` model architecture, environment setup, frame processing
- **Training-specific**: Gradient computation, parameter updates, worker synchronization  
- **Testing-specific**: Weight loading, demonstration recording, performance evaluation

This design enables seamless transition between training new agents and evaluating existing models using the same underlying infrastructure.

Sources: [README.md:50-51]()

---

