<!-- source: DeepWiki mcp.deepwiki.com · repo denisyarats/pytorch_sac · page 4 Utilities · fetched 2026-12-07 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)
- [video.py](video.py)

</details>



This page documents the utility functions and helper components that support the PyTorch SAC implementation. These utilities provide essential infrastructure for environment setup, model management, neural network construction, video recording, and other common operations used throughout the codebase.

For information about the replay buffer implementation, see [Replay Buffer](#4.1). For details on the logging system, see [Logging System](#4.2). For more specific information about video recording, see [Video Recording](#4.3).

## Overview of Utility Components

The utilities in this codebase can be categorized into several functional groups:

```mermaid
graph TD
    subgraph "PyTorch SAC Utilities"
        ENV["Environment Utilities"]
        NNU["Neural Network Utilities"]
        GU["General Utilities"]
        VR["Video Recording"]
    end
    
    ENV --> |"makes"| DMC["DeepMind Control Environment"]
    NNU --> |"provides"| MLP["MLP Architecture"]
    NNU --> |"enables"| MODES["Model Mode Management"]
    NNU --> |"supports"| PARAMS["Parameter Updates"]
    GU --> |"manages"| DIRS["Directory Creation"]
    GU --> |"ensures"| REPROD["Reproducibility"]
    GU --> |"converts"| TENSORS["Tensor Conversions"]
    VR --> |"captures"| VIDEOS["Agent Behavior"]
```

Sources: [utils.py](), [video.py]()

## Environment Utilities

The environment utilities handle the creation and configuration of DeepMind Control (DMC) environments.

### Environment Creation

The `make_env` function creates and configures DMC environments for training and evaluation.

```mermaid
flowchart TD
    A["make_env()"] --> B{"Is env 'ball_in_cup_catch'?"}
    B -->|"Yes"| C["Set domain_name = 'ball_in_cup'\nSet task_name = 'catch'"]
    B -->|"No"| D["Parse domain_name and task_name\nfrom env string"]
    C --> E["Create environment with dmc2gym.make()"]
    D --> E
    E --> F["Set environment seed"]
    F --> G["Validate action space bounds"]
    G --> H["Return environment"]
```

Sources: [utils.py:15-32]()

## Neural Network Utilities

The codebase provides several utilities for creating and managing neural networks.

### Multi-Layer Perceptron Implementation

The `MLP` class and `mlp` function facilitate the creation of multi-layer perceptron networks used in the actor and critic components.

```mermaid
flowchart TD
    subgraph "MLP Network Construction"
        A["MLP Class"] --> B["mlp() function"]
        B --> C{"hidden_depth == 0?"}
        C -->|"Yes"| D["Single linear layer"]
        C -->|"No"| E["Create hidden layers"]
        E --> F["Add ReLU activations"]
        F --> G["Add output layer"]
        G --> H{"output_mod provided?"}
        H -->|"Yes"| I["Apply output modification"]
        H -->|"No"| J["Return network as is"]
        I --> K["Return network"]
        J --> K
        D --> K
    end
    
    subgraph "Weight Initialization"
        L["weight_init() function"]
        L --> M{"Is nn.Linear?"}
        M -->|"Yes"| N["Orthogonal weight init"]
        N --> O{"Has bias?"}
        O -->|"Yes"| P["Zero bias initialization"]
    end
    
    A --> |"applies"| L
```

Sources: [utils.py:88-123]()

### Model Mode Management

Two context managers facilitate switching PyTorch models between training and evaluation modes:

```mermaid
graph TD
    subgraph "Model Mode Context Managers"
        EM["eval_mode"] -->|"__enter__"| EME["Set model.train(False)"]
        EM -->|"__exit__"| EMEX["Restore previous state"]
        
        TM["train_mode"] -->|"__enter__"| TME["Set model.train(True)"]
        TM -->|"__exit__"| TMEX["Restore previous state"]
    end
    
    AGENT["SAC Agent"] -->|"uses"| EM
    AGENT -->|"uses"| TM
```

Sources: [utils.py:35-64]()

### Parameter Update Utilities

The `soft_update_params` function implements the soft update mechanism for target networks:

```python
def soft_update_params(net, target_net, tau):
    for param, target_param in zip(net.parameters(), target_net.parameters()):
        target_param.data.copy_(tau * param.data + (1 - tau) * target_param.data)
```

This function is critical for the SAC algorithm, gradually updating target critic networks with a blending factor τ.

Sources: [utils.py:67-70]()

## General Utilities

### Directory Management

The `make_dir` function creates directories for storing outputs such as logs and videos:

```python
def make_dir(*path_parts):
    dir_path = os.path.join(*path_parts)
    try:
        os.mkdir(dir_path)
    except OSError:
        pass
    return dir_path
```

Sources: [utils.py:80-86]()

### Reproducibility

The `set_seed_everywhere` function ensures reproducibility by setting consistent random seeds:

```python
def set_seed_everywhere(seed):
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)
    random.seed(seed)
```

Sources: [utils.py:72-77]()

### Tensor Conversion

The `to_np` function converts PyTorch tensors to NumPy arrays, handling edge cases:

```python
def to_np(t):
    if t is None:
        return None
    elif t.nelement() == 0:
        return np.array([])
    else:
        return t.cpu().detach().numpy()
```

Sources: [utils.py:125-131]()

## Video Recording

The `VideoRecorder` class in `video.py` provides functionality to record the agent's behavior during evaluation.

```mermaid
classDiagram
    class VideoRecorder {
        +save_dir: str
        +height: int
        +width: int
        +camera_id: int
        +fps: int
        +frames: list
        +enabled: bool
        +init(enabled)
        +record(env)
        +save(file_name)
    }
    
    class TrainingLoop {
        +evaluate()
    }
    
    TrainingLoop --> VideoRecorder: uses
    VideoRecorder --> Environment: renders
    VideoRecorder --> "ImageIO": saves video
```

The video recording process follows this flow:

```mermaid
sequenceDiagram
    participant Training as "Training Loop"
    participant VR as "VideoRecorder"
    participant Env as "Environment"
    participant FS as "File System"
    
    Training->>VR: init(enabled=True)
    Note over VR: Reset frames array
    
    loop For each step in evaluation episode
        Training->>Env: step(action)
        Training->>VR: record(env)
        VR->>Env: render(mode='rgb_array')
        Env-->>VR: frame
        VR->>VR: frames.append(frame)
    end
    
    Training->>VR: save(file_name)
    VR->>FS: imageio.mimsave(path, frames, fps)
```

Sources: [video.py:8-33]()

## Integration with Training Pipeline

The following diagram illustrates how the utilities integrate with the main training pipeline:

```mermaid
graph TD
    subgraph "Training Pipeline Integration"
        Train["train.py"]
        SACAgent["agent/sac.py"]
        Environment["DMC Environment"]
        
        Train -->|"calls"| MakeEnv["make_env()"]
        MakeEnv -->|"creates"| Environment
        
        Train -->|"uses"| SetSeed["set_seed_everywhere()"]
        Train -->|"creates"| Dirs["make_dir()"]
        
        SACAgent -->|"contains"| Networks["Actor/Critic Networks"]
        Networks -->|"built with"| MLP["MLP Class"]
        
        SACAgent -->|"updates via"| SoftUpdate["soft_update_params()"]
        
        Train -->|"evaluates with"| Eval["Evaluation Loop"]
        Eval -->|"records using"| Video["VideoRecorder"]
    end
```

Sources: [utils.py](), [video.py]()

## Summary of Utility Functions

| Utility Function/Class | File | Purpose |
|------------------------|------|---------|
| `make_env` | utils.py | Creates and configures DMC environments |
| `eval_mode` | utils.py | Context manager for evaluation mode |
| `train_mode` | utils.py | Context manager for training mode |
| `soft_update_params` | utils.py | Performs soft updates on target networks |
| `set_seed_everywhere` | utils.py | Sets random seeds for reproducibility |
| `make_dir` | utils.py | Creates directories |
| `weight_init` | utils.py | Initializes neural network weights |
| `MLP` | utils.py | Multi-layer perceptron implementation |
| `mlp` | utils.py | Helper function for creating MLP architecture |
| `to_np` | utils.py | Converts tensors to NumPy arrays |
| `VideoRecorder` | video.py | Records agent behavior as videos |

Sources: [utils.py](), [video.py]()

These utilities provide the infrastructure that enables the SAC algorithm's implementation to be modular, maintainable, and easy to use. They handle common tasks like environment setup, neural network construction, and video recording, allowing the core algorithm implementation to focus on SAC-specific logic.

---

