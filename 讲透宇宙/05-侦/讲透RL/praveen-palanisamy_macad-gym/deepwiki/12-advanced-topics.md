<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 12 Advanced Topics · fetched 2026-12-07 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macad_gym/carla/multi_env.py](src/macad_gym/carla/multi_env.py)
- [src/macad_gym/core/sensors/hud.py](src/macad_gym/core/sensors/hud.py)

</details>



This page documents advanced features and optimization techniques for production deployments and research experiments with MACAD-Gym. Topics include multi-GPU configuration for distributed training, synchronous simulation modes for deterministic experiments, error handling strategies for robust long-running training sessions, and integration patterns with popular RL frameworks.

For basic environment usage, see [Quick Start Tutorial](#2.2). For environment configuration options, see [Configuration System](#4). For integration code examples, refer to the MACAD-Agents repository.

---

## Multi-GPU Support

MACAD-Gym supports multi-GPU configurations to enable parallel training of multiple agents across different GPU devices. The system automatically detects available GPUs and distributes CARLA server instances accordingly.

### GPU Selection and Load Balancing

When `render=False` in environment configuration, MACAD-Gym attempts to launch CARLA servers in headless mode across available GPUs using load-based selection:

```mermaid
graph TB
    InitServer["_init_server()"]
    CheckRender{"render == False"}
    GetGPUs["GPUtil.getGPUs()"]
    CheckGPUs{"gpus available?"}
    SelectGPU["Select GPU with<br/>minimum load"]
    CheckVglrun{"vglrun available?"}
    VglrunMode["Launch with vglrun<br/>DISPLAY=:8 vglrun -d :7.GPU_ID"]
    HeadlessMode["Launch with -RenderOffScreen"]
    FallbackMode["Fallback: Single GPU<br/>windowed mode"]
    ServerProc["CARLA Server Process"]
    
    InitServer --> CheckRender
    CheckRender -->|False| GetGPUs
    CheckRender -->|True| FallbackMode
    GetGPUs --> CheckGPUs
    CheckGPUs -->|Yes| SelectGPU
    CheckGPUs -->|No| FallbackMode
    SelectGPU --> CheckVglrun
    CheckVglrun -->|Yes| VglrunMode
    CheckVglrun -->|No| HeadlessMode
    VglrunMode --> ServerProc
    HeadlessMode --> ServerProc
    FallbackMode --> ServerProc
```

**Sources:** [src/macad_gym/carla/multi_env.py:454-537]()

### VirtualGL Configuration

The `vglrun` utility enables hardware-accelerated OpenGL rendering on multi-GPU systems without display servers. When available, MACAD-Gym uses the following command structure:

```bash
DISPLAY=:8 vglrun -d :7.{gpu_index} {CARLA_BINARY} -benchmark -fps=20 \
  -carla-server -world-port={port} -carla-streaming-port=0
```

The `-d :7.{gpu_index}` parameter directs rendering to a specific GPU. The system iterates through available GPUs and selects the one with lowest current load [src/macad_gym/carla/multi_env.py:477-480]():

```python
min_index = random.randint(0, len(gpus) - 1)
for i, gpu in enumerate(gpus):
    if gpu.load < gpus[min_index].load:
        min_index = i
```

### Headless Mode

For CARLA 0.9.12+, when `vglrun` is unavailable, the system uses the `-RenderOffScreen` flag for headless operation [src/macad_gym/carla/multi_env.py:504-523]():

```python
self._server_process = subprocess.Popen(
    ('"{}" -RenderOffScreen -benchmark -fps=20 -carla-server'
     ' -world-port={} -carla-streaming-port=0'.format(
         SERVER_BINARY, self._server_port,
     )),
    shell=True,
    preexec_fn=None if IS_WINDOWS_PLATFORM else os.setsid,
    stdout=open(log_file, "w"),
)
```

### Server Process Management

Each CARLA server instance is tracked in the global `live_carla_processes` set for cleanup on exit [src/macad_gym/carla/multi_env.py:212-235]():

| Function | Purpose | Line Reference |
|----------|---------|----------------|
| `cleanup()` | Kills all tracked CARLA processes | 215-225 |
| `termination_cleanup()` | Signal handler for SIGTERM/SIGINT | 228-230 |
| `atexit.register(cleanup)` | Ensures cleanup on Python exit | 235 |

**Sources:** [src/macad_gym/carla/multi_env.py:212-235](), [src/macad_gym/carla/multi_env.py:467-537]()

---

## Synchronous vs Asynchronous Mode

CARLA simulator operates in two distinct modes that affect determinism, reproducibility, and performance characteristics.

### Configuration Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `sync_server` | bool | True | Enable synchronous simulation mode |
| `fixed_delta_seconds` | float | 0.05 | Fixed time step between frames (20 FPS) |

Set in environment config [src/macad_gym/carla/multi_env.py:106-107]():

```python
"sync_server": True,
"fixed_delta_seconds": 0.05,
```

### Synchronous Mode Architecture

In synchronous mode, the simulation advances only when explicitly ticked by the client, ensuring deterministic physics and reproducible experiments:

```mermaid
sequenceDiagram
    participant Agent
    participant MultiCarlaEnv
    participant CARLAServer
    participant PhysicsEngine
    
    Agent->>MultiCarlaEnv: step(action_dict)
    MultiCarlaEnv->>CARLAServer: apply_control(actor, action)
    MultiCarlaEnv->>CARLAServer: world.tick()
    Note over CARLAServer,PhysicsEngine: Simulation advances<br/>fixed_delta_seconds
    PhysicsEngine->>CARLAServer: Physics update complete
    CARLAServer->>MultiCarlaEnv: Sensor callbacks fire
    MultiCarlaEnv->>MultiCarlaEnv: Process observations
    MultiCarlaEnv->>Agent: return obs, reward, done, info
```

The `world.tick()` call blocks until the simulation completes the next frame [src/macad_gym/carla/multi_env.py:1297-1300]():

```python
if self._sync_server:
    self.world.tick()
```

### World Settings Application

During server initialization, synchronous mode settings are applied to the CARLA world [src/macad_gym/carla/multi_env.py:595-604]():

```python
world_settings = self.world.get_settings()
world_settings.synchronous_mode = self._sync_server
if self._sync_server:
    # Set fixed_delta_seconds for reliable physics between sim steps
    world_settings.fixed_delta_seconds = self._fixed_delta_seconds
self.world.apply_settings(world_settings)
```

The TrafficManager is also configured to match the synchronous mode [src/macad_gym/carla/multi_env.py:609]():

```python
self._traffic_manager.set_synchronous_mode(self._sync_server)
```

### Mode Comparison

| Aspect | Synchronous Mode | Asynchronous Mode |
|--------|------------------|-------------------|
| **Determinism** | Fully deterministic with fixed seed | Non-deterministic |
| **Reproducibility** | Experiments exactly reproducible | Results vary between runs |
| **Performance** | Limited by `fixed_delta_seconds` | Runs at maximum hardware speed |
| **Use Case** | Research, benchmarking, debugging | Fast prototyping, visualization |
| **Physics Stability** | Guaranteed stable time steps | Variable time steps |

### Sensor Synchronization

In synchronous mode, sensor callbacks fire only after `world.tick()` completes. The environment waits for camera data before proceeding [src/macad_gym/carla/multi_env.py:718-722]():

```python
while cam.callback_count == 0:
    if self._sync_server:
        self.world.tick()
```

**Sources:** [src/macad_gym/carla/multi_env.py:106-107](), [src/macad_gym/carla/multi_env.py:595-610](), [src/macad_gym/carla/multi_env.py:1297-1300](), [src/macad_gym/carla/multi_env.py:718-722]()

---

## Error Handling and Recovery

MACAD-Gym implements multi-level error handling to maintain stability during long training runs. The system distinguishes between recoverable errors (soft reset) and fatal errors (hard reset with server restart).

### Retry Configuration

The `RETRIES_ON_ERROR` constant defines retry attempts before failure [src/macad_gym/carla/multi_env.py:169]():

```python
RETRIES_ON_ERROR = 2
```

### Reset Strategy Flow

```mermaid
graph TD
    Reset["reset()"]
    LoadScenario["_load_scenario()"]
    CheckServer{"Server process<br/>exists?"}
    InitServer["_init_server()"]
    SoftReset["_reset(clean_world=False)"]
    HardReset["_reset(clean_world=True)"]
    TryCatch["try/except block"]
    Success["Return observations"]
    IncrementRetry["Increment retry counter"]
    CheckRetries{"retry < RETRIES_ON_ERROR?"}
    ClearState["_clear_server_state()"]
    RaiseError["Raise exception"]
    
    Reset --> LoadScenario
    LoadScenario --> CheckServer
    CheckServer -->|No| InitServer
    CheckServer -->|Yes| HardReset
    InitServer --> SoftReset
    SoftReset --> TryCatch
    HardReset --> TryCatch
    TryCatch -->|Success| Success
    TryCatch -->|Error| IncrementRetry
    IncrementRetry --> CheckRetries
    CheckRetries -->|Yes| ClearState
    CheckRetries -->|No| RaiseError
    ClearState --> InitServer
```

The reset implementation uses a retry loop [src/macad_gym/carla/multi_env.py:692-704]():

```python
for retry in range(RETRIES_ON_ERROR):
    try:
        if not self._server_process:
            self._init_server()
            self._reset(clean_world=False)
        else:
            self._reset()
        break
    except Exception as e:
        print("Error during reset: {}".format(traceback.format_exc()))
        print("reset(): Retry #: {}/{}".format(retry + 1, RETRIES_ON_ERROR))
        self._clear_server_state()
        raise e
```

### Actor Spawn Error Handling

Actor spawning includes retry logic and fallback behavior [src/macad_gym/carla/multi_env.py:834-854]():

```python
vehicle = None
for retry in range(RETRIES_ON_ERROR):
    vehicle = self.world.try_spawn_actor(blueprint, transform)
    if self._sync_server:
        self.world.tick()
    if vehicle is not None and vehicle.get_location().z > 0.0:
        # Register with traffic manager
        if actor_type == "pedestrian":
            pass
        else:
            vehicle.set_autopilot(False, self._traffic_manager.get_port())
        break
    print("spawn_actor: Retry#:{}/{}".format(retry + 1, RETRIES_ON_ERROR))
if vehicle is None:
    # Request spawn one last time, possibly raising error
    vehicle = self.world.spawn_actor(blueprint, transform)
```

The spawn validation checks:
1. Actor successfully created (`vehicle is not None`)
2. Actor has valid position (`vehicle.get_location().z > 0.0`)
3. If spawn fails after retries, raises `RuntimeError` caught by `_reset()` [src/macad_gym/carla/multi_env.py:908-915]()

### Cleanup Mechanisms

| Method | Purpose | Cleans |
|--------|---------|--------|
| `_clean_world()` | Destroys all actors in environment | Collision sensors, lane sensors, vehicles, NPCs, pedestrians |
| `_clear_server_state()` | Terminates CARLA server process | Client connection, server subprocess, port allocation |
| `cleanup()` | Global cleanup on exit | All tracked CARLA processes |

#### _clean_world Implementation

Systematic actor destruction [src/macad_gym/carla/multi_env.py:629-659]():

```python
def _clean_world(self):
    for colli in self._collisions.values():
        if colli.sensor.is_alive:
            colli.sensor.destroy()
    for lane in self._lane_invasions.values():
        if lane.sensor.is_alive:
            lane.sensor.destroy()
    for actor in self._actors.values():
        if actor.is_alive:
            actor.destroy()
    for npc in self._npc_vehicles:
        npc.destroy()
    for npc in zip(*self._npc_pedestrians):
        npc[1].stop()  # stop controller
        npc[0].destroy()  # kill entity
```

#### _clear_server_state Implementation

Process termination with platform-specific handling [src/macad_gym/carla/multi_env.py:661-681]():

```python
def _clear_server_state(self):
    if self._client:
        self._client = None
    if self._server_process:
        if IS_WINDOWS_PLATFORM:
            subprocess.call(
                ["taskkill", "/F", "/T", "/PID", str(self._server_process.pid)]
            )
            live_carla_processes.remove(self._server_process.pid)
        else:
            pgid = os.getpgid(self._server_process.pid)
            os.killpg(pgid, signal.SIGKILL)
            live_carla_processes.remove(pgid)
        self._server_port = None
        self._server_process = None
```

### Step Error Handling

The `step()` method catches exceptions and triggers cleanup [src/macad_gym/carla/multi_env.py:1186-1190]():

```python
except Exception:
    print("Error during step, terminating episode early.", traceback.format_exc())
    self._clear_server_state()
```

**Sources:** [src/macad_gym/carla/multi_env.py:169](), [src/macad_gym/carla/multi_env.py:692-704](), [src/macad_gym/carla/multi_env.py:629-681](), [src/macad_gym/carla/multi_env.py:834-854](), [src/macad_gym/carla/multi_env.py:908-915]()

---

## Integration with RL Frameworks

MACAD-Gym is designed for compatibility with major reinforcement learning frameworks through standard interfaces and optional framework-specific features.

### Multi-Agent Environment Interface

MACAD-Gym implements multiple base classes to support different frameworks [src/macad_gym/carla/multi_env.py:237-244]():

```python
MultiAgentEnvBases = [MultiActorEnv]
try:
    from ray.rllib.env import MultiAgentEnv
    MultiAgentEnvBases.append(MultiAgentEnv)
except ImportError:
    logger.warning("\n Disabling RLlib support.", exc_info=True)

class MultiCarlaEnv(*MultiAgentEnvBases):
```

This creates a class hierarchy that inherits from both `MultiActorEnv` (MACAD-Gym's base) and `ray.rllib.env.MultiAgentEnv` when Ray is available.

### Framework Compatibility Architecture

```mermaid
graph TB
    subgraph "RL Framework Layer"
        RayRLlib["Ray RLlib<br/>PPO, A3C, IMPALA"]
        PyTorch["PyTorch<br/>Custom Agents"]
        TensorFlow["TensorFlow<br/>Custom Agents"]
        StableBaselines["Stable-Baselines3"]
    end
    
    subgraph "MACAD-Gym Interface"
        MultiCarlaEnv["MultiCarlaEnv"]
        MultiActorEnv["MultiActorEnv"]
        RLlibMultiAgentEnv["ray.rllib.env.MultiAgentEnv"]
    end
    
    subgraph "Action/Observation Contracts"
        ActionSpace["action_space: Dict[str, Space]"]
        ObsSpace["observation_space: Dict[str, Space]"]
        StepAPI["step(action_dict) -> obs_dict,<br/>reward_dict, done_dict, info_dict"]
        ResetAPI["reset() -> obs_dict"]
    end
    
    RayRLlib --> MultiCarlaEnv
    PyTorch --> MultiCarlaEnv
    TensorFlow --> MultiCarlaEnv
    StableBaselines --> MultiCarlaEnv
    
    MultiCarlaEnv --> MultiActorEnv
    MultiCarlaEnv --> RLlibMultiAgentEnv
    
    MultiCarlaEnv --> ActionSpace
    MultiCarlaEnv --> ObsSpace
    MultiCarlaEnv --> StepAPI
    MultiCarlaEnv --> ResetAPI
```

### Action and Observation Space Definitions

MACAD-Gym uses Gym's `Dict` spaces for multi-agent coordination [src/macad_gym/carla/multi_env.py:356-401]():

**Action Space:**
```python
if self._discrete_actions:
    self.action_space = Dict({
        actor_id: Discrete(len(DISCRETE_ACTIONS))
        for actor_id in self._actor_configs.keys()
    })
else:
    self.action_space = Dict({
        actor_id: Box(-1.0, 1.0, shape=(2,))
        for actor_id in self._actor_configs.keys()
    })
```

**Observation Space:**
```python
if self._env_config["send_measurements"]:
    self.observation_space = Dict({
        actor_id: Tuple([
            self._image_space,                      # image
            Discrete(len(COMMANDS_ENUM)),           # next_command
            Box(-128.0, 128.0, shape=(2,)),        # forward_speed, dist to goal
        ])
        for actor_id in self._actor_configs.keys()
    })
else:
    self.observation_space = Dict({
        actor_id: self._image_space 
        for actor_id in self._actor_configs.keys()
    })
```

### Step API Contract

The `step()` method returns dictionaries keyed by actor ID [src/macad_gym/carla/multi_env.py:1102-1185]():

```python
def step(self, action_dict):
    """
    Args:
        action_dict (dict): Actions to be executed for each actor. 
            Keys are agent_id strings, values are corresponding actions.

    Returns:
        obs (dict): Observations for each actor.
        rewards (dict): Reward values for each actor.
        dones (dict): Done values for each actor. 
            Special key "__all__" is set when all actors are done.
        info (dict): Info for each actor.
    """
```

The `__all__` key in `dones` signals episode termination [src/macad_gym/carla/multi_env.py:1165-1167]():

```python
self._done_dict["__all__"] = sum(self._done_dict.values()) >= len(self._actors)
```

### Ray RLlib Integration Pattern

Example training script structure:

```python
import ray
from ray import tune
from macad_gym.envs import MultiCarlaEnv

# Define environment creator
def env_creator(env_config):
    return MultiCarlaEnv(env_config)

# Register environment
ray.init()
tune.register_env("macad-v0", env_creator)

# Configure training
config = {
    "env": "macad-v0",
    "env_config": {
        "scenarios": "HomoNcomIndePOIntrxMASS3CTWN3-v0",
        # ... environment configuration
    },
    "multiagent": {
        "policies": {
            "policy_1": (None, obs_space, act_space, {}),
            # ... additional policies
        },
        "policy_mapping_fn": lambda agent_id: "policy_1",
    },
}

# Run training
tune.run("PPO", config=config)
```

### PyTorch/TensorFlow Custom Agent Pattern

Basic training loop structure:

```python
import gym
import macad_gym

env = gym.make("HomoNcomIndePOIntrxMASS3CTWN3-v0")
obs = env.reset()

for episode in range(num_episodes):
    obs = env.reset()
    done = {"__all__": False}
    
    while not done["__all__"]:
        # Compute actions for each actor
        action_dict = {}
        for actor_id, actor_obs in obs.items():
            action_dict[actor_id] = policy_network(actor_obs)
        
        # Execute step
        obs, rewards, dones, infos = env.step(action_dict)
        
        # Update policies
        for actor_id in obs.keys():
            policy_network.update(
                obs[actor_id], 
                action_dict[actor_id], 
                rewards[actor_id]
            )
        
        done = dones
```

### MACAD-Agents Repository

The MACAD-Agents repository (https://github.com/praveen-palanisamy/macad-agents) provides reference implementations for:

- **PPO agents** for homogeneous multi-agent scenarios
- **A3C agents** for cooperative driving tasks  
- **QMIX agents** for value decomposition approaches
- **Independent learners** for baseline comparisons
- **Centralized training, decentralized execution** patterns

These implementations demonstrate:
- Proper action/observation space handling
- Episode batching and replay buffer management
- Hyperparameter configurations for CARLA environments
- Performance monitoring and logging integration

### Framework-Specific Considerations

| Framework | Key Integration Points | Notes |
|-----------|----------------------|-------|
| **Ray RLlib** | `MultiAgentEnv` inheritance | Native support via base class |
| **PyTorch** | Custom policy networks | Use standard Gym interface |
| **TensorFlow** | Custom training loops | Use standard Gym interface |
| **Stable-Baselines3** | VecEnv wrapper | Requires custom multi-agent wrapper |

**Sources:** [src/macad_gym/carla/multi_env.py:237-244](), [src/macad_gym/carla/multi_env.py:356-401](), [src/macad_gym/carla/multi_env.py:1102-1185](), [src/macad_gym/carla/multi_env.py:1165-1167]()

---

