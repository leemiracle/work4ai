<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 7 Action System · fetched 2026-12-07 -->

# Action System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macad_gym/carla/multi_env.py](src/macad_gym/carla/multi_env.py)
- [src/macad_gym/core/sensors/hud.py](src/macad_gym/core/sensors/hud.py)

</details>



The Action System defines how actions are specified, processed, and applied to actors in MACAD-Gym. This system handles the conversion of high-level action commands (discrete or continuous) into low-level vehicle/pedestrian controls that are applied to CARLA actors.

For information about observation processing, see [Observation System](#6). For reward computation, see [Rewards and Termination](#8).

## Overview

The Action System consists of three main components:

1. **Action Space Definition**: Specifies the structure and valid range of actions for each actor
2. **Action Processing**: Converts actions from the policy into control parameters (throttle, steer, brake)
3. **Control Application**: Applies processed actions to CARLA actors based on their control mode

Actions are provided to the environment via the `step(action_dict)` method, where `action_dict` is a dictionary mapping actor IDs to their corresponding actions. The system supports both discrete and continuous action spaces, as well as three control modes: model-driven, manual (keyboard), and autopilot.

Sources: [src/macad_gym/carla/multi_env.py:1102-1377]()

## Action Space Structure

The action space is configured during environment initialization and can be either discrete or continuous based on the `discrete_actions` configuration parameter.

### Discrete Action Space

When `discrete_actions=True`, each actor has a `Discrete(9)` action space. Actions are integer indices (0-8) that map to predefined [throttle, steer] pairs defined in the `DISCRETE_ACTIONS` dictionary.

**DISCRETE_ACTIONS Mapping**

| Action Index | Throttle | Steer | Description |
|--------------|----------|-------|-------------|
| 0 | 0.0 | 0.0 | Coast |
| 1 | 0.0 | -0.5 | Turn left (no throttle) |
| 2 | 0.0 | 0.5 | Turn right (no throttle) |
| 3 | 1.0 | 0.0 | Forward |
| 4 | -0.5 | 0.0 | Brake |
| 5 | 0.5 | -0.05 | Forward left |
| 6 | 0.5 | 0.05 | Forward right |
| 7 | -0.5 | -0.5 | Brake left |
| 8 | -0.5 | 0.5 | Brake right |

### Continuous Action Space

When `discrete_actions=False`, each actor has a `Box(-1.0, 1.0, shape=(2,))` action space. Actions are continuous 2D vectors where:
- `action[0]`: Forward/backward control (throttle/brake)
- `action[1]`: Steering control

The action space is defined in the environment's `__init__` method and stored as a `gym.spaces.Dict` with one entry per actor.

Sources: [src/macad_gym/carla/multi_env.py:174-193](), [src/macad_gym/carla/multi_env.py:356-370]()

## Action Input and Dictionary Structure

Actions are passed to the environment using the `step(action_dict)` method. The `action_dict` must be a dictionary where:
- **Keys**: Actor IDs (strings matching keys in `self._actor_configs`)
- **Values**: Actions in the format expected by the action space (int for discrete, array/list for continuous)

```mermaid
graph LR
    Policy["RL Policy/Agent"] -->|"produces"| ActionDict["action_dict<br/>{actor_id: action}"]
    ActionDict -->|"passed to"| StepMethod["env.step(action_dict)"]
    StepMethod -->|"validates & processes"| ProcessedActions["Processed Actions"]
    ProcessedActions -->|"applied to"| CarlaActors["CARLA Actors"]
    
    subgraph "Action Dict Example"
        ExampleDiscrete["{'car1': 3, 'car2': 6}"]
        ExampleContinuous["{'car1': [0.8, -0.1],<br/>'car2': [0.5, 0.2]}"]
    end
```

**Action Dict Validation**

The `step()` method performs validation before processing:
1. Checks that `action_dict` is a dictionary
2. Verifies all actor IDs in `action_dict` exist in the environment
3. Ensures environment has been initialized with `reset()`

Sources: [src/macad_gym/carla/multi_env.py:1102-1151]()

## Action Processing Pipeline

The following diagram illustrates the complete action processing flow from input to application:

```mermaid
graph TB
    Input["action_dict input"] --> StepMethod["step(action_dict)"]
    StepMethod --> Validate["Validate action_dict"]
    Validate --> Loop["For each (actor_id, action)"]
    Loop --> InternalStep["_step(actor_id, action)"]
    
    InternalStep --> ActionType{"discrete_actions?"}
    ActionType -->|"Yes"| LookupDiscrete["action = DISCRETE_ACTIONS[int(action)]"]
    ActionType -->|"No"| UseContinuous["action = [action[0], action[1]]"]
    
    LookupDiscrete --> Squash{"squash_action_logits?"}
    UseContinuous --> Squash
    
    Squash -->|"Yes"| SigmoidTransform["forward = 2*(sigmoid(action[0]) - 0.5)<br/>steer = 2*(sigmoid(action[1]) - 0.5)<br/>throttle = clip(forward, 0, 1)<br/>brake = abs(clip(forward, -1, 0))"]
    Squash -->|"No"| ClipTransform["throttle = clip(action[0], 0, 0.6)<br/>brake = abs(clip(action[0], -1, 0))<br/>steer = clip(action[1], -1, 1)"]
    
    SigmoidTransform --> ControlMode{"Control Mode?"}
    ClipTransform --> ControlMode
    
    ControlMode -->|"manual_control"| Manual["KeyboardControl.parse_events()<br/>Ignores model action"]
    ControlMode -->|"auto_control"| Auto["actor.set_autopilot(True)<br/>Ignores model action"]
    ControlMode -->|"model"| Apply["Apply control to actor"]
    
    Manual --> WorldTick["world.tick() if sync_server"]
    Auto --> WorldTick
    Apply --> ActorType{"Actor Type?"}
    
    ActorType -->|"vehicle"| VehicleControl["actor.apply_control(<br/>carla.VehicleControl(<br/>  throttle, steer, brake,<br/>  hand_brake, reverse))"]
    ActorType -->|"pedestrian"| PedestrianControl["actor.apply_control(<br/>carla.WalkerControl(<br/>  speed, direction))"]
    
    VehicleControl --> WorldTick
    PedestrianControl --> WorldTick
    
    WorldTick --> ReadObs["Read observations & compute reward"]
    ReadObs --> Return["Return (obs, reward, done, info)"]
```

### Processing Steps

1. **Discrete Action Lookup**: If using discrete actions, the integer index is converted to a [throttle, steer] pair via the `DISCRETE_ACTIONS` dictionary

2. **Action Squashing** (optional): If `squash_action_logits=True`, actions are transformed using the sigmoid function to ensure smooth gradients during training
   - Used primarily when actions come from neural network logits
   - Formula: `forward = 2 * (sigmoid(action[0]) - 0.5)`, `steer = 2 * (sigmoid(action[1]) - 0.5)`

3. **Value Clipping**: Actions are clipped to valid ranges
   - Without squashing: `throttle ∈ [0, 0.6]`, `steer ∈ [-1, 1]`
   - `brake` is computed as the absolute value of negative throttle commands

4. **Control Mode Routing**: Actions are routed based on actor configuration
   
5. **Actor-Specific Application**: Controls are applied using appropriate CARLA API calls

Sources: [src/macad_gym/carla/multi_env.py:1192-1298](), [src/macad_gym/carla/multi_env.py:1209-1220](), [src/macad_gym/carla/multi_env.py:1502-1504]()

## Control Modes

Each actor can be configured with one of three control modes via the actor configuration dictionary:

### Model-Driven Control (Default)

When both `manual_control=False` and `auto_control=False`, actions from the RL policy are directly applied to the actor. This is the standard mode for training RL agents.

**Vehicle Control Application**:
```
carla.VehicleControl(
    throttle=throttle,
    steer=steer,
    brake=brake,
    hand_brake=hand_brake,
    reverse=reverse
)
```

**Pedestrian Control Application**:
```
carla.WalkerControl(
    speed=3.0 * throttle,
    direction=carla.Vector3D(x_dir, y_dir, 0.0)
)
```

### Manual Control Mode

When `manual_control=True`, the actor is controlled via keyboard input using the `KeyboardControl` class. Model actions are ignored. Only one actor per environment can have manual control enabled.

**Key Features**:
- Keyboard events are parsed at each step via `KeyboardControl.parse_events()`
- A dedicated camera view is rendered for the manually controlled actor
- HUD displays vehicle information (speed, location, collisions)
- Clock is maintained at 60 FPS for smooth control

The manual control camera and HUD are rendered separately from the model observation views.

### Autopilot Mode

When `auto_control=True`, CARLA's built-in autopilot takes control of the vehicle. Model actions are ignored. The autopilot uses CARLA's TrafficManager to follow roads and obey traffic rules.

Autopilot is enabled via:
```
actor.set_autopilot(True, self._traffic_manager.get_port())
```

Sources: [src/macad_gym/carla/multi_env.py:1229-1251](), [src/macad_gym/carla/multi_env.py:1264-1291](), [src/macad_gym/carla/multi_env.py:970-985]()

## Control Mode Routing Diagram

```mermaid
graph TB
    ActorConfig["Actor Configuration"] --> CheckManual{"manual_control?"}
    
    CheckManual -->|"True"| ManualPath["Manual Control Path"]
    CheckManual -->|"False"| CheckAuto{"auto_control?"}
    
    CheckAuto -->|"True"| AutoPath["Autopilot Path"]
    CheckAuto -->|"False"| ModelPath["Model-Driven Path"]
    
    ManualPath --> ManualClock["self._control_clock.tick(60)"]
    ManualClock --> ParseEvents["KeyboardControl.parse_events()"]
    ParseEvents --> RenderManual["Render manual control camera + HUD"]
    RenderManual --> TickWorld["world.tick()"]
    
    AutoPath --> SetAutopilot["actor.set_autopilot(True, port)"]
    SetAutopilot --> TickWorld
    
    ModelPath --> ProcessAction["Process model action:<br/>throttle, steer, brake"]
    ProcessAction --> CheckType{"Actor type?"}
    
    CheckType -->|"vehicle"| ApplyVehicle["actor.apply_control(<br/>VehicleControl(...))"]
    CheckType -->|"pedestrian"| ApplyPedestrian["actor.apply_control(<br/>WalkerControl(...))"]
    
    ApplyVehicle --> TickWorld
    ApplyPedestrian --> TickWorld
    
    TickWorld --> ObsReward["Read observation & compute reward"]
```

Sources: [src/macad_gym/carla/multi_env.py:1229-1298]()

## Actor Type-Specific Control Application

Different actor types require different control structures:

### Vehicle Control (4-Wheel and 2-Wheel)

For actors with type `vehicle_4W` or `vehicle_2W`, actions are applied using `carla.VehicleControl`:

**Control Parameters**:
- `throttle`: Acceleration pedal [0, 1]
- `steer`: Steering angle [-1, 1] (left to right)
- `brake`: Brake pedal [0, 1]
- `hand_brake`: Boolean for hand brake
- `reverse`: Boolean for reverse gear

### Pedestrian Control

For actors with type `pedestrian`, actions are applied using `carla.WalkerControl`:

**Control Parameters**:
- `speed`: Movement speed (typically `3.0 * throttle`)
- `direction`: 3D vector indicating movement direction
  - Computed from yaw angle: `direction = Vector3D(cos(yaw), sin(yaw), 0)`
  - Yaw is adjusted by `steer * 10.0` degrees

**Pedestrian Action Processing**:
```
rotation = actor.get_transform().rotation
rotation.yaw += steer * 10.0
x_dir = math.cos(math.radians(rotation.yaw))
y_dir = math.sin(math.radians(rotation.yaw))
actor.apply_control(carla.WalkerControl(
    speed=3.0 * throttle,
    direction=carla.Vector3D(x_dir, y_dir, 0.0)
))
```

### Traffic Light Control

Traffic light actors cannot be directly controlled via actions. They are passive actors that exist in the world and can be queried but not commanded.

Sources: [src/macad_gym/carla/multi_env.py:1264-1291]()

## Synchronous Step Execution

When `sync_server=True`, the environment performs a synchronous world tick after applying each actor's control:

```
if self._sync_server:
    self.world.tick()
```

This ensures:
- Deterministic simulation behavior
- Consistent physics updates
- Reliable sensor data collection
- Reproducible training runs

The synchronous mode is critical for multi-agent coordination, as it ensures all actors' actions are applied before the world state advances.

Sources: [src/macad_gym/carla/multi_env.py:1297-1300]()

## Action Storage and Logging

After processing, action information is stored in the measurement dictionary for logging and debugging:

**Stored Action Data**:
- `py_measurements["action"]`: The original action value (discrete index or continuous vector)
- `py_measurements["control"]`: A dictionary containing the processed control values:
  - `steer`: Final steering value
  - `throttle`: Final throttle value
  - `brake`: Final brake value
  - `reverse`: Reverse gear state
  - `hand_brake`: Hand brake state

This information is available in the `info` dictionary returned by `step()` and can be logged to disk when `log_measurements=True`.

Sources: [src/macad_gym/carla/multi_env.py:1307-1318]()

## Helper Functions

### sigmoid(x)

Applies the sigmoid transformation to convert unbounded logits to [0, 1] range:

```
sigmoid(x) = exp(x) / (1 + exp(x))
```

Used when `squash_action_logits=True` to transform raw neural network outputs.

### get_next_actions(measurements, is_discrete_actions)

A utility function that generates waypoint-following actions based on the planner's next command. Maps planner commands to appropriate discrete actions:

| Command | Discrete Action |
|---------|----------------|
| REACH_GOAL | 0 (coast) |
| GO_STRAIGHT | 3 (forward) |
| TURN_RIGHT | 6 (forward right) |
| TURN_LEFT | 5 (forward left) |
| LANE_FOLLOW | 3 (forward) |

This function is useful for testing and debugging, allowing environments to execute planned routes without trained policies.

Sources: [src/macad_gym/carla/multi_env.py:1518-1545](), [src/macad_gym/carla/multi_env.py:1502-1504]()

## Configuration Parameters

Action system behavior is controlled by the following configuration parameters:

**Environment-Level Configuration** (`configs["env"]`):
- `discrete_actions` (bool): Whether to use discrete or continuous action space
- `squash_action_logits` (bool): Whether to apply sigmoid transformation to actions
- `sync_server` (bool): Whether to perform synchronous world ticks after each action

**Actor-Level Configuration** (`configs["actors"][actor_id]`):
- `manual_control` (bool): Enable keyboard control for this actor
- `auto_control` (bool): Enable CARLA autopilot for this actor
- `type` (str): Actor type ("vehicle_4W", "vehicle_2W", "pedestrian", "traffic_light")

Sources: [src/macad_gym/carla/multi_env.py:88-134](), [src/macad_gym/carla/multi_env.py:320-329]()

## Action Space Code References

The action space is implemented across several key locations:

**Action Space Definition**:
- Discrete: [src/macad_gym/carla/multi_env.py:357-363]()
- Continuous: [src/macad_gym/carla/multi_env.py:365-370]()
- DISCRETE_ACTIONS mapping: [src/macad_gym/carla/multi_env.py:174-193]()

**Action Processing**:
- Main step method: [src/macad_gym/carla/multi_env.py:1102-1191]()
- Internal _step method: [src/macad_gym/carla/multi_env.py:1192-1377]()
- Discrete action lookup: [src/macad_gym/carla/multi_env.py:1209-1210]()
- Action squashing: [src/macad_gym/carla/multi_env.py:1212-1220]()

**Control Application**:
- Manual control: [src/macad_gym/carla/multi_env.py:1229-1246]()
- Autopilot: [src/macad_gym/carla/multi_env.py:1247-1251]()
- Vehicle control: [src/macad_gym/carla/multi_env.py:1283-1291]()
- Pedestrian control: [src/macad_gym/carla/multi_env.py:1267-1278]()

**Supporting Code**:
- Sigmoid function: [src/macad_gym/carla/multi_env.py:1502-1504]()
- KeyboardControl import: [src/macad_gym/carla/multi_env.py:49]()
- Get next actions utility: [src/macad_gym/carla/multi_env.py:1518-1545]()

---

