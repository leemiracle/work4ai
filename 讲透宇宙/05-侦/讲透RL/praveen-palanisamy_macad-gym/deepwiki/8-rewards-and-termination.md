<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 8 Rewards and Termination · fetched 2026-12-07 -->

# Rewards and Termination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macad_gym/carla/config.json](src/macad_gym/carla/config.json)
- [src/macad_gym/carla/multi_env.py](src/macad_gym/carla/multi_env.py)
- [src/macad_gym/carla/scenarios.py](src/macad_gym/carla/scenarios.py)
- [src/macad_gym/carla/spawn_control.py](src/macad_gym/carla/spawn_control.py)
- [src/macad_gym/core/controllers/traffic.py](src/macad_gym/core/controllers/traffic.py)
- [src/macad_gym/core/maps/nodeid_coord_map.py](src/macad_gym/core/maps/nodeid_coord_map.py)
- [src/macad_gym/core/sensors/hud.py](src/macad_gym/core/sensors/hud.py)

</details>



This page documents the reward computation and episode termination mechanisms in MACAD-Gym. It covers the three built-in reward functions (`corl2017`, `lane_keep`, `custom`), the termination conditions that end episodes, and the navigation system that provides distance and command information used in reward calculations.

For information about the sensor data that feeds into reward computation, see [Observation Processing Pipeline](#6.4). For details about how actions are applied before reward computation, see [Action Processing and Application](#7.3).

## Overview of Reward and Termination Flow

The reward computation and termination checking occur during each `step()` call in the environment lifecycle. After actions are applied and the world ticks, the environment reads observations, computes rewards based on the change in state, and checks whether the episode should terminate.

```mermaid
graph TB
    subgraph "Step Execution Flow"
        ActionApply["apply_control()<br/>Actions Applied"]
        WorldTick["world.tick()<br/>Simulation Step"]
        ReadObs["_read_observation()<br/>Collect Measurements"]
        ComputeReward["Reward.compute_reward()<br/>prev vs curr"]
        CheckDone["Check Done Conditions<br/>collision/goal/max_steps"]
    end
    
    subgraph "Reward Policy"
        RewardFunc{reward_function config}
        Corl2017["corl2017<br/>Distance + Speed - Collisions - Lane"]
        LaneKeep["lane_keep<br/>Speed - Collisions - Lane"]
        Custom["custom<br/>Distance + Speed - Collisions"]
    end
    
    subgraph "Termination Conditions"
        CollisionDone["early_terminate_on_collision:<br/>collision detected"]
        GoalDone["distance_to_goal <<br/>DISTANCE_TO_GOAL_THRESHOLD"]
        MaxSteps["num_steps >><br/>max_steps"]
        AllDone["__all__ flag:<br/>all actors done"]
    end
    
    subgraph "Navigation Data"
        PathTracker["PathTracker.get_distance_to_goal()"]
        NextCommand["GlobalRoutePlanner.next_command"]
        DistToGoal["distance_to_goal measurement"]
        CommandEnum["next_command:<br/>REACH_GOAL/GO_STRAIGHT/etc"]
    end
    
    ActionApply --> WorldTick
    WorldTick --> ReadObs
    ReadObs --> PathTracker
    ReadObs --> NextCommand
    PathTracker --> DistToGoal
    NextCommand --> CommandEnum
    
    DistToGoal --> ComputeReward
    CommandEnum --> ComputeReward
    ReadObs --> ComputeReward
    
    ComputeReward --> RewardFunc
    RewardFunc --> Corl2017
    RewardFunc --> LaneKeep
    RewardFunc --> Custom
    
    ReadObs --> CheckDone
    CheckDone --> CollisionDone
    CheckDone --> GoalDone
    CheckDone --> MaxSteps
    CollisionDone --> AllDone
    GoalDone --> AllDone
    MaxSteps --> AllDone
```

**Sources:** [src/macad_gym/carla/multi_env.py:273-273](), [src/macad_gym/carla/multi_env.py:115-117](), [src/macad_gym/carla/multi_env.py:879-879](), [src/macad_gym/carla/multi_env.py:918-932]()

## Reward Functions

MACAD-Gym provides three built-in reward functions that can be configured per-actor via the `reward_function` parameter in the actor configuration. Each function computes rewards based on comparing the previous measurement state (`prev_measurement`) with the current measurement state (`curr_measurement`).

### Configuration

The reward function is specified in the actor configuration:

```json
"actors": {
    "vehicle1": {
        "reward_function": "corl2017"
    }
}
```

Valid values are: `"corl2017"`, `"lane_keep"`, or `"custom"`.

**Sources:** [src/macad_gym/carla/multi_env.py:117-117](), [src/macad_gym/carla/config.json:25-25]()

### Reward Function Implementations

The `Reward` class instantiated at environment initialization provides the `compute_reward()` method that dispatches to the appropriate reward function based on configuration.

```mermaid
classDiagram
    class Reward {
        +compute_reward(prev_measurement, curr_measurement, flag)
        -compute_reward_corl2017() float
        -compute_reward_lane_keep() float
        -compute_reward_custom() float
    }
    
    class MultiCarlaEnv {
        -_reward_policy: Reward
        -_prev_measurement: dict
        +_read_observation(actor_id) dict
    }
    
    MultiCarlaEnv --> Reward : uses
    
    note for Reward "Dispatches to specific<br/>reward function based<br/>on actor config"
```

**Sources:** [src/macad_gym/carla/multi_env.py:273-273](), [src/macad_gym/carla/spawn_control.py:187-278]()

### CoRL 2017 Reward Function

The `corl2017` reward function implements the reward scheme from the CARLA CoRL 2017 paper. It balances progress toward the goal, speed changes, collision penalties, and lane discipline.

**Formula Components:**

| Component | Formula | Weight | Description |
|-----------|---------|--------|-------------|
| Distance Progress | `clip(prev_dist - cur_dist, -10.0, 10.0)` | 1.0 | Meters moved toward goal |
| Speed Change | `0.05 * (curr_speed - prev_speed)` | 0.05 | Change in forward speed (km/h) |
| Collision Damage | `-0.00002 * new_collision_count` | -0.00002 | Sum of collisions with vehicles, pedestrians, other |
| Sidewalk Invasion | `-2.0 * new_offroad` | -2.0 | New offroad percentage |
| Wrong Lane | `-2.0 * new_otherlane` | -2.0 | New opposite lane percentage |

Where:
- `new_collision_count = (curr_collision_vehicles + curr_collision_pedestrians + curr_collision_other) - (prev_collision_vehicles + prev_collision_pedestrians + prev_collision_other)`
- `new_offroad = curr_intersection_offroad - prev_intersection_offroad`
- `new_otherlane = curr_intersection_otherlane - prev_intersection_otherlane`

**Sources:** [src/macad_gym/carla/spawn_control.py:230-254]()

### Lane Keep Reward Function

The `lane_keep` reward function focuses on maintaining speed while staying in lane, with heavy collision penalties.

**Formula Components:**

| Component | Formula | Weight | Description |
|-----------|---------|--------|-------------|
| Speed Reward | `clip(curr_speed, 0.0, 30.0) / 10` | 1.0 | Encourages speeds up to 30 km/h |
| Collision Penalty | `-100.0` if new damage | -100.0 | Large penalty for any collision |
| Sidewalk Penalty | `-curr_intersection_offroad` | -1.0 | Current offroad percentage |
| Wrong Lane Penalty | `-curr_intersection_otherlane` | -1.0 | Current opposite lane percentage |

**Sources:** [src/macad_gym/carla/spawn_control.py:256-274]()

### Custom Reward Function

The `custom` reward function prioritizes goal progress and speed, with collision penalties and goal bonus.

**Formula Components:**

| Component | Formula | Weight | Description |
|-----------|---------|--------|-------------|
| Distance Progress | `clip(prev_dist - cur_dist, -10.0, 10.0)` | 1.0 | Meters moved toward goal |
| Speed Reward | `clip(curr_speed, 0.0, 30.0) / 10` | 1.0 | Normalized speed reward |
| Collision Penalty | `-100.0` if new damage | -100.0 | Large penalty for any collision |
| Sidewalk Penalty | `-0.05 * curr_intersection_offroad` | -0.05 | Current offroad percentage |
| Wrong Lane Penalty | `-0.05 * curr_intersection_otherlane` | -0.05 | Current opposite lane percentage |
| Goal Bonus | `+100.0` if `next_command == "REACH_GOAL"` | +100.0 | Large bonus for reaching goal |

**Sources:** [src/macad_gym/carla/spawn_control.py:207-228]()

## Measurement Dictionary Structure

All reward functions operate on a measurement dictionary (`py_measurements`) that contains 23+ fields describing the actor's state. This dictionary is populated by `_read_observation()`.

### Core Measurement Fields

```mermaid
graph LR
    subgraph "py_measurements Dict"
        Spatial["Spatial:<br/>x, y, x_orient, y_orient"]
        Motion["Motion:<br/>forward_speed"]
        Navigation["Navigation:<br/>distance_to_goal<br/>distance_to_goal_euclidean<br/>next_command"]
        Collisions["Collisions:<br/>collision_vehicles<br/>collision_pedestrians<br/>collision_other"]
        Lane["Lane:<br/>intersection_offroad<br/>intersection_otherlane"]
        Meta["Meta:<br/>episode_id, step<br/>weather, map"]
    end
    
    Spatial --> RewardCalc["Reward Calculation"]
    Motion --> RewardCalc
    Navigation --> RewardCalc
    Collisions --> RewardCalc
    Lane --> RewardCalc
```

**Key Fields Used in Rewards:**

| Field | Type | Source | Usage |
|-------|------|--------|-------|
| `distance_to_goal` | float | `PathTracker.get_distance_to_goal()` | Progress tracking |
| `distance_to_goal_euclidean` | float | Euclidean distance calculation | Alternative distance metric |
| `forward_speed` | float | `vehicle.get_velocity()` | Speed rewards |
| `collision_vehicles` | int | `CollisionSensor` accumulator | Collision penalties |
| `collision_pedestrians` | int | `CollisionSensor` accumulator | Collision penalties |
| `collision_other` | int | `CollisionSensor` accumulator | Collision penalties |
| `intersection_offroad` | float | `LaneInvasionSensor` | Lane discipline penalties |
| `intersection_otherlane` | float | `LaneInvasionSensor` | Lane discipline penalties |
| `next_command` | str | `GlobalRoutePlanner` via ROAD_OPTION_TO_COMMANDS_MAPPING | Goal detection, navigation |

**Sources:** [src/macad_gym/carla/spawn_control.py:390-418](), [src/macad_gym/carla/multi_env.py:154-160]()

## Termination Conditions

Episode termination is managed through the `_done_dict` dictionary, which contains a boolean flag for each actor plus a special `"__all__"` key that signals when all actors are done.

### Done Dictionary Structure

```python
# Example _done_dict structure
{
    "car1": False,
    "car2": True,
    "car3": False,
    "__all__": False  # True when all actors are done
}
```

The `__all__` flag follows multi-agent environment conventions (compatible with RLlib) and is set to `True` when all individual actor done flags are `True`.

**Sources:** [src/macad_gym/carla/multi_env.py:879-879]()

### Termination Condition Evaluation

```mermaid
graph TB
    Start["Episode Step Completed"]
    
    CheckCollision{"early_terminate_on_collision<br/>AND collision detected?"}
    CheckGoal{"distance_to_goal <<br/>DISTANCE_TO_GOAL_THRESHOLD<br/>OR next_command ==<br/>'REACH_GOAL'?"}
    CheckMaxSteps{"num_steps >><br/>max_steps?"}
    
    SetDoneTrue["done_dict[actor_id] = True"]
    SetDoneFalse["done_dict[actor_id] = False"]
    
    CheckAllDone{"All actors done?"}
    SetAllDone["done_dict['__all__'] = True"]
    ContinueEpisode["done_dict['__all__'] = False"]
    
    Start --> CheckCollision
    CheckCollision -->|Yes| SetDoneTrue
    CheckCollision -->|No| CheckGoal
    CheckGoal -->|Yes| SetDoneTrue
    CheckGoal -->|No| CheckMaxSteps
    CheckMaxSteps -->|Yes| SetDoneTrue
    CheckMaxSteps -->|No| SetDoneFalse
    
    SetDoneTrue --> CheckAllDone
    SetDoneFalse --> CheckAllDone
    CheckAllDone -->|Yes| SetAllDone
    CheckAllDone -->|No| ContinueEpisode
```

**Sources:** [src/macad_gym/carla/multi_env.py:115-115](), [src/macad_gym/carla/multi_env.py:163-166](), [src/macad_gym/carla/scenarios.py:20-26]()

### Collision-Based Termination

The `early_terminate_on_collision` configuration parameter controls whether an actor's episode ends immediately upon collision.

**Configuration:**
```json
"actors": {
    "vehicle1": {
        "early_terminate_on_collision": true
    }
}
```

**Collision Detection:**
Collisions are tracked by the `CollisionSensor` attached to each actor. The sensor maintains cumulative counters for three collision categories:
- `collision_vehicles`: Collisions with other vehicles
- `collision_pedestrians`: Collisions with pedestrians  
- `collision_other`: Collisions with static objects

When `early_terminate_on_collision` is `True`, any increase in collision counts between steps sets the actor's done flag to `True`.

**Sources:** [src/macad_gym/carla/multi_env.py:115-115](), [src/macad_gym/carla/multi_env.py:935-937]()

### Goal-Based Termination

An actor reaches its goal when it arrives at the designated end position specified in the scenario configuration. Two criteria determine goal achievement:

**1. Distance Threshold:**
```python
DISTANCE_TO_GOAL_THRESHOLD = 0.5  # meters
```

When `distance_to_goal < DISTANCE_TO_GOAL_THRESHOLD`, the actor is considered to have reached the goal.

**2. Command-Based Detection:**
The `next_command` field computed by the `GlobalRoutePlanner` changes to `"REACH_GOAL"` when the planner determines the actor has reached its destination.

**Sources:** [src/macad_gym/carla/multi_env.py:163-163](), [src/macad_gym/carla/multi_env.py:137-143]()

### Max Steps Termination

Each scenario specifies a `max_steps` parameter that limits episode length. The environment tracks steps per actor in `_num_steps` and terminates when the limit is exceeded.

**Scenario Configuration:**
```python
# Example from scenarios.py
SSUI3C_TOWN3 = {
    "map": "Town03",
    "actors": {...},
    "weather_distribution": [0],
    "max_steps": 500
}
```

**Sources:** [src/macad_gym/carla/scenarios.py:60-60](), [src/macad_gym/carla/multi_env.py:711-711]()

## Path Planning and Navigation

The reward computation and goal detection rely on path planning components that compute distances and navigation commands.

### PathTracker Integration

The `PathTracker` is initialized during actor reset with start and end positions from the scenario configuration. It uses CARLA's `GlobalRoutePlanner` to compute routes.

```mermaid
graph TB
    subgraph "Initialization"
        ScenarioConfig["Scenario Config:<br/>start/end positions"]
        PathTrackerInit["PathTracker.__init__()"]
        GlobalPlanner["GlobalRoutePlanner:<br/>planner.setup()"]
    end
    
    subgraph "Runtime Navigation"
        ActorLocation["actor.get_transform().location"]
        GetDistance["PathTracker.get_distance_to_goal()"]
        GetCommand["GlobalRoutePlanner<br/>trace_route()"]
        NextCommand["RoadOption -> COMMANDS_ENUM<br/>via ROAD_OPTION_TO_COMMANDS_MAPPING"]
    end
    
    subgraph "Measurements Output"
        DistMeasure["distance_to_goal"]
        CmdMeasure["next_command:<br/>REACH_GOAL, GO_STRAIGHT,<br/>TURN_LEFT, TURN_RIGHT,<br/>LANE_FOLLOW"]
    end
    
    ScenarioConfig --> PathTrackerInit
    PathTrackerInit --> GlobalPlanner
    
    ActorLocation --> GetDistance
    ActorLocation --> GetCommand
    GlobalPlanner --> GetDistance
    GlobalPlanner --> GetCommand
    
    GetDistance --> DistMeasure
    GetCommand --> NextCommand
    NextCommand --> CmdMeasure
    
    DistMeasure --> RewardCalc["Reward Computation"]
    CmdMeasure --> RewardCalc
    CmdMeasure --> TermCheck["Termination Check"]
```

**Sources:** [src/macad_gym/carla/multi_env.py:918-932](), [src/macad_gym/carla/multi_env.py:624-627](), [src/macad_gym/carla/multi_env.py:50-59]()

### Distance Computation

The `PathTracker.get_distance_to_goal()` method computes the distance along the planned route from the actor's current position to the goal. This differs from Euclidean distance as it follows the road network.

**Distance Types:**

| Type | Computation | Usage |
|------|-------------|-------|
| `distance_to_goal` | Route-based via `PathTracker` | Primary metric for rewards |
| `distance_to_goal_euclidean` | Straight-line distance | Alternative metric, diagnostic |

**Sources:** [src/macad_gym/carla/multi_env.py:918-932]()

### Command Enumeration

Navigation commands guide the actor toward its goal and are used in both reward computation and termination detection.

**Command Mapping:**

```python
COMMANDS_ENUM = {
    0.0: "REACH_GOAL",
    5.0: "GO_STRAIGHT", 
    4.0: "TURN_RIGHT",
    3.0: "TURN_LEFT",
    2.0: "LANE_FOLLOW"
}

ROAD_OPTION_TO_COMMANDS_MAPPING = {
    RoadOption.VOID: "REACH_GOAL",
    RoadOption.STRAIGHT: "GO_STRAIGHT",
    RoadOption.RIGHT: "TURN_RIGHT",
    RoadOption.LEFT: "TURN_LEFT",
    RoadOption.LANEFOLLOW: "LANE_FOLLOW"
}
```

The `GlobalRoutePlanner.trace_route()` method returns a list of `(waypoint, RoadOption)` tuples. The first `RoadOption` in this list is mapped to a command string via `ROAD_OPTION_TO_COMMANDS_MAPPING`.

**Command Ordinal Encoding:**

For neural network inputs, commands are encoded as ordinals:

```python
COMMAND_ORDINAL = {
    "REACH_GOAL": 0,
    "GO_STRAIGHT": 1,
    "TURN_RIGHT": 2,
    "TURN_LEFT": 3,
    "LANE_FOLLOW": 4
}
```

**Sources:** [src/macad_gym/carla/multi_env.py:137-160]()

## Reward and Done Return Values

The `step()` method returns four values: `obs_dict`, `reward_dict`, `done_dict`, and `info_dict`. The reward and done dictionaries follow the multi-agent convention of using actor IDs as keys.

### Return Value Structure

```python
# Example return from step()
obs_dict = {
    "car1": <observation>,
    "car2": <observation>
}

reward_dict = {
    "car1": 1.5,
    "car2": -100.0
}

done_dict = {
    "car1": False,
    "car2": True,  # Collision termination
    "__all__": False
}

info_dict = {
    "car1": {"distance_to_goal": 50.2, ...},
    "car2": {"distance_to_goal": 0.3, ...}
}
```

### Info Dictionary Contents

The `info_dict` contains the full `py_measurements` dictionary for each actor, providing diagnostic information beyond what's included in observations:

```mermaid
graph LR
    subgraph "info_dict[actor_id]"
        EpisodeMeta["episode_id, step"]
        Spatial["x, y, x_orient, y_orient"]
        Speed["forward_speed"]
        NavData["distance_to_goal<br/>distance_to_goal_euclidean<br/>next_command"]
        Collisions["collision_vehicles<br/>collision_pedestrians<br/>collision_other"]
        LaneData["intersection_offroad<br/>intersection_otherlane"]
        Environment["weather, map"]
        ScenarioInfo["start_coord, end_coord<br/>current_scenario"]
        Config["x_res, y_res<br/>num_vehicles, num_pedestrians<br/>max_steps"]
        History["previous_action<br/>previous_reward"]
    end
```

This comprehensive diagnostic data is useful for debugging, analysis, and custom reward function development.

**Sources:** [src/macad_gym/carla/spawn_control.py:390-418]()

## Integration with Environment Lifecycle

The reward and termination system integrates tightly with the environment's step-by-step execution flow.

### Step Method Flow

```mermaid
sequenceDiagram
    participant User
    participant MultiCarlaEnv
    participant Reward
    participant PathTracker
    participant Sensors
    
    User->>MultiCarlaEnv: step(action_dict)
    
    MultiCarlaEnv->>MultiCarlaEnv: Apply actions to actors
    MultiCarlaEnv->>MultiCarlaEnv: world.tick()
    
    loop For each actor
        Sensors->>MultiCarlaEnv: Collision events
        Sensors->>MultiCarlaEnv: Lane invasion events
        MultiCarlaEnv->>PathTracker: get_distance_to_goal()
        PathTracker-->>MultiCarlaEnv: distance
        MultiCarlaEnv->>MultiCarlaEnv: _read_observation(actor_id)
        Note over MultiCarlaEnv: Builds curr_measurement
        
        MultiCarlaEnv->>Reward: compute_reward(prev, curr, flag)
        Reward-->>MultiCarlaEnv: reward value
        
        MultiCarlaEnv->>MultiCarlaEnv: Check done conditions
        Note over MultiCarlaEnv: collision/goal/max_steps
        
        MultiCarlaEnv->>MultiCarlaEnv: Update prev_measurement
    end
    
    MultiCarlaEnv->>MultiCarlaEnv: Set __all__ flag
    MultiCarlaEnv-->>User: obs_dict, reward_dict, done_dict, info_dict
```

**Sources:** [src/macad_gym/carla/multi_env.py:273-273](), [src/macad_gym/carla/multi_env.py:713-728](), [src/macad_gym/carla/multi_env.py:918-932]()

### Reset Behavior

When an episode ends (either for individual actors or globally via `__all__`), the environment can be reset. During reset:

1. Previous measurements are cleared
2. Done flags are reset to `False`
3. Step counters are reset to 0
4. Total rewards are reset to `None`
5. Actors are respawned if their done flag was `True`

Individual actors can have different done states in multi-agent scenarios, allowing for asynchronous episode lengths.

**Sources:** [src/macad_gym/carla/multi_env.py:683-730](), [src/macad_gym/carla/multi_env.py:706-728]()

## Customizing Rewards and Termination

Users can customize both reward functions and termination conditions by extending the system.

### Creating Custom Reward Functions

To add a custom reward function:

1. Create a new reward computation method in the `Reward` class (or subclass it)
2. Modify `compute_reward()` to dispatch to your function based on a new flag value
3. Set the `reward_function` config parameter to your new flag value

Example structure:
```python
class CustomReward(Reward):
    def compute_reward_my_custom(self):
        reward = 0.0
        # Access prev and curr measurements
        # self.prev["distance_to_goal"]
        # self.curr["forward_speed"]
        # ...compute your reward
        return reward
    
    def compute_reward(self, prev, curr, flag=None):
        self.prev = prev
        self.curr = curr
        if flag == "my_custom":
            return self.compute_reward_my_custom()
        return super().compute_reward(prev, curr, flag)
```

**Sources:** [src/macad_gym/carla/spawn_control.py:187-278]()

### Custom Termination Conditions

Termination logic can be customized by subclassing `MultiCarlaEnv` and overriding the step method to add custom done condition checks:

```python
class CustomEnv(MultiCarlaEnv):
    def step(self, action_dict):
        obs, rewards, dones, info = super().step(action_dict)
        
        # Add custom termination logic
        for actor_id in self._actor_configs:
            if self._custom_done_condition(actor_id):
                dones[actor_id] = True
        
        # Update __all__ flag
        dones["__all__"] = all([dones[aid] for aid in self._actor_configs])
        
        return obs, rewards, dones, info
```

**Sources:** [src/macad_gym/carla/multi_env.py:879-879]()

---

