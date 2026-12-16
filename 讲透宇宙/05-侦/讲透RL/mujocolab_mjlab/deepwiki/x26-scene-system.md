<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Scene System · fetched 2026-12-07 -->

# Scene System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mjlab/entity/data.py](src/mjlab/entity/data.py)
- [src/mjlab/entity/entity.py](src/mjlab/entity/entity.py)
- [src/mjlab/scene/scene.py](src/mjlab/scene/scene.py)
- [src/mjlab/terrains/terrain_entity.py](src/mjlab/terrains/terrain_entity.py)
- [src/mjlab/utils/spec.py](src/mjlab/utils/spec.py)
- [src/mjlab/utils/spec_config.py](src/mjlab/utils/spec_config.py)
- [tests/test_entity.py](tests/test_entity.py)
- [tests/test_entity_data.py](tests/test_entity_data.py)
- [tests/test_scene.py](tests/test_scene.py)
- [tests/test_spec_config.py](tests/test_spec_config.py)
- [tests/test_terrain_proportion_spawning.py](tests/test_terrain_proportion_spawning.py)

</details>



The Scene System orchestrates the construction and management of simulation environments in mjlab. It combines entities (robots and objects), sensors, and terrain into a unified MuJoCo model specification, handles parallel environment placement through environment origins, and provides lifecycle management for all components during simulation.

## System Context

The Scene sits between entity definitions and GPU-accelerated simulation:

Title: Scene Architecture Context
```mermaid
graph TB
    EnvCfg["ManagerBasedRlEnvCfg<br/>scene: SceneCfg"]
    SceneCfg["SceneCfg<br/>entities, sensors, terrain"]
    EntityCfgs["EntityCfg objects<br/>Robot, objects"]
    
    Scene["Scene<br/>compile(), initialize()<br/>reset(), update()"]
    MjModel["mujoco.MjModel<br/>Compiled specification"]
    Sim["Simulation<br/>GPU-accelerated physics"]
    EntityObjs["Entity objects<br/>with EntityData"]
    
    EnvCfg --> SceneCfg
    SceneCfg --> EntityCfgs
    SceneCfg --> Scene
    EntityCfgs --> Scene
    Scene -->|"compile()"| MjModel
    MjModel --> Sim
    Scene -->|"initialize(model, data)"| EntityObjs
    Sim --> EntityObjs
    
    style Scene fill:none
    style MjModel fill:none
    style Sim fill:none
```

**Key Relationships:**

- **Configuration**: `Scene` receives `SceneCfg` containing entity and terrain definitions [src/mjlab/scene/scene.py:25-50]().
- **Compilation**: `Scene` builds and compiles `mujoco.MjSpec` into `mujoco.MjModel` [src/mjlab/scene/scene.py:71-72]().
- **Simulation Setup**: The compiled model is used to create a `Simulation` instance which manages the GPU-accelerated `mjwarp.Model` and `mjwarp.Data` [tests/test_scene.py:107-114]().
- **Entity Initialization**: `Scene` initializes entities with the compiled model and simulation data [src/mjlab/scene/scene.py:162-172]().
- **Lifecycle Management**: The environment calls `scene.reset()`, `scene.update()`, and `scene.write_data_to_sim()` during execution [src/mjlab/scene/scene.py:190-205]().

Sources: [src/mjlab/scene/scene.py:25-205](), [tests/test_scene.py:104-118]()

## Purpose and Responsibilities

The `Scene` class serves as the central orchestrator with the following responsibilities:

- **Model Construction**: Assembles entities, sensors, and terrain into a single `mujoco.MjSpec` [src/mjlab/scene/scene.py:62-67]().
- **Name Prefixing**: Attaches entities with unique prefixes (e.g., `"robot/"`) to avoid naming conflicts [src/mjlab/scene/scene.py:221-224]().
- **Keyframe Merging**: Combines initial state keyframes from multiple entities into a single scene keyframe named `init_state` [src/mjlab/scene/scene.py:208-231]().
- **Environment Origins**: Computes positions for parallel environments, either from terrain grids or default spacing [src/mjlab/scene/scene.py:104-109]().
- **Lifecycle Coordination**: Synchronizes initialization, reset, and physics updates across all components [src/mjlab/scene/scene.py:162-205]().
- **Sensor Integration**: Manages the `SensorContext` for rendering-based or raycast sensors [src/mjlab/scene/scene.py:177-188]().

Sources: [src/mjlab/scene/scene.py:52-231]()

## Scene Configuration

The `SceneCfg` dataclass defines the scene structure:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `num_envs` | `int` | `1` | Number of parallel environments [src/mjlab/scene/scene.py:28-29]() |
| `env_spacing` | `float` | `2.0` | Spacing between environment origins [src/mjlab/scene/scene.py:31-32]() |
| `terrain` | `TerrainEntityCfg \| None` | `None` | Optional terrain configuration [src/mjlab/scene/scene.py:34-35]() |
| `entities` | `dict[str, EntityCfg]` | `{}` | Mapping of names to entity configs [src/mjlab/scene/scene.py:37-38]() |
| `sensors` | `tuple[SensorCfg, ...]` | `()` | Sensors to attach to the scene [src/mjlab/scene/scene.py:40-41]() |
| `extent` | `float \| None` | `None` | Override for `mjModel.stat.extent` [src/mjlab/scene/scene.py:43-45]() |
| `spec_fn` | `Callable[[MjSpec], None] \| None` | `None` | Final modification callback [src/mjlab/scene/scene.py:47-49]() |

Sources: [src/mjlab/scene/scene.py:25-50]()

## Scene Construction and Initialization Flow

Title: Construction to Runtime Data Flow
```mermaid
graph TD
    subgraph "Phase 1: Construction (Scene.__init__)"
        Config["SceneCfg"] --> Constructor["Scene.__init__"]
        Constructor --> LoadTemplate["Load scene.xml<br/>MjSpec.from_file()"]
        LoadTemplate --> SetExtent["Set spec.stat.extent<br/>(if configured)"]
        SetExtent --> AddTerrain["_add_terrain()<br/>Attach TerrainEntity"]
        AddTerrain --> AddEntities["_add_entities()<br/>Attach entities with prefixes"]
        AddEntities --> MergeKeyframes["Merge entity keyframes<br/>into init_state"]
        MergeKeyframes --> AddSensors["_add_sensors()<br/>Edit spec with sensors"]
        AddSensors --> SpecFn["spec_fn(spec)<br/>(if configured)"]
    end
    
    subgraph "Phase 2: Compilation"
        SpecFn --> Compile["scene.compile()<br/>→ mujoco.MjModel"]
    end
    
    subgraph "Phase 3: Simulation Setup"
        Compile --> SimInit["Simulation(model=compiled_model)<br/>Create mjwarp.Model, mjwarp.Data"]
    end
    
    subgraph "Phase 4: Entity Initialization"
        SimInit --> SceneInit["scene.initialize(mj_model, model, data)"]
        SceneInit --> EntityInit["entity.initialize()<br/>Create EntityData, EntityIndexing"]
        SceneInit --> SensorInit["sensor.initialize()<br/>Setup sensor buffers"]
        SensorInit --> SensorCtx["Create SensorContext<br/>(if needed)"]
    end
```

**Construction Phases:**

1. **Template Loading**: Loads a base `scene.xml` using `mujoco.MjSpec.from_file()` [src/mjlab/scene/scene.py:62]().
2. **Terrain Addition**: Attaches the `TerrainEntity` which provides environment origins [src/mjlab/scene/scene.py:65]().
3. **Entity Attachment**: Entities are built from config and attached to the worldbody frame with a name prefix [src/mjlab/scene/scene.py:208-224]().
4. **Keyframe Merging**: Extracts keyframes from entities and concatenates them into a single scene-level `init_state` keyframe [src/mjlab/scene/scene.py:211-231]().
5. **Sensor Configuration**: Sensors use `edit_spec` to add required MuJoCo elements to the `MjSpec` [src/mjlab/scene/scene.py:236]().

**Initialization:**

6. **Runtime Setup**: `initialize()` sets up the `SensorContext` if any sensors (like `CameraSensor` or `RayCastSensor`) require it [src/mjlab/scene/scene.py:177-188]().
7. **Entity & Sensor Binding**: Binds entities and sensors to the compiled `mj_model` and `mjwarp` data structures (`mjwarp.Model` and `mjwarp.Data`) [src/mjlab/scene/scene.py:171-175]().

Sources: [src/mjlab/scene/scene.py:53-72](), [src/mjlab/scene/scene.py:162-238]()

## Environment Origins

The `Scene` manages where each parallel environment is located in the world coordinate system.

Title: Environment Origin Resolution
```mermaid
graph LR
    Scene["Scene"]
    Terrain["TerrainEntity"]
    Default["DefaultOrigins<br/>(Zeros)"]
    
    Scene -->|"If Terrain"| Terrain
    Scene -->|"If No Terrain"| Default
    
    Terrain -->|"env_origins"| Output["env_origins [num_envs, 3]"]
    Default -->|"env_origins"| Output
```

- **Terrain-Based**: If a terrain is provided, `env_origins` are sourced from the `TerrainEntity.env_origins` property [src/mjlab/scene/scene.py:105-107](). For procedural terrain, environment origins are sampled from sub-terrain origins based on proportions defined in the `TerrainGeneratorCfg` [src/mjlab/terrains/terrain_entity.py:117-123]().
- **Default**: If no terrain exists, origins default to zeros [src/mjlab/scene/scene.py:108-109](), initialized as a `torch.Tensor` during the `initialize()` call [src/mjlab/scene/scene.py:168-170]().

Sources: [src/mjlab/scene/scene.py:104-110](), [src/mjlab/scene/scene.py:168-170](), [src/mjlab/terrains/terrain_entity.py:109-158]()

## Entity Compilation into MjModel

Entities are compiled from their respective `EntityCfg` into the global `MjModel`. A key mechanism for fixed-base entities is the **Mocap Wrapping** pattern.

- **Mocap Wrapping**: Fixed-base entities are automatically wrapped in a mocap body named `mocap_base` [src/mjlab/utils/spec.py:189-192](). This allows them to be positioned independently per environment using `write_mocap_pose` [src/mjlab/entity/data.py:205-207]().
- **Entity Data**: Upon initialization, each entity creates an `EntityData` instance which holds references to `mjwarp.Data` and `mjwarp.Model`, along with `EntityIndexing` for global-to-local index mapping [src/mjlab/entity/data.py:35-47]().
- **Write-Forward-Read**: `EntityData` provides write methods (e.g., `write_joint_position`) that modify the underlying `mjwarp.Data` tensors [src/mjlab/entity/data.py:148-161]().

Sources: [src/mjlab/utils/spec.py:151-200](), [src/mjlab/entity/data.py:35-207]()

## Sensor Integration

The Scene coordinates various sensor types through a unified interface.

| Sensor Type | Config Class | Description |
|-------------|--------------|-------------|
| **Built-in** | `BuiltinSensorCfg` | Wraps standard MuJoCo sensors (accel, gyro, etc.) [src/mjlab/scene/scene.py:15]() |
| **Raycast** | `RayCastSensorCfg` | BVH-accelerated raycasting for terrain/obstacles [src/mjlab/scene/scene.py:15]() |
| **Camera** | `CameraSensorCfg` | GPU-accelerated image rendering [src/mjlab/sensor/camera_sensor.py:21]() |

### SensorContext

If sensors like `RayCastSensor` or `CameraSensor` are used, the `Scene` creates a `SensorContext` [src/mjlab/scene/scene.py:177-188](). This context holds shared resources for rendering and physics queries across the batch of environments.

Sources: [src/mjlab/scene/scene.py:177-188](), [src/mjlab/sensor/camera_sensor.py:16-25]()

## Scene Compilation and Export

### Compilation
The `compile()` method converts the mutable `mujoco.MjSpec` into an immutable `mujoco.MjModel` [src/mjlab/scene/scene.py:71-72](). This is a critical transition from configuration space to simulation space.

### Exporting
The `Scene` can export its full state, including XML and assets (meshes), to a directory or a zip file [src/mjlab/scene/scene.py:74-86](). This uses `export_spec` which ensures only referenced assets are included and fixes asset paths in the generated XML [src/mjlab/utils/spec.py:66-106]().

Sources: [src/mjlab/scene/scene.py:71-86](), [src/mjlab/utils/spec.py:66-106]()

---

