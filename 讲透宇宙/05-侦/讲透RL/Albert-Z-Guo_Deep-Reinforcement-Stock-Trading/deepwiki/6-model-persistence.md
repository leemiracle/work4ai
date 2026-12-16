<!-- source: DeepWiki mcp.deepwiki.com · repo Albert-Z-Guo/Deep-Reinforcement-Stock-Trading · page 6 Model Persistence · fetched 2026-11-13 -->

# Model Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saved_models/DDPG_ep10_actor.h5](saved_models/DDPG_ep10_actor.h5)
- [saved_models/DDPG_ep10_critic.h5](saved_models/DDPG_ep10_critic.h5)
- [saved_models/DDPG_ep5_actor.h5](saved_models/DDPG_ep5_actor.h5)
- [saved_models/DDPG_ep5_critic.h5](saved_models/DDPG_ep5_critic.h5)
- [saved_models/DQN_ep10.h5](saved_models/DQN_ep10.h5)

</details>



This document describes the model persistence system for saving and loading trained reinforcement learning agents in the Deep Reinforcement Learning Stock Trading System. It covers the file formats, naming conventions, storage mechanisms, and loading procedures used to persist neural network models across training sessions and for evaluation purposes.

For information about the training process that generates these models, see [Training System](#4). For details about loading models for evaluation, see [Evaluation System](#5).

## Model File Formats

The system uses HDF5 format (`.h5` files) for model persistence, which is the standard serialization format for Keras/TensorFlow models. Each saved model file contains complete model state including:

- **Model Architecture**: Layer definitions, activation functions, and network topology
- **Trained Weights**: All neural network parameters learned during training
- **Optimizer State**: Adam optimizer parameters and momentum values
- **Metadata**: Keras version, TensorFlow backend version, and model configuration

```mermaid
graph TB
    subgraph "Model File Structure (.h5)"
        MODEL_WEIGHTS["model_weights"]
        OPTIMIZER_WEIGHTS["optimizer_weights"] 
        MODEL_CONFIG["model_config"]
        KERAS_VERSION["keras_version"]
        BACKEND["backend"]
        TRAINING_CONFIG["training_config"]
    end
    
    MODEL_WEIGHTS --> DENSE1["dense_1/kernel:0<br/>dense_1/bias:0"]
    MODEL_WEIGHTS --> DENSE2["dense_2/kernel:0<br/>dense_2/bias:0"]
    MODEL_WEIGHTS --> DENSE3["dense_3/kernel:0<br/>dense_3/bias:0"]
    MODEL_WEIGHTS --> DENSE4["dense_4/kernel:0<br/>dense_4/bias:0"]
    
    OPTIMIZER_WEIGHTS --> ADAM_VARS["Adam/iterations:0<br/>Adam/Variable_*:0"]
    
    MODEL_CONFIG --> ARCHITECTURE["Sequential model<br/>Layer configurations<br/>Activation functions"]
```

**HDF5 Model File Internal Structure**

Sources: [saved_models/DQN_ep10.h5](), [saved_models/DDPG_ep10_actor.h5](), [saved_models/DDPG_ep5_actor.h5]()

## Naming Conventions

The system follows a consistent naming convention for saved model files based on algorithm type and training progress:

| Algorithm | File Pattern | Example |
|-----------|--------------|---------|
| DQN | `DQN_ep{episode}.h5` | `DQN_ep10.h5` |
| DDQN | `DDQN_ep{episode}.h5` | `DDQN_ep15.h5` |
| DDPG Actor | `DDPG_ep{episode}_actor.h5` | `DDPG_ep10_actor.h5` |
| DDPG Critic | `DDPG_ep{episode}_critic.h5` | `DDPG_ep10_critic.h5` |

**Episode Numbers**: The episode number in the filename indicates the training episode when the model was saved, allowing for tracking training progress and selecting models from different stages of training.

**Actor-Critic Separation**: DDPG algorithm requires separate files for actor and critic networks since they have different architectures and roles in the learning process.

Sources: [saved_models/DQN_ep10.h5](), [saved_models/DDPG_ep10_actor.h5](), [saved_models/DDPG_ep5_actor.h5]()

## Model Saving Workflow

The model saving process occurs during training when specific conditions are met:

```mermaid
flowchart TD
    TRAINING_LOOP["Training Episode Loop"]
    EPISODE_COMPLETE["Episode Complete"]
    SAVE_CONDITION{"Save Condition Met?"}
    
    subgraph "Agent-Specific Saving"
        DQN_SAVE["DQN Agent<br/>model.save()"]
        DDPG_SAVE_ACTOR["DDPG Agent<br/>actor.save()"]
        DDPG_SAVE_CRITIC["DDPG Agent<br/>critic.save()"]
        DDQN_SAVE["DDQN Agent<br/>model.save()"]
    end
    
    FILE_CREATION["Create .h5 files in<br/>saved_models/ directory"]
    CONTINUE_TRAINING["Continue Training"]
    
    TRAINING_LOOP --> EPISODE_COMPLETE
    EPISODE_COMPLETE --> SAVE_CONDITION
    SAVE_CONDITION -->|Yes| DQN_SAVE
    SAVE_CONDITION -->|Yes| DDPG_SAVE_ACTOR
    SAVE_CONDITION -->|Yes| DDPG_SAVE_CRITIC
    SAVE_CONDITION -->|Yes| DDQN_SAVE
    
    DQN_SAVE --> FILE_CREATION
    DDPG_SAVE_ACTOR --> FILE_CREATION
    DDPG_SAVE_CRITIC --> FILE_CREATION
    DDQN_SAVE --> FILE_CREATION
    
    FILE_CREATION --> CONTINUE_TRAINING
    SAVE_CONDITION -->|No| CONTINUE_TRAINING
    CONTINUE_TRAINING --> TRAINING_LOOP
```

**Model Saving Process During Training**

The saving mechanism preserves complete model state including both the neural network architecture and all learned parameters, enabling models to be restored exactly as they were when saved.

Sources: [train.py](), [saved_models/]()

## Model Loading Workflow

Model loading occurs during evaluation or when resuming training from a checkpoint:

```mermaid
flowchart TD
    LOAD_REQUEST["Load Model Request"]
    SPECIFY_PATH["Specify Model File Path"]
    FILE_EXISTS{"File Exists?"}
    
    subgraph "Loading Process"
        LOAD_H5["tf.keras.models.load_model()"]
        RESTORE_WEIGHTS["Restore Neural Network Weights"]
        RESTORE_OPTIMIZER["Restore Optimizer State"]
        RESTORE_CONFIG["Restore Model Configuration"]
    end
    
    MODEL_READY["Model Ready for Use"]
    ERROR_HANDLING["Error: File Not Found"]
    
    LOAD_REQUEST --> SPECIFY_PATH
    SPECIFY_PATH --> FILE_EXISTS
    FILE_EXISTS -->|Yes| LOAD_H5
    FILE_EXISTS -->|No| ERROR_HANDLING
    
    LOAD_H5 --> RESTORE_WEIGHTS
    RESTORE_WEIGHTS --> RESTORE_OPTIMIZER
    RESTORE_OPTIMIZER --> RESTORE_CONFIG
    RESTORE_CONFIG --> MODEL_READY
```

**Model Loading Process**

The loading process reconstructs the complete model state from the HDF5 file, including network topology, trained weights, and optimizer state for continued training.

Sources: [evaluate.py](), [saved_models/]()

## Storage Organization

All model files are stored in the `saved_models/` directory with the following organization:

```
saved_models/
├── DQN_ep10.h5
├── DDPG_ep5_actor.h5
├── DDPG_ep10_actor.h5
└── DDPG_ep10_critic.h5 (expected)
```

**Directory Structure**: The flat directory structure allows for easy model discovery and management. Models are organized by algorithm type and episode number through the filename rather than subdirectories.

**File Size Considerations**: Model files range from several MB to hundreds of MB depending on network architecture complexity. DQN models with simpler architectures are typically smaller than DDPG models which require separate actor and critic networks.

Sources: [saved_models/]()

## Model Versioning Strategy

The system implements episode-based versioning where models are saved at specific training milestones:

```mermaid
graph LR
    subgraph "Training Timeline"
        EP5["Episode 5<br/>Early Training"]
        EP10["Episode 10<br/>Mid Training"]  
        EP15["Episode 15<br/>Advanced Training"]
    end
    
    subgraph "Saved Models"
        MODEL5["DDPG_ep5_actor.h5<br/>Initial learned patterns"]
        MODEL10["DDPG_ep10_actor.h5<br/>Refined strategies"]
        MODEL15["DDPG_ep15_actor.h5<br/>Mature trading policy"]
    end
    
    EP5 --> MODEL5
    EP10 --> MODEL10
    EP15 --> MODEL15
```

**Episode-Based Versioning for Model Checkpoints**

This versioning approach allows for:
- **Performance Comparison**: Evaluating how model performance evolves across training episodes
- **Rollback Capability**: Reverting to earlier model versions if training diverges
- **Training Analysis**: Understanding learning progression by comparing models from different episodes

**Model Selection**: Users can select specific model versions for evaluation based on training episode, allowing for analysis of learning progression and optimal stopping points.

Sources: [saved_models/DQN_ep10.h5](), [saved_models/DDPG_ep5_actor.h5](), [saved_models/DDPG_ep10_actor.h5]()

## Technical Implementation Details

### HDF5 Format Specifics

The saved models use TensorFlow/Keras HDF5 serialization which includes:

- **Weight Storage**: Hierarchical storage of layer weights using dataset groups
- **Configuration JSON**: Model architecture stored as JSON strings within HDF5 attributes
- **Version Compatibility**: Models saved with TensorFlow 2.2.4 format for cross-platform compatibility

### Memory Management

Model persistence operations are designed to minimize memory overhead:
- **Incremental Saving**: Only model state is saved, not training data or intermediate activations
- **Compression**: HDF5 provides built-in compression for efficient storage
- **Memory Release**: Models are properly cleaned up after saving to prevent memory leaks

Sources: [saved_models/DQN_ep10.h5](), [saved_models/DDPG_ep10_actor.h5]()

---

