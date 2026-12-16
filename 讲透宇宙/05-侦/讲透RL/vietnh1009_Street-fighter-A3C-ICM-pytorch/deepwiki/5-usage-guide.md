<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Street-fighter-A3C-ICM-pytorch · page 5 Usage Guide · fetched 2026-12-07 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [test.py](test.py)
- [train.py](train.py)

</details>



This document provides comprehensive instructions for using the Street Fighter A3C-ICM system's training and evaluation scripts. It covers command-line usage, parameter configuration, and practical examples for both training new models and evaluating existing ones.

For detailed information about the underlying algorithms and architecture, see [System Architecture](#3). For specifics about individual components like neural networks and environment setup, see [Core Components](#4).

## Training Usage

The training process is initiated through the `train.py` script, which implements multi-process A3C training with intrinsic curiosity modules. The script spawns multiple worker processes that train in parallel while sharing global model parameters.

### Basic Training Command

```bash
python train.py
```

This runs training with default parameters. For production training, you'll typically want to customize the parameters:

```bash
python train.py --lr 1e-4 --num_processes 8 --num_global_steps 1e8 --save_interval 1000
```

### Training Process Flow

The following diagram illustrates the complete training workflow from script execution to model saving:

```mermaid
graph TB
    subgraph "Training Script Execution"
        A["`python train.py`"] --> B["`get_args()`"]
        B --> C["`train(opt)`"]
    end
    
    subgraph "Model Initialization"
        C --> D["`ActorCritic(num_inputs=3, num_actions=90)`"]
        C --> E["`IntrinsicCuriosityModule(num_inputs=3, num_actions=90)`"]
        C --> F["`GlobalAdam(parameters, lr=opt.lr)`"]
    end
    
    subgraph "Multi-Process Training"
        C --> G["`mp.Process(target=local_train)`"]
        G --> H["Process 0 (with logging)"]
        G --> I["Process 1"]
        G --> J["Process N"]
    end
    
    subgraph "Output Artifacts"
        H --> K["`tensorboard/a3c_icm_street_fighter`"]
        H --> L["`trained_models/a3c_street_fighter`"]
    end
    
    H --> M["Shared Memory Updates"]
    I --> M
    J --> M
    M --> D
    M --> E
```

Sources: [train.py:39-70](), [train.py:17-36]()

## Evaluation Usage

The evaluation process uses the `test.py` script to load trained models and generate gameplay videos. This script runs a single agent episode while recording the gameplay for visual assessment.

### Basic Evaluation Command

```bash
python test.py
```

With custom paths:

```bash
python test.py --saved_path ./my_models --output_path ./results
```

### Evaluation Process Flow

```mermaid
graph TB
    subgraph "Test Script Execution"
        A["`python test.py`"] --> B["`get_args()`"]
        B --> C["`test(opt)`"]
    end
    
    subgraph "Model Loading"
        C --> D["`create_train_env(1, video_path)`"]
        C --> E["`ActorCritic(num_states, num_actions)`"]
        C --> F["`model.load_state_dict()`"]
        F --> G["`model.eval()`"]
    end
    
    subgraph "Game Loop"
        G --> H["`env.reset()`"]
        H --> I["`model(state, h_0, c_0)`"]
        I --> J["`F.softmax(logits)`"]
        J --> K["`torch.argmax(policy)`"]
        K --> L["`env.step(action)`"]
        L --> M{"Game Over?"}
        M -->|No| I
        M -->|Yes| N["`output/video.mp4`"]
    end
```

Sources: [test.py:24-63](), [test.py:15-22]()

## Parameter Reference

### Training Parameters

The training script accepts the following command-line arguments:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--lr` | float | 1e-4 | Learning rate for the GlobalAdam optimizer |
| `--gamma` | float | 0.9 | Discount factor for future rewards |
| `--tau` | float | 1.0 | Parameter for Generalized Advantage Estimation |
| `--sigma` | float | 0.01 | Entropy coefficient for policy regularization |
| `--lambda_` | float | 0.1 | A3C loss coefficient weighting |
| `--eta` | float | 0.2 | Intrinsic reward coefficient |
| `--beta` | float | 0.2 | Curiosity loss coefficient |
| `--num_local_steps` | int | 50 | Steps per worker before gradient update |
| `--num_global_steps` | int | 1e8 | Total training steps across all processes |
| `--num_processes` | int | 3 | Number of parallel training processes |
| `--save_interval` | int | 500 | Steps between model checkpoints |
| `--max_actions` | int | 500 | Maximum actions per episode |
| `--log_path` | str | "tensorboard/a3c_icm_street_fighter" | TensorBoard logging directory |
| `--saved_path` | str | "trained_models" | Model checkpoint directory |
| `--use_gpu` | bool | True | Enable GPU acceleration |

### Evaluation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--saved_path` | str | "trained_models" | Directory containing trained models |
| `--output_path` | str | "output" | Directory for video output |

Sources: [train.py:17-36](), [test.py:15-22]()

## Parameter Usage Examples

### Hyperparameter Tuning

For exploring different learning rates:

```bash
python train.py --lr 5e-5 --num_processes 4 --save_interval 1000
```

For curiosity-driven exploration tuning:

```bash
python train.py --eta 0.5 --beta 0.3 --lambda_ 0.05
```

### Resource Management

For limited computational resources:

```bash
python train.py --num_processes 2 --use_gpu False
```

For high-performance training:

```bash
python train.py --num_processes 16 --num_global_steps 2e8 --save_interval 2000
```

### Parameter Interaction Flow

The following diagram shows how parameters flow through the system during training:

```mermaid
graph TB
    subgraph "Command Line Arguments"
        A["--lr, --gamma, --tau"] --> B["`get_args()`"]
        C["--sigma, --lambda_, --eta"] --> B
        D["--beta, --num_processes"] --> B
        E["--save_interval, --log_path"] --> B
    end
    
    subgraph "Training Configuration"
        B --> F["`GlobalAdam(lr=opt.lr)`"]
        B --> G["`local_train(eta=opt.eta, beta=opt.beta)`"]
        B --> H["`mp.Process(num_processes=opt.num_processes)`"]
    end
    
    subgraph "Model Training"
        F --> I["Parameter Updates"]
        G --> J["Loss Calculation"]
        H --> K["Parallel Execution"]
        I --> L["Model Convergence"]
        J --> L
        K --> L
    end
    
    subgraph "Output Management"
        B --> M["`tensorboard logging`"]
        B --> N["`model checkpoints`"]
        L --> M
        L --> N
    end
```

Sources: [train.py:17-36](), [train.py:55-65]()

## File Structure and Data Flow

### Training Data Flow

```mermaid
graph LR
    subgraph "Input"
        A["CLI Arguments"] --> B["`train.py`"]
        C["Street Fighter ROM"] --> D["`MAMEToolkit`"]
    end
    
    subgraph "Processing"
        B --> E["`ActorCritic`"]
        B --> F["`IntrinsicCuriosityModule`"]
        B --> G["`GlobalAdam`"]
        D --> H["`create_train_env`"]
        E --> I["`local_train`"]
        F --> I
        G --> I
        H --> I
    end
    
    subgraph "Output"
        I --> J["`trained_models/a3c_street_fighter`"]
        I --> K["`tensorboard/a3c_icm_street_fighter`"]
    end
```

Sources: [train.py:39-70](), [train.py:46-55]()

### Evaluation Data Flow

```mermaid
graph LR
    subgraph "Input"
        A["CLI Arguments"] --> B["`test.py`"]
        C["`trained_models/a3c_street_fighter`"] --> D["`model.load_state_dict`"]
        E["Street Fighter ROM"] --> F["`create_train_env`"]
    end
    
    subgraph "Processing"
        B --> G["`ActorCritic`"]
        D --> G
        F --> H["Environment Loop"]
        G --> I["`model(state, h_0, c_0)`"]
        I --> J["`F.softmax(logits)`"]
        J --> K["`torch.argmax(policy)`"]
        K --> H
    end
    
    subgraph "Output"
        H --> L["`output/video.mp4`"]
    end
```

Sources: [test.py:24-63](), [test.py:26-34]()

## Common Usage Patterns

### Development Workflow

1. **Initial Training**: Start with default parameters to verify setup
2. **Parameter Tuning**: Adjust learning rate and curiosity coefficients
3. **Scaling**: Increase processes and training steps for production
4. **Evaluation**: Test trained models and generate demonstration videos

### Monitoring Training Progress

The system generates TensorBoard logs for monitoring:

```bash
tensorboard --logdir tensorboard/a3c_icm_street_fighter
```

Model checkpoints are saved at regular intervals in the `trained_models` directory.

### Resuming Training

To resume from a checkpoint, ensure the model files exist in the `--saved_path` directory. The system will automatically detect and load existing models.

Sources: [train.py:41-45](), [train.py:30-33]()

---

