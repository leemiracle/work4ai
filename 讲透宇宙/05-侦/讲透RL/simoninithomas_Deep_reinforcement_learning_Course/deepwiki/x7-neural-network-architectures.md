<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Neural Network Architectures · fetched 2026-12-07 -->

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dueling Double DQN with PER and fixed-q targets/assets/doom.png](Dueling Double DQN with PER and fixed-q targets/assets/doom.png)
- [Dueling Double DQN with PER and fixed-q targets/assets/model.png](Dueling Double DQN with PER and fixed-q targets/assets/model.png)
- [PPO with Sonic the Hedgehog/assets/PPO.png](PPO with Sonic the Hedgehog/assets/PPO.png)
- [PPO with Sonic the Hedgehog/model.py](PPO with Sonic the Hedgehog/model.py)
- [Policy Gradients/Doom/assets/stack.png](Policy Gradients/Doom/assets/stack.png)
- [Policy Gradients/Doom/health_gathering.cfg](Policy Gradients/Doom/health_gathering.cfg)
- [Policy Gradients/Doom/health_gathering.wad](Policy Gradients/Doom/health_gathering.wad)
- [Policy Gradients/Doom/models/checkpoint](Policy Gradients/Doom/models/checkpoint)

</details>



This page details the various neural network architectures used across different reinforcement learning algorithms in the Deep Reinforcement Learning Course repository. It focuses on the structure and implementation of policy networks, value function networks, and their combinations in different RL algorithms. For information about the training methods used with these architectures, see [Training Methods](#6.2).

## Overview of Network Architectures

The repository implements several neural network architectures tailored to different reinforcement learning algorithms and environments. These architectures share common patterns but differ in their outputs and specific structures based on the algorithm's needs.

```mermaid
graph TD
    subgraph "Common Architecture Patterns"
        Input["Input Layer<br>(State Observation)"] --> FeatureExtractor["Feature Extractor<br>(CNN for images)"]
        FeatureExtractor --> CommonRepresentation["Common Representation<br>(Flattened Features)"]
        
        CommonRepresentation --> PolicyHead["Policy Head<br>(Actor)"]
        CommonRepresentation --> ValueHead["Value Head<br>(Critic)"]
        
        PolicyHead --> ActionProbabilities["Action Probabilities<br>(pi)"]
        ValueHead --> StateValue["State Value<br>(vf)"]
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:67-75]()

## Policy Gradient Architectures

### REINFORCE Architecture

The REINFORCE algorithm uses a simple policy network that maps observations to action probabilities without a value function.

```mermaid
graph TD
    subgraph "REINFORCE Network Architecture"
        Input["Input Layer<br>(State Observation)"] --> CNNLayers["Convolutional Layers<br>(For image inputs)"]
        CNNLayers --> Flatten["Flatten Layer"]
        Flatten --> DenseLayers["Dense Layers"]
        DenseLayers --> PolicyOutput["Policy Output<br>(Action Probabilities)"]
    end
```

Sources: [Policy Gradients/Doom/health_gathering.cfg:13-14](), [Policy Gradients/Doom/models/checkpoint:1-2]()

### Advantage Actor-Critic (A2C) Architecture

The A2C architecture extends the policy network with a value function head to estimate state values, enabling the computation of advantage estimates.

### Proximal Policy Optimization (PPO) Architecture

The PPO algorithm uses an actor-critic architecture similar to A2C, but with specialized components for the PPO objective function.

```mermaid
graph TD
    subgraph "PPO Network Architecture"
        Input["Input Layer<br>(State Observation)"] --> CNNFeatures["CNN Feature Extractor"]
        CNNFeatures --> Flatten["Flatten Layer"]
        Flatten --> FullyConnected["Fully Connected Layers"]
        
        FullyConnected --> PolicyHead["Policy Head<br>(Actor)"]
        FullyConnected --> ValueHead["Value Head<br>(Critic)"]
        
        PolicyHead --> ActionLogits["Action Logits<br>(pi)"]
        ActionLogits --> ProbabilityDistribution["Probability Distribution<br>(pd)"]
        
        ValueHead --> StateValueEstimate["State Value Estimate<br>(vf)"]
        
        ProbabilityDistribution --> Entropy["Entropy<br>(for exploration)"]
        ProbabilityDistribution --> SampledActions["Sampled Actions"]
        
        StateValueEstimate --> ValueLoss["Value Loss"]
        SampledActions --> PolicyLoss["Policy Loss"]
        
        Entropy --> TotalLoss["Total Loss"]
        ValueLoss --> TotalLoss
        PolicyLoss --> TotalLoss
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:82-128](), [PPO with Sonic the Hedgehog/assets/PPO.png:1-6]()

## Value-Based Architectures

### Dueling Double DQN Architecture

The Dueling Double DQN architecture separates the estimation of state values and action advantages, which are then combined to produce Q-values.

```mermaid
graph TD
    subgraph "Dueling Double DQN Architecture"
        Input["Input Layer<br>(State Observation)"] --> CNNLayers["Convolutional Layers"]
        CNNLayers --> Flatten["Flatten Layer"]
        Flatten --> FeatureRepresentation["Feature Representation"]
        
        FeatureRepresentation --> ValueStream["Value Stream<br>(State Value)"]
        FeatureRepresentation --> AdvantageStream["Advantage Stream<br>(Action Advantages)"]
        
        ValueStream --> V["V(s)<br>State Value"]
        AdvantageStream --> A["A(s,a)<br>Action Advantages"]
        
        V --> QValues["Q-Values<br>Q(s,a) = V(s) + A(s,a) - mean(A(s,a))"]
        A --> QValues
    end
```

Sources: [Dueling Double DQN with PER and fixed-q targets/assets/model.png:1-6](), [Dueling Double DQN with PER and fixed-q targets/assets/doom.png:1-5]()

## Implementation Details

### Networks in TensorFlow

The neural networks in this repository are implemented using TensorFlow. The architecture definitions typically create placeholders for inputs, define the network structure, and provide methods for sampling actions and computing values.

```mermaid
graph TD
    subgraph "Policy Class Implementation"
        Init["__init__(sess, ob_space, ac_space, ...)"] --> DefineInputs["Define Input Placeholders"]
        DefineInputs --> BuildNetwork["Build Network Architecture"]
        BuildNetwork --> DefineOutputs["Define Outputs (pi, vf, pd)"]
        DefineOutputs --> DefineMethods["Define Methods (step, value, etc.)"]
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:27-47]()

### Input Processing

Most architectures include preprocessing steps for the observations, especially for image inputs from environments like Doom and Sonic.

For image inputs:
1. Grayscale conversion
2. Resizing to a standard dimension (often 84x84 pixels)
3. Normalization (scaling pixel values to [0,1] range)
4. Frame stacking (combining several consecutive frames)

```mermaid
graph TD
    subgraph "Image Observation Preprocessing"
        RawFrame["Raw Game Frame<br>(RGB)"] --> Grayscale["Convert to Grayscale"]
        Grayscale --> Resize["Resize to 84x84"]
        Resize --> Normalize["Normalize Pixel Values"]
        Normalize --> Stack["Stack 4 Consecutive Frames"]
        Stack --> NetworkInput["Network Input<br>(4x84x84)"]
    end
```

Sources: [Policy Gradients/Doom/health_gathering.cfg:13-14](), [Policy Gradients/Doom/stack.png:1-5]()

## Environment-Specific Adaptations

### Sonic the Hedgehog

The Sonic environment uses a CNN-based architecture to process the game frames.

- Input: Game frames resized to 84x84 pixels, stacked 4 frames deep
- Feature extraction: Multiple convolutional layers
- Output: Actions specific to Sonic's movement (left, right, jump, etc.)

### Doom

The Doom environment also uses CNN-based architectures with:

- Input: Game frames in grayscale, often at 84x84 resolution
- Feature extraction: Convolutional layers to identify visual features
- Output: Actions available in the specific Doom scenario (e.g., turn left, turn right, move forward)

```mermaid
graph TD
    subgraph "Doom Network Architecture"
        Input["Input: 84x84 Grayscale Frame"] --> Conv1["Conv Layer 1"]
        Conv1 --> Conv2["Conv Layer 2"]
        Conv2 --> Conv3["Conv Layer 3"]
        Conv3 --> Flatten["Flatten Layer"]
        Flatten --> FC1["Fully Connected Layer 1"]
        FC1 --> FC2["Fully Connected Layer 2"]
        FC2 --> PolicyOutput["Policy Output<br>(TURN_LEFT, TURN_RIGHT, MOVE_FORWARD)"]
        FC2 --> ValueOutput["Value Output<br>(State Value)"]
    end
```

Sources: [Policy Gradients/Doom/health_gathering.cfg:13-14](), [Policy Gradients/Doom/health_gathering.cfg:26-31]()

## Architecture Components Breakdown

### Convolutional Layers

Most architectures use convolutional layers for processing image-based observations:

| Layer | Filters | Kernel Size | Stride | Activation |
|-------|---------|-------------|--------|------------|
| Conv1 | 32      | 8x8         | 4      | ReLU       |
| Conv2 | 64      | 4x4         | 2      | ReLU       |
| Conv3 | 64      | 3x3         | 1      | ReLU       |

### Fully Connected Layers

Following the convolutional layers, the networks typically include fully connected layers:

| Layer | Units | Activation |
|-------|-------|------------|
| FC1   | 512   | ReLU       |
| FC2   | Varies| None       |

### Output Layers

The output layer configuration depends on the algorithm:

| Algorithm | Policy Output | Value Output |
|-----------|---------------|--------------|
| REINFORCE | Action logits | None         |
| A2C       | Action logits | State value  |
| PPO       | Action logits | State value  |
| Dueling DQN| None         | State value + Action advantages |

## Code Structure

```mermaid
graph TD
    subgraph "Network Architecture Code Structure"
        ArchitectureModule["architecture.py<br>(Network Definitions)"] --> PolicyClass["Policy Class<br>(Network Implementation)"]
        PolicyClass --> StepModel["step_model<br>(For Sampling)"]
        PolicyClass --> TrainModel["train_model<br>(For Training)"]
        
        ModelModule["model.py<br>(Algorithm Implementation)"] --> ArchitectureModule
        ModelModule --> Runner["Runner Class<br>(Experience Collection)"]
        
        RunnerClass["Runner<br>(Collects Trajectories)"] --> ModelClass["Model<br>(Handles Training)"]
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:27-47](), [PPO with Sonic the Hedgehog/model.py:202-222]()

## Key Implementation Patterns

### Actor-Critic Structure

Many architectures follow the actor-critic pattern:

```mermaid
graph TD
    subgraph "Actor-Critic Structure"
        SharedNetwork["Shared Feature Extractor"] --> ActorNetwork["Actor Network<br>(Policy)"]
        SharedNetwork --> CriticNetwork["Critic Network<br>(Value Function)"]
        
        ActorNetwork --> PolicyOutput["Policy Output<br>(Action Selection)"]
        CriticNetwork --> ValueOutput["Value Output<br>(State Evaluation)"]
        
        PolicyOutput --> PolicyLoss["Policy Loss<br>(Objective Improvement)"]
        ValueOutput --> ValueLoss["Value Loss<br>(Value Estimation)"]
        
        PolicyLoss --> TotalLoss["Total Loss"]
        ValueLoss --> TotalLoss
    end
```

Sources: [PPO with Sonic the Hedgehog/model.py:82-96](), [PPO with Sonic the Hedgehog/model.py:97-121]()

### Action Sampling

The networks use different methods for action sampling based on the algorithm:

- **REINFORCE/A2C/PPO**: Sample from categorical distribution (softmax outputs)
- **DQN**: Epsilon-greedy selection from Q-values

## Conclusion

The neural network architectures in this repository follow common patterns but are adapted to specific algorithms and environments. Most use convolutional layers for processing image inputs, followed by fully connected layers and specialized output heads. The actor-critic structure is prevalent across policy gradient methods, while the Dueling DQN architecture separates value and advantage estimation for improved performance.

---

