<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 10 Scenario System · fetched 2026-11-13 -->

# Scenario System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/figs/scenarionet.png](documentation/source/figs/scenarionet.png)
- [documentation/source/scenario_description.ipynb](documentation/source/scenario_description.ipynb)
- [metadrive/examples/read_and_visualize_scenario_description.py](metadrive/examples/read_and_visualize_scenario_description.py)
- [metadrive/manager/base_manager.py](metadrive/manager/base_manager.py)
- [metadrive/manager/scenario_data_manager.py](metadrive/manager/scenario_data_manager.py)
- [metadrive/policy/base_policy.py](metadrive/policy/base_policy.py)
- [metadrive/scenario/scenario_description.py](metadrive/scenario/scenario_description.py)
- [metadrive/scenario/utils.py](metadrive/scenario/utils.py)
- [metadrive/tests/test_component/test_curriculum_reset.py](metadrive/tests/test_component/test_curriculum_reset.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario.py](metadrive/tests/test_export_record_scenario/test_export_scenario.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py](metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py)
- [metadrive/type.py](metadrive/type.py)

</details>



The Scenario System enables MetaDrive to load and replay real-world driving data from datasets such as Waymo Open Dataset and nuScenes. This system provides a unified data format for representing scenarios, tools for managing scenario datasets, and integration with MetaDrive's simulation engine to create interactive environments from recorded data.

Related pages:
- [ScenarioDescription Format](#10.1): Details of the unified scenario data structure
- [Scenario Data Manager](#10.2): Loading and managing scenario datasets
- [Curriculum Learning](#10.3): Organizing scenarios by difficulty for training
- [Scenario Export and Recording](#10.4): Exporting scenarios from MetaDrive

## System Architecture

The Scenario System consists of three main layers: data format, data management, and simulation integration.

**Scenario System Architecture**

```mermaid
graph TB
    subgraph "Data Sources"
        Waymo["Waymo Open Dataset"]
        nuScenes["nuScenes Dataset"]
        MetaDrive["MetaDrive Recorded Data"]
    end
    
    subgraph "Data Format Layer"
        SD["ScenarioDescription<br/>(Unified Format)"]
        SD --> TRACKS["tracks: Dict<br/>Vehicle/Pedestrian/Cyclist trajectories"]
        SD --> DYNAMIC["dynamic_map_states: Dict<br/>Traffic light states"]
        SD --> MAP["map_features: Dict<br/>Lanes, boundaries, crosswalks"]
        SD --> META["metadata: Dict<br/>Timestamps, coordinate system"]
    end
    
    subgraph "Data Management Layer"
        Summary["dataset_summary.pkl<br/>Scenario metadata"]
        Mapping["dataset_mapping.pkl<br/>File locations"]
        Files["sd_*.pkl files<br/>Individual scenarios"]
        
        SDM["ScenarioDataManager"]
        SDM --> LoadScenario["get_scenario()"]
        SDM --> SortScenarios["sort_scenarios()"]
        SDM --> CachingLogic["Lazy loading + caching"]
    end
    
    subgraph "Simulation Layer"
        ScenarioEnv["ScenarioEnv"]
        ScenarioMapMgr["ScenarioMapManager"]
        ScenarioTrafficMgr["ScenarioTrafficManager"]
        ScenarioLightMgr["ScenarioLightManager"]
        ReplayPolicy["ReplayEgoCarPolicy"]
    end
    
    Waymo --> SD
    nuScenes --> SD
    MetaDrive --> SD
    
    SD --> Summary
    SD --> Files
    
    Summary --> SDM
    Mapping --> SDM
    Files --> SDM
    
    SDM --> ScenarioEnv
    ScenarioEnv --> ScenarioMapMgr
    ScenarioEnv --> ScenarioTrafficMgr
    ScenarioEnv --> ScenarioLightMgr
    ScenarioEnv --> ReplayPolicy
```

Sources: [metadrive/scenario/scenario_description.py:1-113](), [metadrive/manager/scenario_data_manager.py:11-183](), [metadrive/envs/scenario_env.py:22-164]()

## ScenarioDescription Format

The `ScenarioDescription` class defines a unified data format for representing driving scenarios. It is a dictionary subclass with predefined keys and validation methods.

**Key Components**

| Component | Description | Example Keys |
|-----------|-------------|--------------|
| `tracks` | Dynamic object trajectories (vehicles, pedestrians, cyclists) | `position`, `heading`, `velocity`, `valid` |
| `dynamic_map_states` | Traffic light states over time | `object_state`, `stop_point`, `lane` |
| `map_features` | Static map elements (lanes, boundaries) | `polyline`, `polygon`, `type` |
| `metadata` | Scenario-level information | `ts` (timestamps), `sdc_id`, `coordinate` |
| `length` | Number of timesteps in scenario | Integer value |
| `id` | Unique scenario identifier | String |
| `version` | Data format version | String |

The format stores temporal data as numpy arrays with shape `[T, ...]` where `T` is the scenario length. Each object's trajectory includes a `valid` array indicating which timesteps contain valid data.

See [ScenarioDescription Format](#10.1) for complete format specification.

Sources: [metadrive/scenario/scenario_description.py:114-169](), [metadrive/scenario/scenario_description.py:200-259]()

## Dataset Structure

Scenarios are organized into datasets with a standardized directory structure:

```
dataset_directory/
├── dataset_summary.pkl       # Metadata for all scenarios
├── dataset_mapping.pkl       # Optional: maps scenario IDs to subdirectories
├── sd_dataset_version_id1.pkl
├── sd_dataset_version_id2.pkl
└── ...
```

**Dataset Files**

| File | Purpose | Content |
|------|---------|---------|
| `dataset_summary.pkl` | Index of all scenarios | Dict mapping filename → scenario metadata (object counts, moving distance, etc.) |
| `dataset_mapping.pkl` | Directory structure | Dict mapping filename → relative path (used when scenarios are in subdirectories) |
| `sd_*.pkl` | Individual scenarios | Pickled `ScenarioDescription` dict for one scenario |

The `read_dataset_summary()` function in [metadrive/scenario/utils.py:371-423]() loads the summary and mapping files without loading all scenario data, enabling efficient dataset querying.

Sources: [metadrive/scenario/scenario_description.py:196-199](), [metadrive/scenario/utils.py:371-423]()

## Scenario Data Management

The `ScenarioDataManager` handles loading scenarios from disk with lazy loading and caching for memory efficiency.

**ScenarioDataManager Workflow**

```mermaid
graph TD
    Init["ScenarioDataManager.__init__()"]
    Init --> ReadSummary["read_dataset_summary()<br/>Load summary + mapping"]
    ReadSummary --> Sort["sort_scenarios()<br/>Optional: by difficulty"]
    
    Reset["Environment reset()"]
    Reset --> GetScenario["get_scenario(seed)"]
    
    GetScenario --> InCache{In cache?}
    InCache -->|Yes| ReturnCached["Return cached scenario"]
    InCache -->|No| LoadFromDisk["_get_scenario(seed)<br/>read_scenario_data()"]
    
    LoadFromDisk --> Centralize["centralize_to_ego_car_initial_position()"]
    Centralize --> Cache["Store in _scenarios dict"]
    Cache --> ReturnNew["Return scenario"]
    
    subgraph "Configuration Options"
        StoreData["store_data: bool<br/>Keep all loaded scenarios"]
        WorkerIndex["worker_index: int<br/>For multi-worker training"]
        NumScenarios["num_scenarios: int<br/>Total scenarios to use"]
        StartIndex["start_scenario_index: int<br/>Starting index"]
    end
```

**Two Manager Types**

| Manager | Use Case | Data Source |
|---------|----------|-------------|
| `ScenarioDataManager` | Load from dataset on disk | Reads `.pkl` files from `data_directory` |
| `ScenarioOnlineDataManager` | Programmatic scenario creation | Receives `ScenarioDescription` via `set_scenario()` |

The `ScenarioDataManager` supports multi-worker training by partitioning scenarios across workers using `worker_index` and `num_workers` configuration. It also implements curriculum learning by sorting scenarios by difficulty (see [Curriculum Learning](#10.3)).

See [Scenario Data Manager](#10.2) for implementation details.

Sources: [metadrive/manager/scenario_data_manager.py:11-183](), [metadrive/manager/scenario_data_manager.py:185-241]()

## Integration with ScenarioEnv

`ScenarioEnv` integrates scenario data with MetaDrive's simulation engine through specialized managers.

**ScenarioEnv Component Integration**

```mermaid
graph TB
    ScenarioEnv["ScenarioEnv"]
    
    subgraph "Managers"
        SDM["ScenarioDataManager<br/>Loads scenarios"]
        SMM["ScenarioMapManager<br/>Builds road network"]
        STM["ScenarioTrafficManager<br/>Spawns traffic objects"]
        SLM["ScenarioLightManager<br/>Controls traffic lights"]
        VAM["VehicleAgentManager<br/>Manages ego vehicle"]
    end
    
    subgraph "Scenario Data Flow"
        SD["ScenarioDescription"]
        SD --> Tracks["tracks dict"]
        SD --> DynMap["dynamic_map_states dict"]
        SD --> MapFeat["map_features dict"]
    end
    
    ScenarioEnv --> SDM
    SDM --> SD
    
    SD --> SMM
    MapFeat --> SMM
    
    SD --> STM
    Tracks --> STM
    
    SD --> SLM
    DynMap --> SLM
    
    ScenarioEnv --> VAM
    VAM --> EgoVehicle["BaseVehicle<br/>(ego car)"]
    
    STM --> TrafficVehicles["BaseVehicle instances<br/>(traffic)"]
    STM --> Pedestrians["Pedestrian instances"]
    STM --> Cyclists["Cyclist instances"]
    
    SLM --> TrafficLights["BaseTrafficLight instances"]
    
    subgraph "Policies"
        ReplayEgoPolicy["ReplayEgoCarPolicy<br/>Replays SDC trajectory"]
        ReplayTrafficPolicy["ReplayTrafficParticipantPolicy<br/>Replays traffic trajectories"]
    end
    
    EgoVehicle --> ReplayEgoPolicy
    TrafficVehicles --> ReplayTrafficPolicy
    Pedestrians --> ReplayTrafficPolicy
    Cyclists --> ReplayTrafficPolicy
```

**Reset Flow**

When `ScenarioEnv.reset()` is called:

1. `ScenarioDataManager` loads the scenario for the given seed
2. `ScenarioMapManager` creates map from `map_features`
3. `ScenarioTrafficManager` spawns objects from `tracks`
4. `ScenarioLightManager` creates traffic lights from `dynamic_map_states`
5. `VehicleAgentManager` creates the ego vehicle
6. Replay policies are assigned to replay recorded trajectories

**Step Flow**

During `ScenarioEnv.step()`:

1. Policies query scenario data for current timestep
2. `ReplayEgoCarPolicy` sets ego vehicle state from SDC track
3. `ReplayTrafficParticipantPolicy` sets traffic object states
4. `ScenarioLightManager` updates traffic light states
5. Physics simulation runs (minimal, as states are set directly)
6. Observations are collected and returned

Sources: [metadrive/envs/scenario_env.py:117-164](), [metadrive/policy/replay_policy.py:1-150]()

## Scenario Export and Recording

MetaDrive can export scenarios from its own simulations, enabling round-trip testing and data augmentation.

**Export Process**

The `export_scenarios()` method on any environment converts internal simulation state to `ScenarioDescription` format:

```python
env = MetaDriveEnv(config)
scenarios, done_info = env.export_scenarios(
    policy=lambda x: [0, 1],
    scenario_index=[0, 1, 2],
    verbose=True
)
```

The export captures:
- All object trajectories (position, heading, velocity)
- Traffic light states
- Map features
- Metadata (coordinate system, timesteps)

The exported scenarios can be saved using `save_dataset()` from [metadrive/scenario/utils.py:463-482]() and later loaded back into `ScenarioEnv` for deterministic replay.

See [Scenario Export and Recording](#10.4) for details on the export pipeline and validation.

Sources: [metadrive/scenario/utils.py:110-348](), [metadrive/scenario/utils.py:463-482](), [metadrive/tests/test_export_record_scenario/test_export_scenario.py:12-49]()

## Curriculum Learning

The Scenario System includes curriculum learning to progressively train agents on scenarios of increasing difficulty.

Key features:
- Scenarios are sorted by difficulty score (distance traveled × curvature + object count)
- Scenarios are divided into `curriculum_level` buckets
- Agents start with easiest scenarios and advance based on success rate
- See [Curriculum Learning](#10.3) for implementation details

Sources: [metadrive/manager/scenario_data_manager.py:113-151]()

## Usage Examples

### Basic Scenario Environment

```python
from metadrive.envs.scenario_env import ScenarioEnv
from metadrive.policy.replay_policy import ReplayEgoCarPolicy

env = ScenarioEnv({
    "agent_policy": ReplayEgoCarPolicy,  # Use replay policy for SDC
    "data_directory": "/path/to/scenarios",
    "num_scenarios": 10,
    "use_render": True
})

env.reset()
done = False
while not done:
    obs, reward, terminated, truncated, info = env.step([0, 0])
    done = terminated or truncated
env.close()
```

### Curriculum Learning Setup

```python
from metadrive.envs.scenario_env import ScenarioEnv

env = ScenarioEnv({
    "data_directory": "/path/to/scenarios",
    "num_scenarios": 100,
    "curriculum_level": 5,  # Split scenarios into 5 difficulty levels
    "episodes_to_evaluate_curriculum": 10,  # Evaluate after 10 episodes
    "target_success_rate": 0.8  # Advance when success rate is 80%
})

# Training loop (pseudocode)
for episode in range(1000):
    obs = env.reset()
    done = False
    while not done:
        action = your_agent(obs)
        obs, reward, terminated, truncated, info = env.step(action)
        done = terminated or truncated
        
    # The curriculum manager automatically tracks performance
    # and will adjust the difficulty level as needed
```

### Working with Multi-worker Training

For distributed training, MetaDrive provides worker-specific scenario handling:

```python
env = ScenarioEnv({
    "data_directory": "/path/to/scenarios",
    "num_scenarios": 100,
    "curriculum_level": 5,
    "worker_index": worker_id,  # Current worker's ID
    "num_workers": total_workers  # Total number of workers
})
```

Each worker will access a distinct subset of scenarios for more efficient training.

Sources: [metadrive/envs/scenario_env.py:464-474](), [metadrive/tests/test_component/test_curriculum_reset.py:107-156]()

## Conclusion

MetaDrive's scenario and curriculum learning systems provide a comprehensive framework for working with structured driving scenarios and implementing efficient training curricula. By organizing scenarios by difficulty and progressively exposing agents to more challenging situations, curriculum learning helps agents learn complex driving behaviors more effectively.

---

