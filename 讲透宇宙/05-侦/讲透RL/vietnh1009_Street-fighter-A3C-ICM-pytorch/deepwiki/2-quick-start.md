<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Street-fighter-A3C-ICM-pytorch · page 2 Quick Start · fetched 2026-12-07 -->

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [test.py](test.py)
- [train.py](train.py)

</details>



This page provides immediate setup instructions and basic usage examples for training and testing the Street Fighter A3C-ICM reinforcement learning agent. The guide covers the minimal steps needed to get the system running, from installation to model evaluation.

For detailed system architecture information, see [System Architecture](#3). For comprehensive parameter configuration, see [Usage Guide](#5).

## Prerequisites

The system requires the following dependencies to be installed:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | 3.6 | Runtime environment |
| PyTorch | Latest | Deep learning framework |
| OpenCV (cv2) | Latest | Image processing |
| NumPy | Latest | Numerical computations |
| MAMEToolkit | Latest | Street Fighter emulation |

**Important Legal Notice**: As stated in MAMEToolkit documentation, the game ROM is not provided. Users must legally acquire the Street Fighter ROM for emulation.

Sources: [README.md:42-50]()

## Basic Workflow

The system follows a straightforward train-test workflow:

```mermaid
graph LR
    A["Setup Environment"] --> B["python train.py"]
    B --> C["Model Training"]
    C --> D["Save Checkpoints"]
    D --> E["python test.py"]
    E --> F["Model Evaluation"]
    F --> G["Video Output"]
    
    H["Street Fighter ROM"] --> A
    I["MAMEToolkit"] --> A
    
    C --> J["tensorboard/"]
    D --> K["trained_models/"]
    G --> L["output/video.mp4"]
```

Sources: [README.md:32-40](), [train.py:39-70](), [test.py:24-63]()

## Training Your Model

### Basic Training Command

To start training with default parameters:

```bash
python train.py
```

This command initializes the A3C-ICM training process with the following default configuration:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `--lr` | 1e-4 | Learning rate |
| `--num_processes` | 3 | Number of parallel A3C workers |
| `--num_global_steps` | 1e8 | Total training steps |
| `--save_interval` | 500 | Steps between model saves |

Sources: [train.py:17-36]()

### Training Process Flow

```mermaid
graph TD
    A["train.py"] --> B["get_args()"]
    B --> C["train(opt)"]
    C --> D["ActorCritic(num_inputs=3, num_actions=90)"]
    C --> E["IntrinsicCuriosityModule(num_inputs=3, num_actions=90)"]
    C --> F["GlobalAdam optimizer"]
    C --> G["Spawn num_processes workers"]
    G --> H["local_train process 0"]
    G --> I["local_train process 1"]
    G --> J["local_train process N"]
    
    H --> K["tensorboard logging"]
    I --> L["shared memory updates"]
    J --> L
    L --> M["trained_models/a3c_street_fighter"]
```

Sources: [train.py:39-70]()

### Key Training Parameters

Advanced users can customize training with additional parameters:

```bash
python train.py --lr 2e-4 --num_processes 6 --eta 0.3 --beta 0.15
```

| Parameter | Purpose | Typical Range |
|-----------|---------|---------------|
| `--eta` | Intrinsic reward coefficient | 0.1-0.5 |
| `--beta` | Curiosity loss coefficient | 0.1-0.3 |
| `--gamma` | Discount factor | 0.9-0.99 |
| `--lambda_` | A3C loss coefficient | 0.1-1.0 |

Sources: [train.py:20-31]()

## Testing Your Trained Model

### Basic Testing Command

To evaluate a trained model:

```bash
python test.py
```

This loads the trained model and runs evaluation with video recording enabled.

### Testing Process Flow

```mermaid
graph TD
    A["test.py"] --> B["get_args()"]
    B --> C["test(opt)"]
    C --> D["create_train_env(1, video_path)"]
    C --> E["ActorCritic(num_states, num_actions)"]
    E --> F["load_state_dict()"]
    F --> G["model.eval()"]
    G --> H["Episode Loop"]
    H --> I["model(state, h_0, c_0)"]
    I --> J["F.softmax(logits, dim=1)"]
    J --> K["torch.argmax(policy).item()"]
    K --> L["env.step(action)"]
    L --> M["Video Recording"]
    M --> N["output/video.mp4"]
    
    O["trained_models/a3c_street_fighter"] --> F
```

Sources: [test.py:24-63]()

### Testing Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--saved_path` | "trained_models" | Directory containing trained models |
| `--output_path` | "output" | Directory for video output |

Sources: [test.py:15-21]()

## Expected Outputs

### Training Outputs

During training, the system generates several artifacts:

```mermaid
graph LR
    A["Training Process"] --> B["tensorboard/a3c_icm_street_fighter/"]
    A --> C["trained_models/a3c_street_fighter"]
    
    B --> D["Training Metrics"]
    B --> E["Loss Curves"]
    B --> F["Reward Plots"]
    
    C --> G["Model Checkpoints"]
    C --> H["Network Weights"]
```

- **TensorBoard logs**: Located in `tensorboard/a3c_icm_street_fighter/` for monitoring training progress
- **Model checkpoints**: Saved in `trained_models/a3c_street_fighter` at regular intervals

Sources: [train.py:32-33](), [train.py:41-45]()

### Testing Outputs

Testing produces a video demonstration of the trained agent:

- **Video file**: `output/video.mp4` showing the agent playing Street Fighter
- **Console output**: Game status and episode completion messages

Sources: [test.py:19](), [test.py:26](), [test.py:58]()

## Common Issues and Solutions

### CUDA Configuration

The system automatically detects CUDA availability:

```python
# From test.py lines 28-33
if torch.cuda.is_available():
    model.load_state_dict(torch.load("{}/a3c_street_fighter".format(opt.saved_path)))
    model.cuda()
else:
    model.load_state_dict(torch.load("{}/a3c_street_fighter".format(opt.saved_path),
                                     map_location=lambda storage, loc: storage))
```

### Thread Configuration

Both training and testing scripts set `OMP_NUM_THREADS=1` to optimize multiprocessing performance:

```python
# From train.py and test.py line 7
os.environ['OMP_NUM_THREADS'] = '1'
```

Sources: [test.py:28-33](), [train.py:7](), [test.py:7]()

---

