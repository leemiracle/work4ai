<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 12 Examples and Usage Patterns · fetched 2026-11-13 -->

# Examples and Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/examples/drive_in_multi_agent_env.py](metadrive/examples/drive_in_multi_agent_env.py)
- [metadrive/examples/drive_in_safe_metadrive_env.py](metadrive/examples/drive_in_safe_metadrive_env.py)
- [metadrive/examples/drive_in_single_agent_env.py](metadrive/examples/drive_in_single_agent_env.py)
- [metadrive/examples/top_down_metadrive.py](metadrive/examples/top_down_metadrive.py)

</details>



## Purpose and Scope

This document provides practical examples and common usage patterns for MetaDrive. It demonstrates how to instantiate environments, configure observations and control modes, and implement typical research workflows. For detailed information about environment types, see [Environment Types](#4). For sensor and observation architecture, see [Sensors and Observations](#6). For policy implementation details, see [Policy System](#9).

The examples covered here focus on three main categories:
1. **Single-agent scenarios**: Basic driving with various observation types and control modes
2. **Multi-agent scenarios**: Coordinating multiple vehicles with different policies
3. **Scenario-based driving**: Replaying real-world datasets

---

## Basic Environment Instantiation Pattern

All MetaDrive environments follow a standard Gymnasium-compatible interface. The typical workflow involves configuration, instantiation, reset, and step loop.

```mermaid
graph TB
    Config["Configuration Dictionary<br/>(use_render, sensors, traffic_density, etc.)"]
    EnvClass["Environment Class<br/>(MetaDriveEnv, MultiAgentMetaDrive, ScenarioEnv)"]
    Init["env = EnvClass(config)"]
    Reset["obs, info = env.reset(seed)"]
    StepLoop["Step Loop<br/>obs, reward, tm, tc, info = env.step(action)"]
    Render["env.render(text={...})"]
    Close["env.close()"]
    
    Config --> Init
    EnvClass --> Init
    Init --> Reset
    Reset --> StepLoop
    StepLoop --> Render
    Render --> StepLoop
    StepLoop --> Close
    
    StepLoop -.-> |"tm or tc"| Reset
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:49-78](), [metadrive/examples/drive_in_multi_agent_env.py:50-83]()

---

## Configuration Patterns

MetaDrive environments accept configuration dictionaries that control simulation behavior, rendering, sensors, and vehicle properties. Common configuration patterns include:

### Core Configuration Options

| Category | Key | Type | Description | Example Value |
|----------|-----|------|-------------|---------------|
| Rendering | `use_render` | bool | Enable Panda3D window | `True` |
| Control | `manual_control` | bool | Enable keyboard control | `True` |
| Controller | `controller` | str | Input device type | `"steering_wheel"` |
| Observation | `image_observation` | bool | Use image-based observations | `True` |
| Sensors | `sensors` | dict | Sensor configuration | `{"rgb_camera": (RGBCamera, 400, 300)}` |
| Traffic | `traffic_density` | float | NPC vehicle density | `0.1` |
| Map | `map` | int/str | Map configuration | `4` or `"SSSS"` |
| Scenarios | `num_scenarios` | int | Number of random maps | `10000` |
| Vehicle | `vehicle_config` | dict | Vehicle-specific settings | `{"show_lidar": True}` |

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:21-37](), [metadrive/examples/drive_in_multi_agent_env.py:50-58]()

### Observation Mode Configuration

```mermaid
graph LR
    ObsChoice{"Observation Type?"}
    
    LidarConfig["Default Config<br/>Lidar observation (numpy array)"]
    ImageConfig["image_observation=True<br/>sensors={'rgb_camera': (RGBCamera, W, H)}<br/>interface_panel=['rgb_camera', 'dashboard']"]
    TopDownConfig["Use TopDownMetaDrive<br/>Multi-channel semantic maps"]
    
    LidarObs["Observation:<br/>np.ndarray shape (240,)"]
    ImageObs["Observation:<br/>dict {'image': np.ndarray, 'state': np.ndarray}"]
    TopDownObs["Observation:<br/>np.ndarray shape (H, W, 5)"]
    
    ObsChoice -->|"lidar"| LidarConfig
    ObsChoice -->|"rgb_camera"| ImageConfig
    ObsChoice -->|"top_down"| TopDownConfig
    
    LidarConfig --> LidarObs
    ImageConfig --> ImageObs
    TopDownConfig --> TopDownObs
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:39-48](), [metadrive/examples/top_down_metadrive.py:59-73]()

---

## Single-Agent Usage Pattern

### Basic Driving Example

The `drive_in_single_agent_env.py` script demonstrates the fundamental single-agent workflow with `MetaDriveEnv`.

```mermaid
graph TB
    Script["drive_in_single_agent_env.py"]
    ParseArgs["argparse: --observation (lidar|rgb_camera)"]
    CreateEnv["env = MetaDriveEnv(config)"]
    Reset["obs, info = env.reset(seed=21)"]
    ExpertTakeover["env.agent.expert_takeover = True"]
    
    StepLoop["for i in range(infinite):<br/>obs, reward, tm, tc, info = env.step([0, 0])"]
    RenderCall["env.render(text={...})"]
    NavInfo["print(info['navigation_command'])"]
    
    CheckImage{"args.observation<br/>== 'rgb_camera'?"}
    ShowImage["cv2.imshow('RGB Image', obs['image'][..., -1])"]
    
    CheckDone{"(tm or tc) and<br/>info['arrive_dest']?"}
    ResetEnv["env.reset(env.current_seed + 1)<br/>env.current_track_agent.expert_takeover = True"]
    
    Script --> ParseArgs
    ParseArgs --> CreateEnv
    CreateEnv --> Reset
    Reset --> ExpertTakeover
    ExpertTakeover --> StepLoop
    StepLoop --> RenderCall
    RenderCall --> NavInfo
    NavInfo --> CheckImage
    CheckImage -->|"Yes"| ShowImage
    CheckImage -->|"No"| CheckDone
    ShowImage --> CheckDone
    CheckDone -->|"Yes"| ResetEnv
    CheckDone -->|"No"| StepLoop
    ResetEnv --> StepLoop
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:20-78]()

### Key Implementation Details

**Manual Control and Expert Takeover:**
The script enables manual control via `manual_control=True` in config and sets `env.agent.expert_takeover = True`. This activates the expert policy (built-in IDM policy) that can be toggled on/off by pressing 'T' during simulation. The current mode is displayed in the render text.

**Observation Handling:**
- **Lidar mode**: Returns `np.ndarray` with shape `(240,)` containing lidar measurements
- **RGB camera mode**: Returns `dict` with keys `"image"` (shape `(H, W, num_frames)`) and `"state"` (vehicle state vector)

The script demonstrates how to handle both observation types and visualize RGB images using OpenCV.

**Navigation Information:**
The `info` dictionary returned by `step()` contains `"navigation_command"` which provides routing guidance (e.g., "LEFT", "RIGHT", "STRAIGHT", "IDLE").

**Episode Management:**
When the vehicle arrives at destination (`info["arrive_dest"]`), the environment resets to the next scenario using `env.reset(env.current_seed + 1)`.

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:51-76]()

---

## Safe RL Environment Pattern

The `drive_in_safe_metadrive_env.py` script demonstrates cost tracking for safe reinforcement learning.

```mermaid
graph LR
    ComplexEnv["ComplexEnv<br/>(from test_object_collision_detection)"]
    Config["config = {<br/>use_render: True,<br/>manual_control: True,<br/>vehicle_config: {show_navi_mark: False}<br/>}"]
    
    StepLoop["Step Loop"]
    RenderText["Render text shows:<br/>- Auto-Drive mode status<br/>- Total episode cost<br/>- Keyboard control"]
    
    EpisodeCost["env.episode_cost<br/>(accumulated cost)"]
    
    ComplexEnv --> Config
    Config --> StepLoop
    StepLoop --> RenderText
    RenderText --> EpisodeCost
```

The key difference in safe RL environments is the `episode_cost` attribute that accumulates constraint violations (e.g., collisions, off-road incidents). This enables research on constrained optimization and safe policy learning.

**Sources:** [metadrive/examples/drive_in_safe_metadrive_env.py:14-36]()

---

## Multi-Agent Usage Pattern

### Multi-Agent Environment Selection

MetaDrive provides multiple multi-agent environment variants, each with different topology and reward structures:

| Environment Class | Description | Map Type |
|-------------------|-------------|----------|
| `MultiAgentMetaDrive` | Procedurally generated random maps | Random, configurable |
| `MultiAgentRoundaboutEnv` | Fixed roundabout scenario | Fixed topology |
| `MultiAgentIntersectionEnv` | Fixed intersection scenario | Fixed topology |
| `MultiAgentTollgateEnv` | Tollgate scenario with custom rewards | Fixed topology |
| `MultiAgentBottleneckEnv` | Bottleneck scenario with custom rewards | Fixed topology |
| `MultiAgentParkingLotEnv` | Parking lot scenario | Fixed topology |

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:27-34]()

### Multi-Agent Action and Observation Flow

```mermaid
graph TB
    EnvReset["env.reset()"]
    AgentDict["env.agents = {<br/>'agent0': vehicle0,<br/>'agent1': vehicle1,<br/>...<br/>}"]
    
    ActionDict["action_dict = {<br/>'agent0': [steering, throttle],<br/>'agent1': [steering, throttle],<br/>...<br/>}"]
    
    StepCall["obs, reward, tm, tc, info = env.step(action_dict)"]
    
    ObsDict["obs = {<br/>'agent0': observation,<br/>'agent1': observation,<br/>...<br/>}"]
    
    RewardDict["reward = {<br/>'agent0': float,<br/>'agent1': float,<br/>...<br/>}"]
    
    TerminateDict["tm = {<br/>'agent0': bool,<br/>'agent1': bool,<br/>'__all__': bool<br/>}"]
    
    EnvReset --> AgentDict
    AgentDict --> ActionDict
    ActionDict --> StepCall
    StepCall --> ObsDict
    StepCall --> RewardDict
    StepCall --> TerminateDict
    
    TerminateDict -.->|"tm['__all__'] == True"| EnvReset
```

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:66-79]()

### ManualControllableIDMPolicy

For multi-agent scenarios, `ManualControllableIDMPolicy` combines autonomous IDM behavior with manual override capability:

```python
config = {
    "agent_policy": ManualControllableIDMPolicy
}
```

This policy:
1. Uses IDM (Intelligent Driver Model) for autonomous driving
2. Allows human takeover of the tracked agent via keyboard
3. Automatically controls non-tracked agents with IDM

The tracked agent can be switched by pressing 'Q', and the current tracked agent can be manually controlled with WASD keys.

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:24](), [metadrive/examples/drive_in_multi_agent_env.py:56]()

### Multi-Agent Interface Panel

When using sensors in multi-agent environments, the interface panel displays sensor outputs for the currently tracked agent:

```python
config = {
    "sensors": dict(rgb_camera=(RGBCamera, 400, 300)),
    "interface_panel": ["rgb_camera", "dashboard"]
}
```

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:54-55]()

---

## Top-Down Observation Pattern

### Multi-Channel Semantic Maps

The `TopDownMetaDrive` environment provides observations as multi-channel semantic maps instead of first-person images or lidar.

```mermaid
graph TB
    TopDownEnv["TopDownMetaDrive<br/>(env class)"]
    Config["config = {<br/>map: 'SSSS',<br/>traffic_density: 0.1,<br/>num_scenarios: 100<br/>}"]
    
    Reset["obs, _ = env.reset()"]
    ObsShape["obs.shape = (H, W, 5)<br/>(84, 84, 5) by default"]
    
    Channels["Channel Semantics:<br/>[0] Road and navigation<br/>[1] Ego now and previous pos<br/>[2] Neighbor at step t<br/>[3] Neighbor at step t-1<br/>[4] Neighbor at step t-2"]
    
    Render["env.render(<br/>mode='top_down',<br/>film_size=(2000, 2000)<br/>)"]
    
    MatplotlibVis["matplotlib visualization<br/>of individual channels"]
    
    TopDownEnv --> Config
    Config --> Reset
    Reset --> ObsShape
    ObsShape --> Channels
    Channels --> Render
    Channels --> MatplotlibVis
```

**Sources:** [metadrive/examples/top_down_metadrive.py:26-54](), [metadrive/examples/top_down_metadrive.py:59-73]()

### Top-Down Rendering Modes

The `render()` method supports two simultaneous rendering backends:

1. **Panda3D renderer** (3D visualization): Enabled with `use_render=True`
2. **Pygame renderer** (2D top-down): Enabled with `mode="top_down"`

Both can run simultaneously by setting both flags. The Pygame renderer is used to generate the multi-channel observation tensor, while Panda3D provides the 3D visualization window.

**Channel Interpretation:**
- **Channel 0**: Road network geometry and navigation waypoints
- **Channel 1**: Ego vehicle current position and trajectory history
- **Channels 2-4**: Neighboring vehicles at current and previous timesteps (temporal information)

This representation is useful for algorithms that benefit from spatial and temporal structure, such as convolutional neural networks.

**Sources:** [metadrive/examples/top_down_metadrive.py:61-78]()

---

## Control and Policy Patterns

### Expert Policy Integration

All examples use the `expert_takeover` mechanism to enable autonomous driving mode:

```mermaid
graph LR
    ManualControl["manual_control=True<br/>(in config)"]
    ExpertTakeover["agent.expert_takeover = True<br/>(after reset)"]
    
    KeyPress["Press 'T' key"]
    ToggleMode["Toggle expert_takeover<br/>(True ↔ False)"]
    
    ExpertOn["expert_takeover = True<br/>→ IDM Policy controls vehicle"]
    ExpertOff["expert_takeover = False<br/>→ Keyboard controls vehicle"]
    
    ManualControl --> ExpertTakeover
    ExpertTakeover --> KeyPress
    KeyPress --> ToggleMode
    ToggleMode --> ExpertOn
    ToggleMode --> ExpertOff
    ExpertOff --> KeyPress
    ExpertOn --> KeyPress
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:53](), [metadrive/examples/drive_in_single_agent_env.py:64]()

### Action Space

MetaDrive uses a continuous 2D action space:
- **Action[0]**: Steering angle (normalized to [-1, 1])
- **Action[1]**: Throttle/brake (normalized to [-1, 1], negative values for braking)

In manual control or expert mode, passing `[0, 0]` to `step()` is sufficient as the actual control comes from the keyboard or expert policy.

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:61](), [metadrive/examples/drive_in_multi_agent_env.py:66]()

---

## Rendering and Visualization Patterns

### Text Overlay Pattern

All example scripts use the `text` parameter of `render()` to display status information:

```python
env.render(
    text={
        "Auto-Drive (Switch mode: T)": "on" if env.current_track_agent.expert_takeover else "off",
        "Current Observation": args.observation,
        "Keyboard Control": "W,A,S,D",
    }
)
```

The text dictionary keys become labels, and values are displayed dynamically. This is useful for debugging and user guidance.

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:62-68](), [metadrive/examples/drive_in_multi_agent_env.py:70-76]()

### View Switching

In multi-agent environments, the default view is top-down. The script switches to third-person view:

```python
env.switch_to_third_person_view()
```

Users can also press 'B' during simulation to toggle between bird's-eye view and third-person view.

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:64]()

### Film Size Parameter

For top-down rendering, the `film_size` parameter controls the resolution of the rendered image:

```python
env.render(mode="top_down", film_size=(2000, 2000))
```

This is separate from the observation resolution and is used for high-resolution visualization.

**Sources:** [metadrive/examples/top_down_metadrive.py:78]()

---

## Example Script Execution Workflow

### Single-Agent Script Flow

```mermaid
graph TB
    Start["python drive_in_single_agent_env.py"]
    ArgParse["Parse --observation argument"]
    
    ConfigBase["Base config:<br/>use_render=True<br/>manual_control=True<br/>traffic_density=0.1<br/>num_scenarios=10000"]
    
    CheckArg{"observation<br/>== 'rgb_camera'?"}
    
    ConfigLidar["Use default config<br/>(lidar observation)"]
    ConfigImage["Update config:<br/>image_observation=True<br/>sensors={'rgb_camera': (RGBCamera, 400, 300)}<br/>interface_panel=['rgb_camera', 'dashboard']"]
    
    CreateEnv["env = MetaDriveEnv(config)"]
    
    TryBlock["try: block"]
    Reset["env.reset(seed=21)"]
    PrintHelp["print(HELP_MESSAGE)"]
    EnableExpert["env.agent.expert_takeover = True"]
    
    InfiniteLoop["Infinite step loop"]
    Step["env.step([0, 0])"]
    Render["env.render(text={...})"]
    PrintNav["print(info['navigation_command'])"]
    
    CheckCamera{"observation<br/>== 'rgb_camera'?"}
    ShowCV2["cv2.imshow('RGB Image', obs['image'][..., -1])"]
    
    CheckTerminate{"(tm or tc) and<br/>info['arrive_dest']?"}
    ResetNext["env.reset(env.current_seed + 1)<br/>Enable expert_takeover"]
    
    FinallyBlock["finally: block"]
    CloseEnv["env.close()"]
    
    Start --> ArgParse
    ArgParse --> ConfigBase
    ConfigBase --> CheckArg
    CheckArg -->|"No"| ConfigLidar
    CheckArg -->|"Yes"| ConfigImage
    ConfigLidar --> CreateEnv
    ConfigImage --> CreateEnv
    CreateEnv --> TryBlock
    TryBlock --> Reset
    Reset --> PrintHelp
    PrintHelp --> EnableExpert
    EnableExpert --> InfiniteLoop
    InfiniteLoop --> Step
    Step --> Render
    Render --> PrintNav
    PrintNav --> CheckCamera
    CheckCamera -->|"Yes"| ShowCV2
    CheckCamera -->|"No"| CheckTerminate
    ShowCV2 --> CheckTerminate
    CheckTerminate -->|"Yes"| ResetNext
    CheckTerminate -->|"No"| InfiniteLoop
    ResetNext --> InfiniteLoop
    TryBlock --> FinallyBlock
    FinallyBlock --> CloseEnv
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:20-78]()

### Multi-Agent Script Flow

```mermaid
graph TB
    Start["python drive_in_multi_agent_env.py"]
    ArgParse["Parse arguments:<br/>--env (environment type)<br/>--top_down (flag)"]
    
    EnvDict["envs = {<br/>'roundabout': MultiAgentRoundaboutEnv,<br/>'intersection': MultiAgentIntersectionEnv,<br/>'tollgate': MultiAgentTollgateEnv,<br/>'bottleneck': MultiAgentBottleneckEnv,<br/>'parkinglot': MultiAgentParkingLotEnv,<br/>'pgma': MultiAgentMetaDrive<br/>}"]
    
    SelectEnv["env_cls = envs[args.env]"]
    
    ConfigBase["config = {<br/>use_render: not args.top_down,<br/>crash_done: False,<br/>sensors: dict(rgb_camera=(RGBCamera, 400, 300)),<br/>interface_panel: ['rgb_camera', 'dashboard'],<br/>agent_policy: ManualControllableIDMPolicy<br/>}"]
    
    CreateEnv["env = env_cls(config)"]
    Reset["env.reset()"]
    PrintHelp["print(HELP_MESSAGE)"]
    SwitchView["env.switch_to_third_person_view()"]
    
    InfiniteLoop["Infinite step loop"]
    
    BuildActionDict["action_dict = {<br/>agent_id: [0, 0]<br/>for agent_id in env.agents.keys()<br/>}"]
    
    Step["obs, reward, tm, tc, info = env.step(action_dict)"]
    
    CheckTopDown{"args.top_down?"}
    
    RenderTopDown["env.render(<br/>mode='top_down',<br/>film_size=(800, 800)<br/>)"]
    
    RenderNormal["env.render(<br/>text={<br/>'Number of vehicles': len(env.agents),<br/>'Tracked agent': ...,<br/>...<br/>}<br/>)"]
    
    CheckReset{"tm['__all__']<br/>== True?"}
    
    ResetEnv["env.reset()"]
    
    Start --> ArgParse
    ArgParse --> EnvDict
    EnvDict --> SelectEnv
    SelectEnv --> ConfigBase
    ConfigBase --> CreateEnv
    CreateEnv --> Reset
    Reset --> PrintHelp
    PrintHelp --> SwitchView
    SwitchView --> InfiniteLoop
    InfiniteLoop --> BuildActionDict
    BuildActionDict --> Step
    Step --> CheckTopDown
    CheckTopDown -->|"Yes"| RenderTopDown
    CheckTopDown -->|"No"| RenderNormal
    RenderTopDown --> CheckReset
    RenderNormal --> CheckReset
    CheckReset -->|"Yes"| ResetEnv
    CheckReset -->|"No"| InfiniteLoop
    ResetEnv --> InfiniteLoop
```

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:26-83]()

---

## Common Patterns Summary

### Environment Lifecycle

| Phase | Single-Agent | Multi-Agent | Common Elements |
|-------|-------------|-------------|-----------------|
| **Import** | `from metadrive import MetaDriveEnv` | `from metadrive import MultiAgentMetaDrive` | Config dict preparation |
| **Instantiation** | `env = MetaDriveEnv(config)` | `env = MultiAgentMetaDrive(config)` | Config validation |
| **Reset** | `obs, info = env.reset(seed)` | `obs_dict, info_dict = env.reset()` | Returns obs and info |
| **Step** | `obs, r, tm, tc, info = env.step(action)` | `obs_dict, r_dict, tm_dict, tc_dict, info_dict = env.step(action_dict)` | Returns 5-tuple |
| **Render** | `env.render(text={...})` | `env.render(mode="top_down", text={...})` | Optional text overlay |
| **Cleanup** | `env.close()` | `env.close()` | Release resources |

### Configuration Best Practices

1. **For visual debugging**: Set `use_render=True` and `manual_control=True`
2. **For headless training**: Set `use_render=False` and `image_observation=True` with `enable_cuda=True`
3. **For multi-agent**: Use `agent_policy=ManualControllableIDMPolicy` for mixed manual/auto control
4. **For top-down observations**: Use `TopDownMetaDrive` environment class
5. **For scenario replay**: Use `ScenarioEnv` with dataset paths (see [Scenario Examples](#12.3))

### Expert Takeover Pattern

The expert takeover mechanism is consistent across all environment types:
```python
# After reset, enable expert mode
env.agent.expert_takeover = True  # Single-agent
env.current_track_agent.expert_takeover = True  # Multi-agent

# Toggle during simulation by pressing 'T'
# Check current state
if env.current_track_agent.expert_takeover:
    # Expert (IDM policy) is controlling
else:
    # Manual (keyboard) is controlling
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:53](), [metadrive/examples/drive_in_safe_metadrive_env.py:19]()

---

