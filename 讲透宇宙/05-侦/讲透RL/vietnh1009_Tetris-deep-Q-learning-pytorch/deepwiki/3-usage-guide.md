<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Tetris-deep-Q-learning-pytorch · page 3 Usage Guide · fetched 2026-12-07 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This guide provides comprehensive instructions for using the Tetris Deep Q-Learning system to train AI agents and evaluate their performance. It covers the complete workflow from initial setup through training, testing, and result analysis.

For detailed information about the training algorithms and parameters, see [Training Process](#3.1). For comprehensive testing procedures and evaluation metrics, see [Testing and Evaluation](#3.2).

## System Usage Overview

The system provides two primary modes of operation through command-line interfaces:

| Mode | Command | Purpose | Output |
|------|---------|---------|--------|
| Training | `python train.py` | Train a new Deep Q-Network from scratch | Saved model at `trained_models/tetris` |
| Testing | `python test.py` | Evaluate trained model performance | Gameplay demonstration at `demo/tetris.gif` |

## Prerequisites and Environment Setup

### Required Dependencies

The system requires the following Python packages:

```
python 3.6
PIL (Python Imaging Library)
cv2 (OpenCV)
pytorch
numpy
matplotlib
```

### System Requirements

- Python 3.6 or higher
- Sufficient disk space for model checkpoints and video output
- GPU recommended for training (though not required)

Sources: [README.md:23-30]()

## Command-Line Interface Workflow

```mermaid
graph TD
    User["User"]
    TrainCmd["python train.py"]
    TestCmd["python test.py"]
    
    subgraph "Training Workflow"
        TrainScript["train.py"]
        DQNInit["DeepQNetwork.__init__()"]
        TetrisEnv["Tetris()"]
        ModelSave["torch.save()"]
        TrainedModel["trained_models/tetris"]
    end
    
    subgraph "Testing Workflow"
        TestScript["test.py"]
        ModelLoad["torch.load()"]
        TetrisGame["Tetris()"]
        VideoGen["cv2.VideoWriter()"]
        DemoOutput["demo/tetris.gif"]
    end
    
    User --> TrainCmd
    User --> TestCmd
    
    TrainCmd --> TrainScript
    TrainScript --> DQNInit
    TrainScript --> TetrisEnv
    TrainScript --> ModelSave
    ModelSave --> TrainedModel
    
    TestCmd --> TestScript
    TestScript --> ModelLoad
    ModelLoad --> TrainedModel
    TestScript --> TetrisGame
    TestScript --> VideoGen
    VideoGen --> DemoOutput
```

This diagram shows the complete command-line workflow, mapping user commands to specific Python scripts and their core operations.

Sources: [README.md:13-22]()

## Training Usage

### Basic Training Command

To train a new model from scratch:

```bash
python train.py
```

This command initializes the training process which:
- Creates a new `DeepQNetwork` instance
- Initializes the Tetris game environment
- Begins the Deep Q-Learning training loop
- Saves the trained model to `trained_models/tetris`

### Training Process Flow

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant TrainPy as "train.py"
    participant DQN as "DeepQNetwork"
    participant Tetris as "Tetris"
    participant Model as "trained_models/tetris"
    
    CLI->>TrainPy: "python train.py"
    TrainPy->>DQN: "Initialize network"
    TrainPy->>Tetris: "Create environment"
    
    loop "Training Episodes"
        TrainPy->>Tetris: "get_next_states()"
        TrainPy->>DQN: "forward() prediction"
        TrainPy->>Tetris: "Execute action"
        TrainPy->>DQN: "Backpropagation"
    end
    
    TrainPy->>Model: "torch.save(model)"
```

The training process involves iterative improvement through gameplay experience and neural network weight updates.

Sources: [README.md:16]()

## Testing Usage

### Basic Testing Command

To test a trained model:

```bash
python test.py
```

This command loads the existing trained model and demonstrates its gameplay capabilities.

### Testing Process Flow

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant TestPy as "test.py"
    participant Model as "trained_models/tetris"
    participant DQN as "DeepQNetwork"
    participant Tetris as "Tetris"
    participant Video as "demo/tetris.gif"
    
    CLI->>TestPy: "python test.py"
    TestPy->>Model: "torch.load()"
    TestPy->>DQN: "Load trained weights"
    TestPy->>Tetris: "Initialize game"
    
    loop "Gameplay Recording"
        TestPy->>Tetris: "get_next_states()"
        TestPy->>DQN: "Predict best action"
        TestPy->>Tetris: "Execute action"
        TestPy->>Video: "Record frame"
    end
    
    TestPy->>Video: "Save demonstration"
```

The testing process generates a visual demonstration of the AI's learned Tetris-playing capabilities.

Sources: [README.md:17]()

## File Structure and Outputs

### Input Files

| File | Purpose | Required For |
|------|---------|--------------|
| `train.py` | Training script entry point | Training new models |
| `test.py` | Testing script entry point | Evaluating trained models |
| `src/deep_q_network.py` | Neural network architecture | Both training and testing |
| `src/tetris.py` | Game environment implementation | Both training and testing |

### Output Files

| File | Generated By | Contains |
|------|--------------|----------|
| `trained_models/tetris` | `train.py` | Serialized PyTorch model weights |
| `demo/tetris.gif` | `test.py` | Gameplay demonstration video |

Sources: [README.md:19-21]()

## Common Usage Workflows

### Complete Training-to-Testing Workflow

1. **Initial Training**:
   ```bash
   python train.py
   ```
   - Creates new model from scratch
   - Saves trained weights to `trained_models/tetris`

2. **Model Evaluation**:
   ```bash
   python test.py
   ```
   - Loads trained model
   - Generates gameplay demonstration
   - Saves video to `demo/tetris.gif`

### Iterative Development Workflow

For researchers and developers working on improvements:

1. Modify training parameters or network architecture
2. Run training: `python train.py`
3. Evaluate performance: `python test.py`
4. Analyze results from generated demonstration
5. Repeat with adjustments

### Pre-trained Model Usage

To use the included pre-trained model:

1. Ensure `trained_models/tetris` exists
2. Run evaluation directly: `python test.py`
3. View results in `demo/tetris.gif`

Sources: [README.md:13-22]()

## System Integration Points

The usage workflow integrates several key system components:

- **Command Line Interface**: Entry points via `train.py` and `test.py`
- **Neural Network**: `DeepQNetwork` class for Q-value approximation
- **Game Environment**: `Tetris` class for game state management
- **Model Persistence**: PyTorch serialization for saving/loading trained models
- **Visualization**: OpenCV for video generation and demonstration output

This architecture provides a complete pipeline from raw training through deployment and demonstration of the learned AI agent.

Sources: [README.md:1-31]()

---

