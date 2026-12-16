<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dreamer · page 5 Models · fetched 2026-11-24 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/models/__init__.py](dreamer/models/__init__.py)

</details>



This page documents the core model components in the Dreamer system, specifically the base RNN cell interface and RSSM (Recurrent State-Space Model) implementation. These models form the foundation of Dreamer's world model, which learns compact latent representations of environment dynamics.

For neural network architectures that build upon these models, see [Neural Networks](#6). For the control algorithms that use these models, see [Control System](#4).

## Purpose and Architecture

The `dreamer.models` package provides the fundamental building blocks for Dreamer's world model. The world model is responsible for learning a compressed representation of environment dynamics in latent space, enabling efficient planning and imagination-based learning.

The models package consists of two primary components:

| Component | Purpose | Key Functionality |
|-----------|---------|------------------|
| `Base` | Abstract interface for RNN cells | Prior/posterior state management, standardized cell interface |
| `RSSM` | Core world model implementation | Stochastic state transitions, belief state tracking, latent dynamics |

## Package Structure

The models package follows a simple two-component architecture:

```mermaid
graph TB
    subgraph "dreamer.models"
        INIT["__init__.py<br/>Package Entry Point"]
        BASE["base.py<br/>Base RNN Cell Interface"]
        RSSM_FILE["rssm.py<br/>RSSM Implementation"]
    end
    
    subgraph "Exported Classes"
        BASE_CLASS["Base"]
        RSSM_CLASS["RSSM"]
    end
    
    INIT --> BASE_CLASS
    INIT --> RSSM_CLASS
    BASE --> BASE_CLASS
    RSSM_FILE --> RSSM_CLASS
    BASE_CLASS --> RSSM_CLASS
```

**Sources:** [dreamer/models/__init__.py:19-20]()

## Base RNN Cell Interface

The `Base` class provides an abstract interface for recurrent neural network cells used throughout the Dreamer system. This interface standardizes how models handle temporal sequences and state management.

### Key Responsibilities

The `Base` interface defines the contract for:

- **State Management**: Handling both prior and posterior state representations
- **Temporal Processing**: Processing sequences of observations and actions
- **Interface Standardization**: Providing consistent API across different model implementations

### Integration with Dreamer Architecture

```mermaid
graph LR
    subgraph "Base Interface Responsibilities"
        STATE["State Management<br/>Prior/Posterior States"]
        TEMPORAL["Temporal Processing<br/>Sequence Handling"]
        API["Standardized API<br/>Consistent Interface"]
    end
    
    subgraph "Concrete Implementations"
        RSSM_IMPL["RSSM Implementation"]
        OTHER["Other RNN Cells"]
    end
    
    STATE --> RSSM_IMPL
    TEMPORAL --> RSSM_IMPL
    API --> RSSM_IMPL
    API --> OTHER
```

**Sources:** [dreamer/models/__init__.py:19](), [dreamer/models/base.py]()

## RSSM (Recurrent State-Space Model)

The `RSSM` class implements the core world model that learns environment dynamics in latent space. This is the central component that enables Dreamer's imagination-based learning approach.

### Architecture and Functionality

The RSSM maintains both deterministic and stochastic representations of environment state:

```mermaid
graph TB
    subgraph "RSSM Components"
        BELIEF["Belief State<br/>Deterministic RNN Hidden State"]
        POSTERIOR["Posterior State<br/>Stochastic Latent State"]
        PRIOR["Prior State<br/>Predicted Latent State"]
    end
    
    subgraph "Input Processing"
        OBS["Observations<br/>Encoded Images/States"]
        ACTIONS["Actions<br/>Agent Actions"]
        REWARDS["Rewards<br/>Environment Rewards"]
    end
    
    subgraph "State Transitions"
        TRANSITION["State Transition Function"]
        OBSERVATION_MODEL["Observation Model"]
        REWARD_MODEL["Reward Model"]
    end
    
    OBS --> POSTERIOR
    ACTIONS --> BELIEF
    BELIEF --> PRIOR
    BELIEF --> TRANSITION
    POSTERIOR --> OBSERVATION_MODEL
    POSTERIOR --> REWARD_MODEL
    PRIOR --> OBSERVATION_MODEL
    PRIOR --> REWARD_MODEL
```

### State Representation

The RSSM maintains a dual representation of environment state:

| State Type | Description | Usage |
|------------|-------------|-------|
| **Belief State** | Deterministic RNN hidden state | Maintains temporal context and history |
| **Posterior State** | Stochastic latent state (conditioned on observations) | Represents current environment state |
| **Prior State** | Stochastic latent state (predicted without observations) | Used for imagination and planning |

### Integration with Learning Process

```mermaid
graph TB
    subgraph "Training Phase"
        REAL_OBS["Real Observations"]
        ENCODED["Encoded States"]
        POSTERIOR_TRAIN["Posterior States<br/>Conditioned on Real Data"]
        PRIOR_TRAIN["Prior States<br/>Predicted from Belief"]
    end
    
    subgraph "Imagination Phase"
        IMAGINED["Imagined Trajectories"]
        PRIOR_IMAGINE["Prior States<br/>Rollout in Latent Space"]
        VALUE_LEARNING["Value Model Learning"]
        ACTION_LEARNING["Action Model Learning"]
    end
    
    REAL_OBS --> ENCODED
    ENCODED --> POSTERIOR_TRAIN
    POSTERIOR_TRAIN --> PRIOR_TRAIN
    PRIOR_TRAIN --> IMAGINED
    IMAGINED --> PRIOR_IMAGINE
    PRIOR_IMAGINE --> VALUE_LEARNING
    PRIOR_IMAGINE --> ACTION_LEARNING
```

**Sources:** [dreamer/models/__init__.py:20](), [dreamer/models/rssm.py]()

## Model Integration in Dreamer System

The models package integrates with the broader Dreamer architecture through several key interfaces:

### Connection to Neural Networks

```mermaid
graph LR
    subgraph "dreamer.models"
        BASE_M["Base"]
        RSSM_M["RSSM"]
    end
    
    subgraph "dreamer.networks"
        ENCODER["Convolutional Encoder"]
        DECODER["Convolutional Decoder"]
        FEEDFORWARD["Feed-Forward Networks"]
    end
    
    subgraph "Learned Components"
        WORLD_MODEL["World Model"]
        VALUE_MODEL["Value Model"]
        ACTION_MODEL["Action Model"]
    end
    
    ENCODER --> RSSM_M
    RSSM_M --> DECODER
    RSSM_M --> FEEDFORWARD
    RSSM_M --> WORLD_MODEL
    WORLD_MODEL --> VALUE_MODEL
    WORLD_MODEL --> ACTION_MODEL
```

### Usage in Control System

The models are utilized by the control system for planning and decision-making:

| Control Component | Model Usage | Purpose |
|-------------------|-------------|---------|
| **MPCAgent** | RSSM state predictions | Model predictive control planning |
| **Planner** | RSSM imagination rollouts | Trajectory optimization |
| **Simulation** | RSSM world model | Environment dynamics simulation |

**Sources:** [dreamer/models/__init__.py:19-20]()

## Code Entity Mapping

The following table maps natural language concepts to specific code entities:

| Concept | Code Entity | Location |
|---------|-------------|----------|
| Base RNN Interface | `Base` class | `dreamer.models.Base` |
| World Model Implementation | `RSSM` class | `dreamer.models.RSSM` |
| Package Entry Point | `__init__.py` imports | `dreamer.models.__init__` |
| State Management | `Base` methods | Abstract methods in `Base` |
| Latent Dynamics | `RSSM` methods | Implementation in `RSSM` |

**Sources:** [dreamer/models/__init__.py:19-20]()

---

