# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)

</details>



Godot RL Agents is an open-source framework that enables the use of deep reinforcement learning (RL) algorithms with the Godot game engine. This document provides a high-level overview of the project's architecture, components, and capabilities. For detailed installation instructions, see [Installation](#1.1), and for repository structure details, see [Repository Structure](#1.2).

## Purpose and Key Features

Godot RL Agents serves as a bridge between games created in the Godot Engine and machine learning algorithms implemented in Python. The framework enables game developers, AI researchers, and hobbyists to:

1. Train complex behaviors for non-player characters (NPCs) using reinforcement learning
2. Test and benchmark RL algorithms in customizable game environments
3. Deploy trained models back into Godot games

The key features of the framework include:

- Connectivity between Godot Engine and Python-based ML frameworks
- Support for multiple RL frameworks:
  - Stable Baselines3
  - Sample Factory
  - Ray RLlib
  - CleanRL
- Memory-based agents with LSTM or attention-based architectures
- Support for both 2D and 3D games
- AI sensors for enhanced environmental observation
- ONNX model export for deployment in standalone games

Sources: [README.md:5-13](), [setup.cfg:12-22]()

## System Architecture Overview

Godot RL Agents implements a client-server architecture with two primary sides: the **Godot game engine** (client) and **Python training environment** (server). The `Sync` node in Godot and `GodotEnv` class in Python form the critical communication bridge over TCP sockets (default port: 11008).

### Overall Architecture

```mermaid
graph TB
    subgraph GodotEngine["Godot Game Engine"]
        GodotEditor["Godot Editor<br/>In-Editor Training"]
        GodotBinary["Exported Executable<br/>Production Training"]
        
        subgraph GodotComponents["Godot Components"]
            AIController["AIController Node<br/>Agent Logic"]
            SyncNode["Sync Node<br/>Communication Hub"]
            Sensors["Sensors<br/>RayCast/Grid/Camera"]
        end
        
        AIController --> SyncNode
        Sensors --> AIController
    end
    
    subgraph PythonEnv["Python Training Environment"]
        subgraph CoreLayer["Core Layer"]
            GodotEnv["GodotEnv<br/>TCP Socket: Port 11008+<br/>JSON Protocol"]
            ActionProcessor["ActionSpaceProcessor<br/>Space Conversion"]
            
            GodotEnv --> ActionProcessor
        end
        
        subgraph Wrappers["Framework Wrappers"]
            SB3Wrapper["StableBaselinesGodotEnv<br/>VecEnv Interface"]
            RayWrapper["RayVectorGodotEnv<br/>VectorEnv Interface"]
            SFWrapper["SampleFactoryEnvWrapper<br/>Gymnasium Interface"]
            CleanRLWrapper["CleanRLGodotEnv<br/>Parallel Environments"]
        end
        
        subgraph RLFrameworks["RL Frameworks"]
            SB3["Stable Baselines 3<br/>PPO/DQN/SAC/A2C"]
            RLLib["Ray RLLib<br/>Distributed RL"]
            SF["Sample Factory<br/>High-throughput"]
            CleanRL["CleanRL<br/>Single-file PPO"]
        end
        
        SB3Wrapper --> GodotEnv
        RayWrapper --> GodotEnv
        SFWrapper --> GodotEnv
        CleanRLWrapper --> GodotEnv
        
        SB3 --> SB3Wrapper
        RLLib --> RayWrapper
        SF --> SFWrapper
        CleanRL --> CleanRLWrapper
    end
    
    subgraph Outputs["Outputs & Artifacts"]
        TBLogs["TensorBoard Logs<br/>Training Metrics"]
        Checkpoints["Model Checkpoints<br/>.zip format"]
        ONNX["ONNX Models<br/>Godot Deployment"]
    end
    
    GodotEditor -.->|"In-Editor Training"| SyncNode
    GodotBinary ==>|"TCP Socket"| SyncNode
    
    SyncNode <-->|"JSON Messages<br/>obs/actions/rewards"| GodotEnv
    
    SB3 --> TBLogs
    RLLib --> TBLogs
    SF --> TBLogs
    CleanRL --> TBLogs
    
    SB3 --> Checkpoints
    RLLib --> Checkpoints
    
    SB3 --> ONNX
    CleanRL --> ONNX
    
    ONNX -.->|"Local Inference"| SyncNode
```

**Key architectural characteristics:**

- **Layered design**: The core `GodotEnv` class [godot_rl/core/godot_env.py:18-501]() handles TCP communication protocol, while framework-specific wrappers adapt this interface to each RL library's requirements
- **Two-level parallelization**: Multiple Godot processes (each on a different port) × multiple agents per process
- **Dual training modes**: In-editor training (development) and exported executable training (production)
- **Three artifact types**: TensorBoard logs for monitoring, checkpoint files for resuming training, and ONNX models for production deployment

Sources: [godot_rl/core/godot_env.py:18-94](), [godot_rl/wrappers/stable_baselines_wrapper.py:13-42](), [godot_rl/wrappers/ray_wrapper.py:15-74](), [godot_rl/wrappers/sample_factory_wrapper.py:15-98](), [README.md:5-13]()

## Core Components

The framework consists of several key layers that work together to enable RL training in Godot environments.

### GodotEnv: Core Communication Layer

The `GodotEnv` class [godot_rl/core/godot_env.py:18-501]() is the central interface between Godot and Python, handling:

**Communication & Protocol:**
- TCP server on port 11008+ (configurable) [godot_rl/core/godot_env.py:21-71]()
- JSON-based message protocol for actions, observations, rewards
- Handshake for version verification [godot_rl/core/godot_env.py:353-361]()
- Environment info exchange for action/observation space definitions [godot_rl/core/godot_env.py:362-432]()

**Key Methods:**
- `step(action, order_ij)` - Execute action, return (obs, reward, term, trunc, info) [godot_rl/core/godot_env.py:175-224]()
- `reset(seed)` - Reset environment, return initial observations [godot_rl/core/godot_env.py:243-258]()
- `close()` - Clean shutdown of connection [godot_rl/core/godot_env.py:270-281]()

**Space Management:**
- `observation_spaces` - List of observation spaces (one per agent) [godot_rl/core/godot_env.py:75-81]()
- `action_spaces` - List of action spaces (one per agent) [godot_rl/core/godot_env.py:75-86]()
- `tuple_action_spaces` - Converted to Tuple spaces for Sample Factory [godot_rl/core/godot_env.py:84-86]()
- `action_space_processor` - Handles space conversion [godot_rl/core/godot_env.py:89]()

**Multi-agent Support:**
- `num_envs` - Number of AIController instances per Godot process [godot_rl/core/godot_env.py:71]()
- `agent_policy_names` - Policy names for multi-policy training [godot_rl/core/godot_env.py:93]()

### Class Hierarchy

```mermaid
classDiagram
    class GodotEnv {
        +MAJOR_VERSION: str = "0"
        +MINOR_VERSION: str = "7"
        +DEFAULT_PORT: int = 11008
        +DEFAULT_TIMEOUT: int = 60
        +observation_space: Space
        +action_space: Space
        +observation_spaces: List[Space]
        +action_spaces: List[Dict]
        +tuple_action_spaces: List[Tuple]
        +num_envs: int
        +action_space_processor: ActionSpaceProcessor
        +agent_policy_names: List[str]
        +__init__(env_path, port, show_window, seed, framerate, action_repeat, speedup, convert_action_space)
        +step(action, order_ij): Tuple
        +step_send(action, order_ij)
        +step_recv(): Tuple
        +reset(seed): Tuple
        +close()
        +from_numpy(action, order_ij): List
        -_start_server(): socket
        -_handshake()
        -_get_env_info()
        -_process_obs(response_obs): dict
        -_decode_2d_obs_from_string(hex_string, shape): ndarray
    }
    
    class ActionSpaceProcessor {
        -_original_action_space: Tuple
        -_convert: bool
        -_all_actions_discrete: bool
        -_only_one_action_space: bool
        +converted_action_space: Space
        +action_space: Space
        +__init__(action_space, convert)
        +to_original_dist(action): List
    }
    
    class StableBaselinesGodotEnv {
        +envs: List[GodotEnv]
        +n_parallel: int
        +observation_space: Space
        +action_space: Space
        +num_envs: int
        +__init__(env_path, n_parallel, seed, **kwargs)
        +step(action): Tuple
        +reset(): Dict
        +close()
        +step_async(actions)
        +step_wait(): Tuple
    }
    
    class RayVectorGodotEnv {
        -_env: GodotEnv
        +observation_space: Space
        +action_space: Space
        +num_envs: int
        +__init__(port, seed, config)
        +vector_reset(seeds, options): List
        +vector_step(actions): Tuple
        +reset_at(index, seed, options): obs
        +get_unwrapped(): List
    }
    
    class SampleFactoryEnvWrapperBatched {
        +num_agents: int
        +unwrapped: GodotEnv
        +reset(seed, options): Tuple
        +step(action): Tuple
        +to_numpy(lod): List
    }
    
    class SampleFactoryEnvWrapperNonBatched {
        +num_agents: int
        +unwrapped: GodotEnv
        +reset(seed, options): Tuple
        +step(action): Tuple
        +to_numpy(lod): List
    }
    
    GodotEnv --* ActionSpaceProcessor: uses
    GodotEnv <|-- SampleFactoryEnvWrapperBatched: inherits
    GodotEnv <|-- SampleFactoryEnvWrapperNonBatched: inherits
    GodotEnv --o StableBaselinesGodotEnv: contains 1+
    GodotEnv --o RayVectorGodotEnv: contains
    VecEnv <|-- StableBaselinesGodotEnv: implements
    VectorEnv <|-- RayVectorGodotEnv: implements
    Env <|-- SampleFactoryEnvWrapperBatched: implements
    Env <|-- SampleFactoryEnvWrapperNonBatched: implements
```

Sources: [godot_rl/core/godot_env.py:18-501](), [godot_rl/core/utils.py:31-133]()

### Framework Wrappers

Each wrapper adapts `GodotEnv` to match a specific RL framework's API requirements:

| Wrapper Class | Base Interface | Key Characteristics | File Reference |
|--------------|----------------|---------------------|----------------|
| `StableBaselinesGodotEnv` | `VecEnv` | Manages multiple `GodotEnv` instances (n_parallel), handles parallel environment stepping, converts action space if needed | [godot_rl/wrappers/stable_baselines_wrapper.py:13-153]() |
| `RayVectorGodotEnv` | `VectorEnv` | Single `GodotEnv` wrapper, PettingZoo multi-agent support, RLlib-specific reset/step API | [godot_rl/wrappers/ray_wrapper.py:15-64]() |
| `SampleFactoryEnvWrapperBatched` | `Env` (Gymnasium) | Batched sampling mode, converts list-of-dicts to dict-of-lists, order_ij=False | [godot_rl/wrappers/sample_factory_wrapper.py:15-44]() |
| `SampleFactoryEnvWrapperNonBatched` | `Env` (Gymnasium) | Non-batched mode, preserves list-of-dicts format, order_ij=True | [godot_rl/wrappers/sample_factory_wrapper.py:46-73]() |

**Important Notes:**
- Stable Baselines 3 and Ray RLlib **cannot coexist** in the same virtual environment due to conflicting `gymnasium` dependencies
- `StableBaselinesGodotEnv` creates multiple `GodotEnv` instances on sequential ports (11008, 11009, 11010...) for parallel training [godot_rl/wrappers/stable_baselines_wrapper.py:25-38]()
- Sample Factory supports both batched and non-batched sampling modes depending on the `batched_sampling` configuration flag

Sources: [godot_rl/wrappers/stable_baselines_wrapper.py:13-153](), [godot_rl/wrappers/ray_wrapper.py:15-74](), [godot_rl/wrappers/sample_factory_wrapper.py:15-98]()

### ActionSpaceProcessor: Space Conversion

The `ActionSpaceProcessor` class [godot_rl/core/utils.py:31-133]() enables RL algorithms to work with Godot's complex action spaces:

**Conversion Capabilities:**
- Flattens `Tuple(Box, Box, ...)` into single `Box` [godot_rl/core/utils.py:48-82]()
- Converts multiple `Discrete` spaces to `MultiDiscrete` [godot_rl/core/utils.py:54-80]()
- Handles mixed continuous/discrete actions (limited to binary discrete) [godot_rl/core/utils.py:63-72]()

**Key Methods:**
- `to_original_dist(action)` - Converts from RL algorithm's flat action space back to Godot's structured format [godot_rl/core/utils.py:91-133]()
- `action_space` property - Returns converted or original action space based on `convert_action_space` flag [godot_rl/core/utils.py:84-89]()

This component is critical for enabling algorithms like PPO (which expect a single continuous action space) to control agents with complex, multi-headed action requirements.

Sources: [godot_rl/core/utils.py:31-133]()

## Training Workflow & Lifecycle

The complete training lifecycle from installation through deployment follows this state machine:

```mermaid
stateDiagram-v2
    [*] --> Installation
    
    Installation --> ConfigSelection: pip install godot-rl
    
    state ConfigSelection {
        [*] --> FrameworkChoice
        FrameworkChoice --> SB3Setup: Stable Baselines 3
        FrameworkChoice --> RLLibSetup: Ray RLLib
        FrameworkChoice --> SFSetup: Sample Factory
        FrameworkChoice --> CleanRLSetup: CleanRL
        
        note right of FrameworkChoice
            WARNING: SB3 and RLLib cannot
            coexist in same virtualenv
            due to gymnasium conflicts
        end note
    }
    
    ConfigSelection --> EnvironmentSetup
    
    state EnvironmentSetup {
        [*] --> EnvChoice
        EnvChoice --> InEditor: Godot Editor Mode
        EnvChoice --> Exported: Export Executable
        
        InEditor --> AddAIController: Add AIController node
        Exported --> AddAIController
        
        AddAIController --> ImplementMethods: Implement:<br/>get_obs()<br/>get_reward()<br/>get_action_space()<br/>set_action()
        ImplementMethods --> AddSync: Add Sync node<br/>Configure port
    }
    
    EnvironmentSetup --> Training
    
    state Training {
        [*] --> LaunchScript: python examples/sb3_example.py
        LaunchScript --> TCPHandshake: Establish Connection<br/>Port: 11008+
        TCPHandshake --> GetEnvInfo: Exchange Spaces
        GetEnvInfo --> TrainingLoop
        
        state TrainingLoop {
            [*] --> Reset
            Reset --> CollectRollout: Sample Actions
            CollectRollout --> Step: step_send()
            Step --> Execute: Godot Physics Process
            Execute --> Aggregate: step_recv()
            Aggregate --> UpdatePolicy: Optimize
            UpdatePolicy --> Checkpoint: Periodic Save
            Checkpoint --> Reset: Continue
            UpdatePolicy --> [*]: Max Steps Reached
        }
    }
    
    Training --> PostProcessing
    
    state PostProcessing {
        [*] --> SaveModel: model.save()
        SaveModel --> ExportONNX: Optional<br/>export_model_as_onnx()
        ExportONNX --> LoadIntoGodot: Mono Godot<br/>For Inference
    }
    
    PostProcessing --> [*]
```

### Workflow Phases

**1. Installation & Framework Selection** [setup.cfg:11-54]()
- Install base package: `pip install godot-rl`
- Choose framework and install extras:
  - SB3: Already included in base install
  - RLLib: `pip install godot-rl[rllib]` (conflicts with SB3's gymnasium version)
  - Sample Factory: `pip install godot-rl[sf]`
  - CleanRL: `pip install godot-rl[cleanrl]` (includes wandb)

**2. Environment Setup**
- Download example environments: `gdrl.env_from_hub -r edbeeching/godot_rl_JumperHard` [README.md:33-43]()
- Or create custom environment (see page #4)
- Two training modes:
  - In-editor: Press Play in Godot Editor, no executable needed
  - Exported: Export game executable for production training

**3. Training Loop** [examples/stable_baselines3_example.py:189-228]()
- Launch training script with framework-specific parameters
- TCP connection established on port 11008+ (incremented for parallel envs)
- Handshake and environment info exchange
- Training loop: reset → rollout → update → checkpoint
- Monitor with TensorBoard: logs stored in experiment directory

**4. Post-Processing**
- Save model: `.zip` format for SB3 [examples/stable_baselines3_example.py:122-125]()
- Export ONNX: `export_model_as_onnx()` [examples/stable_baselines3_example.py:112-118]()
- Verify ONNX export with `verify_onnx_export` utility
- Deploy in Godot using mono/.NET version

Sources: [README.md:19-90](), [examples/stable_baselines3_example.py:1-229](), [setup.cfg:11-54]()

## Supported RL Frameworks

Godot RL Agents supports integration with four major reinforcement learning frameworks, each with distinct characteristics:

| Framework | Wrapper Class | Algorithms | Key Features | Platform Support | Dependency Conflicts |
|-----------|---------------|------------|--------------|------------------|---------------------|
| Stable Baselines3 | `StableBaselinesGodotEnv` | PPO, DQN, SAC, A2C, TD3 | VecEnv parallelization, ONNX export, TensorBoard integration, checkpoint management | Windows, Mac, Linux | **Conflicts with RLLib** (gymnasium version) |
| Ray RLlib | `RayVectorGodotEnv` | PPO, DQN, APPO | Multi-agent/multi-policy, distributed training, PettingZoo support, YAML config | Windows, Mac, Linux | **Conflicts with SB3** (gymnasium version) |
| Sample Factory | `SampleFactoryEnvWrapperBatched`<br/>`SampleFactoryEnvWrapperNonBatched` | PPO | High-throughput (80+ workers), async training, population-based training (PBT), batched sampling | Mac, Linux | None |
| CleanRL | `CleanRLGodotEnv` | PPO, PQN | Single-file implementations, educational focus, WandB integration, minimal abstractions | Windows, Mac, Linux | None |

### Framework Selection Guide

**Stable Baselines3** - Best for:
- Beginners and general use cases
- Quick experimentation with multiple algorithms
- Windows users
- Projects requiring ONNX export
- Example: [examples/stable_baselines3_example.py]()

**Ray RLlib** - Best for:
- Multi-agent/multi-policy scenarios
- Distributed training across multiple machines
- Complex coordination tasks
- Example: [examples/rllib_example.py]()

**Sample Factory** - Best for:
- Maximum training throughput
- Linux environments with many CPU cores
- Hyperparameter search with population-based training
- Large-scale experiments
- Example: [examples/sample_factory_example.py]()

**CleanRL** - Best for:
- Learning and understanding RL implementations
- Customizing algorithm internals
- Research prototyping
- Minimal dependency requirements
- Examples: [examples/clean_rl_example.py](), [examples/clean_rl_pqn_example.py]()

**Important:** Create separate virtual environments for Stable Baselines 3 and Ray RLlib due to incompatible `gymnasium` version requirements [examples/stable_baselines3_example.py:17-18]().

Sources: [README.md:97-102](), [godot_rl/main.py:23-116](), [setup.cfg:11-54]()

## Communication Protocol

The communication between Godot and Python occurs over TCP/IP sockets using a JSON-based protocol. Python acts as the server (binds and listens), while Godot connects as the client.

### Protocol Flow

```mermaid
sequenceDiagram
    participant Python as "GodotEnv (Python Server)"
    participant Socket as "TCP Socket (Port 11008+)"
    participant Godot as "Sync Node (Godot Client)"
    
    Note over Python,Godot: 1. Connection Establishment
    Python->>Socket: bind() and listen()
    Godot->>Socket: connect()
    Socket-->>Python: Connection established
    
    Note over Python,Godot: 2. Handshake
    Python->>Socket: {"type": "handshake", "major_version": "0", "minor_version": "7"}
    Socket->>Godot: Version info
    
    Note over Python,Godot: 3. Environment Info Exchange
    Python->>Socket: {"type": "env_info"}
    Socket->>Godot: Request env details
    Godot->>Socket: {"type": "env_info", "n_agents": N, "action_space": [...], "observation_space": [...], "agent_policy_names": [...]}
    Socket-->>Python: Environment configuration
    
    Note over Python,Godot: 4. Training Loop
    loop Every Training Step
        Python->>Socket: {"type": "action", "action": [...]}
        Socket->>Godot: Execute actions
        Note over Godot: Physics process<br/>Execute actions<br/>Compute rewards
        Godot->>Socket: {"obs": [...], "reward": [...], "done": [...], "info": [...]}
        Socket-->>Python: Step results
    end
    
    Note over Python,Godot: 5. Reset
    Python->>Socket: {"type": "reset"}
    Socket->>Godot: Reset environment
    Godot->>Socket: {"type": "reset", "obs": [...]}
    Socket-->>Python: Initial observations
    
    Note over Python,Godot: 6. Shutdown
    Python->>Socket: {"type": "close"}
    Socket->>Godot: Close connection
```

### Message Types

The protocol defines the following JSON message types:

| Message Type | Direction | Purpose | Key Fields | Code Reference |
|-------------|-----------|---------|------------|----------------|
| `handshake` | Python → Godot | Version verification | `major_version`, `minor_version` | [godot_rl/core/godot_env.py:353-361]() |
| `env_info` | Python → Godot (request)<br/>Godot → Python (response) | Exchange space definitions | `n_agents`, `action_space`, `observation_space`, `agent_policy_names` | [godot_rl/core/godot_env.py:362-432]() |
| `action` | Python → Godot | Send actions to execute | `action` (list of dicts) | [godot_rl/core/godot_env.py:189-203]() |
| `reset` | Python → Godot (request)<br/>Godot → Python (response) | Reset environment | `obs` | [godot_rl/core/godot_env.py:243-258]() |
| `close` | Python → Godot | Shutdown connection | None | [godot_rl/core/godot_env.py:270-281]() |
| Step response | Godot → Python | Return step results | `obs`, `reward`, `done`, `info` | [godot_rl/core/godot_env.py:205-224]() |

### Data Encoding

**Standard JSON Serialization:**
- Most data (scalars, arrays, dicts) uses standard JSON encoding [godot_rl/core/godot_env.py:440-446]()
- Messages are prefixed with 4-byte length header (little-endian) [godot_rl/core/godot_env.py:494-496]()

**Special Handling for 2D Observations:**
- Image observations (identified by "2d" in key name) are hex-encoded to reduce message size [godot_rl/core/godot_env.py:226-241]()
- Decoded on Python side using `_decode_2d_obs_from_string()` [godot_rl/core/godot_env.py:433-438]()
- Format: Hex string → bytes → NumPy uint8 array → reshaped to observation space shape

**Data Transformation Pipeline:**
- `from_numpy()` - Converts Python action arrays to Godot-compatible dict format [godot_rl/core/godot_env.py:146-173]()
- `_process_obs()` - Decodes 2D observations and processes response [godot_rl/core/godot_env.py:226-241]()
- `lod_to_dol()` - Converts list-of-dicts to dict-of-lists for batch processing [godot_rl/core/utils.py:8-9]()

Sources: [godot_rl/core/godot_env.py:174-501](), [godot_rl/core/godot_env.py:331-361](), [godot_rl/core/utils.py:8-13]()

## Model Export and Deployment

Once training is complete, models can be exported to ONNX format for production deployment in Godot games without Python dependencies.

### ONNX Export Process

**Supported Frameworks:**
- Stable Baselines3: `export_model_as_onnx()` [godot_rl/wrappers/onnx/stable_baselines_export.py]()
- CleanRL: Custom torch.onnx.export() [examples/clean_rl_pqn_example.py:281-312]()
- Ray RLlib: Via examples/rllib_example.py

**Export Steps:**

```mermaid
graph LR
    TrainedModel["Trained Model<br/>.zip or checkpoint"] --> ExportFunction["export_model_as_onnx()<br/>or torch.onnx.export()"]
    ExportFunction --> ONNXFile["ONNX Model<br/>.onnx file"]
    ONNXFile --> Verify["verify_onnx_export<br/>Correctness Check"]
    Verify --> GodotMono["Load in Godot<br/>Mono/.NET Version"]
    GodotMono --> SyncNode["Configure Sync Node<br/>Set onnx_model_path"]
    SyncNode --> Inference["Local Inference<br/>No Python Required"]
```

**Command Line Example (Stable Baselines3):**
```bash
python examples/stable_baselines3_example.py \
  --env_path=path/to/env.x86_64 \
  --timesteps=1000000 \
  --save_model_path=trained_model.zip \
  --onnx_export_path=model.onnx
```

**Godot Integration:**
1. Use **mono/.NET version** of Godot Editor (C# support required) [README.md:88]()
2. Add ONNX model path to Sync node properties [README.md:88-89]()
3. Set control mode to "Onnx Inference"
4. Run game - inference executes locally without Python

**Verification:**
- Use `verify_onnx_export` utility to ensure model correctness
- Compares PyTorch/TensorFlow outputs with ONNX runtime outputs
- Checks for numerical consistency

### Deployment Architecture

```mermaid
graph TB
    subgraph Development["Development Phase (Python)"]
        Training["RL Training<br/>Python + Godot"]
        TrainedModel["Trained Model<br/>.zip checkpoint"]
        ONNXExport["ONNX Export<br/>.onnx file"]
        
        Training --> TrainedModel
        TrainedModel --> ONNXExport
    end
    
    subgraph Production["Production Phase (No Python)"]
        GodotGame["Godot Game<br/>Standalone Executable"]
        ONNXRuntime["ONNX Runtime<br/>C# Integration"]
        SyncNodeInference["Sync Node<br/>Inference Mode"]
        AIBehavior["AI Behavior<br/>Real-time Inference"]
        
        GodotGame --> SyncNodeInference
        SyncNodeInference --> ONNXRuntime
        ONNXRuntime --> AIBehavior
    end
    
    ONNXExport -.->|Deploy| ONNXRuntime
```

**Key Benefits:**
- No Python runtime dependency in production
- Fast inference using optimized ONNX runtime
- Portable across platforms
- Smaller distribution size

Sources: [README.md:83-89](), [examples/stable_baselines3_example.py:66-71,112-118](), [examples/clean_rl_pqn_example.py:26-28,281-312]()

## Next Steps

After this overview, you might want to:

1. Follow the [Installation](#1.1) guide to set up the framework
2. Explore the [Repository Structure](#1.2) to understand the codebase organization
3. Learn about the [GodotEnv Class](#2.1) for detailed API information
4. Check [Framework Integrations](#3) to select the best RL framework for your needs

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.gitignore](.gitignore)
- [MAINFEST.in](MAINFEST.in)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/clean_rl_example.py](examples/clean_rl_example.py)
- [examples/sample_factory_example.py](examples/sample_factory_example.py)
- [examples/stable_baselines3_hp_tuning.py](examples/stable_baselines3_hp_tuning.py)
- [godot_rl/download_utils/download_examples.py](godot_rl/download_utils/download_examples.py)
- [godot_rl/download_utils/download_godot_editor.py](godot_rl/download_utils/download_godot_editor.py)
- [godot_rl/wrappers/clean_rl_wrapper.py](godot_rl/wrappers/clean_rl_wrapper.py)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)

</details>



This document provides comprehensive instructions for installing the Godot RL Agents package, configuring virtual environments, managing framework-specific dependencies, and downloading example environments. The installation process differs based on whether you are training with Stable Baselines 3, Ray RLLib, Sample Factory, or CleanRL, as these frameworks have conflicting dependencies that require separate environments.

For information about creating custom environments after installation, see [Custom Environment Setup](#4.1). For framework-specific training configuration, see [Training with RL Frameworks](#5).

---

## Installation Workflow

The following diagram illustrates the complete installation process, from package installation through environment setup:

```mermaid
flowchart TB
    Start["Start Installation"]
    
    Start --> VenvDecision{"Need Virtual<br/>Environment?"}
    
    VenvDecision -->|"Yes (Recommended)"| CreateVenv["Create Virtual Environment<br/>python -m venv venv<br/>or conda create"]
    VenvDecision -->|"No"| BaseInstall
    
    CreateVenv --> ActivateVenv["Activate Environment<br/>source venv/bin/activate<br/>or conda activate"]
    ActivateVenv --> BaseInstall
    
    BaseInstall["Base Installation<br/>pip install godot-rl"]
    
    BaseInstall --> FrameworkChoice{"Choose RL<br/>Framework"}
    
    FrameworkChoice -->|"Stable Baselines 3"| SB3Install["Default - Already Installed<br/>Dependencies: gymnasium<=1.0.0<br/>stable-baselines3>=2.0.0,<=2.4.0"]
    
    FrameworkChoice -->|"Sample Factory"| SFInstall["pip install godot-rl[sf]<br/>Installs: sample-factory"]
    
    FrameworkChoice -->|"Ray RLLib"| RLLibInstall["pip install godot-rl[rllib]<br/>Installs: ray[rllib]"]
    
    FrameworkChoice -->|"CleanRL"| CleanRLInstall["pip install godot-rl[cleanrl]<br/>Installs: wandb"]
    
    SB3Install --> DownloadExamples
    SFInstall --> DownloadExamples
    RLLibInstall --> DownloadExamples
    CleanRLInstall --> DownloadExamples
    
    DownloadExamples["Download Example Environments<br/>gdrl.env_from_hub -r edbeeching/godot_rl_JumperHard"]
    
    DownloadExamples --> PlatformCheck{"Platform<br/>Check"}
    
    PlatformCheck -->|"Linux/Mac"| SetPermissions["Set Execute Permissions<br/>chmod +x path/to/executable"]
    PlatformCheck -->|"Windows"| Ready
    
    SetPermissions --> Ready["Installation Complete<br/>Ready for Training"]
    
    Ready --> End["End"]
```

**Sources:** [README.md:19-53](), [setup.cfg:1-57]()

---

## Core Package Installation

### Basic Installation

The core `godot-rl` package is installed via pip. The package name on PyPI is `godot_rl` (with underscore):

```bash
pip install godot-rl
```

This command installs the base package with the following core dependencies as defined in [setup.cfg:13-22]():

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `numpy` | (none) | Numerical operations |
| `tensorboard` | (none) | Training visualization |
| `wget` | (none) | Downloading example environments |
| `huggingface_hub` | `>=0.10` | Hub integration for model/env sharing |
| `gymnasium` | `<=1.0.0` | OpenAI Gym standard interface |
| `stable-baselines3` | `>=2.0.0,<=2.4.0` | Default RL framework |
| `huggingface_sb3` | (none) | SB3 Hub integration |
| `onnx` | (none) | Model export format |
| `onnxruntime` | (none) | ONNX model inference |

The package requires Python `>=3.8` as specified in [setup.cfg:24]().

**Sources:** [setup.cfg:11-25](), [README.md:29-31]()

---

## Virtual Environment Setup

### Why Virtual Environments Are Critical

Virtual environment isolation is **strongly recommended** due to conflicting dependencies between RL frameworks. The following diagram illustrates the dependency conflict structure:

```mermaid
graph TB
    subgraph "Virtual Environment 1: SB3/CleanRL"
        GodotRL1["godot-rl package"]
        Gym1["gymnasium<=1.0.0"]
        SB3["stable-baselines3>=2.0.0,<=2.4.0"]
        CleanRL["cleanrl (wandb)"]
        
        GodotRL1 --> Gym1
        GodotRL1 --> SB3
        CleanRL --> Gym1
    end
    
    subgraph "Virtual Environment 2: RLLib/Sample Factory"
        GodotRL2["godot-rl package<br/>(base only)"]
        Gym2["gymnasium (RLLib version)"]
        RLLib["ray[rllib]"]
        SF["sample-factory"]
        
        GodotRL2 --> Gym2
        RLLib --> Gym2
        SF --> Gym2
    end
    
    Conflict["CONFLICT:<br/>gymnasium version requirements<br/>incompatible between frameworks"]
    
    Gym1 -.->|"Version Conflict"| Conflict
    Gym2 -.->|"Version Conflict"| Conflict
```

**Key Conflict:** Stable Baselines 3 requires `gymnasium<=1.0.0` [setup.cfg:18](), while Ray RLLib may require different versions. Installing both frameworks in the same environment results in dependency resolution failures.

### Creating Virtual Environments

#### Using venv (Built-in Python)

```bash
# Create virtual environment
python -m venv venv

# Activate on Linux/Mac
source venv/bin/activate

# Activate on Windows
venv\Scripts\activate
```

#### Using Conda

```bash
# Create environment with Python 3.8+
conda create -n godot_rl python=3.10

# Activate
conda activate godot_rl
```

As recommended in [README.md:25-27](), virtual environment usage is highly recommended for dependency isolation.

**Sources:** [README.md:23-27](), [setup.cfg:18](), [.gitignore:107-114]()

---

## Framework-Specific Installation

### Installation Extras

The package defines optional dependency sets called "extras" in [setup.cfg:34-53](). These are installed using bracket notation:

```mermaid
graph LR
    BaseInstall["pip install godot-rl"]
    
    BaseInstall --> SB3["Default Installation<br/>Includes SB3"]
    
    BaseInstall --> SFExtra["pip install godot-rl[sf]"]
    BaseInstall --> RLLibExtra["pip install godot-rl[rllib]"]
    BaseInstall --> CleanRLExtra["pip install godot-rl[cleanrl]"]
    BaseInstall --> DevExtra["pip install godot-rl[dev]"]
    
    SFExtra --> SFDeps["sample-factory"]
    RLLibExtra --> RLLibDeps["ray[rllib]"]
    CleanRLExtra --> CleanRLDeps["wandb"]
    DevExtra --> DevDeps["pytest>=6.0<br/>pytest-xdist<br/>black, flake8, isort<br/>pyyaml>=5.3.1"]
```

### Detailed Framework Installation

#### Stable Baselines 3 (Default)

**Installation:**
```bash
pip install godot-rl
```

No extra installation required - SB3 is included in the base package [setup.cfg:19-20]().

**Platform Support:** Windows, Mac, Linux [README.md:99]()

**Example Script:** [examples/stable_baselines3_example.py]()

#### Sample Factory

**Installation:**
```bash
pip install godot-rl[sf]
```

Installs the `sample-factory` package as defined in [setup.cfg:46-47]().

**Platform Support:** Mac, Linux (Windows not supported) [README.md:100]()

**Example Script:** [examples/sample_factory_example.py:1-40]()

#### Ray RLLib

**Installation:**
```bash
pip install godot-rl[rllib]
```

Installs `ray[rllib]` as defined in [setup.cfg:49-50]().

**Important:** Must be installed in a **separate virtual environment** from Stable Baselines 3 due to `gymnasium` version conflicts.

**Platform Support:** Windows, Mac, Linux [README.md:102]()

#### CleanRL

**Installation:**
```bash
pip install godot-rl[cleanrl]
```

Installs `wandb` for experiment tracking as defined in [setup.cfg:52-53]().

**Platform Support:** Windows, Mac, Linux [README.md:101]()

**Example Script:** [examples/clean_rl_example.py:1-366]()

**Sources:** [setup.cfg:34-53](), [README.md:97-102]()

---

## Command-Line Entry Points

The package provides several command-line utilities registered in [setup.cfg:27-32](). The following diagram maps entry point commands to their implementations:

```mermaid
graph TB
    subgraph "Entry Points"
        GDRL["gdrl<br/>(Deprecated - removal in v1.0)"]
        Interactive["gdrl.interactive"]
        Download["gdrl.download_editor"]
        EnvHub["gdrl.env_from_hub"]
    end
    
    subgraph "Python Implementations"
        MainModule["godot_rl.main:main"]
        InteractiveFunc["godot_rl.core.godot_env:interactive"]
        DownloadEditor["godot_rl.download_utils.download_godot_editor:download_editor"]
        FromHub["godot_rl.download_utils.from_hub:main"]
    end
    
    GDRL -->|"setup.cfg:29"| MainModule
    Interactive -->|"setup.cfg:30"| InteractiveFunc
    Download -->|"setup.cfg:31"| DownloadEditor
    EnvHub -->|"setup.cfg:32"| FromHub
    
    MainModule --> Deprecated["Deprecated training entrypoint"]
    InteractiveFunc --> InteractiveMode["Interactive environment testing"]
    DownloadEditor --> EditorDownload["Download Godot Editor binary"]
    FromHub --> HubDownload["Download example environments<br/>from Hugging Face Hub"]
```

### Entry Point Usage

#### `gdrl` (Deprecated)

**Deprecated** - Will be removed in version 1.0. Legacy training entry point.

```bash
# Old usage (deprecated)
gdrl --env=gdrl --env_path=path/to/env --experiment_name=Experiment_01 --viz
```

See [README.md:50-53]() for deprecation notice.

#### `gdrl.env_from_hub`

**Primary method for downloading example environments** from Hugging Face Hub.

```bash
# Download JumperHard example
gdrl.env_from_hub -r edbeeching/godot_rl_JumperHard
```

Implementation: [godot_rl/download_utils/from_hub.py]()

Downloads pre-built Godot executable examples to the `examples/` directory.

#### `gdrl.download_editor`

Downloads the Godot Editor binary for in-editor training.

```bash
gdrl.download_editor
```

Implementation: [godot_rl/download_utils/download_godot_editor.py:1-58]()

Prompts for Godot version (3 or 4) and downloads platform-specific editor to `editor/` directory.

#### `gdrl.interactive`

Launches an interactive environment testing mode for debugging.

```bash
gdrl.interactive
```

Implementation: [godot_rl/core/godot_env.py]() (function: `interactive`)

**Sources:** [setup.cfg:27-32](), [README.md:29-53](), [godot_rl/download_utils/download_godot_editor.py:1-58]()

---

## Downloading Example Environments

### Using Hugging Face Hub

Example environments are distributed via Hugging Face Hub and downloaded using the `gdrl.env_from_hub` command:

```bash
# Download a specific environment
gdrl.env_from_hub -r edbeeching/godot_rl_JumperHard

# This downloads to: examples/godot_rl_JumperHard/
```

Available examples include:
- `edbeeching/godot_rl_JumperHard`
- `edbeeching/godot_rl_BallChase`
- `edbeeching/godot_rl_FlyBy`

See [README.md:33-37]() for the canonical download command.

### Setting Execute Permissions (Linux/Mac)

Downloaded executables require execute permissions on Linux and Mac:

```bash
chmod +x examples/godot_rl_JumperHard/bin/JumperHard.x86_64
```

See [README.md:39-43]() for platform-specific permission setup.

### Example Directory Structure

After downloading, the directory structure follows this pattern:

```
examples/
└── godot_rl_JumperHard/
    ├── bin/
    │   ├── JumperHard.x86_64        # Linux executable
    │   ├── JumperHard.exe           # Windows executable
    │   └── JumperHard.app/          # Mac application bundle
    └── [other game assets]
```

As referenced in [.gitignore:168](), downloaded example directories are excluded from version control.

**Sources:** [README.md:33-43](), [godot_rl/download_utils/from_hub.py](), [.gitignore:168]()

---

## Development Installation

For contributors who want to modify the library source code, an editable installation is required:

```bash
# Fork and clone the repository
git clone git@github.com:YOUR_USERNAME/godot_rl_agents.git
cd godot_rl_agents

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install in editable mode with development dependencies
pip install -e ".[dev]"
```

The `dev` extra includes testing and code quality tools as defined in [setup.cfg:38-44]():

| Tool | Purpose |
|------|---------|
| `pytest>=6.0` | Test framework |
| `pytest-xdist` | Parallel test execution |
| `black` | Code formatting |
| `flake8` | Linting |
| `isort` | Import sorting |
| `pyyaml>=5.3.1` | YAML configuration parsing |

### Downloading Test Examples

Tests require example environments which must be downloaded separately:

```bash
make download_examples
```

This executes [scripts/get_all_examples_from_hub.sh]() to download all test environments. Note that examples are only available for Linux and Windows platforms [README.md:126]().

### Running Tests

```bash
# Run all tests
make test

# Runs: python -m pytest tests/
```

See [Makefile:13-15]() for test commands.

### Code Quality Checks

```bash
# Format code
make style

# Check code quality
make quality
```

Code quality checks are enforced in CI via [.github/workflows/quality.yml:1-29]().

**Sources:** [README.md:110-131](), [setup.cfg:38-44](), [Makefile:1-26]()

---

## Platform-Specific Considerations

### Linux

- **Permissions:** Executable permissions must be set using `chmod +x` [README.md:42]()
- **Dependencies:** All frameworks supported
- **Test Coverage:** Full test suite available

### Mac

- **Permissions:** Executable permissions required via `chmod +x` [README.md:42]()
- **Dependencies:** All frameworks supported [README.md:157]()
- **Test Coverage:** Limited - examples not distributed for Mac [README.md:126]()

### Windows

- **Permissions:** No special permissions required
- **Dependencies:** SB3, CleanRL, RLLib supported; Sample Factory **not supported** [README.md:100]()
- **Path Format:** Use backslashes `\` or forward slashes `/` in paths
- **Activation:** Virtual environment activated with `venv\Scripts\activate`

### In-Editor Training

For development without exported executables:

1. Download Godot Editor (version 4 with .NET support for ONNX):
   ```bash
   gdrl.download_editor
   ```

2. Open the editor and import example project:
   - Location: `examples/godot_rl_JumperHard`
   
3. Run training script without `--env_path`:
   ```bash
   python examples/stable_baselines3_example.py
   ```

See [README.md:55-62]() for in-editor training workflow.

**Sources:** [README.md:39-62](), [README.md:97-102](), [README.md:126](), [README.md:155-157]()

---

## Installation Verification

### Verifying Core Installation

Check that the package is installed correctly:

```python
import godot_rl
print(godot_rl.__version__)  # Should print version from pyproject.toml
```

The current version is `0.8.1` as defined in [pyproject.toml:6]().

### Verifying Entry Points

Test that command-line tools are available:

```bash
# Check gdrl.env_from_hub is available
gdrl.env_from_hub --help

# Check gdrl.download_editor is available
gdrl.download_editor --help
```

### Verifying Framework-Specific Installation

#### Stable Baselines 3
```python
import stable_baselines3
from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv
print("SB3 ready")
```

#### Sample Factory
```python
import sample_factory
from godot_rl.wrappers.sample_factory_wrapper import sample_factory_training
print("Sample Factory ready")
```

#### Ray RLLib
```python
import ray
from godot_rl.wrappers.ray_wrapper import RayVectorGodotEnv
print("RLLib ready")
```

#### CleanRL
```python
from godot_rl.wrappers.clean_rl_wrapper import CleanRLGodotEnv
import wandb
print("CleanRL ready")
```

### Testing with Example Environment

Download and test a simple environment:

```bash
# Download example
gdrl.env_from_hub -r edbeeching/godot_rl_JumperHard

# Set permissions (Linux/Mac)
chmod +x examples/godot_rl_JumperHard/bin/JumperHard.x86_64

# Run training test (quick verification - will not complete training)
python examples/stable_baselines3_example.py \
    --env_path=examples/godot_rl_JumperHard/bin/JumperHard.x86_64 \
    --total_timesteps=1000 \
    --viz
```

**Sources:** [pyproject.toml:6](), [README.md:45-48](), [examples/clean_rl_example.py:172-174]()

---

## Troubleshooting Common Installation Issues

### Dependency Conflicts

**Symptom:** Pip reports conflicting dependencies when installing multiple frameworks.

**Solution:** Use separate virtual environments for SB3/CleanRL and RLLib/Sample Factory.

### Missing Execute Permissions

**Symptom:** `Permission denied` when running Godot executable on Linux/Mac.

**Solution:** Run `chmod +x path/to/executable` [README.md:42]()

### Import Errors After Installation

**Symptom:** `ModuleNotFoundError` when importing `godot_rl`.

**Solution:** Ensure virtual environment is activated and package is installed: `pip list | grep godot-rl`

### Framework-Specific Import Errors

**Symptom:** `ImportError` for `sample_factory` or `ray`.

**Solution:** Install appropriate extras: `pip install godot-rl[sf]` or `pip install godot-rl[rllib]`

### Platform-Specific Issues

**Symptom:** Sample Factory fails on Windows.

**Solution:** Sample Factory is not supported on Windows [README.md:100](). Use SB3, CleanRL, or RLLib instead.

**Sources:** [README.md:97-102](), [README.md:155-162]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [godot_rl/__init__.py](godot_rl/__init__.py)
- [godot_rl/core/__init__.py](godot_rl/core/__init__.py)
- [godot_rl/wrappers/__init__.py](godot_rl/wrappers/__init__.py)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)

</details>



## Purpose and Scope

This document describes the organization of the `godot_rl_agents` repository, detailing the purpose and contents of each directory and key configuration file. Understanding the repository structure is essential for contributors, users who want to modify the library, and developers building custom integrations.

For installation instructions and dependency management, see [Installation and Setup](#1.1). For guidance on using the example training scripts, see [Training with RL Frameworks](#5).

**Sources:** [README.md:1-195](), [setup.cfg:1-57](), [pyproject.toml:1-27]()

---

## High-Level Directory Layout

The repository follows a standard Python package structure with clear separation between core library code, framework-specific wrappers, example scripts, tests, and documentation.

```mermaid
graph TB
    Root["godot_rl_agents/<br/>(Repository Root)"]
    
    subgraph "Python Package"
        GodotRL["godot_rl/<br/>(Main Package)"]
        Core["godot_rl/core/<br/>(Core Components)"]
        Wrappers["godot_rl/wrappers/<br/>(Framework Adapters)"]
        Download["godot_rl/download_utils/<br/>(Download Utilities)"]
        Main["godot_rl/main.py<br/>(CLI Entry Point)"]
    end
    
    subgraph "Training Examples"
        Examples["examples/<br/>(Training Scripts)"]
        SB3Ex["stable_baselines3_example.py"]
        RLLibEx["rllib_example.py"]
        SFEx["sample_factory_example.py"]
        CleanRLEx["clean_rl_example.py"]
    end
    
    subgraph "Quality Assurance"
        Tests["tests/<br/>(Test Suite)"]
        Workflows[".github/workflows/<br/>(CI/CD Pipelines)"]
    end
    
    subgraph "Documentation"
        Docs["docs/<br/>(Guides & Tutorials)"]
        README["README.md<br/>(Main Documentation)"]
    end
    
    subgraph "Configuration"
        SetupCfg["setup.cfg<br/>(Package Config)"]
        PyProject["pyproject.toml<br/>(Build Config)"]
        Makefile["Makefile<br/>(Dev Commands)"]
        GitIgnore[".gitignore<br/>(VCS Exclusions)"]
    end
    
    Root --> GodotRL
    Root --> Examples
    Root --> Tests
    Root --> Docs
    Root --> SetupCfg
    Root --> Workflows
    
    GodotRL --> Core
    GodotRL --> Wrappers
    GodotRL --> Download
    GodotRL --> Main
    
    Examples --> SB3Ex
    Examples --> RLLibEx
    Examples --> SFEx
    Examples --> CleanRLEx
```

**Sources:** [README.md:1-195](), [setup.cfg:1-57](), [.gitignore:1-171]()

---

## Python Package (`godot_rl/`)

The `godot_rl/` directory contains the main Python package that provides the communication bridge between Godot and Python RL frameworks.

### Package Structure

| Component | Location | Purpose |
|-----------|----------|---------|
| Core module | `godot_rl/core/` | TCP socket communication, environment abstraction, action space processing |
| Wrappers module | `godot_rl/wrappers/` | Framework-specific adapters for SB3, RLLib, Sample Factory, CleanRL |
| Download utilities | `godot_rl/download_utils/` | Tools for downloading Godot editor and example environments from Hugging Face Hub |
| CLI entry point | `godot_rl/main.py` | Deprecated command-line interface (to be removed in v1.0) |
| Package init | `godot_rl/__init__.py` | Package initialization |

**Sources:** [godot_rl/__init__.py:1](), [godot_rl/core/__init__.py:1](), [godot_rl/wrappers/__init__.py:1]()

### Core Module (`godot_rl/core/`)

The core module contains the fundamental components that enable Python-Godot communication. Key files expected in this module include:

```mermaid
graph LR
    CoreModule["godot_rl/core/"]
    
    GodotEnvFile["godot_env.py<br/>(GodotEnv class)"]
    ActionProcessor["action_space_processor.py<br/>(ActionSpaceProcessor)"]
    Utils["utils.py<br/>(Helper functions)"]
    
    CoreModule --> GodotEnvFile
    CoreModule --> ActionProcessor
    CoreModule --> Utils
    
    subgraph "Key Classes & Functions"
        GodotEnvClass["GodotEnv:<br/>TCP socket communication<br/>Port: 11008+"]
        ActionProcClass["ActionSpaceProcessor:<br/>Space conversion<br/>to_godot/to_original_dist"]
        UtilFuncs["lod_to_dol:<br/>List of dicts → Dict of lists<br/>_process_obs:<br/>Hex decoding for images"]
    end
    
    GodotEnvFile --> GodotEnvClass
    ActionProcessor --> ActionProcClass
    Utils --> UtilFuncs
```

The `GodotEnv` class (importance: 128.87 from diagrams) is the most critical component, managing:
- TCP socket connections on ports starting at 11008
- JSON message serialization/deserialization
- Multi-agent support
- Action space conversion via `ActionSpaceProcessor`
- Observation processing including hex decoding for 2D images

**Sources:** High-level diagrams (Diagram 1, Diagram 4), [godot_rl/core/__init__.py:1]()

### Wrappers Module (`godot_rl/wrappers/`)

The wrappers module contains framework-specific adapters that translate between `GodotEnv`'s interface and the APIs expected by different RL frameworks.

```mermaid
graph TB
    WrappersModule["godot_rl/wrappers/"]
    
    SB3Wrapper["stable_baselines_wrapper.py<br/>(StableBaselinesGodotEnv)"]
    RayWrapper["ray_wrapper.py<br/>(RayVectorGodotEnv)"]
    SFWrapper["sample_factory_wrapper.py<br/>(SampleFactoryEnvWrapper)"]
    CleanRLWrapper["cleanrl_wrapper.py<br/>(CleanRLGodotEnv)"]
    PZWrapper["pettingzoo_wrapper.py<br/>(PettingZooWrapper)"]
    
    WrappersModule --> SB3Wrapper
    WrappersModule --> RayWrapper
    WrappersModule --> SFWrapper
    WrappersModule --> CleanRLWrapper
    WrappersModule --> PZWrapper
    
    subgraph "API Interfaces"
        SB3API["VecEnv API:<br/>reset(), step()<br/>Vectorized observations"]
        RayAPI["VectorEnv API:<br/>PettingZoo support<br/>Multi-agent coordination"]
        SFAPI["Gymnasium API:<br/>Batched/NonBatched modes<br/>High-throughput"]
        CleanRLAPI["Gymnasium API:<br/>Manual parallelization"]
    end
    
    SB3Wrapper --> SB3API
    RayWrapper --> RayAPI
    SFWrapper --> SFAPI
    CleanRLWrapper --> CleanRLAPI
    
    RayWrapper --> PZWrapper
```

Each wrapper adapts `GodotEnv` to a specific framework's expectations:
- **StableBaselinesGodotEnv**: Implements `VecEnv` interface with `n_parallel` instances
- **RayVectorGodotEnv**: Implements `VectorEnv` interface with PettingZoo multi-agent support
- **SampleFactoryEnvWrapper**: Implements Gymnasium API with batched/non-batched modes
- **CleanRLGodotEnv**: Implements Gymnasium API with manual parallelization

**Sources:** High-level diagrams (Diagram 2, Diagram 5), [godot_rl/wrappers/__init__.py:1]()

### Download Utilities (`godot_rl/download_utils/`)

This module provides utilities for downloading resources from Hugging Face Hub:

| Utility | Console Entry Point | Purpose |
|---------|---------------------|---------|
| `download_godot_editor.py` | `gdrl.download_editor` | Downloads the Godot Engine editor |
| `from_hub.py` | `gdrl.env_from_hub` | Downloads example environments (e.g., `gdrl.env_from_hub -r edbeeching/godot_rl_JumperHard`) |

**Sources:** [setup.cfg:28-32](), [README.md:33-43]()

---

## Training Examples (`examples/`)

The `examples/` directory contains reference training scripts demonstrating how to use the library with different RL frameworks.

### Example Scripts Overview

| Script | Framework | Key Features |
|--------|-----------|--------------|
| `stable_baselines3_example.py` | Stable Baselines 3 | PPO/DQN/SAC/A2C, checkpoints, ONNX export, TensorBoard logging |
| `sb3_imitation.py` | Stable Baselines 3 | Behavioral cloning (BC) and GAIL |
| `rllib_example.py` | Ray RLLib | Multi-agent, distributed training, YAML configuration |
| `sample_factory_example.py` | Sample Factory | High-throughput, population-based training (PBT), 80+ workers |
| `clean_rl_example.py` | CleanRL | PPO/PQN implementations, parallel environments |

**Sources:** [README.md:45-102](), High-level diagrams (Diagram 2, Diagram 5)

### Example Script Usage Pattern

All example scripts follow a similar pattern:

1. Parse command-line arguments (e.g., `--env_path`, `--experiment_name`, `--viz`)
2. Create framework-specific wrapper around `GodotEnv`
3. Configure RL algorithm
4. Run training loop
5. Save checkpoints and/or export to ONNX

```mermaid
flowchart LR
    UserCommand["python examples/stable_baselines3_example.py<br/>--env_path=path/to/executable<br/>--experiment_name=Experiment_01<br/>--viz"]
    
    LoadWrapper["Load Framework Wrapper:<br/>StableBaselinesGodotEnv,<br/>RayVectorGodotEnv, etc."]
    
    ConfigAlgo["Configure Algorithm:<br/>PPO, DQN, SAC, etc."]
    
    Train["Training Loop:<br/>reset() → step() → update()"]
    
    Save["Save Artifacts:<br/>Checkpoints (.zip)<br/>ONNX models (.onnx)<br/>TensorBoard logs"]
    
    UserCommand --> LoadWrapper
    LoadWrapper --> ConfigAlgo
    ConfigAlgo --> Train
    Train --> Save
```

**Sources:** [README.md:45-48](), High-level diagrams (Diagram 3, Diagram 5)

---

## Test Suite (`tests/`)

The test suite validates functionality across different RL frameworks. Due to dependency conflicts (particularly between Stable Baselines 3 and RLLib regarding `gymnasium` versions), tests are organized to run framework-specific tests in isolation.

### Test Organization

The test suite is expected to include:
- **Integration tests**: Validate communication between Python and Godot using example environments
- **Framework-specific tests**: Test SB3, RLLib, Sample Factory, and CleanRL wrappers separately
- **Unit tests**: Test individual components like `ActionSpaceProcessor`

```mermaid
graph TB
    TestDir["tests/"]
    
    IntegrationTests["test_integration.py<br/>(End-to-end tests)"]
    SB3Tests["test_stable_baselines.py<br/>(SB3-specific tests)"]
    RayTests["test_rllib.py<br/>(RLLib-specific tests)"]
    SFTests["test_sample_factory.py<br/>(Sample Factory tests)"]
    CleanRLTests["test_cleanrl.py<br/>(CleanRL tests)"]
    
    TestDir --> IntegrationTests
    TestDir --> SB3Tests
    TestDir --> RayTests
    TestDir --> SFTests
    TestDir --> CleanRLTests
    
    subgraph "Test Fixtures"
        Examples["Downloaded Examples:<br/>JumperHard, BallChase, etc.<br/>(via make download_examples)"]
    end
    
    IntegrationTests --> Examples
    SB3Tests --> Examples
    RayTests --> Examples
    SFTests --> Examples
    CleanRLTests --> Examples
```

### Running Tests

Tests are executed via the `Makefile`:

```bash
# Download example environments (required for tests)
make download_examples

# Run test suite
make test
```

The `make test` command invokes `python -m pytest tests/` as defined in [Makefile:14-15]().

**Sources:** [Makefile:14-18](), [README.md:121-131](), High-level diagrams (Diagram 5)

---

## Documentation (`docs/`)

The `docs/` directory contains detailed guides and tutorials for advanced usage. Based on the table of contents and README references, it includes:

| Document | Purpose |
|----------|---------|
| `CUSTOM_ENV.md` | Tutorial on creating custom Godot RL environments |
| `ADV_STABLE_BASELINES_3.md` | Advanced Stable Baselines 3 usage guide |
| `ADV_SAMPLE_FACTORY.md` | Sample Factory integration guide |
| `ADV_CLEAN_RL.md` | CleanRL integration guide |
| `ADV_RLLIB.md` | Ray RLLib integration guide |

The main `README.md` at the repository root serves as the primary documentation entry point, providing quickstart instructions, installation guide, and links to advanced documentation.

**Sources:** [README.md:65-102]()

---

## Configuration and Build Files

### Package Configuration

The repository uses modern Python packaging with dual configuration files:

| File | Purpose | Key Contents |
|------|---------|--------------|
| `setup.cfg` | setuptools configuration | Dependencies, entry points, extras_require, flake8 settings |
| `pyproject.toml` | Build system metadata | Package version (0.8.1), authors, classifiers, URLs |

**Sources:** [setup.cfg:1-57](), [pyproject.toml:1-27]()

### Console Entry Points

The package provides four console scripts defined in [setup.cfg:28-32]():

```mermaid
graph LR
    Package["godot_rl package"]
    
    GDRL["gdrl<br/>(Deprecated CLI)<br/>→ godot_rl.main:main"]
    Interactive["gdrl.interactive<br/>(Interactive mode)<br/>→ godot_rl.core.godot_env:interactive"]
    DownloadEditor["gdrl.download_editor<br/>(Download Godot)<br/>→ download_godot_editor:download_editor"]
    EnvFromHub["gdrl.env_from_hub<br/>(Download examples)<br/>→ from_hub:main"]
    
    Package --> GDRL
    Package --> Interactive
    Package --> DownloadEditor
    Package --> EnvFromHub
```

**Note**: The `gdrl` entry point is deprecated and will be removed in version 1.0. Users should use the example scripts directly (e.g., `python examples/stable_baselines3_example.py`) as shown in [README.md:50-53]().

**Sources:** [setup.cfg:28-32](), [README.md:45-53]()

### Dependencies and Extras

The package defines core dependencies and optional extras in [setup.cfg:13-53]():

- **Core dependencies**: `numpy`, `tensorboard`, `gymnasium<=1.0.0`, `stable-baselines3>=2.0.0,<=2.4.0`, `onnx`, `onnxruntime`, `huggingface_hub>=0.10`
- **Extras**:
  - `[test]`: `pytest>=6.0`, `pytest-xdist`
  - `[dev]`: Test dependencies plus `black`, `flake8`, `isort`, `pyyaml>=5.3.1`
  - `[sf]`: `sample-factory`
  - `[rllib]`: `ray[rllib]`
  - `[cleanrl]`: `wandb`

**Sources:** [setup.cfg:13-53]()

### Development Tools

The `Makefile` provides convenient commands for development workflows:

```mermaid
graph TB
    Makefile["Makefile"]
    
    Style["make style<br/>(Auto-format code)<br/>black + isort"]
    Quality["make quality<br/>(Check code quality)<br/>black --check + isort --check + flake8"]
    Test["make test<br/>(Run test suite)<br/>python -m pytest tests/"]
    Download["make download_examples<br/>(Get test fixtures)<br/>scripts/get_all_examples_from_hub.sh"]
    Wheel["make wheel<br/>(Build & publish package)<br/>build + twine upload"]
    
    Makefile --> Style
    Makefile --> Quality
    Makefile --> Test
    Makefile --> Download
    Makefile --> Wheel
```

**Sources:** [Makefile:1-26]()

### Git Exclusions

The `.gitignore` file excludes common patterns plus project-specific paths:
- Python build artifacts (`__pycache__/`, `*.pyc`, `dist/`, `*.egg-info/`)
- Virtual environments (`venv/`, `env/`)
- IDE settings (`.vscode/`, `.idea/`)
- Training outputs (`logs/`, `runs/`, `wandb/`, `train_dir/`)
- Downloaded examples (`examples/godot_rl*`)
- Godot-specific directories (`.godot/`, `.mono/`, `.import/`, `*.import`)

**Sources:** [.gitignore:1-171]()

---

## CI/CD Workflows (`.github/workflows/`)

The repository uses GitHub Actions for continuous integration. Key workflows include:

### Quality Workflow

Defined in [.github/workflows/quality.yml:1-29](), this workflow:
- Triggers on pushes to `main` and pull requests
- Runs on `ubuntu-latest` with Python 3.10.10
- Installs dev dependencies: `pip install ".[dev]"`
- Executes code quality checks: `make quality`

The quality checks enforce consistent code style via `black`, `isort`, and `flake8` with specific configurations defined in [setup.cfg:55-56]():
- Ignored rules: `E203`, `E501`, `E741`, `W503`, `W605`

```mermaid
flowchart LR
    Trigger["Push to main or<br/>Pull Request"]
    Setup["Setup Environment:<br/>Python 3.10.10<br/>Install .[dev]"]
    Quality["Run Quality Checks:<br/>black --check<br/>isort --check<br/>flake8"]
    Result["Pass/Fail"]
    
    Trigger --> Setup
    Setup --> Quality
    Quality --> Result
```

Additional workflows are expected for:
- **Test CI**: Running the test suite against different frameworks (see High-level Diagram 5 mentioning framework-specific test isolation)
- **Performance benchmarks**: Measuring interactions per second (IPS) metrics

**Sources:** [.github/workflows/quality.yml:1-29](), [Makefile:8-11](), [setup.cfg:55-56](), High-level diagrams (Diagram 5)

---

## Summary: Key Directory Responsibilities

| Directory/File | Primary Responsibility | Importance Level |
|----------------|------------------------|------------------|
| `godot_rl/core/` | TCP communication, environment abstraction | Critical (128.87) |
| `godot_rl/wrappers/` | Framework-specific adapters | High (117.77) |
| `examples/` | Reference training scripts | Medium (41.27) |
| `tests/` | Validation and integration testing | High (71.12) |
| `docs/` | User guides and tutorials | Low (37.42) |
| `.github/workflows/` | Automated testing and quality checks | High (71.12) |
| `setup.cfg`, `pyproject.toml` | Package configuration and dependencies | High (117.77) |

**Sources:** All files listed above, High-level diagrams (all diagrams)

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)

</details>



## Purpose and Scope

This guide provides a rapid onboarding experience to train your first RL agent with Godot RL Agents in under 10 minutes. It covers installation, downloading an example environment, and running basic training with Stable Baselines 3. This guide focuses on the fastest path to a working system using pre-built executables.

For detailed environment creation, see [Creating Custom Environments](#4). For advanced framework-specific features, see [Training with RL Frameworks](#5). For in-depth installation including framework-specific dependencies, see [Installation and Setup](#1.1).

---

## Prerequisites

Before starting, ensure you have:

- **Python 3.8 or higher** installed on your system
- **pip** package manager available
- **Operating System**: Windows, macOS, or Linux
- **Virtual environment** (recommended): `venv` or `conda`

**Note**: This quick start uses Stable Baselines 3, which supports all major platforms. Other frameworks like Sample Factory require Linux/macOS.

Sources: [README.md:19-26](), [setup.cfg:11-25]()

---

## Installation Workflow

The following diagram shows the complete quick start workflow from installation to training:

```mermaid
flowchart TD
    Start["Start"] --> VenvCreate["Create Virtual Environment<br/>(python -m venv venv)"]
    VenvCreate --> VenvActivate["Activate Virtual Environment"]
    VenvActivate --> PipInstall["pip install godot-rl"]
    
    PipInstall --> CheckInstall{Installation<br/>Successful?}
    CheckInstall -->|No| TroubleshootDeps["Check Python version >= 3.8<br/>Check pip is updated"]
    TroubleshootDeps --> PipInstall
    
    CheckInstall -->|Yes| DownloadEnv["Download Example Environment<br/>gdrl.env_from_hub"]
    
    DownloadEnv --> SetPermissions{Platform<br/>is Linux/Mac?}
    SetPermissions -->|Yes| ChmodExec["chmod +x on executable"]
    SetPermissions -->|No| ReadyToTrain["Ready to Train"]
    ChmodExec --> ReadyToTrain
    
    ReadyToTrain --> RunTraining["python examples/stable_baselines3_example.py<br/>--env_path --experiment_name --viz"]
    
    RunTraining --> TrainingLoop["Training Loop Executing<br/>TCP connection established<br/>Port 11008"]
    
    TrainingLoop --> Monitor["Monitor Progress<br/>Console output<br/>Tensorboard logs"]
    
    Monitor --> CheckDone{Training<br/>Complete?}
    CheckDone -->|No| TrainingLoop
    CheckDone -->|Yes| SavedModel["Model saved to<br/>logs/sb3/experiment_name/"]
    
    SavedModel --> NextSteps["Next Steps:<br/>Custom environments<br/>Other frameworks<br/>ONNX export"]
```

Sources: [README.md:25-53](), [setup.cfg:27-33]()

---

## Step 1: Install Godot RL Agents

Create and activate a virtual environment (highly recommended to avoid dependency conflicts):

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install the `godot-rl` package:

```bash
pip install godot-rl
```

This command installs the core package along with required dependencies including `gymnasium`, `stable-baselines3`, `numpy`, `tensorboard`, and communication utilities. The installation creates several console entry points defined in [setup.cfg:27-33]():

| Entry Point | Purpose |
|-------------|---------|
| `gdrl` | Main training interface (deprecated, use direct Python scripts) |
| `gdrl.env_from_hub` | Download example environments from Hugging Face Hub |
| `gdrl.download_editor` | Download Godot editor executable |
| `gdrl.interactive` | Interactive environment testing |

Sources: [README.md:25-31](), [setup.cfg:1-33]()

---

## Step 2: Download an Example Environment

The library provides pre-built example environments hosted on Hugging Face Hub. Download the JumperHard environment, a 3D platforming task where an agent learns to jump between platforms:

```bash
gdrl.env_from_hub -r edbeeching/godot_rl_JumperHard
```

This command uses the `from_hub:main` function [setup.cfg:32]() to download the compiled game executable and supporting files to the `examples/godot_rl_JumperHard/` directory.

**Linux/macOS only**: Add execute permissions to the binary:

```bash
chmod +x examples/godot_rl_JumperHard/bin/JumperHard.x86_64
```

**Available Example Environments**:
- `edbeeching/godot_rl_JumperHard` - 3D platformer with discrete jumping
- `edbeeching/godot_rl_BallChase` - 2D collection task  
- `edbeeching/godot_rl_FlyBy` - 3D aerial navigation

Sources: [README.md:33-43]()

---

## Step 3: Download the Training Script

Download the Stable Baselines 3 example training script from the repository. This script demonstrates the most common training workflow:

```bash
wget https://raw.githubusercontent.com/edbeeching/godot_rl_agents/main/examples/stable_baselines3_example.py
```

Alternatively, if you've cloned the repository, the script is located at `examples/stable_baselines3_example.py`.

Sources: [README.md:45-48]()

---

## Step 4: Run Training

Execute the training script with the downloaded environment:

```bash
python stable_baselines3_example.py \
    --env_path=examples/godot_rl_JumperHard/bin/JumperHard.x86_64 \
    --experiment_name=JumperHard_Quickstart \
    --viz
```

### Command-Line Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `--env_path` | Path to the Godot executable | Yes |
| `--experiment_name` | Name for this training run (used for logs and checkpoints) | Yes |
| `--viz` | Display the Godot window during training (omit for headless training) | No |
| `--speedup` | Physics speedup factor (default: 1) | No |
| `--n_parallel` | Number of parallel environment instances (default: 4) | No |

The `--viz` flag enables visual feedback, which is useful for debugging and monitoring during initial runs. Omit it for faster headless training on servers.

Sources: [README.md:45-48]()

---

## Quick Start System Interaction

The following diagram shows how the key system components interact during the quick start training process:

```mermaid
sequenceDiagram
    participant User
    participant TrainingScript["stable_baselines3_example.py"]
    participant SB3Wrapper["StableBaselinesGodotEnv<br/>(Wrapper)"]
    participant GodotEnv["GodotEnv<br/>(Core Communication)"]
    participant TCPSocket["TCP Socket<br/>(Port 11008+)"]
    participant GodotExec["JumperHard.x86_64<br/>(Godot Executable)"]
    participant SyncNode["Sync Node<br/>(Godot Side)"]
    participant AIController["AIController3D<br/>(Agent Logic)"]
    
    User->>TrainingScript: python stable_baselines3_example.py<br/>--env_path --experiment_name --viz
    
    TrainingScript->>SB3Wrapper: Create environment wrapper<br/>n_parallel=4
    
    loop For each parallel instance
        SB3Wrapper->>GodotEnv: Initialize GodotEnv(port=11008+i)
        GodotEnv->>GodotExec: Launch subprocess with port
        GodotExec->>SyncNode: Initialize with port
        SyncNode-->>TCPSocket: Bind and listen
        
        GodotEnv->>TCPSocket: Connect to Godot
        TCPSocket-->>SyncNode: Accept connection
        
        GodotEnv->>SyncNode: Request env_info<br/>(observation_space, action_space)
        SyncNode->>AIController: get_obs(), get_action_space()
        AIController-->>SyncNode: Return space definitions
        SyncNode-->>GodotEnv: Send env_info JSON
    end
    
    SB3Wrapper->>TrainingScript: Environment ready
    TrainingScript->>TrainingScript: Initialize PPO model
    
    loop Training loop
        TrainingScript->>SB3Wrapper: model.learn()
        SB3Wrapper->>GodotEnv: step(actions)
        GodotEnv->>SyncNode: Send action JSON
        SyncNode->>AIController: set_action()
        AIController->>AIController: Execute physics step
        AIController->>SyncNode: get_obs(), get_reward()
        SyncNode->>GodotEnv: Send obs/reward/done JSON
        GodotEnv->>SB3Wrapper: Return (obs, reward, done, info)
        SB3Wrapper->>TrainingScript: Return batch results
        TrainingScript->>TrainingScript: Update policy
    end
    
    TrainingScript->>TrainingScript: Save model checkpoint
```

**Key Entities Shown**:
- `StableBaselinesGodotEnv`: Wrapper class adapting `GodotEnv` to Stable Baselines 3's `VecEnv` interface
- `GodotEnv`: Core communication layer handling TCP socket protocol
- `Sync`: Godot-side node managing communication hub
- `AIController3D`: Agent controller implementing observation, reward, and action methods

Sources: [README.md:45-53](), Diagram 2 and Diagram 4 from system architecture context

---

## Understanding Training Output

During training, you'll see console output similar to:

```
---------------------------------
| rollout/           |          |
|    ep_len_mean     | 245.6    |
|    ep_rew_mean     | 12.4     |
| time/              |          |
|    fps             | 1247     |
|    total_timesteps | 8192     |
---------------------------------
```

The Godot window (if `--viz` is enabled) will show multiple environment instances running in parallel. The game may periodically freeze—this is normal during policy updates.

### Training Artifacts

Training produces the following outputs:

| Artifact Location | Description |
|-------------------|-------------|
| `logs/sb3/JumperHard_Quickstart/` | Model checkpoints (`.zip` files) |
| `logs/sb3/JumperHard_Quickstart/` | TensorBoard event files |

View training metrics with TensorBoard:

```bash
tensorboard --logdir logs/sb3
```

Then navigate to `http://localhost:6006` in your browser.

Sources: [README.md:45-53](), [docs/TRAINING_STATISTICS.md:1-18]()

---

## In-Editor Interactive Training (Optional)

For faster iteration during environment development, you can train directly in the Godot editor without exporting an executable:

```mermaid
flowchart LR
    DownloadEditor["Download Godot 4 Editor<br/>(.NET version)"]
    OpenProject["Open Project<br/>examples/godot_rl_JumperHard"]
    PressPlay["Press Play (F5) in Editor"]
    RunScript["python stable_baselines3_example.py<br/>(without --env_path)"]
    
    DownloadEditor --> OpenProject
    OpenProject --> RunScript
    RunScript --> PressPlay
    PressPlay --> Training["Training with live editing<br/>No export needed"]
```

**Steps**:

1. Download Godot 4 (.NET version) from [godotengine.org](https://godotengine.org/)
2. Open the example project in the editor: `examples/godot_rl_JumperHard`
3. Start the training script (omit `--env_path` argument): 
   ```bash
   python stable_baselines3_example.py --experiment_name=EditorTrain
   ```
4. Press F5 or click "Play" in the Godot editor

The `GodotEnv` class automatically detects editor mode and connects to the running editor instance instead of launching a subprocess. This enables rapid prototyping and debugging.

Sources: [README.md:55-62](), [docs/CUSTOM_ENV.md:171-179]()

---

## Code Entity Map for Quick Start

The following diagram maps the quick start workflow to specific code entities:

```mermaid
graph TB
    subgraph "CLI Entry Points [setup.cfg:27-33]"
        EnvFromHub["gdrl.env_from_hub<br/>godot_rl.download_utils.from_hub:main"]
    end
    
    subgraph "Training Script [examples/stable_baselines3_example.py]"
        TrainScript["stable_baselines3_example.py<br/>Parses arguments<br/>Creates StableBaselinesGodotEnv<br/>Initializes PPO model<br/>Calls model.learn()"]
    end
    
    subgraph "Wrapper Layer [godot_rl/wrappers/]"
        SB3Wrapper["StableBaselinesGodotEnv<br/>stable_baselines_wrapper.py<br/>Methods: reset(), step(), close()<br/>VecEnv interface adapter"]
    end
    
    subgraph "Core Layer [godot_rl/core/]"
        GodotEnvClass["GodotEnv<br/>godot_env.py<br/>__init__(env_path, port, ...)<br/>_handshake(), _recv_env_info()<br/>step(), reset(), close()"]
        
        ActionProc["ActionSpaceProcessor<br/>godot_env.py<br/>to_original_dist()<br/>Handles space conversion"]
        
        GodotEnvClass --> ActionProc
    end
    
    subgraph "Package Dependencies [setup.cfg:13-22]"
        Deps["numpy<br/>gymnasium<=1.0.0<br/>stable-baselines3>=2.0.0<br/>tensorboard<br/>huggingface_hub>=0.10"]
    end
    
    subgraph "Godot Side [Downloaded Environment]"
        SyncGD["Sync.gd<br/>Manages TCP server<br/>Aggregates AIController data<br/>Control modes: Training/Human/Onnx"]
        
        AIControllerGD["AIController3D.gd<br/>get_obs()<br/>get_reward()<br/>get_action_space()<br/>set_action()"]
        
        SyncGD --> AIControllerGD
    end
    
    EnvFromHub -.->|Downloads| SyncGD
    
    TrainScript --> SB3Wrapper
    SB3Wrapper --> GodotEnvClass
    
    GodotEnvClass <-->|"TCP Socket<br/>Port 11008+"| SyncGD
    
    TrainScript -.->|Requires| Deps
    SB3Wrapper -.->|Requires| Deps
    
    style GodotEnvClass fill:#ffeeee,stroke:#333,stroke-width:2px
    style SyncGD fill:#eeeeff,stroke:#333,stroke-width:2px
    style SB3Wrapper fill:#eeffee,stroke:#333,stroke-width:2px
```

**Key Classes and Files**:

- **`gdrl.env_from_hub`**: Entry point defined in [setup.cfg:32]() that downloads environments
- **`stable_baselines3_example.py`**: Training script that orchestrates the workflow
- **`StableBaselinesGodotEnv`**: Wrapper class in `godot_rl/wrappers/stable_baselines_wrapper.py`
- **`GodotEnv`**: Core communication class in `godot_rl/core/godot_env.py`
- **`ActionSpaceProcessor`**: Handles action space conversion in `godot_rl/core/godot_env.py`
- **`Sync.gd`**: Godot-side communication hub (in downloaded environment)
- **`AIController3D.gd`**: Godot-side agent controller interface (in downloaded environment)

Sources: [setup.cfg:27-33](), [README.md:33-53](), Diagram 1 and Diagram 5 from system architecture context

---

## Troubleshooting Common Issues

### Connection Timeout

**Symptom**: Training script hangs with "Waiting for Godot environment to connect..."

**Solutions**:
1. Verify the executable has run permissions (Linux/macOS: `chmod +x`)
2. Check if port 11008 is available (not blocked by firewall)
3. Ensure the Godot executable matches your platform (x86_64 for Linux, .exe for Windows)

### Import Errors

**Symptom**: `ModuleNotFoundError: No module named 'godot_rl'`

**Solutions**:
1. Verify virtual environment is activated
2. Reinstall package: `pip install --upgrade godot-rl`
3. Check Python version: `python --version` (must be >= 3.8)

### Slow Training

**Symptom**: Training runs at <100 FPS

**Solutions**:
1. Disable visualization: remove `--viz` flag
2. Increase speedup: add `--speedup=8`
3. Reduce number of parallel environments if system is resource-constrained
4. Close other applications to free system resources

Sources: [README.md:167-171]()

---

## Next Steps

After completing this quick start, explore:

1. **Create Custom Environments** [#4](): Build your own Godot games with RL agents
2. **Advanced Training Techniques** [#5](): Use Ray RLlib, Sample Factory, or CleanRL for distributed training
3. **ONNX Export** [#6.4](): Deploy trained models for fast inference within Godot
4. **Multi-Agent Training** [#6.2](): Train multiple agents with different policies
5. **Imitation Learning** [#6.1](): Use behavioral cloning and GAIL with expert demonstrations

### Example: Customizing Training Hyperparameters

The training script accepts additional arguments for customizing the PPO algorithm:

```bash
python stable_baselines3_example.py \
    --env_path=examples/godot_rl_JumperHard/bin/JumperHard.x86_64 \
    --experiment_name=CustomHyperparams \
    --timesteps=1000000 \
    --n_parallel=8 \
    --speedup=4
```

For more advanced hyperparameter tuning, see [Hyperparameter Tuning](#6.3).

Sources: [README.md:63-103](), [docs/CUSTOM_ENV.md:1-9]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)

</details>



## Purpose and Scope

This document explains the fundamental architecture of Godot RL Agents, focusing on the core components that enable communication between Godot game environments and Python-based reinforcement learning frameworks. It covers the primary interfaces, data flow patterns, and integration points that form the foundation of the system.

For detailed information about the GodotEnv class specifically, see [GodotEnv Class](#2.1). For information about the Godot-side integration components, see [AIController3D and Godot Integration](#2.2). For details on the communication protocol, see [Communication System](#2.3).

## System Overview

The core architecture of Godot RL Agents centers around bridging two distinct environments: the Godot game engine (where environments are created) and Python (where reinforcement learning algorithms run). This design allows developers to build custom environments in Godot while leveraging existing Python RL frameworks for training agents.

```mermaid
flowchart TB
    subgraph "Godot Engine"
        GodotEnvironment["Game Environment"]
        AIController["AIController3D\nNode"]
    end
    
    subgraph "Python Environment"
        GodotEnv["GodotEnv Class\n(Core Interface)"]
        
        subgraph "Framework Wrappers"
            SB3["StableBaselinesGodotEnv"]
            Ray["RayVectorGodotEnv"]
            SF["SampleFactoryEnvWrapper"]
            CRL["CleanRLGodotEnv"]
        end
    end
    
    GodotEnvironment <--> |"TCP/IP\nSocket Communication"| AIController
    AIController <--> |"Observations,\nActions,\nRewards"| GodotEnv
    
    GodotEnv --> SB3
    GodotEnv --> Ray
    GodotEnv --> SF
    GodotEnv --> CRL
```

Sources:
- [godot_rl/core/godot_env.py:18-494]()
- [godot_rl/wrappers/stable_baselines_wrapper.py:13-153]()
- [godot_rl/wrappers/ray_wrapper.py:15-51]()
- [godot_rl/wrappers/sample_factory_wrapper.py:15-72]()

## The GodotEnv Class

At the core of Godot RL Agents is the `GodotEnv` class, which serves as the primary interface between Godot game environments and reinforcement learning algorithms. This class is responsible for:

1. Launching the Godot environment (optional)
2. Establishing socket communication with the Godot process
3. Handling the exchange of observations, actions, and rewards
4. Processing and converting action and observation spaces

```mermaid
classDiagram
    class GodotEnv {
        +MAJOR_VERSION: String
        +MINOR_VERSION: String
        +DEFAULT_PORT: int
        +DEFAULT_TIMEOUT: int
        -connection
        -num_envs: int
        -action_spaces: List
        -observation_spaces: List
        -action_space_processor: ActionSpaceProcessor
        +__init__(env_path, port, show_window, seed, framerate, etc)
        +step(action, order_ij): Tuple
        +step_send(action, order_ij): void
        +step_recv(): Tuple
        +reset(seed): Tuple
        +close(): void
        +call(method): Any
        -_handshake(): void
        -_get_env_info(): void
        -_launch_env(env_path, port, etc): void
        -_start_server(): connection
        -_send_as_json(dictionary): void
        -_get_json_dict(): dict
    }
```

Sources:
- [godot_rl/core/godot_env.py:18-69]()
- [godot_rl/core/godot_env.py:174-224]()
- [godot_rl/core/godot_env.py:242-258]()
- [godot_rl/core/godot_env.py:349-426]()

### Initialization and Environment Management

The `GodotEnv` class can operate in two modes:
1. **Debug/Editor Mode**: When no environment path is provided, the class assumes that the Godot editor is running and will connect to it.
2. **Standalone Mode**: When an environment path is provided, the class launches the Godot executable.

During initialization, the class:
1. Launches the Godot environment (if a path is provided)
2. Establishes a TCP socket connection
3. Performs a handshake to verify version compatibility
4. Retrieves environment information, including action and observation spaces

```python
# Example initialization
env = GodotEnv(
    env_path="path/to/godot/executable",  # Optional
    port=11008,                           # Default port
    show_window=False,                    # Whether to show Godot window
    seed=0,                               # Environment seed
    framerate=None,                       # Optional framerate cap
    speedup=None                          # Optional physics speedup
)
```

Sources:
- [godot_rl/core/godot_env.py:24-94]()
- [godot_rl/core/godot_env.py:293-326]()
- [godot_rl/core/godot_env.py:328-347]()

### Communication Protocol

The communication between Python and Godot uses a TCP/IP socket with a custom protocol:

1. Each message has a 4-byte header indicating the message length
2. The message body is a JSON-serialized string
3. Different message types include: handshake, env_info, action, reset, and close

```mermaid
sequenceDiagram
    participant Python as "Python (GodotEnv)"
    participant Godot as "Godot (AIController3D)"
    
    Python->>Python: _start_server()
    Python->>Godot: Wait for connection
    Godot->>Python: Connect
    
    Python->>Godot: "handshake" message with version
    Godot->>Python: Handshake response
    
    Python->>Godot: "env_info" request
    Godot->>Python: Environment information (action/observation spaces)
    
    Python->>Godot: "reset" message
    Godot->>Python: Initial observations
    
    loop Training Loop
        Python->>Godot: "action" message with agent actions
        Godot->>Python: Observations, rewards, done flags, info
    end
    
    Python->>Godot: "close" message
    Python->>Python: Close connection
```

Sources:
- [godot_rl/core/godot_env.py:328-347]()
- [godot_rl/core/godot_env.py:434-494]()
- [godot_rl/core/godot_env.py:174-224]()
- [godot_rl/core/godot_env.py:259-281]()

### Action and Observation Space Management

The `GodotEnv` class is responsible for processing and converting action and observation spaces between Godot and Python RL frameworks. It supports:

1. **Discrete action spaces**: Integer values representing distinct actions
2. **Continuous action spaces**: Float values typically in the range [-1.0, 1.0]
3. **Dictionary observation spaces**: Key-value pairs of different observation components
4. **2D observation spaces**: For image-based observations like camera views

```mermaid
flowchart TD
    subgraph "Action Space Processing"
        GodotAction["Godot Action Format\n(Dictionary)"]
        PythonAction["Python Action Format\n(Framework-specific)"]
        ActionProcessor["ActionSpaceProcessor"]
        
        PythonAction --> |"to_original_dist()"| ActionProcessor
        ActionProcessor --> |"Convert to Dict"| GodotAction
        
        GodotAction --> |"from_numpy()"| ActionProcessor
        ActionProcessor --> |"Convert to Array"| PythonAction
    end
    
    subgraph "Observation Space Processing"
        GodotObs["Godot Observation\n(Dictionary)"]
        PythonObs["Python Observation\n(Framework-specific)"]
        
        GodotObs --> |"_process_obs()"| PythonObs
        GodotObs --> |"decode_2d_obs_from_string()"| PythonObs
    end
```

Sources:
- [godot_rl/core/godot_env.py:145-172]()
- [godot_rl/core/godot_env.py:225-240]()
- [godot_rl/core/godot_env.py:358-426]()
- [godot_rl/core/utils.py:31-133]()

## Framework Wrappers

Godot RL Agents provides wrapper classes for various reinforcement learning frameworks, each extending the functionality of the `GodotEnv` class to meet the specific requirements of each framework.

```mermaid
classDiagram
    class GodotEnv {
        +step(action, order_ij)
        +reset(seed)
        +close()
        +observation_space
        +action_space
    }
    
    class StableBaselinesGodotEnv {
        -envs: List[GodotEnv]
        -n_parallel: int
        +step(action)
        +reset()
        +close()
        +observation_space
        +action_space
        +num_envs
    }
    
    class RayVectorGodotEnv {
        -_env: GodotEnv
        +vector_reset(seeds, options)
        +vector_step(actions)
        +get_unwrapped()
    }
    
    class SampleFactoryEnvWrapper {
        +reset(seed, options)
        +step(action)
        +unwrapped
        +num_agents
    }
    
    GodotEnv <|-- StableBaselinesGodotEnv
    GodotEnv <|-- RayVectorGodotEnv
    GodotEnv <|-- SampleFactoryEnvWrapper
```

Sources:
- [godot_rl/wrappers/stable_baselines_wrapper.py:13-153]()
- [godot_rl/wrappers/ray_wrapper.py:15-51]()
- [godot_rl/wrappers/sample_factory_wrapper.py:15-72]()

### StableBaselinesGodotEnv

The `StableBaselinesGodotEnv` class provides integration with the Stable Baselines3 framework:

- Implements the VecEnv interface required by Stable Baselines3
- Supports parallel environments for faster training
- Handles the conversion between Stable Baselines3's action format and GodotEnv's format

Key features include:
- Support for dictionary observation spaces
- Management of multiple parallel environments
- Automatic conversion of action spaces for compatibility

Sources:
- [godot_rl/wrappers/stable_baselines_wrapper.py:13-153]()
- [examples/stable_baselines3_example.py:160-163]()

### RayVectorGodotEnv

The `RayVectorGodotEnv` class provides integration with Ray RLlib:

- Implements the VectorEnv interface required by RLlib
- Supports multi-agent training with RLlib
- Handles the conversion between RLlib's action format and GodotEnv's format

Sources:
- [godot_rl/wrappers/ray_wrapper.py:15-51]()

### SampleFactoryEnvWrapper

The `SampleFactoryEnvWrapper` provides integration with the Sample Factory framework:

- Comes in two variants: batched and non-batched
- Supports Sample Factory's specific training patterns
- Handles the conversion between Sample Factory's action format and GodotEnv's format

Sources:
- [godot_rl/wrappers/sample_factory_wrapper.py:15-72]()

## Entry Points and Usage

Godot RL Agents provides several entry points for training reinforcement learning agents with different frameworks:

```mermaid
flowchart LR
    subgraph "Entry Points"
        CLI["Command Line Interface\ngdrl"]
        Examples["Example Scripts"]
    end
    
    subgraph "Framework Selection"
        SB3Train["stable_baselines_training()"]
        RLlibTrain["rllib_training()"]
        SFTrain["sample_factory_training()"]
    end
    
    subgraph "Environment Setup"
        GodotEnv["GodotEnv Creation"]
        Wrappers["Framework-specific Wrappers"]
    end
    
    CLI --> |"--trainer sb3"| SB3Train
    CLI --> |"--trainer rllib"| RLlibTrain
    CLI --> |"--trainer sf"| SFTrain
    
    Examples --> SB3Train
    Examples --> RLlibTrain
    Examples --> SFTrain
    
    SB3Train --> GodotEnv
    RLlibTrain --> GodotEnv
    SFTrain --> GodotEnv
    
    GodotEnv --> Wrappers
```

Sources:
- [godot_rl/main.py:97-116]()
- [examples/stable_baselines3_example.py:160-226]()

### Command Line Interface

The package provides a command-line interface through the `gdrl` command, which supports common training parameters:

- `--trainer`: Framework to use (sb3, rllib, sf)
- `--env_path`: Path to the Godot executable
- `--viz`: Whether to show visualization
- `--speedup`: Factor to speed up physics simulation
- `--experiment_dir` and `--experiment_name`: For logging and checkpoints

Sources:
- [godot_rl/main.py:58-94]()

## Action Space Processing

The `ActionSpaceProcessor` handles the conversion between different action space formats, which is crucial for compatibility between Godot and various RL frameworks.

```mermaid
classDiagram
    class ActionSpaceProcessor {
        -_original_action_space: gym.spaces.Tuple
        -_convert: bool
        -_all_actions_discrete: bool
        -_only_one_action_space: bool
        -converted_action_space: gym.Space
        +action_space: gym.Space
        +to_original_dist(action): List
    }
```

Key functionalities include:
- Converting tuple action spaces to Box spaces for frameworks that require it
- Converting discrete actions to/from continuous representations
- Handling mixed action types (discrete and continuous)

Sources:
- [godot_rl/core/utils.py:31-133]()

## Data Flow Architecture

The following diagram illustrates the complete data flow during the reinforcement learning training process:

```mermaid
flowchart TD
    subgraph "Godot Game Environment"
        Game["Game Scene"]
        AIController["AIController3D\nNode"]
        
        Game --> |"Physics Update"| AIController
        AIController --> |"Apply Action"| Game
    end
    
    subgraph "GodotEnv Interface"
        Socket["TCP Socket"]
        GodotEnv["GodotEnv Class"]
        ActionProcessor["ActionSpaceProcessor"]
        
        Socket <--> |"JSON Messages"| GodotEnv
        GodotEnv <--> |"Action Conversion"| ActionProcessor
    end
    
    subgraph "RL Framework"
        Wrapper["Framework Wrapper"]
        RLAlgorithm["RL Algorithm\n(PPO, SAC, etc.)"]
        
        Wrapper <--> RLAlgorithm
    end
    
    AIController <--> Socket
    GodotEnv <--> Wrapper
```

Sources:
- [godot_rl/core/godot_env.py:174-224]()
- [godot_rl/core/godot_env.py:434-494]()
- [godot_rl/wrappers/stable_baselines_wrapper.py:57-90]()

## Multi-Agent Support

Godot RL Agents supports training multiple agents within a single environment:

- The `GodotEnv` class tracks the number of agents through `num_envs`
- Action and observation spaces are managed separately for each agent
- Allows for different agent policies using the `agent_policy_names` attribute

```mermaid
flowchart TD
    subgraph "Godot Environment"
        Env["Godot Game Scene"]
        Agent1["AIController3D #1"]
        Agent2["AIController3D #2"]
        AgentN["AIController3D #N"]
        
        Env --- Agent1
        Env --- Agent2
        Env --- AgentN
    end
    
    subgraph "GodotEnv Interface"
        GodotEnv["GodotEnv Class"]
        ObsSpaces["observation_spaces[0...N]"]
        ActionSpaces["action_spaces[0...N]"]
        
        GodotEnv --- ObsSpaces
        GodotEnv --- ActionSpaces
    end
    
    subgraph "RL Framework"
        RLlibMultiAgent["RLlib Multi-Agent"]
    end
    
    Agent1 ---|"Obs/Action for Agent #1"| GodotEnv
    Agent2 ---|"Obs/Action for Agent #2"| GodotEnv
    AgentN ---|"Obs/Action for Agent #N"| GodotEnv
    
    GodotEnv --- RLlibMultiAgent
```

Sources:
- [godot_rl/core/godot_env.py:72-92]()
- [godot_rl/core/godot_env.py:358-426]()

## Summary

The core architecture of Godot RL Agents is built around the `GodotEnv` class, which serves as the bridge between Godot game environments and Python-based reinforcement learning frameworks. The system uses TCP/IP socket communication to exchange actions, observations, and rewards between the two environments.

Framework-specific wrappers extend the functionality of `GodotEnv` to ensure compatibility with different RL libraries, while the `ActionSpaceProcessor` handles the conversion of different action space formats to ensure seamless integration.

This architecture allows game developers to create custom environments in Godot and train reinforcement learning agents using established Python frameworks, combining the strengths of both ecosystems.

---

# Page: GodotEnv Class

# GodotEnv Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)
- [tests/benchmark_env.py](tests/benchmark_env.py)
- [tests/test_call_method.py](tests/test_call_method.py)
- [tests/test_godot_env.py](tests/test_godot_env.py)

</details>



The `GodotEnv` class is the core communication layer that bridges Python RL frameworks with Godot game environments. It establishes and manages TCP socket connections, handles environment lifecycle operations (initialization, reset, step, close), and exchanges environment configuration data (observation/action spaces). This class serves as the foundation upon which framework-specific wrappers are built.

For details on the JSON-based communication protocol, see [Communication Protocol](#2.2). For action space conversion logic, see [Action Space Processing](#2.3). For framework-specific adaptations, see [Framework Wrapper Architecture](#2.4).

## Overview

**Class Architecture and Role**

```mermaid
graph TB
    subgraph "Python Training Environment"
        Wrappers["Framework Wrappers<br/>StableBaselinesGodotEnv<br/>RayVectorGodotEnv<br/>SampleFactoryEnvWrapper<br/>CleanRLGodotEnv"]
        
        GodotEnv["GodotEnv<br/>godot_rl/core/godot_env.py"]
        
        ActionProc["ActionSpaceProcessor<br/>convert_action_space"]
        Utils["Utility Functions<br/>lod_to_dol<br/>convert_macos_path"]
        
        Wrappers --> GodotEnv
        GodotEnv --> ActionProc
        GodotEnv --> Utils
    end
    
    subgraph "Network Layer"
        Socket["TCP Socket<br/>port: DEFAULT_PORT + offset<br/>connection attribute"]
    end
    
    subgraph "Godot Process"
        SyncNode["Sync Node<br/>Communication Hub"]
        AIControllers["AIController Instances<br/>num_envs agents"]
    end
    
    GodotEnv <--> Socket
    Socket <--> SyncNode
    SyncNode <--> AIControllers
    
    subgraph "Process Management"
        Subprocess["subprocess.Popen<br/>proc attribute<br/>launched via _launch_env"]
    end
    
    GodotEnv --> Subprocess
    Subprocess --> SyncNode
```

**Sources**: [godot_rl/core/godot_env.py:1-517]()

The `GodotEnv` class is located at [godot_rl/core/godot_env.py:18]() and provides:
- TCP socket server initialization and management
- Godot executable launching with platform-specific handling
- Environment lifecycle management (reset, step, close)
- Multi-agent coordination (handling multiple `AIController` instances)
- Observation/action space registration and conversion
- Version compatibility checking via handshake

## Initialization

**Initialization Parameters**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env_path` | `str` | `None` | Path to Godot binary. Set to `None` for in-editor training, `"debug"` to skip launching. Platform suffix (`.x86_64`, `.app`, `.exe`) is automatically appended. |
| `port` | `int` | `11008` | TCP port for socket communication. Use different ports for parallel environments. |
| `show_window` | `bool` | `False` | Whether to display the Godot window. When `False`, runs with `--disable-render-loop --headless`. |
| `seed` | `int` | `0` | Random seed passed to Godot via `--env_seed={seed}`. |
| `framerate` | `Optional[int]` | `None` | Target framerate via `--fixed-fps {framerate}`. Lower values speed up simulation. |
| `action_repeat` | `Optional[int]` | `None` | Number of frames to repeat each action via `--action_repeat={action_repeat}`. |
| `speedup` | `Optional[int]` | `None` | Physics speedup factor via `--speedup={speedup}`. |
| `convert_action_space` | `bool` | `False` | Enable `ActionSpaceProcessor` to flatten `Tuple`/`Dict` action spaces to single `Box` or `MultiDiscrete`. |
| `**kwargs` | dict | - | Additional CLI arguments passed to Godot executable as `--key=value`. |

**Sources**: [godot_rl/core/godot_env.py:24-48]()

**Initialization Flow**

```mermaid
sequenceDiagram
    participant User
    participant GodotEnv["GodotEnv.__init__"]
    participant Platform["_set_platform_suffix<br/>check_platform"]
    participant Launch["_launch_env"]
    participant Server["_start_server"]
    participant Handshake["_handshake"]
    participant EnvInfo["_get_env_info"]
    participant ASP["ActionSpaceProcessor"]
    
    User->>GodotEnv: GodotEnv(env_path, port, ...)
    
    alt env_path provided and not "debug"
        GodotEnv->>Platform: Add .x86_64/.app/.exe suffix
        Platform-->>GodotEnv: platform-specific path
        GodotEnv->>Launch: subprocess.Popen with args
        Note over Launch: --port, --env_seed,<br/>--disable-render-loop,<br/>--fixed-fps, etc.
        Launch-->>GodotEnv: proc (subprocess)
    else env_path is None
        Note over GodotEnv: In-editor training mode<br/>User must press PLAY
    end
    
    GodotEnv->>Server: socket.bind(address, port)
    Server->>Server: sock.listen(1)
    Server->>Server: sock.accept()
    Server-->>GodotEnv: connection
    
    GodotEnv->>Handshake: Send version info
    Note over Handshake: type: "handshake"<br/>major_version: "0"<br/>minor_version: "7"
    
    GodotEnv->>EnvInfo: Request env configuration
    EnvInfo->>EnvInfo: Parse action_spaces list
    EnvInfo->>EnvInfo: Parse observation_spaces list
    EnvInfo->>EnvInfo: Parse agent_policy_names
    EnvInfo-->>GodotEnv: num_envs, spaces, policy names
    
    GodotEnv->>ASP: ActionSpaceProcessor(tuple_action_spaces[0])
    ASP-->>GodotEnv: action_space_processor
    
    GodotEnv->>GodotEnv: atexit.register(_close)
    GodotEnv-->>User: Initialized GodotEnv instance
```

**Sources**: [godot_rl/core/godot_env.py:24-95](), [godot_rl/core/godot_env.py:294-352](), [godot_rl/core/godot_env.py:362-431]()

Key initialization sequence:
1. **Platform suffix handling** [godot_rl/core/godot_env.py:97-114](): Automatically appends `.x86_64` (Linux), `.app` (macOS), or `.exe` (Windows).
2. **Process launching** [godot_rl/core/godot_env.py:294-329](): Uses `subprocess.Popen` with CLI arguments for framerate, seed, speedup, etc.
3. **TCP server creation** [godot_rl/core/godot_env.py:331-351](): Binds to `127.0.0.1` (default) or `0.0.0.0` (if `host_binding=True`), accepts single connection with 60-second timeout.
4. **Handshake** [godot_rl/core/godot_env.py:353-360](): Exchanges version numbers (`MAJOR_VERSION="0"`, `MINOR_VERSION="7"`).
5. **Environment info exchange** [godot_rl/core/godot_env.py:362-431](): Retrieves `num_envs`, action/observation spaces per agent, and policy names.
6. **Exit handler registration** [godot_rl/core/godot_env.py:95](): Ensures `close()` is called on program termination.

## Lifecycle Management

**Reset Method**

```mermaid
graph LR
    User["User/Wrapper"] -->|"reset(seed=None)"| GodotEnv["GodotEnv.reset()"]
    GodotEnv -->|"JSON: {type: 'reset'}"| Socket["_send_as_json"]
    Socket --> Godot["Godot Sync Node"]
    Godot -->|"JSON: {type: 'reset', obs: [...]}"| RecvJSON["_get_json_dict()"]
    RecvJSON --> ProcessObs["_process_obs()<br/>Decode 2D hex images"]
    ProcessObs --> Return["(obs, info)<br/>obs: list of dicts<br/>info: list of empty dicts"]
    Return --> User
```

**Sources**: [godot_rl/core/godot_env.py:243-258]()

The `reset()` method [godot_rl/core/godot_env.py:243-258]():
- Sends `{"type": "reset"}` message to Godot
- Receives initial observations from all agents
- Processes 2D observations (hex-encoded images) via `_process_obs()` [godot_rl/core/godot_env.py:226-241]()
- Returns `(obs, info)` where `obs` is a list of dictionaries (one per agent) and `info` is a list of empty dictionaries

**Step Method**

```mermaid
graph TB
    User["User/Wrapper"] -->|"step(action, order_ij=False)"| Step["GodotEnv.step()"]
    Step --> Send["step_send(action, order_ij)"]
    Step --> Recv["step_recv()"]
    
    Send --> ASP["action_space_processor<br/>.to_original_dist(action)"]
    ASP --> FromNumpy["from_numpy()<br/>Convert to list of dicts"]
    FromNumpy --> SendJSON["_send_as_json()<br/>{type: 'action', action: [...]}"]
    
    SendJSON --> Godot["Godot Sync Node"]
    Godot --> RecvJSON["_get_json_dict()"]
    RecvJSON --> ProcessObs["_process_obs()<br/>Decode 2D hex images"]
    ProcessObs --> Return["(obs, reward, term, trunc, info)<br/>term=trunc=done (legacy)"]
    
    Return --> User
```

**Sources**: [godot_rl/core/godot_env.py:175-224]()

The `step()` method consists of two parts:

**`step_send(action, order_ij)`** [godot_rl/core/godot_env.py:189-203]():
- Converts actions via `ActionSpaceProcessor.to_original_dist()` [godot_rl/core/godot_env.py:197]()
- Transforms to JSON-compatible format using `from_numpy()` [godot_rl/core/godot_env.py:146-173]()
- Handles `order_ij` flag for action ordering (environment-major vs agent-major indexing)
- Sends `{"type": "action", "action": [...]}` message

**`step_recv()`** [godot_rl/core/godot_env.py:205-224]():
- Receives `{"obs": [...], "reward": [...], "done": [...], "info": [...]}` response
- Processes observations via `_process_obs()` to decode hex-encoded 2D images [godot_rl/core/godot_env.py:236-240]()
- Returns `(obs, reward, term, trunc, info)` where `term` and `trunc` are currently identical (legacy API)

The split `step_send`/`step_recv` design enables asynchronous communication patterns used by some wrappers.

**Close Method**

```mermaid
graph LR
    User["User/Wrapper"] -->|"close()"| Close["GodotEnv.close()"]
    Close -->|"JSON: {type: 'close'}"| Send["_send_as_json"]
    Send --> Wait["time.sleep(1.0)"]
    Wait --> SocketClose["connection.close()"]
    SocketClose --> Unregister["atexit.unregister(_close)"]
```

**Sources**: [godot_rl/core/godot_env.py:270-281]()

The `close()` method [godot_rl/core/godot_env.py:270-281]():
- Sends `{"type": "close"}` message to Godot, signaling graceful shutdown
- Waits 1 second for Godot to process the message
- Closes TCP socket connection
- Unregisters the `atexit` cleanup handler

An internal `_close()` method [godot_rl/core/godot_env.py:290-292]() is registered via `atexit` to ensure cleanup even on unclean exits.

## Environment Information Exchange

**Space Configuration Retrieval**

```mermaid
sequenceDiagram
    participant GodotEnv["GodotEnv._get_env_info"]
    participant Socket["Socket Communication"]
    participant Godot["Godot Sync Node"]
    
    GodotEnv->>Socket: Send {type: "env_info"}
    Socket->>Godot: TCP JSON message
    Godot->>Godot: Collect from AIControllers:<br/>- get_action_space()<br/>- get_obs_space()
    Godot->>Socket: Return configuration
    Socket->>GodotEnv: Receive JSON dict
    
    GodotEnv->>GodotEnv: Parse n_agents (num_envs)
    
    Note over GodotEnv: Action Space Processing
    loop For each agent
        GodotEnv->>GodotEnv: Parse action_space dict
        alt action_type == "discrete"
            GodotEnv->>GodotEnv: spaces.Discrete(size)
        else action_type == "continuous"
            GodotEnv->>GodotEnv: spaces.Box(-1, 1, shape=(size,))
        end
        GodotEnv->>GodotEnv: Store in action_spaces[i]
    end
    
    Note over GodotEnv: Observation Space Processing
    loop For each agent
        GodotEnv->>GodotEnv: Parse observation_space dict
        alt space == "box"
            alt "2d" in key
                GodotEnv->>GodotEnv: spaces.Box(0, 255, dtype=uint8)
            else
                GodotEnv->>GodotEnv: spaces.Box(low, high, dtype=float32)
            end
        else space == "discrete"
            GodotEnv->>GodotEnv: spaces.Discrete(size)
        end
        GodotEnv->>GodotEnv: Store in observation_spaces[i]
    end
    
    GodotEnv->>GodotEnv: Parse agent_policy_names<br/>(default: "shared_policy")
```

**Sources**: [godot_rl/core/godot_env.py:362-431]()

The `_get_env_info()` method [godot_rl/core/godot_env.py:362-431]() exchanges environment configuration:

**Request Format**:
```json
{"type": "env_info"}
```

**Response Format** (from Godot):
```json
{
  "type": "env_info",
  "n_agents": 16,
  "action_space": [
    {"move": {"action_type": "continuous", "size": 2}},
    ...
  ],
  "observation_space": [
    {
      "obs": {"space": "box", "size": [4], "low": -1.0, "high": 1.0},
      "sensor_2d": {"space": "box", "size": [64, 64, 3]}
    },
    ...
  ],
  "agent_policy_names": ["policy_0", "policy_1", ...]
}
```

**Action Space Parsing** [godot_rl/core/godot_env.py:383-395]():
- Each agent's action space is a dictionary of named actions
- `"discrete"` → `spaces.Discrete(size)`
- `"continuous"` → `spaces.Box(-1.0, 1.0, shape=(size,))`
- Stored as `spaces.Dict` with ordered keys to preserve action order

**Observation Space Parsing** [godot_rl/core/godot_env.py:404-427]():
- Each agent's observation space is a dictionary of named observations
- `"box"` with `"2d"` in key name → `spaces.Box(0, 255, dtype=np.uint8)` for images
- `"box"` otherwise → `spaces.Box(low, high, dtype=np.float32)` with optional custom bounds
- `"discrete"` → `spaces.Discrete(size)`
- Stored as `spaces.Dict`

**Backward Compatibility** [godot_rl/core/godot_env.py:380-382, 401-402](): Older Godot plugin versions send single dictionaries instead of lists; these are replicated across all agents for compatibility.

**Policy Names** [godot_rl/core/godot_env.py:431](): Used for multi-policy training; defaults to `"shared_policy"` if not provided by Godot.

## Multi-Agent Support

**Multi-Agent Architecture**

```mermaid
graph TB
    subgraph "Single Godot Process"
        SyncNode["Sync Node"]
        AI1["AIController 1"]
        AI2["AIController 2"]
        AIN["AIController N"]
        
        SyncNode --> AI1
        SyncNode --> AI2
        SyncNode --> AIN
    end
    
    subgraph "GodotEnv Instance"
        NumEnvs["num_envs = N<br/>(number of AIControllers)"]
        
        ObsSpaces["observation_spaces: List[spaces.Dict]<br/>observation_space: spaces.Dict<br/>(first agent's space)"]
        
        ActionSpaces["action_spaces: List[spaces.Dict]<br/>tuple_action_spaces: List[spaces.Tuple]<br/>action_space: processed space"]
        
        PolicyNames["agent_policy_names: List[str]<br/>(per-agent policy identifiers)"]
    end
    
    SyncNode <-->|"Lists of obs/rewards/dones"| NumEnvs
    ObsSpaces --> NumEnvs
    ActionSpaces --> NumEnvs
    PolicyNames --> NumEnvs
```

**Sources**: [godot_rl/core/godot_env.py:71-93](), [godot_rl/core/godot_env.py:370-431]()

**Multi-Agent Attributes**:

| Attribute | Type | Description |
|-----------|------|-------------|
| `num_envs` | `int` | Number of `AIController` instances in the Godot process. Retrieved from `n_agents` field in env_info response. |
| `observation_spaces` | `List[spaces.Dict]` | List of observation spaces, one per agent. Each is a dictionary of named observations. |
| `observation_space` | `spaces.Dict` | Single-agent observation space (first agent's space) for backward compatibility. |
| `action_spaces` | `List[spaces.Dict]` | List of action spaces, one per agent. Each is an ordered dictionary of named actions. |
| `tuple_action_spaces` | `List[spaces.Tuple]` | Tuple version of action spaces required by Sample Factory. |
| `action_space` | `spaces.Space` | Processed action space from `ActionSpaceProcessor` (first agent's space). |
| `agent_policy_names` | `List[str]` | Policy identifiers for each agent, used in multi-policy training scenarios. |

**Sources**: [godot_rl/core/godot_env.py:71-93](), [godot_rl/core/godot_env.py:370-431]()

**Data Format Conventions**:

The `step()` and `reset()` methods return data in **list-of-dictionaries** format:
```python
obs = [
    {"obs": [1, 2, 3, 4], "sensor_2d": np.array([...])},  # Agent 0
    {"obs": [5, 6, 7, 8], "sensor_2d": np.array([...])},  # Agent 1
    # ... num_envs entries
]
```

The `from_numpy()` method [godot_rl/core/godot_env.py:146-173]() handles action conversion with `order_ij` flag:
- `order_ij=False` (default): Actions indexed as `action[action_head_idx][agent_idx]` (agent-major)
- `order_ij=True`: Actions indexed as `action[agent_idx][action_head_idx]` (environment-major)

Different frameworks use different indexing conventions, requiring this flexibility.

## Platform Support

**Platform-Specific Handling**

| Platform | Suffix | Binary Type | Handled By |
|----------|--------|-------------|------------|
| Linux (`linux`, `linux2`) | `.x86_64` | ELF executable | [godot_rl/core/godot_env.py:126-130]() |
| macOS (`darwin`) | `.app` | Application bundle | [godot_rl/core/godot_env.py:131-135](), [godot_rl/core/utils.py:16-28]() |
| Windows (`win32`) | `.exe` | Windows executable | [godot_rl/core/godot_env.py:136-140]() |

**Sources**: [godot_rl/core/godot_env.py:97-144](), [godot_rl/core/utils.py:16-28]()

**Suffix Application** [godot_rl/core/godot_env.py:97-114](): The `_set_platform_suffix()` method automatically appends the correct suffix based on `sys.platform`, so users can provide paths without extensions (e.g., `"build/MyGame"` → `"build/MyGame.x86_64"` on Linux).

**macOS Special Handling** [godot_rl/core/utils.py:16-28](): macOS `.app` bundles contain the actual binary at `MyGame.app/Contents/MacOS/MyGame`. The `convert_macos_path()` utility converts the user-provided `.app` path to the internal binary path before launching via `subprocess.Popen`.

**Platform Validation** [godot_rl/core/godot_env.py:116-144](): The `check_platform()` method asserts that:
- The file suffix matches the current platform
- The file exists at the specified path

## Key Methods Reference

| Method | Return Type | Description |
|--------|-------------|-------------|
| `__init__(env_path, port, show_window, seed, ...)` | `None` | Initializes environment, launches Godot process (if path provided), establishes TCP connection, and retrieves environment configuration. |
| `reset(seed=None)` | `(List[dict], List[dict])` | Resets environment and returns initial observations and info dictionaries for all agents. |
| `step(action, order_ij=False)` | `(List[dict], List[float], List[bool], List[bool], List[dict])` | Executes actions and returns observations, rewards, terminations, truncations, and info. Combines `step_send()` and `step_recv()`. |
| `step_send(action, order_ij=False)` | `None` | Sends actions to Godot without waiting for response. Used for asynchronous communication. |
| `step_recv()` | `(List[dict], List[float], List[bool], List[bool], List[dict])` | Receives step response from Godot. Used for asynchronous communication. |
| `close()` | `None` | Sends close message to Godot, waits 1 second, closes socket, and unregisters exit handler. |
| `call(method)` | `Any` | Calls a remote method in Godot and returns the result. Used for custom environment queries. |
| `from_numpy(action, order_ij)` | `List[dict]` | Converts numpy action arrays to JSON-compatible list of dictionaries, handling `order_ij` indexing. |
| `_process_obs(response_obs)` | `dict` | Decodes hex-encoded 2D observations (images) back to numpy arrays. |
| `_launch_env(env_path, port, ...)` | `None` | Launches Godot executable via `subprocess.Popen` with CLI arguments. |
| `_start_server()` | `socket.socket` | Creates TCP server socket, binds to port, and accepts single connection. |
| `_handshake()` | `None` | Exchanges version information with Godot for compatibility checking. |
| `_get_env_info()` | `None` | Retrieves and parses environment configuration (spaces, agent count, policy names). |
| `_send_as_json(dictionary)` | `None` | Serializes dictionary to JSON and sends via TCP socket with length prefix. |
| `_get_json_dict()` | `dict` | Receives length-prefixed JSON message from socket and deserializes to dictionary. |
| `_send_string(string)` | `None` | Sends string with 4-byte little-endian length prefix. |
| `_get_data()` | `str` | Receives length-prefixed string from socket, handling socket timeout. |
| `_set_platform_suffix(env_path)` | `str` | Appends platform-specific suffix to environment path. |
| `check_platform(filename)` | `None` | Validates that file exists and has correct suffix for platform. |
| `_close()` | `None` | Internal cleanup method registered with `atexit` for unclean exits. |

**Sources**: [godot_rl/core/godot_env.py:1-517]()

## Key Properties and Attributes

**Properties**:

| Property | Type | Description |
|----------|------|-------------|
| `observation_space` | `spaces.Dict` | Single-agent observation space (first agent's space from `observation_spaces[0]`). Used by single-agent frameworks. |
| `action_space` | `spaces.Space` | Processed action space from `ActionSpaceProcessor`. May be flattened to `Box` or `MultiDiscrete` if `convert_action_space=True`. |
| `num_envs` | `int` | Number of `AIController` instances (agents) in the Godot process. Retrieved during initialization. |

**Sources**: [godot_rl/core/godot_env.py:81, 283-288, 122]()

**Instance Attributes**:

| Attribute | Type | Description |
|-----------|------|-------------|
| `proc` | `subprocess.Popen` or `None` | Godot process handle. `None` if using in-editor training or debug mode. |
| `port` | `int` | TCP port number for socket communication. |
| `host_binding` | `bool` | If `True`, binds to `0.0.0.0` instead of `127.0.0.1` for remote connections. |
| `connection` | `socket.socket` | TCP socket connection to Godot. |
| `observation_spaces` | `List[spaces.Dict]` | List of observation spaces, one per agent. |
| `action_spaces` | `List[spaces.Dict]` | List of ordered action space dictionaries, one per agent. |
| `tuple_action_spaces` | `List[spaces.Tuple]` | Tuple version of action spaces for Sample Factory compatibility. |
| `action_space_processor` | `ActionSpaceProcessor` | Handles action space conversion when `convert_action_space=True`. |
| `agent_policy_names` | `List[str]` | Policy identifiers for multi-policy training scenarios. |

**Sources**: [godot_rl/core/godot_env.py:50-93]()

**Class Constants**:

| Constant | Value | Description |
|----------|-------|-------------|
| `MAJOR_VERSION` | `"0"` | Major version for handshake compatibility checking. |
| `MINOR_VERSION` | `"7"` | Minor version for handshake compatibility checking. |
| `DEFAULT_PORT` | `11008` | Default TCP port for first environment instance. |
| `DEFAULT_TIMEOUT` | `60` | Socket timeout in seconds for accepting connections. |

**Sources**: [godot_rl/core/godot_env.py:19-22]()

## Usage Examples

**Basic Single Environment**:

```python
from godot_rl.core.godot_env import GodotEnv

# In-editor training (manual PLAY press required)
env = GodotEnv()

# Or with exported executable
env = GodotEnv(
    env_path="build/MyGame",  # .x86_64/.app/.exe added automatically
    port=11008,
    show_window=True,
    seed=42,
    framerate=60,
    speedup=4
)

obs, info = env.reset()
for _ in range(1000):
    actions = [env.action_space.sample() for _ in range(env.num_envs)]
    obs, rewards, terms, truncs, info = env.step(actions)
    
env.close()
```

**Sources**: [godot_rl/core/godot_env.py:502-517](), [examples/stable_baselines3_example.py:160-163]()

**Multiple Parallel Environments**:

```python
# Launch 4 separate Godot processes on different ports
envs = [
    GodotEnv(env_path="build/MyGame", port=11008 + i, seed=i)
    for i in range(4)
]

# Training loop
for env in envs:
    obs, info = env.reset()

for _ in range(1000):
    for env in envs:
        actions = [env.action_space.sample() for _ in range(env.num_envs)]
        obs, rewards, terms, truncs, info = env.step(actions)

for env in envs:
    env.close()
```

**Sources**: [godot_rl/wrappers/stable_baselines_wrapper.py:29-38]()

**Custom CLI Arguments**:

```python
# Pass custom arguments to Godot via **kwargs
env = GodotEnv(
    env_path="build/MyGame",
    port=11008,
    difficulty="hard",  # Becomes --difficulty=hard
    max_enemies=10,     # Becomes --max_enemies=10
)
```

**Sources**: [godot_rl/core/godot_env.py:321-323]()

---

# Page: Communication Protocol

# Communication Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)

</details>



This page details the TCP socket-based JSON protocol used for communication between Python and Godot in the Godot RL Agents framework. The protocol enables bidirectional exchange of observations, actions, rewards, and control messages over a TCP connection with JSON-serialized payloads.

The core communication is implemented in the `GodotEnv` class on the Python side and the `Sync` node on the Godot side. For information about how framework wrappers build on top of this protocol, see page 2.4.
</thinking>

## Overview

The communication protocol uses TCP sockets with JSON-formatted messages. Python acts as the server (listening on a port), and the Godot game acts as the client (connecting to that port). Each message consists of a 4-byte little-endian length header followed by a UTF-8 encoded JSON payload.

Sources: [godot_rl/core/godot_env.py:18-23](), [godot_rl/core/godot_env.py:331-351]()

## TCP Connection Establishment

### Port Configuration

The default port is `11008`, defined in `GodotEnv.DEFAULT_PORT`. When running multiple parallel environments, each instance uses a different port (e.g., 11008, 11009, 11010). The port can be configured via the `port` parameter in `GodotEnv.__init__()` or passed as a command-line argument `--port` to the Godot executable.

**Title: TCP Socket Initialization in GodotEnv**
```mermaid
graph TB
    init["GodotEnv.__init__()"]
    launch["_launch_env()"]
    start["_start_server()"]
    socket["socket.socket()"]
    bind["sock.bind()"]
    listen["sock.listen(1)"]
    accept["sock.accept()"]
    conn["self.connection"]
    
    init --> launch
    init --> start
    launch -->|"subprocess.Popen()"| godot["Godot Process"]
    start --> socket
    socket --> bind
    bind -->|"'127.0.0.1' or '0.0.0.0'"| listen
    listen --> accept
    accept -->|"Block until connection"| conn
    godot -->|"TCP connect"| accept
```

Sources: [godot_rl/core/godot_env.py:18-72](), [godot_rl/core/godot_env.py:331-351]()

### Server Initialization Process

The `_start_server()` method performs the following steps:

1. Creates a TCP socket with `socket.AF_INET` and `socket.SOCK_STREAM`
2. Sets `SO_REUSEADDR` to allow port reuse
3. Binds to `127.0.0.1` (localhost) by default, or `0.0.0.0` if `host_binding=True`
4. Calls `listen(1)` to accept one connection
5. Sets timeout to `GodotEnv.DEFAULT_TIMEOUT` (60 seconds)
6. Blocks on `accept()` until Godot connects
7. Returns the connection object stored in `self.connection`

Sources: [godot_rl/core/godot_env.py:331-351]()

### Godot Client Connection

When launched, the Godot executable receives the `--port` argument and the Sync node initiates a TCP connection to `127.0.0.1:<port>`. The connection is established during `GodotEnv.__init__()` before the handshake begins.

Sources: [godot_rl/core/godot_env.py:294-329]()

## Message Format

### Wire Format

Each message on the wire consists of two parts:

1. **Length header**: 4 bytes (little-endian integer) indicating the byte length of the JSON payload
2. **JSON payload**: UTF-8 encoded JSON string

**Title: Message Wire Format**
```mermaid
graph LR
    msg["TCP Message"]
    header["Bytes 0-3:<br/>Length Header<br/>(little-endian int32)"]
    payload["Bytes 4 to (4+length):<br/>JSON Payload<br/>(UTF-8 string)"]
    
    msg --> header
    msg --> payload
```

Sources: [godot_rl/core/godot_env.py:494-496](), [godot_rl/core/godot_env.py:462-489]()

### Sending Messages

The `_send_string()` method encodes messages:

```python
def _send_string(self, string):
    message = len(string).to_bytes(4, "little") + bytes(string.encode())
    self.connection.sendall(message)
```

The `_send_as_json()` method converts Python dictionaries to JSON and calls `_send_string()`:

```python
def _send_as_json(self, dictionary):
    message_json = json.dumps(dictionary)
    self._send_string(message_json)
```

Sources: [godot_rl/core/godot_env.py:440-442](), [godot_rl/core/godot_env.py:494-496]()

### Receiving Messages

The `_get_data()` method reads messages in two stages:

1. Read exactly 4 bytes and convert from little-endian to get the payload length
2. Read exactly `length` bytes and decode as UTF-8

The method handles partial reads by looping until all bytes are received:

```python
def _get_data(self):
    try:
        # Read 4-byte length header
        string_size_bytes: bytearray = bytearray()
        received_length: int = 0
        length: int = 4
        
        while received_length < length:
            data = self.connection.recv(length - received_length)
            received_length += len(data)
            string_size_bytes.extend(data)
        
        length = int.from_bytes(string_size_bytes, "little")
        
        # Read JSON payload
        string_bytes: bytearray = bytearray()
        received_length = 0
        
        while received_length < length:
            data = self.connection.recv(length - received_length)
            received_length += len(data)
            string_bytes.extend(data)
        
        string: str = string_bytes.decode()
        return string
    except socket.timeout as e:
        print("env timed out", e)
    return None
```

The `_get_json_dict()` method calls `_get_data()` and parses the JSON:

```python
def _get_json_dict(self):
    data = self._get_data()
    return json.loads(data)
```

Sources: [godot_rl/core/godot_env.py:462-492](), [godot_rl/core/godot_env.py:444-446]()

## Message Types

The protocol defines six message types identified by the `"type"` field in the JSON payload.

| Message Type | Direction | Method | Purpose | Response Required |
|--------------|-----------|--------|---------|-------------------|
| `handshake` | Python → Godot | `_handshake()` | Protocol version verification | No |
| `env_info` | Python → Godot<br>Godot → Python | `_get_env_info()` | Request/provide action and observation spaces | Yes |
| `action` | Python → Godot<br>Godot → Python | `step_send()`<br>`step_recv()` | Send actions, receive obs/reward/done | Yes |
| `reset` | Python → Godot<br>Godot → Python | `reset()` | Reset environment, receive initial observation | Yes |
| `call` | Python → Godot<br>Godot → Python | `call()` | Invoke custom Godot method | Yes |
| `close` | Python → Godot | `close()` | Terminate connection | No |

Sources: [godot_rl/core/godot_env.py:353-360](), [godot_rl/core/godot_env.py:362-431](), [godot_rl/core/godot_env.py:175-224](), [godot_rl/core/godot_env.py:243-258](), [godot_rl/core/godot_env.py:260-268](), [godot_rl/core/godot_env.py:270-281]()

### Message Payloads

#### Handshake Message

Sent by `_handshake()` immediately after connection:

```json
{
  "type": "handshake",
  "major_version": "0",
  "minor_version": "7"
}
```

Godot verifies the versions match. No response is sent.

Sources: [godot_rl/core/godot_env.py:353-360]()

#### Environment Info Request

Sent by `_get_env_info()` to query environment configuration:

```json
{
  "type": "env_info"
}
```

Godot responds with:

```json
{
  "type": "env_info",
  "n_agents": 2,
  "action_space": [
    {
      "move": {"action_type": "continuous", "size": 2},
      "jump": {"action_type": "discrete", "size": 2}
    },
    {
      "move": {"action_type": "continuous", "size": 2}
    }
  ],
  "observation_space": [
    {
      "obs": {"space": "box", "size": [8], "low": -1.0, "high": 1.0},
      "camera": {"space": "box", "size": [84, 84, 3]}
    },
    {
      "obs": {"space": "box", "size": [4]}
    }
  ],
  "agent_policy_names": ["policy_1", "policy_2"]
}
```

Key fields:
- `n_agents`: Number of `AIController` instances (agents per environment)
- `action_space`: List of action space definitions, one per agent
- `observation_space`: List of observation space definitions, one per agent
- `agent_policy_names`: Policy names for multi-policy training (optional, defaults to `"shared_policy"`)

For backward compatibility, if `action_space` or `observation_space` are single dicts instead of lists, they are replicated for all agents.

Sources: [godot_rl/core/godot_env.py:362-431]()

#### Action Message

Sent by `step_send()` to provide actions for all agents:

```json
{
  "type": "action",
  "action": [
    {"move": [0.5, -0.3], "jump": 1},
    {"move": [0.0, 1.0]}
  ]
}
```

The `action` field is a list of dictionaries, one per agent. Each dictionary maps action names to values (lists for continuous, integers for discrete). The conversion from framework action format to this structure is handled by `from_numpy()` and potentially by `ActionSpaceProcessor.to_original_dist()`.

Godot responds with:

```json
{
  "obs": [
    {"obs": [0.1, 0.2, ...], "camera": "a1b2c3..."},
    {"obs": [0.5, 0.6, ...]}
  ],
  "reward": [1.0, 0.5],
  "done": [false, true],
  "info": [{}, {"success": true}]
}
```

Key fields:
- `obs`: List of observation dictionaries, one per agent
- `reward`: List of float rewards, one per agent
- `done`: List of boolean done flags, one per agent
- `info`: List of info dictionaries, one per agent (optional, defaults to empty dicts)

2D observations (images) are hex-encoded strings and decoded by `_process_obs()`.

Sources: [godot_rl/core/godot_env.py:189-224]()

#### Reset Message

Sent by `reset()` to restart the environment:

```json
{
  "type": "reset"
}
```

Godot responds with:

```json
{
  "type": "reset",
  "obs": [
    {"obs": [0.0, 0.0, ...]},
    {"obs": [0.0, 0.0, ...]}
  ]
}
```

The `obs` field has the same structure as in action responses.

Sources: [godot_rl/core/godot_env.py:243-258]()

#### Call Message

Sent by `call()` to invoke custom methods on the Godot side:

```json
{
  "type": "call",
  "method": "get_custom_info"
}
```

Godot responds with:

```json
{
  "returns": <method_return_value>
}
```

This is used for custom environment queries beyond the standard protocol.

Sources: [godot_rl/core/godot_env.py:260-268]()

#### Close Message

Sent by `close()` to terminate the connection:

```json
{
  "type": "close"
}
```

No response is expected. The connection is closed after a 1-second delay.

Sources: [godot_rl/core/godot_env.py:270-281]()

## Protocol Lifecycle

**Title: Complete Protocol Lifecycle from Initialization to Termination**
```mermaid
sequenceDiagram
    participant Python as GodotEnv.__init__()
    participant Socket as TCP Socket
    participant Godot as Godot (Sync Node)
    
    Note over Python: Create instance
    Python->>Python: _launch_env() (if env_path provided)
    Python->>Socket: _start_server()
    Socket->>Socket: socket.bind()<br/>socket.listen(1)
    Note over Socket: Waiting for connection...
    
    Note over Godot: Game starts
    Godot->>Socket: TCP connect
    Socket->>Python: connection established
    
    Python->>Godot: _handshake()<br/>{"type": "handshake", ...}
    
    Python->>Godot: _get_env_info()<br/>{"type": "env_info"}
    Godot->>Python: {"type": "env_info", "n_agents": N, ...}
    Note over Python: Parse action_spaces,<br/>observation_spaces
    
    loop Training Loop
        Note over Python: RL algorithm generates actions
        Python->>Godot: step_send()<br/>{"type": "action", "action": [...]}
        Note over Godot: Execute physics step,<br/>compute rewards
        Godot->>Python: step_recv()<br/>{"obs": [...], "reward": [...], "done": [...]}
        Note over Python: _process_obs()<br/>(decode hex images)
        
        opt Episode Ended
            Python->>Godot: reset()<br/>{"type": "reset"}
            Godot->>Python: {"type": "reset", "obs": [...]}
        end
    end
    
    Python->>Godot: close()<br/>{"type": "close"}
    Note over Python: time.sleep(1.0)
    Python->>Socket: connection.close()
```

Sources: [godot_rl/core/godot_env.py:24-95](), [godot_rl/core/godot_env.py:331-431](), [godot_rl/core/godot_env.py:175-281]()

### Initialization Sequence

1. `GodotEnv.__init__()` is called
2. If `env_path` is provided, `_launch_env()` launches the Godot executable via `subprocess.Popen()` with command-line arguments
3. `_start_server()` creates a TCP server and blocks on `accept()`
4. Godot's Sync node connects to the port
5. `_handshake()` sends version information
6. `_get_env_info()` requests and parses action/observation spaces
7. `ActionSpaceProcessor` is initialized with the first agent's action space
8. `atexit.register(self._close)` registers cleanup handler

Sources: [godot_rl/core/godot_env.py:24-95]()

### Training Loop Sequence

1. RL algorithm calls `env.step(actions)`
2. `step()` calls `step_send()` then `step_recv()`
3. `step_send()` converts actions via `ActionSpaceProcessor.to_original_dist()` if needed, then calls `from_numpy()` to convert to JSON format, then sends via `_send_as_json()`
4. Godot executes one physics step and computes rewards
5. `step_recv()` calls `_get_json_dict()` to receive response
6. `_process_obs()` decodes hex-encoded 2D observations if present
7. Returns `(obs, reward, term, trunc, info)`

If an episode ends (`done[i] == True`), `reset()` must be called before the next step.

Sources: [godot_rl/core/godot_env.py:175-224](), [godot_rl/core/godot_env.py:226-241]()

### Cleanup Sequence

1. User interrupts training or training completes
2. `close()` is called explicitly or via `atexit` handler
3. Close message is sent: `{"type": "close"}`
4. Sleep for 1 second to allow message delivery
5. `connection.close()` closes the socket
6. `atexit.unregister(self._close)` prevents duplicate cleanup

Sources: [godot_rl/core/godot_env.py:270-292]()

## Data Encoding

### 2D Observation Encoding

Image observations (identified by keys containing `"2d"`) are hex-encoded by Godot to reduce message size. The `_process_obs()` method detects these and calls `_decode_2d_obs_from_string()` to convert them back to numpy arrays.

**Encoding process (Godot → Python):**
1. Godot converts image to byte array
2. Byte array is hex-encoded to a string (e.g., `"a1b2c3d4..."`)
3. String is included in observation dictionary

**Decoding process (Python):**
```python
@staticmethod
def _decode_2d_obs_from_string(hex_string, shape):
    return np.frombuffer(bytes.fromhex(hex_string), dtype=np.uint8).reshape(shape)
```

The `_process_obs()` method iterates through all observation keys and decodes any containing `"2d"`:

```python
def _process_obs(self, response_obs: dict):
    for k in response_obs[0].keys():
        if "2d" in k:
            for sub in response_obs:
                sub[k] = self._decode_2d_obs_from_string(sub[k], self.observation_space[k].shape)
    return response_obs
```

Sources: [godot_rl/core/godot_env.py:226-241](), [godot_rl/core/godot_env.py:433-438]()

### Action Conversion

The `from_numpy()` method converts numpy arrays from RL frameworks into the JSON format expected by Godot:

**Title: Action Conversion Pipeline**
```mermaid
graph LR
    rl["RL Framework<br/>(numpy arrays)"]
    asp["ActionSpaceProcessor<br/>.to_original_dist()"]
    fn["from_numpy()"]
    json["JSON Action List"]
    
    rl -->|"action array"| asp
    asp -->|"converted actions<br/>(if convert=True)"| fn
    fn -->|"List of dicts"| json
    json -->|"_send_as_json()"| godot["Godot"]
```

The method handles two action orderings via the `order_ij` parameter:
- `order_ij=False` (default): `action[action_key][agent_idx]`
- `order_ij=True`: `action[agent_idx][action_key]`

Different framework wrappers use different orderings:
- `StableBaselinesGodotEnv`: uses default (`order_ij=False`)
- `RayVectorGodotEnv`: uses `order_ij=True`
- `SampleFactoryEnvWrapper`: uses `order_ij=False` (batched) or `order_ij=True` (non-batched)

Sources: [godot_rl/core/godot_env.py:146-173](), [godot_rl/wrappers/stable_baselines_wrapper.py:69-70](), [godot_rl/wrappers/ray_wrapper.py:49](), [godot_rl/wrappers/sample_factory_wrapper.py:30-32](), [godot_rl/wrappers/sample_factory_wrapper.py:59-61]()

## Command-Line Arguments

When launching a Godot executable, `_launch_env()` builds a command with arguments:

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--port` | int | 11008 | TCP port to connect to |
| `--env_seed` | int | 0 | Random seed for environment |
| `--disable-render-loop` | flag | (if not show_window) | Disable rendering |
| `--headless` | flag | (if not show_window) | Run without display |
| `--fixed-fps` | int | None | Cap framerate |
| `--action_repeat` | int | None | Number of frames to repeat each action |
| `--speedup` | int | None | Physics speedup factor |
| `--<custom>` | any | N/A | Custom arguments via `**kwargs` |

Example command:
```bash
./MyGame.x86_64 --port=11008 --env_seed=0 --disable-render-loop --headless --speedup=8
```

Sources: [godot_rl/core/godot_env.py:294-329](), [examples/stable_baselines3_example.py:160-162]()

## Error Handling

### Socket Timeout

The connection has a timeout of `GodotEnv.DEFAULT_TIMEOUT` (60 seconds). If `_get_data()` times out, it prints an error and returns `None`:

```python
except socket.timeout as e:
    print("env timed out", e)
return None
```

Sources: [godot_rl/core/godot_env.py:490-492]()

### Cleanup on Exit

The `atexit` module ensures cleanup even if the program exits abnormally:

```python
# In __init__:
atexit.register(self._close)

# In _close:
def _close(self):
    print("exit was not clean, using atexit to close env")
    self.close()

# In close:
try:
    atexit.unregister(self._close)
except Exception as e:
    print("exception unregistering close method", e)
```

Sources: [godot_rl/core/godot_env.py:95](), [godot_rl/core/godot_env.py:290-292](), [godot_rl/core/godot_env.py:279-281]()

### Connection Errors

If the Godot process crashes or disconnects, subsequent socket operations will raise `ConnectionError` or `ConnectionResetError`. Training scripts typically catch these:

```python
try:
    model.learn(**learn_arguments)
except (KeyboardInterrupt, ConnectionError, ConnectionResetError):
    print("Training interrupted by user or a ConnectionError.")
```

Sources: [examples/stable_baselines3_example.py:220-228]()

## Multi-Agent Considerations

The protocol natively supports multiple agents (AIController instances) within a single Godot process. The `n_agents` field in the env_info response indicates how many agents exist, and all subsequent messages contain lists indexed by agent.

For true multi-agent RL (different policies per agent), see page 6.2 for details on policy naming and the `agent_policy_names` field.

Sources: [godot_rl/core/godot_env.py:370-371](), [godot_rl/core/godot_env.py:429-431]()

## Summary

The communication system in Godot RL Agents provides a robust and flexible mechanism for connecting reinforcement learning algorithms in Python with game environments in Godot. It uses a TCP/IP socket-based protocol with JSON messages to enable bidirectional data exchange, allowing actions to be sent to the game and observations to be returned to the learning algorithm. The system is designed to be compatible with various reinforcement learning frameworks through dedicated wrapper classes.

---

# Page: Action Space Processing

# Action Space Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/download_utils/from_hub.py](godot_rl/download_utils/from_hub.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/onnx/__init__.py](godot_rl/wrappers/onnx/__init__.py)
- [godot_rl/wrappers/onnx/stable_baselines_export.py](godot_rl/wrappers/onnx/stable_baselines_export.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)
- [scripts/get_all_examples_from_hub.sh](scripts/get_all_examples_from_hub.sh)
- [tests/fixtures/test_rllib.yaml](tests/fixtures/test_rllib.yaml)
- [tests/test_action_space_preprocessor.py](tests/test_action_space_preprocessor.py)
- [tests/test_rllib.py](tests/test_rllib.py)
- [tests/test_sample_factory.py](tests/test_sample_factory.py)
- [tests/test_sb3_onnx_export.py](tests/test_sb3_onnx_export.py)
- [tests/test_sb3_training.py](tests/test_sb3_training.py)

</details>



## Purpose and Scope

This document describes the `ActionSpaceProcessor` class and its role in converting between different action space representations. The processor enables RL frameworks that expect single, flat action spaces (e.g., Stable Baselines3, CleanRL) to work with Godot environments that may define complex, multi-headed action spaces using `Tuple` or `Dict` structures.

For information about how action spaces are defined in Godot environments, see [Defining Observation and Action Spaces](#4.3). For details on how actions flow through the system during training, see [Data Flow During Training Step](#2.2).

**Sources:** [godot_rl/core/utils.py:31-133](), [godot_rl/core/godot_env.py:83-89]()

---

## Why Action Space Conversion is Required

RL frameworks impose different constraints on action space representations:

| Framework | Action Space Constraint |
|-----------|------------------------|
| Stable Baselines3 | Single space only: `Box`, `Discrete`, or `MultiDiscrete` |
| CleanRL (PPO) | Single `Box` space for continuous control |
| CleanRL (DQN/PQN) | Single `Discrete` space |
| Sample Factory | Can handle `Dict` spaces but benefits from flattening |
| Ray RLlib | Most flexible; supports `Dict` and `Tuple` spaces |

However, Godot environments may naturally define actions as multiple separate heads. For example, a robot agent might have:
- `move_action`: `Box(-1, 1, shape=[2])` for X/Y velocity
- `rotate_action`: `Box(-1, 1, shape=[1])` for rotation
- `jump_action`: `Discrete(2)` for jump on/off

Without conversion, this `Tuple([Box(2), Box(1), Discrete(2)])` action space would be incompatible with most RL algorithms.

**Sources:** [godot_rl/core/utils.py:31-46](), [godot_rl/wrappers/stable_baselines_wrapper.py:49-55]()

---

## Initialization and Configuration

The `ActionSpaceProcessor` is instantiated within `GodotEnv` during initialization:

```python
# From godot_rl/core/godot_env.py:89
self.action_space_processor = ActionSpaceProcessor(self.tuple_action_spaces[0], convert_action_space)
```

### Constructor Parameters

```python
ActionSpaceProcessor(action_space: gym.spaces.Tuple, convert: bool)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `action_space` | `gym.spaces.Tuple` | The original tuple action space from Godot |
| `convert` | `bool` | Whether to perform flattening conversion |

The `convert` flag is controlled by the `convert_action_space` parameter in `GodotEnv.__init__()` [godot_rl/core/godot_env.py:33-47]().

### Wrapper-Specific Configuration

Different wrappers set `convert_action_space` differently:

```python
# StableBaselinesGodotEnv always enables conversion
GodotEnv(..., convert_action_space=True)  # Line 32

# RayVectorGodotEnv does not use conversion (RLlib handles Tuple spaces natively)
GodotEnv(..., convert_action_space=False)  # Implicitly

# Sample Factory uses conversion selectively based on configuration
```

**Sources:** [godot_rl/core/godot_env.py:24-95](), [godot_rl/wrappers/stable_baselines_wrapper.py:28-38](), [godot_rl/wrappers/ray_wrapper.py:23-32]()

---

## Action Space Conversion Logic

The conversion logic follows a decision tree based on the composition of spaces in the original `Tuple`:

```mermaid
graph TD
    Start["Input: Tuple action space"] --> CheckConvert{"convert=True?"}
    CheckConvert -->|No| NoConversion["Return original Tuple"]
    CheckConvert -->|Yes| CheckSingle{"Only 1 space<br/>and all Discrete?"}
    CheckSingle -->|Yes| ReturnFirst["Return space[0]<br/>(no conversion needed)"]
    CheckSingle -->|No| CheckAllDiscrete{"All spaces<br/>are Discrete?"}
    
    CheckAllDiscrete -->|Yes| MultiDiscrete["Create MultiDiscrete<br/>with nvec=[n1, n2, ...]"]
    CheckAllDiscrete -->|No| CheckMixed["Mixed Box + Discrete"]
    
    CheckMixed --> ValidateDiscrete{"All Discrete<br/>have n<=2?"}
    ValidateDiscrete -->|No| Error["Raise NotImplementedError"]
    ValidateDiscrete -->|Yes| CalculateSize["Calculate total size:<br/>- Box: add shape[0]<br/>- Discrete: add 1"]
    
    CalculateSize --> CreateBox["Create Box(-1, 1,<br/>shape=[total_size])"]
    
    NoConversion --> End["Exposed as action_space property"]
    ReturnFirst --> End
    MultiDiscrete --> End
    CreateBox --> End
    Error --> End
    
    style CheckConvert fill:#f9f9f9
    style CheckAllDiscrete fill:#f9f9f9
    style ValidateDiscrete fill:#f9f9f9
```

**Sources:** [godot_rl/core/utils.py:37-82]()

### Case 1: All Discrete Spaces

When all spaces in the tuple are `Discrete`, the processor creates a `MultiDiscrete` space:

```python
# Input: Tuple([Discrete(3), Discrete(5), Discrete(2)])
# Output: MultiDiscrete([3, 5, 2])
```

Implementation at [godot_rl/core/utils.py:54-80]():
```python
if self._all_actions_discrete:
    use_multi_discrete_spaces = True
    for space in action_space.spaces:
        multi_discrete_spaces = np.append(multi_discrete_spaces, space.n)
    # ...
    self.converted_action_space = gym.spaces.MultiDiscrete(multi_discrete_spaces)
```

**Sources:** [godot_rl/core/utils.py:40-80]()

### Case 2: Mixed Box and Discrete Spaces

When the tuple contains both `Box` and `Discrete` spaces, all actions are flattened into a single continuous `Box` space:

```python
# Input: Tuple([Box(shape=[2]), Discrete(2), Box(shape=[3])])
# Output: Box(-1, 1, shape=[6])
# Breakdown: 2 (first Box) + 1 (binary Discrete) + 3 (second Box) = 6
```

Implementation at [godot_rl/core/utils.py:59-82]():
```python
for space in action_space.spaces:
    if isinstance(space, gym.spaces.Box):
        space_size += space.shape[0]
    elif isinstance(space, gym.spaces.Discrete):
        if space.n > 2:
            raise NotImplementedError(
                "Discrete actions with size larger than 2 are currently not supported "
                "if used together with continuous actions."
            )
        space_size += 1
# ...
self.converted_action_space = gym.spaces.Box(-1, 1, shape=[space_size])
```

**Important Constraint:** Discrete actions with `n > 2` are not supported when mixed with continuous actions. The processor can only handle binary discrete actions (jump on/off, shoot yes/no, etc.) in mixed mode.

**Sources:** [godot_rl/core/utils.py:59-82]()

### Case 3: Only Box Spaces

Multiple continuous action spaces are concatenated into a single larger `Box`:

```python
# Input: Tuple([Box(shape=[2]), Box(shape=[3])])
# Output: Box(-1, 1, shape=[5])
```

This case follows the same code path as mixed spaces at [godot_rl/core/utils.py:59-82]().

**Sources:** [godot_rl/core/utils.py:59-82]()

---

## Action Distribution Conversion (to_original_dist)

The `to_original_dist()` method converts flattened actions from RL algorithms back into the original tuple format expected by Godot. This is called during the `step()` method before actions are sent to Godot.

```mermaid
sequenceDiagram
    participant RLAlgo as "RL Algorithm"
    participant Wrapper as "Framework Wrapper"
    participant GodotEnv as "GodotEnv"
    participant Processor as "ActionSpaceProcessor"
    participant Godot as "Godot (via TCP)"
    
    RLAlgo->>Wrapper: "step(flattened_actions)"
    Wrapper->>GodotEnv: "step(actions)"
    GodotEnv->>Processor: "to_original_dist(actions)"
    
    Note over Processor: "Convert based on<br/>original space structure"
    
    alt "Discrete Only (MultiDiscrete → Tuple[Discrete])"
        Processor->>Processor: "Split MultiDiscrete into<br/>separate discrete actions"
    else "Mixed/Continuous (Box → Tuple[Box, Discrete])"
        Processor->>Processor: "Slice continuous array<br/>at correct indices"
        Processor->>Processor: "Convert continuous values<br/>to binary discrete (>0.0)"
    end
    
    Processor-->>GodotEnv: "List of actions in<br/>original format"
    GodotEnv->>GodotEnv: "from_numpy()<br/>Convert to JSON format"
    GodotEnv->>Godot: "Send action via TCP"
```

**Sources:** [godot_rl/core/godot_env.py:189-203](), [godot_rl/core/utils.py:91-133]()

### Conversion Algorithm

The conversion iterates through the original action space structure and extracts the corresponding slices from the flattened action:

```python
# From godot_rl/core/utils.py:91-133
def to_original_dist(self, action):
    if not self._convert:
        return action
    
    original_action = []
    counter = 0  # Tracks position in flattened action
    
    for space in self._original_action_space.spaces:
        if isinstance(space, gym.spaces.Box):
            # Extract continuous values
            original_action.append(action[:, counter : counter + space.shape[0]])
            counter += space.shape[0]
            
        elif isinstance(space, gym.spaces.Discrete):
            if integer_actions:
                # Direct integer indexing (from MultiDiscrete)
                discrete_actions = action[:, counter]
            else:
                # Convert continuous value to binary (from Box)
                discrete_actions = np.greater(action[:, counter], 0.0)
            original_action.append(discrete_actions)
            counter += 1
```

### Integer vs. Continuous Action Handling

The conversion handles two different action formats based on the algorithm:

| Algorithm Type | Action Format | Handling |
|----------------|---------------|----------|
| DQN, PQN (discrete-only) | `np.int64` | Direct indexing: `action[:, counter]` |
| PPO, SAC (continuous/mixed) | `np.float32` | Threshold for discrete: `action > 0.0 → 1` |

This is detected at [godot_rl/core/utils.py:104]():
```python
integer_actions: bool = action.dtype == np.int64
```

**Sources:** [godot_rl/core/utils.py:91-133](), [examples/clean_rl_pqn_example.py:258]()

---

## Integration with GodotEnv

The `ActionSpaceProcessor` integrates into the main environment step flow:

```mermaid
graph LR
    subgraph "GodotEnv Initialization"
        GetInfo["_get_env_info()"] --> ParseSpaces["Parse action_spaces<br/>from JSON"]
        ParseSpaces --> CreateTuple["Create tuple_action_spaces"]
        CreateTuple --> InitProcessor["action_space_processor =<br/>ActionSpaceProcessor(...)"]
    end
    
    subgraph "Step Execution"
        StepCall["step(action)"] --> StepSend["step_send(action)"]
        StepSend --> ToOriginal["action_space_processor.<br/>to_original_dist(action)"]
        ToOriginal --> FromNumpy["from_numpy()<br/>Convert to dict format"]
        FromNumpy --> SendJSON["Send via TCP"]
    end
    
    subgraph "Action Space Property"
        GetActionSpace["env.action_space"] --> ProcessorProperty["action_space_processor.<br/>action_space property"]
        ProcessorProperty --> ReturnConverted["Returns converted_action_space<br/>or original"]
    end
    
    InitProcessor -.->|"Used by"| ToOriginal
    InitProcessor -.->|"Accessed via"| ProcessorProperty
```

**Sources:** [godot_rl/core/godot_env.py:78-89](), [godot_rl/core/godot_env.py:189-203](), [godot_rl/core/godot_env.py:284-288]()

### Exposed Action Space Property

The `GodotEnv.action_space` property delegates to the processor:

```python
# From godot_rl/core/godot_env.py:284-288
@property
def action_space(self):
    """
    Returns a single action space.
    """
    return self.action_space_processor.action_space
```

This ensures that RL algorithms see the converted space when `convert_action_space=True` is set, while the internal handling transparently converts actions back to the original format before sending to Godot.

**Sources:** [godot_rl/core/godot_env.py:284-288](), [godot_rl/core/utils.py:84-89]()

---

## Limitations and Constraints

The `ActionSpaceProcessor` has several important limitations:

### 1. Discrete Action Size Constraints

**Constraint:** When mixing `Box` and `Discrete` spaces, discrete actions must have `n <= 2` (binary only).

```python
# Supported:
Tuple([Box(shape=[2]), Discrete(2)])  # Binary discrete

# Not Supported:
Tuple([Box(shape=[2]), Discrete(5)])  # Multi-class discrete
```

**Reason:** The flattened continuous space uses threshold-based conversion (`action > 0.0`), which only works for binary decisions.

**Location:** [godot_rl/core/utils.py:64-69](), [godot_rl/core/utils.py:118-122]()

### 2. Dict Action Spaces Not Supported

`Dict` action spaces are not supported by the converter, though they are supported by the underlying `GodotEnv`:

```python
# From godot_rl/core/utils.py:73-74
elif isinstance(action_space, gym.spaces.Dict):
    raise NotImplementedError
```

Environments using `Dict` action spaces must work with frameworks that support them natively (e.g., RLlib) and set `convert_action_space=False`.

**Sources:** [godot_rl/core/utils.py:73-74]()

### 3. Single Agent Processing Only

The processor operates on a single agent's action space. For multi-agent environments, `GodotEnv` creates a separate processor for each agent [godot_rl/core/godot_env.py:88-89](), but currently only the first agent's processor is used.

**Sources:** [godot_rl/core/godot_env.py:85-89]()

### 4. Box Shape Constraints

All `Box` spaces must be one-dimensional (shape must be `[n]`, not `[n, m]`):

```python
# From godot_rl/core/utils.py:61-62
if isinstance(space, gym.spaces.Box):
    assert len(space.shape) == 1
```

**Sources:** [godot_rl/core/utils.py:61-62](), [godot_rl/core/utils.py:108-109]()

---

## Testing and Validation

The action space processor is tested in [tests/test_action_space_preprocessor.py:1-39]() with parametrized tests covering various space combinations:

### Test Cases

| Test Case | Input Space | Expected Behavior |
|-----------|-------------|-------------------|
| Two Box spaces | `Tuple([Box(7), Box(11)])` | Flattened to `Box(18)` |
| Box + Binary Discrete | `Tuple([Box(7), Discrete(2)])` | Flattened to `Box(8)` |
| Two Binary Discretes | `Tuple([Discrete(2), Discrete(2)])` | `MultiDiscrete([2, 2])` |
| Mixed: Discrete + Box | `Tuple([Discrete(2), Discrete(2), Box(11)])` | Flattened to `Box(13)` |

### Test Implementation Pattern

```python
# From tests/test_action_space_preprocessor.py:16-31
def test_action_space_preprocessor(action_space):
    expected_output = 0
    
    for space in action_space.spaces:
        if isinstance(space, Box):
            expected_output += space.shape[0]
        elif isinstance(space, Discrete):
            expected_output += 1
    
    preprocessor = ActionSpaceProcessor(action_space, True)
    assert expected_output == preprocessor.action_space.shape[0]
```

The test validates that:
1. The flattened space has the correct total size
2. Non-converted spaces match the original structure exactly

**Sources:** [tests/test_action_space_preprocessor.py:1-39]()

### ONNX Export Verification

ONNX export tests indirectly validate action space processing by ensuring that models trained with converted action spaces can be correctly exported and produce matching outputs [tests/test_sb3_onnx_export.py:24-44]().

**Sources:** [tests/test_sb3_onnx_export.py:24-44](), [godot_rl/wrappers/onnx/stable_baselines_export.py:48-102]()

---

## Summary Table: Conversion Rules

| Original Space | Convert Flag | Resulting Space | Notes |
|----------------|-------------|-----------------|-------|
| `Tuple([Discrete(n)])` | True | `Discrete(n)` | Single space, no conversion needed |
| `Tuple([Discrete(n1), ..., Discrete(nk)])` | True | `MultiDiscrete([n1, ..., nk])` | All discrete → MultiDiscrete |
| `Tuple([Box(n1), Box(n2)])` | True | `Box(n1 + n2)` | Concatenate continuous spaces |
| `Tuple([Box(n), Discrete(2)])` | True | `Box(n + 1)` | Binary discrete encoded as continuous |
| `Tuple([Box(n), Discrete(>2)])` | True | `NotImplementedError` | Multi-class discrete not supported in mixed mode |
| Any `Tuple` | False | Original `Tuple` | Pass-through, no conversion |

**Sources:** [godot_rl/core/utils.py:31-133]()

---

# Page: Framework Wrapper Architecture

# Framework Wrapper Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clean_rl_example.py](examples/clean_rl_example.py)
- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/sample_factory_example.py](examples/sample_factory_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [examples/stable_baselines3_hp_tuning.py](examples/stable_baselines3_hp_tuning.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/download_utils/download_examples.py](godot_rl/download_utils/download_examples.py)
- [godot_rl/download_utils/download_godot_editor.py](godot_rl/download_utils/download_godot_editor.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/clean_rl_wrapper.py](godot_rl/wrappers/clean_rl_wrapper.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)

</details>



## Purpose and Scope

The framework wrapper architecture provides a translation layer between the core `GodotEnv` communication class and various reinforcement learning frameworks. Each wrapper adapts `GodotEnv` to the specific API requirements of its target RL library (Stable Baselines 3, Ray RLlib, Sample Factory, CleanRL), enabling framework-agnostic environment development in Godot while supporting framework-specific features.

For details on the underlying `GodotEnv` class, see [GodotEnv Class](#2.1). For framework-specific training workflows, see [Training with RL Frameworks](#5).

**Sources:** [godot_rl/wrappers/stable_baselines_wrapper.py:1-177](), [godot_rl/wrappers/ray_wrapper.py:1-143](), [godot_rl/wrappers/sample_factory_wrapper.py:1-193](), [godot_rl/wrappers/clean_rl_wrapper.py:1-98]()

## Wrapper Layer Overview

The wrapper layer sits between RL frameworks and the core `GodotEnv` class, providing framework-specific interfaces while managing multiple parallel Godot process instances.

```mermaid
graph TB
    subgraph "RL Framework Layer"
        SB3["Stable Baselines 3<br/>expects: VecEnv"]
        RLLib["Ray RLlib<br/>expects: VectorEnv"]
        SF["Sample Factory<br/>expects: Gymnasium"]
        CleanRL["CleanRL<br/>expects: Gymnasium-like"]
    end
    
    subgraph "Wrapper Layer"
        SB3Wrapper["StableBaselinesGodotEnv<br/>VecEnv implementation"]
        RayWrapper["RayVectorGodotEnv<br/>VectorEnv implementation"]
        SFBatched["SampleFactoryEnvWrapperBatched<br/>Gymnasium + batched sampling"]
        SFNonBatched["SampleFactoryEnvWrapperNonBatched<br/>Gymnasium + non-batched"]
        CleanRLWrapper["CleanRLGodotEnv<br/>Gymnasium-like interface"]
    end
    
    subgraph "Core Layer"
        GodotEnv1["GodotEnv instance 1<br/>port: DEFAULT_PORT"]
        GodotEnv2["GodotEnv instance 2<br/>port: DEFAULT_PORT+1"]
        GodotEnvN["GodotEnv instance N<br/>port: DEFAULT_PORT+N-1"]
    end
    
    subgraph "Godot Processes"
        Process1["Godot Process 1"]
        Process2["Godot Process 2"]
        ProcessN["Godot Process N"]
    end
    
    SB3 --> SB3Wrapper
    RLLib --> RayWrapper
    SF --> SFBatched
    SF --> SFNonBatched
    CleanRL --> CleanRLWrapper
    
    SB3Wrapper --> GodotEnv1
    SB3Wrapper --> GodotEnv2
    SB3Wrapper --> GodotEnvN
    
    RayWrapper --> GodotEnv1
    CleanRLWrapper --> GodotEnv1
    CleanRLWrapper --> GodotEnv2
    SFBatched --> GodotEnv1
    SFNonBatched --> GodotEnv1
    
    GodotEnv1 <--> Process1
    GodotEnv2 <--> Process2
    GodotEnvN <--> ProcessN
```

**Sources:** [godot_rl/wrappers/stable_baselines_wrapper.py:13-177](), [godot_rl/wrappers/ray_wrapper.py:15-64](), [godot_rl/wrappers/sample_factory_wrapper.py:15-73](), [godot_rl/wrappers/clean_rl_wrapper.py:11-98]()

## Framework API Requirements

Different RL frameworks expect different environment interfaces. The wrapper layer bridges these incompatibilities:

| Framework | Wrapper Class | Base Interface | Key Methods | Observation Format | Action Format |
|-----------|--------------|----------------|-------------|-------------------|---------------|
| Stable Baselines 3 | `StableBaselinesGodotEnv` | `VecEnv` | `step()`, `reset()`, `step_async()`, `step_wait()` | Dict of numpy arrays | Single action per agent |
| Ray RLlib | `RayVectorGodotEnv` | `VectorEnv` | `vector_step()`, `vector_reset()`, `reset_at()` | List of observations | List of actions |
| Sample Factory | `SampleFactoryEnvWrapperBatched` / `SampleFactoryEnvWrapperNonBatched` | `Env` (Gymnasium) | `step()`, `reset()` | Dict of numpy arrays (batched) or list of dicts (non-batched) | Array of actions |
| CleanRL | `CleanRLGodotEnv` | Custom (Gymnasium-like) | `step()`, `reset()` | Dict of numpy arrays | Array of actions |

**Sources:** [godot_rl/wrappers/stable_baselines_wrapper.py:13-153](), [godot_rl/wrappers/ray_wrapper.py:15-64](), [godot_rl/wrappers/sample_factory_wrapper.py:15-73](), [godot_rl/wrappers/clean_rl_wrapper.py:11-98]()

## Parallel Environment Management

### Multi-Instance Architecture

Wrappers manage multiple `GodotEnv` instances, each connected to a separate Godot process on a unique port. This enables parallelization at two levels:

1. **Multiple Godot processes** (`n_parallel` parameter)
2. **Multiple agents per process** (`num_envs` from Godot)

```mermaid
graph LR
    subgraph "Wrapper n_parallel=3"
        Wrapper["StableBaselinesGodotEnv<br/>total num_envs = 3 × agents_per_process"]
    end
    
    subgraph "GodotEnv Instances"
        Env1["GodotEnv 1<br/>port=11008<br/>seed=0"]
        Env2["GodotEnv 2<br/>port=11009<br/>seed=1"]
        Env3["GodotEnv 3<br/>port=11010<br/>seed=2"]
    end
    
    subgraph "Godot Processes"
        Proc1["Process 1<br/>agents_per_process=4"]
        Proc2["Process 2<br/>agents_per_process=4"]
        Proc3["Process 3<br/>agents_per_process=4"]
    end
    
    Wrapper --> Env1
    Wrapper --> Env2
    Wrapper --> Env3
    
    Env1 --> Proc1
    Env2 --> Proc2
    Env3 --> Proc3
```

**Port Assignment Logic:**

[godot_rl/wrappers/stable_baselines_wrapper.py:26-38]()
```python
port = kwargs.pop("port", GodotEnv.DEFAULT_PORT)
self.envs = [
    GodotEnv(
        env_path=env_path,
        convert_action_space=True,
        port=port + p,  # Each instance gets unique port
        seed=seed + p,  # Each instance gets unique seed
        **kwargs,
    )
    for p in range(n_parallel)
]
```

**Constraint:** In-editor training requires `n_parallel=1` because only one editor instance can run simultaneously. [godot_rl/wrappers/stable_baselines_wrapper.py:21-23]()

**Sources:** [godot_rl/wrappers/stable_baselines_wrapper.py:14-38](), [godot_rl/wrappers/clean_rl_wrapper.py:12-28]()

## Wrapper Implementations

### StableBaselinesGodotEnv (VecEnv Interface)

The `StableBaselinesGodotEnv` wrapper implements Stable Baselines 3's `VecEnv` interface, which expects vectorized operations over multiple environments.

**Key Implementation Details:**

```mermaid
sequenceDiagram
    participant SB3 as "SB3 Algorithm"
    participant Wrapper as "StableBaselinesGodotEnv"
    participant Env1 as "GodotEnv[0]"
    participant Env2 as "GodotEnv[1]"
    
    SB3->>Wrapper: "step(actions[0:8])"
    
    Note over Wrapper: "Split actions by num_envs"
    Wrapper->>Env1: "step_send(actions[0:4])"
    Wrapper->>Env2: "step_send(actions[4:8])"
    
    Wrapper->>Env1: "step_recv()"
    Env1-->>Wrapper: "obs[0:4], rewards[0:4], ..."
    
    Wrapper->>Env2: "step_recv()"
    Env2-->>Wrapper: "obs[4:8], rewards[4:8], ..."
    
    Note over Wrapper: "Aggregate using lod_to_dol()"
    Wrapper-->>SB3: "obs_dict, rewards_array, dones, info"
```

**Action Space Validation:**

SB3 requires a single action space (not a tuple of multiple spaces). The wrapper validates this constraint:

[godot_rl/wrappers/stable_baselines_wrapper.py:49-56]()
```python
def _check_valid_action_space(self) -> None:
    action_space = self.envs[0].action_space
    if isinstance(action_space, gym.spaces.Tuple):
        assert (
            len(action_space.spaces) == 1
        ), f"sb3 supports a single action space, this env contains multiple spaces {action_space}"
```

**Step Implementation:**

The `step()` method distributes actions across `n_parallel` instances and aggregates results:

[godot_rl/wrappers/stable_baselines_wrapper.py:57-90]()

Key operations:
1. **Action slicing:** `action[i * num_envs : (i + 1) * num_envs]` splits actions by environment instance
2. **Asynchronous send:** `step_send()` sends actions to all instances before waiting
3. **Result aggregation:** Uses `lod_to_dol()` to convert list of dicts to dict of lists
4. **Numpy conversion:** Converts results to numpy arrays expected by SB3

**Properties:**

[godot_rl/wrappers/stable_baselines_wrapper.py:112-123]()
- `num_envs`: Returns `envs[0].num_envs * n_parallel` (total agents across all processes)
- `action_space`: Returns converted action space from first environment
- `observation_space`: Returns observation space from first environment

**Sources:** [godot_rl/wrappers/stable_baselines_wrapper.py:13-153](), [examples/stable_baselines3_example.py:160-163]()

### RayVectorGodotEnv (VectorEnv Interface)

The `RayVectorGodotEnv` wrapper implements Ray RLlib's `VectorEnv` interface. Unlike SB3, RLlib manages parallelization through its worker system, so this wrapper typically wraps a single `GodotEnv` instance.

**Registration and Worker Management:**

[godot_rl/wrappers/ray_wrapper.py:66-75]()
```python
def register_env():
    tune.register_env(
        "godot",
        lambda c: RayVectorGodotEnv(
            config=c,
            port=c.worker_index + GodotEnv.DEFAULT_PORT + 10,
            seed=c.worker_index + c["seed"],
        ),
    )
```

RLlib creates multiple workers, each instantiating a separate `RayVectorGodotEnv` with unique ports based on `worker_index`.

**Interface Methods:**

```mermaid
classDiagram
    class VectorEnv {
        <<interface>>
        +vector_reset()
        +vector_step(actions)
        +reset_at(index)
        +get_unwrapped()
    }
    
    class RayVectorGodotEnv {
        -GodotEnv _env
        -List obs
        +vector_reset()
        +vector_step(actions)
        +reset_at(index)
        +get_unwrapped()
    }
    
    class GodotEnv {
        +step(action, order_ij)
        +reset(seed)
        +num_envs
        +observation_space
        +action_space
    }
    
    VectorEnv <|-- RayVectorGodotEnv
    RayVectorGodotEnv --> GodotEnv
```

**Step Implementation:**

[godot_rl/wrappers/ray_wrapper.py:45-50]()
```python
def vector_step(self, actions: List[EnvActionType]):
    actions = np.array(actions, dtype=np.dtype(object))
    self.obs, reward, term, trunc, info = self._env.step(actions, order_ij=True)
    return self.obs, reward, term, trunc, info
```

Key difference: Uses `order_ij=True` for action ordering (row-major indexing).

**Reset at Index:**

[godot_rl/wrappers/ray_wrapper.py:55-63]()

RLlib calls `reset_at()` to reset individual agents. However, Godot environments reset automatically on episode end, so this method simply returns the cached observation.

**Sources:** [godot_rl/wrappers/ray_wrapper.py:15-75](), [godot_rl/main.py:26-34]()

### SampleFactoryEnvWrapper (Gymnasium Interface)

Sample Factory provides two wrapper variants based on sampling strategy:

#### SampleFactoryEnvWrapperBatched

Used when `batched_sampling=True`. Returns observations as dictionaries of numpy arrays:

[godot_rl/wrappers/sample_factory_wrapper.py:15-44]()

**Step Implementation:**

```python
def step(self, action):
    obs, reward, term, trunc, info = super().step(action, order_ij=False)
    obs = lod_to_dol(obs)  # Convert to dict of arrays
    return {k: np.array(v) for k, v in obs.items()}, np.array(reward), np.array(term), np.array(trunc) * 0, info
```

#### SampleFactoryEnvWrapperNonBatched

Used when `batched_sampling=False`. Returns observations as list of dictionaries:

[godot_rl/wrappers/sample_factory_wrapper.py:46-73]()

**Step Implementation:**

```python
def step(self, action):
    obs, reward, term, trunc, info = super().step(action, order_ij=True)
    return self.to_numpy(obs), np.array(reward), np.array(term), np.array(trunc) * 0, info
```

**Environment Factory:**

[godot_rl/wrappers/sample_factory_wrapper.py:75-99]()

Sample Factory uses an environment factory function `make_godot_env_func()` that:
1. Calculates unique port: `cfg.base_port + 1 + env_config.env_id`
2. Calculates unique seed: `seed + 1 + env_config.env_id`
3. Shows window only for first environment when `viz=True`
4. Selects batched/non-batched wrapper based on `cfg.batched_sampling`

**Sources:** [godot_rl/wrappers/sample_factory_wrapper.py:15-99](), [examples/sample_factory_example.py:1-40]()

### CleanRLGodotEnv

The `CleanRLGodotEnv` wrapper provides a Gymnasium-like interface for CleanRL algorithms. It supports `n_parallel` for manual parallelization.

**Key Design Choice:**

CleanRL examples expect single observation keys. The wrapper extracts the "obs" key specifically:

[godot_rl/wrappers/clean_rl_wrapper.py:82-88]()
```python
@property
def single_observation_space(self):
    return self.envs[0].observation_space["obs"]  # Extracts "obs" key
```

**Step Implementation:**

[godot_rl/wrappers/clean_rl_wrapper.py:37-65]()

Similar to `StableBaselinesGodotEnv`, it:
1. Slices actions by `num_envs`
2. Sends to each environment
3. Aggregates results
4. Returns only the "obs" key: `return np.stack(obs["obs"]), all_rewards, ...`

**Reset Implementation:**

[godot_rl/wrappers/clean_rl_wrapper.py:67-80]()

Also extracts and stacks the "obs" key: `return np.stack(obs["obs"]), all_info`

**Properties:**

[godot_rl/wrappers/clean_rl_wrapper.py:82-92]()
- `single_observation_space`: Returns only the "obs" space (not the full Dict space)
- `single_action_space`: Returns the action space
- `num_envs`: Returns total agents across all processes

**Sources:** [godot_rl/wrappers/clean_rl_wrapper.py:11-98](), [examples/clean_rl_example.py:95-100]()

## Data Transformation Pipeline

### List-of-Dicts to Dict-of-Lists (lod_to_dol)

Multiple agents in Godot return observations as a list of dictionaries. Most RL frameworks expect a dictionary of numpy arrays. The `lod_to_dol()` utility performs this transformation:

[godot_rl/core/utils.py:8-9]()
```python
def lod_to_dol(lod):
    return {k: [dic[k] for dic in lod] for k in lod[0]}
```

**Example:**

```python
# Input: List of dicts (from Godot)
[
    {"obs": [1, 2], "sensor": [0.5]},
    {"obs": [3, 4], "sensor": [0.8]},
]

# Output: Dict of lists (for RL frameworks)
{
    "obs": [[1, 2], [3, 4]],
    "sensor": [[0.5], [0.8]],
}
```

**Usage in Wrappers:**

```mermaid
graph LR
    GodotEnv["GodotEnv.step_recv()<br/>returns List[Dict]"]
    Transform["lod_to_dol()<br/>transformation"]
    Numpy["Convert to<br/>numpy arrays"]
    Framework["RL Framework<br/>receives Dict[str, ndarray]"]
    
    GodotEnv --> Transform
    Transform --> Numpy
    Numpy --> Framework
```

Used in:
- [godot_rl/wrappers/stable_baselines_wrapper.py:82]()
- [godot_rl/wrappers/clean_rl_wrapper.py:62]()
- [godot_rl/wrappers/sample_factory_wrapper.py:26]()

**Sources:** [godot_rl/core/utils.py:8-13](), [godot_rl/wrappers/stable_baselines_wrapper.py:82]()

### Action Space Conversion

All wrappers except `RayVectorGodotEnv` enable action space conversion via `convert_action_space=True`:

[godot_rl/wrappers/stable_baselines_wrapper.py:32]()
```python
GodotEnv(
    env_path=env_path,
    convert_action_space=True,  # Enable ActionSpaceProcessor
    port=port + p,
    seed=seed + p,
    **kwargs,
)
```

This delegates to the `ActionSpaceProcessor` (see [Action Space Processing](#2.3)) to convert complex action spaces (Tuple, Dict) into single continuous or discrete spaces that RL algorithms expect.

**Sources:** [godot_rl/wrappers/stable_baselines_wrapper.py:29-38](), [godot_rl/wrappers/clean_rl_wrapper.py:21-24]()

## Common Patterns

### Asynchronous Step Pattern (Stable Baselines 3)

SB3's `VecEnv` interface supports asynchronous stepping via `step_async()` and `step_wait()`:

[godot_rl/wrappers/stable_baselines_wrapper.py:144-152]()

```python
def step_async(self, actions: np.ndarray) -> None:
    # Execute step and cache results
    self.results = self.step(actions)

def step_wait(self):
    # Return cached results
    return self.results
```

This implementation is **not truly asynchronous** (results are computed immediately in `step_async()`), but satisfies the interface contract.

**Sources:** [godot_rl/wrappers/stable_baselines_wrapper.py:144-152]()

### Configuration Passing

Wrappers pass additional configuration to `GodotEnv` via `**kwargs`:

[godot_rl/wrappers/ray_wrapper.py:18-32]()
```python
extra_arguments = {
    key: value
    for key, value in config.items()
    if key not in ["env_path", "show_window", "action_repeat", "speedup", "seed", "port"]
}

self._env = GodotEnv(
    env_path=config["env_path"],
    port=port,
    seed=seed,
    show_window=config["show_window"],
    action_repeat=config["action_repeat"],
    speedup=config["speedup"],
    **extra_arguments,  # Pass unknown args to GodotEnv
)
```

This allows custom environment parameters to flow through wrappers to Godot via command-line arguments.

**Sources:** [godot_rl/wrappers/ray_wrapper.py:16-32]()

### Port and Seed Management

All wrappers follow consistent port/seed assignment:

| Wrapper | Port Calculation | Seed Calculation |
|---------|------------------|------------------|
| `StableBaselinesGodotEnv` | `DEFAULT_PORT + p` (for `p` in `range(n_parallel)`) | `seed + p` |
| `RayVectorGodotEnv` | `DEFAULT_PORT + worker_index + 10` | `seed + worker_index` |
| `SampleFactoryEnvWrapper` | `base_port + 1 + env_id` | `seed + 1 + env_id` |
| `CleanRLGodotEnv` | `DEFAULT_PORT + p` | `seed + p` |

This ensures no port conflicts when running multiple Godot processes.

**Sources:** [godot_rl/wrappers/stable_baselines_wrapper.py:26-38](), [godot_rl/wrappers/ray_wrapper.py:66-75](), [godot_rl/wrappers/sample_factory_wrapper.py:78-85](), [godot_rl/wrappers/clean_rl_wrapper.py:18-24]()

### Property Forwarding

Wrappers expose environment properties by forwarding to the first `GodotEnv` instance:

```mermaid
classDiagram
    class Wrapper {
        -List~GodotEnv~ envs
        +observation_space
        +action_space
        +num_envs
    }
    
    class GodotEnv {
        +observation_space
        +action_space
        +num_envs
    }
    
    Wrapper --> GodotEnv : "forwards to envs[0]"
    
    note for Wrapper "All wrappers assume<br/>homogeneous environments<br/>(all instances have same spaces)"
```

[godot_rl/wrappers/stable_baselines_wrapper.py:112-123]()

**Assumption:** All `GodotEnv` instances in `self.envs` have identical observation and action spaces. Only the first is queried.

**Sources:** [godot_rl/wrappers/stable_baselines_wrapper.py:112-123](), [godot_rl/wrappers/clean_rl_wrapper.py:82-92]()

---

# Page: Godot Engine Integration

# Godot Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/NODE_REFERENCE.md](docs/NODE_REFERENCE.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)

</details>



## Purpose and Scope

This document covers the Godot Engine components that enable reinforcement learning agent development. It explains the plugin architecture, the node types available, and how they integrate with the game engine's scene system. For details on the Python-side communication layer, see [Core Architecture](#2). For step-by-step instructions on building custom environments, see [Creating Custom Environments](#4).

## Overview

The Godot RL Agents system integrates with Godot Engine through a plugin that provides three primary node types: `AIController`, `Sync`, and various sensor nodes. These nodes are added to Godot scene trees and work together to enable RL training. The `AIController` defines agent behavior and observations, the `Sync` node manages TCP communication with Python, and sensors provide structured observation data.

The plugin is installed via the Godot Asset Library or manually from the [godot_rl_agents_plugin repository](). After installation, the plugin must be enabled in Project Settings to make the nodes available in the editor.

**Sources:** [docs/CUSTOM_ENV.md:31-46](), [docs/NODE_REFERENCE.md:1-10]()

## Plugin Architecture and Node Types

The following diagram shows the complete set of node types provided by the plugin and their locations in the codebase:

```mermaid
graph TB
    subgraph "Godot RL Agents Plugin"
        subgraph "Core Nodes"
            AIController2D["AIController2D<br/>addons/godot_rl_agents/<br>controllers/ai_controller_2d.gd"]
            AIController3D["AIController3D<br/>addons/godot_rl_agents/<br>controllers/ai_controller_3d.gd"]
            Sync["Sync<br/>addons/godot_rl_agents/<br>sync.gd"]
        end
        
        subgraph "Sensor Nodes"
            RayCast2D["RayCastSensor2D<br/>addons/godot_rl_agents/<br>sensors/sensors_2d/<br>RaycastSensor2D.gd"]
            RayCast3D["RayCastSensor3D<br/>addons/godot_rl_agents/<br>sensors/sensors_3d/<br>RaycastSensor3D.gd"]
            Grid2D["GridSensor2D<br/>addons/godot_rl_agents/<br>sensors/sensors_2d/<br>GridSensor2D.gd"]
            Grid3D["GridSensor3D<br/>addons/godot_rl_agents/<br>sensors/sensors_3d/<br>GridSensor3D.gd"]
            Camera["CameraSensor3D<br/>addons/godot_rl_agents/<br>sensors/sensors_3d/<br>CameraSensor3D.gd"]
        end
        
        subgraph "C# Wrappers"
            SharpController2D["AIController2DSharp"]
            SharpController3D["AIController3DSharp"]
        end
    end
    
    subgraph "User Implementation"
        ExtendedController["Extended AIController<br/>User implements:<br/>- get_obs()<br/>- get_reward()<br/>- get_action_space()<br/>- set_action()"]
    end
    
    AIController2D -.->|"extends"| ExtendedController
    AIController3D -.->|"extends"| ExtendedController
    SharpController2D -.->|"wraps"| AIController2D
    SharpController3D -.->|"wraps"| AIController3D
    
    RayCast2D -.->|"child of"| AIController2D
    RayCast3D -.->|"child of"| AIController3D
    Grid2D -.->|"child of"| AIController2D
    Grid3D -.->|"child of"| AIController3D
    Camera -.->|"child of"| AIController3D
```

**Sources:** [docs/CUSTOM_ENV.md:47-101](), [docs/NODE_REFERENCE.md:11-16]()

## Typical Scene Hierarchy

The following diagram illustrates how RL nodes are organized in a typical Godot scene tree:

```mermaid
graph TB
    Root["Root Node<br/>(e.g., 'Train' scene)"]
    Sync["Sync Node<br/>Manages TCP connection<br/>Port 11008+"]
    
    subgraph "Environment Instances"
        Env1["Environment Instance 1"]
        Env2["Environment Instance 2"]
        EnvN["Environment Instance N"]
    end
    
    subgraph "Example: Player Scene"
        Player["Player Node<br/>(CharacterBody3D/2D)"]
        AIController["AIController3D/2D<br/>Extended script:<br/>controller.gd"]
        Sensors["Sensor Nodes<br/>(RayCast/Grid/Camera)"]
        GameObjects["Game Objects<br/>(Ball, Walls, etc.)"]
    end
    
    Root --> Sync
    Root --> Env1
    Root --> Env2
    Root --> EnvN
    
    Env1 --> Player
    Player --> AIController
    AIController --> Sensors
    Player --> GameObjects
    
    Sync -.->|"queries via<br/>get_tree().get_nodes_in_group('AGENT')"| AIController
```

In this structure:
- The **root scene** (e.g., `train.tscn`) contains the `Sync` node and multiple environment instances
- Each **environment instance** contains game objects including player/agent nodes
- Each **player/agent** has an `AIController` child node with the extended script attached
- **Sensor nodes** are children of `AIController` nodes
- The `Sync` node discovers all `AIController` instances by querying the `AGENT` group

**Sources:** [docs/CUSTOM_ENV.md:47-56](), [docs/CUSTOM_ENV.md:169-170](), [docs/CUSTOM_ENV.md:188-190]()

## AIController Node Interface

The `AIController` node is the primary interface for agent logic. Users must extend either `AIController2D` or `AIController3D` and implement four required methods:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get_obs()` | `Dictionary` | Returns observations for the agent |
| `get_reward()` | `float` | Returns the current step's reward |
| `get_action_space()` | `Dictionary` | Defines action space structure |
| `set_action(action)` | `void` | Receives and stores actions from policy |

### Method Signatures

The base `AIController` class defines these methods with assertions that trigger if not implemented:

```gdscript
func get_obs() -> Dictionary:
    assert(false, "the get_obs method is not implemented when extending from ai_controller")
    return {"obs": []}

func get_reward() -> float:
    assert(false, "the get_reward method is not implemented when extending from ai_controller")
    return 0.0

func get_action_space() -> Dictionary:
    assert(false, "the get get_action_space method is not implemented when extending from ai_controller")
    return {
        "example_actions_continous": {
            "size": 2,
            "action_type": "continuous"
        },
        "example_actions_discrete": {
            "size": 2,
            "action_type": "discrete"
        }
    }

func set_action(action) -> void:
    assert(false, "the get set_action method is not implemented when extending from ai_controller")
```

**Sources:** [docs/CUSTOM_ENV.md:59-84]()

### Example Implementation

The Ring Pong example demonstrates a complete implementation:

```gdscript
extends AIController3D

var move_action : float = 0.0

func get_obs() -> Dictionary:
    var ball_pos = to_local(_player.ball.global_position)
    var ball_vel = to_local(_player.ball.linear_velocity)
    var obs = [ball_pos.x, ball_pos.z, ball_vel.x/10.0, ball_vel.z/10.0]
    return {"obs": obs}

func get_reward() -> float:
    return reward

func get_action_space() -> Dictionary:
    return {
        "move_action": {
            "size": 1,
            "action_type": "continuous"
        }
    }

func set_action(action) -> void:
    move_action = clamp(action["move_action"][0], -1.0, 1.0)
```

**Sources:** [docs/CUSTOM_ENV.md:105-132]()

## Sync Node Configuration

The `Sync` node serves as the communication hub between Godot and Python. It must be added to the root scene and configured with the appropriate control mode.

### Control Modes

The `Sync` node supports three control modes:

| Mode | Purpose | Requirements |
|------|---------|--------------|
| **Training** | Training mode with Python server | Python training script running with `gdrl` or framework-specific script |
| **Human** | Manual testing, sets `ai_controller.heuristic = "human"` | None - local testing only |
| **Onnx Inference** | Local inference using exported model | Godot with C#/.NET support, `.onnx` model file |

**Sources:** [docs/NODE_REFERENCE.md:66-100]()

### Key Properties

The `Sync` node exposes the following configurable properties:

- **Control Mode**: Sets training/human/inference mode
- **Action Repeat**: Number of physics steps between Python communication (default: 1)
- **Speed Up**: Physics timescale multiplier to accelerate training
- **Onnx Model Path**: Path to `.onnx` file for inference mode

**Sources:** [docs/NODE_REFERENCE.md:102-116](), [docs/CUSTOM_ENV.md:182-186]()

## Episode Management and Reset Behavior

The `AIController` manages episode lifecycle through internal flags and counters:

```mermaid
stateDiagram-v2
    [*] --> Running: init() called
    
    Running --> CheckReset: _physics_process()
    CheckReset --> Running: n_steps < reset_after
    CheckReset --> NeedsReset: n_steps >= reset_after
    
    Running --> NeedsReset: done flag set<br/>(game over condition)
    
    NeedsReset --> Running: reset() called
    
    note right of CheckReset
        AIController properties:
        - n_steps: int
        - reset_after: int
        - needs_reset: bool
        - done: bool
        - reward: float
    end note
```

### Reset Workflow

The typical reset workflow in game code:

```gdscript
func _physics_process(delta):
    if ai_controller.needs_reset:
        ai_controller.reset()
        ball.reset()  # Reset environment state
        return
    
    # Normal game logic continues
```

The `needs_reset` flag is set to `true` when:
1. `n_steps >= reset_after` (timeout)
2. `done = true` is manually set (game over condition)

Calling `ai_controller.reset()` resets `needs_reset` to `false` and `n_steps` to 0.

**Sources:** [docs/NODE_REFERENCE.md:20-63](), [docs/CUSTOM_ENV.md:152-156]()

## Communication Flow with Python

The following diagram shows the data flow between Godot components and the Python `GodotEnv`:

```mermaid
sequenceDiagram
    participant Sync as "Sync Node<br/>sync.gd"
    participant Controllers as "AIController Instances<br/>(in AGENT group)"
    participant Socket as "TCP Socket<br/>Port 11008+"
    participant Python as "GodotEnv<br/>Python"
    
    Note over Sync,Python: Initialization Phase
    
    Sync->>Sync: _ready()
    Sync->>Controllers: get_tree().get_nodes_in_group("AGENT")
    Controllers-->>Sync: List of AIController nodes
    
    Sync->>Socket: Bind and listen
    Socket->>Python: TCP connection established
    
    Sync->>Controllers: get_obs(), get_action_space()
    Controllers-->>Sync: obs_dict, action_space_dict
    Sync->>Socket: Send environment info (JSON)
    
    Note over Sync,Python: Training Loop
    
    loop Every action_repeat steps
        Python->>Socket: Send actions (JSON)
        Socket->>Sync: Receive actions
        Sync->>Controllers: set_action(action)
        
        Note over Controllers: Physics steps execute
        
        Sync->>Controllers: get_obs(), get_reward(), done
        Controllers-->>Sync: observations, rewards, dones
        Sync->>Socket: Send step data (JSON)
        Socket->>Python: obs, rewards, dones, info
    end
```

The `Sync` node queries all `AIController` instances using `get_tree().get_nodes_in_group("AGENT")`. This requires adding controllers to the `AGENT` group in the Godot editor.

**Sources:** [docs/CUSTOM_ENV.md:169-170](), [docs/CUSTOM_ENV.md:188-190](), [docs/NODE_REFERENCE.md:66-100]()

## Sensor Integration

Sensors are specialized nodes that provide structured observation data. They are added as children of `AIController` nodes and automatically contribute to the observation dictionary.

### Available Sensor Types

| Sensor Type | Dimensions | Purpose | Output Format |
|-------------|-----------|---------|---------------|
| `RayCastSensor2D` | 2D | Ray-based distance and collision detection | Array of distances and hit flags |
| `RayCastSensor3D` | 3D | Cone of rays for 3D perception | Array of distances, optional class info |
| `GridSensor2D` | 2D | Grid-based multi-category detection | 2D grid of detection counts per category |
| `GridSensor3D` | 3D | 3D grid of area-based detection | 3D grid of detection counts per category |
| `CameraSensor3D` | 3D | Visual observations from camera | Image data (encoded as hex in JSON) |

**Sources:** [docs/NODE_REFERENCE.md:118-249]()

### RayCast Sensor Configuration

The `RayCastSensor3D` provides a cone of rays for perception:

- **Collision Mask**: Physics layers to detect
- **Boolean Class Mask**: Optional secondary layer for object classification
- **N Rays Width**: Number of rays in width dimension
- **N Rays Height**: Number of rays in height dimension
- **Ray Length**: Maximum detection distance
- **Cone Width/Height**: Angular spread of ray cone
- **Collide with Areas/Bodies**: Collision detection options
- **Class Sensor**: Enable two-class differentiation

**Sources:** [docs/NODE_REFERENCE.md:120-182]()

### Grid Sensor Configuration

The `GridSensor3D` uses a grid of area nodes for detection:

- **Detection Mask**: Physics layers to detect (supports multiple layers for categories)
- **Cell Width/Height**: Size of each grid cell
- **Grid Size X/Z**: Number of cells in each dimension
- **Collide with Areas/Bodies**: What to detect
- **Debug View**: Visualize grid and detections

**Sources:** [docs/NODE_REFERENCE.md:192-242]()

## C# Integration

For projects using C# instead of GDScript, the plugin provides wrapper classes:

- `AIController2DSharp`: Wraps `AIController2D`
- `AIController3DSharp`: Wraps `AIController3D`

These wrappers allow implementing the four required methods in C# while maintaining compatibility with the GDScript-based `Sync` node communication system. Detailed usage is covered in [C# Integration](#3.4).

**Sources:** [docs/NODE_REFERENCE.md:1-10]()

## Development Workflow

The typical workflow for developing RL environments in Godot:

1. **Install Plugin**: Add Godot RL Agents plugin via Asset Library or GitHub
2. **Enable Plugin**: Activate in Project Settings → Plugins
3. **Create Scene**: Build game scene with player/agent nodes
4. **Add AIController**: Add `AIController2D` or `AIController3D` as child of agent
5. **Extend Script**: Right-click AIController → "Extend Script" → implement methods
6. **Add to Group**: Assign controller to `AGENT` group
7. **Add Sensors** (optional): Add sensor nodes as children of AIController
8. **Add Sync Node**: Add `Sync` node to root training scene
9. **Configure Sync**: Set control mode, action repeat, speed up
10. **Test**: Run in editor with control mode = "Human" to verify game logic
11. **Train**: Set control mode = "Training" and launch Python training script

**Sources:** [docs/CUSTOM_ENV.md:10-190]()

## Command-Line Arguments

The `Sync` node receives command-line arguments passed from Python and exposes them via the `args` dictionary. This enables runtime configuration:

```gdscript
func get_starting_level():
    return args.get("starting_level", None)
```

Python side:

```python
from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv

env = StableBaselinesGodotEnv(
    env_path=PATH_TO_ENVIRONMENT,
    port=11008,
    env_seed=42,
    speedup=1,
    starting_level="RainbowRoad"  # Custom argument
)
```

The `Sync` node parses all command-line arguments and stores them in `args` for access by game scripts.

**Sources:** [docs/CUSTOM_ENV.md:199-240]()

## Integration with Python Training

The Godot-side components integrate with Python training frameworks through the `Sync` node's TCP communication. When training begins:

1. `Sync` node establishes TCP connection on specified port
2. Environment info (action spaces, observation spaces) is exchanged
3. Training loop begins with JSON message passing
4. `Sync` node aggregates data from all `AIController` instances
5. Actions are distributed to controllers via `set_action()`

The Python-side components (`GodotEnv`, framework wrappers) are detailed in [Core Architecture](#2) and [Training with RL Frameworks](#5).

**Sources:** [docs/CUSTOM_ENV.md:169-187]()

---

# Page: AIController Node

# AIController Node

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/NODE_REFERENCE.md](docs/NODE_REFERENCE.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)

</details>



## Purpose and Scope

The `AIController` node is the core component on the Godot side that implements agent logic for reinforcement learning. It defines the observation space, action space, reward function, and action handling for each agent in the environment. This page documents the node's properties, required methods, lifecycle management, and integration patterns.

For information about the communication hub that manages multiple AIController instances, see [Sync Node](#3.2). For implementing reward functions and episode termination, see [Reward Functions and Episode Management](#4.4).

---

## Node Variants

The AIController comes in two variants for different physics contexts:

| Variant | File Location | Use Case |
|---------|---------------|----------|
| `AIController2D` | `godot_rl_agents_plugin/` | 2D physics environments |
| `AIController3D` | `godot_rl_agents_plugin/` | 3D physics environments |

Both variants share the same core interface and differ only in their spatial context. The examples in this document apply to both variants unless otherwise specified.

**Sources:** [docs/CUSTOM_ENV.md:52-56](), [docs/NODE_REFERENCE.md:11-16]()

---

## Core Architecture

### Component Relationships

```mermaid
graph TB
    subgraph "Godot Scene Hierarchy"
        Player["Player Node<br/>(Game Logic)"]
        AIController["AIController3D/2D<br/>(Agent Interface)"]
        Sensors["Sensor Nodes<br/>(RayCast/Grid/Camera)"]
    end
    
    subgraph "AIController Internal State"
        ObsMethod["get_obs()<br/>Returns Dictionary"]
        RewardMethod["get_reward()<br/>Returns float"]
        ActionSpaceMethod["get_action_space()<br/>Returns Dictionary"]
        ActionMethod["set_action(action)<br/>Stores action"]
        
        StateVars["Properties:<br/>needs_reset<br/>done<br/>reward<br/>n_steps<br/>heuristic"]
    end
    
    subgraph "External Communication"
        Sync["Sync Node<br/>(Communication Hub)"]
    end
    
    Player -->|"init(self)"| AIController
    Player -->|"Reads needs_reset"| AIController
    Player -->|"Calls reset()"| AIController
    
    Sensors -->|"Provides data to"| ObsMethod
    
    AIController -->|"Aggregates data from"| Sync
    Sync -->|"Calls methods"| ObsMethod
    Sync -->|"Calls methods"| RewardMethod
    Sync -->|"Calls methods"| ActionSpaceMethod
    Sync -->|"Calls methods"| ActionMethod
    
    ActionMethod -->|"Updates"| StateVars
    ObsMethod -.->|"Reads"| StateVars
    RewardMethod -.->|"Reads/Writes"| StateVars
    
    Player -.->|"Reads stored action"| StateVars
    Player -->|"Sets done/needs_reset"| StateVars
```

**Diagram: AIController Component Integration**

The AIController acts as an adapter between game logic (Player node) and the RL training system (Sync node). The Player node owns the AIController and manages its lifecycle, while the Sync node invokes the four required methods to exchange observations, actions, and rewards.

**Sources:** [docs/CUSTOM_ENV.md:47-167](), [docs/NODE_REFERENCE.md:11-64]()

---

## Required Methods

Every AIController must implement four methods by extending the base script. These methods are invoked by the Sync node during the training loop.

### Method Interface Diagram

```mermaid
graph LR
    subgraph "Base AIController Script"
        GetObs["get_obs() -> Dictionary<br/>Returns observations"]
        GetReward["get_reward() -> float<br/>Returns reward value"]
        GetActionSpace["get_action_space() -> Dictionary<br/>Defines action structure"]
        SetAction["set_action(action) -> void<br/>Stores action from policy"]
    end
    
    subgraph "User Extended Script"
        ExtGetObs["Implement:<br/>Read game state<br/>Query sensors<br/>Transform to observation"]
        ExtGetReward["Implement:<br/>Calculate reward<br/>Update internal reward"]
        ExtGetActionSpace["Implement:<br/>Return action definition<br/>continuous/discrete/mixed"]
        ExtSetAction["Implement:<br/>Store action values<br/>Clamp if needed"]
    end
    
    GetObs -.->|"Must override"| ExtGetObs
    GetReward -.->|"Must override"| ExtGetReward
    GetActionSpace -.->|"Must override"| ExtGetActionSpace
    SetAction -.->|"Must override"| ExtSetAction
    
    SyncNode["Sync Node"] -->|"Calls during step"| GetObs
    SyncNode -->|"Calls during step"| GetReward
    SyncNode -->|"Calls on initialization"| GetActionSpace
    SyncNode -->|"Calls during step"| SetAction
```

**Diagram: Required Method Interface**

**Sources:** [docs/CUSTOM_ENV.md:59-84](), [docs/CUSTOM_ENV.md:103-132]()

---

### 1. get_obs() -> Dictionary

Returns the agent's current observation. Must return a Dictionary with at least one key (typically `"obs"`). The observation can be a flat array or a nested structure.

**Example Implementation:**
```gdscript
func get_obs() -> Dictionary:
    # Get ball position and velocity in paddle's local frame
    var ball_pos = to_local(_player.ball.global_position)
    var ball_vel = to_local(_player.ball.linear_velocity)
    var obs = [ball_pos.x, ball_pos.z, ball_vel.x/10.0, ball_vel.z/10.0]
    
    return {"obs": obs}
```

**Key Points:**
- Called by Sync node every action repeat interval
- Can include sensor data, game state, and transformed observations
- Dictionary keys become observation space names
- Values can be arrays, scalars, or nested dictionaries

**Sources:** [docs/CUSTOM_ENV.md:111-117](), [docs/CUSTOM_ENV.md:61-63]()

---

### 2. get_reward() -> float

Returns the cumulative reward since the last call. The AIController base class maintains an internal `reward` property that should be accumulated during gameplay.

**Example Implementation:**
```gdscript
func get_reward() -> float:
    return reward
```

**Usage Pattern:**
```gdscript
# In Player.gd or AIController script:
func _on_area_3d_body_entered(body):
    ai_controller.reward += 1.0  # Accumulate reward

# In AIController:
func get_reward() -> float:
    var r = reward
    reward = 0.0  # Reset after returning
    return r
```

**Key Points:**
- Called by Sync node every action repeat interval
- Return cumulative reward, then reset internal counter
- Can accumulate rewards from multiple sources (collision events, distance metrics, etc.)

**Sources:** [docs/CUSTOM_ENV.md:119-120](), [docs/CUSTOM_ENV.md:65-67](), [docs/CUSTOM_ENV.md:166]()

---

### 3. get_action_space() -> Dictionary

Defines the structure and type of actions the agent can take. Must return a Dictionary where each key represents an action component with `"size"` and `"action_type"` properties.

**Example Implementations:**

**Continuous Action (single scalar):**
```gdscript
func get_action_space() -> Dictionary:
    return {
        "move_action": {
            "size": 1,
            "action_type": "continuous"
        }
    }
```

**Mixed Action Space:**
```gdscript
func get_action_space() -> Dictionary:
    return {
        "movement": {
            "size": 2,
            "action_type": "continuous"  # x, y movement
        },
        "jump": {
            "size": 1,
            "action_type": "discrete"    # jump or not
        }
    }
```

**Action Type Specifications:**

| Type | Description | Value Range |
|------|-------------|-------------|
| `"continuous"` | Floating point values | Typically -1.0 to 1.0 |
| `"discrete"` | Integer indices | 0 to size-1 |

**Sources:** [docs/CUSTOM_ENV.md:122-128](), [docs/CUSTOM_ENV.md:69-80]()

---

### 4. set_action(action) -> void

Receives the action selected by the policy and stores it for use during the next physics step. The `action` parameter is a Dictionary matching the structure defined in `get_action_space()`.

**Example Implementation:**
```gdscript
var move_action: float = 0.0

func set_action(action) -> void:
    move_action = clamp(action["move_action"][0], -1.0, 1.0)
```

**Key Points:**
- Called by Sync node when new action arrives from Python
- Action values are accessed by the key names from `get_action_space()`
- Each action value is an array (even for size 1)
- Should store action in instance variables for `_physics_process()` to use
- Consider clamping values to prevent out-of-range actions

**Sources:** [docs/CUSTOM_ENV.md:130-131](), [docs/CUSTOM_ENV.md:82-83](), [docs/CUSTOM_ENV.md:109]()

---

## Lifecycle Management

### State Machine Diagram

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: Node created
    
    Uninitialized --> Ready: _ready() called
    Ready --> Initialized: init(player) called<br/>from parent
    
    Initialized --> Active: Training begins
    
    state Active {
        [*] --> Running
        Running --> NeedsReset: n_steps >= reset_after<br/>OR done set to true
        NeedsReset --> Running: reset() called<br/>n_steps = 0
    }
    
    Active --> [*]: Scene unloaded
    
    note right of Uninitialized
        Base class instantiated
    end note
    
    note right of Initialized
        Properties accessible:
        - heuristic
        - needs_reset
        - done
        - reward
        - n_steps
    end note
    
    note right of NeedsReset
        Player must handle:
        - Check needs_reset
        - Call reset()
        - Reset environment
    end note
```

**Diagram: AIController Lifecycle States**

**Sources:** [docs/CUSTOM_ENV.md:145-156](), [docs/NODE_REFERENCE.md:20-64]()

---

### Initialization Pattern

The AIController must be initialized with a reference to its parent player/agent:

```gdscript
# In Player.gd
@onready var ai_controller = $AIController3D

func _ready():
    ai_controller.init(self)
```

The `init()` method establishes the bidirectional relationship between the player and controller.

**Sources:** [docs/CUSTOM_ENV.md:143-146]()

---

### Reset Handling Pattern

The `needs_reset` flag is set automatically when `n_steps` reaches the `reset_after` threshold or manually when `done` is set to `true`. The parent node must check this flag and perform the reset:

```gdscript
func _physics_process(delta):
    # Check if reset is needed
    if ai_controller.needs_reset:
        ai_controller.reset()      # Reset AIController state
        ball.reset()                # Reset environment objects
        return                      # Skip this frame
    
    # Normal gameplay logic
    var movement = ai_controller.move_action
    rotate_y(movement * delta * rotation_speed)
```

**Manual Reset Triggering:**
```gdscript
func game_over():
    ai_controller.done = true
    ai_controller.needs_reset = true
```

**Sources:** [docs/CUSTOM_ENV.md:148-156](), [docs/NODE_REFERENCE.md:32-42]()

---

## Properties and State

### Core Properties Table

| Property | Type | Access | Description |
|----------|------|--------|-------------|
| `needs_reset` | `bool` | Read/Write | Flag indicating episode should restart |
| `done` | `bool` | Read/Write | Flag indicating episode termination |
| `reward` | `float` | Read/Write | Accumulated reward for current step |
| `n_steps` | `int` | Read | Number of steps taken in current episode |
| `heuristic` | `String` | Read | Control mode: `"model"`, `"human"`, or `"record"` |
| `reset_after` | `int` | Inspector | Max steps before automatic reset trigger |
| `move_action` | Custom | Write | User-defined action storage variables |

**Sources:** [docs/CUSTOM_ENV.md:109](), [docs/CUSTOM_ENV.md:148-150](), [docs/NODE_REFERENCE.md:20-64]()

---

### Reset After Property

```mermaid
graph TB
    Start["Episode Start<br/>n_steps = 0"]
    PhysicsStep["_physics_process()<br/>n_steps++"]
    CheckLimit{"n_steps >=<br/>reset_after?"}
    SetFlag["needs_reset = true"]
    UserReset["User calls<br/>ai_controller.reset()"]
    ResetSteps["n_steps = 0<br/>needs_reset = false"]
    Continue["Continue Episode"]
    
    Start --> PhysicsStep
    PhysicsStep --> CheckLimit
    CheckLimit -->|"Yes"| SetFlag
    CheckLimit -->|"No"| Continue
    SetFlag --> UserReset
    UserReset --> ResetSteps
    ResetSteps --> Continue
    Continue --> PhysicsStep
```

**Diagram: Reset After Automatic Reset Flow**

The `reset_after` property is configured in the Godot Inspector and defaults to automatically triggering resets after a certain number of steps. This ensures episodes don't run indefinitely.

**Disabling Automatic Reset:**
```gdscript
# Override _physics_process in extended script
func _physics_process(delta):
    n_steps += 1  # Count steps but don't trigger reset
```

**Warning:** Overriding `_physics_process()` may break future functionality if the base class implementation changes.

**Sources:** [docs/NODE_REFERENCE.md:20-64]()

---

### Heuristic Property

The `heuristic` property is set by the Sync node based on its control mode and enables different control schemes:

```gdscript
var movement: float
if ai_controller.heuristic == "human":
    # Human keyboard/gamepad input
    movement = Input.get_axis("rotate_anticlockwise", "rotate_clockwise")
else:
    # Action from RL policy
    movement = ai_controller.move_action
```

**Heuristic Values:**

| Value | Set By | Purpose |
|-------|--------|---------|
| `"model"` | Sync: Training/Inference | Use actions from RL policy |
| `"human"` | Sync: Human mode | Accept manual input for testing |
| `"record"` | Sync: Recording | Record demonstrations for imitation learning |

**Sources:** [docs/CUSTOM_ENV.md:158-163](), [docs/NODE_REFERENCE.md:84-94]()

---

## Integration Patterns

### Training Mode Integration

```mermaid
sequenceDiagram
    participant Player
    participant AIController
    participant Sync
    participant Python
    
    Note over Player,Python: Episode Start
    
    Sync->>AIController: get_action_space()
    AIController-->>Sync: action space definition
    
    loop Training Step
        Sync->>AIController: get_obs()
        AIController-->>Sync: observations
        
        Sync->>AIController: get_reward()
        AIController-->>Sync: reward value
        
        Sync->>Python: Send obs, reward, done
        Python-->>Sync: Return action
        
        Sync->>AIController: set_action(action)
        
        Note over Player,AIController: Physics Process
        Player->>AIController: Read move_action
        Player->>Player: Apply action
        Player->>AIController: Update reward
        
        alt Game Over
            Player->>AIController: done = true<br/>needs_reset = true
        end
        
        alt Needs Reset
            Player->>AIController: Check needs_reset
            Player->>AIController: reset()
            Player->>Player: Reset environment
        end
    end
```

**Diagram: AIController Training Mode Sequence**

**Sources:** [docs/CUSTOM_ENV.md:143-167]()

---

### Multi-Agent Pattern

When using multiple agents in a single scene, each agent has its own AIController instance:

```gdscript
# Example: Multiple agents
# Each Player node has its own AIController child
Player1
  ├─ AIController3D (instance 1)
  └─ Sensors

Player2
  ├─ AIController3D (instance 2)
  └─ Sensors

# Sync node discovers all AIControllers via "AGENT" group
```

The Sync node automatically discovers all AIController instances by querying nodes in the `"AGENT"` group. Each AIController must be added to this group in the Godot editor.

**Adding to AGENT Group:**
1. Select AIController node
2. Click "Node" tab (next to Inspector)
3. Click "Groups"
4. Type "AGENT"
5. Click "Add"

**Sources:** [docs/CUSTOM_ENV.md:188-190]()

---

### Sensor Integration Pattern

AIController can access child sensor nodes to include sensor data in observations:

```gdscript
# Sensors are typically children of AIController
@onready var raycast_sensor = $RayCastSensor3D
@onready var grid_sensor = $GridSensor3D

func get_obs() -> Dictionary:
    var sensor_obs = raycast_sensor.get_observation()
    var grid_obs = grid_sensor.get_observation()
    
    return {
        "obs": [ball_pos.x, ball_pos.z],
        "raycast": sensor_obs,
        "grid": grid_obs
    }
```

For detailed sensor configuration, see [Sensors](#3.3).

**Sources:** [docs/CUSTOM_ENV.md:192-197](), [docs/NODE_REFERENCE.md:119-249]()

---

## Script Extension Example

Complete example showing the extension pattern:

```gdscript
extends AIController3D

# Action storage
var move_action: float = 0.0

# Required method implementations
func get_obs() -> Dictionary:
    var ball_pos = to_local(_player.ball.global_position)
    var ball_vel = to_local(_player.ball.linear_velocity)
    var obs = [ball_pos.x, ball_pos.z, ball_vel.x/10.0, ball_vel.z/10.0]
    return {"obs": obs}

func get_reward() -> float:
    return reward

func get_action_space() -> Dictionary:
    return {
        "move_action": {
            "size": 1,
            "action_type": "continuous"
        }
    }

func set_action(action) -> void:
    move_action = clamp(action["move_action"][0], -1.0, 1.0)
```

**File Reference:** [docs/CUSTOM_ENV.md:105-132]()

---

## Common Issues and Solutions

### Issue: "Invalid get index '0' (on base: 'Array[Node]')"

**Cause:** AIController not added to "AGENT" group.

**Solution:** Add the AIController node to the "AGENT" group in the Godot editor.

**Sources:** [docs/CUSTOM_ENV.md:188-190]()

---

### Issue: Episode statistics not appearing

**Cause:** Episodes never ending (no resets triggered).

**Solution:** Ensure either:
- `reset_after` property is set to a reasonable value, or
- Game over conditions set `done = true` and `needs_reset = true`, or
- Manual episode termination logic is implemented

**Sources:** [docs/NODE_REFERENCE.md:61-63]()

---

### Issue: Actions not being applied

**Cause:** Forgetting to read stored action variables in `_physics_process()`.

**Solution:** After `set_action()` stores the action, read it in your physics loop:

```gdscript
func _physics_process(delta):
    if ai_controller.needs_reset:
        # ... reset logic
        return
    
    # Read the stored action
    var movement = ai_controller.move_action
    apply_movement(movement)
```

**Sources:** [docs/CUSTOM_ENV.md:152-163]()

---

## Summary

The AIController node serves as the primary interface between Godot game logic and the Python RL training system. It requires implementation of four methods (`get_obs`, `get_reward`, `get_action_space`, `set_action`), manages episode lifecycle through `needs_reset` and `done` flags, and integrates with sensors and the Sync node to enable agent training and inference.

**Key Implementation Steps:**
1. Add AIController2D/3D as child of player node
2. Extend the script to implement four required methods
3. Add node to "AGENT" group
4. Call `init()` from parent's `_ready()`
5. Handle `needs_reset` flag in `_physics_process()`
6. Set `done` and `needs_reset` on game over conditions

**Sources:** [docs/CUSTOM_ENV.md:47-190](), [docs/NODE_REFERENCE.md:11-64]()

---

# Page: Sync Node

# Sync Node

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/NODE_REFERENCE.md](docs/NODE_REFERENCE.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)

</details>



## Purpose and Scope

This document covers the **Sync Node** (`Sync`), the central Godot-side node responsible for coordinating communication between the game engine and Python training processes. The Sync Node acts as the TCP socket server, manages training/inference control modes, and aggregates observations/rewards from multiple `AIController` instances. 

For information about the Python-side communication counterpart, see [GodotEnv Class](#2.1). For details on implementing individual agent logic, see [AIController Node](#3.1). For the TCP message protocol itself, see [Communication Protocol](#2.2).

---

## Architecture and Role

The Sync Node serves as the **communication hub** in the Godot RL Agents architecture. It sits between the game environment (represented by `AIController` nodes) and the Python training framework (represented by `GodotEnv`).

### Sync Node in System Architecture

```mermaid
graph TB
    subgraph "Python Training Process"
        GodotEnv["GodotEnv<br/>godot_rl/core/godot_env.py"]
        Wrapper["Framework Wrapper<br/>(SB3/RLLib/SF/CleanRL)"]
        
        Wrapper --> GodotEnv
    end
    
    subgraph "Godot Game Engine"
        SyncNode["Sync Node<br/>godot_rl_agents_plugin/sync.gd"]
        
        subgraph "Agent Instances"
            AI1["AIController #1"]
            AI2["AIController #2"]
            AI3["AIController #N"]
        end
        
        subgraph "Game Logic"
            Sensors["Sensors<br/>(RayCast/Grid/Camera)"]
            GameObjects["Environment State"]
        end
        
        AI1 --> SyncNode
        AI2 --> SyncNode
        AI3 --> SyncNode
        
        Sensors --> AI1
        Sensors --> AI2
        Sensors --> AI3
        
        GameObjects --> AI1
        GameObjects --> AI2
        GameObjects --> AI3
    end
    
    GodotEnv <-->|"TCP Socket<br/>JSON Messages<br/>Port: 11008+"| SyncNode
    
    SyncNode -->|"set_action()"| AI1
    SyncNode -->|"set_action()"| AI2
    SyncNode -->|"set_action()"| AI3
    
    AI1 -->|"get_obs()<br/>get_reward()<br/>done flag"| SyncNode
    AI2 -->|"get_obs()<br/>get_reward()<br/>done flag"| SyncNode
    AI3 -->|"get_obs()<br/>get_reward()<br/>done flag"| SyncNode
```

The Sync Node's responsibilities include:

1. **Socket Server Management**: Establishes and maintains TCP socket connection on a specified port (default: 11008)
2. **Agent Discovery**: Finds all `AIController` nodes in the scene by searching for nodes in the `"AGENTS"` group
3. **Data Aggregation**: Collects observations, rewards, and termination flags from all `AIController` instances
4. **Action Distribution**: Distributes actions received from Python to corresponding `AIController` instances
5. **Control Mode Management**: Switches between Training, Human, and ONNX Inference modes
6. **Physics Control**: Manages simulation speed via the `Speed Up` property and action repeat intervals

Sources: [docs/CUSTOM_ENV.md:169-189](), [docs/NODE_REFERENCE.md:65-117](), Diagram 1 from system architecture

---

## Control Modes

The Sync Node supports three distinct control modes, configured via the `control_mode` property in the Godot Inspector.

### Control Mode States

```mermaid
stateDiagram-v2
    [*] --> Training
    [*] --> Human
    [*] --> OnnxInference
    
    state Training {
        [*] --> WaitConnection: Start TCP Server
        WaitConnection --> Connected: Python Client Connects
        Connected --> HandshakeExchange: Exchange env_info
        HandshakeExchange --> TrainingLoop: Begin Episode
        
        state TrainingLoop {
            [*] --> WaitAction
            WaitAction --> ExecuteAction: Receive action JSON
            ExecuteAction --> CollectData: Run action_repeat steps
            CollectData --> SendObservations: Aggregate from AIControllers
            SendObservations --> WaitAction
            SendObservations --> [*]: Episode Done
        }
        
        TrainingLoop --> TrainingLoop: Continue Training
    }
    
    state Human {
        [*] --> SetHeuristic: ai_controller.heuristic = "human"
        SetHeuristic --> ManualControl: User inputs control agent
    }
    
    state OnnxInference {
        [*] --> LoadModel: Load .onnx file
        LoadModel --> OnnxLoop: Initialize ONNXInference
        
        state OnnxLoop {
            [*] --> CollectObs
            CollectObs --> RunInference: Forward pass through model
            RunInference --> SetActions: Distribute to AIControllers
            SetActions --> CollectObs
        }
    }
```

### Training Mode

In **Training** mode, the Sync Node establishes a TCP server and waits for a Python client connection.

**Workflow**:
1. On `_ready()`, the Sync Node calls `_initialize_training()` which creates a TCP server on the specified port
2. Waits for a Python `GodotEnv` instance to connect
3. Performs handshake to exchange environment information (action/observation spaces)
4. Enters training loop, alternating between:
   - Receiving action JSON from Python
   - Executing actions for `action_repeat` physics steps
   - Collecting observations/rewards/dones from all `AIController` instances
   - Sending aggregated data back to Python

**Key Code References**:
- Server initialization: [godot_rl_agents_plugin/sync.gd]() (TCP server setup)
- Message handling: [godot_rl_agents_plugin/sync.gd]() (JSON send/receive)

### Human Mode

In **Human** mode, the Sync Node sets each `AIController`'s `heuristic` property to `"human"`, allowing manual testing of the environment.

**Implementation Pattern**:
```gdscript
# In AIController extended script
var movement : float
if ai_controller.heuristic == "human":
    movement = Input.get_axis("rotate_anticlockwise", "rotate_clockwise")
else:
    movement = ai_controller.move_action
```

This mode is useful for:
- Testing environment mechanics without training
- Recording expert demonstrations for imitation learning
- Debugging reward functions and termination conditions

### ONNX Inference Mode

In **ONNX Inference** mode, the Sync Node loads a trained `.onnx` model file and runs local inference without requiring Python.

**Requirements**:
- Godot with C#/.NET support
- `.csproj` file in the project
- Valid `.onnx` model file specified in `onnx_model_path` property

**Workflow**:
1. Loads ONNX model from `onnx_model_path`
2. Each physics step:
   - Collects observations from all `AIController` instances
   - Runs forward pass through ONNX model
   - Distributes predicted actions to `AIController` instances

**Use Cases**:
- Production deployment without Python runtime
- Rapid iteration during development
- Standalone game builds with trained AI

Sources: [docs/NODE_REFERENCE.md:71-100](), [docs/CUSTOM_ENV.md:159-167]()

---

## Configuration Properties

The Sync Node exposes several properties configurable in the Godot Inspector.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `control_mode` | Enum | Training | Controls operation mode: Training, Human, or Onnx Inference |
| `action_repeat` | int | 8 | Number of physics steps to execute per action received |
| `speed_up` | int | 1 | Physics timestep multiplier for faster training |
| `onnx_model_path` | String | "" | Path to `.onnx` model file (for Onnx Inference mode) |
| `sync_to_physics` | bool | true | Whether to synchronize with physics frame rate |
| `onnx_inference_mode` | String | "performance" | ONNX runtime optimization mode |

### Action Repeat

The `action_repeat` property controls how many physics frames the environment executes before exchanging data with Python.

**Impact on Training**:
- **Higher values** (e.g., 8): Fewer network round-trips, faster wall-clock time, coarser temporal resolution
- **Lower values** (e.g., 1): More frequent observations, finer control, slower training due to communication overhead

**Example Configuration**:
```gdscript
# In Godot Inspector
action_repeat = 8  # Execute action for 8 physics steps before next action

# Result: If physics runs at 60 FPS with action_repeat=8
# Effective decision frequency: 60/8 = 7.5 decisions per second
```

Sensors and reward calculations also run at the reduced frequency when `action_repeat > 1`, further improving performance.

### Speed Up

The `speed_up` property multiplies the physics timestep, allowing the simulation to run faster than real-time.

**Configuration Example**:
```gdscript
# In Godot Inspector
speed_up = 4  # Run physics 4x faster

# If normal physics delta = 1/60 = 0.01667s
# Accelerated delta = 0.01667 * 4 = 0.06667s per frame
```

**Considerations**:
- **Stability**: High speed-up values may cause physics instabilities
- **Rendering**: Visual rendering may appear choppy but training is unaffected
- **Best Practice**: Start with `speed_up=1`, then gradually increase while monitoring environment stability

Sources: [docs/NODE_REFERENCE.md:102-112](), [docs/CUSTOM_ENV.md:182-186]()

---

## Communication Protocol Integration

The Sync Node implements the Godot side of the TCP socket-based JSON protocol.

### Message Flow During Training Step

```mermaid
sequenceDiagram
    participant Python as "GodotEnv<br/>(Python)"
    participant Socket as "TCP Socket<br/>Port 11008+"
    participant Sync as "Sync Node<br/>sync.gd"
    participant AIs as "AIController[]<br/>AGENTS group"
    
    Note over Python,AIs: Handshake Phase (Once at Start)
    
    Python->>Socket: Connect to port
    Socket->>Sync: Connection established
    Sync->>AIs: Collect env_info<br/>(action_space, obs_space)
    AIs-->>Sync: Return spaces
    Sync->>Socket: Send env_info JSON
    Socket->>Python: Environment info
    
    Note over Python,AIs: Training Loop (Repeated)
    
    Python->>Socket: Send action JSON<br/>{"type": "action", "action": [...]}
    Socket->>Sync: Receive message
    Sync->>Sync: Parse JSON, extract actions
    
    loop For each AIController
        Sync->>AIs: set_action(action[i])
    end
    
    Sync->>Sync: Execute action_repeat<br/>physics steps
    
    loop For each AIController
        Sync->>AIs: get_obs()
        AIs-->>Sync: Observations dict
        Sync->>AIs: get_reward()
        AIs-->>Sync: Reward float
        Sync->>AIs: Check done/needs_reset
        AIs-->>Sync: Termination flags
    end
    
    Sync->>Sync: Aggregate data<br/>Build response JSON
    Sync->>Socket: Send obs/reward/done JSON
    Socket->>Python: Environment step result
    
    Note over Python,AIs: Repeat until episode done
```

### Environment Info Exchange

On initial connection, the Sync Node sends environment metadata to Python:

```json
{
    "type": "env_info",
    "action_space": {
        "agent_0": {"move_action": {"size": 1, "action_type": "continuous"}},
        "agent_1": {"move_action": {"size": 1, "action_type": "continuous"}}
    },
    "observation_space": {
        "agent_0": {"obs": {"size": [4], "space": "box"}},
        "agent_1": {"obs": {"size": [4], "space": "box"}}
    },
    "n_agents": 2
}
```

The Sync Node collects this information by:
1. Finding all nodes in the `"AGENTS"` group via `get_tree().get_nodes_in_group("AGENTS")`
2. Calling `get_action_space()` and `get_obs_space()` on each `AIController`
3. Aggregating into a single JSON structure

### Action Distribution

When the Sync Node receives an action message:

```json
{
    "type": "action",
    "action": [[0.5], [-0.3]]  // Actions for agent_0, agent_1
}
```

It distributes actions by:
1. Parsing the JSON message
2. Iterating through `AIController` instances
3. Calling `set_action(action[i])` on each controller

**Code Pattern**:
```gdscript
# Pseudocode from sync.gd
var actions = JSON.parse_string(received_message)["action"]
var ai_controllers = get_tree().get_nodes_in_group("AGENTS")
for i in range(ai_controllers.size()):
    ai_controllers[i].set_action(actions[i])
```

### Observation Collection

After executing `action_repeat` physics steps, the Sync Node collects observations:

```json
{
    "type": "step",
    "obs": [
        {"obs": [1.2, -0.5, 0.1, 0.3]},  // agent_0
        {"obs": [0.8, 0.2, -0.1, 0.4]}   // agent_1
    ],
    "reward": [1.0, 0.5],
    "done": [false, false],
    "info": [{}, {}]
}
```

**Collection Process**:
1. Iterate through all `AIController` nodes
2. Call `get_obs()` to retrieve observation dictionary
3. Call `get_reward()` to get scalar reward
4. Check `done` and `needs_reset` flags for termination
5. Aggregate into JSON structure and send to Python

Sources: [docs/CUSTOM_ENV.md:169-191](), Diagram 4 from system architecture

---

## Command Line Arguments

The Sync Node can receive and parse command-line arguments passed from Python when launching the Godot executable.

### Argument Passing Mechanism

```mermaid
graph LR
    PythonScript["Python Training Script<br/>StableBaselinesGodotEnv"]
    -->|"Launch with args"| GodotExec["Godot Executable<br/>--port=11008<br/>--env_seed=42<br/>--starting_level=RainbowRoad"]
    
    GodotExec --> SyncNode["Sync Node<br/>sync.gd"]
    SyncNode --> ParseArgs["args Dictionary<br/>{'port': '11008',<br/>'env_seed': '42',<br/>'starting_level': 'RainbowRoad'}"]
    
    ParseArgs --> GameLogic["Game Logic<br/>Access via sync.args"]
```

### Usage Example

**Python Side**:
```python
from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv

env = StableBaselinesGodotEnv(
    env_path="path/to/executable",
    port=11008,
    env_seed=42,
    speedup=1,
    starting_level="RainbowRoad"  # Custom argument
)
```

**Godot Side** (accessing in game logic):
```gdscript
# In any script with access to the Sync node
func get_starting_level():
    var sync_node = get_node("/root/Sync")  # Adjust path as needed
    return sync_node.args.get("starting_level", "DefaultLevel")

func _ready():
    var level = get_starting_level()
    print("Starting level: ", level)  # Prints: Starting level: RainbowRoad
```

### Available Arguments

| Argument | Type | Source | Description |
|----------|------|--------|-------------|
| `--port` | int | Auto | TCP port for communication |
| `--env_seed` | int | Python | Random seed for environment |
| `--speedup` | int | Python | Physics speed multiplier |
| Custom args | any | Python | User-defined configuration passed as kwargs to wrapper |

The Sync Node stores all arguments in an `args` dictionary accessible from GDScript, enabling runtime configuration of environment difficulty, level selection, character selection, or any other parameters.

Sources: [docs/CUSTOM_ENV.md:199-240]()

---

## Scene Integration

### Adding the Sync Node

**Step-by-step Process**:

1. Open the training scene (e.g., `train.tscn`)
2. Right-click the root node → **Add Child Node**
3. Search for `"Sync"` → Select **Godot RL Agents Sync**
4. Configure properties in the Inspector

**Scene Hierarchy Example**:
```
train.tscn (Root Node)
├── Sync (Godot RL Agents Sync)
├── Environment
│   ├── Player (with AIController)
│   ├── Player2 (with AIController)
│   └── GameObjects
└── Camera
```

### AIController Group Registration

For the Sync Node to discover `AIController` instances, they must be registered in the `"AGENTS"` group.

**Adding Group Membership**:
1. Select the `AIController` node
2. Click the **Node** tab (next to Inspector)
3. Click **Groups**
4. Type `"AGENTS"` in the text field
5. Click **Add**

**Verification**:
```gdscript
# In Sync node or debug script
var agents = get_tree().get_nodes_in_group("AGENTS")
print("Found ", agents.size(), " agents")
```

### Multi-Instance Environments

The Sync Node supports multiple parallel environment instances within a single scene for faster training.

**Pattern**:
```
train.tscn
├── Sync (single instance)
├── Environment1
│   ├── Player (AIController in "AGENTS" group)
│   └── Ball
├── Environment2
│   ├── Player (AIController in "AGENTS" group)
│   └── Ball
└── Environment3
    ├── Player (AIController in "AGENTS" group)
    └── Ball
```

All `AIController` instances across all environment copies communicate with the single Sync Node, which aggregates their observations and distributes actions from Python.

Sources: [docs/CUSTOM_ENV.md:169-191](), [docs/NODE_REFERENCE.md:65-68]()

---

## Lifecycle Management

### Initialization Sequence

```mermaid
stateDiagram-v2
    [*] --> SceneLoaded
    
    SceneLoaded --> ReadyCallback: _ready() called
    
    state ReadyCallback {
        [*] --> ParseArgs: Parse command line args
        ParseArgs --> DiscoverAgents: Find nodes in "AGENTS" group
        DiscoverAgents --> CheckMode: Examine control_mode
        
        CheckMode --> InitTraining: control_mode == Training
        CheckMode --> InitHuman: control_mode == Human
        CheckMode --> InitOnnx: control_mode == Onnx Inference
        
        InitTraining --> CreateTCPServer
        CreateTCPServer --> WaitConnection
        
        InitHuman --> SetHeuristic: Set ai_controller.heuristic = "human"
        
        InitOnnx --> LoadOnnxModel
        LoadOnnxModel --> InitOnnxInference
    }
    
    WaitConnection --> Connected: Python client connects
    SetHeuristic --> Ready
    InitOnnxInference --> Ready
    Connected --> Handshake
    Handshake --> Ready
    
    Ready --> PhysicsProcess: Begin game loop
    
    PhysicsProcess --> [*]: Scene unloaded
```

### Physics Process Loop

The Sync Node's `_physics_process(delta)` method executes each physics frame:

**Training Mode Logic**:
```gdscript
func _physics_process(delta):
    if control_mode == TRAINING:
        _physics_step_counter += 1
        
        if _physics_step_counter >= action_repeat:
            _physics_step_counter = 0
            
            # Collect observations from all AIControllers
            var observations = []
            var rewards = []
            var dones = []
            var infos = []
            
            for ai_controller in ai_controllers:
                observations.append(ai_controller.get_obs())
                rewards.append(ai_controller.get_reward())
                dones.append(ai_controller.done)
                infos.append({})
            
            # Send to Python
            send_step_data(observations, rewards, dones, infos)
            
            # Wait for actions
            var actions = receive_actions()
            
            # Distribute actions
            for i in range(ai_controllers.size()):
                ai_controllers[i].set_action(actions[i])
```

**Key Points**:
- Only communicates with Python every `action_repeat` physics frames
- Aggregates data from all `AIController` instances in a single message
- Blocks execution while waiting for actions from Python (synchronous protocol)

### Episode Reset Handling

When an `AIController` sets `needs_reset = true`:

1. The `AIController` stops updating until `reset()` is called
2. The `done` flag is set to `true`
3. The Sync Node includes `done=true` in the next step message to Python
4. Python's `GodotEnv.reset()` sends a reset command
5. The Sync Node triggers reset logic in the game environment
6. The `AIController.reset()` method clears `needs_reset` and resets internal state

**Reset Pattern in Player Script**:
```gdscript
func _physics_process(delta):
    if ai_controller.needs_reset:
        ai_controller.reset()
        ball.reset()
        position = starting_position
        return  # Skip this frame
    
    # Normal game logic
    var movement = ai_controller.move_action
    rotate_y(movement * delta * rotation_speed)
```

Sources: [docs/CUSTOM_ENV.md:148-167](), [docs/NODE_REFERENCE.md:20-63]()

---

## Troubleshooting

### Common Issues

**Issue**: "Invalid get index '0' (on base: 'Array[Node]')"

**Cause**: No `AIController` nodes are registered in the `"AGENTS"` group.

**Solution**: 
1. Select each `AIController` node
2. Node tab → Groups → Type "AGENTS" → Add
3. Verify with: `get_tree().get_nodes_in_group("AGENTS").size()`

---

**Issue**: Training hangs at "Waiting for connection..."

**Cause**: Port mismatch between Python and Godot, or firewall blocking.

**Solution**:
1. Check Python uses same port: `GodotEnv(port=11008)`
2. Check Godot receives correct port: `print(args.get("port"))`
3. Verify no other process is using the port: `netstat -an | grep 11008`
4. Try a different port: `port=11009`

---

**Issue**: ONNX inference fails with "ONNXInference not found"

**Cause**: Missing C# support or `.csproj` file.

**Solution**:
1. Download Godot with .NET support (not standard version)
2. Create `.csproj` file in project root
3. Verify C# support: Project → Project Settings → Dotnet

---

**Issue**: Physics runs too slowly during training

**Cause**: Low `speed_up` value or high `action_repeat`.

**Solution**:
1. Increase `speed_up` (start with 4, adjust based on stability)
2. Increase `action_repeat` (e.g., 8 or 16) if temporal resolution allows
3. Export executable instead of training in editor (better performance)

Sources: [docs/NODE_REFERENCE.md:99-100](), [docs/CUSTOM_ENV.md:188-191]()

---

## Summary

The Sync Node is the **central coordinator** in the Godot RL Agents architecture, responsible for:

| Responsibility | Implementation |
|----------------|----------------|
| TCP Server | Listens on configurable port (default 11008) |
| Agent Discovery | Finds `AIController` nodes via `"AGENTS"` group |
| Data Aggregation | Collects observations, rewards, termination flags |
| Action Distribution | Routes actions from Python to individual agents |
| Control Modes | Training, Human, ONNX Inference |
| Performance | `action_repeat` and `speed_up` properties |
| Configuration | Command-line argument parsing and storage |

**Key Files**:
- Sync Node implementation: [godot_rl_agents_plugin/sync.gd]()
- Python counterpart: [godot_rl/core/godot_env.py]()
- Usage examples: [docs/CUSTOM_ENV.md]()

**Related Pages**:
- [AIController Node](#3.1) - Individual agent logic implementation
- [GodotEnv Class](#2.1) - Python-side communication counterpart
- [Communication Protocol](#2.2) - Detailed message format specifications
- [ONNX Model Export and Deployment](#6.4) - Inference mode setup

Sources: [docs/CUSTOM_ENV.md:169-240](), [docs/NODE_REFERENCE.md:65-117]()

---

# Page: Sensors

# Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/NODE_REFERENCE.md](docs/NODE_REFERENCE.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)

</details>



## Purpose and Scope

This page documents the sensor nodes available in the Godot RL Agents plugin for gathering environmental observations. Sensors are optional components that can be added as children of an `AIController` node to enrich the observation data available to RL agents. The sensor data is typically accessed within the `get_obs()` method of an extended AIController script.

For information about the AIController node itself and how to implement observation methods, see [AIController Node](#3.1). For details on defining observation spaces that incorporate sensor data, see [Defining Observation and Action Spaces](#4.3).

**Sources:** [docs/CUSTOM_ENV.md:192-198](), [docs/NODE_REFERENCE.md:1-4]()

---

## Sensor Types Overview

The Godot RL Agents plugin provides three categories of sensors, each available in both 2D and 3D variants:

| Sensor Type | Variants | Primary Use Case | Detection Method |
|-------------|----------|------------------|------------------|
| **RayCastSensor** | RayCastSensor2D, RayCastSensor3D | Distance and direction to nearby objects | Cone of raycasts |
| **GridSensor** | GridSensor2D, GridSensor3D | Multi-category object detection in local area | Grid of area nodes |
| **CameraSensor** | CameraSensor3D | Visual observations for CNN-based policies | Camera rendering |

All sensors are added as child nodes of an AIController and automatically provide their observations through the AIController's interface.

**Sources:** [docs/NODE_REFERENCE.md:118-248](), [docs/CUSTOM_ENV.md:192-198]()

---

## Sensor Architecture

```mermaid
graph TB
    subgraph "Godot Scene Hierarchy"
        Player["Player Node"]
        AIController["AIController3D/2D<br/>(Extended Script)"]
        RayCast["RayCastSensor3D/2D"]
        Grid["GridSensor3D/2D"]
        Camera["CameraSensor3D"]
        
        Player --> AIController
        AIController --> RayCast
        AIController --> Grid
        AIController --> Camera
    end
    
    subgraph "Physics/Rendering Systems"
        PhysicsLayers["Physics Layers<br/>(Collision Mask)"]
        Areas["Area3D/2D Nodes"]
        Bodies["RigidBody/CharacterBody"]
        Viewport["Viewport Rendering"]
        
        RayCast -.->|"Detects via<br/>collision_mask"| PhysicsLayers
        Grid -.->|"Detects via<br/>detection_mask"| PhysicsLayers
        Camera -.->|"Renders scene"| Viewport
        
        PhysicsLayers --> Areas
        PhysicsLayers --> Bodies
    end
    
    subgraph "Observation Pipeline"
        GetObs["get_obs() method"]
        SensorData["Sensor observation arrays"]
        ObsDict["Observation Dictionary<br/>{'obs': [...], 'sensor_name': [...]}"]
        
        RayCast -->|"Raycast hit data"| SensorData
        Grid -->|"Grid cell data"| SensorData
        Camera -->|"Pixel data (hex)"| SensorData
        
        AIController -.->|"Calls get_obs()"| GetObs
        GetObs --> SensorData
        SensorData --> ObsDict
    end
    
    ObsDict ==>|"Sent to Python"| PythonEnv["GodotEnv"]
```

**Sources:** [docs/NODE_REFERENCE.md:118-248](), [docs/CUSTOM_ENV.md:111-132]()

---

## RayCastSensor

The RayCastSensor casts a cone of rays from its origin to detect objects in the environment. It provides distance and collision information for each ray, making it suitable for agents that need directional awareness of nearby objects.

### Variants

- **RayCastSensor2D**: Casts rays in a 2D plane
- **RayCastSensor3D**: Casts rays in a 3D cone shape

### Ray Detection Mechanism

```mermaid
graph LR
    subgraph "RayCastSensor3D Configuration"
        Origin["Sensor Origin<br/>(Node Position)"]
        ConeParams["Cone Parameters<br/>n_rays_width<br/>n_rays_height<br/>cone_width<br/>cone_height<br/>ray_length"]
    end
    
    subgraph "Ray Grid Generation"
        RayArray["Ray Array<br/>(width × height)"]
        Ray1["Ray 1"]
        Ray2["Ray 2"]
        RayN["Ray N..."]
        
        ConeParams --> RayArray
        RayArray --> Ray1
        RayArray --> Ray2
        RayArray --> RayN
    end
    
    subgraph "Collision Detection"
        CollisionMask["collision_mask<br/>(Physics Layers)"]
        ClassMask["boolean_class_mask<br/>(Optional Class)"]
        
        Ray1 -.->|"Checks layers"| CollisionMask
        Ray1 -.->|"Class check"| ClassMask
    end
    
    subgraph "Output Data"
        HitData["Per-ray observations:<br/>- Distance (normalized)<br/>- Class boolean (optional)"]
    end
    
    Ray1 --> HitData
    Ray2 --> HitData
    RayN --> HitData
    
    CollisionMask --> HitData
    ClassMask --> HitData
```

### Key Properties (3D Variant)

**Collision Configuration:**
- `collision_mask`: Physics layers that rays will detect. Only objects in these layers are detected by the sensor.
- `boolean_class_mask`: Secondary physics layer mask for class differentiation when `class_sensor` is enabled.
- `collide_with_areas`: Boolean flag to enable collision with Area nodes.
- `collide_with_bodies`: Boolean flag to enable collision with physics bodies.

**Ray Geometry:**
- `n_rays_width`: Number of rays horizontally across the cone.
- `n_rays_height`: Number of rays vertically across the cone.
- `ray_length`: Maximum distance each ray extends from the origin.
- `cone_width`: Horizontal angle span of the ray cone in degrees.
- `cone_height`: Vertical angle span of the ray cone in degrees.

**Detection Features:**
- `class_sensor`: When enabled, differentiates objects in `collision_mask` from those also in `boolean_class_mask`. This provides binary class information per ray (e.g., distinguishing walls from collectibles).

The total number of rays cast is `n_rays_width × n_rays_height`. Each ray returns a normalized distance value (0.0 to 1.0) and optionally a class boolean.

**Sources:** [docs/NODE_REFERENCE.md:120-180]()

### Properties Specific to 2D Variant

The RayCastSensor2D differs from the 3D variant in the following ways:

- `n_rays`: Single parameter for total ray count (replaces width/height parameters).
- `debug_draw`: Boolean flag to visualize rays in the editor and during gameplay.
- No `class_sensor` or `boolean_class_mask` properties.

The 2D variant casts rays in a circular pattern around the sensor origin.

**Sources:** [docs/NODE_REFERENCE.md:180-191]()

### Usage in Observations

RayCastSensor data is accessed through the AIController's `get_obs()` method. Example environments that use RayCastSensor include BallChase, 3DCarParking, and others in the examples repository.

**Sources:** [docs/NODE_REFERENCE.md:124-129]()

---

## GridSensor

The GridSensor uses a grid of area nodes to detect objects in multiple categories simultaneously. This is useful for agents that need to distinguish between different object types (collectibles, obstacles, enemies, etc.) in a structured spatial grid around them.

### Variants

- **GridSensor2D**: Grid laid out in X and Y axes
- **GridSensor3D**: Grid laid out in X and Z axes

### Grid Detection Architecture

```mermaid
graph TB
    subgraph "GridSensor3D Configuration"
        GridParams["Grid Parameters<br/>cell_width<br/>cell_height<br/>grid_size_x<br/>grid_size_z"]
        DetectionMask["detection_mask<br/>(Multi-layer support)"]
    end
    
    subgraph "Grid Cell Array"
        CellGrid["Cell Grid Matrix<br/>(grid_size_x × grid_size_z)"]
        Cell00["Cell[0,0]<br/>Area3D"]
        Cell01["Cell[0,1]<br/>Area3D"]
        Cell10["Cell[1,0]<br/>Area3D"]
        CellNM["Cell[N,M]<br/>Area3D"]
        
        GridParams --> CellGrid
        CellGrid --> Cell00
        CellGrid --> Cell01
        CellGrid --> Cell10
        CellGrid --> CellNM
    end
    
    subgraph "Detection Layers"
        Layer1["Layer 1: Collectibles"]
        Layer2["Layer 2: Avoidables"]
        Layer3["Layer 3: Walls"]
        LayerN["Layer N..."]
        
        DetectionMask --> Layer1
        DetectionMask --> Layer2
        DetectionMask --> Layer3
        DetectionMask --> LayerN
    end
    
    subgraph "Per-Cell Detection"
        Cell00 -.->|"Overlaps check"| Layer1
        Cell00 -.->|"Overlaps check"| Layer2
        Cell00 -.->|"Overlaps check"| Layer3
        Cell00 -.->|"Overlaps check"| LayerN
    end
    
    subgraph "Output Data"
        GridObs["Grid observations:<br/>One channel per layer<br/>Binary presence per cell<br/>Shape: (layers × grid_x × grid_z)"]
    end
    
    Cell00 --> GridObs
    Cell01 --> GridObs
    Cell10 --> GridObs
    CellNM --> GridObs
```

### Key Properties (3D Variant)

**Grid Geometry:**
- `cell_width`: Width of each individual cell in world units.
- `cell_height`: Height of each individual cell in world units.
- `grid_size_x`: Number of cells along the X axis.
- `grid_size_z`: Number of cells along the Z axis.

The total grid contains `grid_size_x × grid_size_z` cells, centered on the sensor's position.

**Detection Configuration:**
- `detection_mask`: Physics layers to detect. Multiple layers can be selected, and each layer represents a different category of objects. The sensor outputs one observation channel per layer.
- `collide_with_areas`: Boolean flag to detect Area nodes.
- `collide_with_bodies`: Boolean flag to detect physics body nodes.

**Visualization:**
- `debug_view`: When enabled, displays the grid and detected collisions in the game viewport for debugging purposes.

The GridSensor outputs binary presence data for each cell and each detection layer, making it effective for multi-category spatial awareness.

**Sources:** [docs/NODE_REFERENCE.md:192-242]()

### Properties Specific to 2D Variant

The GridSensor2D is identical to the 3D variant except that grid dimensions use X and Y axes instead of X and Z axes:

- `grid_size_x`: Number of cells along the X axis.
- `grid_size_y`: Number of cells along the Y axis (replaces `grid_size_z`).

**Sources:** [docs/NODE_REFERENCE.md:240-242]()

### Usage Example

The Ships example environment uses GridSensor to detect multiple object categories simultaneously in a top-down 2D environment.

**Sources:** [docs/NODE_REFERENCE.md:198-201]()

---

## CameraSensor

The CameraSensor provides visual observations by rendering the scene from a camera's perspective. This enables CNN-based policies that process image data.

### Camera Rendering Pipeline

```mermaid
graph LR
    subgraph "CameraSensor3D Node"
        Camera["Camera3D Component"]
        Resolution["Render Resolution"]
        ViewportSettings["Viewport Configuration"]
    end
    
    subgraph "Rendering"
        Scene["Game Scene"]
        Viewport["Viewport Rendering"]
        PixelBuffer["Pixel Buffer<br/>(RGB/RGBA)"]
        
        Camera -.->|"Views"| Scene
        Scene --> Viewport
        Viewport --> PixelBuffer
    end
    
    subgraph "Observation Processing"
        HexEncoding["Hex Encoding<br/>(for transmission)"]
        ObsDict["Observation Dictionary<br/>{'camera_obs': hex_string}"]
        
        PixelBuffer --> HexEncoding
        HexEncoding --> ObsDict
    end
    
    subgraph "Python Side"
        Decode["_process_obs()<br/>Hex decode"]
        ImageArray["2D Image Array<br/>(height × width × channels)"]
        
        ObsDict ==>|"TCP/JSON"| Decode
        Decode --> ImageArray
    end
```

### Configuration

The CameraSensor renders the scene from its camera's perspective. The rendered image is hex-encoded for transmission over the TCP protocol and decoded on the Python side in the `_process_obs()` method.

**Usage Example:**

The VirtualCamera example environment demonstrates using CameraSensor for visual observations.

**Sources:** [docs/NODE_REFERENCE.md:244-248]()

---

## Integration with AIController

### Scene Hierarchy Setup

Sensors are added as child nodes of an AIController node. The typical scene hierarchy:

```
Player (Node3D/Node2D)
└── AIController3D/2D
    ├── RayCastSensor3D/2D (optional)
    ├── GridSensor3D/2D (optional)
    └── CameraSensor3D (optional)
```

**Sources:** [docs/CUSTOM_ENV.md:47-56](), [docs/NODE_REFERENCE.md:11-16]()

### Accessing Sensor Data in get_obs()

Sensor observations are accessed within the extended AIController script's `get_obs()` method. The AIController base class provides access to attached sensor nodes, and their observation data can be retrieved and included in the returned observation dictionary.

Example pattern from the custom environment tutorial showing manual observation construction:

```gdscript
func get_obs() -> Dictionary:
    var ball_pos = to_local(_player.ball.global_position)
    var ball_vel = to_local(_player.ball.linear_velocity)
    var obs = [ball_pos.x, ball_pos.z, ball_vel.x/10.0, ball_vel.z/10.0]
    return {"obs": obs}
```

When sensors are attached, their data would be included in the observation dictionary as additional keys (e.g., `{"obs": [...], "raycast_obs": [...], "grid_obs": [...]}`).

**Sources:** [docs/CUSTOM_ENV.md:111-117]()

### Sensor Data Flow

```mermaid
sequenceDiagram
    participant Physics as "Physics Process"
    participant Sensor as "Sensor Nodes<br/>(RayCast/Grid/Camera)"
    participant AIController as "AIController<br/>(Extended)"
    participant Sync as "Sync Node"
    participant Python as "GodotEnv (Python)"
    
    Note over Physics,Python: Every action_repeat steps
    
    Physics->>Sensor: Update sensor state
    Sensor->>Sensor: Cast rays / Update grid / Render
    
    Sync->>AIController: Request get_obs()
    AIController->>Sensor: Query sensor data
    Sensor-->>AIController: Return observations
    AIController->>AIController: Construct obs dict
    AIController-->>Sync: Return {"obs": [...], "sensor_obs": [...]}
    
    Sync->>Python: Send JSON with observations
    Note over Sync,Python: Sensors auto-calculated<br/>only at action steps
    
    Python->>Python: _process_obs()<br/>Decode hex images
    Python->>Python: lod_to_dol()<br/>Batch processing
```

**Sources:** [docs/CUSTOM_ENV.md:111-132](), [docs/NODE_REFERENCE.md:102-108]()

---

## Sensor Performance Considerations

### Action Repeat and Sensor Updates

Sensor calculations (raycasts, area queries, camera rendering) are only performed when observations are requested by the Python training server. This occurs every `action_repeat` steps as configured on the Sync node.

Setting a higher `action_repeat` value (e.g., 4 or 8) reduces the frequency of sensor calculations, potentially improving training speed at the cost of temporal resolution.

**Sources:** [docs/NODE_REFERENCE.md:102-108](), [docs/CUSTOM_ENV.md:182-186]()

### Physics Layer Strategy

Using separate physics layers for different object categories allows multiple RayCastSensors with different `collision_mask` values to detect specific object types. This is more efficient than using a single sensor with class differentiation for many object types.

Similarly, GridSensor's multi-layer `detection_mask` enables efficient multi-category detection in a single grid structure.

**Sources:** [docs/NODE_REFERENCE.md:135-146]()

---

# Page: C# Integration

# C# Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/WORKING_WITH_CSHARP.md](docs/WORKING_WITH_CSHARP.md)

</details>



## Purpose and Scope

This document explains how to use C# for game logic when developing reinforcement learning environments with Godot RL Agents. While the plugin natively supports GDScript (the recommended approach), full C# integration is possible through wrapper classes and cross-language scripting techniques. This page covers three integration approaches, the `AIControllerSharp` wrapper system, and considerations for interfacing with GDScript components.

For information about the AIController node itself, see [AIController Node](#3.1). For creating custom environments, see [Creating Custom Environments](#4).

**Sources:** [docs/WORKING_WITH_CSHARP.md:1-8]()

---

## Overview of C# Support

The Godot RL Agents plugin provides native support for GDScript, which is the recommended language for developing RL environments. However, developers who prefer C# or have existing C# game codebases can integrate with the plugin through one of three approaches, each with different trade-offs in complexity and cross-language overhead.

The plugin's core components (`AIController`, `Sync`, and sensor nodes) are implemented in GDScript and communicate with Python training frameworks via the TCP socket protocol described in [Communication Protocol](#2.2). When using C#, developers must bridge between their C# game logic and these GDScript components.

**Sources:** [docs/WORKING_WITH_CSHARP.md:3-8]()

---

## Integration Approaches

### Three Implementation Strategies

The following table compares the three available approaches for integrating C# with Godot RL Agents:

| Approach | AIController Language | Game Logic Language | Cross-Language Required | Wrapper Needed | Complexity |
|----------|----------------------|---------------------|------------------------|----------------|------------|
| **GDScript** | GDScript | GDScript | No | No | Low |
| **CSharp** | GDScript (extended) | C# | Yes (AIController ↔ Game) | No | Medium |
| **CSharpAll** | C# (via wrapper) | C# | Minimal (only for sensors) | Yes | High |

**Sources:** [docs/WORKING_WITH_CSHARP.md:10-21]()

---

### Approach Comparison Diagram

```mermaid
graph TB
    subgraph GDScript["Pure GDScript Approach"]
        GD_AI["AIController.gd<br/>(extended from ai_controller_3d.gd)"]
        GD_Player["Player.gd<br/>(game logic)"]
        GD_Sensors["Sensor Nodes<br/>(GDScript)"]
        
        GD_AI --> GD_Player
        GD_AI --> GD_Sensors
    end
    
    subgraph CSharp["CSharp Hybrid Approach"]
        CS_AI["player_ai_controller.gd<br/>(extended from ai_controller_3d.gd)"]
        CS_Player["Player.cs<br/>(game logic in C#)"]
        CS_Sensors["Sensor Nodes<br/>(GDScript)"]
        
        CS_AI -->|"Cross-Language<br/>Scripting"| CS_Player
        CS_AI --> CS_Sensors
    end
    
    subgraph CSharpAll["CSharpAll Full C# Approach"]
        CSA_Wrapper["AIControllerSharp3D.cs<br/>(C# wrapper)"]
        CSA_AI["PlayerAIController.cs<br/>(extends AIControllerSharp3D)"]
        CSA_Player["Player.cs<br/>(game logic in C#)"]
        CSA_Sensors["Sensor Nodes<br/>(GDScript)"]
        
        CSA_Wrapper -.->|wraps| GDBase["ai_controller_3d.gd<br/>(base GDScript)"]
        CSA_AI --> CSA_Wrapper
        CSA_AI --> CSA_Player
        CSA_AI -->|"Minimal Cross-Language<br/>for sensor access"| CSA_Sensors
    end
    
    BasePlugin["GodotRL Plugin<br/>(GDScript components)"]
    
    GD_AI -.->|extends| BasePlugin
    CS_AI -.->|extends| BasePlugin
    GDBase -.->|part of| BasePlugin
```

**Sources:** [docs/WORKING_WITH_CSHARP.md:10-43]()

---

## CSharp Hybrid Approach

### Overview

In the CSharp hybrid approach, the AIController is extended using GDScript (as C# cannot directly extend GDScript classes), while the game logic and other classes are written in C#. This approach provides a middle ground between full GDScript and full C# development.

### Implementation Pattern

The extended AIController in GDScript follows the same pattern as pure GDScript implementations, implementing the required methods:
- `get_obs()` - returns observations
- `get_reward()` - returns reward value
- `get_action_space()` - defines action space
- `set_action()` - applies actions

The GDScript AIController then interfaces with C# game classes using Godot's cross-language scripting system.

**Example structure:**
```
scenes/player/
├── player_ai_controller.gd    # Extended AIController (GDScript)
├── Player.cs                   # Game logic (C#)
└── Player.tscn                 # Scene file
```

### Cross-Language Data Access

Accessing and modifying GDScript AIController properties from C# requires special syntax. The C# code must treat GDScript properties as dynamic members:

- Reading GDScript properties: Use `Get()` method
- Writing GDScript properties: Use `Set()` method
- Calling GDScript methods: Direct method calls work if properly exposed

**Sources:** [docs/WORKING_WITH_CSHARP.md:15-21]()

---

### Advantages and Disadvantages

**Advantages:**
- No modifications to the plugin required
- No custom wrapper maintenance
- Easy access to plugin sensors (GDScript)
- Simpler setup than CSharpAll

**Disadvantages:**
- Requires cross-language scripting between AIController and C# game logic
- No code completion for C# classes in GDScript editor
- Less type safety at the boundary

**Sources:** [docs/WORKING_WITH_CSHARP.md:21]()

---

## CSharpAll Full C# Approach

### Overview

The CSharpAll approach provides the most consistent C# development experience by implementing the entire game, including the AIController extension, in C#. This eliminates cross-language scripting between game logic and the controller, though minimal cross-language interaction is still required for accessing GDScript sensor nodes.

### AIControllerSharp Wrapper

The core of this approach is the `AIControllerSharp3D.cs` wrapper class, which wraps the base GDScript `ai_controller_3d.gd` node and exposes its functionality to C# in a type-safe manner.

**Wrapper Location:** The example wrapper is provided at `examples/TestExamples/SimpleReachGoal/CSharpAll/scenes/player/AIControllerSharp3D.cs`

**Important Note:** This wrapper is maintained as an example and may require updates to match changes in the base GDScript AIController.

**Sources:** [docs/WORKING_WITH_CSHARP.md:24-32]()

---

### AIControllerSharp Class Structure

```mermaid
graph TB
    subgraph "C# Layer"
        UserController["PlayerAIController.cs<br/>(User Implementation)"]
        
        SharpBase["AIControllerSharp3D.cs<br/>(Abstract Base Wrapper)"]
        
        UserController -->|"inherits from"| SharpBase
        
        subgraph "Abstract Methods (User Implements)"
            GetObs["GetObs()"]
            GetReward["GetReward()"]
            GetActionSpace["GetActionSpace()"]
            SetAction["SetAction()"]
        end
        
        subgraph "Properties"
            Player["_player : Node3D"]
            HeuristicAction["_heuristicAction : string"]
            ResetMode["reset_after : bool"]
        end
        
        UserController -.->|"implements"| GetObs
        UserController -.->|"implements"| GetReward
        UserController -.->|"implements"| GetActionSpace
        UserController -.->|"implements"| SetAction
        
        SharpBase --> Player
        SharpBase --> HeuristicAction
        SharpBase --> ResetMode
    end
    
    subgraph "GDScript Layer"
        GDController["ai_controller_3d.gd<br/>(Base Plugin Node)"]
        
        SharpBase -.->|"wraps via<br/>C# base class Node3D"| GDController
    end
    
    subgraph "External Components"
        Sensors["Sensor Nodes<br/>(GDScript)"]
        PlayerScript["Player.cs<br/>(Game Logic)"]
        
        UserController -->|"minimal cross-language"| Sensors
        UserController --> PlayerScript
    end
```

**Sources:** [docs/WORKING_WITH_CSHARP.md:34-43]()

---

### Using the C# AIController

To use the AIControllerSharp wrapper:

1. **Inherit from the wrapper:** Create your controller class extending `AIControllerSharp3D`
2. **Implement required methods:** Override the abstract methods with your RL logic:
   - `GetObs()` - Return observation dictionary
   - `GetReward()` - Calculate and return reward
   - `GetActionSpace()` - Define action space structure
   - `SetAction()` - Process and apply actions

3. **Access player and game state:** Use the `_player` field (type `Node3D`) to reference the controlled node

The wrapper eliminates cross-language scripting between the controller and C# game logic, but accessing GDScript sensors still requires minimal cross-language calls.

**Sources:** [docs/WORKING_WITH_CSHARP.md:34-43]()

---

### Advantages and Disadvantages

**Advantages:**
- Consistent C# development experience
- Type safety between controller and game logic
- No cross-language overhead for controller ↔ game communication
- Full code completion in C# editor

**Disadvantages:**
- Requires custom wrapper maintenance
- Wrapper may lag behind GDScript base updates
- Still requires minimal cross-language scripting for sensors
- More complex initial setup

**Sources:** [docs/WORKING_WITH_CSHARP.md:24-43]()

---

## Cross-Language Scripting Considerations

### When Cross-Language Scripting Occurs

The following diagram illustrates where cross-language boundaries exist in each approach:

```mermaid
graph LR
    subgraph Boundaries["Cross-Language Boundaries"]
        direction TB
        
        subgraph Pure["Pure GDScript"]
            PureNone["No boundaries"]
        end
        
        subgraph Hybrid["CSharp Hybrid"]
            HybridAI["AIController.gd"]
            HybridGame["Player.cs"]
            HybridSensors["Sensors.gd"]
            
            HybridAI -->|"Boundary 1"| HybridGame
            HybridAI --> HybridSensors
        end
        
        subgraph Full["CSharpAll"]
            FullAI["PlayerAIController.cs"]
            FullSensors["Sensors.gd"]
            FullGame["Player.cs"]
            
            FullAI -->|"Boundary 1<br/>(minimal)"| FullSensors
            FullAI --> FullGame
        end
    end
```

### Accessing GDScript Sensors from C#

When using the CSharpAll approach, you must interface with GDScript sensor nodes. This is unavoidable as sensors are part of the plugin's GDScript codebase. The example `PlayerAIController.cs` demonstrates this pattern.

**Common sensor access pattern:**
1. Get sensor node reference using `GetNode<Node>()`
2. Call sensor methods (automatically bridged by Godot)
3. Process returned data in C#

**Note:** Godot's cross-language scripting system handles type conversion automatically for basic types (int, float, string, arrays, dictionaries).

**Sources:** [docs/WORKING_WITH_CSHARP.md:21-43]()

---

## Converting Between 2D and 3D Wrappers

### Adapting AIControllerSharp3D to 2D

If your environment uses 2D nodes instead of 3D, you need to modify the `AIControllerSharp3D.cs` wrapper. The changes are minimal:

**Required modifications:**

1. **Class name and base class:**
   ```diff
   - public abstract partial class AIControllerSharp3D : Node3D
   + public abstract partial class AIControllerSharp2D : Node2D
   ```

2. **Player field type:**
   ```diff
   - public Node3D _player;
   + public Node2D _player;
   ```

These changes align the wrapper with Godot's 2D node hierarchy. The rest of the wrapper logic remains the same, as the underlying communication protocol and AIController methods are identical between 2D and 3D variants.

**Sources:** [docs/WORKING_WITH_CSHARP.md:45-58]()

---

## Integration Decision Flow

```mermaid
graph TD
    Start["Choose C# Integration Approach"]
    
    Start --> Q1{"Prefer pure<br/>GDScript?"}
    Q1 -->|"Yes"| Pure["Use Pure GDScript<br/>(Recommended)"]
    
    Q1 -->|"No"| Q2{"Need extensive<br/>C# codebase?"}
    
    Q2 -->|"No,<br/>simple game"| Hybrid["Use CSharp Hybrid<br/>GDScript AIController<br/>C# game logic"]
    
    Q2 -->|"Yes"| Q3{"Willing to maintain<br/>wrapper?"}
    
    Q3 -->|"No"| Hybrid
    Q3 -->|"Yes"| Full["Use CSharpAll<br/>Full C# implementation"]
    
    Pure --> Done1["Lowest complexity<br/>Full plugin support<br/>No cross-language overhead"]
    
    Hybrid --> Done2["Medium complexity<br/>Cross-language at controller boundary<br/>No wrapper maintenance"]
    
    Full --> Done3["High complexity<br/>Minimal cross-language<br/>Requires wrapper updates"]
```

**Sources:** [docs/WORKING_WITH_CSHARP.md:1-59]()

---

## Example Implementations

The repository provides three complete example implementations demonstrating each approach:

| Example | Location | Description |
|---------|----------|-------------|
| **GDScript** | `examples/TestExamples/SimpleReachGoal/GDScript` | Pure GDScript implementation |
| **CSharp** | `examples/TestExamples/SimpleReachGoal/CSharp` | Hybrid approach with GDScript AIController |
| **CSharpAll** | `examples/TestExamples/SimpleReachGoal/CSharpAll` | Full C# implementation with wrapper |

All three examples implement the same simple reach-goal environment, allowing direct comparison of the different integration approaches.

**Sources:** [docs/WORKING_WITH_CSHARP.md:10-13]()

---

## Recommendations

### When to Use Each Approach

**Use Pure GDScript if:**
- Starting a new project
- No existing C# codebase
- Want lowest complexity and best plugin support

**Use CSharp Hybrid if:**
- Have existing C# game logic
- Want to minimize maintenance overhead
- Don't need type safety at controller boundary
- Comfortable with cross-language scripting

**Use CSharpAll if:**
- Require full C# type safety
- Have large C# codebase
- Team experienced with C# tooling
- Can commit to wrapper maintenance

### Best Practices

1. **Start with GDScript:** Complete the [Custom Environment tutorial](#4) in GDScript first to understand the plugin architecture
2. **Minimize boundaries:** Keep cross-language calls to a minimum for performance
3. **Keep wrapper updated:** If using CSharpAll, regularly check for AIController updates
4. **Test thoroughly:** Cross-language boundaries can hide type errors

**Sources:** [docs/WORKING_WITH_CSHARP.md:7-8]()

---

# Page: Creating Custom Environments

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)

</details>



## Purpose and Scope

This page provides an overview of the process for creating custom reinforcement learning environments in Godot. It covers the essential components, required methods, and high-level workflow for building environments that can be trained with Python RL frameworks. 

For detailed step-by-step instructions on specific aspects of environment creation, see:
- Environment setup procedures: [Environment Setup Workflow](#4.1)
- Method implementation details: [Implementing AIController Methods](#4.2)
- Space definition guidelines: [Defining Observation and Action Spaces](#4.3)
- Reward design patterns: [Reward Functions and Episode Management](#4.4)
- Runtime configuration: [Environment Configuration via CLI Arguments](#4.5)

For information about the Godot-side components (nodes, sensors, sync mechanisms), see [Godot Engine Integration](#3). For training workflows with specific RL frameworks, see [Training with RL Frameworks](#5).

## Overview of Custom Environment Creation

Creating a custom Godot RL environment involves implementing game logic in Godot that can be controlled and observed by RL agents running in Python. The environment must expose standardized interfaces for observations, actions, and rewards that conform to the expectations of Python RL frameworks.

The process requires:
1. **Godot scene setup**: Creating game objects, physics, and visual elements
2. **AIController implementation**: Extending the `AIController2D` or `AIController3D` node with four required methods
3. **Sync node configuration**: Adding a communication hub that bridges Godot with Python
4. **Optional sensors**: Integrating RayCast, Grid, or Camera sensors for rich observations

Sources: [docs/CUSTOM_ENV.md:1-244]()

## Required Godot Components

The following diagram shows the essential Godot nodes and their relationships in a custom environment:

```mermaid
graph TB
    subgraph "Godot Scene Hierarchy"
        Root["Root Node<br/>(Scene Container)"]
        Player["Player/Agent Node<br/>(CharacterBody/RigidBody/Node)"]
        AIController["AIController3D or AIController2D<br/>(Plugin Node)"]
        ControllerScript["controller.gd<br/>(Extended Script)"]
        Sensors["Optional Sensor Nodes<br/>(RayCastSensor2D/3D)"]
        GameObjects["Game Objects<br/>(Environment State)"]
        
        Root --> Player
        Root --> GameObjects
        Player --> AIController
        AIController --> ControllerScript
        AIController --> Sensors
        
        subgraph "Separate Scene"
            TrainScene["train.tscn<br/>(Training Container)"]
            SyncNode["Sync Node<br/>(GodotRLAgentsSync)"]
            MultipleEnvs["Multiple Environment Instances"]
            
            TrainScene --> SyncNode
            TrainScene --> MultipleEnvs
        end
    end
    
    ControllerScript -.->|"get_obs()"|Observations["Observation Dictionary"]
    ControllerScript -.->|"get_reward()"|Rewards["Reward Float"]
    ControllerScript -.->|"get_action_space()"|ActionSpace["Action Space Dictionary"]
    ControllerScript -.->|"set_action()"|Actions["Action Values"]
```

Sources: [docs/CUSTOM_ENV.md:47-57](), [docs/CUSTOM_ENV.md:87-101](), [docs/CUSTOM_ENV.md:169-170]()

## The AIController Contract

Custom environments must extend either `AIController2D` or `AIController3D` and implement four required methods that define the agent's interface:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get_obs()` | `Dictionary` | Returns current observations for the agent |
| `get_reward()` | `float` | Returns the reward signal for the current timestep |
| `get_action_space()` | `Dictionary` | Defines the structure and type of actions |
| `set_action(action)` | `void` | Receives and stores actions from the policy |

### Method Signatures from AIController Base Class

```mermaid
classDiagram
    class AIController3D {
        +Dictionary get_obs()
        +float get_reward()
        +Dictionary get_action_space()
        +void set_action(action)
        +bool needs_reset
        +bool done
        +float reward
        +String heuristic
        +void init(player)
        +void reset()
    }
    
    class CustomController {
        +var move_action
        +Dictionary get_obs()
        +float get_reward()
        +Dictionary get_action_space()
        +void set_action(action)
    }
    
    AIController3D <|-- CustomController : extends
```

The base `AIController3D` class provides assert statements for each method that must be overridden. The controller script must be extended using Godot's "Extend Script" feature to implement these methods.

Sources: [docs/CUSTOM_ENV.md:59-84](), [docs/CUSTOM_ENV.md:87-101](), [docs/CUSTOM_ENV.md:105-132]()

## High-Level Environment Creation Workflow

The following diagram illustrates the complete workflow for creating and training a custom environment:

```mermaid
stateDiagram-v2
    [*] --> InstallPlugin: Install Godot RL Agents Plugin
    
    InstallPlugin --> CreateScene: Create or Open Godot Scene
    
    state CreateScene {
        [*] --> AddGameObjects
        AddGameObjects --> AddPlayerNode
        AddPlayerNode --> ConfigurePhysics
    }
    
    CreateScene --> AddAIController: Add AIController2D or AIController3D
    
    state ImplementController {
        [*] --> ExtendScript: Right-click → Extend Script
        ExtendScript --> ImplementGetObs: Implement get_obs()
        ImplementGetObs --> ImplementGetReward: Implement get_reward()
        ImplementGetReward --> ImplementGetActionSpace: Implement get_action_space()
        ImplementGetActionSpace --> ImplementSetAction: Implement set_action()
    }
    
    AddAIController --> ImplementController
    
    ImplementController --> AddSensors: Optional: Add RayCast/Grid Sensors
    
    AddSensors --> UpdatePlayerLogic: Update Player Script
    
    state UpdatePlayerLogic {
        [*] --> InitController: Call ai_controller.init(self)
        InitController --> UseActions: Use ai_controller.move_action
        UseActions --> SetRewards: Set ai_controller.reward
        SetRewards --> HandleReset: Handle ai_controller.needs_reset
    }
    
    UpdatePlayerLogic --> CreateTrainScene: Create train.tscn
    
    CreateTrainScene --> AddSyncNode: Add GodotRLAgentsSync Node
    
    AddSyncNode --> ConfigureSync: Configure Speed Up, Control Mode
    
    ConfigureSync --> AddToAGENTGroup: Add AIController to AGENT Group
    
    AddToAGENTGroup --> TestInEditor: Test in Godot Editor (Optional)
    
    TestInEditor --> ExportOrTrain: Export Binary or Train in Editor
    
    state PythonTraining {
        [*] --> LaunchPythonScript
        LaunchPythonScript --> TCPConnection
        TCPConnection --> TrainingLoop
    }
    
    ExportOrTrain --> PythonTraining: Launch Python Training
    
    PythonTraining --> [*]: Trained Model
```

Sources: [docs/CUSTOM_ENV.md:20-46](), [docs/CUSTOM_ENV.md:47-101](), [docs/CUSTOM_ENV.md:136-167](), [docs/CUSTOM_ENV.md:169-190]()

## Communication Flow During Training

The following sequence diagram shows how observations, actions, and rewards flow between a custom Godot environment and Python training:

```mermaid
sequenceDiagram
    participant Python as Python Training Script<br/>(e.g., clean_rl_example.py)
    participant GodotEnv as GodotEnv Instance<br/>(Core Communication)
    participant Socket as TCP Socket<br/>(Port 11008+)
    participant Sync as Sync Node<br/>(godot_rl_agents_plugin/sync.gd)
    participant Controller as Custom Controller<br/>(controller.gd extends AIController3D)
    participant Player as Player Script<br/>(Player.gd)
    participant Game as Game Objects & Physics
    
    Note over Python,Game: Initialization Phase
    Python->>GodotEnv: Create environment instance
    GodotEnv->>Socket: Establish TCP connection
    Socket->>Sync: Handshake
    Sync->>Controller: Find all nodes in AGENT group
    Controller->>Sync: Return action/observation spaces
    Sync->>Socket: Send env_info
    Socket->>GodotEnv: Receive env_info
    
    Note over Python,Game: Training Loop
    loop Every Training Step
        Python->>GodotEnv: env.step(actions)
        GodotEnv->>Socket: Send action JSON
        Socket->>Sync: Receive actions
        Sync->>Controller: Call set_action(action)
        Controller->>Controller: Store move_action
        
        Note over Player,Game: Physics Process
        Player->>Controller: Read move_action
        Player->>Game: Apply actions to physics
        Game->>Game: Simulate physics step
        Game->>Player: Return collision/state info
        Player->>Controller: Update reward variable
        
        Sync->>Controller: Call get_obs()
        Controller->>Game: Query positions, velocities
        Game->>Controller: Return state
        Controller->>Sync: Return observations dict
        
        Sync->>Controller: Call get_reward()
        Controller->>Sync: Return reward float
        
        Sync->>Socket: Send obs, reward, done, info JSON
        Socket->>GodotEnv: Receive step results
        GodotEnv->>Python: Return (obs, reward, terminated, truncated, info)
        
        alt Episode Done
            Python->>GodotEnv: env.reset()
            GodotEnv->>Socket: Send reset signal
            Socket->>Sync: Reset message
            Sync->>Controller: Set needs_reset flag
            Player->>Controller: Check needs_reset
            Player->>Controller: Call ai_controller.reset()
            Player->>Game: Reset game state
        end
    end
```

Sources: [docs/CUSTOM_ENV.md:105-167](), [docs/CUSTOM_ENV.md:169-190]()

## Key Implementation Files

The following table maps natural language concepts to specific code entities you will work with:

| Concept | Code Entity | Location | Purpose |
|---------|-------------|----------|---------|
| AIController Base Class | `AIController3D` or `AIController2D` | `godot_rl_agents_plugin/` | Base node providing agent interface methods |
| Custom Controller Script | `controller.gd` (user-created) | Your project directory | Extends AIController with custom implementations |
| Player/Agent Logic | `Player.gd` (user-created) | Your scene script | Manages physics and reads actions from AIController |
| Sync Node | `Sync` node type | Added from node picker | Handles TCP communication with Python |
| Sync Script | `sync.gd` | `godot_rl_agents_plugin/sync.gd` | Implementation of communication protocol |
| Training Scene | `train.tscn` (user-created) | Your project directory | Contains Sync node and parallel env instances |
| Agent Group | `AGENT` group | Node groups panel | Group that identifies AIControllers to Sync |
| Command Line Args | `args` dictionary | Accessed in `sync.gd` | Runtime configuration from Python |

Sources: [docs/CUSTOM_ENV.md:47-190](), [docs/CUSTOM_ENV.md:199-241]()

## Environment Configuration Options

Custom environments can receive runtime configuration through command-line arguments passed from Python to Godot. This mechanism enables dynamic environment setup without rebuilding the Godot binary.

### Passing Arguments from Python

Arguments are passed when instantiating the environment wrapper:

```python
# Example from docs/CUSTOM_ENV.md:210-223
from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv

env = StableBaselinesGodotEnv(
    env_path=PATH_TO_ENVIRONMENT,
    port=11008,
    env_seed=42,
    speedup=1,
    starting_level="RainbowRoad"  # Custom argument
)
```

### Accessing Arguments in Godot

Arguments are available through the `args` dictionary in the Sync script:

```gdscript
# Example from docs/CUSTOM_ENV.md:236-238
func get_starting_level():
    return args.get("starting_level", None)
```

Common use cases include:
- Setting difficulty levels
- Selecting starting characters or levels
- Loading custom game states
- Configuring environment parameters
- Controlling randomization seeds

Sources: [docs/CUSTOM_ENV.md:199-241]()

## Next Steps

After understanding this overview, proceed to the detailed implementation guides:

1. **[Environment Setup Workflow](#4.1)**: Step-by-step instructions for creating the scene hierarchy and adding required nodes
2. **[Implementing AIController Methods](#4.2)**: Detailed guidance on implementing `get_obs()`, `get_reward()`, `get_action_space()`, and `set_action()`
3. **[Defining Observation and Action Spaces](#4.3)**: How to structure observation and action space dictionaries for different RL algorithms
4. **[Reward Functions and Episode Management](#4.4)**: Best practices for reward shaping, episode termination, and info dictionaries
5. **[Environment Configuration via CLI Arguments](#4.5)**: Advanced techniques for runtime environment configuration

For working examples of custom environments, the repository includes a complete Ring Pong tutorial environment that demonstrates all concepts covered in this section.

Sources: [docs/CUSTOM_ENV.md:1-244]()

---

# Page: Environment Setup Workflow

# Environment Setup Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)

</details>



## Purpose and Scope

This document walks through the initial setup steps required to create a reinforcement learning environment in Godot. It covers project configuration, plugin installation, scene structure, and node setup. For information on implementing the AI controller logic, see [Implementing AIController Methods](#4.2). For training configuration and execution, see [Training with RL Frameworks](#5).

## Environment Setup Process Overview

```mermaid
stateDiagram-v2
    [*] --> InstallGodot: "Download Godot 4.x"
    InstallGodot --> CreateProject: "Create or import project"
    CreateProject --> InstallPlugin: "Add Godot RL Agents plugin"
    InstallPlugin --> EnablePlugin: "Enable in Project Settings"
    EnablePlugin --> CreateScene: "Open/create game scene"
    CreateScene --> AddAIController: "Add AIController node"
    AddAIController --> ExtendScript: "Extend AIController script"
    ExtendScript --> AddSyncNode: "Add Sync node to root scene"
    AddSyncNode --> ConfigureSync: "Configure Sync properties"
    ConfigureSync --> [*]: "Ready for implementation"
    
    note right of InstallPlugin
        Use AssetLib or manual install
        from GitHub repository
    end note
    
    note right of AddSyncNode
        Sync node must be in root scene
        that contains all training instances
    end note
```

Sources: [docs/CUSTOM_ENV.md:10-46]()

## Prerequisites

### Godot Engine Installation

The Godot RL Agents library requires Godot Engine version 4.0 or higher. Download the standard or mono version from the official Godot website. The library supports both GDScript and C# implementations (see [C# Integration](#3.4) for C#-specific setup).

**Compatibility Note**: Godot 4.x introduced breaking changes from Godot 3.x. Ensure you are using the correct version of Godot RL Agents that matches your Godot Engine version.

Sources: [docs/CUSTOM_ENV.md:10-18]()

### Plugin Installation Methods

The Godot RL Agents plugin can be installed through two methods:

| Method | Steps | Use Case |
|--------|-------|----------|
| **AssetLib** | 1. Open Godot Editor<br/>2. Click AssetLib tab<br/>3. Search "rl"<br/>4. Download "Godot RL Agents"<br/>5. Unselect LICENSE and README.md<br/>6. Install | Recommended for most users |
| **Manual** | 1. Clone GitHub repository<br/>2. Copy `addons/godot_rl_agents` to project<br/>3. Refresh project | Development or custom modifications |

After installation, enable the plugin in **Project → Project Settings → Plugins** by checking the enable box next to "Godot RL Agents".

Sources: [docs/CUSTOM_ENV.md:31-45]()

## Scene and Node Structure

### Required Node Hierarchy

```mermaid
graph TB
    subgraph "Root Scene (train.tscn)"
        Root["Root Node<br/>(Node3D or Node2D)"]
        Sync["Sync Node<br/>(GodotRLAgentsSync)"]
        
        Root --> Sync
        Root --> EnvInstances["Environment Instances"]
    end
    
    subgraph "Environment Instance"
        EnvRoot["Environment Root"]
        Player["Player/Agent Node"]
        AIController["AIController3D or AIController2D"]
        Sensors["Sensors (optional)<br/>(RayCastSensor3D/2D)"]
        GameObjects["Other Game Objects"]
        
        EnvRoot --> Player
        Player --> AIController
        Player --> Sensors
        EnvRoot --> GameObjects
    end
    
    EnvInstances --> EnvRoot
    
    note1["Sync communicates with all<br/>AIController nodes via AGENT group"]
    note2["Multiple environment instances<br/>enable parallel training"]
    
    Sync -.-> note1
    EnvInstances -.-> note2
```

The scene hierarchy consists of two levels:

1. **Root Training Scene**: Contains the `Sync` node and multiple environment instances
2. **Environment Instance**: Each contains a player/agent with an `AIController` node

Sources: [docs/CUSTOM_ENV.md:47-57](), [docs/CUSTOM_ENV.md:169-170]()

### Multiple Environment Instances

Parallel environment instances significantly accelerate training by allowing multiple episodes to run simultaneously. The typical pattern is to duplicate the environment scene within the root training scene.

**Example Structure**:
```
train.tscn
├── Sync (GodotRLAgentsSync)
├── Environment_01
├── Environment_02
├── Environment_03
└── Environment_04
```

Each environment instance operates independently, with the `Sync` node coordinating communication with the Python training process.

Sources: [docs/CUSTOM_ENV.md:29]()

## Adding the AIController Node

### AIController Node Selection

```mermaid
graph LR
    subgraph "AIController Variants"
        Base["AIController<br/>(Base Class)"]
        AI2D["AIController2D"]
        AI3D["AIController3D"]
    end
    
    subgraph "Use Cases"
        Use2D["2D Games<br/>(Platform, Puzzle, etc)"]
        Use3D["3D Games<br/>(FPS, Racing, etc)"]
    end
    
    AI2D --> Use2D
    AI3D --> Use3D
    Base --> AI2D
    Base --> AI3D
```

The library provides dimension-specific AIController variants:

- **AIController2D**: For 2D games (inherits from `Node2D`)
- **AIController3D**: For 3D games (inherits from `Node3D`)

Both inherit from a common base and implement the same interface.

Sources: [docs/CUSTOM_ENV.md:52-55]()

### Adding AIController to Scene

**Step-by-step process**:

1. Open the player/agent scene file (e.g., `player.tscn`)
2. Right-click the root player node in the Scene tree
3. Select **Add Child Node**
4. Search for `AIController3D` (or `AIController2D` for 2D games)
5. Create the node

The AIController node will appear in the scene hierarchy with an attached script icon, indicating it has a default script attached.

Sources: [docs/CUSTOM_ENV.md:47-57]()

### Script Extension Pattern

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Godot Editor"
    participant AIController as "AIController3D Node"
    participant ExtendedScript as "controller.gd"
    
    User->>Editor: "Right-click AIController3D"
    User->>Editor: "Select 'Extend Script'"
    Editor->>ExtendedScript: "Create new script file"
    ExtendedScript->>ExtendedScript: "extends AIController3D"
    
    Note over ExtendedScript: Default implementation<br/>throws assertions<br/>for unimplemented methods
    
    User->>ExtendedScript: "Implement required methods:<br/>get_obs(), get_reward(),<br/>get_action_space(), set_action()"
```

The AIController base class provides abstract method declarations that must be implemented. Godot's "Extend Script" feature creates a child class that inherits from the AIController:

```gdscript
extends AIController3D

# Override required methods here
```

The base AIController script contains assertions that trigger if methods are not implemented, guiding developers to complete the implementation.

Sources: [docs/CUSTOM_ENV.md:59-101]()

### AGENT Group Assignment

The `Sync` node identifies AIController nodes through Godot's group system. All AIController nodes must belong to the `AGENT` group for communication to function.

**Adding the AGENT group**:
1. Select the AIController node
2. Click the **Node** tab (next to Inspector)
3. Click **Groups**
4. Type `AGENT` in the field
5. Click **Add**

**Error Prevention**: If you encounter the error `Invalid get index '0' (on base: 'Array[Node]')`, this indicates the AIController is not in the AGENT group.

Sources: [docs/CUSTOM_ENV.md:188-190]()

## Adding and Configuring the Sync Node

### Sync Node Placement

The `Sync` node must be added to the root training scene that contains all environment instances (typically `train.tscn`). It should NOT be added to individual environment instance scenes.

**Adding the Sync node**:
1. Open the root training scene (e.g., `train.tscn`)
2. Right-click the root node
3. Select **Add Child Node**
4. Search for `sync`
5. Add the **GodotRLAgentsSync** node

The Sync node handles TCP socket communication with the Python training process and coordinates all AIController nodes.

Sources: [docs/CUSTOM_ENV.md:169-170]()

### Sync Node Architecture

```mermaid
graph TB
    subgraph "Python Process"
        GodotEnv["GodotEnv<br/>(TCP Client)"]
        Wrapper["Framework Wrapper"]
        RLAlg["RL Algorithm"]
        
        RLAlg --> Wrapper
        Wrapper --> GodotEnv
    end
    
    subgraph "Godot Process"
        SyncNode["Sync Node<br/>(TCP Server)<br/>Port: 11008+"]
        AI1["AIController (Agent 1)"]
        AI2["AIController (Agent 2)"]
        AIn["AIController (Agent N)"]
        
        SyncNode --> AI1
        SyncNode --> AI2
        SyncNode --> AIn
    end
    
    GodotEnv <-->|"JSON Messages<br/>(actions, observations)"| SyncNode
    
    note1["Sync aggregates data<br/>from all AIControllers"]
    note2["Finds AIControllers<br/>via AGENT group"]
    
    SyncNode -.-> note1
    SyncNode -.-> note2
```

The Sync node operates as a TCP server, listening for connections from the Python `GodotEnv` client. It discovers all AIController nodes through the `AGENT` group and coordinates data exchange during training.

Sources: [docs/CUSTOM_ENV.md:169]()

### Sync Node Configuration Properties

The Sync node exposes several configuration properties in the Godot Inspector:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `control_mode` | Enum | Training | Operation mode: Training, Human, or Onnx Inference |
| `port` | Integer | 11008 | TCP port for Python communication |
| `speed_up` | Integer | 1 | Physics timestep multiplier for faster training |
| `action_repeat` | Integer | 1 | Number of times to repeat each action |
| `timeout_wait` | Float | 60.0 | Seconds to wait for Python connection |
| `sync_mode` | Enum | Direct | How to synchronize with Python (Direct or PhysicsProcess) |

**Configuration Example - Training Acceleration**:

Setting `speed_up` to 8 increases physics simulation speed by 8x, significantly reducing wall-clock training time. This is particularly beneficial for complex environments.

```gdscript
# Configuration set via Inspector or code
$Sync.speed_up = 8
$Sync.action_repeat = 4
```

Sources: [docs/CUSTOM_ENV.md:182-186]()

### Control Modes

The Sync node supports three control modes:

```mermaid
stateDiagram-v2
    [*] --> Training: "Default mode"
    [*] --> Human: "Manual testing"
    [*] --> OnnxInference: "Deployed model"
    
    Training --> Human: "Switch for debugging"
    Human --> Training: "Resume training"
    Training --> OnnxInference: "Deploy trained model"
    
    state Training {
        [*] --> WaitConnection: "Listen on TCP port"
        WaitConnection --> ReceiveActions: "Python connected"
        ReceiveActions --> SendObservations: "Step environment"
        SendObservations --> ReceiveActions: "Continue episode"
    }
    
    state Human {
        [*] --> GetInput: "Read keyboard/gamepad"
        GetInput --> Execute: "Apply to AIController"
        Execute --> GetInput: "Next frame"
    }
    
    state OnnxInference {
        [*] --> LoadModel: "Load .onnx file"
        LoadModel --> RunInference: "Local inference"
        RunInference --> RunInference: "No Python required"
    }
```

- **Training**: Connects to Python via TCP for RL training
- **Human**: Enables manual control via input devices for testing
- **Onnx Inference**: Runs trained ONNX models locally without Python (see [ONNX Model Export and Deployment](#6.4))

Sources: [docs/CUSTOM_ENV.md:159-163]()

## Environment Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Godot as "Godot Editor/Binary"
    participant Sync as "Sync Node"
    participant AI as "AIController Nodes"
    participant Python as "Python Training Script"
    
    User->>Godot: "Start Godot (F5)"
    Godot->>Sync: "_ready()"
    Sync->>Sync: "Parse command line args"
    Sync->>Sync: "Initialize TCP server on port"
    Sync->>Sync: "Find AGENT group nodes"
    Sync->>AI: "Store references to AIControllers"
    Sync->>Sync: "Wait for connection..."
    
    User->>Python: "Launch training script"
    Python->>Python: "Create GodotEnv instance"
    Python->>Sync: "TCP connection request"
    Sync->>Python: "Accept connection"
    
    Python->>Sync: "Request environment info"
    Sync->>AI: "Call get_obs(), get_action_space()"
    AI-->>Sync: "Return space definitions"
    Sync-->>Python: "Send obs/action space info"
    
    Python->>Sync: "Send initial actions"
    Sync->>AI: "set_action() for each agent"
    
    Note over Sync,Python: Training loop begins
```

The initialization sequence ensures that:
1. The Sync node is ready before Python connects
2. All AIController nodes are discovered via the AGENT group
3. Environment information is exchanged before training begins
4. Command-line arguments from Python are parsed and available

Sources: [docs/CUSTOM_ENV.md:169-241]()

## Command-Line Argument Passing

The Sync node receives and parses command-line arguments passed from the Python training script. This enables runtime environment configuration without recompiling.

**Python side (passing arguments)**:
```python
from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv

env = StableBaselinesGodotEnv(
    env_path="path/to/game.x86_64",
    port=11008,
    env_seed=42,
    speedup=1,
    starting_level="RainbowRoad"  # Custom argument
)
```

**Godot side (accessing arguments)**:

The Sync node stores parsed arguments in an `args` dictionary accessible from any script:

```gdscript
# Access via Sync node reference
var sync_node = get_node("/root/Train/Sync")
var starting_level = sync_node.args.get("starting_level", "DefaultLevel")
```

Arguments are parsed during the Sync node's `_ready()` function and remain available throughout the training session. This pattern enables flexible environment configuration for curriculum learning, difficulty adjustment, and scenario selection.

Sources: [docs/CUSTOM_ENV.md:199-241]()

## Common Setup Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Missing AGENT group | `Invalid get index '0' (on base: 'Array[Node]')` | Add AIController to AGENT group |
| Wrong node type | Training doesn't start | Use AIController2D for 2D, AIController3D for 3D |
| Sync in wrong scene | No communication with Python | Move Sync to root training scene |
| Port conflict | Connection timeout | Change port in both Python and Sync node |
| Plugin not enabled | AIController nodes not available | Enable plugin in Project Settings |

Sources: [docs/CUSTOM_ENV.md:188-190]()

## Next Steps

After completing the environment setup:

1. Implement the four required AIController methods: `get_obs()`, `get_reward()`, `get_action_space()`, `set_action()` - see [Implementing AIController Methods](#4.2)
2. Define appropriate observation and action spaces for your environment - see [Defining Observation and Action Spaces](#4.3)
3. Design reward functions and episode termination conditions - see [Reward Functions and Episode Management](#4.4)
4. Launch training with your preferred RL framework - see [Training with RL Frameworks](#5)

Sources: [docs/CUSTOM_ENV.md:103-241]()

---

# Page: Implementing AIController Methods

# Implementing AIController Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)

</details>



## Purpose and Scope

This document provides detailed guidance on implementing the four required methods of the `AIController` node (`get_obs()`, `get_reward()`, `get_action_space()`, `set_action()`) and managing the agent lifecycle through episode resets and termination conditions. This page assumes you have already completed the environment setup workflow covered in [4.1](#4.1). For information on defining observation and action space structures in detail, see [4.3](#4.3). For reward function design patterns and episode management strategies, see [4.4](#4.4).

**Audience**: This document is for developers implementing custom Godot RL environments who need to create agent controllers that interface with Python RL frameworks.

---

## Overview of Required Methods

The `AIController` base class (either `AIController2D` or `AIController3D`) defines four abstract methods that must be implemented by extending the controller script. These methods form the core interface between your game logic and the RL training pipeline.

### Method Call Flow During Training

```mermaid
sequenceDiagram
    participant Sync as Sync Node
    participant AI as AIController<br/>(Extended Script)
    participant Game as Game Logic<br/>(Parent Node)
    participant Sensors as Sensor Nodes
    
    Note over Sync,Sensors: Reset Phase
    Sync->>AI: Check needs_reset flag
    AI->>AI: reset()
    AI->>Game: Custom reset logic
    
    Note over Sync,Sensors: Action Phase
    Sync->>AI: set_action(action)
    AI->>AI: Store action in local variables
    Game->>AI: Read action variables
    Game->>Game: Execute game logic
    
    Note over Sync,Sensors: Observation Phase
    Sensors->>AI: Provide sensor data
    Game->>AI: Provide game state
    Sync->>AI: get_obs()
    AI-->>Sync: Return {"obs": [...]}
    
    Note over Sync,Sensors: Reward Phase
    Game->>AI: Update reward property
    Sync->>AI: get_reward()
    AI-->>Sync: Return reward value
    
    Note over Sync,Sensors: Termination Check
    Game->>AI: Set done=true (if terminal)
    Game->>AI: Set needs_reset=true
```

**Sources**: [docs/CUSTOM_ENV.md:59-167]()

### Required Method Signatures

| Method | Return Type | Purpose | Called By |
|--------|-------------|---------|-----------|
| `get_obs()` | `Dictionary` | Returns current observations | Sync node during each step |
| `get_reward()` | `float` | Returns accumulated reward since last step | Sync node during each step |
| `get_action_space()` | `Dictionary` | Defines structure of action space | Sync node during initialization |
| `set_action(action)` | `void` | Receives and stores actions from policy | Sync node before physics processing |

**Sources**: [docs/CUSTOM_ENV.md:59-84]()

---

## Method Implementation Details

### Extending the AIController Class

Before implementing methods, you must create a script that extends the base `AIController` class. In Godot, this is done by right-clicking the AIController node and selecting "Extend Script".

```mermaid
graph LR
    Base[AIController3D<br/>Base Class] -->|"extends"| Custom[controller.gd<br/>Custom Implementation]
    Custom -->|implements| GetObs["get_obs()"]
    Custom -->|implements| GetReward["get_reward()"]
    Custom -->|implements| GetAction["get_action_space()"]
    Custom -->|implements| SetAction["set_action()"]
```

**Sources**: [docs/CUSTOM_ENV.md:87-101]()

### get_obs() Implementation

The `get_obs()` method must return a `Dictionary` containing observation data. The dictionary structure depends on your observation space definition (see [4.3](#4.3) for space definitions).

#### Return Value Structure

```mermaid
graph TB
    Method["get_obs()"] --> Dict["Dictionary"]
    Dict --> Key1["'obs' key"]
    Dict --> Key2["Optional: 'sensor_2d' key"]
    Dict --> Key3["Optional: custom keys"]
    
    Key1 --> Array1["Array of floats"]
    Key2 --> Array2["Array from sensor.get_observation()"]
    Key3 --> Array3["Additional observation arrays"]
```

#### Implementation Pattern

The method should:
1. Gather relevant game state information
2. Transform state into agent's local coordinate frame (if applicable)
3. Normalize or scale values appropriately
4. Return as dictionary with string keys and array values

**Example from Ring Pong**: [docs/CUSTOM_ENV.md:111-117]()
- Retrieves ball position and velocity using `to_local()` to convert to paddle's reference frame
- Divides velocity by 10.0 for normalization
- Returns 4D observation: `[ball_pos.x, ball_pos.z, ball_vel.x/10.0, ball_vel.z/10.0]`

**Sources**: [docs/CUSTOM_ENV.md:111-117]()

### get_reward() Implementation

The `get_reward()` method returns a `float` representing the reward accumulated since the last step. The reward value is typically stored as a property on the AIController and updated by game logic.

#### Reward Accumulation Pattern

```mermaid
stateDiagram-v2
    [*] --> RewardZero: reset() called
    RewardZero --> Accumulating: Game events occur
    Accumulating --> Accumulating: reward += delta
    Accumulating --> Retrieved: get_reward() called
    Retrieved --> RewardZero: reset() called
    
    note right of Accumulating
        Game logic updates
        ai_controller.reward
        based on events
    end note
    
    note right of Retrieved
        Sync node reads
        accumulated reward
    end note
```

**Implementation**: The method typically just returns the `reward` property that is incremented by game logic throughout the episode.

**Example**: [docs/CUSTOM_ENV.md:119-120]()
- Simply returns `reward` property
- Game logic updates `ai_controller.reward += 1.0` when ball hits paddle ([docs/CUSTOM_ENV.md:166]())

**Sources**: [docs/CUSTOM_ENV.md:119-120](), [docs/CUSTOM_ENV.md:166]()

### get_action_space() Implementation

The `get_action_space()` method returns a `Dictionary` defining the structure of actions the agent can take. This is called once during environment initialization and must remain constant throughout training.

#### Action Space Dictionary Structure

| Key | Type | Required Fields | Optional Fields |
|-----|------|----------------|-----------------|
| Action name (string) | `Dictionary` | `"size"` (int), `"action_type"` (string: "continuous" or "discrete") | None |

#### Action Type Specifications

```mermaid
graph TB
    ActionSpace["get_action_space()"]
    ActionSpace --> Continuous["Continuous Actions"]
    ActionSpace --> Discrete["Discrete Actions"]
    ActionSpace --> Mixed["Mixed Actions"]
    
    Continuous --> ContEx["Example: move_action<br/>size=1, type=continuous<br/>Range: [-1.0, 1.0]"]
    Discrete --> DiscEx["Example: jump_action<br/>size=1, type=discrete<br/>Values: 0 or 1"]
    Mixed --> MixEx["Multiple keys in dict<br/>Each with own type"]
    
    ContEx --> Usage1["Used for: steering, velocity,<br/>rotation, continuous control"]
    DiscEx --> Usage2["Used for: jump, shoot,<br/>on/off decisions"]
```

**Example from Ring Pong**: [docs/CUSTOM_ENV.md:122-128]()
- Defines single continuous action `"move_action"` with size 1
- Action represents paddle rotation strength from -1.0 to +1.0

**Sources**: [docs/CUSTOM_ENV.md:122-128](), [docs/CUSTOM_ENV.md:69-80]()

### set_action() Implementation

The `set_action(action)` method receives actions from the Python RL policy and stores them for use during physics processing. The `action` parameter is a `Dictionary` with keys matching those defined in `get_action_space()`.

#### Action Parameter Structure

```mermaid
graph LR
    Input["action parameter<br/>(Dictionary)"] --> Key1["action['move_action']<br/>(Array)"]
    Key1 --> Index["action['move_action'][0]<br/>(float or int)"]
    
    Input --> Key2["action['other_action']<br/>(Array)"]
    Key2 --> Index2["action['other_action'][0]<br/>(value)"]
```

#### Implementation Pattern

The method should:
1. Extract action values from the dictionary
2. Apply clamping or validation if needed
3. Store in member variables for use in `_physics_process()`
4. **Never** execute game logic directly in `set_action()`

**Example from Ring Pong**: [docs/CUSTOM_ENV.md:130-131]()
- Extracts `action["move_action"][0]`
- Clamps value to range [-1.0, 1.0] using `clamp()`
- Stores in `move_action` member variable

**Important**: Actions are applied in the parent node's `_physics_process()` method, not in `set_action()`. This separation ensures proper physics timing.

**Sources**: [docs/CUSTOM_ENV.md:130-131](), [docs/CUSTOM_ENV.md:158-163]()

---

## AIController Lifecycle and Properties

### Core Properties and Methods

The `AIController` base class provides several properties and methods that must be used correctly for proper episode management.

#### Property Reference Table

| Property | Type | Purpose | Set By | Read By |
|----------|------|---------|--------|---------|
| `done` | `bool` | Indicates episode termination | Game logic | Sync node |
| `needs_reset` | `bool` | Signals reset required | Game logic | Game logic, Sync node |
| `reward` | `float` | Accumulated reward | Game logic | `get_reward()` |
| `heuristic` | `String` | Control mode ("human", "model", "record") | Sync node | Game logic |
| `_player` | `Node` | Reference to parent/player node | `init()` | Custom methods |

#### Lifecycle Methods

| Method | Purpose | Called By | Typical Implementation |
|--------|---------|-----------|------------------------|
| `init(player)` | Initialize controller with player reference | Parent node in `_ready()` | Store `_player` reference, initialize variables |
| `reset()` | Reset episode state | Called when `needs_reset` is true | Reset reward to 0.0, reset member variables, set `needs_reset=false` |

**Sources**: [docs/CUSTOM_ENV.md:143-156]()

### Episode Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Initialization: Scene loaded
    Initialization --> Ready: init(self) called
    Ready --> Running: Episode starts
    Running --> Running: Physics steps
    Running --> Terminal: done=true set
    Terminal --> NeedsReset: needs_reset=true set
    NeedsReset --> Resetting: reset() called
    Resetting --> Running: Episode restarts
    
    note right of Running
        Normal operation:
        - set_action() called
        - Physics processing
        - get_obs() returns state
        - get_reward() returns reward
    end note
    
    note right of Terminal
        Terminal conditions:
        - Game over event
        - Out of bounds
        - Success condition
        - Timeout
    end note
    
    note right of NeedsReset
        Game logic sets:
        ai_controller.done = true
        ai_controller.needs_reset = true
    end note
```

**Sources**: [docs/CUSTOM_ENV.md:148-156]()

---

## Integration with Parent Game Logic

The AIController does not operate independently—it must be integrated with the parent node's game logic to function correctly.

### Parent Node Integration Pattern

```mermaid
graph TB
    subgraph "Parent Node (Player.gd)"
        Ready["_ready()"] --> Init["ai_controller.init(self)"]
        PhysicsProcess["_physics_process(delta)"]
        PhysicsProcess --> CheckReset{"ai_controller.needs_reset?"}
        CheckReset -->|true| DoReset["ai_controller.reset()<br/>ball.reset()<br/>return"]
        CheckReset -->|false| CheckMode{"ai_controller.heuristic?"}
        CheckMode -->|"human"| ReadInput["movement = Input.get_axis()"]
        CheckMode -->|else| ReadAction["movement = ai_controller.move_action"]
        ReadInput --> ApplyMovement
        ReadAction --> ApplyMovement["Apply movement to game"]
        ApplyMovement --> UpdatePhysics["Physics updates"]
        UpdatePhysics --> CheckEvents["Check game events"]
        CheckEvents --> UpdateReward["ai_controller.reward += X"]
        CheckEvents --> SetTerminal["ai_controller.done = true<br/>ai_controller.needs_reset = true"]
    end
```

### Key Integration Points

#### 1. Initialization in _ready()
**Purpose**: Establish bidirectional reference between parent and controller

**Example**: [docs/CUSTOM_ENV.md:145-146]()
```gdscript
func _ready():
    ai_controller.init(self)
```

#### 2. Reset Handling in _physics_process()
**Purpose**: Check and handle episode resets before processing actions

**Example**: [docs/CUSTOM_ENV.md:153-156]()
- Check `ai_controller.needs_reset` flag
- If true, call `ai_controller.reset()` and any other reset logic
- Return early to skip action processing

#### 3. Action Reading and Application
**Purpose**: Read actions from controller and apply to game state

**Example**: [docs/CUSTOM_ENV.md:158-163]()
- Check `ai_controller.heuristic` mode
- If "human", read keyboard/controller input
- Otherwise, read from `ai_controller.move_action` (or other action variables)
- Apply movement to game entities

#### 4. Reward Updates
**Purpose**: Increment reward based on game events

**Example**: [docs/CUSTOM_ENV.md:166]()
- Update `ai_controller.reward` when positive events occur (e.g., `+= 1.0` when collecting item)
- Typically done in event callbacks or collision handlers

#### 5. Terminal Condition Signaling
**Purpose**: Notify system of episode termination

**Example**: [docs/CUSTOM_ENV.md:148-150]()
- Set `ai_controller.done = true` when episode should end
- Set `ai_controller.needs_reset = true` to trigger reset on next frame
- Typically done in event handlers (e.g., `game_over()`, out-of-bounds detection)

**Sources**: [docs/CUSTOM_ENV.md:138-167]()

---

## Complete Implementation Walkthrough

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Python Side"
        Policy[RL Policy]
    end
    
    subgraph "Sync Node"
        SyncSend[Send actions via TCP]
        SyncReceive[Receive obs/reward/done]
    end
    
    subgraph "AIController (controller.gd)"
        SetAction[set_action]
        GetObs[get_obs]
        GetReward[get_reward]
        GetActionSpace[get_action_space]
        ActionVars[move_action variables]
        RewardProp[reward property]
        DoneProp[done property]
    end
    
    subgraph "Parent Node (Player.gd)"
        PhysicsProc[_physics_process]
        ReadAction[Read ai_controller.move_action]
        UpdateGame[Update game state]
        UpdateReward[Update ai_controller.reward]
        SetDone[Set ai_controller.done]
    end
    
    subgraph "Game Environment"
        Ball[Ball/Target objects]
        Walls[Walls/Obstacles]
        Events[Collision events]
    end
    
    Policy -->|actions| SyncSend
    SyncSend --> SetAction
    SetAction --> ActionVars
    
    PhysicsProc --> ReadAction
    ReadAction --> ActionVars
    ActionVars --> UpdateGame
    UpdateGame --> Ball
    UpdateGame --> Walls
    
    Events --> UpdateReward
    UpdateReward --> RewardProp
    
    Events --> SetDone
    SetDone --> DoneProp
    
    GetObs --> Ball
    GetObs --> Walls
    GetObs -->|observations| SyncReceive
    
    GetReward --> RewardProp
    GetReward -->|reward| SyncReceive
    
    DoneProp -->|done flag| SyncReceive
    SyncReceive -->|obs,reward,done| Policy
```

### Step-by-Step Implementation Checklist

#### Step 1: Extend AIController Base Class
- Right-click AIController node → "Extend Script"
- Name script (e.g., `controller.gd`)
- Declare member variables for actions (e.g., `var move_action : float = 0.0`)

**Sources**: [docs/CUSTOM_ENV.md:87-101]()

#### Step 2: Implement get_action_space()
- Define action names and their properties
- Specify `"size"` and `"action_type"` for each action
- Ensure action space remains constant

**Sources**: [docs/CUSTOM_ENV.md:122-128]()

#### Step 3: Implement set_action()
- Extract action values from dictionary parameter
- Apply clamping/validation if needed
- Store in member variables

**Sources**: [docs/CUSTOM_ENV.md:130-131]()

#### Step 4: Implement get_obs()
- Gather relevant state information from game
- Transform to appropriate coordinate frames
- Normalize/scale values
- Return as dictionary with array values

**Sources**: [docs/CUSTOM_ENV.md:111-117]()

#### Step 5: Implement get_reward()
- Return the `reward` property
- Let game logic handle reward accumulation

**Sources**: [docs/CUSTOM_ENV.md:119-120]()

#### Step 6: Integrate with Parent Node
- Call `ai_controller.init(self)` in parent's `_ready()`
- Check `needs_reset` in `_physics_process()` and call `reset()` if needed
- Read action variables to control game entities
- Update `reward` property based on events
- Set `done` and `needs_reset` when episode terminates

**Sources**: [docs/CUSTOM_ENV.md:138-167]()

---

## Common Patterns and Best Practices

### Observation Coordinate Frames

**Pattern**: Use local coordinate frames for observations to maintain translation/rotation invariance.

**Implementation**: Use `to_local(global_position)` to convert global coordinates to agent's local frame.

**Example**: [docs/CUSTOM_ENV.md:113-114]()

### Action Clamping

**Pattern**: Always clamp continuous actions to expected ranges to prevent undefined behavior.

**Implementation**: Use `clamp(value, min, max)` when storing actions.

**Example**: [docs/CUSTOM_ENV.md:131]()

### Reward Accumulation

**Pattern**: Accumulate rewards in the `reward` property throughout the episode rather than computing in `get_reward()`.

**Rationale**: `get_reward()` is called multiple times; accumulation ensures rewards aren't double-counted.

### Early Return on Reset

**Pattern**: Return early from `_physics_process()` after calling `reset()` to avoid processing partial frames.

**Implementation**: [docs/CUSTOM_ENV.md:153-156]()

```gdscript
if ai_controller.needs_reset:
    ai_controller.reset()
    ball.reset()
    return  # Early return prevents processing this frame
```

### Heuristic Mode Support

**Pattern**: Check `ai_controller.heuristic` to support human play, model inference, and demonstration recording.

**Implementation**: [docs/CUSTOM_ENV.md:159-162]()
- If `"human"`: Read keyboard/gamepad input
- Otherwise: Read from `ai_controller` action variables

**Sources**: [docs/CUSTOM_ENV.md:111-167]()

---

## Troubleshooting Common Issues

### Assertion Errors on Method Calls

**Symptom**: Console shows assertion errors about unimplemented methods

**Cause**: Base AIController methods not overridden in extended script

**Solution**: Ensure all four methods (`get_obs`, `get_reward`, `get_action_space`, `set_action`) are implemented in the extended script

### "Invalid get index '0' (on base: 'Array[Node]')" Error

**Symptom**: Error when Sync node tries to find AIController

**Cause**: AIController not added to the "AGENTS" group

**Solution**: Select AIController node → Node tab → Groups → Add "AGENTS" group

**Reference**: [docs/CUSTOM_ENV.md:188-190]()

### Actions Not Applied to Game

**Symptom**: Agent doesn't respond to policy actions during training

**Cause**: Parent node not reading action variables from AIController

**Solution**: In parent's `_physics_process()`, read from `ai_controller.move_action` (or other action variables) and apply to game entities

### Episode Never Resets

**Symptom**: Episode continues indefinitely even after terminal conditions

**Cause**: `needs_reset` flag not set when terminal conditions occur

**Solution**: Set both `ai_controller.done = true` and `ai_controller.needs_reset = true` when episode should terminate

### Observations Don't Update

**Symptom**: Policy receives stale or constant observations

**Cause**: `get_obs()` not reading current game state correctly

**Solution**: Ensure `get_obs()` queries live game objects and transforms data appropriately

**Sources**: [docs/CUSTOM_ENV.md:59-190]()

---

# Page: Defining Observation and Action Spaces

# Defining Observation and Action Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)
- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)

</details>



## Purpose and Scope

This page explains how to define observation and action spaces for reinforcement learning agents in Godot RL Agents. Observation spaces specify what sensory information the agent receives from the environment, while action spaces define the control commands the agent can execute. These definitions are critical for proper communication between Godot and Python RL frameworks.

For information about implementing the AIController methods that use these spaces, see [Implementing AIController Methods](#4.2). For details about reward computation and episode termination, see [Reward Functions and Episode Management](#4.4).

## Space Definition Overview

Observation and action spaces are defined in the AIController's GDScript implementation and communicated to Python via JSON during the environment initialization handshake. The Python side converts these definitions into Gymnasium space objects that RL frameworks can work with.

```mermaid
flowchart TB
    subgraph Godot["Godot - GDScript"]
        GetActionSpace["get_action_space()"]
        GetObs["get_obs()"]
        ActionDict["Action Space Dictionary"]
        ObsDict["Observation Dictionary"]
        
        GetActionSpace --> ActionDict
        GetObs --> ObsDict
    end
    
    subgraph Communication["TCP Socket Communication"]
        JSONAction["JSON: action_space"]
        JSONObs["JSON: observation_space"]
        
        ActionDict --> JSONAction
        ObsDict -.-> JSONObs
    end
    
    subgraph Python["Python - GodotEnv"]
        GetEnvInfo["_get_env_info()"]
        ParseAction["Parse action_space JSON"]
        ParseObs["Parse observation_space JSON"]
        GymSpaces["Gymnasium Spaces"]
        ActionSpaceProc["ActionSpaceProcessor"]
        
        JSONAction --> GetEnvInfo
        JSONObs --> GetEnvInfo
        GetEnvInfo --> ParseAction
        GetEnvInfo --> ParseObs
        ParseAction --> GymSpaces
        ParseObs --> GymSpaces
        GymSpaces --> ActionSpaceProc
    end
    
    subgraph Framework["RL Framework"]
        SB3["Stable Baselines 3"]
        RLLib["Ray RLLib"]
        SF["Sample Factory"]
        CleanRL["CleanRL"]
        
        ActionSpaceProc --> SB3
        ActionSpaceProc --> RLLib
        ActionSpaceProc --> SF
        ActionSpaceProc --> CleanRL
    end
```

**Sources**: [godot_rl/core/godot_env.py:362-431](), [docs/CUSTOM_ENV.md:60-84]()

## Action Space Types

Action spaces define the control interface between the policy and the environment. Godot RL Agents supports discrete, continuous, and mixed action spaces.

### Action Space Definition in GDScript

Action spaces are defined by implementing the `get_action_space()` method in your AIController extension. The method returns a Dictionary where each key represents an action head.

```mermaid
graph TB
    subgraph ActionTypes["Action Space Types"]
        Discrete["Discrete Action<br/>action_type: 'discrete'<br/>size: number of options"]
        Continuous["Continuous Action<br/>action_type: 'continuous'<br/>size: dimension of Box"]
        Mixed["Mixed Actions<br/>Dictionary with multiple heads<br/>e.g., {move: continuous, jump: discrete}"]
    end
    
    subgraph GDScriptDef["GDScript Definition"]
        GetActionSpace["func get_action_space() -> Dictionary"]
        ReturnDict["return {...}"]
        
        GetActionSpace --> ReturnDict
    end
    
    subgraph JSONFormat["JSON Format"]
        ActionKey["'action_name': {...}"]
        ActionType["'action_type': 'discrete' or 'continuous'"]
        Size["'size': int"]
        
        ActionKey --> ActionType
        ActionKey --> Size
    end
    
    GDScriptDef --> ActionTypes
    ActionTypes --> JSONFormat
```

**Sources**: [docs/CUSTOM_ENV.md:69-80](), [godot_rl/core/godot_env.py:376-395]()

### Discrete Actions

Discrete actions represent categorical choices. The `size` field specifies the number of discrete options available.

**Example**: A discrete action with 3 choices (e.g., move left, stay, move right)

```gdscript
func get_action_space() -> Dictionary:
    return {
        "move_direction": {
            "size": 3,
            "action_type": "discrete"
        }
    }
```

This creates a `spaces.Discrete(3)` space in Python, representing integer actions in the range [0, 2].

**Sources**: [godot_rl/core/godot_env.py:386-387](), [docs/CUSTOM_ENV.md:74-78]()

### Continuous Actions

Continuous actions represent real-valued control inputs. The `size` field specifies the dimensionality of the continuous action vector.

**Example**: A 2D continuous movement action

```gdscript
func get_action_space() -> Dictionary:
    return {
        "move_action": {
            "size": 2,
            "action_type": "continuous"
        }
    }
```

This creates a `spaces.Box(low=-1.0, high=1.0, shape=(2,))` space in Python. All continuous actions are normalized to the range [-1, 1].

**Sources**: [godot_rl/core/godot_env.py:388-389](), [docs/CUSTOM_ENV.md:122-128]()

### Mixed Action Spaces (Dictionary of Actions)

Multiple action heads can be defined by adding multiple keys to the returned Dictionary. This allows combining discrete and continuous actions.

**Example**: Movement and jumping

```gdscript
func get_action_space() -> Dictionary:
    return {
        "move_action": {
            "size": 2,
            "action_type": "continuous"
        },
        "jump_action": {
            "size": 2,  # [no jump, jump]
            "action_type": "discrete"
        }
    }
```

In Python, this creates a `spaces.Dict` containing both action types. The `ActionSpaceProcessor` can optionally flatten this into a single space for frameworks that don't support Dict action spaces.

**Sources**: [godot_rl/core/godot_env.py:383-395](), [godot_rl/core/utils.py:31-89]()

## Observation Space Types

Observation spaces define what sensory information the agent receives. Godot RL Agents supports Box (continuous vectors and images) and Discrete observation spaces.

### Observation Space Communication

Unlike action spaces which are explicitly defined in `get_action_space()`, observation spaces are inferred from the structure of the Dictionary returned by `get_obs()`. The space definition is sent from Godot to Python during initialization.

```mermaid
flowchart LR
    subgraph GodotSide["Godot - Inference"]
        GetObs["get_obs() returns<br/>{'obs': [1.0, 2.0, 3.0]}"]
        Sync["Sync Node analyzes<br/>observation structure"]
        SendSpace["Send observation_space JSON<br/>{'obs': {'space': 'box', 'size': [3]}}"]
        
        GetObs --> Sync
        Sync --> SendSpace
    end
    
    subgraph PythonSide["Python - Parsing"]
        ReceiveSpace["_get_env_info() receives JSON"]
        ParseSpace["Parse observation_space"]
        CreateBox["spaces.Box(low=-1.0, high=1.0, shape=(3,))"]
        CreateDiscrete["spaces.Discrete(n)"]
        CreateDict["spaces.Dict({'obs': Box(...)})"]
        
        ReceiveSpace --> ParseSpace
        ParseSpace --> CreateBox
        ParseSpace --> CreateDiscrete
        ParseSpace --> CreateDict
    end
    
    SendSpace --> ReceiveSpace
```

**Sources**: [godot_rl/core/godot_env.py:397-427]()

### Box Observation Space (Continuous Vectors)

Box spaces represent continuous vector observations. The dimensionality is inferred from the observation data.

**Example**: Position and velocity observations

```gdscript
func get_obs() -> Dictionary:
    var ball_pos = to_local(ball.global_position)
    var ball_vel = to_local(ball.linear_velocity)
    var obs = [ball_pos.x, ball_pos.z, ball_vel.x/10.0, ball_vel.z/10.0]
    return {"obs": obs}
```

The Godot Sync node infers this creates a 4-dimensional vector and sends:
```json
{
    "obs": {
        "space": "box",
        "size": [4]
    }
}
```

Python creates `spaces.Box(low=-1.0, high=1.0, shape=(4,), dtype=np.float32)` by default. Custom bounds can be specified by including `"low"` and `"high"` in the JSON.

**Sources**: [docs/CUSTOM_ENV.md:111-117](), [godot_rl/core/godot_env.py:415-421]()

### Box Observation Space (2D Images)

Box spaces can also represent image observations. Any observation key containing `"2d"` in its name is treated as a 2D image observation.

**Example**: Camera observation

```gdscript
func get_obs() -> Dictionary:
    var camera_image = camera_sensor.get_observation()
    return {"camera_2d": camera_image}
```

For 2D observations:
- Shape is sent as `[height, width, channels]`
- Data type is `np.uint8` with range [0, 255]
- Data is hex-encoded for efficient transmission over TCP
- Python automatically decodes hex strings back to numpy arrays

The JSON structure:
```json
{
    "camera_2d": {
        "space": "box",
        "size": [84, 84, 3]
    }
}
```

Python creates `spaces.Box(low=0, high=255, shape=(84, 84, 3), dtype=np.uint8)`.

**Sources**: [godot_rl/core/godot_env.py:407-414](), [godot_rl/core/godot_env.py:226-240](), [godot_rl/core/godot_env.py:433-438]()

### Discrete Observation Space

Discrete observation spaces represent categorical observations.

**Example**: Discrete state observation

The JSON structure:
```json
{
    "state": {
        "space": "discrete",
        "size": 5
    }
}
```

Python creates `spaces.Discrete(5)`, representing integer observations in [0, 4].

**Sources**: [godot_rl/core/godot_env.py:422-426]()

### Dictionary Observation Spaces (Multiple Observations)

Multiple observation types can be combined by returning multiple keys in the observation Dictionary.

**Example**: Vector observations with raycast sensors

```gdscript
func get_obs() -> Dictionary:
    var agent_state = [position.x, position.y, velocity.x, velocity.y]
    var raycast_data = raycast_sensor.get_observation()
    return {
        "state": agent_state,
        "raycast": raycast_data
    }
```

Python creates `spaces.Dict({"state": Box(...), "raycast": Box(...)})`.

**Sources**: [godot_rl/core/godot_env.py:404-427]()

## Action Space Conversion and Processing

The `ActionSpaceProcessor` class handles conversion between the potentially complex action spaces defined in Godot (Dict or Tuple of spaces) and the simplified action spaces expected by some RL algorithms.

```mermaid
graph TB
    subgraph OriginalSpace["Original Action Space from Godot"]
        DictSpace["spaces.Dict OrderedDict<br/>{'move': Box(2), 'jump': Discrete(2)}"]
        TupleSpace["spaces.Tuple<br/>[Box(2), Discrete(2)]"]
    end
    
    subgraph ConversionLogic["ActionSpaceProcessor"]
        CheckConvert["convert_action_space flag"]
        AllDiscrete["All actions discrete?"]
        OnlyOne["Only one action?"]
        
        CheckConvert --> AllDiscrete
        CheckConvert --> OnlyOne
    end
    
    subgraph ConvertedSpace["Converted Action Space"]
        NoConversion["Original space<br/>(if convert=False)"]
        SingleDiscrete["spaces.Discrete(n)<br/>(if only one discrete)"]
        MultiDiscrete["spaces.MultiDiscrete([n1, n2, ...])<br/>(if all discrete)"]
        FlatBox["spaces.Box(-1, 1, shape=(total_size,))<br/>(if mixed or all continuous)"]
    end
    
    subgraph Frameworks["Framework Compatibility"]
        SB3Needs["SB3 needs single space"]
        CleanRLNeeds["CleanRL needs single space"]
        RLLibSupports["RLLib supports Dict/Tuple"]
        SFSupports["Sample Factory supports Dict/Tuple"]
    end
    
    DictSpace --> TupleSpace
    TupleSpace --> CheckConvert
    
    CheckConvert -->|False| NoConversion
    OnlyOne -->|Yes| SingleDiscrete
    AllDiscrete -->|Yes| MultiDiscrete
    AllDiscrete -->|No| FlatBox
    
    SingleDiscrete --> SB3Needs
    FlatBox --> SB3Needs
    MultiDiscrete --> SB3Needs
    SingleDiscrete --> CleanRLNeeds
    FlatBox --> CleanRLNeeds
    NoConversion --> RLLibSupports
    NoConversion --> SFSupports
```

**Sources**: [godot_rl/core/utils.py:31-133](), [godot_rl/core/godot_env.py:84-89]()

### Conversion Rules

The conversion behavior is controlled by the `convert_action_space` parameter when initializing `GodotEnv`:

| Original Space | convert_action_space | Resulting Space |
|----------------|---------------------|-----------------|
| Single Discrete(n) | Any | Discrete(n) - no conversion needed |
| Multiple Discrete actions | True | MultiDiscrete([n1, n2, ...]) |
| Multiple Discrete actions | False | Tuple([Discrete(n1), Discrete(n2), ...]) |
| Continuous actions only | True | Box(-1, 1, shape=(total_dims,)) - flattened |
| Mixed actions | True | Box(-1, 1, shape=(total_dims,)) - discrete→binary |
| Any | False | Original Dict/Tuple preserved |

**Important**: Stable Baselines 3 and CleanRL require single action spaces, so they always use `convert_action_space=True`. RLLib and Sample Factory support complex spaces and typically use `convert_action_space=False`.

**Sources**: [godot_rl/core/utils.py:37-82](), [godot_rl/wrappers/stable_baselines_wrapper.py:29-36]()

### Action Reconversion

When actions are sent from Python to Godot, the `ActionSpaceProcessor.to_original_dist()` method converts them back to the original multi-head format expected by Godot.

**Conversion Process**:

1. **All discrete**: Integer actions are split into multiple discrete actions
2. **All continuous**: Flattened vector is split into multiple Box actions
3. **Mixed**: Continuous values > 0 are converted to binary discrete actions, rest stay continuous

The reconverted actions are then serialized by `from_numpy()` and sent to Godot as a list of dictionaries.

**Sources**: [godot_rl/core/utils.py:91-133](), [godot_rl/core/godot_env.py:146-173](), [godot_rl/core/godot_env.py:189-203]()

## Multi-Agent Observation and Action Spaces

When multiple AIController instances exist in a scene, each can have its own observation and action spaces. The system handles this through lists of spaces.

```mermaid
graph TB
    subgraph GodotEnv["Godot Environment"]
        Agent1["AIController 1<br/>policy_name: 'player'"]
        Agent2["AIController 2<br/>policy_name: 'enemy'"]
        Agent3["AIController 3<br/>policy_name: 'player'"]
    end
    
    subgraph Python["GodotEnv Python Side"]
        NumEnvs["num_envs = 3"]
        ActionSpacesList["action_spaces = [<br/>  Dict{'move': Box(2)},<br/>  Dict{'move': Box(2), 'shoot': Discrete(2)},<br/>  Dict{'move': Box(2)}<br/>]"]
        ObsSpacesList["observation_spaces = [<br/>  Dict{'obs': Box(4)},<br/>  Dict{'obs': Box(6)},<br/>  Dict{'obs': Box(4)}<br/>]"]
        PolicyNames["agent_policy_names = [<br/>  'player',<br/>  'enemy',<br/>  'player'<br/>]"]
        
        NumEnvs --> ActionSpacesList
        NumEnvs --> ObsSpacesList
        NumEnvs --> PolicyNames
    end
    
    subgraph SingleAgent["Single-Agent Accessors"]
        ObsSpace["observation_space = observation_spaces[0]"]
        ActionSpace["action_space (via ActionSpaceProcessor)"]
    end
    
    Agent1 --> NumEnvs
    Agent2 --> NumEnvs
    Agent3 --> NumEnvs
    
    ActionSpacesList --> SingleAgent
    ObsSpacesList --> SingleAgent
```

**Sources**: [godot_rl/core/godot_env.py:74-93](), [godot_rl/core/godot_env.py:370-431]()

### Space Lists

The `GodotEnv` class maintains lists of spaces:

- `action_spaces`: List of `spaces.Dict`, one per agent
- `observation_spaces`: List of `spaces.Dict`, one per agent  
- `tuple_action_spaces`: List of `spaces.Tuple` conversions for Sample Factory
- `agent_policy_names`: List of policy names for multi-policy training

For single-agent or shared-policy scenarios, convenience accessors are provided:
- `observation_space`: Returns `observation_spaces[0]`
- `action_space`: Returns the processed space from `action_space_processor`

**Sources**: [godot_rl/core/godot_env.py:74-93]()

### Backward Compatibility

For backward compatibility with older Godot plugin versions:

- If `action_space` is received as a dict (not a list), it's replicated for all agents
- If `observation_space` is received as a dict (not a list), it's replicated for all agents
- If `agent_policy_names` is not sent, defaults to `["shared_policy"] * num_envs`

**Sources**: [godot_rl/core/godot_env.py:377-382](), [godot_rl/core/godot_env.py:401-402](), [godot_rl/core/godot_env.py:429-431]()

## Complete Example: Ring Pong Environment

This example from the custom environment tutorial demonstrates a complete observation and action space definition:

### Action Space Definition

```gdscript
func get_action_space() -> Dictionary:
    return {
        "move_action": {
            "size": 1,
            "action_type": "continuous"
        }
    }
```

This defines a single continuous action controlling the paddle's rotation speed (1D continuous action in range [-1, 1]).

### Observation Space (Inferred from get_obs)

```gdscript
func get_obs() -> Dictionary:
    var ball_pos = to_local(_player.ball.global_position)
    var ball_vel = to_local(_player.ball.linear_velocity)
    var obs = [ball_pos.x, ball_pos.z, ball_vel.x/10.0, ball_vel.z/10.0]
    return {"obs": obs}
```

This returns a 4-dimensional observation vector containing:
- Ball position (x, z) in paddle's local coordinates
- Ball velocity (x, z) scaled by 0.1

The Godot Sync node infers this is a Box(4) observation space.

### Using the Action in Physics

```gdscript
func _physics_process(delta):
    if ai_controller.needs_reset:
        ai_controller.reset()
        ball.reset()
        return
        
    var movement : float
    if ai_controller.heuristic == "human":
        movement = Input.get_axis("rotate_anticlockwise", "rotate_clockwise")
    else:
        movement = ai_controller.move_action  # Uses the action from policy
    rotate_y(movement * delta * rotation_speed)
```

**Sources**: [docs/CUSTOM_ENV.md:105-167]()

## Space Definition Validation

The system performs validation when parsing space definitions:

```mermaid
flowchart TD
    ReceiveJSON["Receive action/observation space JSON"]
    
    ParseActionType["Parse action_type field"]
    ValidateActionType{"Is 'discrete' or 'continuous'?"}
    ActionError["Assert error:<br/>'action space X is not supported'"]
    CreateActionSpace["Create spaces.Discrete or spaces.Box"]
    
    ParseObsType["Parse space field"]
    ValidateObsType{"Is 'box' or 'discrete'?"}
    ObsError["Assert error:<br/>'observation space X is not supported'"]
    CreateObsSpace["Create spaces.Box or spaces.Discrete"]
    
    ReceiveJSON --> ParseActionType
    ParseActionType --> ValidateActionType
    ValidateActionType -->|No| ActionError
    ValidateActionType -->|Yes| CreateActionSpace
    
    ReceiveJSON --> ParseObsType
    ParseObsType --> ValidateObsType
    ValidateObsType -->|No| ObsError
    ValidateObsType -->|Yes| CreateObsSpace
```

**Error Messages**:
- Action space: `f"action space {v['action_type']} is not supported"`
- Observation space: `f"observation space {v['space']} is not supported"`

**Sources**: [godot_rl/core/godot_env.py:390-393](), [godot_rl/core/godot_env.py:424-426]()

## Framework-Specific Space Handling

Different RL frameworks have different space requirements:

| Framework | Action Space Support | convert_action_space | Wrapper Class |
|-----------|---------------------|---------------------|---------------|
| Stable Baselines 3 | Single Box or Discrete only | `True` (forced) | `StableBaselinesGodotEnv` |
| CleanRL | Single Box or Discrete | `True` (in examples) | `CleanRLGodotEnv` |
| Ray RLLib | Dict, Tuple, Box, Discrete | `False` (native support) | `RayVectorGodotEnv` |
| Sample Factory | Dict, Tuple, Box, Discrete | `False` (native support) | `SampleFactoryEnvWrapper` |

**SB3 Validation**: `StableBaselinesGodotEnv` explicitly checks that after conversion, the action space is not a Tuple with multiple spaces, as SB3 only supports single action spaces.

**Sources**: [godot_rl/wrappers/stable_baselines_wrapper.py:44-55](), [godot_rl/wrappers/stable_baselines_wrapper.py:29-38](), [godot_rl/wrappers/ray_wrapper.py:15-37](), [godot_rl/wrappers/sample_factory_wrapper.py:15-45]()

## Summary Table: Space Types and Properties

| Space Type | GDScript Definition | Python Gymnasium Space | Data Type | Typical Use |
|-----------|---------------------|----------------------|-----------|-------------|
| Discrete Action | `{"action_type": "discrete", "size": n}` | `spaces.Discrete(n)` | Integer [0, n-1] | Categorical choices |
| Continuous Action | `{"action_type": "continuous", "size": d}` | `spaces.Box(-1, 1, shape=(d,))` | Float32 [-1, 1] | Real-valued control |
| Box Observation | `{"space": "box", "size": [d]}` | `spaces.Box(low, high, shape=(d,))` | Float32 | Sensor vectors |
| Box 2D Observation | `{"space": "box", "size": [h,w,c]}` (key contains "2d") | `spaces.Box(0, 255, shape=(h,w,c), dtype=uint8)` | UInt8 [0, 255] | Camera images |
| Discrete Observation | `{"space": "discrete", "size": n}` | `spaces.Discrete(n)` | Integer [0, n-1] | Categorical states |
| Dict Actions | Multiple keys in action_space dict | `spaces.Dict` or converted | Mixed | Multiple action heads |
| Dict Observations | Multiple keys in obs dict | `spaces.Dict` | Mixed | Multiple observation types |

**Sources**: [godot_rl/core/godot_env.py:362-431](), [godot_rl/core/utils.py:31-89]()

---

# Page: Reward Functions and Episode Management

# Reward Functions and Episode Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADV_CLEAN_RL.md](docs/ADV_CLEAN_RL.md)
- [docs/ADV_RLLIB.md](docs/ADV_RLLIB.md)
- [docs/ADV_SAMPLE_FACTORY.md](docs/ADV_SAMPLE_FACTORY.md)
- [docs/ADV_STABLE_BASELINES_3.md](docs/ADV_STABLE_BASELINES_3.md)
- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)

</details>



This document covers two critical aspects of reinforcement learning in Godot RL Agents: reward functions that shape agent behavior, and episode management that controls training cycles through termination, truncation, and reset mechanisms.

For information about implementing observations and defining action spaces, see pages 4.2 and 4.3.

## Reward Functions

The reward function defines the agent's goal by providing numerical feedback about its performance. The agent learns a policy that maximizes cumulative reward over time.

```mermaid
flowchart LR
    subgraph "Episode Lifecycle"
        Reset[Episode Start/Reset] --> Action[Agent Action]
        Action --> Physics[Physics Process]
        Physics --> Reward[Reward Calculation]
        Reward --> Term{Termination?}
        Term -->|No| Action
        Term -->|Yes| Reset
    end
```

Title: Episode Lifecycle with Reward Feedback

Sources: [docs/CUSTOM_ENV.md:148-167]()

### Implementing Reward Functions

Reward functions are implemented by extending `AIController3D` or `AIController2D` and implementing the `get_reward()` method. The method returns the current value of the inherited `reward` property.

```mermaid
flowchart TD
    AIController[AIController3D/2D] -->|extends| CustomController[controller.gd]
    CustomController -->|implements| GetReward[get_reward]
    CustomController -->|modifies| RewardProperty[reward property]
    GameEvents[Game Events] -->|trigger| RewardUpdate[Reward Updates]
    RewardUpdate -->|modify| RewardProperty
    GetReward -->|returns| RewardProperty
```

Title: Reward Function Implementation Structure

Sources: [docs/CUSTOM_ENV.md:119-120]()

The `get_reward()` method is called by the `Sync` node to collect reward values:

[docs/CUSTOM_ENV.md:119-120]()

The `reward` property is updated in your game logic based on events:

[docs/CUSTOM_ENV.md:166-167]()

Sources: [docs/CUSTOM_ENV.md:119-120, 166-167]()

### Reward Shaping Strategies

| Strategy | Description | Use Case | Example |
|----------|-------------|----------|---------|
| **Sparse Rewards** | Feedback only at goal achievement | Simple goals, well-defined success | +10.0 when collecting fruit |
| **Dense Rewards** | Continuous feedback each timestep | Complex navigation, progress tracking | +0.1 per unit of distance reduction |
| **Shaped Rewards** | Multiple reward components combined | Multi-objective tasks | Distance + milestone + goal rewards |
| **Penalties** | Negative rewards for undesired behavior | Avoiding obstacles, time efficiency | -10.0 when hitting walls |

Sources: [docs/EXAMPLE_ENVIRONMENTS.md:19-24, 63-66]()

#### Sparse Rewards
Sparse rewards are awarded only at significant events:

[docs/CUSTOM_ENV.md:166-167]()

#### Dense Rewards
Dense rewards provide continuous guidance based on progress:

[docs/CUSTOM_ENV.md:111-117]()

The Ball Chase environment uses distance-based dense rewards where the agent receives incremental rewards for reducing distance to the target.

#### Reward Shaping
Reward shaping combines multiple reward components to guide learning. The Ring Pong example from the custom environment tutorial demonstrates this by combining position and velocity observations with collision-based rewards.

Sources: [docs/CUSTOM_ENV.md:111-117, 166-167](), [docs/EXAMPLE_ENVIRONMENTS.md:19-24, 63-66]()

### Repository Examples

Example environments demonstrate different reward strategies:

| Environment | Dense Reward | Sparse Reward | Penalty | Reset Condition |
|-------------|--------------|---------------|---------|-----------------|
| **Ball Chase** | Distance to fruit | +10.0 collecting fruit | -10.0 hitting wall | Wall collision, 5000 steps |
| **Jumper Hard** | Distance to platform | +10.0 reaching platform | -10.0 falling off | Falling, 5000 steps |
| **Fly By** | Distance to waypoint | +10.0 reaching waypoint | -10.0 leaving area | Leaving area, 5000 steps |

Sources: [docs/EXAMPLE_ENVIRONMENTS.md:19-24, 63-66, 100-103]()

### Reward Design Best Practices

| Best Practice | Description |
|---------------|-------------|
| **Align with goal** | Reward function should directly encourage desired behavior |
| **Balance density** | Combine dense rewards for guidance with sparse rewards for milestones |
| **Normalize scale** | Keep rewards in a reasonable range to avoid training instability |
| **Avoid reward hacking** | Test for exploits where agent maximizes reward without achieving goal |
| **Reset properly** | Use `AIController.reset()` to clear accumulated rewards between episodes |

Sources: [docs/CUSTOM_ENV.md](), [docs/EXAMPLE_ENVIRONMENTS.md]()

## Episode Management

Episode management controls when training cycles end and restart through termination, truncation, and reset mechanisms. Proper episode management is critical for effective training.

```mermaid
stateDiagram-v2
    [*] --> Running: Episode Start
    Running --> Terminated: done=true
    Running --> Truncated: Time Limit Reached
    Terminated --> Resetting: needs_reset=true
    Truncated --> Resetting: needs_reset=true
    Resetting --> Running: reset() called
```

Title: Episode State Machine

Sources: [docs/CUSTOM_ENV.md:148-167]()

### Episode Termination vs Truncation

RL frameworks distinguish between two types of episode endings:

| Type | Meaning | Flag | Example |
|------|---------|------|---------|
| **Termination** | Episode ends due to terminal state | `done=true` | Agent falls off platform, goal reached |
| **Truncation** | Episode ends due to time limit | `truncated=true` | 5000 timestep limit reached |

This distinction is important because the agent should learn differently from terminal states (no future value) versus truncated states (value continues but episode cut short).

Sources: [docs/EXAMPLE_ENVIRONMENTS.md:26-28, 69-70, 106-107]()

### Implementing Episode Termination

Termination is signaled by setting the `done` and `needs_reset` flags on the `AIController`:

[docs/CUSTOM_ENV.md:148-151]()

The `game_over()` method sets both flags to indicate the episode has ended and requires a reset.

```mermaid
flowchart TD
    GameEvent[Game Event] -->|collision/goal| GameOver[game_over]
    GameOver --> SetDone["ai_controller.done = true"]
    GameOver --> SetReset["ai_controller.needs_reset = true"]
    SetDone --> SyncCollect[Sync collects done flag]
    SetReset --> PhysicsCheck[Physics process checks]
    PhysicsCheck --> Reset[ai_controller.reset]
```

Title: Episode Termination Flow

Sources: [docs/CUSTOM_ENV.md:148-151]()

### Implementing Reset Logic

The reset logic is typically placed in the `_physics_process` method:

[docs/CUSTOM_ENV.md:152-156]()

This pattern ensures the environment is reset before the next step. The `reset()` method on `AIController` clears the reward accumulator and resets internal state.

Sources: [docs/CUSTOM_ENV.md:152-156]()

### Episode Truncation (Time Limits)

Episode truncation occurs when a maximum timestep limit is reached. Example environments use 5000 timestep limits:

[docs/EXAMPLE_ENVIRONMENTS.md:28, 70, 107]()

The Godot RL framework automatically handles truncation through the `Sync` node. When the episode step count exceeds the limit, the framework sets the truncation flag and triggers a reset.

Sources: [docs/EXAMPLE_ENVIRONMENTS.md:26-28, 69-70, 106-107]()

## Custom Info Dictionaries

Custom info dictionaries allow passing additional metadata to the training framework beyond observations and rewards. A common use case is tracking episode success for computing success rates.

### Implementing Success Tracking

To track episode success, implement the `get_info()` method in your `AIController`:

[docs/ADV_STABLE_BASELINES_3.md:122-128]()

The `is_success` field should be set based on your environment's success criteria:

[docs/ADV_STABLE_BASELINES_3.md:134-143]()

```mermaid
flowchart LR
    Episode[Episode Ends] --> Check{Success?}
    Check -->|Yes| SetSuccess["is_success = true"]
    Check -->|No| SetFail["is_success = false"]
    SetSuccess --> GetInfo[get_info returns dict]
    SetFail --> GetInfo
    GetInfo --> SyncNode[Sync sends to Python]
    SyncNode --> SB3[Stable Baselines 3]
    SB3 --> TensorBoard[TensorBoard logs success_rate]
```

Title: Success Rate Tracking Flow

Sources: [docs/ADV_STABLE_BASELINES_3.md:122-164]()

### Alternative Episode Ending Pattern

An alternative pattern uses explicit flag setting:

[docs/ADV_STABLE_BASELINES_3.md:148-153]()

This pattern is useful when termination logic is not centralized in a single method.

Sources: [docs/ADV_STABLE_BASELINES_3.md:122-164]()

### Info Dictionary Schema

The info dictionary returned by `get_info()` can contain arbitrary key-value pairs. Common fields:

| Field | Type | Purpose | Framework Support |
|-------|------|---------|-------------------|
| `is_success` | `bool` | Episode success indicator | Stable Baselines 3 |
| Custom metrics | Various | Environment-specific metadata | All frameworks |

The info dictionary is only required when the episode ends (`done=true`). Otherwise, return an empty dictionary.

Sources: [docs/ADV_STABLE_BASELINES_3.md:122-128]()

### Monitoring Success Rates

When `is_success` is implemented, Stable Baselines 3 automatically logs success rates to TensorBoard:

[docs/ADV_STABLE_BASELINES_3.md:162-164]()

View these metrics by running TensorBoard:

[docs/TRAINING_STATISTICS.md:3-11]()

Sources: [docs/ADV_STABLE_BASELINES_3.md:162-164](), [docs/TRAINING_STATISTICS.md:3-11]()

## Complete Implementation Example

Here's a complete example integrating rewards, termination, and info dictionaries:

```mermaid
flowchart TD
    subgraph Controller["controller.gd (extends AIController3D)"]
        GetObs[get_obs] --> ObsDict["return obs dict"]
        GetReward[get_reward] --> RewardValue["return reward"]
        GetActionSpace[get_action_space] --> ActionDict["return action dict"]
        SetAction[set_action] --> StoreAction["store move_action"]
        GetInfo[get_info] --> InfoDict["return is_success"]
    end
    
    subgraph Player["player.gd"]
        PhysicsProcess[_physics_process] --> CheckReset{needs_reset?}
        CheckReset -->|Yes| ResetAll[reset controller and ball]
        CheckReset -->|No| ApplyAction[apply move_action]
        Collision[_on_area_entered] --> UpdateReward["reward += 1.0"]
        GameOver[game_over] --> SetFlags["done=true, needs_reset=true, is_success=..."]
    end
    
    Controller -.->|used by| Player
```

Title: Complete AIController Implementation Structure

This example is based on the Ring Pong tutorial environment structure:

- [docs/CUSTOM_ENV.md:105-132]() - Controller implementation
- [docs/CUSTOM_ENV.md:138-167]() - Player integration

Sources: [docs/CUSTOM_ENV.md:105-167]()

## Troubleshooting Common Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Reward scale too large** | Unstable learning, sudden policy collapse | Normalize rewards to a smaller scale |
| **Reward too sparse** | Agent doesn't learn or learns very slowly | Add dense reward components to guide learning |
| **Contradictory rewards** | Agent exhibits confused or oscillating behavior | Ensure all reward components align toward the same goal |
| **Reward hacking** | Agent finds unexpected ways to maximize reward | Redesign reward function to close exploits |
| **Poor exploration** | Agent gets stuck in local optima | Add exploration bonuses or entropy regularization |

## Monitoring Reward During Training

You can monitor the rewards your agent receives during training using TensorBoard. This can help you diagnose issues with your reward function and track learning progress.

```bash
tensorboard --logdir ./logs/[RL_FRAMEWORK]
```

Then visit http://localhost:6006 in your browser to view training statistics, including reward metrics.

Sources: [docs/TRAINING_STATISTICS.md:1-9]

## Conclusion

Designing effective reward functions is a crucial aspect of successful reinforcement learning. By understanding the different types of rewards and following best practices, you can create reward functions that effectively guide your agents toward desired behaviors. Remember that reward function design is often an iterative process—start simple, observe results, and refine as needed.

---

# Page: Environment Configuration via CLI Arguments

# Environment Configuration via CLI Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)

</details>



## Purpose and Scope

This page explains how to pass runtime configuration parameters from Python training scripts to Godot environments using command-line arguments. This mechanism enables dynamic environment configuration (e.g., difficulty levels, starting positions, level selection, procedural generation seeds) without rebuilding the Godot executable.

For information about defining observation and action spaces, see [Defining Observation and Action Spaces](#4.3). For general environment setup and scene configuration, see [Environment Setup Workflow](#4.1).

---

## System Overview

When a Python training script instantiates an environment wrapper, any unrecognized keyword arguments are automatically converted to command-line arguments and passed to the Godot executable process. The `Sync` node in Godot receives these arguments during initialization and stores them in a dictionary accessible to all game scripts.

### CLI Argument Flow Architecture

```mermaid
sequenceDiagram
    participant PyScript as "Python Training Script"
    participant Wrapper as "Environment Wrapper<br/>(e.g., StableBaselinesGodotEnv)"
    participant Process as "Subprocess Launcher"
    participant GodotExec as "Godot Executable"
    participant SyncNode as "Sync Node<br/>(sync.gd)"
    participant GameLogic as "Game Scripts<br/>(AIController, etc.)"
    
    Note over PyScript,GameLogic: Environment Initialization
    
    PyScript->>Wrapper: "env = StableBaselinesGodotEnv(<br/>env_path='game.x86_64',<br/>starting_level='RainbowRoad',<br/>difficulty=3)"
    
    Wrapper->>Wrapper: "Extract custom kwargs<br/>(starting_level, difficulty)"
    Wrapper->>Wrapper: "Convert to CLI args<br/>['--starting_level=RainbowRoad',<br/>'--difficulty=3']"
    
    Wrapper->>Process: "Launch with args:<br/>--port=11008<br/>--env_seed=42<br/>--speedup=1<br/>--starting_level=RainbowRoad<br/>--difficulty=3"
    
    Process->>GodotExec: "Start process with CLI args"
    
    GodotExec->>SyncNode: "_ready() called<br/>Parse OS.get_cmdline_args()"
    
    SyncNode->>SyncNode: "Populate args dictionary:<br/>{'port': '11008',<br/>'env_seed': '42',<br/>'speedup': '1',<br/>'starting_level': 'RainbowRoad',<br/>'difficulty': '3'}"
    
    Note over SyncNode: "args dict available for access"
    
    GameLogic->>SyncNode: "get_starting_level()"
    SyncNode->>SyncNode: "args.get('starting_level', None)"
    SyncNode-->>GameLogic: "'RainbowRoad'"
    
    GameLogic->>GameLogic: "Configure environment<br/>based on arguments"
```

Sources: [docs/CUSTOM_ENV.md:210-241]()

---

## Python Side: Passing CLI Arguments

### Environment Wrapper Support

All framework-specific wrappers support custom CLI argument passing through their constructors:

| Wrapper Class | Module | Supported Frameworks |
|--------------|--------|---------------------|
| `StableBaselinesGodotEnv` | `godot_rl.wrappers.stable_baselines_wrapper` | Stable Baselines 3 |
| `RayVectorGodotEnv` | `godot_rl.wrappers.ray_wrapper` | Ray RLlib |
| `SampleFactoryEnvWrapper` | `godot_rl.wrappers.sample_factory_wrapper` | Sample Factory |
| `CleanRLGodotEnv` | `godot_rl.wrappers.clean_rl_wrapper` | CleanRL |

### Argument Passing Mechanism

Custom arguments are passed as keyword arguments to the wrapper constructor. Any keyword argument not recognized as a standard parameter is automatically converted to a command-line argument in the format `--key=value`.

**Example: Single Custom Argument**

```python
from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv

env = StableBaselinesGodotEnv(
    env_path="path/to/game.x86_64",
    port=11008,
    env_seed=42,
    speedup=1,
    starting_level="RainbowRoad"  # Custom argument
)
```

Console output from Godot executable:
```
getting command line arguments
--port=11008
--env_seed=42
--speedup=1
--starting_level=RainbowRoad
```

**Example: Multiple Custom Arguments**

```python
env = StableBaselinesGodotEnv(
    env_path="path/to/game.x86_64",
    port=11008,
    starting_level="RainbowRoad",
    difficulty=3,
    player_character="mario",
    enable_powerups=True,
    time_limit=300
)
```

Sources: [docs/CUSTOM_ENV.md:210-231]()

### Standard Wrapper Arguments

The following arguments are recognized by the wrapper itself and control communication/environment behavior:

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `env_path` | `str` | Required | Path to Godot executable |
| `port` | `int` | 11008 | TCP port for communication |
| `env_seed` | `int` | `None` | Random seed |
| `speedup` | `int` | 1 | Physics speed multiplier |
| `show_window` | `bool` | `False` | Display Godot window |
| `n_parallel` | `int` | 1 | Number of parallel environments (SB3) |

These standard arguments are also passed to Godot as CLI arguments and are accessible via the `args` dictionary.

---

## Godot Side: Accessing CLI Arguments

### The Sync Node args Dictionary

The `Sync` node (defined in the `sync.gd` script) parses command-line arguments during its `_ready()` method and stores them in an `args` dictionary. This dictionary persists for the lifetime of the environment.

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Python Layer"
        WrapperConstructor["Wrapper Constructor<br/>e.g., StableBaselinesGodotEnv.__init__()"]
        CustomKwargs["Custom Keyword Arguments<br/>starting_level='RainbowRoad'"]
    end
    
    subgraph "Process Layer"
        CLIArgs["Command-Line Arguments<br/>--starting_level=RainbowRoad"]
        GodotProcess["Godot Executable Process"]
    end
    
    subgraph "Godot GDScript Layer"
        OSGetCmdline["OS.get_cmdline_args()"]
        SyncNode["Sync Node<br/>sync.gd"]
        ArgsDict["args: Dictionary<br/>{'starting_level': 'RainbowRoad'}"]
        GameScripts["Game Scripts<br/>player.gd, controller.gd, etc."]
    end
    
    WrapperConstructor --> CustomKwargs
    CustomKwargs -->|"Converted to"| CLIArgs
    CLIArgs -->|"Passed to"| GodotProcess
    GodotProcess -->|"Godot Engine calls"| OSGetCmdline
    OSGetCmdline -->|"Parsed in _ready()"| SyncNode
    SyncNode -->|"Stores in"| ArgsDict
    ArgsDict -->|"Accessed by"| GameScripts
    
    style ArgsDict fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SyncNode fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [docs/CUSTOM_ENV.md:234-240]()

### Accessing Arguments in GDScript

The `sync.gd` script provides access to the `args` dictionary. You can access this from any script that has a reference to the `Sync` node.

**Method 1: Direct Access from Sync Node**

If you have a script attached to the `Sync` node or a child of it:

```gdscript
# In sync.gd or a script extending it
func get_starting_level():
    return args.get("starting_level", null)

func get_difficulty():
    var difficulty_str = args.get("difficulty", "1")
    return int(difficulty_str)  # Convert string to int
```

**Method 2: Access from Game Scripts**

From any game script (e.g., in your AIController or game manager):

```gdscript
extends Node3D

var sync_node

func _ready():
    # Get reference to Sync node
    sync_node = get_node("/root/Sync")  # Adjust path as needed
    
    # Access arguments
    var starting_level = sync_node.args.get("starting_level", null)
    var difficulty = int(sync_node.args.get("difficulty", "1"))
    
    # Configure environment based on arguments
    if starting_level != null:
        load_level(starting_level)
    
    set_difficulty(difficulty)
```

**Method 3: Helper Functions**

Create helper functions in your scripts to encapsulate argument access:

```gdscript
extends AIController3D

func get_env_config(key: String, default_value):
    var sync_node = get_node("/root/Sync")
    return sync_node.args.get(key, default_value)

func _ready():
    var player_speed = float(get_env_config("player_speed", "5.0"))
    var max_health = int(get_env_config("max_health", "100"))
    var enable_debug = get_env_config("enable_debug", "false") == "true"
```

Sources: [docs/CUSTOM_ENV.md:234-240]()

### Type Conversion

**Important:** All command-line arguments are received as strings. You must convert them to the appropriate types in your GDScript code.

| Python Type | Godot Receives | GDScript Conversion |
|-------------|----------------|---------------------|
| `int` | `"123"` | `int(value)` |
| `float` | `"3.14"` | `float(value)` |
| `bool` | `"True"` / `"False"` | `value == "true"` or `value.to_lower() == "true"` |
| `str` | `"text"` | Use directly |
| `list`/`dict` | Not supported | Consider JSON encoding |

**Example: Type Conversion**

```gdscript
# Python side: difficulty=3
var difficulty_str = sync_node.args.get("difficulty", "1")
var difficulty = int(difficulty_str)  # Convert "3" → 3

# Python side: spawn_rate=0.5
var spawn_rate_str = sync_node.args.get("spawn_rate", "1.0")
var spawn_rate = float(spawn_rate_str)  # Convert "0.5" → 0.5

# Python side: enable_enemies=True
var enable_str = sync_node.args.get("enable_enemies", "false")
var enable_enemies = enable_str.to_lower() == "true"  # Convert "True" → true
```

---

## Common Use Cases

### Use Case 1: Level Selection

**Scenario:** Train agents on different levels or maps without rebuilding the executable.

**Python Side:**

```python
# Train on Level 1
env_level1 = StableBaselinesGodotEnv(
    env_path="game.x86_64",
    starting_level="Level1",
    port=11008
)

# Train on Level 2 (different port for parallel training)
env_level2 = StableBaselinesGodotEnv(
    env_path="game.x86_64",
    starting_level="Level2",
    port=11009
)
```

**Godot Side:**

```gdscript
extends Node3D

var sync_node

func _ready():
    sync_node = get_node("/root/Sync")
    var level_name = sync_node.args.get("starting_level", "Level1")
    load_level(level_name)

func load_level(level_name: String):
    match level_name:
        "Level1":
            # Load Level 1 scene
            pass
        "Level2":
            # Load Level 2 scene
            pass
        _:
            print("Unknown level: ", level_name)
```

Sources: [docs/CUSTOM_ENV.md:210-223]()

### Use Case 2: Difficulty Scaling

**Scenario:** Train curriculum learning by gradually increasing difficulty.

**Python Side:**

```python
# Curriculum learning loop
for difficulty in range(1, 6):
    env = StableBaselinesGodotEnv(
        env_path="game.x86_64",
        difficulty=difficulty,
        enemy_count=difficulty * 2,
        enemy_speed=1.0 + (difficulty * 0.2)
    )
    
    model.learn(total_timesteps=100000)
```

**Godot Side:**

```gdscript
extends Node3D

var sync_node
var difficulty: int
var enemy_count: int
var enemy_speed: float

func _ready():
    sync_node = get_node("/root/Sync")
    
    difficulty = int(sync_node.args.get("difficulty", "1"))
    enemy_count = int(sync_node.args.get("enemy_count", "5"))
    enemy_speed = float(sync_node.args.get("enemy_speed", "1.0"))
    
    configure_difficulty()

func configure_difficulty():
    for i in range(enemy_count):
        spawn_enemy(enemy_speed)
```

### Use Case 3: Agent Configuration

**Scenario:** Configure agent properties (character, appearance, abilities) at runtime.

**Python Side:**

```python
env = StableBaselinesGodotEnv(
    env_path="game.x86_64",
    player_character="warrior",
    player_color="red",
    enable_double_jump=True,
    max_speed=10.0
)
```

**Godot Side:**

```gdscript
extends AIController3D

var sync_node
var character_type: String
var player_color: String
var can_double_jump: bool
var max_speed: float

func _ready():
    sync_node = get_node("/root/Sync")
    
    character_type = sync_node.args.get("player_character", "warrior")
    player_color = sync_node.args.get("player_color", "blue")
    can_double_jump = sync_node.args.get("enable_double_jump", "false") == "true"
    max_speed = float(sync_node.args.get("max_speed", "5.0"))
    
    configure_player()

func configure_player():
    # Load appropriate character model
    load_character_model(character_type)
    
    # Set visual properties
    set_color(player_color)
    
    # Configure abilities
    $Movement.max_speed = max_speed
    $Movement.double_jump_enabled = can_double_jump
```

### Use Case 4: Procedural Generation Seeds

**Scenario:** Control procedural generation for reproducible environments.

**Python Side:**

```python
# Fixed seed for evaluation
env_eval = StableBaselinesGodotEnv(
    env_path="game.x86_64",
    env_seed=42,  # Standard parameter
    terrain_seed=12345,  # Custom procedural gen seed
    enemy_spawn_seed=67890
)
```

**Godot Side:**

```gdscript
extends Node3D

var sync_node
var terrain_rng: RandomNumberGenerator
var enemy_rng: RandomNumberGenerator

func _ready():
    sync_node = get_node("/root/Sync")
    
    # Get custom seeds
    var terrain_seed = int(sync_node.args.get("terrain_seed", "0"))
    var enemy_seed = int(sync_node.args.get("enemy_spawn_seed", "0"))
    
    # Initialize separate RNGs for different systems
    terrain_rng = RandomNumberGenerator.new()
    if terrain_seed > 0:
        terrain_rng.seed = terrain_seed
    
    enemy_rng = RandomNumberGenerator.new()
    if enemy_seed > 0:
        enemy_rng.seed = enemy_seed
    
    generate_terrain()
    spawn_enemies()

func generate_terrain():
    # Use terrain_rng for reproducible terrain generation
    for x in range(100):
        var height = terrain_rng.randf() * 10
        create_terrain_block(x, height)

func spawn_enemies():
    # Use enemy_rng for reproducible enemy placement
    for i in range(10):
        var position = Vector3(
            enemy_rng.randf() * 100,
            0,
            enemy_rng.randf() * 100
        )
        spawn_enemy_at(position)
```

---

## Complete Example: Multi-Configuration Training

This example demonstrates a complete training pipeline that uses CLI arguments to train agents on multiple configurations.

### Python Training Script

```python
from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import VecMonitor

# Define training configurations
configs = [
    {
        "name": "easy",
        "difficulty": 1,
        "enemy_count": 3,
        "time_limit": 300,
        "enable_powerups": True
    },
    {
        "name": "medium",
        "difficulty": 2,
        "enemy_count": 5,
        "time_limit": 240,
        "enable_powerups": True
    },
    {
        "name": "hard",
        "difficulty": 3,
        "enemy_count": 8,
        "time_limit": 180,
        "enable_powerups": False
    }
]

# Train on each configuration
for config in configs:
    print(f"Training on {config['name']} configuration...")
    
    # Create environment with custom arguments
    env = StableBaselinesGodotEnv(
        env_path="builds/game.x86_64",
        port=11008,
        n_parallel=4,
        speedup=8,
        # Custom arguments
        difficulty=config["difficulty"],
        enemy_count=config["enemy_count"],
        time_limit=config["time_limit"],
        enable_powerups=config["enable_powerups"]
    )
    
    env = VecMonitor(env)
    
    # Train model
    model = PPO("MlpPolicy", env, verbose=1)
    model.learn(total_timesteps=500000)
    
    # Save model
    model.save(f"models/ppo_{config['name']}")
    
    env.close()
```

### Godot Game Script

```gdscript
extends Node3D

var sync_node

# Configuration variables
var difficulty: int = 1
var enemy_count: int = 3
var time_limit: int = 300
var enable_powerups: bool = true

func _ready():
    sync_node = get_node("/root/Sync")
    load_configuration()
    setup_environment()

func load_configuration():
    # Load all configuration from CLI arguments
    difficulty = int(sync_node.args.get("difficulty", "1"))
    enemy_count = int(sync_node.args.get("enemy_count", "3"))
    time_limit = int(sync_node.args.get("time_limit", "300"))
    
    var powerups_str = sync_node.args.get("enable_powerups", "true")
    enable_powerups = powerups_str.to_lower() == "true"
    
    # Print configuration for debugging
    print("Configuration loaded:")
    print("  Difficulty: ", difficulty)
    print("  Enemy Count: ", enemy_count)
    print("  Time Limit: ", time_limit)
    print("  Powerups Enabled: ", enable_powerups)

func setup_environment():
    # Configure enemy spawner
    $EnemySpawner.max_enemies = enemy_count
    $EnemySpawner.difficulty_multiplier = difficulty
    
    # Configure timer
    $GameTimer.wait_time = time_limit
    $GameTimer.start()
    
    # Configure powerup system
    $PowerupManager.enabled = enable_powerups
    
    # Adjust game parameters based on difficulty
    match difficulty:
        1:
            $EnemySpawner.spawn_interval = 5.0
            $Player.max_health = 100
        2:
            $EnemySpawner.spawn_interval = 3.0
            $Player.max_health = 75
        3:
            $EnemySpawner.spawn_interval = 2.0
            $Player.max_health = 50
```

Sources: [docs/CUSTOM_ENV.md:210-241]()

---

## Verification and Debugging

### Console Output Verification

When the Godot executable launches, it prints all received command-line arguments to the console. This is useful for verifying that arguments are being passed correctly.

**Example Console Output:**

```
getting command line arguments
--port=11008
--env_seed=42
--speedup=1
--starting_level=RainbowRoad
--difficulty=3
--enemy_count=5
--enable_powerups=true
```

### Debugging Missing Arguments

If an argument is not being received:

1. **Check spelling** - Argument names are case-sensitive
2. **Verify console output** - Confirm the argument appears in Godot's console
3. **Check `args` dictionary** - Print the entire dictionary to see what's available:

```gdscript
func _ready():
    var sync_node = get_node("/root/Sync")
    print("All arguments received:")
    for key in sync_node.args.keys():
        print("  ", key, " = ", sync_node.args[key])
```

4. **Verify Sync node path** - Ensure you're accessing the correct `Sync` node instance

Sources: [docs/CUSTOM_ENV.md:224-231]()

---

## Best Practices

### Naming Conventions

1. **Use snake_case** - Follow Python/GDScript conventions: `starting_level`, not `startingLevel`
2. **Be descriptive** - Use clear names: `enemy_spawn_rate` instead of `rate`
3. **Avoid conflicts** - Don't use names that conflict with standard parameters: `port`, `env_seed`, `speedup`

### Default Values

Always provide sensible defaults when accessing arguments:

```gdscript
# Good: Provides default value
var difficulty = int(sync_node.args.get("difficulty", "1"))

# Bad: No default - will crash if argument missing
var difficulty = int(sync_node.args["difficulty"])
```

### Type Safety

Convert string arguments to appropriate types immediately:

```gdscript
# Good: Convert and validate
var difficulty_str = sync_node.args.get("difficulty", "1")
var difficulty = clamp(int(difficulty_str), 1, 5)

# Bad: String comparison with numeric logic
if sync_node.args.get("difficulty") > 3:  # This will fail!
    pass
```

### Documentation

Document expected CLI arguments in your environment's README or docstring:

```python
"""
Custom Environment CLI Arguments:
    --difficulty (int): Difficulty level 1-5 (default: 1)
    --starting_level (str): Level name to start from (default: "Level1")
    --enemy_count (int): Number of enemies to spawn (default: 5)
    --time_limit (int): Episode time limit in seconds (default: 300)
    --enable_powerups (bool): Enable powerup spawning (default: true)
"""
```

### Validation

Validate arguments in Godot to catch configuration errors early:

```gdscript
func load_configuration():
    var difficulty = int(sync_node.args.get("difficulty", "1"))
    
    if difficulty < 1 or difficulty > 5:
        push_error("Invalid difficulty: %d. Must be between 1 and 5." % difficulty)
        difficulty = clamp(difficulty, 1, 5)
    
    var level_name = sync_node.args.get("starting_level", "Level1")
    
    if not has_level(level_name):
        push_error("Unknown level: %s. Using default." % level_name)
        level_name = "Level1"
    
    return {"difficulty": difficulty, "level": level_name}
```

---

## Limitations and Considerations

### Type Handling

- **All arguments are strings** - Must convert to appropriate types in GDScript
- **No automatic boolean parsing** - Must explicitly check for `"true"` / `"false"`
- **No complex data structures** - Cannot pass lists, dictionaries, or objects directly

**Workaround for Complex Data:**

For complex configuration, consider using JSON strings:

```python
import json

config = {
    "enemies": [
        {"type": "goblin", "count": 3},
        {"type": "orc", "count": 2}
    ],
    "powerups": ["health", "speed", "shield"]
}

env = StableBaselinesGodotEnv(
    env_path="game.x86_64",
    game_config=json.dumps(config)
)
```

```gdscript
var config_str = sync_node.args.get("game_config", "{}")
var config = JSON.parse_string(config_str)
if config:
    for enemy in config["enemies"]:
        spawn_enemies(enemy["type"], enemy["count"])
```

### Naming Restrictions

- **No spaces** - Use underscores: `enemy_count`, not `enemy count`
- **Valid identifiers** - Argument names must be valid for command-line parsing
- **Case sensitivity** - `Difficulty` and `difficulty` are different arguments

### Performance Considerations

- **Parse arguments once** - Store converted values in member variables during `_ready()`
- **Avoid repeated dictionary access** - Cache frequently-used values
- **Validate early** - Check arguments during initialization, not during runtime

---

## Integration with Other Systems

### Combining with Environment Variables

CLI arguments complement but don't replace environment variables. Use CLI arguments for per-environment configuration and environment variables for system-wide settings.

```python
import os

# System-wide setting
os.environ["GODOT_LOG_LEVEL"] = "debug"

# Per-environment setting
env = StableBaselinesGodotEnv(
    env_path="game.x86_64",
    starting_level="Level1"  # Environment-specific
)
```

### Hyperparameter Tuning Integration

CLI arguments are useful for hyperparameter tuning frameworks like Optuna:

```python
import optuna
from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv
from stable_baselines3 import PPO

def objective(trial):
    # Optuna suggests environment parameters
    difficulty = trial.suggest_int("difficulty", 1, 5)
    enemy_count = trial.suggest_int("enemy_count", 3, 10)
    
    # Pass as CLI arguments
    env = StableBaselinesGodotEnv(
        env_path="game.x86_64",
        difficulty=difficulty,
        enemy_count=enemy_count
    )
    
    model = PPO("MlpPolicy", env)
    model.learn(total_timesteps=100000)
    
    # Evaluate and return metric
    mean_reward = evaluate_model(model, env)
    env.close()
    
    return mean_reward

study = optuna.create_study(direction="maximize")
study.optimize(objective, n_trials=50)
```

Sources: [docs/CUSTOM_ENV.md:199-241]()

---

# Page: Training with RL Frameworks

# Training with RL Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADV_CLEAN_RL.md](docs/ADV_CLEAN_RL.md)
- [docs/ADV_RLLIB.md](docs/ADV_RLLIB.md)
- [docs/ADV_SAMPLE_FACTORY.md](docs/ADV_SAMPLE_FACTORY.md)
- [docs/ADV_STABLE_BASELINES_3.md](docs/ADV_STABLE_BASELINES_3.md)
- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)

</details>



This document provides comprehensive guides for training agents using each of the supported reinforcement learning frameworks in Godot RL Agents. Each framework offers unique capabilities and training workflows suited for different use cases.

## Overview

Godot RL Agents supports training through four major RL frameworks, each adapted via dedicated wrapper classes that bridge the `GodotEnv` core communication layer with framework-specific APIs:

1. **Stable Baselines3 (SB3)** - Reliable PyTorch implementations with a simple API, ideal for beginners and rapid prototyping
2. **Ray RLlib** - Highly scalable framework with multi-agent support and distributed training capabilities
3. **Sample Factory** - High-throughput PPO implementation optimized for maximum training efficiency
4. **CleanRL** - Clean, educational single-file implementations for learning and customization

All frameworks communicate with Godot through the core `GodotEnv` class which handles TCP socket connections, JSON message passing, and action/observation space conversion via `ActionSpaceProcessor`.

Sources: [godot_rl/main.py:58-94](), [godot_rl/core/godot_env.py:18-95](), [godot_rl/wrappers/stable_baselines_wrapper.py:13-17](), [godot_rl/wrappers/ray_wrapper.py:15-16](), [godot_rl/wrappers/sample_factory_wrapper.py:15-19]()
</thinking>

## Training Architecture Overview

```mermaid
graph TB
    subgraph "Framework Training Scripts"
        SB3Script["stable_baselines3_example.py"]
        RLlibScript["rllib_example.py"]
        SFScript["sample_factory_wrapper.py"]
        CleanRLScript["clean_rl_example.py"]
    end
    
    subgraph "Framework Wrappers"
        SB3Wrapper["StableBaselinesGodotEnv\n(VecEnv)"]
        RayWrapper["RayVectorGodotEnv\n(VectorEnv)"]
        SFWrapper["SampleFactoryEnvWrapper\n(Batched/NonBatched)"]
        CleanRLWrapper["CleanRLGodotEnv\n(Gymnasium)"]
    end
    
    subgraph "Core Communication"
        GodotEnv["GodotEnv\nTCP Socket Port 11008+\nActionSpaceProcessor"]
    end
    
    subgraph "Godot Process"
        SyncNode["Sync Node"]
        AIController["AIController Instances"]
    end
    
    SB3Script --> SB3Wrapper
    RLlibScript --> RayWrapper
    SFScript --> SFWrapper
    CleanRLScript --> CleanRLWrapper
    
    SB3Wrapper --> GodotEnv
    RayWrapper --> GodotEnv
    SFWrapper --> GodotEnv
    CleanRLWrapper --> GodotEnv
    
    GodotEnv <-->|"JSON Messages\nobs/actions/rewards"| SyncNode
    SyncNode --> AIController
```

Sources: [godot_rl/core/godot_env.py:18-95](), [godot_rl/wrappers/stable_baselines_wrapper.py:13-153](), [godot_rl/wrappers/ray_wrapper.py:15-63](), [godot_rl/wrappers/sample_factory_wrapper.py:15-98](), [examples/stable_baselines3_example.py:1-229]()

## Framework Selection Guide

### Selection Criteria

| Criterion | Stable Baselines3 | Ray RLlib | Sample Factory | CleanRL |
|-----------|------------------|-----------|----------------|---------|
| **Learning Curve** | Low | Medium | Medium | Low |
| **Multi-Agent** | No | Yes | Yes (multi-policy) | No |
| **Distributed Training** | No | Yes | No | No |
| **Throughput** | Medium | Medium | Very High | Medium |
| **Algorithms** | PPO, DQN, SAC, A2C | Many algorithms | PPO (optimized) | PPO, PQN |
| **Parallelization** | Multiple processes (`n_parallel`) | Workers + envs per worker | Workers + envs per worker | Multiple processes (`n_parallel`) |
| **Best For** | Prototyping, beginners | Large-scale, multi-agent | High-performance training | Learning, customization |

Sources: [docs/ADV_STABLE_BASELINES_3.md:1-23](), [docs/ADV_RLLIB.md:1-12](), [docs/ADV_SAMPLE_FACTORY.md:1-24](), [docs/ADV_CLEAN_RL.md:1-16]()

### Compatibility Notes

**Important**: Stable Baselines3 and Ray RLlib have conflicting dependencies with `gymnasium` and cannot coexist in the same Python environment. Create separate virtual environments for each:

```bash
# For SB3 and CleanRL
python -m venv venv_sb3
source venv_sb3/bin/activate
pip install godot-rl[sb3]

# For RLlib (separate environment)
python -m venv venv_rllib
source venv_rllib/bin/activate
pip install godot-rl
pip uninstall -y stable-baselines3 gymnasium
pip install ray[rllib]
```

Sources: [docs/ADV_STABLE_BASELINES_3.md:24-27](), [docs/ADV_RLLIB.md:10-21]()

## Stable Baselines3 Training

Stable Baselines3 provides the most straightforward training workflow with extensive documentation and a simple API. The `StableBaselinesGodotEnv` wrapper implements the `VecEnv` interface and manages multiple `GodotEnv` instances for parallelization.

### Installation

```bash
pip install godot-rl[sb3]
```

Sources: [docs/ADV_STABLE_BASELINES_3.md:24-27]()

### Training Workflow Architecture

```mermaid
sequenceDiagram
    participant Script as "stable_baselines3_example.py"
    participant SB3 as "PPO Model"
    participant Wrapper as "StableBaselinesGodotEnv"
    participant Env as "GodotEnv (n_parallel instances)"
    participant Godot as "Godot Processes"
    
    Script->>Wrapper: Initialize (env_path, n_parallel=4)
    Wrapper->>Env: Create 4 GodotEnv instances
    Env->>Godot: Launch 4 processes on ports 11008-11011
    
    Script->>SB3: PPO("MultiInputPolicy", env)
    Script->>SB3: model.learn(total_timesteps)
    
    loop Training Loop
        SB3->>Wrapper: step(actions)
        Wrapper->>Env: step_send() to all instances
        Env->>Godot: Send actions via JSON
        Godot->>Env: Return obs, rewards, dones
        Wrapper->>Wrapper: lod_to_dol() conversion
        Wrapper->>SB3: Return batched data
        SB3->>SB3: Update policy
    end
    
    Script->>SB3: model.save("model.zip")
```

Sources: [godot_rl/wrappers/stable_baselines_wrapper.py:57-90](), [examples/stable_baselines3_example.py:160-229]()

### Basic Training Commands

**In-Editor Training** (single environment, Godot Editor open):
```bash
python stable_baselines3_example.py
```

**Exported Environment Training** (headless, single process):
```bash
python stable_baselines3_example.py --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64
```

**Parallel Training** (4 environment processes):
```bash
python stable_baselines3_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --n_parallel=4
```

**Accelerated Training** (8x speedup):
```bash
python stable_baselines3_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --speedup=8 \
    --n_parallel=4
```

**Visualized Training** (show one environment window):
```bash
python stable_baselines3_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --viz
```

Sources: [docs/ADV_STABLE_BASELINES_3.md:38-67](), [examples/stable_baselines3_example.py:20-109]()

### Training Configuration Options

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--env_path` | str | None | Path to exported Godot binary. Omit for in-editor training |
| `--n_parallel` | int | 1 | Number of parallel environment processes (requires `--env_path`) |
| `--timesteps` | int | 1,000,000 | Total environment steps to train |
| `--speedup` | int | 1 | Physics speedup factor (e.g., 8 = 8x faster) |
| `--viz` | flag | False | Display one environment window during training |
| `--seed` | int | 0 | Random seed for reproducibility |
| `--experiment_dir` | str | "logs/sb3" | Directory for TensorBoard logs |
| `--experiment_name` | str | "experiment" | Experiment name for TensorBoard |
| `--linear_lr_schedule` | flag | False | Use linear learning rate decay to 0 |

Sources: [examples/stable_baselines3_example.py:20-109]()

### Checkpoint Management

**Save Periodic Checkpoints** (every 50,000 steps):
```bash
python stable_baselines3_example.py \
    --experiment_name=experiment1 \
    --timesteps=2_000_000 \
    --save_checkpoint_frequency=50_000
```

Checkpoints are saved to `logs/sb3/{experiment_name}_checkpoints/`. Each checkpoint file is named `{experiment_name}_{step}_steps.zip`.

**Resume from Checkpoint**:
```bash
python stable_baselines3_example.py \
    --resume_model_path=logs/sb3/experiment1_checkpoints/experiment1_100000_steps.zip \
    --timesteps=100_000
```

**Save Final Model**:
```bash
python stable_baselines3_example.py \
    --timesteps=1_000_000 \
    --save_model_path=trained_model.zip
```

Sources: [docs/ADV_STABLE_BASELINES_3.md:82-101](), [examples/stable_baselines3_example.py:56-65, 142-152, 211-219]()

### Model Export and Inference

**Export to ONNX** (for Godot inference):
```bash
python stable_baselines3_example.py \
    --timesteps=100_000 \
    --onnx_export_path=model.onnx \
    --save_model_path=model.zip
```

**Run Inference on Trained Model**:
```bash
python stable_baselines3_example.py \
    --resume_model_path=model.zip \
    --inference \
    --timesteps=10_000 \
    --viz
```

The `--inference` flag runs the model in evaluation mode without training updates. Trained models (`.zip` files) can be loaded with `PPO.load()`, and ONNX exports can be deployed to Godot's Sync node for local inference.

Sources: [docs/ADV_STABLE_BASELINES_3.md:74-107](), [examples/stable_baselines3_example.py:66-86, 112-119, 205-209]()

### Training Monitoring

**TensorBoard Logging**: Training metrics are automatically logged to the directory specified by `--experiment_dir`:
```bash
tensorboard --logdir=logs/sb3
```

**Success Rate Tracking**: To track episode success rates, implement `get_info()` in your `AIController`:

```gdscript
var is_success := false

func get_info() -> Dictionary:
    if done:
        return {"is_success": is_success}
    return {}
```

Set `is_success = true` when the agent successfully completes the task. SB3 will automatically track and report success rates in TensorBoard.

Sources: [docs/ADV_STABLE_BASELINES_3.md:116-165]()

## Ray RLlib Training

Ray RLlib offers distributed training capabilities and native multi-agent support through the `RayVectorGodotEnv` wrapper, which implements RLlib's `VectorEnv` interface. Configuration is managed through YAML files.

### Installation

```bash
# Create separate environment (conflicts with SB3)
python -m venv venv_rllib
source venv_rllib/bin/activate
pip install godot-rl
pip uninstall -y stable-baselines3 gymnasium
pip install ray[rllib]
```

Sources: [docs/ADV_RLLIB.md:10-21]()

### Configuration File Structure

RLlib training is configured via YAML files. Example `ppo_test.yaml`:

```yaml
algorithm: "PPO"

config:
  env: "godot"
  env_config:
    env_path: null  # Set via command line
    show_window: false
    action_repeat: 1
    speedup: 1
  
  num_workers: 4
  num_envs_per_worker: 1
  train_batch_size: 4000
  sgd_minibatch_size: 128
  num_sgd_iter: 10
  lr: 0.0003
  gamma: 0.99
  lambda: 0.95
  
  framework: "torch"
  num_gpus: 0

stop:
  training_iteration: 1000
```

The `register_env()` function in [godot_rl/wrappers/ray_wrapper.py:66-74]() registers the `RayVectorGodotEnv` with RLlib, assigning unique ports to each worker: `port = worker_index + DEFAULT_PORT + 10`.

Sources: [godot_rl/wrappers/ray_wrapper.py:66-92]()

### Basic Training Commands

**Train with Custom Configuration**:
```bash
gdrl --trainer=rllib \
    --config_file=ppo_test.yaml \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --speedup=8 \
    --experiment_name=BallChase_Experiment
```

**Train with Visualization** (shows first worker):
```bash
gdrl --trainer=rllib \
    --config_file=ppo_test.yaml \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --viz
```

**In-Editor Training** (limited to 1 worker):
```bash
gdrl --trainer=rllib \
    --config_file=ppo_test.yaml
# Press PLAY in Godot Editor
```

Sources: [docs/ADV_RLLIB.md:24-42](), [godot_rl/wrappers/ray_wrapper.py:80-142]()

### Distributed Training Configuration

RLlib's distributed architecture spawns multiple workers, each running a `GodotEnv` instance on a unique port:

```mermaid
graph TB
    subgraph "Ray Head Node"
        Tune["tune.run()"]
    end
    
    subgraph "Worker 0"
        W0Env["RayVectorGodotEnv\nPort 11018"]
        W0Godot["Godot Process"]
        W0Env --> W0Godot
    end
    
    subgraph "Worker 1"
        W1Env["RayVectorGodotEnv\nPort 11019"]
        W1Godot["Godot Process"]
        W1Env --> W1Godot
    end
    
    subgraph "Worker 2"
        W2Env["RayVectorGodotEnv\nPort 11020"]
        W2Godot["Godot Process"]
        W2Env --> W2Godot
    end
    
    subgraph "Worker 3"
        W3Env["RayVectorGodotEnv\nPort 11021"]
        W3Godot["Godot Process"]
        W3Env --> W3Godot
    end
    
    Tune --> W0Env
    Tune --> W1Env
    Tune --> W2Env
    Tune --> W3Env
```

Key configuration parameters:
- `num_workers`: Number of parallel workers (default: 4)
- `num_envs_per_worker`: Environments per worker (default: 1)
- `num_gpus`: GPUs for training (default: 0)
- `train_batch_size`: Total samples per training iteration

Sources: [godot_rl/wrappers/ray_wrapper.py:66-74, 94-99]()

### Multi-Agent Training

For multi-agent scenarios, RLlib supports the `env_is_multiagent` flag and policy mapping. See [Multi-Agent and Multi-Policy Training](#6.2) for detailed configuration.

Sources: [docs/ADV_RLLIB.md:1-12]()

### Checkpoint Management

**Resume from Checkpoint**:
```bash
gdrl --trainer=rllib \
    --config_file=ppo_test.yaml \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --restore=logs/rllib/PPO_godot_2024-01-01_12-00-00/checkpoint_000100
```

Checkpoints are saved to `logs/rllib/{algorithm}_{env}_{timestamp}/` every `checkpoint_freq` iterations (default: 10).

Sources: [godot_rl/wrappers/ray_wrapper.py:101-137]()

### Training Monitoring

RLlib automatically logs metrics to TensorBoard:
```bash
tensorboard --logdir=logs/rllib
```

Key metrics:
- `episode_reward_mean`: Average episode reward
- `episode_len_mean`: Average episode length
- `policy_loss`: Policy network loss
- `vf_loss`: Value function loss

Sources: [godot_rl/wrappers/ray_wrapper.py:120-137]()

## Sample Factory Training

Sample Factory is optimized for maximum throughput with efficient asynchronous PPO implementation. It offers two wrapper modes: `SampleFactoryEnvWrapperBatched` (for batched sampling) and `SampleFactoryEnvWrapperNonBatched`, both inheriting from `GodotEnv` and implementing the Gymnasium `Env` interface.

### Installation

```bash
pip install godot-rl[sf]
```

**Note**: Sample Factory is not designed for in-editor training. Always use exported executables.

Sources: [docs/ADV_SAMPLE_FACTORY.md:25-31](), [godot_rl/main.py:91-92]()

### Training Architecture

```mermaid
graph TB
    subgraph "Sample Factory Training Process"
        Main["sample_factory_training()"]
        Register["register_gdrl_env()"]
        Parse["parse_gdrl_args()"]
        Run["run_rl(cfg)"]
    end
    
    subgraph "Environment Factory"
        MakeEnv["make_godot_env_func()"]
        Batched["SampleFactoryEnvWrapperBatched"]
        NonBatched["SampleFactoryEnvWrapperNonBatched"]
    end
    
    subgraph "Worker Pool"
        W0["Worker 0\nPort 11009"]
        W1["Worker 1\nPort 11010"]
        W2["Worker 2\nPort 11011"]
        Wn["Worker N\nPort 11008+N+1"]
    end
    
    Main --> Register
    Register --> MakeEnv
    Main --> Parse
    Main --> Run
    
    MakeEnv --> Batched
    MakeEnv --> NonBatched
    
    Run --> W0
    Run --> W1
    Run --> W2
    Run --> Wn
```

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:75-103, 179-184]()

### Basic Training Commands

**Standard Training** (batched mode, 10 workers):
```bash
gdrl --trainer=sf \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --num_workers=10 \
    --experiment_name=BallChase \
    --speedup=8 \
    --batched_sampling=True
```

**High-Throughput Training** (80+ workers):
```bash
gdrl --trainer=sf \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --num_workers=80 \
    --worker_num_splits=2 \
    --num_envs_per_worker=2 \
    --speedup=8 \
    --batched_sampling=True
```

**Visualized Training** (shows first worker):
```bash
gdrl --trainer=sf \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --num_workers=10 \
    --viz \
    --speedup=8 \
    --batched_sampling=True
```

Sources: [docs/ADV_SAMPLE_FACTORY.md:45-49]()

### Configuration Parameters

Sample Factory uses command-line arguments for configuration. Key parameters defined in `gdrl_override_defaults()`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--num_workers` | 1 | Number of parallel worker processes |
| `--num_envs_per_worker` | 2 | Environments per worker |
| `--worker_num_splits` | 2 | Number of policy workers per environment worker |
| `--env_agents` | 16 | Agents per environment (batched mode) |
| `--train_for_env_steps` | 1,000,000 | Total environment steps |
| `--batched_sampling` | False | Use batched environment wrapper |
| `--batch_size` | 2048 | Rollout batch size |
| `--num_epochs` | 2 | PPO epochs per batch |
| `--learning_rate` | 0.00025 | Learning rate |
| `--use_rnn` | False | Use recurrent policy |
| `--recurrence` | 32 | LSTM sequence length if `use_rnn=True` |

The `make_godot_env_func()` assigns unique ports: `port = cfg.base_port + 1 + env_config.env_id`.

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:75-98, 106-149]()

### Population-Based Training (PBT)

Sample Factory supports PBT for hyperparameter optimization:

```bash
gdrl --trainer=sf \
    --env_path=examples/godot_rl_Racer/bin/Racer.x86_64 \
    --num_workers=40 \
    --num_policies=4 \
    --with_pbt=True \
    --pbt_period_env_steps=1_000_000 \
    --pbt_start_mutation=1_000_000 \
    --batch_size=2048 \
    --speedup=8
```

PBT trains multiple policies simultaneously, periodically replacing underperforming policies with mutated versions of better-performing ones.

Sources: [docs/ADV_SAMPLE_FACTORY.md:92-117]()

### Model Evaluation

**Evaluation Mode**:
```bash
gdrl --trainer=sf \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --experiment_name=BallChase \
    --eval \
    --viz \
    --speedup=1
```

Evaluation mode sets `lr=0`, `explore=False`, and runs without training updates.

Sources: [godot_rl/wrappers/ray_wrapper.py:106-117]()

### Training Monitoring

Sample Factory logs to TensorBoard and WandB:
```bash
tensorboard --logdir=logs/sf
```

Key metrics:
- `true_objective`: Episode reward (primary metric)
- `fps`: Interactions per second (throughput)
- `sample_throughput`: Samples per second
- `policy_loss`: PPO policy loss
- `value_loss`: Value function loss

Sources: [docs/ADV_SAMPLE_FACTORY.md:5-24]()

## CleanRL Training

CleanRL provides single-file implementations of RL algorithms with minimal abstractions, making it ideal for learning and customization. The `CleanRLGodotEnv` wrapper handles parallel environment management similar to `StableBaselinesGodotEnv`.

### Installation

```bash
pip install godot-rl[cleanrl]
```

Sources: [docs/ADV_CLEAN_RL.md:18-21]()

### Training Script Structure

CleanRL example scripts (`clean_rl_example.py`, `clean_rl_pqn_example.py`) contain all algorithm logic in a single file:

```mermaid
graph TB
    subgraph "clean_rl_example.py Single File"
        Args["Args Dataclass\nConfiguration"]
        EnvSetup["CleanRLGodotEnv\nEnvironment Setup"]
        Network["Actor-Critic Network\nDefinition"]
        Storage["Rollout Storage\nobs, actions, rewards, values"]
        TrainLoop["Training Loop\nCollect → Compute Returns → Update"]
        Export["ONNX Export\nOptional"]
    end
    
    Args --> EnvSetup
    EnvSetup --> Network
    Network --> Storage
    Storage --> TrainLoop
    TrainLoop --> Export
```

Sources: [examples/clean_rl_pqn_example.py:24-312]()

### Basic Training Commands

**In-Editor Training**:
```bash
python clean_rl_example.py
```

**Exported Environment Training**:
```bash
python clean_rl_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64
```

**Parallel Training** (4 processes):
```bash
python clean_rl_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --n_parallel=4
```

**Accelerated Training**:
```bash
python clean_rl_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --speedup=8 \
    --n_parallel=4
```

**Visualized Training**:
```bash
python clean_rl_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --viz
```

Sources: [docs/ADV_CLEAN_RL.md:28-51]()

### Configuration Options

CleanRL uses `tyro` for CLI argument parsing. Key arguments from the `Args` dataclass:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--env_path` | str | None | Path to exported Godot binary |
| `--n_parallel` | int | 1 | Number of parallel environment processes |
| `--speedup` | int | 8 | Physics speedup factor |
| `--viz` | bool | False | Display environment window |
| `--seed` | int | 1 | Random seed |
| `--total-timesteps` | int | 1,000,000 | Total training steps |
| `--learning-rate` | float | 2.5e-4 | Learning rate |
| `--num-steps` | int | 128 | Steps per environment per update |
| `--num-minibatches` | int | 4 | Number of minibatches |
| `--update-epochs` | int | 4 | PPO update epochs |
| `--anneal-lr` | bool | True | Linear learning rate decay |
| `--gamma` | float | 0.99 | Discount factor |

The `num_envs` is automatically set based on the number of agents per environment and `n_parallel`.

Sources: [examples/clean_rl_pqn_example.py:24-83]()

### Algorithm Variants

**PPO with Continuous Actions** (`clean_rl_example.py`):
- Actor-Critic architecture
- Continuous action spaces (Box)
- Advantage estimation with GAE

**PQN for Discrete Actions** (`clean_rl_pqn_example.py`):
- Q-learning with Q(λ) targets
- Discrete action spaces only
- Epsilon-greedy exploration

Sources: [docs/ADV_CLEAN_RL.md:24-27]()

### ONNX Export

**Train and Export** (100,000 steps):
```bash
python clean_rl_example.py \
    --total-timesteps=100_000 \
    --onnx_export_path=model.onnx
```

The export process wraps the policy network in an `OnnxPolicy` class and exports using `torch.onnx.export()` with dynamic batch size axes.

Sources: [docs/ADV_CLEAN_RL.md:58-61](), [examples/clean_rl_pqn_example.py:281-312]()

### Training Monitoring

**TensorBoard Logging**: Metrics are logged to `runs/{experiment_name}`:
```bash
tensorboard --logdir=runs
```

**Console Logging**: Training prints SPS (steps per second) and episode returns:
```
SPS: 5234, Epsilon (rand action prob): 0.342
Returns: 156.3
```

Episode returns are tracked using an `accum_rewards` buffer and `episode_returns` deque, as Godot environments do not return episode statistics in `info` dicts by default.

Sources: [examples/clean_rl_pqn_example.py:153-277]()

## Comparison of Framework Integrations

Each framework has its strengths and is suitable for different use cases:

| Framework | Strengths | Best For | Integration Complexity |
|-----------|-----------|----------|------------------------|
| **Stable Baselines3** | - Simple API<br>- Well-documented<br>- Easy to use | - Beginners<br>- Quick prototyping<br>- Educational projects | Low |
| **Ray RLlib** | - Highly scalable<br>- Multi-agent support<br>- Many algorithms | - Large-scale training<br>- Multi-agent scenarios<br>- Distributed computing | Medium |
| **Sample Factory** | - Very high throughput<br>- Efficient PPO implementation<br>- Population-based training | - Performance-critical applications<br>- Large-scale training | Medium |
| **CleanRL** | - Simple, clean implementations<br>- Educational value<br>- Single-file implementations | - Learning RL algorithms<br>- Research<br>- Customization | Low |

Sources: [docs/ADV_STABLE_BASELINES_3.md:1-23](), [docs/ADV_RLLIB.md:1-12](), [docs/ADV_SAMPLE_FACTORY.md:1-24](), [docs/ADV_CLEAN_RL.md:1-14]()

## Framework Selection Guide

### Framework Decision Flowchart

```mermaid
flowchart TD
    Start["Start: Choose a Framework"]
    NeedMultiAgent{"Need Multi-Agent\nTraining?"}
    ScalabilityNeeded{"Need High\nScalability?"}
    HighPerformance{"Need High\nThroughput?"}
    Learning{"Learning RL\nAlgorithms?"}
    
    Start --> NeedMultiAgent
    
    NeedMultiAgent -->|"Yes"| Ray["Ray RLlib"]
    NeedMultiAgent -->|"No"| ScalabilityNeeded
    
    ScalabilityNeeded -->|"Yes"| HighPerformance
    ScalabilityNeeded -->|"No"| Learning
    
    HighPerformance -->|"Yes"| SF["Sample Factory"]
    HighPerformance -->|"No"| SB3["Stable Baselines3"]
    
    Learning -->|"Yes"| CleanRL["CleanRL"]
    Learning -->|"No"| SB3
```

Sources: [docs/ADV_STABLE_BASELINES_3.md](), [docs/ADV_RLLIB.md](), [docs/ADV_SAMPLE_FACTORY.md](), [docs/ADV_CLEAN_RL.md]()

### Framework Selection Considerations

1. **Multi-Agent Training**:
   - If you need to train multiple agents that can interact with each other, Ray RLlib is the best choice
   - Sample Factory also supports multi-policy training

2. **Scalability**:
   - For distributed training across multiple machines, Ray RLlib excels
   - Sample Factory offers high throughput on a single machine

3. **Performance**:
   - For maximum training throughput, Sample Factory is optimized for efficiency
   - Stable Baselines3 and CleanRL are more focused on simplicity than raw performance

4. **Ease of Use**:
   - Stable Baselines3 offers the simplest API and is well-documented
   - CleanRL provides clean, educational implementations

5. **Algorithm Selection**:
   - Ray RLlib supports the widest range of algorithms
   - Sample Factory focuses on efficient PPO implementation
   - Stable Baselines3 covers the most common algorithms
   - CleanRL provides clean implementations of popular algorithms

Sources: [godot_rl/main.py:58-94]()

---

# Page: Stable Baselines3 Integration

# Stable Baselines3 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/ADV_CLEAN_RL.md](docs/ADV_CLEAN_RL.md)
- [docs/ADV_RLLIB.md](docs/ADV_RLLIB.md)
- [docs/ADV_SAMPLE_FACTORY.md](docs/ADV_SAMPLE_FACTORY.md)
- [docs/ADV_STABLE_BASELINES_3.md](docs/ADV_STABLE_BASELINES_3.md)
- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)

</details>



This document describes how to use Stable Baselines3 (SB3) with Godot RL Agents. SB3 is a reliable set of reinforcement learning algorithms implemented in PyTorch, offering a clean and simple interface for training agents. This integration allows you to leverage SB3's implementations of algorithms like PPO while using the Godot game engine for your environments.

For information about other supported frameworks, see [Framework Integrations](#3).

## 1. Overview

The Godot RL Agents library provides a dedicated wrapper for Stable Baselines3 that handles the conversion between Godot environments and the format expected by SB3. The wrapper manages multiple parallel environments and ensures compatibility with SB3's vectorized environment interface.

```mermaid
flowchart TD
    subgraph "Godot Side"
        GodotEnv["GodotEnv\n(Core Environment)"]
        AIController["AIController3D\n(Godot Node)"]
    end
    
    subgraph "SB3 Integration"
        SB3Wrapper["StableBaselinesGodotEnv\n(SB3 Wrapper)"]
        PPO["PPO Model\n(Algorithm)"]
        VecMonitor["VecMonitor\n(Monitoring)"]
    end
    
    subgraph "Deployment"
        ONNXExport["ONNX Export"]
        GodotDeployment["Godot Game\nWith Trained Agent"]
    end
    
    GodotEnv <--> AIController
    SB3Wrapper --> GodotEnv
    VecMonitor --> SB3Wrapper
    PPO --> VecMonitor
    PPO --> ONNXExport
    ONNXExport --> GodotDeployment
```

**Sources:**
- [godot_rl/wrappers/stable_baselines_wrapper.py:13-152]()
- [examples/stable_baselines3_example.py:1-228]()

## 2. Key Components

### 2.1 StableBaselinesGodotEnv

The `StableBaselinesGodotEnv` class serves as the bridge between Godot environments and Stable Baselines3. It implements SB3's `VecEnv` interface, allowing SB3 algorithms to interact with Godot environments.

```mermaid
classDiagram
    class VecEnv {
        +step(actions)
        +reset()
        +close()
        +observation_space
        +action_space
        +num_envs
    }
    
    class StableBaselinesGodotEnv {
        -envs: List[GodotEnv]
        -n_parallel: int
        -results
        +__init__(env_path, n_parallel, seed, **kwargs)
        +step(action)
        +reset()
        +close()
        +observation_space
        +action_space
        +num_envs
        -_check_valid_action_space()
    }
    
    class GodotEnv {
        +step(action)
        +reset()
        +close()
        +observation_space
        +action_space
        +num_envs
    }
    
    VecEnv <|-- StableBaselinesGodotEnv
    StableBaselinesGodotEnv o-- GodotEnv
```

**Sources:**
- [godot_rl/wrappers/stable_baselines_wrapper.py:13-152]()
- [godot_rl/core/godot_env.py:18-510]()

### 2.2 Integration Flow

This diagram shows how data flows between the different components during training:

```mermaid
sequenceDiagram
    participant SB3 as "SB3 Algorithm (PPO)"
    participant Wrapper as "StableBaselinesGodotEnv"
    participant GodotEnv as "GodotEnv"
    participant Game as "Godot Game"
    
    SB3->>Wrapper: Initialize environment
    Wrapper->>GodotEnv: Create instances
    GodotEnv->>Game: Connect via TCP
    
    SB3->>Wrapper: reset()
    Wrapper->>GodotEnv: reset()
    GodotEnv->>Game: Send reset message
    Game->>GodotEnv: Return initial observation
    GodotEnv->>Wrapper: Return processed observations
    Wrapper->>SB3: Return formatted observations
    
    loop Training
        SB3->>Wrapper: step(actions)
        Wrapper->>GodotEnv: step_send(actions)
        GodotEnv->>Game: Send actions
        Game->>GodotEnv: Return observations, rewards, done flags
        GodotEnv->>Wrapper: Return step results
        Wrapper->>SB3: Return formatted results
        SB3->>SB3: Update policy
    end
    
    SB3->>Wrapper: close()
    Wrapper->>GodotEnv: close()
    GodotEnv->>Game: Send close message
```

**Sources:**
- [godot_rl/wrappers/stable_baselines_wrapper.py:57-90]()
- [godot_rl/core/godot_env.py:174-223]()

## 3. Using the SB3 Integration

### 3.1 Installation

To use Stable Baselines3 with Godot RL Agents, install the package with the SB3 extras:

```bash
pip install godot-rl[sb3]
```

**Sources:**
- [docs/ADV_STABLE_BASELINES_3.md:24-27]()

### 3.2 Basic Usage

The simplest way to use SB3 with Godot RL Agents is through the provided example script:

```bash
# Train in the Godot editor (press Play in editor after running this)
python stable_baselines3_example.py

# Train using an exported environment
python stable_baselines3_example.py --env_path=path_to_executable
```

**Sources:**
- [docs/ADV_STABLE_BASELINES_3.md:42-52]()
- [examples/stable_baselines3_example.py:1-228]()

### 3.3 Configuration Options

The SB3 example script provides several configuration options:

| Argument | Description |
|----------|-------------|
| `--env_path` | Path to the Godot exported environment |
| `--experiment_dir` | Directory for storing logs |
| `--experiment_name` | Name of the experiment |
| `--seed` | Random seed for reproducibility |
| `--resume_model_path` | Path to a saved model to resume training |
| `--save_model_path` | Path to save the trained model |
| `--save_checkpoint_frequency` | Save checkpoints every N steps |
| `--onnx_export_path` | Path to export the model as ONNX |
| `--timesteps` | Number of training timesteps |
| `--inference` | Run inference instead of training |
| `--linear_lr_schedule` | Use a linear learning rate schedule |
| `--viz` | Show the environment window during training |
| `--speedup` | Speedup factor for the environment |
| `--n_parallel` | Number of parallel environments |

**Sources:**
- [examples/stable_baselines3_example.py:20-108]()
- [docs/ADV_STABLE_BASELINES_3.md:58-114]()

## 4. Training with SB3

### 4.1 Creating the Environment

To create an environment for SB3, use the `StableBaselinesGodotEnv` wrapper:

```python
from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv
from stable_baselines3.common.vec_env.vec_monitor import VecMonitor

# Create the environment
env = StableBaselinesGodotEnv(
    env_path="path/to/godot/executable",  # Set to None for in-editor training
    show_window=True,                     # Show the game window during training
    seed=0,                               # Random seed
    n_parallel=4,                         # Number of parallel environments
    speedup=8                             # Physics speedup
)

# Add monitoring wrapper for logging
env = VecMonitor(env)
```

**Sources:**
- [examples/stable_baselines3_example.py:160-163]()
- [godot_rl/wrappers/stable_baselines_wrapper.py:13-42]()

### 4.2 Creating and Training a Model

Create a PPO model and train it:

```python
from stable_baselines3 import PPO

# Create the model
model = PPO(
    "MultiInputPolicy",
    env,
    ent_coef=0.0001,
    verbose=2,
    n_steps=32,
    tensorboard_log="logs/sb3",
)

# Train the model
model.learn(total_timesteps=1_000_000, tb_log_name="experiment")
```

**Sources:**
- [examples/stable_baselines3_example.py:188-221]()

### 4.3 Saving and Loading Models

```python
# Save the model
model.save("model.zip")

# Load the model
from stable_baselines3 import PPO
model = PPO.load("model.zip", env=env)
```

**Sources:**
- [examples/stable_baselines3_example.py:122-125]()
- [examples/stable_baselines3_example.py:201-203]()

## 5. Multiple Parallel Environments

One key feature of the SB3 integration is the ability to run multiple environments in parallel, which can significantly speed up training:

```mermaid
flowchart TD
    subgraph "SB3 System"
        PPO["PPO Algorithm"]
        SB3Wrapper["StableBaselinesGodotEnv"]
    end
    
    subgraph "Environment Instances"
        Env1["GodotEnv\n(Port 11008)"]
        Env2["GodotEnv\n(Port 11009)"]
        Env3["GodotEnv\n(Port 11010)"]
        Env4["GodotEnv\n(Port 11011)"]
    end
    
    subgraph "Godot Processes"
        Godot1["Godot Process 1"]
        Godot2["Godot Process 2"]
        Godot3["Godot Process 3"]
        Godot4["Godot Process 4"]
    end
    
    PPO <--> SB3Wrapper
    SB3Wrapper --> Env1
    SB3Wrapper --> Env2
    SB3Wrapper --> Env3
    SB3Wrapper --> Env4
    
    Env1 <--> Godot1
    Env2 <--> Godot2
    Env3 <--> Godot3
    Env4 <--> Godot4
```

To use multiple parallel environments, specify the `n_parallel` parameter:

```bash
python stable_baselines3_example.py --env_path=path_to_executable --n_parallel=4
```

**Sources:**
- [godot_rl/wrappers/stable_baselines_wrapper.py:13-42]()
- [examples/stable_baselines3_example.py:104-108]()
- [docs/ADV_STABLE_BASELINES_3.md:58-62]()

## 6. ONNX Export

After training, you can export your model to ONNX format for deployment in Godot games:

```bash
python stable_baselines3_example.py --resume_model_path=model.zip --onnx_export_path=model.onnx
```

The export process is handled by the `export_model_as_onnx` function in the `godot_rl.wrappers.onnx.stable_baselines_export` module.

**Sources:**
- [examples/stable_baselines3_example.py:112-118]()
- [examples/stable_baselines3_example.py:136-139]()
- [docs/ADV_STABLE_BASELINES_3.md:74-78]()

## 7. Tracking Training Progress

### 7.1 Tensorboard Integration

SB3 automatically logs training metrics to Tensorboard. You can view these metrics by running:

```bash
tensorboard --logdir logs/sb3
```

### 7.2 Success Rate Tracking

To track success rates in your environment, you can add custom metrics:

```gdscript
# Add to your AIController
var is_success := false

func get_info() -> Dictionary:
    if done: 
        return {"is_success": is_success}
    return {}

# Set is_success in your game logic
func game_over(reward: float = 0.0):
    ai_controller.is_success = reward > 0
    ai_controller.reward += reward
    game_scene_manager.reset()
```

**Sources:**
- [docs/ADV_STABLE_BASELINES_3.md:117-168]()

## 8. Summary

The Stable Baselines3 integration in Godot RL Agents provides a straightforward way to train reinforcement learning agents for Godot environments. By using the `StableBaselinesGodotEnv` wrapper, you can leverage all of SB3's features while working with Godot games.

Key advantages of using SB3 with Godot RL Agents include:

- Simple API for training agents
- Support for parallel environments to speed up training
- Built-in logging and monitoring
- Easy model saving, loading, and export to ONNX
- Well-documented algorithms with proven performance

By following the examples in this document, you can quickly get started training agents for your Godot environments using Stable Baselines3.

**Sources:**
- [godot_rl/wrappers/stable_baselines_wrapper.py:13-152]()
- [examples/stable_baselines3_example.py:1-228]()
- [docs/ADV_STABLE_BASELINES_3.md:1-172]()

---

# Page: Ray RLlib Integration

# Ray RLlib Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADV_CLEAN_RL.md](docs/ADV_CLEAN_RL.md)
- [docs/ADV_RLLIB.md](docs/ADV_RLLIB.md)
- [docs/ADV_SAMPLE_FACTORY.md](docs/ADV_SAMPLE_FACTORY.md)
- [docs/ADV_STABLE_BASELINES_3.md](docs/ADV_STABLE_BASELINES_3.md)
- [examples/rllib_config.yaml](examples/rllib_config.yaml)
- [examples/rllib_example.py](examples/rllib_example.py)
- [godot_rl/wrappers/petting_zoo_wrapper.py](godot_rl/wrappers/petting_zoo_wrapper.py)

</details>



This page provides comprehensive documentation for integrating [Ray RLlib](https://docs.ray.io/en/latest/rllib/index.html) with Godot RL Agents. For other framework integrations, see the [Framework Integrations](#3) parent page, or specific integrations for [Stable Baselines3](#3.1), [Sample Factory](#3.3), or [CleanRL](#3.4).

## 1. Overview

Ray RLlib integration allows you to leverage Ray's distributed reinforcement learning capabilities with Godot environments. This integration supports both single-agent and multi-agent reinforcement learning scenarios, making it particularly useful for complex game environments with multiple characters or entities.

```mermaid
flowchart LR
    subgraph "Godot Engine"
        GodotGame["Godot Game"]
        AIController["AIController3D Node"]
    end
    
    subgraph "Python Environment"
        GodotEnv["GodotEnv Class"]
        
        subgraph "Ray RLlib Wrapper"
            RayVectorEnv["RayVectorGodotEnv"]
            PettingZooEnv["GDRLPettingZooEnv"]
        end
        
        subgraph "Ray System"
            RayAPI["Ray Tune API"]
            RayWorkers["Ray Workers/Actors"]
            RayTrainer["RLlib Algorithm (PPO)"]
        end
    end
    
    GodotGame <--> AIController
    AIController <--> |"TCP/IP"| GodotEnv
    GodotEnv --> RayVectorEnv
    GodotEnv --> PettingZooEnv
    RayVectorEnv --> |"Single-Agent"| RayAPI
    PettingZooEnv --> |"Multi-Agent"| RayAPI
    RayAPI <--> RayWorkers
    RayWorkers <--> RayTrainer
```

Sources: [godot_rl/wrappers/ray_wrapper.py:15-53](), [godot_rl/wrappers/petting_zoo_wrapper.py:26-156](), [examples/rllib_example.py:1-117]()

## 2. Environment Wrapper Architecture

Godot RL Agents provides two primary wrappers for Ray RLlib:

### 2.1 Single-Agent Wrapper

For single-agent environments, the `RayVectorGodotEnv` class wraps the core `GodotEnv` to make it compatible with RLlib's `VectorEnv` interface:

```mermaid
classDiagram
    class GodotEnv {
        +reset()
        +step()
        +close()
        +action_space
        +observation_space
    }
    
    class VectorEnv {
        +vector_reset()
        +vector_step()
        +reset_at()
        +get_unwrapped()
    }
    
    class RayVectorGodotEnv {
        -_env: GodotEnv
        +vector_reset()
        +vector_step()
        +reset_at()
        +get_unwrapped()
    }
    
    VectorEnv <|-- RayVectorGodotEnv
    RayVectorGodotEnv o-- GodotEnv
```

Sources: [godot_rl/wrappers/ray_wrapper.py:15-53]()

### 2.2 Multi-Agent Wrapper

For multi-agent environments, the system uses the `GDRLPettingZooEnv` wrapper that implements PettingZoo's `ParallelEnv` interface:

```mermaid
classDiagram
    class GodotEnv {
        +reset()
        +step()
        +close()
        +action_space
        +observation_space
    }
    
    class ParallelEnv {
        +reset()
        +step()
        +close()
        +render()
        +observation_space()
        +action_space()
    }
    
    class GDRLPettingZooEnv {
        -godot_env: GodotEnv
        -possible_agents: List
        -agents: List
        -agent_policy_names: List
        +reset()
        +step()
        +close()
        +observation_space()
        +action_space()
    }
    
    ParallelEnv <|-- GDRLPettingZooEnv
    GDRLPettingZooEnv o-- GodotEnv
```

Sources: [godot_rl/wrappers/petting_zoo_wrapper.py:26-156]()

## 3. Setting Up RLlib Training

### 3.1 Configuration File

Ray RLlib training is primarily configured through a YAML configuration file:

```yaml
algorithm: PPO  # RL algorithm to use
env_is_multiagent: false  # Set to true for multi-agent training

config:
  env: godot  # The registered environment name
  env_config:
    env_path: null  # Path to the Godot executable
    action_repeat: null
    show_window: true
    speedup: 30
  
  framework: torch  # ML framework (torch recommended for ONNX export)
  
  # PPO-specific parameters
  lr: 0.0003
  lambda: 0.95
  gamma: 0.99
  
  # Training parameters
  rollout_fragment_length: 32
  sgd_minibatch_size: 128
  num_workers: 4
  num_envs_per_worker: 1
  train_batch_size: 2048
```

Sources: [examples/rllib_config.yaml:1-61]()

### 3.2 Command Line Arguments

Training can be initiated through the command line with the following arguments:

| Argument | Description |
|----------|-------------|
| `--trainer` | Framework to use (set to "rllib") |
| `--env_path` | Path to the Godot executable |
| `--config_file` | Path to the YAML config file |
| `--restore` | Path to checkpoint for resuming training |
| `--eval` | Flag to run evaluation instead of training |
| `--speedup` | Factor to speed up physics simulation |
| `--experiment_dir` | Directory for storing logs |
| `--experiment_name` | Name for the experiment |
| `--viz` | Flag to visualize training |
| `--seed` | Random seed |

Sources: [godot_rl/main.py:58-94]()

## 4. Training Process

### 4.1 Environment Registration

Before training can begin, the environment must be registered with Ray:

```mermaid
sequenceDiagram
    participant User
    participant Main as "godot_rl/main.py"
    participant RayWrapper as "ray_wrapper.py"
    participant Ray as "Ray System"
    
    User->>Main: Run with "--trainer rllib"
    Main->>RayWrapper: Call register_env()
    RayWrapper->>Ray: tune.register_env("godot", lambda_function)
    Ray-->>RayWrapper: Environment registered
    RayWrapper->>Main: Return to main flow
    Main->>RayWrapper: Call rllib_training()
    RayWrapper->>Ray: tune.run(algorithm, config)
    Ray-->>User: Start training
```

Sources: [godot_rl/wrappers/ray_wrapper.py:66-74](), [examples/rllib_example.py:38-50]()

### 4.2 Training Workflow

The RLlib training workflow with Godot:

```mermaid
flowchart TD
    A["Parse Command Line Arguments"] --> B["Load Configuration from YAML"]
    B --> C{"Is Multi-Agent?"}
    C -->|"Yes"| D["Create ParallelPettingZooEnv with GDRLPettingZooEnv"]
    C -->|"No"| E["Create RayVectorGodotEnv"]
    D --> F["Set Policy Mapping Function"]
    E --> G["Set num_envs_per_worker"]
    F --> H["Initialize Ray"]
    G --> H
    H --> I["Create Tune.Tuner with Algorithm and Config"]
    I --> J["Run Training with Tuner.fit()"]
    J --> K["Export Model to ONNX (optional)"]
```

Sources: [examples/rllib_example.py:19-117](), [godot_rl/wrappers/ray_wrapper.py:80-142]()

## 5. Multi-Agent Training

### 5.1 Multi-Agent Setup

For multi-agent training:

1. Set `env_is_multiagent: true` in your config file
2. Each AIController in your Godot environment is treated as an agent
3. Policy names can be set for each AIController in Godot

```mermaid
flowchart TB
    subgraph "Godot Environment"
        AIController1["AIController3D (Agent 1)"]
        AIController2["AIController3D (Agent 2)"]
        AIController3["AIController3D (Agent 3)"]
    end
    
    subgraph "PettingZoo Environment"
        PZWrapper["GDRLPettingZooEnv"]
        Agent1["Agent 0 (possible_agents[0])"]
        Agent2["Agent 1 (possible_agents[1])"]
        Agent3["Agent 2 (possible_agents[2])"]
    end
    
    subgraph "RLlib Policies"
        Policy1["Policy: 'policy_1'"]
        Policy2["Policy: 'policy_2'"]
    end
    
    AIController1 --> Agent1
    AIController2 --> Agent2
    AIController3 --> Agent3
    
    Agent1 --> |"policy_mapping_fn"| Policy1
    Agent2 --> |"policy_mapping_fn"| Policy2
    Agent3 --> |"policy_mapping_fn"| Policy1
```

Sources: [godot_rl/wrappers/petting_zoo_wrapper.py:26-156](), [examples/rllib_example.py:66-77]()

### 5.2 Policy Assignment

Each agent can be assigned to a policy using the `agent_policy_names` property defined in the Godot environment:

```python
# Multi-agent policies configuration
exp["config"]["multiagent"] = {
    "policies": {policy_name: PolicySpec() for policy_name in policy_names},
    "policy_mapping_fn": policy_mapping_fn,
}

def policy_mapping_fn(agent_id: int, episode, worker, **kwargs) -> str:
    return policy_names[agent_id]
```

Sources: [examples/rllib_example.py:68-77](), [godot_rl/wrappers/petting_zoo_wrapper.py:64-67]()

## 6. ONNX Export

After training, models can be exported to ONNX format for deployment in Godot:

```mermaid
sequenceDiagram
    participant Training as "RLlib Training"
    participant Checkpoint as "Ray Checkpoint"
    participant Policy as "RLlib Policy"
    participant ONNX as "ONNX Model"
    participant Godot as "Godot Game"
    
    Training->>Checkpoint: Save Best Result
    Training->>Policy: Load from Checkpoint
    alt is_multiagent
        Policy->>ONNX: export_model(policy_name_onnx, onnx=12)
    else
        Policy->>ONNX: export_model(single_agent_policy_onnx, onnx=12)
    end
    Note over ONNX,Godot: ONNX model can be loaded in Godot
    ONNX->>Godot: Import Model
```

Sources: [examples/rllib_example.py:100-116]()

## 7. Example Usage

Here's a minimal example of setting up and running RLlib training with Godot:

1. Create a configuration YAML file (e.g., `rllib_config.yaml`)
2. Run the training command:
   ```bash
   gdrl --trainer rllib --env_path path/to/godot/executable --config_file rllib_config.yaml
   ```
3. After training, find the exported ONNX model in the logs directory

Sources: [godot_rl/main.py:95-116](), [examples/rllib_example.py:19-117]()

## 8. Troubleshooting

### 8.1 Common Issues

- **Compatibility Issues**: RLlib and Stable Baselines3 are not compatible in the same Python environment. A warning will be shown if both are detected.
  
  ```python
  if can_import("ray"):
      print("WARNING, stable baselines and ray[rllib] are not compatible")
  ```

- **Multi-Agent Configuration**: Make sure `env_is_multiagent` is set correctly in your config file. Incorrect settings can lead to training failures.

- **Worker Configuration**: For editor training (when `env_path` is not provided), the number of workers is automatically set to 1.

Sources: [godot_rl/wrappers/stable_baselines_wrapper.py:156-158](), [godot_rl/wrappers/ray_wrapper.py:96-99]()

### 8.2 Installation Issues

If Ray RLlib is not installed, you'll need to install it with:
```bash
pip install godot-rl[rllib]
```

The main module will detect missing dependencies and provide guidance:
```python
def rllib_training(args, extras):
    print("Import error importing rllib. If you have not installed the package, try: pip install godot-rl[rllib]")
    print("Otherwise try fixing the error.", error_message)
```

Sources: [godot_rl/main.py:26-34]()

---

# Page: Sample Factory Integration

# Sample Factory Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADV_CLEAN_RL.md](docs/ADV_CLEAN_RL.md)
- [docs/ADV_RLLIB.md](docs/ADV_RLLIB.md)
- [docs/ADV_SAMPLE_FACTORY.md](docs/ADV_SAMPLE_FACTORY.md)
- [docs/ADV_STABLE_BASELINES_3.md](docs/ADV_STABLE_BASELINES_3.md)
- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)

</details>



## Purpose and Scope

This page documents the integration between Godot RL Agents and Sample Factory, a high-throughput reinforcement learning library optimized for synchronous and asynchronous policy gradient training (PPO). Sample Factory is designed for maximum learning throughput and supports advanced features like Population-Based Training (PBT) and multi-policy training. For basic training concepts, see [Training with RL Frameworks](#5). For other framework integrations, see [Stable Baselines3 Integration](#5.1), [Ray RLlib Integration](#5.2), and [CleanRL Integration](#5.4).

Sample Factory is particularly well-suited for:
- Training with 80+ parallel workers for maximum throughput
- Environments that benefit from batched sampling (multiple agents per environment instance)
- Population-Based Training experiments with multiple policies
- Linux-based training clusters (Windows/Mac support is limited)

**Note**: Sample Factory integration is primarily designed for exported executables rather than in-editor training.

Sources: [docs/ADV_SAMPLE_FACTORY.md:1-24](), [godot_rl/main.py:91-92]()

---

## Wrapper Architecture

The Sample Factory integration provides two wrapper classes that adapt `GodotEnv` to Sample Factory's Gymnasium interface. The choice between wrappers depends on whether batched sampling is enabled.

### Wrapper Class Hierarchy

```mermaid
graph TB
    subgraph "Sample Factory Framework"
        SFTrainer["sample_factory.train.run_rl"]
        SFEval["sample_factory.enjoy.enjoy"]
    end
    
    subgraph "Wrapper Layer"
        BatchedWrapper["SampleFactoryEnvWrapperBatched<br/>(Env, GodotEnv)<br/>batched_sampling=True"]
        NonBatchedWrapper["SampleFactoryEnvWrapperNonBatched<br/>(Env, GodotEnv)<br/>batched_sampling=False"]
        MakeFunc["make_godot_env_func<br/>Factory function"]
    end
    
    subgraph "Core Communication"
        GodotEnv["GodotEnv<br/>TCP Socket Communication<br/>Port: cfg.base_port + env_id"]
    end
    
    subgraph "Godot Process Pool"
        GodotProc1["Godot Process 1<br/>Port: 11008"]
        GodotProc2["Godot Process 2<br/>Port: 11009"]
        GodotProcN["Godot Process N<br/>Port: 11008+N"]
    end
    
    SFTrainer --> MakeFunc
    SFEval --> MakeFunc
    
    MakeFunc -->|"cfg.batched_sampling=True"| BatchedWrapper
    MakeFunc -->|"cfg.batched_sampling=False"| NonBatchedWrapper
    
    BatchedWrapper --> GodotEnv
    NonBatchedWrapper --> GodotEnv
    
    GodotEnv -->|"TCP Socket"| GodotProc1
    GodotEnv -->|"TCP Socket"| GodotProc2
    GodotEnv -->|"TCP Socket"| GodotProcN
    
    style GodotEnv fill:#ff9999,stroke:#333,stroke-width:3px
    style BatchedWrapper fill:#e1f5ff,stroke:#333,stroke-width:2px
    style NonBatchedWrapper fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Diagram 1**: Sample Factory wrapper architecture showing the two wrapper variants and their relationship to `GodotEnv` and Sample Factory's training functions.

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:15-73](), [godot_rl/wrappers/sample_factory_wrapper.py:75-98]()

---

## Wrapper Implementation Details

### SampleFactoryEnvWrapperBatched

This wrapper is used when `batched_sampling=True`. It treats the environment as having multiple agents (sub-environments) within a single `GodotEnv` instance, returning observations and rewards as dictionaries of numpy arrays.

| Method | Behavior | Return Type |
|--------|----------|-------------|
| `reset()` | Calls `GodotEnv.reset()` and converts list-of-dicts to dict-of-lists using `lod_to_dol()` | `Dict[str, np.ndarray], List[Dict]` |
| `step()` | Calls `GodotEnv.step()` with `order_ij=False`, converts observations | `Dict[str, np.ndarray], np.ndarray, np.ndarray, np.ndarray, List[Dict]` |
| `num_agents` | Returns `self.num_envs` from `GodotEnv` | `int` |

**Key difference**: Actions are expected in shape `[action_dim, num_agents]` (order_ij=False).

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:15-44]()

### SampleFactoryEnvWrapperNonBatched

This wrapper is used when `batched_sampling=False`. It treats each sub-environment separately and uses a different action ordering.

| Method | Behavior | Return Type |
|--------|----------|-------------|
| `reset()` | Calls `GodotEnv.reset()` and converts observations to numpy in-place | `List[Dict[str, np.ndarray]], List[Dict]` |
| `step()` | Calls `GodotEnv.step()` with `order_ij=True`, converts observations | `List[Dict[str, np.ndarray]], np.ndarray, np.ndarray, np.ndarray, List[Dict]` |
| `num_agents` | Returns `self.num_envs` from `GodotEnv` | `int` |

**Key difference**: Actions are expected in shape `[num_agents, action_dim]` (order_ij=True).

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:46-73]()

### Observation Processing

Both wrappers implement a `to_numpy()` static method that converts observation dictionaries to numpy arrays. This is necessary because `GodotEnv` returns observations as lists of dictionaries with Python lists as values:

```python
# Input format from GodotEnv
[{"obs": [1, 2, 3], "sensor": [4, 5]}, {"obs": [6, 7, 8], "sensor": [9, 10]}]

# After to_numpy (NonBatched)
[{"obs": np.array([1, 2, 3]), "sensor": np.array([4, 5])}, ...]

# After lod_to_dol + numpy conversion (Batched)
{"obs": np.array([[1, 2, 3], [6, 7, 8]]), "sensor": np.array([[4, 5], [9, 10]])}
```

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:25-32](), [godot_rl/wrappers/sample_factory_wrapper.py:56-69](), [godot_rl/core/utils.py:8-9]()

---

## Environment Registration and Factory Function

### Registration Process

Sample Factory requires environments to be registered before training. The `register_gdrl_env()` function handles this registration:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant SFWrapper as "sample_factory_wrapper"
    participant SFRegistry as "sample_factory.envs.env_utils"
    participant Factory as "make_godot_env_func"
    
    Main->>SFWrapper: sample_factory_training(args, extras)
    SFWrapper->>SFWrapper: register_gdrl_env(args)
    SFWrapper->>Factory: partial(make_godot_env_func, ...)
    Note over Factory: Binds env_path, speedup, seed, viz
    SFWrapper->>SFRegistry: register_env("gdrl", make_env)
    Note over SFRegistry: Env registered with name "gdrl"
    SFWrapper->>SFWrapper: parse_gdrl_args(args, extras)
    SFWrapper->>SFRegistry: run_rl(cfg)
    Note over SFRegistry: Sample Factory creates<br/>environments using factory
```

**Diagram 2**: Environment registration flow showing how the factory function is created and registered with Sample Factory's environment registry.

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:101-103](), [godot_rl/wrappers/sample_factory_wrapper.py:179-184]()

### make_godot_env_func Factory

The `make_godot_env_func()` factory function [godot_rl/wrappers/sample_factory_wrapper.py:75-98]() creates wrapper instances with the following logic:

**Port Assignment**:
```python
port = cfg.base_port  # Default: GodotEnv.DEFAULT_PORT (11008)
if env_config:
    port += 1 + env_config.env_id  # Each worker gets unique port
    _seed += 1 + env_config.env_id  # Each worker gets unique seed
```

**Window Display Logic**:
```python
show_window = False
if env_config and viz:
    show_window = env_config.env_id == 0  # Only first worker shows window
```

**Wrapper Selection**:
```python
if cfg.batched_sampling:
    env = SampleFactoryEnvWrapperBatched(env_path, port, _seed, show_window, speedup)
else:
    env = SampleFactoryEnvWrapperNonBatched(env_path, port, _seed, show_window, speedup)
```

This ensures that each Sample Factory worker connects to a separate Godot process on a unique port, and only the first worker displays a window when visualization is enabled.

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:75-98]()

---

## Configuration and Default Parameters

### gdrl_override_defaults

Sample Factory's configuration is set through `gdrl_override_defaults()` [godot_rl/wrappers/sample_factory_wrapper.py:106-149](), which establishes default hyperparameters optimized for Godot environments:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `train_for_env_steps` | 1,000,000 | Total environment steps to train for |
| `num_workers` | 1 | Number of parallel worker processes |
| `num_envs_per_worker` | 2 | Godot processes per worker |
| `worker_num_splits` | 2 | Number of splits within each worker |
| `env_agents` | 16 | Number of agents per environment (when batched) |
| `batch_size` | 2048 | Training batch size |
| `rollout` | 32 | Rollout length for each actor |
| `learning_rate` | 0.00025 | Initial learning rate |
| `lr_schedule` | `"linear_decay"` | Learning rate schedule |
| `use_rnn` | False | Whether to use recurrent networks |
| `recurrence` | 1 | Recurrence length if RNN is used |
| `batched_sampling` | False | Whether to use batched sampling mode |
| `async_rl` | True | Use asynchronous training |

### High-Throughput Configuration

For maximum throughput (e.g., 80+ workers), typical settings include:

```python
--num_workers=80 \
--batched_sampling=True \
--batch_size=2048 \
--num_batches_per_epoch=2 \
--num_epochs=2 \
--speedup=8
```

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:106-149](), [docs/ADV_SAMPLE_FACTORY.md:48-49]()

### Command-Line Argument Extension

Additional Godot-specific arguments are added via `add_gdrl_env_args()` [godot_rl/wrappers/sample_factory_wrapper.py:152-166]():

| Argument | Default | Description |
|----------|---------|-------------|
| `--base_port` | `GodotEnv.DEFAULT_PORT` (11008) | Starting port for Godot processes |
| `--env_agents` | 2 | Number of agents per environment instance |

These are combined with Sample Factory's standard arguments through `parse_gdrl_args()` [godot_rl/wrappers/sample_factory_wrapper.py:168-176](), which also sets:
- `final_cfg.train_dir` from `args.experiment_dir` (default: `"logs/sf"`)
- `final_cfg.experiment` from `args.experiment_name`

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:152-176]()

---

## Training Workflow

### Training Entry Points

Sample Factory training is initiated through two main functions:

**1. Training Mode** [godot_rl/wrappers/sample_factory_wrapper.py:179-184]():
```python
def sample_factory_training(args, extras):
    register_gdrl_env(args)
    cfg = parse_gdrl_args(args=args, argv=extras, evaluation=args.eval)
    status = run_rl(cfg)
    return status
```

**2. Evaluation Mode** [godot_rl/wrappers/sample_factory_wrapper.py:187-192]():
```python
def sample_factory_enjoy(args, extras):
    register_gdrl_env(args)
    cfg = parse_gdrl_args(args=args, argv=extras, evaluation=args.eval)
    status = enjoy(cfg)
    return status
```

These are called from `godot_rl/main.py` based on the `--trainer=sf` flag [godot_rl/main.py:108-112]().

### Training Loop Architecture

```mermaid
graph TB
    subgraph "Sample Factory Core"
        RunRL["run_rl(cfg)"]
        PolicyManager["Policy Manager<br/>Handles multiple policies"]
        LearnerWorker["Learner Worker<br/>Policy optimization"]
    end
    
    subgraph "Worker Pool (num_workers)"
        Worker1["Worker 1<br/>Port: 11009"]
        Worker2["Worker 2<br/>Port: 11010"]
        WorkerN["Worker N<br/>Port: 11008+N"]
    end
    
    subgraph "Per-Worker Environment Pool"
        Env1["GodotEnv 1<br/>env_agents per env"]
        Env2["GodotEnv 2"]
        EnvM["GodotEnv M<br/>(num_envs_per_worker)"]
    end
    
    subgraph "Godot Process Pool"
        direction TB
        GP1["Godot Process 1"]
        GP2["Godot Process 2"]
        GPN["Godot Process N*M"]
    end
    
    RunRL --> PolicyManager
    PolicyManager --> LearnerWorker
    PolicyManager --> Worker1
    PolicyManager --> Worker2
    PolicyManager --> WorkerN
    
    Worker1 --> Env1
    Worker1 --> Env2
    Worker1 --> EnvM
    
    Env1 -->|"TCP"| GP1
    Env2 -->|"TCP"| GP2
    EnvM -->|"TCP"| GPN
    
    LearnerWorker -.->|"Policy updates"| PolicyManager
    Worker1 -.->|"Rollout data"| LearnerWorker
    Worker2 -.->|"Rollout data"| LearnerWorker
    WorkerN -.->|"Rollout data"| LearnerWorker
    
    style PolicyManager fill:#ff9999,stroke:#333,stroke-width:3px
    style LearnerWorker fill:#ffcc99,stroke:#333,stroke-width:2px
```

**Diagram 3**: Sample Factory training architecture showing the worker pool, environment instances, and policy management structure.

**Total Godot Processes**: `num_workers × num_envs_per_worker × worker_num_splits`

For example, with `num_workers=80`, `num_envs_per_worker=2`, and `worker_num_splits=2`:
- Total processes: 80 × 2 × 2 = 320 Godot processes
- With `env_agents=16` per process: 5,120 agents training simultaneously

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:117-119](), [docs/ADV_SAMPLE_FACTORY.md:48-49]()

---

## Population-Based Training (PBT)

Sample Factory supports Population-Based Training, allowing multiple policies to be trained simultaneously with automatic hyperparameter mutation.

### PBT Configuration

PBT is enabled through command-line arguments:

| Argument | Description |
|----------|-------------|
| `--num_policies=4` | Number of policies to train simultaneously |
| `--with_pbt=True` | Enable Population-Based Training |
| `--pbt_period_env_steps=1000000` | Mutation evaluation period |
| `--pbt_start_mutation=1000000` | Environment steps before starting mutations |

### PBT Workflow with Godot

```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    Initialization --> Training: Create num_policies<br/>independent policies
    
    state Training {
        [*] --> Rollout
        Rollout --> Aggregate: Each worker collects<br/>rollout_length steps
        Aggregate --> Optimize: Batch optimization<br/>on learner worker
        Optimize --> Evaluate: Track policy performance
        Evaluate --> Rollout: Continue training
    }
    
    Training --> PBTMutation: Every pbt_period_env_steps
    
    state PBTMutation {
        [*] --> RankPolicies
        RankPolicies --> SelectParents: Bottom 25% policies
        SelectParents --> Mutate: Clone from top 25%<br/>Perturb hyperparameters
        Mutate --> [*]
    }
    
    PBTMutation --> Training
    Training --> [*]: training_iteration ><br/>max_iterations
```

**Diagram 4**: Population-Based Training lifecycle showing policy evaluation, selection, and mutation cycles.

### Multi-Policy Example

For multi-agent FPS environment [docs/ADV_SAMPLE_FACTORY.md:101-105]():

```bash
gdrl --trainer=sf --env=gdrl --env_path=examples/godot_rl_FPS/bin/FPS.x86_64 \
  --num_workers=80 --batched_sampling=False --num_policies=4 --with_pbt=True \
  --pbt_period_env_steps=1000000 --pbt_start_mutation=1000000 \
  --batch_size=2048 --num_batches_per_epoch=2 --num_epochs=2 \
  --learning_rate=0.00005 --exploration_loss_coef=0.001 \
  --lr_schedule=kl_adaptive_epoch --lr_schedule_kl_threshold=0.08 \
  --use_rnn=True --recurrence=32
```

This configuration:
- Trains 4 independent policies
- Evaluates and mutates every 1M steps (after initial 1M steps)
- Uses 80 workers for high throughput
- Employs RNN with recurrence length 32 for temporal dependencies

Sources: [docs/ADV_SAMPLE_FACTORY.md:92-105](), [godot_rl/wrappers/sample_factory_wrapper.py:106-149]()

---

## Batched vs Non-Batched Sampling

### Batched Sampling (batched_sampling=True)

**Use Case**: Environments with many agents per Godot process (e.g., `env_agents=16`).

**Characteristics**:
- Single `GodotEnv` instance manages multiple agents
- Observations returned as `Dict[str, np.ndarray]` with shape `[num_agents, ...]`
- Actions expected in shape `[action_dim, num_agents]` (order_ij=False)
- More efficient for GPU batch processing
- Recommended for high-throughput training

**Example Configuration**:
```bash
--num_workers=10 --num_envs_per_worker=2 --env_agents=16 \
--batched_sampling=True --speedup=8
```

This creates: 10 workers × 2 envs × 16 agents = 320 agents training simultaneously.

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:15-44](), [godot_rl/wrappers/sample_factory_wrapper.py:89-92]()

### Non-Batched Sampling (batched_sampling=False)

**Use Case**: Environments with independent agents or when debugging.

**Characteristics**:
- Each agent treated as separate environment
- Observations returned as `List[Dict[str, np.ndarray]]`
- Actions expected in shape `[num_agents, action_dim]` (order_ij=True)
- Simpler to debug and visualize
- Required for multi-policy training with different agent types

**Example Configuration**:
```bash
--num_workers=40 --num_envs_per_worker=2 \
--batched_sampling=False --num_policies=4 --with_pbt=True
```

Sources: [godot_rl/wrappers/sample_factory_wrapper.py:46-73](), [godot_rl/wrappers/sample_factory_wrapper.py:93-96](), [docs/ADV_SAMPLE_FACTORY.md:101-105]()

### Comparison Table

| Aspect | Batched Sampling | Non-Batched Sampling |
|--------|------------------|----------------------|
| Wrapper Class | `SampleFactoryEnvWrapperBatched` | `SampleFactoryEnvWrapperNonBatched` |
| Observation Format | `Dict[str, np.ndarray]` | `List[Dict[str, np.ndarray]]` |
| Action Order | `order_ij=False` | `order_ij=True` |
| Multi-Policy Support | Limited | Full support |
| GPU Efficiency | Higher | Lower |
| Debugging | Harder | Easier |

---

## Performance Considerations

### Throughput Optimization

Sample Factory is optimized for maximum interactions per second (IPS). Key factors:

**1. Worker Configuration**:
- More workers = higher parallelism, but diminishing returns after ~80 workers
- Each worker adds CPU overhead
- Optimal: `num_workers=40-80` on multi-core systems

**2. Environment Speedup**:
- `--speedup=8` is common, can go higher (16, 32) if physics remain stable
- Speedup multiplies game time, not wall-clock time
- Higher speedup may cause physics instabilities

**3. Batch Size**:
- Larger batches improve GPU utilization
- Typical range: 1024-4096
- Must be divisible by `num_minibatches`

**4. Rollout Length**:
- Controls how many steps collected before policy update
- Typical: 32-128 steps
- Longer rollouts reduce communication overhead but delay learning

### Linux-Specific Considerations

Sample Factory performs best on Linux due to:
- Better process management and forking
- Lower system call overhead
- More efficient socket communication
- Godot headless mode optimization

**Windows/Mac Limitations**:
- Higher process creation overhead
- Potential socket connection issues with many workers
- `--headless` flag may not work as expected
- Recommended: Use WSL2 on Windows or Docker containers

Sources: [docs/ADV_SAMPLE_FACTORY.md:1-6](), [godot_rl/main.py:91-92]()

---

## Common Training Patterns

### Basic Training

```bash
gdrl --trainer=sf --env=gdrl \
  --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
  --num_workers=10 --experiment_name=BallChase \
  --viz --speedup=8 --batched_sampling=True
```

Sources: [docs/ADV_SAMPLE_FACTORY.md:45-49]()

### High-Throughput Training with RNN

```bash
gdrl --trainer=sf --env=gdrl \
  --env_path=examples/godot_rl_Racer/bin/Racer.x86_64 \
  --train_for_env_steps=10000000 --experiment_name=Racer \
  --reward_scale=0.01 --worker_num_splits=2 --num_envs_per_worker=2 \
  --num_workers=40 --speedup=8 --batched_sampling=True \
  --batch_size=2048 --num_batches_per_epoch=2 --num_epochs=2 \
  --learning_rate=0.0001 --exploration_loss_coef=0.0001 \
  --lr_schedule=kl_adaptive_epoch --lr_schedule_kl_threshold=0.04 \
  --use_rnn=True --recurrence=32
```

Sources: [docs/ADV_SAMPLE_FACTORY.md:74-78]()

### Evaluation Mode

```bash
gdrl --trainer=sf --env=gdrl \
  --env_path=examples/godot_rl_Racer/bin/Racer.x86_64 \
  --num_workers=1 --experiment_name=Racer \
  --viz --eval --batched_sampling=True --speedup=8 \
  --push_to_hub --hf_repository=edbeeching/sample_factory_Racer
```

Sources: [docs/ADV_SAMPLE_FACTORY.md:86-89]()

### Multi-Policy PBT Training

```bash
gdrl --trainer=sf --env=gdrl \
  --env_path=examples/godot_rl_FPS/bin/FPS.x86_64 \
  --num_workers=80 --batched_sampling=False \
  --num_policies=4 --with_pbt=True \
  --pbt_period_env_steps=1000000 --pbt_start_mutation=1000000 \
  --batch_size=2048 --num_batches_per_epoch=2 --num_epochs=2 \
  --learning_rate=0.00005 --exploration_loss_coef=0.001 \
  --lr_schedule=kl_adaptive_epoch --lr_schedule_kl_threshold=0.08 \
  --use_rnn=True --recurrence=32
```

Sources: [docs/ADV_SAMPLE_FACTORY.md:101-105]()

---

## Integration with Main Entry Point

Sample Factory training is accessed through the main `gdrl` command [godot_rl/main.py:97-120]():

```python
if args.trainer == "sf":
    if args.eval:
        training_function = sample_factory_enjoy
    else:
        training_function = sample_factory_training
```

The main entry point passes through all extra arguments to Sample Factory's parser via the `extras` parameter, allowing any Sample Factory command-line argument to be used.

**Deprecation Note**: The `gdrl` command-line interface is deprecated [godot_rl/main.py:98-101]() and will be removed in version 1.0. Direct use of the example scripts is recommended.

Sources: [godot_rl/main.py:97-120](), [godot_rl/wrappers/sample_factory_wrapper.py:179-192]()

---

# Page: CleanRL Integration

# CleanRL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADV_CLEAN_RL.md](docs/ADV_CLEAN_RL.md)
- [docs/ADV_RLLIB.md](docs/ADV_RLLIB.md)
- [docs/ADV_SAMPLE_FACTORY.md](docs/ADV_SAMPLE_FACTORY.md)
- [docs/ADV_STABLE_BASELINES_3.md](docs/ADV_STABLE_BASELINES_3.md)
- [examples/clean_rl_example.py](examples/clean_rl_example.py)
- [examples/sample_factory_example.py](examples/sample_factory_example.py)
- [examples/stable_baselines3_hp_tuning.py](examples/stable_baselines3_hp_tuning.py)
- [godot_rl/download_utils/download_examples.py](godot_rl/download_utils/download_examples.py)
- [godot_rl/download_utils/download_godot_editor.py](godot_rl/download_utils/download_godot_editor.py)
- [godot_rl/wrappers/clean_rl_wrapper.py](godot_rl/wrappers/clean_rl_wrapper.py)

</details>



This document covers the CleanRL integration in Godot RL Agents, including the `CleanRLGodotEnv` wrapper, training scripts, and ONNX model export. For information about other RL frameworks, see Stable Baselines3 Integration ([5.1](#5.1)), Ray RLlib Integration ([5.2](#5.2)), or Sample Factory Integration ([5.3](#5.3)). For details on ONNX deployment in Godot, see ONNX Model Export and Deployment ([6.4](#6.4)).

## Overview

CleanRL is a Deep Reinforcement Learning library that emphasizes single-file implementations with research-friendly features. Unlike modular libraries, CleanRL provides complete algorithm implementations in standalone files, making them easy to understand, modify, and extend. The Godot RL Agents integration includes:

- PPO implementation for continuous action spaces
- PQN implementation for discrete action spaces
- Manual parallel environment management via `CleanRLGodotEnv` wrapper
- TensorBoard logging integration
- ONNX export capability for model deployment

Key characteristics of CleanRL:
- Single-file implementation philosophy (each algorithm variant in one file)
- Research-friendly with minimal abstractions
- Benchmarked across 7+ algorithms and 34+ games
- Integration with Weights & Biases for experiment tracking
- Seeding support for reproducibility

**Sources:** [docs/ADV_CLEAN_RL.md:1-17](), [examples/clean_rl_example.py:1-366]()

## Installation

```bash
pip install godot-rl[cleanrl]
```

This installs the necessary dependencies including PyTorch, gymnasium, and TensorBoard. CleanRL can coexist with Stable Baselines3 in the same virtual environment, unlike RLlib which has dependency conflicts.

**Sources:** [docs/ADV_CLEAN_RL.md:18-21]()

## CleanRLGodotEnv Wrapper Architecture

The `CleanRLGodotEnv` wrapper provides a gymnasium-compatible interface that manages multiple parallel `GodotEnv` instances. Unlike the `StableBaselinesGodotEnv` wrapper which follows the VecEnv API, `CleanRLGodotEnv` implements manual parallelization suitable for CleanRL's training loop structure.

### Wrapper Class Structure

```mermaid
graph TB
    subgraph "CleanRL Training Script"
        TrainLoop["Training Loop<br/>clean_rl_example.py"]
        Agent["Agent Network<br/>Actor-Critic"]
    end
    
    subgraph "CleanRLGodotEnv Wrapper"
        Wrapper["CleanRLGodotEnv<br/>__init__, step, reset"]
        EnvList["List of GodotEnv instances<br/>self.envs[0...n_parallel-1]"]
        
        Wrapper --> EnvList
    end
    
    subgraph "GodotEnv Instances"
        Env0["GodotEnv<br/>port=11008<br/>seed=0"]
        Env1["GodotEnv<br/>port=11009<br/>seed=1"]
        EnvN["GodotEnv<br/>port=11008+n<br/>seed=n"]
        
        EnvList --> Env0
        EnvList --> Env1
        EnvList --> EnvN
    end
    
    subgraph "Godot Processes"
        Godot0["Godot Process 0<br/>TCP :11008"]
        Godot1["Godot Process 1<br/>TCP :11009"]
        GodotN["Godot Process N<br/>TCP :11008+n"]
    end
    
    TrainLoop --> Wrapper
    Agent --> TrainLoop
    
    Env0 <--> Godot0
    Env1 <--> Godot1
    EnvN <--> GodotN
    
    style Wrapper fill:#ff9999,stroke:#333,stroke-width:3px
```

**Sources:** [godot_rl/wrappers/clean_rl_wrapper.py:11-98](), [examples/clean_rl_example.py:95-100]()

### Key Wrapper Properties

The `CleanRLGodotEnv` wrapper exposes several properties that CleanRL's training loop requires:

| Property | Description | Implementation |
|----------|-------------|----------------|
| `single_observation_space` | Observation space for a single agent | Returns `envs[0].observation_space["obs"]` |
| `single_action_space` | Action space for a single agent | Returns `envs[0].action_space` |
| `num_envs` | Total number of parallel environments | Returns `envs[0].num_envs * n_parallel` |

The wrapper flattens observations from dictionary format to numpy arrays by extracting the `"obs"` key, as CleanRL's PPO implementation expects flat observation spaces rather than dictionary spaces.

**Sources:** [godot_rl/wrappers/clean_rl_wrapper.py:82-92](), [examples/clean_rl_example.py:110-127]()

### Parallel Environment Management

The wrapper manages parallel environments through manual send/receive operations:

```mermaid
sequenceDiagram
    participant Script as "clean_rl_example.py"
    participant Wrapper as "CleanRLGodotEnv"
    participant Env0 as "GodotEnv[0]"
    participant Env1 as "GodotEnv[1]"
    participant EnvN as "GodotEnv[N]"
    
    Note over Script,EnvN: Step Operation
    
    Script->>Wrapper: step(actions)<br/>[batch_size actions]
    
    Note over Wrapper: Split actions by num_envs
    
    Wrapper->>Env0: step_send(actions[0:num_envs])
    Wrapper->>Env1: step_send(actions[num_envs:2*num_envs])
    Wrapper->>EnvN: step_send(actions[N*num_envs:(N+1)*num_envs])
    
    Note over Env0,EnvN: Non-blocking send to Godot
    
    Wrapper->>Env0: step_recv()
    Env0-->>Wrapper: obs, reward, term, trunc, info
    
    Wrapper->>Env1: step_recv()
    Env1-->>Wrapper: obs, reward, term, trunc, info
    
    Wrapper->>EnvN: step_recv()
    EnvN-->>Wrapper: obs, reward, term, trunc, info
    
    Note over Wrapper: Concatenate all results<br/>lod_to_dol conversion
    
    Wrapper-->>Script: stacked_obs, rewards, terms, truncs, infos
```

This send/receive pattern allows parallel execution of physics steps across multiple Godot processes. Each `GodotEnv` instance communicates with a separate Godot executable on a different port.

**Sources:** [godot_rl/wrappers/clean_rl_wrapper.py:37-65](), [godot_rl/wrappers/clean_rl_wrapper.py:12-24]()

## Training with CleanRL

The primary training script is `clean_rl_example.py`, which implements PPO with continuous action support. A separate PQN example exists for discrete actions.

### Basic Training Commands

#### In-Editor Training

```bash
python clean_rl_example.py
```

This launches training using the Godot editor. The wrapper detects in-editor mode when `env_path=None`.

#### Exported Environment Training

```bash
python clean_rl_example.py --env_path=path/to/executable
```

By default, the exported environment runs without visualization for faster training. Add `--viz` to display the simulation.

#### Parallel Environment Training

```bash
python clean_rl_example.py --env_path=path/to/executable --n_parallel=4
```

This launches 4 separate Godot processes, each handling multiple agents internally. The total number of environments is `num_envs = envs[0].num_envs * n_parallel`.

**Note:** For `n_parallel > 1`, you must provide `--env_path` to an exported executable. In-editor training only supports `n_parallel=1`.

#### Physics Speedup

```bash
python clean_rl_example.py --env_path=path/to/executable --speedup=8
```

Multiplies the physics timestep by the speedup factor for faster training.

**Sources:** [docs/ADV_CLEAN_RL.md:28-51](), [examples/clean_rl_example.py:95-100](), [godot_rl/wrappers/clean_rl_wrapper.py:12-16]()

### Training Loop Architecture

```mermaid
graph TB
    subgraph "Initialization"
        ParseArgs["parse_args()<br/>Parse CL arguments"]
        CreateEnv["CleanRLGodotEnv<br/>n_parallel instances"]
        CreateAgent["Agent(envs)<br/>Actor-Critic network"]
        CreateOptimizer["Adam optimizer<br/>learning_rate"]
        
        ParseArgs --> CreateEnv
        CreateEnv --> CreateAgent
        CreateAgent --> CreateOptimizer
    end
    
    subgraph "Storage Setup"
        AllocTensors["Allocate tensors<br/>obs, actions, logprobs<br/>rewards, dones, values"]
    end
    
    subgraph "Training Loop (num_updates iterations)"
        LRSchedule["Anneal learning rate<br/>if --anneal-lr"]
        
        subgraph "Rollout Collection (num_steps)"
            GetAction["agent.get_action_and_value(obs)"]
            StepEnv["envs.step(action)"]
            StoreData["Store in tensors:<br/>obs, actions, rewards, dones"]
            UpdateAccumRewards["accum_rewards += reward<br/>Track episode returns"]
        end
        
        ComputeAdvantages["Compute GAE advantages<br/>Bootstrap with next_value"]
        
        subgraph "Policy Update (update_epochs)"
            ShuffleBatch["Shuffle batch indices"]
            
            subgraph "Minibatch Updates"
                GetNewValues["agent.get_action_and_value()"]
                ComputeLosses["Policy loss (clipped)<br/>Value loss (clipped)<br/>Entropy loss"]
                BackwardPass["loss.backward()<br/>clip_grad_norm"]
                OptimizerStep["optimizer.step()"]
            end
        end
        
        LogMetrics["TensorBoard logging<br/>learning_rate, losses<br/>episodic_return, SPS"]
    end
    
    subgraph "Post-Training"
        CloseEnvs["envs.close()"]
        ONNXExport["ONNX export<br/>if --onnx_export_path"]
    end
    
    ParseArgs --> AllocTensors
    AllocTensors --> LRSchedule
    
    LRSchedule --> GetAction
    GetAction --> StepEnv
    StepEnv --> StoreData
    StoreData --> UpdateAccumRewards
    UpdateAccumRewards --> GetAction
    
    UpdateAccumRewards --> ComputeAdvantages
    ComputeAdvantages --> ShuffleBatch
    ShuffleBatch --> GetNewValues
    GetNewValues --> ComputeLosses
    ComputeLosses --> BackwardPass
    BackwardPass --> OptimizerStep
    OptimizerStep --> GetNewValues
    
    OptimizerStep --> LogMetrics
    LogMetrics --> LRSchedule
    
    LogMetrics --> CloseEnvs
    CloseEnvs --> ONNXExport
```

**Sources:** [examples/clean_rl_example.py:141-332]()

### Episode Reward Tracking

CleanRL example manually tracks episode returns since Godot RL does not return this information in the `info` dictionary:

```python
episode_returns = deque(maxlen=20)
accum_rewards = np.zeros(args.num_envs)

# Inside training loop:
accum_rewards += np.array(reward)
for i, d in enumerate(done):
    if d:
        episode_returns.append(accum_rewards[i])
        accum_rewards[i] = 0
```

This accumulates rewards until an episode terminates, then logs the mean of the last 20 episode returns to TensorBoard.

**Sources:** [examples/clean_rl_example.py:198-232]()

## Command-Line Arguments

The CleanRL example script supports extensive command-line configuration. Key arguments are organized by category:

### Environment Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--env_path` | str | None | Path to exported Godot executable |
| `--speedup` | int | 8 | Physics speedup multiplier |
| `--n_parallel` | int | 1 | Number of parallel Godot processes |
| `--viz` | flag | False | Display simulation during training |

### Experiment Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--experiment_dir` | str | "logs/cleanrl" | Directory for TensorBoard logs |
| `--experiment_name` | str | Script basename | Experiment name for logging |
| `--seed` | int | 1 | Random seed |
| `--total-timesteps` | int | 1000000 | Total training timesteps |

### PPO Algorithm Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--learning-rate` | float | 3e-4 | Optimizer learning rate |
| `--num-steps` | int | 32 | Rollout steps per environment |
| `--anneal-lr` | bool | True | Anneal learning rate linearly |
| `--gamma` | float | 0.99 | Discount factor |
| `--gae-lambda` | float | 0.95 | GAE lambda parameter |
| `--num-minibatches` | int | 8 | Number of minibatches |
| `--update-epochs` | int | 10 | Policy update epochs per rollout |
| `--norm-adv` | bool | True | Normalize advantages |
| `--clip-coef` | float | 0.2 | PPO clipping coefficient |
| `--clip-vloss` | bool | True | Clip value function loss |
| `--ent-coef` | float | 0.0001 | Entropy coefficient |
| `--vf-coef` | float | 0.5 | Value function coefficient |
| `--max-grad-norm` | float | 0.5 | Max gradient norm for clipping |
| `--target-kl` | float | None | Target KL divergence (early stopping) |

### System Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--cuda` | bool | True | Enable CUDA if available |
| `--torch-deterministic` | bool | True | Make PyTorch deterministic |

### Export Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--onnx_export_path` | str | None | Path to export ONNX model |

### Tracking Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--track` | bool | False | Track experiment with Weights & Biases |
| `--wandb-project-name` | str | "cleanRL" | W&B project name |
| `--wandb-entity` | str | None | W&B entity (team) |
| `--capture-video` | bool | False | Capture video of agent performance |

**Sources:** [examples/clean_rl_example.py:20-92]()

### Usage Examples

#### Complete Training Example

```bash
python clean_rl_example.py \
    --env_path=examples/godot_rl_BallChase/bin/BallChase.x86_64 \
    --n_parallel=4 \
    --speedup=8 \
    --experiment_name="BallChase_PPO" \
    --total-timesteps=2000000 \
    --learning-rate=0.0003 \
    --num-steps=128 \
    --batch-size=512 \
    --update-epochs=10 \
    --onnx_export_path=ballchase_ppo.onnx
```

#### Hyperparameter Sweep Example

```bash
# Fast convergence (small rollouts, many updates)
python clean_rl_example.py --num-steps=32 --update-epochs=16

# Sample efficiency (large rollouts, fewer updates)
python clean_rl_example.py --num-steps=512 --update-epochs=4
```

**Sources:** [docs/ADV_CLEAN_RL.md:28-63](), [examples/clean_rl_example.py:20-92]()

## ONNX Model Export

CleanRL supports exporting trained models to ONNX format for deployment in Godot. The export process creates a compatible policy network that can run inference using Godot's ONNX runtime.

### Export Process

```mermaid
graph LR
    subgraph "Training Completion"
        TrainedAgent["Trained Agent<br/>actor_mean network"]
    end
    
    subgraph "ONNX Export Process"
        CheckPath["Check --onnx_export_path"]
        MoveToCPU["agent.eval().to('cpu')"]
        CreateWrapper["OnnxPolicy wrapper<br/>wraps actor_mean"]
        CreateDummy["Create dummy_input<br/>from observation_space"]
        TorchExport["torch.onnx.export()<br/>opset_version=15"]
    end
    
    subgraph "ONNX Model"
        ONNXFile["model.onnx<br/>input: obs, state_ins<br/>output: action_mean, state_outs"]
    end
    
    subgraph "Godot Deployment"
        SyncNode["Sync Node<br/>control_mode=Onnx Inference"]
        ONNXInference["ONNXInference.gd<br/>Local inference"]
    end
    
    TrainedAgent --> CheckPath
    CheckPath --> MoveToCP
    MoveToCP --> CreateWrapper
    CreateWrapper --> CreateDummy
    CreateDummy --> TorchExport
    
    TorchExport --> ONNXFile
    ONNXFile --> SyncNode
    SyncNode --> ONNXInference
    
    style ONNXFile fill:#99ff99,stroke:#333,stroke-width:2px
```

**Sources:** [examples/clean_rl_example.py:334-366]()

### OnnxPolicy Wrapper

The CleanRL export creates a simplified policy wrapper that only contains the actor mean network (deterministic policy):

```python
class OnnxPolicy(torch.nn.Module):
    def __init__(self, actor_mean):
        super().__init__()
        self.actor_mean = actor_mean

    def forward(self, obs, state_ins):
        action_mean = self.actor_mean(obs)
        return action_mean, state_ins
```

This wrapper:
- Takes observations and dummy state inputs (for API compatibility)
- Outputs deterministic actions (no stochastic sampling during inference)
- Returns state outputs unchanged (for RNN compatibility in other frameworks)

**Sources:** [examples/clean_rl_example.py:340-348]()

### Export Configuration

The ONNX export uses specific configuration for Godot compatibility:

```python
torch.onnx.export(
    onnx_policy,
    args=(dummy_input, torch.zeros(1).float()),
    f=str(path_onnx),
    opset_version=15,
    input_names=["obs", "state_ins"],
    output_names=["output", "state_outs"],
    dynamic_axes={
        "obs": {0: "batch_size"},
        "state_ins": {0: "batch_size"},
        "output": {0: "batch_size"},
        "state_outs": {0: "batch_size"},
    },
)
```

Key parameters:
- `opset_version=15`: Ensures compatibility with Godot's ONNX runtime
- `input_names` and `output_names`: Must match what Godot's Sync node expects
- `dynamic_axes`: Allows variable batch sizes for flexible deployment

**Sources:** [examples/clean_rl_example.py:352-365]()

### Deployment Workflow

After exporting the ONNX model:

1. Copy the `.onnx` file to your Godot project directory
2. In the Sync node, set `control_mode` to "Onnx Inference"
3. Set the `onnx_model_path` to the relative path of your `.onnx` file
4. The Sync node will load the model and use it for local inference without Python

**Sources:** [docs/ADV_CLEAN_RL.md:58-61]()

## Implementation Details

### Agent Network Architecture

The PPO agent uses a simple fully-connected architecture:

```mermaid
graph TB
    subgraph "Agent Network"
        ObsInput["Observation Input<br/>shape: observation_space.shape"]
        
        subgraph "Critic Network"
            C_FC1["Linear(obs_dim, 64)<br/>Tanh activation"]
            C_FC2["Linear(64, 64)<br/>Tanh activation"]
            C_Out["Linear(64, 1)<br/>Value output"]
            
            C_FC1 --> C_FC2
            C_FC2 --> C_Out
        end
        
        subgraph "Actor Network"
            A_FC1["Linear(obs_dim, 64)<br/>Tanh activation"]
            A_FC2["Linear(64, 64)<br/>Tanh activation"]
            A_Mean["Linear(64, action_dim)<br/>Action mean"]
            A_LogStd["Parameter(1, action_dim)<br/>Log std deviation"]
            
            A_FC1 --> A_FC2
            A_FC2 --> A_Mean
        end
        
        ObsInput --> C_FC1
        ObsInput --> A_FC1
        
        A_Mean --> Distribution["Normal(mean, std)<br/>Sample actions"]
        A_LogStd --> Distribution
    end
    
    Distribution --> Actions["Actions"]
    C_Out --> Values["State values"]
```

The network uses orthogonal initialization with specific standard deviations for each layer. The actor outputs a Gaussian distribution parameterized by a learned mean and log standard deviation.

**Sources:** [examples/clean_rl_example.py:103-138]()

### Advantage Computation

CleanRL implements Generalized Advantage Estimation (GAE) with bootstrapping:

```python
with torch.no_grad():
    next_value = agent.get_value(next_obs).reshape(1, -1)
    advantages = torch.zeros_like(rewards).to(device)
    lastgaelam = 0
    for t in reversed(range(args.num_steps)):
        if t == args.num_steps - 1:
            nextnonterminal = 1.0 - next_done
            nextvalues = next_value
        else:
            nextnonterminal = 1.0 - dones[t + 1]
            nextvalues = values[t + 1]
        delta = rewards[t] + args.gamma * nextvalues * nextnonterminal - values[t]
        advantages[t] = lastgaelam = delta + args.gamma * args.gae_lambda * nextnonterminal * lastgaelam
    returns = advantages + values
```

This backward pass through the rollout computes advantages using temporal difference errors and the GAE lambda parameter.

**Sources:** [examples/clean_rl_example.py:234-248]()

### Loss Functions

The PPO implementation uses three loss components:

**Policy Loss (Clipped Surrogate Objective):**
```python
pg_loss1 = -mb_advantages * ratio
pg_loss2 = -mb_advantages * torch.clamp(ratio, 1 - args.clip_coef, 1 + args.clip_coef)
pg_loss = torch.max(pg_loss1, pg_loss2).mean()
```

**Value Loss (Optional Clipping):**
```python
if args.clip_vloss:
    v_loss_unclipped = (newvalue - b_returns[mb_inds]) ** 2
    v_clipped = b_values[mb_inds] + torch.clamp(
        newvalue - b_values[mb_inds],
        -args.clip_coef,
        args.clip_coef,
    )
    v_loss_clipped = (v_clipped - b_returns[mb_inds]) ** 2
    v_loss_max = torch.max(v_loss_unclipped, v_loss_clipped)
    v_loss = 0.5 * v_loss_max.mean()
else:
    v_loss = 0.5 * ((newvalue - b_returns[mb_inds]) ** 2).mean()
```

**Entropy Loss:**
```python
entropy_loss = entropy.mean()
```

**Total Loss:**
```python
loss = pg_loss - args.ent_coef * entropy_loss + v_loss * args.vf_coef
```

**Sources:** [examples/clean_rl_example.py:282-302]()

### Logging Metrics

TensorBoard logging includes:

| Metric Category | Metrics | Description |
|-----------------|---------|-------------|
| Charts | `learning_rate` | Current learning rate (annealed) |
| Charts | `SPS` | Steps per second (throughput) |
| Charts | `episodic_return` | Mean episode return over last 20 episodes |
| Losses | `value_loss` | Value function MSE loss |
| Losses | `policy_loss` | Clipped policy gradient loss |
| Losses | `entropy` | Policy entropy |
| Losses | `old_approx_kl` | Approximate KL divergence (old estimate) |
| Losses | `approx_kl` | Approximate KL divergence |
| Losses | `clipfrac` | Fraction of policy updates that were clipped |
| Losses | `explained_variance` | Explained variance of value function |

**Sources:** [examples/clean_rl_example.py:318-329]()

### Action Space Validation

The wrapper performs validation to ensure compatibility:

```python
def _check_valid_action_space(self) -> None:
    action_space = self.envs[0].action_space
    if isinstance(action_space, gym.spaces.Tuple):
        assert (
            len(action_space.spaces) == 1
        ), f"sb3 supports a single action space, this env contains multiple spaces {action_space}"
```

This prevents using tuple action spaces with multiple components, as the CleanRL implementation expects a single continuous action space.

**Sources:** [godot_rl/wrappers/clean_rl_wrapper.py:29-35]()

## Differences from Other Frameworks

### Comparison with Stable Baselines3

| Feature | CleanRL | Stable Baselines3 |
|---------|---------|-------------------|
| Wrapper Class | `CleanRLGodotEnv` | `StableBaselinesGodotEnv` |
| API Style | Manual parallelization | VecEnv abstraction |
| Implementation | Single file, transparent | Modular, abstracted |
| Observation Format | Flattened numpy arrays | Dict or flat |
| Customization | Direct code editing | Callbacks and configs |
| Checkpoint Format | PyTorch state dict | .zip with metadata |

### Comparison with RLlib

| Feature | CleanRL | RLlib |
|---------|---------|-------|
| Installation | No conflicts | Requires separate venv (gymnasium conflict) |
| Multi-agent | Not directly supported | Native support with PettingZoo |
| Configuration | Command-line arguments | YAML files |
| Distributed Training | Not supported | Native support |
| Complexity | Simple, single-file | Complex, distributed |

**Sources:** [examples/clean_rl_example.py:1-366](), [godot_rl/wrappers/clean_rl_wrapper.py:11-98](), [docs/ADV_STABLE_BASELINES_3.md:1-172](), [docs/ADV_RLLIB.md:1-42]()

---

# Page: Training Statistics and Monitoring

# Training Statistics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/CUSTOM_ENV.md](docs/CUSTOM_ENV.md)
- [docs/EXAMPLE_ENVIRONMENTS.md](docs/EXAMPLE_ENVIRONMENTS.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/TRAINING_STATISTICS.md](docs/TRAINING_STATISTICS.md)
- [docs/all_example_envs.png](docs/all_example_envs.png)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)

</details>



This page explains how to monitor training progress using TensorBoard, including log directory organization, framework-specific logging configurations, and the metrics tracked during training. For details on training with specific frameworks, see [Stable Baselines3 Integration](#5.1), [Ray RLlib Integration](#5.2), [Sample Factory Integration](#5.3), and [CleanRL Integration](#5.4).

## Purpose and Scope

Training reinforcement learning agents requires continuous monitoring of performance metrics, episode statistics, and success rates to evaluate learning progress and diagnose training issues. The Godot RL Agents library integrates with TensorBoard for all supported frameworks, providing a unified interface for visualizing training curves, comparing experiments, and tracking agent performance over time.

Sources: [docs/TRAINING_STATISTICS.md:1-18]()

## TensorBoard Integration Architecture

The system uses TensorBoard as the primary logging backend across all supported RL frameworks. Each framework writes training metrics to a framework-specific subdirectory, which TensorBoard monitors for real-time visualization.

### Logging Flow

```mermaid
graph TB
    subgraph "Training Process"
        SB3["Stable Baselines3<br/>PPO/DQN/SAC/A2C"]
        RLLib["Ray RLLib<br/>PPO/Multi-Agent"]
        SF["Sample Factory<br/>PPO/PBT"]
        CleanRL["CleanRL<br/>PPO/PQN"]
    end
    
    subgraph "Logging Layer"
        SB3Logger["SB3 Logger<br/>TensorboardCallback"]
        RLLibLogger["RLLib Logger<br/>TensorBoardLogger"]
        SFLogger["SF Logger<br/>Built-in TB"]
        CleanRLLogger["CleanRL Logger<br/>SummaryWriter"]
    end
    
    subgraph "File System"
        LogDir["./logs/"]
        SB3Logs["logs/sb3/<br/>experiment_name/"]
        RLLibLogs["logs/rllib/<br/>PPO/<br/>experiment_name/"]
        SFLogs["logs/sf/<br/>experiment_name/"]
        CleanRLLogs["logs/cleanrl/<br/>experiment_name/"]
    end
    
    subgraph "Visualization"
        TensorBoard["TensorBoard<br/>Web Interface<br/>localhost:6006"]
    end
    
    SB3 --> SB3Logger
    RLLib --> RLLibLogger
    SF --> SFLogger
    CleanRL --> CleanRLLogger
    
    SB3Logger --> SB3Logs
    RLLibLogger --> RLLibLogs
    SFLogger --> SFLogs
    CleanRLLogger --> CleanRLLogs
    
    SB3Logs --> LogDir
    RLLibLogs --> LogDir
    SFLogs --> LogDir
    CleanRLLogs --> LogDir
    
    LogDir --> TensorBoard
```

Sources: [docs/TRAINING_STATISTICS.md:1-18](), [setup.cfg:15](), [README.md:99-102]()

## Log Directory Structure

Each RL framework organizes logs in a predictable directory structure under the base `./logs/` directory. The structure varies by framework to accommodate their different organizational conventions.

### Directory Organization by Framework

| Framework | Base Path | Structure | Example Full Path |
|-----------|-----------|-----------|-------------------|
| Stable Baselines3 | `./logs/sb3/` | `sb3/<experiment_name>/` | `./logs/sb3/Experiment_01/` |
| Ray RLLib | `./logs/rllib/` | `rllib/PPO/<experiment_name>/` | `./logs/rllib/PPO/jumper_hard/` |
| Sample Factory | `./logs/sf/` | `sf/<experiment_name>/` | `./logs/sf/MyExperiment_01/` |
| CleanRL | `./logs/cleanrl/` | `cleanrl/<experiment_name>/` | `./logs/cleanrl/Experiment_01/` |

```mermaid
graph TB
    Root["./logs/"]
    
    SB3Dir["sb3/"]
    RLLibDir["rllib/"]
    SFDir["sf/"]
    CleanRLDir["cleanrl/"]
    
    Root --> SB3Dir
    Root --> RLLibDir
    Root --> SFDir
    Root --> CleanRLDir
    
    SB3Exp["experiment_name/"]
    RLLibAlg["PPO/"]
    SFExp["experiment_name/"]
    CleanRLExp["experiment_name/"]
    
    SB3Dir --> SB3Exp
    RLLibDir --> RLLibAlg
    SFDir --> SFExp
    CleanRLDir --> CleanRLExp
    
    RLLibExp["experiment_name/"]
    RLLibAlg --> RLLibExp
    
    SB3Files["events.out.tfevents.*"]
    RLLibFiles["events.out.tfevents.*"]
    SFFiles["events.out.tfevents.*"]
    CleanRLFiles["events.out.tfevents.*"]
    
    SB3Exp --> SB3Files
    RLLibExp --> RLLibFiles
    SFExp --> SFFiles
    CleanRLExp --> CleanRLFiles
```

The directory structure automatically excludes logs from version control via [.gitignore:138]() which contains `logs/`, ensuring training artifacts don't bloat the repository.

Sources: [docs/TRAINING_STATISTICS.md:6-9](), [.gitignore:138]()

## Launching TensorBoard

TensorBoard runs as a separate web server that monitors the log directory for changes and updates visualizations in real-time.

### Basic Launch Command

To monitor all frameworks simultaneously:

```bash
tensorboard --logdir ./logs
```

To monitor a specific framework:

```bash
tensorboard --logdir ./logs/sb3
tensorboard --logdir ./logs/rllib
tensorboard --logdir ./logs/sf
tensorboard --logdir ./logs/cleanrl
```

### Accessing the Dashboard

After launching TensorBoard, open a web browser and navigate to:

```
http://localhost:6006
```

The default port is `6006`, but can be changed using the `--port` argument:

```bash
tensorboard --logdir ./logs --port 8080
```

### Multiple Experiment Comparison

TensorBoard automatically detects multiple experiment directories and provides dropdown menus for comparing runs. When multiple experiments exist under the same framework directory, they appear as separate entries in the visualization interface.

Sources: [docs/TRAINING_STATISTICS.md:5-11]()

## Framework-Specific Logging Configuration

Each framework has different logging behaviors and customization options.

### Stable Baselines3 Logging

Stable Baselines3 uses TensorBoard callbacks for logging. The framework automatically creates logs during training when initialized with a log directory.

**Typical Usage Pattern:**
```bash
python examples/stable_baselines3_example.py \
    --env_path=examples/godot_rl_JumperHard/bin/JumperHard.x86_64 \
    --experiment_name=Experiment_01
```

The `--experiment_name` parameter controls the subdirectory name within `./logs/sb3/`.

**Key Metrics Logged:**
- `rollout/ep_len_mean` - Average episode length
- `rollout/ep_rew_mean` - Average episode reward
- `train/loss` - Policy loss
- `train/learning_rate` - Current learning rate
- `train/entropy_loss` - Entropy loss (for PPO)
- `train/value_loss` - Value function loss

Sources: [README.md:45-48](), [docs/TRAINING_STATISTICS.md:13-17]()

### Ray RLLib Logging

RLLib creates a nested directory structure with the algorithm name as an intermediate directory. The framework uses its native `TensorBoardLogger` class.

**Directory Pattern:**
```
./logs/rllib/[ALGORITHM]/[experiment_name]/
```

**Key Metrics Logged:**
- `episode_reward_mean` - Average reward per episode
- `episode_reward_max` - Maximum episode reward
- `episode_reward_min` - Minimum episode reward
- `episode_len_mean` - Average episode length
- `num_agent_steps_trained` - Total training steps
- `info/learner/default_policy/policy_loss` - Policy loss
- `info/learner/default_policy/vf_loss` - Value function loss

Sources: [docs/TRAINING_STATISTICS.md:9]()

### Sample Factory Logging

Sample Factory has built-in TensorBoard integration and logs extensively during training, including per-worker statistics.

**Key Metrics Logged:**
- `perf/fps` - Frames per second (throughput)
- `perf/sample_throughput` - Samples processed per second
- `reward` - Average episode reward
- `len` - Average episode length
- `policy_loss` - Policy gradient loss
- `value_loss` - Value function loss
- `exploration/entropy` - Policy entropy

Sources: [docs/TRAINING_STATISTICS.md:9]()

### CleanRL Logging

CleanRL uses PyTorch's `SummaryWriter` for TensorBoard logging, providing clean and minimal logging output.

**Key Metrics Logged:**
- `charts/episodic_return` - Total episode return
- `charts/episodic_length` - Episode length
- `charts/learning_rate` - Current learning rate
- `losses/policy_loss` - Policy loss
- `losses/value_loss` - Value function loss
- `losses/entropy` - Entropy loss
- `charts/SPS` - Steps per second

Sources: [docs/TRAINING_STATISTICS.md:9]()

## Customizing Log Directories and Experiment Names

Training scripts support command-line arguments for customizing log locations and experiment identification.

### Configuration Parameters

```mermaid
graph LR
    CLI["Command Line Arguments"]
    
    ExpName["--experiment_name"]
    ExpDir["--experiment_dir"]
    
    CLI --> ExpName
    CLI --> ExpDir
    
    DefaultName["Default:<br/>auto-generated"]
    DefaultDir["Default:<br/>./logs/[framework]/"]
    
    ExpName --> DefaultName
    ExpDir --> DefaultDir
    
    CustomDir["Custom Directory<br/>e.g., logs/MyDir/"]
    CustomName["Custom Name<br/>e.g., MyExperiment_01"]
    
    ExpDir --> CustomDir
    ExpName --> CustomName
    
    FinalPath["Final Path:<br/>[experiment_dir]/<br/>[framework]/<br/>[experiment_name]/"]
    
    CustomDir --> FinalPath
    CustomName --> FinalPath
```

### Example with Custom Configuration

```bash
python examples/stable_baselines3_example.py \
    --env_path=examples/godot_rl_JumperHard/bin/JumperHard.x86_64 \
    --experiment_name=MyExperiment_01 \
    --experiment_dir=logs/MyDir
```

This creates logs at: `./logs/MyDir/sb3/MyExperiment_01/`

Sources: [docs/TRAINING_STATISTICS.md:13-17](), [README.md:45-48]()

## Monitoring Workflow

The typical workflow for monitoring training involves launching both the training process and TensorBoard simultaneously.

```mermaid
sequenceDiagram
    participant User
    participant Terminal1["Terminal 1<br/>(Training)"]
    participant Terminal2["Terminal 2<br/>(TensorBoard)"]
    participant FS["File System<br/>./logs/"]
    participant Browser["Web Browser<br/>localhost:6006"]
    
    User->>Terminal1: Launch training script
    Note over Terminal1: python examples/stable_baselines3_example.py<br/>--experiment_name=Exp_01
    
    Terminal1->>FS: Create log directory
    Terminal1->>FS: Write initial events
    
    User->>Terminal2: Launch TensorBoard
    Note over Terminal2: tensorboard --logdir ./logs/sb3
    
    Terminal2->>FS: Monitor for changes
    Terminal2->>Browser: Serve dashboard
    
    User->>Browser: Open localhost:6006
    Browser->>Terminal2: Request metrics
    Terminal2->>FS: Read event files
    FS-->>Terminal2: Event data
    Terminal2-->>Browser: Render graphs
    
    loop Training Loop
        Terminal1->>FS: Write new metrics
        Terminal2->>FS: Poll for updates
        FS-->>Terminal2: New data
        Terminal2->>Browser: Update graphs
        Browser-->>User: Live visualization
    end
    
    Note over User: Monitor loss curves,<br/>rewards, episode length
```

Sources: [docs/TRAINING_STATISTICS.md:1-18]()

## Common Training Metrics

All frameworks log a core set of metrics that are essential for monitoring training progress.

### Universal Metrics Across Frameworks

| Metric Category | Metric Name | Description | Typical Range |
|----------------|-------------|-------------|---------------|
| **Episode Statistics** | Episode Reward | Total reward accumulated in episode | Environment-dependent |
| | Episode Length | Number of steps per episode | 1 to max_steps |
| **Training Performance** | Loss | Policy gradient loss | Decreases over time |
| | Value Loss | Value function approximation error | Decreases over time |
| | Learning Rate | Current optimizer learning rate | Typically 1e-5 to 1e-3 |
| **Exploration** | Entropy | Policy entropy (action distribution) | Higher = more exploration |
| **Throughput** | FPS/SPS | Frames/Steps per second | Hardware-dependent |
| | Total Timesteps | Cumulative environment steps | 0 to training_timesteps |

### Success Rate Tracking

Some environments provide success rate metrics through the `info` dictionary returned by the environment. This is particularly common in goal-based tasks.

**Example info dictionary structure:**
```python
info = {
    "is_success": True,  # Boolean indicating episode success
    "TimeLimit.truncated": False  # Episode truncation flag
}
```

When success information is available, frameworks log:
- `rollout/success_rate` (Stable Baselines3)
- `episode_success_rate` (RLLib)

Sources: [README.md:1-195](), [docs/CUSTOM_ENV.md:1-247]()

## TensorBoard Dashboard Sections

The TensorBoard interface organizes metrics into several sections:

### Scalars Section

The primary section for viewing training curves. Common views include:

**Smoothing**: Adjust the smoothing slider (0.0 to 1.0) to reduce noise in curves
**Multiple Runs**: Select multiple experiments to overlay and compare
**X-axis Options**: View metrics against wall time, relative time, or step count

### Distributions and Histograms

Some frameworks log weight and gradient distributions:
- Layer activation distributions
- Gradient magnitudes
- Action distributions

### HParams

If hyperparameter tuning is used (e.g., with Optuna), this section displays hyperparameter configurations and their corresponding performance metrics.

### Time Series

View metrics over wall-clock time to assess training efficiency and identify performance bottlenecks.

Sources: [docs/TRAINING_STATISTICS.md:1-18]()

## Debugging Training Issues with Logs

TensorBoard logs help diagnose common training problems:

### Issue Detection Patterns

| Problem | Symptom in Logs | Likely Cause |
|---------|-----------------|--------------|
| **No Learning** | Flat reward curve | Learning rate too low, reward signal too sparse |
| **Unstable Training** | Oscillating loss and rewards | Learning rate too high, batch size too small |
| **Overfitting** | Increasing training reward, decreasing validation | No validation set, insufficient exploration |
| **Collapse** | Sudden drop in reward and high entropy loss | Policy collapse, numerical instability |
| **Slow Convergence** | Very gradual improvement | Learning rate too low, insufficient exploration |

### Entropy Monitoring

Entropy should generally decrease over training but not collapse to zero:
- **High entropy** (close to action space maximum): Agent is exploring randomly
- **Medium entropy**: Healthy exploration-exploitation balance
- **Near-zero entropy**: Agent may have converged or collapsed to deterministic policy

Sources: [README.md:167-170]()

## Integration with Development Workflow

The logging system integrates with the broader development and testing infrastructure.

### Continuous Integration Exclusions

Training logs are excluded from version control and CI artifacts to prevent bloat. The [.gitignore:138]() file excludes the `logs/` directory entirely.

### Testing and Benchmarking

The test suite validates logging functionality but does not commit generated logs. Performance benchmarks measure training throughput (interactions per second) which is logged to TensorBoard during benchmark runs.

Sources: [.gitignore:138](), [Makefile:14-15]()

## Multi-Agent Logging Considerations

When training multi-agent environments, different frameworks handle logging differently:

### RLLib Multi-Agent Logging

RLLib creates separate log entries for each policy:
```
info/learner/policy_0/policy_loss
info/learner/policy_1/policy_loss
```

### Stable Baselines3 Multi-Agent

When using multi-agent wrappers, metrics are typically aggregated across agents, with individual agent statistics available through custom callbacks.

Sources: [README.md:9-13]()

## Summary

TensorBoard integration provides comprehensive monitoring capabilities across all supported RL frameworks in Godot RL Agents. Key points:

1. **Unified Logging**: All frameworks write to `./logs/[framework]/` directories
2. **Real-time Monitoring**: TensorBoard provides live visualization at `localhost:6006`
3. **Framework-Specific**: Each framework has different logging granularity and organization
4. **Customizable**: Use `--experiment_name` and `--experiment_dir` for organization
5. **Essential Metrics**: Episode reward, loss, entropy, and throughput are universally logged

For framework-specific training workflows, refer to [Stable Baselines3 Integration](#5.1), [Ray RLlib Integration](#5.2), [Sample Factory Integration](#5.3), and [CleanRL Integration](#5.4).

Sources: [docs/TRAINING_STATISTICS.md:1-18](), [README.md:1-195](), [setup.cfg:15]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/IMITATION_LEARNING.md](docs/IMITATION_LEARNING.md)
- [docs/TRAINING_MULTIPLE_POLICIES.md](docs/TRAINING_MULTIPLE_POLICIES.md)
- [examples/sb3_imitation.py](examples/sb3_imitation.py)
- [godot_rl/wrappers/sbg_single_obs_wrapper.py](godot_rl/wrappers/sbg_single_obs_wrapper.py)

</details>



## Purpose and Scope

This document covers specialized training techniques and advanced system capabilities that extend beyond basic reinforcement learning workflows. These features enable learning from demonstrations, multi-agent coordination, automated hyperparameter optimization, and production deployment through model export.

For basic RL framework training workflows, see [Training with RL Frameworks](#5). For custom environment creation, see [Creating Custom Environments](#4). For core communication architecture, see [Core Architecture](#2).

## Overview

The Godot RL Agents system provides four categories of advanced features:

1. **Imitation Learning** ([6.1](#6.1)) - Train agents from expert demonstrations using Behavioral Cloning (BC) and Generative Adversarial Imitation Learning (GAIL)
2. **Multi-Agent/Multi-Policy Training** ([6.2](#6.2)) - Coordinate multiple agents with different policies and observation/action spaces
3. **Hyperparameter Tuning** ([6.3](#6.3)) - Automated hyperparameter search using Optuna integration
4. **ONNX Export** ([6.4](#6.4)) - Deploy trained models for local inference within Godot without Python dependencies

These features leverage the core `GodotEnv` communication layer while adding specialized wrapper classes, training scripts, and export utilities.

Sources: [examples/sb3_imitation.py](), [docs/IMITATION_LEARNING.md](), [docs/TRAINING_MULTIPLE_POLICIES.md]()

## Advanced Features Architecture

```mermaid
graph TB
    subgraph "Core Communication Layer"
        GodotEnv["GodotEnv<br/>godot_rl/core/godot_env.py"]
        ActionProcessor["ActionSpaceProcessor<br/>godot_rl/core/godot_env.py"]
    end
    
    subgraph "Standard Framework Wrappers"
        SB3Wrapper["StableBaselinesGodotEnv<br/>stable_baselines_wrapper.py"]
        RayWrapper["RayVectorGodotEnv<br/>ray_wrapper.py"]
        SFWrapper["SampleFactoryEnvWrapper<br/>sample_factory_wrapper.py"]
        CleanRLWrapper["CleanRLGodotEnv<br/>clean_rl_wrapper.py"]
    end
    
    subgraph "Advanced Feature Extensions"
        subgraph "Imitation Learning"
            SBGSingleObs["SBGSingleObsEnv<br/>sbg_single_obs_wrapper.py<br/>Wraps StableBaselinesGodotEnv"]
            ImitationLib["imitation library<br/>BC, GAIL, DAgger"]
            SB3Imitation["sb3_imitation.py<br/>Training Script"]
        end
        
        subgraph "Multi-Agent/Multi-Policy"
            PZWrapper["PettingZooWrapper<br/>petting_zoo_wrapper.py<br/>Multi-agent API"]
            RLLibMulti["rllib_example.py<br/>env_is_multiagent flag"]
            RLLibConfig["rllib_config.yaml<br/>Policy mapping config"]
        end
        
        subgraph "Hyperparameter Tuning"
            OptunaHP["HP Tuning Script<br/>hp_tuning_example.py"]
            OptunaLib["Optuna library<br/>Trial pruning"]
        end
        
        subgraph "Model Export"
            ONNXExport["stable_baselines_export.py<br/>export_model_as_onnx()"]
            ONNXVerify["verify_onnx_export()<br/>Correctness validation"]
        end
    end
    
    subgraph "Godot Engine Side"
        DemoRecorder["AIController Demo Recorder<br/>Record Expert Demos mode"]
        PolicyName["AIController.policy_name<br/>Multi-policy assignment"]
        SyncONNX["Sync Node ONNX Inference<br/>onnx_model_path property"]
    end
    
    GodotEnv --> SB3Wrapper
    GodotEnv --> RayWrapper
    GodotEnv --> SFWrapper
    GodotEnv --> CleanRLWrapper
    
    SB3Wrapper --> SBGSingleObs
    SBGSingleObs --> ImitationLib
    ImitationLib --> SB3Imitation
    
    RayWrapper --> PZWrapper
    PZWrapper --> RLLibMulti
    RLLibConfig --> RLLibMulti
    
    SB3Wrapper --> OptunaHP
    OptunaLib --> OptunaHP
    
    SB3Wrapper --> ONNXExport
    CleanRLWrapper --> ONNXExport
    ONNXExport --> ONNXVerify
    ONNXVerify --> SyncONNX
    
    DemoRecorder -.->|demo.json files| SB3Imitation
    PolicyName -.->|Configures| RLLibMulti
    
    style GodotEnv fill:#f9f9f9,stroke:#333,stroke-width:3px
    style SBGSingleObs fill:#ffe6e6,stroke:#333,stroke-width:2px
    style PZWrapper fill:#ffe6e6,stroke:#333,stroke-width:2px
    style ONNXExport fill:#e6ffe6,stroke:#333,stroke-width:2px
    style OptunaHP fill:#e6f3ff,stroke:#333,stroke-width:2px
```

**Architecture Diagram: Advanced Features Integration**

This diagram illustrates how advanced features build upon the core framework wrappers. Each feature category introduces specialized components:

- **Imitation Learning**: Uses `SBGSingleObsEnv` wrapper [godot_rl/wrappers/sbg_single_obs_wrapper.py:12-34]() to adapt multi-observation dictionary spaces to single observation spaces required by the `imitation` library
- **Multi-Agent/Multi-Policy**: Leverages `PettingZooWrapper` for multi-agent API and RLlib's policy mapping configuration via `rllib_config.yaml`
- **Hyperparameter Tuning**: Integrates Optuna with Stable Baselines 3 training loops for automated parameter search
- **ONNX Export**: Converts trained models using `stable_baselines_export.py` for deployment to Godot's ONNX inference mode

Sources: [godot_rl/wrappers/sbg_single_obs_wrapper.py:12-34](), [examples/sb3_imitation.py:1-249](), [docs/TRAINING_MULTIPLE_POLICIES.md:1-60]()

## Imitation Learning Pipeline

```mermaid
sequenceDiagram
    participant User as "User<br/>(Demo Recording)"
    participant Godot as "Godot AIController<br/>Record Expert Demos Mode"
    participant DemoFile as "demo.json<br/>Trajectory File"
    participant Script as "sb3_imitation.py<br/>Training Script"
    participant SBGWrapper as "SBGSingleObsEnv<br/>Wrapper"
    participant ImitLib as "imitation library<br/>BC/GAIL Trainers"
    participant Policy as "PPO Policy<br/>learner.policy"
    participant Export as "stable_baselines_export.py<br/>ONNX Export"
    
    Note over User,Godot: Phase 1: Demo Recording
    User->>Godot: Play game with keyboard input
    Godot->>Godot: set_action(null) called<br/>Uses Input.is_action_pressed()
    Godot->>Godot: get_action() returns current action
    Godot->>DemoFile: Save obs/action pairs<br/>JSON format
    
    Note over Script,Export: Phase 2: Training Setup
    Script->>DemoFile: Load trajectories
    DemoFile-->>Script: List of Trajectory objects<br/>obs, acts, terminal flag
    Script->>SBGWrapper: Create env wrapper<br/>obs_key="obs"
    SBGWrapper->>SBGWrapper: observation_space property<br/>Returns single obs space
    Script->>Policy: Initialize PPO policy<br/>MlpPolicy
    
    Note over Script,Policy: Phase 3: Behavioral Cloning (Optional)
    Script->>ImitLib: bc.BC(demonstrations=trajectories)
    ImitLib->>Policy: train(n_epochs=bc_epochs)
    Policy-->>ImitLib: Pre-trained policy weights
    
    Note over Script,Policy: Phase 4: GAIL Training (Optional)
    Script->>ImitLib: GAIL(demonstrations, gen_algo=learner)
    loop GAIL Training Loop
        ImitLib->>SBGWrapper: Collect rollouts
        SBGWrapper-->>ImitLib: obs, rewards, dones
        ImitLib->>Policy: Update discriminator & generator
    end
    
    Note over Script,Policy: Phase 5: RL Fine-tuning (Optional)
    Script->>Policy: learner.learn(rl_timesteps)
    Policy->>SBGWrapper: Interact with environment
    SBGWrapper-->>Policy: Standard PPO training
    
    Note over Script,Export: Phase 6: Export
    Script->>Export: export_model_as_onnx(learner, path)
    Export-->>Script: model.onnx file
```

**Imitation Learning Training Pipeline**

The imitation learning workflow consists of six phases:

1. **Demo Recording**: AIController configured with `Control Mode = "Record Expert Demos"` records human gameplay. When `set_action()` is called with `null`, it reads keyboard input via `Input.is_action_pressed()`. The `get_action()` method returns the current action state for recording [docs/IMITATION_LEARNING.md:89-111]()

2. **Training Setup**: `sb3_imitation.py` loads trajectories from JSON files and wraps the environment with `SBGSingleObsEnv`, which extracts a single observation key from the dictionary space [godot_rl/wrappers/sbg_single_obs_wrapper.py:32-33]()

3. **Behavioral Cloning**: Optional pre-training phase where the policy learns to directly mimic expert actions using `bc.BC()` [examples/sb3_imitation.py:185-197]()

4. **GAIL Training**: Optional adversarial training where a discriminator distinguishes expert from policy trajectories, rewarding the policy for expert-like behavior [examples/sb3_imitation.py:199-218]()

5. **RL Fine-tuning**: Optional standard RL training after imitation learning to further optimize the policy [examples/sb3_imitation.py:220-222]()

6. **Export**: Final model exported to ONNX format for deployment [examples/sb3_imitation.py:106-112]()

Sources: [examples/sb3_imitation.py:1-249](), [docs/IMITATION_LEARNING.md:19-255](), [godot_rl/wrappers/sbg_single_obs_wrapper.py:12-34]()

## Multi-Agent Training Modes

The system supports two distinct multi-agent training paradigms with different episode management behaviors:

### Vectorized Single-Policy Mode (`env_is_multiagent: false`)

| Aspect | Behavior |
|--------|----------|
| Episode Management | Independent per agent |
| Action Delivery | Continuous, even after agent-specific `done=true` |
| Reset Handling | Automatic in Godot (must implement reset logic in `AIController`) |
| Policy Assignment | Single shared policy for all agents |
| Framework Support | Stable Baselines 3, Sample Factory, CleanRL |
| Use Case | Homogeneous agents with identical obs/action spaces |

### Multi-Policy Mode (`env_is_multiagent: true`)

| Aspect | Behavior |
|--------|----------|
| Episode Management | Synchronized across all agents |
| Action Delivery | Zero actions sent to agents with `done=true` until all done |
| Reset Handling | Global reset signal when all agents reach `done=true` |
| Policy Assignment | Different policies per agent via `AIController.policy_name` |
| Framework Support | RLlib (via PettingZoo wrapper) |
| Use Case | Heterogeneous agents with different obs/action spaces |

**Critical Difference**: In multi-policy mode, agents that finish early receive zero-valued actions until the episode completes for all agents. This can cause inactive behavior if zero actions have specific effects in the environment [docs/TRAINING_MULTIPLE_POLICIES.md:29-36]().

Sources: [docs/TRAINING_MULTIPLE_POLICIES.md:1-60]()

## Multi-Policy Configuration Flow

```mermaid
graph LR
    subgraph "Godot Configuration"
        AI1["AIController1<br/>policy_name: 'seeker'<br/>obs: Box(5)<br/>action: Discrete(4)"]
        AI2["AIController2<br/>policy_name: 'seeker'<br/>obs: Box(5)<br/>action: Discrete(4)"]
        AI3["AIController3<br/>policy_name: 'hider'<br/>obs: Box(8)<br/>action: Continuous(2)"]
        
        Sync["Sync Node<br/>Aggregates all AIControllers"]
        
        AI1 --> Sync
        AI2 --> Sync
        AI3 --> Sync
    end
    
    subgraph "Python Configuration"
        Config["rllib_config.yaml<br/>env_is_multiagent: true"]
        RLLibScript["rllib_example.py<br/>--config_file rllib_config.yaml"]
        
        Config --> RLLibScript
    end
    
    subgraph "RLlib Policy Mapping"
        RayWrapper["RayVectorGodotEnv<br/>ray_wrapper.py"]
        PZWrapper["PettingZooWrapper<br/>petting_zoo_wrapper.py"]
        
        PolicySeeker["Policy: 'seeker'<br/>observation_space: Box(5)<br/>action_space: Discrete(4)<br/>Used by: agent_0, agent_1"]
        PolicyHider["Policy: 'hider'<br/>observation_space: Box(8)<br/>action_space: Continuous(2)<br/>Used by: agent_2"]
        
        RLLibScript --> RayWrapper
        RayWrapper --> PZWrapper
        
        PZWrapper --> PolicySeeker
        PZWrapper --> PolicyHider
    end
    
    Sync <-.->|"TCP Socket<br/>JSON protocol"| RayWrapper
    
    PolicySeeker -.->|"Actions for seeker agents"| AI1
    PolicySeeker -.->|"Actions for seeker agents"| AI2
    PolicyHider -.->|"Actions for hider agent"| AI3
    
    style Config fill:#fff5e6,stroke:#333,stroke-width:2px
    style PZWrapper fill:#ffe6e6,stroke:#333,stroke-width:2px
    style Sync fill:#e6f3ff,stroke:#333,stroke-width:2px
```

**Multi-Policy Configuration and Mapping**

The multi-policy training flow involves three configuration points:

1. **Godot AIController Setup**: Each `AIController` node has a `policy_name` property that determines which policy it uses. All agents with the same `policy_name` must have identical observation and action spaces [docs/TRAINING_MULTIPLE_POLICIES.md:39-47]()

2. **Python Configuration**: The `rllib_config.yaml` file sets `env_is_multiagent: true` to enable multi-policy mode [docs/TRAINING_MULTIPLE_POLICIES.md:21]()

3. **RLlib Policy Mapping**: The `PettingZooWrapper` automatically creates separate policies for each unique `policy_name` found in the environment. RLlib maintains distinct neural network weights and training statistics for each policy

**Important Constraint**: All AIControllers with the same `policy_name` must define identical observation and action spaces. Mismatches will cause runtime errors during training [docs/TRAINING_MULTIPLE_POLICIES.md:46-47]().

Sources: [docs/TRAINING_MULTIPLE_POLICIES.md:29-47]()

## SBGSingleObsEnv Wrapper

The `SBGSingleObsEnv` class provides compatibility between Godot environments with dictionary observation spaces and the `imitation` library, which expects single observation spaces:

```mermaid
graph TB
    subgraph "Standard Stable Baselines Wrapper"
        SBWrapper["StableBaselinesGodotEnv<br/>observation_space: Dict"]
        DictObs["Observation Dict<br/>{<br/>'obs': Box(10),<br/>'sensor_2d': Box(84,84,3)<br/>}"]
        
        SBWrapper --> DictObs
    end
    
    subgraph "Single Obs Wrapper"
        SBGSingle["SBGSingleObsEnv<br/>obs_key parameter"]
        ExtractLogic["Extract Logic<br/>obs[self.obs_key]"]
        SingleObs["Single Observation<br/>Box(10)<br/>(Only 'obs' key)"]
        TerminalObs["Terminal Observation Handling<br/>info['terminal_observation']"]
        
        SBGSingle --> ExtractLogic
        ExtractLogic --> SingleObs
        ExtractLogic --> TerminalObs
    end
    
    subgraph "Imitation Library"
        BCTrainer["bc.BC()<br/>Behavioral Cloning"]
        GAILTrainer["GAIL()<br/>Generative Adversarial IL"]
        ReqSingleSpace["Requires:<br/>Single observation space"]
        
        BCTrainer --> ReqSingleSpace
        GAILTrainer --> ReqSingleSpace
    end
    
    DictObs --> SBGSingle
    SingleObs --> BCTrainer
    SingleObs --> GAILTrainer
    TerminalObs -.->|"Required by<br/>imitation library"| BCTrainer
    TerminalObs -.->|"Required by<br/>imitation library"| GAILTrainer
    
    style SBGSingle fill:#ffe6e6,stroke:#333,stroke-width:2px
    style ReqSingleSpace fill:#fff9e6,stroke:#333,stroke-width:2px
```

**SBGSingleObsEnv Observation Space Extraction**

The wrapper implements three key modifications:

1. **Observation Space Property**: Overrides the `observation_space` property to return only the specified observation key instead of the full dictionary [godot_rl/wrappers/sbg_single_obs_wrapper.py:31-33]()

2. **Step Method**: Extracts the specified observation key from the dictionary and adds `terminal_observation` to the info dict (required by the imitation library) [godot_rl/wrappers/sbg_single_obs_wrapper.py:17-25]()

3. **Reset Method**: Extracts the specified observation key from the reset dictionary [godot_rl/wrappers/sbg_single_obs_wrapper.py:27-29]()

**Usage**: Instantiated with `obs_key` parameter: `SBGSingleObsEnv(obs_key="obs", env_path=path, ...)` [examples/sb3_imitation.py:149-156]()

Sources: [godot_rl/wrappers/sbg_single_obs_wrapper.py:1-34](), [examples/sb3_imitation.py:149-156]()

## Advanced Training Script Parameters

### Imitation Learning Script (`sb3_imitation.py`)

| Parameter | Type | Purpose |
|-----------|------|---------|
| `--demo_files` | List[str] | Paths to one or more demo.json files with expert trajectories |
| `--bc_epochs` | int | Number of epochs for Behavioral Cloning pre-training (default: 0) |
| `--gail_timesteps` | int | Timesteps for GAIL adversarial training (default: 0) |
| `--rl_timesteps` | int | Additional timesteps for standard RL after IL (default: 0) |
| `--eval_episode_count` | int | Number of episodes to evaluate after training (default: 0) |
| `--onnx_export_path` | str | Path for ONNX model export (optional) |
| `--save_model_path` | str | Path for saving trained model as .zip (optional) |
| `--experiment_name` | str | Name for TensorBoard logging directory |

**Training Pipeline**: The script supports three sequential training phases: `bc_epochs` → `gail_timesteps` → `rl_timesteps`. Each phase is optional and builds upon the previous [examples/sb3_imitation.py:76-94]()

### Multi-Policy RLlib Script (`rllib_example.py`)

| Parameter | Type | Purpose |
|-----------|------|---------|
| `--config_file` | str | Path to YAML config file (default: rllib_config.yaml) |
| `--experiment_dir` | str | Directory for logs, checkpoints, ONNX exports (default: auto-generated) |
| `--restore` | str | Path to checkpoint for resuming training |

**Configuration File** (`rllib_config.yaml`):

| Key | Type | Purpose |
|-----|------|---------|
| `env_is_multiagent` | bool | Enable multi-policy mode with synchronized episodes |
| `env_path` | str | Path to exported Godot executable |
| `stop` | dict | Training stop criteria (time_total_s, timesteps_total, etc.) |
| `num_workers` | int | Number of parallel rollout workers |
| `num_envs_per_worker` | int | Environments per worker |

Sources: [examples/sb3_imitation.py:20-100](), [docs/TRAINING_MULTIPLE_POLICIES.md:15-59]()

## Feature Compatibility Matrix

| Feature | Stable Baselines 3 | Ray RLlib | Sample Factory | CleanRL |
|---------|-------------------|-----------|----------------|---------|
| **Imitation Learning (BC/GAIL)** | ✅ Full support via `imitation` library | ❌ Not supported | ❌ Not supported | ❌ Not supported |
| **Multi-Agent Single Policy** | ✅ Via vectorized env | ✅ Basic support | ✅ Via batched workers | ✅ Via parallel envs |
| **Multi-Agent Multi-Policy** | ❌ Not supported | ✅ Via PettingZoo wrapper | ❌ Not supported | ❌ Not supported |
| **Hyperparameter Tuning** | ✅ Via Optuna integration | ✅ Via Ray Tune | ⚠️ Limited | ❌ Manual only |
| **ONNX Export** | ✅ Full support | ⚠️ Limited | ❌ Not supported | ✅ Full support |
| **Demo Recording** | ✅ Via AIController | ✅ Via AIController | ✅ Via AIController | ✅ Via AIController |

**Legend**: ✅ Full support, ⚠️ Partial/limited support, ❌ Not supported

**Key Constraints**:
- Imitation learning requires `SBGSingleObsEnv` wrapper, limiting it to environments with single observation spaces or dict spaces where one key can be extracted
- Multi-policy training requires RLlib and the `env_is_multiagent: true` configuration
- ONNX export is most mature for Stable Baselines 3 and CleanRL frameworks

Sources: [examples/sb3_imitation.py](), [docs/TRAINING_MULTIPLE_POLICIES.md](), [docs/IMITATION_LEARNING.md]()

---

# Page: Imitation Learning

# Imitation Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/IMITATION_LEARNING.md](docs/IMITATION_LEARNING.md)
- [examples/sb3_imitation.py](examples/sb3_imitation.py)
- [godot_rl/wrappers/sbg_single_obs_wrapper.py](godot_rl/wrappers/sbg_single_obs_wrapper.py)

</details>



This document covers the imitation learning capabilities within Godot RL Agents. Imitation learning enables agents to learn from demonstrations provided by humans or other expert systems, which can be particularly useful for complex tasks where designing explicit reward functions is challenging or when faster training is desired.

## 1. Overview and Architecture

Godot RL Agents provides imitation learning functionality through integration with the [imitation](https://github.com/HumanCompatibleAI/imitation) library, supporting two primary algorithms:

1. **Behavioral Cloning (BC)** - A supervised learning approach that directly learns a policy from demonstration data
2. **Generative Adversarial Imitation Learning (GAIL)** - An adversarial method that learns both a policy and a reward function from demonstrations

```mermaid
flowchart TD
    subgraph "Godot Engine"
        DemoRecorder["AIController3D\n(Demo Recording Mode)"]
        DemoFile["JSON Demo Files"]
    end
    
    subgraph "Python Environment"
        Imitation["Imitation Library"]
        
        subgraph "Algorithms"
            BC["BC Trainer"]
            GAIL["GAIL Trainer"]
        end
        
        subgraph "Godot RL Components"
            SBGSingleObsEnv["SBGSingleObsEnv"]
            SB3Integration["SB3 Integration"]
        end
        
        PPO["PPO Algorithm"]
    end
    
    DemoRecorder -->|"Records observations\nand actions"| DemoFile
    DemoFile -->|"Load demonstrations"| Imitation
    Imitation --> BC
    Imitation --> GAIL
    BC -->|"Pre-trained policy"| PPO
    GAIL -->|"Trains"| PPO
    PPO -->|"Uses"| SB3Integration
    SB3Integration -->|"Communicates with"| SBGSingleObsEnv
```

Sources: [examples/sb3_imitation.py:1-248](), [docs/IMITATION_LEARNING.md:1-255]()

## 2. System Components

### 2.1 SBGSingleObsEnv Wrapper

The `SBGSingleObsEnv` is a specialized wrapper that simplifies the observation space for use with imitation learning:

```mermaid
classDiagram
    class StableBaselinesGodotEnv {
        +step(action)
        +reset()
        +observation_space
    }
    
    class SBGSingleObsEnv {
        -obs_key: str
        +step(action)
        +reset()
        +observation_space
    }
    
    StableBaselinesGodotEnv <|-- SBGSingleObsEnv
```

Key features:
- Extracts a single observation from a dictionary of observations
- Adds terminal observation information needed for imitation learning algorithms
- Simplifies integration with policies other than MultiInputPolicy

Sources: [godot_rl/wrappers/sbg_single_obs_wrapper.py:1-34]()

### 2.2 Imitation Learning Workflow

```mermaid
flowchart LR
    subgraph "Demo Recording"
        ConfigAI["Configure AIController3D\nfor demo recording"]
        Record["Record expert\ndemonstrations"]
        SaveDemo["Save demos\nto JSON file"]
    end
    
    subgraph "Training"
        LoadDemo["Load demo file"]
        PreProcess["Process demos\ninto trajectories"]
        TrainBC["Train with BC\n(Optional)"]
        TrainGAIL["Train with GAIL\n(Optional)"]
        TrainRL["Additional RL\ntraining (Optional)"]
        Export["Export to ONNX\n(Optional)"]
    end
    
    subgraph "Deployment"
        UseONNX["Use ONNX model\nin Godot"]
    end
    
    ConfigAI --> Record --> SaveDemo
    SaveDemo --> LoadDemo --> PreProcess
    PreProcess --> TrainBC --> TrainGAIL --> TrainRL --> Export
    Export --> UseONNX
```

Sources: [docs/IMITATION_LEARNING.md:39-183](), [examples/sb3_imitation.py:130-223]()

## 3. Demonstration Recording

To use imitation learning, you first need to record demonstrations using the AIController3D node in Godot:

1. Configure the AIController3D node:
   - Set `Control Mode` to `Record Expert Demos`
   - Set a file path for saving demonstrations
   - Configure a key for removing the last episode (optional)

2. Implement the required methods in your AIController script:
   - `get_action()` - Returns the current action being applied
   - `set_action()` - Sets the action when called without parameters (for human control)

| Method | Purpose | Required Implementation |
|--------|---------|-------------------------|
| `get_action()` | Returns the current action in the format expected by the learning algorithm | Must return an array of values matching the action space definition |
| `set_action(action)` | Applies the action to the controlled entity | Must handle both cases: with action parameter (AI control) and without (human control) |

Sources: [docs/IMITATION_LEARNING.md:40-130]()

## 4. Training with Imitation Learning

The system supports multiple training approaches that can be used independently or combined:

### 4.1 Loading Demonstrations

Demonstrations are loaded from JSON files and converted to trajectory objects compatible with the imitation library:

```python
trajectories = []
for file_path in args.demo_files:
    with open(file_path, "r") as file:
        data = json.load(file)

    for traj in data:
        trajectories.append(
            imitation.data.rollout.types.Trajectory(
                obs=np.array(traj[0]),
                acts=np.array(traj[1]),
                infos=None,
                terminal=True,
            )
        )
```

Sources: [examples/sb3_imitation.py:130-147]()

### 4.2 Behavioral Cloning (BC)

BC is a supervised learning approach that directly learns a policy from demonstrations:

```mermaid
flowchart TD
    Demos["Expert Demonstrations"]
    BCTrainer["BC Trainer"]
    Policy["Policy Network"]
    
    Demos -->|"Training data"| BCTrainer
    BCTrainer -->|"Direct supervised learning"| Policy
```

Key parameters:
- `bc_epochs`: Number of training epochs

Sources: [examples/sb3_imitation.py:185-197]()

### 4.3 Generative Adversarial Imitation Learning (GAIL)

GAIL uses an adversarial approach to learn both a policy and a reward function:

```mermaid
flowchart TD
    Demos["Expert Demonstrations"]
    RewardNet["Reward Network"]
    GAILTrainer["GAIL Trainer"]
    Policy["Policy Network"]
    
    Demos -->|"Expert behavior"| GAILTrainer
    RewardNet -->|"Learned reward"| GAILTrainer
    GAILTrainer -->|"Updates"| Policy
    GAILTrainer -->|"Updates"| RewardNet
```

Key parameters:
- `gail_timesteps`: Number of training timesteps
- `demo_batch_size`: Size of demonstration batches
- `n_disc_updates_per_round`: Number of discriminator updates per round

Sources: [examples/sb3_imitation.py:199-218]()

### 4.4 Additional RL Training

After imitation learning, the policy can be further trained using traditional RL:

```python
if args.rl_timesteps > 0:
    print("Starting RL Training:")
    learner.learn(args.rl_timesteps, progress_bar=True)
```

Sources: [examples/sb3_imitation.py:220-222]()

## 5. Example Usage

The system provides a complete command-line interface for imitation learning training:

```
python sb3_imitation.py --env_path=<path_to_exported_game> \
                        --demo_files=<path_to_demo1.json> <path_to_demo2.json> \
                        --bc_epochs=100 \
                        --gail_timesteps=250000 \
                        --rl_timesteps=100000 \
                        --eval_episode_count=20 \
                        --n_parallel=5 \
                        --speedup=15 \
                        --onnx_export_path=<path_for_output_model.onnx>
```

Key parameters:
- `env_path`: Path to the exported Godot environment
- `demo_files`: One or more demonstration files
- `bc_epochs`: Number of BC training epochs (optional)
- `gail_timesteps`: Number of GAIL training timesteps (optional)
- `rl_timesteps`: Number of additional RL training timesteps (optional)
- `eval_episode_count`: Number of evaluation episodes
- `n_parallel`: Number of parallel environments
- `speedup`: Speedup factor for training
- `onnx_export_path`: Path for exporting the trained model to ONNX

Sources: [examples/sb3_imitation.py:20-100](), [docs/IMITATION_LEARNING.md:219-254]()

## 6. Implementation Details

### 6.1 Training Process

The complete training process implemented in `sb3_imitation.py` follows this sequence:

1. Load demonstrations from JSON files
2. Create environment using `SBGSingleObsEnv` wrapper
3. Initialize PPO algorithm with appropriate hyperparameters
4. If `bc_epochs > 0`, perform Behavioral Cloning
5. If `gail_timesteps > 0`, perform GAIL training
6. If `rl_timesteps > 0`, perform additional RL training
7. Evaluate the trained policy (if `eval_episode_count > 0`)
8. Export the model to ONNX format (if `onnx_export_path` is provided)
9. Save the model (if `save_model_path` is provided)

Sources: [examples/sb3_imitation.py:130-247]()

### 6.2 Hyperparameters

The default hyperparameters in the imitation learning implementation are:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `batch_size` | 256 | Batch size for PPO training |
| `ent_coef` | 0.007 | Entropy coefficient for PPO |
| `learning_rate` | 0.0002 | Learning rate for PPO |
| `n_steps` | 64 | Number of steps per update for PPO |
| `target_kl` | 0.02 | Target KL divergence for PPO |
| `n_epochs` | 5 | Number of epochs per update for PPO |
| `demo_batch_size` | 256 | Batch size for GAIL demonstrations |
| `n_disc_updates_per_round` | 16 | Number of discriminator updates per round in GAIL |

These hyperparameters can be adjusted for optimal performance depending on the specific environment and task.

Sources: [examples/sb3_imitation.py:167-182](), [examples/sb3_imitation.py:206-216]()

## 7. Common Use Cases and Limitations

### Use Cases:
- Complex tasks where designing reward functions is difficult
- Tasks where expert demonstrations can accelerate learning
- Environments with sparse rewards where pure RL might struggle

### Limitations:
- Quality of learning depends on the quality of demonstrations
- May require a significant number of demonstrations for complex tasks
- BC can overfit to the demonstrations and not generalize well
- GAIL can be unstable during training

Sources: [docs/IMITATION_LEARNING.md:232-240]()

For more information on deploying trained models, see [ONNX Export and Model Deployment](#5.2).

---

# Page: Multi-Agent and Multi-Policy Training

# Multi-Agent and Multi-Policy Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRAINING_MULTIPLE_POLICIES.md](docs/TRAINING_MULTIPLE_POLICIES.md)
- [examples/rllib_config.yaml](examples/rllib_config.yaml)
- [examples/rllib_example.py](examples/rllib_example.py)
- [godot_rl/wrappers/petting_zoo_wrapper.py](godot_rl/wrappers/petting_zoo_wrapper.py)

</details>



This page covers training multiple agents with different policies in Godot RL Agents. Multi-policy training allows different agents to be controlled by separate neural networks, enabling heterogeneous agent behaviors and specialized roles. The system supports both shared policy training (all agents use one policy) and multi-policy training (agents use different policies based on their policy name).

## Overview

Multi-policy training in Godot RL Agents is implemented through:

1. **Policy naming**: Each `AIController` node can be assigned a policy name in the Godot editor
2. **The `env_is_multiagent` flag**: Controls episode synchronization behavior
3. **PettingZoo integration**: Provides a standardized multi-agent interface for RLlib
4. **Ray RLlib support**: The primary framework supporting multi-policy training

### Multi-Policy vs Shared Policy Training

| Training Mode | Description | Use Case | Framework Support |
|--------------|-------------|----------|-------------------|
| **Shared Policy** | All agents controlled by a single policy network | Homogeneous agents with identical capabilities | SB3, RLlib, Sample Factory, CleanRL |
| **Multi-Policy** | Different agents controlled by separate policy networks | Heterogeneous agents with different roles or capabilities | RLlib only |

Title: Multi-Policy Training Architecture

```mermaid
graph TB
    subgraph Godot["Godot Engine"]
        AI1["AIController<br/>policy_name='predator'"]
        AI2["AIController<br/>policy_name='predator'"]
        AI3["AIController<br/>policy_name='prey'"]
        SyncNode["Sync Node"]
    end
    
    subgraph Python["Python Training"]
        GodotEnv["GodotEnv<br/>agent_policy_names"]
        PZWrapper["GDRLPettingZooEnv<br/>agent_policy_names"]
        RLlibPZ["ParallelPettingZooEnv"]
        
        subgraph Policies["RLlib Policy Set"]
            PredatorPolicy["predator PolicySpec"]
            PreyPolicy["prey PolicySpec"]
        end
        
        PolicyMapping["policy_mapping_fn<br/>agent_id → policy_name"]
    end
    
    AI1 --> SyncNode
    AI2 --> SyncNode
    AI3 --> SyncNode
    
    SyncNode <--> GodotEnv
    GodotEnv --> PZWrapper
    PZWrapper --> RLlibPZ
    RLlibPZ --> PolicyMapping
    
    PolicyMapping --> PredatorPolicy
    PolicyMapping --> PreyPolicy
    
    PredatorPolicy -.controls.-> AI1
    PredatorPolicy -.controls.-> AI2
    PreyPolicy -.controls.-> AI3
```

Sources: [docs/TRAINING_MULTIPLE_POLICIES.md:1-60](), [godot_rl/wrappers/petting_zoo_wrapper.py:26-78](), [examples/rllib_example.py:56-77]()

## Policy Naming Conventions

Policy names are assigned to each `AIController` node in the Godot editor and determine which neural network policy controls that agent during training.

### Setting Policy Names in Godot

Each `AIController` node has a `policy_name` property that can be set in the inspector:

1. Select the `AIController` node in your scene
2. Find the `policy_name` property in the inspector
3. Set it to a descriptive string (e.g., "predator", "prey", "defender")

![Policy Name Property in Godot Inspector](docs/TRAINING_MULTIPLE_POLICIES.md:42)

### Policy Naming Rules

| Rule | Description |
|------|-------------|
| **Identical Spaces** | All agents with the same policy name must have identical observation and action spaces |
| **Case Sensitive** | Policy names are case-sensitive strings |
| **Default Name** | If not set, agents use "shared_policy" as the default |
| **Uniqueness** | Different policies must have different names |

**Important**: Agents assigned to the same policy name will share the same neural network weights during training. This means their observation and action space definitions (returned by `get_obs()` and `get_action_space()`) must be identical.

Sources: [docs/TRAINING_MULTIPLE_POLICIES.md:39-47](), [godot_rl/wrappers/petting_zoo_wrapper.py:65-67]()

## The env_is_multiagent Flag

The `env_is_multiagent` configuration flag fundamentally changes how episodes and agent termination are handled. This flag is set in the RLlib configuration file [examples/rllib_config.yaml:11]().

### Flag Behavior Comparison

Title: Episode Behavior Based on env_is_multiagent Flag

```mermaid
graph TB
    subgraph MultiAgentTrue["env_is_multiagent: true"]
        MT1["Agent 1: done=true"]
        MT2["Agent 2: still active"]
        MT3["Agent 3: still active"]
        MT4["Agent 1 receives<br/>zero actions"]
        MT5["Episode ends when<br/>ALL agents done"]
        
        MT1 --> MT4
        MT2 --> MT5
        MT3 --> MT5
    end
    
    subgraph MultiAgentFalse["env_is_multiagent: false"]
        MF1["Agent 1: done=true"]
        MF2["Agent 2: still active"]
        MF3["Agent 3: still active"]
        MF4["Agent 1 auto-resets<br/>continues receiving actions"]
        MF5["Each agent has<br/>independent episodes"]
        
        MF1 --> MF4
        MF2 --> MF5
        MF3 --> MF5
    end
```

### When env_is_multiagent = true

Behavior when the flag is set to `true` [examples/rllib_config.yaml:3-11]():

- **Synchronized Episodes**: All agents' episodes are synchronized
- **Zero Actions for Done Agents**: Any `AIController` with `done = true` receives actions with zero values until all agents are done
- **Episode End Condition**: The episode ends only when all agents have set `done = true` at least once
- **Reset Signal**: `needs_reset = true` is set for all agents when a new episode begins
- **Environment Wrapper**: Uses `GDRLPettingZooEnv` wrapped by `ParallelPettingZooEnv` [examples/rllib_example.py:46]()

**Use Case**: Environments where all agents must participate in the full episode (e.g., team sports, cooperative tasks).

### When env_is_multiagent = false

Behavior when the flag is set to `false` [examples/rllib_config.yaml:7-10]():

- **Independent Episodes**: Each `AIController` has its own episode lifecycle
- **Auto-Reset**: Agents continue receiving actions after setting `done = true`
- **Vectorized Environment**: Treated as a vectorized single-policy environment
- **Manual Reset Required**: The environment must handle resetting agents in Godot when `done = true`
- **Environment Wrapper**: Uses `RayVectorGodotEnv` [examples/rllib_example.py:48]()

**Use Case**: Environments with a single shared policy or independent agents that reset at different times.

### Episode Management Example

For `env_is_multiagent = true`, you typically need a training manager script in Godot that:

1. Sets all agents' `done` to `true` simultaneously after a fixed number of steps
2. Ignores the `needs_reset = true` signal and manually resets all agents at once
3. Ensures all agents participate in the full episode

Sources: [docs/TRAINING_MULTIPLE_POLICIES.md:29-37](), [examples/rllib_config.yaml:3-11]()

## PettingZoo Integration

The `GDRLPettingZooEnv` class [godot_rl/wrappers/petting_zoo_wrapper.py:26-156]() implements the PettingZoo `ParallelEnv` interface, which is the standard multi-agent environment API used by RLlib.

### PettingZoo Wrapper Architecture

Title: GDRLPettingZooEnv Class Structure

```mermaid
classDiagram
    class ParallelEnv {
        <<interface>>
        +possible_agents
        +agents
        +observation_space(agent)
        +action_space(agent)
        +reset()
        +step(actions)
    }
    
    class GDRLPettingZooEnv {
        +godot_env: GodotEnv
        +possible_agents: List[int]
        +agents: List[int]
        +agent_policy_names: List[str]
        +observation_spaces: Dict
        +action_spaces: Dict
        +__init__(port, show_window, seed, config)
        +observation_space(agent)
        +action_space(agent)
        +reset()
        +step(actions)
        +close()
    }
    
    class GodotEnv {
        +num_envs: int
        +action_spaces: List
        +observation_spaces: List
        +tuple_action_spaces: List
        +agent_policy_names: List[str]
        +step(actions, order_ij)
        +reset()
    }
    
    ParallelEnv <|.. GDRLPettingZooEnv
    GDRLPettingZooEnv --> GodotEnv : wraps
```

### Key Wrapper Features

1. **Agent Indexing** [godot_rl/wrappers/petting_zoo_wrapper.py:62-70]():
   - Each `AIController` in Godot is mapped to an integer agent ID
   - `possible_agents`: List of all agent IDs (0 to num_envs-1)
   - `agent_policy_names`: List of policy names from Godot, indexed by agent ID

2. **Space Management** [godot_rl/wrappers/petting_zoo_wrapper.py:72-91]():
   - `observation_spaces`: Dictionary mapping agent ID to observation space
   - `action_spaces`: Dictionary mapping agent ID to action space
   - Spaces are cached using `@functools.lru_cache` for performance

3. **Zero Action Handling** [godot_rl/wrappers/petting_zoo_wrapper.py:131-138]():
   ```python
   godot_actions = [
       (actions[agent] if agent in actions else np.zeros_like(self.action_spaces[agent_idx].sample()))
       for agent_idx, agent in enumerate(self.agents)
   ]
   ```
   Agents not present in the `actions` dictionary receive zero actions, which occurs for terminated agents in multi-agent mode.

4. **Step Method** [godot_rl/wrappers/petting_zoo_wrapper.py:121-155]():
   - Converts PettingZoo's dictionary-based action format to GodotEnv's list format
   - Returns observations, rewards, terminations, truncations, and infos as dictionaries keyed by agent ID
   - Truncations are not yet implemented in GDRL and always return `False`

Sources: [godot_rl/wrappers/petting_zoo_wrapper.py:26-156]()

## Setting Up Multi-Agent Training

### Configuration

Multi-agent training is primarily supported through Ray RLlib. The configuration for multi-agent training is specified in a YAML file:

```yaml
# Key multi-agent setting:
env_is_multiagent: true

# Other important settings remain the same as single-agent
config:
    env: godot
    env_config:
        env_path: path/to/godot/executable
        show_window: true
        speedup: 30
```

Important configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `env_is_multiagent` | Set to `true` to enable multi-agent training |
| `env_config.env_path` | Path to your Godot executable |
| `env_config.speedup` | Speed multiplier for Godot physics (higher = faster training) |
| `num_workers` | Number of parallel workers for training |
| `num_envs_per_worker` | Number of environments per worker (automatic for non-multi-agent) |

Sources: [examples/rllib_config.yaml:3-11](), [examples/rllib_example.py:31-49]()

### Preparing Your Godot Environment

To create a multi-agent environment in Godot:

1. Add multiple `AIController3D` nodes to your scene
2. Assign each one a unique `policy_name` if you want different policies for different agents
3. Implement the required methods for each controller:
   - `get_obs()`
   - `get_reward()`
   - `get_action_space()`
   - `set_action(action)`
   - `get_terminated()`

### Training with RLlib

The example script `rllib_example.py` shows how to set up and run multi-agent training:

```mermaid
flowchart TD
    subgraph "Setup Phase"
        LoadConfig["Load Configuration"]
        CheckMultiAgent["Check if Multi-Agent"]
        RegisterEnv["Register Environment"]
    end
    
    subgraph "Environment Creation"
        CreateTempEnv["Create Temporary Environment"]
        GetPolicyNames["Extract Policy Names"]
        ConfigureMultiAgent["Configure Multi-Agent Policies"]
    end
    
    subgraph "Training Phase"
        CreateTuner["Create Tuner"]
        RunTraining["Run Training"]
        ExportModels["Export ONNX Models"]
    end
    
    LoadConfig --> CheckMultiAgent
    CheckMultiAgent -->|"Multi-Agent"| RegisterEnv
    CheckMultiAgent -->|"Single-Agent"| RegisterEnv
    
    RegisterEnv --> CreateTempEnv
    CreateTempEnv --> GetPolicyNames
    GetPolicyNames --> ConfigureMultiAgent
    
    ConfigureMultiAgent --> CreateTuner
    CreateTuner --> RunTraining
    RunTraining --> ExportModels
```

Sources: [examples/rllib_example.py:31-117]()

Key steps for multi-agent training:

1. **Environment Creation**:
   ```python
   # For multi-agent environments
   ParallelPettingZooEnv(GDRLPettingZooEnv(config=env_config, port=port, seed=seed))
   ```

2. **Policy Configuration**:
   ```python
   # Get policy names from environment
   policy_names = tmp_env.agent_policy_names
   
   # Configure multi-agent policies
   config["multiagent"] = {
       "policies": {policy_name: PolicySpec() for policy_name in policy_names},
       "policy_mapping_fn": policy_mapping_fn,
   }
   ```

3. **Policy Mapping Function**:
   ```python
   def policy_mapping_fn(agent_id: int, episode, worker, **kwargs) -> str:
       return policy_names[agent_id]
   ```

Sources: [examples/rllib_example.py:46-77]()

## ONNX Export for Multi-Agent Policies

After training, you can export the trained policies to ONNX format for deployment in Godot:

```python
# For multi-agent
for policy_name in set(policy_names):
    ppo.get_policy(policy_name).export_model(
        f"{result_path}/onnx_export/{policy_name}_onnx", onnx=12
    )
```

This creates separate ONNX models for each policy, which can then be loaded in Godot for each corresponding agent.

Sources: [examples/rllib_example.py:106-116]()

## Limitations and Considerations

1. **Framework Support**: Currently, multi-agent training is only supported with Ray RLlib.

2. **Communication Protocol**: All agents communicate through the same socket connection, which may become a bottleneck for environments with many agents.

3. **Synchronization**: All agents step simultaneously, and an episode ends only when all agents have terminated.

4. **Policy Assignment**: Each agent must be assigned a policy name in the Godot environment to enable multi-policy training.

## Debugging Tips

1. **Check Policy Names**: Ensure each AIController has a valid policy name if using different policies.

2. **Verify Agent Count**: Make sure `tmp_env.num_envs` matches the number of AIControllers in your scene.

3. **Observation Spaces**: All agents must have valid observation spaces. Check the logs for any errors during environment initialization.

4. **RLlib Configuration**: Pay attention to batch sizes and other hyperparameters, as they may need adjustment for multi-agent training.

Sources: [godot_rl/core/godot_env.py:365-426](), [godot_rl/wrappers/petting_zoo_wrapper.py:108-156](), [examples/rllib_example.py:56-67]()

---

# Page: Hyperparameter Tuning

# Hyperparameter Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADV_CLEAN_RL.md](docs/ADV_CLEAN_RL.md)
- [docs/ADV_RLLIB.md](docs/ADV_RLLIB.md)
- [docs/ADV_SAMPLE_FACTORY.md](docs/ADV_SAMPLE_FACTORY.md)
- [docs/ADV_STABLE_BASELINES_3.md](docs/ADV_STABLE_BASELINES_3.md)
- [examples/clean_rl_example.py](examples/clean_rl_example.py)
- [examples/sample_factory_example.py](examples/sample_factory_example.py)
- [examples/stable_baselines3_hp_tuning.py](examples/stable_baselines3_hp_tuning.py)
- [godot_rl/download_utils/download_examples.py](godot_rl/download_utils/download_examples.py)
- [godot_rl/download_utils/download_godot_editor.py](godot_rl/download_utils/download_godot_editor.py)
- [godot_rl/wrappers/clean_rl_wrapper.py](godot_rl/wrappers/clean_rl_wrapper.py)

</details>



This document explains how to perform hyperparameter tuning for reinforcement learning algorithms in Godot RL Agents. Hyperparameter tuning is an essential process to optimize the performance of reinforcement learning agents by finding the best values for algorithm parameters. For information about training algorithms with fixed hyperparameters, see [PPO Configuration](#6).

## Overview

Reinforcement learning algorithms have numerous parameters that affect their learning behavior, stability, and performance. Finding the optimal values for these parameters manually is time-consuming and inefficient. Godot RL Agents provides tools for automated hyperparameter tuning using Optuna, an optimization framework specifically designed for this purpose.

```mermaid
flowchart TD
    subgraph "Hyperparameter Tuning Process"
        A["Define Search Space"] --> B["Create Trial"]
        B --> C["Train Agent with\nCandidate Parameters"]
        C --> D["Evaluate Performance"]
        D --> E["Report Results"]
        E --> F["Optuna Suggests\nNew Parameters"]
        F --> B
    end
```

Sources: [examples/stable_baselines3_hp_tuning.py:68-122]()

## Installation Requirements

To use the hyperparameter tuning functionality, you need to install Optuna:

```bash
pip install optuna
```

The code will check for this dependency and notify you if it's missing:

```python
try:
    import optuna
    from optuna.pruners import MedianPruner
    from optuna.samplers import TPESampler
except ImportError as e:
    print(e)
    print("You need to install optuna to use the hyperparameter tuning script. Try: pip install optuna")
    exit()
```

Sources: [examples/stable_baselines3_hp_tuning.py:15-22]()

## Hyperparameter Tuning with Stable Baselines3

The example script `stable_baselines3_hp_tuning.py` demonstrates how to optimize PPO hyperparameters using Optuna and Stable Baselines3.

### Key Components

```mermaid
graph TD
    subgraph "Hyperparameter Tuning System"
        HS["Hyperparameter\nSampler"] --> TP["Trial Parameters"]
        TP --> RL["Reinforcement\nLearning Model"]
        RL --> EC["Evaluation\nCallback"]
        EC --> TS["Trial Score"]
        TS --> PR["Pruner"]
        PR --> HS
    end

    subgraph "Code Entities"
        TP --- P["sample_ppo_params()"]
        HS --- S["TPESampler"]
        PR --- MP["MedianPruner"]
        EC --- TEC["TrialEvalCallback"]
        RL --- PPO["PPO Model"]
    end
```

Sources: [examples/stable_baselines3_hp_tuning.py:68-80](), [examples/stable_baselines3_hp_tuning.py:83-116](), [examples/stable_baselines3_hp_tuning.py:171-176]()

### Hyperparameter Search Space

The `sample_ppo_params()` function defines the search space for the PPO algorithm:

| Parameter | Type | Range/Values |
|-----------|------|-------------|
| learning_rate | continuous (log-uniform) | 0.0003 to 0.003 |
| n_steps | categorical | 32, 64, 128, 256, 512, 1024, 2048 |
| batch_size | categorical | 32, 64, 128, 256, 512, 1024, 2048 |
| n_epochs | categorical | 2, 4, 8, 16 |

Default hyperparameters (not tuned):

```python
DEFAULT_HYPERPARAMS = {
    "ent_coef": 0.005,
}
```

Sources: [examples/stable_baselines3_hp_tuning.py:63-65](), [examples/stable_baselines3_hp_tuning.py:68-80]()

### Optimization Process

The optimization process is controlled by several global constants:

| Constant | Default Value | Description |
|----------|---------------|-------------|
| N_TRIALS | 20 | Number of trials to run |
| N_STARTUP_TRIALS | 5 | Number of initial random trials before optimization |
| N_TIMESTEPS | 10240 | Number of timesteps per trial |
| EVAL_FREQ | Dynamic | Frequency of evaluation during training |
| N_EVAL_EPISODES | 3 | Number of episodes for evaluation |
| STOP_TRIAL_TIMEOUT | 7200 (2 hours) | Maximum time for all trials |

Sources: [examples/stable_baselines3_hp_tuning.py:55-61]()

### Step-by-Step Guide

1. **Define the objective function**:
   The `objective()` function creates a model with the sampled hyperparameters, trains it, and returns the evaluation score.

2. **Create the study**:
   ```python
   sampler = TPESampler(n_startup_trials=N_STARTUP_TRIALS)
   pruner = MedianPruner(n_startup_trials=N_STARTUP_TRIALS, n_warmup_steps=N_EVALUATIONS // 3)
   study = optuna.create_study(sampler=sampler, pruner=pruner, direction="maximize")
   ```

3. **Optimize the study**:
   ```python
   study.optimize(objective, n_trials=N_TRIALS, timeout=STOP_TRIAL_TIMEOUT)
   ```

4. **Get the best hyperparameters**:
   ```python
   trial = study.best_trial
   print("  Value: ", trial.value)
   print("  Params: ")
   for key, value in trial.params.items():
       print("    {}: {}".format(key, value))
   ```

Sources: [examples/stable_baselines3_hp_tuning.py:118-164](), [examples/stable_baselines3_hp_tuning.py:171-194]()

## Evaluation and Pruning

The `TrialEvalCallback` class handles evaluation and reporting of trial results:

```mermaid
flowchart TD
    subgraph "Training and Evaluation Flow"
        Train["Train Model\nstudy.optimize()"] --> Evaluate["Evaluate Model\nTrialEvalCallback"]
        Evaluate --> Report["Report Score\ntrial.report()"]
        Report --> Check["Check for Pruning\ntrial.should_prune()"]
        Check --> |"Continue"| Train
        Check --> |"Prune"| Stop["Stop Trial\nRaise TrialPruned"]
    end
```

Sources: [examples/stable_baselines3_hp_tuning.py:83-116](), [examples/stable_baselines3_hp_tuning.py:138-164]()

## CleanRL Hyperparameter Configuration

The CleanRL example also demonstrates a comprehensive set of hyperparameters that can be configured, although without the automated tuning functionality:

```python
parser.add_argument("--learning-rate", type=float, default=3e-4,
                    help="the learning rate of the optimizer")
parser.add_argument("--num-steps", type=int, default=32,
                    help="the number of steps to run in each environment per policy rollout")
parser.add_argument("--gamma", type=float, default=0.99,
                    help="the discount factor gamma")
parser.add_argument("--gae-lambda", type=float, default=0.95,
                    help="the lambda for the general advantage estimation")
# ... and many more
```

These parameters could also be included in a hyperparameter tuning study if desired.

Sources: [examples/clean_rl_example.py:53-86]()

## Running Hyperparameter Tuning

To run the Stable Baselines3 hyperparameter tuning script:

```bash
python examples/stable_baselines3_hp_tuning.py --env_path=<path/to/your/env> --speedup=8 --n_parallel=1
```

Command line arguments:

| Argument | Description |
|----------|-------------|
| --env_path | Path to the Godot environment binary |
| --speedup | Factor to speed up the physics simulation |
| --n_parallel | Number of parallel environment instances |

Sources: [examples/stable_baselines3_hp_tuning.py:9-13](), [examples/stable_baselines3_hp_tuning.py:36-46]()

## Relationship to Godot RL Agents Architecture

```mermaid
graph TD
    subgraph "Hyperparameter Tuning System"
        Optuna["Optuna\nOptimization Framework"]
        HParams["Hyperparameters"]
        SBTE["Stable-Baselines3\nTuning Example"]
    end
    
    subgraph "Godot RL Agents Core"
        GodotEnv["GodotEnv\nCore Interface"]
        SBWrapper["StableBaselinesGodotEnv\nWrapper"]
    end
    
    subgraph "External Libraries"
        SB3["Stable-Baselines3"]
        CleanRL["CleanRL"]
    end
    
    SBTE --> HParams
    HParams --> SB3
    SBTE --> Optuna
    SBTE --> SBWrapper
    SBWrapper --> GodotEnv
    SB3 --> SBWrapper
```

Sources: [examples/stable_baselines3_hp_tuning.py:124-134](), [godot_rl/wrappers/clean_rl_wrapper.py:11-34]()

## Best Practices

1. **Start with reasonable ranges**: Define search spaces that cover reasonable values to avoid wasting compute resources.

2. **Use pruning**: Enable early stopping for trials that show poor performance to save time.

3. **Start with fewer trials**: Begin with a small number of trials to verify your setup before launching large-scale optimization.

4. **Consider computational resources**: Hyperparameter tuning is computationally intensive. Adjust N_TIMESTEPS and other parameters based on your available resources.

5. **Visualize results**: Optuna provides visualization tools to better understand parameter importance and optimization dynamics.

## Key Hyperparameters to Consider

| Parameter | Impact |
|-----------|--------|
| learning_rate | Affects the step size during optimization; too high can cause divergence, too low can lead to slow learning |
| n_steps | Determines the number of steps collected for each update; impacts sample efficiency and stability |
| batch_size | Affects how many samples are used in each gradient update; impacts training stability and convergence speed |
| n_epochs | Number of passes through the data for each update; more epochs can improve data efficiency but may lead to overfitting |
| entropy_coefficient | Controls exploration by adding entropy to the policy; higher values encourage more exploration |
| discount_factor (gamma) | Determines the importance of future rewards; higher values prioritize long-term rewards |

Sources: [examples/stable_baselines3_hp_tuning.py:68-80](), [examples/clean_rl_example.py:59-77]()

## Conclusion

Hyperparameter tuning is a critical step in developing effective reinforcement learning agents for Godot environments. The provided tools and scripts facilitate automated tuning using Optuna, helping you find optimal parameters for your specific tasks. By systematically exploring the hyperparameter space, you can significantly improve agent performance compared to using default values.

---

# Page: ONNX Model Export and Deployment

# ONNX Model Export and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/ADV_CLEAN_RL.md](docs/ADV_CLEAN_RL.md)
- [docs/ADV_RLLIB.md](docs/ADV_RLLIB.md)
- [docs/ADV_SAMPLE_FACTORY.md](docs/ADV_SAMPLE_FACTORY.md)
- [docs/ADV_STABLE_BASELINES_3.md](docs/ADV_STABLE_BASELINES_3.md)
- [godot_rl/download_utils/from_hub.py](godot_rl/download_utils/from_hub.py)
- [godot_rl/wrappers/onnx/__init__.py](godot_rl/wrappers/onnx/__init__.py)
- [godot_rl/wrappers/onnx/stable_baselines_export.py](godot_rl/wrappers/onnx/stable_baselines_export.py)
- [pyproject.toml](pyproject.toml)
- [scripts/get_all_examples_from_hub.sh](scripts/get_all_examples_from_hub.sh)
- [setup.cfg](setup.cfg)
- [tests/fixtures/test_rllib.yaml](tests/fixtures/test_rllib.yaml)
- [tests/test_action_space_preprocessor.py](tests/test_action_space_preprocessor.py)
- [tests/test_rllib.py](tests/test_rllib.py)
- [tests/test_sample_factory.py](tests/test_sample_factory.py)
- [tests/test_sb3_onnx_export.py](tests/test_sb3_onnx_export.py)
- [tests/test_sb3_training.py](tests/test_sb3_training.py)

</details>



This page documents the ONNX export system for trained reinforcement learning models in Godot RL Agents. ONNX (Open Neural Network Exchange) format allows trained models to run directly within the Godot engine without Python dependencies, enabling production deployment with improved inference performance.

## Overview

The ONNX export system converts trained PyTorch models into a standardized format that can be loaded by the Godot engine's ONNX runtime. This eliminates the TCP socket communication overhead used during training and removes the Python dependency for inference.

```mermaid
flowchart TB
    subgraph "Training Phase"
        SB3[stable_baselines3]
        RLLib[ray rllib]
        CleanRL[cleanrl]
    end
    
    subgraph "Export Module"
        ExportFunc[export_model_as_onnx]
        VerifyFunc[verify_onnx_export]
        OnnxPolicy[OnnxablePolicy]
    end
    
    subgraph "Deployment"
        OnnxFile[model.onnx]
        SyncNode[Sync Node]
        GodotRuntime[ONNX Runtime in Godot]
    end
    
    SB3 -->|PPO/SAC models| ExportFunc
    RLLib -->|experimental| ExportFunc
    CleanRL -->|experimental| ExportFunc
    
    ExportFunc --> OnnxPolicy
    OnnxPolicy -->|torch.onnx.export| OnnxFile
    OnnxFile --> VerifyFunc
    VerifyFunc -->|validation| OnnxFile
    
    OnnxFile -->|loaded by| SyncNode
    SyncNode --> GodotRuntime
```

Sources: 
- [README.md:83-89]()
- [setup.cfg:21-22]()
- [godot_rl/wrappers/onnx/stable_baselines_export.py:1-136]()

## Supported Frameworks

The ONNX export functionality is implemented for the following frameworks:

| Framework | Support Level | Export Module | Notes |
|-----------|--------------|---------------|-------|
| Stable Baselines3 | Full | `godot_rl/wrappers/onnx/stable_baselines_export.py` | Supports PPO and SAC algorithms with automatic verification |
| CleanRL | Experimental | Uses SB3 export module | Compatible with CleanRL's PPO implementation |
| Ray RLlib | Experimental | Limited support | May require manual conversion |

The `export_model_as_onnx` function in [godot_rl/wrappers/onnx/stable_baselines_export.py:48-102]() is the primary export mechanism. It supports:
- **PPO**: Both `MultiInputPolicy` (dict observations) and `MlpPolicy` (array observations)
- **SAC**: Only `MlpPolicy` with array observations (`use_obs_array=True`)

Sources:
- [README.md:85]()
- [docs/ADV_STABLE_BASELINES_3.md:74-77]()
- [docs/ADV_CLEAN_RL.md:58-61]()
- [godot_rl/wrappers/onnx/stable_baselines_export.py:48-102]()

## Export Process

### Command-Line Usage

To export a model during training, use the `--onnx_export_path` argument:

**Stable Baselines3:**
```bash
python examples/stable_baselines3_example.py \
  --env_path=examples/godot_rl_JumperHard/bin/JumperHard.x86_64 \
  --timesteps=100_000 \
  --onnx_export_path=model.onnx \
  --save_model_path=model.zip
```

**CleanRL:**
```bash
python examples/clean_rl_example.py \
  --env_path=examples/godot_rl_JumperHard/bin/JumperHard.x86_64 \
  --total-timesteps=100_000 \
  --onnx_export_path=model.onnx
```

Sources:
- [docs/ADV_STABLE_BASELINES_3.md:74-78]()
- [docs/ADV_CLEAN_RL.md:58-61]()
- [README.md:87]()

### Export Function Architecture

The export process is implemented in `export_model_as_onnx` [godot_rl/wrappers/onnx/stable_baselines_export.py:48-102](), which performs the following steps:

```mermaid
flowchart TD
    Input[model: PPO or SAC] --> ExtractPolicy["policy = model.policy.to('cpu')"]
    ExtractPolicy --> CheckType{isinstance check}
    
    CheckType -->|PPO| CreatePPO["OnnxablePolicy(\n  obs_keys,\n  features_extractor,\n  mlp_extractor,\n  action_net,\n  value_net,\n  use_obs_array\n)"]
    CheckType -->|SAC| CreateSAC["OnnxablePolicy(\n  actor=policy.actor\n)"]
    
    CreatePPO --> PrepareInput{use_obs_array?}
    PrepareInput -->|True| ArrayInput["dummy_input =\ntorch.unsqueeze(\n  model.observation_space.sample()\n)"]
    PrepareInput -->|False| DictInput["dummy_input = [\n  torch.from_numpy(v).unsqueeze(0)\n  for v in dict.values()\n]"]
    
    CreateSAC --> SACInput["dummy_input =\ntorch.randn(1, *shape)"]
    
    ArrayInput --> TorchExport
    DictInput --> TorchExport
    SACInput --> TorchExport
    
    TorchExport["torch.onnx.export(\n  onnxable_model,\n  args=(dummy_input, state_ins),\n  f=onnx_model_path,\n  opset_version=17,\n  dynamic_axes=...\n)"] --> CheckVerify{Can verify?}
    
    CheckVerify -->|PPO + Box space| Verify[verify_onnx_export]
    CheckVerify -->|Otherwise| Skip[Skip verification]
```

The function signature is:
```python
def export_model_as_onnx(
    model,                    # PPO or SAC instance
    onnx_model_path: str,    # Output file path
    use_obs_array: bool = False,  # Flatten dict obs to array
    obs_keys=None            # Keys for dict observations
)
```

Sources:
- [godot_rl/wrappers/onnx/stable_baselines_export.py:48-102]()
- [tests/test_sb3_onnx_export.py:24-44]()

### OnnxablePolicy Wrapper

The `OnnxablePolicy` class [godot_rl/wrappers/onnx/stable_baselines_export.py:6-45]() is a `torch.nn.Module` that wraps the policy components for ONNX export:

```mermaid
classDiagram
    class OnnxablePolicy {
        +obs_keys: list
        +features_extractor: nn.Module
        +mlp_extractor: nn.Module
        +action_net: nn.Module
        +value_net: nn.Module
        +use_obs_array: bool
        +actor: nn.Module
        +forward(obs, state_ins) tuple
        -forward_ppo(obs, state_ins) tuple
        -forward_sac(observation, state_ins) tuple
    }
    
    OnnxablePolicy --|> torch_nn_Module
    
    note for OnnxablePolicy "Exported with:\n- input_names: obs_keys + ['state_ins']\n- output_names: ['output', 'state_outs']\n- opset_version: 17\n- dynamic_axes for batch_size"
```

**PPO Forward Pass** [godot_rl/wrappers/onnx/stable_baselines_export.py:29-39]():
```python
def forward_ppo(self, obs, state_ins):
    features = None
    if self.use_obs_array:
        features = self.features_extractor(obs)
    else:
        obs_dict = {k: v for k, v in zip(self.obs_keys, obs)}
        features = self.features_extractor(obs_dict)
    
    action_hidden, value_hidden = self.mlp_extractor(features)
    return self.action_net(action_hidden), state_ins
```

**SAC Forward Pass** [godot_rl/wrappers/onnx/stable_baselines_export.py:26-27]():
```python
def forward_sac(self, observation: torch.Tensor, state_ins):
    return self.actor(observation, deterministic=True), state_ins
```

Sources:
- [godot_rl/wrappers/onnx/stable_baselines_export.py:6-45]()

### ONNX Export Configuration

The `torch.onnx.export` call [godot_rl/wrappers/onnx/stable_baselines_export.py:79-92]() uses the following configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `opset_version` | 17 | ONNX operator set version |
| `input_names` | `obs_keys + ["state_ins"]` | Named inputs for observation keys and state |
| `output_names` | `["output", "state_outs"]` | Action output and state output |
| `dynamic_axes` | Batch dimension for all inputs/outputs | Allows variable batch sizes |

The exported model accepts:
- **Inputs**: One tensor per observation key (e.g., `"obs"`, `"sensor_2d"`), plus `"state_ins"` (zeros tensor for stateless policies)
- **Outputs**: `"output"` (action values) and `"state_outs"` (state values, unused for stateless policies)

Sources:
- [godot_rl/wrappers/onnx/stable_baselines_export.py:79-92]()

## Model Verification

The `verify_onnx_export` function [godot_rl/wrappers/onnx/stable_baselines_export.py:104-136]() validates that the exported ONNX model produces identical outputs to the original PyTorch model. This function is automatically called after export for PPO models with `Box` or `MultiBinary` action spaces.

### Verification Process

```mermaid
sequenceDiagram
    participant VF as verify_onnx_export
    participant OM as onnx.load
    participant ORT as onnxruntime
    participant SB3 as sb3_model
    
    VF->>OM: Load ONNX model
    OM->>OM: onnx.checker.check_model()
    
    loop num_tests times (default 10)
        VF->>VF: Sample observation
        
        par PyTorch Inference
            VF->>SB3: sb3_model(obs, deterministic=True)
            SB3-->>VF: action_sb3
        and ONNX Inference
            VF->>ORT: ort_sess.run(None, obs_dict)
            ORT-->>VF: action_onnx, state_outs
        end
        
        VF->>VF: assert np.allclose(action_sb3, action_onnx, atol=1e-5)
        VF->>VF: assert np.allclose(state_outs, [0.0], atol=1e-5)
    end
```

### Verification Logic

The function [godot_rl/wrappers/onnx/stable_baselines_export.py:104-136]():

1. **Loads and validates** the ONNX model using `onnx.checker.check_model()`
2. **Creates an ONNX Runtime session** with CPU execution provider
3. **Runs 10 test iterations** (configurable via `num_tests` parameter):
   - Samples a random observation from the environment's observation space
   - Computes the action using the original SB3 model with `deterministic=True`
   - Computes the action using the ONNX model via ONNX Runtime
   - Asserts actions match within tolerance of `1e-5` using `np.allclose`
   - Asserts state outputs are zero (for stateless policies)

### Verification Limitations

Verification is skipped for:
- **Discrete or MultiDiscrete action spaces**: The ONNX model outputs action logits, while SB3 outputs the selected action index
- **SAC models**: Different output shapes (can be added in future updates)

Sources:
- [godot_rl/wrappers/onnx/stable_baselines_export.py:94-101]()
- [godot_rl/wrappers/onnx/stable_baselines_export.py:104-136]()
- [tests/test_sb3_onnx_export.py:24-44]()

## Deploying ONNX Models in Godot

### Deployment Requirements

To use ONNX models in Godot, you must use the **mono (C#) version** of the Godot Editor, as ONNX inference is implemented using C# ONNX Runtime bindings.

### Loading Models in the Sync Node

The Sync node provides an ONNX model path configuration field:

1. Export your model during training: `--onnx_export_path=model.onnx`
2. Open your project in the Godot Editor (mono version)
3. Select the Sync node in your scene
4. Set the ONNX model path in the Sync node's inspector properties
5. Set the control mode to "Onnx Inference"

```mermaid
flowchart TB
    subgraph Training["Training Phase (Python)"]
        TrainScript[stable_baselines3_example.py]
        Export[export_model_as_onnx]
        ModelFile[model.onnx]
        
        TrainScript -->|--onnx_export_path| Export
        Export --> ModelFile
    end
    
    subgraph Godot["Deployment Phase (Godot Mono)"]
        SyncNode[Sync Node]
        Config[onnx_model_path property]
        ONNXRuntime[ONNX Runtime C#]
        AIController[AIController]
        
        ModelFile -->|file path| Config
        Config --> SyncNode
        SyncNode -->|loads model| ONNXRuntime
        ONNXRuntime -->|inference| AIController
    end
```

### Inference Mode

When the Sync node is configured with an ONNX model path and control mode is set to "Onnx Inference":

1. The Sync node loads the model using ONNX Runtime
2. During gameplay, observations are collected from the AIController
3. Observations are passed to the ONNX model
4. The model outputs actions
5. Actions are sent back to the AIController via `set_action()`

This eliminates the TCP socket communication used during training and removes Python as a runtime dependency.

Sources:
- [README.md:86-89]()
- [docs/ADV_STABLE_BASELINES_3.md:76-77]()

### C# Project Configuration

If you encounter build issues when loading ONNX models, verify that your project's `.csproj` and `.sln` files match those in the [godot_rl_agents_plugin source](https://github.com/edbeeching/godot_rl_agents_plugin). The ONNX Runtime dependencies must be properly referenced in the C# project file.

Sources:
- [README.md:89]()

## Testing

The ONNX export system is validated through automated tests in the CI pipeline.

### Test Coverage

The test suite [tests/test_sb3_onnx_export.py:1-45]() verifies ONNX export for multiple environments:

| Environment | Test Port | Verification |
|-------------|-----------|--------------|
| BallChase | 12008 | Full export + verification |
| FPS | 12009 | Full export + verification |
| JumperHard | 12010 | Full export + verification |
| Racer | 12011 | Full export + verification |
| FlyBy | 12012 | Full export + verification |
| 3DCarParking | 12013 | Full export + verification |
| AirHockey | 12014 | Full export + verification |
| ItemSortingCart | 12015 | Full export + verification |
| Ships | 12016 | Full export + verification |
| DownFall | 12017 | Full export + verification |

Each test:
1. Creates a `StableBaselinesGodotEnv` instance
2. Initializes a PPO model with `MultiInputPolicy`
3. Exports the model using `export_model_as_onnx`
4. Runs `verify_onnx_export` to validate correctness
5. Cleans up the temporary ONNX file

### CI Pipeline

The GitHub Actions workflows [.github/workflows/test-ci.yml:1-118]() run ONNX export tests on:
- **Ubuntu**: Python 3.8, 3.9, 3.10.10
- **Windows**: Python 3.8, 3.9, 3.10.10

Tests are separated into:
- **SB3 tests**: Include ONNX export tests (default setup)
- **RLlib tests**: Skip SB3 tests due to gymnasium version conflicts

The test marker `@pytest.mark.skipif(can_import("ray"), reason="rllib and sb3 are not compatable")` ensures tests only run in compatible environments.

Sources:
- [tests/test_sb3_onnx_export.py:1-45]()
- [.github/workflows/test-ci.yml:10-58]()
- [.github/workflows/test-ci.yml:60-117]()

## Troubleshooting

### Common Issues

**Model Loading Errors in Godot**
- Verify you are using the mono (C#) version of Godot Editor
- Ensure `.csproj` and `.sln` files match the plugin source configuration
- Check that ONNX Runtime is properly referenced in the C# project

**Export Fails for SAC with Dict Observations**
- SAC export only supports `use_obs_array=True` [godot_rl/wrappers/onnx/stable_baselines_export.py:56]()
- Use `MlpPolicy` instead of `MultiInputPolicy` for SAC models
- The assertion `assert use_obs_array, "SAC ONNX export works with use_obs_array=True, MLPPolicy and SBGSingleObsEnv only."` will be raised if conditions are not met

**Verification Failures**
- Verification requires PyTorch and ONNX Runtime to produce identical outputs within `1e-5` tolerance
- If verification fails, the model may contain unsupported operations for ONNX export
- Check PyTorch version compatibility with ONNX opset version 17

**Discrete Action Spaces**
- Discrete/MultiDiscrete action spaces skip verification [godot_rl/wrappers/onnx/stable_baselines_export.py:97-101]()
- The ONNX model outputs action logits (continuous values), while SB3 outputs discrete action indices
- This is expected behavior and does not indicate an error

### Performance Considerations

ONNX inference in Godot provides:
- **No TCP socket overhead**: Eliminates network communication latency from training
- **No Python dependency**: Models run entirely within the Godot runtime
- **Optimized inference**: ONNX Runtime provides efficient CPU/GPU inference

The ONNX deployment path is suitable for production games requiring real-time AI inference.

Sources:
- [README.md:86-89]()
- [godot_rl/wrappers/onnx/stable_baselines_export.py:56]()
- [godot_rl/wrappers/onnx/stable_baselines_export.py:97-101]()

## Example Workflow

Here's a complete workflow for training and deploying a model:

1. Train your model:
   ```bash
   python examples/stable_baselines3_example.py --env_path=examples/godot_rl_JumperHard/bin/JumperHard.x86_64 --experiment_name=Experiment_01 --onnx_export_path=JumperModel.onnx
   ```

2. Open your Godot project in the mono version of the Godot Editor

3. Set the ONNX model path in the Sync node properties

4. Run your game with the exported model

Sources:
- [README.md:73-75]()
- [tests/test_sb3_onnx_export.py:24-44]()

## Testing

The ONNX export system is verified through the continuous integration pipeline which:

1. Tests model export for various environments
2. Verifies that exported models produce outputs consistent with original models
3. Tests both Ubuntu and Windows platforms

These tests ensure the export functionality remains reliable across different environments and use cases.

Sources:
- [.github/workflows/test-ci.yml:61-117]()
- [tests/test_sb3_onnx_export.py:1-45]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [godot_rl/download_utils/from_hub.py](godot_rl/download_utils/from_hub.py)
- [godot_rl/wrappers/onnx/__init__.py](godot_rl/wrappers/onnx/__init__.py)
- [godot_rl/wrappers/onnx/stable_baselines_export.py](godot_rl/wrappers/onnx/stable_baselines_export.py)
- [scripts/get_all_examples_from_hub.sh](scripts/get_all_examples_from_hub.sh)
- [tests/benchmark_env.py](tests/benchmark_env.py)
- [tests/fixtures/test_rllib.yaml](tests/fixtures/test_rllib.yaml)
- [tests/test_action_space_preprocessor.py](tests/test_action_space_preprocessor.py)
- [tests/test_call_method.py](tests/test_call_method.py)
- [tests/test_godot_env.py](tests/test_godot_env.py)
- [tests/test_rllib.py](tests/test_rllib.py)
- [tests/test_sample_factory.py](tests/test_sample_factory.py)
- [tests/test_sb3_onnx_export.py](tests/test_sb3_onnx_export.py)
- [tests/test_sb3_training.py](tests/test_sb3_training.py)

</details>



This page provides an overview of the testing infrastructure, development tools, and performance benchmarking capabilities in Godot RL Agents. The system includes a comprehensive test suite that validates core functionality, framework integrations, and model export capabilities across multiple platforms and Python versions. For detailed information about specific aspects:

- Test Suite Architecture is covered in section 7.1
- Continuous Integration workflows are detailed in section 7.2
- Performance Benchmarking methodology is explained in section 7.3

## Testing System Architecture

The testing infrastructure ensures reliability across multiple operating systems (Ubuntu, Windows), Python versions (3.8, 3.9, 3.10.10), and RL frameworks. The test suite is organized into distinct test files that validate different aspects of the system, with framework-specific isolation due to dependency conflicts between `stable-baselines3`/`gymnasium` and `ray[rllib]`.

**Testing System Components**

```mermaid
flowchart TD
    subgraph "Test Files"
        TestGodotEnv["tests/test_godot_env.py<br/>GodotEnv core tests"]
        TestSB3Training["tests/test_sb3_training.py<br/>SB3 wrapper tests"]
        TestSB3ONNX["tests/test_sb3_onnx_export.py<br/>ONNX export verification"]
        TestRLlib["tests/test_rllib.py<br/>RLlib integration"]
        TestSF["tests/test_sample_factory.py<br/>Sample Factory tests"]
        TestActionSpace["tests/test_action_space_preprocessor.py<br/>ActionSpaceProcessor tests"]
        BenchmarkEnv["tests/benchmark_env.py<br/>Performance measurement"]
    end
    
    subgraph "Core Classes Under Test"
        GodotEnvClass["godot_rl.core.godot_env.GodotEnv"]
        ActionProc["godot_rl.core.utils.ActionSpaceProcessor"]
        SB3Wrapper["godot_rl.wrappers.stable_baselines_wrapper.StableBaselinesGodotEnv"]
        ONNXExport["godot_rl.wrappers.onnx.stable_baselines_export"]
    end
    
    subgraph "Test Infrastructure"
        Pytest["pytest framework"]
        Parametrize["@pytest.mark.parametrize"]
        SkipIf["@pytest.mark.skipif"]
        Fixtures["tests/fixtures/"]
    end
    
    TestGodotEnv --> GodotEnvClass
    TestSB3Training --> SB3Wrapper
    TestSB3ONNX --> ONNXExport
    TestActionSpace --> ActionProc
    
    Pytest --> TestGodotEnv
    Pytest --> TestSB3Training
    Pytest --> TestSB3ONNX
    
    Parametrize --> TestGodotEnv
    Parametrize --> TestSB3Training
    SkipIf --> TestRLlib
    SkipIf --> TestSF
    SkipIf --> TestSB3Training
    
    Fixtures --> TestRLlib
    
    CI[".github/workflows/test-ci.yml<br/>GitHub Actions CI"] --> Pytest
```

Sources: [.github/workflows/test-ci.yml](), [tests/test_godot_env.py](), [tests/test_sb3_training.py](), [tests/test_sb3_onnx_export.py](), [tests/test_rllib.py](), [tests/test_sample_factory.py](), [tests/test_action_space_preprocessor.py](), [tests/benchmark_env.py]()

## Core Component Tests

The unit tests validate the fundamental building blocks of the communication and wrapper system. These tests use `pytest.mark.parametrize` to run the same test logic across multiple example environments.

**GodotEnv Core Tests**

```mermaid
graph TB
    subgraph "test_godot_env.py Test Functions"
        TestIJ["test_env_ij(env_name, port, n_agents)"]
        TestJI["test_env_ji(env_name, port, n_agents)"]
    end
    
    subgraph "Tested Environments"
        BallChase["BallChase (16 agents)"]
        FPS["FPS (8 agents)"]
        JumperHard["JumperHard (16 agents)"]
        Racer["Racer (8 agents)"]
        FlyBy["FlyBy (16 agents)"]
    end
    
    subgraph "GodotEnv Class Methods"
        Reset["env.reset()"]
        Step["env.step(actions, order_ij)"]
        Close["env.close()"]
        ActionSpace["env.action_space"]
        NumEnvs["env.num_envs"]
    end
    
    TestIJ --> BallChase
    TestIJ --> FPS
    TestIJ --> JumperHard
    TestIJ --> Racer
    TestIJ --> FlyBy
    
    TestIJ --> Reset
    TestIJ --> Step
    TestIJ --> Close
    
    TestJI --> ActionSpace
    TestJI --> NumEnvs
    
    subgraph "Assertions"
        LenCheck["len(obs) == n_envs"]
        TypeCheck["isinstance(reward[0], float/int)"]
        BoolCheck["isinstance(term[0], bool)"]
        DictCheck["isinstance(info[0], dict)"]
    end
    
    Step --> LenCheck
    Step --> TypeCheck
    Step --> BoolCheck
    Step --> DictCheck
```

The `test_godot_env.py` file [tests/test_godot_env.py:6-42]() defines two test functions:
- `test_env_ij`: Tests with `order_ij=True` (actions ordered by environment index first)
- `test_env_ji`: Tests with `order_ij=False` (actions ordered by action dimension first)

Both tests verify that `GodotEnv` correctly:
1. Establishes TCP connection to Godot processes on specified ports
2. Returns observations, rewards, termination flags, and info dictionaries
3. Handles multiple parallel agents (8-16 agents per environment)
4. Maintains correct data types (float/int rewards, bool terminations, dict info)

**ActionSpaceProcessor Tests**

The `test_action_space_preprocessor.py` file [tests/test_action_space_preprocessor.py:7-38]() validates the `ActionSpaceProcessor` class, which converts complex action spaces (Tuple of Box/Discrete) into flattened single spaces. Test cases include:
- `Tuple([Box(-1, 1, shape=[7]), Box(-1, 1, shape=[11])])` - Multiple continuous spaces
- `Tuple([Box(-1, 1, shape=[7]), Discrete(2)])` - Mixed continuous and discrete
- `Tuple([Discrete(2), Discrete(2)])` - Multiple discrete spaces
- `Tuple([Discrete(2), Discrete(2), Box(-1, 1, shape=[11])])` - Complex mixed spaces

Sources: [tests/test_godot_env.py](), [tests/test_action_space_preprocessor.py](), [tests/test_call_method.py]()

## Framework Integration Tests

Each RL framework has dedicated tests that verify the wrapper layer and training workflow. These tests use conditional skip markers to handle dependency conflicts between frameworks.

**Framework Test Structure**

```mermaid
graph TB
    subgraph "test_sb3_training.py"
        SB3Skip["@pytest.mark.skipif(can_import('ray'))"]
        SB3Params["@pytest.mark.parametrize<br/>env_name, port, n_parallel"]
        SB3Test["test_sb3_training()"]
        SB3Func["stable_baselines_training(args, extras, n_steps=2)"]
    end
    
    subgraph "test_rllib.py"
        RLlibSkip["@pytest.mark.skipif(cant_import('ray'))"]
        RLlibTest["test_rllib_training()"]
        RLlibFunc["rllib_training(args, extras)"]
        RLlibConfig["tests/fixtures/test_rllib.yaml"]
    end
    
    subgraph "test_sample_factory.py"
        SFSkip["@pytest.mark.skipif(cant_import('sample_factory'))"]
        SFTest["test_sample_factory_training()"]
        SFFunc["sample_factory_training(args, extras)"]
    end
    
    SB3Skip --> SB3Test
    SB3Params --> SB3Test
    SB3Test --> SB3Func
    
    RLlibSkip --> RLlibTest
    RLlibTest --> RLlibFunc
    RLlibFunc --> RLlibConfig
    
    SFSkip --> SFTest
    SFTest --> SFFunc
    
    subgraph "Test Environments Matrix"
        Env1["BallChase (port 12000)"]
        Env2["FPS (port 12100)"]
        Env3["JumperHard (port 12200)"]
        Env4["Racer (port 12300)"]
        Env5["FlyBy (port 12400)"]
        Env6["3DCarParking (port 12600)"]
        Env7["AirHockey (port 12800)"]
        Env8["ItemSortingCart (port 13000)"]
        Env9["Ships (port 13200)"]
        Env10["DownFall (port 13400)"]
    end
    
    SB3Test --> Env1
    SB3Test --> Env2
    SB3Test --> Env3
    SB3Test --> Env4
    SB3Test --> Env5
    
    subgraph "Parallel Configurations"
        Par1["n_parallel=1"]
        Par2["n_parallel=2"]
        Par4["n_parallel=4"]
    end
    
    SB3Test --> Par1
    SB3Test --> Par2
    SB3Test --> Par4
```

**Stable Baselines3 Tests** ([tests/test_sb3_training.py:7-34]())

The SB3 test is parametrized across 10 environments and 3 parallel configurations (1, 2, 4), creating 30 test cases. It uses `@pytest.mark.skipif(can_import("ray"))` to skip when RLlib is installed. The test calls `stable_baselines_training()` with `n_steps=2` to verify minimal training functionality without full convergence.

**RLlib Tests** ([tests/test_rllib.py:6-15]())

Uses `@pytest.mark.skipif(cant_import("ray"))` to only run when RLlib is available. Loads configuration from `tests/fixtures/test_rllib.yaml` [tests/fixtures/test_rllib.yaml:1-40](), which defines PPO hyperparameters, stop criteria (100 timesteps), and environment settings.

**Sample Factory Tests** ([tests/test_sample_factory.py:6-18]())

Tests Sample Factory integration by passing command-line arguments including `--train_for_env_steps=1000` and `--device=cpu` to ensure CPU-only testing.

Sources: [tests/test_sb3_training.py](), [tests/test_rllib.py](), [tests/test_sample_factory.py](), [tests/fixtures/test_rllib.yaml]()

## ONNX Export Verification

The ONNX export tests validate that trained PyTorch models can be correctly converted to ONNX format for deployment in Godot, ensuring output equivalence between PyTorch and ONNX inference.

**ONNX Export Test Workflow**

```mermaid
graph TB
    subgraph "test_sb3_onnx_export.py:test_pytorch_vs_onnx()"
        TestFunc["test_pytorch_vs_onnx(env_name, port)"]
        CreateEnv["StableBaselinesGodotEnv(env_path, port)"]
        CreatePPO["PPO('MultiInputPolicy', env, n_steps=32)"]
        Export["export_model_as_onnx(ppo, f'{env_name}_tmp.onnx')"]
        Verify["verify_onnx_export(ppo, f'{env_name}_tmp.onnx')"]
        Cleanup["os.remove(f'{env_name}_tmp.onnx')"]
    end
    
    TestFunc --> CreateEnv
    CreateEnv --> CreatePPO
    CreatePPO --> Export
    Export --> Verify
    Verify --> Cleanup
    
    subgraph "export_model_as_onnx() Components"
        OnnxablePolicy["OnnxablePolicy(torch.nn.Module)"]
        Forward["forward(obs, state_ins)"]
        ForwardPPO["forward_ppo(obs, state_ins)"]
        ForwardSAC["forward_sac(observation, state_ins)"]
        TorchExport["torch.onnx.export(opset_version=17)"]
    end
    
    Export --> OnnxablePolicy
    OnnxablePolicy --> Forward
    Forward --> ForwardPPO
    Forward --> ForwardSAC
    OnnxablePolicy --> TorchExport
    
    subgraph "verify_onnx_export() Process"
        LoadONNX["onnx.load(onnx_model_path)"]
        CheckModel["onnx.checker.check_model()"]
        CreateSession["ort.InferenceSession()"]
        SampleObs["ppo.observation_space.sample()"]
        RunSB3["sb3_model(obs2, deterministic=True)"]
        RunORT["ort_sess.run()"]
        Compare["np.allclose(action_sb3, action_onnx, atol=1e-5)"]
    end
    
    Verify --> LoadONNX
    LoadONNX --> CheckModel
    CheckModel --> CreateSession
    CreateSession --> SampleObs
    SampleObs --> RunSB3
    SampleObs --> RunORT
    RunSB3 --> Compare
    RunORT --> Compare
```

**Export Functions** ([godot_rl/wrappers/onnx/stable_baselines_export.py:48-102]())

The `export_model_as_onnx()` function creates an `OnnxablePolicy` wrapper [godot_rl/wrappers/onnx/stable_baselines_export.py:6-45]() that extracts the policy network components and exports them with:
- Input names: observation keys + `"state_ins"`
- Output names: `"output"`, `"state_outs"`
- Dynamic axes for batch processing
- ONNX opset version 17

**Verification Functions** ([godot_rl/wrappers/onnx/stable_baselines_export.py:104-136]())

The `verify_onnx_export()` function runs 10 test iterations comparing PyTorch and ONNX inference:
1. Samples random observations from `ppo.observation_space`
2. Runs inference with SB3 policy: `sb3_model(obs2, deterministic=True)`
3. Runs inference with ONNX runtime: `ort_sess.run()`
4. Asserts output equivalence: `np.allclose(action_sb3, action_onnx, atol=1e-5)`

The verification skips Discrete/MultiDiscrete action spaces since ONNX outputs action logits while SB3 outputs discrete action indices.

Sources: [tests/test_sb3_onnx_export.py](), [godot_rl/wrappers/onnx/stable_baselines_export.py]()

## Performance Benchmarking

The `benchmark_env.py` script measures environment throughput in interactions per second (IPS) across different framerate configurations. Framerate settings control simulation speed: lower values = faster simulation = higher IPS.

**Benchmark Script Structure**

```mermaid
graph TB
    subgraph "benchmark_env.py Main Loop"
        Config["Configuration<br/>N_STEPS=100<br/>show_window=False<br/>env_path='ball_chase.x86_64'"]
        Framerates["framerates = [1, 2, 5, 10, 15, 20, 30, 60, 120, 240, 480]"]
        Ports["ports = range(12008, 12008+len(framerates))"]
    end
    
    Config --> Framerates
    Framerates --> Ports
    
    subgraph "For Each Framerate"
        CreateEnv["GodotEnv(env_path, port, framerate, show_window)"]
        Reset["env.reset()"]
        GetNumEnvs["n_envs = env.num_envs"]
        StartTimer["start = time.time()"]
        
        subgraph "Inner Loop: N_STEPS iterations"
            SampleActions["actions = [action_space.sample() for _ in range(n_envs)]"]
            Step["env.step(actions)"]
        end
        
        CalcIPS["ips = (N_STEPS * n_envs) / (time.time() - start)"]
        StoreResult["results[framerate] = ips"]
        CloseEnv["env.close()"]
    end
    
    Ports --> CreateEnv
    CreateEnv --> Reset
    Reset --> GetNumEnvs
    GetNumEnvs --> StartTimer
    StartTimer --> SampleActions
    SampleActions --> Step
    Step --> CalcIPS
    CalcIPS --> StoreResult
    StoreResult --> CloseEnv
    
    subgraph "Output"
        PrintResults["Print: 'Average IPS of {ips} at framerate of {framerate}'"]
    end
    
    CloseEnv --> PrintResults
```

**Benchmark Workflow** ([tests/benchmark_env.py:11-57]())

The script iterates through framerate values from 1 (fastest) to 480 (slowest):
1. Creates `GodotEnv` with `show_window=False` for each framerate on a unique port
2. Runs `N_STEPS=100` steps with random actions sampled from `action_space`
3. Calculates IPS: `total_steps / elapsed_time` where `total_steps = N_STEPS * n_envs`
4. Stores results in dictionary: `results[framerate] = ips`
5. Prints performance summary for each configuration

The benchmark measures raw environment throughput without RL algorithm overhead. For more details on performance analysis and typical IPS ranges, see section 7.3.

Sources: [tests/benchmark_env.py]()

## CI/CD Infrastructure Overview

Godot RL Agents uses GitHub Actions for continuous integration, running separate test jobs for different framework configurations to handle dependency conflicts. The complete CI/CD implementation is detailed in section 7.2.

**CI Job Matrix**

| Job Name | OS | Python Versions | Frameworks | Install Command |
|----------|-------|----------------|------------|-----------------|
| `tests_ubuntu` | ubuntu-latest | 3.8, 3.9, 3.10.10 | SB3, Sample Factory | `pip install .[test,sf]` |
| `tests_windows` | windows-latest | 3.8, 3.9, 3.10.10 | SB3 only | `pip install .[test]` |
| `tests_ubuntu_rllib` | ubuntu-latest | 3.8, 3.9, 3.10.10 | RLlib | `pip uninstall -y stable-baselines3 gymnasium`<br/>`pip install "ray[rllib]<=2.38.0"` |
| `tests_windows_rllib` | windows-latest | 3.8, 3.9, 3.10.10 | RLlib | `pip uninstall -y stable-baselines3 gymnasium`<br/>`pip install "ray[rllib]<=2.38.0"` |

**Key CI Configuration Details**

The RLlib test jobs [.github/workflows/test-ci.yml:77-80]() explicitly uninstall `stable-baselines3` and `gymnasium` before installing `ray[rllib]` to prevent dependency conflicts. This separation ensures that:
- SB3/Sample Factory tests run with `gymnasium` (VecEnv interface)
- RLlib tests run with `ray[rllib]` (VectorEnv interface)
- Tests never execute in an incompatible environment

All jobs execute:
1. `actions/checkout@v3` - Clone repository
2. `actions/setup-python@v4` - Install Python version
3. `make download_examples` - Download test environments via `gdrl.env_from_hub`
4. `make test` - Run `pytest tests/`

Sources: [.github/workflows/test-ci.yml]()

## Running Tests Locally

To run the test suite locally:

1. Install the package with test dependencies:
```bash
pip install .[test]  # For SB3 tests
pip install .[test,sf]  # To include Sample Factory tests
```

2. Download the example environments:
```bash
make download_examples
```
or manually:
```bash
gdrl.env_from_hub -r edbeeching/godot_rl_BallChase
# Repeat for other environments
```

3. Run the tests:
```bash
make test
```
or directly with pytest:
```bash
pytest tests/
```

For running specific tests:
```bash
pytest tests/test_godot_env.py
pytest tests/test_sb3_training.py -v
```

## Writing New Tests

When developing new features for Godot RL Agents, follow these testing guidelines:

1. Use pytest parametrization for testing with multiple configurations:
```python
@pytest.mark.parametrize(
    "env_name,port",
    [
        ("BallChase", 12008),
        ("FPS", 12009),
        # Add more environments as needed
    ],
)
def test_function(env_name, port):
    # Test implementation
```

2. Use conditional skip markers when dependencies are optional:
```python
@pytest.mark.skipif(cant_import("ray"), reason="ray[rllib] is not available")
def test_rllib_function():
    # Test implementation
```

3. For benchmarks, test with different framerate settings to understand performance characteristics.

4. When testing model exports, verify both export success and output equivalence.

## Benchmarking Best Practices

When benchmarking Godot RL Agents:

1. Test with multiple framerate settings (lower = faster simulation)
2. Measure baseline performance with simple environments first
3. Consider both training throughput (steps per second) and inference performance
4. Compare performance across different hardware configurations when possible
5. For training benchmarks, use the `--speedup` parameter to accelerate environment execution
6. For deployment benchmarks, test ONNX models directly in Godot

The following table shows typical performance ranges for different environment complexities:

| Environment Complexity | Typical IPS Range (CPU) | Factors Affecting Performance |
|------------------------|-------------------------|------------------------------|
| Simple (e.g., BallChase) | 500-2000 | Observation size, action space size |
| Medium (e.g., FPS, Racer) | 100-500 | Physics complexity, scene size |
| Complex (e.g., 3DCarParking) | 50-200 | Rendering complexity, NPC count |

Sources: [tests/benchmark_env.py]()

---

# Page: Test Suite Architecture

# Test Suite Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [godot_rl/download_utils/from_hub.py](godot_rl/download_utils/from_hub.py)
- [godot_rl/wrappers/onnx/__init__.py](godot_rl/wrappers/onnx/__init__.py)
- [godot_rl/wrappers/onnx/stable_baselines_export.py](godot_rl/wrappers/onnx/stable_baselines_export.py)
- [scripts/get_all_examples_from_hub.sh](scripts/get_all_examples_from_hub.sh)
- [tests/benchmark_env.py](tests/benchmark_env.py)
- [tests/fixtures/test_rllib.yaml](tests/fixtures/test_rllib.yaml)
- [tests/test_action_space_preprocessor.py](tests/test_action_space_preprocessor.py)
- [tests/test_call_method.py](tests/test_call_method.py)
- [tests/test_godot_env.py](tests/test_godot_env.py)
- [tests/test_rllib.py](tests/test_rllib.py)
- [tests/test_sample_factory.py](tests/test_sample_factory.py)
- [tests/test_sb3_onnx_export.py](tests/test_sb3_onnx_export.py)
- [tests/test_sb3_training.py](tests/test_sb3_training.py)

</details>



## Purpose and Scope

This document describes the test suite architecture for the Godot RL Agents system. It covers the organization of tests, parametrized testing strategies, framework-specific test isolation due to dependency conflicts, test fixtures, and CI/CD integration. For information about the CI/CD workflows themselves, see [Continuous Integration Workflows](#7.2). For performance measurement details, see [Performance Benchmarking](#7.3).

The test suite validates the core communication layer, framework-specific wrappers, ONNX export functionality, and action space processing across multiple example environments and RL frameworks.

Sources: [.github/workflows/test-ci.yml](), [tests/test_godot_env.py](), [tests/test_sb3_training.py]()

---

## Test Organization

The test suite is organized into several categories:

| Test Category | File(s) | Purpose |
|---------------|---------|---------|
| Core Environment | `test_godot_env.py` | Validates `GodotEnv` communication protocol |
| SB3 Training | `test_sb3_training.py` | Tests Stable Baselines 3 wrapper and training |
| RLLib Training | `test_rllib.py` | Tests Ray RLLib wrapper and training |
| Sample Factory Training | `test_sample_factory.py` | Tests Sample Factory wrapper and training |
| ONNX Export | `test_sb3_onnx_export.py` | Validates ONNX conversion and correctness |
| Action Space Processing | `test_action_space_preprocessor.py` | Tests action space flattening logic |
| Performance Benchmarking | `benchmark_env.py` | Measures interactions per second (IPS) |
| Remote Method Calls | `test_call_method.py` | Tests Godot callable invocation |

All tests use `pytest` as the test runner and leverage parametrization to run the same test logic across multiple environments and configurations.

Sources: [tests/]()

---

## Parametrized Testing Strategy

### pytest.mark.parametrize Usage

The test suite extensively uses `pytest.mark.parametrize` to run identical test logic across multiple environments and configurations. This reduces code duplication and ensures comprehensive coverage.

**Example: Core Environment Testing**

```
@pytest.mark.parametrize(
    "env_name,port,n_agents",
    [
        ("BallChase", 12008, 16),
        ("FPS", 12009, 8),
        ("JumperHard", 12010, 16),
        ("Racer", 12011, 8),
        ("FlyBy", 12012, 16),
    ],
)
def test_env_ij(env_name, port, n_agents):
    env_path = f"examples/godot_rl_{env_name}/bin/{env_name}.x86_64"
    env = GodotEnv(env_path=env_path, port=port)
    # ... test logic
```

[tests/test_godot_env.py:6-18]()

**Test Parametrization Diagram**

```mermaid
graph TB
    subgraph "Test Function Definition"
        TestFunc["test_env_ij(env_name, port, n_agents)"]
    end
    
    subgraph "pytest.mark.parametrize Decorator"
        Params["Parameters:<br/>env_name, port, n_agents"]
    end
    
    subgraph "Test Execution"
        Exec1["Test Run 1:<br/>BallChase, 12008, 16"]
        Exec2["Test Run 2:<br/>FPS, 12009, 8"]
        Exec3["Test Run 3:<br/>JumperHard, 12010, 16"]
        Exec4["Test Run 4:<br/>Racer, 12011, 8"]
        Exec5["Test Run 5:<br/>FlyBy, 12012, 16"]
    end
    
    Params --> TestFunc
    TestFunc --> Exec1
    TestFunc --> Exec2
    TestFunc --> Exec3
    TestFunc --> Exec4
    TestFunc --> Exec5
```

### Port Management

Each test uses a unique port number to prevent conflicts when multiple tests run in parallel or sequentially. Port ranges are allocated by test category:

| Test Category | Port Range | Example |
|---------------|------------|---------|
| Core Env (order_ij) | 12008-12012 | `BallChase: 12008` |
| Core Env (order_ji) | 13008-13012 | `BallChase: 13008` |
| SB3 Training | 12000-13400 | `BallChase: 12000 + n_parallel` |
| ONNX Export | 12008-12017 | `BallChase: 12008` |

Sources: [tests/test_godot_env.py:6-14](), [tests/test_sb3_training.py:8-21]()

---

## Framework-Specific Test Isolation

### Dependency Conflicts

The test suite must handle a critical dependency conflict: **Stable Baselines 3 and Ray RLLib cannot coexist in the same environment** due to incompatible `gymnasium` version requirements. This conflict necessitates framework-specific test isolation.

**Dependency Conflict Diagram**

```mermaid
graph TB
    subgraph "Virtual Environment Incompatibility"
        SB3Deps["Stable Baselines 3<br/>requires gymnasium>=0.28"]
        RLLibDeps["Ray RLLib<br/>requires gymnasium<0.28"]
        Conflict["CONFLICT:<br/>Cannot install both"]
    end
    
    subgraph "Solution: Separate CI Jobs"
        Job1["tests_ubuntu<br/>SB3 + Sample Factory"]
        Job2["tests_ubuntu_rllib<br/>RLLib only"]
        Job3["tests_windows<br/>SB3 only"]
        Job4["tests_windows_rllib<br/>RLLib only"]
    end
    
    SB3Deps --> Conflict
    RLLibDeps --> Conflict
    
    Conflict --> Job1
    Conflict --> Job2
    Conflict --> Job3
    Conflict --> Job4
```

### Skip Conditions

Tests use `pytest.mark.skipif` to conditionally skip based on available dependencies:

**SB3 Tests Skip if RLLib Present:**
```python
@pytest.mark.skipif(can_import("ray"), reason="rllib and sb3 are not compatable")
```
[tests/test_sb3_training.py:7]()

**RLLib Tests Skip if Ray Unavailable:**
```python
@pytest.mark.skipif(cant_import("ray"), reason="ray[rllib] is not available")
```
[tests/test_rllib.py:6]()

### CI Job Separation

The GitHub Actions workflow defines separate jobs for each framework:

| Job Name | Python Versions | Frameworks Installed | OS |
|----------|----------------|---------------------|-----|
| `tests_ubuntu` | 3.8, 3.9, 3.10.10 | SB3 + Sample Factory | ubuntu-latest |
| `tests_ubuntu_rllib` | 3.8, 3.9, 3.10.10 | Ray RLLib | ubuntu-latest |
| `tests_windows` | 3.8, 3.9, 3.10.10 | SB3 | windows-latest |
| `tests_windows_rllib` | 3.8, 3.9, 3.10.10 | Ray RLLib | windows-latest |

**Installation Steps for RLLib Jobs:**
```yaml
- name: Install Rllib
  run: |
    pip uninstall -y stable-baselines3 gymnasium
    pip install "ray[rllib]<=2.38.0"
    pip install onnx==1.16.1
```
[.github/workflows/test-ci.yml:77-81]()

Sources: [.github/workflows/test-ci.yml:60-117](), [tests/test_sb3_training.py:7](), [tests/test_rllib.py:6]()

---

## Test Fixtures and Environment Setup

### Example Environment Download

Tests require Godot executable environments to run. These are downloaded from Hugging Face Hub before test execution:

**CI Download Step:**
```yaml
- name: Download examples
  run: |
    make download_examples
```
[.github/workflows/test-ci.yml:27-29]()

**Download Script:**
```bash
EXAMPLE_NAMES=(BallChase FPS FlyBy JumperHard Racer Ships Racer ItemSortingCart AirHockey "3DCarParking" DownFall) 
for EXAMPLE in ${EXAMPLE_NAMES[@]}; do
    echo "Downloading example: $EXAMPLE"
    gdrl.env_from_hub -r edbeeching/godot_rl_$EXAMPLE
    chmod +x examples/godot_rl_$EXAMPLE/bin/$EXAMPLE.x86_64
done
```
[scripts/get_all_examples_from_hub.sh:3-9]()

The `gdrl.env_from_hub` command wraps the `load_from_hf` function:
```python
def load_from_hf(dir_path: str, repo_id: str):
    temp = repo_id.split("/")
    repo_name = temp[1]
    local_dir = os.path.join(dir_path, repo_name)
    Repository(local_dir, repo_id, repo_type="dataset")
```
[godot_rl/download_utils/from_hub.py:7-12]()

### Configuration Fixtures

RLLib tests use YAML configuration fixtures:

```yaml
algorithm: PPO
stop:
    episode_reward_mean: 5000
    training_iteration: 1000
    timesteps_total: 100
config:
    env: godot
    env_config:
        framerate: null
        show_window: false
        seed: 0
    framework: torch
    num_workers: 1
    num_envs_per_worker: 16
```
[tests/fixtures/test_rllib.yaml:1-29]()

**Test Loading Fixture:**
```python
args.config_file = "tests/fixtures/test_rllib.yaml"
args.env_path = "examples/godot_rl_JumperHard/bin/JumperHard.x86_64"
```
[tests/test_rllib.py:12-13]()

Sources: [.github/workflows/test-ci.yml:27-29](), [scripts/get_all_examples_from_hub.sh:3-9](), [tests/fixtures/test_rllib.yaml]()

---

## Core Environment Testing

The core environment tests validate the `GodotEnv` class communication protocol, focusing on two action ordering modes: `order_ij=True` and `order_ij=False`.

### Action Ordering Modes

**Test Flow Diagram**

```mermaid
sequenceDiagram
    participant Test as "test_env_ij / test_env_ji"
    participant GodotEnv as "GodotEnv"
    participant Executable as "Godot Executable"
    
    Note over Test: Setup Phase
    Test->>GodotEnv: __init__(env_path, port)
    GodotEnv->>Executable: Launch subprocess
    Executable-->>GodotEnv: TCP handshake
    
    Note over Test: Reset Loop (2 episodes)
    loop j in range(2)
        Test->>GodotEnv: reset()
        GodotEnv-->>Test: obs, info
        Test->>Test: assert len(obs) == n_envs
        
        loop i in range(10)
            Test->>Test: action = [action_space.sample() for _ in range(n_envs)]
            alt order_ij=True
                Test->>GodotEnv: step(action, order_ij=True)
            else order_ji=False
                Test->>Test: action = list(zip(*action))
                Test->>GodotEnv: step(action)
            end
            
            GodotEnv-->>Test: obs, reward, term, trunc, info
            
            Note over Test: Validation
            Test->>Test: assert len(obs) == n_envs
            Test->>Test: assert isinstance(reward[0], (float, int))
            Test->>Test: assert isinstance(term[0], bool)
            Test->>Test: assert isinstance(info[0], dict)
        end
    end
    
    Test->>GodotEnv: close()
    GodotEnv->>Executable: Terminate subprocess
```

### Test Implementation

**test_env_ij (order_ij=True):**
```python
def test_env_ij(env_name, port, n_agents):
    env_path = f"examples/godot_rl_{env_name}/bin/{env_name}.x86_64"
    env = GodotEnv(env_path=env_path, port=port)
    
    action_space = env.action_space
    n_envs = env.num_envs
    
    for j in range(2):
        obs, info = env.reset()
        assert len(obs) == n_envs
        for i in range(10):
            action = [action_space.sample() for _ in range(n_envs)]
            obs, reward, term, trunc, info = env.step(action, order_ij=True)
            
            assert len(obs) == n_envs
            assert len(reward) == n_envs
            assert isinstance(reward[0], (float, int))
            assert isinstance(term[0], bool)
            assert isinstance(info[0], dict)
    
    env.close()
```
[tests/test_godot_env.py:16-42]()

**test_env_ji (order_ij=False):**
```python
def test_env_ji(env_name, port, n_agents):
    env_path = f"examples/godot_rl_{env_name}/bin/{env_name}.x86_64"
    env = GodotEnv(env_path=env_path, port=port)
    
    action_space = env.action_space
    n_envs = env.num_envs
    assert n_envs == n_agents
    for j in range(2):
        obs, info = env.reset()
        for i in range(10):
            action = [action_space.sample() for _ in range(n_envs)]
            action = list(zip(*action))  # Transpose for order_ji=False
            obs, reward, term, trunc, info = env.step(action)
            
            # Same assertions as test_env_ij
    
    env.close()
```
[tests/test_godot_env.py:55-82]()

### Validation Assertions

| Assertion | Purpose |
|-----------|---------|
| `len(obs) == n_envs` | Verifies all agents return observations |
| `len(reward) == n_envs` | Verifies all agents return rewards |
| `isinstance(reward[0], (float, int))` | Validates reward type |
| `isinstance(term[0], bool)` | Validates termination flag type |
| `isinstance(info[0], dict)` | Validates info dictionary type |
| `n_envs == n_agents` | Confirms expected agent count (order_ji only) |

Sources: [tests/test_godot_env.py:16-82]()

---

## Framework-Specific Training Tests

### Stable Baselines 3 Training Tests

SB3 training tests validate the `StableBaselinesGodotEnv` wrapper and training pipeline with multiple parallel environments.

**Parametrization Structure:**
```python
@pytest.mark.skipif(can_import("ray"), reason="rllib and sb3 are not compatable")
@pytest.mark.parametrize(
    "env_name,port",
    [
        ("BallChase", 12000),
        ("FPS", 12100),
        ("JumperHard", 12200),
        ("Racer", 12300),
        ("FlyBy", 12400),
        ("3DCarParking", 12600),
        ("AirHockey", 12800),
        ("ItemSortingCart", 13000),
        ("Ships", 13200),
        ("DownFall", 13400),
    ],
)
@pytest.mark.parametrize("n_parallel", [1, 2, 4])
def test_sb3_training(env_name, port, n_parallel):
    # Test logic
```
[tests/test_sb3_training.py:7-24]()

This creates **30 test runs** (10 environments × 3 parallelization levels).

**Test Implementation:**
```python
def test_sb3_training(env_name, port, n_parallel):
    from godot_rl.wrappers.stable_baselines_wrapper import stable_baselines_training
    
    args, extras = get_args()
    args.env = "gdrl"
    args.env_path = f"examples/godot_rl_{env_name}/bin/{env_name}.x86_64"
    args.experiment_name = f"test_{env_name}_{n_parallel}"
    args.speedup = 8
    starting_port = port + n_parallel
    
    stable_baselines_training(args, extras, n_steps=2, port=starting_port, n_parallel=n_parallel)
```
[tests/test_sb3_training.py:24-34]()

### RLLib Training Tests

RLLib tests use configuration fixtures and validate the `RayVectorGodotEnv` wrapper:

```python
@pytest.mark.skipif(cant_import("ray"), reason="ray[rllib] is not available")
def test_rllib_training():
    from godot_rl.main import get_args
    from godot_rl.wrappers.ray_wrapper import rllib_training
    
    args, extras = get_args()
    args.config_file = "tests/fixtures/test_rllib.yaml"
    args.env_path = "examples/godot_rl_JumperHard/bin/JumperHard.x86_64"
    
    rllib_training(args, extras)
```
[tests/test_rllib.py:6-15]()

### Sample Factory Training Tests

Sample Factory tests validate the `SampleFactoryEnvWrapper`:

```python
@pytest.mark.skipif(cant_import("sample_factory"), reason="sample_factory is not available")
def test_sample_factory_training():
    from examples.sample_factory_example import get_args
    from godot_rl.wrappers.sample_factory_wrapper import sample_factory_training
    
    args, extras = get_args()
    args.env_path = "examples/godot_rl_JumperHard/bin/JumperHard.x86_64"
    extras = []
    extras.append("--env=gdrl")
    extras.append("--train_for_env_steps=1000")
    extras.append("--device=cpu")
    
    sample_factory_training(args, extras)
```
[tests/test_sample_factory.py:6-18]()

Sources: [tests/test_sb3_training.py](), [tests/test_rllib.py](), [tests/test_sample_factory.py]()

---

## ONNX Export Verification

ONNX export tests validate that models exported to ONNX format produce identical outputs to the original PyTorch models.

### Test Architecture

**ONNX Verification Flow**

```mermaid
graph TB
    subgraph "Test Setup"
        CreateEnv["StableBaselinesGodotEnv<br/>(env_path, port)"]
        CreatePPO["PPO('MultiInputPolicy', env,<br/>n_steps=32)"]
    end
    
    subgraph "Export Phase"
        ExportONNX["export_model_as_onnx()<br/>→ {env_name}_tmp.onnx"]
        CreateONNXable["OnnxablePolicy<br/>(features_extractor, mlp_extractor,<br/>action_net, value_net)"]
        TorchExport["torch.onnx.export()<br/>opset_version=17"]
    end
    
    subgraph "Verification Phase"
        LoadONNX["onnx.load() + onnx.checker.check_model()"]
        CreateORTSession["ort.InferenceSession<br/>(CPUExecutionProvider)"]
        
        loop["Loop: 10 iterations"]
        SampleObs["Sample random observation"]
        SB3Forward["SB3: action_sb3 = model(obs, deterministic=True)"]
        ONNXForward["ONNX: action_onnx = ort_sess.run(obs, state_ins)"]
        Compare["np.allclose(action_sb3, action_onnx, atol=1e-5)"]
    end
    
    subgraph "Cleanup"
        RemoveFile["os.remove({env_name}_tmp.onnx)"]
    end
    
    CreateEnv --> CreatePPO
    CreatePPO --> ExportONNX
    ExportONNX --> CreateONNXable
    CreateONNXable --> TorchExport
    
    TorchExport --> LoadONNX
    LoadONNX --> CreateORTSession
    CreateORTSession --> loop
    
    loop --> SampleObs
    SampleObs --> SB3Forward
    SampleObs --> ONNXForward
    SB3Forward --> Compare
    ONNXForward --> Compare
    
    Compare --> RemoveFile
```

### Test Implementation

```python
@pytest.mark.skipif(can_import("ray"), reason="rllib and sb3 are not compatable")
@pytest.mark.parametrize(
    "env_name,port",
    [
        ("BallChase", 12008),
        ("FPS", 12009),
        ("JumperHard", 12010),
        # ... 10 environments total
    ],
)
def test_pytorch_vs_onnx(env_name, port):
    from stable_baselines3 import PPO
    from godot_rl.wrappers.onnx.stable_baselines_export import export_model_as_onnx, verify_onnx_export
    from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv
    
    env_path = f"examples/godot_rl_{env_name}/bin/{env_name}.x86_64"
    env = StableBaselinesGodotEnv(env_path, port=port)
    
    ppo = PPO("MultiInputPolicy", env, ent_coef=0.0001, verbose=2, n_steps=32)
    
    export_model_as_onnx(ppo, f"{env_name}_tmp.onnx")
    verify_onnx_export(ppo, f"{env_name}_tmp.onnx")
    os.remove(f"{env_name}_tmp.onnx")
```
[tests/test_sb3_onnx_export.py:8-44]()

### OnnxablePolicy Class

The `OnnxablePolicy` class wraps SB3 models for ONNX export:

```python
class OnnxablePolicy(torch.nn.Module):
    def __init__(
        self,
        obs_keys=None,
        features_extractor=None,
        mlp_extractor=None,
        action_net=None,
        value_net=None,
        use_obs_array=None,
        actor=None,
    ):
        super().__init__()
        # Store references to SB3 policy components
    
    def forward_ppo(self, obs, state_ins):
        features = self.features_extractor(obs)
        action_hidden, value_hidden = self.mlp_extractor(features)
        return self.action_net(action_hidden), state_ins
```
[godot_rl/wrappers/onnx/stable_baselines_export.py:6-39]()

### Verification Logic

The `verify_onnx_export` function runs 10 test iterations comparing outputs:

```python
def verify_onnx_export(ppo: PPO, onnx_model_path: str, num_tests=10, use_obs_array: bool = False):
    import numpy as np
    import onnx
    import onnxruntime as ort
    
    onnx_model = onnx.load(onnx_model_path)
    onnx.checker.check_model(onnx_model)
    
    sb3_model = ppo.policy.to("cpu")
    ort_sess = ort.InferenceSession(onnx_model_path, providers=["CPUExecutionProvider"])
    
    for i in range(num_tests):
        obs = np.expand_dims(ppo.observation_space.sample(), axis=0)
        obs2 = torch.tensor(obs)
        
        with torch.no_grad():
            action_sb3, _, _ = sb3_model(obs2, deterministic=True)
        
        action_onnx, state_outs = ort_sess.run(None, {**obs, "state_ins": np.array([0.0])})
        assert np.allclose(action_sb3, action_onnx, atol=1e-5), "Mismatch in action output"
```
[godot_rl/wrappers/onnx/stable_baselines_export.py:104-134]()

### Limitations

ONNX verification skips `Discrete` and `MultiDiscrete` action spaces because ONNX outputs action logits (continuous values) while SB3 outputs sampled discrete actions (integers):

```python
if not isinstance(model.action_space, (spaces.Discrete, spaces.MultiDiscrete)):
    verify_onnx_export(model, onnx_model_path, use_obs_array=use_obs_array)
```
[godot_rl/wrappers/onnx/stable_baselines_export.py:100-101]()

Sources: [tests/test_sb3_onnx_export.py](), [godot_rl/wrappers/onnx/stable_baselines_export.py:48-136]()

---

## Action Space Preprocessor Tests

The `ActionSpaceProcessor` tests validate the flattening logic for complex `Tuple` action spaces.

### Test Cases

```python
@pytest.mark.parametrize(
    "action_space",
    [
        Tuple([Box(-1, 1, shape=[7]), Box(-1, 1, shape=[11])]),
        Tuple([Box(-1, 1, shape=[7]), Discrete(2)]),
        Tuple([Discrete(2), Discrete(2)]),
        Tuple([Discrete(2), Discrete(2), Box(-1, 1, shape=[11])]),
    ],
)
def test_action_space_preprocessor(action_space):
    # Test logic
```
[tests/test_action_space_preprocessor.py:7-15]()

### Expected Output Calculation

The test calculates the expected flattened size:

```python
expected_output = 0

for space in action_space.spaces:
    if isinstance(space, Box):
        assert len(space.shape) == 1
        expected_output += space.shape[0]
    elif isinstance(space, Discrete):
        if space.n > 2:
            raise NotImplementedError
        expected_output += 1

preprocessor = ActionSpaceProcessor(action_space, True)
assert expected_output == preprocessor.action_space.shape[0]
```
[tests/test_action_space_preprocessor.py:17-31]()

**Action Space Transformation Example:**

| Input Space | Flatten Mode | Output Space | Expected Size |
|-------------|--------------|--------------|---------------|
| `Tuple([Box(7), Box(11)])` | `True` | `Box(18)` | 7 + 11 = 18 |
| `Tuple([Box(7), Discrete(2)])` | `True` | `Box(8)` | 7 + 1 = 8 |
| `Tuple([Discrete(2), Discrete(2)])` | `True` | `Box(2)` | 1 + 1 = 2 |
| `Tuple([Box(7), Discrete(2)])` | `False` | `Tuple([Box(7), Discrete(2)])` | Original |

Sources: [tests/test_action_space_preprocessor.py]()

---

## Performance Benchmarking

The `benchmark_env.py` script measures interactions per second (IPS) across different framerate configurations.

### Benchmark Configuration

```python
show_window = False
framerates = [1, 2, 5, 10, 15, 20, 30, 60, 120, 240, 480]
ports = list(range(12008, 12008 + len(framerates)))
N_STEPS = 100
env_path = "envs/example_envs/builds/BallChase/ball_chase.x86_64"
```
[tests/benchmark_env.py:12-28]()

**Note:** Framerate values are "counter intuitive" — lower values result in higher simulation speeds [tests/benchmark_env.py:25]().

### Benchmark Loop

```python
for framerate, port in zip(framerates, ports):
    env = GodotEnv(
        env_path=env_path,
        port=port,
        framerate=framerate,
        show_window=show_window,
    )
    obs = env.reset()
    
    n_envs = env.num_envs
    action_space = env.action_space
    start = time.time()
    for i in range(N_STEPS):
        actions = [action_space.sample() for _ in range(n_envs)]
        _ = env.step(actions)
    
    total_steps = N_STEPS * n_envs
    ips = total_steps / (time.time() - start)
    
    results[framerate] = ips
    env.close()

for framerate, ips in results.items():
    print(f"Average IPS of {ips} in at framerate of {framerate}")
```
[tests/benchmark_env.py:32-57]()

### Metrics Calculation

| Metric | Formula | Purpose |
|--------|---------|---------|
| `total_steps` | `N_STEPS × n_envs` | Total environment interactions |
| `ips` | `total_steps / elapsed_time` | Interactions per second |

**Benchmark Metrics Flow:**

```mermaid
graph LR
    subgraph "Input Parameters"
        Framerate["framerate<br/>(1, 2, 5, ..., 480)"]
        NSteps["N_STEPS = 100"]
    end
    
    subgraph "Environment"
        GodotEnv["GodotEnv<br/>(env_path, port, framerate)"]
        NumEnvs["n_envs<br/>(from env)"]
    end
    
    subgraph "Measurement"
        Timer["time.time()"]
        Loop["for i in range(N_STEPS):<br/>actions = sample()<br/>step(actions)"]
        Elapsed["elapsed = time.time() - start"]
    end
    
    subgraph "Calculation"
        TotalSteps["total_steps = N_STEPS × n_envs"]
        IPS["ips = total_steps / elapsed"]
    end
    
    Framerate --> GodotEnv
    NSteps --> Loop
    GodotEnv --> NumEnvs
    NumEnvs --> TotalSteps
    
    Timer --> Loop
    Loop --> Elapsed
    
    NSteps --> TotalSteps
    TotalSteps --> IPS
    Elapsed --> IPS
```

Sources: [tests/benchmark_env.py]()

---

## Remote Method Call Testing

The `test_call_method.py` script validates the `GodotEnv.call()` method, which invokes remote callables on Godot-side AIControllers.

### Test Implementation

```python
env = GodotEnv()
obs = env.reset()
obs, reward, done, info = env.step([env.action_space.sample() for _ in range(env.num_envs)])

returns = env.call("remote_callable")

print(returns)
```
[tests/test_call_method.py:10-17]()

The `call()` method sends a JSON message to Godot requesting execution of a named callable and returns the results. This enables Python-side tests to invoke custom Godot-side logic for validation purposes.

Sources: [tests/test_call_method.py]()

---

## CI/CD Integration

### GitHub Actions Workflow Structure

The test suite integrates with GitHub Actions via `.github/workflows/test-ci.yml`, defining four parallel jobs:

**CI Jobs Diagram:**

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["push: main"]
        PR["pull_request: main"]
    end
    
    subgraph "Job Matrix"
        Job1["tests_ubuntu<br/>Python: 3.8, 3.9, 3.10.10<br/>OS: ubuntu-latest<br/>Frameworks: SB3 + SF"]
        Job2["tests_windows<br/>Python: 3.8, 3.9, 3.10.10<br/>OS: windows-latest<br/>Frameworks: SB3"]
        Job3["tests_ubuntu_rllib<br/>Python: 3.8, 3.9, 3.10.10<br/>OS: ubuntu-latest<br/>Frameworks: RLLib"]
        Job4["tests_windows_rllib<br/>Python: 3.8, 3.9, 3.10.10<br/>OS: windows-latest<br/>Frameworks: RLLib"]
    end
    
    subgraph "Job Steps"
        Checkout["actions/checkout@v3"]
        SetupPython["actions/setup-python@v4"]
        InstallDeps["pip install .[test,sf] or .[test]"]
        UninstallSB3["pip uninstall stable-baselines3 gymnasium<br/>(RLLib jobs only)"]
        InstallRLLib["pip install ray[rllib]<=2.38.0<br/>(RLLib jobs only)"]
        Download["make download_examples"]
        RunTests["make test"]
    end
    
    Push --> Job1
    Push --> Job2
    Push --> Job3
    Push --> Job4
    
    PR --> Job1
    PR --> Job2
    PR --> Job3
    PR --> Job4
    
    Job1 --> Checkout
    Job2 --> Checkout
    Job3 --> Checkout
    Job4 --> Checkout
    
    Checkout --> SetupPython
    SetupPython --> InstallDeps
    
    InstallDeps --> Download
    InstallDeps --> UninstallSB3
    UninstallSB3 --> InstallRLLib
    InstallRLLib --> Download
    
    Download --> RunTests
```

### Job Execution Steps

**Standard Jobs (SB3/SF):**
1. Checkout repository
2. Setup Python
3. Install dependencies: `pip install .[test,sf]` (Ubuntu) or `pip install .[test]` (Windows)
4. Download examples: `make download_examples`
5. Run tests: `make test`

[.github/workflows/test-ci.yml:10-57]()

**RLLib Jobs:**
1. Checkout repository
2. Setup Python
3. Install base dependencies: `pip install .[test]`
4. **Uninstall conflicting packages**: `pip uninstall -y stable-baselines3 gymnasium`
5. **Install RLLib**: `pip install "ray[rllib]<=2.38.0"`
6. Install ONNX: `pip install onnx==1.16.1`
7. Download examples: `make download_examples`
8. Run tests: `make test`

[.github/workflows/test-ci.yml:60-117]()

### Cross-Platform Testing

| Platform | Python Versions | SB3 Support | RLLib Support | Sample Factory Support |
|----------|----------------|-------------|---------------|------------------------|
| Ubuntu | 3.8, 3.9, 3.10.10 | ✓ | ✓ | ✓ |
| Windows | 3.8, 3.9, 3.10.10 | ✓ | ✓ | ✗ |

Sample Factory is only tested on Ubuntu because it has Linux-specific optimizations and dependencies.

Sources: [.github/workflows/test-ci.yml]()

---

## Test Execution Commands

The test suite uses `make` targets for execution:

**Download Examples:**
```bash
make download_examples
```
Executes `scripts/get_all_examples_from_hub.sh` to download all test environments.

**Run All Tests:**
```bash
make test
```
Executes `pytest` with default configuration, running all non-skipped tests based on installed dependencies.

**Run Specific Test File:**
```bash
pytest tests/test_godot_env.py
```

**Run Specific Test Function:**
```bash
pytest tests/test_sb3_training.py::test_sb3_training
```

**Run Specific Parametrized Test:**
```bash
pytest "tests/test_godot_env.py::test_env_ij[BallChase-12008-16]"
```

Sources: [.github/workflows/test-ci.yml:31-33](), [.github/workflows/test-ci.yml:55-57]()

---

# Page: Continuous Integration Workflows

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [godot_rl/download_utils/from_hub.py](godot_rl/download_utils/from_hub.py)
- [godot_rl/wrappers/onnx/__init__.py](godot_rl/wrappers/onnx/__init__.py)
- [godot_rl/wrappers/onnx/stable_baselines_export.py](godot_rl/wrappers/onnx/stable_baselines_export.py)
- [scripts/get_all_examples_from_hub.sh](scripts/get_all_examples_from_hub.sh)
- [tests/fixtures/test_rllib.yaml](tests/fixtures/test_rllib.yaml)
- [tests/test_action_space_preprocessor.py](tests/test_action_space_preprocessor.py)
- [tests/test_rllib.py](tests/test_rllib.py)
- [tests/test_sample_factory.py](tests/test_sample_factory.py)
- [tests/test_sb3_onnx_export.py](tests/test_sb3_onnx_export.py)
- [tests/test_sb3_training.py](tests/test_sb3_training.py)

</details>



This document details the Continuous Integration (CI) setup for the Godot RL Agents project. It covers the automated testing and code quality checks that run whenever code is pushed or pull requests are created, ensuring the codebase remains stable across different platforms and Python versions.

## Overview of CI/CD System

The Godot RL Agents project uses GitHub Actions for its CI/CD pipeline. The system automatically runs tests and quality checks on each pull request and push to the main branch, ensuring code quality and functionality across multiple platforms and Python versions.

```mermaid
flowchart TD
    PR["Pull Request/Push"] --> CI{"GitHub Actions"}
    
    CI --> QualityChecks["Quality Workflow"]
    CI --> TestChecks["Tests Workflow"]
    
    QualityChecks --> CodeQuality["Code Quality\n(black, isort, flake8)"]
    
    TestChecks --> UbuntuTests["Ubuntu Tests"]
    TestChecks --> WindowsTests["Windows Tests"]
    
    UbuntuTests --> UbuntuSB3["SB3 Integration"]
    UbuntuTests --> UbuntuRLlib["RLlib Integration"]
    UbuntuTests --> UbuntuSF["Sample Factory Integration"]
    
    WindowsTests --> WindowsSB3["SB3 Integration"]
    WindowsTests --> WindowsRLlib["RLlib Integration"]
    
    UbuntuSB3 --> OnnxTests["ONNX Export Tests"]
    UbuntuSB3 --> ActionSpaceTests["Action Space Tests"]
    UbuntuSB3 --> EnvTests["Environment Tests"]
```

Sources: [.github/workflows/test-ci.yml](), [.github/workflows/quality.yml]()

## CI Workflow Details

The CI system consists of two main workflows:

1. **Quality Workflow**: Ensures code quality through formatting and linting tools
2. **Tests Workflow**: Validates functionality across platforms and Python versions

### Quality Workflow

The quality workflow runs on Ubuntu and checks code quality using three tools:

```mermaid
flowchart LR
    QualityCheck["Quality Check Job"] --> Black["black\n(Code formatting)"]
    QualityCheck --> Isort["isort\n(Import sorting)"]
    QualityCheck --> Flake8["flake8\n(Code linting)"]
```

Configuration details:
- **black**: Enforces consistent formatting with 120 character line length
- **isort**: Ensures proper import organization
- **flake8**: Checks for PEP 8 compliance with custom rules

Sources: [.github/workflows/quality.yml](), [Makefile:4-11]()

### Tests Workflow

The tests workflow is more complex and runs on multiple platforms and Python versions:

```mermaid
flowchart TD
    subgraph "TestMatrix"
        subgraph "Python Versions"
            Py38["Python 3.8"]
            Py39["Python 3.9"]
            Py310["Python 3.10.10"]
        end
        
        subgraph "Platforms"
            Ubuntu["Ubuntu Latest"]
            Windows["Windows Latest"]
        end
        
        subgraph "Framework Tests"
            SB3["Stable Baselines3"]
            RLlib["Ray RLlib"]
            SF["Sample Factory\n(Ubuntu only)"]
        end
    end
    
    Py38 --> Ubuntu & Windows
    Py39 --> Ubuntu & Windows
    Py310 --> Ubuntu & Windows
    
    Ubuntu --> SB3 & RLlib & SF
    Windows --> SB3 & RLlib
```

Sources: [.github/workflows/test-ci.yml:10-39]()

## Test Categories

The test suite covers several aspects of the library's functionality:

### 1. Framework Integration Tests

These tests verify that Godot RL Agents properly integrates with various reinforcement learning frameworks:

- **Stable Baselines3**: Tests the SB3 wrapper functionality
  - Source: [tests/test_sb3_training.py]()
  
- **RLlib Integration**: Tests Ray RLlib compatibility
  - Source: [tests/test_rllib.py]()
  
- **Sample Factory Integration**: Tests Sample Factory framework (Ubuntu only)
  - Source: [tests/test_sample_factory.py]()

### 2. ONNX Export Tests

Tests the ability to export trained models to ONNX format for deployment in Godot:

```mermaid
flowchart LR
    PPOModel["SB3 PPO Model"] --> Export["export_model_as_onnx()"]
    Export --> ONNXModel["ONNX Model File"]
    ONNXModel --> Verify["verify_onnx_export()"]
    Verify --> OutputsMatch{Outputs Match?}
    OutputsMatch -->|Yes| TestPass["Test Passes"]
    OutputsMatch -->|No| TestFail["Test Fails"]
```

Sources: [tests/test_sb3_onnx_export.py](), [godot_rl/wrappers/onnx/stable_baselines_export.py:48-134]()

### 3. Component Tests

These tests verify specific components of the library work as expected:

- **Action Space Preprocessor**: Tests the conversion between different action space formats
  - Source: [tests/test_action_space_preprocessor.py]()

### 4. Environment Compatibility Tests

Tests run against multiple example environments to ensure broad compatibility:

| Environment Name | Description |
|------------------|-------------|
| BallChase | Simple ball chasing environment |
| FPS | First-person shooter environment |
| JumperHard | Platformer environment |
| Racer | Racing environment |
| FlyBy | Flying environment |
| 3DCarParking | Car parking simulator |
| AirHockey | Air hockey game environment |
| ItemSortingCart | Item sorting environment |
| Ships | Ship navigation environment |
| DownFall | Falling object environment |

Source: [tests/test_sb3_training.py:8-20](), [scripts/get_all_examples_from_hub.sh:3-9]()

## Environment Setup in CI

The CI system downloads all necessary example environments from the Hugging Face Hub:

```mermaid
flowchart TD
    CI["CI Job Start"] --> InstallDeps["Install Dependencies"]
    InstallDeps --> DownloadExamples["Download Example Environments\nvia gdrl.env_from_hub"]
    DownloadExamples --> SetPermissions["Set Executable Permissions"]
    SetPermissions --> RunTests["Run Tests"]
```

Source: [.github/workflows/test-ci.yml:27-29](), [scripts/get_all_examples_from_hub.sh]()

## Dependencies Management

The CI system manages different dependency sets for framework-specific tests:

### SB3 Tests Dependencies
- Main package with test extras: `pip install .[test,sf]`
- Downloads example environments
- Runs standard tests

### RLlib Tests Dependencies
- Uninstalls potentially conflicting packages first: `pip uninstall -y stable-baselines3 gymnasium`
- Installs RLlib: `pip install "ray[rllib]<=2.38.0"`
- Installs ONNX: `pip install onnx==1.16.1`

Sources: [.github/workflows/test-ci.yml:72-81](), [setup.cfg:11-53]()

## Running Tests Locally

To run the same tests locally as in the CI/CD pipeline:

1. Clone the repository and install in development mode:
   ```bash
   git clone git@github.com:<your-username>/godot_rl_agents.git
   cd godot_rl_agents
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -e ".[dev]"
   ```

2. Download the example environments:
   ```bash
   make download_examples
   ```

3. Run the tests:
   ```bash
   make test
   ```

4. Run code quality checks:
   ```bash
   make quality
   ```

Source: [README.md:90-117](), [Makefile]()

## Contributing to CI

When contributing, ensure your code passes the CI checks by running the following locally:

1. Format your code:
   ```bash
   make style
   ```

2. Check code quality:
   ```bash
   make quality
   ```

3. Run the tests:
   ```bash
   make test
   ```

If you need to modify the CI configuration, the main files to edit are:
- `.github/workflows/test-ci.yml` - Test workflow configuration
- `.github/workflows/quality.yml` - Code quality workflow configuration
- `Makefile` - Commands for local testing and quality checks
- `setup.cfg` and `pyproject.toml` - Package dependencies

Source: [README.md:120-125]()

## CI System Development History

The CI system has evolved to support multiple platforms, Python versions, and RL frameworks. Key considerations in the design include:

- **Cross-platform testing**: Ensuring compatibility on both Ubuntu and Windows
- **Multiple Python versions**: Testing on Python 3.8, 3.9, and 3.10.10
- **Framework-specific tests**: Separate test jobs for different RL frameworks to avoid dependency conflicts
- **Consistent code quality**: Automated checks to maintain coding standards

This comprehensive CI setup helps maintain the quality and reliability of the Godot RL Agents library across diverse environments and use cases.

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/benchmark_env.py](tests/benchmark_env.py)
- [tests/test_call_method.py](tests/test_call_method.py)
- [tests/test_godot_env.py](tests/test_godot_env.py)

</details>



## Purpose and Scope

This document describes the performance benchmarking system used to measure and evaluate the runtime performance of Godot RL Agents environments. Performance benchmarking measures **interactions per second (IPS)**, which quantifies how many environment steps can be executed per unit of time across different Godot physics framerate configurations. This is critical for understanding training throughput and identifying performance bottlenecks in custom environments.

For information about training statistics and monitoring during actual RL training, see [Training Statistics and Monitoring](#5.5). For the automated testing infrastructure that validates correctness, see [Test Suite Architecture](#7.1).

**Sources:** [tests/benchmark_env.py:1-58]()

---

## Benchmark Metrics Overview

The primary performance metric used in this system is **Interactions Per Second (IPS)**, which measures the total number of environment steps (observations processed and actions executed) that can be completed per second. Since Godot environments typically run multiple agents in parallel within a single process, IPS accounts for both:

1. **Number of parallel agents** (`num_envs`) in the environment
2. **Step execution speed** determined by Godot's physics framerate

The IPS metric is calculated as:

```
IPS = (N_STEPS × num_envs) / elapsed_time
```

Where:
- `N_STEPS` is the number of step iterations
- `num_envs` is the number of parallel agents (e.g., 16 for BallChase)
- `elapsed_time` is the wall-clock time in seconds

| Metric | Description | Typical Range |
|--------|-------------|---------------|
| **IPS** | Total interactions (agent steps) per second | 1,000 - 50,000+ |
| **Framerate** | Godot physics iterations per render frame | 1-480 |
| **num_envs** | Number of parallel agents in environment | 8-16 typical |
| **Elapsed Time** | Wall-clock time for N_STEPS iterations | Seconds |

**Sources:** [tests/benchmark_env.py:44-50]()

---

## Benchmark Script Architecture

The benchmarking system is implemented in `benchmark_env.py`, which systematically measures IPS across multiple framerate configurations. The script follows a standardized workflow:

```mermaid
graph TB
    Start["benchmark_env.py<br/>Entry Point"]
    Config["Configuration Phase:<br/>framerates list<br/>ports list<br/>N_STEPS=100"]
    
    Start --> Config
    
    Loop["For each framerate setting"]
    Config --> Loop
    
    CreateEnv["Create GodotEnv:<br/>env_path, port,<br/>framerate, show_window"]
    Loop --> CreateEnv
    
    Reset["env.reset()<br/>Initialize environment"]
    CreateEnv --> Reset
    
    GetInfo["Get environment info:<br/>n_envs = env.num_envs<br/>action_space"]
    Reset --> GetInfo
    
    StartTimer["Start Timer:<br/>start = time.time()"]
    GetInfo --> StartTimer
    
    StepLoop["Execute N_STEPS iterations:<br/>Sample actions<br/>env.step(actions)"]
    StartTimer --> StepLoop
    
    Calculate["Calculate IPS:<br/>total_steps = N_STEPS × n_envs<br/>ips = total_steps / elapsed"]
    StepLoop --> Calculate
    
    Store["Store result:<br/>results[framerate] = ips"]
    Calculate --> Store
    
    Close["env.close()<br/>Terminate Godot process"]
    Store --> Close
    
    CheckMore{"More<br/>framerates?"}
    Close --> CheckMore
    CheckMore -->|Yes| Loop
    
    PrintResults["Print Results:<br/>IPS per framerate"]
    CheckMore -->|No| PrintResults
    
    End["End"]
    PrintResults --> End
```

**Diagram: Benchmark Script Execution Flow**

The script architecture uses separate TCP ports for each framerate configuration to enable parallel benchmarking and prevent socket conflicts. Each `GodotEnv` instance launches an independent Godot process with specific framerate settings.

**Sources:** [tests/benchmark_env.py:1-58]()

---

## Framerate Configuration

The benchmark script tests a range of framerate values that control Godot's physics simulation speed. The `framerate` parameter in `GodotEnv` is **counter-intuitive**: lower values result in **faster** simulation speeds because they represent the number of physics iterations between visual render frames.

```mermaid
graph LR
    subgraph "Framerate Values (tests/benchmark_env.py:13-25)"
        FR1["framerate=1<br/>Fastest Simulation"]
        FR2["framerate=2"]
        FR5["framerate=5"]
        FR10["framerate=10"]
        FR15["framerate=15"]
        FR20["framerate=20"]
        FR30["framerate=30"]
        FR60["framerate=60<br/>Real-time Speed"]
        FR120["framerate=120"]
        FR240["framerate=240"]
        FR480["framerate=480<br/>Slowest Simulation"]
    end
    
    subgraph "Port Allocation (line 26)"
        P1["port=12008"]
        P2["port=12009"]
        P3["port=12010"]
        P4["port=12011"]
        P5["port=12012"]
        P6["port=12013"]
        P7["port=12014"]
        P8["port=12015"]
        P9["port=12016"]
        P10["port=12017"]
        P11["port=12018"]
    end
    
    FR1 --> P1
    FR2 --> P2
    FR5 --> P3
    FR10 --> P4
    FR15 --> P5
    FR20 --> P6
    FR30 --> P7
    FR60 --> P8
    FR120 --> P9
    FR240 --> P10
    FR480 --> P11
```

**Diagram: Framerate-Port Mapping Configuration**

### Configuration Parameters

The benchmark script exposes several configuration parameters:

| Parameter | Location | Default Value | Description |
|-----------|----------|---------------|-------------|
| `show_window` | [benchmark_env.py:12]() | `False` | Whether to show Godot window during benchmark |
| `framerates` | [benchmark_env.py:13-25]() | `[1, 2, 5, 10, 15, 20, 30, 60, 120, 240, 480]` | List of framerate configurations to test |
| `ports` | [benchmark_env.py:26]() | `range(12008, 12019)` | TCP ports for each framerate test |
| `N_STEPS` | [benchmark_env.py:27]() | `100` | Number of step iterations per test |
| `env_path` | [benchmark_env.py:28]() | `"envs/example_envs/builds/BallChase/ball_chase.x86_64"` | Path to Godot executable |

**Sources:** [tests/benchmark_env.py:12-28]()

---

## Benchmark Execution Workflow

The benchmark script executes the following workflow for each framerate configuration:

```mermaid
sequenceDiagram
    participant Script as "benchmark_env.py"
    participant GodotEnv as "GodotEnv Instance"
    participant Godot as "Godot Process"
    participant Timer as "time.time()"
    
    Note over Script: Initialize framerate=X, port=Y
    
    Script->>GodotEnv: GodotEnv(env_path, port,<br/>framerate, show_window)
    GodotEnv->>Godot: Launch subprocess
    Godot-->>GodotEnv: TCP handshake
    
    Script->>GodotEnv: reset()
    GodotEnv->>Godot: Reset environment
    Godot-->>GodotEnv: Initial observations
    GodotEnv-->>Script: obs, info
    
    Script->>GodotEnv: Get num_envs, action_space
    GodotEnv-->>Script: n_envs=16, action_space
    
    Script->>Timer: start = time.time()
    
    loop N_STEPS=100 iterations
        Script->>Script: Sample actions:<br/>[action_space.sample()]
        Script->>GodotEnv: step(actions)
        GodotEnv->>Godot: Send actions via TCP
        Godot->>Godot: Execute physics step
        Godot-->>GodotEnv: Return obs, reward, term, trunc, info
        GodotEnv-->>Script: Step results
    end
    
    Script->>Timer: elapsed = time.time() - start
    Script->>Script: Calculate IPS:<br/>total_steps = N_STEPS × n_envs<br/>ips = total_steps / elapsed
    
    Script->>GodotEnv: close()
    GodotEnv->>Godot: Terminate process
    
    Note over Script: Store results[framerate] = ips
```

**Diagram: Benchmark Execution Sequence**

**Sources:** [tests/benchmark_env.py:32-54]()

---

## Running the Benchmark

To execute the performance benchmark:

### Prerequisites

1. Built Godot environment executable (e.g., BallChase)
2. Python environment with `godot-rl` installed
3. Sufficient system resources (CPU/memory) for parallel Godot processes

### Execution Command

```bash
python tests/benchmark_env.py
```

### Script Configuration

Before running, modify the configuration variables in [tests/benchmark_env.py:12-28]():

```python
# Display Godot window during benchmark (impacts performance)
show_window = False

# Framerate configurations to test (lower = faster simulation)
framerates = [1, 2, 5, 10, 15, 20, 30, 60, 120, 240, 480]

# Number of step iterations per configuration
N_STEPS = 100

# Path to Godot executable
env_path = "envs/example_envs/builds/BallChase/ball_chase.x86_64"
```

**Important:** The `env_path` must point to a valid Godot executable. The default path assumes the BallChase environment is built in the `envs/example_envs/builds/` directory.

**Sources:** [tests/benchmark_env.py:12-28]()

---

## Interpreting Benchmark Results

The benchmark script outputs results in the following format:

```
Average IPS of 15234.5 in at framerate of 1
Average IPS of 14987.2 in at framerate of 2
Average IPS of 13456.8 in at framerate of 5
Average IPS of 10234.1 in at framerate of 10
...
Average IPS of 1234.5 in at framerate of 480
```

### Result Analysis

The output is generated by [tests/benchmark_env.py:56-57]() and follows these patterns:

| Observation | Interpretation | Typical Cause |
|-------------|---------------|---------------|
| **High IPS at low framerate** | Efficient step execution | Physics simulation running faster than real-time |
| **Declining IPS as framerate increases** | Expected behavior | More physics iterations per step slows execution |
| **IPS plateau** | Bottleneck reached | CPU, network, or Python overhead limiting throughput |
| **Sudden IPS drop** | Performance cliff | Resource exhaustion or OS scheduling issues |

### Key Performance Indicators

```mermaid
graph TB
    subgraph "IPS Interpretation"
        High["High IPS<br/>(>20,000)<br/>Excellent performance"]
        Medium["Medium IPS<br/>(5,000-20,000)<br/>Acceptable performance"]
        Low["Low IPS<br/>(<5,000)<br/>Performance issues"]
    end
    
    subgraph "Factors Affecting IPS"
        Physics["Physics Complexity:<br/>Collisions, constraints"]
        Network["TCP Communication:<br/>Serialization overhead"]
        Agents["Number of Agents:<br/>num_envs value"]
        Framerate["Framerate Setting:<br/>Simulation speed"]
        Hardware["Hardware:<br/>CPU cores, memory"]
    end
    
    Physics --> IPS["Final IPS Metric"]
    Network --> IPS
    Agents --> IPS
    Framerate --> IPS
    Hardware --> IPS
    
    IPS --> High
    IPS --> Medium
    IPS --> Low
```

**Diagram: IPS Interpretation and Contributing Factors**

**Sources:** [tests/benchmark_env.py:56-57]()

---

## Benchmark Code Reference

The core benchmark implementation consists of the following key code sections:

### Environment Initialization

The benchmark creates a `GodotEnv` instance with specific configuration parameters:

```python
env = GodotEnv(
    env_path=env_path,      # Path to Godot executable
    port=port,              # TCP port (unique per test)
    framerate=framerate,    # Physics iteration setting
    show_window=show_window # Display window flag
)
```

**Location:** [tests/benchmark_env.py:33-38]()

### Timing Loop

The benchmark measures wall-clock time for a fixed number of steps:

```python
n_envs = env.num_envs
action_space = env.action_space
start = time.time()
for i in range(N_STEPS):
    actions = [action_space.sample() for _ in range(n_envs)]
    _ = env.step(actions)

total_steps = N_STEPS * n_envs
ips = total_steps / (time.time() - start)
```

**Location:** [tests/benchmark_env.py:41-50]()

### Results Collection

Results are stored in a dictionary keyed by framerate:

```python
results[framerate] = ips
```

**Location:** [tests/benchmark_env.py:52]()

### Output Generation

Final results are printed in a formatted loop:

```python
for framerate, ips in results.items():
    print(f"Average IPS of {ips} in at framerate of {framerate}")
```

**Location:** [tests/benchmark_env.py:56-57]()

**Sources:** [tests/benchmark_env.py:33-57]()

---

## Integration with Test Infrastructure

The benchmark system integrates with the broader testing infrastructure documented in [Test Suite Architecture](#7.1) and [Continuous Integration Workflows](#7.2). While the standard test suite validates correctness, the benchmark system focuses on performance characteristics.

### Test Environment Requirements

The benchmark script uses the same environment paths as the standard test suite. For example, the BallChase environment used in [tests/test_godot_env.py:17]() for correctness testing is also used for performance benchmarking at [tests/benchmark_env.py:28]().

### Port Allocation Strategy

The benchmark system uses a dedicated port range (12008-12018) to avoid conflicts with:
- Standard tests at ports 12008-12012 in [tests/test_godot_env.py:9-14,48-53]()
- Other concurrent testing processes

This port allocation strategy ensures that benchmark runs do not interfere with correctness tests or development workflows.

**Sources:** [tests/benchmark_env.py:26](), [tests/test_godot_env.py:9-14,48-53]()

---

## Customizing Benchmarks for Your Environment

To benchmark a custom environment:

### 1. Update Environment Path

Modify the `env_path` variable to point to your built Godot executable:

```python
env_path = "path/to/your/environment.x86_64"
```

**Location:** [tests/benchmark_env.py:28]()

### 2. Adjust Step Count

For more accurate measurements, increase `N_STEPS`:

```python
N_STEPS = 1000  # More steps = more accurate timing
```

**Location:** [tests/benchmark_env.py:27]()

### 3. Select Framerate Range

Customize the `framerates` list based on your use case:

```python
# For training optimization, focus on low framerates
framerates = [1, 2, 5, 10]

# For real-time performance, test higher framerates
framerates = [30, 60, 120]
```

**Location:** [tests/benchmark_env.py:13-25]()

### 4. Enable Window Display

To visually inspect performance:

```python
show_window = True
```

**Note:** Enabling the window will reduce IPS due to rendering overhead.

**Location:** [tests/benchmark_env.py:12]()

**Sources:** [tests/benchmark_env.py:12-28]()

---

## Performance Optimization Guidelines

Based on benchmark results, consider these optimization strategies:

| Bottleneck | Solution | Expected Impact |
|------------|----------|-----------------|
| **Low IPS at all framerates** | Optimize GDScript logic, reduce sensor complexity | +50-200% IPS |
| **High variance in IPS** | Reduce non-deterministic operations, optimize reward calculations | More stable training |
| **IPS degrades over time** | Check for memory leaks, verify episode resets | Sustained performance |
| **Poor scaling with num_envs** | Optimize per-agent computations, parallelize sensor processing | Better multi-agent efficiency |

### Profiling Integration

For detailed profiling beyond IPS metrics, consider:
1. Godot's built-in profiler for identifying GDScript bottlenecks
2. Python's `cProfile` to analyze `GodotEnv` overhead
3. System monitoring tools (htop, nvidia-smi) for resource utilization

**Sources:** [tests/benchmark_env.py:1-58]()

---

# Page: Configuration Reference

# PPO Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rllib_config.yaml](examples/rllib_config.yaml)
- [examples/rllib_example.py](examples/rllib_example.py)
- [godot_rl/wrappers/petting_zoo_wrapper.py](godot_rl/wrappers/petting_zoo_wrapper.py)
- [ppo_test.yaml](ppo_test.yaml)

</details>



This document provides a detailed guide on configuring the Proximal Policy Optimization (PPO) algorithm for optimal performance when using Godot RL Agents. It covers core hyperparameters, configuration options across different frameworks, and best practices for tuning PPO. For framework-specific integrations, see [Stable Baselines3 Integration](#3.1), [CleanRL Integration](#3.4), and for advanced tuning strategies, see [Hyperparameter Tuning](#5.3).

## Understanding PPO Algorithm

Proximal Policy Optimization (PPO) is a policy gradient method for reinforcement learning that combines the stability of trust region methods with the simplicity and effectiveness of first-order optimization. PPO is the default and recommended algorithm in Godot RL Agents due to its robustness and sample efficiency.

### PPO Algorithm Overview

```mermaid
flowchart TD
    subgraph "PPO Algorithm Flow"
        collect["Collect Trajectories"]
        compute["Compute Advantages"]
        optimize["Policy Optimization"]
        update["Policy Update with\nClipping Objective"]
        value["Value Function Update"]
    end

    collect --> compute
    compute --> optimize
    optimize --> update
    optimize --> value
    update --> collect
```

Sources: [examples/clean_rl_example.py:234-307]()

## Core PPO Hyperparameters

PPO's performance depends heavily on proper hyperparameter configuration. Below are the key hyperparameters that significantly impact training outcomes.

### Learning Parameters

| Parameter | Description | Default Value | Recommended Range |
|-----------|-------------|---------------|------------------|
| `learning_rate` | Step size for optimizer | 3e-4 | 1e-5 to 1e-3 |
| `gamma` | Discount factor | 0.99 | 0.9 to 0.999 |
| `gae_lambda` | GAE parameter | 0.95 | 0.9 to 0.99 |
| `clip_coef` | Surrogate clipping coefficient | 0.2 | 0.1 to 0.3 |
| `ent_coef` | Entropy coefficient | 0.0001 | 0 to 0.01 |
| `vf_coef` | Value function coefficient | 0.5 | 0.5 to 1.0 |

Sources: [examples/clean_rl_example.py:53-86](), [ppo_test.yaml:17-24]()

### Batch and Optimization Parameters

| Parameter | Description | Default Value | Recommended Range |
|-----------|-------------|---------------|------------------|
| `num_steps` / `rollout_fragment_length` | Number of steps per policy rollout | 32-128 | 16 to 2048 |
| `train_batch_size` | Total batch size | 1024 | 512 to 4096 |
| `num_minibatches` / `sgd_minibatch_size` | Number/size of minibatches | 8 / 128 | 4-16 / 64-512 |
| `update_epochs` / `num_sgd_iter` | Number of epochs to update policy | 10 / 16 | 3 to 30 |
| `max_grad_norm` | Maximum gradient norm (for clipping) | 0.5 | 0.5 to 1.0 |

Sources: [examples/clean_rl_example.py:53-86](), [ppo_test.yaml:24-30]()

### Relationship Between Key Hyperparameters

```mermaid
graph TD
    subgraph "PPO Hyperparameter Relationships"
        lr["learning_rate"]
        clip["clip_coef"]
        batch["batch_size"]
        epochs["update_epochs"]
        ent["ent_coef"]
        
        stability["Training Stability"]
        speed["Learning Speed"]
        exploration["Exploration vs Exploitation"]
    end
    
    lr --> speed
    lr -.-> stability
    clip --> stability
    batch --> stability
    epochs --> speed
    ent --> exploration
    
    classDef parameter font-style:italic;
    classDef outcome font-weight:bold;
    
    class lr,clip,batch,epochs,ent parameter;
    class stability,speed,exploration outcome;
```

Sources: [examples/clean_rl_example.py:53-86](), [examples/stable_baselines3_hp_tuning.py:68-80]()

## Framework-Specific Configurations

Godot RL Agents supports multiple RL frameworks, each with slightly different configuration approaches for PPO.

### CleanRL Configuration

CleanRL uses a command-line argument approach for configuring PPO:

```python
# Key PPO parameters in CleanRL
parser.add_argument("--learning-rate", type=float, default=3e-4)
parser.add_argument("--num-steps", type=int, default=32)
parser.add_argument("--gamma", type=float, default=0.99)
parser.add_argument("--gae-lambda", type=float, default=0.95)
parser.add_argument("--num-minibatches", type=int, default=8)
parser.add_argument("--update-epochs", type=int, default=10)
parser.add_argument("--clip-coef", type=float, default=0.2)
parser.add_argument("--ent-coef", type=float, default=0.0001)
parser.add_argument("--vf-coef", type=float, default=0.5)
parser.add_argument("--max-grad-norm", type=float, default=0.5)
```

CleanRL implements PPO with a focus on simplicity and educational value, making it a good choice for understanding how PPO works. The implementation follows the standard PPO algorithm with advantage normalization and clipped value loss.

Sources: [examples/clean_rl_example.py:53-86](), [godot_rl/wrappers/clean_rl_wrapper.py:10-97]()

### Stable Baselines3 Configuration

Stable Baselines3 uses a dictionary-based approach for PPO configuration:

```python
# Sample hyperparameter dictionary for SB3 PPO
hyperparams = {
    "learning_rate": 3e-4,
    "n_steps": 1024,
    "batch_size": 64,
    "n_epochs": 10,
    "gamma": 0.99,
    "gae_lambda": 0.95,
    "clip_range": 0.2,
    "ent_coef": 0.0,
    "vf_coef": 0.5,
    "max_grad_norm": 0.5
}
```

Stable Baselines3 provides a more robust implementation with many additional features like schedules for learning rate and clip range, vectorized environments, and tensorboard integration.

Sources: [examples/stable_baselines3_hp_tuning.py:63-80]()

### Configuration Through YAML Files

For Ray/RLlib, you can configure PPO through YAML files:

```yaml
# Example PPO configuration in YAML
algorithm: PPO
config:
    lambda: 0.95
    gamma: 0.95
    vf_clip_param: 1.0
    clip_param: 0.2
    entropy_coeff: 0.001
    train_batch_size: 1024
    sgd_minibatch_size: 128
    num_sgd_iter: 16
    lr: 0.0003
    model:
        fcnet_hiddens: [256, 256]
```

Sources: [ppo_test.yaml:1-40]()

## Parameter Tuning Workflow

```mermaid
flowchart TD
    subgraph "PPO Hyperparameter Tuning Workflow"
        start["Start with Default\nPPO Parameters"]
        initial["Run Initial Training"]
        analyze["Analyze Training Curves"]
        adjust["Adjust Hyperparameters"]
        optuna["Use Optuna for\nSystematic Tuning"]
        final["Final Configuration"]
    end
    
    start --> initial
    initial --> analyze
    analyze --> adjust
    adjust --> initial
    analyze -.-> optuna
    optuna --> final
    adjust --> final
```

Sources: [examples/stable_baselines3_hp_tuning.py:168-194]()

## Tuning PPO with Optuna

Godot RL Agents provides integration with Optuna for systematic hyperparameter tuning. This allows for efficient exploration of the hyperparameter space to find optimal configurations.

### Key Parameters to Tune

When tuning PPO with Optuna, focus on these key parameters:

1. **Learning rate**: Affects how quickly the policy updates
2. **Batch sizes**: Affects training stability and sample efficiency
3. **Network architecture**: Affects representational capacity
4. **Number of update epochs**: Affects how many times each batch is reused

```python
# Example parameter sampling with Optuna
def sample_ppo_params(trial):
    learning_rate = trial.suggest_loguniform("learning_rate", 0.0003, 0.003)
    n_steps = trial.suggest_categorical("n_steps", [32, 64, 128, 256, 512, 1024, 2048])
    batch_size = trial.suggest_categorical("batch_size", [32, 64, 128, 256, 512, 1024, 2048])
    n_epochs = trial.suggest_categorical("n_epochs", [2, 4, 8, 16])
    return {
        "learning_rate": learning_rate,
        "n_steps": n_steps,
        "batch_size": batch_size,
        "n_epochs": n_epochs,
    }
```

Sources: [examples/stable_baselines3_hp_tuning.py:68-80]()

### Tuning Process Overview

```mermaid
flowchart TD
    subgraph "Optuna Hyperparameter Tuning"
        optimizer["TPESampler\n(Optimization Algorithm)"]
        pruner["MedianPruner\n(Early Stopping)"]
        trials["Multiple Trials\n(N=20)"]
        eval["Periodic Evaluation\n(TrialEvalCallback)"]
        report["Results Analysis"]
    end
    
    optimizer --> trials
    pruner --> trials
    trials --> eval
    eval --> trials
    trials --> report
```

Sources: [examples/stable_baselines3_hp_tuning.py:171-194]()

## Best Practices for PPO Configuration

### Environment Complexity

Adjust hyperparameters based on environment complexity:

| Environment Type | Learning Rate | Batch Size | Network Size | Entropy Coefficient |
|------------------|--------------|------------|--------------|---------------------|
| Simple (few features) | Higher (≈1e-3) | Smaller (≈512) | Smaller (64-128) | Lower (≈0.001) |
| Complex (many features) | Lower (≈1e-4) | Larger (≈2048) | Larger (256-512) | Higher (≈0.01) |
| Continuous Control | Lower (≈5e-5) | Larger (≈2048) | Medium (128-256) | Medium (≈0.005) |
| Sparse Rewards | Lower (≈1e-4) | Larger (≈4096) | Larger (256-512) | Higher (≈0.01) |

### General Recommendations

1. **Start simple**: Begin with default parameters and a small network architecture
2. **Monitor closely**: Watch for exploding gradients, value loss, and policy entropy
3. **Learning rate**: This is often the most important parameter to tune
4. **Clip range**: Typically 0.1-0.3 works well; smaller values are more conservative
5. **Batch size**: Larger batches help with stability but require more memory
6. **Entropy coefficient**: Increase for exploration, decrease for exploitation

### Common Pitfalls

1. **Too high learning rate**: Results in unstable training and large policy changes
2. **Too small batch size**: Can lead to noisy gradient estimates
3. **Incorrect reward scaling**: Ensure rewards are appropriately scaled (typically between -1 and 1)
4. **Insufficient training time**: PPO often requires millions of steps for complex environments
5. **Inappropriate network architecture**: Too small networks can't represent complex policies; too large networks are difficult to train

## GPU vs CPU Considerations

When configuring PPO for Godot RL Agents, consider your hardware constraints:

| Parameter | CPU Optimization | GPU Optimization |
|-----------|------------------|-----------------|
| Batch Size | Smaller (memory constraint) | Larger (for GPU utilization) |
| Number of Environments | Fewer (1-8) | More (8-32+) |
| Network Size | Smaller | Can be larger |

For GPU training, set the `--cuda` flag in CleanRL or the `num_gpus` parameter in RLlib configurations.

Sources: [examples/clean_rl_example.py:35-36](), [ppo_test.yaml:32]()

## Summary

Effective PPO configuration is crucial for successful reinforcement learning in Godot environments. Start with the default parameters provided in this guide, monitor your training progress, and systematically adjust hyperparameters based on observed behavior. For complex problems, leverage the Optuna integration for automated hyperparameter tuning.

Remember that while PPO is relatively robust to hyperparameter choices, finding the optimal configuration can significantly improve learning speed and final performance.

---

# Page: RLlib PPO Configuration (ppo_test.yaml)

# RLlib PPO Configuration (ppo_test.yaml)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ppo_test.yaml](ppo_test.yaml)

</details>



## Purpose and Scope

This page documents the configuration parameters defined in `ppo_test.yaml`, which is used to configure Ray RLlib's Proximal Policy Optimization (PPO) algorithm for training agents in Godot environments. This file serves as a template and reference for setting up RLlib training experiments.

For general RLlib integration and usage patterns, see [Ray RLlib Integration](#5.2). For multi-agent specific configuration, see [RLlib Multi-Agent Configuration](#8.2).

**Sources:** [ppo_test.yaml:1-40]()

## Configuration File Overview

The `ppo_test.yaml` file follows RLlib's YAML configuration format and is divided into three top-level sections:

```mermaid
graph TB
    Root["ppo_test.yaml"]
    
    Algorithm["algorithm: PPO"]
    Stop["stop:<br/>Termination Criteria"]
    Config["config:<br/>Training Parameters"]
    
    Root --> Algorithm
    Root --> Stop
    Root --> Config
    
    EnvConfig["env_config:<br/>Godot Environment"]
    PPOParams["PPO Hyperparameters"]
    ModelConfig["model:<br/>Network Architecture"]
    Workers["Parallelization Settings"]
    
    Config --> EnvConfig
    Config --> PPOParams
    Config --> ModelConfig
    Config --> Workers
    
    Framerate["framerate: null"]
    ActionRepeat["action_repeat: null"]
    ShowWindow["show_window: false"]
    Seed["seed: 0"]
    
    EnvConfig --> Framerate
    EnvConfig --> ActionRepeat
    EnvConfig --> ShowWindow
    EnvConfig --> Seed
```

**Sources:** [ppo_test.yaml:1-40]()

## Algorithm Selection

The `algorithm` field specifies which RLlib algorithm to use:

```yaml
algorithm: PPO
```

This configuration is specifically tuned for the Proximal Policy Optimization algorithm. RLlib supports multiple algorithms, but this file only configures PPO parameters.

**Sources:** [ppo_test.yaml:2]()

## Stop Criteria

The `stop` section defines conditions that terminate training when any criterion is met:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `episode_reward_mean` | 5000 | Training stops when the mean episode reward across all workers reaches 5000 |
| `training_iteration` | 1000 | Training stops after 1000 training iterations |
| `timesteps_total` | 200000000 | Training stops after 200 million total environment timesteps |

```mermaid
graph LR
    TrainingLoop["Training Loop"]
    
    CheckReward{"episode_reward_mean<br/>>= 5000?"}
    CheckIter{"training_iteration<br/>>= 1000?"}
    CheckSteps{"timesteps_total<br/>>= 200000000?"}
    
    Stop["Stop Training"]
    Continue["Continue Training"]
    
    TrainingLoop --> CheckReward
    CheckReward -->|Yes| Stop
    CheckReward -->|No| CheckIter
    CheckIter -->|Yes| Stop
    CheckIter -->|No| CheckSteps
    CheckSteps -->|Yes| Stop
    CheckSteps -->|No| Continue
    Continue --> TrainingLoop
```

These are OR conditions - training terminates when the first criterion is satisfied. The configuration is relatively permissive, allowing up to 200 million timesteps, which is appropriate for complex environments.

**Sources:** [ppo_test.yaml:4-7]()

## Training Configuration

### Environment Configuration

The `env_config` section passes parameters to the Godot environment through the `RayVectorGodotEnv` wrapper:

| Parameter | Value | Type | Description |
|-----------|-------|------|-------------|
| `framerate` | `null` | int or null | Target framerate for Godot. `null` means no limit (physics runs as fast as possible) |
| `action_repeat` | `null` | int or null | Number of times to repeat each action. `null` means no action repetition |
| `show_window` | `false` | bool | Whether to render Godot window. `false` improves training speed |
| `seed` | `0` | int | Random seed for environment reproducibility |

```yaml
env_config:
    framerate: null
    action_repeat: null
    show_window: false
    seed: 0
```

Setting `framerate: null` allows maximum training throughput by running physics without real-time constraints. The `show_window: false` parameter disables rendering, which significantly improves training speed when visual output is not needed.

**Sources:** [ppo_test.yaml:10-15]()

### PPO Algorithm Parameters

#### Core PPO Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `lambda` | 0.95 | GAE (Generalized Advantage Estimation) lambda parameter for bias-variance tradeoff |
| `gamma` | 0.95 | Discount factor for future rewards |
| `clip_param` | 0.2 | PPO clipping parameter ε for policy updates |
| `vf_clip_param` | 1.0 | Value function clipping parameter |
| `entropy_coeff` | 0.001 | Entropy coefficient for exploration bonus |
| `entropy_coeff_schedule` | `null` | Optional schedule for entropy coefficient decay |

```mermaid
graph TB
    Rollout["Rollout Collection<br/>(rollout_fragment_length: 16)"]
    
    Advantage["Compute Advantages<br/>(lambda: 0.95, gamma: 0.95)"]
    
    PolicyUpdate["Policy Update<br/>(clip_param: 0.2)"]
    ValueUpdate["Value Function Update<br/>(vf_clip_param: 1.0)"]
    
    Entropy["Add Entropy Bonus<br/>(entropy_coeff: 0.001)"]
    
    Rollout --> Advantage
    Advantage --> PolicyUpdate
    Advantage --> ValueUpdate
    PolicyUpdate --> Entropy
```

The `lambda: 0.95` value balances bias and variance in advantage estimation - higher values (closer to 1.0) reduce bias but increase variance. The `gamma: 0.95` discount factor means the agent values immediate rewards more than distant ones.

**Sources:** [ppo_test.yaml:17-23]()

#### Training Schedule Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `train_batch_size` | 1024 | Total number of timesteps to train on per iteration |
| `sgd_minibatch_size` | 128 | Minibatch size for SGD updates |
| `num_sgd_iter` | 16 | Number of SGD epochs per training batch |
| `lr` | 0.0003 | Learning rate (3e-4) |

The relationship between these parameters:

```
train_batch_size (1024) = num_workers (4) × num_envs_per_worker (16) × rollout_fragment_length (16)
                        = 4 × 16 × 16 = 1024
```

Each training iteration performs `num_sgd_iter` (16) full passes over the collected batch, processing `sgd_minibatch_size` (128) samples at a time. This results in 1024/128 = 8 minibatch updates per SGD epoch, for a total of 16 × 8 = 128 gradient updates per training iteration.

**Sources:** [ppo_test.yaml:24-28]()

### Network Architecture

The `model` section configures the neural network architecture:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `fcnet_hiddens` | [256, 256] | Fully connected hidden layer sizes |
| `use_lstm` | false | Whether to use LSTM layers |
| `lstm_cell_size` | 32 | LSTM cell size (unused when `use_lstm: false`) |
| `framestack` | 4 | Number of observation frames to stack |

```mermaid
graph LR
    Input["Input<br/>(Observation × 4)"]
    
    FC1["Fully Connected Layer<br/>(256 units)"]
    FC2["Fully Connected Layer<br/>(256 units)"]
    
    PolicyHead["Policy Head<br/>(Action Distribution)"]
    ValueHead["Value Head<br/>(V(s))"]
    
    Input --> FC1
    FC1 --> FC2
    FC2 --> PolicyHead
    FC2 --> ValueHead
```

The `fcnet_hiddens: [256, 256]` configuration creates a two-layer feedforward network with 256 units per layer. The `framestack: 4` parameter stacks 4 consecutive observations, which helps the agent learn temporal dependencies (e.g., velocity) from sequential frames. This is particularly useful when individual observations don't contain velocity information.

**Sources:** [ppo_test.yaml:33-37]()

### Parallelization Configuration

RLlib's parallelization architecture is configured with these parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_workers` | 4 | Number of parallel rollout workers |
| `num_envs_per_worker` | 16 | Number of vectorized environments per worker |
| `num_gpus` | 1 | Number of GPUs to use for training |
| `batch_mode` | `truncate_episodes` | How to batch episodes (`truncate_episodes` or `complete_episodes`) |
| `rollout_fragment_length` | 16 | Number of timesteps to collect per rollout |

```mermaid
graph TB
    Trainer["RLlib Trainer<br/>(num_gpus: 1)"]
    
    Worker1["Worker 0<br/>(num_envs_per_worker: 16)"]
    Worker2["Worker 1<br/>(num_envs_per_worker: 16)"]
    Worker3["Worker 2<br/>(num_envs_per_worker: 16)"]
    Worker4["Worker 3<br/>(num_envs_per_worker: 16)"]
    
    Env1["Godot Env 1-16"]
    Env2["Godot Env 17-32"]
    Env3["Godot Env 33-48"]
    Env4["Godot Env 49-64"]
    
    Trainer --> Worker1
    Trainer --> Worker2
    Trainer --> Worker3
    Trainer --> Worker4
    
    Worker1 --> Env1
    Worker2 --> Env2
    Worker3 --> Env3
    Worker4 --> Env4
```

This configuration creates 4 workers × 16 environments = **64 parallel Godot environments**. Each worker collects `rollout_fragment_length: 16` timesteps from its 16 environments before sending data to the trainer, resulting in 4 × 16 × 16 = 1024 timesteps per iteration (matching `train_batch_size`).

The `batch_mode: truncate_episodes` setting allows RLlib to use fixed-length trajectory segments even if episodes don't align with batch boundaries, which can improve training efficiency but may introduce bias.

**Sources:** [ppo_test.yaml:27-32]()

### Episode Handling

| Parameter | Value | Description |
|-----------|-------|-------------|
| `no_done_at_end` | false | If true, don't send done=True at episode end |
| `soft_horizon` | false | If true, treat episode boundaries as soft (don't bootstrap at termination) |

```yaml
no_done_at_end: false
soft_horizon: false
```

These parameters control how RLlib handles episode termination:
- `no_done_at_end: false` (default) sends proper done signals, allowing the value function to learn that terminal states have zero future value
- `soft_horizon: false` (default) uses proper bootstrapping at episode boundaries

Both should typically remain `false` for standard episodic training.

**Sources:** [ppo_test.yaml:38-39]()

## Framework Configuration

The `framework` field specifies which deep learning backend to use:

```yaml
framework: torch
```

RLlib supports `torch` (PyTorch) and `tf2` (TensorFlow 2). This configuration uses PyTorch as the backend for all neural network operations.

**Sources:** [ppo_test.yaml:16]()

## Complete Parameter Reference

Here is a comprehensive table of all parameters:

| Section | Parameter | Value | Type | Purpose |
|---------|-----------|-------|------|---------|
| - | `algorithm` | PPO | string | Algorithm selection |
| `stop` | `episode_reward_mean` | 5000 | float | Target mean reward |
| `stop` | `training_iteration` | 1000 | int | Maximum iterations |
| `stop` | `timesteps_total` | 200000000 | int | Maximum timesteps |
| `config` | `env` | godot | string | Environment identifier |
| `config.env_config` | `framerate` | null | int/null | Godot framerate limit |
| `config.env_config` | `action_repeat` | null | int/null | Action repetition count |
| `config.env_config` | `show_window` | false | bool | Render Godot window |
| `config.env_config` | `seed` | 0 | int | Random seed |
| `config` | `framework` | torch | string | DL backend |
| `config` | `lambda` | 0.95 | float | GAE lambda |
| `config` | `gamma` | 0.95 | float | Discount factor |
| `config` | `vf_clip_param` | 1.0 | float | Value function clipping |
| `config` | `clip_param` | 0.2 | float | PPO clipping epsilon |
| `config` | `entropy_coeff` | 0.001 | float | Entropy bonus weight |
| `config` | `entropy_coeff_schedule` | null | list/null | Entropy schedule |
| `config` | `train_batch_size` | 1024 | int | Training batch size |
| `config` | `sgd_minibatch_size` | 128 | int | SGD minibatch size |
| `config` | `num_sgd_iter` | 16 | int | SGD epochs per batch |
| `config` | `num_workers` | 4 | int | Parallel workers |
| `config` | `lr` | 0.0003 | float | Learning rate |
| `config` | `num_envs_per_worker` | 16 | int | Envs per worker |
| `config` | `batch_mode` | truncate_episodes | string | Batching mode |
| `config` | `rollout_fragment_length` | 16 | int | Rollout length |
| `config` | `num_gpus` | 1 | int | GPU count |
| `config.model` | `fcnet_hiddens` | [256, 256] | list[int] | Hidden layer sizes |
| `config.model` | `use_lstm` | false | bool | Enable LSTM |
| `config.model` | `lstm_cell_size` | 32 | int | LSTM cell size |
| `config.model` | `framestack` | 4 | int | Frame stacking count |
| `config` | `no_done_at_end` | false | bool | Disable done signals |
| `config` | `soft_horizon` | false | bool | Soft episode boundaries |

**Sources:** [ppo_test.yaml:1-40]()

## Usage in Training Pipeline

This configuration file is loaded by the RLlib training script and passed to `tune.run()`:

```mermaid
sequenceDiagram
    participant Script as "rllib_example.py"
    participant YAML as "ppo_test.yaml"
    participant Tune as "tune.run()"
    participant RLlib as "RLlib PPO Trainer"
    participant Env as "RayVectorGodotEnv"
    participant Godot as "Godot Processes (×64)"
    
    Script->>YAML: "Load configuration"
    YAML-->>Script: "Config dict"
    
    Script->>Tune: "tune.run(config=config)"
    Tune->>RLlib: "Initialize PPO with config"
    
    RLlib->>Env: "Create env with env_config"
    Env->>Godot: "Launch 4 workers × 16 envs"
    
    loop "Training Loop"
        RLlib->>Env: "Collect rollout_fragment_length steps"
        Env->>Godot: "Step actions"
        Godot-->>Env: "observations, rewards"
        Env-->>RLlib: "train_batch_size samples"
        
        RLlib->>RLlib: "num_sgd_iter × SGD updates"
        
        Note over RLlib: "Check stop criteria:<br/>episode_reward_mean,<br/>training_iteration,<br/>timesteps_total"
    end
```

The configuration defines every aspect of the training pipeline, from environment instantiation to neural network architecture to stopping criteria. Users typically modify this file to tune hyperparameters for their specific environment.

**Sources:** [ppo_test.yaml:1-40]()

## Configuration Considerations

### Memory Usage

The memory footprint scales with parallelization:
- **Total environments:** 4 workers × 16 envs/worker = 64 Godot processes
- **Rollout buffer:** 1024 timesteps × observation size × 4 frames (framestack)
- **Model size:** Determined by `fcnet_hiddens` and observation/action space dimensions

### Training Throughput

The configuration achieves high throughput through:
1. **Parallelization:** 64 parallel environments collecting experiences simultaneously
2. **Disabled rendering:** `show_window: false` eliminates visualization overhead
3. **No framerate limit:** `framerate: null` runs physics at maximum speed
4. **Truncated episodes:** `batch_mode: truncate_episodes` allows fixed-length batches

Expected interactions per second depends on the environment's complexity and the hardware specifications.

### Hyperparameter Tuning

Key parameters to adjust when tuning for a specific environment:

| Parameter | Effect of Increasing | Typical Range |
|-----------|----------------------|---------------|
| `lr` | Faster learning but less stable | 1e-5 to 1e-3 |
| `gamma` | More focus on long-term rewards | 0.9 to 0.999 |
| `lambda` | Lower bias, higher variance in advantages | 0.9 to 0.99 |
| `clip_param` | Larger policy updates allowed | 0.1 to 0.3 |
| `entropy_coeff` | More exploration | 0.0 to 0.01 |
| `num_sgd_iter` | More training per batch but slower iterations | 3 to 30 |
| `train_batch_size` | More diverse training data but slower | 512 to 8192 |

For automated hyperparameter tuning with RLlib, see [Hyperparameter Tuning](#6.3).

**Sources:** [ppo_test.yaml:1-40]()

---

# Page: RLlib Multi-Agent Configuration

# RLlib Multi-Agent Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRAINING_MULTIPLE_POLICIES.md](docs/TRAINING_MULTIPLE_POLICIES.md)
- [examples/rllib_config.yaml](examples/rllib_config.yaml)
- [examples/rllib_example.py](examples/rllib_example.py)
- [godot_rl/wrappers/petting_zoo_wrapper.py](godot_rl/wrappers/petting_zoo_wrapper.py)

</details>



This page documents RLlib-specific configuration for multi-agent training scenarios where different agents (AIControllers) can have different policies, observation spaces, or action spaces. This configuration uses PettingZoo integration and policy mapping functions to enable heterogeneous multi-agent training.

For general RLlib configuration parameters, see [RLlib PPO Configuration](#8.1). For multi-agent training with other frameworks, see [Multi-Agent and Multi-Policy Training](#6.2).

---

## The `env_is_multiagent` Flag

The `env_is_multiagent` configuration flag in `rllib_config.yaml` fundamentally changes how RLlib treats episodes and agent coordination:

| `env_is_multiagent` | Environment Wrapper | Episode Behavior | Use Case |
|---------------------|---------------------|------------------|----------|
| `true` | `ParallelPettingZooEnv` wrapping `GDRLPettingZooEnv` | All agents must complete episode together | Multiple policies with different obs/action spaces |
| `false` | `RayVectorGodotEnv` | Each AIController auto-resets independently | Single shared policy for all agents |

[examples/rllib_config.yaml:3-11]()

```yaml
env_is_multiagent: false  # Set to true for multi-policy training
```

**Sources:** [examples/rllib_config.yaml:3-11](), [docs/TRAINING_MULTIPLE_POLICIES.md:21-37]()

---

## Environment Wrapper Selection

The training script selects the appropriate wrapper based on the `env_is_multiagent` flag:

```mermaid
flowchart TB
    ConfigFile["rllib_config.yaml<br/>env_is_multiagent flag"]
    
    ConfigFile -->|"is_multiagent == true"| PZPath["ParallelPettingZooEnv wrapper"]
    ConfigFile -->|"is_multiagent == false"| RayPath["RayVectorGodotEnv wrapper"]
    
    PZPath --> GDRLPZEnv["GDRLPettingZooEnv"]
    GDRLPZEnv --> GodotEnv1["GodotEnv<br/>TCP socket communication"]
    RayPath --> GodotEnv2["GodotEnv<br/>TCP socket communication"]
    
    GodotEnv1 --> SyncNode["Sync Node in Godot"]
    GodotEnv2 --> SyncNode
    
    SyncNode --> AIControllers["AIController instances<br/>each with policy_name property"]
    
    PolicyNames["agent_policy_names<br/>extracted from Godot"]
    AIControllers -.->|"provides"| PolicyNames
    PolicyNames --> PolicyMapping["policy_mapping_fn<br/>maps agent_id to policy"]
```

The code flow in the training script:

[examples/rllib_example.py:35-48]()

```python
def env_creator(env_config):
    index = env_config.worker_index * exp["config"]["num_envs_per_worker"] + env_config.vector_index
    port = index + GodotEnv.DEFAULT_PORT
    seed = index
    if is_multiagent:
        return ParallelPettingZooEnv(GDRLPettingZooEnv(config=env_config, port=port, seed=seed))
    else:
        return RayVectorGodotEnv(config=env_config, port=port, seed=seed)
```

**Sources:** [examples/rllib_example.py:35-48](), [godot_rl/wrappers/petting_zoo_wrapper.py:26-78]()

---

## Policy Naming and Mapping

### Setting Policy Names in Godot

Each AIController in Godot has a `policy_name` property that can be set in the inspector. Multiple agents can share the same policy name:

```mermaid
graph LR
    subgraph "Godot Scene"
        AI1["AIController 1<br/>policy_name: 'policy1'"]
        AI2["AIController 2<br/>policy_name: 'policy1'"]
        AI3["AIController 3<br/>policy_name: 'policy2'"]
        AI4["AIController 4<br/>policy_name: 'policy1'"]
    end
    
    subgraph "PettingZoo Wrapper"
        Extraction["agent_policy_names extraction<br/>from godot_env"]
    end
    
    subgraph "RLlib Configuration"
        PolicySpec1["PolicySpec()<br/>for 'policy1'"]
        PolicySpec2["PolicySpec()<br/>for 'policy2'"]
    end
    
    AI1 --> Extraction
    AI2 --> Extraction
    AI3 --> Extraction
    AI4 --> Extraction
    
    Extraction -->|"['policy1', 'policy1', 'policy2', 'policy1']"| PolicyMapping["policy_mapping_fn"]
    
    PolicyMapping -->|"maps agents 0,1,3"| PolicySpec1
    PolicyMapping -->|"maps agent 2"| PolicySpec2
```

**Important Constraint:** All agents with the same policy name must have identical observation and action spaces.

[docs/TRAINING_MULTIPLE_POLICIES.md:39-47]()

**Sources:** [docs/TRAINING_MULTIPLE_POLICIES.md:39-47](), [godot_rl/wrappers/petting_zoo_wrapper.py:65-67]()

---

### Policy Mapping Function

The `policy_mapping_fn` maps agent indices to policy names by indexing into the `agent_policy_names` list:

[examples/rllib_example.py:68-69]()

```python
def policy_mapping_fn(agent_id: int, episode, worker, **kwargs) -> str:
    return policy_names[agent_id]
```

The policy names are extracted from a temporary environment during initialization:

[examples/rllib_example.py:56-60]()

```python
if is_multiagent:  # Make temp env to get info needed for multi-agent training config
    print("Starting a temporary multi-agent env to get the policy names")
    tmp_env = GDRLPettingZooEnv(config=exp["config"]["env_config"], show_window=False)
    policy_names = tmp_env.agent_policy_names
    print("Policy names for each Agent (AIController) set in the Godot Environment", policy_names)
```

This mapping is then configured in RLlib:

[examples/rllib_example.py:73-77]()

```python
if is_multiagent:
    exp["config"]["multiagent"] = {
        "policies": {policy_name: PolicySpec() for policy_name in policy_names},
        "policy_mapping_fn": policy_mapping_fn,
    }
```

**Sources:** [examples/rllib_example.py:56-77](), [godot_rl/wrappers/petting_zoo_wrapper.py:65-67]()

---

## Multi-Agent Configuration Structure

When `env_is_multiagent: true`, the training script automatically adds the `multiagent` configuration block to RLlib's config:

```mermaid
graph TB
    YAMLConfig["rllib_config.yaml<br/>env_is_multiagent: true"]
    
    TempEnv["Temporary GDRLPettingZooEnv"]
    
    YAMLConfig --> TempEnv
    
    TempEnv -->|"extracts"| PolicyNames["agent_policy_names<br/>e.g., ['policy1', 'policy1', 'policy2']"]
    
    PolicyNames --> UniqueNames["set(policy_names)<br/>e.g., {'policy1', 'policy2'}"]
    
    UniqueNames --> MultiAgentBlock["multiagent config block"]
    
    MultiAgentBlock --> Policies["policies:<br/>  policy1: PolicySpec()<br/>  policy2: PolicySpec()"]
    
    MultiAgentBlock --> MappingFn["policy_mapping_fn:<br/>lambda agent_id: policy_names[agent_id]"]
    
    Policies --> RLlibConfig["Final RLlib Config"]
    MappingFn --> RLlibConfig
```

The constructed configuration block:

| Field | Type | Description |
|-------|------|-------------|
| `policies` | `Dict[str, PolicySpec]` | Dictionary mapping policy names to PolicySpec instances |
| `policy_mapping_fn` | `Callable` | Function mapping agent_id to policy name |

**Sources:** [examples/rllib_example.py:73-77](), [examples/rllib_config.yaml:3-11]()

---

## Episode Termination Behavior

The `env_is_multiagent` flag drastically changes episode termination semantics:

### Multi-Agent Mode (`env_is_multiagent: true`)

```mermaid
sequenceDiagram
    participant Agent1 as "Agent 1<br/>(AIController)"
    participant Agent2 as "Agent 2<br/>(AIController)"
    participant PZEnv as "GDRLPettingZooEnv"
    participant RLlib as "RLlib Algorithm"
    
    Note over Agent1,RLlib: Episode in progress
    
    Agent1->>PZEnv: "done = true"
    
    Note over Agent1: "Receives zero actions<br/>until all done"
    
    PZEnv->>Agent1: "action = [0, 0, 0, ...]"
    Agent2->>PZEnv: "done = false"
    PZEnv->>Agent2: "action = [actual values]"
    
    Note over Agent1,Agent2: "Agent 1 frozen with zero actions"
    
    Agent2->>PZEnv: "done = true"
    
    Note over PZEnv,RLlib: "All agents done, episode ends"
    
    RLlib->>PZEnv: "reset()"
    PZEnv->>Agent1: "needs_reset = true"
    PZEnv->>Agent2: "needs_reset = true"
```

[godot_rl/wrappers/petting_zoo_wrapper.py:132-138]()

```python
# Once an agent (AIController) has done = true, it will not receive any more actions until all agents in the
# Godot env have done = true. For agents that received no actions, we will set zeros instead for
# compatibility.
godot_actions = [
    (actions[agent] if agent in actions else np.zeros_like(self.action_spaces[agent_idx].sample()))
    for agent_idx, agent in enumerate(self.agents)
]
```

[docs/TRAINING_MULTIPLE_POLICIES.md:30-36]()

### Single-Agent Mode (`env_is_multiagent: false`)

```mermaid
sequenceDiagram
    participant Agent1 as "Agent 1<br/>(AIController)"
    participant Agent2 as "Agent 2<br/>(AIController)"
    participant RayEnv as "RayVectorGodotEnv"
    participant RLlib as "RLlib Algorithm"
    
    Note over Agent1,RLlib: "Independent episodes"
    
    Agent1->>RayEnv: "done = true"
    
    Note over Agent1: "Auto-resets in Godot<br/>continues receiving actions"
    
    Agent1->>Agent1: "reset() internally"
    RayEnv->>Agent1: "action = [new values]"
    
    Agent2->>RayEnv: "done = false"
    RayEnv->>Agent2: "action = [new values]"
    
    Note over Agent1,Agent2: "Both agents continue independently"
```

[docs/TRAINING_MULTIPLE_POLICIES.md:37]()

**Key Difference:** In single-agent mode, agents auto-reset and continue receiving actions even after `done = true`. In multi-agent mode, agents with `done = true` receive zero actions until all agents are done.

**Sources:** [docs/TRAINING_MULTIPLE_POLICIES.md:30-37](), [godot_rl/wrappers/petting_zoo_wrapper.py:132-155]()

---

## Configuration Parameters

### Multi-Agent Specific Parameters

[examples/rllib_config.yaml:3-11]()

```yaml
# Multi-agent-env setting:
# If true:
# - Any AIController with done = true will receive zeroes as action values until all AIControllers are done
# - ai_controller.needs_reset will also be set to true every time a new episode begins
# If false:
# - AIControllers auto-reset in Godot and will receive actions after setting done = true
# - Each AIController has its own episodes that can end/reset at any point
env_is_multiagent: false
```

### Environment Workers

When `env_is_multiagent: true`, the `num_envs_per_worker` parameter controls how many Godot processes to launch per worker:

[examples/rllib_config.yaml:49]()

```yaml
num_envs_per_worker: 1  # This will be set automatically if not multi-agent
```

[examples/rllib_example.py:61-65]()

When `env_is_multiagent: false`, this value is automatically set to the number of AIControllers:

```python
else:  # Make temp env to get info needed for setting num_workers training config
    print("Starting a temporary env to get the number of envs and auto-set the num_envs_per_worker config value")
    tmp_env = GodotEnv(env_path=exp["config"]["env_config"]["env_path"], show_window=False)
    num_envs = tmp_env.num_envs
```

[examples/rllib_example.py:78-79]()

```python
else:
    exp["config"]["num_envs_per_worker"] = num_envs
```

**Sources:** [examples/rllib_config.yaml:49](), [examples/rllib_example.py:61-79]()

---

## ONNX Export for Multi-Agent

After training, the script exports separate ONNX models for each unique policy:

```mermaid
graph TB
    Checkpoint["Training Checkpoint"]
    
    Checkpoint --> Algorithm["Algorithm.from_checkpoint()"]
    
    Algorithm --> CheckMultiAgent{"is_multiagent?"}
    
    CheckMultiAgent -->|"true"| ForEachPolicy["For each unique policy_name"]
    CheckMultiAgent -->|"false"| SingleExport["Export single policy"]
    
    ForEachPolicy --> GetPolicy["ppo.get_policy(policy_name)"]
    SingleExport --> GetDefaultPolicy["ppo.get_policy()"]
    
    GetPolicy --> ExportMulti["export_model(onnx=12)<br/>result_path/onnx_export/policy_name_onnx"]
    GetDefaultPolicy --> ExportSingle["export_model(onnx=12)<br/>result_path/onnx_export/single_agent_policy_onnx"]
```

[examples/rllib_example.py:106-116]()

```python
if is_multiagent:
    for policy_name in set(policy_names):
        ppo.get_policy(policy_name).export_model(f"{result_path}/onnx_export/{policy_name}_onnx", onnx=12)
        print(
            f"Saving onnx policy to {pathlib.Path(f'{result_path}/onnx_export/{policy_name}_onnx').resolve()}"
        )
else:
    ppo.get_policy().export_model(f"{result_path}/onnx_export/single_agent_policy_onnx", onnx=12)
    print(
        f"Saving onnx policy to {pathlib.Path(f'{result_path}/onnx_export/single_agent_policy_onnx').resolve()}"
    )
```

Each policy is saved to a separate directory named after the policy: `{policy_name}_onnx/`. This allows different AIControllers in Godot to load their corresponding policy models for inference.

**Sources:** [examples/rllib_example.py:100-116]()

---

## Complete Configuration Example

Here is a complete multi-agent training workflow:

1. **Set policy names in Godot:** Each AIController gets a `policy_name` property (e.g., "predator", "prey")
2. **Configure YAML:** Set `env_is_multiagent: true` in `rllib_config.yaml`
3. **Run training:** `python rllib_example.py`
4. **Automatic configuration:** Script creates temporary env to extract policy names and builds `multiagent` config block
5. **Training:** RLlib trains separate policies using the policy mapping function
6. **Export:** Separate ONNX files created for each policy

Example terminal output:

```
Starting a temporary multi-agent env to get the policy names
Policy names for each Agent (AIController) set in the Godot Environment ['policy1', 'policy1', 'policy2']
...
Saving onnx policy to /path/to/logs/rllib/onnx_export/policy1_onnx
Saving onnx policy to /path/to/logs/rllib/onnx_export/policy2_onnx
```

**Sources:** [docs/TRAINING_MULTIPLE_POLICIES.md:49-59](), [examples/rllib_example.py:56-116]()

---

## Summary Table

| Configuration | `env_is_multiagent: true` | `env_is_multiagent: false` |
|---------------|---------------------------|----------------------------|
| **Wrapper** | `ParallelPettingZooEnv(GDRLPettingZooEnv)` | `RayVectorGodotEnv` |
| **Episode sync** | All agents must finish together | Independent episodes per agent |
| **Action after done** | Zero actions until all done | Continues receiving actions |
| **Policy support** | Multiple heterogeneous policies | Single shared policy |
| **Config block** | Requires `multiagent` dict | No special config needed |
| **ONNX export** | One file per unique policy | Single policy file |
| **Use case** | Different obs/action spaces | Homogeneous agents with same spaces |

**Sources:** [examples/rllib_config.yaml:3-11](), [docs/TRAINING_MULTIPLE_POLICIES.md:30-37]()