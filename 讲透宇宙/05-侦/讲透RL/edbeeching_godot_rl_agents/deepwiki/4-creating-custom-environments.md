<!-- source: DeepWiki mcp.deepwiki.com · repo edbeeching/godot_rl_agents · page 4 Creating Custom Environments · fetched 2026-12-07 -->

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

