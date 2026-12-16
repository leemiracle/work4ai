# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Super Mario Bros A3C reinforcement learning system, a PyTorch implementation that trains autonomous agents to play Super Mario Bros using the Asynchronous Advantage Actor-Critic (A3C) algorithm. The system demonstrates deep reinforcement learning principles through parallel worker training, neural network-based decision making, and custom environment integration.

This page introduces the system's core concepts and architecture. For detailed information about specific subsystems, see [System Architecture](#2), [Training and Testing](#3), and [Demonstrations and Outputs](#4).

## System Description

The Super Mario Bros A3C system implements the asynchronous reinforcement learning algorithm introduced in "Asynchronous Methods for Deep Reinforcement Learning" to train agents that can autonomously navigate and complete Super Mario Bros levels. The system uses multiple parallel workers that explore the game environment simultaneously, sharing knowledge through a global neural network model.

The implementation focuses on simplicity and clarity while maintaining algorithmic correctness. Key capabilities include:

- Asynchronous training with multiple worker processes
- ActorCritic neural network with convolutional and LSTM layers  
- Custom environment wrappers for reward shaping and frame processing
- Video recording and demonstration generation
- Pre-trained model loading and evaluation

## System Architecture

**Main Components Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        train_py["train.py"]
        test_py["test.py"]
    end
    
    subgraph "Core Implementation [src/]"
        model_py["model.py<br/>ActorCritic class"]
        env_py["env.py<br/>create_train_env()<br/>create_test_env()"]
    end
    
    subgraph "External Dependencies"
        gym_mario["gym_super_mario_bros"]
        pytorch["PyTorch"]
        opencv["cv2"]
    end
    
    subgraph "Outputs"
        demo_videos["demo/*.gif"]
        training_videos["video_*.mp4"]
        saved_models["*.pth files"]
    end
    
    train_py --> model_py
    train_py --> env_py
    test_py --> model_py
    test_py --> env_py
    
    model_py --> pytorch
    env_py --> gym_mario
    env_py --> opencv
    
    train_py --> training_videos
    train_py --> saved_models
    test_py --> demo_videos
```

Sources: [README.md:1-67]()

**Training and Testing Workflow**

```mermaid
sequenceDiagram
    participant User
    participant train_py
    participant test_py
    participant ActorCritic
    participant create_train_env
    participant create_test_env
    participant mario_env["gym_super_mario_bros"]
    
    Note over User, mario_env: Training Workflow
    User->>train_py: "python train.py"
    train_py->>ActorCritic: "Initialize global model"
    train_py->>create_train_env: "Setup training environment"
    create_train_env->>mario_env: "Create wrapped environment"
    train_py->>train_py: "Spawn multiple workers"
    loop "Asynchronous Training"
        train_py->>mario_env: "Worker explores environment"
        mario_env->>train_py: "Return state, reward, done"
        train_py->>ActorCritic: "Update global model"
    end
    
    Note over User, mario_env: Testing Workflow  
    User->>test_py: "python test.py"
    test_py->>ActorCritic: "Load trained model"
    test_py->>create_test_env: "Setup test environment"
    create_test_env->>mario_env: "Create recording environment"
    test_py->>mario_env: "Run agent episodes"
    mario_env->>test_py: "Generate demo videos"
```

Sources: [README.md:49-51]()

## Key Components

| Component | File Location | Primary Function |
|-----------|---------------|------------------|
| Training System | `train.py` | Orchestrates A3C training with multiple workers |
| Testing System | `test.py` | Evaluates trained models and generates demos |
| Neural Network | `src/model.py` | ActorCritic implementation with CNN + LSTM |
| Environment Setup | `src/env.py` | Custom wrappers for Super Mario Bros environment |
| Demo Outputs | `demo/video_*.gif` | Visual demonstrations of agent performance |
| Training Videos | `video_*.mp4` | Recorded training sessions and results |

Sources: [README.md:1-67]()

## A3C Algorithm Implementation

The system implements the three core aspects of A3C:

**Actor-Critic Architecture**: The `ActorCritic` class combines policy learning (actor) and value estimation (critic) in a single neural network. The actor outputs action probabilities while the critic estimates state values for advantage calculation.

**Advantage Computation**: Instead of raw rewards, the system uses advantage values that compare actions against expected baseline performance, leading to more stable learning.

**Asynchronous Training**: Multiple worker processes explore different parts of the environment simultaneously, updating a shared global model to accelerate learning and reduce correlation between experiences.

Sources: [README.md:38-45]()

## Usage

The system provides two main entry points:

- **Training**: Execute `python train.py` to start A3C training with multiple workers
- **Testing**: Execute `python test.py` to evaluate trained models and generate demonstration videos

Pre-trained models are available for immediate testing, and the system generates both training progress videos and final demonstration clips showing agent performance across various Super Mario Bros levels.

Sources: [README.md:49-55]()

## Technical Requirements

The system requires:
- Python 3.6+
- PyTorch for neural network implementation
- OpenCV (cv2) for image processing
- Gym environment framework
- gym_super_mario_bros for game environment
- NumPy for numerical operations

Sources: [README.md:57-63]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the overall architecture of the Super Mario Bros A3C reinforcement learning system and explains how the main components interact to implement asynchronous advantage actor-critic training. The architecture consists of core A3C training components, neural network models, environment wrappers, and output systems that work together to train an agent to play Super Mario Bros.

For detailed information about the neural network implementation, see [Neural Network Model](#2.1). For environment setup and custom wrappers, see [Environment System](#2.2). For training and testing workflows, see [Training and Testing](#3).

## High-Level System Components

The system implements the A3C algorithm through several key architectural components that enable asynchronous training with multiple workers sharing a global model.

### Core A3C Training Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        train.py["train.py<br/>Main Training Script"]
        test.py["test.py<br/>Model Testing Script"]
    end
    
    subgraph "Core Implementation"
        model.py["src/model.py<br/>ActorCritic Class"]
        env.py["src/env.py<br/>Environment Setup"]
    end
    
    subgraph "Runtime Components"
        GlobalModel["Global Shared Model<br/>torch.multiprocessing"]
        Workers["Multiple Worker Processes<br/>Parallel Training"]
        Environment["Super Mario Environment<br/>gym_super_mario_bros"]
    end
    
    subgraph "Outputs"
        ModelWeights["Trained Model Weights<br/>.pth files"]
        Videos["Training Videos<br/>.mp4 files"]
        Demos["Demo Videos<br/>.gif files"]
    end
    
    train.py --> model.py
    train.py --> env.py
    train.py --> GlobalModel
    train.py --> Workers
    
    test.py --> model.py
    test.py --> env.py
    test.py --> ModelWeights
    
    model.py --> GlobalModel
    env.py --> Environment
    Workers --> GlobalModel
    Workers --> Environment
    
    train.py --> Videos
    test.py --> Demos
    GlobalModel --> ModelWeights
```

**Sources:** [README.md:1-67]()

### A3C Component Interaction

The A3C architecture implements asynchronous training through multiple worker processes that share a global model, each exploring the environment independently while contributing to shared learning.

```mermaid
graph LR
    subgraph "Worker Process Flow"
        WorkerInit["Worker Initialization<br/>process_frame, CustomReward"]
        LocalModel["Local ActorCritic<br/>Copy of Global Model"]
        EnvStep["Environment Step<br/>gym_super_mario_bros"]
        GradientCalc["Gradient Calculation<br/>Actor-Critic Loss"]
        GlobalUpdate["Global Model Update<br/>Shared Parameters"]
    end
    
    subgraph "Shared Resources"
        GlobalActorCritic["Global ActorCritic Model<br/>Shared Across Workers"]
        SharedOptimizer["Global Optimizer<br/>Parameter Updates"]
    end
    
    WorkerInit --> LocalModel
    LocalModel --> EnvStep
    EnvStep --> GradientCalc
    GradientCalc --> GlobalUpdate
    GlobalUpdate --> GlobalActorCritic
    GlobalActorCritic --> SharedOptimizer
    SharedOptimizer --> LocalModel
```

**Sources:** [README.md:44-45]()

## Neural Network Architecture Integration

The system integrates convolutional neural networks for visual processing with LSTM networks for temporal sequence modeling, implementing both actor and critic components within a unified architecture.

### ActorCritic Model Data Flow

```mermaid
graph TD
    subgraph "Input Processing Pipeline"
        GameFrame["Game Frame Input<br/>84x84 Grayscale"]
        Conv2D["4x Conv2D Layers<br/>Feature Extraction"]
        Flatten["Flattened Features<br/>Tensor Reshape"]
    end
    
    subgraph "Temporal Processing"
        LSTMCell["LSTM Cell<br/>Sequential Memory"]
        HiddenState["Hidden State (hx)<br/>Previous Memory"]
        CellState["Cell State (cx)<br/>Long-term Memory"]
    end
    
    subgraph "Output Heads"
        ActorLinear["Actor Linear Layer<br/>Action Probabilities"]
        CriticLinear["Critic Linear Layer<br/>State Value Estimation"]
    end
    
    GameFrame --> Conv2D
    Conv2D --> Flatten
    Flatten --> LSTMCell
    HiddenState --> LSTMCell
    CellState --> LSTMCell
    
    LSTMCell --> ActorLinear
    LSTMCell --> CriticLinear
    LSTMCell --> HiddenState
    LSTMCell --> CellState
```

**Sources:** [README.md:38-42]()

## Environment Processing Pipeline

The environment system wraps the base Super Mario Bros environment with custom components for reward shaping, frame processing, and video recording.

### Environment Wrapper Chain

```mermaid
graph TB
    subgraph "Base Environment"
        MarioEnv["gym_super_mario_bros<br/>Base Game Environment"]
        JoypadSpace["JoypadSpace<br/>Action Space Mapping"]
    end
    
    subgraph "Custom Wrappers"
        CustomReward["CustomReward<br/>Reward Shaping Logic"]
        CustomSkipFrame["CustomSkipFrame<br/>Frame Skip Implementation"]
        Monitor["Monitor<br/>Video Recording"]
    end
    
    subgraph "Frame Processing"
        ProcessFrame["process_frame Function<br/>Grayscale + Resize"]
        FrameStack["Frame Stacking<br/>Temporal Context"]
    end
    
    MarioEnv --> JoypadSpace
    JoypadSpace --> CustomReward
    CustomReward --> CustomSkipFrame
    CustomSkipFrame --> Monitor
    Monitor --> ProcessFrame
    ProcessFrame --> FrameStack
```

**Sources:** [README.md:31]()

## Training and Testing Workflows

The system provides separate entry points for training new models and testing existing ones, with different data flows and output generation.

| Component | Training Mode | Testing Mode |
|-----------|---------------|--------------|
| **Entry Script** | `train.py` | `test.py` |
| **Model Usage** | Creates and updates global model | Loads pre-trained weights |
| **Worker Processes** | Multiple asynchronous workers | Single process evaluation |
| **Environment** | Full training environment with wrappers | Same environment setup |
| **Output Generation** | Training videos (`.mp4`) | Demo videos (`.gif`) |
| **Model Persistence** | Saves final model weights | Loads existing weights |

### Asynchronous Training Flow

```mermaid
sequenceDiagram
    participant Main as "train.py"
    participant Global as "Global ActorCritic"
    participant Worker1 as "Worker Process 1"
    participant Worker2 as "Worker Process N"
    participant Env as "Mario Environment"
    
    Main->>Global: "Initialize Shared Model"
    Main->>Worker1: "Spawn Worker Process"
    Main->>Worker2: "Spawn Worker Process"
    
    par Asynchronous Training
        Worker1->>Env: "Reset Environment"
        Worker1->>Env: "Take Action"
        Env->>Worker1: "Return State, Reward"
        Worker1->>Worker1: "Calculate A3C Loss"
        Worker1->>Global: "Update Shared Parameters"
    and
        Worker2->>Env: "Reset Environment" 
        Worker2->>Env: "Take Action"
        Env->>Worker2: "Return State, Reward"
        Worker2->>Worker2: "Calculate A3C Loss"
        Worker2->>Global: "Update Shared Parameters"
    end
    
    Main->>Main: "Save Training Videos"
    Main->>Global: "Save Final Model Weights"
```

**Sources:** [README.md:50-51]()

## File Structure and Component Mapping

The codebase organizes components into a clear structure that separates core algorithm implementation from environment setup and entry points.

| File Path | Component Type | Primary Classes/Functions |
|-----------|----------------|---------------------------|
| `train.py` | Training Entry Point | Main training loop, worker spawning |
| `test.py` | Testing Entry Point | Model evaluation, demo generation |
| `src/model.py` | Neural Network | `ActorCritic` class implementation |
| `src/env.py` | Environment Setup | `create_train_env`, `CustomReward`, `CustomSkipFrame` |
| `demo/` | Demonstration Outputs | Generated `.gif` demo videos |
| Various `.mp4` files | Training Outputs | Generated training session videos |

**Sources:** [README.md:1-67]()

---

# Page: Neural Network Model

# Neural Network Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/model.py](src/model.py)

</details>



## Purpose and Scope

This page documents the `ActorCritic` neural network implementation that serves as the core model in the A3C reinforcement learning system. The model combines convolutional neural networks for spatial feature extraction with LSTM for temporal processing, outputting both policy (actor) and value (critic) estimates for the Super Mario Bros environment.

For information about the overall system architecture, see [System Architecture](#2). For details on training and testing workflows, see [Training and Testing](#3).

## Architecture Overview

The `ActorCritic` class implements a deep neural network with three main components: CNN feature extraction, LSTM temporal processing, and dual output heads for actor-critic functionality.

### Model Architecture Flow

```mermaid
graph TD
    input["Input Frame<br/>(84x84 grayscale)"] --> conv1["conv1<br/>Conv2d(num_inputs, 32, 3, stride=2, padding=1)"]
    conv1 --> relu1["ReLU"]
    relu1 --> conv2["conv2<br/>Conv2d(32, 32, 3, stride=2, padding=1)"]
    conv2 --> relu2["ReLU"]
    relu2 --> conv3["conv3<br/>Conv2d(32, 32, 3, stride=2, padding=1)"]
    conv3 --> relu3["ReLU"]
    relu3 --> conv4["conv4<br/>Conv2d(32, 32, 3, stride=2, padding=1)"]
    conv4 --> relu4["ReLU"]
    relu4 --> flatten["Flatten<br/>(32 * 6 * 6 = 1152)"]
    
    flatten --> lstm["lstm<br/>LSTMCell(1152, 512)"]
    hx_input["Hidden State (hx)"] --> lstm
    cx_input["Cell State (cx)"] --> lstm
    
    lstm --> hx_output["New Hidden State (hx)"]
    lstm --> cx_output["New Cell State (cx)"]
    lstm --> hidden_features["Hidden Features (512)"]
    
    hidden_features --> actor["actor_linear<br/>Linear(512, num_actions)"]
    hidden_features --> critic["critic_linear<br/>Linear(512, 1)"]
    
    actor --> policy_output["Policy Logits"]
    critic --> value_output["State Value"]
```

### Code Entity Mapping

```mermaid
graph LR
    subgraph "ActorCritic Class"
        class_def["ActorCritic(nn.Module)"]
        init_method["__init__(num_inputs, num_actions)"]
        forward_method["forward(x, hx, cx)"]
        weights_method["_initialize_weights()"]
    end
    
    subgraph "Layer Attributes"
        conv_layers["conv1, conv2, conv3, conv4"]
        lstm_layer["lstm"]
        output_layers["actor_linear, critic_linear"]
    end
    
    subgraph "Parameters"
        num_inputs_param["num_inputs"]
        num_actions_param["num_actions"]
        hidden_size["512 (LSTM hidden size)"]
        feature_maps["32 (CNN feature maps)"]
    end
    
    class_def --> init_method
    init_method --> conv_layers
    init_method --> lstm_layer
    init_method --> output_layers
    init_method --> weights_method
    
    num_inputs_param --> conv_layers
    num_actions_param --> output_layers
    hidden_size --> lstm_layer
    feature_maps --> conv_layers
```

**Sources:** [src/model.py:9-19]()

## CNN Feature Extraction

The model uses four convolutional layers for spatial feature extraction from game frames. Each layer applies the same configuration with progressive spatial downsampling.

### Layer Specifications

| Layer | Input Channels | Output Channels | Kernel Size | Stride | Padding | Output Size |
|-------|---------------|-----------------|-------------|---------|---------|-------------|
| `conv1` | `num_inputs` | 32 | 3×3 | 2 | 1 | 42×42×32 |
| `conv2` | 32 | 32 | 3×3 | 2 | 1 | 21×21×32 |
| `conv3` | 32 | 32 | 3×3 | 2 | 1 | 11×11×32 |
| `conv4` | 32 | 32 | 3×3 | 2 | 1 | 6×6×32 |

The final convolutional output is flattened to a vector of size `32 * 6 * 6 = 1152` for input to the LSTM layer.

### Activation Function

All convolutional layers use ReLU activation applied in the forward pass: `F.relu(self.convX(x))`.

**Sources:** [src/model.py:12-15](), [src/model.py:32-35]()

## LSTM Temporal Processing

The model incorporates an `LSTMCell` for temporal sequence processing, enabling the agent to maintain memory across timesteps.

### LSTM Configuration

- **Input Size:** 1152 (flattened CNN output)
- **Hidden Size:** 512
- **Cell Type:** `nn.LSTMCell` (single timestep processing)

### State Management

The LSTM maintains two state vectors:
- **Hidden State (`hx`):** 512-dimensional vector carrying temporal information
- **Cell State (`cx`):** 512-dimensional internal cell state

Both states are passed as inputs and returned as outputs in each forward pass, enabling temporal continuity across action selection steps.

**Sources:** [src/model.py:16](), [src/model.py:36]()

## Actor and Critic Output Heads

The model implements the actor-critic architecture with two separate linear output layers that share the LSTM hidden features.

### Actor Head

- **Layer:** `actor_linear = nn.Linear(512, num_actions)`
- **Purpose:** Outputs policy logits for action selection
- **Output Size:** `num_actions` (environment-dependent)

### Critic Head

- **Layer:** `critic_linear = nn.Linear(512, 1)`
- **Purpose:** Estimates state value for advantage calculation
- **Output Size:** 1 (scalar value estimate)

Both heads receive the same 512-dimensional hidden state from the LSTM, enabling shared feature representation while producing specialized outputs for policy and value functions.

**Sources:** [src/model.py:17-18](), [src/model.py:37]()

## Weight Initialization

The model applies Xavier uniform initialization to ensure stable training from the start.

### Initialization Strategy

```mermaid
graph TD
    modules["All Model Modules"] --> conv_check{"Conv2d or Linear?"}
    modules --> lstm_check{"LSTMCell?"}
    
    conv_check -->|Yes| xavier["Xavier Uniform<br/>Weight Initialization"]
    conv_check -->|Yes| zero_bias["Constant(0)<br/>Bias Initialization"]
    
    lstm_check -->|Yes| lstm_bias_ih["Constant(0)<br/>bias_ih"]
    lstm_check -->|Yes| lstm_bias_hh["Constant(0)<br/>bias_hh"]
    
    xavier --> weights_init["nn.init.xavier_uniform_(weight)"]
    zero_bias --> bias_init["nn.init.constant_(bias, 0)"]
    lstm_bias_ih --> ih_init["nn.init.constant_(bias_ih, 0)"]
    lstm_bias_hh --> hh_init["nn.init.constant_(bias_hh, 0)"]
```

The `_initialize_weights()` method applies:
- **Xavier uniform initialization** for `Conv2d` and `Linear` layer weights
- **Zero initialization** for all bias terms
- **Zero initialization** for LSTM bias parameters (`bias_ih` and `bias_hh`)

**Sources:** [src/model.py:21-29]()

## Forward Pass Flow

The `forward` method processes input through the complete pipeline, managing both spatial feature extraction and temporal state propagation.

### Method Signature

```python
def forward(self, x, hx, cx):
    # Returns: actor_logits, critic_value, new_hx, new_cx
```

### Input Parameters

- **`x`:** Input frame tensor (batch_size, channels, height, width)
- **`hx`:** Previous hidden state (batch_size, 512)
- **`cx`:** Previous cell state (batch_size, 512)

### Processing Pipeline

1. **CNN Feature Extraction:** Sequential application of `conv1` → `conv2` → `conv3` → `conv4` with ReLU activations
2. **Flattening:** Reshape to `(batch_size, 1152)` for LSTM input
3. **LSTM Processing:** Update temporal states and extract hidden features
4. **Output Generation:** Parallel computation of actor logits and critic value

### Return Values

- **Actor Logits:** Policy distribution over actions
- **Critic Value:** State value estimate
- **New Hidden State:** Updated `hx` for next timestep
- **New Cell State:** Updated `cx` for next timestep

**Sources:** [src/model.py:31-37]()

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/env.py](src/env.py)

</details>



This document covers the environment setup and wrapper system used in the Super Mario Bros A3C implementation. The environment system handles game environment configuration, frame preprocessing, reward shaping, temporal abstraction through frame skipping, and video recording capabilities.

For information about the neural network model that processes the environment outputs, see [Neural Network Model](#2.1). For details about the training process that uses these environments, see [Training Process](#3.1).

## Environment Wrapper Pipeline

The environment system implements a layered wrapper architecture that transforms the raw Super Mario Bros environment into a format suitable for A3C training. The pipeline consists of multiple wrapper layers that each add specific functionality.

### Wrapper Chain Architecture

```mermaid
graph TD
    base["gym_super_mario_bros.make()"]
    joypad["JoypadSpace"]
    reward["CustomReward"]
    skip["CustomSkipFrame"]
    
    base --> joypad
    joypad --> reward
    reward --> skip
    
    base -.- baseDesc["Base Mario environment<br/>240x256 RGB frames"]
    joypad -.- joypadDesc["Action space mapping<br/>RIGHT_ONLY, SIMPLE_MOVEMENT, COMPLEX_MOVEMENT"]
    reward -.- rewardDesc["Reward shaping + frame processing<br/>Converts to 84x84 grayscale"]
    skip -.- skipDesc["Frame stacking + temporal abstraction<br/>4 frames stacked together"]
```

**Core Environment Creation Flow**
Sources: [src/env.py:93-108]()

The `create_train_env` function orchestrates the complete environment setup process, applying wrappers in a specific order to transform the base Super Mario Bros environment.

### Action Space Configuration

The system supports three different action space configurations through the `action_type` parameter:

| Action Type | Actions Used | Description |
|-------------|--------------|-------------|
| `"right"` | `RIGHT_ONLY` | Simplified movement, agent can only move right |
| `"simple"` | `SIMPLE_MOVEMENT` | Basic movement set with fewer actions |
| `"complex"` | `COMPLEX_MOVEMENT` | Full action space with all possible inputs |

Sources: [src/env.py:99-104]()

## Frame Processing System

### Frame Preprocessing Pipeline

```mermaid
graph LR
    raw["Raw RGB Frame<br/>240x256x3"]
    gray["process_frame()"]
    resized["Grayscale Frame<br/>84x84x1"]
    normalized["Normalized<br/>[0,1] range"]
    
    raw --> gray
    gray --> resized
    resized --> normalized
    
    gray -.- grayDesc["cv2.cvtColor(RGB2GRAY)"]
    resized -.- resizeDesc["cv2.resize((84,84))"]
    normalized -.- normDesc["Divide by 255.0"]
```

The `process_frame` function implements the core image preprocessing logic that converts raw game frames into a format suitable for neural network input.

**Frame Processing Implementation**
Sources: [src/env.py:29-35]()

Key transformations:
- **Color Conversion**: RGB to grayscale using OpenCV
- **Spatial Downsampling**: Resize from 240x256 to 84x84 pixels
- **Normalization**: Scale pixel values from [0,255] to [0,1] range
- **Dimensionality**: Add channel dimension for consistency

## Custom Wrapper Implementations

### CustomReward Wrapper

The `CustomReward` wrapper modifies the reward signal and handles frame preprocessing within the environment step loop.

```mermaid
graph TD
    step["CustomReward.step()"]
    envStep["env.step(action)"]
    monitor["monitor.record()"]
    process["process_frame()"]
    reward["Reward Calculation"]
    
    step --> envStep
    envStep --> monitor
    envStep --> process
    envStep --> reward
    
    reward --> scoreReward["Score difference / 40"]
    reward --> flagReward["+50 for flag_get"]
    reward --> deathPenalty["-50 for death"]
    reward --> scaling["Final reward / 10"]
```

**Reward Shaping Logic**
Sources: [src/env.py:48-60]()

The reward calculation implements several modifications to the base environment rewards:
- **Score-based rewards**: `(info["score"] - self.curr_score) / 40.`
- **Completion bonus**: `+50` when `info["flag_get"]` is True
- **Death penalty**: `-50` when episode ends without flag
- **Reward scaling**: Final reward divided by 10 for stability

### CustomSkipFrame Wrapper

The `CustomSkipFrame` wrapper implements temporal abstraction by repeating actions across multiple frames and stacking the resulting observations.

```mermaid
graph LR
    action["Action Input"]
    repeat["Repeat Action<br/>skip=4 times"]
    collect["Collect States"]
    stack["np.concatenate()"]
    output["Stacked Output<br/>4x84x84"]
    
    action --> repeat
    repeat --> collect
    collect --> stack
    stack --> output
    
    repeat -.- repeatDesc["Execute same action<br/>for 4 consecutive frames"]
    stack -.- stackDesc["Stack frames along<br/>first dimension"]
```

**Frame Stacking Implementation**
Sources: [src/env.py:73-85]()

Benefits of frame skipping:
- **Computational efficiency**: Reduces the number of decisions required
- **Temporal consistency**: Provides motion information through stacked frames
- **Action persistence**: Allows actions to have meaningful impact over time

## Video Recording System

### Monitor Class Implementation

The `Monitor` class handles video recording using FFmpeg to capture agent gameplay during training and testing.

```mermaid
graph TD
    init["Monitor.__init__()"]
    ffmpeg["FFmpeg Process"]
    pipe["subprocess.Popen"]
    record["Monitor.record()"]
    
    init --> ffmpeg
    ffmpeg --> pipe
    pipe --> record
    
    ffmpeg -.- ffmpegCmd["ffmpeg -y -f rawvideo -vcodec rawvideo<br/>-s 256X240 -pix_fmt rgb24 -r 80<br/>-i - -an -vcodec mpeg4 output.mp4"]
    record -.- recordDesc["Write raw frame data<br/>to FFmpeg stdin pipe"]
```

**FFmpeg Command Configuration**
Sources: [src/env.py:18-19]()

The FFmpeg command pipeline:
- **Input format**: Raw video from stdin (`-i -`)
- **Pixel format**: RGB24 for color representation
- **Frame rate**: 80 FPS for smooth playback
- **Output codec**: MPEG4 for compatibility
- **Resolution**: 256x240 to match original game dimensions

### Integration with Environment Wrappers

The video recording system integrates seamlessly with the `CustomReward` wrapper to capture raw game frames before preprocessing.

```mermaid
graph LR
    envStep["env.step()"]
    rawFrame["Raw RGB Frame"]
    monitor["monitor.record()"]
    process["process_frame()"]
    
    envStep --> rawFrame
    rawFrame --> monitor
    rawFrame --> process
    
    monitor -.- monitorDesc["Records original<br/>256x240 RGB frames"]
    process -.- processDesc["Converts to<br/>84x84 grayscale"]
```

Sources: [src/env.py:50-52]()

## Environment Configuration

### Environment Creation Function

The `create_train_env` function serves as the main entry point for environment setup, handling all configuration parameters and returning a fully configured environment.

**Function Signature and Return Values**
Sources: [src/env.py:93-108]()

```python
def create_train_env(world, stage, action_type, output_path=None):
    # Returns: env, observation_shape, num_actions
```

**Configuration Parameters**:
- `world`: Super Mario Bros world number (1-8)
- `stage`: Stage number within the world (1-4)
- `action_type`: Action space configuration ("right", "simple", "complex")
- `output_path`: Optional path for video recording

**Return Values**:
- `env`: Fully configured environment with all wrappers applied
- `observation_shape[0]`: Number of stacked frames (4)
- `len(actions)`: Number of available actions based on action type

### Environment Specifications

The final environment configuration provides the following specifications:

| Property | Value | Description |
|----------|-------|-------------|
| Observation Space | `(4, 84, 84)` | 4 stacked grayscale frames |
| Action Space | Variable | Depends on action_type parameter |
| Frame Processing | Grayscale + Resize | 84x84 normalized frames |
| Temporal Abstraction | 4-frame skip | Actions repeated across frames |
| Reward Shaping | Score + completion | Modified reward signal |

Sources: [src/env.py:70](), [src/env.py:41]()

---

# Page: Training and Testing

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

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the A3C (Asynchronous Advantage Actor-Critic) training process for the Super Mario Bros reinforcement learning system. It covers the asynchronous worker implementation, global model updates, and training execution workflow.

For information about the neural network architecture, see [Neural Network Model](#2.1). For environment setup and configuration, see [Environment System](#2.2). For testing trained models, see [Testing and Evaluation](#3.2).

## A3C Training Workflow Overview

The A3C training process implements asynchronous learning where multiple worker threads explore the environment in parallel while updating a shared global model. The training is initiated by running `python train.py` as specified in the project documentation.

### Training Architecture Flow

```mermaid
graph TB
    TrainPy["train.py<br/>Main Training Script"]
    GlobalModel["Global ActorCritic Model<br/>Shared Parameters"]
    
    subgraph Workers["Asynchronous Workers"]
        Worker1["Worker Thread 1<br/>Local ActorCritic"]
        Worker2["Worker Thread 2<br/>Local ActorCritic"] 
        Worker3["Worker Thread N<br/>Local ActorCritic"]
    end
    
    subgraph Environment["Environment Instances"]
        Env1["Mario Environment 1<br/>src/env.py"]
        Env2["Mario Environment 2<br/>src/env.py"]
        Env3["Mario Environment N<br/>src/env.py"]
    end
    
    subgraph Outputs["Training Outputs"]
        Videos["Training Videos<br/>MP4 Files"]
        Models["Saved Models<br/>Model Weights"]
    end
    
    TrainPy --> GlobalModel
    TrainPy --> Worker1
    TrainPy --> Worker2
    TrainPy --> Worker3
    
    Worker1 --> Env1
    Worker2 --> Env2
    Worker3 --> Env3
    
    Worker1 --> GlobalModel
    Worker2 --> GlobalModel
    Worker3 --> GlobalModel
    
    GlobalModel --> Worker1
    GlobalModel --> Worker2
    GlobalModel --> Worker3
    
    TrainPy --> Videos
    TrainPy --> Models
```

**Sources: [README.md:1-67]()**

## Asynchronous Worker Process

Each worker thread runs independently, maintaining its own copy of the ActorCritic model and environment instance. The workers perform local learning steps before synchronizing with the global model.

### Worker Execution Cycle

```mermaid
sequenceDiagram
    participant Worker as "Worker Thread"
    participant LocalModel as "Local ActorCritic<br/>src/model.py"
    participant GlobalModel as "Global ActorCritic<br/>Shared Model"
    participant Environment as "Mario Environment<br/>src/env.py"
    participant Optimizer as "Shared Optimizer"
    
    Worker->>LocalModel: "Initialize Local Model"
    Worker->>GlobalModel: "Sync Initial Weights"
    
    loop Training Episodes
        Worker->>Environment: "Reset Environment"
        Environment->>Worker: "Initial State"
        
        loop Episode Steps
            Worker->>LocalModel: "Forward Pass (state)"
            LocalModel->>Worker: "Action Probabilities + Value"
            Worker->>Environment: "Execute Action"
            Environment->>Worker: "Next State + Reward + Done"
            Worker->>Worker: "Store Experience"
        end
        
        Worker->>LocalModel: "Compute Gradients"
        Worker->>Optimizer: "Apply Gradients to Global"
        GlobalModel->>Worker: "Updated Global Weights"
        Worker->>LocalModel: "Sync Local with Global"
    end
```

**Sources: [README.md:44-45](), [README.md:36-39]()**

## Global Model Synchronization

The A3C algorithm uses asynchronous updates where workers compute gradients locally and apply them to the shared global model. This approach provides stability and faster convergence compared to synchronous methods.

### Parameter Update Process

| Step | Component | Action | Description |
|------|-----------|--------|-------------|
| 1 | Worker | Local Forward Pass | Compute actions and values using local model |
| 2 | Worker | Experience Collection | Gather state-action-reward sequences |
| 3 | Worker | Gradient Computation | Calculate policy and value gradients |
| 4 | Global Model | Parameter Update | Apply gradients using shared optimizer |
| 5 | Worker | Weight Synchronization | Copy updated global weights to local model |

The advantage estimation uses the difference between actual returns and predicted values, implementing the "Advantage" component of A3C as described in the algorithm motivation.

**Sources: [README.md:41-42](), [README.md:44-45]()**

## Training Execution

### Starting Training

The training process is initiated through the main training script:

```bash
python train.py
```

This command starts the A3C training with multiple worker threads that will:
- Initialize the global ActorCritic model
- Spawn asynchronous worker processes
- Begin parallel environment exploration
- Generate training output videos

### Training Components Integration

```mermaid
graph LR
    subgraph "Core Training Loop"
        MainScript["train.py<br/>Main Execution"]
        ModelInit["ActorCritic Model<br/>src/model.py"]
        EnvSetup["Environment Setup<br/>src/env.py"]
    end
    
    subgraph "Worker Management"
        WorkerSpawn["Worker Thread Creation"]
        ParallelExec["Parallel Execution"]
        AsyncUpdate["Asynchronous Updates"]
    end
    
    subgraph "Output Generation"
        VideoRecord["Video Recording<br/>Monitor Class"]
        ModelSave["Model Checkpointing"]
        ResultFiles["Output Files"]
    end
    
    MainScript --> ModelInit
    MainScript --> EnvSetup
    MainScript --> WorkerSpawn
    
    WorkerSpawn --> ParallelExec
    ParallelExec --> AsyncUpdate
    
    AsyncUpdate --> VideoRecord
    AsyncUpdate --> ModelSave
    VideoRecord --> ResultFiles
    ModelSave --> ResultFiles
```

**Sources: [README.md:50](), [README.md:55]()**

## Training Output Generation

The training process generates multiple types of output files that demonstrate the agent's learning progress and final performance.

### Output File Types

| Output Type | File Pattern | Purpose |
|-------------|--------------|---------|
| Training Videos | `video_X_Y.mp4` | Show agent performance during training |
| Demo Videos | `video_X_Y.gif` | Demonstrate final trained agent behavior |
| Model Weights | Saved model files | Store trained parameters for later use |

The training system produces videos showing the agent's progression, with multiple scenarios captured across different levels and training stages. These outputs serve as both documentation of training success and demonstration material for the trained agent's capabilities.

**Sources: [README.md:6-26](), [README.md:55]()**

### Training Progress Monitoring

The A3C implementation includes built-in monitoring capabilities that track:
- Episode rewards and completion rates
- Worker synchronization frequency
- Global model convergence metrics
- Video recording of gameplay sessions

This monitoring enables real-time assessment of training effectiveness and helps identify when the agent has achieved satisfactory performance levels.

**Sources: [README.md:31](), [README.md:50-51]()**

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the testing and evaluation processes for trained A3C models in the Super Mario Bros reinforcement learning system. It explains how to load pre-trained models, run evaluation sessions, and analyze agent performance across different game levels. For information about the training process, see [Training Process](#3.1). For details about the demo videos and visual outputs, see [Demonstrations and Outputs](#4).

## Testing Workflow

The testing system provides a streamlined process for evaluating trained A3C agents. The primary entry point is the `test.py` script, which loads saved model weights and runs the agent through various Super Mario Bros levels to assess performance.

```mermaid
graph TD
    subgraph "Testing Entry Point"
        TEST_PY["test.py<br/>Main Testing Script"]
    end
    
    subgraph "Model Loading"
        WEIGHTS["Pre-trained Weights<br/>Model Parameters"]
        ACTOR_CRITIC["ActorCritic Model<br/>src/model.py"]
    end
    
    subgraph "Environment Setup"
        ENV_SYSTEM["Environment System<br/>src/env.py"]
        MARIO_ENV["gym_super_mario_bros<br/>Game Environment"]
        WRAPPERS["Custom Wrappers<br/>Reward/Frame Processing"]
    end
    
    subgraph "Evaluation Process"
        EPISODES["Multiple Episodes<br/>Different Levels"]
        PERFORMANCE["Performance Metrics<br/>Score/Completion"]
        RECORDING["Video Recording<br/>Demo Generation"]
    end
    
    subgraph "Output Generation"
        DEMO_VIDEOS["Demo Videos<br/>GIF/MP4 Files"]
        METRICS["Evaluation Metrics<br/>Success Rates"]
    end
    
    TEST_PY --> WEIGHTS
    WEIGHTS --> ACTOR_CRITIC
    TEST_PY --> ENV_SYSTEM
    ENV_SYSTEM --> MARIO_ENV
    ENV_SYSTEM --> WRAPPERS
    
    ACTOR_CRITIC --> EPISODES
    MARIO_ENV --> EPISODES
    EPISODES --> PERFORMANCE
    EPISODES --> RECORDING
    
    PERFORMANCE --> METRICS
    RECORDING --> DEMO_VIDEOS
```

**Testing Workflow Components:**
1. **Model Loading**: Load pre-trained ActorCritic weights
2. **Environment Setup**: Initialize Mario environment with same wrappers as training
3. **Episode Execution**: Run agent through multiple game levels
4. **Performance Recording**: Capture metrics and video demonstrations
5. **Output Generation**: Save demo videos and evaluation results

Sources: [README.md:47-56]()

## Model Loading and Initialization

The testing system loads pre-trained model weights and initializes the same ActorCritic architecture used during training. The model must be compatible with the environment's observation and action spaces.

```mermaid
graph LR
    subgraph "Model Files"
        SAVED_WEIGHTS["Saved Model Weights<br/>.pth Files"]
        DRIVE_MODELS["Google Drive Models<br/>Pre-trained Weights"]
    end
    
    subgraph "Model Architecture"
        ACTOR_CRITIC_CLASS["ActorCritic Class<br/>src/model.py"]
        CNN_LAYERS["Conv2D Layers<br/>Feature Extraction"]
        LSTM_CELL["LSTM Cell<br/>Temporal Processing"]
        ACTOR_HEAD["Actor Linear<br/>Action Probabilities"]
        CRITIC_HEAD["Critic Linear<br/>State Values"]
    end
    
    subgraph "Initialization"
        LOAD_STATE["load_state_dict()<br/>PyTorch Loading"]
        EVAL_MODE["model.eval()<br/>Evaluation Mode"]
    end
    
    SAVED_WEIGHTS --> LOAD_STATE
    DRIVE_MODELS --> LOAD_STATE
    LOAD_STATE --> ACTOR_CRITIC_CLASS
    
    ACTOR_CRITIC_CLASS --> CNN_LAYERS
    ACTOR_CRITIC_CLASS --> LSTM_CELL
    ACTOR_CRITIC_CLASS --> ACTOR_HEAD
    ACTOR_CRITIC_CLASS --> CRITIC_HEAD
    
    ACTOR_CRITIC_CLASS --> EVAL_MODE
```

**Model Loading Process:**
1. **Weight Files**: Load `.pth` files containing trained parameters
2. **Architecture Match**: Ensure model architecture matches training configuration
3. **State Loading**: Use `load_state_dict()` to restore parameters
4. **Evaluation Mode**: Set model to evaluation mode to disable training-specific behaviors

Sources: [README.md:55]()

## Environment Configuration for Testing

The testing environment uses identical configuration to the training environment to ensure consistent evaluation conditions. This includes the same wrappers, frame processing, and action mappings.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Base Environment** | Super Mario Bros game | `gym_super_mario_bros` |
| **Action Mapping** | Controller input handling | `JoypadSpace` wrapper |
| **Reward Shaping** | Custom scoring system | `CustomReward` wrapper |
| **Frame Processing** | Observation preprocessing | `process_frame()` function |
| **Video Recording** | Demo capture | `Monitor` wrapper |

**Environment Setup Sequence:**
1. Initialize base `gym_super_mario_bros` environment
2. Apply `JoypadSpace` for action mapping
3. Add `CustomReward` wrapper for reward shaping
4. Include `CustomSkipFrame` for temporal abstraction
5. Enable `Monitor` wrapper for video recording

Sources: [README.md:50-51]()

## Evaluation Metrics and Performance Assessment

The testing system evaluates agent performance across multiple dimensions to provide comprehensive assessment of the trained model's capabilities.

```mermaid
graph TB
    subgraph "Performance Metrics"
        COMPLETION["Level Completion Rate<br/>Success Percentage"]
        SCORE["Game Score<br/>Points Accumulated"]
        TIME["Completion Time<br/>Efficiency Measure"]
        DISTANCE["Distance Traveled<br/>Progress Metric"]
    end
    
    subgraph "Multi-Level Testing"
        LEVEL_1_1["World 1-1<br/>Basic Level"]
        LEVEL_1_2["World 1-2<br/>Underground"]
        LEVEL_1_4["World 1-4<br/>Castle Level"]
        OTHER_LEVELS["Additional Worlds<br/>2-x, 3-x, 4-x, etc."]
    end
    
    subgraph "Evaluation Process"
        MULTIPLE_RUNS["Multiple Episodes<br/>Statistical Reliability"]
        CONSISTENCY["Performance Consistency<br/>Standard Deviation"]
        ROBUSTNESS["Robustness Testing<br/>Different Scenarios"]
    end
    
    subgraph "Output Analysis"
        SUCCESS_RATE["Success Rate Analysis<br/>Completion Statistics"]
        FAILURE_MODES["Failure Mode Analysis<br/>Common Mistakes"]
        PERFORMANCE_TRENDS["Performance Trends<br/>Learning Progression"]
    end
    
    LEVEL_1_1 --> COMPLETION
    LEVEL_1_2 --> COMPLETION
    LEVEL_1_4 --> COMPLETION
    OTHER_LEVELS --> COMPLETION
    
    COMPLETION --> MULTIPLE_RUNS
    SCORE --> MULTIPLE_RUNS
    TIME --> MULTIPLE_RUNS
    DISTANCE --> MULTIPLE_RUNS
    
    MULTIPLE_RUNS --> SUCCESS_RATE
    CONSISTENCY --> FAILURE_MODES
    ROBUSTNESS --> PERFORMANCE_TRENDS
```

**Key Evaluation Dimensions:**
- **Completion Rate**: Percentage of levels successfully completed
- **Score Performance**: Game points achieved across episodes
- **Time Efficiency**: Speed of level completion
- **Consistency**: Variance in performance across multiple runs
- **Robustness**: Performance across different level types

Sources: [README.md:6-27]()

## Demo Video Generation

The testing system automatically generates demonstration videos showing the agent's performance, which serve both as evaluation artifacts and visual proof of the model's capabilities.

```mermaid
graph TD
    subgraph "Video Recording Setup"
        MONITOR_CLASS["Monitor Class<br/>Video Capture Wrapper"]
        FFMPEG["ffmpeg Backend<br/>Video Encoding"]
        RESOLUTION["Frame Resolution<br/>Recording Quality"]
    end
    
    subgraph "Demo Video Types"
        PRIMARY_DEMOS["Primary Demos<br/>video_X_Y.gif"]
        TRAINING_OUTPUTS["Training Videos<br/>video_X_Y.mp4"]
        EVALUATION_CLIPS["Evaluation Clips<br/>Test Session Recordings"]
    end
    
    subgraph "Video Processing"
        RAW_FRAMES["Raw Game Frames<br/>240x256 RGB"]
        PROCESSED_FRAMES["Processed Frames<br/>84x84 Grayscale"]
        FINAL_VIDEO["Final Video Files<br/>Compressed Output"]
    end
    
    subgraph "Demo Organization"
        WORLD_1["World 1 Demos<br/>video_1_*.gif"]
        WORLD_2["World 2 Demos<br/>video_2_*.gif"]
        WORLD_3["World 3 Demos<br/>video_3_*.gif"]
        OTHER_WORLDS["Additional Worlds<br/>video_4+_*.gif"]
    end
    
    MONITOR_CLASS --> RAW_FRAMES
    FFMPEG --> PROCESSED_FRAMES
    RAW_FRAMES --> PROCESSED_FRAMES
    PROCESSED_FRAMES --> FINAL_VIDEO
    
    FINAL_VIDEO --> PRIMARY_DEMOS
    FINAL_VIDEO --> TRAINING_OUTPUTS
    FINAL_VIDEO --> EVALUATION_CLIPS
    
    PRIMARY_DEMOS --> WORLD_1
    PRIMARY_DEMOS --> WORLD_2
    PRIMARY_DEMOS --> WORLD_3
    PRIMARY_DEMOS --> OTHER_WORLDS
```

**Demo Video Categories:**
- **Primary Demonstrations**: Main showcase videos (`.gif` format)
- **Training Outputs**: Videos from training sessions (`.mp4` format)  
- **Evaluation Sessions**: Test run recordings for analysis

**Video Organization Structure:**
- World-based categorization (`video_X_Y` format)
- Multiple difficulty levels and scenarios
- Both successful completions and failure cases

Sources: [README.md:6-27]()

## Testing Command Interface

The testing system provides a simple command-line interface for running evaluations on trained models.

**Basic Testing Command:**
```bash
python test.py
```

**Testing Process Flow:**
1. **Script Execution**: Run `test.py` to start evaluation
2. **Model Loading**: Automatically load latest trained weights
3. **Environment Initialization**: Set up Mario environment with testing configuration
4. **Episode Execution**: Run multiple evaluation episodes
5. **Results Generation**: Save performance metrics and demo videos

**Pre-trained Model Access:**
The system supports loading pre-trained models from external sources for immediate testing without requiring local training.

Sources: [README.md:50-51](), [README.md:55]()

---

# Page: Demonstrations and Outputs

# Demonstrations and Outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/video_1_1.gif](demo/video_1_1.gif)

</details>



This page documents the visual demonstrations and output files generated by the Super Mario Bros A3C reinforcement learning system. These outputs showcase the trained agent's performance across various scenarios and provide concrete examples of the system's capabilities.

For information about the training process that generates these outputs, see [Training Process](#3.1). For details about the testing system that creates demonstrations, see [Testing and Evaluation](#3.2).

## Overview

The system generates two primary categories of visual outputs:

1. **Demo Videos** - Curated demonstrations of agent performance created by the testing system
2. **Training Output Videos** - Raw recordings captured during training sessions showing agent progression

These outputs serve as both documentation of system performance and validation of the A3C algorithm's effectiveness in the Super Mario Bros environment.

## Output Generation Architecture

```mermaid
graph TB
    subgraph "Output Generation Systems"
        TestSys["test.py<br/>Testing System"]
        TrainSys["train.py<br/>Training System"]
        Monitor["Monitor Class<br/>Video Recording"]
    end
    
    subgraph "Recording Infrastructure"
        FFmpeg["ffmpeg Recording<br/>MP4 Generation"]
        ProcessFrame["process_frame()<br/>Frame Processing"]
        EnvWrapper["Environment Wrappers<br/>Frame Capture"]
    end
    
    subgraph "Output Categories"
        PrimaryDemo["video_1_1.gif<br/>Primary Demonstration"]
        DemoVideos["12 Additional Demos<br/>Various Scenarios"]
        TrainingVids["9 Training Videos<br/>Performance Records"]
    end
    
    TestSys --> Monitor
    TrainSys --> Monitor
    Monitor --> FFmpeg
    EnvWrapper --> ProcessFrame
    ProcessFrame --> Monitor
    
    TestSys --> PrimaryDemo
    TestSys --> DemoVideos
    TrainSys --> TrainingVids
    
    FFmpeg --> PrimaryDemo
    FFmpeg --> DemoVideos
    FFmpeg --> TrainingVids
```

Sources: System architecture diagrams, Demo and Output System diagram

## Video Recording Pipeline

The system uses a standardized pipeline for capturing agent performance:

```mermaid
graph LR
    subgraph "Frame Capture"
        RawFrame["Raw RGB Frame<br/>240x256"]
        ProcessedFrame["Processed Frame<br/>84x84 Grayscale"]
    end
    
    subgraph "Recording Pipeline"
        MonitorClass["Monitor Class<br/>Frame Buffer"]
        FFmpegEncoder["ffmpeg Encoder<br/>MP4/GIF Output"]
    end
    
    subgraph "Output Files"
        MP4Files["Training Videos<br/>*.mp4"]
        GIFFiles["Demo Videos<br/>*.gif"]
    end
    
    RawFrame --> ProcessedFrame
    ProcessedFrame --> MonitorClass
    MonitorClass --> FFmpegEncoder
    FFmpegEncoder --> MP4Files
    FFmpegEncoder --> GIFFiles
```

Sources: Environment Processing Pipeline diagram

## Demonstration Categories

### Primary Demonstration
The system features one primary demonstration video (`video_1_1.gif`) that serves as the flagship example of agent performance. This demonstration has the highest importance rating (13.91) and showcases optimal agent behavior.

### Training Output Videos
Nine training output videos document the learning progression:

| Video File | Purpose | Generation Source |
|------------|---------|-------------------|
| `video_1_1.mp4` | Training session 1, run 1 | `train.py` |
| `video_1_2.mp4` | Training session 1, run 2 | `train.py` |
| `video_1_4.mp4` | Training session 1, run 4 | `train.py` |
| `video_2_3.mp4` | Training session 2, run 3 | `train.py` |
| `video_3_1.mp4` | Training session 3, run 1 | `train.py` |
| `video_3_4.mp4` | Training session 3, run 4 | `train.py` |
| `video_4_1.mp4` | Training session 4, run 1 | `train.py` |
| `video_6_1.mp4` | Training session 6, run 1 | `train.py` |
| `video_7_1.mp4` | Training session 7, run 1 | `train.py` |

### Additional Demo Examples
Twelve supplementary demonstration videos showcase various scenarios and edge cases, each with importance ratings between 2.00 and 6.02. These provide comprehensive coverage of agent behavior across different game situations.

Sources: Demo and Output System diagram, Key System Relationships analysis

## Technical Implementation

### Video Recording Configuration

The `Monitor` class handles video recording with the following key features:

- **Frame Processing**: Raw 240x256 RGB frames are processed through `process_frame()` to 84x84 grayscale
- **Encoding**: Uses `ffmpeg` for efficient video compression and format conversion
- **Buffer Management**: Maintains frame buffers for smooth video generation
- **Format Support**: Outputs both MP4 (training videos) and GIF (demo videos) formats

### Naming Convention

The output files follow a systematic naming pattern:

```mermaid
graph TD
    subgraph "Naming Structure"
        VideoPrefix["video_"]
        SessionNum["Session Number<br/>(1-7)"]
        RunNum["Run Number<br/>(1-4)"]
        Extension["File Extension<br/>(.mp4/.gif)"]
    end
    
    subgraph "Example Breakdown"
        Example["video_3_4.mp4"]
        ExampleSession["Session: 3"]
        ExampleRun["Run: 4"]
        ExampleType["Type: Training"]
    end
    
    VideoPrefix --> SessionNum
    SessionNum --> RunNum
    RunNum --> Extension
    
    Example --> ExampleSession
    Example --> ExampleRun
    Example --> ExampleType
```

Sources: Training output file analysis, system naming conventions

## Performance Validation

These demonstrations serve multiple validation purposes:

1. **Algorithm Verification**: Visual confirmation that the A3C algorithm successfully learns to play Super Mario Bros
2. **Training Progress**: Training videos show agent improvement over multiple sessions
3. **Scenario Coverage**: Demo videos validate performance across diverse game situations
4. **Documentation**: Provide concrete examples for system capabilities and limitations

The systematic generation of these outputs through both the training system (`train.py`) and testing system (`test.py`) ensures comprehensive documentation of agent performance throughout the learning process.

Sources: A3C Training Flow diagram, Overall System Architecture diagram

---

# Page: Primary Demo Videos

# Primary Demo Videos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/video_1_1.gif](demo/video_1_1.gif)
- [demo/video_1_2.gif](demo/video_1_2.gif)
- [demo/video_1_4.gif](demo/video_1_4.gif)
- [demo/video_2_3.gif](demo/video_2_3.gif)
- [demo/video_3_1.gif](demo/video_3_1.gif)
- [demo/video_3_4.gif](demo/video_3_4.gif)
- [demo/video_4_1.gif](demo/video_4_1.gif)
- [demo/video_6_1.gif](demo/video_6_1.gif)
- [demo/video_7_1.gif](demo/video_7_1.gif)

</details>



This document covers the primary demonstration videos that showcase the trained A3C agent's performance in Super Mario Bros environments. These videos serve as visual proof of the system's capabilities and provide examples of the agent's learned behaviors across different game scenarios.

For information about training output videos generated during the learning process, see [Training Output Videos](#4.2). For additional demonstration examples, see [Additional Demo Examples](#4.3).

## Overview and Purpose

The primary demo videos are pre-generated GIF files located in the `demo/` directory that showcase the trained A3C agent successfully navigating various Super Mario Bros levels. The most important demonstration is `video_1_1.gif`, which serves as the flagship example of the system's capabilities.

## Primary Demonstration Video

The flagship demonstration is contained in `demo/video_1_1.gif`, which has significantly higher importance (13.91) compared to other demo videos (6.02 each). This video represents the primary showcase of the A3C agent's learned policy in action.

```mermaid
graph TB
    subgraph "Primary Demo"
        PRIMARY["demo/video_1_1.gif<br/>Primary Showcase<br/>Importance: 13.91"]
    end
    
    subgraph "Supporting Demos"
        DEMO2["demo/video_1_2.gif<br/>World 1-2<br/>Importance: 6.02"]
        DEMO3["demo/video_1_4.gif<br/>World 1-4<br/>Importance: 6.02"]
        DEMO4["demo/video_2_3.gif<br/>World 2-3<br/>Importance: 6.02"]
        DEMO5["demo/video_3_1.gif<br/>World 3-1<br/>Importance: 6.02"]
        DEMO6["demo/video_3_4.gif<br/>World 3-4<br/>Importance: 6.02"]
        DEMO7["demo/video_4_1.gif<br/>World 4-1<br/>Importance: 6.02"]
    end
    
    PRIMARY --> DEMO2
    PRIMARY --> DEMO3
    PRIMARY --> DEMO4
    PRIMARY --> DEMO5
    PRIMARY --> DEMO6
    PRIMARY --> DEMO7
    
    style PRIMARY fill:#ffeb3b,stroke:#333,stroke-width:3px
```

**Sources:** `demo/video_1_1.gif`, `demo/video_1_2.gif`, `demo/video_1_4.gif`, `demo/video_2_3.gif`, `demo/video_3_1.gif`, `demo/video_3_4.gif`, `demo/video_4_1.gif`

## Demo Video Organization

The demo videos follow a systematic naming convention that corresponds to Super Mario Bros world and level structure:

| File Name | World | Level | Purpose |
|-----------|-------|-------|---------|
| `video_1_1.gif` | 1 | 1 | Primary flagship demonstration |
| `video_1_2.gif` | 1 | 2 | Underground level mechanics |
| `video_1_4.gif` | 1 | 4 | Castle/fortress completion |
| `video_2_3.gif` | 2 | 3 | Advanced world progression |
| `video_3_1.gif` | 3 | 1 | World 3 level mechanics |
| `video_3_4.gif` | 3 | 4 | Advanced castle completion |
| `video_4_1.gif` | 4 | 1 | High-difficulty level navigation |

The naming pattern `video_{world}_{level}.gif` directly corresponds to the Super Mario Bros level structure, making it easy to identify which game scenarios are being demonstrated.

**Sources:** `demo/video_1_1.gif`, `demo/video_1_2.gif`, `demo/video_1_4.gif`, `demo/video_2_3.gif`, `demo/video_3_1.gif`, `demo/video_3_4.gif`, `demo/video_4_1.gif`

## Technical Implementation Flow

The demo videos are generated through the training and testing pipeline, showcasing the final performance of the trained ActorCritic model:

```mermaid
graph LR
    subgraph "Training System"
        TRAIN["train.py<br/>A3C Training"]
        MODEL["src/model.py<br/>ActorCritic"]
        ENV["src/env.py<br/>Environment Setup"]
    end
    
    subgraph "Environment Processing"
        MARIO["gym_super_mario_bros<br/>Base Game"]
        WRAPPERS["Custom Wrappers<br/>Reward Shaping"]
        MONITOR["Monitor Class<br/>Video Recording"]
    end
    
    subgraph "Demo Generation"
        TEST["test.py<br/>Model Evaluation"]
        DEMOS["demo/*.gif<br/>Primary Demos"]
        PRIMARY["video_1_1.gif<br/>Primary Demo"]
    end
    
    TRAIN --> MODEL
    TRAIN --> ENV
    ENV --> MARIO
    ENV --> WRAPPERS
    ENV --> MONITOR
    
    MODEL --> TEST
    TEST --> DEMOS
    DEMOS --> PRIMARY
    
    MONITOR --> DEMOS
```

**Sources:** `train.py`, `test.py`, `src/model.py`, `src/env.py`

## Demo Content and Agent Behaviors

The primary demo videos showcase several key aspects of the trained A3C agent's learned policy:

### Core Capabilities Demonstrated
- **Navigation**: Precise platforming and obstacle avoidance
- **Enemy Interaction**: Strategic enemy elimination or avoidance
- **Level Completion**: Successful progression through varied level types
- **Power-up Usage**: Effective utilization of game mechanics
- **Time Management**: Efficient level traversal

### Level Variety Coverage
The demo collection covers diverse Super Mario Bros scenarios:
- **Standard Levels** (`video_1_1.gif`): Basic platforming and progression
- **Underground Levels** (`video_1_2.gif`): Different visual and mechanical contexts
- **Castle Levels** (`video_1_4.gif`, `video_3_4.gif`): Boss encounters and fortress navigation
- **Advanced Worlds** (`video_2_3.gif`, `video_3_1.gif`, `video_4_1.gif`): Increased difficulty and complexity

**Sources:** `demo/video_1_1.gif`, `demo/video_1_2.gif`, `demo/video_1_4.gif`, `demo/video_2_3.gif`, `demo/video_3_1.gif`, `demo/video_3_4.gif`, `demo/video_4_1.gif`

## Integration with Training System

The demo videos are directly connected to the core A3C training components:

```mermaid
graph TB
    subgraph "Neural Network Architecture"
        ACTOR["Actor Network<br/>Action Probabilities"]
        CRITIC["Critic Network<br/>Value Estimation"]
        LSTM["LSTM Cell<br/>Sequential Memory"]
        CNN["Conv2D Layers<br/>Feature Extraction"]
    end
    
    subgraph "Environment Interface"
        PROCESS["process_frame()<br/>84x84 Grayscale"]
        JOYPAD["JoypadSpace<br/>Action Mapping"]
        REWARD["CustomReward<br/>Score Shaping"]
    end
    
    subgraph "Demo Output"
        RECORD["ffmpeg Recording<br/>MP4 to GIF"]
        STORE["demo/ Directory<br/>GIF Storage"]
        SHOWCASE["video_1_1.gif<br/>Primary Showcase"]
    end
    
    CNN --> LSTM
    LSTM --> ACTOR
    LSTM --> CRITIC
    
    PROCESS --> CNN
    JOYPAD --> ACTOR
    REWARD --> CRITIC
    
    ACTOR --> RECORD
    RECORD --> STORE
    STORE --> SHOWCASE
```

**Sources:** `src/model.py`, `src/env.py`

## File Format and Storage

All primary demo videos are stored as GIF files in the `demo/` directory, providing:
- **Universal Compatibility**: GIF format ensures broad viewing support
- **Compact Size**: Optimized for documentation and sharing
- **Loop Playback**: Continuous demonstration of agent behavior
- **No Audio Dependency**: Visual-only demonstration suitable for technical documentation

The GIF format choice aligns with the system's focus on visual demonstration of the A3C agent's learned behaviors rather than real-time interactive testing.

**Sources:** `demo/video_1_1.gif`, `demo/video_1_2.gif`, `demo/video_1_4.gif`, `demo/video_2_3.gif`, `demo/video_3_1.gif`, `demo/video_3_4.gif`, `demo/video_4_1.gif`

---

# Page: Training Output Videos

# Training Output Videos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [output/video_1_1.mp4](output/video_1_1.mp4)
- [output/video_1_2.mp4](output/video_1_2.mp4)
- [output/video_1_4.mp4](output/video_1_4.mp4)
- [output/video_2_3.mp4](output/video_2_3.mp4)
- [output/video_3_1.mp4](output/video_3_1.mp4)
- [output/video_3_4.mp4](output/video_3_4.mp4)
- [output/video_4_1.mp4](output/video_4_1.mp4)
- [output/video_6_1.mp4](output/video_6_1.mp4)
- [output/video_7_1.mp4](output/video_7_1.mp4)

</details>



This document covers the video files generated during A3C training sessions, which capture the agent's performance progression and final results across different Super Mario Bros levels. For primary demonstration videos showcasing the trained agent's capabilities, see [Primary Demo Videos](#4.1). For additional demonstration examples and edge cases, see [Additional Demo Examples](#4.3).

## Overview

The training output videos are MP4 files automatically generated during the A3C training process. These videos provide visual documentation of the agent's learning progression, showing both intermediate performance during training and final results after convergence. Unlike the polished demo videos, these outputs represent raw training data that demonstrates the agent's actual performance on specific level configurations.

## Video File Organization

The training output videos follow a systematic naming convention that reflects the Super Mario Bros level structure:

| Video File | World | Level | Description |
|------------|-------|-------|-------------|
| `video_1_1.mp4` | 1 | 1 | World 1-1 training result |
| `video_1_2.mp4` | 1 | 2 | World 1-2 training result |
| `video_1_4.mp4` | 1 | 4 | World 1-4 training result |
| `video_2_3.mp4` | 2 | 3 | World 2-3 training result |
| `video_3_1.mp4` | 3 | 1 | World 3-1 training result |
| `video_3_4.mp4` | 3 | 4 | World 3-4 training result |
| `video_4_1.mp4` | 4 | 1 | World 4-1 training result |

### Training Output Generation Flow

```mermaid
graph TD
    TrainScript["train.py"] --> GlobalModel["Global ActorCritic Model"]
    TrainScript --> Workers["Worker Threads"]
    Workers --> Environment["SuperMarioBros Environment"]
    Environment --> Wrappers["Custom Wrappers"]
    Wrappers --> Monitor["Monitor Wrapper"]
    Monitor --> VideoRecorder["ffmpeg Video Recording"]
    VideoRecorder --> OutputFiles["output/*.mp4"]
    
    Environment --> JoypadSpace["JoypadSpace Action Mapping"]
    Environment --> CustomReward["CustomReward Wrapper"]
    Environment --> CustomSkipFrame["CustomSkipFrame Wrapper"]
    
    OutputFiles --> video_1_1["video_1_1.mp4"]
    OutputFiles --> video_1_2["video_1_2.mp4"]
    OutputFiles --> video_1_4["video_1_4.mp4"]
    OutputFiles --> video_2_3["video_2_3.mp4"]
    OutputFiles --> video_3_1["video_3_1.mp4"]
    OutputFiles --> video_3_4["video_3_4.mp4"]
    OutputFiles --> video_4_1["video_4_1.mp4"]
```

Sources: [output/video_1_1.mp4](), [output/video_1_2.mp4](), [output/video_1_4.mp4](), [output/video_2_3.mp4](), [output/video_3_1.mp4](), [output/video_3_4.mp4](), [output/video_4_1.mp4]()

## Training System Integration

The video generation is integrated into the training pipeline through environment wrappers that automatically record gameplay during training sessions. The recording system captures the agent's actions and game state progression without interfering with the training process.

### Video Recording Architecture

```mermaid
graph LR
    subgraph "Training Process"
        Agent["A3C Agent"] --> Actions["Action Selection"]
        Actions --> GameEnv["gym_super_mario_bros"]
    end
    
    subgraph "Recording Pipeline"
        GameEnv --> FrameProcessor["process_frame()"]
        FrameProcessor --> FrameBuffer["Frame Buffer"]
        FrameBuffer --> Encoder["ffmpeg Encoder"]
        Encoder --> VideoOutput["MP4 Files"]
    end
    
    subgraph "Output Directory"
        VideoOutput --> video_1_1_mp4["video_1_1.mp4"]
        VideoOutput --> video_1_2_mp4["video_1_2.mp4"]
        VideoOutput --> video_other["...other videos"]
    end
```

Sources: [src/env.py](), [output/video_1_1.mp4](), [output/video_1_2.mp4]()

## Technical Specifications

All training output videos share consistent technical properties:

- **Format**: MP4 (H.264 encoding)
- **Container**: ISO Base Media File Format
- **Source Resolution**: Processed from 240x256 to 84x84 game frames
- **Frame Processing**: Grayscale conversion and resizing applied
- **Recording Method**: Direct environment wrapper integration

### File Structure Analysis

```mermaid
graph TD
    subgraph "MP4 File Structure"
        Header["ftyp Header<br/>ISO Media Format"]
        MetaData["Metadata Box<br/>Encoding Info"]
        VideoTrack["Video Track<br/>H.264 Stream"]
        
        Header --> MetaData
        MetaData --> VideoTrack
    end
    
    subgraph "Content Flow"
        RawFrames["Raw Game Frames<br/>240x256 RGB"]
        ProcessedFrames["Processed Frames<br/>84x84 Grayscale"]
        EncodedVideo["H.264 Encoded<br/>MP4 Container"]
        
        RawFrames --> ProcessedFrames
        ProcessedFrames --> EncodedVideo
    end
```

Sources: [output/video_1_1.mp4](), [output/video_2_3.mp4](), [output/video_3_1.mp4]()

## Training Performance Documentation

Each video file represents a complete training episode or evaluation run on its respective level. The videos capture:

- **Initial Performance**: Agent behavior early in training
- **Learning Progression**: Gradual improvement in navigation and obstacle avoidance
- **Final Performance**: Converged behavior after training completion
- **Level-Specific Challenges**: How the agent handles different level layouts and enemy patterns

### Level Coverage Distribution

```mermaid
graph LR
    subgraph "World 1 Coverage"
        W1L1["video_1_1.mp4<br/>Level 1-1"]
        W1L2["video_1_2.mp4<br/>Level 1-2"]
        W1L4["video_1_4.mp4<br/>Level 1-4"]
    end
    
    subgraph "World 2 Coverage"
        W2L3["video_2_3.mp4<br/>Level 2-3"]
    end
    
    subgraph "World 3 Coverage"
        W3L1["video_3_1.mp4<br/>Level 3-1"]
        W3L4["video_3_4.mp4<br/>Level 3-4"]
    end
    
    subgraph "World 4 Coverage"
        W4L1["video_4_1.mp4<br/>Level 4-1"]
    end
```

Sources: [output/video_1_1.mp4](), [output/video_1_2.mp4](), [output/video_1_4.mp4](), [output/video_2_3.mp4](), [output/video_3_1.mp4](), [output/video_3_4.mp4](), [output/video_4_1.mp4]()

## Usage and Analysis

These training output videos serve multiple purposes:

1. **Performance Validation**: Verify that training produced meaningful improvements
2. **Debugging**: Identify failure modes or suboptimal behaviors
3. **Progress Documentation**: Track learning progression across training sessions
4. **Comparison**: Evaluate performance differences across various levels and worlds

The videos complement the numerical training metrics by providing visual evidence of the agent's learned behaviors and decision-making patterns in different game scenarios.

Sources: [output/video_1_1.mp4](), [output/video_1_2.mp4](), [output/video_1_4.mp4](), [output/video_2_3.mp4](), [output/video_3_1.mp4](), [output/video_3_4.mp4](), [output/video_4_1.mp4]()

---

# Page: Additional Demo Examples

# Additional Demo Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/video_2_1.gif](demo/video_2_1.gif)
- [demo/video_2_2.gif](demo/video_2_2.gif)
- [demo/video_2_4.gif](demo/video_2_4.gif)
- [demo/video_3_2.gif](demo/video_3_2.gif)
- [demo/video_3_3.gif](demo/video_3_3.gif)
- [demo/video_5_1.gif](demo/video_5_1.gif)
- [demo/video_6_3.gif](demo/video_6_3.gif)
- [demo/video_7_3.gif](demo/video_7_3.gif)
- [demo/video_8_2.gif](demo/video_8_2.gif)

</details>



## Purpose and Scope

This page documents the supplementary demonstration videos that showcase the A3C agent's performance across various Super Mario Bros scenarios and edge cases. These additional demos complement the primary demonstration videos covered in [Primary Demo Videos](#4.1) and provide detailed behavioral analysis beyond the main training outputs documented in [Training Output Videos](#4.2).

The additional demo examples serve to illustrate the agent's adaptability, failure modes, and performance variations across different game worlds, levels, and challenging scenarios that may not be captured in the primary demonstrations.

## Demo Generation Architecture

The additional demo examples are generated through the same testing infrastructure as the primary demos, but focus on specific scenarios and edge cases to provide comprehensive coverage of agent behavior.

```mermaid
graph TB
    subgraph "Demo Generation System"
        TEST["test.py"]
        MODEL["ActorCritic Model"]
        ENV["env.py Environment"]
        MONITOR["Monitor Class"]
    end
    
    subgraph "Demo Categories"
        WORLD2["World 2 Scenarios<br/>video_2_1.gif<br/>video_2_2.gif<br/>video_2_4.gif"]
        WORLD3["World 3 Scenarios<br/>video_3_2.gif<br/>video_3_3.gif"]
        WORLD5["World 5 Scenarios<br/>video_5_1.gif"]
        WORLD6["World 6 Scenarios<br/>video_6_3.gif"]
    end
    
    subgraph "Output Processing"
        FFMPEG["ffmpeg Recording"]
        GIF["GIF Conversion"]
        STORAGE["demo/ Directory"]
    end
    
    TEST --> MODEL
    TEST --> ENV
    ENV --> MONITOR
    MONITOR --> FFMPEG
    FFMPEG --> GIF
    GIF --> STORAGE
    
    STORAGE --> WORLD2
    STORAGE --> WORLD3
    STORAGE --> WORLD5
    STORAGE --> WORLD6
    
    style TEST fill:#ff9999
    style ENV fill:#99ff99
    style MONITOR fill:#99ccff
```

Sources: [demo/video_2_1.gif](), [demo/video_2_2.gif](), [demo/video_2_4.gif](), [demo/video_3_2.gif](), [demo/video_3_3.gif](), [demo/video_5_1.gif](), [demo/video_6_3.gif]()

## Demo Categorization by Game World

The additional demo examples are systematically organized by Super Mario Bros world and level combinations, providing coverage across the game's diverse challenges and environments.

| World | Level | Demo File | Scenario Type |
|-------|-------|-----------|---------------|
| 2 | 1 | `video_2_1.gif` | Underground level navigation |
| 2 | 2 | `video_2_2.gif` | Water level mechanics |
| 2 | 4 | `video_2_4.gif` | Castle level completion |
| 3 | 2 | `video_3_2.gif` | Platform jumping challenges |
| 3 | 3 | `video_3_3.gif` | Bridge and gap navigation |
| 5 | 1 | `video_5_1.gif` | Advanced world mechanics |
| 6 | 3 | `video_6_3.gif` | Complex enemy patterns |

## Technical Implementation Details

The additional demos utilize the same core infrastructure as the primary demonstration system, leveraging the testing framework to evaluate agent performance across diverse scenarios.

```mermaid
graph LR
    subgraph "Demo Recording Pipeline"
        LOAD["load_model()"]
        INIT["init_environment()"]
        RECORD["record_gameplay()"]
        SAVE["save_demo()"]
    end
    
    subgraph "Environment Configuration"
        MARIO["gym_super_mario_bros"]
        JOYPAD["JoypadSpace"]
        MONITOR["Monitor Wrapper"]
        PROCESS["Frame Processing"]
    end
    
    subgraph "Model Evaluation"
        ACTOR["Actor Network"]
        CRITIC["Critic Network"]
        LSTM["LSTM Memory"]
        ACTION["Action Selection"]
    end
    
    LOAD --> INIT
    INIT --> RECORD
    RECORD --> SAVE
    
    INIT --> MARIO
    MARIO --> JOYPAD
    JOYPAD --> MONITOR
    MONITOR --> PROCESS
    
    RECORD --> ACTOR
    RECORD --> CRITIC
    ACTOR --> LSTM
    CRITIC --> LSTM
    LSTM --> ACTION
    
    style LOAD fill:#ff9999
    style RECORD fill:#99ccff
    style MONITOR fill:#99ff99
```

Sources: [test.py](), [src/env.py](), [src/model.py]()

## World-Specific Demo Analysis

### World 2 Demonstrations

The World 2 demos (`video_2_1.gif`, `video_2_2.gif`, `video_2_4.gif`) showcase the agent's performance in underground and water-based environments, which present unique navigation challenges compared to the standard overworld levels.

**Underground Navigation (`video_2_1.gif`):**
- Demonstrates agent adaptation to darker visual environments
- Shows handling of different enemy spawn patterns
- Illustrates pipe navigation and coin collection strategies

**Water Level Mechanics (`video_2_2.gif`):**
- Captures agent behavior in underwater physics
- Shows swimming controls and Blooper enemy avoidance
- Demonstrates timing-based obstacle navigation

**Castle Completion (`video_2_4.gif`):**
- Records boss encounter strategies
- Shows fire bar timing and Bowser pattern recognition
- Captures level completion and progression mechanics

### World 3 and Advanced Scenarios

The higher-numbered world demos (`video_3_2.gif`, `video_3_3.gif`, `video_5_1.gif`, `video_6_3.gif`) demonstrate the agent's performance as game difficulty increases and more complex mechanics are introduced.

**Platform Challenges (`video_3_2.gif`, `video_3_3.gif`):**
- Show precise jumping and timing requirements
- Demonstrate gap navigation and moving platform handling
- Illustrate agent adaptation to increased enemy density

**Advanced World Performance (`video_5_1.gif`, `video_6_3.gif`):**
- Capture late-game scenario handling
- Show complex enemy pattern recognition
- Demonstrate maintained performance despite increased difficulty

## Demo File Structure and Access Patterns

The additional demo files follow a consistent naming convention and are stored in the `demo/` directory alongside the primary demonstrations.

```mermaid
graph TD
    subgraph "Demo File Organization"
        DEMO_DIR["demo/"]
        
        subgraph "Additional Demos"
            WORLD2_1["video_2_1.gif"]
            WORLD2_2["video_2_2.gif"] 
            WORLD2_4["video_2_4.gif"]
            WORLD3_2["video_3_2.gif"]
            WORLD3_3["video_3_3.gif"]
            WORLD5_1["video_5_1.gif"]
            WORLD6_3["video_6_3.gif"]
        end
        
        subgraph "File Properties"
            SIZE["File Size: ~2-6MB"]
            FORMAT["Format: GIF89a"]
            ENCODING["Encoding: LZW Compressed"]
            DURATION["Duration: ~30-60 seconds"]
        end
    end
    
    DEMO_DIR --> WORLD2_1
    DEMO_DIR --> WORLD2_2
    DEMO_DIR --> WORLD2_4
    DEMO_DIR --> WORLD3_2
    DEMO_DIR --> WORLD3_3
    DEMO_DIR --> WORLD5_1
    DEMO_DIR --> WORLD6_3
    
    WORLD2_1 --> SIZE
    WORLD2_1 --> FORMAT
    WORLD2_1 --> ENCODING
    WORLD2_1 --> DURATION
    
    style DEMO_DIR fill:#ffeb3b
    style SIZE fill:#e8f5e8
```

Sources: [demo/video_2_1.gif](), [demo/video_2_2.gif](), [demo/video_2_4.gif](), [demo/video_3_2.gif](), [demo/video_3_3.gif](), [demo/video_5_1.gif](), [demo/video_6_3.gif]()

## Integration with Testing Framework

These additional demos are generated using the same testing infrastructure that produces the primary demonstrations, ensuring consistent evaluation methodology and reproducible results across all demonstration categories.

The demos serve as valuable resources for:
- **Performance Validation**: Verifying agent behavior across diverse game scenarios
- **Failure Analysis**: Identifying specific situations where the agent struggles
- **Behavioral Documentation**: Capturing edge cases and unusual gameplay situations
- **Research Documentation**: Providing visual evidence of training effectiveness across game complexity gradients

Sources: [test.py](), [src/env.py](), [src/model.py]()