<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 4 Environment Types · fetched 2026-11-13 -->

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/map/base_map.py](metadrive/component/map/base_map.py)
- [metadrive/engine/core/terrain.py](metadrive/engine/core/terrain.py)
- [metadrive/envs/marl_envs/marl_bottleneck.py](metadrive/envs/marl_envs/marl_bottleneck.py)
- [metadrive/envs/marl_envs/marl_inout_roundabout.py](metadrive/envs/marl_envs/marl_inout_roundabout.py)
- [metadrive/envs/marl_envs/marl_intersection.py](metadrive/envs/marl_envs/marl_intersection.py)
- [metadrive/envs/marl_envs/marl_tollgate.py](metadrive/envs/marl_envs/marl_tollgate.py)
- [metadrive/envs/marl_envs/multi_agent_metadrive.py](metadrive/envs/marl_envs/multi_agent_metadrive.py)
- [metadrive/envs/metadrive_env.py](metadrive/envs/metadrive_env.py)
- [metadrive/envs/scenario_env.py](metadrive/envs/scenario_env.py)
- [metadrive/examples/drive_in_real_env.py](metadrive/examples/drive_in_real_env.py)
- [metadrive/manager/traffic_manager.py](metadrive/manager/traffic_manager.py)
- [metadrive/policy/idm_policy.py](metadrive/policy/idm_policy.py)
- [metadrive/shaders/terrain.frag.glsl](metadrive/shaders/terrain.frag.glsl)
- [metadrive/shaders/terrain_effect.yaml](metadrive/shaders/terrain_effect.yaml)
- [metadrive/shaders/terrain_semantics.frag.glsl](metadrive/shaders/terrain_semantics.frag.glsl)
- [metadrive/tests/vis_env/vis_waymo_env.py](metadrive/tests/vis_env/vis_waymo_env.py)
- [metadrive/tests/vis_functionality/vis_point_cloud.py](metadrive/tests/vis_functionality/vis_point_cloud.py)
- [metadrive/tests/vis_functionality/vis_semantic_cam.py](metadrive/tests/vis_functionality/vis_semantic_cam.py)
- [metadrive/utils/interpolating_line.py](metadrive/utils/interpolating_line.py)

</details>



This page provides an overview of the three main environment families in MetaDrive, explaining their purposes, architectural differences, and when to use each type. Each environment family serves different research needs:
- **Procedural environments** for generalization and curriculum learning research
- **Scenario-based environments** for sim-to-real transfer and validation on real-world data
- **Multi-agent environments** for MARL and coordination research

For detailed information about specific environment implementations, see [MetaDriveEnv](#4.1), [ScenarioEnv](#4.2), and [Multi-Agent Environments](#4.3). For the base environment interface and simulation loop, see [BaseEnv and BaseEngine](#3.1).

## Environment Class Hierarchy

The environment type system follows a clear inheritance structure where all environments extend `BaseEnv` and specialize by using different manager implementations.

```mermaid
graph TB
    BaseEnv["BaseEnv<br/>(base_env.py)"]
    
    MetaDriveEnv["MetaDriveEnv<br/>(metadrive_env.py)"]
    ScenarioEnv["ScenarioEnv<br/>(scenario_env.py)"]
    MultiAgentMetaDrive["MultiAgentMetaDrive<br/>(multi_agent_metadrive.py)"]
    
    SafeMetaDrive["SafeMetaDriveEnv"]
    TopDownMetaDrive["TopDownMetaDrive"]
    
    ScenarioOnline["ScenarioOnlineEnv"]
    ScenarioWaypoint["ScenarioWaypointEnv"]
    
    MAIntersection["MultiAgentIntersectionEnv<br/>(marl_intersection.py)"]
    MARoundabout["MultiAgentRoundaboutEnv<br/>(marl_inout_roundabout.py)"]
    MATollgate["MultiAgentTollgateEnv<br/>(marl_tollgate.py)"]
    MABottleneck["MultiAgentBottleneckEnv<br/>(marl_bottleneck.py)"]
    
    BaseEnv --> MetaDriveEnv
    BaseEnv --> ScenarioEnv
    BaseEnv --> MultiAgentMetaDrive
    
    MetaDriveEnv --> SafeMetaDrive
    MetaDriveEnv --> TopDownMetaDrive
    MetaDriveEnv --> MultiAgentMetaDrive
    
    ScenarioEnv --> ScenarioOnline
    ScenarioEnv --> ScenarioWaypoint
    
    MultiAgentMetaDrive --> MAIntersection
    MultiAgentMetaDrive --> MARoundabout
    MultiAgentMetaDrive --> MATollgate
    MultiAgentMetaDrive --> MABottleneck
```

**Sources:** [metadrive/envs/metadrive_env.py:97-105](), [metadrive/envs/scenario_env.py:117-122](), [metadrive/envs/marl_envs/multi_agent_metadrive.py:65-77](), [metadrive/envs/marl_envs/marl_intersection.py:97-107](), [metadrive/envs/marl_envs/marl_inout_roundabout.py:146-154](), [metadrive/envs/marl_envs/marl_tollgate.py:177-190](), [metadrive/envs/marl_envs/marl_bottleneck.py:81-139]()

## Comparison of Environment Types

The three main environment families differ in their data sources, manager implementations, and research applications:

| Aspect | MetaDriveEnv | ScenarioEnv | MultiAgentMetaDrive |
|--------|--------------|-------------|---------------------|
| **Base Class** | `BaseEnv` | `BaseEnv` | `MetaDriveEnv` |
| **Data Source** | Procedurally generated | Real-world datasets (Waymo, nuScenes) | Procedurally generated or fixed topology |
| **Map Manager** | `PGMapManager` | `ScenarioMapManager` | `PGMapManager` or custom (e.g., `MAIntersectionPGMapManager`) |
| **Traffic Manager** | `PGTrafficManager` | `ScenarioTrafficManager` | `PGTrafficManager` |
| **Additional Managers** | `TrafficObjectManager` (optional) | `ScenarioDataManager`, `ScenarioLightManager`, `ScenarioCurriculumManager` | `SpawnManager` |
| **Road Network Type** | `NodeRoadNetwork` | `EdgeRoadNetwork` | `NodeRoadNetwork` |
| **Navigation** | `NodeNetworkNavigation` | `TrajectoryNavigation` | `NodeNetworkNavigation` |
| **Traffic Policy** | `IDMPolicy` | `ReplayTrafficParticipantPolicy`, `ReplayEgoCarPolicy` | `IDMPolicy` or `ManualControllableIDMPolicy` |
| **Agent Policy** | User-defined (RL/manual) | `ReplayEgoCarPolicy` or user-defined | User-defined (RL/manual) |
| **Num Agents** | Single agent (default) | Single agent (default) | Multi-agent (configurable) |
| **Research Focus** | Generalization, curriculum learning | Sim-to-real transfer, validation | Multi-agent coordination, competition |
| **Config Key** | `METADRIVE_DEFAULT_CONFIG` | `SCENARIO_ENV_CONFIG` | `MULTI_AGENT_METADRIVE_DEFAULT_CONFIG` |

**Sources:** [metadrive/envs/metadrive_env.py:16-94](), [metadrive/envs/scenario_env.py:22-104](), [metadrive/envs/marl_envs/multi_agent_metadrive.py:12-62]()

## Manager System by Environment Type

Each environment type uses a different set of managers to handle map generation, traffic control, and data management. The manager architecture determines the fundamental behavior of each environment family.

### MetaDriveEnv Manager Configuration

```mermaid
graph LR
    MetaDriveEnv["MetaDriveEnv"]
    
    PGMapManager["PGMapManager<br/>Procedural map generation"]
    PGTrafficManager["PGTrafficManager<br/>IDM-based traffic"]
    TrafficObjectManager["TrafficObjectManager<br/>Accidents (optional)"]
    
    PGMap["PGMap<br/>Block-based maps"]
    PGBlock["PGBlock<br/>Road segments"]
    NodeRoadNetwork["NodeRoadNetwork"]
    
    IDMPolicy["IDMPolicy<br/>Traffic vehicles"]
    
    MetaDriveEnv --> PGMapManager
    MetaDriveEnv --> PGTrafficManager
    MetaDriveEnv --> TrafficObjectManager
    
    PGMapManager --> PGMap
    PGMap --> PGBlock
    PGMap --> NodeRoadNetwork
    
    PGTrafficManager --> IDMPolicy
```

The `setup_engine` method in `MetaDriveEnv` registers the procedural generation managers:

**Sources:** [metadrive/envs/metadrive_env.py:292-301](), [metadrive/manager/pg_map_manager.py](), [metadrive/manager/traffic_manager.py:34-327]()

### ScenarioEnv Manager Configuration

```mermaid
graph LR
    ScenarioEnv["ScenarioEnv"]
    
    ScenarioDataManager["ScenarioDataManager<br/>Dataset loading"]
    ScenarioMapManager["ScenarioMapManager<br/>Real-world maps"]
    ScenarioTrafficManager["ScenarioTrafficManager<br/>Replay traffic"]
    ScenarioLightManager["ScenarioLightManager<br/>Traffic lights"]
    ScenarioCurriculumManager["ScenarioCurriculumManager<br/>Difficulty progression"]
    
    ScenarioMap["ScenarioMap<br/>From dataset"]
    EdgeRoadNetwork["EdgeRoadNetwork"]
    
    ReplayPolicy["ReplayEgoCarPolicy<br/>Ego vehicle"]
    ReplayTrafficPolicy["ReplayTrafficParticipantPolicy<br/>Traffic vehicles"]
    
    ScenarioEnv --> ScenarioDataManager
    ScenarioEnv --> ScenarioMapManager
    ScenarioEnv --> ScenarioTrafficManager
    ScenarioEnv --> ScenarioLightManager
    ScenarioEnv --> ScenarioCurriculumManager
    
    ScenarioDataManager --> ScenarioMap
    ScenarioMap --> EdgeRoadNetwork
    
    ScenarioTrafficManager --> ReplayTrafficPolicy
    ScenarioDataManager --> ReplayPolicy
```

The `setup_engine` method in `ScenarioEnv` registers the scenario-based managers:

**Sources:** [metadrive/envs/scenario_env.py:149-158](), [metadrive/manager/scenario_data_manager.py](), [metadrive/manager/scenario_map_manager.py](), [metadrive/manager/scenario_traffic_manager.py]()

### MultiAgentMetaDrive Manager Configuration

```mermaid
graph LR
    MultiAgentMetaDrive["MultiAgentMetaDrive"]
    
    PGMapManager["PGMapManager<br/>or custom"]
    PGTrafficManager["PGTrafficManager"]
    SpawnManager["SpawnManager<br/>Agent respawning"]
    
    SpawnRoads["spawn_roads<br/>config"]
    RespawnLogic["get_available_respawn_places"]
    
    MultiAgentMetaDrive --> PGMapManager
    MultiAgentMetaDrive --> PGTrafficManager
    MultiAgentMetaDrive --> SpawnManager
    
    SpawnManager --> SpawnRoads
    SpawnManager --> RespawnLogic
```

The `setup_engine` method in `MultiAgentMetaDrive` adds the `SpawnManager` on top of the base `MetaDriveEnv` managers:

**Sources:** [metadrive/envs/marl_envs/multi_agent_metadrive.py:214-217](), [metadrive/manager/spawn_manager.py]()

## Key Configuration Differences

Each environment type has distinct configuration requirements that reflect their different purposes.

### MetaDriveEnv Configuration

The procedural environment focuses on map variety and traffic density:

```python
METADRIVE_DEFAULT_CONFIG = dict(
    # Generalization
    start_seed=0,
    num_scenarios=1,
    
    # Map generation
    map=3,  # Easy config shorthand
    block_dist_config=PGBlockDistConfig,
    random_lane_width=False,
    random_lane_num=False,
    map_config={
        BaseMap.GENERATE_TYPE: MapGenerateMethod.BIG_BLOCK_NUM,
        BaseMap.GENERATE_CONFIG: None,
        BaseMap.LANE_WIDTH: 3.5,
        BaseMap.LANE_NUM: 3,
    },
    
    # Traffic
    traffic_density=0.1,
    traffic_mode=TrafficMode.Trigger,
    random_traffic=False,
    
    # Agent spawning
    random_spawn_lane_index=True,
    vehicle_config=dict(navigation_module=NodeNetworkNavigation),
)
```

**Sources:** [metadrive/envs/metadrive_env.py:16-94]()

### ScenarioEnv Configuration

The scenario environment focuses on dataset loading and replay fidelity:

```python
SCENARIO_ENV_CONFIG = dict(
    # Dataset configuration
    data_directory=AssetLoader.file_path("nuscenes", unix_style=False),
    start_scenario_index=0,
    num_scenarios=3,
    sequential_seed=False,
    
    # Multi-worker support
    worker_index=0,
    num_workers=1,
    
    # Curriculum learning
    curriculum_level=1,
    episodes_to_evaluate_curriculum=None,
    target_success_rate=0.8,
    
    # Scenario control
    no_traffic=False,
    no_static_vehicles=False,
    no_light=False,
    reactive_traffic=False,  # IDM instead of replay
    
    # Agent configuration
    vehicle_config=dict(
        navigation_module=TrajectoryNavigation,
        lidar=dict(num_lasers=120, distance=50),
    ),
    set_static=False,  # Physics on/off
)
```

**Sources:** [metadrive/envs/scenario_env.py:22-104]()

### MultiAgentMetaDrive Configuration

The multi-agent environment focuses on agent coordination and respawning:

```python
MULTI_AGENT_METADRIVE_DEFAULT_CONFIG = dict(
    # Multi-agent specific
    is_multi_agent=True,
    num_agents=15,
    random_agent_model=False,
    force_seed_spawn_manager=False,
    
    # Termination control
    crash_done=True,
    out_of_road_done=True,
    delay_done=25,  # Keep dead vehicles for 5 seconds
    
    # Respawning
    allow_respawn=True,
    spawn_roads=[Road(FirstPGBlock.NODE_2, FirstPGBlock.NODE_3)],
    
    # Episode length
    horizon=1000,
    
    # Vehicle config
    vehicle_config=dict(
        lidar=dict(num_lasers=72, distance=40, num_others=0),
        random_color=True,
        vehicle_model="static_default",
    ),
    
    # Reward/cost
    crash_vehicle_penalty=10,
    crash_vehicle_cost=1,
    out_of_road_cost=0,  # Not counted as cost in MARL
)
```

**Sources:** [metadrive/envs/marl_envs/multi_agent_metadrive.py:12-62]()

## Termination and Reward Schemes

Each environment type implements different termination criteria and reward functions to suit their research objectives.

### MetaDriveEnv Termination Logic

```mermaid
graph TD
    CheckDone["done_function(vehicle_id)"]
    
    Success["SUCCESS<br/>Reached destination"]
    OutOfRoad["OUT_OF_ROAD<br/>Off lane or on continuous line"]
    CrashVehicle["CRASH_VEHICLE"]
    CrashObject["CRASH_OBJECT"]
    CrashBuilding["CRASH_BUILDING"]
    MaxStep["MAX_STEP<br/>horizon reached"]
    
    ConfigCheck{"Config flags:<br/>out_of_road_done<br/>crash_vehicle_done<br/>crash_object_done"}
    
    SetDone["done = True"]
    
    CheckDone --> Success
    CheckDone --> OutOfRoad
    CheckDone --> CrashVehicle
    CheckDone --> CrashObject
    CheckDone --> CrashBuilding
    CheckDone --> MaxStep
    
    Success --> SetDone
    OutOfRoad --> ConfigCheck
    CrashVehicle --> ConfigCheck
    CrashObject --> ConfigCheck
    CrashBuilding --> SetDone
    MaxStep --> SetDone
    
    ConfigCheck -->|"enabled"| SetDone
```

The `_is_arrive_destination` method checks if the vehicle is within 5 meters of the destination lane endpoint.

**Sources:** [metadrive/envs/metadrive_env.py:133-204](), [metadrive/envs/metadrive_env.py:218-244]()

### ScenarioEnv Termination Logic

The scenario environment uses a more nuanced termination scheme with `relax_out_of_road_done` that checks lateral distance from the reference trajectory:

```python
def _is_out_of_road(self, vehicle):
    if self.config["relax_out_of_road_done"]:
        # Preferred criterion: lateral distance threshold
        lat = abs(vehicle.navigation.current_lateral)
        done = lat > self.config["max_lateral_dist"]  # default: 4m
        return done
    
    # Stricter criterion: lane line crossing
    done = vehicle.crash_sidewalk or vehicle.on_yellow_continuous_line \
           or vehicle.on_white_continuous_line
    if self.config["out_of_route_done"]:
        done = done or abs(vehicle.navigation.current_lateral) > 10
    return done
```

Success is determined by route completion: `route_completion > 0.95 or trajectory.length < 2`.

**Sources:** [metadrive/envs/scenario_env.py:159-224](), [metadrive/envs/scenario_env.py:366-388]()

### MultiAgentMetaDrive Termination Logic

Multi-agent environments add flexibility for crashes and out-of-road events:

```python
def done_function(self, vehicle_id):
    done, done_info = super(MultiAgentMetaDrive, self).done_function(vehicle_id)
    
    # Don't terminate on crash if crash_done=False
    if done_info[TerminationState.CRASH] and (not self.config["crash_done"]):
        if not (done_info[TerminationState.SUCCESS] or 
                done_info[TerminationState.OUT_OF_ROAD]):
            done = False
    
    # Don't terminate on out-of-road if out_of_road_done=False
    if done_info[TerminationState.OUT_OF_ROAD] and (not self.config["out_of_road_done"]):
        if not done_info[TerminationState.SUCCESS]:
            done = False
    
    return done, done_info
```

The `delay_done` mechanism keeps terminated vehicles in place for visualization before removal.

**Sources:** [metadrive/envs/marl_envs/multi_agent_metadrive.py:114-128](), [metadrive/envs/marl_envs/multi_agent_metadrive.py:153-165]()

## Reward Function Comparison

The reward functions differ significantly between environment types to optimize for different behaviors.

### MetaDriveEnv Reward

The procedural environment reward encourages forward progress and speed:

```python
def reward_function(self, vehicle_id: str):
    vehicle = self.agents[vehicle_id]
    
    # Forward progress reward
    long_now, lateral_now = current_lane.local_coordinates(vehicle.position)
    long_last, _ = current_lane.local_coordinates(vehicle.last_position)
    
    reward = 0.0
    reward += self.config["driving_reward"] * (long_now - long_last) * lateral_factor
    reward += self.config["speed_reward"] * (vehicle.speed_km_h / vehicle.max_speed_km_h)
    
    # Terminal rewards
    if self._is_arrive_destination(vehicle):
        reward = +self.config["success_reward"]  # default: 10.0
    elif self._is_out_of_road(vehicle):
        reward = -self.config["out_of_road_penalty"]  # default: 5.0
    elif vehicle.crash_vehicle:
        reward = -self.config["crash_vehicle_penalty"]  # default: 5.0
```

**Sources:** [metadrive/envs/metadrive_env.py:246-290]()

### ScenarioEnv Reward

The scenario environment reward penalizes trajectory deviation and steering aggressiveness:

```python
def reward_function(self, vehicle_id: str):
    vehicle = self.agents[vehicle_id]
    
    # Dense driving reward
    reward = self.config["driving_reward"] * (long_now - long_last)
    
    # Lane keeping penalty
    lateral_factor = abs(lateral_now) / self.config["max_lateral_dist"]  # 4m
    lateral_penalty = -lateral_factor * self.config["lateral_penalty"]  # 0.5
    reward += lateral_penalty
    
    # Heading alignment penalty
    heading_diff = wrap_to_pi(abs(vehicle.heading_theta - ref_line_heading)) / np.pi
    heading_penalty = -heading_diff * self.config["heading_penalty"]  # 1.0
    reward += heading_penalty
    
    # Steering smoothness penalty
    steering = abs(vehicle.current_action[0])
    allowed_steering = (1 / max(vehicle.speed, 1e-2))
    overflowed_steering = min((allowed_steering - steering), 0)
    steering_range_penalty = overflowed_steering * self.config["steering_range_penalty"]  # 0.5
    reward += steering_range_penalty
    
    if self.config["no_negative_reward"]:
        reward = max(reward, 0)
```

**Sources:** [metadrive/envs/scenario_env.py:247-323]()

## Specialized Multi-Agent Environments

MetaDrive provides four specialized multi-agent environments with fixed topologies and custom reward functions.

### Fixed Topology Environments

```mermaid
graph TB
    MultiAgentMetaDrive["MultiAgentMetaDrive<br/>Base MARL class"]
    
    MAIntersection["MultiAgentIntersectionEnv<br/>4-way intersection"]
    MARoundabout["MultiAgentRoundaboutEnv<br/>3-exit roundabout"]
    MATollgate["MultiAgentTollgateEnv<br/>Split-merge tollgate"]
    MABottleneck["MultiAgentBottleneckEnv<br/>Lane reduction"]
    
    IntersectionMap["MAIntersectionMap<br/>InterSection block"]
    RoundaboutMap["MARoundaboutMap<br/>Roundabout block"]
    TollgateMap["MATollGateMap<br/>Split + TollGate + Merge"]
    BottleneckMap["MABottleneckMap<br/>Merge + Split sequence"]
    
    MultiAgentMetaDrive --> MAIntersection
    MultiAgentMetaDrive --> MARoundabout
    MultiAgentMetaDrive --> MATollgate
    MultiAgentMetaDrive --> MABottleneck
    
    MAIntersection --> IntersectionMap
    MARoundabout --> RoundaboutMap
    MATollgate --> TollgateMap
    MABottleneck --> BottleneckMap
```

**Sources:** [metadrive/envs/marl_envs/marl_intersection.py:97-107](), [metadrive/envs/marl_envs/marl_inout_roundabout.py:146-154](), [metadrive/envs/marl_envs/marl_tollgate.py:177-190](), [metadrive/envs/marl_envs/marl_bottleneck.py:81-139]()

### MultiAgentIntersectionEnv

A 4-way intersection environment with configurable lane numbers and U-turn control:

| Configuration | Value |
|---------------|-------|
| Spawn Roads | 4 roads (1 entry + 3 exits) |
| Default Agents | 30 |
| Exit Length | 60m |
| Lane Number | 2 (configurable) |
| U-Turn | Enabled if `lane_num > 1` |

**Sources:** [metadrive/envs/marl_envs/marl_intersection.py:12-107]()

### MultiAgentTollgateEnv

A tollgate environment that penalizes speeding and rewards stopping:

| Configuration | Value |
|---------------|-------|
| Spawn Roads | 2 roads (entry + merge exit) |
| Default Agents | 40 |
| Toll Lane Number | 8 (from 3 entrance lanes) |
| Min Pass Steps | 30 (6 seconds at 10Hz) |
| Special Reward | `overspeed_penalty` in tollgate zone |

The `TollGateObservation` adds two extra features: `[in_toll_zone, can_exit]`.

**Sources:** [metadrive/envs/marl_envs/marl_tollgate.py:15-273]()

### MultiAgentRoundaboutEnv

A 3-exit roundabout with dynamic destination assignment:

| Configuration | Value |
|---------------|-------|
| Spawn Roads | 4 roads (1 entry + 3 exits) |
| Default Agents | 40 |
| Exit Length | 60m |
| Inner Radius | 30m |
| Exit Radius | 10m |
| Angle | 70° |

The `RoundaboutSpawnManager` randomly assigns exit destinations excluding U-turns.

**Sources:** [metadrive/envs/marl_envs/marl_inout_roundabout.py:12-154]()

### MultiAgentBottleneckEnv

A lane reduction scenario testing merging behavior:

| Configuration | Value |
|---------------|-------|
| Spawn Roads | 2 roads (entry + split exit) |
| Default Agents | 20 |
| Bottle Lane Num | 4 |
| Neck Lane Num | 1 |
| Neck Length | 20m |
| Special Termination | `cross_yellow_line_done=True` |

**Sources:** [metadrive/envs/marl_envs/marl_bottleneck.py:10-139]()

## Environment Variants

### ScenarioOnlineEnv

Allows programmatic scenario data injection without pre-loading datasets:

```python
env = ScenarioOnlineEnv({"store_map": False})
env.set_scenario(scenario_data)  # Set before reset
env.reset()
```

Uses `ScenarioOnlineDataManager` instead of `ScenarioDataManager` for on-demand data.

**Sources:** [metadrive/envs/scenario_env.py:414-440]()

### ScenarioWaypointEnv

Supports waypoint-based control where the agent receives multiple waypoints per step:

```python
SCENARIO_WAYPOINT_ENV_CONFIG = dict(
    waypoint_horizon=5,  # Number of waypoints per step
    agent_policy=WaypointPolicy,
    set_static=True,  # Required for waypoint control
)
```

The `WaypointPolicy` caches waypoints and uses them over multiple steps when `action=None`.

**Sources:** [metadrive/envs/scenario_env.py:442-473]()

## Usage Examples

### MetaDriveEnv Example

```python
from metadrive.envs.metadrive_env import MetaDriveEnv

env = MetaDriveEnv({
    "num_scenarios": 100,
    "traffic_density": 0.1,
    "map": 3,  # 3 blocks
    "start_seed": 0,
})

obs, info = env.reset()
for _ in range(1000):
    obs, reward, terminated, truncated, info = env.step(env.action_space.sample())
    if terminated or truncated:
        obs, info = env.reset()
```

**Sources:** [metadrive/envs/metadrive_env.py:303-323]()

### ScenarioEnv Example

```python
from metadrive.envs.scenario_env import ScenarioEnv
from metadrive.engine.asset_loader import AssetLoader

env = ScenarioEnv({
    "data_directory": AssetLoader.file_path("waymo", unix_style=False),
    "num_scenarios": 3,
    "sequential_seed": True,
    "reactive_traffic": False,  # Use replay
})

obs, info = env.reset(seed=0)
for _ in range(1000):
    obs, reward, terminated, truncated, info = env.step([0, 1])
```

**Sources:** [metadrive/envs/scenario_env.py:476-533]()

### MultiAgentMetaDrive Example

```python
from metadrive.envs.marl_envs.multi_agent_metadrive import MultiAgentMetaDrive

env = MultiAgentMetaDrive({
    "num_agents": 15,
    "allow_respawn": True,
    "crash_done": False,  # Don't terminate on crash
    "delay_done": 25,
})

obs, info = env.reset()
for _ in range(1000):
    actions = {agent_id: env.action_space.sample() for agent_id in env.agents.keys()}
    obs, reward, terminated, truncated, info = env.step(actions)
    if terminated["__all__"]:
        obs, info = env.reset()
```

**Sources:** [metadrive/envs/marl_envs/multi_agent_metadrive.py:219-246]()

---

