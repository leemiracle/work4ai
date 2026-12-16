<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 9 Policy System · fetched 2026-11-13 -->

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/envs/metadrive_env.py](metadrive/envs/metadrive_env.py)
- [metadrive/manager/scenario_traffic_manager.py](metadrive/manager/scenario_traffic_manager.py)
- [metadrive/manager/traffic_manager.py](metadrive/manager/traffic_manager.py)
- [metadrive/obs/top_down_obs.py](metadrive/obs/top_down_obs.py)
- [metadrive/obs/top_down_obs_multi_channel.py](metadrive/obs/top_down_obs_multi_channel.py)
- [metadrive/policy/idm_policy.py](metadrive/policy/idm_policy.py)
- [metadrive/policy/replay_policy.py](metadrive/policy/replay_policy.py)
- [metadrive/scenario/parse_object_state.py](metadrive/scenario/parse_object_state.py)
- [metadrive/tests/vis_env/vis_waymo_env.py](metadrive/tests/vis_env/vis_waymo_env.py)
- [metadrive/utils/draw_top_down_map.py](metadrive/utils/draw_top_down_map.py)
- [metadrive/utils/interpolating_line.py](metadrive/utils/interpolating_line.py)

</details>



## Purpose and Scope

The Policy System in MetaDrive defines the control logic for vehicles and traffic participants. It provides the decision-making layer that determines steering and acceleration actions for all moving objects in the simulation. This system bridges high-level driving behaviors (lane changing, trajectory following, human input) with low-level vehicle control commands.

For information about how policies are assigned to vehicles and managed during simulation, see the Agent Management and Control system ([8](#8)). For details on the manual control input devices, see Manual Control System ([8.2](#8.2)).

---

## Policy Architecture Overview

All policies in MetaDrive implement a common interface centered around the `act()` method, which returns control actions. Policies receive a `control_object` (typically a `BaseVehicle`) and use its sensors, state, and navigation to compute appropriate actions.

```mermaid
graph TB
    subgraph "Policy Hierarchy"
        BasePolicy["BasePolicy<br/>(Abstract Base)"]
        ManualControl["ManualControlPolicy<br/>Human Input"]
        Takeover["TakeoverPolicy<br/>Human Override"]
        IDM["IDMPolicy<br/>Intelligent Driver Model"]
        TrajectoryIDM["TrajectoryIDMPolicy<br/>Path Following"]
        ManualIDM["ManualControllableIDMPolicy<br/>Hybrid Control"]
        Replay["ReplayTrafficParticipantPolicy<br/>Trajectory Replay"]
        ReplayEgo["ReplayEgoCarPolicy<br/>SDC Replay"]
    end
    
    subgraph "Policy Assignment"
        PGTrafficMgr["PGTrafficManager"]
        ScenarioTrafficMgr["ScenarioTrafficManager"]
        AgentMgr["VehicleAgentManager"]
    end
    
    subgraph "Control Flow"
        Vehicle["BaseVehicle.before_step"]
        Physics["BulletPhysics"]
    end
    
    BasePolicy --> ManualControl
    BasePolicy --> Takeover
    BasePolicy --> IDM
    BasePolicy --> Replay
    
    IDM --> TrajectoryIDM
    IDM --> ManualIDM
    Replay --> ReplayEgo
    
    PGTrafficMgr -->|assigns| IDM
    ScenarioTrafficMgr -->|assigns| Replay
    ScenarioTrafficMgr -->|assigns| TrajectoryIDM
    AgentMgr -->|assigns| ManualControl
    
    ManualControl -->|action| Vehicle
    IDM -->|action| Vehicle
    Replay -->|state| Vehicle
    Vehicle --> Physics
```

**Policy Assignment Flow**

Sources: [metadrive/policy/idm_policy.py:1-504](), [metadrive/policy/replay_policy.py:1-89](), [metadrive/manager/traffic_manager.py:1-423](), [metadrive/manager/scenario_traffic_manager.py:1-410]()

---

## BasePolicy Interface

While the `BasePolicy` source is not provided in the files, its interface can be inferred from policy implementations:

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(control_object, random_seed)` | Initialize policy with vehicle reference and seed | - |
| `act(*args, **kwargs)` | Compute control action for current timestep | `[steering, acceleration]` or `None` |
| `reset()` | Reset internal state between episodes | - |
| `action_info` | Dictionary storing action metadata | `dict` |

All policies maintain a reference to their `control_object` (the vehicle they control) and can access its sensors, navigation, and physical state through this reference.

Sources: [metadrive/policy/idm_policy.py:225-230](), [metadrive/policy/replay_policy.py:17-21]()

---

## IDM-Based Policies

### IDMPolicy: Intelligent Driver Model

The `IDMPolicy` class implements a realistic autonomous driving behavior based on the Intelligent Driver Model (IDM) for longitudinal control and PID controllers for lateral control. It is the primary policy used for traffic vehicles in procedurally generated environments.

```mermaid
graph TB
    subgraph "IDMPolicy Components"
        Act["act()<br/>Main Decision Loop"]
        MoveNext["move_to_next_road()<br/>Routing Logic"]
        LaneChange["lane_change_policy()<br/>Overtaking Decisions"]
        Steering["steering_control()<br/>PID Lateral Control"]
        Acceleration["acceleration()<br/>IDM Longitudinal"]
    end
    
    subgraph "Perception"
        Lidar["control_object.lidar"]
        FrontBack["FrontBackObjects<br/>Object Detection"]
        CurrentLanes["navigation.current_ref_lanes"]
    end
    
    subgraph "Parameters"
        NormalSpeed["NORMAL_SPEED = 30 km/h"]
        CreepSpeed["CREEP_SPEED = 5 km/h"]
        TimeWanted["TIME_WANTED = 1.5s"]
        DistWanted["DISTANCE_WANTED = 10m"]
        LaneChangeFreq["LANE_CHANGE_FREQ = 50 steps"]
    end
    
    Act --> MoveNext
    Act --> FrontBack
    MoveNext --> CurrentLanes
    FrontBack --> LaneChange
    LaneChange --> Steering
    LaneChange --> Acceleration
    
    Lidar --> FrontBack
    
    Parameters --> Act
```

**IDM Policy Decision Flow**

**Key Parameters** ([metadrive/policy/idm_policy.py:185-223]()):

| Parameter | Value | Description |
|-----------|-------|-------------|
| `NORMAL_SPEED` | 30 km/h | Target cruising speed |
| `CREEP_SPEED` | 5 km/h | Speed when waiting for safe lane change |
| `TIME_WANTED` | 1.5 s | Desired time gap to front vehicle |
| `DISTANCE_WANTED` | 10.0 m | Desired jam distance to front vehicle |
| `DELTA` | 10.0 | Exponent of velocity term in IDM formula |
| `LANE_CHANGE_FREQ` | 50 steps | Minimum steps between lane changes |
| `SAFE_LANE_CHANGE_DISTANCE` | 15 m | Minimum clearance for lane change |

**Action Computation** ([metadrive/policy/idm_policy.py:236-268]()):

1. **Routing**: `move_to_next_road()` updates `routing_target_lane` based on navigation checkpoints
2. **Perception**: Uses `FrontBackObjects.get_find_front_back_objs()` to detect vehicles in current, left, and right lanes
3. **Lane Change Logic**: `lane_change_policy()` decides whether to change lanes based on:
   - Road topology changes (lane merging)
   - Overtaking opportunities (speed differential > 10 km/h)
   - Safety checks (front/back clearance)
4. **Steering Control**: PID controller tracks target lane centerline ([metadrive/policy/idm_policy.py:294-302]())
5. **Acceleration Control**: IDM formula balances desired speed with safe following distance ([metadrive/policy/idm_policy.py:304-312]())

**IDM Acceleration Formula**:
```
acc = ACC_FACTOR * (1 - (v / v_target)^DELTA) - ACC_FACTOR * (d_star / d)^2

where:
  d_star = d0 + v*T + v*dv / (2*sqrt(a*b))
  d0 = DISTANCE_WANTED
  T = TIME_WANTED
  dv = velocity difference with front vehicle
```

Sources: [metadrive/policy/idm_policy.py:178-413]()

### FrontBackObjects: Perception Utility

The `FrontBackObjects` class provides structured access to nearby vehicles for decision-making:

```mermaid
graph LR
    subgraph "Lane Structure"
        Left["Left Lane"]
        Current["Current Lane"]
        Right["Right Lane"]
    end
    
    subgraph "Detected Objects"
        LF["left_front_object()"]
        F["front_object()"]
        RF["right_front_object()"]
        LB["left_back_object()"]
        B["back_object()"]
        RB["right_back_object()"]
    end
    
    subgraph "Distances"
        LFD["left_front_min_distance()"]
        FD["front_min_distance()"]
        RFD["right_front_min_distance()"]
        LBD["left_back_min_distance()"]
        BD["back_min_distance()"]
        RBD["right_back_min_distance()"]
    end
    
    Left --> LF
    Left --> LB
    Current --> F
    Current --> B
    Right --> RF
    Right --> RB
    
    LF --> LFD
    F --> FD
    RF --> RFD
    LB --> LBD
    B --> BD
    RB --> RBD
```

**FrontBackObjects Detection Grid**

The `get_find_front_back_objs()` method ([metadrive/policy/idm_policy.py:83-133]()) searches for the nearest objects in six positions (front/back × left/current/right), considering:
- Objects on the current lane
- Objects on adjacent lanes at the same longitudinal position
- Objects on connected downstream/upstream lanes

Sources: [metadrive/policy/idm_policy.py:11-176]()

### TrajectoryIDMPolicy: Path Following

`TrajectoryIDMPolicy` specializes `IDMPolicy` for following a predetermined trajectory while maintaining IDM-based speed control. It is used in scenario-based environments for reactive traffic vehicles.

**Key Differences from Base IDMPolicy**:
- `traj_to_follow`: A `PointLane` representing the desired trajectory ([metadrive/policy/idm_policy.py:446]())
- `enable_lane_change`: Always `False` (no lane changes, follow path exactly)
- `destination`: Target endpoint for arrival detection ([metadrive/policy/idm_policy.py:449]())
- Selective speed control: IDM acceleration computed only every `IDM_ACT_BATCH_SIZE` steps for performance ([metadrive/policy/idm_policy.py:475-489]())

**Arrival Detection** ([metadrive/policy/idm_policy.py:460-463]()):
```
arrive_destination = norm(vehicle.position - destination) < DEST_REGION_RADIUS (2m)
```

Sources: [metadrive/policy/idm_policy.py:436-504]()

### ManualControllableIDMPolicy: Hybrid Control

This policy enables seamless switching between manual control and IDM automation ([metadrive/policy/idm_policy.py:415-434]()):

```mermaid
graph TB
    Check{"control_object ==<br/>engine.current_track_agent?"}
    Manual["ManualControlPolicy.act()<br/>Use keyboard/wheel input"]
    IDM["IDMPolicy.act()<br/>Use autonomous control"]
    
    Check -->|Yes| Manual
    Check -->|No| IDM
```

**Hybrid Control Logic**

Used primarily in multi-agent environments where one vehicle is manually controlled while others use IDM. The policy checks if its `control_object` matches `engine.current_track_agent` to decide which behavior to use.

Sources: [metadrive/policy/idm_policy.py:415-434]()

---

## Replay Policies

Replay policies deterministically reproduce recorded trajectories from real-world datasets, ensuring that traffic participants follow their original behavior exactly.

### ReplayTrafficParticipantPolicy

The base replay policy directly sets vehicle state from recorded data without using physics simulation for the replayed vehicle:

```mermaid
graph TB
    Track["track: Recorded Trajectory"]
    Parse["get_trajectory_info()<br/>Parse all timesteps"]
    TrajInfo["traj_info: List[state_dict]"]
    
    Act["act()<br/>At current timestep"]
    Valid{"is_current_step_valid?"}
    SetState["Set position, velocity,<br/>heading, angular_velocity"]
    ReturnNone["return None<br/>(no physics action)"]
    
    Track --> Parse
    Parse --> TrajInfo
    TrajInfo --> Act
    Act --> Valid
    Valid -->|Yes| SetState
    Valid -->|No| ReturnNone
    SetState --> ReturnNone
```

**Replay Policy State Setting Flow**

**Implementation Details** ([metadrive/policy/replay_policy.py:10-75]()):

1. **Initialization**: `get_trajectory_info()` parses the entire trajectory into a list of state dictionaries using `parse_object_state()`
2. **Lazy Parsing**: States before `episode_step` are set to `None` to save computation
3. **Action Execution**: `act()` retrieves the state for current timestep and directly sets:
   - `position`: Via `control_object.set_position()`
   - `velocity`: Via `control_object.set_velocity()`
   - `heading_theta`: Via `control_object.set_heading_theta()`
   - `angular_velocity`: Via `control_object.set_angular_velocity()`
4. **Physics Bypass**: Returns `None` so `BaseVehicle.before_step()` does not overwrite the replayed state with physics-based control

**Optional Static Mode** ([metadrive/policy/replay_policy.py:71-72]()):
If `set_static=True` in config, vehicles are marked as static in the physics engine, preventing them from "falling" but making motion appear chunky.

Sources: [metadrive/policy/replay_policy.py:10-75]()

### ReplayEgoCarPolicy

Specialized for replaying the ego vehicle (SDC - Self-Driving Car) in scenario-based environments ([metadrive/policy/replay_policy.py:77-89]()):

**Key Differences**:
- Retrieves trajectory directly from `engine.data_manager.current_scenario["tracks"]`
- Uses `metadata["sdc_id"]` to identify the SDC track
- Parses all timesteps upfront (no lazy parsing)

This policy is typically used with `agent_policy=ReplayEgoCarPolicy` config to ensure the ego vehicle follows its recorded trajectory exactly, useful for:
- Debugging scenario loading
- Visualizing original behavior
- Generating ground-truth comparisons

Sources: [metadrive/policy/replay_policy.py:77-89]()

---

## Policy Assignment and Management

Policies are assigned to vehicles by manager classes, which maintain the mapping between vehicle IDs and policy instances.

```mermaid
graph TB
    subgraph "PGTrafficManager<br/>(Procedural Generation)"
        CreateBasic["_create_basic_vehicles()"]
        CreateTrigger["_create_trigger_vehicles()"]
        SpawnVehicle1["spawn_object(vehicle_type)"]
        AddPolicyIDM["add_policy(v.id, IDMPolicy, v, seed)"]
    end
    
    subgraph "ScenarioTrafficManager<br/>(Real-world Replay)"
        SpawnVehicle2["spawn_vehicle(scenario_id, track)"]
        CheckMoving{"Is vehicle moving<br/>and behind ego?"}
        AddPolicyReplay["add_policy(v.name,<br/>ReplayTrafficParticipantPolicy)"]
        AddPolicyTrajIDM["add_policy(v.name,<br/>TrajectoryIDMPolicy,<br/>idm_route)"]
    end
    
    subgraph "Policy Execution"
        BeforeStep["Manager.before_step()"]
        GetPolicy["engine.get_policy(v.name)"]
        PolicyAct["policy.act()"]
        VehicleBeforeStep["vehicle.before_step(action)"]
    end
    
    CreateBasic --> SpawnVehicle1
    CreateTrigger --> SpawnVehicle1
    SpawnVehicle1 --> AddPolicyIDM
    
    SpawnVehicle2 --> CheckMoving
    CheckMoving -->|No or far| AddPolicyReplay
    CheckMoving -->|Yes and close| AddPolicyTrajIDM
    
    BeforeStep --> GetPolicy
    GetPolicy --> PolicyAct
    PolicyAct --> VehicleBeforeStep
```

**Policy Assignment in Traffic Managers**

### PGTrafficManager Assignment

For procedurally generated traffic ([metadrive/manager/traffic_manager.py:215-233]()):

1. **Vehicle Creation**: `spawn_object()` creates a traffic vehicle with random type
2. **Policy Addition**: `add_policy(vehicle.id, IDMPolicy, vehicle, seed)` assigns IDM
3. **Execution**: In `before_step()`, retrieves policy and calls `vehicle.before_step(policy.act())`

### ScenarioTrafficManager Assignment

For scenario-based traffic ([metadrive/manager/scenario_traffic_manager.py:175-263]()):

**Decision Criteria** for policy type:

| Condition | Policy Type | Reason |
|-----------|-------------|--------|
| `no_static_vehicles=True` and vehicle is static | None (skip spawn) | Filter out parked cars |
| `reactive_traffic=False` | `ReplayTrafficParticipantPolicy` | Deterministic replay |
| Vehicle moving distance < 5m | `ReplayTrafficParticipantPolicy` | Treat as static |
| Vehicle heading differs > 90° from ego | `ReplayTrafficParticipantPolicy` | Oncoming/perpendicular traffic |
| Vehicle behind ego (`heading_dist < -1m`) | `TrajectoryIDMPolicy` | Reactive following behavior |
| Otherwise | `ReplayTrafficParticipantPolicy` | Default to replay |

**Batched IDM Execution** ([metadrive/manager/scenario_traffic_manager.py:74-80]()):
To improve performance, `TrajectoryIDMPolicy` instances are assigned a `policy_index` (0 to `IDM_ACT_BATCH_SIZE-1`). Only policies with matching `(episode_step % IDM_ACT_BATCH_SIZE) == policy_index` compute new acceleration each step, while others reuse the previous value.

Sources: [metadrive/manager/traffic_manager.py:34-423](), [metadrive/manager/scenario_traffic_manager.py:26-410]()

---

## Action Flow and Integration

The complete flow from policy decision to vehicle motion:

```mermaid
sequenceDiagram
    participant Manager as TrafficManager
    participant Engine as BaseEngine
    participant Policy as Policy Instance
    participant Vehicle as BaseVehicle
    participant Physics as BulletPhysics
    
    Note over Manager,Engine: Simulation Step Begins
    
    Manager->>Manager: before_step()
    loop For each traffic vehicle
        Manager->>Engine: get_policy(vehicle.name)
        Engine-->>Manager: policy
        Manager->>Policy: act()
        Policy->>Vehicle: Read sensors/navigation
        Vehicle-->>Policy: State information
        Policy-->>Manager: [steering, acceleration]
        Manager->>Vehicle: before_step(action)
    end
    
    Note over Vehicle,Physics: Physics Simulation
    Engine->>Physics: step_simulation()
    Physics-->>Vehicle: Update positions/velocities
    
    Manager->>Manager: after_step()
    loop For each traffic vehicle
        Manager->>Vehicle: after_step()
        Vehicle->>Vehicle: Update collision detection
    end
```

**Policy Execution Sequence**

### Detailed Action Processing

1. **Policy Decision** ([metadrive/manager/traffic_manager.py:95-98]()):
   - Manager calls `engine.get_policy(vehicle.name)` to retrieve policy
   - Policy's `act()` method computes `[steering, acceleration]`
   - For IDM policies: steering from PID, acceleration from IDM formula
   - For replay policies: returns `None` and sets state directly

2. **Vehicle Pre-Step** ([metadrive/manager/traffic_manager.py:97]()):
   - `vehicle.before_step(action)` receives the action
   - Converts steering/acceleration to throttle/brake inputs
   - Updates steering angle for physics simulation
   - For replay policies: state was already set, action is ignored

3. **Physics Simulation**:
   - Bullet physics engine steps forward
   - Applies forces, resolves collisions
   - Updates positions and velocities

4. **Post-Step Updates** ([metadrive/manager/traffic_manager.py:100-126]()):
   - `vehicle.after_step()` updates collision flags
   - Vehicles off-road are removed and respawned (if `TrafficMode.Respawn`)
   - For `TrajectoryIDMPolicy`: Check `arrive_destination` and clean up

Sources: [metadrive/manager/traffic_manager.py:79-126](), [metadrive/manager/scenario_traffic_manager.py:71-149]()

---

## Common Usage Patterns

### Pattern 1: Procedural Traffic with IDM

Default configuration for `MetaDriveEnv` ([metadrive/envs/metadrive_env.py:292-300]()):

```python
env = MetaDriveEnv({"traffic_density": 0.2})
# PGTrafficManager automatically assigns IDMPolicy to all traffic vehicles
```

The `PGMapManager` generates random road networks, and `PGTrafficManager` spawns vehicles with `IDMPolicy` according to `traffic_density`.

### Pattern 2: Scenario Replay with Deterministic Traffic

Configuration for exact replay ([metadrive/tests/vis_env/vis_waymo_env.py:21-39]()):

```python
env = ScenarioEnv({
    "agent_policy": ReplayEgoCarPolicy,
    "reactive_traffic": False,
    "data_directory": "path/to/waymo"
})
```

Both ego vehicle and traffic use replay policies, reproducing the original scenario exactly.

### Pattern 3: Scenario with Reactive Traffic

Configuration for mixed replay/reactive ([metadrive/manager/scenario_traffic_manager.py:250-262]()):

```python
env = ScenarioEnv({
    "agent_policy": MyRLPolicy,  # Custom RL policy for ego
    "reactive_traffic": True,  # Enable TrajectoryIDMPolicy
    "filter_overlapping_car": True  # Don't spawn cars on top of ego
})
```

Ego vehicle uses custom policy, traffic behind ego uses `TrajectoryIDMPolicy` for reactive behavior, other traffic uses replay.

### Pattern 4: Manual Control with IDM Traffic

Configuration for human driving with autonomous traffic:

```python
env = MetaDriveEnv({
    "manual_control": True,  # Ego uses ManualControlPolicy
    "traffic_density": 0.3,  # Traffic uses IDMPolicy
    "use_render": True
})
```

Human controls ego vehicle via keyboard/steering wheel, while traffic vehicles autonomously follow IDM behavior.

### Pattern 5: Multi-Agent with Hybrid Control

Configuration using `ManualControllableIDMPolicy`:

```python
from metadrive.policy.idm_policy import ManualControllableIDMPolicy

env = MultiAgentMetaDrive({
    "agent_configs": {
        "agent0": {"policy": ManualControllableIDMPolicy},
        "agent1": {"policy": ManualControllableIDMPolicy},
    }
})
# User can switch control between agents using keys
```

All agents use IDM by default, but the currently tracked agent accepts manual input.

Sources: [metadrive/envs/metadrive_env.py:292-301](), [metadrive/tests/vis_env/vis_waymo_env.py:21-50](), [metadrive/policy/idm_policy.py:415-434]()

---

## Summary

The Policy System in MetaDrive provides three main policy families:

1. **IDM-Based Policies**: Autonomous driving with realistic behavior (lane changing, car following, routing)
2. **Replay Policies**: Deterministic reproduction of recorded trajectories from real-world data
3. **Manual Control Policies**: Human input integration for interactive driving

All policies implement the `act()` interface and are assigned to vehicles by manager classes (`PGTrafficManager`, `ScenarioTrafficManager`, `VehicleAgentManager`). The system supports seamless switching between policy types and enables hybrid scenarios mixing procedural generation with real-world data replay.

---

