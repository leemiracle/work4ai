<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Tetris-deep-Q-learning-pytorch · page 4 Demo and Results · fetched 2026-12-07 -->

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

