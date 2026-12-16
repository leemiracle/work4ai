<!-- source: DeepWiki mcp.deepwiki.com · repo keon/deep-q-learning · page 5 Model Persistence and Checkpoints · fetched 2026-12-07 -->

# Model Persistence and Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddqn.py](ddqn.py)
- [save/cartpole-ddqn.h5](save/cartpole-ddqn.h5)
- [save/cartpole-dqn.h5](save/cartpole-dqn.h5)

</details>



This document covers the model persistence and checkpoint system in the deep-q-learning framework. It explains how trained neural network models are saved to disk and restored for continued training or inference, focusing on the storage formats, save/load mechanisms, and file management patterns used by the DQN agents.

For information about the core DQN and DDQN implementations, see [Core Algorithm Implementations](#2). For details about the neural network architecture, see [System Architecture](#3).

## Persistence Architecture Overview

The model persistence system provides a simple interface for saving and loading trained neural network weights through the `DQNAgent` class. The system uses Keras/TensorFlow's HDF5 format for storing model checkpoints.

```mermaid
graph TB
    subgraph "Runtime Environment"
        AGENT["DQNAgent"]
        MODEL["self.model (Sequential)"]
        TARGET["self.target_model (Sequential)"]
    end
    
    subgraph "Persistence Layer"
        SAVE_DIR["save/ directory"]
        DQN_FILE["cartpole-dqn.h5"]
        DDQN_FILE["cartpole-ddqn.h5"]
    end
    
    subgraph "Agent Methods"
        SAVE_METHOD["save(name)"]
        LOAD_METHOD["load(name)"]
    end
    
    AGENT --> MODEL
    AGENT --> TARGET
    AGENT --> SAVE_METHOD
    AGENT --> LOAD_METHOD
    
    SAVE_METHOD -->|"model.save_weights()"| DQN_FILE
    SAVE_METHOD -->|"model.save_weights()"| DDQN_FILE
    LOAD_METHOD -->|"model.load_weights()"| DQN_FILE
    LOAD_METHOD -->|"model.load_weights()"| DDQN_FILE
    
    DQN_FILE --> SAVE_DIR
    DDQN_FILE --> SAVE_DIR
```

**Sources:** [ddqn.py:82-86](), [save/cartpole-ddqn.h5](), [save/cartpole-dqn.h5]()

## DQNAgent Save/Load Interface

The `DQNAgent` class provides two methods for model persistence that wrap Keras model weight management:

### Save Method
```python
def save(self, name):
    self.model.save_weights(name)
```

### Load Method  
```python
def load(self, name):
    self.model.load_weights(name)
```

```mermaid
sequenceDiagram
    participant User
    participant DQNAgent
    participant KerasModel
    participant FileSystem
    
    Note over User,FileSystem: Save Operation
    User->>DQNAgent: save("./save/cartpole-ddqn.h5")
    DQNAgent->>KerasModel: model.save_weights(name)
    KerasModel->>FileSystem: Write HDF5 file
    FileSystem-->>KerasModel: Success
    KerasModel-->>DQNAgent: Return
    DQNAgent-->>User: Return
    
    Note over User,FileSystem: Load Operation  
    User->>DQNAgent: load("./save/cartpole-ddqn.h5")
    DQNAgent->>KerasModel: model.load_weights(name)
    KerasModel->>FileSystem: Read HDF5 file
    FileSystem-->>KerasModel: Weight data
    KerasModel-->>DQNAgent: Weights loaded
    DQNAgent-->>User: Return
```

**Sources:** [ddqn.py:82-86]()

## Checkpoint File Structure

The saved model files use HDF5 format with the following structure:

| Component | Description | Example Values |
|-----------|-------------|----------------|
| **Backend** | Deep learning framework | `tensorflow` |
| **Keras Version** | Version of Keras used | `2.0.6` |
| **Layer Names** | Neural network layer identifiers | `dense_1`, `dense_2`, `dense_3` |
| **Weight Names** | Parameter tensor identifiers | `dense_1/kernel:0`, `dense_1/bias:0` |
| **Weight Data** | Actual parameter values | Float32 arrays |

### Layer Architecture in Checkpoints

```mermaid
graph LR
    subgraph "Saved Model Structure"
        LAYER1["dense_1"]
        LAYER2["dense_2"] 
        LAYER3["dense_3"]
        
        subgraph "dense_1 weights"
            K1["kernel:0 (4x24)"]
            B1["bias:0 (24,)"]
        end
        
        subgraph "dense_2 weights"
            K2["kernel:0 (24x24)"]
            B2["bias:0 (24,)"]
        end
        
        subgraph "dense_3 weights"
            K3["kernel:0 (24x2)"]
            B3["bias:0 (2,)"]
        end
    end
    
    LAYER1 --> K1
    LAYER1 --> B1
    LAYER2 --> K2
    LAYER2 --> B2
    LAYER3 --> K3
    LAYER3 --> B3
```

**Sources:** [save/cartpole-ddqn.h5](), [save/cartpole-dqn.h5]()

## Usage Patterns in Training Loop

The framework demonstrates checkpoint usage patterns in the main training loop:

### Commented Load Pattern
```python
# agent.load("./save/cartpole-ddqn.h5")
```

### Commented Periodic Save Pattern  
```python
# if e % 10 == 0:
#     agent.save("./save/cartpole-ddqn.h5")
```

```mermaid
graph TB
    START["Training Start"]
    LOAD_CHECK{"Load existing\ncheckpoint?"}
    LOAD["agent.load(checkpoint_path)"]
    TRAIN_LOOP["Training Episode Loop"]
    EPISODE_CHECK{"Episode % 10 == 0?"}
    SAVE["agent.save(checkpoint_path)"]
    CONTINUE["Continue Training"]
    END["Training Complete"]
    
    START --> LOAD_CHECK
    LOAD_CHECK -->|"Yes"| LOAD
    LOAD_CHECK -->|"No"| TRAIN_LOOP
    LOAD --> TRAIN_LOOP
    TRAIN_LOOP --> EPISODE_CHECK
    EPISODE_CHECK -->|"Yes"| SAVE
    EPISODE_CHECK -->|"No"| CONTINUE
    SAVE --> CONTINUE
    CONTINUE --> TRAIN_LOOP
    TRAIN_LOOP --> END
```

**Sources:** [ddqn.py:94](), [ddqn.py:121-122]()

## File Management

### Existing Checkpoint Files

The repository includes pre-trained model checkpoints:

| File | Algorithm | Size | Purpose |
|------|-----------|------|---------|
| `save/cartpole-ddqn.h5` | Double DQN | ~1.11KB | Pre-trained DDQN weights |
| `save/cartpole-dqn.h5` | Basic DQN | ~1.11KB | Pre-trained DQN weights |

### Save Directory Structure
```
save/
├── cartpole-dqn.h5      # Basic DQN checkpoint
└── cartpole-ddqn.h5     # Double DQN checkpoint
```

## Model State Persistence Scope

### What is Saved
- Neural network weights (`model.get_weights()`)
- Network architecture metadata
- Layer configuration
- Parameter tensors (kernels and biases)

### What is NOT Saved
- Experience replay buffer (`self.memory`)
- Exploration parameters (`self.epsilon`)
- Training hyperparameters (`self.gamma`, `self.learning_rate`)
- Target network weights (`self.target_model`)
- Training state (episode count, optimizer state)

```mermaid
graph LR
    subgraph "DQNAgent State"
        subgraph "Persisted"
            MODEL_WEIGHTS["model weights"]
            ARCH["network architecture"]
        end
        
        subgraph "Not Persisted"
            MEMORY["experience buffer"]
            EPSILON["exploration rate"]
            PARAMS["hyperparameters"]
            TARGET_WEIGHTS["target_model weights"]
            TRAINING_STATE["training state"]
        end
    end
    
    subgraph "Checkpoint File"
        HDF5["*.h5 file"]
    end
    
    MODEL_WEIGHTS --> HDF5
    ARCH --> HDF5
```

**Sources:** [ddqn.py:19-27](), [ddqn.py:82-86]()

---

