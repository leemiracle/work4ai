<!-- source: DeepWiki mcp.deepwiki.com · repo zfw1226/gym-unrealcv · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/EnvLists.md](doc/EnvLists.md)
- [doc/config_env.md](doc/config_env.md)
- [doc/run_docker.md](doc/run_docker.md)
- [example/random/random_agent.py](example/random/random_agent.py)
- [example/random/random_agent_multi.py](example/random/random_agent_multi.py)
- [load_env.py](load_env.py)
- [setup.py](setup.py)

</details>



This document guides you through installing gym-unrealcv, downloading environment binaries, and running your first reinforcement learning environment. It covers the essential setup steps needed to begin using gym-unrealcv for visual reinforcement learning tasks.

For detailed information about the underlying system architecture, see [Core Architecture](#3). For comprehensive environment configuration options, see [Configuration and Customization](#6).

## Prerequisites and Dependencies

Gym-unrealcv requires Python with several key dependencies for visual processing, reinforcement learning, and Unreal Engine communication.

### Core Dependencies

The following packages are automatically installed when you install gym-unrealcv:

| Package | Purpose | Version Requirement |
|---------|---------|-------------------|
| `gym` | OpenAI Gym interface | 0.10.9 |
| `unrealcv` | Communication with Unreal Engine | Latest |
| `numpy` | Numerical computations | Latest |
| `matplotlib` | Visualization and plotting | Latest |
| `opencv-python` | Image processing | Latest |
| `wget` | Binary download utility | Latest |

### Optional Dependencies

| Package | Purpose | Installation |
|---------|---------|-------------|
| `docker` | Containerized environments | `pip install docker>=2.2` |
| `nvidia-docker` | GPU acceleration in containers | System-specific installation |
| `modelscope` | Alternative binary download | `pip install modelscope` |

Sources: [setup.py:5](), [README.md:62-92]()

## Installation Process

### Step 1: Clone and Install

```bash
git clone https://github.com/zfw1226/gym-unrealcv.git
cd gym-unrealcv
pip install -e .
```

The `-e` flag installs in development mode, allowing you to modify the source code.

### Step 2: Install OpenCV

Since OpenCV requires special installation, install it separately:

```bash
# Using conda (recommended)
conda update conda
conda install --channel menpo opencv

# Or using pip
pip install opencv-python
```

Sources: [README.md:73-91]()

## Environment Binary Provisioning

### Binary Download System

Before running any environment, you must download the corresponding Unreal Engine binary. The `load_env.py` script manages this process automatically.

**Binary Download Flow**

```mermaid
graph TB
    USER["User runs load_env.py"] --> PARSE["Parse command arguments"]
    PARSE --> PLATFORM["Detect platform (Linux/Windows)"]
    PLATFORM --> SELECT["Select binary from dictionary"]
    SELECT --> CLOUD{"Choose download source"}
    
    CLOUD -->|modelscope| MS["Download via modelscope"]
    CLOUD -->|aliyun| ALI["Download via wget from aliyun"]
    
    MS --> EXTRACT["Extract ZIP file"]
    ALI --> EXTRACT
    EXTRACT --> MOVE["Move to gym_unrealcv/envs/UnrealEnv"]
    MOVE --> CLEANUP["Remove ZIP file"]
    
    subgraph "Binary Dictionaries"
        LINUX["binary_linux dict<br/>28 environments"]
        WIN["binary_win dict<br/>5 environments"]
    end
    
    PLATFORM --> LINUX
    PLATFORM --> WIN
```

### Available Environment Binaries

The system maintains separate binary collections for different platforms:

**Linux Binaries (28 environments)**
- **Search Tasks**: `RealisticRoom`, `Arch1`
- **Tracking Tasks**: `UrbanCity`, `SnowForest`, `Garage`, `Garden`
- **Training Environments**: `RandomRoom`, `DuelingRoom`, `FlexibleRoom`
- **Multi-Camera**: `UrbanTree`, `MCRoom`
- **Spline Tracking**: `SplineCharacterA`, `SplineCharacterF`
- **Robot Arm**: `Arm`
- **Utilities**: `Textures`

**Windows Binaries (5 environments)**
- `FlexibleRoom`, `UrbanCity`, `Garage`, `Garden`, `Textures`

### Downloading Your First Binary

```bash
# Download RealisticRoom for object searching
python load_env.py -e RealisticRoom

# Download with alternative cloud provider
python load_env.py -e RealisticRoom -cloud aliyun

# Download textures for environment augmentation
python load_env.py -e Textures
```

The script automatically:
1. Detects your platform (Linux/Windows)
2. Downloads the appropriate binary
3. Extracts it to `gym_unrealcv/envs/UnrealEnv/`
4. Cleans up temporary files

Sources: [load_env.py:7-41](), [load_env.py:42-81](), [README.md:93-103]()

## Running Your First Environment

### Basic Random Agent Example

The simplest way to verify your installation is running a random agent in a search environment:

```bash
cd example/random
python random_agent.py -e UnrealSearch-RealisticRoomDoor-DiscreteColor-v0
```

This command launches a `RandomAgent` that:
- Moves randomly through a realistic room environment
- Searches for a door target
- Uses discrete actions (forward, turn left/right, etc.)
- Receives color image observations

### Understanding the Random Agent

**Random Agent Execution Flow**

```mermaid
graph TB
    START["python random_agent.py"] --> PARSE["Parse arguments<br/>env_id, render flags"]
    PARSE --> MAKE["gym.make(env_id)"]
    MAKE --> AGENT["RandomAgent(env.action_space)"]
    
    AGENT --> EPISODE["Start episode loop"]
    EPISODE --> RESET["env.reset()"]
    RESET --> STEP["env.step(action)"]
    STEP --> RENDER{"Render enabled?"}
    
    RENDER -->|Yes| SHOW["cv2.imshow('show', img)"]
    RENDER -->|No| CHECK["Check if done"]
    SHOW --> CHECK
    
    CHECK -->|Not done| ACTION["agent.act(obs, reward, done)"]
    ACTION --> STEP
    CHECK -->|Done| STATS["Print FPS statistics"]
    STATS --> EPISODE
    
    subgraph "RandomAgent Class"
        ACT["act(observation, reward, done)<br/>return action_space.sample()"]
    end
    
    ACTION --> ACT
```

### Environment Naming Convention

Environment names follow a structured pattern:
- `UnrealSearch-RealisticRoomDoor-DiscreteColor-v0`
  - `UnrealSearch`: Task type (Search/Track/Arm)
  - `RealisticRoomDoor`: Scene and target object
  - `Discrete`: Action space type
  - `Color`: Observation type
  - `v0`: Version

Sources: [example/random/random_agent.py:17-55](), [README.md:106-117]()

## Multi-Agent Environment Example

For more advanced scenarios, try a multi-agent tracking environment:

```bash
cd example/random
python random_agent_multi.py -e UnrealTrackingMPRoom-DiscreteColor-v2 -r
```

This demonstrates:
- Multiple agents coordinating in the same environment
- Wrapper system usage (`TimeDilationWrapper`, `EarlyDoneWrapper`, etc.)
- Real-time rendering with OpenCV

### Multi-Agent Wrapper System

**Wrapper Application Chain**

```mermaid
graph TB
    BASE["Base Gym Environment"] --> TIME["TimeDilationWrapper<br/>Control simulation speed"]
    TIME --> EARLY["EarlyDoneWrapper<br/>Early episode termination"]
    EARLY --> MONITOR["DisplayWrapper<br/>Automatic monitoring"]
    MONITOR --> AUG["RandomPopulationWrapper<br/>Dynamic population"]
    AUG --> AGENTS["Multi-agent coordination"]
    
    subgraph "Wrapper Configuration"
        TDIL["time_dilation=10<br/>Keep stable FPS"]
        EDONE["early_done=100<br/>Max lost steps"]
        MON["monitor=True<br/>Auto display"]
    end
    
    TIME --> TDIL
    EARLY --> EDONE
    MONITOR --> MON
```

Sources: [example/random/random_agent_multi.py:8](), [example/random/random_agent_multi.py:32-38]()

## Verification and Troubleshooting

### Successful Installation Indicators

1. **No import errors** when running `import gym_unrealcv`
2. **Environment launches** without connection errors
3. **Agent moves** and receives observations
4. **FPS reported** at episode completion

### Common Issues and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| Missing binary | "Binary not found" error | Run `python load_env.py -e {ENV_NAME}` |
| UnrealCV connection | Connection timeout | Check firewall settings, try different port |
| OpenCV missing | Import error for cv2 | Install opencv-python separately |
| Docker permission | Permission denied | Add user to docker group, restart |

### Next Steps

Once your installation is verified:

1. **Explore Environment Types**: See [Environment Types](#4) for available tasks
2. **Try Training Examples**: See [Training Examples](#5) for DQN/DDPG implementations  
3. **Customize Environments**: See [Configuration and Customization](#6) for JSON settings
4. **Advanced Features**: See [Advanced Features](#7) for multi-agent systems and interactive control

Sources: [README.md:118-134](), [doc/EnvLists.md:1-23]()

---

