<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · extra page SumoEnv Implementation · fetched 2026-12-07 -->

# SumoEnv Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/crossing.py](smartcross/envs/crossing.py)
- [smartcross/envs/sumo_env.py](smartcross/envs/sumo_env.py)
- [smartcross/envs/sumo_wj3_default_config.yaml](smartcross/envs/sumo_wj3_default_config.yaml)
- [smartcross/envs/tests/test_sumo_env.py](smartcross/envs/tests/test_sumo_env.py)
- [smartcross/utils/config_utils.py](smartcross/utils/config_utils.py)

</details>



## Purpose and Scope

This document provides a detailed technical reference for the `SumoEnv` class, which is the primary environment wrapper for SUMO (Simulation of Urban MObility) simulations in DI-smartcross. The `SumoEnv` class bridges SUMO's traffic simulation capabilities with the reinforcement learning interface required by DI-engine.

**Scope:**
- Class structure and initialization
- Lifecycle management (reset, step, close)
- SUMO simulator interaction via TraCI
- Integration with modular components (observation, action, reward runners)
- Episode execution flow and simulation stepping

**Related pages:**
- For specific SUMO environments (WJ3, Arterial7), see [2.1.2](#2.1.2) and [2.1.3](#2.1.3)
- For observation collection details, see [2.4](#2.4)
- For action processing details, see [2.5](#2.5)
- For reward calculation details, see [2.6](#2.6)
- For Crossing management, see [2.3](#2.3)

## Class Overview

The `SumoEnv` class [smartcross/envs/sumo_env.py:22-191]() is registered in the DI-engine environment registry as `'sumo_env'` and inherits from `BaseEnv`. It orchestrates all aspects of a SUMO-based traffic simulation environment.

### Class Diagram

```mermaid
classDiagram
    class BaseEnv {
        <<interface>>
        +reset() Any
        +step(action) BaseEnvTimestep
        +close() None
        +seed(seed, dynamic_seed) None
    }
    
    class SumoEnv {
        -_cfg: Dict
        -_sumocfg_path: str
        -_launch_env_flag: bool
        -_crosses: Dict
        -_vehicle_info_dict: Dict
        -_obs_runner: SumoObsRunner
        -_action_runner: SumoActionRunner
        -_reward_runner: SumoRewardRunner
        -_observation_space: gym.Space
        -_action_space: gym.Space
        -_reward_space: gym.Space
        +__init__(cfg)
        +reset() Any
        +step(action) BaseEnvTimestep
        +close() None
        -_launch_env(gui) None
        -_simulate(action) None
        -_set_route_flow(route_flow) None
        +observation_space
        +action_space
        +reward_space
        +vehicle_info
        +crosses
        +duration
    }
    
    class SumoObsRunner {
        +reset() None
        +get() Any
        +space: gym.Space
    }
    
    class SumoActionRunner {
        +reset() None
        +get(action) Dict
        +space: gym.Space
    }
    
    class SumoRewardRunner {
        +reset() None
        +get() float
    }
    
    class Crossing {
        -_id: str
        -_env: BaseEnv
        +update_timestep() None
        +set_phase(phase_id, duration) None
        +get_onehot_phase() List
        +get_lane_queue_len() Dict
        +phase_num
        +lane_num
    }
    
    BaseEnv <|-- SumoEnv
    SumoEnv *-- SumoObsRunner
    SumoEnv *-- SumoActionRunner
    SumoEnv *-- SumoRewardRunner
    SumoEnv *-- Crossing
```

Sources: [smartcross/envs/sumo_env.py:22-191]()

## Initialization

### Configuration Loading

The `__init__` method [smartcross/envs/sumo_env.py:25-53]() accepts a configuration dictionary and initializes all environment components.

**Key initialization steps:**

| Step | Component | Purpose |
|------|-----------|---------|
| 1 | SUMO configuration | Parse `.sumocfg` file and extract input paths |
| 2 | Environment parameters | Set GUI mode, dynamic flow, TLS list, episode length, phase durations |
| 3 | Initial SUMO launch | Launch simulator briefly to initialize spaces |
| 4 | Crossing objects | Create `Crossing` instance for each traffic light |
| 5 | Component runners | Initialize observation, action, and reward runners |
| 6 | Gym spaces | Define observation, action, and reward spaces |

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant SumoEnv
    participant ConfigUtils as "get_sumocfg_inputs"
    participant SUMO as "traci/SUMO"
    participant Crossing
    participant Runners as "Obs/Action/Reward Runners"
    
    User->>SumoEnv: __init__(cfg)
    SumoEnv->>SumoEnv: Store configuration
    SumoEnv->>ConfigUtils: get_sumocfg_inputs(sumocfg_path)
    ConfigUtils-->>SumoEnv: SUMO input files
    
    SumoEnv->>SumoEnv: _launch_env(gui=False)
    SumoEnv->>SUMO: traci.start(sumo_cmd)
    SUMO-->>SumoEnv: Simulator ready
    
    loop For each traffic light
        SumoEnv->>Crossing: Crossing(tl_id, env)
        Crossing->>SUMO: Query lanes, phases via traci
        SUMO-->>Crossing: Traffic light metadata
    end
    
    SumoEnv->>Runners: Create Obs/Action/Reward runners
    Runners-->>SumoEnv: Component spaces
    
    SumoEnv->>SumoEnv: close()
    SumoEnv->>SUMO: traci.close()
    
    SumoEnv-->>User: Environment ready
```

Sources: [smartcross/envs/sumo_env.py:25-53](), [smartcross/utils/config_utils.py:41-58]()

### Configuration Parameters

The environment accepts the following configuration parameters [smartcross/envs/sumo_wj3_default_config.yaml:1-24]():

```yaml
env:
  sumocfg_path: 'sumo_wj3/rl_wj.sumocfg'  # Path to .sumocfg file
  gui: False                               # Enable SUMO-GUI visualization
  max_episode_steps: 1500                  # Maximum timesteps per episode
  green_duration: 10                       # Green phase duration (seconds)
  yellow_duration: 3                       # Yellow phase duration (seconds)
  tls: ['ftddj_wjj', 'ftddj_frj', ...]   # Traffic light IDs to control
  dynamic_flow: False                      # Enable dynamic traffic flow
  flow_range: [300, 500]                  # Range for dynamic flow (if enabled)
  obs: {...}                              # Observation configuration
  action: {...}                           # Action configuration
  reward: {...}                           # Reward configuration
```

Sources: [smartcross/envs/sumo_env.py:25-53](), [smartcross/envs/sumo_wj3_default_config.yaml:1-24]()

## SUMO Simulator Management

### Launching SUMO

The `_launch_env` method [smartcross/envs/sumo_env.py:54-79]() handles starting the SUMO simulator process.

**Process:**

```mermaid
flowchart TD
    Start["_launch_env(gui)"]
    CheckSUMO{"SUMO_HOME<br/>environment<br/>variable set?"}
    Exit["sys.exit('declare SUMO_HOME')"]
    SelectBinary{"gui parameter"}
    CmdBinary["sumoBinary = checkBinary('sumo')"]
    GuiBinary["sumoBinary = checkBinary('sumo-gui')"]
    BuildCmd["Build sumo_cmd array:<br/>- Binary path<br/>- Input files from sumocfg<br/>- --no-warnings<br/>- --no-step-log"]
    StartTraCI["traci.start(sumo_cmd, label)"]
    SetFlag["_launch_env_flag = True"]
    End["Return"]
    
    Start --> CheckSUMO
    CheckSUMO -->|No| Exit
    CheckSUMO -->|Yes| SelectBinary
    SelectBinary -->|False| CmdBinary
    SelectBinary -->|True| GuiBinary
    CmdBinary --> BuildCmd
    GuiBinary --> BuildCmd
    BuildCmd --> StartTraCI
    StartTraCI --> SetFlag
    SetFlag --> End
```

**Command line construction** [smartcross/envs/sumo_env.py:72-78]():
- Uses `checkBinary` to find SUMO executable
- Adds all input files from `.sumocfg` (network, routes, additional files)
- Suppresses warnings and step logs for cleaner output
- Uses labeled TraCI connection for multi-instance support

Sources: [smartcross/envs/sumo_env.py:54-79]()

### TraCI Communication

The environment communicates with SUMO exclusively through TraCI (Traffic Control Interface), which is imported at the module level [smartcross/envs/sumo_env.py:9](). Key TraCI operations:

| Operation | Location | Purpose |
|-----------|----------|---------|
| `traci.start()` | [smartcross/envs/sumo_env.py:78]() | Launch SUMO process |
| `traci.simulationStep()` | [smartcross/envs/sumo_env.py:87,93]() | Advance simulation by timesteps |
| `traci.close()` | [smartcross/envs/sumo_env.py:153]() | Terminate SUMO process |
| `traci.trafficlight.*` | [smartcross/envs/crossing.py:14-54]() | Query/control traffic lights |
| `traci.lane.*` | [smartcross/envs/crossing.py:42,96,103]() | Query lane-level metrics |
| `traci.vehicle.*` | [smartcross/envs/crossing.py:72,114,127]() | Query vehicle information |

Sources: [smartcross/envs/sumo_env.py:9,78,87,93,153](), [smartcross/envs/crossing.py:14-54]()

## Episode Lifecycle

### Reset Method

The `reset` method [smartcross/envs/sumo_env.py:106-124]() initializes a new episode:

```mermaid
flowchart TD
    Start["reset()"]
    ResetState["Reset state variables:<br/>- _current_steps = 0<br/>- _total_reward = 0<br/>- _last_action = None"]
    CheckDynamic{"dynamic_flow<br/>enabled?"}
    SelectFlow["Select random flow<br/>from flow_range"]
    SetFlow["_set_route_flow(route_flow)"]
    ClearState["Clear dictionaries:<br/>- _crosses<br/>- _vehicle_info_dict"]
    ResetRunners["Reset runners:<br/>- _action_runner.reset()<br/>- _obs_runner.reset()<br/>- _reward_runner.reset()"]
    CheckLaunched{"_launch_env_flag<br/>True?"}
    CloseSUMO["close()"]
    LaunchNew["_launch_env(_gui)"]
    CreateCrossings["For each tl in cfg.tls:<br/>- Create Crossing(tl, env)<br/>- crossing.update_timestep()"]
    GetObs["obs = _obs_runner.get()"]
    Return["return obs"]
    
    Start --> ResetState
    ResetState --> CheckDynamic
    CheckDynamic -->|Yes| SelectFlow
    CheckDynamic -->|No| ClearState
    SelectFlow --> SetFlow
    SetFlow --> ClearState
    ClearState --> ResetRunners
    ResetRunners --> CheckLaunched
    CheckLaunched -->|Yes| CloseSUMO
    CheckLaunched -->|No| LaunchNew
    CloseSUMO --> LaunchNew
    LaunchNew --> CreateCrossings
    CreateCrossings --> GetObs
    GetObs --> Return
```

**Dynamic flow support** [smartcross/envs/sumo_env.py:110-112](): When enabled, each reset randomly selects a traffic flow level from the configured range, allowing the agent to train on varying traffic conditions.

Sources: [smartcross/envs/sumo_env.py:106-124]()

### Step Method

The `step` method [smartcross/envs/sumo_env.py:126-140]() executes one environment timestep:

**Method signature:**
```python
def step(self, action: Any) -> BaseEnvTimestep
```

**Execution sequence:**

```mermaid
sequenceDiagram
    participant Agent
    participant SumoEnv
    participant ActionRunner
    participant Simulate as "_simulate"
    participant SUMO as "traci"
    participant Crossings
    participant ObsRunner
    participant RewardRunner
    
    Agent->>SumoEnv: step(action)
    
    SumoEnv->>ActionRunner: get(action)
    ActionRunner-->>SumoEnv: action_per_tl<br/>(dict with yellow/green phases)
    
    SumoEnv->>Simulate: _simulate(action_per_tl)
    
    Note over Simulate,SUMO: Yellow Phase
    loop For each traffic light
        Simulate->>Crossings: set_phase(yellow_phase, yellow_duration)
        Crossings->>SUMO: traci.trafficlight.setPhase()
        Crossings->>SUMO: traci.trafficlight.setPhaseDuration()
    end
    Simulate->>SUMO: traci.simulationStep(current_steps + yellow_duration)
    
    Note over Simulate,SUMO: Green Phase
    loop For each traffic light
        Simulate->>Crossings: set_phase(green_phase, yellow_duration + green_duration + 1)
        Crossings->>SUMO: traci.trafficlight.setPhase()
        Crossings->>SUMO: traci.trafficlight.setPhaseDuration()
    end
    Simulate->>SUMO: traci.simulationStep(current_steps + green_duration)
    
    Simulate-->>SumoEnv: Simulation complete
    
    loop For each crossing
        SumoEnv->>Crossings: update_timestep()
        Crossings->>SUMO: Query vehicle data
    end
    
    SumoEnv->>ObsRunner: get()
    ObsRunner-->>SumoEnv: obs
    
    SumoEnv->>RewardRunner: get()
    RewardRunner-->>SumoEnv: reward
    
    SumoEnv->>SumoEnv: Check done condition<br/>(current_steps > max_episode_steps)
    
    alt Episode done
        SumoEnv->>SumoEnv: info['final_eval_reward'] = total_reward
        SumoEnv->>SumoEnv: close()
    end
    
    SumoEnv-->>Agent: BaseEnvTimestep(obs, reward, done, info)
```

Sources: [smartcross/envs/sumo_env.py:126-140]()

### Simulation Method

The `_simulate` method [smartcross/envs/sumo_env.py:81-93]() handles the two-phase traffic light control:

**Phase 1 - Yellow transition** [smartcross/envs/sumo_env.py:82-87]():
1. Set yellow phase for all traffic lights
2. Advance simulation by `yellow_duration` timesteps
3. Call `traci.simulationStep()` once

**Phase 2 - Green operation** [smartcross/envs/sumo_env.py:89-93]():
1. Set green phase for all traffic lights
2. Advance simulation by `green_duration` timesteps
3. Call `traci.simulationStep()` once

This ensures proper transition phases between different green phases, preventing unsafe traffic light changes.

Sources: [smartcross/envs/sumo_env.py:81-93]()

### Close Method

The `close` method [smartcross/envs/sumo_env.py:147-153]() safely terminates the SUMO process:

```python
def close(self) -> None:
    if self._launch_env_flag:
        self._launch_env_flag = False
        traci.close()
```

The method checks the `_launch_env_flag` before closing to avoid errors if SUMO is not running.

Sources: [smartcross/envs/sumo_env.py:147-153]()

## Component Integration

### Runner Architecture

`SumoEnv` delegates observation collection, action processing, and reward calculation to specialized runner components:

```mermaid
graph TB
    SumoEnv["SumoEnv"]
    ObsRunner["SumoObsRunner<br/>(_obs_runner)"]
    ActionRunner["SumoActionRunner<br/>(_action_runner)"]
    RewardRunner["SumoRewardRunner<br/>(_reward_runner)"]
    Crossings["Dict of Crossing objects<br/>(_crosses)"]
    VehicleInfo["Vehicle info dict<br/>(_vehicle_info_dict)"]
    
    subgraph "Initialization"
        Init1["Create runners in __init__"]
        Init2["Runners query Crossings<br/>for space definitions"]
        Init3["Store spaces as properties"]
    end
    
    subgraph "Reset Flow"
        Reset1["call reset() on all runners"]
        Reset2["Runners clear internal state"]
    end
    
    subgraph "Step Flow"
        Step1["ActionRunner.get(action)<br/>→ action_per_tl"]
        Step2["Execute _simulate(action_per_tl)"]
        Step3["Update all crossings"]
        Step4["ObsRunner.get() → obs"]
        Step5["RewardRunner.get() → reward"]
    end
    
    SumoEnv --> ObsRunner
    SumoEnv --> ActionRunner
    SumoEnv --> RewardRunner
    
    ObsRunner --> Crossings
    ActionRunner --> Crossings
    RewardRunner --> Crossings
    
    Crossings --> VehicleInfo
    
    Init1 -.-> Init2 -.-> Init3
    Reset1 -.-> Reset2
    Step1 -.-> Step2 -.-> Step3 -.-> Step4 -.-> Step5
```

Sources: [smartcross/envs/sumo_env.py:46-48]()

### Component Creation

Runners are instantiated during `__init__` [smartcross/envs/sumo_env.py:46-48]():

```python
self._obs_runner = SumoObsRunner(self, cfg.obs)
self._action_runner = SumoActionRunner(self, cfg.action)
self._reward_runner = SumoRewardRunner(self, cfg.reward)
```

Each runner:
- Receives reference to the `SumoEnv` instance
- Receives its own configuration sub-dictionary
- Accesses `Crossing` objects through `env.crosses` property
- Defines its own gym space

### Space Properties

The environment exposes three gym spaces as properties [smartcross/envs/sumo_env.py:169-178]():

```python
@property
def observation_space(self) -> gym.spaces.Space:
    return self._observation_space

@property
def action_space(self) -> gym.spaces.Space:
    return self._action_space

@property
def reward_space(self) -> gym.spaces.Space:
    return self._reward_space
```

These spaces are determined by the runners during initialization [smartcross/envs/sumo_env.py:50-52]():
- `_observation_space` from `_obs_runner.space`
- `_action_space` from `_action_runner.space`
- `_reward_space` is always `Box(low=-inf, high=0, shape=(1,))`

Sources: [smartcross/envs/sumo_env.py:50-52,169-178]()

## Crossing Management

### Crossing Dictionary

The environment maintains a dictionary mapping traffic light IDs to `Crossing` objects [smartcross/envs/sumo_env.py:39,45,122]():

```python
self._crosses = {}  # Initialized in __init__

# Created during reset for each traffic light
for tl in self._cfg.tls:
    self._crosses[tl] = Crossing(tl, self)
    self._crosses[tl].update_timestep()
```

### Vehicle Information Tracking

The environment maintains a shared vehicle information dictionary [smartcross/envs/sumo_env.py:40,114]():

```python
self._vehicle_info_dict = {}
```

This dictionary is accessed by `Crossing` objects to track vehicle-specific metrics across timesteps (wait time, delay time, etc.). See [2.3](#2.3) for details on how `Crossing` uses this information.

### Environment Properties

The environment exposes several read-only properties for component access:

```python
@property
def vehicle_info(self) -> Dict[str, Dict]:
    return self._vehicle_info_dict

@property
def crosses(self) -> Dict[int, Crossing]:
    return self._crosses

@property
def duration(self) -> Tuple[float]:
    return self._green_duration, self._yellow_duration
```

Sources: [smartcross/envs/sumo_env.py:181-191]()

## Dynamic Traffic Flow

### Flow Randomization

When `dynamic_flow` is enabled [smartcross/envs/sumo_env.py:30-32](), the environment can vary traffic volume between episodes:

```python
self._dynamic_flow = cfg.get('dynamic_flow', False)
if self._dynamic_flow:
    self._flow_range = cfg.flow_range  # e.g., [300, 500]
```

### Route File Selection

The `_set_route_flow` method [smartcross/envs/sumo_env.py:95-104]() changes the route file based on flow level:

1. Extract parent directory of current route file
2. Navigate to flow-specific subdirectory (e.g., `300/`, `400/`, `500/`)
3. Randomly select one `.xml` route file from that directory
4. Update `self._sumo_inputs['route-files']` path

This allows training on multiple traffic patterns without creating separate environment configurations.

Sources: [smartcross/envs/sumo_env.py:30-32,95-104,110-112]()

## Complete Episode Flow

### Full Execution Diagram

```mermaid
stateDiagram-v2
    [*] --> Initialization: SumoEnv(cfg)
    
    Initialization --> Configured: Parse cfg, create runners,<br/>define spaces
    
    Configured --> Ready: reset()
    
    state Ready {
        [*] --> LaunchSUMO: _launch_env(gui)
        LaunchSUMO --> CreateCrossings: For each tl in cfg.tls
        CreateCrossings --> GetInitialObs: _obs_runner.get()
        GetInitialObs --> [*]
    }
    
    Ready --> Stepping: Return initial obs
    
    state Stepping {
        [*] --> ProcessAction: _action_runner.get(action)
        ProcessAction --> YellowPhase: Set yellow phases
        YellowPhase --> SimulateYellow: simulationStep(yellow_duration)
        SimulateYellow --> GreenPhase: Set green phases
        GreenPhase --> SimulateGreen: simulationStep(green_duration)
        SimulateGreen --> UpdateCrossings: For each cross.update_timestep()
        UpdateCrossings --> CollectObs: _obs_runner.get()
        CollectObs --> CalculateReward: _reward_runner.get()
        CalculateReward --> CheckDone: current_steps > max_episode_steps?
        CheckDone --> [*]: Return timestep
    }
    
    Stepping --> Stepping: done=False
    Stepping --> Terminated: done=True
    
    Terminated --> Ready: reset()
    Terminated --> [*]: close()
```

Sources: [smartcross/envs/sumo_env.py:22-191]()

## Testing

### Test Implementation

The test suite [smartcross/envs/tests/test_sumo_env.py:19-37]() validates basic environment functionality:

```python
@pytest.mark.envtest
class TestSumoEnv:
    def test_naive(self, setup_config):
        env = SumoEnv(setup_config)
        obs = env.reset()
        assert len(obs) == env.observation_space.shape[0]
        
        for i in range(10):
            action = self.get_random_action(env.action_space)
            timestep = env.step(action)
            print('step {} with action {}'.format(i, action))
        
        env.close()
```

The test verifies:
- Environment initialization from configuration
- Observation shape matches observation space
- Multiple step executions with random actions
- Proper cleanup via `close()`

Sources: [smartcross/envs/tests/test_sumo_env.py:19-37]()

## Summary

The `SumoEnv` class provides a complete RL environment wrapper for SUMO simulations with the following key features:

| Feature | Implementation |
|---------|---------------|
| **Lifecycle Management** | Automatic SUMO launch, reset, and cleanup |
| **Modular Components** | Separate runners for observation, action, and reward |
| **Traffic Light Control** | Two-phase (yellow/green) execution via Crossing objects |
| **Dynamic Traffic** | Optional flow randomization across episodes |
| **Multi-agent Support** | Multiple traffic lights controlled simultaneously |
| **TraCI Integration** | All simulator communication through labeled TraCI connection |
| **Gym Compatibility** | Standard `reset()`/`step()` interface with defined spaces |

Sources: [smartcross/envs/sumo_env.py:22-191]()

---

