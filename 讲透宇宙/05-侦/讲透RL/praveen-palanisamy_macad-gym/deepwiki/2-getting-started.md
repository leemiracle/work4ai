<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [conda_env.yml](conda_env.yml)
- [examples/basic_agent.py](examples/basic_agent.py)

</details>



This page provides an overview of the steps required to install MACAD-Gym and run your first multi-agent autonomous driving environment. It covers the high-level workflow from installation through basic usage patterns. For detailed installation instructions, see [Installation and Setup](#2.1). For a complete walkthrough with example agents, see [Quick Start Tutorial](#2.2). For information on browsing and selecting environments, see [Environment Discovery and Registration](#2.3).

## Purpose and Scope

This page introduces new users to MACAD-Gym by outlining:
- System prerequisites and dependencies
- High-level installation workflow
- Basic environment instantiation and usage patterns
- The standard agent-environment interaction loop

For information about the underlying architecture and components, see [Core Architecture](#3). For details on creating custom environments, see [Creating Custom Environments](#11).

---

## System Overview

MACAD-Gym provides OpenAI Gym-compatible environments built on top of the CARLA autonomous driving simulator. The platform enables multi-agent reinforcement learning research with heterogeneous actors, configurable scenarios, and flexible reward functions.

### Key Components

| Component | Description | Primary Interface |
|-----------|-------------|-------------------|
| **CARLA Simulator** | Backend physics and rendering engine | `CarlaUE4.sh` executable |
| **MACAD-Gym Package** | Environment wrappers and multi-agent orchestration | `gym.make()` API |
| **Environment Registry** | Catalog of 34+ predefined scenarios | `list_available_envs()` |
| **Configuration System** | JSON-based scenario and actor definitions | `configs` dict |

Sources: [README.md:1-8](), [README.md:84-97]()

---

## Prerequisites Summary

Before installing MACAD-Gym, ensure the following are available on your system:

1. **Operating System**: Ubuntu 18.04/20.04/22.04 or Windows 10/11
2. **Python Environment Manager**: Miniconda or Anaconda 3.x
3. **Build Tools**: `cmake`, `zlib1g-dev`
4. **CARLA Simulator**: Version 0.9.x (0.9.13 recommended)
5. **Optional**: `ffmpeg` for video recording

For detailed installation instructions including commands and troubleshooting, see [Installation and Setup](#2.1).

Sources: [README.md:50-59]()

---

## Installation Workflow

The following diagram illustrates the installation and setup process, mapping user actions to specific files and environment variables:

```mermaid
graph TB
    Start["User: New Installation"]
    
    subgraph "Step 1: System Dependencies"
        InstallConda["Install Miniconda<br/>wget miniconda3/Miniconda3-latest...sh"]
        InstallBuild["Install build tools<br/>sudo apt install cmake zlib1g-dev"]
    end
    
    subgraph "Step 2: CARLA Setup"
        DownloadCarla["Download CARLA 0.9.13<br/>Extract to ~/software/CARLA_0.9.13"]
        SetEnvVar["Set environment variable<br/>export CARLA_SERVER=.../CarlaUE4.sh"]
    end
    
    subgraph "Step 3: MACAD-Gym Installation"
        InstallChoice{"Installation Type?"}
        PipInstall["pip install macad-gym"]
        DevClone["git clone macad-gym"]
        CondaEnv["conda env create -f conda_env.yml"]
        DevInstall["pip install -e ."]
        CarlaAPI["pip install carla==0.9.13"]
    end
    
    subgraph "Step 4: Verification"
        ImportTest["python -c 'import macad_gym'"]
        ListEnvs["macad_gym.list_available_envs()"]
    end
    
    Ready["System Ready"]
    
    Start --> InstallConda
    InstallConda --> InstallBuild
    InstallBuild --> DownloadCarla
    DownloadCarla --> SetEnvVar
    SetEnvVar --> InstallChoice
    
    InstallChoice -->|"User Installation"| PipInstall
    InstallChoice -->|"Developer Installation"| DevClone
    PipInstall --> CarlaAPI
    DevClone --> CondaEnv
    CondaEnv --> DevInstall
    DevInstall --> CarlaAPI
    
    CarlaAPI --> ImportTest
    ImportTest --> ListEnvs
    ListEnvs --> Ready
```

Sources: [README.md:48-82](), [conda_env.yml:1-114]()

### Installation Paths

Two installation paths are available:

**User Installation** (for training agents):
```bash
pip install macad-gym
pip install carla==0.9.13
```

**Developer Installation** (for modifying MACAD-Gym):
```bash
git clone https://github.com/praveen-palanisamy/macad-gym.git
cd macad-gym
conda env create -f conda_env.yml
source activate macad-gym
pip install -e .
pip install carla==0.9.13
```

The `conda_env.yml` file specifies all Python dependencies including `gym==0.12.1`, `pygame==1.9.6`, and RL libraries.

Sources: [README.md:69-81](), [conda_env.yml:1-114]()

---

## Basic Environment Instantiation

Once installed, creating a MACAD-Gym environment follows the standard OpenAI Gym pattern with three lines of code:

```python
import gym
import macad_gym
env = gym.make("HomoNcomIndePOIntrxMASS3CTWN3-v0")
```

### Environment Creation Flow

The following diagram shows how `gym.make()` resolves to a configured `MultiCarlaEnv` instance:

```mermaid
graph LR
    UserCode["User Code:<br/>gym.make(env_id)"]
    
    GymRegistry["gym.envs.registration<br/>registry.make()"]
    
    AvailableEnvs["macad_gym.__init__.py<br/>_AVAILABLE_ENVS dict"]
    
    EnvClass["Environment Class<br/>e.g., StopSign3CarTown03"]
    
    MultiCarlaEnv["MultiCarlaEnv.__init__()<br/>src/macad_gym/core/multi_env.py"]
    
    Scenarios["Scenarios.resolve_scenarios_parameter()<br/>src/macad_gym/core/maps/scenarios.py"]
    
    CarlaClient["carla.Client.connect()<br/>localhost:2000"]
    
    EnvInstance["Configured env instance<br/>ready for reset()"]
    
    UserCode --> GymRegistry
    GymRegistry --> AvailableEnvs
    AvailableEnvs --> EnvClass
    EnvClass --> MultiCarlaEnv
    MultiCarlaEnv --> Scenarios
    MultiCarlaEnv --> CarlaClient
    Scenarios --> EnvInstance
    CarlaClient --> EnvInstance
```

Sources: [README.md:104-108](), [examples/basic_agent.py:1-9]()

### Accessing Environment Properties

After instantiation, the environment exposes standard Gym properties:

```python
>>> print(env.observation_space)
Dict(car1:Box(168, 168, 3), car2:Box(168, 168, 3), car3:Box(168, 168, 3))

>>> print(env.action_space)
Dict(car1:Discrete(9), car2:Discrete(9), car3:Discrete(9))

>>> configs = env.configs
>>> env_config = configs["env"]
>>> actor_configs = configs["actors"]
```

The `observation_space` and `action_space` use `Dict` containers with actor IDs as keys, enabling multi-agent scenarios. The `configs` dict provides access to environment and per-actor configuration.

Sources: [README.md:113-118](), [README.md:156-160](), [examples/basic_agent.py:5-8]()

---

## Agent-Environment Interaction Loop

The standard interaction pattern follows the OpenAI Gym reset-step-close lifecycle. The following diagram maps this pattern to MACAD-Gym's multi-agent interface:

```mermaid
sequenceDiagram
    participant Agent as "Agent Code<br/>SimpleAgent.get_action()"
    participant Env as "env: MultiCarlaEnv<br/>(from gym.make)"
    participant CARLA as "CARLA Server<br/>$CARLA_SERVER"
    
    Note over Agent,CARLA: Initialization Phase
    Agent->>Env: env.reset()
    Env->>CARLA: _init_server(), load_world()
    Env->>CARLA: spawn actors, attach sensors
    CARLA-->>Env: initial sensor data
    Env-->>Agent: obs_dict = {car1: image, car2: image, ...}
    
    Note over Agent,CARLA: Episode Loop (until done["__all__"] == True)
    loop Each Step
        Agent->>Agent: process obs_dict
        Agent->>Env: env.step(action_dict)
        Note right of Env: action_dict = {car1: action, car2: action, ...}
        Env->>CARLA: apply controls to actors
        Env->>CARLA: world.tick()
        CARLA-->>Env: sensor callbacks fire
        Env->>Env: _read_observation()
        Env->>Env: compute_reward()
        Env->>Env: check done conditions
        Env-->>Agent: obs_dict, reward_dict, done_dict, info_dict
        Agent->>Agent: process step result
    end
    
    Note over Agent,CARLA: Cleanup Phase
    Agent->>Env: env.close()
    Env->>CARLA: destroy actors, disconnect
```

Sources: [README.md:149-195](), [examples/basic_agent.py:32-41]()

### Minimal Agent Implementation

The following example demonstrates the core interaction pattern with a simple deterministic agent:

```python
import gym
import macad_gym

env = gym.make("HomoNcomIndePOIntrxMASS3CTWN3-v0")
configs = env.configs
env_config = configs["env"]
actor_configs = configs["actors"]

class SimpleAgent(object):
    def __init__(self, actor_configs):
        self.actor_configs = actor_configs
        self.action_dict = {}
    
    def get_action(self, obs):
        """Returns action_dict containing actions for each agent"""
        for actor_id in self.actor_configs.keys():
            if env_config["discrete_actions"]:
                self.action_dict[actor_id] = 3  # Drive forward
            else:
                self.action_dict[actor_id] = [1, 0]  # Full-throttle
        return self.action_dict

agent = SimpleAgent(actor_configs)
for ep in range(2):
    obs = env.reset()
    done = {"__all__": False}
    step = 0
    while not done["__all__"]:
        obs, reward, done, info = env.step(agent.get_action(obs))
        print(f"Step#:{step}  Rew:{reward}  Done:{done}")
        step += 1
env.close()
```

**Key Points:**
- `action_dict` and `obs_dict` use actor IDs (e.g., `"car1"`, `"car2"`) as keys
- The `done` dict contains per-actor termination flags plus `"__all__"` for global termination
- Agent logic must iterate over `actor_configs.keys()` to generate actions for all actors

Sources: [examples/basic_agent.py:1-42](), [README.md:163-195]()

---

## Environment Discovery

MACAD-Gym provides 34+ predefined environments covering various multi-agent scenarios. Use `list_available_envs()` to discover them:

```python
import gym
import macad_gym
macad_gym.list_available_envs()
```

**Sample Output:**
```
Environment-ID: Short description
{'HeteNcomIndePOIntrxMATLS1B2C1PTWN3-v0': 'Heterogeneous, Non-communicating, '
                                          'Independent,Partially-Observable '
                                          'Intersection Multi-Agent scenario '
                                          'with Traffic-Light Signal, 1-Bike, '
                                          '2-Car,1-Pedestrian in Town3, '
                                          'version 0',
 'HomoNcomIndePOIntrxMASS3CTWN3-v0': 'Homogenous, Non-communicating, '
                                     'Independed, Partially-Observable '
                                     'Intersection Multi-Agent scenario with '
                                     'Stop-Sign, 3 Cars in Town3, version 0'}
```

Environment IDs follow a naming convention that encodes scenario properties:
- `Homo`/`Hete`: Homogeneous or heterogeneous actors
- `Ncom`/`Com`: Non-communicating or communicating agents
- `Inde`/`Coop`: Independent or cooperative objectives
- `PO`/`FO`: Partially or fully observable
- `Intrx`: Intersection scenario
- `MA`: Multi-agent
- `SS`/`TLS`: Stop sign or traffic light signal
- Map and actor counts

For detailed information on the naming convention and available environments, see [Environment Discovery and Registration](#2.3) and [Predefined Environments](#10).

Sources: [README.md:120-142](), [README.md:89-93]()

---

## Testing Your Installation

To verify the installation, run one of the environment scripts directly:

```bash
# Activate conda environment (if using developer install)
source activate macad-gym

# Run an environment script
python -m macad_gym.envs.homo.ncom.inde.po.intrx.ma.stop_sign_3c_town03
```

This launches the environment with rendering enabled, allowing visual confirmation that CARLA and MACAD-Gym are properly configured.

Sources: [README.md:31-37]()

---

## Integration with RL Frameworks

MACAD-Gym is compatible with any RL library that supports the OpenAI Gym API, including:
- **Ray RLlib**: Distributed RL training
- **PyTorch**: Custom neural network policies
- **TensorFlow**: Deep learning backends
- **Stable Baselines**: Pre-implemented RL algorithms

The [MACAD-Agents](https://github.com/praveen-palanisamy/macad-agents) repository provides sample implementations for common RL algorithms. For details on framework integration, see [Integration with RL Frameworks](#12.4).

Sources: [README.md:29](), [README.md:147]()

---

## Next Steps

After completing the getting started process:

1. **Learn the details**: Read [Installation and Setup](#2.1) for troubleshooting and advanced installation options
2. **Follow the tutorial**: Work through [Quick Start Tutorial](#2.2) for a complete training workflow
3. **Explore environments**: Browse [Predefined Environments](#10) to find scenarios matching your research goals
4. **Understand the architecture**: Study [Core Architecture](#3) to learn how components interact
5. **Customize scenarios**: See [Creating Custom Environments](#11) to define new driving tasks
6. **Configure agents**: Review [Configuration System](#4) to customize actor behaviors and sensors

---

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| `ImportError: No module named carla` | Install CARLA Python API: `pip install carla==0.9.13` |
| `CARLA server not found` | Set `CARLA_SERVER` environment variable to `CarlaUE4.sh` path |
| `Connection refused to CARLA` | Ensure CARLA server is running or let MACAD-Gym auto-start it |
| `pygame display error` | Install pygame: `pip install pygame==1.9.6` |
| `GPU not available` | MACAD-Gym auto-selects available GPUs; set `DISPLAY` manually if needed |

For comprehensive troubleshooting, see [Error Handling and Recovery](#12.3).

Sources: [README.md:50-82](), [conda_env.yml:37](), [conda_env.yml:83]()

---

