<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dreamer · page 3 Core Architecture · fetched 2026-11-24 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers Dreamer's three-component architecture: the World Model, Action Model, and Value Model that operate together in a compact latent space to enable learning through "latent imagination." For implementation details of individual components, see [Models](#5) and [Neural Networks](#6). For the control system that executes these components, see [Control System](#4).

## Overview

Dreamer implements a model-based reinforcement learning architecture that learns behaviors by imagining trajectories in a learned latent space rather than requiring extensive real environment interaction. The core innovation is the separation of learning (which happens through imagination) from execution (which uses the learned models directly).

```mermaid
graph TB
    subgraph "Environment Interface"
        ENV["Environment<br/>Observations & Rewards"]
    end
    
    subgraph "Core Architecture"
        WM["World Model<br/>Learns latent dynamics"]
        LS["Compact Latent Space<br/>Abstract representations"]
        VM["Value Model<br/>Bellman consistency"]
        AM["Action Model<br/>Policy optimization"]
    end
    
    subgraph "Learning Process"
        IMG["Imagined Trajectories<br/>Latent rollouts"]
        GRAD["Gradient Backpropagation<br/>Through imagination"]
    end
    
    ENV -->|"Real experience"| WM
    WM --> LS
    LS --> IMG
    IMG --> VM
    IMG --> AM
    VM --> GRAD
    AM --> GRAD
    GRAD -->|"Updates"| VM
    GRAD -->|"Updates"| AM
    AM -->|"Actions"| ENV
```

**Dreamer Three-Component Architecture**

Sources: [README.md:30-48]()

## World Model Component

The World Model learns a compressed representation of environment dynamics from past experience and provides the foundation for imagination-based learning. It creates a compact latent space where planning and learning can occur efficiently.

```mermaid
graph LR
    subgraph "World Model Pipeline"
        OBS["Observations<br/>(Images, States)"]
        ENC["Encoder<br/>Compression"]
        LATENT["Latent States<br/>Compact representation"]
        PRED["Predictor<br/>Future dynamics"]
        DEC["Decoder<br/>Reconstruction"]
    end
    
    OBS --> ENC
    ENC --> LATENT
    LATENT --> PRED
    LATENT --> DEC
    PRED -->|"Next states"| LATENT
    DEC -->|"Reconstructed obs"| OBS
```

**World Model Information Flow**

The World Model enables the system to:
- Compress high-dimensional observations into compact latent representations
- Predict future latent states given current states and actions  
- Reconstruct observations from latent states for verification
- Provide a learned environment simulator for imagination

Sources: [README.md:34-39]()

## Action Model Component

The Action Model learns a policy that maximizes value estimates by propagating analytic gradients through imagined trajectories. It operates entirely in latent space during training but produces real actions during environment interaction.

```mermaid
graph TB
    subgraph "Action Model Training"
        LATENT_S["Latent States<br/>From imagination"]
        POLICY["Policy Network<br/>Action distributions"]
        ACTIONS["Sampled Actions<br/>In latent space"]
        VALUE_EST["Value Estimates<br/>From Value Model"]
        GRAD_FLOW["Gradient Flow<br/>Analytic backprop"]
    end
    
    LATENT_S --> POLICY
    POLICY --> ACTIONS
    ACTIONS -->|"Through imagined trajectory"| VALUE_EST
    VALUE_EST --> GRAD_FLOW
    GRAD_FLOW -->|"Policy updates"| POLICY
```

**Action Model Learning Process**

The Action Model:
- Takes latent states as input during both training and execution
- Outputs action distributions appropriate for the environment
- Learns by maximizing value estimates through imagined rollouts
- Uses analytic gradient computation for efficient learning

Sources: [README.md:36-38]()

## Value Model Component

The Value Model optimizes Bellman consistency of imagined trajectories to provide accurate value estimates for policy learning. It learns to predict long-term returns without requiring extensive real environment interaction.

```mermaid
graph TB
    subgraph "Value Model Training"
        IMG_TRAJ["Imagined Trajectories<br/>Latent rollouts"]
        REWARDS["Predicted Rewards<br/>From World Model"]
        VALUE_PRED["Value Predictions<br/>State value function"]
        BELLMAN["Bellman Targets<br/>Consistency optimization"]
        UPDATE["Value Updates<br/>Minimize prediction error"]
    end
    
    IMG_TRAJ --> REWARDS
    IMG_TRAJ --> VALUE_PRED
    REWARDS --> BELLMAN
    VALUE_PRED --> BELLMAN
    BELLMAN --> UPDATE
    UPDATE -->|"Improved estimates"| VALUE_PRED
```

**Value Model Learning Process**

The Value Model:
- Operates on imagined trajectories in latent space
- Maintains Bellman consistency across predicted future states  
- Provides value estimates for action model optimization
- Learns long-horizon value predictions through imagination

Sources: [README.md:35-36]()

## Latent Space Integration

The compact latent space serves as the shared representation where all three components interact. This design enables efficient learning by avoiding the computational overhead of high-dimensional observation spaces.

| Component | Input | Output | Latent Space Role |
|-----------|-------|--------|-------------------|
| World Model | Observations | Latent states | Creates and maintains representation |
| Action Model | Latent states | Action distributions | Consumes for policy decisions |
| Value Model | Latent states | Value estimates | Consumes for value prediction |

```mermaid
graph TB
    subgraph "Latent Space Operations"
        ENCODE["encode()"]
        PREDICT["predict()"] 
        IMAGINE["imagine()"]
        DECODE["decode()"]
    end
    
    subgraph "Components Using Latent Space"
        WM_COMP["World Model"]
        AM_COMP["Action Model"] 
        VM_COMP["Value Model"]
    end
    
    WM_COMP --> ENCODE
    WM_COMP --> PREDICT
    WM_COMP --> DECODE
    
    AM_COMP --> IMAGINE
    VM_COMP --> IMAGINE
    
    ENCODE -->|"Observations → Latents"| PREDICT
    PREDICT -->|"State transitions"| IMAGINE
    IMAGINE -->|"Rollout trajectories"| VM_COMP
    IMAGINE -->|"Rollout trajectories"| AM_COMP
```

**Latent Space Component Interactions**

Sources: [README.md:15-16](), [README.md:34-38]()

## Learning Process Flow

The complete learning process demonstrates how the three components work together to enable learning through latent imagination rather than extensive environment interaction.

```mermaid
flowchart TD
    subgraph "Phase 1: World Model Learning"
        A["Collect Experience<br/>Real environment"]
        B["Train World Model<br/>Encode, predict, decode"]
        C["Latent Space<br/>Compact representation"]
    end
    
    subgraph "Phase 2: Imagination Learning"
        D["Generate Trajectories<br/>Imagine in latent space"]
        E["Compute Values<br/>Bellman consistency"]
        F["Optimize Policy<br/>Gradient through imagination"]
    end
    
    subgraph "Phase 3: Execution"
        G["Execute Actions<br/>Action model output"]
        H["Environment Response<br/>New observations"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> F
    F --> G
    G --> H
    H --> A
    
    E -->|"Update Value Model"| E
    F -->|"Update Action Model"| F
```

**Complete Learning Cycle**

The learning process flow shows:

1. **World Model Learning**: Learn environment dynamics from real experience
2. **Imagination Learning**: Train action and value models using imagined trajectories
3. **Execution**: Apply learned policy to generate new real experience
4. **Iteration**: Continuous improvement through this cycle

This architecture enables Dreamer to "solve visual control tasks using substantially fewer episodes than strong model-free agents" by learning primarily through imagination rather than real environment interaction.

Sources: [README.md:14-17](), [README.md:34-39]()

---

