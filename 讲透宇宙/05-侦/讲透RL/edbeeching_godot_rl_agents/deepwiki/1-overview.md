<!-- source: DeepWiki mcp.deepwiki.com · repo edbeeching/godot_rl_agents · page 1 Overview · fetched 2026-12-07 -->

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

