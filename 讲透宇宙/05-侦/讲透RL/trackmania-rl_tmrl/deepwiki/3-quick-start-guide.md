<!-- source: DeepWiki mcp.deepwiki.com · repo trackmania-rl/tmrl · page 3 Quick Start Guide · fetched 2026-12-07 -->

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [readme/Install.md](readme/Install.md)
- [readme/get_started.md](readme/get_started.md)
- [readme/install_linux.md](readme/install_linux.md)
- [readme/reference_guide.md](readme/reference_guide.md)
- [tmrl/__init__.py](tmrl/__init__.py)
- [tmrl/__main__.py](tmrl/__main__.py)
- [tmrl/tools/check_environment.py](tmrl/tools/check_environment.py)
- [tmrl/tools/init_package/__init__.py](tmrl/tools/init_package/__init__.py)
- [tmrl/tools/init_package/init_pywin32.py](tmrl/tools/init_package/init_pywin32.py)
- [tmrl/tools/init_package/init_tmrl.py](tmrl/tools/init_package/init_tmrl.py)
- [tmrl/tools/record.py](tmrl/tools/record.py)

</details>



This guide covers the essential steps to verify your TMRL installation and get up and running quickly with the TrackMania 2020 pipeline. It focuses on three core verification tasks: testing pre-trained models, recording custom reward functions, and checking environment configuration. For installation instructions, see [Installation and Setup](#2). For detailed training configuration and distributed deployment, see [Distributed Training Architecture](#5) and [Configuration System](#4).

## Prerequisites

Before proceeding with this quick start guide, ensure you have:

1. **Completed installation** - Follow [Installation and Setup](#2) for your platform (Windows or Linux)
2. **TrackMania 2020 installed and running** - The game should launch successfully
3. **OpenPlanet plugins installed** - The `TMRL_GrabData.op` and `TMRL_SaveGhost.op` plugins should be loaded
4. **TmrlData folder initialized** - Located in your home directory (`~/TmrlData` or `C:\Users\username\TmrlData`)
5. **Python environment active** - The environment where you installed TMRL

The `TmrlData` folder structure should look like this:

```
TmrlData/
├── config/
│   └── config.json
├── checkpoints/
├── weights/
│   ├── SAC_4_LIDAR_pretrained.tmod
│   └── SAC_4_imgs_pretrained.tmod
├── reward/
│   └── reward.pkl
├── dataset/
└── resources/
    ├── tmrl-test.Map.Gbx
    ├── tmrl-train.Map.Gbx
    └── Plugins/
```

Sources: [readme/get_started.md:3-11](), [readme/Install.md:84-94]()

## Quick Start Workflow

The recommended workflow for getting started with TMRL follows this progression:

```mermaid
flowchart LR
    Install["Installation<br/>(Page 2)"]
    Test["Test Pre-trained Model<br/>python -m tmrl --test"]
    Record["Record Custom Reward<br/>python -m tmrl --record-reward"]
    Check["Check Environment<br/>python -m tmrl --check-environment"]
    Train["Distributed Training<br/>--server --trainer --worker"]
    
    Install --> Test
    Test --> Record
    Record --> Check
    Check --> Train
    
    Test -.->|"verify setup"| Test
    Record -.->|"custom tracks"| Record
    Check -.->|"validate config"| Check
```

This workflow ensures that:
1. Your installation is functional by testing with pre-trained models
2. You understand the reward system by recording your own
3. Your environment is properly configured before training
4. You're ready to begin distributed training

Sources: [readme/get_started.md:5-12]()

## TMRL Command-Line Interface

All quick start operations use the TMRL command-line interface. The entry point is `python -m tmrl` with various flags:

| Command | Purpose | Details |
|---------|---------|---------|
| `--test` | Test pre-trained model | Runs inference without training, standalone worker |
| `--record-reward` | Record reward function | Drive a track to create checkpoint array |
| `--check-environment` | Verify environment | Display observations and rewards in real-time |
| `--benchmark` | Profile performance | Measure timestep durations and bottlenecks |
| `--server` | Launch server | Central communication hub (distributed training) |
| `--trainer` | Launch trainer | GPU training process (distributed training) |
| `--worker` | Launch worker | Sample collection process (distributed training) |

The CLI implementation routes these commands through the main function:

```mermaid
flowchart TB
    CLI["python -m tmrl<br/>tmrl/__main__.py"]
    Parser["ArgumentParser<br/>parse flags"]
    
    Test["args.test"]
    Record["args.record_reward"]
    Check["args.check_env"]
    Benchmark["args.benchmark"]
    Server["args.server"]
    Trainer["args.trainer"]
    Worker["args.worker"]
    
    CLI --> Parser
    Parser --> Test
    Parser --> Record
    Parser --> Check
    Parser --> Benchmark
    Parser --> Server
    Parser --> Trainer
    Parser --> Worker
    
    Test --> RW["RolloutWorker<br/>standalone=True"]
    Record --> RecordFunc["record_reward_dist()<br/>tmrl/tools/record.py"]
    Check --> CheckFunc["check_env_tm20lidar()<br/>or check_env_tm20full()"]
    Benchmark --> RWBench["RolloutWorker<br/>run_env_benchmark()"]
    Server --> ServerClass["Server()<br/>tlspyo.Relay"]
    Trainer --> TrainerClass["Trainer()<br/>TrainingOffline"]
    Worker --> RWWorker["RolloutWorker<br/>run()"]
```

Sources: [tmrl/__main__.py:16-69](), [readme/reference_guide.md:115-154]()

## Testing Pre-trained Models

The `--test` command deploys a pre-trained model for inference without collecting training samples. This verifies that:
- The environment can capture observations from TrackMania
- The neural network can perform inference
- Actions are executed correctly via virtual gamepad
- The game window is positioned and sized properly

### Command Syntax

```bash
python -m tmrl --test
```

After running this command, **immediately click in the TrackMania window** so that TMRL can take control of the car.

### Pre-trained Model Selection

TMRL ships with two pre-trained models, selected via the `RUN_NAME` in `config.json`:

| RUN_NAME | Environment | Observation Type | Model Architecture |
|----------|-------------|------------------|-------------------|
| `SAC_4_imgs_pretrained` | TM20IMAGES | 4 grayscale images (64x64) | VanillaCNN |
| `SAC_4_LIDAR_pretrained` | TM20LIDAR | 19 LIDAR beams + speed | MLP |

**For image-based testing** (`TM20IMAGES`):
- Camera: Default camera (press `1` key, car must be visible)
- Window size: 256x128 pixels (auto-resized when worker starts)
- Recommended skin: Canadian flag (training data used this skin)

**For LIDAR-based testing** (`TM20LIDAR`):
- Camera: Cockpit view (press `3` key, car must be hidden)
- Window size: 958x488 pixels
- Track requirement: Plain road only (LIDAR computed from black borders)

The configuration for testing is loaded from `config.json`:

```mermaid
flowchart TB
    ConfigJSON["config.json<br/>RUN_NAME"]
    Constants["config_constants.py<br/>Load RUN_NAME"]
    Objects["config_objects.py<br/>POLICY partial object"]
    
    Worker["RolloutWorker<br/>standalone=True"]
    ActorModule["ActorModule instance<br/>Loaded from weights/"]
    Env["GenericGymEnv<br/>TM2020Interface"]
    
    ConfigJSON --> Constants
    Constants --> Objects
    Objects --> Worker
    
    Worker --> ActorModule
    Worker --> Env
    
    ActorModule -->|"forward(obs)"| Action["Action<br/>[gas, brake, steer]"]
    Env -->|"step(action)"| Observation["Observation<br/>images or LIDAR"]
    Observation --> ActorModule
```

Sources: [readme/get_started.md:13-112](), [tmrl/__main__.py:21-43]()

### What Happens During Testing

When you run `--test`, the following components are instantiated:

```mermaid
sequenceDiagram
    participant Main as __main__.py
    participant RW as RolloutWorker
    participant Env as GenericGymEnv
    participant TM as TrackMania
    participant Actor as ActorModule
    
    Main->>RW: RolloutWorker(standalone=True)
    RW->>Actor: Load weights from<br/>weights/{RUN_NAME}.tmod
    RW->>Env: GenericGymEnv(config)
    
    loop Every episode (up to 10000)
        RW->>Env: reset()
        Env->>TM: Respawn car
        Env-->>RW: initial observation
        
        loop Every timestep (~20Hz)
            RW->>Actor: act(obs)
            Actor-->>RW: action
            RW->>Env: step(action)
            Env->>TM: Send gamepad input
            TM->>Env: Capture screenshot/state
            Env-->>RW: obs, reward, done
            
            alt Episode done
                break
            end
        end
    end
```

The key difference from training mode is that `standalone=True` prevents the worker from:
- Connecting to the server
- Sending samples for training
- Receiving model updates

Sources: [tmrl/__main__.py:21-43](), [tmrl/networking.py (RolloutWorker class)]()

For detailed configuration of pre-trained models including camera setup, window positioning, and environment-specific parameters, see [Testing Pre-trained Models](#3.1).

## Recording Custom Rewards

The reward function in TMRL is demonstration-based: you drive a track once, and TMRL converts your trajectory into an array of 3D checkpoints spaced 0.1 meters apart. During training, the reward at each timestep is the distance to the nearest forward checkpoint.

### Command Syntax

```bash
python -m tmrl --record-reward
```

**Recording process:**
1. Launch the command
2. Wait for "start recording" message in terminal
3. Load your track in TrackMania
4. Complete the track (drive from start to finish)
5. The script automatically computes checkpoints and saves to `TmrlData/reward/reward.pkl`

### Reward Function Structure

The recording process converts your driven trajectory into a dense checkpoint array:

```mermaid
flowchart LR
    Drive["Drive Track<br/>Collect positions"]
    Raw["Raw Positions<br/>~100-1000 points"]
    Process["Line Interpolation<br/>0.1m spacing"]
    Final["Final Checkpoints<br/>reward.pkl"]
    
    Drive --> Raw
    Raw --> Process
    Process --> Final
    
    subgraph "Reward Computation at Runtime"
        CarPos["Car Position<br/>(x, y, z)"]
        Distance["Distance to<br/>Nearest Checkpoint"]
        Reward["Reward Signal"]
        CarPos --> Distance
        Distance --> Reward
    end
    
    Final -.->|"loaded by"| Distance
```

The implementation in [tmrl/tools/record.py:18-78]() performs these steps:

1. **Capture positions**: Polls OpenPlanet socket at high frequency (~100Hz) during your drive
2. **Interpolate**: Creates points every 0.1m along the driven path using linear interpolation
3. **Save**: Serializes the checkpoint array to `reward.pkl`

During training, the reward computation [tmrl/custom/tm/reward.py]() calculates:
- Distance from car to nearest checkpoint within `CHECK_FORWARD` range (default: 500 checkpoints = 50m)
- Episode terminates if car strays beyond `MAX_STRAY` distance (default: 100m)
- Episode terminates if no progress for `FAILURE_COUNTDOWN` timesteps (default: 10)

Sources: [readme/get_started.md:153-173](), [tmrl/tools/record.py:18-78]()

For detailed information on reward function parameters, checkpoint generation algorithms, and custom reward configurations, see [Recording Custom Rewards](#3.2).

## Environment Verification

Before training, verify that your environment is correctly configured using the `--check-environment` command. This displays real-time observations and rewards as you manually control the car.

### Command Syntax

```bash
python -m tmrl --check-environment
```

**What to verify:**
- **LIDAR mode**: Blue lines should extend from bottom-center and stop at black borders
- **Image mode**: Image history should display correctly with proper resolution
- **Rewards**: Should increase as you drive forward, decrease if you reverse
- **Camera**: Proper view based on environment type (cockpit for LIDAR, default for images)

### Environment Check Implementation

The check environment functions create a standalone environment with `wait_on_done=True`, allowing manual control:

```mermaid
flowchart TB
    CheckEnv["check_env_tm20lidar()<br/>or check_env_tm20full()"]
    
    Config["DEFAULT_CONFIG_DICT<br/>+ interface override<br/>+ wait_on_done=True"]
    
    Env["gymnasium.make()<br/>RTGYM_VERSION"]
    
    Loop["Infinite Loop<br/>Manual control"]
    
    Display["Display Observations<br/>LIDAR: lidar_20() overlay<br/>Images: cv2.imshow()"]
    
    CheckEnv --> Config
    Config --> Env
    Env --> Loop
    Loop --> Display
    
    subgraph "Displayed Information"
        ObsShow["Observation values<br/>speed, gear, RPM / LIDAR"]
        RewardShow["Reward value<br/>distance to checkpoint"]
        DoneShow["Episode status<br/>done, truncated"]
    end
    
    Display --> ObsShow
    Display --> RewardShow
    Display --> DoneShow
```

The two check functions differ based on `PRAGMA_LIDAR` flag:

| Function | Environment | Display |
|----------|-------------|---------|
| `check_env_tm20lidar()` | TM2020InterfaceLidar | LIDAR overlay on screenshot |
| `check_env_tm20full()` | TM2020Interface | Image history in window |

**For LIDAR verification** [tmrl/tools/check_environment.py:14-32]():
- Shows the 19 LIDAR beams as blue lines overlaid on the screenshot
- Beam start: Bottom-center of image
- Beam end: First black pixel detected (track border)
- Verify beams stop at sensible positions (not too short/long)

**For image verification** [tmrl/tools/check_environment.py:52-71]():
- Displays the 4-image history in a stacked view
- Each image should be the configured resolution (default: 64x64)
- Grayscale or color based on `IMG_GRAYSCALE` setting
- Images should update smoothly at ~20Hz

Sources: [readme/get_started.md:167-173](), [tmrl/tools/check_environment.py:14-71]()

For detailed environment configuration parameters, observation space specifications, and advanced verification techniques, see [Environment Verification](#3.3).

## Troubleshooting Common Issues

### Communication Errors

**Error: "Communication was refused" or socket connection failed**

Solution:
1. Reload the OpenPlanet script: `F3` → `Developer` → `(Re)load plugin` → `TMRL Grab Data`
2. Check that OpenPlanet shows "waiting for incoming connection" in logs
3. Verify the plugin files exist in `OpenplanetNext/Plugins/` directory

Sources: [readme/get_started.md:113-116]()

### Performance Issues

**Warning: Many "timestep timeout" messages in worker terminal**

This indicates your system struggles to run the AI and TrackMania in parallel. Solutions:

1. **Reduce TrackMania graphics settings**
   - Set maximum FPS to 30 (not much less, as screenshots are captured at 20Hz)
   - Lower graphics quality to minimum
   - Verify resolution matches config: 958x488 for LIDAR, 256x128 for images

2. **Use remote training**
   - Run worker locally (with TrackMania)
   - Run trainer on remote GPU machine
   - Configure in `config.json`: `LOCALHOST_TRAINER: false`, `PUBLIC_IP_SERVER`

3. **Profile with benchmark**
   - Set `"benchmark": true` in `config.json` under `RTGYM_CONFIG`
   - Run: `python -m tmrl --benchmark`
   - Analyze output to identify bottlenecks:

```
Benchmark results:
{
  'time_step_duration': (0.0497, 0.0026),      # Target: 0.05s (20Hz)
  'step_duration': (0.0480, 0.0025),
  'inference_duration': (0.0016, 0.0004),      # Policy forward pass
  'retrieve_obs_duration': (0.0248, 0.0023)    # Screenshot + LIDAR
}
```

The benchmark shows mean and standard deviation for each duration. If `retrieve_obs_duration` is high, the bottleneck is observation capture (GPU-accelerated image processing may help). If `inference_duration` is high, use a smaller network or run inference on GPU with `CUDA_INFERENCE: true`.

Sources: [readme/get_started.md:119-148]()

### Window and Camera Setup

**Issue: Window doesn't snap to correct position/size**

- **Windows**: Window should auto-snap to top-left corner when worker starts
- **Linux**: Use `xdotool` (automatically installed) to position window
- Manual positioning: Top-left corner of screen, 958x488 for LIDAR or 256x128 for images

**Issue: Wrong camera view**

- LIDAR: Press `3` key until car is completely hidden (cockpit view without visible cockpit)
- Images: Press `1` key, car must be visible (default camera)
- Hide ghost with `g` key
- Hide OpenPlanet menu with `F3` key

Sources: [readme/get_started.md:16-102]()

## Next Steps

After completing the quick start verification:

1. **Customize the reward function** - Record rewards for your own tracks following [Recording Custom Rewards](#3.2)
2. **Configure training** - Modify `config.json` parameters as described in [Configuration System](#4)
3. **Launch distributed training** - Set up server, trainer, and worker(s) as detailed in [Distributed Training Architecture](#5)
4. **Build custom pipelines** - Use TMRL as a library for other applications, see [Library Tutorial: Building Custom Pipelines](#9)

For competition participation, see [TrackMania Competition](#10).

Sources: [readme/get_started.md:149-227]()

---

