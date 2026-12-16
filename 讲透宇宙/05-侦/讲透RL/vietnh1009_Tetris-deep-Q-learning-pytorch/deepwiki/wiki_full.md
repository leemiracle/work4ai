# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/tetris.gif](demo/tetris.gif)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Tetris Deep Q-Learning repository, a reinforcement learning system that trains an AI agent to play Tetris using Deep Q-Network (DQN) algorithms. The overview covers the system's architecture, core components, and their relationships.

For detailed information about individual components, see [Core Components](#2). For usage instructions, see [Usage Guide](#3). For demonstration results, see [Demo and Results](#4).

## System Description

The Tetris Deep Q-Learning system is a reinforcement learning implementation that uses neural networks to learn optimal Tetris gameplay strategies. The system employs a Deep Q-Network to approximate Q-values for different game states and actions, enabling the AI agent to make strategic decisions about piece placement.

The system consists of two main operational modes:
- **Training Mode**: Learns Tetris gameplay through trial-and-error interaction with the game environment
- **Testing Mode**: Demonstrates learned gameplay using a pre-trained model

## High-Level Architecture

**System Architecture Overview**

```mermaid
graph TB
    subgraph "Entry Points"
        TrainScript["train.py"]
        TestScript["test.py"]
    end
    
    subgraph "AI Components"
        DQN["DeepQNetwork"]
        TrainedModel["trained_models/tetris"]
    end
    
    subgraph "Game Environment"
        TetrisEnv["Tetris"]
        GameState["Game State Properties"]
    end
    
    subgraph "Output"
        TensorBoard["TensorBoard Logs"]
        DemoVideo["demo/tetris.gif"]
    end
    
    TrainScript --> DQN
    TrainScript --> TetrisEnv
    TrainScript --> TrainedModel
    TrainScript --> TensorBoard
    
    TestScript --> TrainedModel
    TestScript --> TetrisEnv
    TestScript --> DemoVideo
    
    DQN --> GameState
    TetrisEnv --> GameState
```

Sources: [README.md:1-31]()

## Core Components

**Component-to-File Mapping**

```mermaid
graph LR
    subgraph "Python Scripts"
        TrainPy["train.py<br/>Training orchestration"]
        TestPy["test.py<br/>Model evaluation"]
    end
    
    subgraph "Source Code"
        DQNPy["src/deep_q_network.py<br/>DeepQNetwork class"]
        TetrisPy["src/tetris.py<br/>Tetris class"]
    end
    
    subgraph "Model Assets"
        ModelFile["trained_models/tetris<br/>Serialized PyTorch model"]
        DemoFile["demo/tetris.gif<br/>Gameplay demonstration"]
    end
    
    TrainPy --> DQNPy
    TrainPy --> TetrisPy
    TrainPy --> ModelFile
    
    TestPy --> ModelFile
    TestPy --> TetrisPy
    TestPy --> DemoFile
```

Sources: [README.md:16-21]()

### Neural Network Architecture

The `DeepQNetwork` class implements a three-layer fully connected neural network that processes game state features and outputs Q-values for action selection. The network architecture processes 4-dimensional state vectors representing game properties like lines cleared, holes, bumpiness, and height.

### Game Environment

The `Tetris` class provides a complete Tetris game implementation with methods for piece placement, line clearing, and state property calculation. It serves as the environment for the reinforcement learning agent.

### Model Persistence

The trained model is serialized as a PyTorch checkpoint in the `trained_models/tetris` file, containing the learned network weights and optimization state.

## File Organization

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Training Script | `train.py` | Orchestrates the training process |
| Testing Script | `test.py` | Evaluates trained models |
| Neural Network | `src/deep_q_network.py` | DQN implementation |
| Game Environment | `src/tetris.py` | Tetris game mechanics |
| Trained Model | `trained_models/tetris` | Serialized model weights |
| Demo Output | `demo/tetris.gif` | Visual demonstration |

Sources: [README.md:16-21]()

## Usage Workflow

**Training and Testing Workflow**

```mermaid
sequenceDiagram
    participant User
    participant TrainScript as "train.py"
    participant TestScript as "test.py"
    participant DQN as "DeepQNetwork"
    participant Tetris as "Tetris Environment"
    participant Model as "trained_models/tetris"
    
    Note over User,Model: Training Phase
    User->>TrainScript: "python train.py"
    TrainScript->>DQN: "Initialize network"
    TrainScript->>Tetris: "Initialize game"
    
    loop Training Episodes
        TrainScript->>Tetris: "Get game state"
        TrainScript->>DQN: "Predict Q-values"
        TrainScript->>Tetris: "Execute action"
        TrainScript->>DQN: "Update weights"
    end
    
    TrainScript->>Model: "Save trained model"
    
    Note over User,Model: Testing Phase
    User->>TestScript: "python test.py"
    TestScript->>Model: "Load trained model"
    TestScript->>Tetris: "Initialize game"
    
    loop Gameplay Demo
        TestScript->>Tetris: "Get game state"
        TestScript->>Model: "Predict best action"
        TestScript->>Tetris: "Execute action"
    end
```

Sources: [README.md:15-17]()

## System Requirements

The system requires Python 3.6 and the following dependencies:
- `pytorch` - Deep learning framework
- `numpy` - Numerical computations
- `PIL` - Image processing
- `cv2` - Computer vision operations
- `matplotlib` - Visualization

Sources: [README.md:23-31]()

## Next Steps

This overview provides the foundational understanding of the Tetris Deep Q-Learning system. For detailed implementation information, refer to:
- [Core Components](#2) for in-depth component documentation
- [Usage Guide](#3) for training and testing procedures
- [Demo and Results](#4) for performance analysis

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the three main system components that comprise the Tetris Deep Q-Learning system: the Deep Q-Network architecture, the Tetris game environment, and the trained model. These components work together to enable reinforcement learning-based Tetris gameplay.

For detailed implementation guides, see [Training Process](#3.1) and [Testing and Evaluation](#3.2). For performance demonstrations, see [Demo and Results](#4).

## Component Overview

The system consists of three core components that enable deep reinforcement learning for Tetris:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| **Deep Q-Network** | `src/deep_q_network.py` | Neural network that approximates Q-values for state-action pairs |
| **Tetris Environment** | `src/tetris.py` | Game implementation providing state management and action execution |
| **Trained Model** | `trained_models/tetris` | Serialized neural network weights representing learned gameplay policy |

## System Architecture

The following diagram illustrates how the core components interact within the overall system:

**Core Component Architecture**
```mermaid
graph TB
    subgraph "Training Phase"
        trainpy["train.py"]
        trainpy --> dqn["DeepQNetwork"]
        trainpy --> tetris["Tetris"]
        trainpy --> model["trained_models/tetris"]
    end
    
    subgraph "Testing Phase"
        testpy["test.py"]
        testpy --> model
        testpy --> tetris
        testpy --> demo["demo/tetris.gif"]
    end
    
    subgraph "Core Components"
        dqn["DeepQNetwork<br/>src/deep_q_network.py"]
        tetris["Tetris<br/>src/tetris.py"]
        model["Trained Model<br/>trained_models/tetris"]
    end
    
    dqn -.-> model
    model -.-> dqn
    
    tetris --> states["Game States"]
    states --> dqn
    dqn --> actions["Actions"]
    actions --> tetris
```

Sources: [README.md:16-17](), [README.md:21]()

## Component Interaction Flow

The following diagram shows how the components interact during training and testing phases:

**Training and Testing Workflow**
```mermaid
sequenceDiagram
    participant train as "train.py"
    participant test as "test.py"
    participant dqn as "DeepQNetwork"
    participant tetris as "Tetris"
    participant model as "trained_models/tetris"
    
    Note over train,model: Training Phase
    train->>dqn: "Initialize network"
    train->>tetris: "Initialize game environment"
    
    loop "Training Episodes"
        train->>tetris: "get_next_states()"
        tetris->>train: "possible_states[]"
        train->>dqn: "forward(state_features)"
        dqn->>train: "q_values"
        train->>tetris: "step(action)"
        tetris->>train: "reward, done, score"
        train->>dqn: "update_weights()"
    end
    
    train->>model: "torch.save(model.state_dict())"
    
    Note over test,model: Testing Phase
    test->>model: "torch.load()"
    test->>dqn: "load_state_dict()"
    test->>tetris: "Initialize game"
    
    loop "Game Demonstration"
        test->>tetris: "get_next_states()"
        tetris->>test: "possible_states[]"
        test->>dqn: "forward(state_features)"
        dqn->>test: "q_values"
        test->>tetris: "step(best_action)"
        tetris->>test: "new_state, score"
    end
```

Sources: [README.md:16-17]()

## DeepQNetwork Component

The `DeepQNetwork` class in [src/deep_q_network.py]() implements the neural network architecture for Q-value approximation. This component:

- Processes 4-dimensional state feature vectors (lines cleared, holes, bumpiness, height)
- Uses a 3-layer fully connected architecture with ReLU activations
- Outputs Q-values for action selection during both training and inference

The network architecture and training algorithms are detailed in [Deep Q-Network Architecture](#2.1).

## Tetris Environment Component

The `Tetris` class in [src/tetris.py]() provides the game environment interface required for reinforcement learning. This component:

- Maintains game state including the 20x10 game board and current piece
- Generates all possible next states for a given game configuration
- Calculates state properties (lines cleared, holes, bumpiness, height) used as neural network input
- Executes actions and returns rewards for the learning algorithm

Complete game mechanics and state management are documented in [Tetris Game Environment](#2.2).

## Trained Model Component

The serialized model at [trained_models/tetris]() contains the learned parameters from the training process. This component:

- Stores the neural network weights as a PyTorch state dictionary
- Represents the learned Tetris-playing policy
- Can be loaded for evaluation, testing, or further training

Model structure and usage patterns are covered in [Trained Model](#2.3).

## Component Dependencies

The components have the following dependency relationships:

**Component Dependency Graph**
```mermaid
graph TB
    pytorch["PyTorch Framework"]
    numpy["NumPy"]
    
    dqn["DeepQNetwork"] --> pytorch
    dqn --> numpy
    
    tetris["Tetris"] --> numpy
    
    model["trained_models/tetris"] --> pytorch
    model --> dqn
    
    trainpy["train.py"] --> dqn
    trainpy --> tetris
    trainpy --> model
    
    testpy["test.py"] --> dqn
    testpy --> tetris
    testpy --> model
    
    subgraph "External Dependencies"
        pytorch
        numpy
    end
    
    subgraph "Core Components"
        dqn
        tetris
        model
    end
    
    subgraph "Scripts"
        trainpy
        testpy
    end
```

Sources: [README.md:25-30]()

---

# Page: Deep Q-Network Architecture

# Deep Q-Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deep_q_network.py](src/deep_q_network.py)

</details>



This document provides detailed technical documentation of the neural network architecture used for Q-value approximation in the Tetris Deep Q-Learning system. The `DeepQNetwork` class implements a fully connected neural network that learns to evaluate the quality of game states and predict optimal actions.

For information about the Tetris game environment that provides input features to this network, see [Tetris Game Environment](#2.2). For details about the training process that optimizes this network, see [Training Process](#3.1).

## Architecture Overview

The `DeepQNetwork` class implements a simple but effective 3-layer fully connected neural network designed specifically for Tetris state evaluation. The network takes 4-dimensional game state features as input and outputs a single Q-value representing the expected future reward for a given state-action pair.

### Network Structure

```mermaid
graph TB
    Input[Input Layer<br/>4 features] --> Conv1["conv1<br/>Linear(4, 64)<br/>+ ReLU"]
    Conv1 --> Conv2["conv2<br/>Linear(64, 64)<br/>+ ReLU"]
    Conv2 --> Conv3["conv3<br/>Linear(64, 1)"]
    Conv3 --> Output["Q-value<br/>Single scalar output"]
    
    subgraph "DeepQNetwork Methods"
        Init["__init__()<br/>Layer definition"]
        CreateWeights["_create_weights()<br/>Xavier initialization"]
        Forward["forward(x)<br/>Forward pass"]
    end
    
    Init --> Conv1
    CreateWeights --> Conv1
    Forward --> Input
```

**Network Architecture Components**
- **Input Layer**: Processes 4-dimensional state features
- **Hidden Layer**: 64-neuron fully connected layer with ReLU activation
- **Output Layer**: Single neuron producing Q-value estimate
- **Activation Functions**: ReLU activation between layers (except output)

Sources: [src/deep_q_network.py:6-27]()

## Layer Implementation Details

### Layer Definitions

The network architecture is defined in the `__init__` method using PyTorch's `nn.Sequential` containers:

| Layer | Input Size | Output Size | Activation | Purpose |
|-------|------------|-------------|------------|---------|
| `conv1` | 4 | 64 | ReLU | Feature extraction from state |
| `conv2` | 64 | 64 | ReLU | Feature transformation |
| `conv3` | 64 | 1 | None | Q-value prediction |

### Code Structure

```mermaid
classDiagram
    class DeepQNetwork {
        +conv1: nn.Sequential
        +conv2: nn.Sequential
        +conv3: nn.Sequential
        +__init__()
        +_create_weights()
        +forward(x) torch.Tensor
    }
    
    class nn_Module {
        <<abstract>>
        +forward()
        +parameters()
        +modules()
    }
    
    class nn_Sequential {
        +Linear
        +ReLU
    }
    
    DeepQNetwork --|> nn_Module
    DeepQNetwork --> nn_Sequential: contains
    
    note for DeepQNetwork: "Located in src/deep_q_network.py"
```

**Layer Configuration Details:**
- **Layer 1** (`conv1`): `nn.Linear(4, 64)` + `nn.ReLU(inplace=True)` [src/deep_q_network.py:10]()
- **Layer 2** (`conv2`): `nn.Linear(64, 64)` + `nn.ReLU(inplace=True)` [src/deep_q_network.py:11]()
- **Layer 3** (`conv3`): `nn.Linear(64, 1)` [src/deep_q_network.py:12]()

Sources: [src/deep_q_network.py:10-12]()

## Weight Initialization

The network uses Xavier uniform initialization for optimal training performance. The `_create_weights` method initializes all linear layer weights and biases:

### Initialization Strategy

```mermaid
flowchart TD
    CreateWeights["_create_weights()"] --> Iterate["Iterate through modules()"]
    Iterate --> CheckType{"isinstance(m, nn.Linear)?"}
    CheckType -->|Yes| XavierInit["nn.init.xavier_uniform_(m.weight)"]
    CheckType -->|Yes| BiasInit["nn.init.constant_(m.bias, 0)"]
    CheckType -->|No| Continue["Continue to next module"]
    XavierInit --> Continue
    BiasInit --> Continue
    Continue --> Iterate
```

**Initialization Parameters:**
- **Weights**: Xavier uniform distribution for balanced gradient flow
- **Biases**: Constant initialization to zero
- **Scope**: Applied to all `nn.Linear` layers in the network

Sources: [src/deep_q_network.py:16-20]()

## Forward Pass Implementation

The `forward` method defines the computational graph for Q-value prediction:

### Forward Pass Flow

```mermaid
sequenceDiagram
    participant Input as "Input Tensor<br/>(batch_size, 4)"
    participant Conv1 as "conv1<br/>Linear + ReLU"
    participant Conv2 as "conv2<br/>Linear + ReLU"
    participant Conv3 as "conv3<br/>Linear"
    participant Output as "Q-value<br/>(batch_size, 1)"
    
    Input->>Conv1: x (4 features)
    Conv1->>Conv2: x (64 features)
    Conv2->>Conv3: x (64 features)
    Conv3->>Output: x (1 Q-value)
    
    Note over Conv1: ReLU activation
    Note over Conv2: ReLU activation
    Note over Conv3: No activation
```

**Forward Pass Steps:**
1. **Input Processing**: 4-dimensional state features enter the network
2. **Feature Extraction**: `conv1` transforms input to 64-dimensional representation
3. **Feature Refinement**: `conv2` processes features through another 64-neuron layer
4. **Q-value Prediction**: `conv3` outputs single scalar Q-value
5. **Return**: Raw Q-value (no final activation function)

Sources: [src/deep_q_network.py:22-27]()

## Integration with Training System

The `DeepQNetwork` class integrates with the broader training system through several key interfaces:

### System Integration Points

```mermaid
graph LR
    subgraph "Training Components"
        TrainScript["train.py<br/>Training orchestration"]
        Optimizer["Adam Optimizer<br/>Parameter updates"]
        Loss["MSE Loss<br/>Q-value targets"]
    end
    
    subgraph "DeepQNetwork"
        DQN["DeepQNetwork<br/>src/deep_q_network.py"]
        Forward["forward(x)<br/>Q-value prediction"]
        Parameters["parameters()<br/>Trainable weights"]
    end
    
    subgraph "Game Environment"
        States["Game state features<br/>4-dimensional input"]
        Actions["Action selection<br/>Based on Q-values"]
    end
    
    TrainScript --> DQN
    States --> Forward
    Forward --> Actions
    Parameters --> Optimizer
    Optimizer --> Loss
    Loss --> DQN
```

**Key Integration Points:**
- **Input Interface**: Receives 4-dimensional state features from Tetris environment
- **Output Interface**: Provides Q-value predictions for action selection
- **Training Interface**: Exposes parameters for optimization via PyTorch optimizers
- **Model Persistence**: Inherits serialization capabilities from `nn.Module`

Sources: [src/deep_q_network.py:1-28]()

## Technical Specifications

### Network Parameters

| Component | Specification | Value |
|-----------|---------------|--------|
| **Input Dimensions** | State features | 4 |
| **Hidden Layer Size** | Neurons | 64 |
| **Output Dimensions** | Q-value | 1 |
| **Total Parameters** | Trainable weights | ~4,481 |
| **Activation Function** | Hidden layers | ReLU |
| **Weight Initialization** | Method | Xavier Uniform |

### Computational Requirements

- **Forward Pass**: O(n) linear operations through fully connected layers
- **Memory Usage**: Minimal due to small network size
- **Training Efficiency**: Fast convergence due to simple architecture
- **Inference Speed**: Real-time prediction capability for Tetris gameplay

Sources: [src/deep_q_network.py:6-27]()

---

# Page: Tetris Game Environment

# Tetris Game Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tetris.py](src/tetris.py)

</details>



This document covers the implementation of the Tetris game environment that serves as the training and testing playground for the Deep Q-Learning agent. The environment provides a complete Tetris game implementation with AI-specific interfaces for state observation and action execution.

For information about the neural network that interacts with this environment, see [Deep Q-Network Architecture](#2.1). For details about the training process that uses this environment, see [Training Process](#3.1).

## Purpose and Scope

The Tetris game environment is implemented in the `Tetris` class and provides:
- Complete Tetris game mechanics including piece movement, rotation, and line clearing
- State property calculation optimized for reinforcement learning
- Action space interface for AI agents
- Visual rendering capabilities for demonstration and debugging
- Game state management and reset functionality

## Game Environment Architecture

The core game environment is structured around the `Tetris` class which manages all game state and provides interfaces for both human interaction and AI agent control.

```mermaid
classDiagram
    class Tetris {
        +piece_colors: list
        +pieces: list
        +height: int
        +width: int
        +board: list
        +score: int
        +tetrominoes: int
        +cleared_lines: int
        +gameover: bool
        +current_pos: dict
        +piece: list
        +ind: int
        +bag: list
        
        +reset() torch.FloatTensor
        +step(action, render, video) tuple
        +get_next_states() dict
        +get_state_properties(board) torch.FloatTensor
        +render(video) None
        +rotate(piece) list
        +check_collision(piece, pos) bool
        +new_piece() None
        +store(piece, pos) list
        +check_cleared_rows(board) tuple
    }
    
    class GameConstants {
        +PIECE_COLORS[8]: RGB_values
        +PIECES[7]: piece_shapes
        +HEIGHT: 20
        +WIDTH: 10
        +BLOCK_SIZE: 20
    }
    
    class AIInterface {
        +get_next_states()
        +get_state_properties()
        +step()
        +reset()
    }
    
    class RenderingSystem {
        +render()
        +get_current_board_state()
        +extra_board: np.array
        +text_color: RGB
    }
    
    Tetris --> GameConstants
    Tetris --> AIInterface
    Tetris --> RenderingSystem
```

**Sources:** [src/tetris.py:14-273]()

## Game Constants and Data Structures

The game environment defines standard Tetris pieces and their visual representation through class-level constants.

| Constant | Purpose | Definition |
|----------|---------|------------|
| `piece_colors` | RGB color values for each piece type | 8 colors including black (empty) |
| `pieces` | Shape definitions for all 7 Tetris pieces | 2D arrays representing piece layouts |
| Board dimensions | Game field size | 20 rows × 10 columns |
| Block size | Rendering scale factor | 20 pixels per block |

The seven standard Tetris pieces are defined as 2D arrays:
- **O-piece** (square): 2×2 block
- **T-piece**: T-shaped piece with 4 rotations
- **S-piece** and **Z-piece**: Skew pieces with 2 rotations each
- **I-piece**: Straight line piece with 2 rotations
- **L-piece** and **J-piece**: L-shaped pieces with 4 rotations each

**Sources:** [src/tetris.py:15-46]()

## Game State Management

The game state is managed through several key attributes and methods that track the current game configuration and provide state transitions.

```mermaid
stateDiagram-v2
    [*] --> Initialized: "__init__()"
    Initialized --> GameActive: "reset()"
    GameActive --> PieceActive: "new_piece()"
    PieceActive --> PieceMoving: "step(action)"
    PieceMoving --> PieceMoving: "check_collision() == False"
    PieceMoving --> PiecePlaced: "check_collision() == True"
    PiecePlaced --> LineClearing: "check_cleared_rows()"
    LineClearing --> ScoreUpdate: "lines > 0"
    LineClearing --> GameActive: "lines == 0"
    ScoreUpdate --> GameActive: "not gameover"
    GameActive --> GameOver: "collision at spawn"
    GameOver --> [*]: "reset()"
    PiecePlaced --> GameOver: "truncate() overflow"
```

### Core State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `board` | `list[list[int]]` | 20×10 game field storing placed pieces |
| `score` | `int` | Current game score |
| `tetrominoes` | `int` | Number of pieces played |
| `cleared_lines` | `int` | Total lines cleared |
| `gameover` | `bool` | Game termination flag |
| `current_pos` | `dict` | Current piece position (`x`, `y`) |
| `piece` | `list[list[int]]` | Current active piece shape |
| `ind` | `int` | Current piece type index |
| `bag` | `list[int]` | Shuffled piece sequence for fair randomization |

**Sources:** [src/tetris.py:48-68]()

## AI Interface and State Properties

The environment provides a specialized interface for AI agents that abstracts the game state into four numerical properties optimized for reinforcement learning.

```mermaid
flowchart TD
    GameBoard["board: list[list[int]]"] --> StateAnalysis["get_state_properties()"]
    StateAnalysis --> LinesCleared["lines_cleared: int"]
    StateAnalysis --> Holes["holes: int"]
    StateAnalysis --> Bumpiness["bumpiness: float"]
    StateAnalysis --> Height["height: float"]
    
    LinesCleared --> StateVector["torch.FloatTensor([lines, holes, bumpiness, height])"]
    Holes --> StateVector
    Bumpiness --> StateVector
    Height --> StateVector
    
    StateVector --> AIAgent["Deep Q-Network"]
    
    AIAgent --> ActionSpace["get_next_states()"]
    ActionSpace --> PossibleActions["dict[(x, rotations): state_properties]"]
    
    PossibleActions --> ActionSelection["AI selects best action"]
    ActionSelection --> StepExecution["step(action)"]
    StepExecution --> GameBoard
```

### State Property Calculations

The AI interface calculates four key properties that summarize the board state:

1. **Lines Cleared**: Number of complete rows removed in the current move
2. **Holes**: Empty cells below filled cells in each column
3. **Bumpiness**: Sum of absolute height differences between adjacent columns
4. **Height**: Total height of all columns combined

```python
def get_state_properties(self, board):
    lines_cleared, board = self.check_cleared_rows(board)
    holes = self.get_holes(board)
    bumpiness, height = self.get_bumpiness_and_height(board)
    return torch.FloatTensor([lines_cleared, holes, bumpiness, height])
```

**Sources:** [src/tetris.py:82-108]()

## Action Space and Next State Generation

The environment generates all possible next states for the current piece, enabling the AI to evaluate all available actions before making a decision.

```mermaid
flowchart TD
    CurrentPiece["current piece + piece_id"] --> RotationCheck["determine num_rotations"]
    RotationCheck --> O_Piece["O-piece: 1 rotation"]
    RotationCheck --> SZI_Pieces["S, Z, I pieces: 2 rotations"]
    RotationCheck --> TLJ_Pieces["T, L, J pieces: 4 rotations"]
    
    O_Piece --> GenerateStates["for each rotation"]
    SZI_Pieces --> GenerateStates
    TLJ_Pieces --> GenerateStates
    
    GenerateStates --> ValidPositions["for each valid x position"]
    ValidPositions --> DropSimulation["simulate piece drop"]
    DropSimulation --> CollisionCheck["check_collision()"]
    CollisionCheck --> PlacePiece["place piece on board"]
    PlacePiece --> StateProperties["get_state_properties()"]
    StateProperties --> ActionDict["states[(x, rotations)] = properties"]
    
    ActionDict --> AIDecision["AI selects best action"]
```

The `get_next_states()` method returns a dictionary mapping action tuples `(x, rotations)` to their resulting state properties, allowing the AI to evaluate all possible moves efficiently.

**Sources:** [src/tetris.py:110-132]()

## Game Mechanics Implementation

### Piece Movement and Collision Detection

The game implements standard Tetris mechanics with collision detection for piece placement and boundary checking.

| Method | Purpose | Key Logic |
|--------|---------|-----------|
| `check_collision()` | Validates piece placement | Checks board boundaries and existing pieces |
| `rotate()` | Rotates piece 90° clockwise | Matrix transformation |
| `truncate()` | Handles piece overflow | Removes conflicting rows when piece can't fit |
| `store()` | Places piece on board | Copies piece cells to board array |

### Line Clearing and Scoring

The scoring system rewards line clearing with exponential bonuses:
- Base score: 1 point per piece placed
- Line bonus: `(lines_cleared²) × width` additional points
- Game over penalty: -2 points

```python
score = 1 + (lines_cleared ** 2) * self.width
```

**Sources:** [src/tetris.py:153-232]()

## Rendering System

The environment provides visual rendering capabilities for training visualization and demonstration generation.

```mermaid
flowchart LR
    BoardState["board + current_piece"] --> ColorMapping["map to piece_colors"]
    ColorMapping --> ImageArray["numpy array (height, width, 3)"]
    ImageArray --> Scaling["resize to block_size"]
    Scaling --> GridLines["add grid lines"]
    GridLines --> InfoPanel["add score/stats panel"]
    InfoPanel --> VideoOutput["write to video (optional)"]
    InfoPanel --> DisplayOutput["cv2.imshow()"]
```

### Rendering Components

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Color mapping | `piece_colors` array lookup | Convert piece IDs to RGB values |
| Image scaling | PIL resize to `block_size` | Scale game to visible resolution |
| Grid overlay | Zero-value pixel lines | Visual separation of blocks |
| Statistics panel | OpenCV text rendering | Display score, pieces, lines cleared |
| Video recording | OpenCV VideoWriter | Generate demonstration videos |

**Sources:** [src/tetris.py:233-273]()

## Environment Interface Summary

The Tetris environment provides two primary interfaces:

### Training Interface
- `reset()`: Initialize new game and return initial state
- `step(action)`: Execute action and return (reward, done)
- `get_next_states()`: Generate all possible next states for current piece

### Evaluation Interface  
- `render()`: Visual display of current game state
- Game statistics tracking (score, pieces, lines cleared)
- Video generation for demonstration purposes

This dual interface design allows the same environment to serve both training (where speed is critical) and evaluation (where visualization is important) use cases effectively.

**Sources:** [src/tetris.py:14-273]()

---

# Page: Trained Model

# Trained Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trained_models/tetris](trained_models/tetris)

</details>



## Purpose and Scope

This document covers the serialized Deep Q-Network model file located at `trained_models/tetris`, which contains the learned parameters and architecture of a neural network trained to play Tetris. The model represents the final output of the training process and serves as the core decision-making component for AI gameplay.

For information about the neural network architecture design, see [Deep Q-Network Architecture](#2.1). For details on the training process that produces this model, see [Training Process](#3.1). For guidance on using this model for gameplay demonstration, see [Testing and Evaluation](#3.2).

## Model Architecture and Structure

The trained model is a serialized PyTorch `DeepQNetwork` instance with a three-layer sequential architecture. The model processes 4-dimensional game state features and outputs Q-values for action selection.

### Network Layer Configuration

```mermaid
graph TB
    Input["Input Features<br/>4 dimensions"] --> conv1["conv1<br/>Sequential Block"]
    conv1 --> conv2["conv2<br/>Sequential Block"] 
    conv2 --> conv3["conv3<br/>Sequential Block"]
    conv3 --> Output["Q-value Output<br/>1 dimension"]
    
    subgraph "conv1 Components"
        L1["Linear(4, 64)"]
        R1["ReLU()"]
        L1 --> R1
    end
    
    subgraph "conv2 Components"  
        L2["Linear(64, 64)"]
        R2["ReLU()"]
        L2 --> R2
    end
    
    subgraph "conv3 Components"
        L3["Linear(64, 1)"]
        L3
    end
```

**Sources:** [trained_models/tetris:4-30]()

### Model State Dictionary Structure

The serialized model contains the following parameter tensors:

| Layer | Parameter Type | Shape | Device | Description |
|-------|---------------|-------|--------|-------------|
| `conv1.0.weight` | Linear Weight | (64, 4) | cuda:0 | Input to hidden layer weights |
| `conv1.0.bias` | Linear Bias | (64,) | cuda:0 | Input to hidden layer biases |
| `conv2.0.weight` | Linear Weight | (64, 64) | cuda:0 | Hidden to hidden layer weights |
| `conv2.0.bias` | Linear Bias | (64,) | cuda:0 | Hidden to hidden layer biases |
| `conv3.0.weight` | Linear Weight | (1, 64) | cuda:0 | Hidden to output layer weights |
| `conv3.0.bias` | Linear Bias | (1,) | cuda:0 | Hidden to output layer biases |

**Sources:** [trained_models/tetris:14-30]()

## Serialization Format and Storage

The model is stored using PyTorch's standard serialization format, which uses Python's pickle protocol. The file contains both the model architecture definition and the trained parameter values.

### Model Class Reference

```mermaid
graph LR
    ModelFile["trained_models/tetris"] --> DeepQNetwork["DeepQNetwork Class"]
    DeepQNetwork --> SourceFile["src/deep_q_network.py"]
    
    subgraph "Model Attributes"
        Training["training: bool"]
        Parameters["_parameters: OrderedDict"]
        Modules["_modules: OrderedDict"]
        Buffers["_buffers: OrderedDict"]
    end
    
    DeepQNetwork --> Training
    DeepQNetwork --> Parameters
    DeepQNetwork --> Modules
    DeepQNetwork --> Buffers
```

**Sources:** [trained_models/tetris:4-6]()

### Device Configuration

The model is configured to run on CUDA (GPU) device, as evidenced by the tensor storage locations marked as `cuda:0`. This configuration affects model loading and inference performance.

**Sources:** [trained_models/tetris:2-4]()

## Model Parameters and Learned Weights

The trained model contains approximately 4,417 parameters distributed across the three layers:

- **Input Layer**: 4 × 64 + 64 = 320 parameters
- **Hidden Layer**: 64 × 64 + 64 = 4,160 parameters  
- **Output Layer**: 64 × 1 + 1 = 65 parameters

### Weight Initialization State

The model weights represent the final learned state after training completion. The actual weight values are stored as binary tensor data within the serialized file.

**Sources:** [trained_models/tetris:31-149]()

## Integration with System Components

The trained model serves as the bridge between the training system and the testing/evaluation system, providing the learned policy for Tetris gameplay.

### Model Loading and Usage Pipeline

```mermaid
sequenceDiagram
    participant TestScript as "test.py"
    participant ModelFile as "trained_models/tetris"
    participant DeepQNetwork as "DeepQNetwork Instance"
    participant TetrisEnv as "Tetris Environment"
    
    TestScript->>ModelFile: "torch.load()"
    ModelFile->>DeepQNetwork: "Load state_dict"
    TestScript->>DeepQNetwork: "model.eval()"
    
    loop "Gameplay Loop"
        TetrisEnv->>TestScript: "Get possible states"
        TestScript->>DeepQNetwork: "forward(states)"
        DeepQNetwork->>TestScript: "Q-values tensor"
        TestScript->>TetrisEnv: "Execute best action"
    end
```

**Sources:** [trained_models/tetris:1-149]()

### File System Location and Naming

The model file is stored with a simple naming convention:
- **Directory**: `trained_models/`
- **Filename**: `tetris`
- **Extension**: None (PyTorch convention)

This naming scheme allows the testing script to locate and load the model programmatically.

**Sources:** [trained_models/tetris:1]()

## Model Deployment and Runtime Characteristics

### Memory Requirements

The model requires minimal memory footprint due to its compact architecture:
- **Parameter Count**: ~4,417 floating-point parameters
- **Memory Usage**: Approximately 17.7 KB for parameters (4 bytes × 4,417)
- **Additional Overhead**: PyTorch model metadata and structure

### Inference Performance

The model's lightweight architecture enables fast inference suitable for real-time gameplay:
- **Forward Pass**: Single matrix multiplication through 3 layers
- **Input Processing**: 4-dimensional feature vector
- **Output Generation**: Single Q-value per state evaluation

**Sources:** [trained_models/tetris:14-149]()

---

# Page: Usage Guide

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

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deep_q_network.py](src/deep_q_network.py)
- [src/tetris.py](src/tetris.py)
- [train.py](train.py)

</details>



This document covers the deep reinforcement learning training process for the Tetris AI agent, including configuration parameters, training loop mechanics, experience replay, and model optimization. The training process transforms a randomly initialized neural network into an expert Tetris player through trial-and-error learning.

For information about the trained model output, see [Trained Model](#2.3). For details on testing and evaluation of trained models, see [Testing and Evaluation](#3.2).

## Training Configuration

The training process is configured through command-line arguments processed by the `get_args()` function. Key hyperparameters control the learning behavior and training duration.

### Core Training Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `batch_size` | 512 | Number of experiences sampled from replay memory per update |
| `lr` | 1e-3 | Learning rate for Adam optimizer |
| `gamma` | 0.99 | Discount factor for future rewards |
| `num_epochs` | 3000 | Total number of training episodes |
| `replay_memory_size` | 30000 | Maximum size of experience replay buffer |
| `save_interval` | 1000 | Episode interval for saving model checkpoints |

### Exploration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `initial_epsilon` | 1.0 | Starting probability of random action selection |
| `final_epsilon` | 1e-3 | Minimum probability of random action selection |
| `num_decay_epochs` | 2000 | Episodes over which epsilon decays linearly |

**Training Loop Configuration**
```mermaid
graph TD
    Args["get_args()"] --> Config["Training Configuration"]
    Config --> Env["Tetris(width, height, block_size)"]
    Config --> Model["DeepQNetwork()"]
    Config --> Optimizer["torch.optim.Adam(model.parameters(), lr)"]
    Config --> Criterion["nn.MSELoss()"]
    Config --> ReplayMemory["deque(maxlen=replay_memory_size)"]
    Config --> Writer["SummaryWriter(log_path)"]
    
    Env --> TrainLoop["Training Loop"]
    Model --> TrainLoop
    Optimizer --> TrainLoop
    Criterion --> TrainLoop
    ReplayMemory --> TrainLoop
    Writer --> TrainLoop
```

Sources: [train.py:19-39](), [train.py:42-61]()

## Training Loop Overview

The main training loop in the `train()` function implements the Deep Q-Learning algorithm with experience replay. Each iteration involves state evaluation, action selection, environment interaction, and model updates.

### Training Episode Flow

**Episode Execution Process**
```mermaid
sequenceDiagram
    participant TL as "Training Loop"
    participant Env as "Tetris Environment"
    participant Model as "DeepQNetwork"
    participant RM as "Replay Memory"
    participant Opt as "Optimizer"
    
    TL->>Env: "env.get_next_states()"
    Env->>TL: "next_steps (actions, states)"
    TL->>Model: "model(next_states)"
    Model->>TL: "Q-value predictions"
    TL->>TL: "epsilon_greedy_selection()"
    TL->>Env: "env.step(action)"
    Env->>TL: "reward, done"
    TL->>RM: "replay_memory.append([state, reward, next_state, done])"
    
    alt "Game Episode Complete"
        TL->>RM: "sample(replay_memory, batch_size)"
        RM->>TL: "experience_batch"
        TL->>Model: "model(state_batch)"
        Model->>TL: "current_q_values"
        TL->>Model: "model(next_state_batch)"
        Model->>TL: "next_q_values"
        TL->>TL: "compute_target_q_values()"
        TL->>Opt: "optimizer.step()"
    end
```

### Training Loop Components

The training loop processes game episodes and updates the model when episodes complete:

1. **State Evaluation**: `env.get_next_states()` generates all possible next states
2. **Action Selection**: Epsilon-greedy strategy balances exploration and exploitation
3. **Environment Interaction**: `env.step(action)` executes the chosen action
4. **Experience Storage**: Store transition in `replay_memory`
5. **Model Updates**: Sample experiences and update Q-network parameters

Sources: [train.py:63-103](), [train.py:104-128]()

## Experience Replay System

The experience replay mechanism stores and samples past experiences to improve learning stability and sample efficiency. The system uses a circular buffer to maintain a fixed-size memory of recent experiences.

### Replay Memory Structure

**Experience Replay Components**
```mermaid
graph TD
    Experience["Experience Tuple"] --> State["state: torch.FloatTensor"]
    Experience --> Reward["reward: float"]
    Experience --> NextState["next_state: torch.FloatTensor"]
    Experience --> Done["done: bool"]
    
    ReplayMemory["deque(maxlen=replay_memory_size)"] --> Experience
    
    Sample["sample(replay_memory, batch_size)"] --> Batch["Experience Batch"]
    Batch --> StateBatch["state_batch: torch.stack()"]
    Batch --> RewardBatch["reward_batch: torch.from_numpy()"]
    Batch --> NextStateBatch["next_state_batch: torch.stack()"]
    Batch --> DoneBatch["done_batch: list"]
    
    ReplayMemory --> Sample
```

### Experience Storage and Sampling

The replay memory stores experiences as tuples: `[state, reward, next_state, done]`. Training begins when the replay memory contains at least 10% of its maximum capacity.

| Operation | Implementation | Purpose |
|-----------|----------------|---------|
| Storage | `replay_memory.append([state, reward, next_state, done])` | Add new experience |
| Sampling | `sample(replay_memory, min(len(replay_memory), batch_size))` | Random batch selection |
| Batch Processing | `torch.stack(tuple(state for state in state_batch))` | Convert to tensors |

Sources: [train.py:61](), [train.py:90](), [train.py:104-113]()

## Action Selection Strategy

The training uses epsilon-greedy exploration to balance learning new strategies (exploration) with using learned knowledge (exploitation). The epsilon value decays linearly from `initial_epsilon` to `final_epsilon` over `num_decay_epochs` episodes.

### Epsilon-Greedy Implementation

**Action Selection Process**
```mermaid
flowchart TD
    NextStates["env.get_next_states()"] --> StateEval["next_actions, next_states = zip(*next_steps.items())"]
    StateEval --> ModelPred["model(next_states)"]
    ModelPred --> Predictions["predictions = model(next_states)[:, 0]"]
    
    EpsilonCalc["epsilon = final_epsilon + (max(num_decay_epochs - epoch, 0) * (initial_epsilon - final_epsilon) / num_decay_epochs)"] --> RandomCheck["u = random()"]
    RandomCheck --> Decision{"u <= epsilon"}
    
    Decision -->|"True (Explore)"| RandomAction["index = randint(0, len(next_steps) - 1)"]
    Decision -->|"False (Exploit)"| GreedyAction["index = torch.argmax(predictions).item()"]
    
    RandomAction --> ActionExec["action = next_actions[index]"]
    GreedyAction --> ActionExec
    ActionExec --> EnvStep["env.step(action)"]
```

### Epsilon Decay Schedule

The epsilon decay follows a linear schedule:
```
epsilon = final_epsilon + (max(num_decay_epochs - epoch, 0) * (initial_epsilon - final_epsilon) / num_decay_epochs)
```

- **Early Training**: High epsilon (≈1.0) promotes exploration
- **Mid Training**: Gradual decay balances exploration and exploitation  
- **Late Training**: Low epsilon (≈0.001) focuses on exploitation

Sources: [train.py:64-84]()

## Model Updates and Optimization

The Deep Q-Network is updated using temporal difference learning with target Q-values computed from the Bellman equation. The training uses Mean Squared Error loss and Adam optimization.

### Q-Value Update Process

**Target Q-Value Computation**
```mermaid
graph TD
    CurrentQ["q_values = model(state_batch)"] --> Loss["MSE Loss"]
    
    NextQ["next_prediction_batch = model(next_state_batch)"] --> TargetCalc["Target Q-Value Calculation"]
    RewardBatch["reward_batch"] --> TargetCalc
    DoneBatch["done_batch"] --> TargetCalc
    Gamma["gamma = 0.99"] --> TargetCalc
    
    TargetCalc --> YBatch["y_batch = reward if done else reward + gamma * prediction"]
    YBatch --> Loss
    
    Loss --> Backward["loss.backward()"]
    Backward --> OptStep["optimizer.step()"]
    OptStep --> ZeroGrad["optimizer.zero_grad()"]
```

### Bellman Equation Implementation

The target Q-values are computed using the Bellman equation:
- **Terminal states**: `y = reward`
- **Non-terminal states**: `y = reward + γ * max_a Q(next_state, a)`

The model update process:
1. **Forward Pass**: Compute current Q-values for state batch
2. **Target Computation**: Calculate target Q-values using next state predictions
3. **Loss Calculation**: MSE between current and target Q-values
4. **Backward Pass**: Compute gradients via `loss.backward()`
5. **Parameter Update**: Apply gradients using `optimizer.step()`

Sources: [train.py:115-128]()

## Progress Monitoring and Model Persistence

The training process includes comprehensive logging and model checkpointing to monitor progress and preserve learned policies.

### Training Metrics

**TensorBoard Logging**
```mermaid
graph TD
    GameComplete["Game Episode Complete"] --> Metrics["Training Metrics"]
    Metrics --> Score["final_score = env.score"]
    Metrics --> Pieces["final_tetrominoes = env.tetrominoes"]  
    Metrics --> Lines["final_cleared_lines = env.cleared_lines"]
    
    Score --> TBScore["writer.add_scalar('Train/Score', final_score, epoch)"]
    Pieces --> TBPieces["writer.add_scalar('Train/Tetrominoes', final_tetrominoes, epoch)"]
    Lines --> TBLines["writer.add_scalar('Train/Cleared lines', final_cleared_lines, epoch)"]
    
    TBScore --> Dashboard["TensorBoard Dashboard"]
    TBPieces --> Dashboard
    TBLines --> Dashboard
```

### Model Checkpointing

The training process saves model checkpoints at regular intervals:

| Checkpoint Type | Trigger | File Path |
|----------------|---------|-----------|
| Interval Checkpoint | Every `save_interval` epochs | `{saved_path}/tetris_{epoch}` |
| Final Model | Training completion | `{saved_path}/tetris` |

The checkpointing logic:
```python
if epoch > 0 and epoch % opt.save_interval == 0:
    torch.save(model, "{}/tetris_{}".format(opt.saved_path, epoch))
```

### Console Output

Training progress is displayed with episode statistics:
```
Epoch: {epoch}/{num_epochs}, Action: {action}, Score: {final_score}, Tetrominoes {final_tetrominoes}, Cleared lines: {final_cleared_lines}
```

Sources: [train.py:130-144]()

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/tetris.gif](demo/tetris.gif)
- [test.py](test.py)
- [trained_models/tetris](trained_models/tetris)

</details>



This section covers the evaluation of trained Deep Q-Network models for Tetris gameplay, including model loading, gameplay demonstration, and video output generation. The testing system allows users to visualize the performance of trained AI agents and create video demonstrations of their gameplay.

For information about the training process, see [Training Process](#3.1). For details about the neural network architecture, see [Deep Q-Network Architecture](#2.1).

## Purpose and Scope

The testing and evaluation system provides functionality to:

- Load pre-trained DQN models from disk
- Execute trained models on the Tetris environment
- Generate real-time gameplay demonstrations
- Create video recordings of AI performance
- Evaluate model behavior through visual observation

The primary entry point is the `test.py` script, which orchestrates the entire evaluation pipeline.

## Model Loading and Evaluation

### Model Loading Process

The system loads trained models using PyTorch's serialization mechanism. The model loading process handles both CUDA and CPU environments automatically:

```mermaid
flowchart TD
    A["test.py:25-34"] --> B["Check CUDA availability"]
    B --> C{"CUDA available?"}
    C -->|Yes| D["torch.load with CUDA"]
    C -->|No| E["torch.load with CPU mapping"]
    D --> F["model.eval()"]
    E --> F
    F --> G["model.cuda() if available"]
    G --> H["Model ready for evaluation"]
```

**Model Loading Implementation**

The model loading logic implements device-aware loading to ensure compatibility across different hardware configurations:

| Step | Code Location | Description |
|------|---------------|-------------|
| CUDA Check | [test.py:26-29]() | Sets random seed based on available hardware |
| Model Load | [test.py:30-33]() | Loads model with appropriate device mapping |
| Evaluation Mode | [test.py:34]() | Sets model to evaluation mode (disables dropout/batch norm) |
| Device Transfer | [test.py:37-38]() | Moves model to CUDA if available |

Sources: [test.py:25-38]()

### Evaluation Configuration

The evaluation system accepts several configuration parameters through command-line arguments:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--width` | 10 | Game board width |
| `--height` | 20 | Game board height |
| `--block_size` | 30 | Visual block size in pixels |
| `--fps` | 300 | Video output frame rate |
| `--saved_path` | "trained_models" | Directory containing trained models |
| `--output` | "output.mp4" | Output video filename |

Sources: [test.py:10-22]()

## Gameplay Demonstration

### Demonstration Workflow

The gameplay demonstration follows a continuous evaluation loop that mirrors the training environment but uses the trained model for action selection:

```mermaid
sequenceDiagram
    participant T as "test.py"
    participant E as "Tetris Environment"
    participant M as "Trained Model"
    participant V as "VideoWriter"
    
    T->>E: "env.reset()"
    
    loop "Until game over"
        E->>T: "get_next_states()"
        T->>T: "Extract actions and states"
        T->>T: "torch.stack(states)"
        T->>M: "model(states)"
        M->>T: "Q-value predictions"
        T->>T: "torch.argmax(predictions)"
        T->>E: "env.step(action, render=True)"
        E->>V: "Render frame to video"
        E->>T: "done flag"
    end
    
    T->>V: "out.release()"
```

**Action Selection Process**

The system uses a deterministic action selection strategy during evaluation, always choosing the action with the highest predicted Q-value:

1. **State Generation**: Environment generates all possible next states
2. **Batch Processing**: States are stacked into a tensor batch
3. **Q-Value Prediction**: Model predicts Q-values for all states
4. **Action Selection**: `torch.argmax` selects the highest-value action
5. **Execution**: Selected action is executed in the environment

Sources: [test.py:41-54]()

### State Processing Pipeline

```mermaid
graph TB
    A["env.get_next_states()"] --> B["Extract next_actions, next_states"]
    B --> C["torch.stack(next_states)"]
    C --> D{"CUDA available?"}
    D -->|Yes| E["next_states.cuda()"]
    D -->|No| F["Keep on CPU"]
    E --> G["model(next_states)"]
    F --> G
    G --> H["predictions[:, 0]"]
    H --> I["torch.argmax(predictions)"]
    I --> J["action = next_actions[index]"]
    J --> K["env.step(action, render=True, video=out)"]
```

The state processing pipeline ensures that:
- All possible next states are evaluated simultaneously
- Device placement matches the model's location
- Only the first output dimension is used (Q-values)
- The optimal action is selected deterministically

Sources: [test.py:42-50]()

## Video Output Generation

### Video Recording Configuration

The system uses OpenCV's `VideoWriter` to create video recordings of gameplay demonstrations:

```mermaid
graph LR
    A["cv2.VideoWriter"] --> B["Codec: MJPG"]
    B --> C["FPS: configurable"]
    C --> D["Resolution: 1.5*width*block_size x height*block_size"]
    D --> E["Frame capture from env.step()"]
    E --> F["Video file output"]
```

**Video Parameters**

| Parameter | Calculation | Purpose |
|-----------|-------------|---------|
| Width | `1.5 * opt.width * opt.block_size` | Accommodates game board and UI elements |
| Height | `opt.height * opt.block_size` | Matches game board height |
| Codec | `cv2.VideoWriter_fourcc(*"MJPG")` | MJPEG compression for compatibility |
| FPS | `opt.fps` | Configurable frame rate |

Sources: [test.py:39-40]()

### Frame Capture Integration

The video recording is integrated into the game loop through the `render` and `video` parameters of the `env.step()` method:

```mermaid
flowchart TD
    A["env.step(action, render=True, video=out)"] --> B["Game state update"]
    B --> C["Visual rendering"]
    C --> D["Frame capture"]
    D --> E["Write to video buffer"]
    E --> F{"Game done?"}
    F -->|No| A
    F -->|Yes| G["out.release()"]
```

Sources: [test.py:50-53]()

## Evaluation Process

### Performance Assessment

The evaluation system focuses on visual assessment of model performance rather than quantitative metrics. Key observable behaviors include:

- **Piece Placement Strategy**: How the model positions Tetris pieces
- **Line Clearing Efficiency**: Success rate in clearing lines
- **Game Duration**: How long the model can maintain gameplay
- **Decision Quality**: Appropriateness of action selections

### Evaluation Metrics

While the system doesn't compute explicit metrics, the following can be observed:

| Metric | Observation Method | Significance |
|--------|-------------------|--------------|
| Game Score | Visual score display | Overall performance |
| Lines Cleared | Game statistics | Efficiency measure |
| Game Duration | Video length | Survival capability |
| Decision Speed | Real-time performance | Model responsiveness |

Sources: [test.py:25-55]()

## Usage Examples

### Basic Evaluation

```bash
python test.py
```

This runs evaluation with default parameters, loading the model from `trained_models/tetris` and creating `output.mp4`.

### Custom Configuration

```bash
python test.py --width 15 --height 25 --fps 60 --output demo.mp4
```

This creates a demonstration with a larger game board and lower frame rate for smoother playback.

### High-Speed Evaluation

```bash
python test.py --fps 1000 --output speed_test.mp4
```

This generates a fast-paced demonstration for quick performance assessment.

Sources: [test.py:58-61]()

## Output Artifacts

The testing system produces two primary outputs:

1. **Video File**: MP4 format recording of gameplay demonstration
2. **Console Output**: Real-time game state information during execution

The video demonstration is also available as a pre-generated GIF file for quick reference.

Sources: [test.py:39-40](), [demo/tetris.gif:1-1]()

---

# Page: Demo and Results

# Demo and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/tetris.gif](demo/tetris.gif)

</details>



This document showcases the performance of the trained Deep Q-Network agent through visual demonstrations and analysis of the system's Tetris-playing capabilities. It covers the demo generation process, visual results, and performance interpretation.

For information about the training process that produces these models, see [Training Process](#3.1). For details about testing and evaluation procedures, see [Testing and Evaluation](#3.2).

## Demo Generation Process

The system generates visual demonstrations through the `test.py` script, which loads a trained model and records the AI agent's gameplay. The process involves model loading, game initialization, and video capture.

### Test Script Workflow

```mermaid
flowchart TD
    Start["test.py execution"] --> LoadModel["Load trained model<br/>from trained_models/tetris"]
    LoadModel --> InitEnv["Initialize Tetris environment<br/>src/tetris.py"]
    InitEnv --> SetupCapture["Setup video capture<br/>OpenCV VideoWriter"]
    SetupCapture --> GameLoop["Game loop"]
    
    GameLoop --> GetStates["Get possible next states<br/>Tetris.get_next_states()"]
    GetStates --> Predict["Predict Q-values<br/>DeepQNetwork.forward()"]
    Predict --> SelectAction["Select best action<br/>argmax(predictions)"]
    SelectAction --> ExecuteAction["Execute action<br/>Tetris.step()"]
    ExecuteAction --> CaptureFrame["Capture game frame<br/>cv2.VideoWriter.write()"]
    CaptureFrame --> CheckGameOver{"Game over?"}
    
    CheckGameOver -->|No| GetStates
    CheckGameOver -->|Yes| SaveVideo["Save demo video<br/>demo/tetris.gif"]
    SaveVideo --> End["Demo complete"]
```

Sources: [test.py](), [src/tetris.py](), [src/deep_q_network.py]()

### Model Loading and Inference Pipeline

```mermaid
sequenceDiagram
    participant TestScript as "test.py"
    participant ModelFile as "trained_models/tetris"
    participant DQN as "DeepQNetwork"
    participant TetrisEnv as "Tetris Environment"
    participant VideoWriter as "cv2.VideoWriter"
    
    TestScript->>ModelFile: "torch.load(model_path)"
    ModelFile->>DQN: "Load trained parameters"
    TestScript->>TetrisEnv: "Initialize game state"
    TestScript->>VideoWriter: "Setup video capture"
    
    loop "Gameplay Loop"
        TetrisEnv->>TestScript: "Current board state"
        TestScript->>TetrisEnv: "get_next_states()"
        TetrisEnv->>TestScript: "All possible next states"
        TestScript->>DQN: "forward(states)"
        DQN->>TestScript: "Q-value predictions"
        TestScript->>TetrisEnv: "step(best_action)"
        TetrisEnv->>TestScript: "Updated game state"
        TestScript->>VideoWriter: "write(frame)"
    end
    
    TestScript->>VideoWriter: "release()"
```

Sources: [test.py](), [trained_models/tetris](), [src/deep_q_network.py](), [src/tetris.py]()

## Visual Demonstration Results

The primary demonstration output is a visual record of the AI agent's gameplay performance, showing the decision-making process and game execution in real-time.

### Demo Output Specifications

| Component | Details |
|-----------|---------|
| **Output File** | `demo/tetris.gif` |
| **Video Format** | Animated GIF |
| **Frame Source** | Live Tetris gameplay |
| **Capture Method** | OpenCV VideoWriter |
| **Content** | AI agent playing Tetris with optimal moves |

### Performance Characteristics

The demo showcases several key performance aspects of the trained agent:

```mermaid
graph TB
    subgraph "Gameplay Performance"
        LineClearing["Efficient Line Clearing<br/>Prioritizes multiple lines"]
        Positioning["Optimal Piece Placement<br/>Minimizes holes and gaps"]
        Strategy["Strategic Planning<br/>Considers future states"]
    end
    
    subgraph "State Analysis"
        StateFeatures["State Features Analysis<br/>• Lines cleared<br/>• Holes count<br/>• Bumpiness<br/>• Height"]
        QValues["Q-Value Predictions<br/>Neural network output"]
        ActionSelection["Action Selection<br/>argmax(Q-values)"]
    end
    
    subgraph "Visual Output"
        GameRender["Game Rendering<br/>Tetris board display"]
        VideoCapture["Video Capture<br/>Frame recording"]
        DemoFile["demo/tetris.gif<br/>Final demonstration"]
    end
    
    StateFeatures --> QValues
    QValues --> ActionSelection
    ActionSelection --> LineClearing
    ActionSelection --> Positioning
    ActionSelection --> Strategy
    
    LineClearing --> GameRender
    Positioning --> GameRender
    Strategy --> GameRender
    GameRender --> VideoCapture
    VideoCapture --> DemoFile
```

Sources: [demo/tetris.gif](), [src/tetris.py](), [src/deep_q_network.py]()

## Performance Analysis

The demonstration reveals specific behavioral patterns and performance metrics that indicate the effectiveness of the Deep Q-Learning approach for Tetris gameplay.

### Decision-Making Patterns

The AI agent demonstrates several learned behaviors:

| Behavior | Description | Code Reference |
|----------|-------------|----------------|
| **Hole Avoidance** | Minimizes creation of unfillable gaps | [src/tetris.py]() - `get_holes()` |
| **Height Management** | Keeps overall board height low | [src/tetris.py]() - `get_height()` |
| **Line Completion** | Prioritizes actions that clear multiple lines | [src/tetris.py]() - `get_lines_cleared()` |
| **Surface Smoothing** | Reduces board surface bumpiness | [src/tetris.py]() - `get_bumpiness()` |

### State Evaluation Process

```mermaid
flowchart LR
    subgraph "Input Processing"
        BoardState["Current Board State<br/>20x10 matrix"]
        PieceState["Current Piece<br/>Shape and position"]
    end
    
    subgraph "State Generation"
        PossibleStates["All Possible Next States<br/>Tetris.get_next_states()"]
        StateProps["State Properties<br/>4-dimensional vectors"]
    end
    
    subgraph "Neural Network"
        DQNInput["DQN Input Layer<br/>4 features per state"]
        DQNOutput["DQN Output<br/>Q-values"]
    end
    
    subgraph "Action Selection"
        BestAction["Best Action<br/>argmax(Q-values)"]
        Execution["Action Execution<br/>Tetris.step()"]
    end
    
    BoardState --> PossibleStates
    PieceState --> PossibleStates
    PossibleStates --> StateProps
    StateProps --> DQNInput
    DQNInput --> DQNOutput
    DQNOutput --> BestAction
    BestAction --> Execution
```

Sources: [src/tetris.py](), [src/deep_q_network.py](), [test.py]()

## Result Interpretation

The demonstration results provide insights into the learned policy and the effectiveness of the Deep Q-Learning approach for Tetris gameplay.

### Model Performance Indicators

The visual demonstration reveals several performance indicators:

- **Survival Time**: Duration the agent can maintain gameplay without game over
- **Line Clearing Efficiency**: Frequency and effectiveness of line completions
- **Board Management**: Ability to maintain playable board configurations
- **Strategic Depth**: Evidence of multi-move planning and optimization

### Comparison with Training Objectives

The demo results can be evaluated against the training objectives encoded in the state representation:

| Training Objective | Demo Evidence | Implementation |
|-------------------|---------------|----------------|
| **Maximize Lines Cleared** | Frequent line completions | [src/tetris.py]() - reward structure |
| **Minimize Holes** | Clean board maintenance | [src/tetris.py]() - `get_holes()` |
| **Optimize Height** | Low vertical buildup | [src/tetris.py]() - `get_height()` |
| **Reduce Bumpiness** | Smooth surface patterns | [src/tetris.py]() - `get_bumpiness()` |

### Access to Additional Demonstrations

The repository provides multiple ways to access demonstration content:

- **Local Demo**: `demo/tetris.gif` - Animated GIF of gameplay
- **External Demo**: YouTube demonstration for extended viewing
- **Live Testing**: Execute `python test.py` to generate new demonstrations

Sources: [README.md:1-31](), [demo/tetris.gif](), [test.py]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the legal terms and conditions governing the use, modification, and distribution of the Tetris Deep Q-Learning codebase. The license defines the rights and obligations of users who wish to use, modify, or redistribute any part of this software system.

## License Overview

The Tetris Deep Q-Learning repository is distributed under the MIT License, which is a permissive open-source license that allows broad usage rights while maintaining minimal restrictions. The license applies to all components of the system including the neural network implementation, game environment, training scripts, and associated documentation.

### License Details

| **License Type** | MIT License |
|------------------|-------------|
| **Copyright Holder** | Viet Nguyen |
| **Copyright Year** | 2020 |
| **License File** | `LICENSE` |

The complete license text is located in [LICENSE:1-22]() and follows the standard MIT License format with specific copyright attribution to Viet Nguyen.

Sources: [LICENSE:1-22]()

## Usage Rights

The MIT License grants users extensive rights to use and modify the software without restriction. The following rights are explicitly granted:

```mermaid
graph TB
    subgraph "Granted Rights"
        Use["Use"]
        Modify["Modify"] 
        Publish["Publish"]
        Distribute["Distribute"]
        Sublicense["Sublicense"]
        Sell["Sell"]
    end
    
    subgraph "Code Components"
        TrainScript["train.py"]
        TestScript["test.py"]
        DQN["src/deep_q_network.py"]
        TetrisGame["src/tetris.py"]
        TrainedModel["trained_models/tetris"]
    end
    
    subgraph "Documentation"
        License["LICENSE"]
        ReadMe["README.md"]
        Demo["demo/tetris.gif"]
    end
    
    Use --> TrainScript
    Use --> TestScript
    Use --> DQN
    Use --> TetrisGame
    Use --> TrainedModel
    
    Modify --> TrainScript
    Modify --> TestScript
    Modify --> DQN
    Modify --> TetrisGame
    
    Distribute --> License
    Distribute --> ReadMe
    Distribute --> Demo
    
    Sublicense --> TrainScript
    Sublicense --> TestScript
    Sublicense --> DQN
    Sublicense --> TetrisGame
    
    Sell --> TrainScript
    Sell --> TestScript
    Sell --> DQN
    Sell --> TetrisGame
    Sell --> TrainedModel
```

**Licensed Rights for Code Components**

Users may exercise these rights without restriction on all system components:

- **Training System**: `train.py` and associated training logic
- **Testing System**: `test.py` and evaluation scripts  
- **Neural Network**: `src/deep_q_network.py` and the `DeepQNetwork` class
- **Game Environment**: `src/tetris.py` and the `Tetris` class
- **Trained Models**: `trained_models/tetris` and serialized network weights

Sources: [LICENSE:5-10]()

## Distribution Requirements

Any distribution of the software or substantial portions thereof must comply with specific attribution requirements. The license mandates inclusion of copyright notice and license terms in all distributed copies.

### Required Attribution Elements

```mermaid
flowchart TD
    subgraph "Distribution Package"
        SourceCode["Source Code Files"]
        Documentation["Documentation Files"]
        BinaryFiles["Binary/Compiled Files"]
    end
    
    subgraph "Required Inclusions"
        CopyrightNotice["Copyright Notice<br/>© 2020 Viet Nguyen"]
        LicenseNotice["License Notice<br/>MIT License Terms"]
        PermissionNotice["Permission Notice<br/>Lines 5-10 of LICENSE"]
    end
    
    subgraph "Distribution Channels"
        DirectDownload["Direct Download"]
        PackageManager["Package Manager"]
        ForkRepository["Fork Repository"]
        ModifiedVersion["Modified Version"]
    end
    
    SourceCode --> CopyrightNotice
    Documentation --> CopyrightNotice
    BinaryFiles --> CopyrightNotice
    
    SourceCode --> LicenseNotice
    Documentation --> LicenseNotice
    BinaryFiles --> LicenseNotice
    
    SourceCode --> PermissionNotice
    Documentation --> PermissionNotice
    BinaryFiles --> PermissionNotice
    
    CopyrightNotice --> DirectDownload
    CopyrightNotice --> PackageManager
    CopyrightNotice --> ForkRepository
    CopyrightNotice --> ModifiedVersion
    
    LicenseNotice --> DirectDownload
    LicenseNotice --> PackageManager
    LicenseNotice --> ForkRepository
    LicenseNotice --> ModifiedVersion
```

**Mandatory Attribution Requirements**

All distributions must include:

1. **Copyright Notice**: [LICENSE:3]() - `Copyright (c) 2020 Viet Nguyen`
2. **License Text**: [LICENSE:12-13]() - Complete MIT License terms
3. **Permission Notice**: [LICENSE:5-10]() - Usage rights declaration

Sources: [LICENSE:12-13]()

## Warranty and Liability Disclaimers

The MIT License includes comprehensive warranty disclaimers and liability limitations that apply to all components of the Tetris Deep Q-Learning system.

### Warranty Disclaimer

The software is provided "as is" without warranty of any kind, as specified in [LICENSE:15-17](). This disclaimer applies to:

| **Component** | **Warranty Status** |
|---------------|---------------------|
| `DeepQNetwork` class | No warranty |
| `Tetris` game environment | No warranty |
| `train.py` training process | No warranty |
| `test.py` evaluation system | No warranty |
| `trained_models/tetris` | No warranty |
| Demo outputs | No warranty |

### Liability Limitations

The license explicitly limits liability for damages arising from software use [LICENSE:18-21](). The copyright holder and contributors are not liable for:

- Direct damages from software defects
- Indirect damages from usage
- Consequential damages from distribution
- Claims arising from contract, tort, or other legal theories

Sources: [LICENSE:15-21]()

## License Compliance Workflow

Organizations and individuals using this software should follow established procedures to ensure license compliance:

```mermaid
sequenceDiagram
    participant User
    participant Repository as "Repository"
    participant License as "LICENSE File"
    participant Distribution as "Distribution Package"
    participant Legal as "Legal Compliance"
    
    User->>Repository: "Access codebase"
    Repository->>License: "Review license terms"
    License->>User: "MIT License terms"
    
    User->>User: "Develop modifications"
    User->>Distribution: "Prepare distribution"
    
    Distribution->>License: "Include copyright notice"
    Distribution->>License: "Include license text"
    Distribution->>Legal: "Verify compliance"
    
    Legal->>User: "Approved for distribution"
    User->>Repository: "Distribute derivative work"
    
    Note over User,Repository: "License obligations fulfilled"
```

**Compliance Checklist**

For any distribution of this software:

1. ✅ Include complete [LICENSE:1-22]() file
2. ✅ Maintain copyright notice `Copyright (c) 2020 Viet Nguyen`
3. ✅ Include permission text from [LICENSE:5-10]()
4. ✅ Include warranty disclaimer from [LICENSE:15-17]()
5. ✅ Include liability limitation from [LICENSE:18-21]()

Sources: [LICENSE:1-22]()