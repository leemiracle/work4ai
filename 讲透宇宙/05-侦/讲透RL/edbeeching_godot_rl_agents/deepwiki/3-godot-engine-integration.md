<!-- source: DeepWiki mcp.deepwiki.com · repo edbeeching/godot_rl_agents · page 3 Godot Engine Integration · fetched 2026-12-07 -->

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

