<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ravens · page 4 Learning Agents · fetched 2026-11-24 -->

# Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/agents/__init__.py](ravens/agents/__init__.py)
- [ravens/agents/dummy.py](ravens/agents/dummy.py)

</details>



This document covers the learning agents system in Ravens, which provides the intelligence layer that learns to perform manipulation tasks through various machine learning approaches. Learning agents consume demonstration data and learn policies that can execute manipulation primitives to solve tasks.

For information about the motion primitives that agents control, see [Action Primitives](#3.1). For details about the training pipeline that uses these agents, see [Data Pipeline and Training](#6).

## Agent System Overview

Learning agents in Ravens serve as the central intelligence component that bridges high-level task goals with low-level robot control. They learn manipulation policies from expert demonstrations and output parameterized primitive actions during task execution.

```mermaid
graph TB
    subgraph "Agent Learning Pipeline"
        Dataset[Dataset] --> Agent[Learning Agent]
        Agent --> Models[Neural Network Models]
        Models --> Policy[Learned Policy]
    end
    
    subgraph "Agent Execution"
        Obs[Observations] --> Policy
        Policy --> Action[Primitive Action]
        Action --> Env[Environment]
        Env --> Reward[Reward/Feedback]
    end
    
    subgraph "Agent Components"
        CameraConfig["camera_config"]
        ModelDir["models_dir"]
        Training["train()"]
        Acting["act()"]
        LoadSave["load()/save()"]
    end
    
    Agent --> CameraConfig
    Agent --> ModelDir
    Agent --> Training
    Agent --> Acting
    Agent --> LoadSave
    
    Training --> Models
    Acting --> Action
```

Sources: [ravens/agents/__init__.py:16-44](), [ravens/agents/dummy.py:28-149]()

All agents in Ravens follow a common interface pattern defined by the `DummyAgent` template. This interface ensures consistent integration with the training and evaluation pipeline while allowing different learning algorithms to be implemented as drop-in replacements.

## Agent Interface

The Ravens agent interface defines the core methods and attributes that all learning agents must implement. The `DummyAgent` class serves as the reference implementation and template for creating new agents.

### Core Agent Structure

| Method/Attribute | Purpose | Required |
|------------------|---------|----------|
| `__init__(name, task)` | Initialize agent with name and task type | Yes |
| `train(dataset, num_iter, writer, validation_dataset)` | Train agent on demonstration dataset | Yes |
| `act(obs, info)` | Generate action from current observations | Yes |
| `load(num_iter)` | Load pre-trained model weights | Yes |
| `save()` | Save current model weights | Yes |
| `camera_config` | Camera configuration for observations | Yes |
| `models_dir` | Directory for saving/loading models | Yes |

```mermaid
sequenceDiagram
    participant Train as "Training Script"
    participant Agent as "Learning Agent"
    participant Dataset as "Dataset"
    participant Env as "Environment"
    
    Train->>Agent: Initialize agent
    Agent->>Agent: Setup camera_config, models_dir
    
    loop Training Loop
        Train->>Agent: train(dataset, num_iter)
        Agent->>Dataset: random_sample()
        Dataset->>Agent: obs, act, info
        Agent->>Agent: Compute loss, update models
        Agent->>Agent: save()
    end
    
    loop Evaluation Loop
        Env->>Agent: act(obs, info)
        Agent->>Agent: Process observations
        Agent->>Env: Return action dict
    end
```

Sources: [ravens/agents/dummy.py:28-149]()

### Action Format

All agents return actions in a standardized dictionary format:

```python
act = {
    'camera_config': self.camera_config,  # Camera configuration used
    'primitive': 'pick_place',            # Primitive type ('pick_place', 'push', 'sweep')
    'params': {                           # Primitive-specific parameters
        'pose0': (position, rotation),    # Start pose
        'pose1': (position, rotation)     # End pose (for pick_place)
    }
}
```

The `primitive` field determines which motion primitive will be executed, while `params` contains the pose parameters that parameterize the primitive's execution.

Sources: [ravens/agents/dummy.py:73-100]()

## Available Agent Types

Ravens provides several categories of learning agents, each implementing different approaches to manipulation learning. These agents are registered in a centralized `names` dictionary for dynamic selection.

### Agent Categories

```mermaid
graph TB
    subgraph "Vision-Based Agents"
        TransporterAgent["OriginalTransporterAgent<br/>Attention-based manipulation"]
        Transporter6d["Transporter6dAgent<br/>6DOF pose prediction"]
        ConvMLP["PickPlaceConvMlpAgent<br/>CNN + MLP regression"]
        Form2Fit["Form2FitAgent<br/>Shape matching approach"]
    end
    
    subgraph "State-Based Agents"
        GtState["GtStateAgent<br/>Ground truth state input"]
        GtState6D["GtState6DAgent<br/>6DOF ground truth poses"]
        GtState2Step["GtState2StepAgent<br/>Multi-step planning"]
    end
    
    subgraph "Specialized Variants"
        NoTransport["NoTransportTransporterAgent<br/>Pick-only variant"]
        PerPixel["PerPixelLossTransporterAgent<br/>Dense loss computation"]
        GoalTransporter["GoalTransporterAgent<br/>Goal-conditioned"]
    end
    
    subgraph "Development Tools"
        Dummy["DummyAgent<br/>Template and testing"]
    end
```

Sources: [ravens/agents/__init__.py:18-44]()

### Agent Selection System

The Ravens framework uses a registration system that maps string identifiers to agent classes, enabling dynamic agent selection from configuration files or command-line arguments.

| Agent Key | Class | Approach |
|-----------|-------|----------|
| `'dummy'` | `DummyAgent` | Template/testing agent |
| `'transporter'` | `OriginalTransporterAgent` | Attention-based vision |
| `'transporter_6d'` | `Transporter6dAgent` | 6DOF Transporter |
| `'conv_mlp'` | `PickPlaceConvMlpAgent` | CNN + MLP regression |
| `'form2fit'` | `Form2FitAgent` | Shape matching |
| `'gt_state'` | `GtStateAgent` | Ground truth state |
| `'gt_state_6d'` | `GtState6DAgent` | 6DOF ground truth |

```mermaid
flowchart LR
    Config["Agent Config<br/>'transporter'"] --> Names["names dict<br/>ravens/agents/__init__.py"]
    Names --> Class["OriginalTransporterAgent<br/>Class Object"]
    Class --> Instance["Agent Instance<br/>Initialized with task"]
    Instance --> Training["Training Pipeline<br/>ravens/train.py"]
```

Sources: [ravens/agents/__init__.py:32-44]()

## Common Agent Features

### Observation Processing

All agents inherit common observation processing capabilities from the base interface, including heightmap reconstruction from RGB-D images and image preprocessing.

The `get_heightmap()` method converts multi-view RGB-D observations into top-down orthographic heightmaps:

- Fuses multiple camera views using pixel-wise averaging
- Applies workspace bounds filtering
- Generates both color and depth heightmaps for policy input

The `preprocess()` method normalizes images using dataset statistics:

- Subtracts mean and divides by standard deviation
- Handles RGB and depth channels separately
- Ensures consistent input distribution for neural networks

Sources: [ravens/agents/dummy.py:123-149]()

### Model Management

Agents implement standardized model persistence through the `load()` and `save()` methods:

- Models are saved to agent-specific directories under `checkpoints/agent_name/`
- The `total_iter` counter tracks training progress across save/load cycles
- Checkpoint management enables resuming training from arbitrary iterations

Sources: [ravens/agents/dummy.py:44-46](), [ravens/agents/dummy.py:106-122]()

This agent system provides a flexible foundation for implementing various manipulation learning approaches while maintaining consistency with the Ravens training and evaluation pipeline.

---

