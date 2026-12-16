<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 3 Core System Architecture · fetched 2026-11-13 -->

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/vehicle/base_vehicle.py](metadrive/component/vehicle/base_vehicle.py)
- [metadrive/constants.py](metadrive/constants.py)
- [metadrive/engine/base_engine.py](metadrive/engine/base_engine.py)
- [metadrive/engine/core/engine_core.py](metadrive/engine/core/engine_core.py)
- [metadrive/envs/base_env.py](metadrive/envs/base_env.py)
- [metadrive/tests/vis_env/vis_metadrive_env.py](metadrive/tests/vis_env/vis_metadrive_env.py)

</details>



The Core System Architecture of MetaDrive forms the foundation of the simulation engine, providing the essential components for creating, managing, and executing driving simulations. This document explains the fundamental architecture that powers all environments in MetaDrive, including the base environment, engine core, and simulation loop mechanisms.

For environment-specific implementations, see [Environment Types](#4) and for manager implementation details, see [Components](#5).

## Architecture Overview

MetaDrive's core architecture consists of several interconnected components that work together to create a flexible and extensible driving simulation platform. The architecture follows a layered design where the `BaseEnv` interfaces with external systems through the Gym API, the `EngineCore` handles rendering and physics, and various manager components handle specific simulation aspects like vehicles, maps, and sensors.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    classDef coreComponents fill:#f9f9f9,stroke:#333,stroke-width:3px
    classDef managers fill:#f9f9f9,stroke:#333,stroke-width:1px

    User["User / RL Algorithm"] --> |"step(action)"| BaseEnv
    BaseEnv --> |"_step_simulator(action)"| BaseEngine
    BaseEnv --> |"lazy_init()"| EngineCore
    BaseEngine --> EngineCore
    BaseEngine --> |"register_manager()"| Managers
    EngineCore --> PhysicsWorld
    EngineCore --> |"renderFrame()"| Renderer
    
    Managers --> AgentManager
    Managers --> MapManager
    Managers --> SensorManager
    Managers --> TrafficManager
    Managers --> RecordManager
    
    AgentManager --> |"manages"| Vehicles
    Vehicles --> BaseVehicle
    SensorManager --> |"manages"| Sensors
    MapManager --> |"manages"| Maps
    
    BaseVehicle --> |"before_step()"| VehicleAction
    Sensors --> |"observe()"| Observations

    class BaseEnv,BaseEngine,EngineCore coreComponents
    class Managers,AgentManager,MapManager,SensorManager,TrafficManager,RecordManager managers
    class BaseVehicle,Vehicles,Sensors,Maps,VehicleAction,Observations baseClass
```

Sources: [metadrive/envs/base_env.py:279-811](metadrive/envs/base_env.py:279-811), [metadrive/engine/base_engine.py:41-677](metadrive/engine/base_engine.py:41-677), [metadrive/engine/core/engine_core.py:82-450](metadrive/engine/core/engine_core.py:82-450)

## Key Components

### BaseEnv

`BaseEnv` serves as the foundational environment class that implements the Gymnasium interface. It acts as the primary interface between the user and the simulation engine, handling actions, observations, rewards, and terminations.

Key responsibilities:
- Implementing the Gym interface (`reset()`, `step()`, `render()`, `close()`)
- Initializing and managing the engine core
- Processing actions and observations
- Computing rewards and termination conditions

All environments in MetaDrive extend this base class and inherit these core functionalities.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    BaseEnv["BaseEnv"] --> |"extends"| GymEnv["gym.Env"]
    BaseEnv --> |"contains"| Config["Configuration System"]
    BaseEnv --> |"uses"| Engine["Engine Instance"]
    BaseEnv --> |"manages"| AgentManager["Agent Manager"]
    BaseEnv --> |"defines"| RewardFunction["reward_function()"]
    BaseEnv --> |"defines"| DoneFunction["done_function()"]
    BaseEnv --> |"defines"| CostFunction["cost_function()"]
    
    RewardFunction --> |"returns"| RewardInfo["reward, reward_info"]
    DoneFunction --> |"returns"| DoneInfo["done, done_info"]
    CostFunction --> |"returns"| CostInfo["cost, cost_info"]
    
    BaseEnv --> |"implements"| StepMethod["step(action)"]
    BaseEnv --> |"implements"| ResetMethod["reset(seed)"]
    BaseEnv --> |"implements"| RenderMethod["render(mode)"]
    
    StepMethod --> |"calls"| StepSimulator["_step_simulator()"]
    StepSimulator --> |"calls"| EngineBeforeStep["engine.before_step()"]
    StepSimulator --> |"calls"| EngineStep["engine.step()"]
    StepSimulator --> |"calls"| EngineAfterStep["engine.after_step()"]
    StepMethod --> |"returns"| StepReturn["observation, reward, terminated, truncated, info"]
    
    class BaseEnv,GymEnv,Config,Engine,AgentManager,RewardFunction,DoneFunction,CostFunction baseClass
```

Sources: [metadrive/envs/base_env.py:279-397](metadrive/envs/base_env.py:279-397), [metadrive/envs/base_env.py:435-487](metadrive/envs/base_env.py:435-487)

### EngineCore and BaseEngine

The `EngineCore` and `BaseEngine` classes form the backbone of the simulation system:

- `EngineCore`: Extends Panda3D's ShowBase to handle rendering, physics, and asset loading
- `BaseEngine`: Extends EngineCore to add game logic, object management, and simulation control

The `EngineCore` connects to the underlying Panda3D engine and Bullet physics engine, providing rendering and physics simulation capabilities. It handles window management, asset loading, lighting, and other core engine functionality.

`BaseEngine` adds higher-level simulation capabilities, including managing spawned objects, coordinating managers, and handling the simulation loop.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    EngineCore["EngineCore"] --> |"extends"| ShowBase["Panda3D ShowBase"]
    EngineCore --> |"has"| PhysicsWorld["Physics World"]
    EngineCore --> |"has"| AssetLoader["Asset Loader"]
    EngineCore --> |"has"| RenderPipeline["Render Pipeline"]
    EngineCore --> |"implements"| RenderFrame["render_frame()"]
    EngineCore --> |"implements"| StepPhysicsWorld["step_physics_world()"]
    
    BaseEngine["BaseEngine"] --> |"extends"| EngineCore
    BaseEngine --> |"extends"| Randomizable["Randomizable"]
    BaseEngine --> |"has"| Managers["Managers Dictionary"]
    BaseEngine --> |"implements"| SpawnObject["spawn_object()"]
    BaseEngine --> |"implements"| ClearObjects["clear_objects()"]
    BaseEngine --> |"implements"| BeforeStep["before_step()"]
    BaseEngine --> |"implements"| Step["step()"]
    BaseEngine --> |"implements"| AfterStep["after_step()"]
    BaseEngine --> |"implements"| Reset["reset()"]
    
    BeforeStep --> |"executes"| ManagerBeforeStep["manager.before_step()"]
    Step --> |"executes"| ManagerStep["manager.step()"]
    Step --> |"calls"| StepPhysicsWorld
    AfterStep --> |"executes"| ManagerAfterStep["manager.after_step()"]
    Reset --> |"executes"| ManagerReset["manager.reset()"]
    
    class EngineCore,ShowBase,PhysicsWorld,AssetLoader,RenderPipeline,RenderFrame,StepPhysicsWorld baseClass
    class BaseEngine,Randomizable,Managers,SpawnObject,ClearObjects,BeforeStep,Step,AfterStep,Reset baseClass
```

Sources: [metadrive/engine/core/engine_core.py:82-450](metadrive/engine/core/engine_core.py:82-450), [metadrive/engine/base_engine.py:41-677](metadrive/engine/base_engine.py:41-677)

## Simulation Loop

The simulation loop is the core mechanism for advancing the state of the simulation over time. This loop is primarily executed through the `step()` method of `BaseEnv` and consists of three main phases:

1. **Before Step**: Preparation phase where actions are processed and applied to vehicles
2. **Step**: Physics simulation is advanced multiple times based on the `decision_repeat` config
3. **After Step**: Post-processing phase where states are updated and information is collected

```mermaid
sequenceDiagram
    participant User as "User/Algorithm"
    participant BaseEnv as "BaseEnv"
    participant Engine as "BaseEngine"
    participant Managers as "Managers"
    participant Physics as "PhysicsWorld"
    participant Vehicle as "BaseVehicle"
    
    User->>BaseEnv: step(action)
    BaseEnv->>BaseEnv: _preprocess_actions(action)
    BaseEnv->>Engine: before_step(actions)
    Engine->>Managers: before_step()
    
    Note over Vehicle: Vehicle processes action
    Managers->>Vehicle: before_step(action)
    Vehicle->>Vehicle: _set_action(action)
    Vehicle->>Vehicle: set_steering(action[0])
    Vehicle->>Vehicle: set_throttle_brake(action[1])
    
    Engine->>BaseEnv: return before_step_infos
    
    BaseEnv->>Engine: step(decision_repeat)
    loop decision_repeat times
        Engine->>Managers: step()
        Engine->>Physics: step_physics_world()
    end
    
    BaseEnv->>Engine: after_step()
    Engine->>Managers: after_step()
    Managers->>Vehicle: after_step()
    Vehicle->>Vehicle: update_state()
    
    Engine->>BaseEnv: return after_step_infos
    
    BaseEnv->>BaseEnv: reward_function()
    BaseEnv->>BaseEnv: done_function()
    BaseEnv->>BaseEnv: cost_function()
    BaseEnv->>BaseEnv: _get_step_return()
    
    BaseEnv->>User: return obs, reward, terminated, truncated, info
```

Sources: [metadrive/envs/base_env.py:435-467](metadrive/envs/base_env.py:435-467), [metadrive/engine/base_engine.py:416-493](metadrive/engine/base_engine.py:416-493)

### Step Method

The `step()` method in `BaseEnv` processes actions and advances the simulation:

1. `_preprocess_actions(actions)`: Validates and formats actions
2. `_step_simulator(actions)`: Executes the actual simulation step
   - `engine.before_step(actions)`: Prepares for stepping (applying actions)
   - `engine.step(decision_repeat)`: Advances the physics simulation
   - `engine.after_step()`: Updates states and collects information
3. `_get_step_return(actions, engine_info)`: Prepares observations, rewards, terminations, and info

The `decision_repeat` parameter controls how many physics steps are performed for each environment step, determining the granularity of the simulation.

Sources: [metadrive/envs/base_env.py:435-467](metadrive/envs/base_env.py:435-467), [metadrive/engine/base_engine.py:431-459](metadrive/engine/base_engine.py:431-459)

### Reset Method

The `reset()` method in `BaseEnv` resets the environment to a new state:

1. `lazy_init()`: Initializes the engine if not already initialized
2. `_reset_global_seed(seed)`: Sets the global random seed
3. `engine.reset()`: Resets the engine and all managers
   - `manager.before_reset()`: Cleans up objects from previous episode
   - `manager.reset()`: Creates new objects for the new episode
   - `manager.after_reset()`: Post-processing after reset
4. `reset_sensors()`: Resets sensor components
5. `_get_reset_return(reset_info)`: Prepares observations and info

The reset method is crucial for starting new episodes and can be configured to create different scenarios by providing different seeds.

Sources: [metadrive/envs/base_env.py:512-547](metadrive/envs/base_env.py:512-547), [metadrive/engine/base_engine.py:316-388](metadrive/engine/base_engine.py:316-388)

## Manager System

The Manager System is a key architectural component that enables the modularity and extensibility of MetaDrive. Each manager is responsible for a specific aspect of the simulation and follows a consistent interface with `before_step()`, `step()`, `after_step()`, `before_reset()`, `reset()`, and `after_reset()` methods.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    BaseManager["BaseManager"] --> |"has"| LifecycleMethods["Lifecycle Methods"]
    LifecycleMethods --> BeforeStep["before_step()"]
    LifecycleMethods --> Step["step()"]
    LifecycleMethods --> AfterStep["after_step()"]
    LifecycleMethods --> BeforeReset["before_reset()"]
    LifecycleMethods --> Reset["reset()"]
    LifecycleMethods --> AfterReset["after_reset()"]
    
    BaseManager --> |"extends to"| AgentManager["AgentManager"]
    BaseManager --> |"extends to"| MapManager["MapManager"]
    BaseManager --> |"extends to"| SensorManager["SensorManager"]
    BaseManager --> |"extends to"| TrafficManager["TrafficManager"]
    BaseManager --> |"extends to"| RecordManager["RecordManager"]
    BaseManager --> |"extends to"| ReplayManager["ReplayManager"]
    
    BaseEngine["BaseEngine"] --> |"registers"| BaseManager
    BaseEngine --> |"executes"| ManagerLifecycle["Manager Lifecycle"]
    
    ManagerLifecycle --> |"executes all"| BeforeStep
    ManagerLifecycle --> |"executes all"| Step
    ManagerLifecycle --> |"executes all"| AfterStep
    ManagerLifecycle --> |"executes all"| BeforeReset
    ManagerLifecycle --> |"executes all"| Reset
    ManagerLifecycle --> |"executes all"| AfterReset
    
    class BaseManager,LifecycleMethods,BeforeStep,Step,AfterStep,BeforeReset,Reset,AfterReset baseClass
    class AgentManager,MapManager,SensorManager,TrafficManager,RecordManager,ReplayManager baseClass
    class BaseEngine,ManagerLifecycle baseClass
```

Each manager is registered with the engine using the `register_manager(manager_name, manager)` method, which adds it to the `_managers` dictionary. The engine then calls the appropriate lifecycle methods on each manager during simulation.

Key managers include:
- `AgentManager`: Manages the lifecycle of agents (vehicles)
- `MapManager`: Manages map generation and road networks
- `SensorManager`: Manages sensors like cameras and LiDAR
- `TrafficManager`: Manages traffic participants (NPC vehicles)
- `RecordManager`: Manages recording of episodes
- `ReplayManager`: Manages replay of recorded episodes

Sources: [metadrive/envs/base_env.py:770-784](metadrive/envs/base_env.py:770-784), [metadrive/engine/base_engine.py:549-615](metadrive/engine/base_engine.py:549-615)

## Configuration System

The configuration system in MetaDrive provides a flexible way to customize the behavior of the environment and its components. Each environment class has a default configuration that can be overridden by the user.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    BaseEnvConfig["BaseEnv.default_config()"] --> |"extends"| MetaDriveEnvConfig["MetaDriveEnv.default_config()"]
    BaseEnvConfig --> |"extends"| ScenarioEnvConfig["ScenarioEnv.default_config()"]
    
    UserConfig["User Config Dict"] --> |"updates"| EnvironmentConfig["Environment Config"]
    EnvironmentConfig --> |"initializes"| BaseEnv["BaseEnv Instance"]
    BaseEnv --> |"sets"| GlobalConfig["global_config"]
    GlobalConfig --> |"accessed by"| Components["All Components"]
    
    ConfigCategories["Config Categories"] --> AgentConfig["Agent Configuration"]
    ConfigCategories --> SensorConfig["Sensor Configuration"]
    ConfigCategories --> EngineConfig["Engine Configuration"]
    ConfigCategories --> RenderConfig["Render Configuration"]
    ConfigCategories --> PhysicsConfig["Physics Configuration"]
    ConfigCategories --> RewardConfig["Reward Configuration"]
    
    class BaseEnvConfig,MetaDriveEnvConfig,ScenarioEnvConfig,UserConfig,EnvironmentConfig baseClass
    class BaseEnv,GlobalConfig,Components,ConfigCategories baseClass
    class AgentConfig,SensorConfig,EngineConfig,RenderConfig,PhysicsConfig,RewardConfig baseClass
```

The configuration system works as follows:
1. Each environment class defines a default configuration through the `default_config()` class method
2. When creating an environment, the user can provide a custom configuration
3. The user configuration is merged with the default configuration
4. The resulting configuration is set as the global configuration and used throughout the simulation

For more details on the configuration system, see [Configuration System](#3.3).

Sources: [metadrive/envs/base_env.py:34-276](metadrive/envs/base_env.py:34-276), [metadrive/envs/base_env.py:283-296](metadrive/envs/base_env.py:283-296)

## Vehicle Control System

The vehicle control system is responsible for translating high-level actions into low-level control signals for the vehicle. The `BaseVehicle` class provides the foundation for all vehicle types and handles the physics and control aspects.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    Action["Action [steering, throttle_brake]"] --> |"input to"| BaseVehicle["BaseVehicle.before_step(action)"]
    BaseVehicle --> |"calls"| SetAction["_set_action(action)"]
    
    SetAction --> |"sets"| Steering["self.steering = action[0]"]
    SetAction --> |"sets"| ThrottleBrake["self.throttle_brake = action[1]"]
    SetAction --> |"calls"| SetSteeringValue["system.setSteeringValue(...)"]
    SetAction --> |"calls"| ApplyThrottleBrake["_apply_throttle_brake(action[1])"]
    
    ApplyThrottleBrake --> |"if throttle_brake >= 0"| ApplyThrottle["Apply engine force to wheels"]
    ApplyThrottleBrake --> |"if throttle_brake < 0"| ApplyBrake["Apply brake force to wheels"]
    
    AfterStep["BaseVehicle.after_step()"] --> |"updates"| VehicleState["Vehicle state (position, velocity, etc.)"]
    AfterStep --> |"updates"| Navigation["Navigation (lane, heading, etc.)"]
    AfterStep --> |"detects"| Collisions["Collisions with other objects"]
    
    BaseVehicle --> |"provides"| VehicleProperties["Vehicle Properties"]
    VehicleProperties --> Dimensions["Dimensions (length, width, height)"]
    VehicleProperties --> Physics["Physics Parameters"]
    VehicleProperties --> Sensors["Onboard Sensors"]
    
    class Action,BaseVehicle,SetAction,Steering,ThrottleBrake,SetSteeringValue,ApplyThrottleBrake baseClass
    class ApplyThrottle,ApplyBrake,AfterStep,VehicleState,Navigation,Collisions baseClass
    class VehicleProperties,Dimensions,Physics,Sensors baseClass
```

The vehicle control flow works as follows:
1. An action `[steering, throttle_brake]` is received, where both values are in the range [-1, 1]
2. The steering value is mapped to the actual steering angle and applied to the front wheels
3. The throttle_brake value is processed:
   - If positive, it's mapped to engine force and applied to all wheels
   - If negative, it's mapped to brake force and applied to all wheels
4. After the physics step, the vehicle state is updated

Sources: [metadrive/component/vehicle/base_vehicle.py:472-481](metadrive/component/vehicle/base_vehicle.py:472-481), [metadrive/component/vehicle/base_vehicle.py:493-520](metadrive/component/vehicle/base_vehicle.py:493-520)

## Conclusion

The Core System Architecture of MetaDrive provides a flexible and extensible foundation for building driving simulation environments. By understanding the relationships between the base environment, engine core, managers, and vehicles, developers can effectively use and extend the system to create custom environments and scenarios.

This architecture enables the implementation of various environments with different properties while sharing the same underlying simulation engine, making MetaDrive a versatile platform for autonomous driving research.

For more details on specific environments built on this architecture, see [Environment Types](#4). For information on components like vehicles, sensors, and road networks, see [Components](#5).

---

