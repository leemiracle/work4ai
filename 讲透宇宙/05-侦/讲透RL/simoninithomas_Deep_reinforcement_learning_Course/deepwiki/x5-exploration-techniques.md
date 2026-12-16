<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Exploration Techniques · fetched 2026-12-07 -->

# Exploration Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RND Montezuma's revenge PyTorch/README.md](RND Montezuma's revenge PyTorch/README.md)
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/config.conf](RND Montezuma's revenge PyTorch/config.conf)
- [RND Montezuma's revenge PyTorch/config.py](RND Montezuma's revenge PyTorch/config.py)
- [RND Montezuma's revenge PyTorch/envs.py](RND Montezuma's revenge PyTorch/envs.py)
- [RND Montezuma's revenge PyTorch/eval.py](RND Montezuma's revenge PyTorch/eval.py)

</details>



## Purpose and Scope

This document covers the exploration techniques implemented in the Deep Reinforcement Learning Course, with a specific focus on Random Network Distillation (RND). Exploration is a critical challenge in reinforcement learning where agents must balance exploiting known good strategies with exploring new possibilities to discover potentially better rewards. For information about specific policy optimization algorithms that work alongside these exploration techniques, see [Policy Gradient Methods](#2).

## Exploration Challenges in Reinforcement Learning

The exploration-exploitation dilemma is one of the fundamental challenges in reinforcement learning. In environments with sparse or delayed rewards, such as Montezuma's Revenge, traditional exploration strategies like ε-greedy or entropy-based methods often fail because the agent may never encounter any positive rewards through random exploration.

```mermaid
flowchart TD
    subgraph "Exploration Challenges"
        A["Sparse Rewards"] --> D["Agent rarely encounters<br>positive feedback"]
        B["Deceptive Rewards"] --> E["Local optima trap<br>the agent"]
        C["Large State Spaces"] --> F["Inefficient random<br>exploration"]
    end
    
    subgraph "Traditional Methods"
        G["ε-greedy"]
        H["Entropy Bonuses"]
        I["Parameter Noise"]
    end
    
    subgraph "Advanced Techniques"
        J["Random Network<br>Distillation (RND)"]
        K["Intrinsic Curiosity<br>Module (ICM)"]
        L["Go-Explore"]
    end
    
    D --> J
    E --> J
    F --> J
```

Sources: [RND Montezuma's revenge PyTorch/README.md]()

## Random Network Distillation (RND)

Random Network Distillation is an exploration technique that generates intrinsic rewards based on novelty. It addresses the exploration challenges by encouraging the agent to visit states that it hasn't seen before or is uncertain about.

### Core Concept

RND uses two neural networks:
1. A fixed, randomly initialized **target network** that produces random but consistent outputs for any input state
2. A trainable **predictor network** that tries to predict the output of the target network

The prediction error serves as an intrinsic reward signal that encourages exploration of novel states. As the agent visits states more frequently, the predictor becomes better at predicting the target network's output for those states, reducing the intrinsic reward and pushing the agent to explore elsewhere.

```mermaid
flowchart LR
    subgraph "Random Network Distillation"
        A["Environment<br>Observation"] --> B["Target Network<br>(Fixed Random Weights)"]
        A --> C["Predictor Network<br>(Trainable)"]
        B --> D["Target Features"]
        C --> E["Predicted Features"]
        D --> F["Prediction Error<br>(Intrinsic Reward)"]
        E --> F
        F --> G["Total Reward<br>(Intrinsic + Extrinsic)"]
        H["External Reward"] --> G
        G --> I["Policy Update"]
        F --> J["Predictor Update"]
    end
```

Sources: [RND Montezuma's revenge PyTorch/agents.py](), [RND Montezuma's revenge PyTorch/config.conf]()

## RND Implementation in the Repository

The repository implements RND combined with Proximal Policy Optimization (PPO) for the notoriously difficult exploration challenge of Montezuma's Revenge.

### System Architecture

```mermaid
flowchart TD
    subgraph "RND Implementation Components"
        A["RNDAgent"] --> B["RNDModel"]
        B --> C["Target Network"]
        B --> D["Predictor Network"]
        A --> E["PPO Policy"]
        F["AtariEnvironment"] --> G["MontezumaInfoWrapper"]
        A --- F
    end
    
    subgraph "Data Flow"
        H["Game State"] --> I["State Preprocessing"]
        I --> J["Policy Network"]
        I --> K["RND Networks"]
        K --> L["Intrinsic Reward"]
        J --> M["Action Selection"]
        M --> N["Environment Step"]
        N --> O["Extrinsic Reward"]
        L --> P["Combined Reward"]
        O --> P
        P --> Q["Policy Update"]
        L --> R["Predictor Update"]
    end
```

Sources: [RND Montezuma's revenge PyTorch/agents.py](), [RND Montezuma's revenge PyTorch/envs.py]()

### Key Components

1. **RNDAgent**: Implements the agent that combines PPO for policy optimization with RND for exploration
2. **RNDModel**: Contains the target and predictor networks
3. **MontezumaInfoWrapper**: Tracks visited rooms to evaluate exploration performance

#### Computing Intrinsic Rewards

The intrinsic reward is computed as the prediction error between the target and predictor networks:

```mermaid
flowchart LR
    A["compute_intrinsic_reward"] --> B["Process next observation"]
    B --> C["Run target network"]
    B --> D["Run predictor network"]
    C --> E["Calculate prediction error<br>(MSE loss)"]
    D --> E
    E --> F["Return error as<br>intrinsic reward"]
```

Sources: [RND Montezuma's revenge PyTorch/agents.py](), [RND Montezuma's revenge PyTorch/eval.py:128-130]()

## Configuration and Parameters

The RND implementation uses several key parameters that can be configured:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| IntCoef | Weight for intrinsic reward | 1.0 |
| ExtCoef | Weight for extrinsic reward | 2.0 |
| IntGamma | Discount factor for intrinsic rewards | 0.99 |
| Gamma | Discount factor for extrinsic rewards | 0.999 |
| UpdateProportion | Proportion of data used to update predictor | 0.25 |
| NumEnv | Number of parallel environments | 128 |

These parameters balance the influence of intrinsic vs. extrinsic rewards and control how quickly the agent adapts to novel states.

Sources: [RND Montezuma's revenge PyTorch/config.conf:25-31]()

## Environment Processing

The implementation includes specialized environment processing to support effective exploration:

1. **Frame preprocessing**: Converts RGB images to grayscale, resizes to 84x84, and stacks 4 consecutive frames
2. **Room tracking**: Monitors which rooms the agent has visited in Montezuma's Revenge
3. **Sticky actions**: Introduces stochasticity by occasionally repeating the previous action

```mermaid
flowchart TD
    subgraph "AtariEnvironment"
        A["Raw Game Frame"] --> B["MaxAndSkipEnv<br>(Frame Skipping)"]
        B --> C["MontezumaInfoWrapper<br>(Room Tracking)"]
        C --> D["Grayscale Conversion"]
        D --> E["Resize to 84x84"]
        E --> F["Frame Stacking<br>(4 frames)"]
        F --> G["Processed Observation"]
    end
```

Sources: [RND Montezuma's revenge PyTorch/envs.py:53-207]()

## Training Flow

The training process for RND combines policy learning with exploration:

1. Collect experiences using the current policy
2. Compute both extrinsic rewards (from the environment) and intrinsic rewards (from RND)
3. Update the policy using PPO with the combined rewards
4. Update the predictor network to better predict the target network's output

The balance between exploration (following intrinsic rewards) and exploitation (following extrinsic rewards) is controlled by the `IntCoef` and `ExtCoef` parameters.

Sources: [RND Montezuma's revenge PyTorch/agents.py](), [RND Montezuma's revenge PyTorch/eval.py:113-140]()

## Evaluation

The repository includes code to evaluate the exploration performance of trained RND agents:

```mermaid
flowchart TD
    A["Load pre-trained model"] --> B["Initialize environment"]
    B --> C["Run agent in environment"]
    C --> D["Compute intrinsic rewards"]
    D --> E["Track visited rooms"]
    E --> F["Save intrinsic rewards<br>for analysis"]
```

Evaluation metrics include:
- Number of rooms visited (a standard metric for Montezuma's Revenge)
- Total extrinsic reward obtained
- Distribution of intrinsic rewards (indicating exploration patterns)

Sources: [RND Montezuma's revenge PyTorch/eval.py:13-143]()

## Usage

To train an RND agent:
```
python train.py
```

To evaluate a trained RND agent:
```
python eval.py
```

The implementation uses a Tesla K80 GPU for training, which takes approximately 21 hours according to the documentation.

Sources: [RND Montezuma's revenge PyTorch/README.md:5-10]()

## Conclusion

Random Network Distillation represents an advanced exploration technique that helps overcome challenges in environments with sparse rewards. By generating intrinsic rewards based on prediction error, RND encourages the agent to explore novel states systematically rather than randomly.

The implementation in this repository demonstrates how RND can be combined with a policy optimization algorithm (PPO) to solve challenging exploration problems like Montezuma's Revenge. The approach balances exploration (driven by intrinsic rewards) with exploitation (driven by extrinsic rewards) to achieve effective learning in complex environments.

---

