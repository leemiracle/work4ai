<!-- source: DeepWiki mcp.deepwiki.com · repo Luca96/carla-driving-rl-agent · page 4 Model Weights and Configuration · fetched 2026-12-07 -->

# Model Weights and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [weights/stage-s2/config.json](weights/stage-s2/config.json)
- [weights/stage-s2/dynamics_model.index](weights/stage-s2/dynamics_model.index)
- [weights/stage-s2/policy_net.index](weights/stage-s2/policy_net.index)

</details>



This document covers the model persistence system in the CARLA driving RL agent, including how trained model weights are organized across curriculum stages and how configuration parameters are managed. This page focuses on the overall structure and organization of saved models and their associated configurations.

For detailed information about the specific neural network components (policy, value, and dynamics networks) within each stage, see [Stage-Specific Model Components](#4.1). For technical details about the serialization format and weight loading mechanisms, see [Model Weight Data and Serialization](#4.2).

## Model Persistence Architecture

The system employs a stage-based model persistence strategy that aligns with the curriculum learning approach. Each curriculum stage maintains its own set of model weights and configuration parameters, enabling progressive skill development and easy rollback to previous stages if needed.

```mermaid
graph TB
    subgraph "Curriculum Learning Pipeline"
        S1["Stage S1<br/>Fixed Origins"]
        S2["Stage S2<br/>Random Origins + Pedestrians"] 
        S3["Stage S3<br/>Vehicles + Weather"]
        S4["Stage S4<br/>Multiple Towns"]
        S5["Stage S5<br/>Dense Traffic"]
    end
    
    subgraph "Model Weight Directories"
        WS1["weights/stage-s1/"]
        WS2["weights/stage-s2/"]
        WS3["weights/stage-s3/"]
        WS4["weights/stage-s4/"]
        WS5["weights/stage-s5/"]
    end
    
    subgraph "Stage Model Components"
        POLICY["policy_net.*<br/>Policy Network Weights"]
        VALUE["value_net.*<br/>Value Network Weights"]
        DYNAMICS["dynamics_model.*<br/>Dynamics Model Weights"]
        CONFIG["config.json<br/>Hyperparameters"]
    end
    
    S1 --> WS1
    S2 --> WS2
    S3 --> WS3
    S4 --> WS4
    S5 --> WS5
    
    WS1 --> POLICY
    WS1 --> VALUE
    WS1 --> DYNAMICS
    WS1 --> CONFIG
    
    WS2 --> POLICY
    WS2 --> VALUE
    WS2 --> DYNAMICS
    WS2 --> CONFIG
    
    style S1 fill:#f9f9f9
    style WS1 fill:#e8f5e8
    style POLICY fill:#fff3e0
```

Sources: [weights/stage-s2/policy_net.index](), [weights/stage-s2/dynamics_model.index](), [weights/stage-s2/config.json]()

## Directory Structure and Organization

Each curriculum stage maintains a dedicated directory under the `weights/` folder, containing all model components required for that stage. This organization enables independent model management and facilitates transfer learning between stages.

| Directory | Purpose | Contents |
|-----------|---------|----------|
| `weights/stage-s1/` | Stage 1 model artifacts | Policy, value, dynamics networks + config |
| `weights/stage-s2/` | Stage 2 model artifacts | Policy, value, dynamics networks + config |
| `weights/stage-s3/` | Stage 3 model artifacts | Policy, value, dynamics networks + config |
| `weights/stage-s4/` | Stage 4 model artifacts | Policy, value, dynamics networks + config |
| `weights/stage-s5/` | Stage 5 model artifacts | Policy, value, dynamics networks + config |

### Model File Components

Within each stage directory, the following files are maintained:

```mermaid
graph LR
    subgraph "Stage Directory (e.g., stage-s2/)"
        POLICY_DATA["policy_net.data-*<br/>Policy weights binary"]
        POLICY_INDEX["policy_net.index<br/>Weight index metadata"]
        VALUE_DATA["value_net.data-*<br/>Value weights binary"] 
        VALUE_INDEX["value_net.index<br/>Weight index metadata"]
        DYNAMICS_DATA["dynamics_model.data-*<br/>Dynamics weights binary"]
        DYNAMICS_INDEX["dynamics_model.index<br/>Weight index metadata"]
        CONFIG_JSON["config.json<br/>Hyperparameter settings"]
        CHECKPOINT["checkpoint<br/>TensorFlow checkpoint metadata"]
    end
    
    POLICY_INDEX --> POLICY_DATA
    VALUE_INDEX --> VALUE_DATA
    DYNAMICS_INDEX --> DYNAMICS_DATA
```

Sources: [weights/stage-s2/policy_net.index](), [weights/stage-s2/dynamics_model.index]()

## Configuration Management System

Each stage maintains its own `config.json` file containing stage-specific hyperparameters that evolve throughout the curriculum learning process. The configuration structure accommodates the adaptive hyperparameter scheduling used in the training pipeline.

```mermaid
graph TB
    subgraph "Configuration Structure"
        CONFIG_ROOT["config.json"]
        POLICY_LR["policy_lr: {}<br/>Policy learning rate"]
        VALUE_LR["value_lr: {}<br/>Value learning rate"]
        ADV_SCALE["adv_scale: {}<br/>Advantage scaling"]
        ENTROPY["entropy_strength: {}<br/>Entropy coefficient"]
        CLIP["clip_ratio: {}<br/>PPO clip ratio"]
    end
    
    CONFIG_ROOT --> POLICY_LR
    CONFIG_ROOT --> VALUE_LR
    CONFIG_ROOT --> ADV_SCALE
    CONFIG_ROOT --> ENTROPY
    CONFIG_ROOT --> CLIP
    
    subgraph "Curriculum Evolution"
        STAGE1_CONFIG["Stage S1 Config<br/>policy_lr: 3e-4<br/>clip_ratio: 0.2"]
        STAGE5_CONFIG["Stage S5 Config<br/>policy_lr: 1e-5<br/>clip_ratio: 0.1"]
        ARROW["Progressive<br/>Adaptation"]
    end
    
    STAGE1_CONFIG --> ARROW
    ARROW --> STAGE5_CONFIG
```

Sources: [weights/stage-s2/config.json]()

The configuration files use a nested dictionary structure where each hyperparameter can be either a scalar value or a more complex scheduling specification. This flexibility allows for both fixed values and adaptive scheduling throughout training.

## TensorFlow Checkpoint Format

The system uses TensorFlow's checkpoint format for model persistence, which provides robust serialization and efficient loading capabilities. Each neural network component (`CARLANetwork` policy, value, and dynamics heads) is saved as a separate checkpoint file.

### Checkpoint Index Structure

The `.index` files contain metadata about the saved variables and their locations within the corresponding `.data` files. For example, the policy network checkpoint includes:

- **Layer weights and biases**: All trainable parameters for the policy network
- **Batch normalization parameters**: Moving means, variances, beta, and gamma values  
- **Network state**: Any stateful components like GRU cell states
- **Optimizer state**: Adam optimizer moment estimates (when applicable)

The dynamics model checkpoint follows a similar pattern but includes additional components for the auxiliary prediction heads used in the multi-modal observation processing pipeline.

Sources: [weights/stage-s2/policy_net.index](), [weights/stage-s2/dynamics_model.index]()

## Integration with Training Pipeline

The model persistence system integrates seamlessly with the curriculum learning pipeline managed by the core training orchestrator. Models are automatically saved at stage transitions and can be loaded for continued training or evaluation.

```mermaid
sequenceDiagram
    participant Train as "Training Pipeline"
    participant Agent as "CARLAgent"
    participant Saver as "Model Saver"
    participant Storage as "weights/stage-sX/"
    
    Train->>Agent: "Complete Stage N"
    Agent->>Saver: "save_model(stage=N)"
    Saver->>Storage: "Save policy_net.*"
    Saver->>Storage: "Save value_net.*" 
    Saver->>Storage: "Save dynamics_model.*"
    Saver->>Storage: "Save config.json"
    
    Train->>Agent: "Initialize Stage N+1"
    Agent->>Saver: "load_model(stage=N)"
    Saver->>Storage: "Load previous weights"
    Storage-->>Agent: "Restored model state"
```

This architecture enables the progressive skill development approach where each stage builds upon the learned representations from previous stages, while maintaining the ability to restart from any checkpoint if needed.

Sources: [weights/stage-s2/policy_net.index](), [weights/stage-s2/dynamics_model.index](), [weights/stage-s2/config.json]()

---

