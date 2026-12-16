# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Gemfile](docs/Gemfile)
- [docs/_docs/quickstart.md](docs/_docs/quickstart.md)
- [docs/_includes/primary-nav-items.html](docs/_includes/primary-nav-items.html)
- [docs/index.html](docs/index.html)
- [docs/team/index.md](docs/team/index.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [examples/submission.py](examples/submission.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



The `osim-rl` repository provides a reinforcement learning environment for controlling physiologically plausible musculoskeletal models in physics-based simulations. Built on top of OpenSim (a biomechanical physics engine), the repository enables training and evaluating controllers for human locomotion tasks. The primary use case is the NeurIPS 2019 "Learn to Move - Walk Around" challenge, though the framework supports multiple challenge environments and general musculoskeletal control research.

This page provides a high-level overview of the repository's architecture, components, and design principles. For installation and quickstart instructions, see [Getting Started](#2). For detailed architecture documentation, see [Core Architecture](#3).

---

## Repository Purpose and Scope

The `osim-rl` repository serves three primary purposes:

1. **Challenge Platform**: Hosts environments for machine learning competitions (NeurIPS 2019, NIPS 2018, NIPS 2017) where participants develop controllers for locomotion tasks
2. **Research Infrastructure**: Provides a standardized OpenAI Gym-compatible interface for musculoskeletal control research
3. **Integration Layer**: Wraps OpenSim C++ APIs in Python with RL-friendly abstractions

The repository does **not** implement reinforcement learning algorithms directly. Instead, it provides environments compatible with standard RL frameworks (keras-rl, stable-baselines, etc.). For specific RL implementations, see [Control Approaches](#8).

Sources: [README.md:1-11](), [docs/index.html:26-50]()

---

## System Architecture

### High-Level Component Structure

```mermaid
graph TB
    subgraph "User Layer"
        User["User Controller<br/>my_controller(obs)"]
        Examples["Example Scripts<br/>examples/*.py"]
    end
    
    subgraph "Environment Layer"
        L2M2019["L2M2019Env<br/>osim/env/osim.py:367"]
        L2Run["L2RunEnv"]
        Prosthetics["ProstheticsEnv"]
        Arm2D["Arm2DEnv"]
    end
    
    subgraph "Interface Layer"
        OsimEnv["OsimEnv<br/>osim/env/osim.py:266<br/>• reset() / step()<br/>• Gym compatibility<br/>• get_observation()<br/>• get_reward()"]
    end
    
    subgraph "Integration Layer"
        OsimModel["OsimModel<br/>osim/env/osim.py:19<br/>• Model loading<br/>• actuate(action)<br/>• integrate()<br/>• get_state_desc()"]
    end
    
    subgraph "Physics Engine"
        OpenSim["OpenSim C++ Library<br/>opensim.Model<br/>opensim.Manager<br/>opensim.State"]
    end
    
    subgraph "Support Systems"
        VTgtField["VTgtField<br/>envs/target/v_tgt_field.py:11<br/>Dynamic target generation"]
        HTTPClient["osim.http.client.Client<br/>Remote submission"]
        RedisService["OsimRlRedisService<br/>Parallel evaluation"]
    end
    
    User --> L2M2019
    User --> Examples
    Examples --> L2M2019
    Examples --> Arm2D
    Examples --> HTTPClient
    
    L2M2019 --> OsimEnv
    L2Run --> OsimEnv
    Prosthetics --> OsimEnv
    Arm2D --> OsimEnv
    
    OsimEnv --> OsimModel
    OsimModel --> OpenSim
    
    L2M2019 --> VTgtField
    
    User -.submission.-> HTTPClient
    User -.submission.-> RedisService
```

**Core Three-Layer Architecture**

The system follows a clean three-layer design pattern:

| Layer | Component | File | Responsibility |
|-------|-----------|------|----------------|
| **Integration** | `OsimModel` | [osim/env/osim.py:19-256]() | Wraps OpenSim C++ API, manages simulation state |
| **Interface** | `OsimEnv` | [osim/env/osim.py:266-366]() | Provides OpenAI Gym interface, abstract base for environments |
| **Environment** | `L2M2019Env`, etc. | [osim/env/osim.py:367+]() | Concrete task implementations with specific rewards/termination |

Sources: [osim/env/osim.py:1-366](), [README.md:25-77]()

---

## Challenge Environments

The repository includes four primary environments, each targeting different locomotion challenges:

```mermaid
graph LR
    subgraph "Environment Implementations"
        Arm2D["Arm2DEnv<br/>Tutorial<br/>2 DOF, 6 muscles"]
        L2Run["L2RunEnv<br/>NIPS 2017<br/>9 DOF, 18 muscles"]
        Prosthetics["ProstheticsEnv<br/>NIPS 2018<br/>14 DOF, 19 muscles"]
        L2M2019["L2M2019Env<br/>NeurIPS 2019<br/>8 DOF, 22 muscles"]
    end
    
    Arm2D -.progression.-> L2Run
    L2Run -.progression.-> Prosthetics
    Prosthetics -.progression.-> L2M2019
```

### Environment Comparison

| Environment | Challenge | Model Complexity | Primary Task | Difficulty Progression |
|-------------|-----------|------------------|--------------|------------------------|
| `Arm2DEnv` | Tutorial | 2 DOF, 6 muscles | Reach targets in 2D plane | Simple, educational |
| `L2RunEnv` | NIPS 2017 | 9 DOF, 18 muscles | Run forward as far as possible | 2D locomotion |
| `ProstheticsEnv` | NIPS 2018 | 14 DOF, 19 muscles | Control prosthetic leg for walking | Prosthetic-specific |
| `L2M2019Env` | NeurIPS 2019 | 8 DOF, 22 muscles | Follow velocity commands in 3D | Full 3D navigation |

**Key Features by Environment:**

- **`L2M2019Env`**: Most advanced environment with 3D model, dynamic velocity targets via `VTgtField`, two-round structure (Round 1: right-side targets, Round 2: omnidirectional navigation), and multi-component rewards
- **`ProstheticsEnv`**: Includes prosthetic leg model with velocity tracking objectives
- **`L2RunEnv`**: Original running challenge, distance-based reward
- **`Arm2DEnv`**: Simplified 2D arm for testing and education

Sources: [osim/env/osim.py:367-417](), [README.md:13-21]()

---

## Core Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Env["L2M2019Env"]
    participant OsimEnv
    participant OsimModel
    participant OpenSim["OpenSim C++"]
    participant VTgt["VTgtField"]
    
    User->>Env: reset(seed, difficulty)
    Env->>OsimModel: reset()
    OsimModel->>OpenSim: initializeState()
    OpenSim-->>OsimModel: state
    Env->>VTgt: reset(version, seed)
    VTgt-->>Env: v_tgt_field
    Env->>Env: get_observation()
    Env-->>User: observation
    
    loop Simulation Step
        User->>Env: step(action)
        Env->>Env: action mapping (act2mus)
        Env->>OsimModel: actuate(action_mapped)
        OsimModel->>OpenSim: PrescribedController.setValue()
        Env->>OsimModel: integrate()
        OsimModel->>OpenSim: Manager.integrate()
        OpenSim-->>OsimModel: updated state
        OsimModel->>OsimModel: compute_state_desc()
        Env->>VTgt: update(pose)
        VTgt-->>Env: v_tgt_field, flag_new_target
        Env->>Env: get_reward()
        Env->>Env: is_done()
        Env-->>User: obs, reward, done, info
    end
```

**Step-by-Step Execution:**

1. **Initialization** (`reset()`): Creates OpenSim state, initializes muscles to equilibrium, sets initial pose, generates first velocity target
2. **Action Mapping**: Maps user action vector to muscle order expected by OpenSim model via `act2mus` array [osim/env/osim.py:396]()
3. **Actuation**: Sets muscle activation levels through OpenSim's `PrescribedController` [osim/env/osim.py:92-104]()
4. **Integration**: Advances physics simulation by one timestep (default 0.01s) [osim/env/osim.py:251-256]()
5. **State Description**: Computes comprehensive state including joint positions/velocities, body poses, muscle properties, forces [osim/env/osim.py:122-192]()
6. **Target Update**: Updates velocity target field and checks for target achievement [envs/target/v_tgt_field.py:161-219]()
7. **Reward Calculation**: Computes multi-component reward (alive, footstep, effort, velocity deviation) [osim/env/osim.py:761-823]()
8. **Termination Check**: Determines if episode should end (pelvis height < 0.6m) [osim/env/osim.py:586-588]()

Sources: [osim/env/osim.py:334-356](), [osim/env/osim.py:559-578]()

---

## Key System Components

### 1. OpenSim Integration (`OsimModel`)

The `OsimModel` class [osim/env/osim.py:19-256]() encapsulates all OpenSim-specific operations:

- **Model Loading**: Loads `.osim` model files from `osim/models/` directory
- **State Management**: Wraps `opensim.State` objects with `get_state()` / `set_state()` methods for rollback capability
- **Muscle Control**: Configures `PrescribedController` with constant functions, one per muscle
- **Physics Integration**: Manages `opensim.Manager` with configurable accuracy (default 5e-5)
- **State Description**: Extracts high-level descriptions (joint angles, muscle forces, body positions) from low-level OpenSim state

For detailed documentation, see [OsimModel: OpenSim Integration](#3.1).

### 2. Environment Interface (`OsimEnv`)

The `OsimEnv` base class [osim/env/osim.py:266-366]() provides OpenAI Gym compatibility:

- **Standard Methods**: `reset()`, `step()`, `render()` following Gym conventions
- **Action Space**: Muscle activations in [0, 1] range, size depends on model
- **Observation Space**: Vectorized or dictionary observations with configurable projection
- **Abstract Methods**: `get_reward()` and `is_done()` must be implemented by subclasses

For detailed documentation, see [OsimEnv: Gym Interface](#3.2).

### 3. Target Generation (`VTgtField`)

The `VTgtField` system [envs/target/v_tgt_field.py:11-228]() generates dynamic velocity targets:

- **Four Versions**: Progressive difficulty from constant velocity (v0) to full 360° navigation (v3)
- **Sink-Based Design**: Creates velocity fields that converge to target locations
- **Local Transformation**: Converts global velocity field to agent's body frame for observation
- **Target Achievement**: Detects when agent reaches target and generates new targets

For detailed documentation, see [Target Generation System](#5).

### 4. Submission Systems

Three methods for submitting solutions to challenges:

- **HTTP Client** [examples/submission.py:1-28](): Communicates with AIcrowd grading server via REST API
- **Redis Service**: High-throughput parallel evaluation with timeout handling
- **Docker Containers**: Package complete controller + environment for reproducible evaluation

For detailed documentation, see [Submission Systems](#7).

Sources: [osim/env/osim.py:19-366](), [envs/target/v_tgt_field.py:11-228](), [examples/submission.py:1-28]()

---

## Basic Usage Pattern

```python
from osim.env import L2M2019Env

# Create environment
env = L2M2019Env(visualize=True, difficulty=3, seed=42)

# Reset to initial state
observation = env.reset()
# observation: 339-dimensional vector (242 vtgt + 97 body state)

# Control loop
total_reward = 0.0
for i in range(2500):  # 25 seconds at 0.01s timestep
    # Get action from your controller
    action = my_controller(observation)  # 22-dimensional muscle activations
    
    # Execute action in environment
    observation, reward, done, info = env.step(action)
    total_reward += reward
    
    if done:  # Pelvis height < 0.6m (fall)
        break

print(f"Total reward: {total_reward}")
```

**Key Variables:**

- `observation`: Numpy array (339 dims for L2M2019) or dict with keys like `pelvis`, `r_leg`, `l_leg`, `v_tgt_field`
- `action`: Numpy array (22 dims for L2M2019) with muscle activations in [0, 1]
- `reward`: Float, multi-component reward based on survival, footsteps, velocity tracking, effort
- `done`: Boolean, True when pelvis height < 0.6m or time limit reached
- `info`: Dict with additional diagnostic information

Sources: [README.md:50-77](), [osim/env/osim.py:334-356]()

---

## Design Principles

The repository follows several key design principles:

1. **Separation of Concerns**: Three distinct layers (integration, interface, environment) with clear responsibilities
2. **Gym Compatibility**: Standard `reset()` / `step()` / `render()` interface enables use with any RL framework
3. **Physiological Plausibility**: Uses OpenSim's biomechanically accurate musculoskeletal models rather than simplified abstractions
4. **Flexible Observation Modes**: Supports both vectorized observations (for RL algorithms) and dictionary observations (for human inspection)
5. **State Rollback**: Full state management via `get_state()` / `set_state()` enables trajectory replay and debugging
6. **Configurable Difficulty**: Progressive difficulty levels and multiple environment versions support curriculum learning

Sources: [osim/env/osim.py:9-18](), [osim/env/osim.py:258-265]()

---

## Model Files and Physics

The repository includes several `.osim` model files in `osim/models/`:

- `gait14dof22musc_20170320.osim`: 3D human model for L2M2019Env (8 DOF per leg + torso, 22 muscles)
- `gait14dof22musc_planar_20170320.osim`: 2D version constraining lateral motion
- `gait9dof18musc.osim`: Simplified model for L2RunEnv
- `arm2dof6musc.osim`: 2D arm model for tutorial environment

These models define:
- **Body segments**: Pelvis, femur, tibia, talus, etc.
- **Joints**: PlanarJoint, PinJoint, CustomJoint with coordinate definitions
- **Muscles**: Thelen2003Muscle models with force-length-velocity properties
- **Contact geometry**: Ground contact spheres for feet
- **Constraints**: Joint limits and coordinate ranges

For detailed model documentation, see [OpenSim Model Details](#10.4).

Sources: [osim/env/osim.py:466-468](), [README.md:11-12]()

---

## Challenge Structure: NeurIPS 2019

The primary use case is the NeurIPS 2019 "Learn to Move - Walk Around" challenge:

**Round 1** (Difficulty 2):
- Duration: 10 seconds (1000 steps)
- Targets: Right-side only (±90° from forward)
- Reward: Survival + footstep rewards (velocity tracking, effort penalties)
- Goal: Establish baseline locomotion capability

**Round 2** (Difficulty 3):
- Duration: 25 seconds (2500 steps)
- Targets: Full 360° omnidirectional
- Reward: Round 1 components + 500-point target achievement bonuses
- Goal: Navigation and target reaching

**Research Tracks:**
1. **Neuromechanics Track**: Biomechanics-focused, JNER paper format, model-based solutions
2. **Machine Learning Track**: Algorithm-focused, NeurIPS workshop paper, learning-based solutions

Both tracks require Top 50 qualification and offer $1000 + hardware prizes.

For detailed challenge documentation, see [NeurIPS 2019: Learn to Move - Walk Around](#9.1).

Sources: [README.md:1-10](), [osim/env/osim.py:448-460](), [osim/env/osim.py:762-864]()

---

## Related Documentation

This overview provides a high-level introduction to the repository. For deeper dives into specific components:

- **Installation & Quickstart**: [Getting Started](#2)
- **Architecture Details**: [Core Architecture](#3)
- **Environment Reference**: [Environments Reference](#4)
- **Target System**: [Target Generation System](#5)
- **Rewards**: [Reward Functions](#6)
- **Submission**: [Submission Systems](#7)
- **Control Methods**: [Control Approaches](#8)
- **Challenge Details**: [Challenge Documentation](#9)
- **Advanced Topics**: [Advanced Topics](#10)
- **API Reference**: [API Quick Reference](#12)

Sources: [README.md:92-101](), [docs/index.html:39-51]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Gemfile](docs/Gemfile)
- [docs/_docs/quickstart.md](docs/_docs/quickstart.md)
- [docs/_includes/primary-nav-items.html](docs/_includes/primary-nav-items.html)
- [docs/index.html](docs/index.html)
- [docs/team/index.md](docs/team/index.md)
- [examples/submission.py](examples/submission.py)

</details>



This page provides installation instructions for osim-rl and demonstrates how to create and run your first simulation. For information about the architecture and design of the system, see [Core Architecture](#3). For detailed environment-specific usage, see [Environments Reference](#4).

---

## Prerequisites

**Anaconda** is required to run osim-rl simulations. Anaconda creates a virtual environment with all necessary libraries to avoid conflicts with your operating system's libraries.

Download Anaconda from: https://docs.anaconda.com/anaconda/install/

**Supported Platforms:**

| Platform | Architecture | Status |
|----------|-------------|---------|
| Windows | 64-bit | Supported |
| Linux | 64-bit | Supported |
| macOS | 64-bit | Supported |

Sources: [README.md:27-31](), [docs/_docs/quickstart.md:5-7]()

---

## Installation Process

### Step 1: Create Conda Environment

The conda environment includes the OpenSim package from the `kidzik` and `conda-forge` channels.

**On Windows:**
```bash
conda create -n opensim-rl -c kidzik -c conda-forge opensim python=3.6.1
activate opensim-rl
```

**On Linux/macOS:**
```bash
conda create -n opensim-rl -c kidzik -c conda-forge opensim python=3.6.1
source activate opensim-rl
```

Sources: [README.md:33-43](), [docs/_docs/quickstart.md:9-17]()

### Step 2: Install osim-rl Package

Once the conda environment is activated, install the osim-rl package using pip:

```bash
pip install osim-rl
```

Alternatively, to install from the latest source:
```bash
conda install -c conda-forge lapack git
pip install git+https://github.com/stanfordnmbl/osim-rl.git
```

Sources: [README.md:37-43](), [docs/_docs/quickstart.md:19-22](), [docs/index.html:91-96]()

### Step 3: Verify Installation

Test that the installation was successful by importing the opensim module:

```bash
python -c "import opensim"
```

If this command runs without errors, the installation is complete. If you encounter issues, refer to the FAQ section at http://osim-rl.stanford.edu/docs/faq/

**Important:** You must activate the environment every time you open a new terminal:
- Windows: `activate opensim-rl`
- Linux/macOS: `source activate opensim-rl`

Sources: [README.md:45-47](), [docs/_docs/quickstart.md:24-26]()

---

## Installation Architecture

**Installation Dependencies and Package Structure**

```mermaid
graph TB
    subgraph "Package Sources"
        KidzikChannel["kidzik channel<br/>(OpenSim binaries)"]
        CondaForge["conda-forge channel<br/>(dependencies)"]
        PyPI["PyPI / GitHub<br/>(osim-rl package)"]
    end
    
    subgraph "Conda Environment: opensim-rl"
        Python["Python 3.6.1"]
        OpenSimLib["opensim library<br/>(C++ bindings)"]
        Lapack["lapack<br/>(linear algebra)"]
        OsimRL["osim-rl package"]
    end
    
    subgraph "osim-rl Components"
        OsimEnv["osim.env module<br/>L2M2019Env<br/>L2RunEnv<br/>ProstheticsEnv<br/>Arm2DEnv"]
        OsimHTTP["osim.http.client<br/>Client class"]
        OsimRedis["osim.redis.client<br/>Client class"]
        OsimModel["osim.model<br/>OsimModel class"]
    end
    
    KidzikChannel --> OpenSimLib
    CondaForge --> Lapack
    CondaForge --> Python
    PyPI --> OsimRL
    
    OsimRL --> OsimEnv
    OsimRL --> OsimHTTP
    OsimRL --> OsimRedis
    OsimRL --> OsimModel
    
    OpenSimLib -.required by.-> OsimModel
    Python -.runtime.-> OsimRL
```

Sources: [README.md:27-43](), [docs/_docs/quickstart.md:5-22](), [docs/index.html:81-96]()

---

## Basic Usage

### Running a Random Policy

The simplest way to test the environment is to run a random policy using `env.action_space.sample()`. This example demonstrates the core interaction loop: `reset()`, `step()`, and handling observations and rewards.

```python
from osim.env import L2M2019Env

env = L2M2019Env(visualize=True)
observation = env.reset()
for i in range(200):
    observation, reward, done, info = env.step(env.action_space.sample())
```

**Key Components:**
- `L2M2019Env`: The NeurIPS 2019 challenge environment class
- `visualize=True`: Enables real-time visualization of the simulation
- `env.reset()`: Initializes the environment and returns initial observation
- `env.step(action)`: Advances simulation by one timestep
- `env.action_space.sample()`: Returns a random action vector (muscle activations)

In this example, muscles are activated randomly. Red muscles indicate active muscles, blue muscles indicate inactive muscles.

Sources: [README.md:49-62](), [docs/_docs/quickstart.md:28-41]()

### Running with a Custom Controller

To implement goal-directed behavior, replace random actions with a controller function that maps observations to actions:

```python
from osim.env import L2M2019Env

env = L2M2019Env(visualize=True)
observation = env.reset()

# Example: my_controller is a function that takes observation and returns action
# This could be a neural network, a reflex controller, etc.
# action = my_controller(observation)

total_reward = 0.0
for i in range(200):
    # Replace env.action_space.sample() with your controller
    observation, reward, done, info = env.step(my_controller(observation))
    total_reward += reward
    if done:
        break

print("Total reward %f" % total_reward)
```

**Controller Requirements:**
- **Input**: Observation dictionary (see [Observation Space Construction](#3.3) for structure)
- **Output**: Action vector of muscle activations (22 elements for `L2M2019Env`)
- **Action values**: Range [0, 1] representing muscle activation level

Sources: [README.md:64-77]()

---

## Environment Interaction Flow

**Basic Simulation Loop with Code Entities**

```mermaid
graph LR
    subgraph "User Code"
        Controller["my_controller(observation)<br/>Returns: action array"]
    end
    
    subgraph "osim.env Module"
        L2M2019["L2M2019Env<br/>L2RunEnv<br/>ProstheticsEnv<br/>Arm2DEnv"]
        Reset["reset() method<br/>Returns: observation dict"]
        Step["step(action) method<br/>Returns: obs, reward, done, info"]
    end
    
    subgraph "osim.model Module"
        OsimModel["OsimModel class<br/>OpenSim wrapper"]
    end
    
    subgraph "OpenSim Core"
        SimTK["SimTK/OpenSim<br/>Physics engine"]
        OSIMFile[".osim model files<br/>gait14dof22musc.osim<br/>gait9dof18musc.osim<br/>arm2dof6musc.osim"]
    end
    
    Controller -->|"action vector"| Step
    Step -->|"observation dict"| Controller
    
    Reset --> OsimModel
    Step --> OsimModel
    L2M2019 --> Reset
    L2M2019 --> Step
    
    OsimModel --> SimTK
    SimTK --> OSIMFile
```

Sources: [README.md:52-77](), [docs/_docs/quickstart.md:30-38]()

---

## Environment Comparison Table

| Environment | Class Name | Model File | DOF | Muscles | Primary Use Case |
|-------------|-----------|------------|-----|---------|------------------|
| NeurIPS 2019 | `L2M2019Env` | gait14dof22musc.osim | 8 | 22 | 3D locomotion with velocity tracking |
| Tutorial | `Arm2DEnv` | arm2dof6musc.osim | 2 | 6 | Learning basics, simple reaching tasks |
| NIPS 2018 | `ProstheticsEnv` | gait14dof22musc.osim | 14 | 19 | Prosthetic control, velocity tracking |
| NIPS 2017 | `L2RunEnv` | gait9dof18musc.osim | 9 | 18 | 2D running, distance maximization |

**Which Environment to Use:**
- **Start with `Arm2DEnv`**: Simplest environment for learning the API
- **Use `L2M2019Env`**: Most recent challenge, 3D locomotion with navigation
- **Use `ProstheticsEnv`** or **`L2RunEnv`**: Historical challenges, specific research questions

For detailed documentation of each environment, see [Environments Reference](#4).

Sources: [README.md:3-5]()

---

## Example: Remote Submission

For challenge participation, you can test your controller against the remote grading environment using the HTTP client:

```python
from osim.http.client import Client

# Settings
remote_base = "http://osim-rl-grader.aicrowd.com/"
aicrowd_token = "YOUR_TOKEN_HERE"  # Get from https://www.aicrowd.com

client = Client(remote_base)

# Create environment
observation = client.env_create(aicrowd_token, env_id='L2M2019Env')

while True:
    # action = my_controller(observation)
    action = [0.5] * 22  # Example: constant activation
    [observation, reward, done, info] = client.env_step(action)
    
    if done:
        observation = client.env_reset()
        if not observation:
            break

client.submit()
```

**Key Methods:**
- `client.env_create(token, env_id)`: Creates remote environment instance
- `client.env_step(action)`: Executes action on remote environment
- `client.env_reset()`: Resets remote environment for next trial
- `client.submit()`: Finalizes submission for evaluation

For more submission options including Redis-based and Docker container submissions, see [Submission Systems](#7).

Sources: [examples/submission.py:1-28](), [README.md:81-86]()

---

## Next Steps

After successfully running a basic simulation, you can:

1. **Understand the Architecture**: Learn about `OsimModel` and `OsimEnv` base classes - [Core Architecture](#3)
2. **Explore Environments**: Study specific environment details - [Environments Reference](#4)
3. **Implement Controllers**: Use reflex-based controllers or train learning agents - [Control Approaches](#8)
4. **Submit to Challenges**: Package and submit solutions - [Submission Systems](#7)
5. **Review Challenge Details**: Understand reward structures and evaluation criteria - [Challenge Documentation](#9)

**Common Next Questions:**
- What's in the observation space? → [Observation Space Construction](#3.3)
- How do I control specific muscles? → [Action Space and Muscle Control](#3.4)
- How are rewards calculated? → [Reward Functions](#6)
- How do I train a neural network controller? → [DDPG Training with keras-rl](#8.4)
- How do I create custom environments? → [Creating Custom Environments](#10.2)

Sources: [README.md:92-101]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [examples/submission.py](examples/submission.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



## Purpose and Scope

This document explains the foundational three-layer architecture of osim-rl. The system is structured as a stack where each layer builds upon the previous one:

1. **OpenSim Integration Layer** (`OsimModel`) - wraps the OpenSim C++ physics engine
2. **Gym Interface Layer** (`OsimEnv`) - provides OpenAI Gym compatibility
3. **Environment Implementations** - concrete environments for specific challenges

For detailed information about specific subsystems, see:
- OpenSim model details: [OsimModel: OpenSim Integration](#3.1)
- Gym interface specifics: [OsimEnv: Gym Interface](#3.2)
- Observation construction: [Observation Space Construction](#3.3)
- Action/muscle control: [Action Space and Muscle Control](#3.4)
- Specific environments: [Environments Reference](#4)

---

## Three-Layer Architecture Overview

The osim-rl framework implements a clean separation of concerns through three architectural layers, each defined in [osim/env/osim.py]().

```mermaid
graph TB
    subgraph "Layer 3: Environment Implementations"
        L2M2019["L2M2019Env<br/>(NeurIPS 2019)<br/>lines 367-879"]
        L2Run["L2RunEnv<br/>(NIPS 2017)"]
        Prosthetics["ProstheticsEnv<br/>(NIPS 2018)"]
        Arm2D["Arm2DEnv<br/>(Tutorial)"]
    end
    
    subgraph "Layer 2: Gym Interface"
        OsimEnv["OsimEnv<br/>lines 266-360<br/>• reset() → observation<br/>• step(action) → obs, reward, done, info<br/>• get_observation()<br/>• get_reward() [abstract]<br/>• is_done() [abstract]"]
    end
    
    subgraph "Layer 1: OpenSim Integration"
        OsimModel["OsimModel<br/>lines 19-257<br/>• load model from .osim<br/>• actuate(action)<br/>• integrate()<br/>• compute_state_desc()<br/>• get_state() / set_state()"]
    end
    
    subgraph "External Dependencies"
        GymEnv["gym.Env<br/>OpenAI Gym"]
        OpenSimCpp["opensim.Model<br/>OpenSim C++ API"]
        OsimFiles[".osim Model Files<br/>gait14dof22musc_20170320.osim<br/>gait9dof18musc.osim<br/>arm2dof6musc.osim"]
    end
    
    L2M2019 --> OsimEnv
    L2Run --> OsimEnv
    Prosthetics --> OsimEnv
    Arm2D --> OsimEnv
    
    OsimEnv --> OsimModel
    OsimEnv -.implements.-> GymEnv
    
    OsimModel --> OpenSimCpp
    OsimModel --> OsimFiles
```

**Sources:** [osim/env/osim.py:19-879](), [README.md:52-59]()

---

## Layer 1: OpenSim Integration (`OsimModel`)

The `OsimModel` class [osim/env/osim.py:19-257]() encapsulates all OpenSim-specific operations, isolating the physics engine from higher-level abstractions.

### Primary Responsibilities

| Responsibility | Methods | Description |
|---------------|---------|-------------|
| Model Loading | `__init__(model_path, visualize, integrator_accuracy)` | Loads `.osim` file, initializes OpenSim model |
| State Management | `reset()`, `get_state()`, `set_state(state)` | Initialize, save, and restore simulation states |
| Muscle Actuation | `actuate(action)`, `set_activations(activations)` | Apply muscle excitations via `PrescribedController` |
| Time Integration | `integrate()`, `reset_manager()` | Advance simulation by `stepsize` (default 0.01s) |
| State Description | `compute_state_desc()`, `get_state_desc()` | Extract comprehensive state information |

### Key Attributes

```python
# From osim/env/osim.py:20-35
stepsize = 0.01                    # Integration timestep (seconds)
model = None                       # opensim.Model instance
state = None                       # opensim.State instance
muscleSet = None                   # Model muscles
bodySet = None                     # Model bodies
jointSet = None                    # Model joints
brain = None                       # opensim.PrescribedController
integrator_accuracy = 5e-5         # Integration accuracy tolerance
```

### State Description Structure

The `compute_state_desc()` method [osim/env/osim.py:122-192]() returns a nested dictionary containing:

- `joint_pos`, `joint_vel`, `joint_acc` - Joint coordinate values
- `body_pos`, `body_vel`, `body_acc` - Body positions/velocities in ground frame
- `body_pos_rot`, `body_vel_rot`, `body_acc_rot` - Body rotations (XYZ Euler angles)
- `forces` - Force element outputs (e.g., ground reaction forces)
- `muscles` - Per-muscle activation, fiber length, velocity, force
- `markers` - Marker positions/velocities/accelerations
- `misc` - Mass center position/velocity/acceleration

**Sources:** [osim/env/osim.py:19-257]()

---

## Layer 2: Gym Interface (`OsimEnv`)

The `OsimEnv` class [osim/env/osim.py:266-360]() bridges `OsimModel` to the OpenAI Gym interface, making osim-rl compatible with standard reinforcement learning libraries.

### Abstract Base Class Pattern

`OsimEnv` is an abstract class that inherits from `gym.Env`. It provides the standard RL interface while leaving environment-specific logic to concrete subclasses:

```mermaid
graph LR
    subgraph "Abstract Methods (Must Override)"
        GetReward["get_reward()<br/>→ float"]
        IsDone["is_done()<br/>→ bool"]
    end
    
    subgraph "Implemented Methods"
        Reset["reset(project, obs_as_dict)<br/>→ observation"]
        Step["step(action, project, obs_as_dict)<br/>→ obs, reward, done, info"]
        GetObs["get_observation()<br/>→ vector"]
    end
    
    subgraph "Uses OsimModel"
        Actuate["osim_model.actuate(action)"]
        Integrate["osim_model.integrate()"]
        GetState["osim_model.get_state_desc()"]
    end
    
    Step --> Actuate
    Step --> Integrate
    Step --> GetState
    Step --> GetReward
    Step --> IsDone
    
    Reset --> GetObs
```

### Standard Gym Interface Methods

**`reset(project=True, obs_as_dict=True)`** [osim/env/osim.py:334-341]()
- Initializes `osim_model.state` to starting configuration
- Returns observation (as dict if `obs_as_dict=True`, else as vector)
- If `project=False`, returns raw `state_desc` instead

**`step(action, project=True, obs_as_dict=True)`** [osim/env/osim.py:343-356]()
- Calls `osim_model.actuate(action)` to set muscle excitations
- Calls `osim_model.integrate()` to advance simulation by one timestep
- Computes `reward = get_reward()` (subclass-specific)
- Checks `done = is_done() or (istep >= time_limit)` (subclass-specific termination)
- Returns `[observation, reward, done, info_dict]`

### Action and Observation Spaces

```python
# From osim/env/osim.py:307-312
action_space = ([0.0] * n_muscles, [1.0] * n_muscles)  # Muscle activations ∈ [0,1]
observation_space = (low_bounds, high_bounds)          # Environment-specific

# Converted to gym.spaces.Box via convert_to_gym()
action_space = gym.spaces.Box(low=0.0, high=1.0, shape=(n_muscles,))
observation_space = gym.spaces.Box(low=low_bounds, high=high_bounds)
```

**Sources:** [osim/env/osim.py:266-360](), [osim/env/utils/mygym.py]()

---

## Layer 3: Concrete Environment Implementations

Concrete environments inherit from `OsimEnv` and implement challenge-specific logic. The primary example is `L2M2019Env` [osim/env/osim.py:367-879]().

### Implementation Requirements

Each concrete environment must:

1. **Specify Model Path**: Set `self.model_path` to the `.osim` file
2. **Implement `get_reward()`**: Define reward calculation from `state_desc`
3. **Implement `is_done()`**: Define termination conditions
4. **Override `get_observation()`**: Project `state_desc` to observation vector
5. **Set Observation Space Size**: Define `get_observation_space_size()`

### Example: L2M2019Env Structure

```mermaid
graph TB
    Init["__init__(visualize, integrator_accuracy,<br/>difficulty, seed, report)"]
    
    LoadModel["load_model()<br/>• Sets model_path to gait14dof22musc_20170320.osim<br/>• Creates VTgtField for targets"]
    
    Reset["reset(project, seed, init_pose, obs_as_dict)<br/>• Sets initial pose (INIT_POSE)<br/>• Resets footstep counters<br/>• Calls vtgt.reset()"]
    
    Step["step(action, project, obs_as_dict)<br/>• Maps action via act2mus[22]<br/>• Calls super().step()<br/>• Updates footstep detection<br/>• Updates vtgt field"]
    
    GetReward["get_reward()<br/>• get_reward_1() for Round 1<br/>• get_reward_2() for Round 2<br/>• Computes R_alive + R_footstep"]
    
    IsDone["is_done()<br/>→ pelvis_height < 0.6"]
    
    GetObs["get_observation()<br/>• Flattens v_tgt_field (242 values)<br/>• Adds pelvis state (9 values)<br/>• Adds leg states (44 values each)<br/>Total: 339 values"]
    
    Init --> LoadModel
    LoadModel --> Reset
    Reset --> Step
    Step --> GetReward
    Step --> IsDone
    Step --> GetObs
```

### Available Environments

| Environment | Model File | DOF | Muscles | Purpose |
|------------|-----------|-----|---------|---------|
| `L2M2019Env` | `gait14dof22musc_20170320.osim` | 8 | 22 | NeurIPS 2019 locomotion challenge |
| `L2RunEnv` | `gait9dof18musc.osim` | 9 | 18 | NIPS 2017 running challenge |
| `ProstheticsEnv` | `gait14dof22musc_20170320.osim` | 14 | 19 | NIPS 2018 prosthetic control |
| `Arm2DEnv` | `arm2dof6musc.osim` | 2 | 6 | Tutorial environment |

**Sources:** [osim/env/osim.py:367-879](), [README.md:1-10]()

---

## Simulation Execution Flow

The following diagram shows the complete interaction flow during a typical simulation episode:

```mermaid
sequenceDiagram
    participant User
    participant L2M2019Env
    participant OsimEnv
    participant OsimModel
    participant OpenSim
    
    User->>L2M2019Env: env = L2M2019Env(visualize=True, difficulty=3)
    L2M2019Env->>OsimModel: __init__(model_path, visualize, integrator_accuracy)
    OsimModel->>OpenSim: opensim.Model(model_path)
    OsimModel->>OpenSim: model.initSystem()
    
    User->>L2M2019Env: observation = env.reset()
    L2M2019Env->>OsimModel: osim_model.reset()
    OsimModel->>OpenSim: model.initializeState()
    OsimModel->>OpenSim: model.equilibrateMuscles(state)
    L2M2019Env->>L2M2019Env: vtgt.reset()
    L2M2019Env->>L2M2019Env: get_observation()
    L2M2019Env-->>User: observation dict/vector
    
    User->>L2M2019Env: obs, reward, done, info = env.step(action)
    L2M2019Env->>L2M2019Env: action_mapped = [action[i] for i in act2mus]
    L2M2019Env->>OsimEnv: super().step(action_mapped)
    OsimEnv->>OsimModel: osim_model.actuate(action_mapped)
    OsimModel->>OpenSim: PrescribedController.prescribeControlForActuator()
    OsimEnv->>OsimModel: osim_model.integrate()
    OsimModel->>OpenSim: manager.integrate(stepsize * istep)
    OsimModel-->>OsimEnv: updated state
    OsimEnv->>OsimModel: get_state_desc()
    OsimModel->>OpenSim: model.realizeAcceleration(state)
    OsimModel->>OpenSim: read joints, bodies, muscles, forces
    OsimModel-->>OsimEnv: state_desc dict
    OsimEnv->>L2M2019Env: get_reward()
    L2M2019Env->>L2M2019Env: compute R_alive + R_footstep
    L2M2019Env-->>OsimEnv: reward
    OsimEnv->>L2M2019Env: is_done()
    L2M2019Env->>L2M2019Env: check pelvis_height < 0.6
    L2M2019Env-->>OsimEnv: done
    OsimEnv->>L2M2019Env: get_observation()
    L2M2019Env-->>User: obs, reward, done, info
```

**Sources:** [osim/env/osim.py:334-356](), [README.md:52-77](), [examples/sim_L2M2019_randomrun.py:1-34]()

---

## Usage Example

A complete simulation episode demonstrating the three-layer architecture:

```python
# From README.md:52-77 and examples/sim_L2M2019_randomrun.py
from osim.env import L2M2019Env

# Layer 3: Instantiate concrete environment
env = L2M2019Env(visualize=True, difficulty=3)
# → This creates OsimModel with gait14dof22musc_20170320.osim
# → OsimModel loads OpenSim model and initializes PrescribedController

# Layer 2: Reset (gym.Env interface)
observation = env.reset()
# → Calls osim_model.reset() to initialize state
# → Returns observation vector (339 values for L2M2019Env)

# Simulation loop
for i in range(200):
    # Layer 3: User controller
    action = env.action_space.sample()  # or my_controller(observation)
    
    # Layer 2: Step (gym.Env interface)
    observation, reward, done, info = env.step(action)
    # → Layer 1: osim_model.actuate(action) sets muscle excitations
    # → Layer 1: osim_model.integrate() advances physics by 0.01s
    # → Layer 3: get_reward() computes challenge-specific reward
    # → Layer 3: is_done() checks termination condition
    
    if done:
        break
```

**Sources:** [README.md:52-77](), [examples/sim_L2M2019_randomrun.py:1-34]()

---

## Key Design Principles

### Separation of Concerns

- **OsimModel**: Physics engine operations only, no RL logic
- **OsimEnv**: Standard RL interface, no OpenSim-specific code in public methods
- **Concrete Envs**: Challenge-specific reward/termination/observation logic

### State Management

The `state_desc` dictionary [osim/env/osim.py:122-192]() serves as the boundary between layers:
- OsimModel produces it from OpenSim state
- OsimEnv passes it to subclasses
- Concrete environments project it to observations

### Extensibility

New environments can be created by:
1. Inheriting from `OsimEnv`
2. Implementing three abstract methods: `get_reward()`, `is_done()`, `get_observation()`
3. Setting `model_path` to a `.osim` file

See [Creating Custom Environments](#10.2) for details.

**Sources:** [osim/env/osim.py:10-18](), [osim/env/osim.py:259-265]()

---

# Page: OsimModel: OpenSim Integration

# OsimModel: OpenSim Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)
- [tests/test.env.py](tests/test.env.py)
- [tests/test.manager.py](tests/test.manager.py)
- [tests/test.obstacles.py](tests/test.obstacles.py)
- [tests/test.rollback.py](tests/test.rollback.py)
- [tests/test.segfault.py](tests/test.segfault.py)
- [tests/test.simulation.py](tests/test.simulation.py)

</details>



## Purpose and Scope

`OsimModel` is the foundational class that wraps the OpenSim C++ API, providing a Python interface to biomechanical simulation capabilities. This class handles model loading, state management, muscle actuation, and physics integration. It serves as the bridge between raw OpenSim functionality and the higher-level Gym-compatible environments.

For information about how this class is used by Gym environments, see [OsimEnv: Gym Interface](#3.2). For details on observation space construction from state descriptions, see [Observation Space Construction](#3.3).

**Sources:** [osim/env/osim.py:9-18]()

---

## Architecture Position

`OsimModel` sits at the lowest layer of the osim-rl architecture, directly interfacing with the OpenSim C++ library via Python bindings. The class is instantiated by `OsimEnv` and provides the mechanical substrate for all simulations.

```mermaid
graph TB
    subgraph "Environment Layer"
        L2M2019["L2M2019Env<br/>Reward & termination"]
        L2Run["L2RunEnv"]
        Prosthetics["ProstheticsEnv"]
        Arm2D["Arm2DEnv"]
    end
    
    subgraph "Gym Interface Layer"
        OsimEnv["OsimEnv<br/>reset/step/render<br/>Observation spaces"]
    end
    
    subgraph "OpenSim Integration Layer"
        OsimModel["OsimModel<br/>Model loading<br/>State management<br/>Actuation<br/>Integration"]
    end
    
    subgraph "OpenSim C++ Library"
        Model["opensim.Model"]
        Manager["opensim.Manager"]
        PrescribedController["opensim.PrescribedController"]
        State["opensim.State"]
    end
    
    subgraph "Model Files"
        OsimFiles[".osim files<br/>gait9dof18musc<br/>gait14dof22musc<br/>arm2dof6musc"]
    end
    
    L2M2019 --> OsimEnv
    L2Run --> OsimEnv
    Prosthetics --> OsimEnv
    Arm2D --> OsimEnv
    
    OsimEnv --> OsimModel
    
    OsimModel --> Model
    OsimModel --> Manager
    OsimModel --> PrescribedController
    OsimModel --> State
    
    Model --> OsimFiles
```

**Sources:** [osim/env/osim.py:9-18](), [osim/env/osim.py:266-285]()

---

## Class Structure and Initialization

### Constructor Parameters

The `OsimModel.__init__()` method accepts three parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `model_path` | `str` | Required | Path to .osim model file |
| `visualize` | `bool` | Required | Enable OpenSim visualizer |
| `integrator_accuracy` | `float` | `5e-5` | Numerical integration tolerance |

**Sources:** [osim/env/osim.py:40-41]()

### Initialization Flow

```mermaid
graph TB
    Init["__init__(model_path, visualize, integrator_accuracy)"]
    
    LoadModel["Load opensim.Model(model_path)"]
    InitSystem["model.initSystem()"]
    CreateController["Create opensim.PrescribedController"]
    SetViz["model.setUseVisualizer(visualize)"]
    
    GetSets["Get model component sets:<br/>• muscleSet<br/>• forceSet<br/>• bodySet<br/>• jointSet<br/>• markerSet<br/>• contactGeometrySet"]
    
    AddActuators["For each muscle:<br/>• Create opensim.Constant(1.0)<br/>• brain.addActuator(muscle)<br/>• brain.prescribeControlForActuator(j, func)<br/>• Store maxforces[j]"]
    
    AddController["model.addController(brain)"]
    FinalInit["Final model.initSystem()"]
    
    Init --> LoadModel
    LoadModel --> InitSystem
    InitSystem --> CreateController
    CreateController --> SetViz
    SetViz --> GetSets
    GetSets --> AddActuators
    AddActuators --> AddController
    AddController --> FinalInit
```

**Key implementation details:**

- **Line 42-43:** Model loaded and initial system state created
- **Line 44:** `PrescribedController` instance created and stored in `self.brain`
- **Line 49-54:** Component sets extracted for later access
- **Line 62-68:** Each muscle gets a `Constant` function actuator set to 1.0, with max forces cached
- **Line 72-73:** Controller added to model and system reinitialized

**Sources:** [osim/env/osim.py:40-73]()

---

## Core Component Sets

`OsimModel` provides direct access to OpenSim component sets through member variables:

| Member Variable | OpenSim Type | Purpose |
|----------------|--------------|---------|
| `self.muscleSet` | `MuscleSet` | Access muscle properties and states |
| `self.forceSet` | `ForceSet` | Access forces (contacts, ligaments) |
| `self.bodySet` | `BodySet` | Access rigid body transforms |
| `self.jointSet` | `JointSet` | Access joint coordinates and velocities |
| `self.markerSet` | `MarkerSet` | Access marker positions (motion capture) |
| `self.contactGeometrySet` | `ContactGeometrySet` | Access contact geometry definitions |

These sets are used extensively in `compute_state_desc()` to extract simulation state information.

**Sources:** [osim/env/osim.py:49-54]()

---

## State Management

### State Variables

```mermaid
graph LR
    subgraph "State Objects"
        model_state["self.model_state<br/>Initial system state"]
        state["self.state<br/>Current simulation state"]
    end
    
    subgraph "State Caching"
        state_desc["self.state_desc<br/>Computed state dictionary"]
        prev_state_desc["self.prev_state_desc<br/>Previous state dictionary"]
        state_desc_istep["self.state_desc_istep<br/>Step when state_desc computed"]
    end
    
    subgraph "Time Tracking"
        istep["self.istep<br/>Current timestep counter"]
        stepsize["self.stepsize = 0.01<br/>Integration timestep"]
    end
    
    model_state --> state
    state --> state_desc
    state_desc --> prev_state_desc
    istep --> state_desc_istep
```

**Sources:** [osim/env/osim.py:21-36]()

### State Access Methods

**`get_state()`** - Returns a copy of the current state:
```python
def get_state(self):
    return opensim.State(self.state)
```

**`set_state(state)`** - Restores a previously saved state:
```python
def set_state(self, state):
    self.state = state
    self.istep = int(self.state.getTime() / self.stepsize)
    self.reset_manager()
```

This enables trajectory replay, rollback for error recovery, and parallel search algorithms. The `istep` counter is synchronized with the state's time, and the integration manager must be reinitialized.

**Sources:** [osim/env/osim.py:243-249]()

### Reset Method

The `reset()` method reinitializes the simulation to a clean state:

```mermaid
graph TB
    Reset["reset()"]
    InitState["self.state = model.initializeState()"]
    Equilibrate["model.equilibrateMuscles(self.state)"]
    SetTime["self.state.setTime(0)"]
    ResetStep["self.istep = 0"]
    ResetMgr["reset_manager()"]
    
    Reset --> InitState
    InitState --> Equilibrate
    Equilibrate --> SetTime
    SetTime --> ResetStep
    ResetStep --> ResetMgr
```

- **Line 236:** Creates fresh state from model
- **Line 237:** Equilibrates muscle fiber lengths and activations to a consistent steady state
- **Line 238-239:** Resets time tracking
- **Line 241:** Reinitializes the `opensim.Manager`

**Sources:** [osim/env/osim.py:235-241]()

---

## Muscle Actuation

### Actuation Architecture

Muscles are controlled through OpenSim's `PrescribedController`, which uses constant functions that can be modified at each timestep:

```mermaid
graph TB
    Action["action vector<br/>[0,1] for each muscle"]
    Actuate["actuate(action)"]
    Clip["np.clip(action, 0.0, 1.0)"]
    GetBrain["brain = PrescribedController.safeDownCast<br/>model.getControllerSet().get(0)"]
    GetFuncs["functionSet = brain.get_ControlFunctions()"]
    
    Loop["For j in range(functionSet.getSize()):<br/>• func = Constant.safeDownCast(functionSet.get(j))<br/>• func.setValue(float(action[j]))"]
    
    Action --> Actuate
    Actuate --> Clip
    Clip --> GetBrain
    GetBrain --> GetFuncs
    GetFuncs --> Loop
```

**Sources:** [osim/env/osim.py:92-104]()

### Key Methods

**`actuate(action)`** - Sets muscle control signals:
- **Line 93-94:** Validates no NaN values in action
- **Line 96:** Clips action to [0, 1] interval
- **Line 99-104:** Updates each muscle's constant function value

**`set_activations(activations)`** - Directly modifies muscle activation states:
- **Line 112-113:** Sets activation for each muscle in current state
- **Line 114:** Resets manager to ensure consistency
- Used for initialization or debugging, bypassing the normal activation dynamics

**`get_activations()`** - Retrieves current muscle activations:
- **Line 120:** Returns list of activation values from state

**Sources:** [osim/env/osim.py:92-120]()

### Muscle Strength Modification

The `set_strength(strength)` method allows scaling of maximum isometric forces:

```python
def set_strength(self, strength):
    self.curforces = strength
    for i in range(len(self.curforces)):
        self.muscleSet.get(i).setMaxIsometricForce(
            self.curforces[i] * self.maxforces[i])
```

This multiplies the original `maxforces` (cached during initialization) by the strength factor for each muscle, enabling simulations of different strength levels.

**Sources:** [osim/env/osim.py:201-204](), [osim/env/osim.py:67]()

---

## Integration and Time Stepping

### Integration Manager

The `opensim.Manager` handles numerical integration of the equations of motion:

```mermaid
graph TB
    ResetMgr["reset_manager()"]
    CreateMgr["self.manager = opensim.Manager(self.model)"]
    SetAccuracy["manager.setIntegratorAccuracy(self.integrator_accuracy)"]
    Initialize["manager.initialize(self.state)"]
    
    Integrate["integrate()"]
    IncrStep["self.istep = self.istep + 1"]
    CalcEndtime["endtime = self.stepsize * self.istep"]
    DoIntegrate["self.state = manager.integrate(endtime)"]
    
    ResetMgr --> CreateMgr
    CreateMgr --> SetAccuracy
    SetAccuracy --> Initialize
    
    Integrate --> IncrStep
    IncrStep --> CalcEndtime
    CalcEndtime --> DoIntegrate
```

**Manager Lifecycle:**
- **Line 230-233:** `reset_manager()` creates new `Manager`, sets accuracy, and initializes with current state
- Called after `reset()`, `set_state()`, and `set_activations()` to ensure manager consistency

**Integration:**
- **Line 253:** Increment timestep counter
- **Line 256:** Integrate to time `stepsize * istep` (cumulative time)
- Returns updated state which becomes the new `self.state`

**Sources:** [osim/env/osim.py:230-256]()

### Integration Accuracy

The `integrator_accuracy` parameter (default `5e-5`) controls the error tolerance for the numerical integrator. Smaller values increase accuracy but slow simulation:

```python
def set_integrator_accuracy(self, integrator_accuracy):
    self.integrator_accuracy = integrator_accuracy
```

This can be modified after construction, but requires calling `reset_manager()` to take effect.

**Sources:** [osim/env/osim.py:227-228]()

---

## State Description Retrieval

### State Description Structure

The `compute_state_desc()` method extracts comprehensive simulation information into a nested dictionary:

```mermaid
graph TB
    Compute["compute_state_desc()"]
    Realize["model.realizeAcceleration(self.state)"]
    
    CreateDict["res = {}"]
    
    Joints["res['joint_pos'][name]<br/>res['joint_vel'][name]<br/>res['joint_acc'][name]<br/>For each joint"]
    
    Bodies["res['body_pos'][name]<br/>res['body_vel'][name]<br/>res['body_acc'][name]<br/>res['body_pos_rot'][name]<br/>res['body_vel_rot'][name]<br/>res['body_acc_rot'][name]<br/>For each body"]
    
    Forces["res['forces'][name]<br/>For each force element"]
    
    Muscles["res['muscles'][name]['activation']<br/>res['muscles'][name]['fiber_length']<br/>res['muscles'][name]['fiber_velocity']<br/>res['muscles'][name]['fiber_force']<br/>For each muscle"]
    
    Markers["res['markers'][name]['pos']<br/>res['markers'][name]['vel']<br/>res['markers'][name]['acc']<br/>For each marker"]
    
    Misc["res['misc']['mass_center_pos']<br/>res['misc']['mass_center_vel']<br/>res['misc']['mass_center_acc']"]
    
    Return["return res"]
    
    Compute --> Realize
    Realize --> CreateDict
    CreateDict --> Joints
    CreateDict --> Bodies
    CreateDict --> Forces
    CreateDict --> Muscles
    CreateDict --> Markers
    CreateDict --> Misc
    
    Joints --> Return
    Bodies --> Return
    Forces --> Return
    Muscles --> Return
    Markers --> Return
    Misc --> Return
```

**Sources:** [osim/env/osim.py:122-192]()

### State Description Categories

| Category | Keys | Data Extracted | Lines |
|----------|------|----------------|-------|
| **Joints** | `joint_pos`, `joint_vel`, `joint_acc` | Coordinate values, speeds, accelerations for each DOF | 128-136 |
| **Bodies** | `body_pos`, `body_vel`, `body_acc`, `body_pos_rot`, `body_vel_rot`, `body_acc_rot` | Linear and angular positions, velocities, accelerations in ground frame | 139-154 |
| **Forces** | `forces` | Force element record values (e.g., contact forces) | 157-162 |
| **Muscles** | `muscles` | Activation, fiber length, fiber velocity, fiber force | 165-174 |
| **Markers** | `markers` | Position, velocity, acceleration in ground frame | 177-184 |
| **Misc** | `misc` | System center of mass properties | 187-190 |

**Sources:** [osim/env/osim.py:122-192]()

### Caching and Access

The `get_state_desc()` method implements caching to avoid redundant computation:

```python
def get_state_desc(self):
    if self.state_desc_istep != self.istep:
        self.prev_state_desc = self.state_desc
        self.state_desc = self.compute_state_desc()
        self.state_desc_istep = self.istep
    return self.state_desc
```

- **Line 195:** Check if cached state description is current
- **Line 196:** Save previous state description
- **Line 197-198:** Compute and cache new state description with timestamp

This ensures `compute_state_desc()` is called at most once per timestep, even if multiple observation methods need the state.

**Sources:** [osim/env/osim.py:194-199]()

---

## Component Access Methods

`OsimModel` provides convenience methods for accessing specific components by name:

| Method | Returns | Purpose |
|--------|---------|---------|
| `get_body(name)` | `opensim.Body` | Access body transform and properties |
| `get_joint(name)` | `opensim.Joint` | Access joint coordinates directly |
| `get_muscle(name)` | `opensim.Muscle` | Access muscle properties |
| `get_marker(name)` | `opensim.Marker` | Access marker definitions |
| `get_contact_geometry(name)` | `opensim.ContactGeometry` | Access contact geometry |
| `get_force(name)` | `opensim.Force` | Access force elements |

These methods wrap the underlying OpenSim `get()` calls on the respective sets, providing cleaner access patterns for derived environment classes.

**Sources:** [osim/env/osim.py:206-222]()

---

## Debugging and Introspection

### Verbose Listing

The `list_elements()` method prints all model components when `verbose=True`:

```python
def list_elements(self):
    print("JOINTS")
    for i in range(self.jointSet.getSize()):
        print(i, self.jointSet.get(i).getName())
    print("\nBODIES")
    for i in range(self.bodySet.getSize()):
        print(i, self.bodySet.get(i).getName())
    print("\nMUSCLES")
    for i in range(self.muscleSet.getSize()):
        print(i, self.muscleSet.get(i).getName())
    # ... forces, markers
```

This provides quick inspection of model structure during development.

**Sources:** [osim/env/osim.py:75-90]()

### Action Space Size

```python
def get_action_space_size(self):
    return self.noutput
```

Returns the number of muscles (actuators), used by `OsimEnv` to construct action space specifications.

**Sources:** [osim/env/osim.py:224-225]()

---

## Typical Usage Pattern

The following example from the test suite demonstrates typical `OsimModel` usage:

```mermaid
sequenceDiagram
    participant Test as Test Code
    participant Model as OsimModel
    participant OpenSim as OpenSim C++
    
    Test->>Model: __init__(model_path, visualize, accuracy)
    Model->>OpenSim: Load model, create controller
    
    Test->>Model: reset()
    Model->>OpenSim: initializeState(), equilibrateMuscles()
    
    loop Each timestep
        Test->>Model: actuate(action)
        Model->>OpenSim: Set muscle control values
        
        Test->>Model: integrate()
        Model->>OpenSim: manager.integrate(endtime)
        
        Test->>Model: get_state_desc()
        Model->>OpenSim: Extract joint/body/muscle data
        Model-->>Test: Return state dictionary
    end
    
    Test->>Model: get_state()
    Model-->>Test: Return state copy
    
    Note over Test,Model: Later, for rollback
    Test->>Model: set_state(saved_state)
    Model->>Model: reset_manager()
```

**Sources:** [tests/test.rollback.py:1-21](), [tests/test.manager.py:1-88]()

---

## Integration with Higher Layers

`OsimModel` is instantiated by `OsimEnv.load_model()` and accessed via `self.osim_model`:

```python
# In OsimEnv
def load_model(self, model_path = None):
    if model_path:
        self.model_path = model_path
    self.osim_model = OsimModel(self.model_path, self.visualize, 
                                 integrator_accuracy=self.integrator_accuracy)
```

The environment then delegates to `OsimModel` methods:
- `OsimEnv.reset()` → `osim_model.reset()`
- `OsimEnv.step()` → `osim_model.actuate()` + `osim_model.integrate()`
- `OsimEnv.get_state_desc()` → `osim_model.get_state_desc()`

**Sources:** [osim/env/osim.py:297-301](), [osim/env/osim.py:334-356]()

---

## Error Handling

**NaN Validation:** Both `actuate()` and `set_activations()` validate inputs:

```python
if np.any(np.isnan(action)):
    raise ValueError("NaN passed in the activation vector. "
                     "Values in [0,1] interval are required.")
```

This prevents silent failures from invalid control signals propagating through the simulation.

**Sources:** [osim/env/osim.py:93-94](), [osim/env/osim.py:110-111]()

---

## Implementation Notes

1. **Manager Reinitialization:** The `opensim.Manager` must be reset whenever the state is modified externally (via `set_state()` or `set_activations()`). Failing to do so can cause integration errors.

2. **State Realization:** Before accessing certain state-dependent quantities, `model.realizeAcceleration(self.state)` must be called to compute derived values.

3. **Muscle Equilibration:** `model.equilibrateMuscles(self.state)` adjusts fiber lengths and activations to achieve force equilibrium, preventing transient artifacts at simulation start.

4. **Action Clipping:** Actions are clipped to [0, 1] rather than raising errors, allowing for robust operation with learning algorithms that may temporarily produce out-of-bounds outputs.

**Sources:** [osim/env/osim.py:96](), [osim/env/osim.py:123](), [osim/env/osim.py:237](), [osim/env/osim.py:249]()

---

# Page: OsimEnv: Gym Interface

# OsimEnv: Gym Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



## Purpose and Scope

`OsimEnv` is the abstract base class that provides the OpenAI Gym interface for all osim-rl environments. It serves as the middle layer between the low-level OpenSim physics engine (wrapped by `OsimModel`) and concrete environment implementations like `L2M2019Env`. This class handles the standard reinforcement learning interface (`reset()`, `step()`, `render()`), manages observation and action spaces, and delegates reward calculation and termination logic to subclasses.

For the underlying OpenSim wrapper, see [OsimModel: OpenSim Integration](#3.1). For details on constructing observations from state data, see [Observation Space Construction](#3.3). For action space specifics, see [Action Space and Muscle Control](#3.4).

**Sources:** [osim/env/osim.py:258-360]()

---

## Three-Layer Architecture Position

`OsimEnv` occupies the middle position in the three-layer architecture:

```mermaid
graph TB
    subgraph "Layer 3: Concrete Environments"
        L2M2019["L2M2019Env<br/>reward & termination logic"]
        L2Run["L2RunEnv"]
        Prosthetics["ProstheticsEnv"]
        Arm2D["Arm2DEnv"]
    end
    
    subgraph "Layer 2: Gym Interface"
        OsimEnv["OsimEnv<br/>reset(), step(), render()<br/>observation/action spaces<br/>ABSTRACT: get_reward(), is_done()"]
    end
    
    subgraph "Layer 1: OpenSim Integration"
        OsimModel["OsimModel<br/>actuate(), integrate()<br/>state management"]
    end
    
    subgraph "External Interface"
        GymEnv["gym.Env"]
    end
    
    GymEnv -.implements.-> OsimEnv
    OsimEnv --> OsimModel
    L2M2019 --> OsimEnv
    L2Run --> OsimEnv
    Prosthetics --> OsimEnv
    Arm2D --> OsimEnv
```

**Responsibilities:**
- **Inherited from `gym.Env`**: Standard RL interface contract
- **Implemented by `OsimEnv`**: Space management, state caching, episode control
- **Delegated to `OsimModel`**: Physics simulation, muscle actuation
- **Delegated to subclasses**: Reward calculation, termination conditions, observation construction

**Sources:** [osim/env/osim.py:266-360]()

---

## Class Definition and Properties

### Core Properties

| Property | Type | Purpose |
|----------|------|---------|
| `osim_model` | `OsimModel` | Underlying OpenSim simulation instance |
| `action_space` | `gym.Space` | Valid action range (muscle activations) |
| `observation_space` | `gym.Space` | Valid observation range |
| `spec` | `Spec` | Episode specification (timestep limit) |
| `time_limit` | `float` | Maximum episode duration (default: 1e10) |
| `model_path` | `str` | Path to `.osim` model file |
| `prev_state_desc` | `dict` | Cached previous state description |
| `visualize` | `bool` | Whether to enable OpenSim visualizer |
| `integrator_accuracy` | `float` | Numerical integration tolerance |

**Sources:** [osim/env/osim.py:267-279]()

### Abstract Methods Required by Subclasses

```python
def get_reward(self):
    raise NotImplementedError

def is_done(self):
    return False  # default: never terminate
```

Concrete environments **must** override `get_reward()` and typically override `is_done()` to implement their specific task objectives.

**Sources:** [osim/env/osim.py:286-290]()

---

## Initialization and Model Loading

### Constructor Flow

```mermaid
graph LR
    Init["__init__<br/>(visualize, integrator_accuracy)"]
    LoadModel["load_model()"]
    CreateModel["OsimModel(model_path, ...)"]
    CreateSpaces["action_space, observation_space<br/>from OsimModel"]
    ConvertGym["convert_to_gym()"]
    
    Init --> LoadModel
    LoadModel --> CreateModel
    CreateModel --> CreateSpaces
    CreateSpaces --> ConvertGym
```

**Constructor signature:**
```python
def __init__(self, visualize=True, integrator_accuracy=5e-5):
    self.visualize = visualize
    self.integrator_accuracy = integrator_accuracy
    self.load_model()
```

**Sources:** [osim/env/osim.py:292-295]()

### `load_model()` Method

The `load_model()` method:
1. Instantiates `OsimModel` with the specified `.osim` file
2. Creates a `Spec` object with `timestep_limit`
3. Constructs `action_space` from muscle count
4. Constructs `observation_space` from observation size
5. Converts spaces to Gym-compatible format using `convert_to_gym()`

**Implementation:**
```python
def load_model(self, model_path=None):
    if model_path:
        self.model_path = model_path
        
    self.osim_model = OsimModel(
        self.model_path, 
        self.visualize, 
        integrator_accuracy=self.integrator_accuracy
    )
    
    self.spec = Spec()
    self.spec.timestep_limit = self.time_limit
    
    # Action space: [0, 1] for each muscle
    self.action_space = (
        [0.0] * self.osim_model.get_action_space_size(), 
        [1.0] * self.osim_model.get_action_space_size()
    )
    
    # Observation space: placeholder bounds
    self.observation_space = (
        [0] * self.get_observation_space_size(), 
        [0] * self.get_observation_space_size()
    )
    
    # Convert to gym.Space objects
    self.action_space = convert_to_gym(self.action_space)
    self.observation_space = convert_to_gym(self.observation_space)
```

**Sources:** [osim/env/osim.py:297-312]()

---

## Gym Interface Methods

### `reset()`: Episode Initialization

```mermaid
graph TB
    ResetCall["reset(project=True, obs_as_dict=True)"]
    ResetModel["osim_model.reset()"]
    GetStateDesc["get_state_desc()"]
    GetObsDict["get_observation_dict()"]
    GetObs["get_observation()"]
    Return["return observation"]
    
    ResetCall --> ResetModel
    ResetModel --> GetStateDesc
    GetStateDesc --> ProjectCheck{project?}
    ProjectCheck -->|False| Return
    ProjectCheck -->|True| DictCheck{obs_as_dict?}
    DictCheck -->|True| GetObsDict
    DictCheck -->|False| GetObs
    GetObsDict --> Return
    GetObs --> Return
```

**Method signature and behavior:**
```python
def reset(self, project=True, obs_as_dict=True):
    self.osim_model.reset()
    
    if not project:
        return self.get_state_desc()  # Full state
    if obs_as_dict:
        return self.get_observation_dict()  # Dict format
    return self.get_observation()  # Vector format
```

**Parameters:**
- `project` (`bool`): If `False`, returns full `state_desc` instead of observation
- `obs_as_dict` (`bool`): If `True`, returns observation as dictionary; else as vector

**Sources:** [osim/env/osim.py:334-341]()

### `step()`: Environment Dynamics

The `step()` method implements the standard RL loop: apply action, advance simulation, compute reward, check termination.

```mermaid
graph TB
    StepCall["step(action, project=True, obs_as_dict=True)"]
    CachePrev["prev_state_desc = get_state_desc()"]
    Actuate["osim_model.actuate(action)"]
    Integrate["osim_model.integrate()"]
    GetObs["get observation<br/>(based on project, obs_as_dict)"]
    GetReward["reward = get_reward()"]
    CheckDone["done = is_done() or istep >= timestep_limit"]
    Return["return [obs, reward, done, info]"]
    
    StepCall --> CachePrev
    CachePrev --> Actuate
    Actuate --> Integrate
    Integrate --> GetObs
    GetObs --> GetReward
    GetReward --> CheckDone
    CheckDone --> Return
```

**Implementation:**
```python
def step(self, action, project=True, obs_as_dict=True):
    # Cache previous state for reward calculation
    self.prev_state_desc = self.get_state_desc()
    
    # Apply action and integrate
    self.osim_model.actuate(action)
    self.osim_model.integrate()
    
    # Construct observation
    if project:
        if obs_as_dict:
            obs = self.get_observation_dict()
        else:
            obs = self.get_observation()
    else:
        obs = self.get_state_desc()
    
    # Check termination
    done = (
        self.is_done() or 
        (self.osim_model.istep >= self.spec.timestep_limit)
    )
    
    return [obs, self.get_reward(), done, {}]
```

**Return format:** `[observation, reward, done, info]` (standard Gym tuple)

**Sources:** [osim/env/osim.py:343-356]()

### `render()`: Visualization

The base `render()` method is a no-op. Visualization is controlled by the `visualize` flag passed to the constructor, which enables OpenSim's built-in visualizer during simulation.

```python
def render(self, mode='human', close=False):
    return
```

**Sources:** [osim/env/osim.py:358-359]()

---

## Observation System

`OsimEnv` provides three methods for accessing simulation state, each with different levels of abstraction:

### Observation Methods Comparison

| Method | Return Type | Level | Typical Use |
|--------|-------------|-------|-------------|
| `get_state_desc()` | `dict` | Raw OpenSim state | Debugging, full state access |
| `get_observation_dict()` | `dict` | Structured observation | Human-readable format |
| `get_observation()` | `list`/`np.array` | Flat vector | Neural network input |

```mermaid
graph LR
    StateDesc["get_state_desc()<br/>Complete OpenSim state<br/>joints, bodies, muscles, forces"]
    ObsDict["get_observation_dict()<br/>Task-relevant features<br/>Structured by semantics<br/>DEFAULT: same as state_desc"]
    ObsVec["get_observation()<br/>Flat numerical vector<br/>Neural network ready<br/>DEFAULT: same as state_desc"]
    
    StateDesc -->|"subclass filters"| ObsDict
    ObsDict -->|"subclass flattens"| ObsVec
```

**Sources:** [osim/env/osim.py:314-329]()

### `get_state_desc()`: Full State Access

Delegates to `OsimModel.get_state_desc()` to retrieve the complete simulation state. This includes:
- Joint positions, velocities, accelerations
- Body positions, velocities, accelerations (linear and rotational)
- Muscle activations, fiber lengths, velocities, forces
- Ground reaction forces
- Marker positions and velocities

```python
def get_state_desc(self):
    return self.osim_model.get_state_desc()
```

**Sources:** [osim/env/osim.py:314-315]()

### `get_observation_dict()` and `get_observation()`

The base implementation returns the raw `state_desc`. Concrete environments override these to:
1. Filter relevant state components
2. Apply coordinate transformations (e.g., global → body frame)
3. Normalize values by physical constants
4. Flatten into vector format (for `get_observation()`)

Example from `L2M2019Env`:
- Extracts pelvis state, leg joints, muscle properties, GRFs
- Rotates velocities into body frame using pelvis yaw
- Normalizes forces by body weight, lengths by optimal fiber length
- Flattens into 339-element vector

**Sources:** [osim/env/osim.py:320-329](), [osim/env/osim.py:605-711]()

### `get_prev_state_desc()`: Temporal State Access

Returns the state description from the previous timestep, cached in `prev_state_desc`. Used by reward functions to compute velocity, acceleration, or energy expenditure.

```python
def get_prev_state_desc(self):
    return self.prev_state_desc
```

**Sources:** [osim/env/osim.py:317-318]()

---

## Action Space Management

### Action Space Definition

Actions represent muscle excitations in the range `[0, 1]` for each muscle in the model.

```python
def get_action_space_size(self):
    return self.osim_model.get_action_space_size()
```

The action space is constructed in `load_model()`:
```python
self.action_space = (
    [0.0] * self.osim_model.get_action_space_size(), 
    [1.0] * self.osim_model.get_action_space_size()
)
self.action_space = convert_to_gym(self.action_space)
```

**Sources:** [osim/env/osim.py:307-312](), [osim/env/osim.py:331-332]()

### Action Processing in `step()`

When `step(action)` is called:
1. Action vector is passed to `osim_model.actuate(action)`
2. `OsimModel` validates action (clips to `[0, 1]`, checks for NaN)
3. Action is applied to muscle controllers via `PrescribedController`
4. `osim_model.integrate()` advances simulation by one timestep

**Note:** Some environments (e.g., `L2M2019Env`) apply action remapping via `act2mus` before calling the parent `step()` to reorder muscles according to their conventions.

**Sources:** [osim/env/osim.py:343-356](), [osim/env/osim.py:559-578]()

---

## Episode Control and Time Limiting

### Spec Object and Timestep Limit

The `Spec` class is a simple container for episode configuration:

```python
class Spec(object):
    def __init__(self, *args, **kwargs):
        self.id = 0
        self.timestep_limit = 300
```

**Sources:** [osim/env/osim.py:362-365]()

### Episode Termination Logic

Episodes terminate when either:
1. `is_done()` returns `True` (task-specific failure, e.g., falling)
2. `istep >= spec.timestep_limit` (time limit reached)

```python
done = (
    self.is_done() or 
    (self.osim_model.istep >= self.spec.timestep_limit)
)
```

**Sources:** [osim/env/osim.py:356]()

### Timestep Tracking

The `istep` counter is maintained by `OsimModel` and represents the number of integration steps taken since reset:

```python
self.osim_model.istep  # incremented in integrate()
```

With default `stepsize = 0.01`, each step represents 10ms of simulation time.

**Sources:** [osim/env/osim.py:21](), [osim/env/osim.py:251-256]()

---

## Extending OsimEnv: Subclass Requirements

To create a custom environment, subclass `OsimEnv` and implement:

### Required Implementations

```mermaid
graph TB
    subgraph "Concrete Environment Responsibilities"
        SetModelPath["Set model_path<br/>to .osim file"]
        ImplReward["Implement get_reward()<br/>return float"]
        ImplDone["Implement is_done()<br/>return bool"]
        ImplObsSize["Implement get_observation_space_size()<br/>return int"]
        OverrideObs["Override get_observation()<br/>return list/array"]
        OverrideObsDict["Override get_observation_dict()<br/>return dict"]
    end
    
    subgraph "Optional Overrides"
        CustomReset["Override reset()<br/>custom initialization"]
        CustomStep["Override step()<br/>pre/post-processing"]
        LoadModel["Override load_model()<br/>custom space bounds"]
    end
    
    SetModelPath --> ImplReward
    ImplReward --> ImplDone
    ImplDone --> ImplObsSize
    ImplObsSize --> OverrideObs
    OverrideObs --> OverrideObsDict
```

**Sources:** [osim/env/osim.py:266-360]()

### Minimal Subclass Example

```python
class MyEnv(OsimEnv):
    model_path = 'path/to/model.osim'
    
    def get_reward(self):
        state = self.get_state_desc()
        # Compute reward from state
        return reward_value
    
    def is_done(self):
        state = self.get_state_desc()
        # Check failure condition
        return state['body_pos']['pelvis'][1] < 0.6
    
    def get_observation_space_size(self):
        return 42  # Number of observation features
    
    def get_observation(self):
        state = self.get_state_desc()
        # Extract and flatten relevant features
        return observation_vector
```

### Common Override Patterns

**1. Custom initialization in `reset()`:**
```python
def reset(self, project=True, seed=None, init_pose=None, obs_as_dict=True):
    # Set custom initial state
    self.osim_model.state = self.osim_model.model.initializeState()
    state = self.osim_model.get_state()
    # Modify QQ (positions), QQDot (velocities)
    self.osim_model.set_state(state)
    
    # Call parent reset
    return super(MyEnv, self).reset(project=project, obs_as_dict=obs_as_dict)
```

**2. Action remapping in `step()`:**
```python
def step(self, action, project=True, obs_as_dict=True):
    action_remapped = [action[i] for i in self.act2mus]
    return super(MyEnv, self).step(action_remapped, project=project, obs_as_dict=obs_as_dict)
```

**3. Custom observation space bounds in `load_model()`:**
```python
def load_model(self, model_path=None):
    super(MyEnv, self).load_model(model_path)
    # Define precise bounds for each observation component
    observation_space = np.array([low_bounds, high_bounds])
    self.observation_space = convert_to_gym(observation_space)
```

**Sources:** [osim/env/osim.py:497-552](), [osim/env/osim.py:554-558](), [osim/env/osim.py:559-578]()

---

## State Management Methods

### State Access and Manipulation

`OsimEnv` provides pass-through methods to `OsimModel` for advanced state management:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_state_desc()` | Full state dictionary | `dict` |
| `get_prev_state_desc()` | Previous timestep state | `dict` |
| `osim_model.get_state()` | OpenSim State object | `opensim.State` |
| `osim_model.set_state(state)` | Restore state | `None` |

### Example: State Rollback

```python
# Save state
saved_state = env.osim_model.get_state()

# Take some steps
for _ in range(10):
    env.step(action)

# Restore saved state
env.osim_model.set_state(saved_state)
```

This enables trajectory replay, error recovery, and parallel evaluation. See [State Management and Rollback](#10.1) for details.

**Sources:** [osim/env/osim.py:314-318](), [osim/env/osim.py:243-249]()

---

## Integration with Examples

### Basic Usage Pattern

```python
from osim.env import L2M2019Env

# Create environment
env = L2M2019Env(visualize=True, difficulty=3)

# Reset to initial state
obs_dict = env.reset(project=True, obs_as_dict=True)

# Simulation loop
while True:
    action = policy(obs_dict)  # Your controller
    obs_dict, reward, done, info = env.step(action, project=True, obs_as_dict=True)
    
    if done:
        break
```

**Sources:** [examples/sim_L2M2019_randomrun.py:1-34]()

### Vector vs Dictionary Observations

```python
# Dictionary format (human-readable)
obs_dict = env.reset(obs_as_dict=True)
pelvis_height = obs_dict['pelvis']['height']
right_knee = obs_dict['r_leg']['joint']['knee']

# Vector format (neural network input)
obs_vec = env.reset(obs_as_dict=False)  # 339-element array
network_output = neural_net(obs_vec)
```

**Sources:** [osim/env/osim.py:334-341](), [osim/env/osim.py:677-711]()

### Raw State Access

```python
# Get full OpenSim state
state_desc = env.reset(project=False)

# Access all muscles
for muscle_name, muscle_data in state_desc['muscles'].items():
    print(f"{muscle_name}: activation={muscle_data['activation']}")

# Access all forces
grf_right = state_desc['forces']['foot_r']
```

**Sources:** [osim/env/osim.py:334-341]()

---

## Summary Table: Key Methods

| Method | Purpose | Typical Override |
|--------|---------|------------------|
| `__init__(visualize, integrator_accuracy)` | Initialize environment | Rarely |
| `load_model(model_path)` | Load OpenSim model, create spaces | Yes (for custom bounds) |
| `reset(project, obs_as_dict)` | Initialize episode | Yes (for custom init state) |
| `step(action, project, obs_as_dict)` | Advance simulation | Yes (for action remapping) |
| `get_reward()` | Calculate reward | **Required** |
| `is_done()` | Check termination | **Required** |
| `get_observation()` | Get vector observation | **Required** |
| `get_observation_dict()` | Get dict observation | Optional |
| `get_observation_space_size()` | Observation dimension | **Required** |
| `get_action_space_size()` | Action dimension | Rarely |
| `get_state_desc()` | Full state dictionary | Never |
| `get_prev_state_desc()` | Previous state | Never |
| `render(mode, close)` | Visualization | Rarely |

**Sources:** [osim/env/osim.py:266-360]()

---

# Page: Observation Space Construction

# Observation Space Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



## Purpose and Scope

This page documents how observations are constructed from the OpenSim simulation state and provided to control algorithms. The observation construction process involves extracting raw state information from the OpenSim physics engine, organizing it into a structured dictionary, and transforming it into environment-specific observation vectors or dictionaries suitable for reinforcement learning agents.

For information about the underlying OpenSim integration that provides the raw state data, see [OsimModel: OpenSim Integration](#3.1). For information about how observations fit into the overall Gym interface, see [OsimEnv: Gym Interface](#3.2).

---

## State Description Dictionary (state_desc)

The foundation of observation construction is the `state_desc` dictionary, computed by [`OsimModel.compute_state_desc()`](osim/env/osim.py:122-192). This method extracts comprehensive state information from the OpenSim simulation and organizes it into a hierarchical dictionary structure.

### State Description Structure

```mermaid
graph TB
    subgraph "OpenSim Simulation State"
        SimState["opensim.State<br/>Current simulation state"]
        ModelSets["Model Component Sets<br/>jointSet, bodySet, muscleSet,<br/>forceSet, markerSet"]
    end
    
    subgraph "compute_state_desc()"
        Realize["model.realizeAcceleration(state)<br/>Compute all derivatives"]
        Extract["Extract data from<br/>OpenSim API calls"]
    end
    
    subgraph "state_desc Dictionary"
        JointData["joint_pos, joint_vel, joint_acc<br/>{joint_name: [coordinates]}"]
        BodyData["body_pos, body_vel, body_acc<br/>body_pos_rot, body_vel_rot, body_acc_rot<br/>{body_name: [x, y, z]}"]
        MuscleData["muscles<br/>{muscle_name: {activation, fiber_length,<br/>fiber_velocity, fiber_force}}"]
        ForceData["forces<br/>{force_name: [values]}"]
        MarkerData["markers<br/>{marker_name: {pos, vel, acc}}"]
        MiscData["misc<br/>{mass_center_pos, mass_center_vel,<br/>mass_center_acc}"]
    end
    
    SimState --> Realize
    ModelSets --> Realize
    Realize --> Extract
    Extract --> JointData
    Extract --> BodyData
    Extract --> MuscleData
    Extract --> ForceData
    Extract --> MarkerData
    Extract --> MiscData
```

**Sources:** [osim/env/osim.py:122-192]()

### State Description Components

The `state_desc` dictionary contains the following top-level keys:

| Key | Type | Content |
|-----|------|---------|
| `joint_pos` | `dict` | Joint coordinate values (angles/positions) keyed by joint name |
| `joint_vel` | `dict` | Joint coordinate velocities keyed by joint name |
| `joint_acc` | `dict` | Joint coordinate accelerations keyed by joint name |
| `body_pos` | `dict` | Body positions in ground frame `[x, y, z]` keyed by body name |
| `body_vel` | `dict` | Body linear velocities in ground frame keyed by body name |
| `body_acc` | `dict` | Body linear accelerations in ground frame keyed by body name |
| `body_pos_rot` | `dict` | Body orientations as XYZ Euler angles keyed by body name |
| `body_vel_rot` | `dict` | Body angular velocities keyed by body name |
| `body_acc_rot` | `dict` | Body angular accelerations keyed by body name |
| `forces` | `dict` | Force values (e.g., ground reaction forces) keyed by force name |
| `muscles` | `dict` | Muscle states with sub-dictionaries keyed by muscle name |
| `markers` | `dict` | Marker positions, velocities, accelerations keyed by marker name |
| `misc` | `dict` | Miscellaneous quantities (center of mass properties) |

**Sources:** [osim/env/osim.py:125-191]()

### Joint Data Extraction

Joint data is extracted for each joint in the model's `jointSet`:

```python
for i in range(self.jointSet.getSize()):
    joint = self.jointSet.get(i)
    name = joint.getName()
    res["joint_pos"][name] = [joint.get_coordinates(i).getValue(self.state) 
                               for i in range(joint.numCoordinates())]
    res["joint_vel"][name] = [joint.get_coordinates(i).getSpeedValue(self.state) 
                               for i in range(joint.numCoordinates())]
    res["joint_acc"][name] = [joint.get_coordinates(i).getAccelerationValue(self.state) 
                               for i in range(joint.numCoordinates())]
```

**Sources:** [osim/env/osim.py:128-136]()

### Body Data Extraction

Body data includes both translational and rotational components:

```python
for i in range(self.bodySet.getSize()):
    body = self.bodySet.get(i)
    name = body.getName()
    # Translational (linear) motion
    res["body_pos"][name] = [body.getTransformInGround(self.state).p()[i] for i in range(3)]
    res["body_vel"][name] = [body.getVelocityInGround(self.state).get(1).get(i) for i in range(3)]
    res["body_acc"][name] = [body.getAccelerationInGround(self.state).get(1).get(i) for i in range(3)]
    
    # Rotational motion
    res["body_pos_rot"][name] = [body.getTransformInGround(self.state).R()
                                  .convertRotationToBodyFixedXYZ().get(i) for i in range(3)]
    res["body_vel_rot"][name] = [body.getVelocityInGround(self.state).get(0).get(i) for i in range(3)]
    res["body_acc_rot"][name] = [body.getAccelerationInGround(self.state).get(0).get(i) for i in range(3)]
```

**Sources:** [osim/env/osim.py:139-154]()

### Muscle Data Extraction

Muscle states include activation level and fiber properties:

```python
for i in range(self.muscleSet.getSize()):
    muscle = self.muscleSet.get(i)
    name = muscle.getName()
    res["muscles"][name] = {}
    res["muscles"][name]["activation"] = muscle.getActivation(self.state)
    res["muscles"][name]["fiber_length"] = muscle.getFiberLength(self.state)
    res["muscles"][name]["fiber_velocity"] = muscle.getFiberVelocity(self.state)
    res["muscles"][name]["fiber_force"] = muscle.getFiberForce(self.state)
```

**Sources:** [osim/env/osim.py:165-174]()

### Caching Mechanism

The `state_desc` is cached to avoid redundant computation when accessed multiple times within the same simulation timestep:

```python
def get_state_desc(self):
    if self.state_desc_istep != self.istep:
        self.prev_state_desc = self.state_desc
        self.state_desc = self.compute_state_desc()
        self.state_desc_istep = self.istep
    return self.state_desc
```

**Sources:** [osim/env/osim.py:194-199]()

---

## Observation Construction Pipeline

The transformation from `state_desc` to observations follows a multi-stage pipeline, with environment-specific implementations.

```mermaid
graph LR
    subgraph "OsimModel Layer"
        State["OpenSim State"]
        StateDesc["state_desc dictionary<br/>compute_state_desc()"]
    end
    
    subgraph "OsimEnv Base Layer"
        GetStateDesc["get_state_desc()<br/>Returns state_desc"]
        GetObsDict["get_observation_dict()<br/>Default: returns state_desc"]
        GetObs["get_observation()<br/>Default: returns state_desc"]
    end
    
    subgraph "Environment Implementation"
        EnvStateDesc["Augment state_desc<br/>(e.g., add v_tgt_field)"]
        EnvObsDict["get_observation_dict()<br/>Transform to structured dict"]
        EnvObsVec["get_observation()<br/>Flatten to vector"]
    end
    
    subgraph "Control Algorithm"
        Agent["Agent receives<br/>observation vector or dict"]
    end
    
    State --> StateDesc
    StateDesc --> GetStateDesc
    GetStateDesc --> GetObsDict
    GetObsDict --> GetObs
    GetStateDesc --> EnvStateDesc
    EnvStateDesc --> EnvObsDict
    EnvObsDict --> EnvObsVec
    EnvObsVec --> Agent
```

**Sources:** [osim/env/osim.py:314-327](), [osim/env/osim.py:605-711]()

### Base OsimEnv Methods

The `OsimEnv` base class provides default implementations that simply return the `state_desc`:

```python
def get_state_desc(self):
    return self.osim_model.get_state_desc()

def get_observation(self):
    # Default implementation - environments override this
    return self.osim_model.get_state_desc()

def get_observation_dict(self):
    return self.osim_model.get_state_desc()
```

**Sources:** [osim/env/osim.py:314-326]()

### Environment-Specific Overrides

Concrete environment implementations override these methods to provide task-specific observations. For example, `L2M2019Env` augments the `state_desc` with velocity target field information and transforms the raw state into a structured observation.

**Sources:** [osim/env/osim.py:720-739](), [osim/env/osim.py:605-711]()

---

## L2M2019Env Observation Structure

The `L2M2019Env` provides the most comprehensive observation construction example, featuring coordinate transformations, normalization, and structured organization.

### Augmented State Description

`L2M2019Env.get_state_desc()` augments the base `state_desc` with velocity target field information:

```python
def get_state_desc(self):
    d = super(L2M2019Env, self).get_state_desc()
    if self.difficulty in [0, 1, 2, 3]:
        d['v_tgt_field'] = self.v_tgt_field  # shape: (2, 11, 11)
    return d
```

The `v_tgt_field` is a 2×11×11 array representing target velocity vectors on an 11×11 grid in the pelvis-centric body frame. For details on target generation, see [Target Generation System](#5).

**Sources:** [osim/env/osim.py:720-739]()

### Observation Dictionary Structure

`L2M2019Env.get_observation_dict()` organizes the augmented `state_desc` into a hierarchical dictionary with pelvis state, leg states, and muscle properties:

```mermaid
graph TB
    subgraph "Observation Dictionary"
        VTgt["v_tgt_field<br/>(2, 11, 11) array"]
        
        subgraph "Pelvis State"
            PelvisH["height: scalar"]
            PelvisP["pitch: scalar (+) forward"]
            PelvisR["roll: scalar (+) rightward"]
            PelvisV["vel: [dx, dy, dz, dpitch, droll, dyaw]<br/>in pelvis local frame"]
        end
        
        subgraph "Right Leg (r_leg)"
            RGRF["ground_reaction_forces: [fx, fy, fz]<br/>normalized by bodyweight"]
            RJoint["joint: {hip_abd, hip, knee, ankle}"]
            RDJoint["d_joint: {hip_abd, hip, knee, ankle}"]
            RMuscles["11 muscles: {HAB, HAD, HFL, GLU, HAM,<br/>RF, VAS, BFSH, GAS, SOL, TA}<br/>each with {f, l, v}"]
        end
        
        subgraph "Left Leg (l_leg)"
            LGRF["ground_reaction_forces: [fx, fy, fz]"]
            LJoint["joint: {hip_abd, hip, knee, ankle}"]
            LDJoint["d_joint: {hip_abd, hip, knee, ankle}"]
            LMuscles["11 muscles: {HAB, HAD, HFL, GLU, HAM,<br/>RF, VAS, BFSH, GAS, SOL, TA}<br/>each with {f, l, v}"]
        end
    end
```

**Sources:** [osim/env/osim.py:605-665]()

### Observation Dictionary Components

The observation dictionary has the following structure:

| Key | Shape/Type | Description |
|-----|------------|-------------|
| `v_tgt_field` | (2, 11, 11) | Target velocity vectors in body frame |
| `pelvis` | dict | Pelvis state with `height`, `pitch`, `roll`, `vel` |
| `r_leg` | dict | Right leg state |
| `l_leg` | dict | Left leg state |

Each leg dictionary contains:

| Sub-key | Shape | Description |
|---------|-------|-------------|
| `ground_reaction_forces` | (3,) | Forces [forward, lateral, upward] / bodyweight |
| `joint` | dict | Joint angles: `hip_abd`, `hip`, `knee`, `ankle` |
| `d_joint` | dict | Joint angular velocities |
| `HAB`, `HAD`, `HFL`, `GLU`, `HAM`, `RF`, `VAS`, `BFSH`, `GAS`, `SOL`, `TA` | dict | Muscle states with `f` (force), `l` (length), `v` (velocity) |

**Sources:** [osim/env/osim.py:605-665](), [docs/_docs/nips2019/environment.md:70-90]()

### Observation Vector Flattening

`L2M2019Env.get_observation()` flattens the observation dictionary into a 339-dimensional vector:

```
# Total: 339 dimensions
# v_tgt_field: 2*11*11 = 242 values
# pelvis: 9 values (height, pitch, roll, 6 velocity components)
# per leg (×2):
#   ground_reaction_forces: 3 values
#   joint angles: 4 values
#   joint velocities: 4 values
#   muscles (×11): 3 values each (f, l, v) = 33 values
#   subtotal per leg: 3 + 4 + 4 + 33 = 44 values
# Total: 242 + 9 + 2*44 = 339
```

**Sources:** [osim/env/osim.py:667-711](), [osim/env/osim.py:717-718]()

The flattening order is:
1. Target velocity field (flattened)
2. Pelvis height, pitch, roll
3. Pelvis velocities (6 components, normalized by LENGTH0=1.0 for linear velocities)
4. For each leg (right, then left):
   - Ground reaction forces (3)
   - Joint angles (4)
   - Joint angular velocities (4)
   - For each muscle (11 muscles):
     - Normalized force `f`
     - Normalized length `l`
     - Normalized velocity `v`

**Sources:** [osim/env/osim.py:677-711]()

---

## Coordinate Transformations

A key aspect of observation construction is transforming quantities from the global ground frame to the pelvis-centric local body frame. This makes observations invariant to the absolute position and orientation of the model in the world.

### Pelvis-Centric Frame

The pelvis serves as the reference frame for observations. The transformation involves:

1. **Translational quantities**: Rotated by the pelvis yaw angle
2. **Rotational quantities**: Pitch and roll angles relative to upright posture
3. **Sign conventions**: Adjusted to match anatomical conventions

```mermaid
graph LR
    subgraph "Global Ground Frame"
        GX["X: (+) forward"]
        GY["Y: (+) upward"]
        GZ["Z: (+) rightward"]
    end
    
    subgraph "Pelvis Local Frame"
        LX["dx_local: (+) forward<br/>relative to pelvis orientation"]
        LY["dy_local: (+) leftward<br/>body-centric"]
        LZ["dz_local: (+) upward"]
    end
    
    subgraph "Rotation Function"
        RotFunc["rotate_frame(x, y, yaw)<br/>Returns (x_local, y_local)"]
    end
    
    GX --> RotFunc
    GZ --> RotFunc
    RotFunc --> LX
    RotFunc --> LY
```

**Sources:** [osim/env/osim.py:618-627](), [osim/env/osim.py:634-642]()

### Rotation Implementation

The `rotate_frame` helper function (defined elsewhere but used in observation construction) transforms ground frame coordinates to body frame:

```python
yaw = state_desc['joint_pos']['ground_pelvis'][2]
dx_local, dy_local = rotate_frame(
    state_desc['body_vel']['pelvis'][0],   # ground frame x velocity
    state_desc['body_vel']['pelvis'][2],   # ground frame z velocity
    yaw                                     # pelvis yaw angle
)
dz_local = state_desc['body_vel']['pelvis'][1]  # vertical (unchanged)
```

This ensures that:
- `dx_local` represents forward velocity in the direction the pelvis is facing
- `dy_local` represents lateral velocity (positive = leftward)
- `dz_local` represents vertical velocity (positive = upward)

**Sources:** [osim/env/osim.py:618-627]()

### Ground Reaction Forces Transformation

Ground reaction forces are also transformed to the pelvis local frame:

```python
grf = [f/(self.MASS*self.G) for f in state_desc['forces']['foot_r'][0:3]]
grfx_local, grfy_local = rotate_frame(-grf[0], -grf[2], yaw)

if leg == 'r_leg':
    obs_dict[leg]['ground_reaction_forces'] = [
        grfx_local,   # (+) forward
        grfy_local,   # (+) lateral (rightward)
        -grf[1]       # (+) upward
    ]
```

Note the sign adjustments to match the desired conventions.

**Sources:** [osim/env/osim.py:630-642]()

### Joint Angle Sign Conventions

Joint angles from OpenSim are adjusted to match anatomical conventions:

```python
obs_dict[leg]['joint']['hip_abd'] = -state_desc['joint_pos']['hip_r'][1]  # (+) hip abduction
obs_dict[leg]['joint']['hip'] = -state_desc['joint_pos']['hip_r'][0]      # (+) extension
obs_dict[leg]['joint']['knee'] = state_desc['joint_pos']['knee_r'][0]     # (+) extension
obs_dict[leg]['joint']['ankle'] = -state_desc['joint_pos']['ankle_r'][0]  # (+) extension
```

**Sources:** [osim/env/osim.py:644-655]()

---

## Normalization and Scaling

Observations are normalized to improve learning performance and numerical stability.

### Muscle Property Normalization

Muscle properties are normalized by physiologically meaningful quantities:

| Property | Normalization | Description |
|----------|---------------|-------------|
| `fiber_force` | `Fmax` | Maximum isometric force of the muscle |
| `fiber_length` | `lopt` | Optimal fiber length |
| `fiber_velocity` | `lopt` | Optimal fiber length (velocity in lopt/s) |

```python
obs_dict[leg][MUS]['f'] = state_desc['muscles'][f'{mus}_{side}']['fiber_force'] / self.Fmax[leg][MUS]
obs_dict[leg][MUS]['l'] = state_desc['muscles'][f'{mus}_{side}']['fiber_length'] / self.lopt[leg][MUS]
obs_dict[leg][MUS]['v'] = state_desc['muscles'][f'{mus}_{side}']['fiber_velocity'] / self.lopt[leg][MUS]
```

The normalization parameters `Fmax` and `lopt` are computed during environment initialization:

```python
for leg, side in zip(['r_leg', 'l_leg'], ['r', 'l']):
    self.Fmax[leg] = {}
    self.lopt[leg] = {}
    for MUS, mus in zip(['HAB', 'HAD', 'HFL', 'GLU', 'HAM', 'RF', 'VAS', 'BFSH', 'GAS', 'SOL', 'TA'],
                        ['abd', 'add', 'iliopsoas', 'glut_max', 'hamstrings', 'rect_fem', 'vasti', 
                         'bifemsh', 'gastroc', 'soleus', 'tib_ant']):
        muscle = self.osim_model.muscleSet.get(f'{mus}_{side}')
        self.Fmax[leg][MUS] = muscle.getMaxIsometricForce()
        self.lopt[leg][MUS] = muscle.getOptimalFiberLength()
```

**Sources:** [osim/env/osim.py:661-663](), [osim/env/osim.py:471-482]()

### Ground Reaction Force Normalization

Ground reaction forces are normalized by body weight:

```python
MASS = 75.16460000000001  # kg (from model)
G = 9.80665               # m/s^2

grf = [f/(self.MASS*self.G) for f in state_desc['forces']['foot_r'][0:3]]
```

This produces dimensionless force values where 1.0 represents the body weight.

**Sources:** [osim/env/osim.py:373-374](), [osim/env/osim.py:632]()

### Velocity Normalization

Linear velocities are normalized by `LENGTH0 = 1.0` (leg length):

```python
res.append(obs_dict['pelvis']['vel'][0] / self.LENGTH0)  # forward
res.append(obs_dict['pelvis']['vel'][1] / self.LENGTH0)  # leftward
res.append(obs_dict['pelvis']['vel'][2] / self.LENGTH0)  # upward
```

Angular velocities are used directly without additional normalization.

**Sources:** [osim/env/osim.py:376](), [osim/env/osim.py:690-692]()

---

## Observation Space Bounds

The observation space bounds are defined to guide learning algorithms about the expected range of values.

### L2M2019Env Observation Space

The observation space is defined as a combination of velocity target field bounds and body state bounds:

```python
obs_vtgt_space = np.array([[-10] * 2*11*11, [10] * 2*11*11])
obs_body_space = np.array([[-1.0] * 97, [1.0] * 97])

# Specific bounds for certain components
obs_body_space[:, 0] = [0, 3]                          # pelvis height
obs_body_space[:, 1] = [-np.pi, np.pi]                 # pelvis pitch
obs_body_space[:, 2] = [-np.pi, np.pi]                 # pelvis roll
obs_body_space[:, 3] = [-20, 20]                       # pelvis vel (forward)
obs_body_space[:, 4] = [-20, 20]                       # pelvis vel (leftward)
obs_body_space[:, 5] = [-20, 20]                       # pelvis vel (upward)
obs_body_space[:, 6] = [-10*np.pi, 10*np.pi]          # pelvis angular vel (pitch)
obs_body_space[:, 7] = [-10*np.pi, 10*np.pi]          # pelvis angular vel (roll)
obs_body_space[:, 8] = [-10*np.pi, 10*np.pi]          # pelvis angular vel (yaw)
```

**Sources:** [osim/env/osim.py:418-443]()

### Detailed Body State Bounds

The table below shows the bounds for key observation components:

| Component | Indices | Min | Max | Description |
|-----------|---------|-----|-----|-------------|
| Pelvis height | 0 | 0 | 3 | meters above ground |
| Pelvis pitch | 1 | -π | π | radians |
| Pelvis roll | 2 | -π | π | radians |
| Pelvis velocity | 3-5 | -20 | 20 | m/s (forward, leftward, upward) |
| Pelvis angular velocity | 6-8 | -10π | 10π | rad/s (pitch, roll, yaw) |
| GRF | 9-11, 53-55 | -5 | 5 | multiples of body weight |
| GRF vertical | 11, 55 | -10 | 10 | multiples of body weight |
| Joint angles | various | -π | π/2 | radians (specific ranges vary) |
| Joint velocities | various | -5π | 5π | rad/s |
| Muscle force | various | 0 | 3 | multiples of Fmax |
| Muscle length | various | 0 | 3 | multiples of lopt |
| Muscle velocity | various | -50 | 50 | lopt/s |

**Sources:** [osim/env/osim.py:420-443]()

### Observation Space Construction in load_model

The final observation space is constructed by concatenating the velocity target field space and body state space:

```python
def load_model(self, model_path=None):
    super(L2M2019Env, self).load_model(model_path)
    observation_space = np.concatenate((self.obs_vtgt_space, self.obs_body_space), axis=1)
    self.observation_space = convert_to_gym(observation_space)
```

**Sources:** [osim/env/osim.py:554-557]()

### Observation Clipping

A convenience method is provided to clip observations to the defined bounds:

```python
def get_observation_clipped(self):
    obs = self.get_observation()
    return np.clip(obs, self.observation_space.low, self.observation_space.high)
```

**Sources:** [osim/env/osim.py:713-715]()

---

## Summary

The observation construction pipeline transforms raw OpenSim simulation state into structured, normalized observations suitable for control algorithms:

1. **State Extraction**: `OsimModel.compute_state_desc()` extracts comprehensive state data from OpenSim API
2. **Caching**: `get_state_desc()` caches results to avoid redundant computation
3. **Augmentation**: Environment-specific methods add task-relevant information (e.g., velocity targets)
4. **Transformation**: Coordinate transformations convert global frame to pelvis-centric local frame
5. **Normalization**: Physical quantities are normalized by characteristic scales (Fmax, lopt, body weight)
6. **Structuring**: Data is organized into hierarchical dictionaries or flattened vectors
7. **Bounding**: Observation spaces define expected value ranges for learning algorithms

This architecture provides flexibility for different environments while maintaining a consistent underlying state representation from the physics engine.

**Sources:** [osim/env/osim.py:122-739](), [docs/_docs/nips2019/environment.md:70-90]()

---

# Page: Action Space and Muscle Control

# Action Space and Muscle Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



## Purpose and Scope

This page documents how actions are structured and applied to control the musculoskeletal model in osim-rl environments. It covers the action space definition, muscle ordering conventions, the `act2mus` mapping, and the mechanisms by which action vectors are translated into muscle activations through OpenSim's `PrescribedController`. 

For information about observation space construction, see [Observation Space Construction](#3.3). For the higher-level Gym interface that manages action spaces, see [OsimEnv: Gym Interface](#3.2).

---

## Action Space Definition

The action space in osim-rl environments is a continuous vector where each element represents the activation level of a specific muscle. Action values are bounded in the interval [0, 1], where 0 indicates no activation and 1 indicates full activation.

The action space size varies by environment:
- **L2M2019Env**: 22 muscles (11 per leg)
- **L2RunEnv**: 18 muscles (9 per leg)
- **ProstheticsEnv**: 19 muscles (model dependent)
- **Arm2DEnv**: 6 muscles

The action space is initialized in `OsimEnv` as a Gym-compatible `Box` space with bounds [0, 1] for all dimensions.

**Action Space Initialization Flow:**

```mermaid
graph TD
    OsimEnv["OsimEnv.__init__()"]
    load_model["load_model()"]
    OsimModel["OsimModel"]
    get_size["get_action_space_size()"]
    muscleSet["muscleSet.getSize()"]
    convert["convert_to_gym()"]
    action_space["self.action_space"]
    
    OsimEnv --> load_model
    load_model --> OsimModel
    load_model --> get_size
    get_size --> muscleSet
    muscleSet --> convert
    convert --> action_space
```

**Sources:** [osim/env/osim.py:292-312](), [osim/env/osim.py:224-225]()

---

## Muscle Nomenclature and Ordering

### L2M2019Env Muscles

The L2M2019 environment includes 22 muscles representing the major muscle groups involved in human locomotion. Each leg has 11 muscles:

| Abbreviation | Full Name | Function |
|--------------|-----------|----------|
| HAB | Hip Abductor | Hip abduction |
| HAD | Hip Adductor | Hip adduction |
| HFL | Hip Flexor (iliopsoas) | Hip flexion |
| GLU | Glutei (glut_max) | Hip extension |
| HAM | Hamstrings | Hip extension, knee flexion |
| RF | Rectus Femoris | Hip flexion, knee extension |
| VAS | Vastii | Knee extension |
| BFSH | Biceps Femoris, Short Head | Knee flexion |
| GAS | Gastrocnemius | Knee flexion, ankle extension |
| SOL | Soleus | Ankle extension |
| TA | Tibialis Anterior | Ankle flexion |

The muscles are instantiated symmetrically for right and left legs with suffixes `_r` and `_l` in the OpenSim model file.

**Sources:** [osim/env/osim.py:384-402](), [docs/_docs/nips2019/environment.md:14-34]()

---

## The act2mus Mapping

The `act2mus` array in `L2M2019Env` defines the mapping between action vector indices (the order expected by the controller) and muscle indices in the underlying OpenSim model file.

```python
act2mus = [0, 1, 4, 7, 3, 2, 5, 6, 8, 9, 10, 11, 12, 15, 18, 14, 13, 16, 17, 19, 20, 21]
```

**Mapping Explanation:**

```mermaid
graph LR
    subgraph "Action Vector (Controller Order)"
        A0["0: HAB_r"]
        A1["1: HAD_r"]
        A2["2: HFL_r"]
        A3["3: GLU_r"]
        A4["4: HAM_r"]
        A5["5: RF_r"]
        A6["6: VAS_r"]
        A7["7: BFSH_r"]
        A8["8: GAS_r"]
        A9["9: SOL_r"]
        A10["10: TA_r"]
        A11["11: HAB_l"]
    end
    
    subgraph "OpenSim Model (File Order)"
        M0["0: abd_r"]
        M1["1: add_r"]
        M2["2: hamstrings_r"]
        M3["3: bifemsh_r"]
        M4["4: glut_max_r"]
        M5["5: iliopsoas_r"]
        M6["6: rect_fem_r"]
        M7["7: vasti_r"]
        M8["8: gastroc_r"]
        M9["9: soleus_r"]
        M10["10: tib_ant_r"]
        M11["11: abd_l"]
    end
    
    A0 --> M0
    A1 --> M1
    A2 --> M5
    A3 --> M4
    A4 --> M2
    A5 --> M6
    A6 --> M7
    A7 --> M3
    A8 --> M8
    A9 --> M9
    A10 --> M10
    A11 --> M11
```

This remapping occurs in the `step()` method before passing actions to the parent class:

```python
action_mapped = [action[i] for i in self.act2mus]
```

**Sources:** [osim/env/osim.py:396-402](), [osim/env/osim.py:559-562]()

---

## PrescribedController Architecture

Actions are applied to the OpenSim model through a `PrescribedController` object, which manages time-varying control signals for actuators (muscles).

**Controller Setup Process:**

```mermaid
graph TD
    init["OsimModel.__init__()"]
    create_ctrl["brain = PrescribedController()"]
    iter_muscles["For each muscle in muscleSet"]
    create_func["func = Constant(1.0)"]
    add_actuator["brain.addActuator(muscle)"]
    prescribe["brain.prescribeControlForActuator(j, func)"]
    add_to_model["model.addController(brain)"]
    init_system["model.initSystem()"]
    
    init --> create_ctrl
    create_ctrl --> iter_muscles
    iter_muscles --> create_func
    create_func --> add_actuator
    add_actuator --> prescribe
    prescribe --> iter_muscles
    iter_muscles --> add_to_model
    add_to_model --> init_system
    
    style create_ctrl fill:#f9f9f9
    style add_to_model fill:#f9f9f9
```

Each muscle is assigned a `Constant` function object that holds its activation value. During simulation steps, the `actuate()` method updates these constants with new action values.

**Sources:** [osim/env/osim.py:40-73]()

---

## Applying Actions: The actuate() Method

The `actuate()` method in `OsimModel` is the primary interface for applying actions to the model. It performs validation, clipping, and updates the control functions.

**Action Application Flow:**

```mermaid
sequenceDiagram
    participant Controller
    participant OsimEnv
    participant OsimModel
    participant PrescribedController
    participant Muscle
    
    Controller->>OsimEnv: step(action)
    OsimEnv->>OsimEnv: Remap action via act2mus
    OsimEnv->>OsimModel: actuate(action_mapped)
    OsimModel->>OsimModel: Validate (check for NaN)
    OsimModel->>OsimModel: Clip to [0, 1]
    OsimModel->>PrescribedController: Get ControlFunctions
    loop For each muscle
        OsimModel->>PrescribedController: Get Constant function
        OsimModel->>PrescribedController: setValue(action[j])
    end
    OsimModel->>OsimModel: Store as last_action
    OsimModel->>OsimEnv: Return
    OsimEnv->>OsimModel: integrate()
```

**Implementation Details:**

The method includes safety checks and preprocessing:

1. **NaN Validation**: Raises `ValueError` if any action element is NaN
2. **Clipping**: Ensures all values are in [0.0, 1.0] using `np.clip()`
3. **Function Update**: Retrieves each `Constant` function from the controller and updates its value
4. **State Tracking**: Stores the action in `last_action` for debugging

**Sources:** [osim/env/osim.py:92-104]()

---

## Muscle Activation Constraints

### Value Range

All muscle activations must be in the range [0, 1]:
- **0.0**: Muscle is completely inactive
- **1.0**: Muscle is at maximum activation

The clipping operation ensures this constraint:

```python
action = np.clip(np.array(action), 0.0, 1.0)
```

### NaN Detection

The system explicitly checks for NaN values and raises an exception if detected:

```python
if np.any(np.isnan(action)):
    raise ValueError("NaN passed in the activation vector. Values in [0,1] interval are required.")
```

This prevents silent failures that could occur from malformed controller outputs.

**Sources:** [osim/env/osim.py:93-96]()

---

## Direct Activation Manipulation

### set_activations()

The `set_activations()` method bypasses the `PrescribedController` and directly modifies muscle activation states. This is useful for initialization or when implementing custom muscle activation patterns.

**Key Differences from actuate():**
- Directly modifies the OpenSim state object
- Requires a subsequent call to `reset_manager()` to reinitialize the integrator
- Used less frequently than `actuate()` in typical RL workflows

```mermaid
graph TD
    call["set_activations(activations)"]
    validate["Check for NaN"]
    iterate["For each muscle"]
    set_state["muscle.setActivation(state, value)"]
    reset["reset_manager()"]
    
    call --> validate
    validate --> iterate
    iterate --> set_state
    set_state --> iterate
    iterate --> reset
```

**Sources:** [osim/env/osim.py:109-114]()

### get_activations()

Retrieves the current activation values from the model state:

```python
return [self.muscleSet.get(j).getActivation(self.state) for j in range(self.muscleSet.getSize())]
```

This is useful for:
- Debugging controller behavior
- Implementing custom reward functions based on effort
- Analyzing muscle usage patterns

**Sources:** [osim/env/osim.py:119-120]()

---

## Action Space by Environment

Different environments have different numbers of muscles and thus different action space dimensions:

| Environment | Action Dimensions | Muscles per Leg | Total Muscles |
|-------------|-------------------|-----------------|---------------|
| L2M2019Env | 22 | 11 | 22 (bilateral) |
| L2RunEnv | 18 | 9 | 18 (bilateral) |
| ProstheticsEnv | 19 | Asymmetric | 19 |
| Arm2DEnv | 6 | N/A | 6 |

Each environment may also define custom `act2mus` mappings to align controller conventions with model file orderings.

**Action Space Initialization Code Path:**

```mermaid
graph TD
    subgraph "Environment Initialization"
        EnvInit["L2M2019Env.__init__()"]
        SetModelPath["Set model_path"]
        CallSuper["super().__init__()"]
    end
    
    subgraph "Base Class Setup"
        LoadModel["load_model()"]
        CreateOsimModel["OsimModel(model_path)"]
        GetSize["get_action_space_size()"]
        MuscleCount["muscleSet.getSize()"]
        CreateSpace["Create action_space Box"]
    end
    
    EnvInit --> SetModelPath
    SetModelPath --> CallSuper
    CallSuper --> LoadModel
    LoadModel --> CreateOsimModel
    LoadModel --> GetSize
    GetSize --> MuscleCount
    MuscleCount --> CreateSpace
```

**Sources:** [osim/env/osim.py:462-469](), [osim/env/osim.py:297-312](), [osim/env/osim.py:224-225]()

---

## Usage Examples

### Random Action Sampling

```python
env = L2M2019Env(visualize=True, difficulty=2)
obs = env.reset()

while True:
    action = env.action_space.sample()  # Random action in [0,1]^22
    obs, reward, done, info = env.step(action)
    if done:
        break
```

**Sources:** [examples/sim_L2M2019_randomrun.py:26-33]()

### Controller-Generated Actions

```python
locoCtrl = OsimReflexCtrl(mode='3D', dt=0.01)
env = L2M2019Env(visualize=True, difficulty=2)
obs_dict = env.reset(obs_as_dict=True)

while True:
    action = locoCtrl.update(obs_dict)  # Returns 22-element array
    obs_dict, reward, done, info = env.step(action, obs_as_dict=True)
    if done:
        break
```

**Sources:** [examples/sim_L2M2019_controller1.py:33-51]()

---

## Integration with Simulation Loop

The action application is part of the standard Gym `step()` workflow:

```mermaid
sequenceDiagram
    participant User
    participant OsimEnv
    participant OsimModel
    participant Manager
    
    User->>OsimEnv: step(action)
    OsimEnv->>OsimEnv: Store prev_state_desc
    Note over OsimEnv: Apply act2mus remapping<br/>if needed
    OsimEnv->>OsimModel: actuate(action)
    OsimModel->>OsimModel: Validate and clip
    OsimModel->>OsimModel: Update PrescribedController
    OsimEnv->>OsimModel: integrate()
    OsimModel->>Manager: integrate(stepsize * istep)
    Manager->>Manager: OpenSim forward simulation
    Manager-->>OsimModel: New state
    OsimModel-->>OsimEnv: Updated state
    OsimEnv->>OsimEnv: Compute observation
    OsimEnv->>OsimEnv: Compute reward
    OsimEnv->>OsimEnv: Check is_done()
    OsimEnv-->>User: obs, reward, done, info
```

**Sources:** [osim/env/osim.py:343-356](), [osim/env/osim.py:559-578]()

---

# Page: Environments Reference

# Environments Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [examples/train_190803_1_actor](examples/train_190803_1_actor)
- [examples/train_190803_1_critic](examples/train_190803_1_critic)
- [osim/env/arm.py](osim/env/arm.py)
- [osim/env/osim.py](osim/env/osim.py)
- [osim/http/__init__.py](osim/http/__init__.py)
- [osim/http/client.py](osim/http/client.py)
- [osim/models/gait9dof18musc.osim](osim/models/gait9dof18musc.osim)

</details>



This page provides a comprehensive reference for all simulation environments available in osim-rl. Each environment represents a specific reinforcement learning task with a unique musculoskeletal model, observation space, action space, and reward function.

For implementation details of the base classes that all environments inherit from, see [Core Architecture](#3). For detailed information about specific challenges and competition settings, see [Challenge Documentation](#9).

---

## Environment Overview

The osim-rl repository provides four concrete environment implementations, each targeting different research challenges and use cases. All environments inherit from `OsimEnv` and integrate with OpenAI Gym's interface.

### Available Environments

| Environment | Year | Model | DOF | Muscles | Primary Task | Model File |
|-------------|------|-------|-----|---------|--------------|------------|
| `L2M2019Env` | 2019 | 3D/2D Human | 8 | 22 | Locomotion with navigation | `gait14dof22musc_20170320.osim` |
| `Arm2DEnv` | Tutorial | 2D Arm | 2 | 6 | Target reaching | `arm2dof6musc.osim` |
| `ProstheticsEnv` | 2018 | 3D Human + Prosthetic | 14 | 19 | Prosthetic leg control | Model with prosthetic |
| `L2RunEnv` | 2017 | 3D Human | 9 | 18 | Running | `gait9dof18musc.osim` |

Sources: [osim/env/osim.py:367-872](), [osim/env/arm.py:10-120](), [docs/_docs/nips2019/environment.md:1-100]()

---

## Environment Class Hierarchy

```mermaid
graph TB
    GymEnv["gym.Env<br/>(OpenAI Gym)"]
    OsimEnv["OsimEnv<br/>osim/env/osim.py:266"]
    OsimModel["OsimModel<br/>osim/env/osim.py:19"]
    
    L2M2019["L2M2019Env<br/>osim/env/osim.py:367<br/>obs_space: 339<br/>action_space: 22"]
    Arm2D["Arm2DEnv<br/>osim/env/arm.py:10<br/>obs_space: 16<br/>action_space: 6"]
    Arm2DVec["Arm2DVecEnv<br/>osim/env/arm.py:106<br/>NaN handling"]
    L2Run["L2RunEnv<br/>NIPS 2017<br/>9 DOF, 18 muscles"]
    Prosthetics["ProstheticsEnv<br/>NIPS 2018<br/>14 DOF, 19 muscles"]
    
    VTgtField["VTgtField<br/>envs/target/v_tgt_field.py:11<br/>Dynamic velocity targets"]
    
    GymEnv -.->|implements| OsimEnv
    OsimEnv -->|uses| OsimModel
    OsimEnv -->|abstract methods| GetReward["get_reward()"]
    OsimEnv -->|abstract methods| IsDone["is_done()"]
    OsimEnv -->|abstract methods| GetObs["get_observation()"]
    
    OsimEnv <|-- L2M2019
    OsimEnv <|-- Arm2D
    OsimEnv <|-- L2Run
    OsimEnv <|-- Prosthetics
    Arm2D <|-- Arm2DVec
    
    L2M2019 -->|integrates| VTgtField
    
    style L2M2019 stroke-width:3px
    style Arm2D stroke-width:2px
```

**Diagram: Environment Inheritance Structure**

Each environment inherits from `OsimEnv` and must implement three abstract methods: `get_reward()`, `is_done()`, and `get_observation()`. The `OsimEnv` base class handles the OpenAI Gym interface (`reset()`, `step()`, `render()`) while delegating model-specific logic to `OsimModel`.

Sources: [osim/env/osim.py:19-366](), [osim/env/osim.py:367-872](), [osim/env/arm.py:10-120]()

---

## L2M2019Env Specification

### Overview

`L2M2019Env` is the environment for the NeurIPS 2019 "Learn to Move - Walk Around" challenge. It features a physiologically plausible 3D human model with 8 internal degrees of freedom and 22 Hill-type muscles.

**Class Location:** [osim/env/osim.py:367]()

### Model Configuration

```mermaid
graph LR
    Model["gait14dof22musc_20170320.osim"]
    
    subgraph "Degrees of Freedom (8 per model)"
        HipAbd["hip_abd<br/>(+) abduction"]
        Hip["hip<br/>(+) extension"]
        Knee["knee<br/>(+) extension"]
        Ankle["ankle<br/>(+) plantarflexion"]
    end
    
    subgraph "Muscles (11 per leg)"
        HAB["HAB - hip abductor"]
        HAD["HAD - hip adductor"]
        HFL["HFL - hip flexor"]
        GLU["GLU - glutei"]
        HAM["HAM - hamstrings"]
        RF["RF - rectus femoris"]
        VAS["VAS - vastii"]
        BFSH["BFSH - biceps femoris"]
        GAS["GAS - gastrocnemius"]
        SOL["SOL - soleus"]
        TA["TA - tibialis anterior"]
    end
    
    Model --> HipAbd
    Model --> Hip
    Model --> Knee
    Model --> Ankle
    
    HAB & HAD & HFL --> HipAbd
    GLU & HAM & HFL --> Hip
    RF & VAS & HAM & BFSH --> Knee
    GAS & SOL & TA --> Ankle
```

**Diagram: L2M2019Env Model Structure**

Sources: [osim/env/osim.py:367-466](), [docs/_docs/nips2019/environment.md:14-34]()

### Difficulty Modes

The environment supports four difficulty levels that control simulation duration and target generation:

| Difficulty | Time Limit | Target Version | Description |
|------------|------------|----------------|-------------|
| 0 | 1000 steps (10s) | 0 - Constant velocity | Development/testing |
| 1 | 1000 steps (10s) | 1 - Forward sinks | Training |
| 2 | 1000 steps (10s) | 2 - ±90° sinks | Round 1 evaluation |
| 3 | 2500 steps (25s) | 3 - Full 360° sinks | Round 2 evaluation |

**Configuration:** [osim/env/osim.py:448-460]()

### Observation Space

The observation space consists of 339 elements structured as follows:

```mermaid
graph TD
    ObsSpace["Observation Vector (339)"]
    
    VTgt["v_tgt_field<br/>2×11×11 = 242<br/>Target velocity field"]
    Pelvis["Pelvis State (9)<br/>height, pitch, roll<br/>6 velocity components"]
    
    RLeg["Right Leg (44)"]
    LLeg["Left Leg (44)"]
    
    GRF["Ground Reaction<br/>Forces (3)"]
    Joint["Joint Angles (4)<br/>hip_abd, hip, knee, ankle"]
    DJoint["Joint Velocities (4)"]
    Muscles["Muscle States (33)<br/>11 muscles × 3 properties"]
    
    ObsSpace --> VTgt
    ObsSpace --> Pelvis
    ObsSpace --> RLeg
    ObsSpace --> LLeg
    
    RLeg --> GRF
    RLeg --> Joint
    RLeg --> DJoint
    RLeg --> Muscles
    
    LLeg --> GRF
    LLeg --> Joint
    LLeg --> DJoint
    LLeg --> Muscles
    
    Muscles --> Force["f - fiber force<br/>normalized"]
    Muscles --> Length["l - fiber length<br/>normalized"]
    Muscles --> Velocity["v - fiber velocity<br/>normalized"]
```

**Diagram: L2M2019Env Observation Structure**

The velocity target field is provided in the body frame and represents desired velocities at 121 grid points (11×11) covering ±5 meters in both forward/backward and left/right directions.

**Implementation:** [osim/env/osim.py:677-711](), [osim/env/osim.py:605-665]()

### Action Space

The action space consists of 22 continuous values in `[0, 1]` representing muscle activations. The muscle ordering in the action vector is:

```
[HAB_r, HAD_r, HFL_r, GLU_r, HAM_r, RF_r, VAS_r, BFSH_r, GAS_r, SOL_r, TA_r,
 HAB_l, HAD_l, HFL_l, GLU_l, HAM_l, RF_l, VAS_l, BFSH_l, GAS_l, SOL_l, TA_l]
```

Actions are mapped to the model's internal muscle order via `act2mus`:

**Mapping:** [osim/env/osim.py:396-402](), [osim/env/osim.py:559-562]()

### Initialization and Reset

The environment can be initialized with custom poses:

```python
INIT_POSE = np.array([
    0,      # forward speed
    0,      # rightward speed
    0.94,   # pelvis height
    0,      # trunk lean
    0, 0, 0, 0,  # right leg: hip_abd, hip, knee, ankle
    0, 0, 0, 0   # left leg: hip_abd, hip, knee, ankle
])
```

**Default Initialization:** [osim/env/osim.py:404-416](), [osim/env/osim.py:497-552]()

### Reward Function

The reward structure differs between Round 1 (difficulty 2) and Round 2 (difficulty 3):

**Round 1 Reward:** [osim/env/osim.py:766-823]()
```
R = R_alive + R_step
where:
  R_alive = 0.1 per timestep
  R_step = w_step * Δt - w_vel * ||Δv|| - w_eff * Σ(a²)
```

**Round 2 Reward:** [osim/env/osim.py:825-898]()
```
R = R_alive + R_step + R_target
where:
  R_target = 500 (bonus for reaching target)
```

Weights: `w_step=10`, `w_vel=1` (Round 1) or `3` (Round 2), `w_eff=1`

### Termination Condition

The episode terminates when the pelvis height falls below 0.6 meters:

**Implementation:** [osim/env/osim.py:586-588]()

Sources: [osim/env/osim.py:367-898](), [docs/_docs/nips2019/environment.md:1-100]()

---

## Arm2DEnv Specification

### Overview

`Arm2DEnv` is a simplified tutorial environment featuring a 2D planar arm with 2 degrees of freedom and 6 muscles. The task is to move the hand to randomly generated target positions.

**Class Location:** [osim/env/arm.py:10]()

### Model Configuration

| Component | Specification |
|-----------|---------------|
| Degrees of Freedom | 2 (shoulder, elbow) |
| Muscles | 6 actuators |
| Model File | `arm2dof6musc.osim` |
| Time Limit | 200 steps (2 seconds) |

**Configuration:** [osim/env/arm.py:11-14]()

### Observation Space

The observation vector consists of 16 elements:

```mermaid
graph LR
    Obs["Observation (16)"]
    
    Target["Target Position (2)<br/>target_x, target_y"]
    Joints["Joint States (6)<br/>2 joints × 3 properties"]
    Muscles["Muscle Activations (6)<br/>current activation"]
    Marker["Hand Position (2)<br/>r_radius_styloid marker"]
    
    Obs --> Target
    Obs --> Joints
    Obs --> Muscles
    Obs --> Marker
    
    Joints --> Pos["position"]
    Joints --> Vel["velocity"]
    Joints --> Acc["acceleration"]
```

**Diagram: Arm2DEnv Observation Structure**

**Implementation:** [osim/env/arm.py:16-44]()

### Target Generation

Targets are randomly generated within a reachable workspace:

- **Angular range:** 0 to 120° from horizontal
- **Radial distance:** 0.3 to 0.65 meters
- **Vertical offset:** +0.8 meters

**Implementation:** [osim/env/arm.py:46-62]()

### Reward Function

The reward is based on the squared distance between the hand and target:

```
reward = 1 - (marker_x - target_x)² - (marker_y - target_y)²
```

NaN penalties are applied if the simulation becomes unstable.

**Implementation:** [osim/env/arm.py:93-103]()

### Arm2DVecEnv Variant

`Arm2DVecEnv` extends `Arm2DEnv` with NaN handling for vectorized environments:

- Converts NaN observations to zero
- Converts NaN actions to zero
- Sets `done=True` and applies -10 reward penalty on NaN detection

**Implementation:** [osim/env/arm.py:106-120]()

Sources: [osim/env/arm.py:10-120]()

---

## ProstheticsEnv Specification

### Overview

`ProstheticsEnv` was developed for the NIPS 2018 "AI for Prosthetics" challenge. It features a human model with a prosthetic leg, totaling 14 degrees of freedom and 19 muscles.

### Key Features

| Feature | Value |
|---------|-------|
| Challenge Year | 2018 |
| Degrees of Freedom | 14 |
| Muscles | 19 |
| Task | Velocity tracking with obstacles |
| Target Velocity | 3 m/s |
| Model Options | 3D or 2D |

### Observation Space

The observation includes:
- Pelvis state (position, orientation, velocities)
- Joint angles and velocities for both legs
- Muscle states (forces, lengths, velocities)
- Prosthetic leg joint states
- Target velocity information
- Obstacle positions (when present)

### Reward Function

The reward is primarily based on velocity tracking:

```
reward = -||v_pelvis_x - 3||²
```

Additional penalties apply for falling or excessive deviations.

Sources: Documentation references and high-level diagrams

---

## L2RunEnv Specification

### Overview

`L2RunEnv` was the original environment for the NIPS 2017 "Learning to Run" challenge. It features a simpler model optimized for running tasks.

### Key Features

| Feature | Value |
|---------|-------|
| Challenge Year | 2017 |
| Degrees of Freedom | 9 |
| Muscles | 18 |
| Task | Running distance maximization |
| Model File | `gait9dof18musc.osim` |

### Observation Space

Similar structure to `L2M2019Env` but with:
- 9 joint coordinates
- 18 muscle states
- Simplified body state representation

### Reward Function

The reward is based on forward distance traveled:

```
reward = distance_covered_in_timestep
```

Episodes terminate on falling (pelvis height < threshold).

Sources: [osim/models/gait9dof18musc.osim:1-10](), High-level architecture diagrams

---

## Environment Comparison Matrix

```mermaid
graph TB
    subgraph "Complexity Progression"
        Arm["Arm2DEnv<br/>Simplest<br/>2 DOF, 6 muscles<br/>Tutorial"]
        L2Run["L2RunEnv<br/>Basic Locomotion<br/>9 DOF, 18 muscles<br/>NIPS 2017"]
        Prosthetics["ProstheticsEnv<br/>Prosthetic Control<br/>14 DOF, 19 muscles<br/>NIPS 2018"]
        L2M2019["L2M2019Env<br/>Navigation<br/>8 DOF, 22 muscles<br/>NeurIPS 2019"]
    end
    
    Arm -->|add locomotion| L2Run
    L2Run -->|add prosthetic| Prosthetics
    Prosthetics -->|add navigation| L2M2019
    
    style L2M2019 stroke-width:3px
```

**Diagram: Environment Complexity Progression**

### Selection Guide

| Use Case | Recommended Environment | Reason |
|----------|------------------------|---------|
| Learning osim-rl basics | `Arm2DEnv` | Fastest simulation, simplest model |
| Algorithm prototyping | `Arm2DEnv` or `L2RunEnv` | Quick iteration cycles |
| Locomotion research | `L2M2019Env` | Most sophisticated model |
| Prosthetics research | `ProstheticsEnv` | Includes prosthetic components |
| Competition submission | `L2M2019Env` with appropriate difficulty | Official evaluation environment |

---

## Common Environment Interface

All environments share the following core interface inherited from `OsimEnv`:

### Initialization

```python
env = L2M2019Env(
    visualize=True,           # Enable OpenSim visualizer
    integrator_accuracy=5e-5, # Integration accuracy
    difficulty=3,             # Difficulty level
    seed=None                 # Random seed
)
```

### Reset

```python
obs = env.reset(
    project=True,      # Return projected observation
    seed=None,         # Episode seed
    obs_as_dict=True,  # Return dict vs array
    init_pose=None     # Custom initial pose
)
```

### Step

```python
obs, reward, done, info = env.step(
    action,            # Muscle activations [0,1]
    project=True,      # Return projected observation
    obs_as_dict=True   # Return dict vs array
)
```

**Base Interface:** [osim/env/osim.py:266-360]()

---

## Model Files Reference

The `.osim` model files define the musculoskeletal structure:

| Model File | Environment | Description |
|------------|-------------|-------------|
| `gait14dof22musc_20170320.osim` | `L2M2019Env` | 3D human model with 22 muscles |
| `gait14dof22musc_planar_20170320.osim` | `L2M2019Env` (2D mode) | Planar projection of 3D model |
| `arm2dof6musc.osim` | `Arm2DEnv` | 2D planar arm model |
| `gait9dof18musc.osim` | `L2RunEnv` | Simplified running model |

Model files are stored in `osim/models/` and loaded via:

**Model Loading:** [osim/env/osim.py:297-301](), [osim/env/osim.py:465-468]()

Sources: [osim/env/osim.py:266-366](), [osim/models/gait9dof18musc.osim:1-10]()

---

# Page: L2M2019Env (NeurIPS 2019)

# L2M2019Env (NeurIPS 2019)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [examples/submission.py](examples/submission.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



## Purpose and Scope

This page documents the `L2M2019Env` environment class, which implements the reinforcement learning environment for the NeurIPS 2019 Challenge: "Learn to Move - Walk Around". This environment provides a 3D musculoskeletal human model that must learn to walk or run while following dynamic velocity commands with minimum effort.

For information about the base environment architecture, see [OsimEnv: Gym Interface](#3.2). For details on the target velocity field system used by this environment, see [Target Generation System](#5). For reward function details across environments, see [Reward Functions](#6).

## Environment Overview

`L2M2019Env` extends the `OsimEnv` base class to provide a challenge-specific environment featuring:

- **3D human musculoskeletal model** with 22 muscles (11 per leg) and 8 degrees of freedom (4 per leg)
- **Dynamic velocity targets** generated by the VTgtField system
- **Two competition rounds** with different difficulty levels and objectives
- **Multi-component reward function** balancing survival, footstep quality, velocity tracking, and effort
- **339-dimensional observation space** including target velocity field, body state, and muscle properties

**Sources:** [osim/env/osim.py:367-869](), [README.md:1-121](), [docs/_docs/nips2019/environment.md:1-100]()

## Class Hierarchy

```mermaid
graph TB
    GymEnv["gym.Env<br/>(OpenAI Gym Interface)"]
    OsimEnv["OsimEnv<br/>osim/env/osim.py:266-360"]
    L2M2019Env["L2M2019Env<br/>osim/env/osim.py:367-869"]
    OsimModel["OsimModel<br/>osim/env/osim.py:19-257<br/>OpenSim Integration"]
    VTgtField["VTgtField<br/>envs/target/v_tgt_field.py:11-228<br/>Target Generation"]
    
    GymEnv -.implements.-> OsimEnv
    OsimEnv --> OsimModel
    OsimEnv <|-- L2M2019Env
    L2M2019Env --> VTgtField
    
    L2M2019Env --> Model3D["3D Model<br/>gait14dof22musc_20170320.osim<br/>8 DOF, 22 muscles"]
    L2M2019Env --> Model2D["2D Model<br/>gait14dof22musc_planar_20170320.osim<br/>Planar variant"]
```

**Sources:** [osim/env/osim.py:266-869](), [envs/target/v_tgt_field.py:11-228]()

## Model Specification

### Physical Model

The L2M2019 environment uses a physiologically plausible 3D human model defined in `gait14dof22musc_20170320.osim`:

| Property | Value | Code Reference |
|----------|-------|----------------|
| **Total Mass** | 75.16 kg | `MASS = 75.16460000000001` [osim/env/osim.py:373]() |
| **Gravity** | 9.80665 m/s² | `G = 9.80665` [osim/env/osim.py:374]() |
| **Reference Length** | 1.0 m | `LENGTH0 = 1` [osim/env/osim.py:376]() |
| **Model Type** | 3D (default) or 2D | `model = '3D'` [osim/env/osim.py:370]() |

### Degrees of Freedom (8 total, 4 per leg)

```mermaid
graph LR
    subgraph "Right Leg (4 DOF)"
        R_HAbd["hip_abd<br/>(+) abduction"]
        R_Hip["hip<br/>(+) extension"]
        R_Knee["knee<br/>(+) extension"]
        R_Ankle["ankle<br/>(+) plantarflexion"]
    end
    
    subgraph "Left Leg (4 DOF)"
        L_HAbd["hip_abd<br/>(+) abduction"]
        L_Hip["hip<br/>(+) extension"]
        L_Knee["knee<br/>(+) extension"]
        L_Ankle["ankle<br/>(+) plantarflexion"]
    end
    
    Pelvis["Pelvis<br/>(fixed trunk lean)"] --> R_HAbd
    Pelvis --> L_HAbd
```

**Sources:** [docs/_docs/nips2019/environment.md:14-35](), [osim/env/osim.py:404-416]()

### Muscles (22 total, 11 per leg)

The environment includes 11 muscle groups per leg, with a mapping between anatomical names and controller abbreviations:

| Abbreviation | Full Name | Function |
|--------------|-----------|----------|
| **HAB** | Hip Abductor (`abd`) | Hip abduction |
| **HAD** | Hip Adductor (`add`) | Hip adduction |
| **HFL** | Hip Flexor (`iliopsoas`) | Hip flexion |
| **GLU** | Glutei (`glut_max`) | Hip extension |
| **HAM** | Hamstrings (`hamstrings`) | Hip extension, knee flexion (biarticular) |
| **RF** | Rectus Femoris (`rect_fem`) | Hip flexion, knee extension (biarticular) |
| **VAS** | Vastii (`vasti`) | Knee extension |
| **BFSH** | Biceps Femoris Short Head (`bifemsh`) | Knee flexion |
| **GAS** | Gastrocnemius (`gastroc`) | Knee flexion, ankle extension (biarticular) |
| **SOL** | Soleus (`soleus`) | Ankle extension |
| **TA** | Tibialis Anterior (`tib_ant`) | Ankle flexion |

The `dict_muscle` and `act2mus` mappings handle translation between action space ordering and OpenSim model ordering:

```python
# Action order: HAB, HAD, HFL, GLU, HAM, RF, VAS, BFSH, GAS, SOL, TA
# OpenSim order: HAB, HAD, HAM, BFSH, GLU, HFL, RF, VAS, GAS, SOL, TA
act2mus = [0, 1, 4, 7, 3, 2, 5, 6, 8, 9, 10, 11, 12, 15, 18, 14, 13, 16, 17, 19, 20, 21]
```

**Sources:** [osim/env/osim.py:384-402](), [docs/_docs/nips2019/environment.md:23-34]()

## Difficulty Levels

The environment supports four difficulty levels that control the simulation duration and target velocity field complexity:

```mermaid
graph LR
    D0["Difficulty 0<br/>Constant Forward<br/>1000 steps (10s)"]
    D1["Difficulty 1<br/>Forward Sinks<br/>1000 steps (10s)"]
    D2["Difficulty 2<br/>Round 1<br/>Right-side Targets<br/>1000 steps (10s)"]
    D3["Difficulty 3<br/>Round 2<br/>Omnidirectional<br/>2500 steps (25s)"]
    
    D0 --> |Training| D1
    D1 --> |Training| D2
    D2 --> |Competition| D3
```

| Difficulty | Description | Duration | Target Direction | VTgt Version |
|------------|-------------|----------|------------------|--------------|
| **0** | Constant forward velocity (1.4 m/s, 0) | 10 sec | N/A | ver00 (constant) |
| **1** | Forward sinks for walking | 10 sec | Forward (0°) | ver01 |
| **2** | Round 1: Right-side targets | 10 sec | ±90° range | ver02 |
| **3** | Round 2: Full navigation | 25 sec | Full 360° | ver03 |

The difficulty is set via `set_difficulty()` which updates both `time_limit` and the VTgtField version:

**Sources:** [osim/env/osim.py:448-460](), [envs/target/v_tgt_field.py:14-56](), [docs/_docs/nips2019/environment.md:36-38]()

## Round 1 vs Round 2

### Round 1 (Difficulty 2)

**Objective:** Establish baseline locomotion capability

| Property | Value |
|----------|-------|
| Duration | 10 seconds (1000 timesteps) |
| Target Direction | Right side only (-90° to +90°) |
| Target Bonus | Not awarded |
| Reward Components | `R_alive + R_step` |
| Velocity Weight | 1.0 |

### Round 2 (Difficulty 3)

**Objective:** Full navigation with target reaching

| Property | Value |
|----------|-------|
| Duration | 25 seconds (2500 timesteps) |
| Target Direction | Full 360° range |
| Target Bonus | 500 points (up to 2 times) |
| Reward Components | `R_alive + R_step + R_target` |
| Velocity Weight | 3.0 (increased emphasis) |

**Target Reaching Mechanism:**
- Model must stay within `r_target = 0.3` meters of sink for 2-4 seconds
- First target reached: 500 points + new target generated
- Second target reached: 500 points + end of episode
- Flag `flag_new_v_tgt_field` signals when target is achieved

**Sources:** [osim/env/osim.py:448-460](), [osim/env/osim.py:825-869](), [docs/_docs/nips2019/environment.md:40-69](), [envs/target/v_tgt_field.py:176-190]()

## Observation Space

### Structure and Dimensionality

The observation space is a 339-dimensional vector consisting of:

```mermaid
graph TB
    Obs["Observation Vector<br/>339 dimensions"]
    
    Obs --> VTgt["v_tgt_field<br/>242 dimensions<br/>2×11×11 grid"]
    Obs --> Pelvis["Pelvis State<br/>9 dimensions"]
    Obs --> RLeg["Right Leg<br/>44 dimensions"]
    Obs --> LLeg["Left Leg<br/>44 dimensions"]
    
    Pelvis --> P1["height (1)"]
    Pelvis --> P2["pitch, roll (2)"]
    Pelvis --> P3["velocities (6)"]
    
    RLeg --> RL1["GRF (3)"]
    RLeg --> RL2["Joint angles (4)"]
    RLeg --> RL3["Joint velocities (4)"]
    RLeg --> RL4["11 muscles × 3 (33)"]
    
    LLeg --> LL1["GRF (3)"]
    LLeg --> LL2["Joint angles (4)"]
    LLeg --> LL3["Joint velocities (4)"]
    LLeg --> LL4["11 muscles × 3 (33)"]
```

Total: 242 + 9 + 2×(3 + 4 + 4 + 33) = **339 dimensions**

### Observation Dictionary Structure

The environment provides observations as a dictionary (when `obs_as_dict=True`) or as a flattened vector:

```python
obs_dict = {
    'v_tgt_field': np.ndarray,      # shape (2, 11, 11) - target velocities in body frame
    'pelvis': {
        'height': float,             # pelvis height (m)
        'pitch': float,              # trunk pitch (rad)
        'roll': float,               # trunk roll (rad)
        'vel': [float] * 6          # [forward, leftward, upward, pitch_vel, roll_vel, yaw_vel]
    },
    'r_leg': {
        'ground_reaction_forces': [float] * 3,    # [forward, rightward, upward] / bodyweight
        'joint': {
            'hip_abd': float,        # hip abduction angle (rad)
            'hip': float,            # hip extension angle (rad)
            'knee': float,           # knee extension angle (rad)
            'ankle': float           # ankle extension angle (rad)
        },
        'd_joint': { ... },          # joint velocities (rad/s)
        'HAB': {'f': float, 'l': float, 'v': float},  # force, length, velocity (normalized)
        'HAD': { ... },
        # ... 11 muscles total
    },
    'l_leg': { ... }                 # Same structure as r_leg
}
```

### Observation Bounds

The observation space bounds are defined with physically meaningful ranges:

| Component | Lower | Upper | Notes |
|-----------|-------|-------|-------|
| Pelvis height | 0.0 m | 3.0 m | Termination at < 0.6 m |
| Pelvis pitch/roll | -π rad | π rad | |
| Pelvis velocities | -20 m/s | 20 m/s | Linear |
| Angular velocities | -10π rad/s | 10π rad/s | |
| Ground reaction forces | -10 | 10 | Normalized by bodyweight |
| Joint angles | Joint-specific | Joint-specific | See [osim/env/osim.py:433-436]() |
| Muscle forces | 0 | 3 | Normalized by max isometric force |
| Muscle lengths | 0 | 3 | Normalized by optimal length |
| Muscle velocities | -50 | 50 | Normalized by optimal length/s |

**Sources:** [osim/env/osim.py:605-711](), [osim/env/osim.py:418-443](), [docs/_docs/nips2019/environment.md:70-93]()

## Action Space

### Muscle Activation Vector

The action space consists of 22 continuous values in [0, 1], representing muscle activations for 11 muscles per leg:

| Index | Muscle (Right) | Index | Muscle (Left) |
|-------|---------------|-------|--------------|
| 0 | HAB_r | 11 | HAB_l |
| 1 | HAD_r | 12 | HAD_l |
| 2 | HFL_r | 13 | HFL_l |
| 3 | GLU_r | 14 | GLU_l |
| 4 | HAM_r | 15 | HAM_l |
| 5 | RF_r | 16 | RF_l |
| 6 | VAS_r | 17 | VAS_l |
| 7 | BFSH_r | 18 | BFSH_l |
| 8 | GAS_r | 19 | GAS_l |
| 9 | SOL_r | 20 | SOL_l |
| 10 | TA_r | 21 | TA_l |

### Action Mapping

Actions are automatically remapped from the controller ordering to OpenSim model ordering using `act2mus`:

```python
# In step() method
action_mapped = [action[i] for i in self.act2mus]
```

This allows controllers to use a more intuitive muscle ordering while the underlying model uses its native ordering.

**Sources:** [osim/env/osim.py:396-402](), [osim/env/osim.py:559-563](), [docs/_docs/nips2019/environment.md:91-93]()

## Initialization and Configuration

### Constructor Parameters

```python
L2M2019Env(
    visualize=True,          # Enable OpenSim visualizer
    integrator_accuracy=5e-5, # Integration accuracy
    difficulty=3,            # Difficulty level (0-3)
    seed=None,               # Random seed for VTgtField
    report=None              # File prefix for logging
)
```

### Initialization Flow

```mermaid
graph TB
    Init["__init__()"]
    Init --> LoadModel["Load .osim model<br/>gait14dof22musc_20170320.osim"]
    LoadModel --> SetupMuscles["Extract muscle properties<br/>Fmax, lopt for normalization"]
    SetupMuscles --> SetDiff["set_difficulty(difficulty)<br/>Set time_limit"]
    SetDiff --> CreateVTgt["Create VTgtField<br/>version=difficulty"]
    CreateVTgt --> Ready["Environment Ready"]
    
    Reset["reset()"] --> InitState["Initialize OpenSim state<br/>Apply INIT_POSE"]
    InitState --> Equilibrate["equilibrateMuscles()"]
    Equilibrate --> VTgtReset["vtgt.reset()<br/>Generate first target"]
    VTgtReset --> UpdateField["Update v_tgt_field"]
    UpdateField --> ReturnObs["Return initial observation"]
```

### Initial Pose

The default initial pose is specified in `INIT_POSE`:

```python
INIT_POSE = np.array([
    0,           # forward speed (m/s)
    0,           # rightward speed (m/s)
    0.94,        # pelvis height (m)
    0*π/180,     # trunk lean (rad)
    0*π/180,     # [right] hip adduct
    0*π/180,     # hip flex
    0*π/180,     # knee extend
    0*π/180,     # ankle flex
    0*π/180,     # [left] hip adduct
    0*π/180,     # hip flex
    0*π/180,     # knee extend
    0*π/180      # ankle flex
])
```

Custom initial poses can be provided via `reset(init_pose=...)`.

**Sources:** [osim/env/osim.py:462-495](), [osim/env/osim.py:497-552](), [osim/env/osim.py:404-416]()

## Reward Structure

### Round 1 Reward Function

The Round 1 reward function (`get_reward_1()`) consists of two main components:

```
R_total = R_alive + R_step

where:
  R_alive = 0.1 per timestep
  R_step = Σ(w_footstep × r_step - w_v_tgt × c_vel - w_effort × c_eff)
```

#### Reward Component Weights

| Component | Weight | Variable Name |
|-----------|--------|---------------|
| Footstep reward | 10.0 | `d_reward['weight']['footstep']` |
| Velocity deviation | 1.0 | `d_reward['weight']['v_tgt']` |
| Effort cost | 1.0 | `d_reward['weight']['effort']` |

#### Footstep Reward Calculation

```mermaid
graph TB
    Step["step() called<br/>dt = 0.01s"]
    Step --> UpdateFS["update_footstep()<br/>Detect new footsteps"]
    UpdateFS --> CheckNew{"footstep['new']<br/>== True?"}
    
    CheckNew -->|No| Accumulate["Accumulate:<br/>- effort += Σ(activation²)×dt<br/>- del_v += (v_body - v_tgt)×dt<br/>- del_t += dt"]
    
    CheckNew -->|Yes| CalcFS["Calculate footstep reward:<br/>r_step = w_footstep × del_t<br/>c_vel = w_v_tgt × ||del_v||/L0<br/>c_eff = w_effort × effort"]
    CalcFS --> ApplyReward["reward = r_step - c_vel - c_eff<br/>Reset accumulators"]
    
    Accumulate --> Continue["Continue episode"]
    ApplyReward --> Continue
```

**Footstep Detection Logic:**
```python
# Ground reaction force threshold: 5% of body weight
r_contact = forces['foot_r'][1] < -0.05 * (MASS * G)
l_contact = forces['foot_l'][1] < -0.05 * (MASS * G)

# New footstep when either foot makes new contact
footstep['new'] = (not prev_r_contact and r_contact) or 
                  (not prev_l_contact and l_contact)
```

### Round 2 Reward Function

Round 2 (`get_reward_2()`) adds target reaching bonuses:

```
R_total = R_alive + R_step + R_target

where:
  R_target = 500 when target reached (up to 2 times)
```

#### Target Reaching Conditions

1. Model stays within `r_target = 0.3` m of sink position
2. Accumulate time: `t_target += dt` while in range
3. When `t_target > t0_target` (2-4 seconds randomly chosen):
   - Award 500 points
   - Generate new target (for first target only)
   - Reset `t_target = 0`

**Modified Weights for Round 2:**

| Component | Round 1 Weight | Round 2 Weight |
|-----------|----------------|----------------|
| Footstep | 10.0 | 10.0 |
| Velocity | 1.0 | **3.0** (increased) |
| Effort | 1.0 | 1.0 |

**Sources:** [osim/env/osim.py:741-823](), [osim/env/osim.py:825-869](), [osim/env/osim.py:590-603](), [docs/_docs/nips2019/environment.md:40-69]()

## Step and Reset Flow

### Step Execution

```mermaid
graph TB
    StepCall["step(action)"]
    StepCall --> MapAction["Map action order<br/>action_mapped = [action[i] for i in act2mus]"]
    MapAction --> SuperStep["super().step(action_mapped)<br/>actuate() + integrate()"]
    SuperStep --> UpdateTime["t += stepsize (0.01s)"]
    UpdateTime --> UpdateFS["update_footstep()<br/>Detect ground contact"]
    UpdateFS --> GetState["Get state_desc<br/>body positions, velocities"]
    GetState --> UpdateVTgt["vtgt.update(pose)<br/>Update target field"]
    UpdateVTgt --> BuildObs["Build observation<br/>dict or vector"]
    BuildObs --> CalcReward["get_reward()<br/>R1 or R2 based on difficulty"]
    CalcReward --> CheckDone["is_done()<br/>pelvis height < 0.6m"]
    CheckDone --> Return["Return (obs, reward, done, info)"]
```

### Reset Execution

```mermaid
graph TB
    ResetCall["reset(seed=None, init_pose=None)"]
    ResetCall --> InitReward["init_reward()<br/>Reset reward accumulators"]
    InitReward --> VTgtReset["vtgt.reset(version, seed)<br/>Generate target field"]
    VTgtReset --> ResetFS["Reset footstep counters<br/>n=0, new=False"]
    ResetFS --> InitOsim["osim_model.state = initializeState()"]
    InitOsim --> ApplyPose["Apply INIT_POSE or custom<br/>Set QQ, QQDot"]
    ApplyPose --> Equilibrate["equilibrateMuscles()<br/>Find muscle equilibrium"]
    Equilibrate --> SetTime["state.setTime(0)<br/>istep = 0"]
    SetTime --> ResetMgr["reset_manager()"]
    ResetMgr --> GetPose["Get pelvis position"]
    GetPose --> UpdateField["vtgt.update(pose)<br/>Get initial field"]
    UpdateField --> BuildObs["Build observation"]
    BuildObs --> ReturnObs["Return initial observation"]
```

**Sources:** [osim/env/osim.py:559-578](), [osim/env/osim.py:497-552](), [osim/env/osim.py:343-356]()

## Integration with VTgtField

### Target Velocity Field System

L2M2019Env integrates tightly with the VTgtField system for dynamic target generation:

```python
# In __init__
from envs.target import VTgtField
self.vtgt = VTgtField(
    visualize=visualize,
    version=self.difficulty,
    dt=self.osim_model.stepsize,
    seed=seed
)
```

### Target Update Cycle

```mermaid
sequenceDiagram
    participant Env as L2M2019Env
    participant VTgt as VTgtField
    participant Agent as Controller
    
    Env->>VTgt: reset(version, seed)
    VTgt->>VTgt: Generate first target sink
    VTgt-->>Env: v_tgt_field (2×11×11)
    
    loop Each timestep
        Agent->>Env: step(action)
        Env->>Env: Simulate physics
        Env->>Env: Get pelvis pose [x, y, θ]
        Env->>VTgt: update(pose)
        VTgt->>VTgt: Check target proximity
        VTgt->>VTgt: Interpolate local field
        VTgt-->>Env: (v_tgt_field, flag_new_target)
        
        alt Target Reached
            VTgt->>VTgt: Generate new sink (Round 2)
            Env->>Env: Award +500 bonus
        end
        
        Env-->>Agent: (observation, reward, done, {})
    end
```

### Coordinate Transformations

The target velocity field is provided in the **body frame** (local coordinates):

```python
# Rotation from global to body frame
def rotate_frame(vx_global, vy_global, yaw):
    vx_local = cos(-yaw) * vx_global - sin(-yaw) * vy_global
    vy_local = sin(-yaw) * vx_global + cos(-yaw) * vy_global
    return vx_local, vy_local
```

The 11×11 grid represents velocities at positions:
- X-axis: -5m to +5m (forward/backward in body frame)
- Y-axis: -5m to +5m (left/right in body frame)
- Resolution: 0.5m per grid cell

**Sources:** [osim/env/osim.py:492-495](), [osim/env/osim.py:546-547](), [osim/env/osim.py:568](), [osim/env/osim.py:610](), [osim/env/osim.py:618-627](), [envs/target/v_tgt_field.py:161-219]()

## Termination Conditions

The episode terminates when:

1. **Fall condition:** Pelvis height drops below 0.6 meters
   ```python
   def is_done(self):
       state_desc = self.get_state_desc()
       return state_desc['body_pos']['pelvis'][1] < 0.6
   ```

2. **Time limit:** `istep >= spec.timestep_limit`
   - Round 1 (difficulty 2): 1000 steps (10 seconds)
   - Round 2 (difficulty 3): 2500 steps (25 seconds)

The `step()` method returns `done = is_done() or (istep >= timestep_limit)`.

**Sources:** [osim/env/osim.py:586-588](), [osim/env/osim.py:356]()

## Usage Examples

### Basic Random Controller

```python
from osim.env import L2M2019Env

# Official Round 2 settings
env = L2M2019Env(visualize=True, difficulty=3)
observation = env.reset()

for i in range(200):
    action = env.action_space.sample()  # Random muscle activations
    observation, reward, done, info = env.step(action)
    if done:
        break
```

### With Custom Controller

```python
from osim.env import L2M2019Env
from osim.control.osim_loco_reflex_song2019 import OsimReflexCtrl
import numpy as np

# Load reflex controller parameters
params = np.loadtxt('./osim/control/params_3D_init.txt')
locoCtrl = OsimReflexCtrl(mode='3D', dt=0.01)

env = L2M2019Env(visualize=True, difficulty=3, seed=0)
obs_dict = env.reset(obs_as_dict=True)

total_reward = 0
while True:
    locoCtrl.set_control_params(params)
    action = locoCtrl.update(obs_dict)
    obs_dict, reward, done, info = env.step(action, obs_as_dict=True)
    total_reward += reward
    if done:
        break

print(f'Score: {total_reward}')
```

**Sources:** [README.md:49-77](), [examples/sim_L2M2019_randomrun.py:1-34](), [examples/sim_L2M2019_controller1.py:1-52]()

## Model Configuration

### Switching Between 3D and 2D

The environment supports both 3D and planar (2D) models:

```python
env = L2M2019Env(visualize=True, difficulty=2)

# Switch to 2D planar model
env.change_model(model='2D', difficulty=2, seed=0)

# Switch back to 3D
env.change_model(model='3D', difficulty=3, seed=0)
```

Model paths are defined in:
```python
self.model_paths = {
    '3D': 'models/gait14dof22musc_20170320.osim',
    '2D': 'models/gait14dof22musc_planar_20170320.osim'
}
```

### Muscle Property Extraction

During initialization, the environment extracts and stores muscle properties for normalization:

```python
for leg, side in zip(['r_leg', 'l_leg'], ['r', 'l']):
    self.Fmax[leg] = {}  # Maximum isometric force
    self.lopt[leg] = {}  # Optimal fiber length
    
    for MUS, mus in zip(['HAB', 'HAD', ...], ['abd', 'add', ...]):
        muscle = self.osim_model.muscleSet.get(f'{mus}_{side}')
        self.Fmax[leg][MUS] = muscle.getMaxIsometricForce()
        self.lopt[leg][MUS] = muscle.getOptimalFiberLength()
```

These properties are used to normalize muscle observations:
- Force: `fiber_force / Fmax`
- Length: `fiber_length / lopt`
- Velocity: `fiber_velocity / lopt`

**Sources:** [osim/env/osim.py:580-584](), [osim/env/osim.py:465-468](), [osim/env/osim.py:471-482](), [osim/env/osim.py:658-663]()

## State Description

The `get_state_desc()` method augments the base state description with the target velocity field:

```python
def get_state_desc(self):
    d = super(L2M2019Env, self).get_state_desc()
    # d contains: joint_pos, joint_vel, body_pos, body_vel,
    #             forces, muscles, markers, misc
    
    if self.difficulty in [0, 1, 2, 3]:
        d['v_tgt_field'] = self.v_tgt_field  # shape: (2, 11, 11)
    
    return d
```

This state description is then transformed into observations via `get_observation_dict()` which applies coordinate transformations and normalizations.

**Sources:** [osim/env/osim.py:720-739](), [osim/env/osim.py:605-665](), [osim/env/osim.py:122-199]()

## Summary of Key Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(difficulty, seed, ...)` | Initialize environment | - |
| `reset(seed, init_pose, obs_as_dict)` | Reset to initial state | Observation |
| `step(action, obs_as_dict)` | Execute one timestep | (obs, reward, done, info) |
| `get_observation()` | Get flattened observation vector | np.ndarray (339,) |
| `get_observation_dict()` | Get structured observation | dict |
| `get_reward()` | Calculate reward (R1 or R2) | float |
| `is_done()` | Check termination | bool |
| `set_difficulty(difficulty)` | Change difficulty level | - |
| `change_model(model, difficulty)` | Switch between 3D/2D | - |
| `update_footstep()` | Detect footstep events | - |

**Sources:** [osim/env/osim.py:367-869]()

---

# Page: Arm2DEnv (Tutorial)

# Arm2DEnv (Tutorial)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_data/docs.yml](docs/_data/docs.yml)
- [docs/_docs/nips2019/controller1.md](docs/_docs/nips2019/controller1.md)
- [docs/_docs/nips2019/experimental.md](docs/_docs/nips2019/experimental.md)
- [docs/_docs/nips2019/training.md](docs/_docs/nips2019/training.md)
- [examples/train_190803_1_actor](examples/train_190803_1_actor)
- [examples/train_190803_1_critic](examples/train_190803_1_critic)
- [osim/env/arm.py](osim/env/arm.py)

</details>



This page documents the **Arm2DEnv** tutorial environment, a simplified 2D arm reaching task designed for learning and testing reinforcement learning algorithms in the osim-rl framework. Arm2DEnv provides a minimal complexity environment suitable for rapid prototyping and debugging before moving to more complex locomotion tasks.

For information about the full 3D locomotion environment, see [L2M2019Env (NeurIPS 2019)](#4.1). For the base environment architecture that Arm2DEnv extends, see [OsimEnv: Gym Interface](#3.2).

---

## Overview

Arm2DEnv implements a planar arm reaching task where a 2-DOF arm with 6 muscles must reach randomly generated target positions in 2D space. The environment is characterized by an intentionally weak shoulder muscle that creates a challenging control problem—the arm cannot maintain a forward position without active control.

**Key specifications:**
- **Model file**: `osim/models/arm2dof6musc.osim`
- **Degrees of freedom**: 2 (shoulder, elbow)
- **Muscles**: 6
- **Observation dimension**: 16
- **Action dimension**: 6
- **Time limit**: 200 steps

Sources: [osim/env/arm.py:10-14](), [docs/_docs/nips2019/training.md:1-7]()

---

## Class Hierarchy

```mermaid
graph TB
    GymEnv["gym.Env<br/>(OpenAI Gym)"]
    OsimEnv["OsimEnv<br/>Base Environment"]
    Arm2DEnv["Arm2DEnv<br/>2D Arm Reaching"]
    Arm2DVecEnv["Arm2DVecEnv<br/>NaN-Safe Variant"]
    
    GymEnv -->|implements| OsimEnv
    OsimEnv -->|extends| Arm2DEnv
    Arm2DEnv -->|extends| Arm2DVecEnv
    
    OsimEnv -.->|uses| OsimModel["OsimModel<br/>OpenSim Integration"]
    Arm2DEnv -.->|loads| ModelFile["arm2dof6musc.osim"]
```

**Diagram: Arm2DEnv Class Structure**

Sources: [osim/env/arm.py:10-11](), [osim/env/arm.py:106-120]()

---

## Model Architecture

The arm model consists of a planar 2-DOF linkage with shoulder and elbow joints. During initialization, a target body is dynamically added to the model to visualize the reaching target.

### Target Body Construction

The target is implemented as a lightweight body with visual geometry attached via a PlanarJoint:

```mermaid
graph LR
    Ground["model.getGround()"]
    TargetJoint["target-joint<br/>(PlanarJoint)"]
    TargetBody["target body<br/>mass: 0.0001 kg"]
    Geometry["Ellipsoid<br/>0.02×0.02×0.02<br/>Green color"]
    
    Ground -->|PhysicalFrame| TargetJoint
    TargetJoint -->|connects| TargetBody
    TargetBody -->|attachGeometry| Geometry
```

**Diagram: Target Body Initialization**

The target joint has 3 coordinates where coordinate 1 controls x-position, coordinate 2 (locked) controls y-position, enabling 2D positioning in the plane.

Sources: [osim/env/arm.py:71-92]()

---

## Observation Space

The observation vector has **16 dimensions** composed of target position, joint states, muscle activations, and end-effector position.

| Component | Dimensions | Description |
|-----------|------------|-------------|
| Target position | 2 | `[target_x, target_y]` |
| r_shoulder position | 1 | Joint angle |
| r_shoulder velocity | 1 | Joint angular velocity |
| r_shoulder acceleration | 1 | Joint angular acceleration |
| r_elbow position | 1 | Joint angle |
| r_elbow velocity | 1 | Joint angular velocity |
| r_elbow acceleration | 1 | Joint angular acceleration |
| Muscle activations | 6 | One per muscle (sorted by name) |
| End-effector position | 2 | `r_radius_styloid` marker position (x, y) |

### Observation Construction Flow

```mermaid
graph TD
    GetStateDesc["get_state_desc()"]
    TargetPos["target_x, target_y<br/>(2 dims)"]
    JointStates["Joint states<br/>r_shoulder, r_elbow<br/>(6 dims: pos/vel/acc × 2)"]
    MuscleAct["Muscle activations<br/>sorted(muscles.keys())<br/>(6 dims)"]
    Marker["r_radius_styloid marker<br/>position[:2]<br/>(2 dims)"]
    Concat["Concatenate<br/>Total: 16 dims"]
    
    GetStateDesc --> TargetPos
    GetStateDesc --> JointStates
    GetStateDesc --> MuscleAct
    GetStateDesc --> Marker
    
    TargetPos --> Concat
    JointStates --> Concat
    MuscleAct --> Concat
    Marker --> Concat
```

**Diagram: Observation Space Construction Pipeline**

Sources: [osim/env/arm.py:16-44]()

---

## Action Space

The action space consists of **6 continuous values** in [0, 1] representing muscle excitations. The muscles are ordered alphabetically when extracted from the model.

The action dimensionality is determined by `noutput` from the underlying OsimModel:

```mermaid
graph LR
    Action["action[6]<br/>muscle excitations"]
    Muscles["6 muscles<br/>(alphabetically sorted)"]
    Controller["PrescribedController"]
    Simulation["OpenSim integrator"]
    
    Action -->|maps to| Muscles
    Muscles -->|controls| Controller
    Controller -->|drives| Simulation
```

**Diagram: Action Space Mapping**

Sources: [osim/env/arm.py:82](), [osim/env/arm.py:34-37]()

---

## Target Generation

Targets are randomly generated within a reachable arc in front of the arm using polar coordinates.

### Target Sampling Parameters

The `generate_new_target()` method samples from:
- **Angle (theta)**: Uniform in `[0, 2π/3]` (120° arc)
- **Radius**: Uniform in `[0.3, 0.65]` meters

The target is positioned in Cartesian coordinates:
- `target_x = cos(theta) × radius`
- `target_y = -sin(theta) × radius + 0.8`

```mermaid
graph TD
    Random["random.uniform()"]
    Theta["theta ∈ [0, 2π/3]"]
    Radius["radius ∈ [0.3, 0.65]"]
    Cartesian["target_x = cos(θ) × r<br/>target_y = -sin(θ) × r + 0.8"]
    SetJoint["target_joint.getCoordinate(1,2).setValue()"]
    
    Random --> Theta
    Random --> Radius
    Theta --> Cartesian
    Radius --> Cartesian
    Cartesian --> SetJoint
```

**Diagram: Target Generation Process**

The y-coordinate offset of 0.8 centers the target workspace at an appropriate height for the arm.

Sources: [osim/env/arm.py:46-62]()

---

## Reward Function

The reward is computed as the negative squared distance from the end-effector to the target, transformed to a [0, 1] range:

**reward = 1 - penalty**

where **penalty = (x_effector - target_x)² + (y_effector - target_y)²**

### Reward Calculation Flow

```mermaid
graph TD
    GetState["get_state_desc()"]
    Marker["markers['r_radius_styloid']['pos']"]
    Target["self.target_x, self.target_y"]
    Distance["penalty = (x_eff - x_tgt)² + (y_eff - y_tgt)²"]
    Check["np.isnan(penalty)?"]
    SetOne["penalty = 1"]
    Compute["reward = 1 - penalty"]
    
    GetState --> Marker
    Marker --> Distance
    Target --> Distance
    Distance --> Check
    Check -->|Yes| SetOne
    Check -->|No| Compute
    SetOne --> Compute
```

**Diagram: Reward Computation with NaN Handling**

The NaN check handles numerical instabilities that may occur during simulation. When NaN is detected, the maximum penalty is assigned.

Sources: [osim/env/arm.py:93-103]()

---

## Arm2DVecEnv: NaN-Safe Variant

The `Arm2DVecEnv` class extends `Arm2DEnv` with robust NaN handling for vectorized environments commonly used in parallel training.

### NaN Handling Strategy

| Method | NaN Detection | Action Taken |
|--------|---------------|--------------|
| `reset()` | Check observation | Convert NaN to 0 |
| `step()` | Check action input | Convert NaN to 0 |
| `step()` | Check observation output | Convert NaN to 0, set done=True, penalty -10 |

### Implementation Details

```mermaid
graph TD
    Reset["reset(obs_as_dict=False)"]
    SuperReset["super().reset()"]
    CheckObs1["np.isnan(obs).any()?"]
    NanToNum1["obs = np.nan_to_num(obs)"]
    ReturnObs["return obs"]
    
    Step["step(action, obs_as_dict=False)"]
    CheckAction["np.isnan(action).any()?"]
    NanToNum2["action = np.nan_to_num(action)"]
    SuperStep["super().step(action)"]
    CheckObs2["np.isnan(obs).any()?"]
    NanToNum3["obs = np.nan_to_num(obs)<br/>done = True<br/>reward -= 10"]
    Return["return obs, reward, done, info"]
    
    Reset --> SuperReset --> CheckObs1
    CheckObs1 -->|Yes| NanToNum1 --> ReturnObs
    CheckObs1 -->|No| ReturnObs
    
    Step --> CheckAction
    CheckAction -->|Yes| NanToNum2 --> SuperStep
    CheckAction -->|No| SuperStep
    SuperStep --> CheckObs2
    CheckObs2 -->|Yes| NanToNum3 --> Return
    CheckObs2 -->|No| Return
```

**Diagram: Arm2DVecEnv NaN Safety Mechanisms**

Note: Line 119 contains a bug—`reward -10` should be `reward -= 10`.

Sources: [osim/env/arm.py:106-120]()

---

## Training with DDPG

The Arm2DEnv is commonly used for training Deep Deterministic Policy Gradient (DDPG) agents using the keras-rl library.

### Training Workflow

```mermaid
graph TD
    Install["pip install keras-rl"]
    Train["python -m examples.train_arm<br/>--train --model sample"]
    SaveWeights["Save actor/critic networks:<br/>sample_actor<br/>sample_critic"]
    Test["python -m examples.train_arm<br/>--test --visualize --model sample"]
    
    Install --> Train
    Train --> SaveWeights
    SaveWeights --> Test
```

**Diagram: DDPG Training Pipeline for Arm2DEnv**

### DDPG Components

The repository includes pre-trained example networks:

| File | Component | Description |
|------|-----------|-------------|
| `examples/train_190803_1_actor` | Actor Network | Policy network mapping observations to actions |
| `examples/train_190803_1_critic` | Critic Network | Q-value network for state-action pairs |

Both files are HDF5 format containing:
- Layer architectures: `flatten_1`, `dense_1` through `dense_4`, `activation_1` through `activation_4`
- Trained weights and biases
- Backend: TensorFlow 2.2.4
- Keras version metadata

Sources: [docs/_docs/nips2019/training.md:8-24](), [examples/train_190803_1_actor:1-10](), [examples/train_190803_1_critic:1-10]()

---

## Usage Examples

### Basic Environment Creation and Stepping

```python
from osim.env import Arm2DEnv

# Create environment
env = Arm2DEnv(visualize=False)

# Reset with random target
observation = env.reset(random_target=True)
# observation shape: (16,)

# Take random action
action = env.action_space.sample()  # 6 muscle activations
observation, reward, done, info = env.step(action)
```

### Testing Pre-trained Model

```bash
# Test with visualization
python -m examples.train_arm --test --visualize --model examples/model_exp
```

This expects `model_exp_actor` and `model_exp_critic` files in the examples directory.

### Training from Scratch

```bash
# Train for 100,000 steps
python -m examples.train_arm --train --steps 100000 --model examples/model_exp
```

Sources: [docs/_docs/nips2019/training.md:8-24]()

---

## Key Design Features

### Weakness Challenge

The arm model includes an intentionally weak shoulder muscle, making it impossible to maintain a forward arm position without active control. This creates a non-trivial control problem despite the environment's simplicity.

### Rapid Prototyping

With only 2 DOF and 6 muscles, Arm2DEnv trains significantly faster than full locomotion environments, making it ideal for:
- Algorithm debugging
- Hyperparameter tuning
- Testing new network architectures
- Educational demonstrations

### Reset Behavior

The `reset()` method accepts parameters:
- `random_target` (default: True): Whether to generate a new random target
- `obs_as_dict` (default: True): Observation format

After resetting, `osim_model.reset_manager()` is called to reinitialize the integration manager.

Sources: [osim/env/arm.py:64-69](), [docs/_docs/nips2019/training.md:1-7]()

---

## Relationship to Other Environments

Arm2DEnv serves as a stepping stone in the environment complexity hierarchy:

| Environment | DOF | Muscles | Task Complexity | Typical Use |
|-------------|-----|---------|-----------------|-------------|
| Arm2DEnv | 2 | 6 | Reaching | Tutorial, debugging |
| L2RunEnv | 9 | 18 | Running | NIPS 2017 challenge |
| ProstheticsEnv | 14 | 19 | Prosthetic control | NIPS 2018 challenge |
| L2M2019Env | 8 | 22 | 3D locomotion | NeurIPS 2019 challenge |

Researchers typically validate algorithms on Arm2DEnv before scaling to more complex tasks.

Sources: [osim/env/arm.py:10-14]()

---

## Implementation Notes

### Time Limit

The environment terminates after 200 steps regardless of task completion. This is controlled by `time_limit = 200` at the class level.

### Observation Space Size

The method `get_observation_space_size()` returns 16, but contains a comment `#46` suggesting an earlier version may have included additional features (body positions/velocities/accelerations) that are now commented out in `get_observation()`.

### Model Initialization

The `__init__` method performs several critical steps:
1. Calls parent `OsimEnv.__init__`
2. Creates target body with near-zero mass (0.0001 kg)
3. Creates PlanarJoint for target positioning
4. Attaches green ellipsoid geometry for visualization
5. Adds joint and body to model
6. Calls `model.initSystem()` to finalize

Sources: [osim/env/arm.py:12](), [osim/env/arm.py:43-44](), [osim/env/arm.py:71-92]()

---

# Page: ProstheticsEnv (NIPS 2018)

# ProstheticsEnv (NIPS 2018)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/faq.md](docs/_docs/faq.md)
- [docs/_docs/models/advanced.md](docs/_docs/models/advanced.md)
- [docs/_docs/models/index.md](docs/_docs/models/index.md)
- [docs/_docs/models/interface.md](docs/_docs/models/interface.md)
- [docs/_docs/nips2017/interface.md](docs/_docs/nips2017/interface.md)
- [docs/_docs/nips2018/evaluation.md](docs/_docs/nips2018/evaluation.md)
- [docs/_docs/nips2018/index.md](docs/_docs/nips2018/index.md)
- [docs/_docs/nips2018/interface.md](docs/_docs/nips2018/interface.md)
- [docs/_docs/nips2018/submission.md](docs/_docs/nips2018/submission.md)
- [docs/_docs/training.md](docs/_docs/training.md)
- [examples/under-construction/arm.py](examples/under-construction/arm.py)
- [examples/under-construction/arm2d.py](examples/under-construction/arm2d.py)
- [examples/under-construction/ddpg.keras-rl.py](examples/under-construction/ddpg.keras-rl.py)
- [examples/under-construction/newenv.py](examples/under-construction/newenv.py)
- [examples/under-construction/runenv.py](examples/under-construction/runenv.py)
- [examples/under-construction/train.arm.py](examples/under-construction/train.arm.py)
- [examples/under-construction/train.ddpg.py](examples/under-construction/train.ddpg.py)

</details>



## Purpose and Scope

`ProstheticsEnv` is the reinforcement learning environment for the NIPS 2018 Challenge: AI for Prosthetics. This environment simulates a 3D human musculoskeletal model with a prosthetic leg and tasks controllers with matching requested velocities as precisely as possible. The challenge focuses on developing controllers that can enable physiologically-based models to walk in requested directions at varying speeds.

This page documents the environment's configuration options, action/observation spaces, reward structure, and usage patterns. For the L2M2019 3D locomotion environment, see [#4.1](#4.1). For the NIPS 2017 running challenge, see [#4.4](#4.4). For general environment architecture, see [#3.2](#3.2).

---

## Environment Overview

### Class Hierarchy

```mermaid
graph TB
    GymEnv["gym.Env<br/>OpenAI Gym Interface"]
    OsimEnv["OsimEnv<br/>osim/env/osim.py<br/>Abstract base class"]
    ProstheticsEnv["ProstheticsEnv<br/>osim/env/osim.py<br/>NIPS 2018 environment"]
    OsimModel["OsimModel<br/>Manages OpenSim simulation"]
    
    GymEnv -.implements.-> OsimEnv
    OsimEnv --> OsimModel
    OsimEnv <|-- ProstheticsEnv
    
    ProstheticsEnv --> ModelFiles["Model Configuration<br/>3D/2D variants<br/>With/without prosthetic"]
```

**Diagram: ProstheticsEnv class structure and relationships**

The `ProstheticsEnv` class extends `OsimEnv` to provide the NIPS 2018 challenge-specific reward function and episode termination conditions. The underlying `OsimModel` manages the OpenSim physics simulation and model loading.

**Sources:** [docs/_docs/models/index.md:34-43](), [docs/_docs/nips2018/interface.md:1-54]()

### Model Specifications

| Configuration | Muscles | DOF | Description |
|--------------|---------|-----|-------------|
| 3D + Prosthetic | 19 | 14 | Full challenge configuration with prosthetic right leg |
| 3D + No Prosthetic | 22 | 14 | Full 3D model with both biological legs |
| 2D + Prosthetic | 15 | ~9 | Simplified planar model with prosthetic |
| 2D + No Prosthetic | 18 | ~9 | Simplified planar model, both legs |

**Sources:** [docs/_docs/nips2018/interface.md:29-43](), [docs/_docs/models/index.md:38-41]()

---

## Initialization and Configuration

### Creating the Environment

```python
from osim.env import ProstheticsEnv

env = ProstheticsEnv(visualize=True)
```

**Sources:** [docs/_docs/nips2018/interface.md:5-10]()

### Model Configuration with `change_model()`

```mermaid
graph LR
    ChangeModel["change_model()<br/>Method"]
    
    ChangeModel --> Model["model parameter<br/>'3D' or '2D'"]
    ChangeModel --> Prosthetic["prosthetic parameter<br/>True or False"]
    ChangeModel --> Difficulty["difficulty parameter<br/>0, 1, 2..."]
    ChangeModel --> Seed["seed parameter<br/>int or None"]
    
    Model --> Model3D["3D: Full 3D movement<br/>Can fall left/right"]
    Model --> Model2D["2D: Planar constraint<br/>Cannot fall sideways"]
    
    Prosthetic --> WithPros["True: Right leg prosthetic<br/>19 muscles 3D<br/>15 muscles 2D"]
    Prosthetic --> NoPros["False: Both biological legs<br/>22 muscles 3D<br/>18 muscles 2D"]
    
    Difficulty --> Diff0["0: Forward at 3 m/s<br/>Simplest task"]
    Difficulty --> DiffHigher["Higher values:<br/>Reserved for future use"]
```

**Diagram: change_model() parameter effects on environment configuration**

The `change_model()` method allows dynamic reconfiguration of the environment without recreating it. This is useful for curriculum learning where you train on simpler configurations before advancing to the full challenge.

```python
env.change_model(model='3D', prosthetic=True, difficulty=0, seed=None)
env.reset()  # Must call reset() after changing model
```

**Important:** After calling `change_model()`, you must call `reset()` before stepping the environment.

**Sources:** [docs/_docs/nips2018/interface.md:41-54]()

---

## Action Space

### Muscle Actuation Structure

```mermaid
graph TB
    Action["action vector<br/>[0,1] interval"]
    
    Action --> Muscles3D["3D + Prosthetic:<br/>19 muscle activations"]
    Action --> Muscles2D["2D + Prosthetic:<br/>15 muscle activations"]
    
    Muscles3D --> HipMuscles["Hip flexors/extensors<br/>Gluteus, hamstrings"]
    Muscles3D --> KneeMuscles["Knee flexors/extensors<br/>Vastus, biceps femoris"]
    Muscles3D --> AnkleMuscles["Ankle plantar/dorsiflexors<br/>Gastrocnemius, soleus, TA"]
    Muscles3D --> TrunkMuscles["Trunk stabilizers"]
    
    Muscles2D --> Subset["Subset of 3D muscles<br/>Planar constraint"]
```

**Diagram: Action space structure mapping actions to muscle groups**

The action space consists of continuous values in the `[0,1]` interval representing muscle excitations. Each element corresponds to one muscle in the model.

| Model Configuration | Action Dimension |
|---------------------|------------------|
| 3D with prosthetic | 19 |
| 3D without prosthetic | 22 |
| 2D with prosthetic | 15 |
| 2D without prosthetic | 18 |

**Sources:** [docs/_docs/nips2018/interface.md:26-29](), [docs/_docs/nips2018/evaluation.md:11]()

---

## Observation Space

### State Representation

The observation can be returned in two formats controlled by the `project` parameter in `reset()` and `step()`:

1. **Dictionary format** (`project=False`): Full hierarchical state description
2. **Vector format** (`project=True`): Flattened numerical array

```mermaid
graph TB
    ObsDict["state_desc dictionary<br/>from get_state_desc()"]
    
    ObsDict --> BodyPos["body_pos<br/>3D positions of bodies"]
    ObsDict --> BodyVel["body_vel<br/>3D velocities"]
    ObsDict --> BodyPosRot["body_pos_rot<br/>Rotational positions"]
    ObsDict --> BodyVelRot["body_vel_rot<br/>Rotational velocities"]
    ObsDict --> BodyAcc["body_acc<br/>Linear accelerations"]
    ObsDict --> BodyAccRot["body_acc_rot<br/>Rotational accelerations"]
    
    ObsDict --> JointPos["joint_pos<br/>Joint angles"]
    ObsDict --> JointVel["joint_vel<br/>Joint velocities"]
    ObsDict --> JointAcc["joint_acc<br/>Joint accelerations"]
    
    ObsDict --> Muscles["muscles<br/>Activation, fiber length, force"]
    
    ObsDict --> Misc["misc<br/>Mass center, pelvis position"]
```

**Diagram: Observation space components in dictionary format**

The dictionary structure provides detailed biomechanical state information including:

- **Body kinematics**: Position, velocity, and acceleration for pelvis, torso, legs, feet
- **Joint states**: Angles, angular velocities, accelerations for hip, knee, ankle, back joints
- **Muscle properties**: Activation levels, fiber lengths, forces for all muscles
- **Global metrics**: Center of mass position/velocity, pelvis height and orientation

**Sources:** [docs/_docs/nips2018/interface.md:17-24](), [docs/_docs/models/interface.md:23-29]()

---

## Reward Function

### Round 1 Objective

```mermaid
graph TB
    RewardCalc["Reward Calculation"]
    
    RewardCalc --> Formula["Per-timestep reward:<br/>9 - |v_x - 3|²"]
    
    Formula --> VX["v_x: horizontal velocity<br/>of pelvis in state s_t"]
    Formula --> Target["Target velocity:<br/>3 meters/second"]
    Formula --> Penalty["Squared error penalty<br/>Punishes deviation"]
    
    RewardCalc --> TotalReward["Total reward = Σ(t=1 to T)<br/>Sum over all timesteps"]
    
    TotalReward --> Term1["T determined by:<br/>pelvis below 0.6m"]
    TotalReward --> Term2["OR max 300 iterations<br/>3 seconds simulation"]
```

**Diagram: Reward function structure for Round 1 evaluation**

The reward function for Round 1 is:

$$\sum_{t=1}^{T} 9 - |v_x(s_t) - 3|^2$$

Where:
- $s_t$ is the state at time $t$
- $v_x(s)$ is the horizontal velocity component of the pelvis
- Target velocity is 3 m/s
- Episode terminates at step $T$ when pelvis drops below 0.6m or after 300 steps

**Key characteristics:**
- Maximum possible reward per timestep: 9 (when velocity exactly matches 3 m/s)
- Quadratic penalty encourages precise velocity matching
- Reward decreases quadratically with velocity error
- Early termination (falling) results in fewer reward accumulation opportunities

**Sources:** [docs/_docs/nips2018/evaluation.md:13-19](), [docs/_docs/models/index.md:41]()

---

## Episode Termination

### Termination Conditions

An episode terminates (`done=True`) when either condition is met:

| Condition | Threshold | Rationale |
|-----------|-----------|-----------|
| **Pelvis height** | < 0.6 meters | Model has fallen |
| **Time limit** | 300 iterations | 3 seconds elapsed (≈100 Hz) |

```python
done = (pelvis_height < 0.6) or (iteration_count >= 300)
```

**Sources:** [docs/_docs/nips2018/evaluation.md:15](), [docs/_docs/nips2018/interface.md:37]()

---

## Usage Patterns

### Basic Training Loop

```python
from osim.env import ProstheticsEnv

# Initialize environment
env = ProstheticsEnv(visualize=False)
env.change_model(model='3D', prosthetic=True, difficulty=0)

# Training loop
observation = env.reset(project=True)
total_reward = 0.0

for i in range(300):
    # Your controller: observation -> action
    action = my_controller(observation)
    
    # Step environment
    observation, reward, done, info = env.step(action, project=True)
    total_reward += reward
    
    if done:
        break

print(f"Total reward: {total_reward}")
```

**Sources:** [docs/_docs/training.md:6-18](), [docs/_docs/nips2018/interface.md:25-40]()

### Curriculum Learning Approach

A recommended training strategy progresses through difficulty levels:

```python
# Stage 1: Simplest - 2D without prosthetic
env.change_model(model='2D', prosthetic=False, difficulty=0)
env.reset()
# Train controller...

# Stage 2: Add prosthetic complexity
env.change_model(model='2D', prosthetic=True, difficulty=0)
env.reset()
# Continue training...

# Stage 3: Full 3D challenge configuration
env.change_model(model='3D', prosthetic=True, difficulty=0)
env.reset()
# Final training phase...
```

**Rationale:** The 2D constraint removes lateral balance challenges, allowing the controller to focus on forward locomotion first. Adding the prosthetic introduces asymmetry. Finally, 3D adds full complexity including lateral stability.

**Sources:** [docs/_docs/nips2018/interface.md:43]()

---

## Challenge Context

### Evaluation and Submission

The challenge evaluates submissions at **difficulty=2** with the **3D model** and **prosthetic=True**. Solutions are tested over multiple stochastic trials to ensure robustness.

```mermaid
graph TB
    LocalDev["Local Development<br/>change_model variations"]
    
    LocalDev --> Submit["Submission via HTTP Client<br/>osim.http.client"]
    
    Submit --> Remote["Remote Evaluation<br/>grader.crowdai.org"]
    
    Remote --> Config["Challenge Configuration:<br/>model='3D'<br/>prosthetic=True<br/>difficulty=2"]
    
    Config --> Trials["Multiple stochastic trials<br/>3 episodes per submission"]
    
    Trials --> Score["Final score:<br/>Mean total reward"]
```

**Diagram: Submission and evaluation workflow**

**Challenge rules:**
- Top participants must resubmit in Round 2 (parameters may change)
- Multiple trials ensure controller robustness to stochasticity
- Organizers reserve right to modify rules

**Sources:** [docs/_docs/nips2018/evaluation.md:21-30](), [docs/_docs/nips2018/submission.md:1-37]()

### HTTP Submission Example

```python
from osim.http.client import Client

remote_base = "http://grader.crowdai.org:1729"
crowdai_token = "[YOUR_TOKEN]"

client = Client(remote_base)
observation = client.env_create(crowdai_token)

while True:
    action = my_controller(observation)
    [observation, reward, done, info] = client.env_step(action, True)
    
    if done:
        observation = client.env_reset()
        if not observation:
            break

client.submit()
```

**Sources:** [docs/_docs/nips2018/submission.md:5-32]()

---

## Scientific Motivation

The NIPS 2018 challenge addresses a critical need in prosthetics research:

**Problem:** Designing effective prosthetics is costly and time-consuming due to:
- Large inter-individual variability in adaptation
- Limited understanding of human-prosthesis interaction
- High cost of physical prototyping and testing

**Solution:** Physics-based biomechanical simulations with reinforcement learning enable:
- Low-cost experimentation with many designs
- Systematic study of adaptation patterns
- Acceleration of prosthetics development through predictive modeling

The environment provides a physiologically-accurate testbed where controllers must manage:
- Asymmetric muscle configurations (prosthetic vs. biological leg)
- Complex multi-joint coordination
- Dynamic balance and stability
- Velocity tracking objectives

**Sources:** [docs/_docs/nips2018/index.md:23-26]()

---

## Key Differences from Other Environments

| Feature | ProstheticsEnv | L2RunEnv ([#4.4](#4.4)) | L2M2019Env ([#4.1](#4.1)) |
|---------|---------------|---------|------------|
| **Challenge** | NIPS 2018 | NIPS 2017 | NeurIPS 2019 |
| **Task** | Velocity matching | Distance maximization | Navigation with targets |
| **Muscles** | 19 (3D+prosthetic) | 18 | 22 |
| **DOF** | 14 | 9 | 8 |
| **Reward basis** | Velocity error | Distance traveled | Footsteps + targets |
| **Time limit** | 300 steps (3s) | 1000 steps | 250/500 steps |
| **Key challenge** | Prosthetic control | Running gait | Omnidirectional navigation |

**Sources:** [docs/_docs/models/index.md:7-43]()

---

## Summary

`ProstheticsEnv` provides a configurable environment for studying prosthetic control through reinforcement learning. Key features include:

- **Flexible configuration**: 2D/3D models, with/without prosthetic, adjustable difficulty
- **Physiological accuracy**: Detailed musculoskeletal model with 14 DOF and 19 muscles (challenge config)
- **Clear objective**: Velocity tracking with quadratic error penalty
- **Challenge integration**: Direct support for NIPS 2018 competition submission via HTTP client

The environment serves both as a competition platform and a research tool for understanding human-prosthesis interaction dynamics through simulation-based experiments.

**Sources:** [docs/_docs/nips2018/index.md:1-26](), [docs/_docs/nips2018/evaluation.md:1-31](), [docs/_docs/nips2018/interface.md:1-54]()

---

# Page: L2RunEnv (NIPS 2017)

# L2RunEnv (NIPS 2017)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2017/interface.md](docs/_docs/nips2017/interface.md)
- [docs/_docs/nips2018/interface.md](docs/_docs/nips2018/interface.md)
- [examples/under-construction/arm.py](examples/under-construction/arm.py)
- [examples/under-construction/arm2d.py](examples/under-construction/arm2d.py)
- [examples/under-construction/ddpg.keras-rl.py](examples/under-construction/ddpg.keras-rl.py)
- [examples/under-construction/newenv.py](examples/under-construction/newenv.py)
- [examples/under-construction/runenv.py](examples/under-construction/runenv.py)
- [examples/under-construction/train.arm.py](examples/under-construction/train.arm.py)
- [examples/under-construction/train.ddpg.py](examples/under-construction/train.ddpg.py)
- [osim/http/__init__.py](osim/http/__init__.py)
- [osim/http/client.py](osim/http/client.py)
- [osim/models/gait9dof18musc.osim](osim/models/gait9dof18musc.osim)

</details>



## Purpose and Scope

This page documents `L2RunEnv`, the running environment created for the NIPS 2017 "Learning to Run" challenge. This environment simulates a 2D planar human model tasked with running as far as possible while avoiding obstacles and dealing with muscle strength variations.

For the more recent NeurIPS 2019 challenge with 3D navigation, see [L2M2019Env (NeurIPS 2019)](#4.1). For the NIPS 2018 prosthetics challenge, see [ProstheticsEnv (NIPS 2018)](#4.3).

Sources: [docs/_docs/nips2017/interface.md:1-45](), [osim/models/gait9dof18musc.osim:1-10]()

---

## Environment Overview

`L2RunEnv` implements a 2D planar running task where the agent controls an 18-muscle, 9-degree-of-freedom human model. The objective is to maximize forward distance traveled while maintaining balance and avoiding obstacles. The environment uses the `gait9dof18musc.osim` model, which constrains motion to the sagittal plane (forward/backward and up/down, but no left/right motion).

### Key Characteristics

| Property | Value |
|----------|-------|
| Model File | `gait9dof18musc.osim` |
| Degrees of Freedom | 9 |
| Number of Muscles | 18 |
| Action Space Size | 18 (muscle excitations) |
| Episode Length | 1000 timesteps maximum |
| Physics Timestep | 0.01 seconds |
| Challenge Year | NIPS 2017 |

Sources: [docs/_docs/nips2017/interface.md:5-45](), [osim/models/gait9dof18musc.osim:3-4]()

---

## Model Architecture

The `gait9dof18musc.osim` model represents a planar human musculoskeletal system. The model is constrained to move in 2D using `PlanarJoint` for the pelvis, which allows rotation in the sagittal plane and translation in the x-y plane.

```mermaid
graph TB
    subgraph "Model Structure"
        Ground["ground<br/>(world reference)"]
        Pelvis["pelvis<br/>PlanarJoint<br/>3 DOF: tilt, tx, ty"]
        
        FemurR["femur_r<br/>PinJoint (hip_r)<br/>1 DOF: hip_flexion_r"]
        TibiaR["tibia_r<br/>CustomJoint (knee_r)<br/>1 DOF: knee_angle_r"]
        TalusR["talus_r<br/>PinJoint (ankle_r)<br/>1 DOF: ankle_angle_r"]
        CalcnR["calcn_r<br/>WeldJoint (subtalar_r)<br/>0 DOF"]
        ToesR["toes_r"]
        
        FemurL["femur_l<br/>PinJoint (hip_l)<br/>1 DOF: hip_flexion_l"]
        TibiaL["tibia_l<br/>CustomJoint (knee_l)<br/>1 DOF: knee_angle_l"]
        TalusL["talus_l<br/>PinJoint (ankle_l)<br/>1 DOF: ankle_angle_l"]
        CalcnL["calcn_l<br/>WeldJoint (subtalar_l)<br/>0 DOF"]
        ToesL["toes_l"]
        
        Ground --> Pelvis
        Pelvis --> FemurR
        FemurR --> TibiaR
        TibiaR --> TalusR
        TalusR --> CalcnR
        CalcnR --> ToesR
        
        Pelvis --> FemurL
        FemurL --> TibiaL
        TibiaL --> TalusL
        TalusL --> CalcnL
        CalcnL --> ToesL
    end
    
    subgraph "Coordinate Summary"
        DOF["9 DOF Total:<br/>• pelvis_tilt, pelvis_tx, pelvis_ty (3)<br/>• hip_flexion_r, hip_flexion_l (2)<br/>• knee_angle_r, knee_angle_l (2)<br/>• ankle_angle_r, ankle_angle_l (2)"]
    end
```

### Joint Specifications

The model uses several joint types to constrain motion:

- **PlanarJoint** (`ground_pelvis`): Provides 3 DOF for pelvis rotation and translation in the sagittal plane
  - `pelvis_tilt`: rotational, range [-1.571, 1.571] rad
  - `pelvis_tx`: translational, range [-5, 5] m
  - `pelvis_ty`: translational, range [-1, 2] m
  
- **PinJoint** (hips and ankles): 1 DOF rotation about a fixed axis
  - `hip_flexion_r/l`: range [-2.094, 2.094] rad
  - `ankle_angle_r/l`: range [-1.571, 1.571] rad

- **CustomJoint** (knees): 1 DOF rotation with coupled translation using spline functions
  - `knee_angle_r/l`: range [-2.094, 0.175] rad

- **WeldJoint** (subtalar): 0 DOF, rigid connection

Sources: [osim/models/gait9dof18musc.osim:54-128](), [osim/models/gait9dof18musc.osim:209-247](), [osim/models/gait9dof18musc.osim:296-413](), [osim/models/gait9dof18musc.osim:478-516](), [osim/models/gait9dof18musc.osim:565-584]()

---

## Creating and Configuring the Environment

### Basic Instantiation

```python
from osim.env import L2RunEnv

env = L2RunEnv(visualize=True)
```

The `visualize` parameter controls whether the OpenSim visualizer window is displayed during simulation.

### Reset Method

```python
observation = env.reset(difficulty=2, seed=None, project=True)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `difficulty` | int | Obstacle configuration: 0 (none), 1 (obstacles), 2 (obstacles + muscle variation) |
| `seed` | int or None | Random seed for reproducibility. If None, continues from previous state |
| `project` | bool | If True, returns flattened observation vector. If False, returns dictionary |

**Difficulty Levels:**

- **0**: Clean environment with no obstacles
- **1**: Three randomly positioned obstacles (spherical objects fixed in ground)
- **2**: Same as level 1, plus psoas muscle strength variation. Strength multiplied by `z * 100%` where `z ~ N(1.0, 0.1)` (normal distribution with mean 1.0 and standard deviation 0.1)

The official NIPS 2017 challenge used `difficulty=2` for evaluation.

Sources: [docs/_docs/nips2017/interface.md:17-24]()

### Step Method

```python
observation, reward, done, info = env.step(action, project=True)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `action` | list or ndarray | Length 18 array of muscle excitations in range [0, 1] |
| `project` | bool | If True, returns flattened observation. If False, returns dictionary |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `observation` | ndarray or dict | Current state observation |
| `reward` | float | Reward for this timestep |
| `done` | bool | Whether episode has terminated |
| `info` | dict | Additional information (currently unused) |

**Note:** Only `project=True` was used in the official NIPS 2017 challenge, ensuring consistent observation format.

Sources: [docs/_docs/nips2017/interface.md:30-44]()

---

## Action Space

The action space consists of 18 continuous values in the range [0, 1], each controlling the excitation of one muscle.

```mermaid
graph LR
    subgraph "Action Vector"
        A["action[0:17]<br/>18 muscle excitations<br/>range: [0, 1]"]
    end
    
    subgraph "Muscle Groups"
        Hip["Hip Muscles<br/>• Psoas (hip flexor)<br/>• Gluteus (hip extensor)<br/>• Hamstrings"]
        Knee["Knee Muscles<br/>• Rectus Femoris<br/>• Vastus<br/>• Biceps Femoris Short Head"]
        Ankle["Ankle Muscles<br/>• Gastrocnemius<br/>• Soleus<br/>• Tibialis Anterior"]
    end
    
    A --> Hip
    A --> Knee
    A --> Ankle
    
    subgraph "18 Muscles Total"
        Count["9 muscles per leg:<br/>bilateral symmetry"]
    end
```

The 18 muscles control the 9 degrees of freedom through their geometric paths and moment arms. Each action value represents the neural excitation signal to that muscle, which is converted to muscle activation and then force through the `Thelen2003Muscle` model.

Sources: [docs/_docs/nips2017/interface.md:34](), [osim/models/gait9dof18musc.osim:3-4]()

---

## Observation Space

When `project=True` (the standard configuration), the observation is a flattened vector containing:

- Body positions and velocities (pelvis, femurs, tibias, feet, toes)
- Joint angles and velocities
- Muscle states (activations, fiber lengths, fiber velocities)
- Center of mass position and velocity
- Ground reaction forces

The observation is constructed by the `get_observation()` method inherited from `OsimEnv`. For detailed documentation on observation space construction, see [Observation Space Construction](#3.3).

```mermaid
graph TB
    subgraph "Observation Components"
        Bodies["Body States<br/>• Position (x, y)<br/>• Velocity (vx, vy)<br/>• Rotation<br/>• Angular velocity"]
        
        Joints["Joint States<br/>• Angles<br/>• Angular velocities<br/>• Angular accelerations"]
        
        Muscles["Muscle States<br/>• Activations<br/>• Fiber lengths<br/>• Fiber velocities<br/>• Forces"]
        
        COM["Center of Mass<br/>• Position<br/>• Velocity<br/>• Acceleration"]
        
        Forces["Ground Forces<br/>• Contact forces<br/>per foot"]
    end
    
    subgraph "Observation Vector"
        Obs["observation<br/>Flattened array<br/>~41 dimensions"]
    end
    
    Bodies --> Obs
    Joints --> Obs
    Muscles --> Obs
    COM --> Obs
    Forces --> Obs
```

The exact observation dimension depends on the model configuration but is approximately 41 dimensions for the standard `gait9dof18musc` model.

Sources: [docs/_docs/nips2017/interface.md:28](), [docs/_docs/nips2017/interface.md:38]()

---

## Reward Function

The reward at each timestep is computed as:

```
reward = Δx_pelvis - ligament_penalty
```

Where:
- **Δx_pelvis**: Change in pelvis x-coordinate (forward distance traveled)
- **ligament_penalty**: Penalty for excessive ligament forces (encourages physiologically realistic motion)

```mermaid
graph LR
    subgraph "Reward Calculation"
        PrevState["Previous State<br/>pelvis_x_prev"]
        CurrState["Current State<br/>pelvis_x_curr"]
        
        DeltaX["Δx = pelvis_x_curr - pelvis_x_prev<br/>(distance traveled)"]
        
        Ligaments["Ligament Forces<br/>Sum of constraint forces<br/>from ligament elements"]
        
        Penalty["ligament_penalty<br/>Scaled sum of ligament forces"]
        
        Reward["reward = Δx - ligament_penalty"]
    end
    
    PrevState --> DeltaX
    CurrState --> DeltaX
    
    Ligaments --> Penalty
    
    DeltaX --> Reward
    Penalty --> Reward
```

**Design Rationale:**

The reward function encourages:
1. **Forward progression**: Positive reward for moving forward
2. **Efficient locomotion**: Penalty for excessive ligament forces discourages jerky or unnatural movements
3. **Balance**: Must maintain sufficient pelvis height to avoid termination

This simple reward structure avoids hand-engineering complex locomotion objectives, allowing the learning algorithm to discover efficient running gaits.

Sources: [docs/_docs/nips2017/interface.md:40-41]()

---

## Episode Termination

An episode terminates when either condition is met:

```mermaid
graph TD
    Step["env.step(action)"]
    
    CheckIterations{"iterations >= 1000?"}
    CheckHeight{"pelvis_ty < 0.65 m?"}
    
    Done["done = True<br/>Episode terminates"]
    Continue["done = False<br/>Episode continues"]
    
    Step --> CheckIterations
    CheckIterations -->|Yes| Done
    CheckIterations -->|No| CheckHeight
    CheckHeight -->|Yes| Done
    CheckHeight -->|No| Continue
```

### Termination Conditions

| Condition | Threshold | Reason |
|-----------|-----------|--------|
| Maximum steps | 1000 iterations | Time limit reached |
| Pelvis too low | `pelvis_ty < 0.65` m | Model has fallen |

**Note:** The pelvis height threshold of 0.65m is higher than the 0.6m threshold used in later challenges, making this environment slightly more forgiving of crouched running gaits.

The episode length of 1000 steps at 0.01s per step equals 10 seconds of simulated time.

Sources: [docs/_docs/nips2017/interface.md:42]()

---

## Usage Example

```python
from osim.env import L2RunEnv
import numpy as np

# Create environment
env = L2RunEnv(visualize=True)

# Reset with challenge-level difficulty
observation = env.reset(difficulty=2, seed=42)

# Run episode
total_reward = 0
for i in range(1000):
    # Random policy (replace with trained controller)
    action = np.random.uniform(0, 1, size=18)
    
    observation, reward, done, info = env.step(action)
    total_reward += reward
    
    if done:
        print(f"Episode ended at step {i}")
        print(f"Total distance: {total_reward:.2f}m")
        break

env.close()
```

Sources: [examples/under-construction/runenv.py:1-13]()

---

## Remote Evaluation via HTTP Client

For submitting to the NIPS 2017 challenge, the HTTP client interface is used:

```mermaid
graph LR
    subgraph "Local Machine"
        Controller["Your Controller<br/>compute_action(obs)"]
    end
    
    subgraph "HTTP Client"
        Client["osim.http.client.Client"]
        Create["env_create(token, 'Run')"]
        Step["env_step(action)"]
        Submit["submit()"]
    end
    
    subgraph "Remote Server"
        Server["grader.crowdai.org<br/>Evaluation Environment"]
        Env["L2RunEnv<br/>difficulty=2"]
    end
    
    Controller --> Client
    Client --> Create
    Create --> Server
    Server --> Env
    
    Controller --> Step
    Step --> Server
    
    Controller --> Submit
    Submit --> Server
```

### Example Submission Code

```python
from osim.http.client import Client

client = Client('http://grader.crowdai.org:1729')

# Create remote environment
observation = client.env_create(token='your_token', env_id='Run')

# Run episode
while True:
    action = your_controller(observation)
    observation, reward, done, info = client.env_step(action)
    
    if done:
        observation = client.env_reset()
        if not observation:
            break

# Submit results
client.submit()
```

The `env_id='Run'` parameter specifies the L2RunEnv environment. The default value in `Client.env_create()` is already `'Run'`, so this parameter can be omitted for L2RunEnv submissions.

Sources: [osim/http/client.py:50-61](), [examples/under-construction/ddpg.keras-rl.py:92-112]()

---

## Comparison with Other Environments

| Feature | L2RunEnv (2017) | ProstheticsEnv (2018) | L2M2019Env (2019) |
|---------|-----------------|------------------------|-------------------|
| **Model** | gait9dof18musc | gait14dof22musc (3D) | gait14dof22musc (3D) |
| **DOF** | 9 (2D planar) | 14 (full 3D) | 8 (3D, simplified) |
| **Muscles** | 18 | 19 (with prosthesis) | 22 |
| **Task** | Run forward | Track velocity target | Navigate to targets |
| **Reward** | Distance - ligament penalty | Velocity tracking error | Multi-component with footsteps |
| **Episode Length** | 1000 steps (10s) | 300 steps (3s) | 1000 steps (10s) Round 1 |
| **Termination** | Height < 0.65m | Height < 0.6m | Height < 0.6m |
| **Obstacles** | Optional (difficulty 1-2) | Optional | None |
| **Target System** | None | Constant velocity | VTgtField dynamic targets |

**Historical Context:**

- **2017**: L2RunEnv introduced basic locomotion with simple distance-based reward
- **2018**: ProstheticsEnv added 3D motion and velocity tracking objectives
- **2019**: L2M2019Env introduced sophisticated navigation with dynamic target fields and footstep-based rewards

Sources: [docs/_docs/nips2017/interface.md:1-45](), [docs/_docs/nips2018/interface.md:1-54]()

---

## Model File Details

The `gait9dof18musc.osim` model file is located at [osim/models/gait9dof18musc.osim]() and contains:

### Bodies
- `ground` (world reference frame)
- `pelvis` (11.777 kg)
- `femur_r`, `femur_l` (9.3014 kg each)
- `tibia_r`, `tibia_l` (3.7075 kg each)
- `talus_r`, `talus_l` (0.1 kg each)
- `calcn_r`, `calcn_l` (1.25 kg each)
- `toes_r`, `toes_l`

### Muscles (18 total)

The model uses `Thelen2003Muscle` components with realistic physiological parameters:
- Maximum isometric force
- Optimal fiber length
- Tendon slack length
- Pennation angle
- Activation/deactivation time constants

The muscle set includes major lower limb muscles:
- Hip flexors/extensors (iliopsoas, gluteus maximus, hamstrings)
- Knee extensors/flexors (quadriceps group, hamstrings)
- Ankle plantarflexors/dorsiflexors (gastrocnemius, soleus, tibialis anterior)

For detailed model specifications, see [OpenSim Model Details](#10.4).

Sources: [osim/models/gait9dof18musc.osim:1-10](), [osim/models/gait9dof18musc.osim:44-622]()

---

## Training Considerations

### Difficulty Progression

A recommended training curriculum:

1. **Stage 1** (`difficulty=0`): Train on clean environment without obstacles to learn basic running gait
2. **Stage 2** (`difficulty=1`): Add obstacles to learn avoidance while maintaining forward motion
3. **Stage 3** (`difficulty=2`): Add muscle strength variation for robustness

### Common Challenges

- **Early termination**: Model falls before learning stable gait
  - Solution: Start with higher initial rewards for maintaining pelvis height
  - Consider curriculum learning with gradually increasing episode lengths

- **Ligament penalties**: Excessive joint constraint forces reduce reward
  - Solution: Models that produce smoother, more physiologically realistic motion will achieve higher rewards

- **Local optima**: Model learns stationary or backwards walking
  - Solution: Ensure sufficient exploration or use reward shaping to encourage forward motion

### Integration with Learning Algorithms

The environment is compatible with standard RL frameworks. See [DDPG Training with keras-rl](#8.4) for neural network-based learning and [CMA-ES Parameter Optimization](#8.5) for evolutionary approaches.

Example frameworks used with L2RunEnv:
- keras-rl with DDPG agents
- OpenAI Baselines
- Custom evolutionary strategies

Sources: [examples/under-construction/ddpg.keras-rl.py:33-89](), [examples/under-construction/train.ddpg.py:36-96]()

---

# Page: Target Generation System

# Target Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



## Purpose and Scope

The Target Generation System provides dynamic velocity target fields for navigation and locomotion tasks in the osim-rl environment. This system generates 2D velocity vector fields that guide the agent toward target locations, creating curriculum-based training scenarios with increasing complexity. The system is primarily used by the NeurIPS 2019 Learn to Move challenge environment.

For information about how rewards are calculated based on velocity deviations, see [L2M2019 Reward Structure](#6.1). For details on how targets integrate into the observation space, see [L2M2019Env (NeurIPS 2019)](#4.1).

---

## System Architecture

The Target Generation System is built around a class hierarchy with three main components:

```mermaid
graph TB
    VTgtField["VTgtField<br/>(Orchestrator)"]
    VTgt0["VTgt0<br/>(Base Class)"]
    VTgtSink["VTgtSink<br/>(Sink-based Navigation)"]
    VTgtConst["VTgtConst<br/>(Constant Velocity)"]
    
    VTgtField -->|"creates and manages"| VTgt0
    VTgt0 -->|"inherits"| VTgtSink
    VTgt0 -->|"inherits"| VTgtConst
    
    VTgtField -->|"version=0"| VTgtConst
    VTgtField -->|"version=1,2,3"| VTgtSink
    
    L2M2019Env["L2M2019Env<br/>(Environment)"]
    L2M2019Env -->|"instantiates in __init__"| VTgtField
    L2M2019Env -->|"calls update() each step"| VTgtField
    L2M2019Env -->|"reads v_tgt_field"| VTgtField
```

**Key Responsibilities:**

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `VTgtField` | High-level orchestration, version management, target achievement detection | `reset()`, `update()`, `get_vtgt()` |
| `VTgt0` | Common infrastructure for grid generation and coordinate transformations | `create_map()`, `get_vtgt_field_local()`, `_generate_grid()` |
| `VTgtSink` | Generates velocity fields that converge to sink points (targets) | `create_vtgt_sink()`, `_set_sink_vtgt_amp()` |
| `VTgtConst` | Generates constant velocity fields for simple forward motion | `create_vtgt_const()` |

**Sources:** [envs/target/v_tgt_field.py:1-372](), [osim/env/osim.py:492-496]()

---

## Target Field Versions

The system provides four versions with increasing difficulty, creating a curriculum from simple forward motion to complex omnidirectional navigation:

```mermaid
graph LR
    v0["Version 0<br/>Constant Forward<br/>Velocity"]
    v1["Version 1<br/>Forward Sinks<br/>0° only"]
    v2["Version 2<br/>±90° Sinks<br/>(Round 1)"]
    v3["Version 3<br/>360° Sinks<br/>(Round 2)"]
    
    v0 -->|"increasing difficulty"| v1
    v1 -->|"increasing difficulty"| v2
    v2 -->|"increasing difficulty"| v3
```

### Version Configuration Table

| Version | Description | Target Direction Range | Velocity Range (m/s) | Target Distance (m) | Max New Targets | Used In |
|---------|-------------|------------------------|----------------------|---------------------|-----------------|---------|
| 0 | Constant forward velocity | N/A | [1.4, 0] fixed | N/A | 1 | Tutorial |
| 1 | Forward sinks only | 0° (forward only) | [0.8, 1.8] | [5, 7] | ∞ | Training |
| 2 | Right hemisphere | [-90°, +90°] | [0.8, 1.8] | [5, 7] | ∞ | Round 1 |
| 3 | Full omnidirectional | [-180°, +180°] | [0.8, 1.8] | [5, 7] | 2 | Round 2 |

**Key Parameters by Version:**

- **`v_amp`**: Target velocity magnitude (version 0 only)
- **`v_amp_rng`**: Range of velocity magnitudes for dynamic variation (versions 1-3)
- **`rng_p_sink_r_th`**: Polar coordinates defining where targets can spawn (distance range, angle range)
- **`r_target`**: Proximity threshold (0.3m) for target achievement
- **`n_new_target`**: Maximum number of new targets that can be generated during an episode

**Sources:** [envs/target/v_tgt_field.py:14-56](), [docs/_docs/nips2019/environment.md:77-78]()

---

## VTgtField Main Class

The `VTgtField` class serves as the primary interface and orchestrator for the target generation system.

### Initialization and Configuration

```mermaid
graph TB
    init["__init__(visualize, version, dt, seed)"]
    reset["reset(version, seed, pose_agent)"]
    
    init -->|"sets up"| params["Core Parameters<br/>dt, visualize, seed"]
    reset -->|"creates"| vtgt_obj["vtgt_obj<br/>(VTgtConst or VTgtSink)"]
    reset -->|"generates"| first_target["First Target<br/>(random position)"]
    reset -->|"initializes"| state["State Variables<br/>t, i, i_target, t_target"]
```

**Core State Variables:**

| Variable | Type | Purpose |
|----------|------|---------|
| `t` | float | Current simulation time (seconds) |
| `i` | int | Current step count |
| `i_target` | int | Number of targets achieved so far |
| `t_target` | float | Time accumulated at current target (for achievement detection) |
| `pose_agent` | ndarray[3] | Agent position: [x, y, theta] |
| `p_sink` | ndarray[2] | Current target position in global coordinates |
| `vtgt_obj` | VTgt0 subclass | Active target field generator |

**Sources:** [envs/target/v_tgt_field.py:60-148]()

---

## Update Loop and Target Management

The `update()` method is called every simulation step to manage target achievement and field updates:

```mermaid
graph TB
    update["update(pose)"]
    update --> check_prox["Check Proximity<br/>||p_sink - pose[0:2]|| < r_target"]
    
    check_prox -->|"inside"| accum["Accumulate Time<br/>t_target += dt"]
    check_prox -->|"outside"| reset_time["Reset Time<br/>t_target = 0"]
    
    accum --> check_achieve["Check Achievement<br/>t_target > t0_target<br/>AND i_target <= n_new_target"]
    
    check_achieve -->|"achieved"| gen_new["Generate New Target<br/>random r, theta<br/>create_vtgt_sink()"]
    check_achieve -->|"not yet"| continue["Continue"]
    
    gen_new --> update_state["i_target++<br/>t_target = 0<br/>flag = 1"]
    continue --> get_field["get_vtgt_field_local(pose)"]
    update_state --> get_field
    
    get_field --> return["Return (v_tgt_field, flag)"]
    
    style update fill:#f9f9f9
    style gen_new fill:#e8f4f8
    style return fill:#f0f0f0
```

**Target Achievement Logic:**

1. **Proximity Check**: Distance from agent to target must be less than `r_target` (0.3m)
2. **Time Accumulation**: Agent must remain within proximity threshold for duration `t0_target` (randomly sampled from [2, 4] seconds)
3. **New Target Generation**: 
   - Polar coordinates: radius from `rng_p_sink_r_th[0]` (5-7m), angle from `rng_p_sink_r_th[1]` (version-dependent)
   - Cumulative path angle: `path_th += del_p_sink_th` to bias toward forward motion
   - Cartesian conversion: `p_sink += [cos(path_th)*r, sin(path_th)*r]`

**Sources:** [envs/target/v_tgt_field.py:161-219]()

---

## Base Class: VTgt0

The `VTgt0` base class provides common infrastructure for coordinate grid management and transformations.

### Grid Generation

The system uses a 2D grid for both the global map and local observations:

**Grid Parameters:**

| Parameter | Global Map | Local Observation |
|-----------|------------|-------------------|
| Range (x, y) | `rng_xy0`: [-20, 20] m each | `rng_get`: [-5, 5] m each |
| Resolution | `res_map`: 2 points/meter | `res_get`: computed for 11×11 grid |
| Total Points | Variable (typically ~80×80) | Fixed 11×11 = 121 points |

```mermaid
graph LR
    global["Global Map<br/>rng_xy: [-20,20]×[-20,20]<br/>res_map: 2 points/m"]
    local["Local Observation<br/>rng_get: [-5,5]×[-5,5]<br/>11×11 grid"]
    
    agent["Agent Pose<br/>[x, y, theta]"]
    
    global -->|"interpolate at"| query["Query Points"]
    agent -->|"defines"| query
    query -->|"rotate by -theta"| local
```

**Grid Generation Implementation:**

The `_generate_grid()` method creates coordinate meshgrids:

```
xo = 0.5 * (rng_xy[0,0] + rng_xy[0,1])  # center x
x_del = (rng_xy[0,1] - xo) * res[0]      # scaled half-width
grid = mgrid[-x_del:x_del+1, -y_del:y_del+1]  # create meshgrid
grid[0] = grid[0]/res[0] + xo            # rescale to actual coordinates
```

**Sources:** [envs/target/v_tgt_field.py:230-261]()

---

## Coordinate Transformations

The system performs transformations between global (world) and local (body-relative) coordinate frames:

```mermaid
graph TB
    subgraph "Global Frame (World)"
        global_map["Global Map<br/>vtgt[0]: x velocities<br/>vtgt[1]: y velocities"]
        global_pose["Agent Pose<br/>(x, y, theta)"]
    end
    
    subgraph "Transformation"
        query["Generate Query Grid<br/>11×11 points in body frame"]
        rotate_pos["Rotate to Global<br/>x' = cos(θ)x - sin(θ)y + x_agent<br/>y' = sin(θ)x + cos(θ)y + y_agent"]
        interp["Interpolate vtgt at<br/>(x', y') positions"]
        rotate_vel["Rotate to Body Frame<br/>vx = cos(-θ)vx' - sin(-θ)vy'<br/>vy = sin(-θ)vx' + cos(-θ)vy'"]
    end
    
    subgraph "Local Frame (Body-Relative)"
        local_field["Local Field<br/>11×11×2 array<br/>observation input"]
    end
    
    global_map --> interp
    global_pose --> rotate_pos
    query --> rotate_pos
    rotate_pos --> interp
    interp --> rotate_vel
    rotate_vel --> local_field
```

**Implementation Details:**

The `get_vtgt_field_local()` method performs these transformations:

1. **Generate local query grid**: 11×11 grid from [-5, 5] m in body frame
2. **Transform query points to global**: Apply rotation `theta` and translation `(x, y)`
3. **Interpolate velocities**: Use `vtgt_interp_x()` and `vtgt_interp_y()` (scipy.interpolate.interp2d)
4. **Transform velocities to body frame**: Apply inverse rotation `-theta`

The resulting 11×11×2 array becomes part of the observation space (242 values total).

**Sources:** [envs/target/v_tgt_field.py:270-308](), [osim/env/osim.py:668-685]()

---

## VTgtSink: Sink-Based Navigation Targets

The `VTgtSink` class generates velocity fields that converge toward sink points, creating navigation tasks:

### Sink Field Generation

```mermaid
graph TB
    create["create_vtgt_sink(p_sink, d_sink, v_amp_rng, v_phase0)"]
    
    create --> orient["Set Orientations<br/>vtgt = -(p - p_sink)<br/>point toward sink"]
    orient --> amp["Set Amplitudes<br/>_set_sink_vtgt_amp()"]
    
    amp --> far["Far from Sink<br/>d > d_sink + d_dec<br/>v = v_amp_rng[1]"]
    amp --> approach["Approaching Sink<br/>d_dec < d < d_sink + d_dec<br/>v = sinusoidal variation"]
    amp --> near["Near Sink<br/>d < d_dec<br/>v = linear decay"]
    
    far --> normalize["Normalize<br/>vtgt *= v_amp / ||vtgt||"]
    approach --> normalize
    near --> normalize
    
    normalize --> interp["Create Interpolators<br/>vtgt_interp_x<br/>vtgt_interp_y"]
```

**Amplitude Calculation:**

The velocity magnitude varies based on distance to the sink:

| Distance Region | Formula | Purpose |
|----------------|---------|---------|
| `d > d_sink + d_dec` | `v = v_amp_rng[1]` (max velocity) | Full speed approach |
| `d_dec < d < d_sink + d_dec` | `v = 0.5*Δv*sin(φ + 2πd/d_sink) + v_mean` | Smooth variation |
| `d < d_dec` (1 meter) | `v = d * v_amp0` | Linear deceleration |

Where:
- `v_amp_rng = [0.8, 1.8]` m/s for versions 1-3
- `v_phase0` is randomly sampled from [-π, π] for variation
- `d_dec = 1` meter (deceleration zone)

**Sources:** [envs/target/v_tgt_field.py:311-350]()

---

## VTgtConst: Constant Velocity Fields

The `VTgtConst` class provides simple constant velocity fields for basic locomotion:

```mermaid
graph TB
    create["create_vtgt_const(v_tgt)"]
    create --> fill_x["Fill vtgt[0] with v_tgt[0]"]
    create --> fill_y["Fill vtgt[1] with v_tgt[1]"]
    fill_x --> interp["Create Interpolators"]
    fill_y --> interp
    
    note["Version 0 Default:<br/>v_tgt = [1.4, 0] m/s<br/>(forward motion only)"]
```

The constant velocity field is spatially uniform across the entire map. Version 0 uses `v_tgt = [1.4, 0]` m/s by default, encouraging steady forward locomotion at human walking speed.

**Sources:** [envs/target/v_tgt_field.py:353-371]()

---

## Integration with L2M2019Env

The target system integrates tightly with the L2M2019 environment:

```mermaid
graph TB
    subgraph "Environment Initialization"
        init["L2M2019Env.__init__(difficulty, seed)"]
        init --> create_vtgt["self.vtgt = VTgtField(visualize, version=difficulty, dt, seed)"]
        init --> space["self.obs_vtgt_space = vtgt.vtgt_space<br/>[-10, 10] × 242"]
    end
    
    subgraph "Episode Reset"
        reset["env.reset(seed, init_pose)"]
        reset --> reset_vtgt["vtgt.reset(version=difficulty, seed)"]
        reset --> get_pose["Extract pelvis pose<br/>[x, -z, yaw]"]
        reset --> first_update["v_tgt_field, flag = vtgt.update(pose)"]
        reset --> store["Store in state_desc['v_tgt_field']"]
    end
    
    subgraph "Simulation Step"
        step["env.step(action)"]
        step --> integrate["osim_model.integrate()"]
        integrate --> update_foot["update_footstep()"]
        update_foot --> get_pose2["Extract new pose"]
        get_pose2 --> update_vtgt["v_tgt_field, flag = vtgt.update(pose)"]
        update_vtgt --> reward["get_reward()<br/>(uses v_body vs v_tgt)"]
    end
    
    init --> reset
    reset --> step
```

**Key Integration Points:**

1. **Initialization** [osim/env/osim.py:492-496]():
   - `VTgtField` instantiated with `version=difficulty` (0-3)
   - Observation space extended with `obs_vtgt_space`

2. **Reset** [osim/env/osim.py:500-546]():
   - `vtgt.reset()` generates first target
   - Pose extracted: `[body_pos.x, -body_pos.z, ground_pelvis.yaw]`
   - Initial field stored in `state_desc['v_tgt_field']`

3. **Step** [osim/env/osim.py:559-578]():
   - Pose updated after physics integration
   - `vtgt.update()` called with new pose
   - Returns `flag_new_v_tgt_field` (1 when target achieved, 0 otherwise)

4. **Observation** [osim/env/osim.py:677-685]():
   - Field flattened: `v_tgt = np.ndarray.flatten(obs_dict['v_tgt_field'])`
   - First 242 values of 339-dimensional observation vector

**Sources:** [osim/env/osim.py:492-578](), [osim/env/osim.py:677-711]()

---

## Target Achievement and Bonus Rewards

The system provides signals for target achievement that trigger bonus rewards in Round 2:

### Achievement Detection Flow

```mermaid
graph TB
    update["vtgt.update(pose)"]
    update --> check_dist["Distance Check<br/>||p_sink - pose[0:2]|| < 0.3m"]
    
    check_dist -->|"inside"| accum_time["t_target += dt"]
    check_dist -->|"outside"| reset_timer["t_target = 0"]
    
    accum_time --> check_duration["Duration Check<br/>t_target > t0_target<br/>(2-4 seconds)"]
    
    check_duration -->|"yes"| check_count["Count Check<br/>i_target <= n_new_target"]
    check_duration -->|"no"| flag_false["flag = 0"]
    
    check_count -->|"yes"| generate["Generate New Target<br/>i_target++<br/>flag = 1"]
    check_count -->|"no (max reached)"| flag_false
    
    reset_timer --> flag_false
    flag_false --> return_field["Return (field, 0)"]
    generate --> return_field2["Return (new_field, 1)"]
```

### Round 2 Bonus Reward

When `flag_new_v_tgt_field = 1` in Round 2 (difficulty=3), the agent receives a large task bonus:

**Reward Calculation:**

- **Normal footstep reward**: Based on duration, velocity deviation, and effort
- **Target achievement bonus**: +500 points (first time reaching target)
- **Maximum achievements**: 2 targets per episode (25 seconds)

The bonus is awarded in the `get_reward_2()` method when the simulation ends successfully and targets were achieved.

**Achievement Timing:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `r_target` | 0.3 m | Proximity threshold for "at target" |
| `t0_target` | [2, 4] sec (random) | Required dwell time |
| `n_new_target` | 2 (v3), ∞ (v1-2) | Max new targets per episode |
| Bonus points | 500 | Per target (Round 2 only) |

**Sources:** [envs/target/v_tgt_field.py:161-190](), [osim/env/osim.py:825-883]()

---

## Configuration Parameters Reference

### VTgtField Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `visualize` | bool | True | Enable matplotlib visualization |
| `version` | int | 1 | Target version (0-3) |
| `dt` | float | 0.01 | Simulation timestep (seconds) |
| `dt_visualize` | float | 0.5 | Visualization update interval |
| `seed` | int | None | Random seed for reproducibility |

### Version-Specific Parameters

**Stored in `ver` dictionary:**

| Parameter | v0 | v1 | v2 | v3 |
|-----------|----|----|----|----|
| `res_map` | [2, 2] | [2, 2] | [2, 2] | [2, 2] |
| `rng_xy0` | [-20, 20] × 2 | [-20, 20] × 2 | [-20, 20] × 2 | [-20, 20] × 2 |
| `rng_get` | [-5, 5] × 2 | [-5, 5] × 2 | [-5, 5] × 2 | [-5, 5] × 2 |
| `v_amp` | [1.4, 0] | N/A | N/A | N/A |
| `v_amp_rng` | N/A | [0.8, 1.8] | [0.8, 1.8] | [0.8, 1.8] |
| `rng_p_sink_r_th` | N/A | [5,7] × [0,0] | [5,7] × [-π/2,π/2] | [5,7] × [-π,π] |
| `r_target` | N/A | 0.3 | 0.3 | 0.3 |
| `n_new_target` | 1 | ∞ | ∞ | 2 |

All distances in meters, angles in radians.

**Sources:** [envs/target/v_tgt_field.py:11-56]()

---

## Visualization System

When `visualize=True`, the system creates real-time matplotlib plots:

```mermaid
graph LR
    subgraph "Global View (Top)"
        global_plot["Quiver Plot<br/>Full velocity field<br/>Agent trajectory"]
    end
    
    subgraph "Local View (Bottom)"
        local_plot["Quiver Plot<br/>Body-relative field<br/>Agent at (0,0)"]
    end
    
    update_loop["update() called<br/>every dt"]
    update_loop -->|"every dt_visualize"| refresh["Refresh plots<br/>Add agent position<br/>Update quivers"]
    
    refresh --> global_plot
    refresh --> local_plot
```

**Visualization Components:**

- **Global map** (top subplot): Shows full velocity field with agent trajectory as black dots
- **Local map** (bottom subplot): Shows 11×11 body-relative field, agent always at origin
- **Update frequency**: Controlled by `dt_visualize` (default 0.5s) to avoid slowing simulation
- **Quiver colors**: Scaled by velocity magnitude `R = sqrt(U² + V²)`

**Testing the visualization:**

```bash
python -m envs.target.test_v_tgt
```

This script runs a 25-second simulation with the target visualization enabled.

**Sources:** [envs/target/v_tgt_field.py:118-217](), [envs/target/test_v_tgt.py:1-40]()

---

# Page: VTgtField Class Architecture

# VTgtField Class Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



## Purpose and Scope

This page details the class hierarchy and architecture of the velocity target field system used to generate dynamic navigation targets for locomotion environments. The `VTgtField` system consists of a base class `VTgt0` that provides coordinate grid generation and interpolation infrastructure, two subclasses (`VTgtSink` and `VTgtConst`) that implement different target field patterns, and an orchestrator class `VTgtField` that manages target updates and version selection.

For information about the four curriculum versions and their difficulty progression, see [Target Versions and Curriculum](#5.2). For target proximity detection and bonus rewards, see [Target Reaching and Bonus Rewards](#5.3).

**Sources:** [envs/target/v_tgt_field.py:1-372]()

---

## Class Hierarchy Overview

The target generation system uses a three-tier class hierarchy where the base class provides grid generation and interpolation utilities, specialized subclasses implement different velocity field patterns, and an orchestrator manages lifecycle and version switching.

**Diagram: VTgtField Class Hierarchy**

```mermaid
classDiagram
    class VTgt0 {
        +ndarray map
        +ndarray vtgt
        +interp2d vtgt_interp_x
        +interp2d vtgt_interp_y
        +ndarray res_map
        +ndarray res_get
        +ndarray rng_get
        +__init__(rng_xy, res_map, rng_get, res_get)
        +create_map(rng_xy)
        +_generate_grid(rng_xy, res)
        +get_vtgt(xy) ndarray
        +get_vtgt_field_local(pose) ndarray
    }
    
    class VTgtSink {
        +create_vtgt_sink(p_sink, d_sink, v_amp_rng, v_phase0)
        -_set_sink_vtgt_amp(p_sink, d_sink, v_amp_rng, v_phase0, d_dec)
    }
    
    class VTgtConst {
        +ndarray v_tgt
        +__init__(v_tgt, rng_xy, res_map, rng_get, res_get)
        +create_vtgt_const(v_tgt)
    }
    
    class VTgtField {
        +dict ver
        +ndarray nn_get
        +VTgt0 vtgt_obj
        +ndarray pose_agent
        +ndarray p_sink
        +int i_target
        +float t_target
        +__init__(visualize, version, dt, dt_visualize, seed)
        +reset(version, seed, pose_agent)
        +update(pose) tuple
        +create_vtgt_const(v_tgt)
        +create_vtgt_sink(v_amp_rng)
        +get_vtgt(xy) ndarray
        +get_vtgt_field_local(pose) ndarray
    }
    
    VTgt0 <|-- VTgtSink
    VTgt0 <|-- VTgtConst
    VTgtField o-- VTgt0 : delegates to
```

**Sources:** [envs/target/v_tgt_field.py:230-371]()

---

## VTgt0 Base Class

The `VTgt0` class provides the foundational infrastructure for generating and querying velocity target fields. It manages coordinate grid generation, field interpolation, and coordinate transformations between global and body-local reference frames.

### Grid Generation

The base class maintains two grid systems defined by resolution and range parameters:

| Grid Type | Purpose | Parameters |
|-----------|---------|------------|
| Map grid (`self.map`) | Stores velocity field values across global space | `rng_xy`, `res_map` |
| Get grid (query grid) | Defines observation window in body-local frame | `rng_get`, `res_get` |

The `_generate_grid()` method constructs 2D meshgrids using `numpy.mgrid`:

```
Grid construction: [envs/target/v_tgt_field.py:253-261]()
- Calculate center point: xo = 0.5*(rng_xy[0,0] + rng_xy[0,1])
- Calculate scaled range: x_del = (rng_xy[0,1] - xo)*res[0]
- Generate integer meshgrid: mgrid[-x_del:x_del+1, -y_del:y_del+1]
- Scale to physical coordinates: grid/res + center_offset
```

**Sources:** [envs/target/v_tgt_field.py:230-261]()

### Coordinate Frame Transformations

The `get_vtgt_field_local()` method transforms velocity targets from the global frame to the agent's body-local frame through a three-step process:

**Diagram: Coordinate Transformation Pipeline**

```mermaid
graph LR
    A["Global Frame<br/>Map Grid"] --> B["Generate Query<br/>Grid in Body Frame"]
    B --> C["Transform Query Points<br/>to Global Frame"]
    C --> D["Interpolate vtgt<br/>at Query Points"]
    D --> E["Rotate vtgt Vectors<br/>to Body Frame"]
    E --> F["Return Local<br/>Field (2,11,11)"]
    
    B -.rotation matrix.-> C
    C -.vtgt_interp_x/y.-> D
    D -.inverse rotation.-> E
```

The transformation equations implemented at [envs/target/v_tgt_field.py:270-308]():

1. **Query grid generation in body frame**: Creates 11×11 grid in range `rng_get` (default [-5, 5] × [-5, 5])
2. **Transform query points to global frame**:
   - `get_map_x = cos(θ)*grid_x - sin(θ)*grid_y + xy[0]`
   - `get_map_y = sin(θ)*grid_x + cos(θ)*grid_y + xy[1]`
3. **Interpolate velocity values**: Uses `scipy.interpolate.interp2d` objects `vtgt_interp_x` and `vtgt_interp_y`
4. **Rotate velocity vectors to body frame**:
   - `vtgt_x_local = cos(-θ)*vtgt_x_global - sin(-θ)*vtgt_y_global`
   - `vtgt_y_local = sin(-θ)*vtgt_x_global + cos(-θ)*vtgt_y_global`

**Sources:** [envs/target/v_tgt_field.py:270-308]()

### Field Interpolation

The base class creates `scipy.interpolate.interp2d` objects for bilinear interpolation of velocity components. These interpolators are initialized by subclasses after populating `self.vtgt`:

```
Interpolator usage pattern:
- Subclass fills self.vtgt[0] (x-component) and self.vtgt[1] (y-component)
- Subclass creates: self.vtgt_interp_x = interpolate.interp2d(...)
- Query via: vtgt_x = self.vtgt_interp_x(query_x, query_y)
```

The `get_vtgt()` method provides point queries at arbitrary `(x, y)` positions: [envs/target/v_tgt_field.py:264-267]()

**Sources:** [envs/target/v_tgt_field.py:232-267](), [scipy interpolation used at lines 8, 328-329, 369-370]()

---

## VTgtSink Subclass

The `VTgtSink` class generates velocity fields that point toward a sink location, creating navigation tasks where the agent must reach specific targets. This is the primary pattern used in NeurIPS 2019 Round 1 and Round 2.

### Sink Field Construction

The `create_vtgt_sink()` method constructs fields pointing toward `p_sink`:

1. **Set field directions**: Creates grid centered at `-p_sink` so all vectors point toward origin (sink location)
   ```
   [envs/target/v_tgt_field.py:321-323]()
   rng_xy = (-p_sink + self.map_rng_xy.T).T
   self.vtgt = -self._generate_grid(rng_xy, self.res_map)
   ```

2. **Set field magnitudes**: Calls `_set_sink_vtgt_amp()` to modulate speeds based on distance from sink

**Sources:** [envs/target/v_tgt_field.py:311-330]()

### Velocity Amplitude Modulation

The `_set_sink_vtgt_amp()` method implements a three-zone velocity profile:

| Zone | Distance from Sink | Velocity Magnitude |
|------|-------------------|-------------------|
| Far | `d > d_sink + d_dec` | Maximum: `v_amp_rng[1]` |
| Approach | `d_dec < d < d_sink + d_dec` | Sinusoidal variation around mean |
| Near | `d < d_dec` (default 1m) | Linear decrease to zero |

The sinusoidal variation creates natural speed fluctuations during approach:

```
Amplitude calculation [envs/target/v_tgt_field.py:332-350]():
v_phase = v_phase0 + (d/d_sink)*2π
v_amp = 0.5*Δv_amp_rng*sin(v_phase) + mean(v_amp_rng)

where:
- v_phase0: random phase offset in [-π, π]
- v_amp_rng: typically [0.8, 1.8] m/s
```

**Sources:** [envs/target/v_tgt_field.py:332-350]()

---

## VTgtConst Subclass

The `VTgtConst` class generates uniform velocity fields with constant direction and magnitude across the entire map. This pattern is used in version 0 for basic forward locomotion tasks.

### Constant Field Construction

The constructor initializes a uniform field:

```
Initialization [envs/target/v_tgt_field.py:353-362]():
- Creates map grid via super().__init__()
- Fills self.vtgt[0] with v_tgt[0] (x-component)
- Fills self.vtgt[1] with v_tgt[1] (y-component)
- Default v_tgt = [1.4, 0] m/s (forward motion only)
```

The `create_vtgt_const()` method allows runtime updates of the constant velocity vector: [envs/target/v_tgt_field.py:365-370]()

**Sources:** [envs/target/v_tgt_field.py:353-371]()

---

## VTgtField Orchestrator Class

The `VTgtField` class manages the lifecycle of velocity target fields, handling version selection, target generation, proximity detection, and field updates. It acts as the high-level interface used by `L2M2019Env`.

### Version Configuration

The class maintains version-specific parameters in the `ver` dictionary:

| Parameter | Description | Version 0 | Version 1-3 |
|-----------|-------------|-----------|-------------|
| `res_map` | Map grid resolution | [2, 2] | [2, 2] |
| `rng_xy0` | Map extent relative to agent | [-20,20]×[-20,20] | [-20,20]×[-20,20] |
| `rng_get` | Observation window | [-5,5]×[-5,5] | [-5,5]×[-5,5] |
| `v_amp_rng` | Velocity amplitude range | N/A | [0.8, 1.8] m/s |
| `rng_p_sink_r_th` | Sink spawn range (r, θ) | N/A | See [Target Versions](#5.2) |
| `r_target` | Target proximity radius | N/A | 0.3 m |
| `n_new_target` | Max target count | 1 | ∞ (v1,v2), 2 (v3) |

**Sources:** [envs/target/v_tgt_field.py:14-56]()

### Initialization and Reset

The `reset()` method configures the field based on version:

**Diagram: VTgtField Reset Flow**

```mermaid
graph TD
    A["reset(version, seed)"] --> B{"version == 0?"}
    B -->|Yes| C["Create VTgtConst<br/>with v_amp=[1.4, 0]"]
    B -->|No| D["Create VTgtSink"]
    D --> E["Random spawn<br/>first sink"]
    E --> F["Sample r ~ uniform(rng_p_sink_r_th[0])"]
    F --> G["Sample θ ~ uniform(rng_p_sink_r_th[1])"]
    G --> H["p_sink = pose_agent + [r*cos(θ), r*sin(θ)]"]
    H --> I["create_vtgt_sink()"]
    C --> J["Initialize visualization<br/>if visualize=True"]
    I --> J
```

**Sources:** [envs/target/v_tgt_field.py:70-148]()

### Target Update Mechanism

The `update()` method is called every timestep by `L2M2019Env.step()`:

```
Update logic [envs/target/v_tgt_field.py:161-219]():

1. Increment time: self.t += self.dt
2. Update agent pose: self.pose_agent = pose
3. Check proximity: distance = ||p_sink - pose_agent[0:2]||
4. If distance < r_target:
   - Accumulate time at target: self.t_target += self.dt
5. If t_target > t0_target (2-4 sec) and i_target <= n_new_target:
   - Generate new sink with random displacement
   - path_th += del_p_sink_th (cumulative heading)
   - p_sink += [r*cos(path_th), r*sin(path_th)]
   - Recreate map and field
   - Set flag_target_achieved = 1
6. Get local field: vtgt_obj.get_vtgt_field_local(pose)
7. Return: (v_tgt_field, flag_target_achieved)
```

The returned `flag_target_achieved` signals to `L2M2019Env` when to award the 500-point target bonus in Round 2.

**Sources:** [envs/target/v_tgt_field.py:161-219]()

### Delegation Methods

`VTgtField` delegates field queries to the active `vtgt_obj` (either `VTgtSink` or `VTgtConst`):

| Method | Delegate Target | Return Value |
|--------|----------------|--------------|
| `get_vtgt(xy)` | `vtgt_obj.get_vtgt(xy)` | Target velocity at global position (2,) |
| `get_vtgt_field_local(pose)` | `vtgt_obj.get_vtgt_field_local(pose)` | Local field window (2,11,11) |

**Sources:** [envs/target/v_tgt_field.py:222-227]()

---

## Integration with L2M2019Env

The `L2M2019Env` class instantiates and manages a `VTgtField` object to provide navigation targets as part of the observation space.

### Instantiation and Configuration

During environment initialization:

```
From osim/env/osim.py [lines 492-495]():

from envs.target import VTgtField
self.vtgt = VTgtField(
    visualize=visualize,
    version=self.difficulty,  # Maps difficulty to vtgt version
    dt=self.osim_model.stepsize,  # 0.01 sec
    seed=seed
)
```

The `difficulty` parameter maps to `version`: difficulties 0-3 correspond to vtgt versions 0-3.

**Sources:** [osim/env/osim.py:492-495]()

### Field Updates During Simulation

On each environment step:

```
Step integration [osim/env/osim.py:559-578]():

1. Execute base step: super().step(action_mapped, ...)
2. Update time: self.t += self.osim_model.stepsize
3. Update footstep detection: self.update_footstep()
4. Get pelvis pose:
   pose = [pelvis_x, -pelvis_z, pelvis_yaw]
5. Update target field:
   self.v_tgt_field, self.flag_new_v_tgt_field = self.vtgt.update(pose)
6. Construct observation with v_tgt_field
```

The negative sign on pelvis Z coordinate converts from OpenSim's Z-right convention to the target field's Y-right convention.

**Sources:** [osim/env/osim.py:559-578]()

### Observation Space Integration

The velocity target field is included in observations:

```
State descriptor augmentation [osim/env/osim.py:720-738]():

d = super(L2M2019Env, self).get_state_desc()
d['v_tgt_field'] = self.v_tgt_field  # shape: (2, 11, 11)
return d

Observation vector construction [osim/env/osim.py:677-685]():

v_tgt = np.ndarray.flatten(obs_dict['v_tgt_field'])
res += v_tgt.tolist()  # First 242 elements of 339-dim observation
```

The flattened field occupies elements 0-241 of the 339-dimensional observation vector: 2 × 11 × 11 = 242 values.

**Sources:** [osim/env/osim.py:677-685](), [osim/env/osim.py:720-738]()

---

## Data Flow Architecture

**Diagram: VTgtField Data Flow in L2M2019Env**

```mermaid
graph TB
    subgraph "L2M2019Env Initialization"
        A["L2M2019Env.__init__()"] --> B["VTgtField(version=difficulty)"]
        B --> C["VTgtField.reset()"]
        C --> D{"version == 0?"}
        D -->|Yes| E["vtgt_obj = VTgtConst"]
        D -->|No| F["vtgt_obj = VTgtSink"]
    end
    
    subgraph "Environment Reset"
        G["L2M2019Env.reset()"] --> H["vtgt.reset(version, seed)"]
        H --> I["Create initial sink<br/>or constant field"]
        I --> J["vtgt.update(initial_pose)"]
        J --> K["v_tgt_field, flag = .."]
    end
    
    subgraph "Step Loop"
        L["L2M2019Env.step(action)"] --> M["super().step()<br/>integrate dynamics"]
        M --> N["Get pelvis pose<br/>[x, -z, yaw]"]
        N --> O["vtgt.update(pose)"]
        O --> P["Check proximity<br/>to p_sink"]
        P -->|Near target| Q["Accumulate t_target"]
        P -->|Far from target| R["Reset t_target"]
        Q --> S{"t_target > threshold?"}
        S -->|Yes| T["Generate new sink<br/>flag_new_v_tgt_field=1"]
        S -->|No| U["flag_new_v_tgt_field=0"]
        R --> U
        T --> V["vtgt_obj.get_vtgt_field_local(pose)"]
        U --> V
        V --> W["Return (v_tgt_field, flag)"]
    end
    
    subgraph "Observation Construction"
        X["get_state_desc()"] --> Y["Add v_tgt_field<br/>to state dict"]
        Y --> Z["get_observation()"]
        Z --> AA["Flatten v_tgt_field<br/>242 values"]
        AA --> AB["Prepend to<br/>observation vector"]
    end
    
    K --> X
    W --> X
```

**Sources:** [osim/env/osim.py:462-578](), [envs/target/v_tgt_field.py:70-219]()

---

## Class Responsibilities Summary

| Class | Primary Responsibility | Key Methods |
|-------|----------------------|-------------|
| `VTgt0` | Grid generation, interpolation, coordinate transforms | `_generate_grid()`, `get_vtgt()`, `get_vtgt_field_local()` |
| `VTgtSink` | Sink-based navigation fields with amplitude modulation | `create_vtgt_sink()`, `_set_sink_vtgt_amp()` |
| `VTgtConst` | Uniform constant-velocity fields | `create_vtgt_const()` |
| `VTgtField` | Lifecycle management, version selection, proximity detection | `reset()`, `update()`, `create_vtgt_sink()` |

**Sources:** [envs/target/v_tgt_field.py:1-372]()

---

# Page: Target Versions and Curriculum

# Target Versions and Curriculum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



## Purpose and Scope

This document describes the target velocity field version system and difficulty progression in the `VTgtField` class. The system implements a four-level curriculum that progresses from simple constant-velocity locomotion to complex omnidirectional navigation tasks. This curriculum is used by the `L2M2019Env` to create progressively challenging training scenarios and competition rounds.

For information about the target field architecture and interpolation mechanics, see [VTgtField Class Architecture](#5.1). For details on target reaching detection and bonus rewards, see [Target Reaching and Bonus Rewards](#5.3).

---

## Version Overview

The `VTgtField` system defines four versions (0-3), each representing a distinct navigation task with increasing complexity. These versions control target generation parameters, directional constraints, and the number of targets to reach.

### Version Definitions Table

| Version | Name | Description | Target Direction | Velocity Range | Use Case |
|---------|------|-------------|------------------|----------------|----------|
| 0 | Constant | Fixed forward velocity | N/A (constant) | [1.4, 0] m/s | Basic locomotion training |
| 1 | Forward Sinks | Dynamic targets ahead | 0° only | [0.8, 1.8] m/s | Learning target following |
| 2 | Lateral Sinks | Dynamic targets forward/sides | [-90°, +90°] | [0.8, 1.8] m/s | Round 1 competition |
| 3 | Omnidirectional | Dynamic targets all directions | [-180°, +180°] | [0.8, 1.8] m/s | Round 2 competition |

Sources: [envs/target/v_tgt_field.py:14-56](), [docs/_docs/nips2019/environment.md:37-38]()

---

## Version Parameter Specifications

Each version is defined by a set of parameters stored in the `VTgtField.ver` dictionary. The key parameters control map resolution, target placement, and velocity characteristics.

```mermaid
graph TB
    subgraph "Version 0: Constant"
        V0["ver['ver00']"]
        V0 --> V0_params["res_map: [2,2]<br/>v_amp: [1.4, 0]<br/>n_new_target: 1"]
    end
    
    subgraph "Version 1: Forward Sinks"
        V1["ver['ver01']"]
        V1 --> V1_params["res_map: [2,2]<br/>v_amp_rng: [0.8, 1.8]<br/>rng_p_sink_r_th: [[5,7], [0,0]]<br/>r_target: 0.3<br/>n_new_target: inf"]
    end
    
    subgraph "Version 2: Lateral Sinks"
        V2["ver['ver02']"]
        V2 --> V2_params["res_map: [2,2]<br/>v_amp_rng: [0.8, 1.8]<br/>rng_p_sink_r_th: [[5,7], [-90°,90°]]<br/>r_target: 0.3<br/>n_new_target: inf"]
    end
    
    subgraph "Version 3: Omnidirectional"
        V3["ver['ver03']"]
        V3 --> V3_params["res_map: [2,2]<br/>v_amp_rng: [0.8, 1.8]<br/>rng_p_sink_r_th: [[5,7], [-180°,180°]]<br/>r_target: 0.3<br/>n_new_target: 2"]
    end
```

### Key Parameters Explained

**`res_map`**: Grid resolution multiplier for the velocity field map (always [2, 2] for all versions)

**`v_amp` / `v_amp_rng`**: Target velocity magnitude. Version 0 uses a fixed value, while versions 1-3 use a random range.

**`rng_p_sink_r_th`**: Defines sink (target) placement constraints:
- First element `[5, 7]`: radial distance from agent (5-7 meters)
- Second element: angular constraint (direction relative to agent heading)
  - Version 1: `[0, 0]` → directly ahead
  - Version 2: `[-90°, 90°]` → forward hemisphere (right side constraint for Round 1)
  - Version 3: `[-180°, 180°]` → full 360° (any direction for Round 2)

**`r_target`**: Proximity radius (0.3 meters) within which the agent must remain to register target achievement

**`n_new_target`**: Maximum number of targets:
- Version 0: 1 (single constant velocity)
- Version 1-2: `inf` (unlimited consecutive targets)
- Version 3: 2 (two targets for Round 2's task bonus structure)

Sources: [envs/target/v_tgt_field.py:16-55]()

---

## Difficulty-to-Version Mapping

The `L2M2019Env` uses a `difficulty` parameter that maps to target field versions and time limits. This mapping is established in the `set_difficulty()` method.

```mermaid
graph LR
    subgraph "L2M2019Env.set_difficulty()"
        D0["difficulty=0"] --> V0["version=0<br/>time_limit=1000"]
        D1["difficulty=1"] --> V1["version=1<br/>time_limit=1000"]
        D2["difficulty=2"] --> V2["version=2<br/>time_limit=1000<br/>Round 1"]
        D3["difficulty=3"] --> V3["version=3<br/>time_limit=2500<br/>Round 2"]
    end
    
    V0 --> TF0["VTgtField(version=0)<br/>Constant velocity"]
    V1 --> TF1["VTgtField(version=1)<br/>Forward targets"]
    V2 --> TF2["VTgtField(version=2)<br/>±90° targets"]
    V3 --> TF3["VTgtField(version=3)<br/>360° targets"]
    
    style D2 stroke-width:3px
    style D3 stroke-width:3px
```

### Implementation Details

The difficulty-version mapping is implemented in two locations:

**Environment initialization:**
```python
# osim/env/osim.py:462-494
self.vtgt = VTgtField(visualize=visualize, version=self.difficulty, 
                      dt=self.osim_model.stepsize, seed=seed)
```

**Difficulty configuration:**
```python
# osim/env/osim.py:448-460
def set_difficulty(self, difficulty):
    self.difficulty = difficulty
    if difficulty == 0:
        self.time_limit = 1000
    if difficulty == 1:
        self.time_limit = 1000
    if difficulty == 2:
        self.time_limit = 1000  # 10 seconds
        print("difficulty 2 for Round 1")
    if difficulty == 3:
        self.time_limit = 2500  # 25 seconds
        print("difficulty 3 for Round 2")
```

Sources: [osim/env/osim.py:448-494](), [examples/sim_L2M2019_randomrun.py:9-24]()

---

## Curriculum Progression Design

The four versions form a carefully designed curriculum that progressively introduces navigation complexity while maintaining similar velocity magnitudes.

### Progression Architecture

```mermaid
graph TD
    Start["Training Start"] --> V0_Phase["Version 0: Constant<br/>Learn basic gait"]
    V0_Phase --> V0_Skills["Skills: Balance, Forward locomotion<br/>No direction changes"]
    
    V0_Skills --> V1_Phase["Version 1: Forward Sinks<br/>Learn target tracking"]
    V1_Phase --> V1_Skills["Skills: Speed modulation<br/>Deceleration near targets<br/>Direction: Forward only"]
    
    V1_Skills --> V2_Phase["Version 2: ±90° Sinks<br/>Round 1 Competition"]
    V2_Phase --> V2_Skills["Skills: Lateral turning<br/>Right/Left navigation<br/>Direction: Right hemisphere"]
    
    V2_Skills --> V3_Phase["Version 3: 360° Sinks<br/>Round 2 Competition"]
    V3_Phase --> V3_Skills["Skills: Full turning<br/>Backward walking<br/>Multi-target sequencing"]
    
    style V2_Phase fill:#f9f9f9
    style V3_Phase fill:#f9f9f9
```

### Complexity Factors

| Factor | V0 | V1 | V2 | V3 |
|--------|----|----|----|----|
| **Direction Changes** | None | None | ±90° | ±180° |
| **Speed Modulation** | Fixed | Variable (decel) | Variable (decel) | Variable (decel) |
| **Target Count** | 1 | Unlimited | Unlimited | 2 (with bonuses) |
| **Episode Length** | 10s | 10s | 10s | 25s |
| **Task Bonus** | No | No | No | Yes (500 pts) |
| **Backward Walking** | No | No | No | Required |

Sources: [envs/target/v_tgt_field.py:14-55](), [osim/env/osim.py:448-460]()

---

## Version-Specific Target Generation

The version parameter controls which target generation strategy is used: constant velocity fields (`VTgtConst`) or sink-based fields (`VTgtSink`).

```mermaid
graph TB
    Reset["VTgtField.reset(version)"] --> CheckVer{"version == 0?"}
    
    CheckVer -->|Yes| V0Gen["VTgtConst"]
    CheckVer -->|No| V123Gen["VTgtSink"]
    
    V0Gen --> V0Create["create_vtgt_const(v_tgt)<br/>Fill entire grid with [1.4, 0]"]
    
    V123Gen --> SinkPlace["Random sink placement<br/>r ~ uniform(5, 7)<br/>θ ~ uniform(θ_min, θ_max)"]
    SinkPlace --> SinkField["create_vtgt_sink()<br/>Velocity vectors point toward sink<br/>Amplitude varies with distance"]
    
    V0Create --> Interp["Interpolation setup<br/>vtgt_interp_x, vtgt_interp_y"]
    SinkField --> Interp
    
    Interp --> Ready["Field ready for<br/>get_vtgt_field_local()"]
```

### Version 0: Constant Velocity

Version 0 uses `VTgtConst` to create a uniform velocity field:

```python
# envs/target/v_tgt_field.py:94-99
if self.ver['version'] is 0:
    self.vtgt_obj = VTgtConst(v_tgt=self.ver['ver00']['v_amp'],
        rng_xy=self.rng_xy, res_map=self.res_map,
        rng_get=self.rng_get, res_get=self.res_get)
    self.create_vtgt_const(v_tgt=self.ver['ver00']['v_amp'])
```

### Versions 1-3: Sink-Based Fields

Versions 1-3 use `VTgtSink` to create fields with velocity sinks (attractors):

```python
# envs/target/v_tgt_field.py:100-115
elif self.ver['version'] in [1, 2, 3]:
    self.vtgt_obj = VTgtSink(rng_xy=self.rng_xy, res_map=self.res_map,
            rng_get=self.rng_get, res_get=self.res_get)
    
    # Random sink placement within angular constraints
    del_p_sink_r = np.random.uniform(self.rng_p_sink_r_th[0,0], 
                                     self.rng_p_sink_r_th[0,1])
    del_p_sink_th = np.random.uniform(self.rng_p_sink_r_th[1,0], 
                                      self.rng_p_sink_r_th[1,1])
    del_p_sink_x = np.cos(del_p_sink_th)*del_p_sink_r
    del_p_sink_y = np.sin(del_p_sink_th)*del_p_sink_r
    self.p_sink = self.pose_agent[0:2] + np.array([del_p_sink_x, del_p_sink_y])
    self.create_vtgt_sink(self.v_amp_rng)
```

Sources: [envs/target/v_tgt_field.py:70-115](), [envs/target/v_tgt_field.py:150-159]()

---

## Target Regeneration Logic

Versions 1-3 support consecutive target generation when the agent reaches a target. The regeneration logic differs based on version:

```mermaid
graph TB
    Update["VTgtField.update(pose)"] --> CheckDist{"distance to sink<br/>< r_target?"}
    
    CheckDist -->|No| Reset_t["t_target = 0"]
    CheckDist -->|Yes| Increment["t_target += dt"]
    
    Reset_t --> Continue["Continue with<br/>current target"]
    
    Increment --> CheckTime{"t_target ><br/>t0_target?"}
    CheckTime -->|No| Continue
    
    CheckTime -->|Yes| CheckCount{"i_target <<br/>n_new_target?"}
    
    CheckCount -->|No| NoRegen["No regeneration<br/>flag_target_achieved=1"]
    CheckCount -->|Yes| Regen["Generate new target<br/>New random r, θ<br/>Update map<br/>flag_target_achieved=1"]
    
    Regen --> ResetTime["t_target = 0<br/>i_target += 1"]
    NoRegen --> ResetTime
```

### Version-Specific Regeneration Behavior

**Version 1 (Forward Sinks):**
- `n_new_target = inf`: Unlimited targets
- New targets always generated directly ahead (θ ∈ [0, 0])
- Agent maintains forward trajectory with speed modulation

**Version 2 (±90° Sinks - Round 1):**
- `n_new_target = inf`: Unlimited targets  
- New targets in forward hemisphere (θ ∈ [-90°, 90°])
- Simulates navigation in open space with right-side bias

**Version 3 (360° Sinks - Round 2):**
- `n_new_target = 2`: Exactly two targets per episode
- New targets in any direction (θ ∈ [-180°, 180°])
- After second target, no more regeneration (encourages staying at target)
- Task bonus awarded for reaching each target (see [Target Reaching and Bonus Rewards](#5.3))

Sources: [envs/target/v_tgt_field.py:161-219]()

---

## Usage Examples

### Setting Version During Training

```python
# Example from sim_L2M2019_randomrun.py:9-18
round_n = 2  # Round 2

if round_n == 1:
    difficulty = 2  # Round 1: version=2, ±90° targets
elif round_n == 2:
    difficulty = 3  # Round 2: version=3, 360° targets

env = L2M2019Env(seed=seed, difficulty=difficulty)
```

### Testing Target Field Versions

```python
# Example from test_v_tgt.py:11-22
version = 3  # Test omnidirectional navigation
# 0: constant forward velocities
# 1: consecutive sinks forward for walking
# 2: consecutive sinks for walking (-90 < th < 90) (Round 1)
# 3: consecutive sinks for walking (-180 < th < 180) (Round 2)

vtgt_v1 = VTgtField(version=version, dt=dt)
vtgt_v1.reset(version=version, seed=0)

# Simulation loop with target field updates
for t in np.arange(0, t_sim, dt):
    pose = np.array([x, y, th])
    vtgt_field_local, flag_new_target = vtgt_v1.update(pose)
```

Sources: [examples/sim_L2M2019_randomrun.py:1-34](), [envs/target/test_v_tgt.py:1-40]()

---

## Summary

The target version system creates a four-stage curriculum:

1. **Version 0**: Establishes basic locomotion with constant forward velocity
2. **Version 1**: Introduces target tracking with forward sinks only  
3. **Version 2**: Adds lateral navigation (Round 1 competition setting)
4. **Version 3**: Requires full omnidirectional control (Round 2 competition setting)

The progression maintains consistent velocity magnitudes (0.8-1.8 m/s for versions 1-3) while systematically increasing directional complexity and task requirements. This design allows agents to develop capabilities incrementally, from basic gait to sophisticated navigation.

Sources: [envs/target/v_tgt_field.py:1-372](), [osim/env/osim.py:367-878](), [docs/_docs/nips2019/environment.md:1-100]()

---

# Page: Target Reaching and Bonus Rewards

# Target Reaching and Bonus Rewards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



This document describes the target proximity detection mechanism, time accumulation logic, and the task bonus reward system in the L2M2019 environment. These features enable the challenge's navigation objectives by detecting when the agent successfully reaches and maintains position near velocity field sinks.

For information about target field generation and versions, see [Target Versions and Curriculum](#5.2). For the complete reward calculation including footstep and effort components, see [L2M2019 Reward Structure](#6.1).

---

## Overview

The target reaching system operates continuously during simulation to:
1. Monitor the agent's distance from the current target sink
2. Accumulate time spent within the target radius
3. Signal when a target has been successfully reached
4. Generate new targets in Round 2 after achievement
5. Trigger task bonus rewards for successful navigation

---

## Proximity Detection Mechanism

The system uses Euclidean distance in the XY plane (ground plane) to determine if the agent is within the target region.

```mermaid
graph TB
    subgraph "VTgtField.update()"
        A["Agent Pose<br/>(x, y, theta)"]
        B["Target Sink Position<br/>(p_sink[0], p_sink[1])"]
        C["Calculate Distance<br/>norm(p_sink - pose[0:2])"]
        D{"Distance < r_target<br/>(0.3 meters)?"}
        E["Increment t_target<br/>+= dt"]
        F["Reset t_target<br/>= 0"]
        G["Check Achievement<br/>Criteria"]
        
        A --> C
        B --> C
        C --> D
        D -->|Yes| E
        D -->|No| F
        E --> G
        F --> G
    end
```

**Sources:** [envs/target/v_tgt_field.py:161-220]()

### Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `r_target` | 0.3 meters | Radius threshold for target proximity |
| `dt` | 0.01 seconds | Simulation timestep |
| `t0_target` | 2-4 seconds (random) | Required time to achieve target |

**Sources:** [envs/target/v_tgt_field.py:33,43,54,84,157]()

---

## Time Accumulation Logic

The `VTgtField` class maintains a continuous timer that tracks how long the agent has been within the target radius.

```mermaid
stateDiagram-v2
    [*] --> OutsideRadius: Initialize
    OutsideRadius --> WithinRadius: Distance < r_target
    WithinRadius --> WithinRadius: t_target += dt
    WithinRadius --> OutsideRadius: Distance >= r_target
    OutsideRadius --> OutsideRadius: t_target = 0
    WithinRadius --> TargetAchieved: t_target > t0_target
    TargetAchieved --> [*]
```

### Implementation Details

The time accumulation logic in `VTgtField.update()`:

```python
# Conceptual code from envs/target/v_tgt_field.py:170-177
if np.linalg.norm(self.p_sink - self.pose_agent[0:2]) < self.r_target:
    self.t_target += self.dt  # Accumulate time
else:
    self.t_target = 0  # Reset if agent leaves radius
```

**Critical behavior:** The timer resets immediately when the agent moves outside the target radius, requiring continuous presence within the region.

**Sources:** [envs/target/v_tgt_field.py:170-173]()

---

## Target Achievement Criteria

A target is considered "achieved" when both conditions are satisfied:

1. **Temporal Criterion**: `t_target > t0_target` (agent has stayed 2-4 seconds continuously)
2. **Sequential Criterion**: `i_target <= n_new_target` (not exceeded max targets)

```mermaid
graph LR
    A["t_target accumulated"] --> B{"t_target ><br/>t0_target?"}
    C["i_target counter"] --> D{"i_target <=<br/>n_new_target?"}
    B -->|Yes| E[AND Gate]
    D -->|Yes| E
    E --> F["flag_target_achieved = 1"]
    F --> G["Increment i_target"]
    F --> H["Reset t_target = 0"]
    F --> I["Generate New Target<br/>(if i_target < n_new_target)"]
```

**Sources:** [envs/target/v_tgt_field.py:176-190]()

### Version-Specific Target Counts

| Version | `n_new_target` | Description |
|---------|----------------|-------------|
| 0 (Constant velocity) | 1 | No new targets |
| 1 (Forward sinks) | ∞ (`float("inf")`) | Unlimited consecutive targets |
| 2 (±90° sinks, Round 1) | ∞ (`float("inf")`) | Unlimited consecutive targets |
| 3 (360° sinks, Round 2) | 2 | Maximum 2 target achievements |

**Sources:** [envs/target/v_tgt_field.py:24,34,44,55]()

---

## Flag Signaling System

The `flag_new_v_tgt_field` signal communicates target achievements from `VTgtField` to `L2M2019Env`.

```mermaid
sequenceDiagram
    participant Env as L2M2019Env
    participant VTgt as VTgtField
    participant Reward as Reward Function
    
    Env->>VTgt: update(pose)
    VTgt->>VTgt: Check proximity
    VTgt->>VTgt: Accumulate time
    
    alt Target Achieved
        VTgt->>VTgt: flag_target_achieved = 1
        VTgt->>VTgt: Create new target (if applicable)
        VTgt-->>Env: (v_tgt_field, flag=1)
        Env->>Env: Store flag_new_v_tgt_field
        Env->>Reward: get_reward()
        Reward->>Reward: Check flag_new_v_tgt_field
        Reward-->>Env: reward + task_bonus
    else Not Achieved
        VTgt-->>Env: (v_tgt_field, flag=0)
        Env->>Reward: get_reward()
        Reward-->>Env: reward
    end
```

### Integration Points

**In reset():**
```python
# Line 546 in osim/env/osim.py
self.v_tgt_field, self.flag_new_v_tgt_field = self.vtgt.update(pose)
```

**In step():**
```python
# Line 568 in osim/env/osim.py
self.v_tgt_field, self.flag_new_v_tgt_field = self.vtgt.update(self.pose)
```

**Sources:** [osim/env/osim.py:546,568]()

---

## Task Bonus Reward System (Round 2)

In Round 2 (`difficulty=3`), the environment provides a significant bonus reward when targets are achieved. This incentivizes navigation to specific locations rather than just maintaining forward locomotion.

### Bonus Trigger Conditions

The task bonus is awarded when:
- `flag_new_v_tgt_field == True` (target just achieved)
- Round 2 mode is active (`difficulty == 3`)
- Called from within `get_reward_2()` function

```mermaid
graph TB
    A["Simulation Step"] --> B["get_reward_2()"]
    B --> C["Base Rewards<br/>(alive, footstep)"]
    C --> D{"flag_new_v_tgt_field<br/>== True?"}
    D -->|Yes| E["Add Task Bonus<br/>R_target"]
    D -->|No| F["No Bonus"]
    E --> G["Total Reward"]
    F --> G
    
    style E fill:#fff,stroke:#333,stroke-width:2px
```

### Round Differences

| Aspect | Round 1 (difficulty=2) | Round 2 (difficulty=3) |
|--------|------------------------|------------------------|
| **Max targets** | Unlimited | 2 targets per episode |
| **Target directions** | Right side only (±90°) | All directions (360°) |
| **Task bonus** | Not available | Large bonus per target |
| **Episode length** | 10 seconds (1000 steps) | 25 seconds (2500 steps) |

**Sources:** [osim/env/osim.py:454-460](), [envs/target/v_tgt_field.py:42-55]()

---

## New Target Generation

When a target is achieved and `i_target < n_new_target`, a new sink is created with random properties:

```mermaid
graph TB
    A["Target Achieved"] --> B{"i_target <<br/>n_new_target?"}
    B -->|Yes| C["Sample Random Distance<br/>del_p_sink_r ~ Uniform(5, 7)"]
    B -->|No| D["No New Target"]
    C --> E["Sample Random Angle<br/>del_p_sink_th ~ Uniform(range)"]
    E --> F["Update path_th<br/>+= del_p_sink_th"]
    F --> G["Compute New Position<br/>p_sink += (cos, sin) * r"]
    G --> H["Update Map Range<br/>rng_xy centered on agent"]
    H --> I["Create New Sink<br/>vtgt_obj.create_vtgt_sink()"]
    I --> J["Increment i_target<br/>Reset t_target"]
```

### Position Calculation

New targets are placed relative to the previous target using polar coordinates:

| Parameter | Version 1 | Version 2 (Round 1) | Version 3 (Round 2) |
|-----------|-----------|---------------------|---------------------|
| Distance range | [5, 7] meters | [5, 7] meters | [5, 7] meters |
| Angle range | [0°, 0°] | [-90°, +90°] | [-180°, +180°] |

The angle is cumulative: `path_th += del_p_sink_th`, creating a continuous path rather than random jumps.

**Sources:** [envs/target/v_tgt_field.py:178-187]()

---

## Success Criteria (Round 2)

The `flag_success` variable in Round 2 reward function defines overall episode success:

```python
# Lines 854-857 in osim/env/osim.py
flag_success = (not self.is_done()  # Model did not fall
    and (self.osim_model.istep >= self.spec.timestep_limit)  # Reached 25 sec
    and self.footstep['n'] > 5)  # Took more than 5 footsteps
```

This combines:
1. **Stability**: Pelvis height maintained above 0.6m
2. **Completion**: Full 25-second episode duration
3. **Activity**: Minimum locomotion demonstrated (>5 steps)

Success enables retrieval of accumulated footstep rewards even if the final step is incomplete.

**Sources:** [osim/env/osim.py:854-857]()

---

## Implementation Classes and Methods

### Key Class: `VTgtField`

| Method | Purpose | Returns |
|--------|---------|---------|
| `update(pose)` | Main logic: proximity check, time accumulation, achievement detection | `(v_tgt_field, flag_target_achieved)` |
| `create_vtgt_sink(...)` | Generates new velocity field sink | None |
| `get_vtgt(xy)` | Queries target velocity at position | `np.array([vx, vy])` |

### Key Class: `L2M2019Env`

| Attribute | Type | Purpose |
|-----------|------|---------|
| `flag_new_v_tgt_field` | `bool` | Stores target achievement signal |
| `v_tgt_field` | `np.ndarray` | Current velocity field (2×11×11) |
| `vtgt` | `VTgtField` | Target field generator instance |

**Sources:** [envs/target/v_tgt_field.py:11-228](), [osim/env/osim.py:367-873]()

---

## Timing Parameters Summary

```mermaid
graph LR
    A["t0_target<br/>Random(2, 4) sec"] --> B["Required<br/>Dwell Time"]
    C["dt<br/>0.01 sec"] --> D["Time<br/>Increment"]
    E["r_target<br/>0.3 meters"] --> F["Spatial<br/>Threshold"]
    
    B --> G["Achievement<br/>Logic"]
    D --> G
    F --> G
```

These parameters create a balance:
- **2-4 seconds** is long enough to require deliberate control but short enough to achieve twice in 25 seconds
- **0.3 meters** radius allows some position variation (comparable to human foot placement)
- **0.01 second** timestep matches simulation resolution

**Sources:** [envs/target/v_tgt_field.py:157](), [osim/env/osim.py:21]()

---

# Page: Reward Functions

# Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/faq.md](docs/_docs/faq.md)
- [docs/_docs/models/advanced.md](docs/_docs/models/advanced.md)
- [docs/_docs/models/index.md](docs/_docs/models/index.md)
- [docs/_docs/models/interface.md](docs/_docs/models/interface.md)
- [docs/_docs/nips2018/evaluation.md](docs/_docs/nips2018/evaluation.md)
- [docs/_docs/nips2018/index.md](docs/_docs/nips2018/index.md)
- [docs/_docs/nips2018/submission.md](docs/_docs/nips2018/submission.md)
- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [docs/_docs/training.md](docs/_docs/training.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



This page documents the reward calculation system across all environments in osim-rl, with primary focus on the `L2M2019Env` reward structure used in the NeurIPS 2019 challenge. For information about target generation that affects velocity-based rewards, see [Target Generation System](#5). For environment-specific observation spaces and action spaces, see [Environments Reference](#4).

## Overview

The reward system in osim-rl varies by environment and is designed to encourage biomechanically realistic locomotion while achieving task objectives. The most sophisticated implementation is in `L2M2019Env`, which uses a multi-component reward structure that evaluates step-level behavior rather than instantaneous actions, mimicking how human locomotion is naturally evaluated.

**Key Design Principles:**
- **Step-based evaluation**: Rewards accumulate over complete footsteps rather than per timestep
- **Multi-objective**: Balances survival, task completion, energy efficiency, and movement quality
- **Round-specific**: Different reward structures for Round 1 (basic locomotion) and Round 2 (navigation with targets)

## Reward Architecture

The following diagram shows the overall reward calculation flow in `L2M2019Env`:

```mermaid
graph TB
    subgraph "State Updates (per timestep)"
        step["step()"]
        update_footstep["update_footstep()"]
        state_desc["get_state_desc()"]
        
        step --> update_footstep
        step --> state_desc
    end
    
    subgraph "Reward Calculation"
        get_reward["get_reward()"]
        difficulty{"difficulty == 3?"}
        get_reward_1["get_reward_1()<br/>Round 1"]
        get_reward_2["get_reward_2()<br/>Round 2"]
        
        get_reward --> difficulty
        difficulty -->|No| get_reward_1
        difficulty -->|Yes| get_reward_2
    end
    
    subgraph "Reward Components"
        R_alive["R_alive<br/>Survival reward<br/>+0.1 per step"]
        R_step["R_step<br/>Footstep rewards"]
        R_target["R_target<br/>Target bonus<br/>(Round 2 only)"]
        
        get_reward_1 --> R_alive
        get_reward_1 --> R_step
        
        get_reward_2 --> R_alive
        get_reward_2 --> R_step
        get_reward_2 --> R_target
    end
    
    subgraph "Accumulation State"
        d_reward["d_reward dict<br/>Tracks accumulated values"]
        footstep["footstep dict<br/>Tracks step detection"]
        
        R_step -.-> d_reward
        update_footstep --> footstep
    end
    
    state_desc --> get_reward
    footstep --> get_reward
```

**Sources:** [osim/env/osim.py:741-872]()

## Round-Specific Configurations

The reward function switches behavior based on the `difficulty` parameter:

| Parameter | Round 1 | Round 2 |
|-----------|---------|---------|
| `difficulty` | 2 | 3 |
| Time limit | 10 seconds (1000 steps) | 25 seconds (2500 steps) |
| Target velocity | Right-side only | Omnidirectional (360°) |
| Velocity weight | `w_v_tgt = 1` | `w_v_tgt_R2 = 3` |
| Target bonus | Not applicable | 500 points (up to 2x) |
| Success condition | Survive 10s | Reach targets & survive 25s |

**Sources:** [osim/env/osim.py:448-460](), [docs/_docs/nips2019/environment.md:40-68]()

## Component 1: Survival Reward (R_alive)

The survival reward provides a constant baseline incentive to remain upright:

$$R_{alive} = \sum_{i} r_{alive}$$

where $r_{alive} = 0.1$ per timestep.

**Implementation:**
```python
# From L2M2019Env.get_reward_1() and get_reward_2()
reward += self.d_reward['alive']  # 0.1 added each step
```

**Purpose:** Encourages solutions that prioritize staying alive over short-term gains. Over a 10-second Round 1 trial, this contributes 100 points of baseline reward.

**Termination Condition:** The episode ends when `pelvis height < 0.6m`, preventing further survival rewards.

**Sources:** [osim/env/osim.py:741-753](), [osim/env/osim.py:774-776](), [osim/env/osim.py:833-835]()

## Component 2: Footstep Detection

Footstep detection triggers the calculation of step-based rewards. Detection uses ground reaction forces (GRF):

```mermaid
graph LR
    subgraph "Footstep State Tracking"
        footstep_dict["footstep dict"]
        n["n: step count"]
        new["new: boolean flag"]
        r_contact["r_contact: right foot"]
        l_contact["l_contact: left foot"]
        
        footstep_dict --> n
        footstep_dict --> new
        footstep_dict --> r_contact
        footstep_dict --> l_contact
    end
    
    subgraph "Detection Logic"
        state["state_desc['forces']"]
        foot_r["foot_r GRF"]
        foot_l["foot_l GRF"]
        threshold["Threshold:<br/>-0.05 × MASS × G"]
        
        state --> foot_r
        state --> foot_l
        foot_r --> threshold
        foot_l --> threshold
    end
    
    subgraph "State Transition"
        prev_contact["Previous contact state"]
        curr_contact["Current contact state"]
        transition["New contact detected?"]
        
        prev_contact --> transition
        curr_contact --> transition
        transition -->|Yes| increment["n += 1<br/>new = True"]
        transition -->|No| keep["new = False"]
    end
    
    threshold --> curr_contact
    r_contact --> prev_contact
    l_contact --> prev_contact
```

**Detection Algorithm:**
1. Read vertical GRF for each foot from `state_desc['forces']['foot_r'][1]` and `foot_l[1]`
2. Contact detected if: $GRF_y < -0.05 \times MASS \times G$ (upward force exceeds 5% body weight)
3. New footstep occurs on transition from no-contact to contact for either foot
4. Increment `footstep['n']` and set `footstep['new'] = True`

**Sources:** [osim/env/osim.py:590-603](), [osim/env/osim.py:372-375]()

## Component 3: Footstep Rewards (R_step)

Footstep rewards are calculated when `footstep['new'] == True`:

$$R_{step} = \sum_{step_i} (w_{step} \cdot r_{step} - w_{vel} \cdot c_{vel} - w_{eff} \cdot c_{eff})$$

### Sub-Component 3.1: Step Duration Reward

$$r_{step} = \Delta t_{step_i} = \sum_{i \in step_i} \Delta t_i$$

This is the time duration of the completed footstep, accumulated in `d_reward['footstep']['del_t']`.

**Implementation:**
```python
# Accumulated each timestep
self.d_reward['footstep']['del_t'] += dt  # dt = 0.01 sec

# Applied when footstep detected
reward_footstep_0 = self.d_reward['weight']['footstep'] * self.d_reward['footstep']['del_t']
```

**Weight:** $w_{step} = 10$

**Rationale:** Prevents solutions from avoiding steps or taking unnaturally tiny steps. Longer step durations earn proportionally more reward.

**Sources:** [osim/env/osim.py:785](), [osim/env/osim.py:797-799](), [osim/env/osim.py:748]()

### Sub-Component 3.2: Velocity Deviation Cost

$$c_{vel} = \left\| \sum_{i \in step_i} (v_{pel} - v_{tgt}) \Delta t_i \right\|$$

This penalizes deviation from target velocity, averaged over the footstep duration:

**Calculation Flow:**
```mermaid
graph TB
    pelvis_pos["Pelvis position<br/>body_pos['pelvis']"]
    pelvis_vel["Pelvis velocity<br/>body_vel['pelvis']"]
    
    vtgt_field["VTgtField.get_vtgt()<br/>Target velocity at position"]
    
    deviation["v_body - v_tgt"]
    accumulate["Integrate over step:<br/>del_v += (v_body - v_tgt) × dt"]
    
    on_footstep["On footstep detection"]
    cost["cost = w_vel × ||del_v||"]
    
    pelvis_pos --> vtgt_field
    vtgt_field --> deviation
    pelvis_vel --> deviation
    
    deviation --> accumulate
    accumulate --> on_footstep
    on_footstep --> cost
```

**Weights:**
- Round 1: $w_{vel} = 1$
- Round 2: $w_{vel} = 3$ (stricter velocity tracking)

**Implementation:**
```python
# Per timestep accumulation
p_body = [state_desc['body_pos']['pelvis'][0], -state_desc['body_pos']['pelvis'][2]]
v_body = [state_desc['body_vel']['pelvis'][0], -state_desc['body_vel']['pelvis'][2]]
v_tgt = self.vtgt.get_vtgt(p_body).T

self.d_reward['footstep']['del_v'] += (v_body - v_tgt) * dt

# On footstep
reward_footstep_v = -self.d_reward['weight']['v_tgt'] * np.linalg.norm(self.d_reward['footstep']['del_v']) / self.LENGTH0
```

**Sources:** [osim/env/osim.py:788-793](), [osim/env/osim.py:805](), [osim/env/osim.py:750-751](), [osim/env/osim.py:869]()

### Sub-Component 3.3: Effort Cost

$$c_{eff} = \sum_{i \in step_i} \sum_{m}^{muscles} A_m^2 \Delta t_i$$

This penalizes muscle activation squared (modeling metabolic cost):

**Implementation:**
```python
# Per timestep accumulation
ACT2 = 0
for muscle in sorted(state_desc['muscles'].keys()):
    ACT2 += np.square(state_desc['muscles'][muscle]['activation'])

self.d_reward['effort'] += ACT2 * dt
self.d_reward['footstep']['effort'] += ACT2 * dt

# On footstep
reward_footstep_e = -self.d_reward['weight']['effort'] * self.d_reward['footstep']['effort']
```

**Weight:** $w_{eff} = 1$

**Rationale:** Encourages energy-efficient gaits. Squared activation penalizes high activations more than proportionally.

**Sources:** [osim/env/osim.py:778-783](), [osim/env/osim.py:808](), [osim/env/osim.py:749]()

## Component 4: Target Bonus (R_target) - Round 2 Only

In Round 2 (`difficulty=3`), reaching and staying near velocity targets awards a large bonus:

**Conditions:**
1. `flag_new_v_tgt_field == True` (returned from `VTgtField.update()`)
2. Model stays within `r_target = 0.3m` of sink for `t0_target = 2-4` seconds (randomized)
3. Maximum 2 bonuses per episode (`n_new_target = 2`)

**Bonus Value:** 500 points per target reached

**Mechanism:**
```python
# In get_reward_2()
flag_success = (not self.is_done()  # model did not fall
    and (self.osim_model.istep >= self.spec.timestep_limit)  # reached end
    and self.footstep['n'] > 5)  # took more than 5 footsteps

if self.footstep['new'] or flag_success:
    # ... calculate footstep rewards ...
    
    # Add target bonus if flag was set
    if self.flag_new_v_tgt_field:
        reward += 500
```

**Note:** The actual implementation appears to award the bonus when the target is reached (via `flag_new_v_tgt_field` from `VTgtField`), not explicitly in the reward function code shown.

**Sources:** [osim/env/osim.py:855-872](), [envs/target/v_tgt_field.py:169-190](), [docs/_docs/nips2019/environment.md:63-66]()

## Reward Initialization

The reward tracking state is initialized at the start of each episode:

```mermaid
graph TB
    reset["reset()"]
    init_reward["init_reward()"]
    init_reward_1["init_reward_1()"]
    
    reset --> init_reward
    init_reward --> init_reward_1
    
    subgraph "d_reward Structure"
        weights["weight dict:<br/>footstep: 10<br/>effort: 1<br/>v_tgt: 1<br/>v_tgt_R2: 3"]
        alive["alive: 0.1"]
        effort["effort: 0"]
        footstep_dict["footstep dict:<br/>effort: 0<br/>del_t: 0<br/>del_v: 0"]
    end
    
    init_reward_1 --> weights
    init_reward_1 --> alive
    init_reward_1 --> effort
    init_reward_1 --> footstep_dict
    
    subgraph "Footstep State"
        n["n: 0"]
        new["new: False"]
        r_contact["r_contact: 1"]
        l_contact["l_contact: 1"]
    end
    
    reset --> n
    reset --> new
    reset --> r_contact
    reset --> l_contact
```

**Sources:** [osim/env/osim.py:741-759](), [osim/env/osim.py:497-505]()

## Complete Reward Calculation Flow

The following diagram shows the complete execution flow:

```mermaid
stateDiagram-v2
    [*] --> reset
    
    reset --> init_structures: Initialize d_reward,<br/>footstep dicts
    
    init_structures --> step_loop: Begin episode
    
    step_loop --> integrate: Apply action,<br/>advance simulation
    
    integrate --> update_footstep: Check GRFs
    
    update_footstep --> check_contact: Contact detected?
    
    check_contact --> new_footstep: Yes (transition)
    check_contact --> continue: No
    
    new_footstep --> set_flag: footstep['new'] = True<br/>footstep['n'] += 1
    continue --> no_flag: footstep['new'] = False
    
    set_flag --> get_reward
    no_flag --> get_reward
    
    get_reward --> add_alive: reward += 0.1
    
    add_alive --> accumulate: Accumulate ACT²,<br/>del_t, del_v
    
    accumulate --> check_new: footstep['new']?
    
    check_new --> calc_footstep: Yes
    check_new --> return_reward: No
    
    calc_footstep --> r_step_0: +w_step × del_t
    r_step_0 --> r_step_v: -w_vel × ||del_v||
    r_step_v --> r_step_e: -w_eff × effort
    r_step_e --> reset_accum: Reset del_t,<br/>del_v, effort
    
    reset_accum --> check_success: Check success<br/>(Round 2)
    
    check_success --> add_bonus: flag_new_v_tgt_field?
    check_success --> return_reward: No bonus
    
    add_bonus --> bonus: reward += 500
    bonus --> return_reward
    
    return_reward --> check_done: done or<br/>time_limit?
    
    check_done --> [*]: Yes
    check_done --> step_loop: No
```

**Sources:** [osim/env/osim.py:559-578](), [osim/env/osim.py:761-823](), [osim/env/osim.py:825-872]()

## Implementation Reference

### Key Methods

| Method | Location | Purpose |
|--------|----------|---------|
| `init_reward()` | [osim/env/osim.py:741-742]() | Entry point for reward initialization |
| `init_reward_1()` | [osim/env/osim.py:744-759]() | Initializes `d_reward` dictionary structure |
| `get_reward()` | [osim/env/osim.py:761-764]() | Routes to Round 1 or Round 2 implementation |
| `get_reward_1()` | [osim/env/osim.py:766-823]() | Round 1 reward calculation (difficulty ≠ 3) |
| `get_reward_2()` | [osim/env/osim.py:825-872]() | Round 2 reward calculation (difficulty = 3) |
| `update_footstep()` | [osim/env/osim.py:590-603]() | Detects new footsteps from GRF |

### Key Constants

| Constant | Value | Location | Description |
|----------|-------|----------|-------------|
| `MASS` | 75.165 kg | [osim/env/osim.py:373]() | Total body mass |
| `G` | 9.80665 m/s² | [osim/env/osim.py:374]() | Gravitational acceleration |
| `LENGTH0` | 1.0 m | [osim/env/osim.py:376]() | Normalization constant for velocities |
| `d_reward['alive']` | 0.1 | [osim/env/osim.py:753]() | Per-step survival reward |
| `d_reward['weight']['footstep']` | 10 | [osim/env/osim.py:748]() | Step duration weight |
| `d_reward['weight']['effort']` | 1 | [osim/env/osim.py:749]() | Effort cost weight |
| `d_reward['weight']['v_tgt']` | 1 | [osim/env/osim.py:750]() | Velocity deviation weight (Round 1) |
| `d_reward['weight']['v_tgt_R2']` | 3 | [osim/env/osim.py:751]() | Velocity deviation weight (Round 2) |

**Sources:** [osim/env/osim.py:367-396](), [osim/env/osim.py:741-759]()

## Other Environment Reward Functions

### ProstheticsEnv (NIPS 2018)

The `ProstheticsEnv` uses a simpler distance-based reward:

$$reward = 9 - |v_x - 3|^2$$

where $v_x$ is the horizontal velocity of the pelvis. The trial terminates if pelvis height drops below 0.6m or after 300 timesteps (3 seconds). This reward structure encourages maintaining a target velocity of 3 m/s.

**Sources:** [docs/_docs/nips2018/evaluation.md:15-19]()

### L2RunEnv (NIPS 2017)

The `L2RunEnv` rewards distance traveled per timestep:

$$reward = distance\_traveled$$

This simple formulation encourages forward locomotion without explicit velocity targets.

**Sources:** [docs/_docs/models/index.md:23-32]()

### Arm2DEnv (Tutorial)

The `Arm2DEnv` uses negative distance to target:

$$reward = -distance\_from\_target$$

The objective is to reach a randomly positioned target that changes every 3 seconds.

**Sources:** [docs/_docs/models/index.md:7-21]()

## Design Considerations

### Why Step-Based Evaluation?

Human locomotion naturally varies velocity within each step cycle. Instantaneous velocity penalties would incorrectly penalize this natural variation. By accumulating deviations over complete footsteps and averaging, the reward allows for within-step velocity fluctuations while still enforcing step-averaged velocity tracking.

### Why Squared Activation Cost?

Metabolic energy expenditure in muscles scales approximately quadratically with activation. This physiologically-motivated cost function encourages solutions that use lower, sustained activations rather than brief, high-intensity activations.

### Success Bonus Timing

In Round 1, a small bonus (+10) is awarded at successful completion to avoid penalizing solutions that terminate mid-step. In Round 2, the target bonuses (+500 each) dominate the reward structure, creating a clear hierarchical objective: reach targets first, optimize movement quality second.

**Sources:** [osim/env/osim.py:817-821](), [docs/_docs/nips2019/environment.md:47-56]()

---

# Page: L2M2019 Reward Structure

# L2M2019 Reward Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



This page details the multi-component reward function for the L2M2019 environment, including the survival reward (`R_alive`), footstep-based rewards (`R_step`), and target bonuses (`R_target`). For information about the target generation system that influences velocity costs, see [Target Generation System](#5). For details on footstep detection mechanics, see [Footstep Detection and Rewards](#6.2).

## Purpose and Scope

The L2M2019 reward function is designed to encourage natural, energy-efficient locomotion toward target velocities. It operates on a per-timestep and per-footstep basis, with significant differences between Round 1 and Round 2 of the competition. This page explains each reward component, their weights, and how they combine to produce the total reward signal.

---

## Reward Components Overview

The total reward consists of three components with different characteristics:

| Component | Frequency | Round 1 | Round 2 | Purpose |
|-----------|-----------|---------|---------|---------|
| `R_alive` | Every timestep | ✓ | ✓ | Survival incentive |
| `R_step` | Each footstep | ✓ | ✓ | Locomotion quality |
| `R_target` | Target reached | ✗ | ✓ | Navigation task bonus |

**Mathematical Formulation:**

**Round 1:**
```
J(π) = R_alive + R_step
     = Σᵢ r_alive + Σ_step_i (w_step·r_step - w_vel·c_vel - w_eff·c_eff)
```

**Round 2:**
```
J(π) = R_alive + R_step + R_target
     = Σᵢ r_alive + Σ_step_i (w_step·r_step - w_vel·c_vel - w_eff·c_eff) + bonus_target
```

Sources: [docs/_docs/nips2019/environment.md:40-68](), [osim/env/osim.py:741-886]()

---

## Reward Calculation Flow

```mermaid
graph TB
    subgraph "Per-Timestep Processing"
        Step["step(action)"]
        UpdateFootstep["update_footstep()"]
        GetReward["get_reward()"]
    end
    
    subgraph "Reward Selection"
        DiffCheck{"difficulty == 3?"}
        GetReward1["get_reward_1()<br/>(Round 1)"]
        GetReward2["get_reward_2()<br/>(Round 2)"]
    end
    
    subgraph "Accumulation State"
        DReward["d_reward dict"]
        Alive["d_reward['alive']<br/>= 0.1"]
        Effort["d_reward['effort']<br/>+= ACT²·dt"]
        FootstepState["d_reward['footstep']<br/>{'effort', 'del_t', 'del_v'}"]
    end
    
    subgraph "Footstep Event"
        NewFootstep{"footstep['new']<br/>== True?"}
        CalcR0["reward_footstep_0<br/>= 10·del_t"]
        CalcRv["reward_footstep_v<br/>= -w·||del_v||"]
        CalcRe["reward_footstep_e<br/>= -1·effort"]
        ResetAccum["Reset accumulation:<br/>del_t, del_v, effort = 0"]
    end
    
    subgraph "Success Bonus"
        SuccessCheck{"Reached<br/>time limit?"}
        Bonus["reward += 10<br/>(Round 1 only)"]
    end
    
    Step --> UpdateFootstep
    UpdateFootstep --> GetReward
    GetReward --> DiffCheck
    DiffCheck -->|"Round 1<br/>(difficulty=2)"| GetReward1
    DiffCheck -->|"Round 2<br/>(difficulty=3)"| GetReward2
    
    GetReward1 --> DReward
    GetReward2 --> DReward
    
    DReward --> Alive
    DReward --> Effort
    DReward --> FootstepState
    
    FootstepState --> NewFootstep
    NewFootstep -->|Yes| CalcR0
    CalcR0 --> CalcRv
    CalcRv --> CalcRe
    CalcRe --> ResetAccum
    
    NewFootstep -->|No| SuccessCheck
    ResetAccum --> SuccessCheck
    
    SuccessCheck -->|Yes| Bonus
```

**Diagram: Reward Calculation Pipeline**

This diagram shows how rewards are calculated each timestep through method calls in `L2M2019Env`. The `step()` method triggers footstep detection, which then determines whether to award footstep-based rewards.

Sources: [osim/env/osim.py:559-578](), [osim/env/osim.py:761-823](), [osim/env/osim.py:825-886]()

---

## R_alive: Survival Reward

The survival reward provides a constant positive signal each timestep to encourage the agent to remain upright and avoid termination.

**Value:** `0.1` per timestep (Δt = 0.01 seconds)

**Calculation:**
```python
reward += self.d_reward['alive']  # Always 0.1
```

**Purpose:**
- Biases search toward solutions that survive longer
- Provides baseline positive reward before footsteps occur
- Ensures failed policies (early falls) receive negative cumulative reward

**Accumulation:**
- Over 10 seconds (1000 timesteps): 100 points
- Over 25 seconds (2500 timesteps): 250 points

Sources: [osim/env/osim.py:753](), [osim/env/osim.py:774-776](), [osim/env/osim.py:833-835]()

---

## R_step: Footstep-Based Rewards

Footstep rewards evaluate the quality of each step taken, combining three factors: step duration, velocity tracking, and energy efficiency. Rewards are calculated only when `footstep['new'] == True`.

### Footstep Detection

A new footstep is registered when either foot transitions from non-contact to contact with the ground:

```python
# Ground reaction force threshold: 5% of body weight
threshold = 0.05 * (MASS * G)
r_contact = (forces['foot_r'][1] < -threshold)
l_contact = (forces['foot_l'][1] < -threshold)

# Detect new step on contact transition
footstep['new'] = (not prev_r_contact and r_contact) or 
                   (not prev_l_contact and l_contact)
```

For detailed footstep mechanics, see [Footstep Detection and Rewards](#6.2).

Sources: [osim/env/osim.py:590-603]()

### Component Breakdown

```mermaid
graph LR
    subgraph "Footstep Reward Calculation"
        NewStep["New Footstep Detected"]
        
        subgraph "Positive Component"
            R0["reward_footstep_0<br/>= w_step · del_t<br/>= 10 · del_t"]
        end
        
        subgraph "Velocity Cost"
            DelV["del_v = Σ(v_pel - v_tgt)·dt<br/>(accumulated)"]
            Rv["reward_footstep_v<br/>= -w_vel · ||del_v||<br/>Round 1: w_vel=1<br/>Round 2: w_vel=3"]
        end
        
        subgraph "Effort Cost"
            Effort["effort = Σ(ACT²)·dt<br/>(accumulated)"]
            Re["reward_footstep_e<br/>= -w_eff · effort<br/>= -1 · effort"]
        end
        
        Total["Total R_step<br/>= R0 + Rv + Re"]
    end
    
    NewStep --> R0
    NewStep --> DelV
    NewStep --> Effort
    
    DelV --> Rv
    Effort --> Re
    
    R0 --> Total
    Rv --> Total
    Re --> Total
```

**Diagram: Footstep Reward Components**

Sources: [osim/env/osim.py:796-814](), [osim/env/osim.py:859-873]()

### 1. Step Duration Reward (r_step)

**Formula:** `reward_footstep_0 = w_step · del_t`

**Weight:** `w_step = 10`

**Purpose:** Rewards making footsteps (prevents standing still) while penalizing unnecessarily small/frequent steps.

**Typical Values:**
- Normal walking step (~0.5s): 10 × 0.5 = 5 points
- Quick step (~0.3s): 10 × 0.3 = 3 points
- Slow step (~0.7s): 10 × 0.7 = 7 points

Sources: [osim/env/osim.py:748](), [osim/env/osim.py:799](), [osim/env/osim.py:863]()

### 2. Velocity Deviation Cost (c_vel)

**Formula:** `reward_footstep_v = -w_vel · ||del_v|| / LENGTH0`

**Weights:**
- Round 1: `w_vel = 1`
- Round 2: `w_vel = 3` (3× penalty)

**Accumulated Deviation:**
```python
# Per timestep accumulation
p_body = [pelvis_x, -pelvis_z]
v_body = [pelvis_vx, -pelvis_vz]
v_tgt = vtgt.get_vtgt(p_body)
d_reward['footstep']['del_v'] += (v_body - v_tgt) * dt
```

**Normalization:** Divided by `LENGTH0 = 1` (leg length) for scale-invariance.

**Purpose:** Penalizes deviation from target velocity field, using average velocity over the step rather than instantaneous velocity to accommodate natural gait fluctuations.

Sources: [osim/env/osim.py:376](), [osim/env/osim.py:750-751](), [osim/env/osim.py:787-793](), [osim/env/osim.py:805](), [osim/env/osim.py:869]()

### 3. Effort Cost (c_eff)

**Formula:** `reward_footstep_e = -w_eff · effort`

**Weight:** `w_eff = 1`

**Effort Definition:** Integral of squared muscle activations (muscle fatigue proxy)

```python
# Per timestep accumulation
ACT2 = sum(activation² for all 22 muscles)
d_reward['effort'] += ACT2 * dt
d_reward['footstep']['effort'] += ACT2 * dt
```

**Purpose:** Encourages energy-efficient gaits by penalizing high muscle activations.

**Typical Values:** For a 0.5s step with moderate activations (~0.3 average), effort ≈ 0.09, cost ≈ -0.09 points.

Sources: [osim/env/osim.py:749](), [osim/env/osim.py:778-783](), [osim/env/osim.py:808](), [osim/env/osim.py:838-842](), [osim/env/osim.py:872]()

### Accumulation Reset

After each footstep reward calculation, accumulation variables reset:

```python
self.d_reward['footstep']['del_t'] = 0
self.d_reward['footstep']['del_v'] = 0
self.d_reward['footstep']['effort'] = 0
```

Sources: [osim/env/osim.py:810-812](), [osim/env/osim.py:874-876]()

---

## R_target: Target Bonus (Round 2 Only)

Round 2 introduces a large bonus for reaching and staying at target positions, adding a navigation objective beyond velocity tracking.

### Target Achievement Conditions

```python
# In VTgtField.update()
flag_target_achieved = (
    t_target > t0_target  # Stayed 2-4 seconds at target
    and i_target <= n_new_target  # Haven't exhausted targets
)
```

**Bonus Value:** `500` points per target reached

**Maximum Targets:** 2 per episode (25 seconds)

**Proximity Requirement:** Stay within `r_target = 0.3` meters of sink

**Time Requirement:** Accumulate 2-4 seconds (`t0_target`) within radius

Sources: [osim/env/osim.py:879](), [envs/target/v_tgt_field.py:84](), [envs/target/v_tgt_field.py:157](), [envs/target/v_tgt_field.py:176-190]()

### Bonus Timing

```mermaid
graph TB
    subgraph "Target Achievement Flow"
        Start["Episode Start"]
        Gen1["Generate Target 1"]
        Approach1["Approach Target 1"]
        Within1{"Within<br/>r_target?"}
        Wait1["Accumulate time"]
        TimeCheck1{"t_target ><br/>t0_target?"}
        Bonus1["Award 500 points<br/>flag_target_achieved=1"]
        Gen2["Generate Target 2"]
        Approach2["Approach Target 2"]
        Within2{"Within<br/>r_target?"}
        Wait2["Accumulate time"]
        TimeCheck2{"t_target ><br/>t0_target?"}
        Bonus2["Award 500 points<br/>flag_target_achieved=1"]
        End["Episode End"]
    end
    
    Start --> Gen1
    Gen1 --> Approach1
    Approach1 --> Within1
    Within1 -->|Yes| Wait1
    Within1 -->|No| Approach1
    Wait1 --> TimeCheck1
    TimeCheck1 -->|No| Within1
    TimeCheck1 -->|Yes| Bonus1
    Bonus1 --> Gen2
    Gen2 --> Approach2
    Approach2 --> Within2
    Within2 -->|Yes| Wait2
    Within2 -->|No| Approach2
    Wait2 --> TimeCheck2
    TimeCheck2 -->|No| Within2
    TimeCheck2 -->|Yes| Bonus2
    Bonus2 --> End
```

**Diagram: Target Bonus Achievement Timeline**

Sources: [envs/target/v_tgt_field.py:161-190]()

### Target Generation

When a target is achieved, a new target is generated:

```python
# New target position relative to current pose
del_p_sink_r = uniform(5, 7)  # meters away
del_p_sink_th = uniform(-180°, 180°)  # any direction
p_sink += [cos(path_th) * del_p_sink_r, 
           sin(path_th) * del_p_sink_r]
```

For full target generation details, see [Target Versions and Curriculum](#5.2).

Sources: [envs/target/v_tgt_field.py:179-187]()

---

## Round 1 vs Round 2 Differences

```mermaid
graph LR
    subgraph "Round 1 (difficulty=2)"
        R1Setup["10 seconds<br/>1000 timesteps"]
        R1Target["Right-side targets<br/>-90° to +90°"]
        R1Reward["R_alive + R_step<br/>w_vel = 1"]
        R1Bonus["Success bonus:<br/>+10 if survives"]
    end
    
    subgraph "Round 2 (difficulty=3)"
        R2Setup["25 seconds<br/>2500 timesteps"]
        R2Target["Omnidirectional<br/>-180° to +180°"]
        R2Reward["R_alive + R_step + R_target<br/>w_vel = 3"]
        R2Bonus["No success bonus<br/>(R_target sufficient)"]
    end
    
    R1Setup -.evolves to.-> R2Setup
    R1Target -.expands to.-> R2Target
    R1Reward -.adds component.-> R2Reward
    R1Bonus -.replaced by.-> R2Bonus
```

**Diagram: Evolution from Round 1 to Round 2**

### Detailed Comparison Table

| Aspect | Round 1 | Round 2 | Rationale |
|--------|---------|---------|-----------|
| **Duration** | 10 seconds | 25 seconds | Allow time for 2 targets |
| **Timesteps** | 1000 | 2500 | 5× longer episodes |
| **Target Range** | ±90° (forward) | ±180° (any direction) | Full navigation capability |
| **Velocity Weight** | `w_vel = 1` | `w_vel = 3` | Stricter velocity tracking |
| **Target Bonus** | None | 500 points × 2 | Navigation incentive |
| **Success Bonus** | +10 if survives | None | Replaced by target bonus |
| **Max Base Reward** | ~100-150 | ~250-400 | Scales with duration |
| **Max Total Reward** | ~100-150 | ~1250-1400 | Includes target bonuses |

Sources: [osim/env/osim.py:448-460](), [osim/env/osim.py:762-764](), [osim/env/osim.py:817-821](), [envs/target/v_tgt_field.py:14-55](), [docs/_docs/nips2019/environment.md:61-68]()

### Success Bonus (Round 1 Only)

In Round 1, if the model survives to the time limit without falling, a small bonus is awarded:

```python
if not self.is_done() and (self.osim_model.istep >= self.spec.timestep_limit):
    reward += 10  # Success bonus
```

**Purpose:** Prevents arbitrary reward differences from terminating mid-step in successful runs.

**Round 2 Removal:** Not needed because target bonuses dominate the reward signal and successful solutions naturally reach targets.

Sources: [osim/env/osim.py:817-821]()

---

## Implementation Details

### Reward State Dictionary

The `d_reward` dictionary maintains all reward-related state:

```python
# Initialized in init_reward_1()
self.d_reward = {
    'weight': {
        'footstep': 10,
        'effort': 1,
        'v_tgt': 1,        # Round 1
        'v_tgt_R2': 3      # Round 2
    },
    'alive': 0.1,
    'effort': 0,           # Cumulative episode effort
    'footstep': {
        'effort': 0,       # Effort since last footstep
        'del_t': 0,        # Time since last footstep
        'del_v': 0         # Velocity deviation since last footstep
    }
}
```

Sources: [osim/env/osim.py:744-759]()

### Code Structure Mapping

```mermaid
graph TB
    subgraph "L2M2019Env Class"
        InitReward["init_reward()"]
        InitReward1["init_reward_1()"]
        GetReward["get_reward()"]
        GetReward1["get_reward_1()"]
        GetReward2["get_reward_2()"]
        UpdateFootstep["update_footstep()"]
        IsDone["is_done()"]
    end
    
    subgraph "State Variables"
        DRewardDict["d_reward: dict"]
        FootstepDict["footstep: dict"]
        TimeStep["osim_model.istep"]
        StateDesc["state_desc"]
    end
    
    subgraph "External Dependencies"
        VTgt["vtgt.get_vtgt(p_body)"]
        VTgtUpdate["vtgt.update(pose)"]
        SpecLimit["spec.timestep_limit"]
    end
    
    InitReward --> InitReward1
    InitReward1 --> DRewardDict
    
    GetReward --> GetReward1
    GetReward --> GetReward2
    
    GetReward1 --> DRewardDict
    GetReward1 --> FootstepDict
    GetReward1 --> VTgt
    GetReward1 --> StateDesc
    GetReward1 --> IsDone
    GetReward1 --> SpecLimit
    
    GetReward2 --> DRewardDict
    GetReward2 --> FootstepDict
    GetReward2 --> VTgt
    GetReward2 --> StateDesc
    GetReward2 --> IsDone
    GetReward2 --> SpecLimit
    
    UpdateFootstep --> FootstepDict
    UpdateFootstep --> StateDesc
    
    VTgtUpdate -.signals.-> GetReward2
```

**Diagram: Reward Calculation Code Entity Map**

Sources: [osim/env/osim.py:741-886]()

### Key Method Signatures

**Reward Initialization:**
```python
def init_reward(self) -> None:
    """Initialize reward tracking state."""
    
def init_reward_1(self) -> None:
    """Initialize weights and accumulation variables."""
```

**Reward Calculation:**
```python
def get_reward(self) -> float:
    """Route to appropriate reward function based on difficulty."""
    if self.difficulty == 3:
        return self.get_reward_2()
    return self.get_reward_1()

def get_reward_1(self) -> float:
    """Calculate Round 1 reward: R_alive + R_step."""
    
def get_reward_2(self) -> float:
    """Calculate Round 2 reward: R_alive + R_step + R_target."""
```

**Footstep Detection:**
```python
def update_footstep(self) -> None:
    """Detect new footsteps based on ground reaction forces."""
```

Sources: [osim/env/osim.py:741-743](), [osim/env/osim.py:761-765](), [osim/env/osim.py:766-823](), [osim/env/osim.py:825-886](), [osim/env/osim.py:590-603]()

---

## Reward Magnitude Examples

### Typical Round 1 Scenario (10 seconds)

```
Survival:        1000 steps × 0.1 = 100.0 points
Footsteps:       15 steps
  - Duration:    15 × (10 × 0.5) = 75.0 points
  - Velocity:    15 × (-1 × 0.2) = -3.0 points
  - Effort:      15 × (-1 × 0.06) = -0.9 points
Success bonus:                     10.0 points
                         TOTAL: ~181.1 points
```

### Typical Round 2 Scenario (25 seconds)

```
Survival:        2500 steps × 0.1 = 250.0 points
Footsteps:       35 steps
  - Duration:    35 × (10 × 0.5) = 175.0 points
  - Velocity:    35 × (-3 × 0.2) = -21.0 points (3× weight)
  - Effort:      35 × (-1 × 0.06) = -2.1 points
Targets:         2 × 500 = 1000.0 points
                         TOTAL: ~1401.9 points
```

The target bonuses (1000 points) dominate Round 2 rewards, making successful navigation essential for competitive performance.

---

## Summary

The L2M2019 reward structure balances multiple objectives:

1. **Survival** (`R_alive`): Constant 0.1/step baseline
2. **Locomotion** (`R_step`): Footstep-based evaluation of gait quality
   - Rewards step duration (prevents standing)
   - Penalizes velocity deviation (tracks targets)
   - Penalizes effort (encourages efficiency)
3. **Navigation** (`R_target`): Large bonuses for reaching targets (Round 2 only)

Round 2 significantly increases difficulty through omnidirectional targets, 3× velocity penalty, and 2.5× episode length, while providing substantial target bonuses (1000 points) that shift the optimization focus from pure locomotion to goal-directed navigation.

Sources: [osim/env/osim.py:741-886](), [docs/_docs/nips2019/environment.md:40-68]()

---

# Page: Footstep Detection and Rewards

# Footstep Detection and Rewards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



This page explains the mechanism for detecting footsteps from ground reaction forces and how per-footstep rewards are calculated in the L2M2019 challenge environment. For the overall reward structure including survival rewards and target bonuses, see [L2M2019 Reward Structure](#6.1).

## Overview

The L2M2019 environment computes rewards on a per-footstep basis rather than per-timestep for certain components. This design choice reflects biomechanical reality: locomotion metrics like average walking speed and energy efficiency are naturally measured over complete gait cycles. The system detects footsteps by monitoring ground reaction forces and accumulates velocity deviation and effort metrics between footsteps.

**Sources:** [osim/env/osim.py:590-603](), [osim/env/osim.py:766-823]()

---

## Footstep Detection Mechanism

### Ground Reaction Force Threshold

Footsteps are detected by monitoring vertical ground reaction forces (GRF) from contact force sensors. A foot is considered "in contact" when its vertical force exceeds 5% of body weight in the negative direction (downward force on ground).

```mermaid
flowchart TB
    subgraph "Each Timestep"
        GetForces["Get forces from<br/>state_desc['forces']['foot_r']<br/>state_desc['forces']['foot_l']"]
        CheckR["Check right foot:<br/>forces[1] < -0.05*(MASS*G)"]
        CheckL["Check left foot:<br/>forces[1] < -0.05*(MASS*G)"]
        
        GetForces --> CheckR
        GetForces --> CheckL
        
        CheckR --> R_Contact["r_contact = True/False"]
        CheckL --> L_Contact["l_contact = True/False"]
    end
    
    subgraph "Footstep Detection"
        CompareR["Compare with previous<br/>footstep['r_contact']"]
        CompareL["Compare with previous<br/>footstep['l_contact']"]
        
        R_Contact --> CompareR
        L_Contact --> CompareL
        
        CompareR --> DetectNew{"Previous=False<br/>AND Current=True?"}
        CompareL --> DetectNew
        
        DetectNew -->|Yes| NewStep["Set footstep['new'] = True<br/>Increment footstep['n']"]
        DetectNew -->|No| NoNew["Set footstep['new'] = False"]
    end
    
    subgraph "State Update"
        NewStep --> UpdateState["Update:<br/>footstep['r_contact'] = r_contact<br/>footstep['l_contact'] = l_contact"]
        NoNew --> UpdateState
    end
```

**Detection Logic in update_footstep()**

The method implements edge detection on contact state transitions:

| Previous State | Current State | Action |
|---------------|---------------|--------|
| `r_contact=False` | `r_contact=True` | New footstep detected |
| `l_contact=False` | `l_contact=True` | New footstep detected |
| Any other transition | - | No new footstep |

**Sources:** [osim/env/osim.py:590-603]()

---

## Footstep State Dictionary

The `footstep` dictionary tracks contact state and footstep count:

```python
footstep = {
    'n': 0,              # Total footstep count since reset
    'new': False,        # Flag: True if footstep detected this timestep
    'r_contact': 1,      # Right foot contact state (0 or 1)
    'l_contact': 1       # Left foot contact state (0 or 1)
}
```

### Initialization and Reset

The dictionary is initialized in the class definition [osim/env/osim.py:378-383]() and reset at the beginning of each episode:

| Event | `footstep['n']` | `footstep['new']` | `footstep['r_contact']` | `footstep['l_contact']` |
|-------|----------------|-------------------|------------------------|------------------------|
| Class initialization | 0 | False | 1 | 1 |
| `reset()` called | 0 | False | 1 | 1 |
| New footstep detected | Incremented | True | Current state | Current state |
| Other timesteps | Unchanged | False | Current state | Current state |

The initial contact states (`r_contact=1`, `l_contact=1`) assume both feet start on the ground at initialization.

**Sources:** [osim/env/osim.py:378-383](), [osim/env/osim.py:502-505](), [osim/env/osim.py:590-603]()

---

## Accumulation Between Footsteps

Between footsteps, the system accumulates three quantities that will be used to compute the per-footstep reward:

```mermaid
graph LR
    subgraph "Every Timestep (dt=0.01s)"
        ComputeMetrics["Compute metrics:<br/>• ACT2 = Σ(activation²)<br/>• v_body = pelvis velocity<br/>• v_tgt = target velocity"]
        
        Accumulate["Accumulate:<br/>d_reward['footstep']['effort'] += ACT2*dt<br/>d_reward['footstep']['del_t'] += dt<br/>d_reward['footstep']['del_v'] += (v_body - v_tgt)*dt"]
        
        ComputeMetrics --> Accumulate
    end
    
    subgraph "When Footstep Detected"
        Calculate["Calculate rewards:<br/>• reward_footstep_0 = weight['footstep'] * del_t<br/>• reward_footstep_v = -weight['v_tgt'] * ||del_v||/LENGTH0<br/>• reward_footstep_e = -weight['effort'] * effort"]
        
        Reset["Reset accumulators:<br/>del_t = 0<br/>del_v = 0<br/>effort = 0"]
        
        Accumulate -.->|"footstep['new']=True"| Calculate
        Calculate --> Reset
    end
```

### Accumulation Variables

| Variable | Physical Meaning | Update Rule |
|----------|-----------------|-------------|
| `d_reward['footstep']['del_t']` | Duration of current step | `+= dt` each timestep |
| `d_reward['footstep']['del_v']` | Integrated velocity error | `+= (v_body - v_tgt) * dt` |
| `d_reward['footstep']['effort']` | Integrated muscle effort | `+= Σ(activation²) * dt` |

These accumulators integrate metrics over the stance phase, capturing average behavior during the step rather than instantaneous values.

**Sources:** [osim/env/osim.py:782-793](), [osim/env/osim.py:810-812](), [osim/env/osim.py:841-852]()

---

## Per-Footstep Reward Components

When a new footstep is detected (`footstep['new'] == True`), three reward components are calculated and summed:

### Reward Component Breakdown

```mermaid
flowchart TB
    subgraph "Footstep Detection Event"
        NewStep["footstep['new'] = True"]
    end
    
    subgraph "Component 1: Base Footstep Reward"
        Comp1["reward_footstep_0 =<br/>weight['footstep'] * del_t"]
        Explain1["Purpose: Encourage making steps<br/>Default weight: 10"]
    end
    
    subgraph "Component 2: Velocity Deviation Penalty"
        Comp2["reward_footstep_v =<br/>-weight['v_tgt'] * ||del_v|| / LENGTH0"]
        Explain2["Purpose: Penalize deviation from target velocity<br/>Round 1 weight: 1<br/>Round 2 weight: 3"]
    end
    
    subgraph "Component 3: Effort Penalty"
        Comp3["reward_footstep_e =<br/>-weight['effort'] * effort"]
        Explain3["Purpose: Penalize muscle fatigue<br/>Default weight: 1"]
    end
    
    NewStep --> Comp1
    NewStep --> Comp2
    NewStep --> Comp3
    
    Comp1 --> Sum["Total footstep reward =<br/>reward_footstep_0 +<br/>reward_footstep_v +<br/>reward_footstep_e"]
    Comp2 --> Sum
    Comp3 --> Sum
```

### Mathematical Formulation

**Component 1: Base Footstep Reward**
```
reward_footstep_0 = w_footstep × Δt
```
where `Δt` is the accumulated step duration. This component rewards making steps and scales linearly with step duration to prevent gaming the system with rapid, tiny steps.

**Component 2: Velocity Tracking Penalty**
```
reward_footstep_v = -w_v_tgt × ||Δv|| / L₀
```
where:
- `Δv` is the integrated velocity deviation vector: `∫(v_body - v_tgt)dt`
- `L₀` is the characteristic length (leg length = 1m)
- `||·||` is the L2 norm

This penalizes the average velocity deviation over the step, normalized by leg length.

**Component 3: Effort Penalty**
```
reward_footstep_e = -w_effort × ∫(Σ activation²)dt
```
This penalizes energy expenditure by integrating the sum of squared muscle activations over the step duration.

**Sources:** [osim/env/osim.py:796-814](), [osim/env/osim.py:859-875]()

---

## Round-Specific Weight Configurations

The footstep reward weights differ between Round 1 and Round 2 to reflect different task objectives:

### Weight Parameters

| Parameter | Symbol in Code | Round 1 (difficulty=2) | Round 2 (difficulty=3) |
|-----------|---------------|----------------------|----------------------|
| Base footstep weight | `d_reward['weight']['footstep']` | 10 | 10 |
| Effort weight | `d_reward['weight']['effort']` | 1 | 1 |
| Velocity tracking weight | `d_reward['weight']['v_tgt']` | 1 | - |
| Velocity tracking weight (R2) | `d_reward['weight']['v_tgt_R2']` | - | 3 |

### Round 1 Characteristics

- Uses `get_reward_1()` method [osim/env/osim.py:766-823]()
- Lower velocity tracking weight (1) emphasizes stability over precise navigation
- 10-second episodes (1000 timesteps)
- Targets only on right side

### Round 2 Characteristics

- Uses `get_reward_2()` method [osim/env/osim.py:825-887]()
- Higher velocity tracking weight (3) demands precise velocity following
- 25-second episodes (2500 timesteps)
- Omnidirectional targets (full 360°)
- Additional task completion bonus (+500) for reaching targets (see [Target Reaching and Bonus Rewards](#5.3))
- Success condition requires `footstep['n'] > 5` to prevent "standing still" solutions

```mermaid
flowchart LR
    subgraph "Round 1 (difficulty=2)"
        R1_Method["get_reward_1()"]
        R1_Weights["Weights:<br/>footstep=10<br/>effort=1<br/>v_tgt=1"]
        R1_Time["Duration: 10s<br/>(1000 steps)"]
        
        R1_Method --> R1_Weights
        R1_Method --> R1_Time
    end
    
    subgraph "Round 2 (difficulty=3)"
        R2_Method["get_reward_2()"]
        R2_Weights["Weights:<br/>footstep=10<br/>effort=1<br/>v_tgt_R2=3"]
        R2_Time["Duration: 25s<br/>(2500 steps)"]
        R2_Check["Success check:<br/>footstep['n'] > 5"]
        
        R2_Method --> R2_Weights
        R2_Method --> R2_Time
        R2_Method --> R2_Check
    end
```

**Sources:** [osim/env/osim.py:744-764](), [osim/env/osim.py:766-823](), [osim/env/osim.py:825-887]()

---

## Implementation Details

### Integration with Step Function

The footstep detection is called during each `step()` execution:

```mermaid
sequenceDiagram
    participant Controller
    participant L2M2019Env
    participant OsimModel
    participant update_footstep
    participant get_reward
    
    Controller->>L2M2019Env: step(action)
    L2M2019Env->>OsimModel: actuate(action_mapped)
    L2M2019Env->>OsimModel: integrate()
    L2M2019Env->>update_footstep: update_footstep()
    update_footstep->>update_footstep: Check GRF thresholds
    update_footstep->>update_footstep: Detect new footstep
    update_footstep->>update_footstep: Update footstep dict
    L2M2019Env->>get_reward: get_reward()
    get_reward->>get_reward: Accumulate metrics
    get_reward->>get_reward: Calculate footstep reward if new
    get_reward-->>L2M2019Env: reward
    L2M2019Env-->>Controller: obs, reward, done, info
```

The sequence ensures footstep state is updated before reward calculation, allowing the reward function to respond immediately to new footsteps.

**Sources:** [osim/env/osim.py:559-578](), [osim/env/osim.py:590-603]()

---

## Success Bonus Handling

At episode termination, if the model reaches the time limit without falling, a partial footstep reward is computed even if a complete step wasn't finished:

### End-of-Episode Logic

**Round 1:**
```python
if not self.is_done() and (self.osim_model.istep >= self.spec.timestep_limit):
    reward_footstep_0 = self.d_reward['weight']['footstep']*self.d_reward['footstep']['del_t']
    reward += reward_footstep_0 + 10  # Additional success bonus
```

**Round 2:**
```python
flag_success = (not self.is_done() 
    and (self.osim_model.istep >= self.spec.timestep_limit)
    and self.footstep['n'] > 5)

if flag_success:
    # Calculate footstep rewards for partial step
    # Then add target completion bonus if applicable
```

The Round 2 success condition includes `footstep['n'] > 5` to prevent agents from achieving high rewards by standing still.

**Sources:** [osim/env/osim.py:817-822](), [osim/env/osim.py:855-860]()

---

## Example Usage

The footstep detection and reward system operates transparently during environment stepping:

```python
# From examples/sim_L2M2019_randomrun.py
env = L2M2019Env(seed=seed, difficulty=2)  # Round 1
obs_dict = env.reset(project=True, seed=seed, obs_as_dict=True)

while True:
    action = policy(obs_dict)  # Get action from controller
    obs_dict, reward, done, info = env.step(action, project=True, obs_as_dict=True)
    
    # Reward includes:
    # - Per-timestep: alive bonus (0.1)
    # - Per-footstep: base reward, velocity penalty, effort penalty
    # Footstep detection handled internally in env.step()
    
    if done:
        break
```

Controllers do not need to explicitly track footsteps; the environment handles all detection and reward computation internally.

**Sources:** [examples/sim_L2M2019_randomrun.py:1-34](), [examples/sim_L2M2019_controller1.py:1-52]()

---

# Page: Submission Systems

# Submission Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [examples/submission.py](examples/submission.py)
- [osim/http/__init__.py](osim/http/__init__.py)
- [osim/http/client.py](osim/http/client.py)
- [osim/models/gait9dof18musc.osim](osim/models/gait9dof18musc.osim)
- [osim/redis/__init__.py](osim/redis/__init__.py)
- [osim/redis/client.py](osim/redis/client.py)
- [osim/redis/messages.py](osim/redis/messages.py)
- [osim/redis/service.py](osim/redis/service.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document describes the three methods available for submitting controller solutions to the osim-rl challenges. These systems enable remote evaluation of controllers on standardized environments, ensuring fair comparison across submissions. For details about specific challenges and their evaluation criteria, see [Challenge Documentation](#9). For information about implementing controllers, see [Control Approaches](#8).

---

## Overview

The osim-rl repository provides three distinct pathways for submitting and evaluating controller solutions:

1. **HTTP Client** - Controller runs locally while environment runs on AIcrowd's remote server
2. **Redis Service** - Message-based architecture for containerized parallel evaluation  
3. **Docker Container** - Package entire controller and dependencies for reproducible evaluation

Each method serves different use cases with trade-offs in deployment complexity, evaluation throughput, and code privacy.

**Sources:** [README.md:81-86](), [examples/submission.py:1-28]()

---

## Submission Method Comparison

| Method | Controller Location | Environment Location | Communication | Use Case | Code Privacy |
|--------|-------------------|---------------------|---------------|----------|-------------|
| HTTP Client | Local machine | AIcrowd server | HTTP/JSON | Quick testing, keep code private | High - code stays local |
| Redis Service | Docker container | Docker container | Redis/msgpack | High-throughput parallel evaluation | Low - runs in evaluator |
| Docker Container | Docker container | Docker container | In-process | Official competition submission | Medium - packaged but isolated |

**Sources:** [README.md:81-86](), [osim/http/client.py:1-109](), [osim/redis/client.py:1-153]()

---

## HTTP Client Submission

### Architecture Overview

```mermaid
graph TB
    subgraph "Local Machine"
        Controller["Controller<br/>my_controller(obs)"]
        HTTPClient["osim.http.client.Client"]
    end
    
    subgraph "AIcrowd Server<br/>osim-rl-grader.aicrowd.com"
        APIEndpoint["/v1/envs/ Endpoints"]
        EnvInstance["Environment Instance<br/>L2M2019Env"]
        Monitor["Monitor System<br/>Episode Recording"]
    end
    
    Controller --> |"action"| HTTPClient
    HTTPClient --> |"POST /v1/envs/<br/>token, env_id"| APIEndpoint
    APIEndpoint --> |"instance_id"| HTTPClient
    
    HTTPClient --> |"POST /v1/envs/{id}/step<br/>action"| APIEndpoint
    APIEndpoint --> |"observation, reward, done"| HTTPClient
    
    HTTPClient --> |"POST /v1/envs/{id}/reset"| APIEndpoint
    EnvInstance --> Monitor
    
    HTTPClient --> |"POST /v1/envs/{id}/monitor/close<br/>submit()"| APIEndpoint
    Monitor --> |"total_reward"| HTTPClient
```

**Sources:** [osim/http/client.py:1-109](), [examples/submission.py:1-28]()

### Client Class Interface

The `osim.http.client.Client` class provides the HTTP-based submission interface:

```python
Client(remote_base)  # remote_base = "http://osim-rl-grader.aicrowd.com/"
```

#### Key Methods

| Method | Route | Parameters | Returns | Description |
|--------|-------|-----------|---------|-------------|
| `env_create(token, env_id)` | `POST /v1/envs/` | token, env_id, version | observation | Creates environment instance with authentication |
| `env_reset()` | `POST /v1/envs/{id}/reset/` | None | observation | Resets current episode |
| `env_step(action, render)` | `POST /v1/envs/{id}/step/` | action, render | [obs, reward, done, info] | Executes one simulation step |
| `submit()` | `POST /v1/envs/{id}/monitor/close/` | None | total_reward | Finalizes submission and retrieves score |

**Sources:** [osim/http/client.py:13-109]()

### Authentication and Session Management

The HTTP client uses token-based authentication and maintains persistent sessions:

- **Token Authentication**: AIcrowd API key passed to `env_create()` [osim/http/client.py:50-61]()
- **Session Management**: Uses `requests.Session()` with `Content-type: application/json` headers [osim/http/client.py:19-20]()
- **Instance Tracking**: Server returns `instance_id` which is stored and used in subsequent requests [osim/http/client.py:59]()
- **Version Validation**: Client sends package version using `pkg_resources.get_distribution("osim-rl").version` [osim/http/client.py:54]()

**Sources:** [osim/http/client.py:17-61]()

### Error Handling

The client includes structured error handling with custom `ServerError` exceptions:

```python
class ServerError(Exception):
    def __init__(self, message, status_code=None)
```

Error detection logic [osim/http/client.py:23-35]():
1. Attempts to parse JSON response
2. If status code ≠ 200 and response contains "message" field, raises `ServerError`
3. Otherwise calls `resp.raise_for_status()` for default HTTP error handling

**Sources:** [osim/http/client.py:23-35](), [osim/http/client.py:102-109]()

### Usage Example

```python
from osim.http.client import Client

remote_base = "http://osim-rl-grader.aicrowd.com/"
aicrowd_token = "your_api_key_here"  # From https://www.aicrowd.com profile

client = Client(remote_base)
observation = client.env_create(aicrowd_token, env_id='L2M2019Env')

while True:
    action = my_controller(observation)  # Your controller logic
    [observation, reward, done, info] = client.env_step(action)
    
    if done:
        observation = client.env_reset()
        if not observation:  # No more episodes
            break

client.submit()  # Finalize and get total reward
```

**Sources:** [examples/submission.py:1-28]()

---

## Redis Service Architecture

### System Components

The Redis-based submission system consists of three components working through a Redis server:

```mermaid
graph TB
    subgraph "Controller Container"
        UserController["User Controller"]
        RedisClient["osim.redis.client.Client"]
    end
    
    subgraph "Redis Server"
        CommandChannel["command_channel<br/>osim-rl::service_id::commands"]
        ResponseChannels["response_channels<br/>osim-rl::service_id::response::{hash}"]
    end
    
    subgraph "Evaluator Container"
        RedisService["OsimRlRedisService"]
        L2M2019["L2M2019Env"]
        SeedMap["Seed Map<br/>11,22,33,..."]
    end
    
    UserController --> |"action"| RedisClient
    RedisClient --> |"LPUSH<br/>msgpack payload"| CommandChannel
    
    CommandChannel --> |"BRPOP<br/>blocking read"| RedisService
    RedisService --> |"env.step()"| L2M2019
    RedisService --> |"uses"| SeedMap
    
    L2M2019 --> |"observation, reward"| RedisService
    RedisService --> |"RPUSH<br/>msgpack response"| ResponseChannels
    ResponseChannels --> |"BLPOP<br/>blocking read"| RedisClient
```

**Sources:** [osim/redis/client.py:1-153](), [osim/redis/service.py:1-325]()

### Redis Client Implementation

The `osim.redis.client.Client` class [osim/redis/client.py:19-153]() provides the client-side interface:

#### Connection Configuration

| Parameter | Default | Environment Variable | Description |
|-----------|---------|---------------------|-------------|
| `remote_host` | `'127.0.0.1'` | - | Redis server hostname |
| `remote_port` | `6379` | - | Redis server port |
| `remote_db` | `0` | - | Redis database number |
| `remote_password` | `None` | - | Redis authentication |
| `service_id` | `"osim_rl_redis_service_id"` | `osim_rl_redis_service_id` | Service identifier |

**Sources:** [osim/redis/client.py:35-42]()

#### Message Protocol

All communication uses msgpack serialization with numpy array support [osim/redis/client.py:7-9]():

```python
import msgpack
import msgpack_numpy as m
m.patch()  # Enables numpy array serialization
```

**Request Structure:**
```python
{
    'type': 'OSIM_RL.ENV_STEP',
    'payload': {'action': [0.5, 0.3, ...]},
    'response_channel': 'osim-rl::service_id::response::random_hash'
}
```

**Response Structure:**
```python
{
    'type': 'OSIM_RL.ENV_STEP_RESPONSE',
    'payload': {
        'observation': [...],
        'reward': 0.1,
        'done': False,
        'info': {}
    }
}
```

**Sources:** [osim/redis/client.py:56-88](), [osim/redis/messages.py:1-13]()

#### Client Methods

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Redis
    participant S as Service
    
    Note over C,S: Handshake
    C->>R: LPUSH PING
    R->>S: BRPOP PING
    S->>R: RPUSH PONG
    R->>C: BLPOP PONG
    
    Note over C,S: Environment Creation
    C->>R: LPUSH ENV_CREATE
    R->>S: BRPOP ENV_CREATE
    S->>S: env = L2M2019Env(seed=seed_map[0])
    S->>R: RPUSH observation
    R->>C: BLPOP observation
    
    Note over C,S: Episode Loop
    loop Each Step
        C->>R: LPUSH ENV_STEP + action
        R->>S: BRPOP ENV_STEP
        S->>S: env.step(action)
        S->>R: RPUSH [obs, reward, done, info]
        R->>C: BLPOP [obs, reward, done, info]
    end
    
    Note over C,S: Reset for Next Simulation
    C->>R: LPUSH ENV_RESET
    R->>S: BRPOP ENV_RESET
    S->>S: env.reset(seed=seed_map[1])
    S->>R: RPUSH observation or False
    R->>C: BLPOP observation or False
    
    Note over C,S: Final Submission
    C->>R: LPUSH ENV_SUBMIT
    R->>S: BRPOP ENV_SUBMIT
    S->>S: Calculate mean_reward
    S->>R: RPUSH {mean_reward, times}
    R->>C: BLPOP results
```

**Sources:** [osim/redis/client.py:90-153](), [osim/redis/service.py:100-298]()

### Redis Service Implementation

The `OsimRlRedisService` class [osim/redis/service.py:22-325]() runs the server-side evaluation logic:

#### Service Configuration

```python
OsimRlRedisService(
    osim_rl_redis_service_id='osim_rl_redis_service_id',
    seed_map=False,           # Comma-separated seeds: "11,22,33"
    max_steps=1000,           # Maximum steps per episode
    remote_host='127.0.0.1',
    remote_port=6379,
    remote_db=0,
    remote_password=None,
    difficulty=1,             # Environment difficulty level
    max_obstacles=10,
    visualize=False,
    report=None,
    verbose=False
)
```

**Sources:** [osim/redis/service.py:23-63]()

#### Seed Map Management

The service uses a seed map to ensure reproducible evaluation across multiple episodes [osim/redis/service.py:65-73]():

- **Initialization**: Parses comma-separated seed string (e.g., "11,22,33") into integer array
- **Episode Tracking**: Uses `simulation_count` as index into `seed_map`
- **Reset Logic**: When `ENV_RESET` is received, increments counter and resets with next seed
- **Completion**: Returns `False` observation when `simulation_count >= len(seed_map)`

**Sources:** [osim/redis/service.py:65-73](), [osim/redis/service.py:175-207]()

#### Timeout Handling

Each step has a 20-minute timeout using the `timeout_decorator` library [osim/redis/service.py:13-19]():

```python
PER_STEP_TIMEOUT = 20*60  # 20 minutes

@timeout_decorator.timeout(PER_STEP_TIMEOUT)
def get_next_command(self, _redis):
    command = _redis.brpop(self.command_channel)[1]
    return command
```

If timeout occurs, raises `TimeoutError` with current step and simulation information [osim/redis/service.py:107-108]().

**Sources:** [osim/redis/service.py:13-19](), [osim/redis/service.py:95-108]()

#### Reward Tracking and Submission

The service tracks cumulative statistics across all simulations [osim/redis/service.py:51-54]():

- `reward`: Total cumulative reward across all simulations
- `simualation_rewards`: List of per-episode total rewards
- `simulation_times`: List of wall-clock time per episode

On `ENV_SUBMIT`, calculates and returns [osim/redis/service.py:269-285]():
```python
{
    'mean_reward': float(total_reward) / len(seed_map),
    'simulation_rewards': [reward1, reward2, ...],
    'simulation_times': [time1, time2, ...]
}
```

**Sources:** [osim/redis/service.py:51-54](), [osim/redis/service.py:269-285]()

#### Command Processing Loop

The service runs an infinite loop processing commands [osim/redis/service.py:100-298]():

1. **Blocking Read**: Waits for command on `command_channel` with timeout
2. **Command Dispatch**: Routes to handler based on message type
3. **State Management**: Tracks whether environment is available (`env_available` flag)
4. **Error Handling**: Catches exceptions and returns ERROR responses
5. **Response Publishing**: Pushes result to client's unique response channel

**Sources:** [osim/redis/service.py:100-298]()

### Message Types Reference

Defined in `osim.redis.messages.OSIM_RL` [osim/redis/messages.py:1-13]():

| Message Type | Direction | Payload | Description |
|-------------|-----------|---------|-------------|
| `PING` | Client → Service | `{}` | Initial handshake request |
| `PONG` | Service → Client | `{}` | Handshake acknowledgment |
| `ENV_CREATE` | Client → Service | `{}` | Create new environment instance |
| `ENV_CREATE_RESPONSE` | Service → Client | `{'observation': [...]}` | Initial observation |
| `ENV_RESET` | Client → Service | `{}` | Reset to next episode |
| `ENV_RESET_RESPONSE` | Service → Client | `{'observation': [...] or False}` | Reset observation or end signal |
| `ENV_STEP` | Client → Service | `{'action': [...]}` | Execute one simulation step |
| `ENV_STEP_RESPONSE` | Service → Client | `{'observation', 'reward', 'done', 'info'}` | Step results |
| `ENV_SUBMIT` | Client → Service | `{}` | Request final results |
| `ENV_SUBMIT_RESPONSE` | Service → Client | `{'mean_reward', 'simulation_rewards', 'simulation_times'}` | Evaluation summary |
| `ERROR` | Service → Client | `error_message` | Error description |

**Sources:** [osim/redis/messages.py:1-13]()

### Running the Service

Command-line usage [osim/redis/service.py:300-325]():

```bash
python -m osim.redis.service \
    --port 6379 \
    --service_id osim_rl_redis_service_id \
    --seed_map "11,22,33"
```

The service will:
1. Connect to Redis at specified port
2. Listen on `osim-rl::osim_rl_redis_service_id::commands`
3. Run 3 evaluations (one per seed)
4. Return mean reward and statistics

**Sources:** [osim/redis/service.py:300-325]()

---

## Docker Container Submission

### Overview

Docker container submission packages the entire controller environment for reproducible evaluation. This is the primary method for official challenge submissions on AIcrowd.

**Container Requirements:**
- Base image with OpenSim and osim-rl installed
- Controller code and dependencies
- Entry point that uses either HTTP client or Redis client
- Environment variables for configuration

### Starter Kit

The official starter kit is located at:
```
https://github.com/stanfordnmbl/neurips2019-learning-to-move-starter-kit
```

Alternatively, use AIcrowd's maintained version:
```
https://github.com/AIcrowd/neurips2019-learning-to-move-starter-kit
```

**Sources:** [README.md:83-86]()

### Environment Variables

Docker containers typically use environment variables for configuration:

| Variable | Purpose | Example |
|----------|---------|---------|
| `osim_rl_redis_service_id` | Redis service identifier | `"osim_rl_redis_service_id"` |
| `CROWDAI_BLOCKING_SUBMIT` | Block container after submission | `"true"` |

The blocking submit feature prevents container termination until evaluator decides [osim/redis/client.py:144-152]():
```python
if os.getenv("CROWDAI_BLOCKING_SUBMIT"):
    while True:
        time.sleep(10)  # Wait indefinitely
```

**Sources:** [osim/redis/client.py:39-41](), [osim/redis/client.py:144-152]()

### Submission Workflow

```mermaid
graph LR
    subgraph "Development"
        LocalCode["Local Controller<br/>Development & Testing"]
        Dockerfile["Dockerfile<br/>+ requirements.txt"]
    end
    
    subgraph "Build & Push"
        DockerBuild["docker build -t<br/>username/controller"]
        DockerPush["docker push<br/>to registry"]
    end
    
    subgraph "AIcrowd Evaluation"
        PullImage["Pull Docker Image"]
        RunContainer["Run Container<br/>with Redis/HTTP client"]
        Evaluate["Evaluate on<br/>Seed Map"]
        Results["Compute Score"]
    end
    
    LocalCode --> Dockerfile
    Dockerfile --> DockerBuild
    DockerBuild --> DockerPush
    DockerPush --> PullImage
    PullImage --> RunContainer
    RunContainer --> Evaluate
    Evaluate --> Results
```

**Sources:** [README.md:83-86]()

---

## Communication Protocols

### HTTP Protocol Details

The HTTP client communicates using REST API endpoints with JSON payloads:

**Request Format:**
```python
POST {remote_base}/v1/envs/
Content-Type: application/json

{
    "env_id": "L2M2019Env",
    "token": "api_key_here",
    "version": "3.0.11"
}
```

**Response Format:**
```python
{
    "instance_id": "unique_id_12345"
}
```

All subsequent requests use the `instance_id` in the URL path.

**Sources:** [osim/http/client.py:37-48](), [osim/http/client.py:50-61]()

### Redis Protocol Details

The Redis-based protocol uses blocking queue operations:

**Client Push (Left Side):**
```python
_redis.lpush(command_channel, msgpack.packb(request))
```

**Service Pop (Right Side):**
```python
command = _redis.brpop(command_channel)[1]  # Blocks until available
```

**Service Push (Right Side):**
```python
_redis.rpush(response_channel, msgpack.packb(response))
```

**Client Pop (Left Side):**
```python
response = _redis.blpop(response_channel)[1]  # Blocks until available
```

This ensures FIFO ordering and thread-safe communication.

**Sources:** [osim/redis/client.py:72-88](), [osim/redis/service.py:96-98]()

### Data Serialization

| Protocol | Format | Library | Array Support | Use Case |
|----------|--------|---------|--------------|----------|
| HTTP | JSON | `json` module | Lists only (converted from numpy) | Human-readable, debugging |
| Redis | msgpack | `msgpack` + `msgpack_numpy` | Native numpy arrays | Performance, binary efficiency |

**msgpack with numpy support** [osim/redis/client.py:7-9]():
```python
import msgpack
import msgpack_numpy as m
m.patch()  # Enables automatic numpy array handling
```

**Sources:** [osim/http/client.py:4](), [osim/redis/client.py:7-9]()

---

## Dependencies

The submission systems require the following packages [setup.py:22](), [requirements.txt:1-6]():

| Package | Version | Purpose |
|---------|---------|---------|
| `requests` | - | HTTP client communication |
| `redis` | ≥2.10.6 | Redis client library |
| `msgpack` | ≥0.6.1 | Binary serialization |
| `msgpack-numpy` | ≥0.4.4.3 | Numpy array serialization |
| `timeout-decorator` | ≥0.4.0 | Step timeout enforcement |

**Sources:** [setup.py:22](), [requirements.txt:1-6]()

---

# Page: HTTP Client Submission

# HTTP Client Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/submission.py](examples/submission.py)
- [osim/http/__init__.py](osim/http/__init__.py)
- [osim/http/client.py](osim/http/client.py)
- [osim/models/gait9dof18musc.osim](osim/models/gait9dof18musc.osim)

</details>



## Purpose and Scope

This document describes the HTTP client submission system for remote evaluation of controllers on the AIcrowd platform. The HTTP client allows you to run your controller locally while the simulation environment executes remotely on the grading server. This approach is suitable when you want to keep your controller code private while still submitting to challenges.

For information about alternative submission methods, see [Redis Service Architecture](#7.2) and [Docker Container Submission](#7.3). For details on the evaluation environments themselves, see [Environments Reference](#4).

---

## System Overview

The HTTP client system implements a remote procedure call pattern where the controller runs on the participant's local machine and communicates with a remote OpenSim environment via HTTP requests. Each step of the simulation involves a round-trip network request, making this approach suitable for evaluation but not for training.

**Key characteristics:**
- Controller executes locally, environment executes remotely
- Stateful session maintained via `instance_id`
- Synchronous request-response pattern
- Token-based authentication
- Suitable for submission, not training

Sources: [osim/http/client.py:13-21](), [examples/submission.py:1-28]()

---

## Architecture and Communication Flow

```mermaid
sequenceDiagram
    participant Controller as "Local Controller<br/>(your code)"
    participant Client as "osim.http.client.Client"
    participant Server as "osim-rl-grader.aicrowd.com"
    participant Env as "Remote L2M2019Env"
    
    Controller->>Client: Client(remote_base)
    Note over Client: session.headers = {'Content-type': 'application/json'}
    
    Controller->>Client: env_create(token, env_id)
    Client->>Server: POST /v1/envs/<br/>{env_id, token, version}
    Server->>Env: Create environment instance
    Server-->>Client: {instance_id}
    Note over Client: Store instance_id
    Client->>Client: env_monitor_start("tmp", force=True)
    Client->>Server: POST /v1/envs/{instance_id}/reset/
    Server->>Env: reset()
    Server-->>Client: {observation}
    Client-->>Controller: observation
    
    loop Episode Loop
        Controller->>Client: env_step(action)
        Client->>Server: POST /v1/envs/{instance_id}/step/<br/>{action, render}
        Server->>Env: step(action)
        Server-->>Client: {observation, reward, done, info}
        Client-->>Controller: [observation, reward, done, info]
        
        alt Episode Done
            Controller->>Client: env_reset()
            Client->>Server: POST /v1/envs/{instance_id}/reset/
            Server->>Env: reset()
            Server-->>Client: {observation} or None
            Client-->>Controller: observation or None
        end
    end
    
    Controller->>Client: submit()
    Client->>Server: POST /v1/envs/{instance_id}/monitor/close/
    Server-->>Client: {reward}
    Note over Controller: Print total reward
    Client->>Server: POST /v1/envs/{instance_id}/close/
```

**Sources:** [osim/http/client.py:50-100](), [examples/submission.py:10-27]()

---

## Client Class API Reference

### Class: `osim.http.client.Client`

The main client class that manages HTTP communication with the remote grading server.

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `__init__` | `remote_base: str` | `None` | Initialize client with server URL. Creates `requests.Session` with JSON headers. |
| `env_create` | `token: str`<br/>`env_id: str = "Run"` | `observation: dict` | Create remote environment instance. Authenticates with token, sends package version, stores `instance_id`, starts monitoring, and returns initial observation. |
| `env_step` | `action: list`<br/>`render: bool = False` | `[observation, reward, done, info]` | Execute one simulation step with given action. Returns standard Gym tuple. |
| `env_reset` | None | `observation: dict` | Reset environment to initial state. Returns observation or `None` if submission complete. |
| `submit` | None | `None` | Finalize submission. Closes monitoring, prints total reward, closes environment. |
| `env_close` | None | `None` | Close the remote environment instance. |

**Internal Methods:**

| Method | Purpose |
|--------|---------|
| `_post_request(route, data)` | Execute POST request with JSON data, handle errors |
| `_get_request(route)` | Execute GET request, handle errors |
| `_parse_server_error_or_raise_for_status(resp)` | Parse server error messages or raise HTTP errors |

Sources: [osim/http/client.py:13-109]()

---

## HTTP Protocol Specification

### Routes and Request Format

```mermaid
graph TB
    subgraph "Environment Lifecycle"
        Create["POST /v1/envs/<br/>Create Instance"]
        Reset["POST /v1/envs/{instance_id}/reset/<br/>Reset Episode"]
        Step["POST /v1/envs/{instance_id}/step/<br/>Simulation Step"]
        MonitorStart["POST /v1/envs/{instance_id}/monitor/start/<br/>Start Recording"]
        MonitorClose["POST /v1/envs/{instance_id}/monitor/close/<br/>Finalize Submission"]
        Close["POST /v1/envs/{instance_id}/close/<br/>Close Instance"]
    end
    
    Create --> MonitorStart
    MonitorStart --> Reset
    Reset --> Step
    Step --> Step
    Step --> Reset
    Reset --> MonitorClose
    MonitorClose --> Close
```

### Request/Response Payloads

**POST /v1/envs/ (env_create)**
```json
Request: {
    "env_id": "L2M2019Env",
    "token": "a66245c8324e2d37b92f098a57ef3f99",
    "version": "2.1.0"
}
Response: {
    "instance_id": "abc123"
}
```

**POST /v1/envs/{instance_id}/step/ (env_step)**
```json
Request: {
    "action": [0.5, 0.5, 0.5, ...],
    "render": false
}
Response: {
    "observation": {...},
    "reward": 0.1,
    "done": false,
    "info": {}
}
```

**POST /v1/envs/{instance_id}/reset/ (env_reset)**
```json
Request: null
Response: {
    "observation": {...}
}
```

**POST /v1/envs/{instance_id}/monitor/start/ (env_monitor_start)**
```json
Request: {
    "directory": "tmp",
    "force": true,
    "resume": false,
    "video_callable": false
}
```

**POST /v1/envs/{instance_id}/monitor/close/ (submit)**
```json
Response: {
    "reward": 1234.56
}
```

Sources: [osim/http/client.py:37-100]()

---

## Usage Example

### Basic Submission Script

The following example from [examples/submission.py:1-28]() demonstrates a complete submission workflow:

```python
import opensim as osim
from osim.http.client import Client
import numpy as np

# Configuration
remote_base = "http://osim-rl-grader.aicrowd.com/"
aicrowd_token = "a66245c8324e2d37b92f098a57ef3f99"  # Your API key from profile

# Initialize client
client = Client(remote_base)

# Create remote environment
observation = client.env_create(aicrowd_token, env_id='L2M2019Env')

# Episode loop
while True:
    # Generate action from your controller
    # action = my_controller.update(observation)
    action = [.5]*22  # Example: constant activation
    
    # Step environment
    [observation, reward, done, info] = client.env_step(action)
    print(observation)
    
    if done:
        observation = client.env_reset()
        if not observation:  # None means submission complete
            break

# Finalize submission
client.submit()
```

### Integration with Trained Controllers

Replace the constant action with your trained controller:

```python
# Load your trained model (example with keras-rl)
# from keras.models import load_model
# my_controller = load_model('trained_model.h5')

while True:
    # action = my_controller.predict(observation)
    action = [.5]*22  # Replace with actual controller
    [observation, reward, done, info] = client.env_step(action)
    # ...
```

Sources: [examples/submission.py:1-28](), [README.md:82-86]()

---

## Authentication and Configuration

### Obtaining AIcrowd Token

The `aicrowd_token` is your API key for authentication:

1. Navigate to your profile page at https://www.aicrowd.com
2. Locate your API KEY (also called token)
3. Use this token in the `env_create` call

### Version Checking

The client automatically sends the installed `osim-rl` package version during `env_create`:

```python
version = pkg_resources.get_distribution("osim-rl").version
```

The server may reject submissions if the version is incompatible with the challenge requirements.

Sources: [osim/http/client.py:5-6](), [osim/http/client.py:54](), [examples/submission.py:6-8]()

---

## Error Handling

### ServerError Exception

The `ServerError` class captures server-side errors with descriptive messages:

```python
class ServerError(Exception):
    def __init__(self, message, status_code=None):
        Exception.__init__(self)
        print('ServerErrorPrint', message, status_code)
        self.message = message
        if status_code is not None:
            self.status_code = status_code
```

**Common error scenarios:**
- Invalid token: HTTP 401 with authentication error message
- Version mismatch: Server rejects incompatible package versions
- Network errors: Connection timeouts or DNS failures
- Server-side errors: Environment crashes or resource limits

### Error Handling in env_create

The `env_create` method catches `ServerError` and exits the program:

```python
try:
    resp = self._post_request(route, data)
except ServerError as e:
    sys.exit(e.message)
```

This ensures invalid credentials fail immediately rather than during submission.

### Response Parsing

The `_parse_server_error_or_raise_for_status` method handles error responses:

1. Attempts to parse JSON response
2. If JSON contains `"message"` field and non-200 status, raises `ServerError`
3. Otherwise, raises standard HTTP error via `resp.raise_for_status()`

Sources: [osim/http/client.py:23-35](), [osim/http/client.py:56-58](), [osim/http/client.py:102-109]()

---

## Session Management

### Session Configuration

The client uses `requests.Session` for persistent HTTP connections:

```python
self.session = requests.Session()
self.session.headers.update({'Content-type': 'application/json'})
```

Benefits:
- Connection pooling for reduced latency
- Persistent headers across requests
- Automatic cookie handling

### Instance ID Lifecycle

```mermaid
stateDiagram-v2
    [*] --> NoInstance: Client.__init__()
    NoInstance --> HasInstance: env_create() returns instance_id
    HasInstance --> HasInstance: env_step(), env_reset()
    HasInstance --> NoInstance: submit() then env_close()
    NoInstance --> [*]
    
    note right of HasInstance
        instance_id stored in client.instance_id
        Used in all subsequent route URLs
    end note
```

The `instance_id` uniquely identifies your submission session:
- Generated by server in `env_create`
- Stored in `self.instance_id` at [osim/http/client.py:59]()
- Embedded in all route URLs: `/v1/envs/{instance_id}/...`
- Persists until `env_close` is called

Sources: [osim/http/client.py:17-21](), [osim/http/client.py:59]()

---

## Monitoring System

### Automatic Monitor Start

The `env_create` method automatically starts monitoring:

```python
self.env_monitor_start("tmp", force=True)
```

This enables the server to record episode statistics for grading.

### Monitor Close on Submit

The `submit` method closes monitoring and retrieves the final reward:

```python
route = '/v1/envs/{}/monitor/close/'.format(self.instance_id)
result = self._post_request(route, None)
if result['reward']:
    print("Your total reward from this submission: %f" % result['reward'])
else:
    print("There was an error in your submission. Please contact administrators.")
```

The monitoring system tracks:
- Episode lengths
- Cumulative rewards per episode
- Multiple trial averages for final scoring

Sources: [osim/http/client.py:60](), [osim/http/client.py:79-96]()

---

## Comparison with Other Submission Methods

| Feature | HTTP Client | Redis Service | Docker Container |
|---------|-------------|---------------|------------------|
| **Controller Location** | Local machine | Local machine | Packaged in container |
| **Environment Location** | Remote server | Remote/local | Packaged in container |
| **Code Privacy** | Controller stays local | Controller stays local | Code uploaded to platform |
| **Network Overhead** | High (per-step) | Medium (batched) | None (local execution) |
| **Use Case** | Simple submission | Parallel evaluation | Full reproducibility |
| **Setup Complexity** | Low | Medium | High |
| **Debugging** | Easy (local) | Easy (local) | Difficult (containerized) |
| **Platform Support** | AIcrowd only | Custom deployments | AIcrowd + custom |

**When to use HTTP client:**
- Quick submission testing
- Keeping controller proprietary
- Simple single-episode evaluations
- No need for parallel execution

**When to avoid:**
- Training (too slow)
- High-frequency control (network latency)
- Large-scale parallel evaluation
- Need for reproducible environment

Sources: [README.md:82-86]()

---

## Implementation Details

### Request Construction

The `_post_request` method constructs HTTP POST requests:

```python
def _post_request(self, route, data):
    url = urlparse.urljoin(self.remote_base, route)
    logger.info("POST {}\n{}".format(url, json.dumps(data)))
    resp = self.session.post(urlparse.urljoin(self.remote_base, route),
                        data=json.dumps(data))
    return self._parse_server_error_or_raise_for_status(resp)
```

Key details:
- Uses `urlparse.urljoin` to construct full URLs
- Serializes data to JSON via `json.dumps`
- Logs requests for debugging
- Delegates error handling to parsing method

### Logging

The module configures a logger for debugging:

```python
import logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
```

This logs all HTTP requests (method + URL + payload) to help debug submission issues.

Sources: [osim/http/client.py:9-11](), [osim/http/client.py:37-42]()

---

## Remote Base URL Configuration

The default remote base URL for AIcrowd competitions:

```python
remote_base = "http://osim-rl-grader.aicrowd.com/"
```

This URL points to the official AIcrowd grading infrastructure. For custom deployments or local testing, this can be changed to point to a different server running the compatible HTTP API.

**URL structure:**
- Protocol: `http://` (not HTTPS in current implementation)
- Host: `osim-rl-grader.aicrowd.com`
- Base path: `/` (routes start with `/v1/`)

Sources: [examples/submission.py:6]()

---

# Page: Redis Service Architecture

# Redis Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [osim/redis/__init__.py](osim/redis/__init__.py)
- [osim/redis/client.py](osim/redis/client.py)
- [osim/redis/messages.py](osim/redis/messages.py)
- [osim/redis/service.py](osim/redis/service.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Redis Service Architecture provides a message-passing system for remote evaluation of osim-rl environments. This page documents the `OsimRlRedisService` server and `Client` classes that enable parallel, reproducible environment evaluation through Redis channels with timeout protection and seed management.

For HTTP-based submission to AIcrowd platform, see [HTTP Client Submission](#7.1). For Docker container packaging, see [Docker Container Submission](#7.3).

**Sources:** [osim/redis/service.py:1-325](), [osim/redis/client.py:1-153]()

---

## System Overview

The Redis service architecture consists of three components that communicate through a Redis server using command/response channels with msgpack serialization.

### Component Architecture

```mermaid
graph TB
    subgraph "Client Process"
        ClientClass["Client<br/>(osim/redis/client.py)"]
        Controller["User Controller<br/>action = policy(obs)"]
    end
    
    subgraph "Redis Server"
        RedisServer["Redis Server<br/>host:port/db"]
        CommandChannel["Command Channel<br/>osim-rl::service_id::commands"]
        ResponseChannels["Response Channels<br/>osim-rl::service_id::response::hash"]
    end
    
    subgraph "Service Process"
        ServiceClass["OsimRlRedisService<br/>(osim/redis/service.py)"]
        L2M2019["L2M2019Env<br/>Simulation Environment"]
        SeedMap["Seed Map<br/>[11, 22, 33, ...]"]
    end
    
    Controller --> ClientClass
    ClientClass -->|"LPUSH request"| CommandChannel
    CommandChannel --> RedisServer
    RedisServer --> ServiceClass
    ServiceClass -->|"BRPOP command"| CommandChannel
    ServiceClass -->|"RPUSH response"| ResponseChannels
    ResponseChannels --> RedisServer
    RedisServer --> ClientClass
    ClientClass -->|"BLPOP response"| ResponseChannels
    
    ServiceClass --> L2M2019
    ServiceClass --> SeedMap
    SeedMap -->|"seed selection"| L2M2019
```

**Sources:** [osim/redis/client.py:19-54](), [osim/redis/service.py:22-88]()

### Connection Parameters

Both `Client` and `OsimRlRedisService` connect to Redis using identical connection parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `remote_host` | str | `'127.0.0.1'` | Redis server hostname |
| `remote_port` | int | `6379` | Redis server port |
| `remote_db` | int | `0` | Redis database number |
| `remote_password` | str | `None` | Redis authentication password |

**Sources:** [osim/redis/client.py:35-36](), [osim/redis/service.py:27-30]()

---

## Message Protocol

The service implements a request-response protocol with six message types defined in `osim.redis.messages.OSIM_RL`.

### Protocol Messages

```mermaid
graph LR
    subgraph "Handshake"
        PING["PING"]
        PONG["PONG"]
    end
    
    subgraph "Environment Lifecycle"
        ENV_CREATE["ENV_CREATE"]
        ENV_CREATE_RESPONSE["ENV_CREATE_RESPONSE"]
        ENV_RESET["ENV_RESET"]
        ENV_RESET_RESPONSE["ENV_RESET_RESPONSE"]
    end
    
    subgraph "Simulation"
        ENV_STEP["ENV_STEP"]
        ENV_STEP_RESPONSE["ENV_STEP_RESPONSE"]
    end
    
    subgraph "Finalization"
        ENV_SUBMIT["ENV_SUBMIT"]
        ENV_SUBMIT_RESPONSE["ENV_SUBMIT_RESPONSE"]
    end
    
    subgraph "Error Handling"
        ERROR["ERROR"]
    end
    
    PING --> PONG
    ENV_CREATE --> ENV_CREATE_RESPONSE
    ENV_RESET --> ENV_RESET_RESPONSE
    ENV_STEP --> ENV_STEP_RESPONSE
    ENV_SUBMIT --> ENV_SUBMIT_RESPONSE
```

**Sources:** [osim/redis/messages.py:1-13]()

### Message Type Details

| Message Type | Direction | Payload | Response Payload | Purpose |
|--------------|-----------|---------|------------------|---------|
| `PING` | Client → Service | `{}` | `{}` | Initial handshake verification |
| `PONG` | Service → Client | `{}` | N/A | Handshake confirmation |
| `ENV_CREATE` | Client → Service | `{}` | `{'observation': ndarray}` | Initialize first episode |
| `ENV_RESET` | Client → Service | `{}` | `{'observation': ndarray or False}` | Reset for next episode (False if no seeds remain) |
| `ENV_STEP` | Client → Service | `{'action': list}` | `{'observation': ndarray, 'reward': float, 'done': bool, 'info': dict}` | Execute one timestep |
| `ENV_SUBMIT` | Client → Service | `{}` | `{'mean_reward': float, 'simulation_rewards': list, 'simulation_times': list}` | Finalize and compute statistics |
| `ERROR` | Service → Client | `str` | N/A | Report errors during execution |

**Sources:** [osim/redis/service.py:118-292](), [osim/redis/client.py:90-152]()

### Serialization Format

Messages are serialized using **msgpack** with **msgpack-numpy** extensions to efficiently encode numpy arrays:

```python
# Sending (osim/redis/client.py:78-79)
payload = msgpack.packb(_request, default=m.encode, use_bin_type=True)
_redis.lpush(self.command_channel, payload)

# Receiving (osim/redis/service.py:115)
command = msgpack.unpackb(command, object_hook=m.decode, encoding="utf8")
```

**Sources:** [osim/redis/client.py:7-9, 78-79](), [osim/redis/service.py:7-9, 115](), [requirements.txt:4-5]()

---

## Communication Flow

### Complete Episode Sequence

```mermaid
sequenceDiagram
    participant Client
    participant CommandChannel as Command Channel<br/>osim-rl::service_id::commands
    participant Service as OsimRlRedisService
    participant Env as L2M2019Env
    
    Note over Client,Service: Handshake Phase
    Client->>CommandChannel: LPUSH PING
    CommandChannel->>Service: BRPOP (blocking)
    Service->>Client: RPUSH PONG
    
    Note over Client,Service: Episode Initialization
    Client->>CommandChannel: LPUSH ENV_CREATE
    Service->>Env: __init__(seed=seed_map[0])
    Service->>Env: reset()
    Env-->>Service: observation
    Service->>Client: ENV_CREATE_RESPONSE {observation}
    
    Note over Client,Service: Simulation Loop
    loop Until done or max_steps
        Client->>CommandChannel: LPUSH ENV_STEP {action}
        Service->>Env: step(action)
        Env-->>Service: [observation, reward, done, info]
        Service->>Service: reward += reward
        Service->>Service: current_step += 1
        Service->>Client: ENV_STEP_RESPONSE {observation, reward, done, info}
    end
    
    Note over Client,Service: Episode Reset
    Client->>CommandChannel: LPUSH ENV_RESET
    Service->>Service: simulation_count += 1
    alt More seeds in seed_map
        Service->>Env: reset(seed=seed_map[simulation_count])
        Env-->>Service: observation
        Service->>Client: ENV_RESET_RESPONSE {observation}
    else No more seeds
        Service->>Client: ENV_RESET_RESPONSE {observation: False}
    end
    
    Note over Client,Service: Finalization
    Client->>CommandChannel: LPUSH ENV_SUBMIT
    Service->>Service: mean_reward = reward / len(seed_map)
    Service->>Client: ENV_SUBMIT_RESPONSE {mean_reward, simulation_rewards, simulation_times}
```

**Sources:** [osim/redis/service.py:100-298](), [osim/redis/client.py:90-152]()

---

## Server-Side: OsimRlRedisService

### Class Initialization

The `OsimRlRedisService` class [osim/redis/service.py:22-64]() manages server-side environment execution with the following configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `osim_rl_redis_service_id` | str | `'osim_rl_redis_service_id'` | Service identifier for channel naming |
| `seed_map` | str or False | `False` | Comma-separated seed values (e.g., `"11,22,33"`) |
| `max_steps` | int | `1000` | Maximum steps per episode before forced termination |
| `remote_host` | str | `'127.0.0.1'` | Redis server host |
| `remote_port` | int | `6379` | Redis server port |
| `remote_db` | int | `0` | Redis database |
| `remote_password` | str | `None` | Redis password |
| `difficulty` | int | `1` | Environment difficulty level |
| `max_obstacles` | int | `10` | Maximum obstacles (legacy parameter) |
| `visualize` | bool | `False` | Enable OpenSim visualizer |
| `report` | bool | `None` | Enable report mode (truncate observations) |
| `verbose` | bool | `False` | Enable debug logging |

**Sources:** [osim/redis/service.py:23-63]()

### Channel Naming Convention

The service uses a hierarchical namespace for Redis channels:

```python
# Command channel (service.py:46-48)
namespace = "osim-rl"
service_id = osim_rl_redis_service_id
command_channel = "osim-rl::{service_id}::commands"

# Response channels are client-generated (client.py:49-54)
response_channel = "osim-rl::{service_id}::response::{random_hash}"
```

**Sources:** [osim/redis/service.py:46-48](), [osim/redis/client.py:49-54]()

### Main Event Loop

```mermaid
graph TB
    Start["run() method"]
    GetRedis["get_redis_connection()"]
    GetCommand["get_next_command(_redis)<br/>BRPOP with 20min timeout"]
    ParseCommand["msgpack.unpackb(command)"]
    
    CheckType{"command['type']"}
    
    HandlePing["Handle PING<br/>Return PONG"]
    HandleCreate["Handle ENV_CREATE<br/>Create L2M2019Env<br/>Call reset()<br/>Return observation"]
    HandleReset["Handle ENV_RESET<br/>simulation_count++<br/>Check seed_map<br/>Return observation or False"]
    HandleStep["Handle ENV_STEP<br/>Call env.step(action)<br/>Track rewards<br/>Return obs, reward, done, info"]
    HandleSubmit["Handle ENV_SUBMIT<br/>Calculate mean_reward<br/>Return statistics"]
    HandleError["Handle ERROR<br/>Return error template"]
    
    SendResponse["RPUSH response to<br/>command_response_channel"]
    
    Start --> GetRedis
    GetRedis --> GetCommand
    GetCommand --> ParseCommand
    ParseCommand --> CheckType
    
    CheckType -->|"PING"| HandlePing
    CheckType -->|"ENV_CREATE"| HandleCreate
    CheckType -->|"ENV_RESET"| HandleReset
    CheckType -->|"ENV_STEP"| HandleStep
    CheckType -->|"ENV_SUBMIT"| HandleSubmit
    CheckType -->|"other"| HandleError
    
    HandlePing --> SendResponse
    HandleCreate --> SendResponse
    HandleReset --> SendResponse
    HandleStep --> SendResponse
    HandleSubmit --> SendResponse
    HandleError --> SendResponse
    
    SendResponse --> GetCommand
```

**Sources:** [osim/redis/service.py:100-298]()

### State Tracking

The service maintains several state variables during execution:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `env` | `L2M2019Env or False` | Current environment instance |
| `env_available` | bool | Whether environment accepts steps (False after done/max_steps) |
| `reward` | float | Cumulative reward across all simulations |
| `simulation_count` | int | Current simulation index |
| `simualation_rewards` | list | Per-episode rewards |
| `simulation_times` | list | Per-episode durations (seconds) |
| `begin_simulation` | float or False | Episode start timestamp |
| `current_step` | int | Current step within episode |

**Sources:** [osim/redis/service.py:49-56]()

---

## Client-Side: Client Class

### Initialization and Handshake

The `Client` class [osim/redis/client.py:19-44]() automatically performs a PING-PONG handshake on instantiation:

```python
def __init__(self, remote_host='127.0.0.1', remote_port=6379, 
             remote_db=0, remote_password=None, verbose=False):
    self.redis_pool = redis.ConnectionPool(...)
    self.namespace = "osim-rl"
    # Get service_id from environment or use default
    self.service_id = os.environ.get('osim_rl_redis_service_id', 
                                      'osim_rl_redis_service_id')
    self.command_channel = "{}::{}::commands".format(self.namespace, self.service_id)
    self.verbose = verbose
    self.ping_pong()  # Verify connection
```

**Sources:** [osim/redis/client.py:35-44]()

### Core Client Methods

```mermaid
graph LR
    subgraph "Public API"
        env_create["env_create()<br/>→ observation"]
        env_reset["env_reset()<br/>→ observation or False"]
        env_step["env_step(action)<br/>→ [obs, reward, done, info]"]
        submit["submit()<br/>→ {'mean_reward', ...}"]
    end
    
    subgraph "Internal"
        blocking_request["_blocking_request(_request)<br/>• Generate response channel<br/>• LPUSH to command_channel<br/>• BLPOP from response_channel"]
        generate_response["_generate_response_channel()<br/>→ random MD5 hash"]
    end
    
    env_create --> blocking_request
    env_reset --> blocking_request
    env_step --> blocking_request
    submit --> blocking_request
    
    blocking_request --> generate_response
```

**Sources:** [osim/redis/client.py:56-152]()

### Request-Response Pattern

All client methods follow the same pattern implemented in `_blocking_request` [osim/redis/client.py:56-88]():

1. **Generate unique response channel** using MD5 hash [osim/redis/client.py:49-54]()
2. **Package request** with type, payload, and response_channel
3. **LPUSH request** to command channel (client pushes left) [osim/redis/client.py:79]()
4. **BLPOP response** from response channel (blocking pop) [osim/redis/client.py:82]()
5. **Check for ERROR** type and raise exception if present [osim/redis/client.py:85-86]()

**Sources:** [osim/redis/client.py:56-88]()

---

## Seed Map Management

### Seed Map Initialization

The seed map enables reproducible multi-episode evaluation. It is initialized from a comma-separated string [osim/redis/service.py:65-72]():

```python
def initalize_seed_map(self, seed_map_string):
    if seed_map_string:
        assert type(seed_map_string) == type("")
        seed_map = seed_map_string.split(",")
        seed_map = [int(x) for x in seed_map]  # Parse to integers
        self.seed_map = seed_map
    else:
        self.seed_map = [np.random.randint(0,10**10)]  # Single random seed
```

**Command-line usage** [osim/redis/service.py:305-309]():
```bash
python -m osim.redis.service --port 6379 --seed_map "11,22,33"
```

**Sources:** [osim/redis/service.py:65-72, 305-309]()

### Seed Selection Logic

Seeds are selected sequentially for each simulation:

```mermaid
graph TB
    EnvCreate["ENV_CREATE"]
    EnvReset["ENV_RESET"]
    
    CheckCreate{"First simulation?"}
    CheckReset{"simulation_count < len(seed_map)?"}
    
    UseSeed0["Use seed_map[0]<br/>Create L2M2019Env(seed=seed_map[0])"]
    UseSeedN["Use seed_map[simulation_count]<br/>Call env.reset(seed=seed_map[n])"]
    ReturnFalse["Return observation: False<br/>No more seeds"]
    
    IncrementCount["simulation_count += 1"]
    
    EnvCreate --> CheckCreate
    CheckCreate -->|"Yes"| UseSeed0
    
    EnvReset --> IncrementCount
    IncrementCount --> CheckReset
    CheckReset -->|"Yes"| UseSeedN
    CheckReset -->|"No"| ReturnFalse
```

**Sources:** [osim/redis/service.py:141-143, 175-207]()

### Mean Reward Calculation

The final submission response computes statistics across all episodes [osim/redis/service.py:276-282]():

```python
_payload['mean_reward'] = np.float(self.reward) / len(self.seed_map)
_payload['simulation_rewards'] = self.simualation_rewards  # List of per-episode rewards
_payload['simulation_times'] = self.simulation_times        # List of per-episode durations
```

**Sources:** [osim/redis/service.py:276-282]()

---

## Timeout and Error Handling

### Per-Step Timeout

Each command retrieval has a 20-minute timeout using `timeout_decorator` [osim/redis/service.py:19, 95-98]():

```python
PER_STEP_TIMEOUT = 20*60  # 20 minutes

@timeout_decorator.timeout(PER_STEP_TIMEOUT)
def get_next_command(self, _redis):
    command = _redis.brpop(self.command_channel)[1]  # Blocking right pop
    return command
```

If timeout occurs, an exception is raised with context [osim/redis/service.py:107-108]():
```python
except timeout_decorator.timeout_decorator.TimeoutError:
    raise Exception("Timeout in step {} of simulation {}".format(
        self.current_step, self.simulation_count))
```

**Sources:** [osim/redis/service.py:19, 95-108]()

### Max Steps Enforcement

Episodes are forcibly terminated after `max_steps` [osim/redis/service.py:239-251]():

```python
if self.current_step >= self.max_steps:
    # Force done=True in response
    _command_response['payload']['done'] = True
    self.env_available = False  # Prevent further steps
```

Attempting to step after max_steps raises an error [osim/redis/service.py:221-224]():
```python
if self.env:
    raise Exception("Attempt to call `step` function after max_steps={} in a single simulation. "
                    "Please reset your environment before calling the `step` function after max_steps"
                    .format(self.max_steps))
```

**Sources:** [osim/redis/service.py:221-224, 239-251]()

### Error Template

All exceptions are wrapped in a standard error response [osim/redis/service.py:89-93, 294-298]():

```python
def _error_template(self, payload):
    _response = {}
    _response['type'] = messages.OSIM_RL.ERROR
    _response['payload'] = payload  # Error message string
    return _response

# Usage in exception handling
except Exception as e:
    print("Error : ", str(e))
    _redis.rpush(command_response_channel,
                 msgpack.packb(self._error_template(str(e)), 
                               default=m.encode, use_bin_type=True))
```

**Sources:** [osim/redis/service.py:89-93, 294-298]()

---

## Report Mode

### Observation Truncation

When `report=True`, the service is configured for evaluation with additional activation observations that should not be visible to the agent. The code includes commented-out logic for truncating observations [osim/redis/service.py:152-160, 185-193, 229-237]():

```python
if self.report:
    """
    In case of reporting mode, truncate to the first
    41 observations.
    (The rest are extra activations which are used only for reporting
    and should not be available to the agent)
    """
    # _observation = _observation[:41]
    pass
```

This feature is currently disabled but demonstrates the capability to modify observation space during evaluation while preserving full state information for analysis.

**Sources:** [osim/redis/service.py:152-160, 185-193, 229-237]()

---

## Usage Example

### Starting the Service

```bash
# Start Redis server (separate terminal)
redis-server --port 6379

# Start osim-rl service with seed map
python -m osim.redis.service \
    --port 6379 \
    --service_id my_service \
    --seed_map "42,123,456"
```

**Sources:** [osim/redis/service.py:300-325]()

### Client Interaction

```python
from osim.redis.client import Client

# Connect to service
client = Client(remote_host='127.0.0.1', remote_port=6379, verbose=True)

# Initialize environment
observation = client.env_create()

# Run episode
done = False
while not done:
    action = my_policy(observation)  # Your controller
    observation, reward, done, info = client.env_step(action)

# Reset for next episode (if more seeds available)
observation = client.env_reset()
if observation is False:
    print("All episodes completed")
else:
    # Continue with next episode
    pass

# Submit and get results
results = client.submit()
print(f"Mean reward: {results['mean_reward']}")
print(f"Per-episode rewards: {results['simulation_rewards']}")
print(f"Per-episode times: {results['simulation_times']}")
```

**Sources:** [osim/redis/client.py:106-152]()

### Blocking Submit Mode

For containerized evaluation, the client can block indefinitely after submission using the `CROWDAI_BLOCKING_SUBMIT` environment variable [osim/redis/client.py:144-151]():

```python
def submit(self):
    _request = {}
    _request['type'] = messages.OSIM_RL.ENV_SUBMIT
    _request['payload'] = {}
    _response = self._blocking_request(_request)
    if os.getenv("CROWDAI_BLOCKING_SUBMIT"):
        # Wait indefinitely for evaluator to decide container fate
        while True:
            time.sleep(10)
    return _response['payload']
```

This prevents the container from exiting prematurely during evaluation.

**Sources:** [osim/redis/client.py:144-151]()

---

## Dependencies

The Redis service requires the following packages installed via [setup.py:22]() and [requirements.txt:1-5]():

| Package | Version | Purpose |
|---------|---------|---------|
| `redis` | `>=2.10.6` | Redis client library |
| `msgpack` | `>=0.6.1` | Binary serialization |
| `msgpack-numpy` | `>=0.4.4.3` | NumPy array serialization |
| `timeout-decorator` | `>=0.4.0` | Timeout enforcement |
| `numpy` | `>=1.14.2` | Numerical operations |

**Sources:** [setup.py:22](), [requirements.txt:1-5]()

---

# Page: Docker Container Submission

# Docker Container Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [examples/submission.py](examples/submission.py)

</details>



## Purpose and Scope

This document explains how to package controllers as Docker containers for submission to the NeurIPS 2019 Learn to Move challenge on the AIcrowd platform. Docker containerization provides a reproducible evaluation environment by bundling both the controller code and all dependencies into a single deployable unit.

For submitting via HTTP client where the controller runs locally while the environment runs remotely, see [HTTP Client Submission](#7.1). For understanding the Redis-based evaluation backend, see [Redis Service Architecture](#7.2). For the challenge environment configuration details, see [L2M2019Env (NeurIPS 2019)](#4.1).

---

## Submission Methods Overview

The osim-rl repository supports three distinct submission pathways, each with different deployment characteristics:

```mermaid
graph TB
    subgraph "Local Development"
        LocalEnv["Local L2M2019Env<br/>visualize=True"]
        Controller["Controller Code<br/>my_controller(obs)"]
    end
    
    subgraph "Submission Option 1: Docker"
        DockerFile["Dockerfile<br/>Base image + dependencies"]
        ControllerCode["Controller implementation<br/>in container"]
        DockerImage["Built Docker Image<br/>neurips2019-learning-to-move"]
    end
    
    subgraph "Submission Option 2: HTTP"
        HTTPClient["osim.http.client.Client<br/>remote_base URL"]
        LocalController["Controller runs locally"]
    end
    
    subgraph "Submission Option 3: Redis"
        RedisClient["osim.redis.client.Client"]
        RedisService["OsimRlRedisService<br/>Parallel evaluation"]
    end
    
    subgraph "AIcrowd Platform"
        Grader["Evaluation Environment<br/>model=3D difficulty=2<br/>project=True obs_as_dict=True"]
        Scoring["Mean reward calculation<br/>Multiple trials"]
    end
    
    Controller --> LocalEnv
    LocalEnv -.test.-> Controller
    
    Controller --> DockerFile
    ControllerCode --> DockerFile
    DockerFile --> DockerImage
    DockerImage --> Grader
    
    LocalController --> HTTPClient
    HTTPClient --> Grader
    
    LocalController --> RedisClient
    RedisClient --> RedisService
    RedisService --> Grader
    
    Grader --> Scoring
    
    style DockerImage fill:#e1f5ff,stroke:#333,stroke-width:3px
    style Grader fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Submission Method Comparison**

| Aspect | Docker Container | HTTP Client | Redis Service |
|--------|-----------------|-------------|---------------|
| **Controller Location** | Packaged in container | Runs locally | Runs locally |
| **Environment Location** | Created in container | Remote (AIcrowd) | Remote (Redis) |
| **Use Case** | Final submission | Testing/development | High-throughput evaluation |
| **Code Privacy** | Fully submitted | Controller stays local | Controller stays local |
| **Setup Complexity** | High (Docker build) | Low | Medium |
| **Repository** | neurips2019-learning-to-move-starter-kit | osim-rl main repo | osim-rl main repo |

Sources: [README.md:81-86](), [docs/_docs/nips2019/environment.md:95-99](), [docs/_docs/nips2019/submission.md:1-12]()

---

## Docker Submission Architecture

### Container Structure

The Docker submission approach packages the complete runtime environment:

```mermaid
graph LR
    subgraph "Docker Container"
        BaseImage["Base Image<br/>opensim-rl dependencies<br/>Python 3.6.1"]
        UserCode["Controller Implementation<br/>run.py or similar"]
        EnvConfig["Environment Variables<br/>AICROWD_TOKEN<br/>Environment settings"]
        OsimRL["osim-rl package<br/>L2M2019Env"]
        
        BaseImage --> UserCode
        BaseImage --> OsimRL
        EnvConfig --> UserCode
        OsimRL --> Evaluation["Evaluation Loop<br/>env.reset()<br/>env.step(action)"]
        UserCode --> Evaluation
    end
    
    Evaluation --> |"Results"| AIcrowdAPI["AIcrowd API<br/>Submit scores"]
    
    style BaseImage fill:#fff4e1,stroke:#333,stroke-width:2px
    style UserCode fill:#e1f5ff,stroke:#333,stroke-width:3px
```

The container must include:
- **Base dependencies**: OpenSim binaries, Python environment, osim-rl package
- **Controller code**: User's implementation of `my_controller(observation)` function
- **Evaluation script**: Code that creates environment, runs episodes, and submits results
- **Environment variables**: `AICROWD_TOKEN` for authentication

Sources: [README.md:83-86](), [docs/_docs/nips2019/submission.md:9-12]()

---

## Submission Workflow

### End-to-End Docker Submission Process

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Local as Local Machine
    participant Starter as Starter Kit Repo
    participant Docker as Docker Build
    participant AIcrowd as AIcrowd Platform
    participant Eval as Evaluation Worker
    
    Dev->>Starter: Clone neurips2019-learning-to-move-starter-kit
    Dev->>Local: Implement controller in run.py
    Dev->>Local: Test locally with L2M2019Env(visualize=True)
    
    Dev->>Docker: docker build -t my-submission .
    Docker->>Docker: Install dependencies
    Docker->>Docker: Copy controller code
    Docker->>Docker: Configure entry point
    
    Dev->>AIcrowd: Push Docker image / Submit
    AIcrowd->>Eval: Launch container
    
    Eval->>Eval: Create L2M2019Env(model='3D', difficulty=2)
    loop Multiple Episodes
        Eval->>Eval: observation = env.reset()
        loop Until done
            Eval->>Eval: action = controller(observation)
            Eval->>Eval: observation, reward, done = env.step(action)
        end
    end
    
    Eval->>AIcrowd: Report mean reward
    AIcrowd->>Dev: Display results on leaderboard
```

**Workflow Steps**:

1. **Clone Starter Kit**: Obtain the neurips2019-learning-to-move-starter-kit repository from AIcrowd/stanfordnmbl
2. **Implement Controller**: Write controller logic in the designated file (typically `run.py`)
3. **Local Testing**: Test with `L2M2019Env(visualize=True)` to verify behavior
4. **Build Docker Image**: Run `docker build` to create the container image
5. **Submit to AIcrowd**: Push image to AIcrowd's container registry or submit via their platform
6. **Remote Evaluation**: AIcrowd worker launches container and evaluates performance
7. **Results**: Mean reward across multiple episodes appears on leaderboard

Sources: [README.md:81-86](), [docs/_docs/nips2019/submission.md:10-12]()

---

## Environment Configuration

### Evaluation Environment Settings

The Docker container evaluation uses specific `L2M2019Env` configuration parameters:

```mermaid
graph TB
    subgraph "L2M2019Env Configuration"
        Model["model='3D'<br/>Full 3D musculoskeletal model<br/>8 DOF, 22 muscles"]
        Difficulty["difficulty=2<br/>Round 1 target complexity<br/>Right-side targets only"]
        Project["project=True<br/>Project observations to dict format"]
        ObsDict["obs_as_dict=True<br/>Structured observation space"]
    end
    
    subgraph "Environment Behavior"
        Duration["Max Duration<br/>10 seconds (1000 timesteps)<br/>For Round 1"]
        Targets["Target Generation<br/>VTgtField version 1<br/>Forward-oriented sinks"]
        Reward["Reward Structure<br/>R_alive + R_step<br/>No task bonus (Round 1)"]
        Termination["Termination Condition<br/>pelvis_height < 0.6m<br/>or max_time reached"]
    end
    
    Model --> Duration
    Difficulty --> Targets
    Project --> ObsDict
    ObsDict --> Reward
    Targets --> Reward
    Duration --> Termination
    
    style Model fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Difficulty fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Configuration Parameters**:

| Parameter | Value | Impact |
|-----------|-------|--------|
| `model` | `'3D'` | Uses full 3D human model with pelvis movement in x, y, z |
| `difficulty` | `2` | Round 1 difficulty: targets generated only on right side (x_tgt > x_pel) |
| `project` | `True` | Enables coordinate frame projection for observations |
| `obs_as_dict` | `True` | Returns observations as dictionary with keys like `'v_tgt_field'`, `'pelvis'`, `'joint_pos'`, etc. |

These settings are hardcoded in the evaluation environment and cannot be modified by the submitted container. Round 2 evaluation may use different settings (e.g., `difficulty=3` for omnidirectional targets).

Sources: [docs/_docs/nips2019/environment.md:12-12](), [docs/_docs/nips2019/environment.md:37-38]()

---

## Starter Kit Structure

### neurips2019-learning-to-move-starter-kit Repository

The external starter kit repository (referenced in submission documentation) typically contains:

```mermaid
graph TB
    subgraph "Starter Kit Repository"
        Dockerfile["Dockerfile<br/>FROM opensim-base<br/>COPY controller code<br/>Set ENTRYPOINT"]
        Requirements["requirements.txt<br/>osim-rl version<br/>Additional dependencies"]
        RunScript["run.py<br/>Main evaluation script<br/>Controller implementation"]
        README["README.md<br/>Setup instructions<br/>Submission guide"]
    end
    
    subgraph "User Implementation"
        Controller["my_controller(observation)<br/>Policy implementation<br/>Neural network / Rules"]
        Weights["Model weights<br/>checkpoint.pth<br/>saved_model/ etc."]
    end
    
    subgraph "Build Artifacts"
        Image["Docker Image<br/>my-submission:latest<br/>Ready for upload"]
    end
    
    Dockerfile --> Requirements
    Dockerfile --> RunScript
    RunScript --> Controller
    Controller --> Weights
    
    Dockerfile --> Image
    Requirements --> Image
    RunScript --> Image
    Controller --> Image
    Weights --> Image
    
    style Dockerfile fill:#fff4e1,stroke:#333,stroke-width:2px
    style RunScript fill:#e1f5ff,stroke:#333,stroke-width:3px
```

**Key Files**:

- **Dockerfile**: Defines base image (with OpenSim + osim-rl), copies user code, sets entry point
- **run.py**: Main script that creates environment, runs evaluation loop, calls user controller
- **requirements.txt**: Specifies osim-rl version and any additional packages (keras-rl, tensorflow, etc.)
- **Controller implementation**: User's policy function (can be in run.py or separate module)
- **Model weights**: Trained model checkpoints if using learning-based approach
- **README.md**: Instructions specific to the starter kit

Sources: [README.md:83](), [docs/_docs/nips2019/submission.md:10]()

---

## Evaluation Loop Implementation

### Container Entry Point Structure

The Docker container's entry point script typically implements this evaluation pattern:

```mermaid
sequenceDiagram
    participant Entry as Container Entry Point
    participant Env as L2M2019Env
    participant Controller as User Controller
    participant Logger as Result Logger
    
    Entry->>Entry: Load AICROWD_TOKEN from env
    Entry->>Controller: Initialize controller<br/>Load model weights
    
    Entry->>Env: env = L2M2019Env(<br/>model='3D',<br/>difficulty=2,<br/>project=True,<br/>obs_as_dict=True)
    
    loop For each episode
        Entry->>Env: observation = env.reset()
        Entry->>Entry: episode_reward = 0
        
        loop Until done or max_steps
            Entry->>Controller: action = controller(observation)
            Entry->>Env: observation, reward, done, info = env.step(action)
            Entry->>Entry: episode_reward += reward
            
            alt done is True
                Entry->>Entry: Break inner loop
            end
        end
        
        Entry->>Logger: Log episode_reward
    end
    
    Entry->>Logger: Calculate mean_reward
    Entry->>Logger: Submit to AIcrowd API
```

**Pseudo-implementation** (what the container's run script does):

```python
# Inside Docker container's run.py
import os
from osim.env import L2M2019Env

# Load token from environment variable
token = os.environ.get('AICROWD_TOKEN')

# Initialize environment with fixed evaluation settings
env = L2M2019Env(
    model='3D',
    difficulty=2,
    project=True,
    obs_as_dict=True,
    visualize=False  # No display in container
)

# Load user's trained controller
controller = load_my_controller()  # User implements this

# Evaluation loop
total_rewards = []
for episode in range(num_episodes):
    observation = env.reset()
    episode_reward = 0.0
    done = False
    
    while not done:
        action = controller(observation)  # User's policy
        observation, reward, done, info = env.step(action)
        episode_reward += reward
    
    total_rewards.append(episode_reward)

# Submit results (implementation depends on AIcrowd API)
mean_reward = sum(total_rewards) / len(total_rewards)
submit_to_aicrowd(token, mean_reward)
```

The key difference from [HTTP Client Submission](#7.1) is that both the environment and controller run inside the same container, whereas HTTP client keeps the controller local and only communicates with a remote environment.

Sources: [README.md:52-77](), [examples/submission.py:1-28]()

---

## Environment Variables

### Required Configuration

The Docker container requires specific environment variables for authentication and configuration:

| Variable | Purpose | Example Value | Required |
|----------|---------|---------------|----------|
| `AICROWD_TOKEN` | API authentication for result submission | `"a66245c8324e2d37b92f098a57ef3f99"` | Yes |
| `EVALUATION_STAGE` | Stage identifier (Round 1 vs Round 2) | `"round1"` | Platform sets |
| `NUM_EPISODES` | Number of episodes to evaluate | `5` | Platform sets |

**Setting Environment Variables**:

In Dockerfile:
```dockerfile
ENV AICROWD_TOKEN="your_token_here"
```

Via docker run:
```bash
docker run -e AICROWD_TOKEN="your_token" my-submission
```

Via docker-compose:
```yaml
environment:
  - AICROWD_TOKEN=${AICROWD_TOKEN}
```

The token is obtained from the user's AIcrowd profile page at https://www.aicrowd.com. It enables the container to authenticate when submitting results back to the platform.

Sources: [examples/submission.py:6-8]()

---

## Comparison: Docker vs HTTP Client Submission

### Architectural Differences

```mermaid
graph TB
    subgraph "Docker Container Approach"
        D_Controller["Controller Code<br/>Packaged in container"]
        D_Env["L2M2019Env<br/>Created inside container"]
        D_Loop["Evaluation Loop<br/>Runs in container"]
        
        D_Controller --> D_Loop
        D_Env --> D_Loop
        D_Loop --> D_Results["Submit via AIcrowd API"]
    end
    
    subgraph "HTTP Client Approach"
        H_Controller["Controller Code<br/>Runs on local machine"]
        H_Client["osim.http.client.Client<br/>Local HTTP client"]
        H_Remote["Remote Environment<br/>osim-rl-grader.aicrowd.com"]
        
        H_Controller --> H_Client
        H_Client --> |"env_create(token)"| H_Remote
        H_Client --> |"env_step(action)"| H_Remote
        H_Client --> |"env_reset()"| H_Remote
        H_Client --> |"submit()"| H_Remote
    end
    
    D_Results -.Final submission.-> Platform["AIcrowd Platform"]
    H_Remote -.Testing/Dev.-> Platform
    
    style D_Loop fill:#e1f5ff,stroke:#333,stroke-width:2px
    style H_Client fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Key Differences**:

| Aspect | Docker Container | HTTP Client |
|--------|-----------------|-------------|
| **Code Location** | Fully packaged in container | Remains on local machine |
| **Environment Location** | Created in container | Remote AIcrowd server |
| **Network Communication** | None (all local) | HTTP requests for every step |
| **Debugging** | Difficult (inside container) | Easy (full local access) |
| **Iteration Speed** | Slow (rebuild container) | Fast (just modify code) |
| **Privacy** | Code submitted to platform | Controller stays private |
| **Use Phase** | Final competition submission | Development and testing |
| **Submission Script** | Custom run.py in container | [examples/submission.py:1-28]() |

**When to Use Each**:

- **Docker**: Final submission for official evaluation when ready to compete
- **HTTP Client**: During development, testing different controllers, iterating quickly

The HTTP client approach (documented in [HTTP Client Submission](#7.1)) uses `osim.http.client.Client` to communicate with a remote environment via methods like `env_create()`, `env_step()`, and `env_reset()`.

Sources: [README.md:81-86](), [examples/submission.py:1-28](), [docs/_docs/nips2019/environment.md:95-99]()

---

## Best Practices

### Container Optimization

**1. Minimize Image Size**:
- Use multi-stage Docker builds to separate build dependencies from runtime
- Only include necessary model weights and checkpoints
- Clean up temporary files and caches

**2. Deterministic Builds**:
- Pin all package versions in requirements.txt (e.g., `osim-rl==3.0.11`)
- Use specific base image tags, not `latest`
- Set random seeds in controller initialization

**3. Testing Strategy**:
```mermaid
graph LR
    Local["Local Testing<br/>visualize=True<br/>Quick iteration"]
    HTTPTest["HTTP Client Testing<br/>Remote environment<br/>Network validation"]
    DockerLocal["Local Docker Build<br/>Test container locally<br/>docker run"]
    DockerSubmit["Submit to AIcrowd<br/>Official evaluation"]
    
    Local --> HTTPTest
    HTTPTest --> DockerLocal
    DockerLocal --> DockerSubmit
    
    style Local fill:#e1ffe1
    style HTTPTest fill:#fff4e1
    style DockerLocal fill:#ffe1e1
    style DockerSubmit fill:#e1f5ff,stroke:#333,stroke-width:3px
```

**4. Environment Variable Security**:
- Never hardcode `AICROWD_TOKEN` in Dockerfile
- Use `.env` files (excluded from git) for local testing
- Let AIcrowd platform inject token during evaluation

**5. Error Handling**:
```python
# Robust controller implementation
def my_controller(observation):
    try:
        # Your policy logic
        action = policy.predict(observation)
        
        # Ensure valid action space [0, 1]^22
        action = np.clip(action, 0.0, 1.0)
        
        return action
    except Exception as e:
        # Fallback to safe default
        print(f"Controller error: {e}")
        return [0.5] * 22  # Mid-activation fallback
```

**6. Resource Limits**:
- Respect AIcrowd's memory and CPU limits
- Use efficient model architectures
- Consider using quantized or pruned models for faster inference

Sources: [README.md:52-77](), [examples/submission.py:18-26]()

---

## Troubleshooting

### Common Issues

**Issue 1: Container Build Fails**
- **Cause**: Missing dependencies or incorrect base image
- **Solution**: Verify OpenSim conda environment setup matches [README.md:32-44]()
- **Debug**: Build locally with `docker build --no-cache` to see full output

**Issue 2: Runtime Errors During Evaluation**
- **Cause**: Mismatched osim-rl version or missing model files
- **Solution**: Ensure osim-rl version matches challenge requirements (typically specified in starter kit)
- **Debug**: Test container locally: `docker run -it my-submission /bin/bash`

**Issue 3: Low Performance Scores**
- **Cause**: Controller not adapted to evaluation environment settings
- **Solution**: Verify testing with exact settings: `model='3D'`, `difficulty=2`, `project=True`, `obs_as_dict=True`
- **Debug**: Compare local test scores with HTTP client submission scores

**Issue 4: Submission Rejected**
- **Cause**: Invalid Docker image format or missing entry point
- **Solution**: Follow AIcrowd's exact submission format from starter kit
- **Debug**: Check AIcrowd submission logs for specific error messages

**Issue 5: Token Authentication Fails**
- **Cause**: Invalid or expired `AICROWD_TOKEN`
- **Solution**: Regenerate token from https://www.aicrowd.com profile page
- **Debug**: Verify token works with HTTP client first ([examples/submission.py:7-8]())

Sources: [docs/_docs/nips2019/submission.md:9-12](), [README.md:45-47]()

---

## Additional Resources

**Official Documentation**:
- AIcrowd starter kit repository: https://github.com/AIcrowd/neurips2019-learning-to-move-starter-kit
- Alternative starter kit: https://github.com/stanfordnmbl/neurips2019-learning-to-move-starter-kit

**Related Pages**:
- [HTTP Client Submission](#7.1) - Alternative submission method for development
- [L2M2019Env (NeurIPS 2019)](#4.1) - Environment specification and configuration
- [Reward Functions](#6) - Understanding the evaluation metric
- [Getting Started](#2) - Installation and basic usage

**Challenge Information**:
- [NeurIPS 2019: Learn to Move - Walk Around](#9.1) - Full challenge description
- [ML Track](#9.1) and [NM Track](#9.1) - Research track requirements

Sources: [README.md:81-86](), [docs/_docs/nips2019/submission.md:1-12]()

---

# Page: Control Approaches

# Control Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTE_NeurIPS2019_reward.txt](NOTE_NeurIPS2019_reward.txt)
- [cmaes/__init__.py](cmaes/__init__.py)
- [cmaes/optim_L2M2019Ctrl_2D.py](cmaes/optim_L2M2019Ctrl_2D.py)
- [cmaes/optim_par_L2M2019Ctrl.py](cmaes/optim_par_L2M2019Ctrl.py)
- [cmaes/optim_par_L2M2019Ctrl_2D.py](cmaes/optim_par_L2M2019Ctrl_2D.py)
- [cmaes/plot_cma.py](cmaes/plot_cma.py)
- [cmaes/solver.py](cmaes/solver.py)
- [cmaes/solver_cma.py](cmaes/solver_cma.py)
- [cmaes/test_problems.py](cmaes/test_problems.py)
- [cmaes/utils.py](cmaes/utils.py)
- [docs/_docs/nips2019/fig/L2M2019.png](docs/_docs/nips2019/fig/L2M2019.png)
- [docs/_docs/nips2019/index.md](docs/_docs/nips2019/index.md)
- [envs/control/loco_reflex_song2019.py](envs/control/loco_reflex_song2019.py)
- [examples/train_190803_1_actor](examples/train_190803_1_actor)
- [examples/train_190803_1_critic](examples/train_190803_1_critic)
- [osim/control/osim_loco_reflex_song2019.py](osim/control/osim_loco_reflex_song2019.py)
- [osim/control/params_2D.txt](osim/control/params_2D.txt)
- [osim/env/arm.py](osim/env/arm.py)

</details>



This page documents the control strategies available in the osim-rl repository for generating muscle activations in musculoskeletal simulation environments. The repository supports three main paradigms: **model-based control** (physiologically-plausible reflex controllers), **learning-based control** (deep reinforcement learning with DDPG), and **parameter optimization** (CMA-ES for tuning controller parameters). These approaches can be used independently or combined in hybrid architectures.

For environment-specific reward structures that these controllers optimize, see [Reward Functions](#6). For details on the L2M2019 challenge that these controllers target, see [NeurIPS 2019: Learn to Move - Walk Around](#9.1).

---

## Overview of Control Paradigms

The repository provides three primary control approaches, each with distinct characteristics:

```mermaid
graph TB
    subgraph "Model-Based Control"
        ReflexCtrl["OsimReflexCtrl<br/>(osim_loco_reflex_song2019.py)"]
        LocoCtrl["LocoCtrl<br/>(loco_reflex_song2019.py)"]
        ReflexCtrl --> LocoCtrl
        ReflexParams["45 parameters (3D)<br/>37 parameters (2D)"]
        ReflexCtrl -.uses.-> ReflexParams
    end
    
    subgraph "Learning-Based Control"
        DDPG["DDPG Agent<br/>(keras-rl)"]
        Actor["Actor Network"]
        Critic["Critic Network"]
        Memory["SequentialMemory"]
        DDPG --> Actor
        DDPG --> Critic
        DDPG --> Memory
    end
    
    subgraph "Parameter Optimization"
        CMAES["CMASolver<br/>(solver_cma.py)"]
        Parallel["Parallel Evaluation<br/>(joblib)"]
        CMAES --> Parallel
        Parallel -.optimizes.-> ReflexParams
    end
    
    subgraph "Environments"
        L2M["L2M2019Env"]
        Arm["Arm2DEnv"]
    end
    
    ReflexCtrl --> L2M
    Actor --> L2M
    Actor --> Arm
    CMAES -.tunes.-> ReflexCtrl
    
    subgraph "Hybrid Strategies"
        Imitation["Imitation Learning<br/>(from reflex demos)"]
        Hierarchical["Hierarchical Control<br/>(reflex base + learned)"]
    end
    
    ReflexCtrl -.provides demos.-> Imitation
    ReflexCtrl -.base layer.-> Hierarchical
    Actor -.learns.-> Hierarchical
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:1-135](), [cmaes/solver_cma.py:19-151](), [Diagram 4 from overview]()

---

## Reflex-Based Controller (OsimReflexCtrl)

### Architecture and Implementation

The `OsimReflexCtrl` class provides a physiologically-plausible locomotion controller based on the Song & Geyer (2015) model of spinal reflex circuits. It wraps the core `LocoCtrl` implementation and adapts it for use with osim-rl environments.

```mermaid
graph TB
    subgraph "OsimReflexCtrl Wrapper"
        Wrapper["OsimReflexCtrl<br/>(osim_loco_reflex_song2019.py)"]
        ObsAdapter["_obs2reflexobs()<br/>Converts environment observations"]
        StimAdapter["_reflexstim2stim()<br/>Converts to muscle order"]
    end
    
    subgraph "Core Controller"
        LocoCtrl["LocoCtrl<br/>(loco_reflex_song2019.py)"]
        SpinalControl["spinal_control_leg()"]
        BrainControl["brain_control()"]
        PhaseDetection["Phase State Machine"]
    end
    
    subgraph "Control Parameters"
        ParSpace["par_space<br/>(valid ranges)"]
        CPKeys["cp_keys<br/>(45 parameter names)"]
        CPMap["cp_map<br/>(parameter dictionary)"]
    end
    
    subgraph "Muscle Groups"
        HAB["HAB (hip abductors)"]
        HFL["HFL (hip flexors)"]
        GLU["GLU (gluteus)"]
        HAM["HAM (hamstrings)"]
        VAS["VAS (vastus)"]
        GAS["GAS (gastrocnemius)"]
        SOL["SOL (soleus)"]
        TA["TA (tibialis anterior)"]
    end
    
    Wrapper --> ObsAdapter
    Wrapper --> LocoCtrl
    LocoCtrl --> SpinalControl
    LocoCtrl --> BrainControl
    LocoCtrl --> PhaseDetection
    
    SpinalControl --> HAB
    SpinalControl --> HFL
    SpinalControl --> GLU
    SpinalControl --> HAM
    SpinalControl --> VAS
    SpinalControl --> GAS
    SpinalControl --> SOL
    SpinalControl --> TA
    
    ParSpace --> LocoCtrl
    CPKeys --> CPMap
    CPMap --> LocoCtrl
    
    Wrapper --> StimAdapter
    StimAdapter --> HAB
    StimAdapter --> HFL
    StimAdapter --> GLU
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:13-135](), [envs/control/loco_reflex_song2019.py:23-154]()

### Control Modes and Dimensionality

The controller supports both 2D and 3D control modes with different parameter counts:

| Mode | Parameters | Control Dimension | Muscle Groups |
|------|-----------|-------------------|---------------|
| 3D | 45 | `control_dimension=3` | 11 muscles per leg (including HAB, HAD) |
| 2D | 37 | `control_dimension=2` | 9 muscles per leg (no frontal plane) |

```mermaid
graph LR
    subgraph "Initialization"
        Init["__init__(dt, mode)"]
        Mode3D["mode='3D'<br/>n_par=45"]
        Mode2D["mode='2D'<br/>n_par=37"]
        Init --> Mode3D
        Init --> Mode2D
    end
    
    subgraph "Parameter Space"
        ParSpace["par_space<br/>(min, max tuples)"]
        CPKeys["cp_keys<br/>(parameter names)"]
    end
    
    subgraph "LocoCtrl Instance"
        CtrlInstance["self.ctrl = LocoCtrl()"]
        Params["params vector"]
        CtrlInstance -.receives.-> Params
    end
    
    Mode3D --> CPKeys
    Mode2D --> CPKeys
    CPKeys --> ParSpace
    ParSpace --> CtrlInstance
    
    subgraph "Methods"
        Update["update(obs)"]
        SetParams["set_control_params(params)"]
        Reset["reset()"]
    end
    
    CtrlInstance --> Update
    CtrlInstance --> SetParams
    CtrlInstance --> Reset
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:15-28](), [envs/control/loco_reflex_song2019.py:126-154]()

### Control Parameter Structure

The controller uses 45 parameters (3D mode) organized into functional groups:

```mermaid
graph TB
    subgraph "Trunk Control Parameters"
        TrunkTgt["theta_tgt<br/>(trunk angle target)"]
        TrunkC0["c0<br/>(base trunk control)"]
        TrunkCV["cv<br/>(velocity modulation)"]
    end
    
    subgraph "Hip Flexor Parameters"
        HFLPG["HFL_3_PG, HFL_6_PG, HFL_10_PG<br/>(proportional gains)"]
        HFLDG["HFL_3_DG, HFL_6_DG<br/>(derivative gains)"]
    end
    
    subgraph "Gluteus Parameters"
        GLUPG["GLU_3_PG, GLU_6_PG, GLU_10_PG"]
        GLUDG["GLU_3_DG, GLU_6_DG"]
    end
    
    subgraph "Knee Control"
        KneeTgt["knee_sw_tgt, knee_tgt, knee_off_st"]
        VASPG["VAS_1_FG, VAS_2_PG, VAS_10_PG"]
        BFSHPG["BFSH_2_PG, BFSH_7_PG, BFSH_8_PG, BFSH_10_PG"]
        BFSHDG["BFSH_7_DG_alpha, BFSH_8_DG"]
    end
    
    subgraph "Ankle Control"
        AnkleTgt["ankle_tgt"]
        GASFG["GAS_2_FG"]
        SOLFG["SOL_1_FG"]
        TAPG["TA_5_PG"]
    end
    
    subgraph "Frontal Plane (3D only)"
        HABPG["HAB_3_PG, HAB_6_PG"]
        HABDG["HAB_3_DG"]
        HADPG["HAD_3_PG, HAD_6_PG"]
        HADDG["HAD_3_DG"]
    end
```

Parameter ranges are defined in `par_space` tuple at [envs/control/loco_reflex_song2019.py:87-117]().

**Sources:** [envs/control/loco_reflex_song2019.py:69-117](), [osim/control/params_2D.txt:1-38]()

### Observation to Reflex Sensor Mapping

The `_obs2reflexobs()` method converts environment observations to the controller's expected sensor format:

```mermaid
graph LR
    subgraph "Environment Observation"
        PelvisObs["pelvis dict<br/>(roll, pitch, vel)"]
        LegObs["r_leg/l_leg dicts<br/>(joints, muscles, GRF)"]
    end
    
    subgraph "Sensor Data Structure"
        BodySensors["body sensors<br/>(theta, d_pos, dtheta)"]
        LegSensors["leg sensors<br/>(contact, load, angles, forces)"]
    end
    
    subgraph "Coordinate Transformations"
        Theta["theta[0]: roll (x-axis)<br/>theta[1]: pitch (y-axis)"]
        DPos["d_pos[0]: forward (x)<br/>d_pos[1]: leftward (y)"]
        Angles["phi_hip, phi_knee, phi_ankle<br/>alpha = hip - 0.5*knee"]
    end
    
    PelvisObs --> BodySensors
    LegObs --> LegSensors
    
    BodySensors --> Theta
    BodySensors --> DPos
    LegSensors --> Angles
    
    subgraph "Contact Detection"
        GRF["ground_reaction_forces[2]<br/>(vertical component)"]
        Contact["contact_ipsi = 1 if load > 0.1"]
        GRF --> Contact
    end
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:55-97]()

---

## Learning-Based Control (DDPG)

### DDPG Agent Architecture

The repository uses the Deep Deterministic Policy Gradient (DDPG) algorithm from `keras-rl` for learning continuous control policies. Training examples are provided for both `Arm2DEnv` and `L2M2019Env`.

```mermaid
graph TB
    subgraph "Actor Network"
        ObsInput["observation_input<br/>(env observation space)"]
        ActorLayers["dense_1, dense_2, dense_3<br/>(hidden layers)"]
        ActorOutput["dense_4<br/>(action output)"]
        ActorActivation["activation: tanh/sigmoid<br/>(bounded actions)"]
        
        ObsInput --> ActorLayers
        ActorLayers --> ActorOutput
        ActorOutput --> ActorActivation
    end
    
    subgraph "Critic Network"
        ObsInput2["observation_input"]
        ActionInput["action_input"]
        Flatten["flatten_2"]
        Concat["concatenate_1"]
        CriticLayers["dense_5, dense_6, dense_7"]
        QValue["dense_8<br/>(Q-value output)"]
        
        ObsInput2 --> Flatten
        ActionInput --> Concat
        Flatten --> Concat
        Concat --> CriticLayers
        CriticLayers --> QValue
    end
    
    subgraph "Memory and Exploration"
        Memory["SequentialMemory<br/>(limit=100000)"]
        Noise["OrnsteinUhlenbeckProcess<br/>(exploration noise)"]
    end
    
    subgraph "DDPG Agent"
        Agent["DDPGAgent"]
        Processor["Processor<br/>(observation preprocessing)"]
        Agent --> Memory
        Agent --> Noise
        Agent --> Processor
    end
    
    ActorActivation -.policy.-> Agent
    QValue -.value.-> Agent
```

**Sources:** [examples/train_190803_1_actor:1-5](), [examples/train_190803_1_critic:1-5]()

### Training Configuration for Arm2DEnv

Example DDPG training setup for the 2D arm reaching task:

| Component | Configuration |
|-----------|---------------|
| **Actor Network** | Input: obs_space → Dense(256) → Dense(128) → Dense(64) → Output: action_space |
| **Critic Network** | Input: [obs, action] → Concatenate → Dense(512) → Dense(256) → Dense(128) → Q-value |
| **Memory** | SequentialMemory(limit=100000) |
| **Exploration** | OrnsteinUhlenbeckProcess(theta=0.15, mu=0, sigma=0.3) |
| **Optimizer** | Adam(lr=0.001 for actor, lr=0.002 for critic) |
| **Batch Size** | 64 |
| **Gamma** | 0.99 |

**Sources:** [osim/env/arm.py:1-120](), [examples/train_190803_1_actor](), [examples/train_190803_1_critic]()

### Simple Control Example: Arm2DEnv

The `Arm2DEnv` provides a basic example of control for a 2D arm reaching task:

```mermaid
graph TB
    subgraph "Arm2DEnv"
        Reset["reset()"]
        Step["step(action)"]
        Reward["reward()"]
        GetObs["get_observation()"]
    end
    
    subgraph "Observation Space"
        TargetPos["target_x, target_y"]
        JointState["r_shoulder, r_elbow<br/>(pos, vel, acc)"]
        MuscleAct["6 muscle activations"]
        MarkerPos["r_radius_styloid pos"]
        
        Obs["observation vector<br/>(size: 16)"]
        TargetPos --> Obs
        JointState --> Obs
        MuscleAct --> Obs
        MarkerPos --> Obs
    end
    
    subgraph "Action Space"
        MuscleCmd["6 muscle activations<br/>(continuous [0, 1])"]
    end
    
    subgraph "Reward Calculation"
        Distance["penalty = (marker_pos - target)**2"]
        RewardFunc["reward = 1 - penalty"]
        NanCheck["if isnan: penalty = 1"]
        
        Distance --> NanCheck
        NanCheck --> RewardFunc
    end
    
    Reset --> GetObs
    GetObs --> Obs
    Step --> MuscleCmd
    Step --> Reward
    Reward --> Distance
```

**Sources:** [osim/env/arm.py:10-104]()

---

## Parameter Optimization with CMA-ES

### CMA-ES Solver Architecture

The Covariance Matrix Adaptation Evolution Strategy (CMA-ES) is used to optimize the parameters of the reflex controller. The implementation supports parallel evaluation for efficient optimization.

```mermaid
graph TB
    subgraph "Optimization Problem"
        CMATrain["CMATrainPar<br/>(optim_par_L2M2019Ctrl.py)"]
        FuncF["f(v_params)<br/>(evaluates population)"]
        FuncFind["f_ind(params)<br/>(evaluates individual)"]
    end
    
    subgraph "CMASolver"
        Solver["CMASolver<br/>(solver_cma.py)"]
        Options["CMAOptions<br/>(popsize, maxiter, verbosity)"]
        Normalize["normalize/unnormalize<br/>(parameter scaling)"]
    end
    
    subgraph "Parallel Evaluation"
        Joblib["Parallel(n_jobs=N_PROC)"]
        Workers["delayed(f_ind)<br/>(parallel workers)"]
        Timeout["timeout=TIMEOUT<br/>(10 minutes)"]
    end
    
    subgraph "Environment Execution"
        EnvSetup["L2M2019Env(difficulty, seed)"]
        CtrlSetup["OsimReflexCtrl(mode, dt)"]
        EnvReset["env.reset(init_pose)"]
        EnvStep["env.step(action)<br/>(timestep_limit steps)"]
        TotalReward["Accumulate total_reward"]
    end
    
    CMATrain --> FuncF
    FuncF --> Joblib
    Joblib --> Workers
    Workers --> FuncFind
    FuncFind --> EnvSetup
    EnvSetup --> CtrlSetup
    CtrlSetup --> EnvReset
    EnvReset --> EnvStep
    EnvStep --> TotalReward
    TotalReward -.return.-> Workers
    
    Solver --> CMATrain
    Options --> Solver
    Normalize --> Solver
    
    subgraph "Best Parameter Tracking"
        BestReward["best_total_reward"]
        SaveParams["np.savetxt(filename, params)"]
        TotalReward -.compare.-> BestReward
        BestReward --> SaveParams
    end
```

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:1-115](), [cmaes/solver_cma.py:19-151]()

### Optimization Configuration

Configuration for CMA-ES optimization of reflex controller parameters:

| Parameter | 3D Configuration | 2D Configuration |
|-----------|------------------|------------------|
| **Parameter Count** | 45 | 37 |
| **Population Size** | 16 (N_POP) | 16 |
| **Parallel Workers** | 2 (N_PROC) | 2 |
| **Timeout** | 600 seconds | 600 seconds |
| **Max Iterations** | 400 | 400 |
| **Initial Sigma** | 0.01 | 0.01 |
| **Simulation Time** | 20 seconds | 20 seconds |
| **Timestep** | 0.01 seconds | 0.01 seconds |

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:8-14](), [cmaes/optim_par_L2M2019Ctrl_2D.py:8-14]()

### Initial Pose Configuration

The optimization uses a specific initial pose to standardize evaluations:

```python
init_pose = np.array([
    1.5,              # forward speed
    0.9,              # pelvis height
    10*np.pi/180,     # trunk lean
    -3*np.pi/180, -30*np.pi/180, -10*np.pi/180, 10*np.pi/180,  # right leg
    -3*np.pi/180,   5*np.pi/180, -40*np.pi/180,  0*np.pi/180   # left leg
])
```

Format: `[speed, height, trunk_lean, r_hip_abd, r_hip_ext, r_knee_ext, r_ankle_ext, l_hip_abd, l_hip_ext, l_knee_ext, l_ankle_ext]`

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:16-18](), [cmaes/optim_par_L2M2019Ctrl_2D.py:16-18]()

### Evaluation Function Structure

```mermaid
graph TB
    subgraph "f_ind Function Flow"
        Start["f_ind(n_gen, i_worker, params)"]
        InitLoop["Initialization Loop<br/>(with error handling)"]
        CreateCtrl["locoCtrl = OsimReflexCtrl()"]
        CreateEnv["env = L2M2019Env()"]
        ChangeModel["env.change_model(model, difficulty)"]
        ResetEnv["env.reset(init_pose)"]
        
        Start --> InitLoop
        InitLoop --> CreateCtrl
        InitLoop --> CreateEnv
        CreateEnv --> ChangeModel
        ChangeModel --> ResetEnv
    end
    
    subgraph "Simulation Loop"
        SetParams["locoCtrl.set_control_params(params)"]
        UpdateCtrl["action = locoCtrl.update(obs_dict)"]
        StepEnv["env.step(action)"]
        AccumReward["total_reward += reward"]
        CheckDone["if done: break"]
        
        ResetEnv --> SetParams
        SetParams --> UpdateCtrl
        UpdateCtrl --> StepEnv
        StepEnv --> AccumReward
        AccumReward --> CheckDone
        CheckDone -.continue.-> SetParams
    end
    
    subgraph "Return Value"
        PrintStats["print score, time, footsteps"]
        Return["return total_reward"]
        
        CheckDone -.done.-> PrintStats
        PrintStats --> Return
    end
```

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:20-61]()

### Parallel Evaluation with Error Handling

The CMA-ES implementation includes robust error handling for parallel evaluation:

```mermaid
graph TB
    subgraph "CMATrainPar.f()"
        IncrementGen["self.n_gen += 1"]
        TimeoutLoop["timeout_error = True"]
    end
    
    subgraph "Parallel Execution"
        TryBlock["try: Parallel evaluation"]
        JoblibCall["Parallel(n_jobs=N_PROC, timeout=TIMEOUT)"]
        DelayedCalls["delayed(f_ind) for each param set"]
        Results["v_total_reward = results"]
        SetFlag["timeout_error = False"]
        
        TryBlock --> JoblibCall
        JoblibCall --> DelayedCalls
        DelayedCalls --> Results
        Results --> SetFlag
    end
    
    subgraph "Error Handling"
        ExceptBlock["except: timeout error"]
        IncrementError["error_count += 1"]
        PrintError["print 'timeout error'"]
        Retry["Loop until success"]
        
        ExceptBlock --> IncrementError
        IncrementError --> PrintError
        PrintError --> Retry
    end
    
    subgraph "Best Parameter Update"
        CheckBest["if reward > best_total_reward"]
        UpdateBest["self.best_total_reward = reward"]
        SaveFile["np.savetxt(filename, params)"]
        
        Results --> CheckBest
        CheckBest --> UpdateBest
        UpdateBest --> SaveFile
    end
    
    IncrementGen --> TimeoutLoop
    TimeoutLoop --> TryBlock
    TryBlock -.timeout.-> ExceptBlock
    SetFlag --> CheckBest
    
    subgraph "Return"
        NegateRewards["return [-r for r in v_total_reward]"]
        CheckBest --> NegateRewards
    end
```

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:64-97]()

---

## Hybrid Control Strategies

### Imitation Learning from Reflex Controller

The reflex controller can serve as a source of demonstrations for imitation learning:

```mermaid
graph LR
    subgraph "Expert Controller"
        ReflexCtrl["OsimReflexCtrl<br/>(with optimized params)"]
        ExpertPolicy["Expert Policy<br/>(deterministic)"]
        ReflexCtrl --> ExpertPolicy
    end
    
    subgraph "Demonstration Collection"
        Rollouts["Collect Trajectories<br/>(obs, action pairs)"]
        Dataset["Expert Dataset"]
        ExpertPolicy --> Rollouts
        Rollouts --> Dataset
    end
    
    subgraph "Learning Agent"
        NeuralNet["Neural Network Policy"]
        SupervisedLoss["Supervised Loss<br/>(behavior cloning)"]
        Dataset --> SupervisedLoss
        SupervisedLoss --> NeuralNet
    end
    
    subgraph "Fine-Tuning"
        RLFine["RL Fine-Tuning<br/>(optional)"]
        NeuralNet -.initialize.-> RLFine
    end
```

This approach allows the learned policy to bootstrap from the physiologically-plausible reflex controller before fine-tuning with reinforcement learning.

**Sources:** [Diagram 4 from overview](), [osim/control/osim_loco_reflex_song2019.py:1-135]()

### Hierarchical Control Architecture

Hierarchical control combines the reflex controller as a base layer with a learned high-level policy:

```mermaid
graph TB
    subgraph "High-Level Policy"
        HLRL["Learned Policy<br/>(Neural Network)"]
        HLObs["High-level observations<br/>(target velocity, position)"]
        HLActions["Modulation parameters<br/>(target angles, gains)"]
        
        HLObs --> HLRL
        HLRL --> HLActions
    end
    
    subgraph "Low-Level Controller"
        ReflexBase["OsimReflexCtrl<br/>(base reflex circuits)"]
        Modulated["Modulated Parameters"]
        MuscleStim["Muscle Stimulations"]
        
        HLActions --> Modulated
        Modulated --> ReflexBase
        ReflexBase --> MuscleStim
    end
    
    subgraph "Environment"
        L2M2019["L2M2019Env"]
        MuscleStim --> L2M2019
        L2M2019 -.observations.-> HLObs
    end
    
    subgraph "Training"
        HLReward["High-Level Reward<br/>(task completion)"]
        L2M2019 --> HLReward
        HLReward -.gradient.-> HLRL
    end
```

In this architecture:
- The **low-level controller** (reflex-based) handles fast, local feedback loops
- The **high-level policy** (learned) provides strategic modulation of reflex parameters
- The learned policy operates at a slower timescale than the reflex controller

**Sources:** [Diagram 4 from overview](), [envs/control/loco_reflex_song2019.py:23-154]()

### Curriculum Learning with Difficulty Levels

The `L2M2019Env` supports multiple difficulty levels that can be used for curriculum learning:

| Difficulty | Description | Use Case |
|-----------|-------------|----------|
| 0 | Basic locomotion | Initial training / parameter optimization |
| 2 | Round 1 (right-side targets) | Progressive training |
| 3 | Round 2 (omnidirectional) | Advanced navigation |

```mermaid
graph LR
    subgraph "Curriculum Stages"
        Stage0["difficulty=0<br/>Basic Walking"]
        Stage2["difficulty=2<br/>Forward Targets"]
        Stage3["difficulty=3<br/>Omnidirectional"]
        
        Stage0 --> Stage2
        Stage2 --> Stage3
    end
    
    subgraph "Progressive Training"
        Train0["Train/Optimize at difficulty=0"]
        Transfer2["Transfer to difficulty=2"]
        Train2["Fine-tune at difficulty=2"]
        Transfer3["Transfer to difficulty=3"]
        Train3["Fine-tune at difficulty=3"]
        
        Train0 --> Transfer2
        Transfer2 --> Train2
        Train2 --> Transfer3
        Transfer3 --> Train3
    end
```

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:24](), [cmaes/optim_par_L2M2019Ctrl_2D.py:24]()

---

## Control Parameter Files

Optimized parameter sets are stored as text files for reuse:

```mermaid
graph TB
    subgraph "Parameter Storage"
        Params2D["osim/control/params_2D.txt<br/>(37 parameters)"]
        BestParams["optim_data/cma/*_best.txt<br/>(optimization results)"]
    end
    
    subgraph "Loading Parameters"
        LoadTxt["np.loadtxt(filename)"]
        Params2D --> LoadTxt
        BestParams --> LoadTxt
    end
    
    subgraph "Controller Initialization"
        CreateCtrl["OsimReflexCtrl(mode='2D')"]
        SetParams["ctrl.set_control_params(params)"]
        LoadTxt --> SetParams
        CreateCtrl --> SetParams
    end
    
    subgraph "Evaluation"
        EnvStep["env.step(action)"]
        SetParams --> EnvStep
    end
```

Example parameter file format at [osim/control/params_2D.txt:1-38]() shows 37 floating-point values, one per line, corresponding to the parameter order in `cp_keys`.

**Sources:** [osim/control/params_2D.txt:1-38](), [cmaes/optim_par_L2M2019Ctrl.py:85-95]()

---

# Page: Reflex-Based Controller (OsimReflexCtrl)

# Reflex-Based Controller (OsimReflexCtrl)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/fig/L2M2019.png](docs/_docs/nips2019/fig/L2M2019.png)
- [docs/_docs/nips2019/index.md](docs/_docs/nips2019/index.md)
- [envs/control/loco_reflex_song2019.py](envs/control/loco_reflex_song2019.py)
- [osim/control/osim_loco_reflex_song2019.py](osim/control/osim_loco_reflex_song2019.py)
- [osim/control/params_2D.txt](osim/control/params_2D.txt)

</details>



## Purpose and Scope

This document describes the reflex-based controller implementation (`OsimReflexCtrl`) that provides physiologically plausible locomotion control based on the neural circuitry model from Song and Geyer (2015). The controller uses spinal reflex pathways and supraspinal (brain) commands to generate muscle stimulations for walking and running tasks.

For information about optimizing the controller's parameters using CMA-ES, see [CMA-ES Parameter Optimization](#8.5). For details on using this controller with the L2M2019 environment, see [L2M2019Env (NeurIPS 2019)](#4.1). For integration with learning-based approaches, see [Hybrid Control Strategies](#8.6).

**Sources:** [osim/control/osim_loco_reflex_song2019.py:1-7](), [envs/control/loco_reflex_song2019.py:1-15]()

---

## System Architecture

The reflex controller consists of two primary components: `OsimReflexCtrl` as the adapter layer and `LocoCtrl` as the core control logic.

```mermaid
graph TB
    subgraph "Adapter Layer"
        ORC["OsimReflexCtrl<br/>(osim/control/osim_loco_reflex_song2019.py)"]
    end
    
    subgraph "Core Controller"
        LC["LocoCtrl<br/>(envs/control/loco_reflex_song2019.py)"]
    end
    
    subgraph "Control Modules"
        BC["_brain_control()"]
        SC["_spinal_control()"]
        USP["_update_spinal_control_phase()"]
        SCL["spinal_control_leg()"]
    end
    
    subgraph "State Management"
        CSP["spinal_control_phase<br/>{'r_leg': {...}, 'l_leg': {...}}"]
        BCmd["brain_command<br/>{'r_leg': {...}, 'l_leg': {...}}"]
        Stim["stim<br/>{'r_leg': {...}, 'l_leg': {...}}"]
    end
    
    Env["L2M2019Env<br/>observation dict"] --> ORC
    ORC -->|"_obs2reflexobs()"| RefObs["sensor_data<br/>{'body': {...},<br/>'r_leg': {...},<br/>'l_leg': {...}}"]
    RefObs --> LC
    LC --> BC
    BC --> BCmd
    LC --> SC
    SC --> USP
    USP --> CSP
    SC --> SCL
    SCL --> CSP
    SCL --> BCmd
    SCL --> Stim
    Stim --> LC
    LC --> ORC
    ORC -->|"_reflexstim2stim()"| MuscStim["muscle stimulations<br/>[22 values for 3D]<br/>[18 values for 2D]"]
    MuscStim --> Env
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:13-27](), [envs/control/loco_reflex_song2019.py:23-124]()

---

## Class Initialization and Modes

### OsimReflexCtrl Initialization

The `OsimReflexCtrl` class is initialized with a timestep and mode parameter:

```python
def __init__(self, dt=0.01, mode='3D'):
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `dt` | float | Timestep for control updates (default: 0.01s) |
| `mode` | str | Operating mode: `'3D'` or `'2D'` |

**Mode Differences:**

| Mode | Parameters | Control Dimension | Muscles Controlled |
|------|-----------|-------------------|-------------------|
| `'3D'` | 45 (full `cp_keys`) | 3 | 22 (includes HAB/HAD for hip abduction/adduction) |
| `'2D'` | 37 | 2 | 18 (HAB/HAD set to constant values) |

The number of parameters is determined by `len(LocoCtrl.cp_keys)` for 3D mode, or hardcoded to 37 for 2D mode.

**Sources:** [osim/control/osim_loco_reflex_song2019.py:15-28](), [envs/control/loco_reflex_song2019.py:126-153]()

---

## Observation Transformation

### _obs2reflexobs Method

The `_obs2reflexobs()` method converts osim-rl observation dictionaries into the sensor data format expected by `LocoCtrl`.

```mermaid
graph LR
    subgraph "Input: osim-rl observation"
        Pelvis["obs_dict['pelvis']"]
        RLeg["obs_dict['r_leg']"]
        LLeg["obs_dict['l_leg']"]
    end
    
    subgraph "Transformation"
        Transform["_obs2reflexobs()"]
    end
    
    subgraph "Output: sensor_data"
        Body["sensor_data['body']<br/>theta, d_pos, dtheta"]
        RLegS["sensor_data['r_leg']<br/>contact, load, angles,<br/>forces"]
        LLegS["sensor_data['l_leg']<br/>contact, load, angles,<br/>forces"]
    end
    
    Pelvis --> Transform
    RLeg --> Transform
    LLeg --> Transform
    Transform --> Body
    Transform --> RLegS
    Transform --> LLegS
```

### Body Sensors (sensor_data['body'])

| Key | Source | Description |
|-----|--------|-------------|
| `theta[0]` | `obs_dict['pelvis']['roll']` | Roll angle around local x-axis |
| `theta[1]` | `obs_dict['pelvis']['pitch']` | Pitch angle around local y-axis |
| `d_pos[0]` | `obs_dict['pelvis']['vel'][0]` | Forward velocity (local x) |
| `d_pos[1]` | `obs_dict['pelvis']['vel'][1]` | Leftward velocity (local y) |
| `dtheta[0]` | `obs_dict['pelvis']['vel'][4]` | Angular velocity around local x |
| `dtheta[1]` | `obs_dict['pelvis']['vel'][3]` | Angular velocity around local y |

### Leg Sensors (sensor_data['r_leg'], sensor_data['l_leg'])

| Key | Calculation | Description |
|-----|-------------|-------------|
| `load_ipsi` | `obs_dict[s_leg]['ground_reaction_forces'][2]` | Vertical ground reaction force |
| `contact_ipsi` | `1 if load_ipsi > 0.1 else 0` | Binary contact flag for ipsilateral leg |
| `contact_contra` | `1 if load_contra > 0.1 else 0` | Binary contact flag for contralateral leg |
| `phi_hip` | `obs_dict[s_leg]['joint']['hip'] + π` | Hip angle offset by π |
| `phi_knee` | `obs_dict[s_leg]['joint']['knee'] + π` | Knee angle offset by π |
| `phi_ankle` | `obs_dict[s_leg]['joint']['ankle'] + 0.5π` | Ankle angle offset by 0.5π |
| `dphi_knee` | `obs_dict[s_leg]['d_joint']['knee']` | Knee angular velocity |
| `alpha` | `phi_hip - 0.5 * phi_knee` | Leg angle (hip - 0.5*knee) |
| `dalpha` | `dphi_hip - 0.5 * dphi_knee` | Leg angular velocity |
| `alpha_f` | `-obs_dict[s_leg]['d_joint']['hip_abd'] + 0.5π` | Frontal plane leg angle |
| `F_RF`, `F_VAS`, `F_GAS`, `F_SOL` | Muscle force observations | Forces for force feedback pathways |

**Sources:** [osim/control/osim_loco_reflex_song2019.py:55-97](), [envs/control/loco_reflex_song2019.py:41-56]()

---

## Control Update Flow

### Update Method Sequence

```mermaid
sequenceDiagram
    participant Env as L2M2019Env
    participant ORC as OsimReflexCtrl
    participant LC as LocoCtrl
    participant BC as _brain_control
    participant SC as _spinal_control
    
    Env->>ORC: update(obs_dict)
    ORC->>ORC: _obs2reflexobs(obs_dict)
    ORC->>LC: ctrl.update(sensor_data)
    
    alt brain_control_on == 1
        LC->>BC: _brain_control(sensor_data)
        BC->>BC: Compute target angles
        BC->>BC: Decide swing initiation
        BC-->>LC: Updates brain_command
    end
    
    LC->>SC: _spinal_control(sensor_data)
    
    loop for each leg
        SC->>SC: _update_spinal_control_phase(s_leg)
        SC->>SC: spinal_control_leg(s_leg)
        SC-->>LC: Updates stim[s_leg]
    end
    
    LC-->>ORC: Return stim array
    ORC->>ORC: _reflexstim2stim()
    ORC-->>Env: Return muscle stimulations
```

The `update()` method is called once per timestep and returns muscle stimulations:

**Sources:** [osim/control/osim_loco_reflex_song2019.py:35-44](), [envs/control/loco_reflex_song2019.py:272-294]()

---

## Phase State Machine

### Control Phases

The `LocoCtrl` maintains a finite state machine for each leg tracking the gait phase. The phase states are stored in `self.spinal_control_phase[s_leg]`:

| Phase Key | Description | Trigger Conditions |
|-----------|-------------|-------------------|
| `ph_st` | Leg in stance phase | Foot contact detected |
| `ph_st_csw` | Stance with contra-leg in swing | `ph_st` AND contralateral leg not in contact |
| `ph_st_sw0` | Stance ready to initiate swing | `ph_st` AND `brain_command['swing_init']` |
| `ph_st_st` | Stance not ready for swing | `ph_st` AND NOT `swing_init` |
| `ph_sw` | Leg in swing phase | Foot loses contact |
| `ph_sw_flex_k` | Swing phase: flex knee | `ph_sw` AND `phi_knee >= knee_sw_tgt` |
| `ph_sw_hold_k` | Swing phase: hold knee flexed | `ph_sw_flex_k` ended |
| `ph_sw_stop_l` | Swing phase: decelerate leg | `alpha < alpha_tgt + alpha_delta` |
| `ph_sw_hold_l` | Swing phase: hold leg position | `ph_sw_stop_l` AND `dalpha > 0` |

```mermaid
stateDiagram-v2
    [*] --> ph_st: Contact detected
    
    ph_st --> ph_st_csw: Contra-leg in swing
    ph_st --> ph_st_sw0: Brain commands swing
    ph_st --> ph_st_st: Brain prevents swing
    
    ph_st --> ph_sw: Contact lost
    
    ph_sw --> ph_sw_flex_k: Begin swing
    ph_sw_flex_k --> ph_sw_hold_k: Knee flexed enough<br/>(phi_knee < knee_sw_tgt)
    ph_sw_hold_k --> ph_sw_stop_l: Leg swung enough<br/>(alpha < alpha_tgt + alpha_delta)
    ph_sw_stop_l --> ph_sw_hold_l: Leg retracting<br/>(dalpha > 0)
    
    ph_sw --> ph_st: Contact detected
```

**Sources:** [envs/control/loco_reflex_song2019.py:58-67](), [envs/control/loco_reflex_song2019.py:342-401]()

---

## Control Parameters

### Parameter Keys and Ranges

The controller has 45 parameters in 3D mode (37 in 2D mode), defined in `LocoCtrl.cp_keys` with valid ranges in `LocoCtrl.par_space`:

| Parameter Category | Keys | Description |
|-------------------|------|-------------|
| **Target angles** | `theta_tgt`, `alpha_delta`, `knee_sw_tgt`, `knee_tgt`, `knee_off_st`, `ankle_tgt` | Desired joint angles during gait |
| **Velocity modulation** | `c0`, `cv` | Base leg angle and velocity-dependent modulation |
| **HFL gains** | `HFL_3_PG`, `HFL_3_DG`, `HFL_6_PG`, `HFL_6_DG`, `HFL_10_PG` | Hip flexor control gains |
| **GLU gains** | `GLU_3_PG`, `GLU_3_DG`, `GLU_6_PG`, `GLU_6_DG`, `GLU_10_PG` | Gluteus maximus control gains |
| **HAM gains** | `HAM_3_GLU`, `HAM_9_PG` | Hamstring control gains |
| **RF gains** | `RF_1_FG`, `RF_8_DG_knee` | Rectus femoris control gains |
| **VAS gains** | `VAS_1_FG`, `VAS_2_PG`, `VAS_10_PG` | Vastus control gains |
| **BFSH gains** | `BFSH_2_PG`, `BFSH_7_DG_alpha`, `BFSH_7_PG`, `BFSH_8_DG`, `BFSH_8_PG`, `BFSH_9_G_HAM`, `BFSH_9_HAM0`, `BFSH_10_PG` | Biceps femoris short head gains |
| **GAS/SOL gains** | `GAS_2_FG`, `SOL_1_FG` | Gastrocnemius and soleus force feedback gains |
| **TA gains** | `TA_5_PG`, `TA_5_G_SOL` | Tibialis anterior control gains |
| **3D-specific** | `theta_tgt_f`, `c0_f`, `cv_f`, `HAB_3_PG`, `HAB_3_DG`, `HAB_6_PG`, `HAD_3_PG`, `HAD_3_DG`, `HAD_6_PG` | Frontal plane control parameters |

### Parameter Transformation

Parameters are normalized to [0, 3] range and transformed by `set_control_params_RL()`:

**Example transformations:**
- `theta_tgt = params[0] * 10 * π/180` (range: [0°, 60°])
- `c0 = params[1] * 20 * π/180 + 55 * π/180` (range: [55°, 115°])
- `cv = params[2] * 2 * π/180` (range: [0, 10°/m/s])
- `HFL_3_PG = params[8] * 2.0` (range: [0, 6])

**Sources:** [envs/control/loco_reflex_song2019.py:69-117](), [envs/control/loco_reflex_song2019.py:202-269](), [osim/control/params_2D.txt:1-37]()

---

## Brain Control Module

### _brain_control Method

The brain control module computes high-level target angles and decides when to initiate swing phases. It runs when `brain_control_on == 1` (controlled by `control_mode` parameter).

**Brain command outputs (per leg):**

| Key | Formula | Description |
|-----|---------|-------------|
| `theta_tgt` | From `cp['theta_tgt']` | Target trunk angle |
| `theta_tgt_f` | From `cp['theta_tgt_f']` (3D only) | Target frontal trunk angle |
| `alpha_tgt` | `c0 - cv*d_pos[0] - theta[1]` | Target leg angle (sagittal) |
| `alpha_tgt_f` | `c0_f + sign*cv_f*d_pos[1] - theta_f` (3D only) | Target leg angle (frontal) |
| `alpha_delta` | From `cp['alpha_delta']` | Leg angle safety margin |
| `knee_sw_tgt`, `knee_tgt`, `knee_off_st`, `ankle_tgt` | From control parameters | Target joint angles |
| `hip_tgt` | `alpha_tgt + 0.5*knee_tgt` | Target hip angle |
| `swing_init` | Comparison logic | Binary flag to initiate swing |

### Swing Initiation Logic

When both feet are in contact, the brain decides which leg should swing based on leg angle deviation:

```python
if contact_r and contact_l:
    r_delta_alpha = sensor_data['r_leg']['alpha'] - brain_command['r_leg']['alpha_tgt']
    l_delta_alpha = sensor_data['l_leg']['alpha'] - brain_command['l_leg']['alpha_tgt']
    if r_delta_alpha > l_delta_alpha:
        brain_command['r_leg']['swing_init'] = 1
    else:
        brain_command['l_leg']['swing_init'] = 1
```

The leg that has extended further relative to its target initiates swing first.

**Sources:** [envs/control/loco_reflex_song2019.py:297-333]()

---

## Spinal Control and Muscle Stimulation

### spinal_control_leg Method

The `spinal_control_leg()` method computes muscle stimulations using multiple reflex pathways. Each muscle receives contributions from several control pathways, gated by the current phase state.

```mermaid
graph TB
    subgraph "Muscle Groups"
        HFL["HFL (Hip Flexor)"]
        GLU["GLU (Gluteus)"]
        HAM["HAM (Hamstring)"]
        RF["RF (Rectus Femoris)"]
        VAS["VAS (Vastus)"]
        BFSH["BFSH (Biceps Femoris)"]
        GAS["GAS (Gastrocnemius)"]
        SOL["SOL (Soleus)"]
        TA["TA (Tibialis Anterior)"]
    end
    
    subgraph "Control Pathways"
        P3["Pathway 3:<br/>Balance control<br/>(stance, load-dependent)"]
        P6["Pathway 6:<br/>Leg placement<br/>(swing initiation, swing)"]
        P10["Pathway 10:<br/>Position hold<br/>(late swing)"]
        P1["Pathway 1:<br/>Force feedback<br/>(stance)"]
        P2["Pathway 2:<br/>Knee inhibition<br/>(stance)"]
        P7["Pathway 7:<br/>Knee flexion<br/>(early swing)"]
        P8["Pathway 8:<br/>Knee stabilization<br/>(mid swing)"]
        P9["Pathway 9:<br/>Leg deceleration<br/>(late swing)"]
        P5["Pathway 5:<br/>Ankle control"]
    end
    
    P3 --> HFL
    P6 --> HFL
    P10 --> HFL
    
    P3 --> GLU
    P6 --> GLU
    P10 --> GLU
    
    P3 --> HAM
    P9 --> HAM
    
    P1 --> RF
    P8 --> RF
    
    P1 --> VAS
    P2 --> VAS
    P10 --> VAS
    
    P2 --> BFSH
    P7 --> BFSH
    P8 --> BFSH
    P9 --> BFSH
    P10 --> BFSH
    
    P1 --> GAS
    P1 --> SOL
    
    P5 --> TA
```

### Example: HFL (Hip Flexor) Stimulation

```
S_HFL_3 = ph_st * load_ipsi * max(-PG*(theta-theta_tgt) - DG*dtheta, 0)
S_HFL_6 = (ph_st_sw0*load_contra + ph_sw) * max(PG*(alpha-alpha_tgt) + DG*dalpha, 0)
S_HFL_10 = ph_sw_hold_l * max(PG*(phi_hip - hip_tgt), 0)
stim['HFL'] = 0.01 + S_HFL_3 + S_HFL_6 + S_HFL_10
```

- **Pathway 3**: During stance with load, resists trunk pitch deviation
- **Pathway 6**: During swing preparation/swing, advances leg forward
- **Pathway 10**: During late swing, holds hip at target position

### Pathway Nomenclature

Pathway numbers correspond to reflex circuits in Song & Geyer (2015):
- **P1**: Positive force feedback (extends stance muscles)
- **P2**: Knee inhibition (prevents premature knee extension)
- **P3**: Balance control (trunk stabilization)
- **P5**: Ankle control (TA activation)
- **P6**: Leg placement (swing leg advancement)
- **P7**: Knee flexion (early swing clearance)
- **P8**: Knee stabilization (mid-swing control)
- **P9**: Leg deceleration (late swing braking)
- **P10**: Position hold (target tracking)

All stimulations are clipped to [0.01, 1.0] range before output.

**Sources:** [envs/control/loco_reflex_song2019.py:403-549]()

---

## Stimulation Output Transformation

### _reflexstim2stim Method

The `_reflexstim2stim()` method converts the muscle stimulation dictionary from `LocoCtrl` into an array matching the environment's muscle ordering:

**Muscle order for L2M2019Env (22 muscles in 3D mode):**

| Index | Right Leg | Index | Left Leg |
|-------|-----------|-------|----------|
| 0 | abd_r (HAB) | 11 | abd_l (HAB) |
| 1 | add_r (HAD) | 12 | add_l (HAD) |
| 2 | iliopsoas_r (HFL) | 13 | iliopsoas_l (HFL) |
| 3 | glut_max_r (GLU) | 14 | glut_max_l (GLU) |
| 4 | hamstring_r (HAM) | 15 | hamstring_l (HAM) |
| 5 | rect_fem_r (RF) | 16 | rect_fem_l (RF) |
| 6 | vasti_r (VAS) | 17 | vasti_l (VAS) |
| 7 | bifemsh_r (BFSH) | 18 | bifemsh_l (BFSH) |
| 8 | gastroc_r (GAS) | 19 | gastroc_l (GAS) |
| 9 | soleus_r (SOL) | 20 | soleus_l (SOL) |
| 10 | tib_ant_r (TA) | 21 | tib_ant_l (TA) |

**2D Mode Handling:**

In 2D mode, HAB and HAD are not actively controlled. They are set to constant low values:
- HAB: 0.1
- HAD: 0.1 * (Fmax_ADD / Fmax_ABD) = 0.1 * (3931.8 / 4460.29) ≈ 0.088

This maintains minimal baseline activation for these muscles without active control.

**Sources:** [osim/control/osim_loco_reflex_song2019.py:100-134]()

---

## Parameter Setting Methods

### set_control_params

Sets parameters symmetrically for both legs:

```python
def set_control_params(self, params):
    # params: array of length n_par (45 for 3D, 37 for 2D)
    # Sets same parameters for both r_leg and l_leg
```

### set_control_params_RL

Sets parameters for a specific leg (enables asymmetric control):

```python
def set_control_params_RL(self, s_leg, params):
    # s_leg: 'r_leg' or 'l_leg'
    # params: array of length n_par
    # Sets parameters only for specified leg
```

This enables asymmetric gait patterns or prosthetic scenarios where left and right legs may require different control strategies.

**Sources:** [osim/control/osim_loco_reflex_song2019.py:47-52](), [envs/control/loco_reflex_song2019.py:191-200]()

---

## Usage Example

```python
from osim.control.osim_loco_reflex_song2019 import OsimReflexCtrl
import numpy as np

# Initialize controller
ctrl = OsimReflexCtrl(dt=0.01, mode='3D')

# Set control parameters (45 values for 3D)
params = np.ones(ctrl.n_par)  # or load from file
ctrl.set_control_params(params)

# Reset controller state
ctrl.reset()

# In simulation loop:
while running:
    obs = env.get_observation()  # from L2M2019Env
    
    # Get muscle stimulations
    stimulations = ctrl.update(obs)
    
    # Apply to environment
    obs, reward, done, info = env.step(stimulations)
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:31-44]()

---

## Integration with Optimization

The reflex controller is commonly optimized using CMA-ES to find parameter values that maximize task performance:

```mermaid
graph LR
    CMAES["CMA-ES Optimizer"] --> ParamPop["Parameter Population<br/>(N_POP samples)"]
    ParamPop --> Eval["Parallel Evaluation"]
    Eval --> Ctrl1["OsimReflexCtrl<br/>params[0]"]
    Eval --> Ctrl2["OsimReflexCtrl<br/>params[1]"]
    Eval --> CtrlN["OsimReflexCtrl<br/>params[N_POP-1]"]
    Ctrl1 --> Fitness1["Fitness 1"]
    Ctrl2 --> Fitness2["Fitness 2"]
    CtrlN --> FitnessN["Fitness N"]
    Fitness1 --> CMAES
    Fitness2 --> CMAES
    FitnessN --> CMAES
```

The `par_space` attribute provides valid parameter ranges for the optimizer, and `cp_map` enables parameter identification by name.

**Sources:** [envs/control/loco_reflex_song2019.py:87-117](), [osim/control/osim_loco_reflex_song2019.py:26-28]()

---

## Key Design Principles

### Physiological Plausibility

The controller implements biologically inspired reflex circuits with:
- **Proprioceptive feedback**: Joint angles, velocities, muscle forces
- **Exteroceptive feedback**: Ground contact detection
- **Phase-dependent gating**: Different reflexes active in stance vs. swing
- **Force feedback**: Positive feedback extends stance, negative feedback prevents falling

### Modularity

The two-layer architecture separates concerns:
- **OsimReflexCtrl**: Environment-specific observation/action transformation
- **LocoCtrl**: Environment-agnostic control logic

This enables reuse of the core controller across different environments or modifications to the observation structure.

### Robustness

The controller maintains robustness through:
- Phase state machine preventing invalid transitions
- Clipping of all stimulations to [0.01, 1.0]
- Default low-level stimulations (0.01) preventing muscle deactivation
- Bilateral control enabling recovery from asymmetric disturbances

**Sources:** [osim/control/osim_loco_reflex_song2019.py:1-135](), [envs/control/loco_reflex_song2019.py:1-549]()

---

# Page: Control Parameters Reference

# Control Parameters Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/fig/L2M2019.png](docs/_docs/nips2019/fig/L2M2019.png)
- [docs/_docs/nips2019/index.md](docs/_docs/nips2019/index.md)
- [envs/control/loco_reflex_song2019.py](envs/control/loco_reflex_song2019.py)
- [osim/control/osim_loco_reflex_song2019.py](osim/control/osim_loco_reflex_song2019.py)
- [osim/control/params_2D.txt](osim/control/params_2D.txt)

</details>



This page provides a comprehensive reference for the 45 (3D mode) or 37 (2D mode) control parameters used in the reflex-based locomotion controller. These parameters define gains, target angles, and velocity modulation terms that govern muscle stimulation patterns. For information about the overall controller architecture and phase state machine, see [Reflex-Based Controller (OsimReflexCtrl)](#8.1). For details on how these parameters are used to compute muscle stimulations, see [Muscle Stimulation Calculation](#8.3).

---

## Parameter Organization

The control parameters are organized into four functional categories: global locomotion parameters, joint target angles, muscle-specific control gains, and frontal plane control parameters (3D only).

```mermaid
graph TB
    subgraph "Parameter Categories"
        Global["Global Locomotion<br/>4 parameters<br/>theta_tgt, c0, cv, alpha_delta"]
        Joints["Joint Targets<br/>4 parameters<br/>knee_sw_tgt, knee_tgt<br/>knee_off_st, ankle_tgt"]
        Muscles["Muscle Control Gains<br/>28 parameters (2D/3D)<br/>PG, DG, FG for 9 muscles"]
        Frontal["Frontal Plane (3D only)<br/>9 parameters<br/>theta_tgt_f, c0_f, cv_f<br/>HAB/HAD gains"]
    end
    
    LocoCtrl["LocoCtrl.cp_keys<br/>Parameter name list"]
    ParSpace["LocoCtrl.par_space<br/>Valid ranges (min, max)"]
    CPMap["LocoCtrl.cp_map<br/>Name to index mapping"]
    
    LocoCtrl --> Global
    LocoCtrl --> Joints
    LocoCtrl --> Muscles
    LocoCtrl --> Frontal
    
    ParSpace --> Global
    ParSpace --> Joints
    ParSpace --> Muscles
    ParSpace --> Frontal
    
    CPMap --> Global
    CPMap --> Joints
    CPMap --> Muscles
    CPMap --> Frontal
    
    SetParams["set_control_params_RL()<br/>Maps normalized params<br/>to physical values"]
    
    Global --> SetParams
    Joints --> SetParams
    Muscles --> SetParams
    Frontal --> SetParams
```

**Sources:** [envs/control/loco_reflex_song2019.py:69-85](), [envs/control/loco_reflex_song2019.py:87-117](), [envs/control/loco_reflex_song2019.py:123]()

---

## Parameter Space Definition

The parameter space is defined in `LocoCtrl.par_space` as a tuple of two lists: lower bounds and upper bounds. All parameters are normalized to this range and then scaled to physical values in `set_control_params_RL()`.

| Attribute | Type | Description |
|-----------|------|-------------|
| `cp_keys` | list[str] | List of 45 parameter names (indices 0-44) |
| `par_space` | tuple[list, list] | (lower_bounds, upper_bounds) for each parameter |
| `cp_map` | dict[str, int] | Maps parameter name to index in parameter vector |
| `n_par` | int | 45 for 3D mode, 37 for 2D mode |

```mermaid
graph LR
    Params["params[45]<br/>Normalized values<br/>in par_space range"]
    
    CPMap["cp_map dictionary<br/>'HFL_3_PG': 8<br/>'GLU_3_PG': 12<br/>..."]
    
    SetRL["set_control_params_RL(s_leg, params)"]
    
    CP["cp[s_leg] dictionary<br/>Physical values<br/>Used in spinal_control_leg()"]
    
    Params --> SetRL
    CPMap --> SetRL
    SetRL --> CP
    
    CP --> HFL["HFL_3_PG: 0.0 to 3.0<br/>→ params[8] * 2.0"]
    CP --> GLU["GLU_3_PG: 0.0 to 3.0<br/>→ params[12] * 2.0"]
    CP --> C0["c0: -1.0 to 3.0<br/>→ params[1]*20°+55°"]
```

**Sources:** [envs/control/loco_reflex_song2019.py:69-85](), [envs/control/loco_reflex_song2019.py:87-117](), [envs/control/loco_reflex_song2019.py:202-269]()

---

## Global Locomotion Parameters

These four parameters control trunk posture and leg swing timing, forming the foundation of the locomotion pattern.

| Parameter | Index | Range (Normalized) | Physical Mapping | Description |
|-----------|-------|-------------------|-----------------|-------------|
| `theta_tgt` | 0 | [0.0, 6.0] | `params[0] * 10° / 180 * π` | Target trunk pitch angle (sagittal plane) |
| `c0` | 1 | [-1.0, 3.0] | `params[1] * 20° + 55°` | Base alpha target (hip-0.5*knee angle) |
| `cv` | 2 | [0.0, 5.0] | `params[2] * 2° / 180 * π` | Velocity-dependent alpha modulation |
| `alpha_delta` | 3 | [0.0, 3.0] | `params[3] * 5° / 180 * π` | Swing termination threshold |

### Usage in Brain Control

The global parameters are used in `_brain_control()` to compute leg-specific commands:

```python
# From envs/control/loco_reflex_song2019.py:313-314
alpha_tgt_global = cp[s_leg]['c0'] - cp[s_leg]['cv']*s_b['d_pos'][0]
self.brain_command[s_leg]['alpha_tgt'] = alpha_tgt_global - s_b['theta'][1]
```

The `alpha_tgt` represents the desired leg angle, dynamically adjusted based on forward velocity (`d_pos[0]`) and trunk angle (`theta[1]`).

**Sources:** [envs/control/loco_reflex_song2019.py:206-209](), [envs/control/loco_reflex_song2019.py:311-315]()

---

## Joint Target Angles

These parameters define reference angles for knee and ankle joints during different phases of gait.

| Parameter | Index | Range (Normalized) | Physical Mapping | Description |
|-----------|-------|-------------------|-----------------|-------------|
| `knee_sw_tgt` | 4 | [-2.0, 3.0] | `params[4] * 20° + 120°` | Knee flexion target during swing |
| `knee_tgt` | 5 | [-90/15, 20/15] | `params[5] * 15° + 160°` | Knee target for leg holding |
| `knee_off_st` | 6 | [-1.0, 15/10] | `params[6] * 10° + 165°` | Knee angle threshold for stance phase |
| `ankle_tgt` | 7 | [0.0, 3.0] | `params[7] * 20° + 60°` | Target ankle angle |

### Joint Angle Convention

All joint angles follow the Song & Geyer 2015 convention where angles are measured relative to π radians:

```python
# From osim/control/osim_loco_reflex_song2019.py:81-83
sensor_data[s_leg]['phi_hip'] = obs_dict[s_leg]['joint']['hip'] + np.pi
sensor_data[s_leg]['phi_knee'] = obs_dict[s_leg]['joint']['knee'] + np.pi
sensor_data[s_leg]['phi_ankle'] = obs_dict[s_leg]['joint']['ankle'] + .5*np.pi
```

**Sources:** [envs/control/loco_reflex_song2019.py:210-213](), [osim/control/osim_loco_reflex_song2019.py:81-84]()

---

## Muscle Control Gains

Each muscle has multiple control gains that determine its response to sensory feedback. Gains are categorized as:
- **PG (Proportional Gain)**: Response to position error
- **DG (Derivative Gain)**: Response to velocity error
- **FG (Force Feedback Gain)**: Response to muscle force

```mermaid
graph TB
    subgraph "Hip Flexor (HFL)"
        HFL_3["HFL_3_PG/DG<br/>Trunk balance<br/>during stance"]
        HFL_6["HFL_6_PG/DG<br/>Leg swing<br/>initiation"]
        HFL_10["HFL_10_PG<br/>Leg retraction<br/>during swing"]
    end
    
    subgraph "Gluteus (GLU)"
        GLU_3["GLU_3_PG/DG<br/>Trunk balance<br/>during stance"]
        GLU_6["GLU_6_PG/DG<br/>Leg retraction<br/>initiation"]
        GLU_10["GLU_10_PG<br/>Hip extension<br/>during swing"]
    end
    
    subgraph "Hamstring (HAM)"
        HAM_3["HAM_3_GLU<br/>Co-activation<br/>with GLU"]
        HAM_9["HAM_9_PG<br/>Swing leg<br/>deceleration"]
    end
    
    subgraph "Rectus Femoris (RF)"
        RF_1["RF_1_FG<br/>Force feedback<br/>during stance"]
        RF_8["RF_8_DG_knee<br/>Knee velocity<br/>damping"]
    end
    
    subgraph "Vastus (VAS)"
        VAS_1["VAS_1_FG<br/>Force feedback<br/>during stance"]
        VAS_2["VAS_2_PG<br/>Knee extension<br/>during stance"]
        VAS_10["VAS_10_PG<br/>Knee locking<br/>during swing"]
    end
```

### HFL (Hip Flexor / Iliopsoas)

| Parameter | Index | Range | Physical Mapping | Reflex Pathway |
|-----------|-------|-------|-----------------|----------------|
| `HFL_3_PG` | 8 | [0.0, 3.0] | `params[8] * 2.0` | Trunk pitch stabilization |
| `HFL_3_DG` | 9 | [0.0, 3.0] | `params[9] * 1.0` | Trunk pitch velocity damping |
| `HFL_6_PG` | 10 | [0.0, 3.0] | `params[10] * 1.0` | Alpha position feedback |
| `HFL_6_DG` | 11 | [0.0, 3.0] | `params[11] * 0.1` | Alpha velocity feedback |
| `HFL_10_PG` | 12 | [0.0, 3.0] | `params[12] * 1.0` | Hip angle correction |

**Sources:** [envs/control/loco_reflex_song2019.py:215-219](), [envs/control/loco_reflex_song2019.py:459-470]()

### GLU (Gluteus Maximus)

| Parameter | Index | Range | Physical Mapping | Reflex Pathway |
|-----------|-------|-------|-----------------|----------------|
| `GLU_3_PG` | 13 | [0.0, 3.0] | `params[13] * 2.0` | Trunk pitch stabilization |
| `GLU_3_DG` | 14 | [0.0, 3.0] | `params[14] * 0.5` | Trunk pitch velocity damping |
| `GLU_6_PG` | 15 | [0.0, 3.0] | `params[15] * 1.0` | Leg retraction feedback |
| `GLU_6_DG` | 16 | [0.0, 3.0] | `params[16] * 0.1` | Leg retraction velocity |
| `GLU_10_PG` | 17 | [0.0, 3.0] | `params[17] * 0.5` | Hip extension holding |

**Sources:** [envs/control/loco_reflex_song2019.py:221-225](), [envs/control/loco_reflex_song2019.py:472-483]()

### HAM (Hamstrings)

| Parameter | Index | Range | Physical Mapping | Reflex Pathway |
|-----------|-------|-------|-----------------|----------------|
| `HAM_3_GLU` | 18 | [0.0, 3.0] | `params[18] * 1.0` | Co-contraction with GLU |
| `HAM_9_PG` | 19 | [0.0, 3.0] | `params[19] * 2.0` | Swing leg deceleration |

**Sources:** [envs/control/loco_reflex_song2019.py:227-228](), [envs/control/loco_reflex_song2019.py:485-489]()

### RF (Rectus Femoris)

| Parameter | Index | Range | Physical Mapping | Reflex Pathway |
|-----------|-------|-------|-----------------|----------------|
| `RF_1_FG` | 20 | [0.0, 3.0] | `params[20] * 0.3` | Positive force feedback |
| `RF_8_DG_knee` | 21 | [0.0, 3.0] | `params[21] * 0.1` | Knee velocity damping |

**Sources:** [envs/control/loco_reflex_song2019.py:230-231](), [envs/control/loco_reflex_song2019.py:491-497]()

### VAS (Vastus)

| Parameter | Index | Range | Physical Mapping | Reflex Pathway |
|-----------|-------|-------|-----------------|----------------|
| `VAS_1_FG` | 22 | [0.0, 3.0] | `params[22] * 1.0` | Positive force feedback |
| `VAS_2_PG` | 23 | [0.0, 3.0] | `params[23] * 2.0` | Knee extension in stance |
| `VAS_10_PG` | 24 | [0.0, 3.0] | `params[24] * 0.3` | Knee locking in swing |

**Sources:** [envs/control/loco_reflex_song2019.py:233-235](), [envs/control/loco_reflex_song2019.py:499-508]()

### BFSH (Biceps Femoris Short Head)

| Parameter | Index | Range | Physical Mapping | Reflex Pathway |
|-----------|-------|-------|-----------------|----------------|
| `BFSH_2_PG` | 25 | [0.0, 3.0] | `params[25] * 2.0` | Knee flexion in stance |
| `BFSH_7_DG_alpha` | 26 | [0.0, 3.0] | `params[26] * 0.2` | Leg velocity damping |
| `BFSH_7_PG` | 27 | [0.0, 3.0] | `params[27] * 2.0` | Knee flexion in swing |
| `BFSH_8_DG` | 28 | [0.0, 3.0] | `params[28] * 1.0` | Knee velocity feedback |
| `BFSH_8_PG` | 29 | [0.0, 3.0] | `params[29] * 1.0` | Alpha position feedback |
| `BFSH_9_G_HAM` | 30 | [0.0, 3.0] | `params[30] * 2.0` | HAM signal amplification |
| `BFSH_9_HAM0` | 31 | [0.0, 3.0] | `params[31] * 0.3` | HAM signal threshold |
| `BFSH_10_PG` | 32 | [0.0, 3.0] | `params[32] * 2.0` | Knee holding in swing |

**Sources:** [envs/control/loco_reflex_song2019.py:237-244](), [envs/control/loco_reflex_song2019.py:510-527]()

### GAS (Gastrocnemius)

| Parameter | Index | Range | Physical Mapping | Reflex Pathway |
|-----------|-------|-------|-----------------|----------------|
| `GAS_2_FG` | 33 | [0.0, 3.0] | `params[33] * 1.2` | Positive force feedback |

**Sources:** [envs/control/loco_reflex_song2019.py:246](), [envs/control/loco_reflex_song2019.py:529-532]()

### SOL (Soleus)

| Parameter | Index | Range | Physical Mapping | Reflex Pathway |
|-----------|-------|-------|-----------------|----------------|
| `SOL_1_FG` | 34 | [0.0, 3.0] | `params[34] * 1.2` | Positive force feedback |

**Sources:** [envs/control/loco_reflex_song2019.py:248](), [envs/control/loco_reflex_song2019.py:533-536]()

### TA (Tibialis Anterior)

| Parameter | Index | Range | Physical Mapping | Reflex Pathway |
|-----------|-------|-------|-----------------|----------------|
| `TA_5_PG` | 35 | [0.0, 3.0] | `params[35] * 2.0` | Ankle position feedback |
| `TA_5_G_SOL` | 36 | [0.0, 3.0] | `params[36] * 0.5` | SOL inhibition during stance |

**Sources:** [envs/control/loco_reflex_song2019.py:250-251](), [envs/control/loco_reflex_song2019.py:538-544]()

---

## Frontal Plane Parameters (3D Only)

In 3D mode, nine additional parameters control frontal plane balance and hip abduction/adduction.

| Parameter | Index | Range | Physical Mapping | Description |
|-----------|-------|-------|-----------------|-------------|
| `theta_tgt_f` | 37 | [0.0, 2.0] | `params[37] * 5.0° / 180 * π` | Target trunk roll angle |
| `c0_f` | 38 | [0.0, 3.0] | `params[38] * 20° + 60°` | Base frontal alpha target |
| `cv_f` | 39 | [0.0, 5.0] | `params[39] * 10° / 180 * π` | Lateral velocity modulation |
| `HAB_3_PG` | 40 | [0.0, 3.0] | `params[40] * 10.0` | Hip abductor trunk stabilization |
| `HAB_3_DG` | 41 | [0.0, 3.0] | `params[41] * 1.0` | Hip abductor velocity damping |
| `HAB_6_PG` | 42 | [0.0, 3.0] | `params[42] * 2.0` | Hip abductor swing feedback |
| `HAD_3_PG` | 43 | [0.0, 3.0] | `params[43] * 2.0` | Hip adductor trunk stabilization |
| `HAD_3_DG` | 44 | [0.0, 3.0] | `params[44] * 0.3` | Hip adductor velocity damping |
| `HAD_6_PG` | 45 | [0.0, 3.0] | `params[45] * 2.0` | Hip adductor swing feedback |

### 2D vs 3D Mode Differences

```mermaid
graph TB
    Mode["Control Mode"]
    
    Mode --> 2D["2D Mode<br/>control_dimension=2"]
    Mode --> 3D["3D Mode<br/>control_dimension=3"]
    
    2D --> N2D["n_par = 37<br/>Parameters 0-36 only"]
    2D --> PS2D["par_space trimmed<br/>to 37 parameters"]
    2D --> HAB2D["HAB/HAD stimulation<br/>set to constant 0.1"]
    
    3D --> N3D["n_par = 45<br/>All 46 parameters<br/>(indices 0-45)"]
    3D --> PS3D["Full par_space<br/>with frontal params"]
    3D --> HAB3D["HAB/HAD computed<br/>from frontal reflexes"]
    
    N2D --> Check["if self.control_dimension == 2:<br/>    self.n_par = 37<br/>    self.par_space = ...[0:37]"]
    N3D --> Check
```

In 2D mode, the hip abductor/adductor muscles receive fixed minimal stimulation:

```python
# From osim/control/osim_loco_reflex_song2019.py:126-132
Fmax_ABD = 4460.290481
Fmax_ADD = 3931.8

stim.insert(0, .1)
stim.insert(1, .1*Fmax_ADD/Fmax_ABD)  # Scale by force ratio
stim.insert(11, .1)
stim.insert(12, .1*Fmax_ADD/Fmax_ABD)
```

**Sources:** [envs/control/loco_reflex_song2019.py:253-264](), [envs/control/loco_reflex_song2019.py:148-150](), [osim/control/osim_loco_reflex_song2019.py:126-133]()

---

## Parameter Loading and Optimization

### Loading Pre-Optimized Parameters

Pre-optimized parameter sets are stored as text files with one value per line:

```mermaid
graph LR
    File["params_2D.txt<br/>37 float values<br/>one per line"]
    
    Load["np.loadtxt()<br/>or file.readlines()"]
    
    Params["params array<br/>shape: (37,) or (45,)"]
    
    SetParams["ctrl.set_control_params(params)"]
    
    CP["self.cp dictionary<br/>Scaled physical values"]
    
    File --> Load
    Load --> Params
    Params --> SetParams
    SetParams --> CP
```

Example parameter file structure:

```
# osim/control/params_2D.txt (first 10 lines)
1.119328508677988943e+00  # theta_tgt (index 0)
6.386037333655554260e-01  # c0 (index 1)
9.728362240600362254e-01  # cv (index 2)
1.877037407500071309e+00  # alpha_delta (index 3)
1.128739266136006281e+00  # knee_sw_tgt (index 4)
8.879728712476970820e-01  # knee_tgt (index 5)
7.255052500075952482e-01  # knee_off_st (index 6)
1.010198045514414833e+00  # ankle_tgt (index 7)
1.570908287469311215e+00  # HFL_3_PG (index 8)
1.327439317723148715e+00  # HFL_3_DG (index 9)
```

**Sources:** [osim/control/params_2D.txt:1-10]()

### Parameter Setting Methods

```mermaid
graph TB
    SetControl["set_control_params(params)"]
    
    CheckLen["Check params length"]
    
    Single["len(params) == n_par<br/>Same params for both legs"]
    Double["len(params) == 2*n_par<br/>Separate params per leg"]
    Error["len(params) != n_par or 2*n_par<br/>Raise Exception"]
    
    SetRL_R["set_control_params_RL('r_leg', params)"]
    SetRL_L["set_control_params_RL('l_leg', params)"]
    SetRL_R2["set_control_params_RL('r_leg', params[:n_par])"]
    SetRL_L2["set_control_params_RL('l_leg', params[n_par:])"]
    
    SetControl --> CheckLen
    CheckLen --> Single
    CheckLen --> Double
    CheckLen --> Error
    
    Single --> SetRL_R
    Single --> SetRL_L
    
    Double --> SetRL_R2
    Double --> SetRL_L2
    
    SetRL_R --> CPR["self.cp['r_leg']<br/>Physical values"]
    SetRL_L --> CPL["self.cp['l_leg']<br/>Physical values"]
    SetRL_R2 --> CPR
    SetRL_L2 --> CPL
```

The `set_control_params()` method accepts either:
- **Symmetric mode**: Single parameter vector of length 37 or 45, applied to both legs
- **Asymmetric mode**: Double-length parameter vector (74 or 90), with separate parameters for right and left legs

**Sources:** [envs/control/loco_reflex_song2019.py:191-199](), [envs/control/loco_reflex_song2019.py:202-269]()

---

## Usage Example

Here is a complete example of setting up and using control parameters:

```python
from osim.control.osim_loco_reflex_song2019 import OsimReflexCtrl
import numpy as np

# Initialize controller in 3D mode
ctrl = OsimReflexCtrl(dt=0.01, mode='3D')

# Access parameter space
print(f"Number of parameters: {ctrl.n_par}")  # 45
print(f"Parameter names: {ctrl.cp_map.keys()}")
print(f"Valid range for HFL_3_PG: {ctrl.par_space[0][8]} to {ctrl.par_space[1][8]}")

# Load pre-optimized parameters
params = np.loadtxt('osim/control/params_2D.txt')  # For 2D mode

# Or initialize with random parameters in valid range
params = np.random.uniform(
    low=ctrl.par_space[0],
    high=ctrl.par_space[1],
    size=ctrl.n_par
)

# Set parameters (same for both legs)
ctrl.set_control_params(params)

# Or set asymmetric parameters
params_both_legs = np.concatenate([params_right, params_left])
ctrl.set_control_params(params_both_legs)

# Access specific parameter value after scaling
# This requires accessing the underlying LocoCtrl
print(f"Physical HFL_3_PG value: {ctrl.ctrl.cp['r_leg']['HFL_3_PG']}")
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:15-28](), [envs/control/loco_reflex_song2019.py:191-199]()

---

## Parameter Optimization Integration

For information on optimizing these parameters using evolutionary strategies, see [CMA-ES Parameter Optimization](#8.5). The parameter space bounds defined here are used by CMA-ES to constrain the search space and ensure physiologically plausible values.

**Sources:** [envs/control/loco_reflex_song2019.py:87-117]()

---

# Page: Muscle Stimulation Calculation

# Muscle Stimulation Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/fig/L2M2019.png](docs/_docs/nips2019/fig/L2M2019.png)
- [docs/_docs/nips2019/index.md](docs/_docs/nips2019/index.md)
- [envs/control/loco_reflex_song2019.py](envs/control/loco_reflex_song2019.py)
- [osim/control/osim_loco_reflex_song2019.py](osim/control/osim_loco_reflex_song2019.py)
- [osim/control/params_2D.txt](osim/control/params_2D.txt)

</details>



## Purpose and Scope

This page documents how the `spinal_control_leg` method in the `LocoCtrl` class computes muscle stimulation values for the reflex-based controller. It explains the multi-pathway reflex architecture where each muscle receives input from multiple sensory feedback loops, gated by control phases and modulated by control parameters.

For information about the control parameters that modulate these reflexes, see [Control Parameters Reference](#8.2). For the overall reflex controller architecture and phase state machines, see [Reflex-Based Controller (OsimReflexCtrl)](#8.1).

---

## Overview

The `spinal_control_leg` method at [envs/control/loco_reflex_song2019.py:403-549]() implements physiologically-inspired reflex circuits based on Song & Geyer (2015). Each of the 11 muscles (9 in 2D mode) receives stimulation from multiple **reflex pathways** that provide feedback from different sensors:

- **Positive force feedback (pathway 1)**: Muscle force sensors
- **Proportional-derivative feedback (pathways 2-3)**: Joint angles and angular velocities  
- **Ankle angle feedback (pathway 5)**: Ankle position
- **Leg positioning feedback (pathways 6-10)**: Hip-knee coordination, swing leg control

Each pathway is **gated** by control phases (stance, swing, and sub-phases) and **modulated** by control parameters (proportional gains, derivative gains, force gains). The final stimulation for each muscle is the sum of contributions from all its active pathways, clipped to [0.01, 1.0].

**Sources:** [envs/control/loco_reflex_song2019.py:1-549]()

---

## Stimulation Calculation Architecture

The following diagram shows how `spinal_control_leg` computes stimulations by combining control phases, sensor data, brain commands, and control parameters through multiple reflex pathways for each muscle.

```mermaid
graph TB
    subgraph "Inputs"
        SensorData["sensor_data[s_leg]<br/>• Joint angles/velocities<br/>• Muscle forces<br/>• Ground contact<br/>• Load forces"]
        BrainCmd["brain_command[s_leg]<br/>• Target angles<br/>• swing_init flag"]
        ControlPhase["spinal_control_phase[s_leg]<br/>• ph_st, ph_st_csw<br/>• ph_st_sw0, ph_st_st<br/>• ph_sw, ph_sw_flex_k<br/>• ph_sw_hold_k<br/>• ph_sw_stop_l<br/>• ph_sw_hold_l"]
        ControlParams["cp[s_leg]<br/>• PG gains<br/>• DG gains<br/>• FG gains<br/>• Target offsets"]
    end
    
    subgraph "spinal_control_leg Method"
        PathCalc["Pathway Calculations<br/>For each muscle:<br/>S_MUSCLE_N = phase_gate * max(..., 0)"]
    end
    
    subgraph "Outputs: stim Dictionary"
        HAB["stim['HAB']<br/>3D only"]
        HAD["stim['HAD']<br/>3D only"]
        HFL["stim['HFL']<br/>pre_stim + S_3 + S_6 + S_10"]
        GLU["stim['GLU']<br/>pre_stim + S_3 + S_6 + S_10"]
        HAM["stim['HAM']<br/>pre_stim + S_3 + S_9"]
        RF["stim['RF']<br/>pre_stim + S_1 + S_8"]
        VAS["stim['VAS']<br/>pre_stim + S_1 + S_2 + S_10"]
        BFSH["stim['BFSH']<br/>pre_stim + S_2 + S_7 + S_8 + S_9 + S_10"]
        GAS["stim['GAS']<br/>pre_stim + S_2"]
        SOL["stim['SOL']<br/>pre_stim + S_1"]
        TA["stim['TA']<br/>pre_stim + S_5 + S_5_st"]
    end
    
    SensorData --> PathCalc
    BrainCmd --> PathCalc
    ControlPhase --> PathCalc
    ControlParams --> PathCalc
    
    PathCalc --> HAB
    PathCalc --> HAD
    PathCalc --> HFL
    PathCalc --> GLU
    PathCalc --> HAM
    PathCalc --> RF
    PathCalc --> VAS
    PathCalc --> BFSH
    PathCalc --> GAS
    PathCalc --> SOL
    PathCalc --> TA
```

**Sources:** [envs/control/loco_reflex_song2019.py:403-549]()

---

## Muscle Stimulation Formula Structure

Each muscle's stimulation follows this general pattern:

```
stim[MUSCLE] = pre_stim + S_MUSCLE_pathway1 + S_MUSCLE_pathway2 + ...
stim[MUSCLE] = clip(stim[MUSCLE], 0.01, 1.0)
```

Where:
- `pre_stim = 0.01` - baseline stimulation at [envs/control/loco_reflex_song2019.py:435]()
- Each `S_MUSCLE_N` represents a reflex pathway contribution
- Final value is clipped to valid range [0.01, 1.0] at [envs/control/loco_reflex_song2019.py:546-547]()

### Pathway Calculation Pattern

Individual pathways follow this structure:

```
S_MUSCLE_N = phase_gate * max(
    gain_P * (sensor - target) + gain_D * sensor_derivative,
    0
)
```

The `max(..., 0)` ensures unidirectional reflexes (excitatory only). Inhibitory reflexes are implemented by negating the stimulation term.

**Sources:** [envs/control/loco_reflex_song2019.py:435-547]()

---

## Control Phase Gating

Control phases act as binary gates that enable/disable specific reflex pathways. The following table shows which phases gate which pathways:

| Phase Variable | Meaning | Active Pathways |
|----------------|---------|-----------------|
| `ph_st` | Leg in stance | GAS pathway 2, SOL pathway 1, TA inhibition |
| `ph_st_st` | Stance, no swing initiation | RF pathway 1, VAS pathways 1+2, BFSH pathway 2 |
| `ph_st_sw0` | Stance, swing initiated | RF pathway 1 (partial), VAS pathways 1+2 (partial), BFSH pathway 2 (partial), Pathways 6 for HFL/GLU/HAB/HAD |
| `ph_st_csw` | Stance, contra-leg swinging | Body balance pathways 3 |
| `ph_st_ipsi` | Leg load feedback | `ph_st * load_ipsi` for pathways 3 |
| `ph_sw` | Leg in swing | Pathways 6 for HFL/GLU/HAB/HAD |
| `ph_sw_flex_k` | Swing, flexing knee | BFSH pathway 7 |
| `ph_sw_hold_k` | Swing, holding knee | RF pathway 8, BFSH pathway 8 |
| `ph_sw_stop_l` | Swing, stopping leg | HAM pathway 9 |
| `ph_sw_hold_l` | Swing, holding leg position | Pathways 10 for HFL/GLU/VAS/BFSH |

These phases are updated by `_update_spinal_control_phase` at [envs/control/loco_reflex_song2019.py:342-400]() based on ground contact and brain commands.

**Sources:** [envs/control/loco_reflex_song2019.py:342-400](), [envs/control/loco_reflex_song2019.py:403-549]()

---

## Detailed Muscle Stimulation Formulas

### Hip Abductor (HAB) - 3D Only

```
S_HAB_3 = ph_st * load_ipsi * max(
    -HAB_3_PG * (theta_f - theta_tgt_f) - HAB_3_DG * dtheta_f,
    0
)

S_HAB_6 = (ph_st_sw0 * load_contra + ph_sw) * max(
    HAB_6_PG * (alpha_f - alpha_tgt_f),
    0
)

stim['HAB'] = S_HAB_3 + S_HAB_6
```

- **Pathway 3**: Stance phase body balance in frontal plane (proportional + derivative feedback on trunk roll)
- **Pathway 6**: Swing initiation and swing phase leg positioning in frontal plane

**Code:** [envs/control/loco_reflex_song2019.py:441-448]()

---

### Hip Adductor (HAD) - 3D Only

```
S_HAD_3 = ph_st * load_ipsi * max(
    HAD_3_PG * (theta_f - theta_tgt_f) + HAD_3_DG * dtheta_f,
    0
)

S_HAD_6 = (ph_st_sw0 * load_contra + ph_sw) * max(
    -HAD_6_PG * (alpha_f - alpha_tgt_f),
    0
)

stim['HAD'] = S_HAD_3 + S_HAD_6
```

- **Pathway 3**: Opposite of HAB pathway 3 for complementary frontal plane control
- **Pathway 6**: Opposite of HAB pathway 6 for complementary leg positioning

**Code:** [envs/control/loco_reflex_song2019.py:450-457]()

---

### Hip Flexor (HFL)

```
S_HFL_3 = ph_st * load_ipsi * max(
    -HFL_3_PG * (theta - theta_tgt) - HFL_3_DG * dtheta,
    0
)

S_HFL_6 = (ph_st_sw0 * load_contra + ph_sw) * max(
    HFL_6_PG * (alpha - alpha_tgt) + HFL_6_DG * dalpha,
    0
)

S_HFL_10 = ph_sw_hold_l * max(
    HFL_10_PG * (phi_hip - hip_tgt),
    0
)

stim['HFL'] = pre_stim + S_HFL_3 + S_HFL_6 + S_HFL_10
```

- **Pathway 3**: Stance phase trunk balance (sagittal plane)
- **Pathway 6**: Swing initiation and swing phase leg advancement  
- **Pathway 10**: Late swing hip positioning

**Code:** [envs/control/loco_reflex_song2019.py:459-470]()

---

### Gluteus Maximus (GLU)

```
S_GLU_3 = ph_st * load_ipsi * max(
    GLU_3_PG * (theta - theta_tgt) + GLU_3_DG * dtheta,
    0
)

S_GLU_6 = (ph_st_sw0 * load_contra + ph_sw) * max(
    -GLU_6_PG * (alpha - alpha_tgt) - GLU_6_DG * dalpha,
    0
)

S_GLU_10 = ph_sw_hold_l * max(
    -GLU_10_PG * (phi_hip - hip_tgt),
    0
)

stim['GLU'] = pre_stim + S_GLU_3 + S_GLU_6 + S_GLU_10
```

- **Pathway 3**: Opposite of HFL pathway 3 for trunk extension
- **Pathway 6**: Opposite of HFL pathway 6 for hip extension during swing initiation
- **Pathway 10**: Late swing hip extension

**Code:** [envs/control/loco_reflex_song2019.py:472-483]()

---

### Hamstrings (HAM)

```
S_HAM_3 = HAM_3_GLU * S_GLU_3

S_HAM_9 = ph_sw_stop_l * max(
    -HAM_9_PG * (alpha - (alpha_tgt + alpha_delta)),
    0
)

stim['HAM'] = pre_stim + S_HAM_3 + S_HAM_9
```

- **Pathway 3**: Co-activation with GLU pathway 3 (hip extension during stance)
- **Pathway 9**: Late swing leg deceleration

**Code:** [envs/control/loco_reflex_song2019.py:485-489]()

---

### Rectus Femoris (RF)

```
S_RF_1 = (ph_st_st + ph_st_sw0 * (1 - load_contra)) * max(
    RF_1_FG * F_RF,
    0
)

S_RF_8 = ph_sw_hold_k * max(
    -RF_8_DG_knee * dphi_knee,
    0
)

stim['RF'] = pre_stim + S_RF_1 + S_RF_8
```

- **Pathway 1**: Positive force feedback during stance (muscle length feedback)
- **Pathway 8**: Knee extension damping during mid-swing

**Code:** [envs/control/loco_reflex_song2019.py:491-497]()

---

### Vastus (VAS)

```
S_VAS_1 = (ph_st_st + ph_st_sw0 * (1 - load_contra)) * max(
    VAS_1_FG * F_VAS,
    0
)

S_VAS_2 = -(ph_st_st + ph_st_sw0 * (1 - load_contra)) * max(
    VAS_2_PG * (phi_knee - knee_off_st),
    0
)

S_VAS_10 = ph_sw_hold_l * max(
    -VAS_10_PG * (phi_knee - knee_tgt),
    0
)

stim['VAS'] = pre_stim + S_VAS_1 + S_VAS_2 + S_VAS_10
```

- **Pathway 1**: Positive force feedback (knee extensor support during stance)
- **Pathway 2**: Knee extension control during stance (note: negated for inhibition when knee too flexed)
- **Pathway 10**: Late swing knee positioning

Note: `S_VAS_2` has a negative sign, making it inhibitory when knee angle exceeds threshold.

**Code:** [envs/control/loco_reflex_song2019.py:499-508]()

---

### Biceps Femoris Short Head (BFSH)

```
S_BFSH_2 = (ph_st_st + ph_st_sw0 * (1 - load_contra)) * max(
    BFSH_2_PG * (phi_knee - knee_off_st),
    0
)

S_BFSH_7 = (ph_st_sw0 * load_contra + ph_sw_flex_k) * max(
    -BFSH_7_DG_alpha * dalpha + BFSH_7_PG * (phi_knee - knee_sw_tgt),
    0
)

S_BFSH_8 = ph_sw_hold_k * max(
    BFSH_8_DG * (dphi_knee - knee_off_st) * BFSH_8_PG * (alpha - alpha_tgt),
    0
)

S_BFSH_9 = max(
    BFSH_9_G_HAM * (S_HAM_9 - BFSH_9_HAM0),
    0
)

S_BFSH_10 = ph_sw_hold_l * max(
    BFSH_10_PG * (phi_knee - knee_tgt),
    0
)

stim['BFSH'] = pre_stim + S_BFSH_2 + S_BFSH_7 + S_BFSH_8 + S_BFSH_9 + S_BFSH_10
```

- **Pathway 2**: Knee flexion during stance when knee too extended
- **Pathway 7**: Knee flexion during early swing
- **Pathway 8**: Coordinated knee-hip control during mid-swing
- **Pathway 9**: Co-activation with HAM pathway 9 for leg deceleration
- **Pathway 10**: Late swing knee flexion

BFSH has the most reflex pathways (5) of any muscle.

**Code:** [envs/control/loco_reflex_song2019.py:510-527]()

---

### Gastrocnemius (GAS)

```
S_GAS_2 = ph_st * max(
    GAS_2_FG * F_GAS,
    0
)

stim['GAS'] = pre_stim + S_GAS_2
```

- **Pathway 2**: Positive force feedback during entire stance phase (plantarflexion support)

**Code:** [envs/control/loco_reflex_song2019.py:529-532]()

---

### Soleus (SOL)

```
S_SOL_1 = ph_st * max(
    SOL_1_FG * F_SOL,
    0
)

stim['SOL'] = pre_stim + S_SOL_1
```

- **Pathway 1**: Positive force feedback during entire stance phase (primary plantarflexor)

**Code:** [envs/control/loco_reflex_song2019.py:533-536]()

---

### Tibialis Anterior (TA)

```
S_TA_5 = max(
    TA_5_PG * (phi_ankle - ankle_tgt),
    0
)

S_TA_5_st = -ph_st * max(
    TA_5_G_SOL * S_SOL_1,
    0
)

stim['TA'] = pre_stim + S_TA_5 + S_TA_5_st
```

- **Pathway 5**: Ankle dorsiflexion (always active, no phase gating)
- **Pathway 5_st**: Inhibition during stance via reciprocal inhibition from SOL

Note: TA operates throughout the gait cycle but is inhibited during stance to allow plantarflexion.

**Code:** [envs/control/loco_reflex_song2019.py:538-544]()

---

## Reflex Pathway Type Reference

The following table categorizes the 10 numbered reflex pathways by their sensory feedback type and functional role:

| Pathway # | Feedback Type | Functional Role | Muscles Using It |
|-----------|---------------|-----------------|------------------|
| 1 | Positive force | Stance support via muscle length feedback | RF, VAS, SOL |
| 2 | Joint angle proportional | Stance knee/ankle control | VAS (inhibitory), BFSH, GAS |
| 3 | Trunk angle PD | Body balance during stance | HAB, HAD, HFL, GLU, HAM (via GLU) |
| 5 | Ankle angle | Dorsiflexion control | TA |
| 6 | Leg position PD | Swing initiation and leg advancement | HAB, HAD, HFL, GLU |
| 7 | Leg velocity + knee angle | Early swing knee flexion | BFSH |
| 8 | Knee velocity + leg position | Mid-swing coordination | RF, BFSH |
| 9 | Leg position proportional | Late swing leg deceleration | HAM, BFSH (via HAM) |
| 10 | Joint angle proportional | Late swing positioning | HFL, GLU, VAS, BFSH |

**Sources:** [envs/control/loco_reflex_song2019.py:403-549]()

---

## Computation Flow Diagram

The following diagram shows the execution order within `spinal_control_leg`:

```mermaid
graph TD
    Start["spinal_control_leg(s_leg, sensor_data)"]
    Extract["Extract sensor data<br/>s_l = sensor_data[s_leg]<br/>s_b = sensor_data['body']<br/>cp = cp[s_leg]"]
    LoadPhases["Load control phases<br/>ph_st, ph_st_csw, etc.<br/>from spinal_control_phase[s_leg]"]
    LoadCommands["Load brain commands<br/>theta_tgt, alpha_tgt, etc.<br/>from brain_command[s_leg]"]
    InitStim["Initialize stim dict<br/>pre_stim = 0.01"]
    
    Calc3D{"control_dimension == 3?"}
    CalcHAB["Calculate HAB pathways 3, 6"]
    CalcHAD["Calculate HAD pathways 3, 6"]
    
    CalcHFL["Calculate HFL pathways 3, 6, 10"]
    CalcGLU["Calculate GLU pathways 3, 6, 10"]
    CalcHAM["Calculate HAM pathways 3, 9"]
    CalcRF["Calculate RF pathways 1, 8"]
    CalcVAS["Calculate VAS pathways 1, 2, 10"]
    CalcBFSH["Calculate BFSH pathways 2, 7, 8, 9, 10"]
    CalcGAS["Calculate GAS pathway 2"]
    CalcSOL["Calculate SOL pathway 1"]
    CalcTA["Calculate TA pathways 5, 5_st"]
    
    Clip["Clip all stim values<br/>to range [0.01, 1.0]"]
    Return["Return stim dict"]
    
    Start --> Extract
    Extract --> LoadPhases
    LoadPhases --> LoadCommands
    LoadCommands --> InitStim
    InitStim --> Calc3D
    
    Calc3D -->|Yes| CalcHAB
    Calc3D -->|No| CalcHFL
    CalcHAB --> CalcHAD
    CalcHAD --> CalcHFL
    
    CalcHFL --> CalcGLU
    CalcGLU --> CalcHAM
    CalcHAM --> CalcRF
    CalcRF --> CalcVAS
    CalcVAS --> CalcBFSH
    CalcBFSH --> CalcGAS
    CalcGAS --> CalcSOL
    CalcSOL --> CalcTA
    
    CalcTA --> Clip
    Clip --> Return
```

**Sources:** [envs/control/loco_reflex_song2019.py:403-549]()

---

## Stimulation Mapping to OpenSim Muscles

After `spinal_control_leg` computes stimulations for both legs, `OsimReflexCtrl._reflexstim2stim` at [osim/control/osim_loco_reflex_song2019.py:100-134]() maps the reflex muscle names to OpenSim model muscle names and constructs the final action vector:

```python
stim = [
    self.ctrl.stim['r_leg']['HFL'],   # iliopsoas_r
    self.ctrl.stim['r_leg']['GLU'],   # glut_max_r
    self.ctrl.stim['r_leg']['HAM'],   # hamstring_r
    self.ctrl.stim['r_leg']['RF'],    # rect_fem_r
    self.ctrl.stim['r_leg']['VAS'],   # vasti_r
    self.ctrl.stim['r_leg']['BFSH'],  # bifemsh_r
    self.ctrl.stim['r_leg']['GAS'],   # gastroc_r
    self.ctrl.stim['r_leg']['SOL'],   # soleus_r
    self.ctrl.stim['r_leg']['TA'],    # tib_ant_r
    # ... left leg muscles
]
```

In 3D mode, HAB and HAD are inserted at the beginning of each leg's muscle list. In 2D mode, they are set to constant low values (0.1 and scaled 0.1) at [osim/control/osim_loco_reflex_song2019.py:126-132]().

**Sources:** [osim/control/osim_loco_reflex_song2019.py:100-134]()

---

## Sensor Data Requirements

The `spinal_control_leg` method requires the following sensor data fields (extracted by `_obs2reflexobs` at [osim/control/osim_loco_reflex_song2019.py:55-97]()):

### Body Sensors (`sensor_data['body']`)
- `theta[0]`: Trunk roll angle (around x-axis, frontal plane)
- `theta[1]`: Trunk pitch angle (around y-axis, sagittal plane)
- `d_pos[0]`: Forward velocity (local x)
- `d_pos[1]`: Lateral velocity (local y)
- `dtheta[0]`: Roll angular velocity
- `dtheta[1]`: Pitch angular velocity

### Leg Sensors (`sensor_data[s_leg]`)
- `contact_ipsi`: Binary foot contact (1 if load > 0.1)
- `contact_contra`: Binary contra-lateral foot contact
- `load_ipsi`: Vertical ground reaction force
- `load_contra`: Contra-lateral ground reaction force
- `phi_hip`, `phi_knee`, `phi_ankle`: Joint angles
- `dphi_knee`: Knee angular velocity
- `alpha`: Hip-knee coordination angle (hip - 0.5*knee)
- `dalpha`: Derivative of alpha
- `alpha_f`: Frontal plane leg angle (3D only)
- `F_RF`, `F_VAS`, `F_GAS`, `F_SOL`: Muscle forces

**Sources:** [osim/control/osim_loco_reflex_song2019.py:55-97](), [envs/control/loco_reflex_song2019.py:50-56]()

---

## Key Implementation Details

### Pre-stimulation Baseline
All muscles maintain a minimum stimulation of `pre_stim = 0.01` to ensure numerical stability and represent resting muscle tone. This is added before pathway contributions at [envs/control/loco_reflex_song2019.py:435]().

### Unidirectional Reflexes
The `max(..., 0)` operation ensures reflexes are excitatory-only (unidirectional). Inhibitory effects are achieved by:
1. Negating entire stimulation terms (e.g., `S_VAS_2`)
2. Using reciprocal inhibition between antagonist muscles (e.g., TA inhibited by SOL)

### Coordinate Conventions
- Joint angles follow Song & Geyer 2015 conventions with specific offsets (e.g., hip + π, knee + π, ankle + 0.5π) applied in `_obs2reflexobs`
- `alpha` is a composite angle representing hip-knee coordination: `alpha = hip - 0.5*knee`
- Frontal plane angles use sign conventions where positive values differ for right vs left legs

### Clipping
Final stimulation values are clipped to [0.01, 1.0] at [envs/control/loco_reflex_song2019.py:546-547]() to ensure physiologically valid activation levels and numerical stability.

**Sources:** [envs/control/loco_reflex_song2019.py:403-549](), [osim/control/osim_loco_reflex_song2019.py:55-97]()

---

# Page: DDPG Training with keras-rl

# DDPG Training with keras-rl

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_data/docs.yml](docs/_data/docs.yml)
- [docs/_docs/nips2019/controller1.md](docs/_docs/nips2019/controller1.md)
- [docs/_docs/nips2019/experimental.md](docs/_docs/nips2019/experimental.md)
- [docs/_docs/nips2019/training.md](docs/_docs/nips2019/training.md)
- [examples/train_190803_1_actor](examples/train_190803_1_actor)
- [examples/train_190803_1_critic](examples/train_190803_1_critic)
- [osim/env/arm.py](osim/env/arm.py)

</details>



**Purpose and Scope**: This document covers training Deep Deterministic Policy Gradient (DDPG) agents using the keras-rl framework to control musculoskeletal models. It explains the actor-critic architecture, training workflow, and integration with osim-rl environments. For reflex-based control approaches, see [Reflex-Based Controller](#8.1). For combining learned and model-based control, see [Hybrid Control Strategies](#8.6).

## DDPG Algorithm Overview

DDPG is an off-policy actor-critic algorithm designed for continuous action spaces. It combines:
- An actor network that learns a deterministic policy mapping observations to actions
- A critic network that learns to evaluate state-action pairs (Q-function)
- Experience replay for sample efficiency
- Target networks for stable training
- Exploration noise for action space exploration

The algorithm is well-suited for musculoskeletal control where muscle activations are continuous values in [0, 1].

**Sources**: High-level architecture diagrams

## Integration with keras-rl

The codebase uses the `keras-rl` library, which provides a high-level API for implementing reinforcement learning algorithms. The DDPG agent from keras-rl integrates seamlessly with OpenAI Gym-compatible environments.

**Installation**:
```bash
pip install keras-rl
```

The keras-rl DDPG agent requires:
- Actor model (Keras sequential or functional)
- Critic model (Keras sequential or functional)
- Memory buffer for experience replay
- Random process for exploration noise

**Sources**: [docs/_docs/nips2019/training.md:12-14]()

## Arm2DEnv: Tutorial Environment

The `Arm2DEnv` serves as the primary tutorial environment for DDPG training. It provides a simplified 2D arm control task suitable for learning the training workflow.

### Environment Specifications

| Property | Value |
|----------|-------|
| Model | 2D arm with shoulder and elbow |
| Degrees of Freedom | 2 |
| Muscles | 6 |
| Action Space | 6-dimensional (muscle activations) |
| Observation Space | 16-dimensional |
| Task | Reach randomly generated targets |
| Time Limit | 200 steps |
| Model File | `arm2dof6musc.osim` |

### Observation Space Structure

The observation vector contains:
1. Target position (x, y) - 2 values
2. Joint positions (shoulder, elbow) - 2 values
3. Joint velocities - 2 values
4. Joint accelerations - 2 values
5. Muscle activations (6 muscles) - 6 values
6. End-effector position (marker) - 2 values

Total: 16-dimensional observation space

### Reward Function

Reward is calculated as:
```
reward = 1.0 - penalty
penalty = (marker_x - target_x)² + (marker_y - target_y)²
```

The agent receives higher rewards for positioning the end-effector closer to the target. NaN penalties are replaced with penalty = 1.

**Sources**: [osim/env/arm.py:10-104]()

## Network Architectures

### Actor Network Architecture

The actor network maps observations to muscle activations. Based on the trained models, the typical architecture is:

```mermaid
graph TB
    Input["Input Layer<br/>(observation_space_size=16)"]
    Flatten["flatten_1<br/>Flatten Layer"]
    Dense1["dense_1<br/>Dense Layer"]
    Act1["activation_1<br/>(ReLU/tanh)"]
    Dense2["dense_2<br/>Dense Layer"]
    Act2["activation_2"]
    Dense3["dense_3<br/>Dense Layer"]
    Act3["activation_3"]
    Dense4["dense_4<br/>Output (num_actions=6)"]
    Act4["activation_4<br/>(sigmoid for [0,1])"]
    
    Input --> Flatten
    Flatten --> Dense1
    Dense1 --> Act1
    Act1 --> Dense2
    Dense2 --> Act2
    Act2 --> Dense3
    Dense3 --> Act3
    Act3 --> Dense4
    Dense4 --> Act4
```

The final activation is sigmoid to constrain outputs to [0, 1], matching muscle activation ranges.

**Sources**: [examples/train_190803_1_actor:1-100]()

### Critic Network Architecture

The critic network evaluates state-action pairs by taking both observations and actions as input:

```mermaid
graph TB
    ObsInput["observation_input<br/>(observation_space_size)"]
    ActInput["action_input<br/>(num_actions)"]
    Flatten["flatten_2<br/>Flatten Layer"]
    Concat["concatenate_1<br/>Merge obs and action"]
    Dense5["dense_5<br/>Dense Layer"]
    Act5["activation_5"]
    Dense6["dense_6<br/>Dense Layer"]
    Act6["activation_6"]
    Dense7["dense_7<br/>Dense Layer"]
    Act7["activation_7"]
    Dense8["dense_8<br/>Output (1 Q-value)"]
    Act8["activation_8<br/>(linear)"]
    
    ObsInput --> Flatten
    ActInput --> Concat
    Flatten --> Concat
    Concat --> Dense5
    Dense5 --> Act5
    Act5 --> Dense6
    Dense6 --> Act6
    Act6 --> Dense7
    Dense7 --> Act7
    Act7 --> Dense8
    Dense8 --> Act8
```

The critic outputs a single scalar representing the estimated Q-value for the given state-action pair.

**Sources**: [examples/train_190803_1_critic:1-100]()

## Training Workflow

### Basic Training Command

```bash
python -m examples.train_arm --train --model sample
```

This command:
1. Initializes the `Arm2DEnv` environment
2. Constructs actor and critic networks
3. Configures the DDPG agent with memory and noise
4. Trains for a default number of steps
5. Saves model weights to files

### Extended Training

For longer training runs:
```bash
python -m examples.train_arm --train --steps 100000 --model examples/model_exp
```

This trains for 100,000 steps and saves the resulting networks as:
- `examples/model_exp_actor` (HDF5 format)
- `examples/model_exp_critic` (HDF5 format)

### Testing Trained Models

```bash
python -m examples.train_arm --test --visualize --model examples/model_exp
```

This loads the trained actor and critic networks and runs the agent in the environment with visualization enabled.

**Sources**: [docs/_docs/nips2019/training.md:16-24]()

## DDPG Components

### Experience Replay Memory

The DDPG agent uses a `SequentialMemory` buffer to store past experiences `(state, action, reward, next_state)`. This allows:
- Breaking temporal correlations in training data
- Reusing samples multiple times for sample efficiency
- Stable training through mini-batch sampling

Typical memory configuration:
- Buffer size: 100,000+ transitions
- Sampling: Random uniform sampling from buffer

### Exploration Noise

DDPG uses Ornstein-Uhlenbeck (OU) process for temporally correlated exploration noise:
- Adds noise to actions during training
- Mean-reverting process for smooth exploration
- Gradually decays noise over training for exploitation

The OU process parameters include:
- `theta`: Mean reversion rate
- `sigma`: Volatility/noise scale
- Noise is added to actor outputs during training only

### Target Networks

Both actor and critic maintain slowly-updating target networks:
- Target networks stabilize training by providing consistent targets
- Soft updates: target weights gradually track main network weights
- Update parameter `tau` controls the rate (typically 0.001)

**Sources**: High-level architecture diagrams

## DDPG Training Pipeline

```mermaid
graph TB
    subgraph "Environment"
        Env["Arm2DEnv<br/>or L2M2019Env"]
    end
    
    subgraph "DDPG Agent"
        Actor["Actor Network<br/>(deterministic policy)"]
        Critic["Critic Network<br/>(Q-function)"]
        Memory["SequentialMemory<br/>(experience replay)"]
        Noise["OrnsteinUhlenbeckProcess<br/>(exploration)"]
    end
    
    subgraph "Training Step"
        GetObs["Get Observation"]
        GenAction["Generate Action"]
        AddNoise["Add Exploration Noise"]
        Execute["Execute in Environment"]
        Store["Store Transition"]
        Sample["Sample Mini-batch"]
        UpdateCritic["Update Critic"]
        UpdateActor["Update Actor"]
        UpdateTargets["Soft Update Targets"]
    end
    
    Env --> GetObs
    GetObs --> Actor
    Actor --> GenAction
    GenAction --> AddNoise
    Noise --> AddNoise
    AddNoise --> Execute
    Execute --> Env
    Execute --> Store
    Store --> Memory
    Memory --> Sample
    Sample --> UpdateCritic
    Sample --> UpdateActor
    Critic --> UpdateCritic
    Actor --> UpdateActor
    UpdateCritic --> UpdateTargets
    UpdateActor --> UpdateTargets
```

**Training Steps**:
1. Actor generates action from current observation
2. Exploration noise is added to action
3. Action is executed in environment
4. Transition `(s, a, r, s')` stored in replay memory
5. Mini-batch sampled from memory
6. Critic trained to minimize TD error
7. Actor trained to maximize Q-values
8. Target networks soft-updated

**Sources**: [docs/_docs/nips2019/training.md:1-25](), High-level architecture diagrams

## Model Persistence

### Saved Model Format

Trained models are saved in HDF5 format compatible with Keras:
- Actor: `{model_name}_actor` file
- Critic: `{model_name}_critic` file

The HDF5 files contain:
- Layer architecture definitions (layer names, types, configurations)
- Layer weights and biases (as datasets)
- Optimizer state
- Backend information (e.g., "tensorflow" version "2.2.4")

### Model Structure in HDF5

**Actor layers** (from trained example):
- `flatten_1`: Input flattening
- `dense_1`, `activation_1`: First hidden layer
- `dense_2`, `activation_2`: Second hidden layer
- `dense_3`, `activation_3`: Third hidden layer
- `dense_4`, `activation_4`: Output layer (muscle activations)

**Critic layers** (from trained example):
- `observation_input`: Observation input branch
- `action_input`: Action input branch
- `flatten_2`: Flatten observations
- `concatenate_1`: Merge observation and action
- `dense_5` through `dense_8` with `activation_5` through `activation_8`: Hidden layers
- Final output: Single Q-value

**Sources**: [examples/train_190803_1_actor:1-100](), [examples/train_190803_1_critic:1-100]()

## Extending to Complex Environments

### Training for L2M2019Env

While the basic tutorial uses `Arm2DEnv`, the same DDPG approach can be applied to the more complex `L2M2019Env`:

| Aspect | Arm2DEnv | L2M2019Env |
|--------|----------|------------|
| Observation dimensions | 16 | 97-339 |
| Action dimensions | 6 | 22 |
| Episode length | 200 steps | 1000 steps |
| Task | 2D reaching | 3D locomotion with navigation |
| Model complexity | 2 DOF, 6 muscles | 8 DOF, 22 muscles |

**Required adjustments**:
- Larger network architectures for higher-dimensional spaces
- Longer training time (millions of steps)
- More memory capacity (larger replay buffer)
- Potentially different hyperparameters (learning rates, batch size)

### Arm2DVecEnv: NaN Handling

The codebase provides `Arm2DVecEnv`, a variant that handles numerical instabilities during training:

**NaN handling logic**:
```python
# In reset():
if np.isnan(obs).any():
    obs = np.nan_to_num(obs)
    
# In step():
if np.isnan(action).any():
    action = np.nan_to_num(action)
    
if np.isnan(obs).any():
    obs = np.nan_to_num(obs)
    done = True
    reward = -10  # Penalty for numerical instability
```

This is useful for learning-based approaches that may produce invalid actions during early training phases.

**Sources**: [osim/env/arm.py:106-120]()

## Integration with Experimental Data

DDPG training can be bootstrapped using experimental motion data. The repository provides access to:

### Available Datasets

| Dataset | Task | Source | Content |
|---------|------|--------|---------|
| Schwartz 2008 | Walking at various speeds | [Joint angles](https://s3.amazonaws.com/osim-rl/data/schwartz2008data/joint_angles.txt), [EMG](https://s3.amazonaws.com/osim-rl/data/schwartz2008data/emg.txt) | Very slow to very fast walking |
| Hamner 2013 | Running | [SimTK project](https://simtk.org/projects/nmbl_running) | Multiple running speeds |
| John 2013 | Perturbed walking | [SimTK project](https://simtk.org/projects/muscleprops) | Normal and disturbed gait |

### Using Data for Pre-training

Experimental data can be used to:
1. **Supervised pre-training**: Train actor to imitate recorded joint angles or muscle activations
2. **Reward shaping**: Add bonus rewards for movements matching natural patterns
3. **Demonstration replay**: Seed replay buffer with expert trajectories
4. **Reference trajectories**: Use as targets in tracking objectives

**Sources**: [docs/_docs/nips2019/experimental.md:1-46]()

## Comparison: Control Approaches

```mermaid
graph TB
    subgraph "Approaches"
        DDPG["DDPG<br/>(keras-rl)"]
        Reflex["OsimReflexCtrl<br/>(Song & Geyer 2015)"]
        CMAES["CMA-ES<br/>(Parameter Optimization)"]
        Hybrid["Hybrid Approaches<br/>(Imitation/Hierarchical)"]
    end
    
    subgraph "Pros and Cons"
        DDPGChar["Pros: End-to-end learning,<br/>no manual design<br/>Cons: Sample inefficient,<br/>black box"]
        ReflexChar["Pros: Interpretable,<br/>sample efficient<br/>Cons: Manual tuning,<br/>limited flexibility"]
        CMAESChar["Pros: No gradients,<br/>works with reflex<br/>Cons: Slow,<br/>low-dimensional only"]
        HybridChar["Pros: Combines strengths,<br/>transfer learning<br/>Cons: More complex,<br/>requires both systems"]
    end
    
    DDPG --> DDPGChar
    Reflex --> ReflexChar
    CMAES --> CMAESChar
    Hybrid --> HybridChar
```

**When to use DDPG**:
- Learning policies from scratch
- Complex tasks without clear biomechanical structure
- When sample efficiency is not critical
- Environments with high-fidelity simulation

**When to use reflex controllers** (see [Reflex-Based Controller](#8.1)):
- Interpretable, physiologically-plausible control
- Sample-efficient learning
- When expert biomechanical knowledge is available

**When to combine** (see [Hybrid Control Strategies](#8.6)):
- Use reflex controller for demonstration/imitation
- Use DDPG to fine-tune or extend capabilities
- Hierarchical control with reflex as low-level policy

**Sources**: [docs/_docs/nips2019/controller1.md:1-27](), High-level architecture diagrams

## Code Organization

```mermaid
graph TB
    subgraph "Entry Points"
        TrainArm["examples.train_arm<br/>(training script)"]
        SimArm["examples.arm2d<br/>(environment test)"]
    end
    
    subgraph "Environments"
        Arm2DEnv["osim.env.arm.Arm2DEnv"]
        Arm2DVecEnv["osim.env.arm.Arm2DVecEnv"]
        OsimEnv["osim.env.osim.OsimEnv"]
    end
    
    subgraph "External Dependencies"
        KerasRL["keras-rl.agents.DDPGAgent"]
        KerasModels["keras.models"]
        OpenSimAPI["opensim API"]
    end
    
    subgraph "Model Files"
        ActorHDF5["model_name_actor<br/>(HDF5)"]
        CriticHDF5["model_name_critic<br/>(HDF5)"]
        OsimModel["arm2dof6musc.osim"]
    end
    
    TrainArm --> Arm2DEnv
    TrainArm --> KerasRL
    TrainArm --> KerasModels
    TrainArm --> ActorHDF5
    TrainArm --> CriticHDF5
    
    SimArm --> Arm2DEnv
    
    Arm2DEnv --> OsimEnv
    Arm2DVecEnv --> Arm2DEnv
    
    OsimEnv --> OpenSimAPI
    OsimEnv --> OsimModel
    
    KerasRL --> KerasModels
```

**Key modules**:
- `examples.train_arm`: Training script with CLI arguments
- `osim.env.arm`: Contains `Arm2DEnv` and `Arm2DVecEnv`
- `osim.env.osim`: Base `OsimEnv` class
- `keras-rl`: External library providing `DDPGAgent`
- `keras`: Neural network framework (backend: TensorFlow)

**Sources**: [osim/env/arm.py:1-120](), [docs/_docs/nips2019/training.md:1-25]()

## Best Practices

### Hyperparameter Guidelines

Key hyperparameters to tune:

| Parameter | Typical Range | Description |
|-----------|---------------|-------------|
| Actor learning rate | 10⁻⁴ to 10⁻³ | Step size for actor updates |
| Critic learning rate | 10⁻⁴ to 10⁻³ | Step size for critic updates |
| Discount factor (γ) | 0.95 to 0.99 | Future reward weight |
| Batch size | 32 to 128 | Mini-batch size for updates |
| Memory size | 100k to 1M | Replay buffer capacity |
| Target update (τ) | 0.001 to 0.01 | Soft update rate for targets |
| OU theta | 0.15 | Noise mean reversion |
| OU sigma | 0.2 to 0.3 | Noise volatility |

### Training Tips

1. **Start simple**: Train on `Arm2DEnv` before complex environments
2. **Monitor learning**: Track episode rewards and Q-values
3. **Use NaN handling**: Employ `Arm2DVecEnv` for robustness during early training
4. **Save checkpoints**: Periodically save models during training
5. **Curriculum learning**: Gradually increase task difficulty
6. **Pre-train with data**: Bootstrap using experimental kinematics (see [Experimental Data Integration](#integration-with-experimental-data))

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| NaN values in observations/actions | Numerical instability in physics simulation | Use `Arm2DVecEnv`, clip gradients, reduce learning rate |
| No learning progress | Poor hyperparameters or insufficient exploration | Reduce learning rates, increase memory size, check noise parameters |
| Unstable training | High variance in Q-value estimates | Increase batch size, ensure target networks are updating, reduce learning rate |
| Slow convergence | Insufficient exploration or poor initialization | Increase exploration noise, extend training duration, try pre-training |

**Sources**: [osim/env/arm.py:106-120](), [docs/_docs/nips2019/training.md:1-25]()

## Summary

DDPG training with keras-rl provides an end-to-end learning approach for musculoskeletal control:

1. **Environment**: `Arm2DEnv` for tutorials, scalable to `L2M2019Env`
2. **Architecture**: Actor-critic with continuous action outputs (sigmoid activation for muscle range)
3. **Training**: Off-policy learning with experience replay and target networks
4. **Tools**: keras-rl integration for simplified implementation
5. **Extensions**: Bootstrap with experimental data, combine with reflex controllers

**Command quick reference**:
- Test environment: `python -m examples.arm2d`
- Train: `python -m examples.train_arm --train --model mymodel`
- Test trained model: `python -m examples.train_arm --test --visualize --model mymodel`

For optimization-based parameter tuning of model-based controllers, see [CMA-ES Parameter Optimization](#8.5). For combining DDPG with reflex-based control, see [Hybrid Control Strategies](#8.6).

**Sources**: [docs/_docs/nips2019/training.md:1-25](), [osim/env/arm.py:1-120](), [examples/train_190803_1_actor:1-100](), [examples/train_190803_1_critic:1-100]()

---

# Page: CMA-ES Parameter Optimization

# CMA-ES Parameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTE_NeurIPS2019_reward.txt](NOTE_NeurIPS2019_reward.txt)
- [cmaes/__init__.py](cmaes/__init__.py)
- [cmaes/optim_L2M2019Ctrl_2D.py](cmaes/optim_L2M2019Ctrl_2D.py)
- [cmaes/optim_par_L2M2019Ctrl.py](cmaes/optim_par_L2M2019Ctrl.py)
- [cmaes/optim_par_L2M2019Ctrl_2D.py](cmaes/optim_par_L2M2019Ctrl_2D.py)
- [cmaes/plot_cma.py](cmaes/plot_cma.py)
- [cmaes/solver.py](cmaes/solver.py)
- [cmaes/solver_cma.py](cmaes/solver_cma.py)
- [cmaes/test_problems.py](cmaes/test_problems.py)
- [cmaes/utils.py](cmaes/utils.py)

</details>



This page documents the CMA-ES (Covariance Matrix Adaptation Evolution Strategy) optimization system for tuning reflex controller parameters in the osim-rl repository. CMA-ES is a population-based evolutionary algorithm used to optimize the 45 (3D) or 37 (2D) control parameters of `OsimReflexCtrl` by running parallel simulations and iteratively improving parameter sets based on cumulative reward.

For details on the reflex controller being optimized, see [Reflex-Based Controller (OsimReflexCtrl)](#8.1). For the parameter definitions and ranges, see [Control Parameters Reference](#8.2). For learning-based approaches, see [DDPG Training with keras-rl](#8.4).

---

## Purpose and Scope

The CMA-ES optimization system provides a black-box optimization approach for finding high-performing parameter sets for the `OsimReflexCtrl` controller. Unlike learning-based methods that optimize neural network weights, this system optimizes the gains, target angles, and velocity modulation coefficients defined in the biomechanically-inspired reflex model.

**Key capabilities:**
- Population-based parallel evaluation using `joblib`
- Automatic timeout handling for failed simulations
- Incremental best parameter tracking
- Support for both 2D and 3D model variants
- Integration with the `cma` Python library

Sources: [cmaes/optim_par_L2M2019Ctrl.py:1-115](), [cmaes/optim_par_L2M2019Ctrl_2D.py:1-115]()

---

## System Architecture

```mermaid
graph TB
    subgraph "User Entry Point"
        MainScript["optim_par_L2M2019Ctrl.py<br/>or optim_par_L2M2019Ctrl_2D.py"]
    end
    
    subgraph "Optimization Framework"
        CMATrainPar["CMATrainPar<br/>Problem Definition"]
        CMASolverPar["CMASolverPar<br/>cma library wrapper"]
        CMALib["cma.fmin()<br/>CMA-ES algorithm"]
    end
    
    subgraph "Parallel Evaluation"
        ParallelWrapper["Parallel(n_jobs=N_PROC)<br/>joblib parallelization"]
        Workers["Worker Pool<br/>N_POP individuals"]
        FInd["f_ind()<br/>Single evaluation"]
    end
    
    subgraph "Simulation"
        OsimReflexCtrl["OsimReflexCtrl<br/>Reflex controller"]
        L2M2019Env["L2M2019Env<br/>Environment"]
        ParamSpace["Parameter Vector<br/>45 (3D) or 37 (2D) dims"]
    end
    
    subgraph "Output"
        BestParams["best_w.txt<br/>Best parameters"]
        CMAData["CMA-ES logs<br/>outcmaes*.dat"]
    end
    
    MainScript --> CMATrainPar
    CMATrainPar --> CMASolverPar
    CMASolverPar --> CMALib
    
    CMALib --> ParallelWrapper
    ParallelWrapper --> Workers
    Workers --> FInd
    
    FInd --> OsimReflexCtrl
    FInd --> L2M2019Env
    OsimReflexCtrl --> ParamSpace
    
    CMATrainPar --> BestParams
    CMASolverPar --> CMAData
```

**Architecture: CMA-ES optimization pipeline from script entry to output files**

The system consists of three layers:
1. **Optimization Framework**: Wraps the `cma` library and defines the optimization problem
2. **Parallel Evaluation**: Distributes population evaluations across worker processes
3. **Simulation**: Evaluates individual parameter sets by running episodes in `L2M2019Env`

Sources: [cmaes/optim_par_L2M2019Ctrl.py:64-114](), [cmaes/solver_cma.py:127-168]()

---

## Main Components

### CMATrainPar Class

The `CMATrainPar` class encapsulates the optimization problem for CMA-ES. It maintains generation counters and best scores, and provides the objective function `f()` that evaluates a population of parameter vectors.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `n_gen` | int | Current generation counter |
| `best_total_reward` | float | Best reward found so far (initialized to `-np.inf`) |

**Key method: `f(v_params)`**
- Input: List of parameter vectors (population)
- Output: List of negated rewards (for minimization)
- Behavior: Parallelizes evaluation across workers, handles timeouts, tracks best parameters

Sources: [cmaes/optim_par_L2M2019Ctrl.py:64-97]()

### CMASolverPar Class

Extends `CMASolver` to support parallel objective evaluation via the `parallel_objective` parameter in `cma.fmin()`.

**Configuration methods:**
- `options.set("popsize", N_POP)`: Set population size
- `options.set("maxiter", iterations)`: Set maximum generations
- `options.set("verb_filenameprefix", path)`: Set output file prefix
- `set_verbose(True)`: Enable detailed logging

Sources: [cmaes/solver_cma.py:127-168]()

### f_ind Function

Evaluates a single individual by running a complete episode with the given parameters.

```mermaid
graph LR
    Start["f_ind(n_gen, i_worker, params)"] --> Init["Initialize<br/>OsimReflexCtrl<br/>L2M2019Env"]
    Init --> Reset["env.reset()"]
    Reset --> Loop["Episode Loop"]
    Loop --> SetParams["locoCtrl.set_control_params(params)"]
    SetParams --> Update["action = locoCtrl.update(obs_dict)"]
    Update --> Step["obs_dict, reward, done = env.step(action)"]
    Step --> Accum["total_reward += reward"]
    Accum --> Check{"done?"}
    Check -->|No| Loop
    Check -->|Yes| Return["return total_reward"]
```

**Workflow: Single individual evaluation in f_ind function**

Sources: [cmaes/optim_par_L2M2019Ctrl.py:20-61]()

---

## Configuration Parameters

### Global Configuration

The optimization scripts define several key configuration constants:

| Parameter | 3D Value | 2D Value | Description |
|-----------|----------|----------|-------------|
| `N_POP` | 16 | 16 | Population size per generation |
| `N_PROC` | 2 | 2 | Number of parallel worker processes |
| `TIMEOUT` | 600 | 600 | Timeout per generation in seconds (10 minutes) |
| `params` dimension | 45 | 37 | Number of control parameters |

**Population size formula**: The comment `# 8 = 4 + floor(3*log(45))` indicates the recommended CMA-ES population size formula: `4 + floor(3*log(n))` where `n` is the dimensionality.

Sources: [cmaes/optim_par_L2M2019Ctrl.py:10-14](), [cmaes/optim_par_L2M2019Ctrl_2D.py:10-14]()

### Initial Pose Configuration

Both scripts define a standard `init_pose` for consistent initialization:

```
init_pose = [forward_speed, pelvis_height, trunk_lean,
             hip_abduct_R, hip_extend_R, knee_extend_R, ankle_extend_R,
             hip_abduct_L, hip_extend_L, knee_extend_L, ankle_extend_L]
```

**Default values**:
- Forward speed: 1.5 m/s
- Pelvis height: 0.9 m
- Trunk lean: 10°
- Right leg: -3° abduct, -30° hip extend, -10° knee extend, 10° ankle extend
- Left leg: -3° abduct, 5° hip extend, -40° knee extend, 0° ankle extend

Sources: [cmaes/optim_par_L2M2019Ctrl.py:16-18](), [cmaes/optim_par_L2M2019Ctrl_2D.py:16-18]()

### Simulation Settings

| Setting | Value | Location |
|---------|-------|----------|
| `flag_model` | '3D' or '2D' | [optim_par_L2M2019Ctrl.py:21]() |
| `flag_ctrl_mode` | '3D' or '2D' | [optim_par_L2M2019Ctrl.py:22]() |
| `seed` | None | [optim_par_L2M2019Ctrl.py:23]() |
| `difficulty` | 0 | [optim_par_L2M2019Ctrl.py:24]() |
| `sim_dt` | 0.01 | [optim_par_L2M2019Ctrl.py:25]() |
| `sim_t` | 20 | [optim_par_L2M2019Ctrl.py:26]() |

Sources: [cmaes/optim_par_L2M2019Ctrl.py:20-27]()

### CMA-ES Algorithm Settings

Configured in the main block:

```python
solver.options.set("popsize", N_POP)      # 16 individuals
solver.options.set("maxiter", 400)        # 400 generations max
x0 = params                               # Initial parameter vector
sigma = .01                               # Initial step size
```

Sources: [cmaes/optim_par_L2M2019Ctrl.py:105-111]()

---

## Parallel Evaluation System

### Joblib Integration

The system uses `joblib.Parallel` with `delayed` to distribute population evaluations:

```mermaid
graph TB
    Gen["Generation n"] --> PopGen["CMA-ES generates<br/>N_POP=16 candidates"]
    PopGen --> Parallel["Parallel(n_jobs=N_PROC, timeout=TIMEOUT)"]
    
    Parallel --> W1["Worker 1<br/>f_ind(n_gen, 0, params[0])"]
    Parallel --> W2["Worker 2<br/>f_ind(n_gen, 1, params[1])"]
    Parallel --> W3["Worker N_PROC<br/>f_ind(n_gen, N_PROC-1, params[...])"]
    Parallel --> Wdot["..."]
    
    W1 --> Sim1["L2M2019Env episode"]
    W2 --> Sim2["L2M2019Env episode"]
    W3 --> SimN["L2M2019Env episode"]
    
    Sim1 --> R1["total_reward[0]"]
    Sim2 --> R2["total_reward[1]"]
    SimN --> RN["total_reward[...]"]
    
    R1 --> Collect["v_total_reward list"]
    R2 --> Collect
    RN --> Collect
    
    Collect --> Track["Track best_total_reward"]
    Track --> Negate["Return [-r for r in v_total_reward]"]
    Negate --> CMA["CMA-ES update"]
    CMA --> Gen
```

**Workflow: Parallel evaluation of population across N_PROC workers**

The key code pattern:

```python
v_total_reward = Parallel(n_jobs=N_PROC, timeout=TIMEOUT)\
    (delayed(f_ind)(self.n_gen, i, p) for i, p in enumerate(v_params))
```

- `n_jobs=N_PROC`: Limits parallelism to 2 concurrent simulations
- `timeout=TIMEOUT`: Kills entire parallel batch if any worker exceeds 10 minutes
- Generator expression: Creates tasks for each parameter vector in population

Sources: [cmaes/optim_par_L2M2019Ctrl.py:75-76]()

### Worker Execution

Each worker process:
1. Creates fresh `OsimReflexCtrl` and `L2M2019Env` instances
2. Resets environment with standardized `init_pose`
3. Runs episode up to `timestep_limit + 100` steps
4. Returns cumulative reward

**Process isolation**: Each worker operates in a separate process, preventing state corruption between evaluations.

Sources: [cmaes/optim_par_L2M2019Ctrl.py:20-61]()

---

## Error Handling

### Initialization Error Recovery

The system implements retry loops for initialization failures:

```python
init_error = True
error_count = 0
while init_error:
    try:
        locoCtrl = OsimReflexCtrl(mode=flag_ctrl_mode, dt=sim_dt)
        env = L2M2019Env(seed=seed, difficulty=difficulty, visualize=False)
        env.change_model(model=flag_model, difficulty=difficulty, seed=seed)
        obs_dict = env.reset(project=True, seed=seed, init_pose=init_pose, obs_as_dict=True)
        init_error = False
    except Exception as e_msg:
        error_count += 1
        print('\ninitialization error (x{})!!!'.format(error_count))
```

**Behavior**: Retries indefinitely until initialization succeeds. This handles transient OpenSim initialization issues.

Sources: [cmaes/optim_par_L2M2019Ctrl.py:29-42]()

### Timeout Error Recovery

Generation-level timeout handling:

```python
timeout_error = True
error_count = 0
while timeout_error:
    try:
        v_total_reward = Parallel(n_jobs=N_PROC, timeout=TIMEOUT)\
            (delayed(f_ind)(self.n_gen, i, p) for i, p in enumerate(v_params))
        timeout_error = False
    except Exception as e_msg:
        error_count += 1
        print('\ntimeout error (x{})!!!'.format(error_count))
```

**Behavior**: If any worker in the parallel batch exceeds `TIMEOUT` (10 minutes), the entire generation is restarted. This prevents deadlocks from stuck simulations.

Sources: [cmaes/optim_par_L2M2019Ctrl.py:71-81]()

---

## Result Tracking and Output

### Best Parameter Tracking

The `CMATrainPar.f()` method tracks the best reward across all generations:

```mermaid
graph LR
    EvalPop["Evaluate population"] --> CheckRewards["for total_reward in v_total_reward"]
    CheckRewards --> Compare{"total_reward ><br/>best_total_reward?"}
    Compare -->|Yes| Update["Update best_total_reward"]
    Update --> Save["np.savetxt(filename, params)"]
    Save --> Print["Print update message"]
    Compare -->|No| Skip["Continue"]
    Print --> CheckRewards
    Skip --> CheckRewards
```

**Workflow: Best parameter tracking and saving logic**

**Output format**: Plain text file with one parameter per line, saved to `./optim_data/cma/<trial_name>best_w.txt`

Example output message:
```
----
update the best score!!!!
    prev = 123.45678900
    curr = 234.56789012
    save to [./optim_data/cma/trial_190505_L2M2019CtrlEnv_d0_best_w.txt]
----
```

Sources: [cmaes/optim_par_L2M2019Ctrl.py:83-95]()

### CMA-ES Log Files

The `CMASolverPar` generates standard CMA-ES output files via the `verb_filenameprefix` option:

| File | Content |
|------|---------|
| `<prefix>fit.dat` | Fitness values per generation |
| `<prefix>axlen.dat` | Axis lengths of covariance matrix |
| `<prefix>stddev.dat` | Standard deviations per parameter |
| `<prefix>xmean.dat` | Mean solution per generation |
| `<prefix>xrecentbest.dat` | Recent best solutions |

These files enable post-hoc analysis using `cma.plot()`.

Sources: [cmaes/solver_cma.py:107](), [cmaes/plot_cma.py:1-6]()

---

## Episode Execution Flow

```mermaid
sequenceDiagram
    participant CMA as "CMATrainPar.f()"
    participant Parallel as "joblib.Parallel"
    participant Worker as "f_ind()"
    participant Ctrl as "OsimReflexCtrl"
    participant Env as "L2M2019Env"
    
    CMA->>CMA: n_gen += 1
    CMA->>Parallel: Evaluate v_params population
    
    loop for each individual
        Parallel->>Worker: f_ind(n_gen, i, params)
        Worker->>Ctrl: OsimReflexCtrl(mode, dt)
        Worker->>Env: L2M2019Env(seed, difficulty)
        Worker->>Env: env.reset(init_pose)
        
        loop until done or timestep_limit
            Worker->>Ctrl: locoCtrl.set_control_params(params)
            Worker->>Ctrl: action = locoCtrl.update(obs_dict)
            Worker->>Env: obs_dict, reward, done = env.step(action)
            Worker->>Worker: total_reward += reward
        end
        
        Worker->>Worker: Print score, time, #steps
        Worker-->>Parallel: return total_reward
    end
    
    Parallel-->>CMA: v_total_reward list
    CMA->>CMA: Track best_total_reward
    CMA->>CMA: Save if improved
    CMA-->>CMA: return [-r for r in v_total_reward]
```

**Sequence: Complete evaluation flow from CMATrainPar through workers to environment**

Sources: [cmaes/optim_par_L2M2019Ctrl.py:69-97](), [cmaes/optim_par_L2M2019Ctrl.py:20-61]()

---

## Usage Example

### Running 3D Optimization

```bash
cd /path/to/osim-rl
python cmaes/optim_par_L2M2019Ctrl.py
```

**Expected output**:
```
Optimization method = CMA-ES
Optimization begins at 2019-05-05 12:00:00
    gen#=1 sim#=0: score=45.23 time=10.5sec #step=12
    gen#=1 sim#=1: score=38.91 time=8.2sec #step=10
    ...
----
update the best score!!!!
    prev = -inf
    curr = 45.23000000
    save to [./optim_data/cma/trial_190505_L2M2019CtrlEnv_d0_best_w.txt]
----
```

Sources: [cmaes/optim_par_L2M2019Ctrl.py:99-114]()

### Running 2D Optimization

```bash
python cmaes/optim_par_L2M2019Ctrl_2D.py
```

**Differences from 3D**:
- Uses 37 parameters instead of 45
- Sets `flag_model='2D'` and `flag_ctrl_mode='2D'`
- Trial name includes `_2D_` identifier

Sources: [cmaes/optim_par_L2M2019Ctrl_2D.py:8-21]()

---

## Optimization Convergence

### Monitoring Progress

The system provides real-time feedback on each evaluation:

**Per-evaluation output**:
```
    gen#=<generation> sim#=<worker_id>: score=<reward> time=<seconds>sec #step=<footsteps>
```

**Best update output**:
```
----
update the best score!!!!
    prev = <previous_best>
    curr = <new_best>
    save to [<filename>]
----
```

Sources: [cmaes/optim_par_L2M2019Ctrl.py:59](), [cmaes/optim_par_L2M2019Ctrl.py:86-92]()

### Post-Optimization Analysis

Use the CMA-ES plotting utility to visualize convergence:

```bash
python -m cmaes.plot_cma './optim_data/cma/trial_190505_L2M2019CtrlEnv_d0_'
```

This generates plots from the `*.dat` files showing fitness evolution, standard deviations, and axis lengths over generations.

Sources: [cmaes/plot_cma.py:1-6]()

---

## Key Design Decisions

### Why Parallel but Limited Workers?

`N_PROC=2` despite `N_POP=16` individuals per generation:

**Rationale**:
- OpenSim simulations are CPU-intensive
- Each simulation already uses multiple threads
- Over-parallelization causes memory contention
- Sequential evaluation of batches (2 at a time) provides stable execution

### Why 10-Minute Timeout?

`TIMEOUT=10*60` (600 seconds) for each generation:

**Rationale**:
- Normal 20-second episodes complete quickly
- Timeout catches pathological parameter sets that cause instability
- Stuck simulations (NaN propagation, integration failures) can run indefinitely
- 10 minutes allows multiple retry attempts within reasonable optimization time

Sources: [cmaes/optim_par_L2M2019Ctrl.py:12-14]()

### Why Negated Rewards?

`return [-r for r in v_total_reward]`:

**Rationale**:
- CMA-ES by default minimizes the objective function
- The `cma` library expects lower values to be better
- Negating rewards converts maximization to minimization
- Alternative: Configure CMA-ES for maximization (not done in this codebase)

Sources: [cmaes/optim_par_L2M2019Ctrl.py:97]()

---

## Integration with OsimReflexCtrl

The optimization system interfaces with the reflex controller through two key methods:

### Parameter Setting

```python
locoCtrl.set_control_params(params)
```

Sets all 45 (3D) or 37 (2D) control parameters from the CMA-ES candidate vector. See [Control Parameters Reference](#8.2) for parameter definitions.

### Action Generation

```python
action = locoCtrl.update(obs_dict)
```

Computes muscle activations using current parameters. The controller maintains internal state (phase, previous observations) across timesteps. See [Reflex-Based Controller (OsimReflexCtrl)](#8.1) for control logic details.

Sources: [cmaes/optim_par_L2M2019Ctrl.py:51-52]()

---

## Comparison with Sequential Variant

An alternative non-parallel implementation exists in [cmaes/optim_L2M2019Ctrl_2D.py:1-86]():

| Aspect | Parallel (optim_par_*) | Sequential (optim_*) |
|--------|------------------------|----------------------|
| Evaluation | `Parallel(n_jobs=N_PROC)` | Single process loop |
| CMA interface | `parallel_objective=self.eval_f` | Direct `f` callback |
| Population processing | Batch evaluation | One-by-one evaluation |
| Solver class | `CMASolverPar` | `CMASolver` |
| Timeout handling | Generation-level | None |
| Recommended | Yes (faster) | No (debugging only) |

The parallel version is recommended for production use due to significantly faster convergence.

Sources: [cmaes/optim_par_L2M2019Ctrl.py:1-115](), [cmaes/optim_L2M2019Ctrl_2D.py:1-86]()

---

# Page: Hybrid Control Strategies

# Hybrid Control Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_data/docs.yml](docs/_data/docs.yml)
- [docs/_docs/nips2019/controller1.md](docs/_docs/nips2019/controller1.md)
- [docs/_docs/nips2019/experimental.md](docs/_docs/nips2019/experimental.md)
- [docs/_docs/nips2019/fig/L2M2019.png](docs/_docs/nips2019/fig/L2M2019.png)
- [docs/_docs/nips2019/index.md](docs/_docs/nips2019/index.md)
- [docs/_docs/nips2019/training.md](docs/_docs/nips2019/training.md)
- [envs/control/loco_reflex_song2019.py](envs/control/loco_reflex_song2019.py)
- [osim/control/osim_loco_reflex_song2019.py](osim/control/osim_loco_reflex_song2019.py)
- [osim/control/params_2D.txt](osim/control/params_2D.txt)

</details>



## Purpose and Scope

This page documents approaches that combine reflex-based control (OsimReflexCtrl) with learning-based methods to leverage the strengths of both paradigms. Hybrid strategies can provide better sample efficiency, more robust initialization, and physiologically plausible behavior while still benefiting from data-driven optimization.

For details on the underlying reflex controller implementation, see [OsimReflexCtrl](#8.1). For pure learning-based approaches, see [DDPG Training](#8.4) and [CMA-ES Optimization](#8.5).

---

## Overview of Hybrid Approaches

The repository supports two primary hybrid control paradigms:

| Approach | Description | Use Case |
|----------|-------------|----------|
| **Imitation Learning** | Train neural network to mimic OsimReflexCtrl outputs | Bootstrap learning with physiologically plausible demonstrations |
| **Hierarchical Control** | Use OsimReflexCtrl as low-level controller with learned high-level policy | Combine model-based stability with learned task adaptation |

Both approaches are explicitly mentioned in the NeurIPS 2019 challenge documentation as valid strategies for developing controllers.

**Sources:** [docs/_docs/nips2019/controller1.md:11]()

---

## Architecture: Imitation Learning

### Imitation Learning from Reflex Demonstrations

```mermaid
graph TB
    subgraph "Demonstration Collection Phase"
        Env[L2M2019Env]
        Reflex[OsimReflexCtrl]
        Params[Control Parameters<br/>45 params in 3D]
        
        Env -->|observation| Reflex
        Params -->|set_control_params| Reflex
        Reflex -->|muscle stimulations| Env
        
        Dataset[(Demonstration Dataset<br/>obs, action pairs)]
        Env -.collect.-> Dataset
        Reflex -.collect.-> Dataset
    end
    
    subgraph "Supervised Learning Phase"
        Dataset -->|training data| NeuralNet[Neural Network Policy<br/>obs → action]
        Loss[L2 Loss<br/>||π_θ - reflex||²]
        NeuralNet --> Loss
    end
    
    subgraph "Deployment"
        EnvDeploy[L2M2019Env]
        Policy[Learned Policy π_θ]
        
        EnvDeploy -->|observation| Policy
        Policy -->|predicted actions| EnvDeploy
    end
    
    style Dataset fill:#f9f9f9
    style Loss fill:#f9f9f9
```

**Imitation Learning Workflow**

In imitation learning, the reflex controller serves as an expert demonstrator. The workflow involves:

1. **Generate demonstrations**: Run `OsimReflexCtrl` on target tasks to collect (observation, action) pairs
2. **Train supervised model**: Use behavioral cloning to train a neural network that maps observations to actions
3. **Fine-tune**: Optionally improve performance through reinforcement learning

**Sources:** [docs/_docs/nips2019/controller1.md:11](), [osim/control/osim_loco_reflex_song2019.py:1-135]()

---

## Implementation: Collecting Reflex Demonstrations

### Demonstration Collection Pattern

```python
# Pseudocode for collecting demonstrations
env = L2M2019Env(difficulty=2)
controller = OsimReflexCtrl(mode='3D')
controller.set_control_params(params)  # Load optimized parameters

observations = []
actions = []

obs_dict = env.reset()
for step in range(num_steps):
    # Update controller with current observation
    controller.update(obs_dict)
    
    # Get action from reflex controller
    action = controller._reflexstim2stim()
    
    # Store demonstration pair
    observations.append(flatten(obs_dict))
    actions.append(action)
    
    # Step environment
    obs_dict, reward, done, info = env.step(action)
    
    if done:
        obs_dict = env.reset()
        controller.reset()

# Train neural network on (observations, actions) dataset
```

The key components for demonstration collection:

- `OsimReflexCtrl.update(obs)` processes observations through reflex pathways ([osim/control/osim_loco_reflex_song2019.py:35-44]())
- `OsimReflexCtrl._reflexstim2stim()` converts reflex stimulations to muscle activations ([osim/control/osim_loco_reflex_song2019.py:100-134]())
- Parameter files like `osim/control/params_2D.txt` provide optimized starting points ([osim/control/params_2D.txt:1-38]())

**Sources:** [osim/control/osim_loco_reflex_song2019.py:13-48](), [osim/control/params_2D.txt:1-38]()

---

## Architecture: Hierarchical Control

### Two-Layer Hierarchical Architecture

```mermaid
graph TB
    subgraph "High-Level Policy (Learned)"
        HL[High-Level Neural Network]
        ModParams[Parameter Modulations<br/>Δθ_tgt, Δc0, Δcv, etc.]
        TaskInput[Task Information<br/>v_tgt, obstacles, terrain]
        
        TaskInput -->|input| HL
        HL -->|output| ModParams
    end
    
    subgraph "Low-Level Controller (Reflex)"
        BaseParams[Base Parameters<br/>θ_tgt, c0, cv, gains]
        LocoCtrl[LocoCtrl<br/>spinal_control_leg]
        
        ModParams -->|modulate| BaseParams
        BaseParams -->|configure| LocoCtrl
    end
    
    subgraph "Environment Interaction"
        Env[L2M2019Env]
        Obs[Observation<br/>pelvis, joints, muscles]
        Action[Muscle Activations<br/>22 muscles × [0,1]]
        
        Env -->|observe| Obs
        Obs -->|state| HL
        Obs -->|sensors| LocoCtrl
        LocoCtrl -->|stimulations| Action
        Action -->|step| Env
    end
    
    style ModParams fill:#f9f9f9
    style BaseParams fill:#f9f9f9
```

**Hierarchical Control Architecture**

In hierarchical control, the system operates on two timescales:

1. **High-level policy** (learned): Runs at lower frequency (e.g., every 10 steps), outputs parameter adjustments based on task context
2. **Low-level controller** (reflex): Runs at simulation frequency (100Hz), generates muscle activations using modulated parameters

**Sources:** [docs/_docs/nips2019/controller1.md:11](), [envs/control/loco_reflex_song2019.py:69-85]()

---

## Implementation: Hierarchical Control

### Parameter Modulation Strategy

The `LocoCtrl` class exposes 45 parameters (3D mode) or 37 parameters (2D mode) that can be modulated by a high-level policy:

| Parameter Group | Count | Purpose | Modulation Strategy |
|-----------------|-------|---------|---------------------|
| Target angles | 4-8 | `theta_tgt`, `c0`, `cv`, `alpha_delta`, etc. | Adjust gait pattern for terrain |
| Proportional gains (PG) | ~20 | Feedback strength | Scale for speed/stability tradeoff |
| Derivative gains (DG) | ~10 | Damping | Adjust for dynamic conditions |
| Force feedback (FG) | ~5 | Muscle force scaling | Modulate for load carrying |

```python
# Pseudocode for hierarchical control
env = L2M2019Env(difficulty=2)
reflex_controller = OsimReflexCtrl(mode='3D')
high_level_policy = load_trained_network('high_level_policy.h5')

# Set base parameters (optimized offline)
base_params = np.loadtxt('osim/control/params_2D.txt')

obs_dict = env.reset()
step_counter = 0

while not done:
    # High-level decision every N steps
    if step_counter % 10 == 0:
        task_features = extract_task_features(obs_dict)  # v_tgt, obstacles
        param_modulation = high_level_policy.predict(task_features)
        modulated_params = base_params + param_modulation
        reflex_controller.set_control_params(modulated_params)
    
    # Low-level control every step
    reflex_controller.update(obs_dict)
    action = reflex_controller._reflexstim2stim()
    obs_dict, reward, done, info = env.step(action)
    step_counter += 1
```

The `set_control_params()` method ([osim/control/osim_loco_reflex_song2019.py:47-48]()) accepts parameter vectors that can be modulated by the high-level policy.

**Sources:** [osim/control/osim_loco_reflex_song2019.py:47-52](), [envs/control/loco_reflex_song2019.py:191-200]()

---

## Training Workflows

### Imitation Learning Training Flow

```mermaid
graph LR
    subgraph "Stage 1: Optimize Base Controller"
        CMAES[CMA-ES Optimizer]
        ReflexEval[OsimReflexCtrl<br/>Evaluation]
        OptParams[Optimized Parameters<br/>best_params.txt]
        
        CMAES -->|candidate params| ReflexEval
        ReflexEval -->|fitness scores| CMAES
        CMAES -->|converged| OptParams
    end
    
    subgraph "Stage 2: Collect Demonstrations"
        OptParams -->|load| Demo[Demonstration Collector]
        Demo -->|trajectories| Dataset[(Observation-Action Pairs)]
    end
    
    subgraph "Stage 3: Train Neural Network"
        Dataset -->|supervised learning| NN[Neural Network<br/>Behavioral Cloning]
        NN -->|policy| Eval[Policy Evaluation]
    end
    
    subgraph "Stage 4: Fine-tune (Optional)"
        Eval -->|initial policy| RL[Reinforcement Learning<br/>DDPG/PPO]
        RL -->|improved policy| Final[Final Controller]
    end
    
    style Dataset fill:#f9f9f9
    style Final fill:#f9f9f9
```

**Multi-Stage Training Process**

**Sources:** [docs/_docs/nips2019/controller1.md:1-27](), High-level system diagrams

---

### Hierarchical Learning Training Flow

```mermaid
graph TB
    subgraph "Pre-training: Base Controller"
        BaseOpt[Optimize OsimReflexCtrl<br/>for nominal conditions]
        BaseParams[Base Parameter Set]
        BaseOpt --> BaseParams
    end
    
    subgraph "Curriculum Learning: High-Level Policy"
        Easy[Task Difficulty 1<br/>Constant velocity]
        Medium[Task Difficulty 2<br/>Right-side targets]
        Hard[Task Difficulty 3<br/>Omnidirectional]
        
        BaseParams -->|initialize| Easy
        Easy -->|increase difficulty| Medium
        Medium -->|increase difficulty| Hard
    end
    
    subgraph "Reinforcement Learning"
        Policy[High-Level Policy<br/>Parameter Modulator]
        Reward[Task Reward<br/>R_alive + R_step + R_target]
        
        Hard -->|task state| Policy
        Policy -->|param modulation| Reflex[Low-Level Reflex]
        Reflex -->|actions| EnvStep[Environment Step]
        EnvStep -->|reward| Reward
        Reward -->|gradient| Policy
    end
    
    style BaseParams fill:#f9f9f9
    style Reward fill:#f9f9f9
```

**Hierarchical Training Stages**

1. **Base controller optimization**: Use CMA-ES to find good base parameters for nominal walking
2. **Curriculum learning**: Train high-level policy on progressively harder tasks
3. **End-to-end refinement**: Fine-tune the full hierarchy with reinforcement learning

The difficulty levels correspond to VTgtField versions in L2M2019Env ([see Target Generation System](#5)).

**Sources:** High-level system diagrams, [docs/_docs/nips2019/controller1.md:11]()

---

## Integration with L2M2019Env

### Environment Interface for Hybrid Controllers

```mermaid
graph TB
    subgraph "L2M2019Env Interface"
        Reset[env.reset]
        Step[env.step]
        ObsSpace[Observation Space<br/>339 dimensions]
        ActionSpace[Action Space<br/>22 muscle activations]
    end
    
    subgraph "Hybrid Controller"
        HybridCtrl[Hybrid Controller]
        
        HL_Module[High-Level Module<br/>Task reasoning]
        LL_Module[Low-Level Module<br/>OsimReflexCtrl]
        
        HybridCtrl --> HL_Module
        HybridCtrl --> LL_Module
    end
    
    subgraph "Observation Processing"
        ObsDict[Observation Dictionary<br/>pelvis, r_leg, l_leg]
        TaskFeatures[Task Features<br/>v_tgt, v_tgt_field]
        SensorData[Sensor Data<br/>joints, forces, contact]
        
        ObsSpace --> ObsDict
        ObsDict --> TaskFeatures
        ObsDict --> SensorData
    end
    
    Reset -->|initial obs| ObsDict
    Step -->|next obs| ObsDict
    
    TaskFeatures -->|input| HL_Module
    SensorData -->|input| LL_Module
    
    LL_Module -->|stimulations| ActionSpace
    ActionSpace -->|execute| Step
    
    style ObsDict fill:#f9f9f9
    style ActionSpace fill:#f9f9f9
```

**Integration Pattern**

The hybrid controller interfaces with L2M2019Env through the standard Gym API:

- `env.reset()` returns observation dictionary ([see Observation Space Construction](#3.3))
- Observation dictionary is split into:
  - **Task features** for high-level policy: `v_tgt`, `v_tgt_field`, pelvis velocity
  - **Sensor data** for reflex controller: joint angles, muscle forces, ground contact
- `OsimReflexCtrl._obs2reflexobs()` converts Gym observations to reflex sensor format ([osim/control/osim_loco_reflex_song2019.py:55-97]())
- Both modules contribute to final action vector (22 muscle activations)

**Sources:** [osim/control/osim_loco_reflex_song2019.py:55-97](), [docs/_docs/nips2019/index.md:1-18]()

---

## Advantages and Trade-offs

### Comparison of Hybrid Approaches

| Aspect | Imitation Learning | Hierarchical Control |
|--------|-------------------|----------------------|
| **Sample Efficiency** | High (supervised pre-training) | Medium (RL on top of stable base) |
| **Final Performance** | Limited by demonstrator quality | Can exceed demonstrator |
| **Interpretability** | Low (black-box network) | Medium (parameter modulation) |
| **Training Complexity** | Low (supervised learning) | High (two-stage optimization) |
| **Robustness** | Depends on demonstration diversity | High (reflex provides stability) |
| **Computational Cost** | Low (single network inference) | Low (lightweight high-level policy) |

### When to Use Each Approach

**Imitation Learning** is preferred when:
- You have a good reflex controller that already solves the task reasonably well
- Fast training time is critical
- The task doesn't require significant adaptation beyond the demonstrations
- You want to deploy a single neural network for simplicity

**Hierarchical Control** is preferred when:
- The task requires adaptation to diverse conditions (varying terrain, velocities)
- You need interpretable control (parameter changes are meaningful)
- Stability and robustness are critical (reflex provides safety net)
- You want to leverage domain knowledge (physiologically-inspired control structure)

**Sources:** Analysis based on high-level system diagrams and challenge structure

---

## Code Entity Reference

### Key Classes and Methods

| Component | Location | Purpose |
|-----------|----------|---------|
| `OsimReflexCtrl` | [osim/control/osim_loco_reflex_song2019.py:13]() | Reflex controller wrapper |
| `OsimReflexCtrl.update()` | [osim/control/osim_loco_reflex_song2019.py:35]() | Process observations |
| `OsimReflexCtrl.set_control_params()` | [osim/control/osim_loco_reflex_song2019.py:47]() | Set/modulate parameters |
| `OsimReflexCtrl._obs2reflexobs()` | [osim/control/osim_loco_reflex_song2019.py:55]() | Convert Gym obs to reflex format |
| `OsimReflexCtrl._reflexstim2stim()` | [osim/control/osim_loco_reflex_song2019.py:100]() | Convert stimulations to actions |
| `LocoCtrl` | [envs/control/loco_reflex_song2019.py:23]() | Core reflex control logic |
| `LocoCtrl.spinal_control_leg()` | [envs/control/loco_reflex_song2019.py:403]() | Per-leg muscle stimulation |
| `LocoCtrl.cp_keys` | [envs/control/loco_reflex_song2019.py:69]() | List of 45 control parameters |
| `LocoCtrl.par_space` | [envs/control/loco_reflex_song2019.py:87]() | Valid parameter ranges |
| `L2M2019Env` | [see Environment Reference](#4.1) | Target environment |

**Sources:** [osim/control/osim_loco_reflex_song2019.py:1-135](), [envs/control/loco_reflex_song2019.py:1-549]()

---

## References

The reflex controller used as the base for hybrid approaches is adapted from:

```
@article{song2015neural,
  title={A neural circuitry that emphasizes spinal feedback generates diverse behaviours of human locomotion},
  author={Song, Seungmoon and Geyer, Hartmut},
  journal={The Journal of physiology},
  volume={593},
  number={16},
  pages={3493--3511},
  year={2015},
  publisher={Wiley Online Library}
}
```

Experimental data for bootstrapping learning can be found at [Experimental Data Integration](#10.3).

**Sources:** [docs/_docs/nips2019/controller1.md:17-26](), [docs/_docs/nips2019/experimental.md:1-47]()

---

# Page: Challenge Documentation

# Challenge Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_docs/faq.md](docs/_docs/faq.md)
- [docs/_docs/models/advanced.md](docs/_docs/models/advanced.md)
- [docs/_docs/models/index.md](docs/_docs/models/index.md)
- [docs/_docs/models/interface.md](docs/_docs/models/interface.md)
- [docs/_docs/nips2018/evaluation.md](docs/_docs/nips2018/evaluation.md)
- [docs/_docs/nips2018/index.md](docs/_docs/nips2018/index.md)
- [docs/_docs/nips2018/submission.md](docs/_docs/nips2018/submission.md)
- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [docs/_docs/training.md](docs/_docs/training.md)
- [examples/submission.py](examples/submission.py)

</details>



This document provides an overview of the competitive challenges hosted using the osim-rl platform. Each challenge targets specific locomotion and motor control problems using biomechanically accurate musculoskeletal models. For technical details on environment implementations, see [Environments Reference](#4). For submission mechanics, see [Submission Systems](#7).

---

## Overview of Challenge Series

The osim-rl repository has hosted three major reinforcement learning challenges in collaboration with leading AI conferences, each advancing in complexity and scope:

| Challenge | Conference | Year | Environment | Model Complexity | Duration | Primary Task |
|-----------|-----------|------|-------------|------------------|----------|--------------|
| Learning to Run | NIPS | 2017 | `L2RunEnv` | 9 DOF, 18 muscles | 3 seconds | Maximize distance traveled |
| AI for Prosthetics | NIPS | 2018 | `ProstheticsEnv` | 14 DOF, 19 muscles | 3 seconds | Match target velocity (3 m/s) |
| Learn to Move - Walk Around | NeurIPS | 2019 | `L2M2019Env` | 8 DOF, 22 muscles | 10-25 seconds | Navigate to velocity targets |

Each challenge introduces additional complexity: the 2017 challenge established basic running capabilities, the 2018 challenge added prosthetic modeling and velocity tracking, and the 2019 challenge added 3D navigation with dynamic target fields.

**Sources:** [README.md:1-21](), [docs/_docs/models/index.md:23-43]()

---

## Scientific Objectives

The challenges serve dual purposes across neuromechanics and machine learning research communities:

```mermaid
graph TB
    Challenge["osim-rl Challenge Platform"]
    
    subgraph "Research Domains"
        NM["Neuromechanics Research"]
        ML["Machine Learning Research"]
    end
    
    subgraph "Neuromechanics Topics"
        MotorControl["Motor control models<br/>Reflex circuits<br/>Spinal control"]
        Biomechanics["Musculoskeletal biomechanics<br/>Muscle properties<br/>Joint mechanics"]
        Assistive["Assistive devices<br/>Prosthetics design<br/>Exoskeletons"]
        Pathology["Gait pathology<br/>Muscle deficits<br/>Age-related changes"]
    end
    
    subgraph "Machine Learning Topics"
        RL["Reinforcement learning<br/>Novel algorithms<br/>Sample efficiency"]
        Imitation["Imitation learning<br/>Learning from demonstrations<br/>Human motion data"]
        Rewards["Reward engineering<br/>Natural behavior emergence<br/>Energy efficiency"]
        Control["Control structures<br/>Hierarchical policies<br/>Task decomposition"]
    end
    
    Challenge --> NM
    Challenge --> ML
    
    NM --> MotorControl
    NM --> Biomechanics
    NM --> Assistive
    NM --> Pathology
    
    ML --> RL
    ML --> Imitation
    ML --> Rewards
    ML --> Control
```

**Neuromechanics Objectives:**
- Develop biologically plausible motor control models
- Investigate optimality principles in human locomotion
- Design and evaluate assistive devices
- Model gait pathologies and rehabilitation strategies

**Machine Learning Objectives:**
- Advance reinforcement learning algorithms for high-dimensional continuous control
- Develop sample-efficient learning methods
- Design reward functions that produce natural movement
- Create hierarchical and structured control policies

**Sources:** [docs/_docs/nips2019/track_NM.md:9-21](), [docs/_docs/nips2019/track_ML.md:9-20]()

---

## Competition Structure and Tracks

### NeurIPS 2019 Structure

The most recent challenge features a multi-track structure with separate evaluation criteria:

```mermaid
graph LR
    Competition["NeurIPS 2019<br/>Learn to Move"]
    
    subgraph "Participation Requirements"
        Qualify["Qualify: Top 50 in Round 1"]
        Submit["Submit Technical Paper"]
    end
    
    subgraph "Competition Tracks"
        Performance["Track 1:<br/>Best Performance<br/>Leaderboard ranking"]
        ML["Track 2:<br/>Novel ML Solution<br/>NeurIPS paper format"]
        NM["Track 3:<br/>Novel Biomechanical Solution<br/>JNER paper format"]
    end
    
    subgraph "Prizes"
        P1["General prizes:<br/>Google Cloud credits<br/>Computing resources"]
        P2["ML Track:<br/>2x NVIDIA GPU<br/>$1000 travel grant<br/>NeurIPS workshop paper"]
        P3["NM Track:<br/>Xsens MVN system<br/>$1000 travel grant<br/>JNER paper publication"]
    end
    
    Competition --> Qualify
    Qualify --> Submit
    Submit --> Performance
    Submit --> ML
    Submit --> NM
    
    Performance --> P1
    ML --> P2
    NM --> P3
```

**Track Requirements:**

| Track | Ranking Requirement | Publication Venue | Review Criteria |
|-------|-------------------|-------------------|-----------------|
| Best Performance | Top performance on leaderboard | N/A | Final reward score only |
| Novel ML Solution | Top 50 in Round 1 | NeurIPS workshop format | Novelty, scientific soundness, significance |
| Novel Biomechanical Solution | Top 50 in Round 1 | JNER research article format | Biomechanical insights, physiological plausibility |

**Sources:** [README.md:5-10](), [docs/_docs/nips2019/track_NM.md:10-26](), [docs/_docs/nips2019/track_ML.md:10-26]()

---

## Evaluation and Rounds

### NeurIPS 2019 Evaluation Protocol

```mermaid
graph TB
    Start["Competition Start"]
    
    subgraph "Round 1 Configuration"
        R1Config["L2M2019Env<br/>model='3D'<br/>difficulty=2<br/>project=True<br/>obs_as_dict=True"]
        R1Duration["Duration: 10 seconds<br/>T_max = 1000 timesteps"]
        R1Targets["Target positions:<br/>Right side only<br/>x_tgt > x_pel"]
        R1Reward["Reward:<br/>R_alive + R_step"]
    end
    
    subgraph "Round 2 Configuration"
        R2Config["L2M2019Env<br/>model='3D'<br/>difficulty=3<br/>project=True<br/>obs_as_dict=True"]
        R2Duration["Duration: 25 seconds<br/>T_max = 2500 timesteps"]
        R2Targets["Target positions:<br/>Any direction<br/>Full 360° navigation"]
        R2Reward["Reward:<br/>R_alive + R_step + R_target"]
        R2Bonus["Task bonus: 500 points<br/>2 targets per trial"]
    end
    
    subgraph "Evaluation Process"
        Trials["Multiple trials<br/>Stochastic environment"]
        Mean["Mean reward<br/>across trials"]
        Rank["Leaderboard ranking"]
    end
    
    Start --> R1Config
    R1Config --> R1Duration
    R1Duration --> R1Targets
    R1Targets --> R1Reward
    R1Reward --> R2Config
    
    R2Config --> R2Duration
    R2Duration --> R2Targets
    R2Targets --> R2Reward
    R2Reward --> R2Bonus
    
    R2Bonus --> Trials
    Trials --> Mean
    Mean --> Rank
```

**Round Differences:**

| Parameter | Round 1 | Round 2 |
|-----------|---------|---------|
| `difficulty` | 2 | 3 |
| Duration | 10 seconds (1000 steps) | 25 seconds (2500 steps) |
| Target locations | Right side only | Full 360° |
| Task bonus | None | 500 points (2x per trial) |
| Target achievement time | N/A | 2-4 seconds near target |

**Reward Components:**

Round 1: $$J(\pi) = R_{alive} + R_{step} = \sum_{i} r_{alive} + \sum_{step_i} (w_{step}r_{step} - w_{vel}c_{vel} - w_{eff}c_{eff})$$

Round 2: $$J(\pi) = R_{alive} + R_{step} + R_{target}$$

Where:
- $r_{alive} = 0.1$ per timestep (survival reward)
- $r_{step} = \Delta t_{step_i}$ (duration of footstep)
- $c_{vel} = \| \sum_{i \in step_i} (v_{pel} - v_{tgt})\Delta t_i \|$ (velocity deviation cost)
- $c_{eff} = \sum_{i \in step_i} \sum_m A_m^2 \Delta t_i$ (effort cost, summed over muscles)
- $R_{target} = 500$ (bonus for reaching target and staying 2-4 seconds)

**Sources:** [docs/_docs/nips2019/environment.md:12-68](), [docs/_docs/nips2019/submission.md:12]()

### NIPS 2018 Evaluation

```mermaid
graph LR
    Trial["Trial Start"]
    
    subgraph "Configuration"
        Config["ProstheticsEnv<br/>difficulty levels 0-3<br/>3D or 2D model options"]
        Duration["Duration: 3 seconds<br/>T_max = 300 timesteps"]
        Target["Target: v_x = 3 m/s<br/>Constant velocity"]
    end
    
    subgraph "Reward Calculation"
        Instant["Instantaneous reward:<br/>r_t = 9 - |v_x(s_t) - 3|²"]
        Sum["Total: Σ r_t"]
        Pelvis["Termination:<br/>pelvis_y < 0.6m"]
    end
    
    Trial --> Config
    Config --> Duration
    Duration --> Target
    Target --> Instant
    Instant --> Sum
    Sum --> Pelvis
```

**Objective:** Minimize velocity tracking error $\sum_{t=1}^{T} 9 - |v_x(s_t) - 3|^2$ where $v_x(s_t)$ is the horizontal pelvis velocity at time $t$.

**Sources:** [docs/_docs/nips2018/evaluation.md:9-19]()

---

## Submission Systems

Participants have three submission pathways, each with different trade-offs:

### Option 1: Docker Container Submission

```mermaid
graph TB
    Controller["User Controller Code<br/>my_controller(observation)"]
    
    subgraph "Containerization"
        Dockerfile["Dockerfile<br/>neurips2019-learning-to-move-starter-kit"]
        Build["docker build -t submission"]
        Image["Docker Image<br/>Contains controller + dependencies"]
    end
    
    subgraph "Submission"
        Push["Push to registry"]
        AIcrowd["AIcrowd Platform"]
        Eval["Remote Evaluation<br/>Multiple trials"]
    end
    
    subgraph "Results"
        Score["Mean reward score"]
        Leaderboard["Leaderboard update"]
    end
    
    Controller --> Dockerfile
    Dockerfile --> Build
    Build --> Image
    Image --> Push
    Push --> AIcrowd
    AIcrowd --> Eval
    Eval --> Score
    Score --> Leaderboard
```

**Usage:** Package entire controller and environment into a reproducible container. See [Docker Container Submission](#7.3) for details.

**Sources:** [README.md:83-86]()

### Option 2: HTTP Client Submission

```python
# examples/submission.py demonstrates HTTP client usage
from osim.http.client import Client

remote_base = "http://osim-rl-grader.aicrowd.com/"
aicrowd_token = "YOUR_TOKEN_HERE"  # From aicrowd.com profile

client = Client(remote_base)

# Create remote environment
observation = client.env_create(aicrowd_token, env_id='L2M2019Env')

# Control loop
while True:
    action = my_controller(observation)  # Your controller
    observation, reward, done, info = client.env_step(action)
    
    if done:
        observation = client.env_reset()
        if not observation:
            break

client.submit()  # Finalize submission
```

**Key Classes:**
- `osim.http.client.Client` - HTTP client for remote evaluation
- Methods: `env_create(token, env_id)`, `env_step(action)`, `env_reset()`, `submit()`

**Sources:** [examples/submission.py:1-28]()

### Option 3: Redis Service (Advanced)

For high-throughput parallel evaluation with robust timeout handling. See [Redis Service Architecture](#7.2) for implementation details.

---

## Challenge-Specific Configurations

### Model Specifications

| Challenge | Model File | DOF | Muscles | Key Features |
|-----------|-----------|-----|---------|--------------|
| L2RunEnv (2017) | `gait9dof18musc.osim` | 9 | 18 | Planar running model |
| ProstheticsEnv (2018) | Custom prosthetic model | 14 | 19 | Below-knee prosthesis, 3D |
| L2M2019Env (2019) | `gait14dof22musc.osim` | 8 (internal) | 22 | Full 3D human model |

### Environment Initialization

**NeurIPS 2019 (Round 1):**
```python
from osim.env import L2M2019Env

env = L2M2019Env(
    visualize=False,
    difficulty=2,         # Round 1 configuration
    seed=None            # Randomized
)
observation = env.reset(project=True, obs_as_dict=True)
```

**NIPS 2018:**
```python
from osim.env import ProstheticsEnv

env = ProstheticsEnv(
    visualize=False,
    integrator_accuracy=5e-5
)
observation = env.reset()
```

**Sources:** [docs/_docs/nips2019/environment.md:12](), [docs/_docs/models/index.md:1-44]()

---

## Observation and Action Spaces

### NeurIPS 2019 Observation

```mermaid
graph LR
    Obs["Observation Dictionary"]
    
    subgraph "Components"
        V["v_tgt_field<br/>2×11×11 array<br/>Target velocity map<br/>±5m grid, 0.5m spacing"]
        S["Body state (97D)<br/>Pelvis state<br/>GRF, joint angles/rates<br/>Muscle states"]
    end
    
    Obs --> V
    Obs --> S
```

**Target Velocity Field:** A 2×11×11 matrix representing a 2D vector field on an 11×11 grid. Each grid cell contains a 2D target velocity vector. The grid covers ±5 meters in both x and y directions with 0.5 meter spacing, centered on the pelvis.

**Body State (97D vector):**
- Pelvis position and velocity (3D)
- Ground reaction forces
- Joint angles and angular velocities (8 DOF × 2)
- Muscle states (22 muscles): activations, lengths, velocities, forces

### Action Space

All challenges use muscle activation vectors:
- **NeurIPS 2019:** 22-dimensional, $[0,1]^{22}$
- **NIPS 2018:** 19-dimensional, $[0,1]^{19}$
- **NIPS 2017:** 18-dimensional, $[0,1]^{18}$

Each dimension represents activation level of one muscle.

**Sources:** [docs/_docs/nips2019/environment.md:70-93]()

---

## Prizes and Recognition

### NeurIPS 2019 Prizes

**Track 1: Best Performance**
- Top leaderboard ranking recognition
- Computing resource credits

**Track 2: Novel ML Solution**
- 2× NVIDIA GPU hardware
- Travel grant up to $1,000 (NeurIPS 2019 or Stanford)
- Paper acceptance to NeurIPS Deep RL Workshop

**Track 3: Novel Biomechanical Solution**
- Xsens MVN Awinda motion capture system with MVN Analyze software (1-year license)
- Travel grant up to $1,000 (NeurIPS 2019 or Stanford)
- Paper acceptance (upon revision) to Journal of NeuroEngineering and Rehabilitation with no publication fee

### Challenge Partners

```mermaid
graph LR
    Platform["osim-rl Platform"]
    
    subgraph "Computing Partners"
        Google["Google Cloud<br/>Computing credits"]
        NVIDIA["NVIDIA<br/>GPU hardware"]
    end
    
    subgraph "Research Partners"
        DeepMind["DeepMind"]
        NCSRR["NCSRR<br/>OpenSim development"]
        TRI["Toyota Research Institute"]
    end
    
    Platform --> Google
    Platform --> NVIDIA
    Platform --> DeepMind
    Platform --> NCSRR
    Platform --> TRI
```

**Sources:** [README.md:107-121](), [docs/_docs/nips2019/track_NM.md:22-26](), [docs/_docs/nips2019/track_ML.md:22-26]()

---

## Participation Guidelines

### Getting Started

1. **Install osim-rl** (see [Getting Started](#2))
2. **Test locally:**
```python
from osim.env import L2M2019Env

env = L2M2019Env(visualize=True)
observation = env.reset()

for i in range(200):
    action = my_controller(observation)  # Implement your controller
    observation, reward, done, info = env.step(action)
    if done:
        break
```

3. **Develop controller** using:
   - Model-based approaches (see [Reflex-Based Controller](#8.1))
   - Learning-based approaches (see [DDPG Training](#8.4), [CMA-ES Optimization](#8.5))
   - Hybrid strategies (see [Hybrid Control Strategies](#8.6))

4. **Submit solution** via:
   - Docker container (recommended)
   - HTTP client (see [examples/submission.py:1-28]())

### Rules and Regulations

- Solutions must use provided observation space only
- No modification of environment dynamics during evaluation
- Multiple submissions allowed; best score counts
- Top participants required to resubmit for Round 2 to prevent overfitting
- Organizers reserve right to modify rules as required

**Sources:** [README.md:49-77](), [README.md:88-91](), [docs/_docs/nips2018/evaluation.md:26-31]()

---

## Historical Context

### Evolution Across Challenges

```mermaid
graph TB
    subgraph "2017: Learning to Run"
        L17["2D planar model<br/>Simple running task<br/>Distance maximization<br/>Foundation established"]
    end
    
    subgraph "2018: AI for Prosthetics"
        L18["Prosthetic leg model<br/>Velocity tracking<br/>3D capabilities<br/>Medical applications"]
    end
    
    subgraph "2019: Learn to Move"
        L19["Full 3D navigation<br/>Dynamic targets<br/>Two-round structure<br/>Multi-track competition"]
    end
    
    Progression["Increasing Complexity"]
    
    L17 --> L18
    L18 --> L19
    L19 --> Progression
```

Each challenge built upon lessons from previous years:
- 2017 established basic biomechanical RL framework
- 2018 added real-world medical applications (prosthetics)
- 2019 introduced complex navigation and multi-objective optimization

The progression demonstrates the platform's capability to tackle increasingly sophisticated motor control problems while maintaining biomechanical accuracy.

**Sources:** [README.md:13-21](), [docs/_docs/models/index.md:23-43]()

---

# Page: NeurIPS 2019: Learn to Move - Walk Around

# NeurIPS 2019: Learn to Move - Walk Around

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [examples/submission.py](examples/submission.py)

</details>



## Purpose and Scope

This page documents the **NeurIPS 2019: Learn to Move - Walk Around** challenge, which tasks participants with developing controllers for a physiologically plausible 3D human musculoskeletal model to follow velocity commands with minimum effort. The challenge features two competition rounds with progressive difficulty, two research tracks (Machine Learning and Neuromechanics), and multiple submission pathways.

For information about the environment implementation details, see [L2M2019Env (NeurIPS 2019)](#4.1). For the target velocity field system, see [Target Generation System](#5). For submission methods, see [Submission Systems](#7).

---

## Challenge Overview

The NeurIPS 2019 challenge represents the third iteration in the OpenSim reinforcement learning challenge series, following NIPS 2017 (Learning to Run) and NIPS 2018 (AI for Prosthetics). This challenge introduces full 3D movement with the ability to fall sideways, navigation tasks with dynamic velocity targets, and explicit support for using experimental motion capture data.

**Key Innovations:**
- Full 3D biomechanical model (versus 2D in prior challenges)
- Dynamic velocity target fields requiring navigation
- Two-round structure with progressive complexity
- Dual research tracks rewarding both ML and biomechanics innovations
- Experimental data integration permitted

**Sources:** [README.md:1-22](), [docs/_docs/nips2019/environment.md:9-11]()

---

## Environment Configuration

The challenge uses the `L2M2019Env` class with specific configuration parameters that differ between rounds.

### Round 1 Configuration

```python
from osim.env import L2M2019Env

env = L2M2019Env(
    model='3D',           # 3D musculoskeletal model
    difficulty=2,         # Round 1 difficulty level
    project=True,         # Project observations
    obs_as_dict=True     # Return observations as dictionary
)
```

### Round 2 Configuration

```python
env = L2M2019Env(
    model='3D',
    difficulty=3,         # Round 2 difficulty level (higher)
    project=True,
    obs_as_dict=True
)
```

**Sources:** [docs/_docs/nips2019/environment.md:12](), [docs/_docs/nips2019/submission.md:12]()

---

## Human Model Specification

### Model Architecture

```mermaid
graph TB
    subgraph "Pelvis (Root)"
        Pelvis["Pelvis<br/>6 DOF external<br/>(position + orientation)"]
    end
    
    subgraph "Left Leg - 4 DOF"
        L_HipAbd["hip_abd_l<br/>(abduction)"]
        L_Hip["hip_l<br/>(extension)"]
        L_Knee["knee_l<br/>(extension)"]
        L_Ankle["ankle_l<br/>(plantar flexion)"]
    end
    
    subgraph "Right Leg - 4 DOF"
        R_HipAbd["hip_abd_r<br/>(abduction)"]
        R_Hip["hip_r<br/>(extension)"]
        R_Knee["knee_r<br/>(extension)"]
        R_Ankle["ankle_r<br/>(plantar flexion)"]
    end
    
    subgraph "Left Muscles - 11"
        L_Muscles["HAB, HAD, HFL<br/>GLU, HAM, RF<br/>VAS, BFSH, GAS<br/>SOL, TA"]
    end
    
    subgraph "Right Muscles - 11"
        R_Muscles["HAB, HAD, HFL<br/>GLU, HAM, RF<br/>VAS, BFSH, GAS<br/>SOL, TA"]
    end
    
    Pelvis --> L_HipAbd
    L_HipAbd --> L_Hip
    L_Hip --> L_Knee
    L_Knee --> L_Ankle
    
    Pelvis --> R_HipAbd
    R_HipAbd --> R_Hip
    R_Hip --> R_Knee
    R_Knee --> R_Ankle
    
    L_Muscles -.actuates.-> L_HipAbd
    L_Muscles -.actuates.-> L_Hip
    L_Muscles -.actuates.-> L_Knee
    L_Muscles -.actuates.-> L_Ankle
    
    R_Muscles -.actuates.-> R_HipAbd
    R_Muscles -.actuates.-> R_Hip
    R_Muscles -.actuates.-> R_Knee
    R_Muscles -.actuates.-> R_Ankle
```

### Muscle Groups and Functions

| Muscle Code | Full Name | Primary Function |
|------------|-----------|------------------|
| HAB | Hip Abductor | Hip abduction |
| HAD | Hip Adductor | Hip adduction |
| HFL | Hip Flexor | Hip flexion |
| GLU | Glutei | Hip extension |
| HAM | Hamstrings | Hip extension, knee flexion (biarticular) |
| RF | Rectus Femoris | Hip flexion, knee extension (biarticular) |
| VAS | Vastii | Knee extension |
| BFSH | Biceps Femoris Short Head | Knee flexion |
| GAS | Gastrocnemius | Knee flexion, ankle extension (biarticular) |
| SOL | Soleus | Ankle extension |
| TA | Tibialis Anterior | Ankle flexion |

**Model Summary:**
- **8 internal degrees of freedom** (4 per leg)
- **22 muscles** (11 per leg)
- **Action space:** \\([0,1]^{22}\\) representing muscle activations
- **Observation space:** 97D vector + 2×11×11 velocity target field

**Sources:** [docs/_docs/nips2019/environment.md:14-35](), [docs/_docs/nips2019/environment.md:88-93]()

---

## Round Structure and Progression

```mermaid
graph LR
    subgraph "Round 1: Baseline Locomotion"
        R1_Config["difficulty=2<br/>Duration: 10 sec<br/>Target: Right side only"]
        R1_VTgt["VTgtField version 0-1<br/>Forward sinks<br/>x_tgt > x_pel"]
        R1_Reward["R = R_alive + R_step<br/>No target bonus"]
        
        R1_Config --> R1_VTgt
        R1_VTgt --> R1_Reward
    end
    
    subgraph "Round 2: Full Navigation"
        R2_Config["difficulty=3<br/>Duration: 25 sec<br/>Target: Any direction"]
        R2_VTgt["VTgtField version 2-3<br/>Full 360° sinks<br/>Omnidirectional"]
        R2_Reward["R = R_alive + R_step + R_target<br/>Bonus: 500 points × 2"]
        
        R2_Config --> R2_VTgt
        R2_VTgt --> R2_Reward
    end
    
    R1_Reward -->|"Evaluation determines<br/>Round 2 parameters"| R2_Config
```

### Round 1: Establishing Baseline

**Objective:** Develop a controller that can follow velocity commands to the right side of the model.

**Configuration:**
- **Duration:** 10 seconds (1000 timesteps at Δt=0.01)
- **Target Generation:** Right-side targets only (\\(x_{tgt} > x_{pel}\\))
- **Difficulty:** `difficulty=2`
- **Termination:** Pelvis height < 0.6 meters or time limit

**Reward Structure:**
$$J(\pi) = R_{alive} + R_{step}$$

**Sources:** [docs/_docs/nips2019/environment.md:37-38, 42-59](), [docs/_docs/nips2019/environment.md:77]()

### Round 2: Full Navigation Challenge

**Objective:** Navigate to dynamically generated targets in any direction and maintain position.

**Configuration:**
- **Duration:** 25 seconds (2500 timesteps)
- **Target Generation:** Omnidirectional (full 360°)
- **Difficulty:** `difficulty=3`
- **Target Bonus:** Two opportunities to earn 500-point bonuses

**Reward Structure:**
$$J(\pi) = R_{alive} + R_{step} + R_{target}$$

**Target Bonus System:**
- Stay near target for 2-4 seconds → earn 500 points
- After first bonus, new target generated
- Can earn bonus up to 2 times per trial

**Rationale for 25 seconds:** Ensures successful solutions reach the second target, avoiding arbitrary gait phase termination that would introduce small but random reward differences.

**Sources:** [docs/_docs/nips2019/environment.md:61-68]()

---

## Reward Function Details

### Component Breakdown

```mermaid
graph TB
    subgraph "Survival Reward (All Rounds)"
        R_alive["R_alive = Σ r_alive<br/>r_alive = 0.1 per timestep"]
    end
    
    subgraph "Footstep Reward (All Rounds)"
        R_step["R_step = Σ(w_step·r_step - w_vel·c_vel - w_eff·c_eff)"]
        
        r_step["r_step = Δt_step<br/>(footstep duration)"]
        c_vel["c_vel = ||Σ(v_pel - v_tgt)Δt||<br/>(velocity deviation)"]
        c_eff["c_eff = ΣΣ A_m² Δt<br/>(effort cost)"]
        
        R_step --> r_step
        R_step --> c_vel
        R_step --> c_eff
    end
    
    subgraph "Target Bonus (Round 2 Only)"
        R_target["R_target = 500 points<br/>(per target reached)"]
        Condition["Stay near target:<br/>2-4 seconds"]
        
        Condition --> R_target
    end
    
    Total["J(π) = R_alive + R_step + R_target"]
    
    R_alive --> Total
    R_step --> Total
    R_target --> Total
```

### Mathematical Definitions

**Survival Reward (Per Timestep):**
$$r_{alive} = 0.1$$

**Footstep Reward Components:**
$$r_{step} = \sum_{i \in step_i} \Delta t_i = \Delta t_{step_i}$$

$$c_{vel} = \left\Vert \sum_{i \in step_i} (v_{pel} - v_{tgt})\Delta t_i \right\Vert$$

$$c_{eff} = \sum_{i \in step_i} \sum_{m}^{muscles} A_m^2 \Delta t_i$$

**Where:**
- \\(\Delta t_i = 0.01\\) sec (simulation timestep)
- \\(v_{pel}\\) = pelvis velocity
- \\(v_{tgt}\\) = target velocity from VTgtField
- \\(A_m\\) = muscle activation for muscle m
- \\(w_{step}, w_{vel}, w_{eff}\\) = weighting coefficients

### Reward Design Rationale

The footstep-based reward structure evaluates behaviors over complete step cycles rather than instantaneously, allowing natural within-step velocity variation that real humans exhibit. This design:
- Prevents over-penalization of transient velocity deviations
- Encourages stable, repeating gait patterns
- Rewards efficient muscle usage through the effort cost
- Aligns with biomechanical analysis conventions

**Sources:** [docs/_docs/nips2019/environment.md:48-58]()

---

## Velocity Target System

The challenge uses the `VTgtField` system to generate dynamic velocity targets. The difficulty parameter controls which version is used.

### Target Field Versions by Difficulty

| Difficulty | VTgtField Version | Description | Target Location |
|-----------|------------------|-------------|-----------------|
| 0 | VTgtConst | Constant velocity | N/A |
| 1 | VTgtSink (forward) | Single sink ahead | \\(x_{tgt} > x_{pel}\\) |
| 2 | VTgtSink (right) | Forward/right sinks | \\(x_{tgt} > x_{pel}\\) |
| 3 | VTgtSink (360°) | Omnidirectional sinks | Any direction |

### Local Velocity Map Observation

The observation includes a **2×11×11 velocity target field**:
- **Dimensions:** 2D vectors on 11×11 spatial grid
- **Coverage:** ±5 meters in both anterior-posterior and medial-lateral directions
- **Resolution:** 0.5 meter grid spacing
- **Interpretation:** Each grid cell contains (v_x, v_y) target velocity

**Example:** If global target is at position (5.4, -1.4) and pelvis is at (5.4, 0.0), the local map's center cell (0.0, 0.0) will show velocity vector pointing right (approximately [0, -1]).

**Testing Command:**
```bash
python -m envs.target.test_v_tgt
```

**Sources:** [docs/_docs/nips2019/environment.md:70-79]()

---

## Research Tracks

The challenge features two parallel research tracks with separate prize structures and evaluation criteria.

### Machine Learning Track

```mermaid
graph TB
    Qualify["Qualification:<br/>Top 50 in Round 1"]
    Submit["Submit paper in<br/>NeurIPS format"]
    Review["Review Board<br/>Lead: Xue Bin Peng"]
    
    Topics["Topics:<br/>• RL algorithms<br/>• Imitation learning<br/>• Reward design<br/>• Control structures"]
    
    Prizes["Prizes:<br/>• 2× NVIDIA GPU<br/>• $1,000 travel grant<br/>• NeurIPS Deep RL workshop acceptance"]
    
    Qualify --> Submit
    Submit --> Review
    Topics -.inform.-> Submit
    Review --> Prizes
```

**Qualification Requirements:**
1. Rank in top 50 of Round 1
2. Submit paper in [NeurIPS format](https://media.neurips.cc/Conferences/NeurIPS2019/Styles/neurips_2019.pdf)

**Topics of Interest:**
- **Reinforcement Learning:** Novel algorithms, improvements to existing methods (e.g., SAC, policy gradients)
- **Imitation Learning:** Learning from demonstrations, adversarial imitation
- **Reward Functions:** Designing rewards for natural behaviors
- **Control Structures:** Task-specific architectures (e.g., graph neural networks, hierarchical control)

**Review Criteria:**
- Novelty of machine learning approach
- Technical soundness
- Quality of experimental validation
- Clarity of presentation

**Prize Package:**
- 2× NVIDIA GPUs
- Travel grant up to $1,000 (to NeurIPS 2019 or Stanford)
- Paper acceptance into NeurIPS Deep RL workshop

**Sources:** [docs/_docs/nips2019/track_ML.md]()

### Neuromechanics Track

```mermaid
graph TB
    Qualify["Qualification:<br/>Top 50 in Round 1"]
    Submit["Submit paper in<br/>JNER format"]
    Review["Review Board<br/>Lead: Seungmoon Song"]
    
    Topics["Topics:<br/>• Motor control<br/>• Optimality principles<br/>• Biomechanics<br/>• Assistive devices<br/>• Gait pathology"]
    
    Prizes["Prizes:<br/>• Xsens MVN Awinda system<br/>• $1,000 travel grant<br/>• JNER publication (no fee)"]
    
    Qualify --> Submit
    Submit --> Review
    Topics -.inform.-> Submit
    Review --> Prizes
```

**Qualification Requirements:**
1. Rank in top 50 of Round 1
2. Submit paper in [JNER format](https://jneuroengrehab.biomedcentral.com/submission-guidelines/preparing-your-manuscript/research-articles)

**Topics of Interest:**
- **Motor Control:** Biologically plausible control models (e.g., reflex-based control, central pattern generators)
- **Optimality Principles:** Inverse optimization, objective functions for gait prediction
- **Musculoskeletal Biomechanics:** Effects of muscle properties, force generation
- **Assistive Devices:** Prosthetic leg design, exoskeleton optimization
- **Gait Pathology:** Muscle deficits, age-related changes, rehabilitation strategies

**Model Modification Permitted:** Participants may modify the human model or simulation environment as needed for their biomechanical study.

**Review Criteria:**
- Significance and relevance of biomechanical findings
- Scientific originality
- Methodological soundness
- Quality of presentation

**Prize Package:**
- [Xsens MVN Awinda](https://www.xsens.com/products/xsens-mvn-animate/) motion capture system with MVN Analyze software (1-year license)
- Travel grant up to $1,000 (to NeurIPS 2019 or Stanford)
- Paper acceptance (upon revision) to Journal of NeuroEngineering and Rehabilitation with no publication fee

**Sources:** [docs/_docs/nips2019/track_NM.md]()

---

## Submission Methods

Participants have two primary submission options for remote evaluation.

### Option 1: Docker Container Submission

```mermaid
graph LR
    Controller["Your Controller<br/>my_controller(obs)"]
    Dockerfile["Dockerfile<br/>neurips2019-learning-to-move-starter-kit"]
    Container["Docker Container<br/>Pre-configured environment"]
    AIcrowd["AIcrowd Platform<br/>Remote evaluation"]
    
    Controller --> Dockerfile
    Dockerfile --> Container
    Container --> AIcrowd
```

**Process:**
1. Package controller in Docker image using [starter kit](https://github.com/stanfordnmbl/neurips2019-learning-to-move-starter-kit)
2. Push to AIcrowd repository
3. Submit through [AIcrowd platform](https://github.com/AIcrowd/neurips2019-learning-to-move-starter-kit)

**Advantages:**
- Reproducible evaluation environment
- Includes all dependencies
- Full control over execution environment

**Sources:** [README.md:83-86](), [docs/_docs/nips2019/submission.md:10]()

### Option 2: HTTP Client Submission

```python
from osim.http.client import Client

# Initialize client
remote_base = "http://osim-rl-grader.aicrowd.com/"
aicrowd_token = "your_api_key_here"  # From https://www.aicrowd.com
client = Client(remote_base)

# Create environment
observation = client.env_create(aicrowd_token, env_id='L2M2019Env')

# Evaluation loop
while True:
    action = my_controller(observation)  # Your controller
    observation, reward, done, info = client.env_step(action)
    
    if done:
        observation = client.env_reset()
        if not observation:
            break

# Submit results
client.submit()
```

**Process Flow:**
1. Obtain API token from AIcrowd profile
2. Create `Client` instance with remote base URL
3. Call `client.env_create()` with token and environment ID
4. Execute control loop with `client.env_step()`
5. Finalize with `client.submit()`

**Advantages:**
- Controller code remains local
- Easier debugging during development
- No Docker expertise required

**Implementation:** [osim/http/client.py]() provides the `Client` class with methods:
- `env_create(token, env_id)` - Initialize remote environment
- `env_step(action)` - Execute action, get next state
- `env_reset()` - Reset episode
- `submit()` - Finalize submission

**Sources:** [examples/submission.py](), [README.md:84]()

### Evaluation Environment Parameters

Both submission methods evaluate using the Round 1 configuration:

```python
{
    'model': '3D',
    'difficulty': 2,
    'project': True,
    'obs_as_dict': True
}
```

Round 2 parameters are determined based on Round 1 performance.

**Sources:** [docs/_docs/nips2019/environment.md:37-38](), [docs/_docs/nips2019/submission.md:12]()

---

## Basic Usage Example

```python
from osim.env import L2M2019Env

# Create environment with visualization
env = L2M2019Env(visualize=True)

# Reset environment
observation = env.reset()

# Random action baseline (for testing)
for i in range(200):
    action = env.action_space.sample()  # Random muscle activations
    observation, reward, done, info = env.step(action)
    
    if done:
        break

# Your controller implementation
def my_controller(observation):
    # Process observation dict:
    # - observation['v_tgt_field']: 2x11x11 velocity target field
    # - observation['pelvis']: pelvis state (position, velocity, etc.)
    # - observation['joint_pos']: joint angles
    # - observation['joint_vel']: joint velocities
    # - observation['muscles']: muscle states
    # - observation['forces']: ground reaction forces
    
    # Return: action vector [0,1]^22 (muscle activations)
    action = ...  # Your control logic
    return action

# Training/evaluation loop
total_reward = 0.0
observation = env.reset()

for i in range(1000):
    action = my_controller(observation)
    observation, reward, done, info = env.step(action)
    total_reward += reward
    
    if done:
        break

print(f"Total reward: {total_reward}")
```

**Observation Structure:**

The `observation` dictionary contains:
- `v_tgt_field`: Shape (2, 11, 11) - Target velocity field
- `pelvis`: Pelvis state (position, orientation, velocity, angular velocity)
- `joint_pos`: Dictionary of joint angles
- `joint_vel`: Dictionary of joint velocities  
- `muscles`: Dictionary of muscle states (activation, fiber length, fiber velocity)
- `forces`: Ground reaction forces

**Action Space:**

Actions are 22-dimensional vectors in [0,1], representing muscle activations for:
- Left leg: HAB_l, HAD_l, HFL_l, GLU_l, HAM_l, RF_l, VAS_l, BFSH_l, GAS_l, SOL_l, TA_l
- Right leg: HAB_r, HAD_r, HFL_r, GLU_r, HAM_r, RF_r, VAS_r, BFSH_r, GAS_r, SOL_r, TA_r

**Sources:** [README.md:49-77](), [docs/_docs/nips2019/environment.md:70-93]()

---

## Experimental Data Integration

Unlike previous challenges, participants are explicitly permitted to use experimental motion capture and EMG data to bootstrap learning or validate controllers.

### Available Datasets

The documentation references several biomechanics studies:
- **Schwartz et al. (2008):** Normal walking data
- **Hamner et al. (2013):** Running biomechanics
- **John et al. (2013):** Disturbance response data

These datasets can provide:
- Joint angle trajectories
- Muscle activation patterns (EMG)
- Ground reaction forces
- Kinematic reference data

**Use Cases:**
- Imitation learning from demonstrations
- Reward function validation
- Control policy initialization
- Biomechanical model verification

**Sources:** [README.md:17](), Diagram 5 analysis from context

---

## Challenge Timeline and Evaluation

### Key Phases

```mermaid
gantt
    title NeurIPS 2019 Challenge Timeline
    dateFormat YYYY-MM-DD
    
    section Round 1
    Competition Period    :r1_comp, 2019-06-01, 90d
    Evaluation           :r1_eval, after r1_comp, 7d
    
    section Round 2
    Parameter Adjustment :r2_prep, after r1_eval, 7d
    Competition Period   :r2_comp, after r2_prep, 60d
    Evaluation          :r2_eval, after r2_comp, 7d
    
    section Research Tracks
    Paper Submission    :papers, after r2_eval, 30d
    Review Period       :review, after papers, 21d
    
    section Conference
    NeurIPS 2019        :neurips, 2019-12-08, 7d
```

### Evaluation Metrics

**Primary Metric:** Cumulative reward \\(J(\pi)\\) averaged over multiple trials

**Evaluation Protocol:**
- Multiple episodes with different random seeds
- Mean reward calculated across episodes
- Timeout handling for non-responsive controllers
- Deterministic target generation (seeded)

**Ranking:**
- Top 50 qualify for research track submissions
- Final rankings based on Round 2 performance
- Research track awards independent of final ranking

**Sources:** Inferred from challenge structure and [osim/redis/service.py]() evaluation logic

---

## Partners and Sponsors

The challenge is supported by leading industry and academic partners:

| Partner | Contribution |
|---------|-------------|
| Google Cloud | Computing infrastructure |
| DeepMind | Technical sponsorship |
| NVIDIA | GPU prizes (ML track) |
| Xsens | Motion capture system (Neuromechanics track) |
| Toyota Research Institute | Sponsorship |
| NCSRR (OpenSim) | Simulation platform |

**Sources:** [README.md:108-120]()

---

## References and Resources

### Official Documentation
- [Challenge Page](https://www.aicrowd.com/challenges/neurips-2019-learn-to-move-walk-around)
- [Full Documentation](http://osim-rl.stanford.edu/)
- [Docker Starter Kit](https://github.com/stanfordnmbl/neurips2019-learning-to-move-starter-kit)
- [AIcrowd Submission Kit](https://github.com/AIcrowd/neurips2019-learning-to-move-starter-kit)

### Related Wiki Pages
- [L2M2019Env (NeurIPS 2019)](#4.1) - Detailed environment implementation
- [VTgtField Class Architecture](#5.1) - Target generation system
- [L2M2019 Reward Structure](#6.1) - Reward calculation details
- [HTTP Client Submission](#7.1) - HTTP submission details
- [Docker Container Submission](#7.3) - Docker submission guide

### Code Entry Points
- Environment class: [osim/env/osim.py]() - `L2M2019Env`
- Target system: [osim/env/utils/target.py]() - `VTgtField`, `VTgtSink`
- HTTP client: [osim/http/client.py]() - `Client`
- Example submission: [examples/submission.py]()

**Sources:** [README.md:92-101]()

---

## Competition Rules

The organizers reserve the right to modify challenge rules as required to ensure fair competition and address unforeseen circumstances.

**Sources:** [README.md:88-90]()

---

# Page: NIPS 2018: AI for Prosthetics

# NIPS 2018: AI for Prosthetics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/faq.md](docs/_docs/faq.md)
- [docs/_docs/models/advanced.md](docs/_docs/models/advanced.md)
- [docs/_docs/models/index.md](docs/_docs/models/index.md)
- [docs/_docs/models/interface.md](docs/_docs/models/interface.md)
- [docs/_docs/nips2017/interface.md](docs/_docs/nips2017/interface.md)
- [docs/_docs/nips2018/evaluation.md](docs/_docs/nips2018/evaluation.md)
- [docs/_docs/nips2018/index.md](docs/_docs/nips2018/index.md)
- [docs/_docs/nips2018/interface.md](docs/_docs/nips2018/interface.md)
- [docs/_docs/nips2018/submission.md](docs/_docs/nips2018/submission.md)
- [docs/_docs/training.md](docs/_docs/training.md)
- [examples/under-construction/arm.py](examples/under-construction/arm.py)
- [examples/under-construction/arm2d.py](examples/under-construction/arm2d.py)
- [examples/under-construction/ddpg.keras-rl.py](examples/under-construction/ddpg.keras-rl.py)
- [examples/under-construction/newenv.py](examples/under-construction/newenv.py)
- [examples/under-construction/runenv.py](examples/under-construction/runenv.py)
- [examples/under-construction/train.arm.py](examples/under-construction/train.arm.py)
- [examples/under-construction/train.ddpg.py](examples/under-construction/train.ddpg.py)

</details>



## Purpose and Scope

This document describes the NIPS 2018 Challenge: AI for Prosthetics, which uses the `ProstheticsEnv` environment to task participants with developing controllers that enable a physiologically-based human model with a prosthetic leg to walk at requested velocities. This page covers the challenge objectives, environment configuration, reward structure, and submission process.

For information about other challenges, see [NIPS 2017: Learning to Run](#9.3) and [NeurIPS 2019: Learn to Move - Walk Around](#9.1). For general environment interface documentation, see [OsimEnv: Gym Interface](#3.2) and for the ProstheticsEnv implementation details, see [ProstheticsEnv (NIPS 2018)](#4.3).

---

## Challenge Overview

The NIPS 2018 challenge focuses on developing controllers for prosthetic devices to improve human movement. Participants build a function from the biomechanical model's state space to muscle activation space, enabling a model with a below-knee prosthesis to walk at requested velocities.

**Scientific Motivation**: Physics-based biomechanical simulations combined with reinforcement learning techniques can advance understanding of human-prosthesis interactions at low cost compared to physical prototyping. This accelerates prosthetic device development by allowing many design iterations to be tested virtually.

**Task**: Build a controller `a: S → A` that maps states to muscle activations such that the model's horizontal velocity `v_x` matches a target velocity (3 m/s in Round 1) as precisely as possible throughout the episode.

Sources: [docs/_docs/nips2018/index.md:1-26](), [docs/_docs/nips2018/evaluation.md:9-11]()

---

## ProstheticsEnv Environment

### Environment Architecture

```mermaid
graph TB
    subgraph "Class Hierarchy"
        GymEnv["gym.Env<br/>OpenAI Gym Interface"]
        OsimEnv["OsimEnv<br/>Base class<br/>reset/step/render"]
        ProstheticsEnv["ProstheticsEnv<br/>NIPS 2018 Challenge"]
    end
    
    subgraph "Configuration"
        ModelParam["Model Configuration<br/>• model: '3D' or '2D'<br/>• prosthetic: True/False<br/>• difficulty: 0, 1, 2<br/>• seed: Optional[int]"]
        
        ChangeModel["change_model()<br/>Modifies environment<br/>parameters"]
    end
    
    subgraph "Model Variants"
        Model3D["3D Model<br/>• Full 3-axis movement<br/>• 14 DOF<br/>• 19 muscles (prosthetic)<br/>• 22 muscles (no prosthetic)"]
        
        Model2D["2D Model<br/>• Fixed lateral axis<br/>• 15 muscles (prosthetic)<br/>• 18 muscles (no prosthetic)"]
    end
    
    subgraph "Episode Parameters"
        TimeLimit["Time Limit:<br/>300 iterations<br/>(3 seconds virtual)"]
        
        HeightLimit["Height Limit:<br/>Pelvis < 0.6 meters"]
    end
    
    GymEnv -.implements.-> OsimEnv
    OsimEnv --> ProstheticsEnv
    ProstheticsEnv --> ModelParam
    ModelParam --> ChangeModel
    ChangeModel --> Model3D
    ChangeModel --> Model2D
    ProstheticsEnv --> TimeLimit
    ProstheticsEnv --> HeightLimit
```

**ProstheticsEnv Class Diagram**

The `ProstheticsEnv` class extends `OsimEnv` and provides configurable model parameters through the `change_model()` method. The grading environment uses `difficulty=2`, `prosthetic=True`, `model='3D'` as the target configuration.

Sources: [docs/_docs/nips2018/interface.md:5-10](), [docs/_docs/models/index.md:34-43]()

---

## Model Configuration Options

The `change_model()` method allows switching between different environment configurations for progressive training strategies.

### Configuration Parameters

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `model` | str | `'3D'`, `'2D'` | 3D allows full directional movement; 2D fixes one lateral dimension preventing sideways falling |
| `prosthetic` | bool | `True`, `False` | Whether the right leg is a prosthesis |
| `difficulty` | int | `0`, `1`, `2` | Target velocity complexity (see below) |
| `seed` | Optional[int] | Any integer or `None` | RNG seed; `None` continues from previous seed |

### Difficulty Levels

**Difficulty 0**: The model must maintain a constant forward velocity of 3 meters per second. This is the simplest configuration used for initial training.

**Difficulty 1-2**: Reserved for future use or evaluation. The grading environment uses `difficulty=2`.

### Model Specifications

**3D Model with Prosthetic** (Grading Configuration):
- **Degrees of Freedom**: 14
- **Muscles**: 19
- **Movement**: Can move in all directions
- **Falling**: Can fall in any direction

**2D Model without Prosthetic** (Simplest Configuration):
- **Degrees of Freedom**: Variable
- **Muscles**: 18
- **Movement**: One dimension fixed (cannot fall sideways)
- **Falling**: Only forward/backward

### Usage Pattern

```python
from osim.env import ProstheticsEnv

env = ProstheticsEnv(visualize=True)

# Start with simplest configuration for initial training
env.change_model(model='2D', prosthetic=False, difficulty=0, seed=0)
env.reset()

# Progress to grading configuration
env.change_model(model='3D', prosthetic=True, difficulty=2, seed=None)
env.reset()  # Must call reset() after change_model()
```

**Important**: The `reset()` method must be called after `change_model()` to initialize the new configuration.

Sources: [docs/_docs/nips2018/interface.md:41-53]()

---

## Observation and Action Spaces

### Action Space

Actions represent muscle excitations in the continuous range `[0, 1]`.

**Action Vector Length**:
- **3D model without prosthesis**: 22 muscles
- **2D model without prosthesis**: 18 muscles  
- **3D model with prosthesis**: 19 muscles (grading configuration)
- **2D model with prosthesis**: 15 muscles

Each element in the action vector corresponds to a specific muscle's excitation level, where 0 represents no excitation and 1 represents maximum excitation.

### Observation Space

The observation is returned as either:
- **Vector** (when `project=True`): Flattened numeric array containing state information
- **Dictionary** (when `project=False`): Structured state description including:
  - Joint positions, velocities, and accelerations
  - Body positions, velocities, and accelerations  
  - Muscle states (activations, forces, lengths)
  - Center of mass information

The vectorized form (`project=True`) is standard for reinforcement learning algorithms.

Sources: [docs/_docs/nips2018/interface.md:25-33](), [docs/_docs/models/interface.md:28-45]()

---

## Reward Function: Round 1

### Objective Function

The reward at each timestep measures how closely the model's horizontal velocity matches the target velocity of 3 m/s:

$$r_t = 9 - |v_x(s_t) - 3|^2$$

where:
- $v_x(s_t)$ is the horizontal (x-axis) velocity component of the pelvis at time $t$
- The target velocity is 3 meters per second
- The baseline reward is 9 when velocity matches exactly
- Deviations are penalized quadratically

### Total Episode Reward

$$R_{total} = \sum_{t=1}^{T} (9 - |v_x(s_t) - 3|^2)$$

where $T$ is the final timestep when the episode terminates.

```mermaid
graph LR
    subgraph "Reward Calculation Pipeline"
        State["State s_t<br/>from OpenSim"]
        Pelvis["Extract pelvis<br/>velocity v_x"]
        Target["Target velocity:<br/>v_tgt = 3.0 m/s"]
        Deviation["Velocity deviation:<br/>Δv = v_x - v_tgt"]
        Penalty["Quadratic penalty:<br/>|Δv|²"]
        Reward["Timestep reward:<br/>r_t = 9 - |Δv|²"]
        Total["Episode reward:<br/>R = Σ r_t"]
    end
    
    State --> Pelvis
    Pelvis --> Deviation
    Target --> Deviation
    Deviation --> Penalty
    Penalty --> Reward
    Reward --> Total
```

**Reward Calculation Flow**

### Reward Properties

- **Maximum per step**: 9.0 (when velocity exactly matches 3 m/s)
- **Zero crossing**: Velocity deviations of ±3 m/s yield zero reward
- **Negative rewards**: Deviations greater than ±3 m/s produce negative rewards
- **Optimal strategy**: Maintain constant velocity of 3 m/s throughout the episode

Sources: [docs/_docs/nips2018/evaluation.md:13-19]()

---

## Episode Termination

An episode terminates when either condition is met:

### Termination Conditions

| Condition | Threshold | Description |
|-----------|-----------|-------------|
| **Maximum iterations** | 300 steps | Corresponds to 3 seconds in virtual time |
| **Pelvis height** | < 0.6 meters | Model has fallen or collapsed |

### Termination Logic

The `done` flag returned by `step()` indicates episode completion:

```python
observation, reward, done, info = env.step(action)

if done:
    # Episode has ended due to time limit or falling
    # Total reward for this episode is sum of all timestep rewards
    observation = env.reset()  # Start new episode
```

### Time Limit Calculation

- **Integration timestep**: 0.01 seconds (10 ms)
- **Maximum iterations**: 300
- **Maximum episode duration**: 300 × 0.01 = 3.0 seconds virtual time

This relatively short episode duration encourages controllers that can quickly achieve and maintain the target velocity.

Sources: [docs/_docs/nips2018/evaluation.md:15](), [docs/_docs/nips2018/interface.md:37]()

---

## Submission System

### HTTP Client Submission

Submissions to the NIPS 2018 challenge use the `osim.http.client.Client` class to interact with the remote grading environment hosted on crowdAI.

```mermaid
graph TB
    subgraph "Local Environment"
        Controller["Your Controller<br/>my_controller(obs)"]
        Client["osim.http.client.Client<br/>remote_base<br/>crowdai_token"]
    end
    
    subgraph "Remote Grading (crowdAI)"
        GraderEnv["ProstheticsEnv<br/>difficulty=2<br/>prosthetic=True<br/>model='3D'"]
        
        Trial1["Trial 1<br/>Random seed 1"]
        Trial2["Trial 2<br/>Random seed 2"]
        Trial3["Trial 3<br/>Random seed 3"]
        
        Scoring["Final Score<br/>Average of 3 trials"]
    end
    
    Controller --> Client
    Client -->|"env_create(token)"| GraderEnv
    GraderEnv --> Trial1
    GraderEnv --> Trial2
    GraderEnv --> Trial3
    Trial1 --> Scoring
    Trial2 --> Scoring
    Trial3 --> Scoring
    
    Client -->|"env_step(action)"| GraderEnv
    Client -->|"env_reset()"| GraderEnv
    Client -->|"submit()"| Scoring
```

**Submission Workflow Diagram**

### Submission Code Pattern

```python
import opensim as osim
from osim.http.client import Client

# Configuration
remote_base = "http://grader.crowdai.org:1729"
crowdai_token = "[YOUR_CROWD_AI_TOKEN_HERE]"

client = Client(remote_base)

# Create remote environment
observation = client.env_create(crowdai_token)

# Controller loop
while True:
    action = my_controller(observation)
    [observation, reward, done, info] = client.env_step(action, True)
    
    if done:
        observation = client.env_reset()
        if not observation:
            break  # All trials complete

# Submit final results
client.submit()
```

### Key Submission Details

**Authentication**: The `crowdai_token` is obtained from your profile page at [crowdai.org](https://www.crowdai.org/). This token authenticates your submission.

**Multiple Trials**: The grading environment automatically runs 3 trials with different random seeds to ensure controller robustness. The environment resets between trials, and the final score is computed as the average reward across all trials.

**Remote Execution**: The controller logic (`my_controller`) runs locally on your machine, while the OpenSim simulation runs on the crowdAI server. Only observations and actions are transmitted over HTTP.

**Network Protocol**:
- `env_create(token)` → Returns initial observation
- `env_step(action, project)` → Returns `[observation, reward, done, info]`
- `env_reset()` → Returns initial observation or `None` if all trials complete
- `submit()` → Finalizes submission and computes final score

Sources: [docs/_docs/nips2018/submission.md:1-37](), [docs/_docs/nips2018/evaluation.md:21-28]()

---

## Training Strategies

### Progressive Difficulty Training

The configurable model parameters enable a curriculum learning approach:

**Stage 1: Learn Basic Walking**
```python
env.change_model(model='2D', prosthetic=False, difficulty=0)
# Train controller on simplified 2D model without prosthesis
```

**Stage 2: Add Prosthesis**
```python
env.change_model(model='2D', prosthetic=True, difficulty=0)
# Adapt controller to prosthetic limb while maintaining 2D constraint
```

**Stage 3: Full 3D Movement**
```python
env.change_model(model='3D', prosthetic=True, difficulty=0)
# Learn balance and directional control in 3D space
```

**Stage 4: Target Configuration**
```python
env.change_model(model='3D', prosthetic=True, difficulty=2)
# Fine-tune for grading environment configuration
```

### Recommended Learning Approaches

**Deep Deterministic Policy Gradient (DDPG)**: The repository includes DDPG examples using `keras-rl` that can be adapted for ProstheticsEnv. See the training documentation at [Training your first model](#2) for DDPG implementation patterns.

**Local Testing**: Train and test controllers locally with `visualize=True` before submitting to remote evaluation:

```python
env = ProstheticsEnv(visualize=True)
env.change_model(model='3D', prosthetic=True, difficulty=2, seed=0)
observation = env.reset()

for i in range(300):
    action = my_controller(observation)
    observation, reward, done, info = env.step(action)
    if done:
        break
```

**Stochastic Robustness**: Since the grading environment uses different random seeds for each trial, controllers should be tested with multiple seeds during training to ensure generalization.

Sources: [docs/_docs/nips2018/interface.md:43](), [docs/_docs/training.md:1-46]()

---

## Challenge Rules and Timeline

### Evaluation Rounds

**Round 1**: Initial submission phase with the reward function documented above (velocity matching at 3 m/s).

**Round 2**: Top participants were required to resubmit solutions to prevent overfitting. The final ranking was based on Round 2 results with potentially modified evaluation criteria.

### Submission Rules

- Organizers reserve the right to modify challenge rules as required
- Top participants must resubmit in Round 2 for final evaluation
- Final ranking based exclusively on Round 2 performance

### Platform

The challenge was hosted on the **crowdAI** platform (now **AIcrowd**), with environment evaluation at `http://grader.crowdai.org:1729`. For current challenge information and registration, visit [crowdai.org/challenges/nips-2018-ai-for-prosthetics-challenge](https://www.crowdai.org/challenges/nips-2018-ai-for-prosthetics-challenge).

Sources: [docs/_docs/nips2018/evaluation.md:21-30](), [docs/_docs/nips2018/index.md:7]()

---

## Related Environments and Challenges

This challenge is part of a series of biomechanical control challenges:

- **NIPS 2017**: [Learning to Run](#9.3) - Running task with 18 muscles, 9 DOF
- **NIPS 2018**: AI for Prosthetics (this challenge) - Prosthetic control with 19 muscles, 14 DOF
- **NeurIPS 2019**: [Learn to Move - Walk Around](#9.1) - 3D locomotion with 22 muscles, 8 DOF

For detailed implementation of the ProstheticsEnv class, see [ProstheticsEnv (NIPS 2018)](#4.3).

---

# Page: NIPS 2017: Learning to Run

# NIPS 2017: Learning to Run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2017/interface.md](docs/_docs/nips2017/interface.md)
- [docs/_docs/nips2018/interface.md](docs/_docs/nips2018/interface.md)
- [examples/under-construction/arm.py](examples/under-construction/arm.py)
- [examples/under-construction/arm2d.py](examples/under-construction/arm2d.py)
- [examples/under-construction/ddpg.keras-rl.py](examples/under-construction/ddpg.keras-rl.py)
- [examples/under-construction/newenv.py](examples/under-construction/newenv.py)
- [examples/under-construction/runenv.py](examples/under-construction/runenv.py)
- [examples/under-construction/train.arm.py](examples/under-construction/train.arm.py)
- [examples/under-construction/train.ddpg.py](examples/under-construction/train.ddpg.py)
- [osim/http/__init__.py](osim/http/__init__.py)
- [osim/http/client.py](osim/http/client.py)
- [osim/models/gait9dof18musc.osim](osim/models/gait9dof18musc.osim)

</details>



## Purpose and Scope

This document describes the **Learning to Run** challenge from NIPS 2017, the first reinforcement learning competition hosted on the osim-rl platform. It covers the `L2RunEnv` environment, the `gait9dof18musc.osim` biomechanical model, challenge objectives, difficulty modes, reward structure, and submission methods.

For the subsequent NIPS 2018 prosthetics challenge, see [NIPS 2018: AI for Prosthetics](#9.2). For the 2019 navigation challenge, see [NeurIPS 2019: Learn to Move - Walk Around](#9.1). For general environment architecture details, see [Core Architecture](#3).

---

## Challenge Overview

The NIPS 2017: Learning to Run challenge focused on training a biomechanically realistic 2D human model to run as far as possible. This was the inaugural challenge for the osim-rl framework and established the foundation for subsequent competitions.

**Key Challenge Parameters:**

| Parameter | Value |
|-----------|-------|
| Environment Class | `L2RunEnv` |
| Model File | `gait9dof18musc.osim` |
| Degrees of Freedom | 9 |
| Muscles | 18 |
| Episode Length | 1000 steps (~10 seconds) |
| Timestep | 0.01 seconds |
| Objective | Maximize distance traveled |
| Evaluation Difficulty | 2 (obstacles + muscle strength variation) |

**Sources:** [docs/_docs/nips2017/interface.md:1-45]()

---

## Environment Instantiation

The `L2RunEnv` class provides the interface to the running environment:

```python
from osim.env import L2RunEnv

env = L2RunEnv(visualize=True)
observation = env.reset(difficulty=2, seed=None, project=True)
```

**Constructor Parameters:**
- `visualize` (bool): Enable/disable OpenSim visualizer

**Reset Method Signature:**
- `difficulty` (int): Challenge difficulty level (0, 1, or 2)
- `seed` (int or None): Random number generator seed
- `project` (bool): Return vectorized observation (required for NIPS 2017)

**Sources:** [docs/_docs/nips2017/interface.md:5-28]()

---

## Biomechanical Model Architecture

The `gait9dof18musc.osim` model represents a planar (2D) human musculoskeletal system derived from the Delp et al. (1990) lower extremity model.

```mermaid
graph TB
    subgraph "Skeletal Structure"
        Ground["ground<br/>(fixed)"]
        Pelvis["pelvis<br/>mass: 11.777 kg"]
        FemurR["femur_r<br/>mass: 9.301 kg"]
        TibiaR["tibia_r<br/>mass: 3.708 kg"]
        TalusR["talus_r<br/>mass: 0.1 kg"]
        CalcnR["calcn_r<br/>(foot)<br/>mass: 1.25 kg"]
        ToesR["toes_r"]
        
        Ground -->|"PlanarJoint<br/>3 DOF"| Pelvis
        Pelvis -->|"PinJoint<br/>hip_flexion_r"| FemurR
        FemurR -->|"CustomJoint<br/>knee_angle_r"| TibiaR
        TibiaR -->|"PinJoint<br/>ankle_angle_r"| TalusR
        TalusR -->|"WeldJoint<br/>subtalar_r"| CalcnR
    end
    
    subgraph "Degrees of Freedom"
        DOF1["pelvis_tilt<br/>rotational"]
        DOF2["pelvis_tx<br/>translational"]
        DOF3["pelvis_ty<br/>translational"]
        DOF4["hip_flexion_r"]
        DOF5["hip_flexion_l"]
        DOF6["knee_angle_r"]
        DOF7["knee_angle_l"]
        DOF8["ankle_angle_r"]
        DOF9["ankle_angle_l"]
    end
    
    subgraph "Muscle Groups (18 total)"
        HipFlex["Hip Flexors<br/>iliopsoas, rect_fem"]
        HipExt["Hip Extensors<br/>glut_max, hamstrings"]
        KneeExt["Knee Extensors<br/>vasti"]
        KneeFlex["Knee Flexors<br/>hamstrings, bifemsh"]
        AnklePF["Ankle Plantarflexors<br/>gastroc, soleus"]
        AnkleDF["Ankle Dorsiflexors<br/>tib_ant"]
    end
```

**Joint Coordinate Ranges:**

| Joint | Type | Range | Description |
|-------|------|-------|-------------|
| `pelvis_tilt` | Rotational | [-π/2, π/2] rad | Forward/backward tilt |
| `pelvis_tx` | Translational | [-5, 5] m | Horizontal position |
| `pelvis_ty` | Translational | [-1, 2] m | Vertical position |
| `hip_flexion_r/l` | Rotational | [-2.09, 2.09] rad | Hip flexion/extension |
| `knee_angle_r/l` | Rotational | [-2.09, 0.175] rad | Knee flexion |
| `ankle_angle_r/l` | Rotational | [-π/2, π/2] rad | Ankle dorsi/plantarflexion |

**Sources:** [osim/models/gait9dof18musc.osim:1-800](), [docs/_docs/nips2017/interface.md:1-45]()

---

## Observation Space

The observation vector contains 41 elements describing the biomechanical state. When `project=True` is specified in `reset()` and `step()`, a flattened numpy array is returned (required for NIPS 2017 challenge).

**Observation Components:**

```mermaid
graph LR
    subgraph "State Description Dictionary"
        BodyPos["body_pos<br/>Body positions"]
        BodyVel["body_vel<br/>Body velocities"]
        BodyPosRot["body_pos_rot<br/>Body orientations"]
        BodyVelRot["body_vel_rot<br/>Angular velocities"]
        JointPos["joint_pos<br/>Joint angles"]
        JointVel["joint_vel<br/>Joint velocities"]
        MuscleInfo["Muscle states<br/>forces, lengths, velocities"]
        MassCenter["mass_center_pos<br/>mass_center_vel"]
    end
    
    subgraph "Flattened Observation Vector"
        ObsVec["41-element numpy array<br/>continuous values"]
    end
    
    BodyPos --> ObsVec
    BodyVel --> ObsVec
    BodyPosRot --> ObsVec
    BodyVelRot --> ObsVec
    JointPos --> ObsVec
    JointVel --> ObsVec
    MuscleInfo --> ObsVec
    MassCenter --> ObsVec
```

The observation includes positions, velocities, joint angles, and muscle states for relevant body parts (pelvis, femur, tibia, talus, foot). The complete state description is accessible via `get_state_desc()` for debugging and analysis.

**Sources:** [docs/_docs/nips2017/interface.md:26-28](), [docs/_docs/nips2017/interface.md:38-40]()

---

## Action Space

The action space consists of 18 continuous values representing muscle excitations.

**Action Specification:**

| Property | Value |
|----------|-------|
| Dimensionality | 18 |
| Value Range | [0, 1] |
| Type | Continuous muscle activations |

Each action value corresponds to the excitation level of one muscle. The muscles are controlled bilaterally (left and right legs), covering:
- Hip flexors and extensors
- Knee extensors and flexors  
- Ankle plantarflexors and dorsiflexors

**Step Method:**
```python
observation, reward, done, info = env.step(action, project=True)
```

where `action` is a list or numpy array of length 18 with values in [0, 1].

**Sources:** [docs/_docs/nips2017/interface.md:30-44]()

---

## Reward Function

The reward at each timestep is calculated as the change in pelvis position along the x-axis (forward direction) minus a penalty for ligament forces.

```mermaid
graph TB
    subgraph "Reward Calculation Flow"
        PrevState["Previous State<br/>pelvis_tx_prev"]
        CurrState["Current State<br/>pelvis_tx_curr"]
        LigForces["Ligament Forces<br/>Joint limit penalties"]
        
        DeltaX["Δx = pelvis_tx_curr - pelvis_tx_prev"]
        LigPenalty["Ligament Penalty<br/>Σ(ligament_forces)"]
        
        Reward["reward = Δx - ligament_penalty"]
        
        PrevState --> DeltaX
        CurrState --> DeltaX
        LigForces --> LigPenalty
        
        DeltaX --> Reward
        LigPenalty --> Reward
    end
```

**Reward Components:**

1. **Distance Reward:** The forward displacement of the pelvis center of mass along the x-axis
   - Positive values indicate forward movement
   - Negative values indicate backward movement

2. **Ligament Penalty:** Penalizes joint constraint violations
   - Applied when joints reach their limits
   - Encourages biomechanically realistic movement patterns

The cumulative reward over an episode represents the total distance traveled (in meters) adjusted for movement quality.

**Sources:** [docs/_docs/nips2017/interface.md:40-42]()

---

## Difficulty Levels

The challenge defines three difficulty levels that progressively add complexity to the running task:

```mermaid
graph TB
    subgraph "Difficulty Progression"
        D0["Difficulty 0<br/>No Obstacles<br/>Normal muscle strength"]
        D1["Difficulty 1<br/>3 Random Obstacles<br/>Normal muscle strength"]
        D2["Difficulty 2<br/>3 Random Obstacles<br/>Variable muscle strength"]
        
        D0 -->|"Add obstacles"| D1
        D1 -->|"Add strength variation"| D2
    end
    
    subgraph "Difficulty 0 Features"
        D0F1["• Flat terrain"]
        D0F2["• No perturbations"]
        D0F3["• Baseline for training"]
    end
    
    subgraph "Difficulty 1 Features"
        D1F1["• 3 spherical obstacles"]
        D1F2["• Random positions"]
        D1F3["• Fixed in ground"]
    end
    
    subgraph "Difficulty 2 Features (Evaluation)"
        D2F1["• 3 spherical obstacles"]
        D2F2["• Random positions"]
        D2F3["• Psoas muscle strength: z × 100%"]
        D2F4["• z ~ N(1.0, 0.1)"]
    end
    
    D0 -.-> D0F1
    D1 -.-> D1F1
    D2 -.-> D2F1
```

**Difficulty Level Details:**

| Level | Obstacles | Muscle Variation | Use Case |
|-------|-----------|------------------|----------|
| 0 | None | None | Initial training, baseline |
| 1 | 3 random spheres | None | Obstacle avoidance training |
| 2 | 3 random spheres | Psoas strength: N(100%, 10%) | **Official evaluation** |

**Difficulty 2 Muscle Variation:**
- Affects psoas muscles (hip flexors)
- Strength multiplier drawn from normal distribution
- Mean: 100% (normal strength)
- Standard deviation: 10%
- Applied at episode start, fixed during episode

**Training Strategy:**
The documentation recommends starting with difficulty 0 to establish basic running behavior, then progressively training on higher difficulties.

**Sources:** [docs/_docs/nips2017/interface.md:17-24]()

---

## Termination Conditions

An episode terminates when either of two conditions is met:

**Termination Criteria:**

```mermaid
graph TB
    Step["Environment Step"]
    CheckSteps{"Step count<br/>≥ 1000?"}
    CheckHeight{"Pelvis height<br/>< 0.65 m?"}
    Done["done = True<br/>Episode ends"]
    Continue["done = False<br/>Continue episode"]
    
    Step --> CheckSteps
    CheckSteps -->|"Yes"| Done
    CheckSteps -->|"No"| CheckHeight
    CheckHeight -->|"Yes"| Done
    CheckHeight -->|"No"| Continue
```

1. **Maximum Steps:** 1000 iterations reached (~10 seconds of simulated time)
   - Each timestep represents 0.01 seconds
   - Full episode duration: 10 seconds

2. **Pelvis Height:** Pelvis drops below 0.65 meters
   - Indicates falling or loss of upright posture
   - Early termination reduces compute time for failed attempts

**Implementation:**
The `done` flag is returned by `env.step()` and signals when to call `env.reset()`.

**Sources:** [docs/_docs/nips2017/interface.md:42-44]()

---

## Submission System

Solutions for the NIPS 2017 challenge were submitted using the HTTP client interface to communicate with the grading server.

```mermaid
sequenceDiagram
    participant Controller
    participant Client as "osim.http.client.Client"
    participant Server as "grader.crowdai.org:1729"
    
    Controller->>Client: Client(remote_base)
    Controller->>Client: env_create(token, env_id="Run")
    Client->>Server: POST /v1/envs/ {token, env_id, version}
    Server->>Client: {instance_id}
    Client->>Client: env_monitor_start()
    Client->>Server: env_reset()
    Server->>Client: observation
    
    loop Episode
        Controller->>Client: env_step(action)
        Client->>Server: POST /v1/envs/{instance_id}/step/ {action}
        Server->>Client: {observation, reward, done, info}
        
        alt done == True
            Controller->>Client: env_reset()
            Client->>Server: POST /v1/envs/{instance_id}/reset/
            Server->>Client: observation
        end
    end
    
    Controller->>Client: submit()
    Client->>Server: POST /v1/envs/{instance_id}/monitor/close/
    Server->>Client: {reward: total_score}
    Client->>Server: POST /v1/envs/{instance_id}/close/
```

**Submission Code Pattern:**

```python
from osim.http.client import Client

# Initialize client
remote_base = 'http://grader.crowdai.org:1729'
client = Client(remote_base)

# Create environment with token
observation = client.env_create(token='YOUR_TOKEN', env_id='Run')

# Interaction loop
while True:
    action = controller.get_action(observation)
    observation, reward, done, info = client.env_step(action)
    
    if done:
        observation = client.env_reset()
        if not observation:
            break  # All trials completed

# Submit final results
client.submit()
```

**Client Methods:**

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `env_create()` | `token`, `env_id="Run"` | Initial observation | Authenticate and initialize environment |
| `env_step()` | `action`, `render=False` | `[observation, reward, done, info]` | Execute one timestep |
| `env_reset()` | None | observation | Start new episode |
| `submit()` | None | None | Finalize submission and get score |

**Grading Process:**
- The server runs multiple trials (typically 3)
- Each trial uses different random seeds
- Final score is the mean cumulative reward across trials
- Server runs with `difficulty=2` and `project=True`

**Sources:** [osim/http/client.py:13-109](), [examples/under-construction/ddpg.keras-rl.py:92-112]()

---

## Training Examples

The repository includes example scripts demonstrating different training approaches for the L2RunEnv.

### Basic Random Agent

```python
from osim.env import L2RunEnv

env = L2RunEnv(visualize=True)
observation = env.reset()

for i in range(200):
    action = env.action_space.sample()  # Random actions
    observation, reward, done, info = env.step(action)
    
    if done:
        env.reset()
```

**Sources:** [examples/under-construction/runenv.py:1-13]()

### DDPG Training with keras-rl

The repository provides a complete DDPG (Deep Deterministic Policy Gradient) training script:

```mermaid
graph TB
    subgraph "DDPG Training Architecture"
        Env["L2RunEnv"]
        
        Actor["Actor Network<br/>Input: 41 obs dims<br/>Output: 18 actions<br/>Activation: sigmoid"]
        Critic["Critic Network<br/>Input: obs + action<br/>Output: Q-value<br/>Activation: linear"]
        
        Memory["SequentialMemory<br/>limit: 100,000<br/>window_length: 1"]
        Noise["OrnsteinUhlenbeckProcess<br/>θ=0.15, μ=0, σ=0.2"]
        
        Agent["DDPGAgent<br/>γ=0.99<br/>target_model_update=1e-3"]
        
        Env --> Agent
        Actor --> Agent
        Critic --> Agent
        Memory --> Agent
        Noise --> Agent
    end
```

**Actor Network Architecture:**
- Input: Flattened observation (41 dimensions)
- Hidden layers: 3 × Dense(32) with ReLU activation
- Output: Dense(18) with sigmoid activation (muscle activations)

**Critic Network Architecture:**
- Input: Concatenated action (18) and observation (41)
- Hidden layers: 3 × Dense(64) with ReLU activation
- Output: Dense(1) with linear activation (Q-value)

**Training Configuration:**
- Memory buffer: 100,000 transitions
- Exploration noise: Ornstein-Uhlenbeck process
- Discount factor (γ): 0.99
- Target network update: Soft update with τ=1e-3
- Optimizer: Adam with learning rate 0.001

**Sources:** [examples/under-construction/ddpg.keras-rl.py:1-119]()

### Baselines DDPG Training

An alternative implementation using OpenAI Baselines with MPI support:

**Key Features:**
- Multi-process training with MPI
- Adaptive parameter noise or action noise
- Layer normalization options
- Observation and return normalization
- Configurable network architectures

**Training Command Pattern:**
```bash
mpirun -np 4 python train.ddpg.py \
    --seed 0 \
    --noise-type adaptive-param_0.2 \
    --layer-norm \
    --nb-epochs 500 \
    --nb-epoch-cycles 20
```

**Sources:** [examples/under-construction/train.ddpg.py:1-139]()

---

## Historical Significance

The NIPS 2017: Learning to Run challenge was the first biomechanics-based reinforcement learning competition and established several precedents:

1. **Realistic Musculoskeletal Models:** Used research-grade OpenSim models rather than simplified physics
2. **High-Dimensional Control:** 18 muscle activations required coordinated control strategies
3. **Biomechanical Constraints:** Natural movement patterns enforced through muscle properties and joint limits
4. **Remote Evaluation:** HTTP-based submission system for fair comparison

This challenge demonstrated the feasibility of training RL agents on physiologically realistic models and paved the way for subsequent competitions with increased complexity (prosthetics in 2018, 3D navigation in 2019).

**Progression to Future Challenges:**

| Challenge | Year | DOF | Muscles | Key Innovation |
|-----------|------|-----|---------|----------------|
| Learning to Run | 2017 | 9 | 18 | Baseline running task |
| AI for Prosthetics | 2018 | 14 | 19 | Prosthetic control, velocity tracking |
| Learn to Move | 2019 | 8 | 22 | 3D navigation, dynamic targets |

**Sources:** [osim/models/gait9dof18musc.osim:1-10](), [docs/_docs/nips2017/interface.md:1-45]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)
- [tests/test.env.py](tests/test.env.py)
- [tests/test.manager.py](tests/test.manager.py)
- [tests/test.obstacles.py](tests/test.obstacles.py)
- [tests/test.rollback.py](tests/test.rollback.py)
- [tests/test.segfault.py](tests/test.segfault.py)
- [tests/test.simulation.py](tests/test.simulation.py)

</details>



## Purpose and Scope

This page covers advanced usage patterns for researchers and developers who need to extend osim-rl functionality beyond standard simulation workflows. Topics include state management for trajectory replay and error recovery, creating custom environments with new reward functions and observations, integrating experimental motion capture data, and modifying OpenSim model files.

For standard environment usage and basic simulation, see [Environments Reference](#4). For details on the control approaches available in the repository, see [Control Approaches](#8).

---

## Overview of Advanced Capabilities

The osim-rl framework provides four main extension points for advanced users:

| Capability | Primary Use Cases | Key Classes/Methods | Detail Page |
|------------|-------------------|---------------------|-------------|
| **State Management** | Trajectory replay, error recovery, parallel evaluation | `OsimModel.get_state()`, `OsimModel.set_state()` | [10.1](#10.1) |
| **Custom Environments** | New reward functions, novel observations, different tasks | Extend `OsimEnv`, override `get_reward()`, `is_done()` | [10.2](#10.2) |
| **Experimental Data** | Bootstrapping learning, validation, imitation | Motion capture from Schwartz 2008, Hamner 2013 | [10.3](#10.3) |
| **Model Modification** | New body geometries, muscle properties, joint constraints | `.osim` XML files, OpenSim API | [10.4](#10.4) |

**Sources:** [osim/env/osim.py:1-366](), [envs/target/v_tgt_field.py:1-372]()

---

## System Architecture for Advanced Usage

The following diagram shows how the advanced capabilities integrate with the core simulation system:

```mermaid
graph TB
    subgraph "Core System"
        OsimModel["OsimModel<br/>osim/env/osim.py:19-257"]
        OsimEnv["OsimEnv<br/>osim/env/osim.py:266-360"]
        OpenSimState["opensim.State<br/>C++ Object"]
    end
    
    subgraph "State Management (10.1)"
        GetState["get_state()<br/>:243-244"]
        SetState["set_state(state)<br/>:246-249"]
        StateStore["State Storage<br/>For Rollback"]
    end
    
    subgraph "Custom Environment (10.2)"
        CustomEnv["CustomEnv<br/>Extends OsimEnv"]
        GetReward["get_reward()<br/>Must Override"]
        IsDone["is_done()<br/>Must Override"]
        GetObs["get_observation()<br/>Optional Override"]
    end
    
    subgraph "Model Customization (10.4)"
        OsimFile[".osim XML Files<br/>models/"]
        ModelLoad["opensim.Model<br/>:42"]
        BodySet["model.getBodySet()"]
        MuscleSet["model.getMuscles()"]
        JointSet["model.getJointSet()"]
    end
    
    subgraph "Target System Example"
        VTgtField["VTgtField<br/>envs/target/v_tgt_field.py"]
        VTgtSink["VTgtSink<br/>Sink-based targets"]
        VTgtConst["VTgtConst<br/>Constant velocity"]
    end
    
    OsimModel --> OpenSimState
    OsimModel --> GetState
    OsimModel --> SetState
    GetState --> StateStore
    StateStore --> SetState
    
    OsimEnv --> OsimModel
    CustomEnv --> OsimEnv
    CustomEnv --> GetReward
    CustomEnv --> IsDone
    CustomEnv --> GetObs
    
    OsimFile --> ModelLoad
    ModelLoad --> OsimModel
    OsimModel --> BodySet
    OsimModel --> MuscleSet
    OsimModel --> JointSet
    
    VTgtField --> VTgtSink
    VTgtField --> VTgtConst
    CustomEnv -.can use.-> VTgtField
```

**Sources:** [osim/env/osim.py:19-360](), [envs/target/v_tgt_field.py:11-372]()

---

## State Management Workflow

The state management system allows precise control over simulation state through `opensim.State` objects:

```mermaid
sequenceDiagram
    participant User
    participant OsimEnv
    participant OsimModel
    participant Manager as "opensim.Manager"
    participant State as "opensim.State"
    
    User->>OsimEnv: reset()
    OsimEnv->>OsimModel: reset()
    OsimModel->>State: initializeState()
    
    User->>OsimModel: get_state()
    OsimModel->>State: opensim.State(self.state)
    State-->>User: state_copy
    Note over User: Store for later
    
    loop Simulation Steps
        User->>OsimEnv: step(action)
        OsimEnv->>OsimModel: actuate(action)
        OsimModel->>OsimModel: integrate()
        OsimModel->>Manager: integrate(time)
        Manager->>State: Update state
    end
    
    Note over User: Error or need rollback
    User->>OsimModel: set_state(state_copy)
    OsimModel->>State: self.state = state
    OsimModel->>Manager: reset_manager()
    Note over User: Continue from saved state
```

**Key Methods:**
- `OsimModel.get_state()` [osim/env/osim.py:243-244](): Returns a copy of the current `opensim.State` object
- `OsimModel.set_state(state)` [osim/env/osim.py:246-249](): Restores simulation to a previously saved state
- `OsimModel.reset_manager()` [osim/env/osim.py:230-233](): Reinitializes the integration manager after state changes

**Sources:** [osim/env/osim.py:230-257](), [tests/test.rollback.py:1-21]()

---

## Custom Environment Extension Points

Creating custom environments requires extending `OsimEnv` and implementing specific methods:

```mermaid
classDiagram
    class OsimEnv {
        +osim_model: OsimModel
        +action_space
        +observation_space
        +get_reward()* 
        +is_done() bool
        +get_observation() list
        +get_observation_dict() dict
        +reset() obs
        +step(action) tuple
        #load_model(path)
        #get_state_desc() dict
    }
    
    class L2M2019Env {
        +difficulty: int
        +vtgt: VTgtField
        +footstep: dict
        +get_reward() float
        +is_done() bool
        +get_observation() list[339]
        +update_footstep()
        +init_reward()
    }
    
    class CustomEnv {
        <<Your Implementation>>
        +get_reward() float
        +is_done() bool
        +get_observation() list
        +custom_logic()
    }
    
    OsimEnv <|-- L2M2019Env
    OsimEnv <|-- CustomEnv
    
    note for OsimEnv "Base class provides:<br/>- Model loading<br/>- State management<br/>- Step/reset interface"
    note for L2M2019Env "Example implementation:<br/>- Footstep rewards<br/>- VTgtField integration<br/>- 339-dim observation"
    note for CustomEnv "Must implement:<br/>- get_reward()<br/>- is_done()<br/>Optional:<br/>- get_observation()"
```

**Required Overrides:**
1. `get_reward()` [osim/env/osim.py:286-287](): Compute reward from current state
2. `is_done()` [osim/env/osim.py:289-290](): Determine episode termination

**Optional Overrides:**
1. `get_observation()` [osim/env/osim.py:320-323](): Transform `state_desc` to observation vector
2. `get_observation_space_size()` [osim/env/osim.py:328-329](): Define observation dimensionality
3. `load_model(model_path)` [osim/env/osim.py:297-312](): Custom model initialization

**Sources:** [osim/env/osim.py:266-360](), [osim/env/osim.py:367-878]()

---

## State Description Structure

All environments have access to a comprehensive state description through `get_state_desc()`:

```mermaid
graph LR
    subgraph "State Description Dictionary"
        StateDesc["state_desc<br/>(dict)"]
        
        subgraph "Joint Data"
            JointPos["joint_pos<br/>{name: [values]}"]
            JointVel["joint_vel<br/>{name: [values]}"]
            JointAcc["joint_acc<br/>{name: [values]}"]
        end
        
        subgraph "Body Data"
            BodyPos["body_pos<br/>{name: [x,y,z]}"]
            BodyVel["body_vel<br/>{name: [vx,vy,vz]}"]
            BodyPosRot["body_pos_rot<br/>{name: [rx,ry,rz]}"]
        end
        
        subgraph "Muscle Data"
            Muscles["muscles<br/>{name: dict}"]
            Activation["activation"]
            FiberLength["fiber_length"]
            FiberVelocity["fiber_velocity"]
            FiberForce["fiber_force"]
        end
        
        subgraph "Force Data"
            Forces["forces<br/>{name: [values]}"]
        end
        
        subgraph "Marker Data"
            Markers["markers<br/>{name: dict}"]
            MarkerPos["pos: [x,y,z]"]
            MarkerVel["vel: [vx,vy,vz]"]
        end
        
        subgraph "Miscellaneous"
            Misc["misc"]
            MassCenter["mass_center_pos"]
            MassCenterVel["mass_center_vel"]
        end
    end
    
    StateDesc --> JointPos
    StateDesc --> JointVel
    StateDesc --> JointAcc
    StateDesc --> BodyPos
    StateDesc --> BodyVel
    StateDesc --> BodyPosRot
    StateDesc --> Muscles
    StateDesc --> Forces
    StateDesc --> Markers
    StateDesc --> Misc
    
    Muscles --> Activation
    Muscles --> FiberLength
    Muscles --> FiberVelocity
    Muscles --> FiberForce
    
    Markers --> MarkerPos
    Markers --> MarkerVel
    
    Misc --> MassCenter
    Misc --> MassCenterVel
```

**Computation:** The state description is computed once per timestep and cached in `OsimModel.compute_state_desc()` [osim/env/osim.py:122-192](). Access through `get_state_desc()` [osim/env/osim.py:194-199]() returns the cached version.

**Sources:** [osim/env/osim.py:122-199]()

---

## OpenSim Model Component Access

`OsimModel` provides direct access to all OpenSim components:

| Component | Access Method | Returns | Common Use Cases |
|-----------|---------------|---------|------------------|
| Bodies | `get_body(name)` [osim/env/osim.py:206-207]() | `opensim.Body` | Position, velocity, transforms |
| Joints | `get_joint(name)` [osim/env/osim.py:209-210]() | `opensim.Joint` | Coordinate values, limits |
| Muscles | `get_muscle(name)` [osim/env/osim.py:212-213]() | `opensim.Muscle` | Activation, force, length |
| Markers | `get_marker(name)` [osim/env/osim.py:215-216]() | `opensim.Marker` | Motion capture points |
| Contact Geometry | `get_contact_geometry(name)` [osim/env/osim.py:218-219]() | `opensim.ContactGeometry` | Collision detection |
| Forces | `get_force(name)` [osim/env/osim.py:221-222]() | `opensim.Force` | Ground reaction forces |

**Component Sets:** Available as attributes on `OsimModel`:
- `muscleSet` [osim/env/osim.py:49]()
- `forceSet` [osim/env/osim.py:50]()
- `bodySet` [osim/env/osim.py:51]()
- `jointSet` [osim/env/osim.py:52]()
- `markerSet` [osim/env/osim.py:53]()
- `contactGeometrySet` [osim/env/osim.py:54]()

**Sources:** [osim/env/osim.py:49-222]()

---

## Creating Custom Target Systems

The `VTgtField` system demonstrates how to create custom task objectives:

```mermaid
graph TB
    subgraph "VTgtField System Architecture"
        VTgtField["VTgtField<br/>Main controller"]
        
        subgraph "Base Class"
            VTgt0["VTgt0<br/>Abstract base<br/>:230-309"]
            CreateMap["_generate_grid()<br/>Create coordinate grid"]
            GetVtgt["get_vtgt(xy)<br/>Query at position"]
            GetField["get_vtgt_field_local(pose)<br/>Get local field"]
        end
        
        subgraph "Implementations"
            VTgtSink["VTgtSink<br/>Sink targets<br/>:311-351"]
            VTgtConst["VTgtConst<br/>Constant velocity<br/>:353-371"]
        end
        
        subgraph "Interpolation"
            VtgtInterpX["vtgt_interp_x<br/>scipy.interpolate.interp2d"]
            VtgtInterpY["vtgt_interp_y<br/>scipy.interpolate.interp2d"]
        end
    end
    
    VTgtField --> VTgt0
    VTgt0 <|-- VTgtSink
    VTgt0 <|-- VTgtConst
    
    VTgt0 --> CreateMap
    VTgt0 --> GetVtgt
    VTgt0 --> GetField
    
    GetVtgt --> VtgtInterpX
    GetVtgt --> VtgtInterpY
    GetField --> VtgtInterpX
    GetField --> VtgtInterpY
```

**Key Design Patterns:**

1. **Grid-based Representation:** Velocity targets stored on 2D grid [envs/target/v_tgt_field.py:248-261]()
2. **Interpolation:** `scipy.interpolate.interp2d` for smooth queries [envs/target/v_tgt_field.py:328-329]()
3. **Local Frame Transform:** Convert global field to body-centric view [envs/target/v_tgt_field.py:270-308]()
4. **Version-based Difficulty:** Multiple target types (ver00-ver03) [envs/target/v_tgt_field.py:14-56]()

**Sources:** [envs/target/v_tgt_field.py:11-372]()

---

## Integration Testing Patterns

The repository includes several testing patterns useful for custom development:

```mermaid
graph LR
    subgraph "Test Categories"
        EnvTest["Environment Tests<br/>test.env.py"]
        RollbackTest["State Rollback<br/>test.rollback.py"]
        ManagerTest["Manager Tests<br/>test.manager.py"]
        ObstacleTest["Obstacles<br/>test.obstacles.py"]
    end
    
    subgraph "Test Patterns"
        ResetTest["Reset Validation<br/>Multiple resets"]
        ActionTest["Action Validation<br/>NaN detection<br/>Clipping"]
        StateTest["State Management<br/>Save/restore"]
        ComponentTest["Component Addition<br/>Dynamic bodies"]
    end
    
    EnvTest --> ResetTest
    EnvTest --> ActionTest
    RollbackTest --> StateTest
    ManagerTest --> ComponentTest
    ObstacleTest --> ComponentTest
```

**Common Test Patterns:**

1. **NaN Detection:** Actions are validated for NaN values [tests/test.env.py:12-13]()
2. **State Rollback:** Save state at step 30, restore at step 49 [tests/test.rollback.py:11-18]()
3. **Multiple Resets:** Test environment stability [tests/test.env.py:7-9]()
4. **Dynamic Components:** Add bodies/joints during simulation [tests/test.manager.py:31-48]()

**Sources:** [tests/test.env.py:1-25](), [tests/test.rollback.py:1-21](), [tests/test.manager.py:1-88]()

---

## Muscle Activation Management

Direct control of muscle activations is available for advanced scenarios:

| Method | Purpose | Signature | Notes |
|--------|---------|-----------|-------|
| `actuate(action)` | Standard control via `PrescribedController` | `action: list[float]` | Normal simulation path [osim/env/osim.py:92-104]() |
| `set_activations(activations)` | Direct state modification | `activations: list[float]` | Bypasses controller, resets manager [osim/env/osim.py:109-114]() |
| `get_activations()` | Query current activations | Returns `list[float]` | Read muscle states [osim/env/osim.py:119-120]() |

**Use Cases for Direct Activation:**
- Initializing from motion capture data
- Debugging muscle coordination
- Hybrid control with external optimizers

**Important:** `set_activations()` requires calling `reset_manager()` afterward [osim/env/osim.py:114]()

**Sources:** [osim/env/osim.py:92-120]()

---

## Custom Reward Function Example

The L2M2019 reward function illustrates multi-component reward design:

```mermaid
graph TB
    subgraph "L2M2019 Reward Components"
        TotalReward["Total Reward<br/>get_reward()"]
        
        subgraph "Continuous Rewards"
            Alive["R_alive<br/>+0.1 per step<br/>:776"]
            Effort["Effort Accumulation<br/>Σ(activation²)·dt<br/>:778-783"]
        end
        
        subgraph "Footstep Rewards (when new step)"
            FootstepBase["R_footstep_0<br/>weight · del_t<br/>:799"]
            VelDeviation["R_footstep_v<br/>-weight · ||Δv||<br/>:805"]
            EffortPenalty["R_footstep_e<br/>-weight · effort<br/>:808"]
        end
        
        subgraph "Success Bonus (Round 2)"
            TargetBonus["R_target<br/>+500 if target reached<br/>:875-882"]
        end
        
        subgraph "State Tracking"
            FootstepState["footstep dict<br/>n, new, r_contact, l_contact"]
            RewardState["d_reward dict<br/>weights, accumulators"]
        end
    end
    
    TotalReward --> Alive
    TotalReward --> Effort
    TotalReward --> FootstepBase
    TotalReward --> VelDeviation
    TotalReward --> EffortPenalty
    TotalReward --> TargetBonus
    
    FootstepBase --> FootstepState
    VelDeviation --> FootstepState
    EffortPenalty --> FootstepState
    
    Alive --> RewardState
    Effort --> RewardState
```

**Implementation Pattern:**
1. Initialize reward accumulators in `init_reward()` [osim/env/osim.py:741-760]()
2. Accumulate per-step values (effort, velocity deviation) [osim/env/osim.py:778-793]()
3. Compute rewards at footstep events [osim/env/osim.py:796-814]()
4. Add success bonuses at episode end [osim/env/osim.py:875-882]()

**Sources:** [osim/env/osim.py:741-882]()

---

## Integrator Accuracy Control

Simulation accuracy can be tuned through integrator settings:

```python
# Default accuracy
integrator_accuracy = 5e-5

# Initialize model with custom accuracy
model = OsimModel(model_path, visualize, integrator_accuracy=1e-5)

# Change accuracy after initialization
model.set_integrator_accuracy(1e-6)
```

**Trade-offs:**

| Accuracy | Simulation Speed | Stability | Use Cases |
|----------|------------------|-----------|-----------|
| `5e-5` (default) | Fast | Good | Training, exploration |
| `1e-5` | Medium | Better | Evaluation, testing |
| `1e-6` | Slow | Best | Validation, publication |

The integrator accuracy is set when creating the `opensim.Manager` [osim/env/osim.py:232]() and affects numerical integration precision.

**Sources:** [osim/env/osim.py:35-40](), [osim/env/osim.py:227-233]()

---

## Model Strength Modification

Muscle maximum isometric forces can be scaled for sensitivity analysis:

```mermaid
sequenceDiagram
    participant User
    participant OsimModel
    participant MuscleSet
    
    Note over OsimModel: Initialize with default forces
    OsimModel->>MuscleSet: Store maxforces[] from muscles
    
    User->>OsimModel: set_strength([0.8, 0.8, ..., 1.2])
    loop For each muscle
        OsimModel->>MuscleSet: setMaxIsometricForce(strength[i] * maxforces[i])
    end
    
    Note over User: Muscle i has 80% strength<br/>Muscle j has 120% strength
```

**Implementation:** The `set_strength(strength)` method [osim/env/osim.py:201-204]() accepts a multiplier array:
- `strength[i] = 1.0`: Normal muscle strength
- `strength[i] < 1.0`: Weakened muscle (e.g., fatigue, injury)
- `strength[i] > 1.0`: Strengthened muscle (e.g., training)

Original maximum forces are stored in `maxforces` list [osim/env/osim.py:67]() during initialization.

**Sources:** [osim/env/osim.py:37-68](), [osim/env/osim.py:201-204]()

---

## Summary of Extension Points

| Extension Point | Complexity | Required Knowledge | Documentation |
|-----------------|------------|-------------------|---------------|
| State Management | Low | Basic Python, OpenSim State | [10.1](#10.1) |
| Custom Rewards | Medium | Biomechanics, reward shaping | [10.2](#10.2) |
| New Observations | Medium | State description structure | [3.3](#3.3), [10.2](#10.2) |
| Target Systems | High | 2D fields, interpolation | [5](#5), [10.2](#10.2) |
| Model Files | High | XML, OpenSim components | [10.4](#10.4) |
| Experimental Data | Medium | Motion capture formats | [10.3](#10.3) |

**Next Steps:**
- For state management details and rollback examples, see [State Management and Rollback](#10.1)
- For step-by-step custom environment creation, see [Creating Custom Environments](#10.2)
- For model file structure and modification, see [OpenSim Model Details](#10.4)

**Sources:** [osim/env/osim.py:1-878](), [envs/target/v_tgt_field.py:1-372](), [tests/test.rollback.py:1-21]()

---

# Page: State Management and Rollback

# State Management and Rollback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)
- [tests/test.env.py](tests/test.env.py)
- [tests/test.manager.py](tests/test.manager.py)
- [tests/test.obstacles.py](tests/test.obstacles.py)
- [tests/test.rollback.py](tests/test.rollback.py)
- [tests/test.segfault.py](tests/test.segfault.py)
- [tests/test.simulation.py](tests/test.simulation.py)

</details>



## Purpose and Scope

This page documents the state management system in osim-rl, focusing on the `opensim.State` object and the `get_state()` / `set_state()` methods that enable saving and restoring complete simulation states. This functionality is critical for trajectory replay, error recovery, and advanced debugging workflows. For information about the broader simulation architecture that state management supports, see [Core Architecture](#3). For details on how states are used during environment resets, see [OsimModel: OpenSim Integration](#3.1).

---

## opensim.State Objects

The `opensim.State` class from the OpenSim C++ API represents a complete snapshot of the simulation at a specific point in time. A State object encapsulates all dynamic variables required to fully reconstruct the simulation state.

### State Contents

An `opensim.State` object contains:

| Component | Description | Access Pattern |
|-----------|-------------|----------------|
| **Time** | Simulation time in seconds | `state.getTime()` / `state.setTime(t)` |
| **Generalized Coordinates (Q)** | Joint positions and orientations | `state.getQ()` / `state.setQ(Q)` |
| **Generalized Velocities (QDot)** | Joint velocities and angular velocities | `state.getQDot()` / `state.setU(QDot)` |
| **Muscle Activations** | Current activation levels for each muscle | `muscle.getActivation(state)` |
| **Muscle States** | Fiber lengths, velocities, forces | `muscle.getFiberLength(state)` |
| **Model State Variables** | Internal simulation state maintained by OpenSim | Accessed via model components |

Sources: [osim/env/osim.py:19-257]()

---

## State Management API

### OsimModel.get_state()

The `get_state()` method creates and returns a **copy** of the current simulation state.

```python
def get_state(self):
    return opensim.State(self.state)
```

**Key characteristics:**
- Returns a new `opensim.State` object (deep copy)
- Safe to store and modify without affecting the simulation
- Captures the complete state at the moment of the call

**Usage pattern:**
```python
# Save current state
saved_state = env.osim_model.get_state()
```

Sources: [osim/env/osim.py:243-244]()

### OsimModel.set_state()

The `set_state()` method restores a previously saved state and reinitializes the simulation manager.

```python
def set_state(self, state):
    self.state = state
    self.istep = int(self.state.getTime() / self.stepsize)
    self.reset_manager()
```

**Key operations:**
1. Assigns the provided state to `self.state`
2. Updates `self.istep` to match the state's time
3. Calls `reset_manager()` to reinitialize the `opensim.Manager` with the new state

**Critical requirement:** After calling `set_state()`, the Manager must be reinitialized because OpenSim managers are bound to specific state instances. The `reset_manager()` call ensures the manager is properly synchronized.

**Usage pattern:**
```python
# Restore previously saved state
env.osim_model.set_state(saved_state)
# Simulation continues from the restored state
```

Sources: [osim/env/osim.py:246-249]()

### OsimModel.reset_manager()

Reinitializes the `opensim.Manager` with the current state.

```python
def reset_manager(self):
    self.manager = opensim.Manager(self.model)
    self.manager.setIntegratorAccuracy(self.integrator_accuracy)
    self.manager.initialize(self.state)
```

This method is called automatically by `set_state()` and must be called whenever the state is modified directly to ensure the integrator remains synchronized.

Sources: [osim/env/osim.py:230-233]()

---

## State Management Workflow

```mermaid
graph TB
    subgraph "State Lifecycle"
        CurrentState["Current Simulation State<br/>(self.state)"]
        GetState["get_state()"]
        StateCopy["opensim.State Copy<br/>(deep copy)"]
        Storage["User Storage<br/>(e.g., state_old)"]
        SetState["set_state(state)"]
        ResetMgr["reset_manager()"]
        NewCurrent["Updated Current State"]
    end
    
    subgraph "Manager Synchronization"
        Manager["opensim.Manager"]
        Initialize["manager.initialize(state)"]
        Integrate["manager.integrate(t)"]
    end
    
    CurrentState -->|"Creates copy"| GetState
    GetState --> StateCopy
    StateCopy -->|"Store for later"| Storage
    
    Storage -->|"Restore"| SetState
    SetState -->|"Assigns state"| NewCurrent
    SetState -->|"Triggers"| ResetMgr
    ResetMgr -->|"Creates new"| Manager
    ResetMgr --> Initialize
    
    Initialize -->|"Ready for"| Integrate
    Integrate -->|"Advances"| CurrentState
```

**Workflow steps:**

1. **Capture State**: Call `get_state()` to create an independent copy
2. **Store State**: Save the returned state object in a variable
3. **Continue Simulation**: Normal stepping continues, modifying `self.state`
4. **Restore State**: Call `set_state(saved_state)` to rollback
5. **Manager Reinitialization**: Automatic via `reset_manager()`
6. **Resume**: Simulation continues from the restored state

Sources: [osim/env/osim.py:243-249](), [osim/env/osim.py:230-233]()

---

## State Copy Semantics

### Deep Copy Behavior

The `opensim.State(self.state)` constructor creates a **deep copy**, not a reference. This is essential for safe state management:

```python
# Safe: Creates independent copy
state_backup = env.osim_model.get_state()
env.osim_model.integrate()  # Does NOT affect state_backup

# Unsafe (if get_state() returned reference):
# state_backup would be modified by subsequent integration
```

### State Immutability After Capture

Once captured, a state object represents a fixed snapshot. Modifications to the simulation do not propagate backwards to previously saved states.

**Example from test suite:**
```python
# At step 30
state_old = env.osim_model.get_state()  # Captures state at t=0.30s

# Steps 31-49: simulation advances to t=0.49s
for s in range(31, 50):
    env.step(action)

# Rollback to step 30
env.osim_model.set_state(state_old)  # Returns to t=0.30s
```

Sources: [tests/test.rollback.py:11-18]()

---

## Use Cases

### 1. Trajectory Replay

**Scenario**: Analyzing specific trajectories by saving states at key waypoints and replaying from them.

```mermaid
graph LR
    subgraph "Trajectory Recording"
        S0["Initial State<br/>t=0"]
        S1["Waypoint 1<br/>t=5"]
        S2["Waypoint 2<br/>t=10"]
        S3["Terminal<br/>t=15"]
    end
    
    subgraph "Replay Options"
        R1["Replay from S1"]
        R2["Replay from S2"]
        R3["Alternative Actions"]
    end
    
    S0 -->|"step(a0)"| S1
    S1 -->|"step(a1)"| S2
    S2 -->|"step(a2)"| S3
    
    S1 -.->|"set_state()"| R1
    S2 -.->|"set_state()"| R2
    R1 -.-> R3
    R2 -.-> R3
```

**Implementation pattern:**
```python
trajectory = []
states = []

obs = env.reset()
for i in range(num_steps):
    states.append(env.osim_model.get_state())
    obs, reward, done, _ = env.step(action)
    trajectory.append((obs, reward))
    if done:
        break

# Replay from step 50 with different actions
env.osim_model.set_state(states[50])
# Continue with alternative policy...
```

Sources: [tests/test.rollback.py:1-21]()

### 2. Error Recovery

**Scenario**: Detecting simulation failures and rolling back to the last valid state.

```mermaid
graph TB
    Valid["Valid State<br/>(checkpoint)"]
    Step1["Step Forward"]
    Check["Check Validity"]
    Invalid{"State Invalid?"}
    Rollback["set_state(checkpoint)"]
    Continue["Continue Simulation"]
    
    Valid --> Step1
    Step1 --> Check
    Check --> Invalid
    Invalid -->|"Yes"| Rollback
    Invalid -->|"No"| Continue
    Rollback --> Continue
    Continue -.->|"Update checkpoint"| Valid
```

**Implementation pattern:**
```python
checkpoint = env.osim_model.get_state()
valid_checkpoints = [checkpoint]

for step in range(max_steps):
    obs, reward, done, _ = env.step(action)
    
    # Check for simulation errors
    if np.any(np.isnan(obs)) or pelvis_height < 0.6:
        # Rollback to last valid state
        env.osim_model.set_state(valid_checkpoints[-1])
        print(f"Rolled back from step {step}")
        continue
    
    # Save checkpoint every N steps
    if step % checkpoint_interval == 0:
        valid_checkpoints.append(env.osim_model.get_state())
```

Sources: [osim/env/osim.py:92-94]()

### 3. Parallel Policy Evaluation

**Scenario**: Evaluating multiple policies from the same starting state without re-running the entire trajectory.

```mermaid
graph TB
    Init["Initial State S0"]
    Run["Run to State S*"]
    Save["save S*"]
    
    subgraph "Parallel Branches"
        P1["Policy A"]
        P2["Policy B"]
        P3["Policy C"]
    end
    
    R1["Result A"]
    R2["Result B"]
    R3["Result C"]
    
    Init --> Run
    Run --> Save
    
    Save -->|"set_state(S*)"| P1
    Save -->|"set_state(S*)"| P2
    Save -->|"set_state(S*)"| P3
    
    P1 --> R1
    P2 --> R2
    P3 --> R3
```

**Implementation pattern:**
```python
# Run baseline trajectory to interesting state
env.reset()
for _ in range(warm_up_steps):
    env.step(baseline_action)

branch_state = env.osim_model.get_state()

# Evaluate multiple policies from this state
results = []
for policy in candidate_policies:
    env.osim_model.set_state(branch_state)
    cumulative_reward = 0
    for _ in range(evaluation_horizon):
        action = policy(obs)
        obs, reward, done, _ = env.step(action)
        cumulative_reward += reward
        if done:
            break
    results.append(cumulative_reward)
```

### 4. Periodic State Resets

**Scenario**: Testing controller robustness by periodically resetting to a reference state.

Sources: [tests/test.manager.py:86-87]()

**Example from test suite:**
```python
state0 = model.initSystem()  # Reference state
state = opensim.State(state0)

for i in range(num_iterations):
    # Simulate for 100 steps
    for j in range(100):
        manager.integrate((i * 100 + j + 1) * stepsize)
    
    # Reset to reference state
    if (i + 1) % reset_interval == 0:
        state = opensim.State(state0)
        manager.initialize(state)
```

---

## Implementation Details

### Time and Step Tracking

The `set_state()` method synchronizes the step counter with the state's time:

```python
self.istep = int(self.state.getTime() / self.stepsize)
```

This ensures that `self.istep` accurately reflects the number of integration steps taken, which is important for:
- Time limit enforcement ([osim/env/osim.py:356]())
- Observation caching ([osim/env/osim.py:195-199]())
- Reward calculations that depend on step count

Sources: [osim/env/osim.py:248]()

### Manager Reinitialization Requirements

OpenSim's `Manager` class maintains internal state tied to a specific `State` object. When `set_state()` is called with a different state instance, the manager must be recreated:

1. **Old manager** is invalidated (garbage collected)
2. **New manager** is created with `opensim.Manager(self.model)`
3. **Integrator accuracy** is set to maintain consistency
4. **Manager is initialized** with the new state via `manager.initialize(self.state)`

Failure to reinitialize the manager results in undefined behavior or simulation errors.

Sources: [osim/env/osim.py:230-233](), [osim/env/osim.py:246-249]()

### State vs. State Description

**Important distinction:**

| Concept | Class | Purpose | Method |
|---------|-------|---------|--------|
| **State** | `opensim.State` | Complete OpenSim simulation state | `get_state()` / `set_state()` |
| **State Description** | Python `dict` | High-level observation data | `get_state_desc()` / `compute_state_desc()` |

The state description (accessed via `get_state_desc()`) is computed **from** the current `opensim.State` and contains derived quantities like body positions, joint angles, and muscle properties formatted for observation space. It cannot be used to restore the simulation state.

```python
# State (rollback)
state = env.osim_model.get_state()  # opensim.State object
env.osim_model.set_state(state)     # Restores simulation

# State description (observation)
obs = env.get_state_desc()          # dict with observations
# Cannot call set_state_desc(obs) - no such method exists
```

Sources: [osim/env/osim.py:122-199](), [osim/env/osim.py:314-327]()

---

## Integration with L2M2019Env

The `L2M2019Env` reset method demonstrates state initialization from scratch:

```mermaid
graph TB
    Reset["reset()"]
    InitState["model.initializeState()"]
    GetState["get_state()"]
    ModifyQ["Modify Q coordinates"]
    ModifyQDot["Modify QDot velocities"]
    SetState["set_state(state)"]
    Equilibrate["equilibrateMuscles()"]
    ResetMgr["reset_manager()"]
    
    Reset --> InitState
    InitState --> GetState
    GetState --> ModifyQ
    ModifyQ --> ModifyQDot
    ModifyQDot --> SetState
    SetState --> Equilibrate
    Equilibrate --> ResetMgr
```

**Process:**
1. Create initial state with `model.initializeState()`
2. Get state object to modify coordinates
3. Set generalized coordinates (Q) for joint positions
4. Set generalized velocities (QDot) for initial speeds
5. Restore modified state with `set_state()`
6. Equilibrate muscles for biomechanical consistency
7. Reset manager for integration

This pattern allows setting arbitrary initial poses, as demonstrated in the reflex controller examples with custom `INIT_POSE` arrays.

Sources: [osim/env/osim.py:509-542](), [examples/sim_L2M2019_controller1.py:14-26]()

---

## Best Practices

### DO

✓ Always use `get_state()` to capture states - never access `osim_model.state` directly for storage  
✓ Store state copies in variables or lists for later retrieval  
✓ Call `set_state()` to restore states - it handles manager reinitialization automatically  
✓ Use state management for debugging complex trajectories  
✓ Implement checkpointing in long-running simulations

### DON'T

✗ Modify `osim_model.state` directly without calling `reset_manager()`  
✗ Assume state objects are references - they are independent copies  
✗ Try to use state descriptions (dicts) with `set_state()` - only `opensim.State` objects work  
✗ Forget that `set_state()` updates `istep` based on the state's time  
✗ Mix states from different model instances - states are model-specific

Sources: [osim/env/osim.py:243-249](), [tests/test.rollback.py:1-21]()

---

## Testing Infrastructure

The test suite includes explicit rollback tests:

**test.rollback.py test case:**
```
Step 0-29:  Normal simulation (0.00s - 0.29s)
Step 30:    Save state (t = 0.30s)
Step 31-48: Continue simulation (0.31s - 0.48s)
Step 49:    Rollback to saved state (t = 0.30s)
Step 50+:   Continue from restored state
```

This test verifies that:
- State can be saved at arbitrary steps
- Simulation can continue normally after saving
- Rollback correctly restores time and simulation state
- Subsequent integration proceeds from the restored state

Sources: [tests/test.rollback.py:1-21]()

---

# Page: Creating Custom Environments

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [examples/train_190803_1_actor](examples/train_190803_1_actor)
- [examples/train_190803_1_critic](examples/train_190803_1_critic)
- [osim/env/arm.py](osim/env/arm.py)
- [osim/env/osim.py](osim/env/osim.py)
- [osim/http/__init__.py](osim/http/__init__.py)
- [osim/http/client.py](osim/http/client.py)
- [osim/models/gait9dof18musc.osim](osim/models/gait9dof18musc.osim)

</details>



This page provides a practical guide for extending the `OsimEnv` base class to create custom reinforcement learning environments with OpenSim musculoskeletal models. For information about the base `OsimEnv` interface and its methods, see [OsimEnv: Gym Interface](#3.2). For details about modifying OpenSim model files, see [OpenSim Model Details](#10.4).

## Environment Creation Workflow

Creating a custom environment involves three main steps: (1) selecting or creating an OpenSim model file, (2) subclassing `OsimEnv` to implement reward and termination logic, and (3) defining observation and action spaces.

```mermaid
graph TB
    SelectModel["1. Select/Create .osim Model File<br/>(e.g., arm2dof6musc.osim)"]
    SubclassEnv["2. Subclass OsimEnv<br/>(e.g., class MyEnv(OsimEnv))"]
    SetModelPath["3. Set model_path Attribute<br/>(class variable)"]
    ImplReward["4. Implement get_reward()<br/>(return float)"]
    ImplDone["5. Implement is_done()<br/>(return bool)"]
    OptionalObs["6. Optional: Override get_observation()<br/>get_observation_space_size()"]
    OptionalReset["7. Optional: Override reset()<br/>for custom initialization"]
    TestEnv["8. Test Environment<br/>(env.reset(), env.step())"]
    
    SelectModel --> SubclassEnv
    SubclassEnv --> SetModelPath
    SetModelPath --> ImplReward
    ImplReward --> ImplDone
    ImplDone --> OptionalObs
    OptionalObs --> OptionalReset
    OptionalReset --> TestEnv
```

Sources: [osim/env/osim.py:266-360](), [osim/env/arm.py:10-104]()

## Minimal Custom Environment Implementation

The minimal implementation requires subclassing `OsimEnv` and implementing two abstract methods: `get_reward()` and optionally overriding `is_done()`.

### Required Components

```mermaid
classDiagram
    class OsimEnv {
        +model_path: str
        +action_space
        +observation_space
        +osim_model: OsimModel
        +reset() obs
        +step(action) tuple
        +get_reward()* float
        +is_done() bool
        +get_observation() list
        +get_observation_space_size() int
    }
    
    class MyCustomEnv {
        +model_path = "path/to/model.osim"
        +get_reward() float
        +is_done() bool
        +get_observation() list
        +get_observation_space_size() int
    }
    
    class OsimModel {
        +model: opensim.Model
        +state: opensim.State
        +muscleSet
        +bodySet
        +jointSet
        +get_state_desc() dict
        +actuate(action)
        +integrate()
    }
    
    OsimEnv <|-- MyCustomEnv : extends
    OsimEnv --> OsimModel : uses
```

Sources: [osim/env/osim.py:266-360]()

### Basic Example: Simple Reaching Task

Here's a minimal custom environment for a reaching task:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `model_path` | Class attribute pointing to `.osim` file | Specifies the musculoskeletal model |
| `get_reward()` | Returns float based on state | Defines the optimization objective |
| `is_done()` | Returns bool | Specifies episode termination conditions |
| `get_observation()` | Returns list of floats | Defines what the agent observes |
| `get_observation_space_size()` | Returns int | Specifies observation dimensionality |

**Implementation Pattern:**

The `Arm2DEnv` class demonstrates this minimal pattern at [osim/env/arm.py:10-104](). Key implementation details:

- **Model Path**: Set as a class attribute [osim/env/arm.py:11]()
- **Observation Construction**: Extract relevant state information from `self.get_state_desc()` [osim/env/arm.py:16-41]()
- **Reward Calculation**: Distance-based penalty computed in `reward()` method [osim/env/arm.py:93-100]()
- **Episode Termination**: Default behavior from base class (time limit only) [osim/env/arm.py]()

Sources: [osim/env/arm.py:10-104]()

## Implementing get_reward()

The `get_reward()` method must return a scalar reward value. It has access to the current state through `self.get_state_desc()` and the previous state through `self.get_prev_state_desc()`.

### State Description Dictionary Structure

The `get_state_desc()` method returns a nested dictionary with the following structure:

```mermaid
graph TD
    StateDesc["state_desc (dict)"]
    
    JointPos["joint_pos (dict)<br/>joint_name → [values]"]
    JointVel["joint_vel (dict)<br/>joint_name → [values]"]
    JointAcc["joint_acc (dict)<br/>joint_name → [values]"]
    
    BodyPos["body_pos (dict)<br/>body_name → [x,y,z]"]
    BodyVel["body_vel (dict)<br/>body_name → [vx,vy,vz]"]
    BodyAcc["body_acc (dict)<br/>body_name → [ax,ay,az]"]
    
    BodyPosRot["body_pos_rot (dict)<br/>body_name → [rx,ry,rz]"]
    BodyVelRot["body_vel_rot (dict)<br/>body_name → [wx,wy,wz]"]
    BodyAccRot["body_acc_rot (dict)<br/>body_name → [ax,ay,az]"]
    
    Forces["forces (dict)<br/>force_name → [values]"]
    Muscles["muscles (dict)<br/>muscle_name → dict"]
    Markers["markers (dict)<br/>marker_name → dict"]
    Misc["misc (dict)<br/>mass_center_pos/vel/acc"]
    
    MuscleInfo["activation, fiber_length,<br/>fiber_velocity, fiber_force"]
    MarkerInfo["pos [x,y,z], vel, acc"]
    
    StateDesc --> JointPos
    StateDesc --> JointVel
    StateDesc --> JointAcc
    StateDesc --> BodyPos
    StateDesc --> BodyVel
    StateDesc --> BodyAcc
    StateDesc --> BodyPosRot
    StateDesc --> BodyVelRot
    StateDesc --> BodyAccRot
    StateDesc --> Forces
    StateDesc --> Muscles
    StateDesc --> Markers
    StateDesc --> Misc
    
    Muscles --> MuscleInfo
    Markers --> MarkerInfo
```

Sources: [osim/env/osim.py:122-192]()

### Reward Calculation Example

The `Arm2DEnv` demonstrates a simple distance-based reward:

```python
# From Arm2DEnv
def reward(self):
    state_desc = self.get_state_desc()
    penalty = (state_desc["markers"]["r_radius_styloid"]["pos"][0] - self.target_x)**2 + \
              (state_desc["markers"]["r_radius_styloid"]["pos"][1] - self.target_y)**2
    if np.isnan(penalty):
        penalty = 1
    return 1.0 - penalty
```

The `L2M2019Env` demonstrates a more complex multi-component reward at [osim/env/osim.py:761-823]():

- **Survival Reward**: `0.1` per timestep [osim/env/osim.py:776]()
- **Footstep Reward**: Scaled by step duration [osim/env/osim.py:799]()
- **Velocity Deviation**: Penalizes deviation from target velocity [osim/env/osim.py:805]()
- **Effort Cost**: Penalizes muscle activation squared [osim/env/osim.py:778-783]()

Sources: [osim/env/arm.py:93-100](), [osim/env/osim.py:761-823]()

## Implementing is_done()

The `is_done()` method determines episode termination. The default implementation returns `False`, relying only on the time limit set in `self.spec.timestep_limit`.

### Common Termination Conditions

| Condition Type | Example Implementation | Use Case |
|----------------|----------------------|----------|
| Height-based | `state_desc['body_pos']['pelvis'][1] < 0.6` | Detect falls |
| Position-based | `abs(state_desc['body_pos']['torso'][0]) > 5` | Boundary violations |
| Success-based | `distance_to_target < threshold` | Task completion |
| Time-based | `self.osim_model.istep >= self.spec.timestep_limit` | Maximum duration |

**Example from L2M2019Env:**

The environment terminates if the pelvis height drops below 0.6 meters [osim/env/osim.py:586-588]():

```python
def is_done(self):
    state_desc = self.get_state_desc()
    return state_desc['body_pos']['pelvis'][1] < 0.6
```

Sources: [osim/env/osim.py:289-290](), [osim/env/osim.py:586-588]()

## Customizing Observations

Override `get_observation()` and `get_observation_space_size()` to define what information the agent receives.

### Observation Construction Pattern

```mermaid
graph LR
    GetStateDesc["get_state_desc()<br/>Returns nested dict"]
    ExtractRelevant["Extract Relevant Values<br/>(positions, velocities, etc.)"]
    Transform["Transform/Normalize<br/>(optional)"]
    FlattenList["Flatten to List[float]"]
    ReturnObs["Return Observation"]
    
    GetStateDesc --> ExtractRelevant
    ExtractRelevant --> Transform
    Transform --> FlattenList
    FlattenList --> ReturnObs
```

### Example: Arm2DEnv Observations

The `Arm2DEnv` constructs a 16-dimensional observation vector [osim/env/arm.py:16-44]():

```python
def get_observation(self):
    state_desc = self.get_state_desc()
    res = [self.target_x, self.target_y]  # Target position (2 values)
    
    # Joint angles, velocities, accelerations (6 values)
    for joint in ["r_shoulder", "r_elbow"]:
        res += state_desc["joint_pos"][joint]
        res += state_desc["joint_vel"][joint]
        res += state_desc["joint_acc"][joint]
    
    # Muscle activations (6 values)
    for muscle in sorted(state_desc["muscles"].keys()):
        res += [state_desc["muscles"][muscle]["activation"]]
    
    # End-effector position (2 values)
    res += state_desc["markers"]["r_radius_styloid"]["pos"][:2]
    
    return res  # Total: 16 values

def get_observation_space_size(self):
    return 16
```

Sources: [osim/env/arm.py:16-44]()

### Observation Space Registration

The observation space is automatically converted to a Gym-compatible format in `load_model()` [osim/env/osim.py:297-312](). The default implementation creates a space based on `get_observation_space_size()`, but you can override `load_model()` for custom spaces as shown in [osim/env/osim.py:554-557]() for `L2M2019Env`.

Sources: [osim/env/osim.py:297-312](), [osim/env/osim.py:554-557]()

## Action Space and Muscle Mapping

The action space corresponds to muscle activations (values in [0, 1]). The size is determined by the number of muscles in the `.osim` model file.

### Action-to-Muscle Mapping

By default, actions map directly to muscles in the order they appear in the model file. To customize this mapping, define an `act2mus` array as shown in `L2M2019Env` [osim/env/osim.py:396]():

```python
act2mus = [0, 1, 4, 7, 3, 2, 5, 6, 8, 9, 10, 11, 12, 15, 18, 14, 13, 16, 17, 19, 20, 21]
```

Then remap actions in the `step()` method [osim/env/osim.py:559-562]():

```python
def step(self, action, project=True, obs_as_dict=True):
    action_mapped = [action[i] for i in self.act2mus]
    _, reward, done, info = super(L2M2019Env, self).step(action_mapped, project=project, obs_as_dict=obs_as_dict)
    # ... additional logic
```

### Muscle Information Access

Access muscle properties through `self.osim_model.muscleSet` [osim/env/osim.py:49]():

| Property | Access Method | Description |
|----------|--------------|-------------|
| Max Force | `muscle.getMaxIsometricForce()` | Maximum isometric force (N) |
| Optimal Length | `muscle.getOptimalFiberLength()` | Optimal fiber length (m) |
| Current Activation | `muscle.getActivation(state)` | Current activation level [0, 1] |
| Fiber Length | `muscle.getFiberLength(state)` | Current fiber length (m) |
| Fiber Velocity | `muscle.getFiberVelocity(state)` | Current fiber velocity (m/s) |
| Fiber Force | `muscle.getFiberForce(state)` | Current force production (N) |

Sources: [osim/env/osim.py:396](), [osim/env/osim.py:559-562](), [osim/env/osim.py:49](), [osim/env/osim.py:471-482]()

## Model Path Configuration

Set the `model_path` class attribute to specify the OpenSim model file path.

### Model Path Patterns

```mermaid
graph TD
    ModelPath["model_path Configuration"]
    
    SingleModel["Single Model<br/>model_path = 'path/to/model.osim'"]
    MultiModel["Multiple Models<br/>model_paths dict + get_model_key()"]
    
    Arm2D["Arm2DEnv Example:<br/>model_path = os.path.join(...)"]
    L2M["L2M2019Env Example:<br/>model_paths['3D'], model_paths['2D']"]
    
    ModelPath --> SingleModel
    ModelPath --> MultiModel
    
    SingleModel --> Arm2D
    MultiModel --> L2M
```

**Single Model Example (Arm2DEnv):**
```python
model_path = os.path.join(os.path.dirname(__file__), '../models/arm2dof6musc.osim')
```
[osim/env/arm.py:11]()

**Multiple Models Example (L2M2019Env):**
```python
def __init__(self, ...):
    self.model_paths = {}
    self.model_paths['3D'] = os.path.join(os.path.dirname(__file__), '../models/gait14dof22musc_20170320.osim')
    self.model_paths['2D'] = os.path.join(os.path.dirname(__file__), '../models/gait14dof22musc_planar_20170320.osim')
    self.model_path = self.model_paths[self.get_model_key()]
```
[osim/env/osim.py:465-468]()

Sources: [osim/env/arm.py:11](), [osim/env/osim.py:462-469]()

## Advanced Customization

### Overriding reset()

Override `reset()` to customize episode initialization. Call `super().reset()` first, then add custom logic.

**Pattern:**
```python
def reset(self, project=True, seed=None, init_pose=None, obs_as_dict=True):
    # Initialize internal state
    self.my_custom_state = 0
    
    # Set up environment-specific components
    self.initialize_targets()
    
    # Initialize OpenSim model state
    self.osim_model.state = self.osim_model.model.initializeState()
    
    # Customize initial pose
    if init_pose is None:
        init_pose = self.DEFAULT_POSE
    state = self.osim_model.get_state()
    QQ = state.getQ()
    QQDot = state.getQDot()
    # ... modify QQ and QQDot based on init_pose ...
    state.setQ(QQ)
    state.setU(QQDot)
    self.osim_model.set_state(state)
    
    # Return observation
    if not project:
        return self.get_state_desc()
    if obs_as_dict:
        return self.get_observation_dict()
    return self.get_observation()
```

**Example: Arm2DEnv** adds target generation [osim/env/arm.py:64-69]():
```python
def reset(self, random_target=True, obs_as_dict=True):
    obs = super(Arm2DEnv, self).reset(obs_as_dict=obs_as_dict)
    if random_target:
        self.generate_new_target()
    self.osim_model.reset_manager()
    return obs
```

**Example: L2M2019Env** initializes target field and custom pose [osim/env/osim.py:497-552]().

Sources: [osim/env/arm.py:64-69](), [osim/env/osim.py:497-552]()

### Overriding step()

Override `step()` to add per-timestep logic. Call `super().step()` to execute the base simulation step.

**Pattern:**
```python
def step(self, action, project=True, obs_as_dict=True):
    # Pre-step logic
    action_modified = self.preprocess_action(action)
    
    # Execute base step
    _, reward, done, info = super(MyEnv, self).step(action_modified, project=project, obs_as_dict=obs_as_dict)
    
    # Post-step logic
    self.update_internal_state()
    
    # Construct observation
    if project:
        if obs_as_dict:
            obs = self.get_observation_dict()
        else:
            obs = self.get_observation()
    else:
        obs = self.get_state_desc()
    
    return obs, reward, done, info
```

**Example: L2M2019Env** remaps actions, updates footstep detection, and updates target field [osim/env/osim.py:559-578]().

Sources: [osim/env/osim.py:559-578](), [osim/env/osim.py:343-356]()

## Complete Example: Custom Balance Environment

This example demonstrates a complete custom environment for a balance task.

```mermaid
graph TB
    subgraph "BalanceEnv Implementation"
        ModelPath["model_path<br/>= 'models/human_balance.osim'"]
        
        GetReward["get_reward()<br/>- Penalize tilt<br/>- Penalize joint torques<br/>- Reward staying upright"]
        
        IsDone["is_done()<br/>- Check pelvis height<br/>- Check tilt angle"]
        
        GetObs["get_observation()<br/>- Pelvis height/tilt<br/>- Joint angles<br/>- Joint velocities<br/>- COM position"]
        
        ObsSize["get_observation_space_size()<br/>return 20"]
        
        Reset["reset()<br/>- Random initial tilt<br/>- Reset time counter"]
    end
    
    ModelPath --> GetReward
    GetReward --> IsDone
    IsDone --> GetObs
    GetObs --> ObsSize
    ObsSize --> Reset
```

### Conceptual Implementation

| Method | Implementation Logic | Key Considerations |
|--------|---------------------|-------------------|
| `get_reward()` | `-abs(tilt) - 0.01 * sum(activations^2) + 0.1` | Balance tilt penalty, effort cost, survival reward |
| `is_done()` | `pelvis_height < 0.7 or abs(tilt) > 0.5` | Fall detection via height or excessive tilt |
| `get_observation()` | Pelvis state (6), joint angles (6), joint velocities (6), COM (2) | 20-dimensional state |
| `reset()` | Random tilt in `[-0.1, 0.1]`, zero velocities | Varied initial conditions |

Sources: [osim/env/arm.py:10-104](), [osim/env/osim.py:367-889]()

## Testing Your Environment

### Basic Testing Pattern

```python
# Create environment
env = MyCustomEnv(visualize=True, integrator_accuracy=5e-5)

# Test reset
obs = env.reset()
print(f"Observation shape: {len(obs)}")
print(f"Action space size: {env.get_action_space_size()}")

# Run episode
total_reward = 0
for step in range(100):
    action = env.action_space.sample()  # Random action
    obs, reward, done, info = env.step(action)
    total_reward += reward
    if done:
        break

print(f"Episode reward: {total_reward}, Steps: {step+1}")
```

### Validation Checklist

| Check | Method | Expected Behavior |
|-------|--------|------------------|
| Observation size | `len(env.reset())` | Matches `get_observation_space_size()` |
| Action bounds | Apply actions outside [0,1] | Should be clipped internally |
| Reward computation | `env.get_reward()` | No NaN values, reasonable magnitude |
| Episode termination | `env.is_done()` | Returns True at appropriate conditions |
| State description | `env.get_state_desc()` | Contains all expected keys |
| Visualization | `visualize=True` | OpenSim visualizer displays model |

### Common Issues and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| NaN in observations | `np.isnan(obs).any()` | Check for division by zero, add `np.nan_to_num()` |
| Model initialization fails | Exception in `reset()` | Verify model path, check `.osim` file validity |
| Incorrect action space size | Mismatch with muscle count | Verify muscle count in `.osim` file |
| Reward scale issues | Very large/small rewards | Normalize reward components |

**NaN Handling Example (Arm2DVecEnv):**

The `Arm2DVecEnv` variant demonstrates NaN handling [osim/env/arm.py:106-120]():

```python
def reset(self, obs_as_dict=False):
    obs = super(Arm2DVecEnv, self).reset(obs_as_dict=obs_as_dict)
    if np.isnan(obs).any():
        obs = np.nan_to_num(obs)
    return obs

def step(self, action, obs_as_dict=False):
    if np.isnan(action).any():
        action = np.nan_to_num(action)
    obs, reward, done, info = super(Arm2DVecEnv, self).step(action, obs_as_dict=obs_as_dict)
    if np.isnan(obs).any():
        obs = np.nan_to_num(obs)
        done = True
        reward = -10
    return obs, reward, done, info
```

Sources: [osim/env/arm.py:106-120](), [examples/sim_L2M2019_randomrun.py:1-34]()

## Integration with External Components

### Using with Target Generation Systems

For navigation tasks, integrate with `VTgtField` for dynamic target generation. See [Target Generation System](#5) for details.

**Integration Pattern:**
```python
def __init__(self, visualize=True, seed=None):
    super().__init__(visualize=visualize)
    from envs.target import VTgtField
    self.vtgt = VTgtField(visualize=visualize, version=1, dt=self.osim_model.stepsize, seed=seed)

def reset(self, seed=None, **kwargs):
    self.vtgt.reset(version=self.difficulty, seed=seed)
    obs = super().reset(**kwargs)
    # Update target field based on current pose
    d = super().get_state_desc()
    pose = np.array([d['body_pos']['pelvis'][0], -d['body_pos']['pelvis'][2], d['joint_pos']['ground_pelvis'][2]])
    self.v_tgt_field, self.flag_new_v_tgt_field = self.vtgt.update(pose)
    return obs
```

Sources: [osim/env/osim.py:492-496](), [osim/env/osim.py:497-552](), [envs/target/v_tgt_field.py:60-148]()

### State Management

For trajectory replay or error recovery, use `get_state()` and `set_state()` methods. See [State Management and Rollback](#10.1) for details.

Sources: [osim/env/osim.py:243-249]()

---

# Page: Experimental Data Integration

# Experimental Data Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_data/docs.yml](docs/_data/docs.yml)
- [docs/_docs/nips2019/controller1.md](docs/_docs/nips2019/controller1.md)
- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/experimental.md](docs/_docs/nips2019/experimental.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [docs/_docs/nips2019/training.md](docs/_docs/nips2019/training.md)

</details>



## Purpose and Scope

This page documents the experimental motion capture and EMG datasets available for use with osim-rl, including how to access, interpret, and integrate them for bootstrapping learning algorithms, validating simulation results, and training controllers. Three primary datasets from published biomechanics studies are available: walking kinematics (Schwartz 2008), running dynamics (Hamner 2013), and disturbance response (John 2013).

For information about the simulation environments themselves, see [L2M2019Env (NeurIPS 2019)](#4.1). For details on reflex-based controllers that can be tuned using experimental data, see [Reflex-Based Controller (OsimReflexCtrl)](#8.1). For learning-based approaches, see [DDPG Training with keras-rl](#8.4).

---

## Available Datasets Overview

| Dataset | Source | Year | Content | Conditions | Data Location |
|---------|--------|------|---------|------------|---------------|
| **Walking Kinematics** | Schwartz et al. | 2008 | Joint angles, EMG signals | Very slow, slow, free, fast, very fast | AWS S3 |
| **Running Dynamics** | Hamner & Delp | 2013 | Full motion capture, muscle forces | Range of running speeds | SimTK |
| **Disturbance Response** | John et al. | 2013 | Joint kinematics, muscle activations | Normal walking, disturbed walking | SimTK |

The experimental data serves as ground truth for human locomotion and can be used to:
- Validate that the simulation produces physiologically realistic motion
- Bootstrap reinforcement learning algorithms with realistic initial policies
- Train imitation learning controllers
- Tune parameters of reflex-based controllers
- Design reward functions that encourage natural gait patterns

**Sources:** [docs/_docs/nips2019/experimental.md:1-47]()

---

## Dataset Details

### Schwartz 2008: Walking Kinematics

**Citation:**
```
Schwartz, Michael H., Adam Rozumalski, and Joyce P. Trost. 
"The effect of walking speed on the gait of typically developing children." 
Journal of biomechanics 41.8 (2008): 1639-1650.
```

**Content:**
- **Joint Angles**: Available at `https://s3.amazonaws.com/osim-rl/data/schwartz2008data/joint_angles.txt`
- **EMG Signals**: Available at `https://s3.amazonaws.com/osim-rl/data/schwartz2008data/emg.txt`

**Conditions:** Five walking speed categories representing the full range of typical human walking velocities. This provides a spectrum of gait patterns that can be used to train speed-adaptive controllers.

**Relevant Environment Muscles:**
The EMG data corresponds to muscle groups that map to the 22-muscle model in `L2M2019Env`:

| EMG Muscle Group | L2M2019Env Muscles |
|-----------------|-------------------|
| Hip Flexors | HFL (hip flexor) |
| Hip Extensors | GLU (glutei), HAM (hamstrings) |
| Knee Extensors | RF (rectus femoris), VAS (vastii) |
| Knee Flexors | HAM, BFSH (biceps femoris short head) |
| Ankle Plantarflexors | GAS (gastrocnemius), SOL (soleus) |
| Ankle Dorsiflexors | TA (tibialis anterior) |

**Sources:** [docs/_docs/nips2019/experimental.md:9-20](), [docs/_docs/nips2019/environment.md:23-34]()

---

### Hamner 2013: Running Dynamics

**Citation:**
```
Hamner, Samuel R., and Scott L. Delp. 
"Muscle contributions to fore-aft and vertical body mass center accelerations 
over a range of running speeds." 
Journal of biomechanics 46.4 (2013): 780-787.
```

**Content:**
- Full-body motion capture data
- Muscle force estimates via computed muscle control
- Ground reaction forces
- Available at: `https://simtk.org/projects/nmbl_running`

**Use Cases:**
- Training controllers for the `L2RunEnv` (NIPS 2017 running challenge)
- Validating high-speed locomotion in `L2M2019Env` when `difficulty=3` requires faster velocities
- Understanding muscle coordination patterns during running
- Designing reward functions that encourage efficient running mechanics

**Sources:** [docs/_docs/nips2019/experimental.md:22-33]()

---

### John 2013: Disturbance Response

**Citation:**
```
John, Chand T., Frank C. Anderson, Jill S. Higginson, and Scott L. Delp. 
"Stabilisation of walking by intrinsic muscle properties revealed in a 
three-dimensional muscle-driven simulation." 
Computer methods in biomechanics and biomedical engineering 16.4 (2013): 451-462.
```

**Content:**
- Walking kinematics under normal conditions
- Walking kinematics with applied disturbances
- Muscle activation patterns
- Available at: `https://simtk.org/projects/muscleprops`

**Use Cases:**
- Training robust controllers that can handle perturbations
- Validating that `L2M2019Env` controllers maintain balance when exposed to external forces
- Understanding how intrinsic muscle properties contribute to stability
- Developing recovery strategies for unexpected disturbances

**Sources:** [docs/_docs/nips2019/experimental.md:35-46]()

---

## Data Integration Architecture

### System Overview: Experimental Data in the osim-rl Pipeline

```mermaid
graph TB
    subgraph "Experimental Data Sources"
        S2008["Schwartz 2008<br/>Joint Angles + EMG<br/>AWS S3"]
        H2013["Hamner 2013<br/>Running Motion<br/>SimTK"]
        J2013["John 2013<br/>Disturbance Walking<br/>SimTK"]
    end
    
    subgraph "Data Processing"
        Parser["Data Parser<br/>Extract joint angles,<br/>muscle activations,<br/>timing information"]
        Converter["State Converter<br/>Map to observation space<br/>osim.env.osim.OsimEnv"]
    end
    
    subgraph "osim-rl Environments"
        L2M["L2M2019Env<br/>97D observation<br/>22 muscles"]
        L2Run["L2RunEnv<br/>18 muscles"]
    end
    
    subgraph "Controller Training"
        Imitation["Imitation Learning<br/>Behavioral Cloning<br/>from demonstrations"]
        ReflexTune["Reflex Controller Tuning<br/>OsimReflexCtrl<br/>CMA-ES optimization"]
        BootstrapRL["Bootstrap RL<br/>DDPG with<br/>pre-trained policy"]
    end
    
    subgraph "Validation"
        Compare["Compare Simulation<br/>vs Experimental<br/>Joint angles, GRF,<br/>muscle activations"]
    end
    
    S2008 --> Parser
    H2013 --> Parser
    J2013 --> Parser
    
    Parser --> Converter
    Converter --> L2M
    Converter --> L2Run
    
    L2M --> Imitation
    L2M --> ReflexTune
    L2M --> BootstrapRL
    
    L2M --> Compare
    L2Run --> Compare
    
    Parser --> Compare
```

**Sources:** [docs/_docs/nips2019/experimental.md:5-7](), [docs/_docs/nips2019/environment.md:1-100]()

---

## Use Case Workflows

### Workflow 1: Validation of Simulation Results

```mermaid
graph LR
    subgraph "Experimental Data"
        ExpJoints["Joint Angles<br/>from dataset"]
        ExpEMG["EMG Signals<br/>from dataset"]
        ExpGRF["Ground Reaction Forces"]
    end
    
    subgraph "Simulation Environment"
        Env["L2M2019Env<br/>env.reset"]
        Controller["Trained Controller<br/>policy obs → action"]
        Step["env.step action"]
    end
    
    subgraph "Simulation Output"
        SimJoints["Simulated Joint Angles<br/>observation['joint_pos']"]
        SimMuscles["Simulated Muscle<br/>Activations"]
        SimGRF["Simulated GRF<br/>observation['r_foot'], l_foot"]
    end
    
    subgraph "Comparison Metrics"
        RMSE["RMSE of<br/>joint trajectories"]
        CorrelEMG["Correlation<br/>EMG vs muscle act."]
        GaitMetrics["Gait metrics:<br/>step length, cadence,<br/>stance/swing time"]
    end
    
    ExpJoints --> RMSE
    ExpEMG --> CorrelEMG
    ExpGRF --> GaitMetrics
    
    Env --> Controller
    Controller --> Step
    Step --> SimJoints
    Step --> SimMuscles
    Step --> SimGRF
    
    SimJoints --> RMSE
    SimMuscles --> CorrelEMG
    SimGRF --> GaitMetrics
```

**Implementation Notes:**
- Extract `observation['joint_pos']` from environment for joint angle comparison
- Map EMG muscle groups to the 22 muscles in the action space
- Use ground reaction force observations: `observation['r_foot']` and `observation['l_foot']`
- Calculate gait cycle metrics using footstep detection (see [Footstep Detection and Rewards](#6.2))

**Sources:** [docs/_docs/nips2019/environment.md:87-89]()

---

### Workflow 2: Imitation Learning from Demonstrations

```mermaid
graph TB
    subgraph "Dataset Preparation"
        Download["Download Experimental<br/>Data Files"]
        Parse["Parse trajectories<br/>Extract: t, q, q_dot, u"]
        Preprocess["Map to osim-rl<br/>observation format<br/>97D vector"]
    end
    
    subgraph "Trajectory Dataset"
        ObsSeq["Observation Sequences<br/> S_0, S_1, ..., S_T "]
        ActionSeq["Action Sequences<br/> A_0, A_1, ..., A_T-1 "]
        RewardSeq["Optional: Reward<br/>from trajectory quality"]
    end
    
    subgraph "Training Process"
        BCLoss["Behavioral Cloning<br/>Minimize: || π θ S_t - A_t ||²"]
        GAN["Optional: GAIL<br/>Discriminator D sim vs exp"]
        Policy["Learned Policy<br/>π θ : S → A"]
    end
    
    subgraph "Environments"
        L2M["L2M2019Env"]
        TestEnv["Test on environment<br/>with learned policy"]
    end
    
    Download --> Parse
    Parse --> Preprocess
    Preprocess --> ObsSeq
    Preprocess --> ActionSeq
    
    ObsSeq --> BCLoss
    ActionSeq --> BCLoss
    ObsSeq --> GAN
    ActionSeq --> GAN
    
    BCLoss --> Policy
    GAN --> Policy
    
    Policy --> L2M
    L2M --> TestEnv
```

**Key Considerations:**
1. **Observation Space Mapping**: Experimental data must be converted to the 97D observation space of `L2M2019Env`, which includes:
   - Pelvis state (position, velocity, orientation)
   - Joint angles and angular velocities
   - Muscle states (activation, fiber length, fiber velocity)
   - Ground reaction forces

2. **Action Space Mapping**: EMG signals must be mapped to the 22-muscle activation vector in range [0, 1]

3. **Missing Data**: Experimental datasets may not include all observation components (e.g., muscle fiber lengths). These can be:
   - Computed from joint angles using the OpenSim model
   - Initialized using default values
   - Excluded from the observation space during training

**Sources:** [docs/_docs/nips2019/environment.md:87-94](), [docs/_docs/nips2019/track_ML.md:17]()

---

### Workflow 3: Reflex Controller Parameter Tuning

```mermaid
graph TB
    subgraph "Experimental Reference"
        Dataset["Experimental Dataset<br/> Schwartz/Hamner/John"]
        TargetGait["Target Gait<br/>Patterns:<br/>Joint angles q_ref t<br/>Muscle EMG u_ref t"]
    end
    
    subgraph "Reflex Controller"
        Controller["OsimReflexCtrl<br/>45 parameters 3D<br/>37 parameters 2D"]
        ParamSpace["Parameter Space<br/>Gains: PG, DG, FG<br/>Targets: angles<br/>Modulation: c0, cv"]
        CMAES["CMA-ES Optimizer<br/>Population-based<br/>Parallel evaluation"]
    end
    
    subgraph "Simulation Loop"
        Env["L2M2019Env"]
        Simulate["Run simulation<br/>for gait cycle"]
        Extract["Extract kinematics:<br/>Joint angles q_sim t<br/>Muscle act. u_sim t"]
    end
    
    subgraph "Fitness Evaluation"
        Loss["Tracking Error:<br/>Σ || q_sim t - q_ref t ||²<br/>+ || u_sim t - u_ref t ||²"]
        Fitness["Fitness Score<br/> negative of loss "]
    end
    
    Dataset --> TargetGait
    TargetGait --> Loss
    
    ParamSpace --> CMAES
    CMAES --> Controller
    Controller --> Env
    Env --> Simulate
    Simulate --> Extract
    Extract --> Loss
    Loss --> Fitness
    Fitness --> CMAES
```

**Implementation Details:**
- The reflex controller is implemented in [examples/sim_L2M2019_controller.py]()
- Parameter optimization can use CMA-ES as shown in examples (see [CMA-ES Parameter Optimization](#8.5))
- The controller generates muscle stimulations based on sensory feedback
- Experimental data provides target trajectories to match during optimization

**Parameter Categories:**
| Category | Description | Example Parameters |
|----------|-------------|-------------------|
| **Proportional Gains (PG)** | Response strength to position error | `PG_HAM`, `PG_GLU`, `PG_VAS` |
| **Derivative Gains (DG)** | Response to velocity error | `DG_HAM`, `DG_SOL` |
| **Force Feedback Gains (FG)** | Response to muscle force | `FG_SOL`, `FG_GAS` |
| **Target Angles** | Desired joint configurations | `θ_hip_tgt`, `θ_knee_tgt` |
| **Velocity Modulation** | Speed-dependent adjustments | `c0`, `cv` coefficients |

**Sources:** [docs/_docs/nips2019/controller1.md:1-27](), [docs/_docs/nips2019/track_NM.md:16]()

---

### Workflow 4: Bootstrapping Reinforcement Learning

```mermaid
graph TB
    subgraph "Phase 1: Pre-training"
        ExpData["Experimental<br/>Demonstrations"]
        PrePolicy["Pre-train Policy<br/>via imitation learning"]
        InitPolicy["Initial Policy<br/>π_0 θ "]
    end
    
    subgraph "Phase 2: Fine-tuning with RL"
        Env["L2M2019Env"]
        Actor["Actor Network<br/>π θ : obs → action"]
        Critic["Critic Network<br/>Q θ : obs, action → value"]
        Memory["Replay Buffer<br/>Store transitions"]
    end
    
    subgraph "Training Loop"
        Explore["Exploration:<br/>Action + noise"]
        Reward["Reward Signal<br/>R_alive + R_step"]
        Update["DDPG Update:<br/>Actor-Critic<br/>Gradient ascent"]
    end
    
    subgraph "Benefits"
        Faster["Faster convergence<br/>vs random init"]
        Sample["Better sample<br/>efficiency"]
        Quality["Higher quality<br/>final policy"]
    end
    
    ExpData --> PrePolicy
    PrePolicy --> InitPolicy
    InitPolicy --> Actor
    
    Actor --> Env
    Env --> Explore
    Explore --> Memory
    Memory --> Update
    Update --> Actor
    Update --> Critic
    
    Env --> Reward
    Reward --> Critic
    
    InitPolicy --> Faster
    InitPolicy --> Sample
    InitPolicy --> Quality
```

**Advantages of Bootstrapping:**
1. **Reduced Exploration**: The initial policy already produces reasonable gaits, avoiding dangerous or unproductive exploratory actions
2. **Sample Efficiency**: Fewer environment interactions needed to reach good performance
3. **Stability**: Training starts from a stable region of the policy space rather than random initialization
4. **Transfer Learning**: Knowledge from multiple experimental datasets can be combined

**Implementation with DDPG:**
- See example training code in [examples/train_arm.py]() for the general DDPG setup
- Modify actor network initialization to load pre-trained weights from imitation learning
- Continue training with DDPG using the environment's reward function

**Sources:** [docs/_docs/nips2019/training.md:1-25](), [docs/_docs/nips2019/experimental.md:5]()

---

## Data Format Specifications

### Joint Angle Data Format

Experimental joint angle files typically contain time-series data in text format:

```
# Example structure for Schwartz 2008 joint_angles.txt
# Time (s) | Hip_Flexion_R | Hip_Flexion_L | Knee_Angle_R | Knee_Angle_L | Ankle_Angle_R | Ankle_Angle_L
0.00       | 25.3          | -15.2         | 5.8          | 62.1         | -10.5         | 8.2
0.01       | 26.1          | -14.5         | 6.2          | 61.8         | -10.1         | 8.5
...
```

### EMG Signal Data Format

EMG data represents muscle electrical activity as time-series:

```
# Example structure for Schwartz 2008 emg.txt
# Time (s) | GlutMax_R | Hamstring_R | RectFem_R | Vastus_R | Gastroc_R | Soleus_R | TibAnt_R
0.00       | 0.12      | 0.08        | 0.05      | 0.15     | 0.22      | 0.35     | 0.02
0.01       | 0.13      | 0.09        | 0.06      | 0.18     | 0.23      | 0.36     | 0.02
...
```

### Mapping to L2M2019Env Observation Space

The experimental data must be transformed to match the environment's observation dictionary structure:

| Experimental Data | L2M2019Env Observation Key | Processing Required |
|-------------------|---------------------------|---------------------|
| Hip flexion angle | `observation['joint_pos']['hip_r']` | Direct mapping |
| Hip abduction angle | `observation['joint_pos']['hip_abd_r']` | May need to be estimated |
| Knee angle | `observation['joint_pos']['knee_r']` | Direct mapping |
| Ankle angle | `observation['joint_pos']['ankle_r']` | Direct mapping |
| Joint velocities | `observation['joint_vel']` | Numerical differentiation |
| EMG signals | Target for action space (muscle activations) | Normalize to [0, 1] |
| Ground reaction forces | `observation['r_foot']['GRF']` | Direct mapping if available |

**Sources:** [docs/_docs/nips2019/environment.md:87-90]()

---

## Practical Integration Examples

### Example 1: Loading and Preprocessing Schwartz 2008 Data

```python
# Pseudocode for loading experimental data
import numpy as np

def load_schwartz_2008_data(speed_category='free'):
    """
    Load joint angle and EMG data from Schwartz 2008 study
    
    Args:
        speed_category: One of ['very_slow', 'slow', 'free', 'fast', 'very_fast']
    
    Returns:
        joint_angles: Dict with keys for each joint
        emg_signals: Dict with keys for each muscle group
        timestamps: Array of time points
    """
    # Download from S3
    joint_url = "https://s3.amazonaws.com/osim-rl/data/schwartz2008data/joint_angles.txt"
    emg_url = "https://s3.amazonaws.com/osim-rl/data/schwartz2008data/emg.txt"
    
    # Parse data files
    # Filter for specific speed category
    # Return structured data
    pass

def experimental_to_osim_observation(joint_angles, joint_velocities, pelvis_state):
    """
    Convert experimental data to L2M2019Env observation format
    
    Returns:
        observation: Dict matching env.observation_space structure
    """
    observation = {
        'pelvis': pelvis_state,  # Position, velocity, orientation
        'joint_pos': joint_angles,  # 8 DOF joint angles
        'joint_vel': joint_velocities,  # 8 DOF joint velocities
        # Additional fields...
    }
    return observation
```

**Sources:** [docs/_docs/nips2019/experimental.md:9-20]()

---

### Example 2: Behavioral Cloning Pipeline

```python
# Pseudocode for imitation learning from experimental data
from osim.env import L2M2019Env
import tensorflow as tf  # or torch

def create_demonstration_dataset(experimental_data):
    """
    Create supervised learning dataset from experimental trajectories
    """
    observations = []
    actions = []
    
    for trajectory in experimental_data:
        # Convert experimental joint angles/EMG to env format
        obs = experimental_to_osim_observation(trajectory)
        
        # Map EMG signals to muscle activations
        act = emg_to_muscle_activations(trajectory['emg'])
        
        observations.append(obs)
        actions.append(act)
    
    return observations, actions

def train_imitation_policy(observations, actions):
    """
    Train neural network policy via behavioral cloning
    """
    # Define policy network
    policy = create_policy_network(input_dim=97, output_dim=22)
    
    # Supervised learning loss
    def behavioral_cloning_loss(pred_actions, true_actions):
        return tf.reduce_mean(tf.square(pred_actions - true_actions))
    
    # Train policy to minimize prediction error
    # ... training loop ...
    
    return policy

# Usage with L2M2019Env
env = L2M2019Env(visualize=False)
obs_dict = env.reset()
policy = train_imitation_policy(observations, actions)
action = policy.predict(obs_dict)
obs_dict, reward, done, info = env.step(action)
```

**Sources:** [docs/_docs/nips2019/track_ML.md:17]()

---

## Data Access and Downloads

### Schwartz 2008 Dataset

**Access Method:** Direct download from AWS S3

```bash
# Download joint angle data
wget https://s3.amazonaws.com/osim-rl/data/schwartz2008data/joint_angles.txt

# Download EMG data
wget https://s3.amazonaws.com/osim-rl/data/schwartz2008data/emg.txt
```

**File Size:** Small text files (< 10 MB each)

---

### Hamner 2013 Dataset

**Access Method:** SimTK project repository

1. Navigate to: `https://simtk.org/projects/nmbl_running`
2. Create free SimTK account (if needed)
3. Download dataset from "Downloads" section
4. Extract motion capture files and computed muscle control results

**Data Includes:**
- `.trc` files: Marker trajectories
- `.mot` files: Joint angles, muscle forces
- `.sto` files: Muscle activations

**File Size:** Moderate (50-200 MB)

---

### John 2013 Dataset

**Access Method:** SimTK project repository

1. Navigate to: `https://simtk.org/projects/muscleprops`
2. Download dataset
3. Extract walking trials with and without perturbations

**Data Includes:**
- Normal walking conditions
- Walking with applied perturbations
- Muscle activation patterns
- Ground reaction forces

**File Size:** Moderate (50-200 MB)

**Sources:** [docs/_docs/nips2019/experimental.md:9-46]()

---

## Integration with Specific Environments

### L2M2019Env (NeurIPS 2019 Challenge)

**Relevant Datasets:** All three (Schwartz, Hamner, John)

**Use Cases:**
- **Round 1 Training**: Use Schwartz 2008 walking data at free speed to bootstrap policies for `difficulty=2`
- **Round 2 Training**: Use multiple speed categories and disturbance data to train robust, adaptive controllers
- **Validation**: Compare simulation joint angles and muscle activations against experimental reference

**Model Compatibility:**
- 22 muscles in simulation vs. typically 8-12 muscle groups in experimental EMG
- Requires mapping multiple simulation muscles to single EMG channel
- Example: `GAS` and `SOL` both contribute to ankle plantarflexion EMG

---

### L2RunEnv (NIPS 2017 Challenge)

**Primary Dataset:** Hamner 2013 running dataset

**Use Cases:**
- Training running controllers
- Understanding muscle force contributions at different speeds
- Validating running biomechanics in simulation

**Model Compatibility:**
- 18 muscles in `L2RunEnv`
- Subset of L2M2019 muscle set
- Good correspondence with running dataset muscles

---

### ProstheticsEnv (NIPS 2018 Challenge)

**Relevant Datasets:** John 2013 (disturbance response)

**Use Cases:**
- Training controllers that maintain stability with altered musculoskeletal structure
- Understanding compensatory strategies
- Validating prosthetic limb control

**Special Considerations:**
- Model includes prosthetic leg with different dynamics
- May need to adapt experimental data for asymmetric gait patterns

**Sources:** [docs/_docs/nips2019/environment.md:12-13]()

---

## Summary Table: Dataset-to-Use-Case Mapping

| Dataset | Primary Use | Secondary Uses | Compatible Environments | Key Features |
|---------|------------|----------------|------------------------|--------------|
| **Schwartz 2008** | Walking controller training | Speed adaptation, validation | L2M2019Env, ProstheticsEnv | Multiple speeds, EMG + kinematics |
| **Hamner 2013** | Running controller training | High-speed locomotion, muscle forces | L2RunEnv, L2M2019Env (difficulty=3) | Full biomechanics, force analysis |
| **John 2013** | Robustness training | Stability validation, perturbation response | L2M2019Env, ProstheticsEnv | Normal + disturbed conditions |

**Sources:** [docs/_docs/nips2019/experimental.md:1-47](), [docs/_docs/nips2019/environment.md:1-100]()

---

# Page: OpenSim Model Details

# OpenSim Model Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osim/http/__init__.py](osim/http/__init__.py)
- [osim/http/client.py](osim/http/client.py)
- [osim/models/gait9dof18musc.osim](osim/models/gait9dof18musc.osim)
- [tests/test.env.py](tests/test.env.py)
- [tests/test.manager.py](tests/test.manager.py)
- [tests/test.obstacles.py](tests/test.obstacles.py)
- [tests/test.rollback.py](tests/test.rollback.py)
- [tests/test.segfault.py](tests/test.segfault.py)
- [tests/test.simulation.py](tests/test.simulation.py)

</details>



## Purpose and Scope

This page provides a deep dive into the structure and components of OpenSim model files (`.osim` format) used in osim-rl environments. These XML-based files define the biomechanical models including bodies, joints, muscles, and visualization elements. Understanding this structure is essential for researchers who want to modify existing models or create custom environments.

For information about how models are loaded and managed at runtime, see [State Management and Rollback](#10.1). For creating new environments that use these models, see [Creating Custom Environments](#10.2).

---

## Model File Structure

OpenSim model files use XML format (version 30000) with a hierarchical structure. Each model contains several major components organized within the root `<Model>` element.

### High-Level Organization

```mermaid
graph TB
    Model["Model<br/>(root element)"]
    Meta["Metadata<br/>credits, publications<br/>length_units, force_units<br/>gravity"]
    BodySet["BodySet<br/>Physical bodies"]
    ForceSet["ForceSet<br/>Muscles & Actuators"]
    ContactSet["ContactGeometrySet<br/>Collision geometry"]
    ControllerSet["ControllerSet<br/>Added at runtime"]
    
    Model --> Meta
    Model --> BodySet
    Model --> ForceSet
    Model --> ContactSet
    Model --> ControllerSet
    
    BodySet --> Bodies["Body elements<br/>mass, inertia<br/>Joint definitions"]
    ForceSet --> Muscles["Thelen2003Muscle<br/>CoordinateLimitForce"]
    ContactSet --> Contact["ContactSphere<br/>ContactMesh"]
```

**Sources:** [osim/models/gait9dof18musc.osim:1-10]()

### Model Metadata

The model header specifies physical constants and documentation:

| Property | Value | Description |
|----------|-------|-------------|
| `length_units` | `meters` | All distances in meters |
| `force_units` | `N` | All forces in Newtons |
| `gravity` | `0 -9.80665 0` | Gravity vector (m/s²) |
| `credits` | Text | Model attribution and licensing |
| `publications` | Text | Relevant scientific papers |

**Sources:** [osim/models/gait9dof18musc.osim:4-9]()

---

## Body Definitions

Bodies are rigid segments with mass properties connected by joints. Each `<Body>` element defines the physical and visual properties of a segment.

### Body Properties

```mermaid
graph LR
    Body["Body Element"]
    Physical["Physical Properties<br/>• mass (kg)<br/>• mass_center (x,y,z)<br/>• inertia_xx, yy, zz<br/>• inertia_xy, xz, yz"]
    Joint["Joint Definition<br/>Connects to parent"]
    Visual["VisibleObject<br/>GeometrySet<br/>DisplayGeometry"]
    Wrap["WrapObjectSet<br/>Muscle wrapping"]
    
    Body --> Physical
    Body --> Joint
    Body --> Visual
    Body --> Wrap
```

**Sources:** [osim/models/gait9dof18musc.osim:44-198]()

### Example: Pelvis Body

The pelvis is the root body in locomotion models, typically connected to ground via a `PlanarJoint`:

| Property | Value | Unit |
|----------|-------|------|
| `mass` | 11.777 | kg |
| `mass_center` | -0.0707 0 0 | m |
| `inertia_xx` | 0.1028 | kg·m² |
| `inertia_yy` | 0.0871 | kg·m² |
| `inertia_zz` | 0.0579 | kg·m² |

**Sources:** [osim/models/gait9dof18musc.osim:44-52]()

### Inertia Tensor

The inertia properties define the body's resistance to rotation. The full inertia tensor is:

```
I = [Ixx  Ixy  Ixz]
    [Ixy  Iyy  Iyz]
    [Ixz  Iyz  Izz]
```

For symmetric bodies, off-diagonal terms (`inertia_xy`, `inertia_xz`, `inertia_yz`) are typically zero.

**Sources:** [osim/models/gait9dof18musc.osim:47-52]()

---

## Joint Types

OpenSim supports multiple joint types that define how bodies move relative to their parents. Each joint type provides different degrees of freedom (DOF).

### Joint Type Comparison

```mermaid
graph TB
    subgraph PlanarJoint["PlanarJoint (3 DOF)"]
        PJ_Coords["Coordinates:<br/>• 1 rotation (rz)<br/>• 2 translations (tx, ty)"]
        PJ_Use["Usage:<br/>ground_pelvis"]
    end
    
    subgraph PinJoint["PinJoint (1 DOF)"]
        PIN_Coords["Coordinates:<br/>• 1 rotation<br/>around single axis"]
        PIN_Use["Usage:<br/>hip_r, hip_l<br/>ankle_r, ankle_l"]
    end
    
    subgraph CustomJoint["CustomJoint (variable DOF)"]
        CJ_Coords["SpatialTransform:<br/>• 6 TransformAxis<br/>• Function-based<br/>motion coupling"]
        CJ_Use["Usage:<br/>knee_r, knee_l<br/>complex kinematics"]
    end
    
    subgraph WeldJoint["WeldJoint (0 DOF)"]
        WJ_Coords["Coordinates:<br/>• None<br/>• Fixed connection"]
        WJ_Use["Usage:<br/>subtalar_r/l<br/>mtp_r/l (toes)"]
    end
```

**Sources:** [osim/models/gait9dof18musc.osim:54-584]()

### PlanarJoint Details

PlanarJoint allows movement in a 2D plane with rotation. Used for `ground_pelvis` connection in 2D locomotion models.

**XML Structure:**
```xml
<PlanarJoint name="ground_pelvis">
    <parent_body>ground</parent_body>
    <location_in_parent>0 0 0</location_in_parent>
    <orientation_in_parent>0 0 0</orientation_in_parent>
    <location>0 0 0</location>
    <orientation>0 0 0</orientation>
    <CoordinateSet>
        <Coordinate name="pelvis_tilt">      <!-- rotation -->
        <Coordinate name="pelvis_tx">        <!-- translation x -->
        <Coordinate name="pelvis_ty">        <!-- translation y -->
    </CoordinateSet>
</PlanarJoint>
```

**Sources:** [osim/models/gait9dof18musc.osim:54-128]()

### PinJoint Details

PinJoint provides rotation around a single axis. Used for hip and ankle joints.

**XML Structure:**
```xml
<PinJoint name="hip_r">
    <parent_body>pelvis</parent_body>
    <location_in_parent>-0.0707 -0.0661 0.0835</location_in_parent>
    <orientation_in_parent>0 0 0</orientation_in_parent>
    <location>0 0 0</location>
    <orientation>0 0 0</orientation>
    <CoordinateSet>
        <Coordinate name="hip_flexion_r">
            <motion_type>rotational</motion_type>
            <default_value>0</default_value>
            <range>-2.0943951 2.0943951</range>  <!-- ±120 degrees -->
            <clamped>false</clamped>
            <locked>false</locked>
        </Coordinate>
    </CoordinateSet>
</PinJoint>
```

**Sources:** [osim/models/gait9dof18musc.osim:210-247]()

### CustomJoint Details

CustomJoint uses `SpatialTransform` to define complex, coupled motions. The knee joint uses this to model translation coupled with rotation (simulating ligament constraints).

**XML Structure:**
```xml
<CustomJoint name="knee_r">
    <parent_body>femur_r</parent_body>
    <SpatialTransform>
        <!-- 3 rotations -->
        <TransformAxis name="rotation1">
            <coordinates>knee_angle_r</coordinates>
            <axis>0 0 1</axis>
            <function>
                <LinearFunction>
                    <coefficients>1 0</coefficients>
                </LinearFunction>
            </function>
        </TransformAxis>
        <!-- 3 translations with coupled motion -->
        <TransformAxis name="translation1">
            <coordinates>knee_angle_r</coordinates>
            <axis>1 0 0</axis>
            <function>
                <SimmSpline>
                    <x>-2.0944 -1.74533 ... 2.0944</x>
                    <y>-0.0032 0.00179 ... -0.00525</y>
                </SimmSpline>
            </function>
        </TransformAxis>
        <!-- ... more TransformAxis elements -->
    </SpatialTransform>
</CustomJoint>
```

The `SimmSpline` function couples anterior-posterior translation with knee flexion angle, modeling physiological knee motion.

**Sources:** [osim/models/gait9dof18musc.osim:297-413]()

### WeldJoint Details

WeldJoint creates a fixed connection with no degrees of freedom. Used for subtalar (talus-calcaneus) and metatarsophalangeal (foot-toes) joints.

**XML Structure:**
```xml
<WeldJoint name="subtalar_r">
    <parent_body>talus_r</parent_body>
    <location_in_parent>-0.04877 -0.04195 0.00792</location_in_parent>
    <orientation_in_parent>0 0 0</orientation_in_parent>
    <location>0 0 0</location>
    <orientation>0 0 0</orientation>
    <CoordinateSet>
        <objects />  <!-- Empty - no DOF -->
    </CoordinateSet>
</WeldJoint>
```

**Sources:** [osim/models/gait9dof18musc.osim:566-584]()

---

## Coordinate Definitions

Each joint's degrees of freedom are parameterized by `<Coordinate>` elements. Coordinates can be rotational or translational.

### Coordinate Properties

| Property | Type | Description |
|----------|------|-------------|
| `motion_type` | `rotational` or `translational` | Type of motion |
| `default_value` | float | Initial value (radians or meters) |
| `default_speed_value` | float | Initial velocity (rad/s or m/s) |
| `range` | min max | Valid range of motion |
| `clamped` | boolean | Enforce range limits |
| `locked` | boolean | Fix at default value |
| `prescribed` | boolean | Follow prescribed function |
| `prescribed_function` | Function | Time-dependent prescription |

**Sources:** [osim/models/gait9dof18musc.osim:69-86]()

### Example: Pelvis Tilt Coordinate

```xml
<Coordinate name="pelvis_tilt">
    <motion_type>rotational</motion_type>
    <default_value>-0.05</default_value>        <!-- -2.86 degrees -->
    <default_speed_value>0</default_speed_value>
    <range>-1.57079633 1.57079633</range>       <!-- ±90 degrees -->
    <clamped>false</clamped>
    <locked>false</locked>
    <prescribed>false</prescribed>
</Coordinate>
```

**Sources:** [osim/models/gait9dof18musc.osim:69-86]()

---

## Muscle Models

Muscles are defined in the `<ForceSet>` section using `Thelen2003Muscle` actuators. Each muscle wraps around geometry and generates force based on activation and musculotendon dynamics.

### Muscle-to-Code Mapping

```mermaid
graph TB
    subgraph "Model File (.osim)"
        OSIM_ForceSet["ForceSet"]
        OSIM_Muscle["Thelen2003Muscle<br/>• max_isometric_force<br/>• optimal_fiber_length<br/>• tendon_slack_length<br/>• pennation_angle<br/>• GeometryPath"]
    end
    
    subgraph "Python Runtime"
        OsimModel["osim.env.osim.OsimModel"]
        InitSystem["initSystem()<br/>Creates opensim.State"]
        GetMuscles["model.getMuscles()<br/>Returns MuscleSet"]
        Controller["PrescribedController<br/>addActuator(muscle)"]
    end
    
    subgraph "Control Loop"
        Action["action[i]<br/>activation value"]
        SetExcitation["controller.prescribeControlForActuator()"]
        Integrate["manager.integrate(t)"]
        GetActivation["muscle.getActivation(state)"]
    end
    
    OSIM_ForceSet --> OSIM_Muscle
    OSIM_Muscle --> OsimModel
    OsimModel --> InitSystem
    InitSystem --> GetMuscles
    GetMuscles --> Controller
    
    Action --> SetExcitation
    SetExcitation --> Controller
    Controller --> Integrate
    Integrate --> GetActivation
```

**Sources:** [tests/test.manager.py:18-30]()

### Thelen2003Muscle Properties

| Property | Description | Typical Units |
|----------|-------------|---------------|
| `max_isometric_force` | Maximum force at optimal length | N |
| `optimal_fiber_length` | Length at which max force occurs | m |
| `tendon_slack_length` | Length of relaxed tendon | m |
| `pennation_angle_at_optimal` | Fiber angle at optimal length | radians |
| `max_contraction_velocity` | Maximum shortening velocity | fiber_lengths/s |
| `activation_time_constant` | Rise time for activation | s |
| `deactivation_time_constant` | Fall time for deactivation | s |

### GeometryPath Definition

Each muscle's `<GeometryPath>` defines attachment points and wrapping surfaces:

```xml
<GeometryPath>
    <PathPointSet>
        <PathPoint name="glut_max1-P1">
            <body>pelvis</body>
            <location>-0.1349 0.0176 0.0563</location>
        </PathPoint>
        <PathPoint name="glut_max1-P2">
            <body>femur_r</body>
            <location>-0.0426 -0.053 0.0234</location>
        </PathPoint>
    </PathPointSet>
    <PathWrapSet>
        <!-- Optional wrapping surfaces -->
    </PathWrapSet>
</GeometryPath>
```

Muscles generate moment arms around joints based on how their paths cross joint centers.

---

## Contact Geometry

Contact geometry enables ground reaction forces and collision detection. Common types include `ContactSphere` and `ContactMesh`.

### Programmatic Contact Addition

The test suite demonstrates adding contact geometry at runtime:

```mermaid
graph LR
    CreateBody["opensim.Body()<br/>mass, inertia"]
    CreateJoint["FreeJoint<br/>or other joint type"]
    CreateContact["ContactSphere(radius, location, body)<br/>ContactMesh(filename, ...)"]
    AddToModel["model.addComponent(body)<br/>model.addComponent(joint)<br/>model.addContactGeometry(contact)"]
    InitSystem["model.initSystem()<br/>Finalizes model"]
    
    CreateBody --> CreateJoint
    CreateJoint --> CreateContact
    CreateContact --> AddToModel
    AddToModel --> InitSystem
```

**Sources:** [tests/test.obstacles.py:14-36]()

### ContactSphere Example

```python
# Create contact sphere attached to body
r = 0.4  # radius in meters
sphere_location = opensim.Vec3(0, 0, 0)  # relative to body
contact = opensim.ContactSphere(r, sphere_location, body)
model.addContactGeometry(contact)
```

**Sources:** [tests/test.obstacles.py:32-33]()

### Dynamic Contact Updates

Contact geometry can be modified between simulation steps:

```python
# Update contact sphere radius
new_radius = i * 0.005
ballContact.setRadius(new_radius)

# Update location via PhysicalOffsetFrame
new_location = opensim.Vec3(float(i) / 5, 0, 0)
opensim.PhysicalOffsetFrame.safeDownCast(
    ballJoint.getChildFrame()
).set_translation(new_location)

# Reinitialize state after modifications
state = model.initializeState()
```

**Sources:** [tests/test.obstacles.py:51-60]()

---

## Programmatic Model Manipulation

Models loaded from `.osim` files can be modified programmatically using the OpenSim Python API.

### Model Loading and Controller Setup

```mermaid
graph TB
    LoadModel["opensim.Model(model_path)"]
    CreateController["opensim.PrescribedController()"]
    InitSystem["model.initSystem()<br/>Returns initial State"]
    GetMuscles["model.getMuscles()"]
    AddActuators["brain.addActuator(muscle)<br/>For each muscle"]
    PrescribeFunctions["opensim.Constant(value)<br/>brain.prescribeControlForActuator(i, func)"]
    AddController["model.addController(brain)"]
    ReinitSystem["model.initSystem()<br/>With controller"]
    CreateManager["opensim.Manager(model)"]
    Integrate["manager.integrate(time)"]
    
    LoadModel --> CreateController
    CreateController --> InitSystem
    InitSystem --> GetMuscles
    GetMuscles --> AddActuators
    AddActuators --> PrescribeFunctions
    PrescribeFunctions --> AddController
    AddController --> ReinitSystem
    ReinitSystem --> CreateManager
    CreateManager --> Integrate
```

**Sources:** [tests/test.manager.py:8-74]()

### Modifying Muscle Properties

```python
# Load model
model = opensim.Model("gait9dof18musc.osim")
state = model.initSystem()

# Get muscle set
muscleSet = model.getMuscles()

# Modify maximum force of first muscle
muscleSet.get(0).setMaxIsometricForce(100000.0)

# Access individual muscles by index
for j in range(muscleSet.getSize()):
    muscle = muscleSet.get(j)
    activation = muscle.getActivation(state)
    excitation = muscle.getExcitation(state)
```

**Sources:** [tests/test.manager.py:20-79]()

### Adding Custom Bodies and Joints

```python
# Create new body
blockos = opensim.Body(
    'blockos',                                    # name
    0.0001,                                       # mass (kg)
    opensim.Vec3(0),                              # mass center
    opensim.Inertia(1, 1, 0.0001, 0, 0, 0)       # inertia tensor
)

# Create pin joint connecting to ground
pj = opensim.PinJoint(
    "pinblock",                                   # name
    model.getGround(),                            # parent
    opensim.Vec3(-0.5, 0, 0),                     # location in parent
    opensim.Vec3(0, 0, 0),                        # orientation in parent
    blockos,                                      # child
    opensim.Vec3(0, 0, 0),                        # location in child
    opensim.Vec3(0, 0, 0)                         # orientation in child
)

# Add visual geometry
bodyGeometry = opensim.Ellipsoid(0.1, 0.1, 0.1)
bodyGeometry.setColor(opensim.Gray)
blockos.attachGeometry(bodyGeometry)

# Add components to model
model.addComponent(pj)
model.addComponent(blockos)

# Add contact geometry
block = opensim.ContactSphere(0.4, opensim.Vec3(0, 0, 0), blockos)
model.addContactGeometry(block)

# Must reinitialize after modifications
state = model.initSystem()
```

**Sources:** [tests/test.manager.py:31-48]()

### Force Set and Ligaments

In addition to muscles, the `ForceSet` contains other force-producing elements:

```python
# Access all forces
forceSet = model.getForceSet()

# Get ligaments (coordinate limit forces)
ligamentSet = []
for j in range(20, 26):
    ligament = opensim.CoordinateLimitForce.safeDownCast(
        forceSet.get(j)
    )
    ligamentSet.append(ligament)

# Calculate ligament forces
model.realizeDynamics(state)
for lig in ligamentSet:
    force = lig.calcLimitForce(state)
```

**Sources:** [tests/test.manager.py:57-83]()

---

## Visualization Geometry

Visual representation is separate from collision geometry, defined in `<VisibleObject>` elements within each body.

### DisplayGeometry Structure

```xml
<VisibleObject>
    <GeometrySet>
        <DisplayGeometry>
            <geometry_file>femur.vtp</geometry_file>
            <color>1 1 1</color>              <!-- RGB [0,1] -->
            <texture_file></texture_file>
            <transform>0 0 0 0 0 0</transform>  <!-- rX rY rZ tx ty tz -->
            <scale_factors>1 1 1</scale_factors>
            <display_preference>4</display_preference>  <!-- 0:Hide 4:Shaded -->
            <opacity>1</opacity>
        </DisplayGeometry>
    </GeometrySet>
    <show_axes>false</show_axes>
</VisibleObject>
```

**Supported geometry formats:**
- `.vtp` - VTK PolyData (most common)
- `.stl` - Stereolithography
- `.obj` - Wavefront OBJ

**Sources:** [osim/models/gait9dof18musc.osim:249-280]()

---

## Model Files Used in osim-rl

The repository includes several standard models:

| Model File | DOF | Muscles | Description | Environments |
|------------|-----|---------|-------------|--------------|
| `gait9dof18musc.osim` | 9 | 18 | 2D planar gait model | L2RunEnv |
| `gait14dof22musc.osim` | 8 | 22 | 3D reduced gait model | L2M2019Env |
| `gait14dof22musc_20170320.osim` | 14 | 19 | 3D model with prosthetic | ProstheticsEnv |
| `arm2dof6musc.osim` | 2 | 6 | 2D arm reaching | Arm2DEnv |

### DOF Breakdown by Model

**gait9dof18musc.osim (9 DOF):**
- 3 DOF: pelvis (rotation, x-translation, y-translation)
- 2 DOF: right leg (hip flexion, knee angle, ankle angle)
- 2 DOF: left leg (hip flexion, knee angle, ankle angle)

Note: Subtalar and MTP joints are welded (0 DOF)

**gait14dof22musc.osim (8 DOF for L2M2019):**
Uses 3D model but constrains to sagittal plane motion in L2M2019Env

**Sources:** [osim/models/gait9dof18musc.osim:1-4]()

---

## Integration with osim-rl

The model loading and integration workflow in osim-rl environments:

```mermaid
graph TB
    subgraph "Environment Initialization"
        EnvInit["L2RunEnv.__init__()"]
        OsimInit["OsimModel.__init__()"]
        LoadModel["opensim.Model(model_path)"]
    end
    
    subgraph "Model Configuration"
        ConfigDOF["get_observation_space_details()<br/>Parse state_desc"]
        ConfigMuscles["get_action_space_details()<br/>Parse act2mus mapping"]
        AddController["PrescribedController setup"]
        InitSystem["model.initSystem()"]
    end
    
    subgraph "Simulation Loop"
        Reset["env.reset()"]
        SetState["osim_model.set_state()"]
        Step["env.step(action)"]
        SetActions["Set muscle activations"]
        Integrate["manager.integrate()"]
        GetState["osim_model.get_state()"]
    end
    
    EnvInit --> OsimInit
    OsimInit --> LoadModel
    LoadModel --> ConfigDOF
    ConfigDOF --> ConfigMuscles
    ConfigMuscles --> AddController
    AddController --> InitSystem
    
    InitSystem --> Reset
    Reset --> SetState
    SetState --> Step
    Step --> SetActions
    SetActions --> Integrate
    Integrate --> GetState
```

The `state_desc` dictionary maps observation elements to OpenSim state components, and the `act2mus` dictionary maps action indices to muscle names. These are environment-specific and must match the model structure.

**Sources:** [tests/test.manager.py:8-30](), [tests/test.env.py:6-14]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/_docs/credits.md](docs/_docs/credits.md)
- [tests/test.env.py](tests/test.env.py)
- [tests/test.manager.py](tests/test.manager.py)
- [tests/test.obstacles.py](tests/test.obstacles.py)
- [tests/test.rollback.py](tests/test.rollback.py)
- [tests/test.segfault.py](tests/test.segfault.py)
- [tests/test.simulation.py](tests/test.simulation.py)

</details>



This page provides information for developers and contributors working on the osim-rl codebase. It covers the testing infrastructure, documentation system, development setup, and contribution workflows. For information about creating custom environments, see [Creating Custom Environments](#10.2). For details about the core architecture components being tested, see [Core Architecture](#3).

---

## Development Setup

The osim-rl repository follows a standard Python package structure with environment implementations in `osim/env/`, model files in `osim/models/`, and HTTP/Redis clients in `osim/http/` and `osim/redis/` respectively.

### Repository Structure

```
osim-rl/
├── osim/                  # Main package directory
│   ├── env/              # Environment implementations
│   ├── models/           # .osim model files
│   ├── http/             # AIcrowd HTTP client
│   └── redis/            # Redis service for parallel evaluation
├── tests/                # Test suite
├── docs/                 # Jekyll documentation site
└── examples/             # Example scripts
```

### Development Dependencies

In addition to the standard installation dependencies (see [Getting Started](#2)), development requires:

- **Testing**: `unittest` (Python standard library)
- **Documentation**: `bundler`, `jekyll`, Ruby gems
- **Linting/Formatting**: Not specified in repository

Sources: Repository structure inferred from file paths

---

## Testing Infrastructure

The test suite in `tests/` validates core OpenSim integration, environment behavior, and edge case handling. Tests are implemented using Python's `unittest` framework and can be run individually or as a suite.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Categories"
        EnvTests["Environment Tests<br/>test.env.py<br/>test.simulation.py"]
        StateTests["State Management Tests<br/>test.rollback.py"]
        OpenSimTests["OpenSim Integration Tests<br/>test.manager.py<br/>test.obstacles.py"]
        EdgeCaseTests["Edge Case Tests<br/>test.segfault.py"]
    end
    
    subgraph "Core Components Under Test"
        OsimModel["OsimModel<br/>osim/env/osim.py"]
        L2RunEnv["L2RunEnv<br/>osim/env/run.py"]
        OpenSim["opensim module<br/>OpenSim Python API"]
    end
    
    subgraph "Test Targets"
        Reset["reset implementation"]
        Step["step implementation"]
        StateManagement["get_state/set_state"]
        ActionValidation["Action space validation"]
        Integration["opensim.Manager integration"]
        ContactGeometry["Contact geometry handling"]
    end
    
    EnvTests --> L2RunEnv
    StateTests --> OsimModel
    OpenSimTests --> OpenSim
    EdgeCaseTests --> L2RunEnv
    
    L2RunEnv --> Reset
    L2RunEnv --> Step
    L2RunEnv --> ActionValidation
    
    OsimModel --> StateManagement
    
    OpenSim --> Integration
    OpenSim --> ContactGeometry
    
    style EnvTests fill:#f9f9f9
    style StateTests fill:#f9f9f9
    style OpenSimTests fill:#f9f9f9
    style EdgeCaseTests fill:#f9f9f9
```

**Test Architecture Overview**: The test suite is organized into four categories targeting different aspects of the system. Environment tests validate the Gym interface implementation, state management tests verify rollback functionality, OpenSim integration tests exercise low-level physics engine features, and edge case tests catch potential segmentation faults and memory issues.

Sources: [tests/test.env.py:1-24](), [tests/test.rollback.py:1-21](), [tests/test.manager.py:1-88](), [tests/test.obstacles.py:1-65](), [tests/test.segfault.py:1-47](), [tests/test.simulation.py:1-16]()

---

### Environment Tests

#### test.env.py

[tests/test.env.py:1-24]() implements `SimulationTest` class with two test methods:

| Test Method | Purpose | Validation |
|-------------|---------|------------|
| `test_reset()` | Multiple environment resets | Verifies environment can be reset 10 times without errors |
| `test_actions()` | Action space validation | Verifies NaN detection (`action[5] = np.NaN`) raises `ValueError` |

The NaN detection test ensures that invalid actions are caught before being passed to the OpenSim integrator, preventing silent failures or numerical instability.

**Running**: `python tests/test.env.py`

Sources: [tests/test.env.py:5-21]()

---

#### test.simulation.py

[tests/test.simulation.py:1-16]() provides a minimal simulation test (`SimulationTest.test1`) that duplicates the NaN validation from `test.env.py`. This appears to be an earlier version of the same test.

Sources: [tests/test.simulation.py:1-16]()

---

### State Management Tests

#### test.rollback.py

[tests/test.rollback.py:1-21]() validates the state save/restore functionality critical for trajectory replay and error recovery (see [State Management and Rollback](#10.1)).

**Test Flow**:

```mermaid
graph LR
    A["env.reset()"] --> B["Run 30 steps"]
    B --> C["state_old = env.osim_model.get_state()"]
    C --> D["Continue to step 49"]
    D --> E["env.osim_model.set_state(state_old)"]
    E --> F["Continue to step 79"]
    
    C -.saves state at.-> StateT30["State at t=30"]
    E -.restores.-> StateT30
```

**Key Code**:
- [tests/test.rollback.py:12](): `state_old = env.osim_model.get_state()` - Saves state at step 30
- [tests/test.rollback.py:16](): `env.osim_model.set_state(state_old)` - Restores state every 50 steps
- Requires visualization enabled (`visualize=True`) to observe rollback behavior

Sources: [tests/test.rollback.py:1-21]()

---

### OpenSim Integration Tests

#### test.manager.py

[tests/test.manager.py:1-88]() exercises low-level OpenSim functionality required for the osim-rl integration. This test demonstrates proper usage patterns for developers extending the system.

**Tested Components**:

```mermaid
graph TB
    Model["opensim.Model<br/>gait9dof18musc.osim"]
    
    subgraph "Controller Setup"
        Brain["opensim.PrescribedController"]
        Muscles["model.getMuscles()"]
        Constants["opensim.Constant(1.0)<br/>per muscle"]
    end
    
    subgraph "Dynamic Model Modification"
        Body["opensim.Body('blockos')"]
        Joint["opensim.PinJoint('pinblock')"]
        Contact["opensim.ContactSphere(0.4)"]
        Geometry["opensim.Ellipsoid(0.1)"]
    end
    
    subgraph "Simulation Loop"
        Manager["opensim.Manager"]
        Integration["manager.integrate(t)"]
        Realization["model.realizeDynamics(state)"]
    end
    
    subgraph "Runtime Queries"
        Activation["muscle.getActivation(state)"]
        Excitation["muscle.getExcitation(state)"]
        LimitForces["ligament.calcLimitForce(state)"]
    end
    
    Model --> Brain
    Model --> Muscles
    Muscles --> Constants
    Constants --> Brain
    
    Brain --> Model
    Body --> Model
    Joint --> Model
    Contact --> Model
    Geometry --> Body
    
    Model --> Manager
    Manager --> Integration
    Integration --> Realization
    Realization --> Activation
    Realization --> Excitation
    Realization --> LimitForces
```

**Test Sequence**:
1. **Model Loading** [tests/test.manager.py:9-11](): Load `gait9dof18musc.osim` with visualizer
2. **Controller Creation** [tests/test.manager.py:15-28](): Create `PrescribedController`, add all muscles, prescribe constant excitations
3. **Dynamic Body Addition** [tests/test.manager.py:31-48](): Add new body (`blockos`) with `PinJoint` and `ContactSphere` after initial model loading
4. **Re-initialization** [tests/test.manager.py:51-52](): Call `model.initSystem()` again to incorporate modifications
5. **Force Modification** [tests/test.manager.py:55](): Modify `maxIsometricForce` of first muscle
6. **Ligament Access** [tests/test.manager.py:58-60](): Safely downcast `CoordinateLimitForce` elements from `ForceSet`
7. **Integration Loop** [tests/test.manager.py:67-87](): Run 20 steps, updating controller values and querying muscle/ligament states
8. **State Rollback** [tests/test.manager.py:86-87](): Demonstrate state reset every 100 frames

**Key Insights for Developers**:
- Models can be modified after loading but before final `initSystem()` call
- `realizeDynamics(state)` must be called before querying state-dependent quantities
- State rollback uses `opensim.State(state0)` copy constructor
- Controller values can be updated between integration steps via `controllers[j].setValue(value)`

Sources: [tests/test.manager.py:1-88]()

---

#### test.obstacles.py

[tests/test.obstacles.py:1-65]() demonstrates dynamic obstacle creation and repositioning during simulation, useful for understanding how to implement moving obstacles or targets.

**Test Sequence**:
1. **Ball Creation** [tests/test.obstacles.py:14-18](): Create minimal-mass body with ellipsoid geometry
2. **FreeJoint Attachment** [tests/test.obstacles.py:21-29](): Attach ball via `FreeJoint` with 6 DOF
3. **Contact Geometry** [tests/test.obstacles.py:32-33](): Add `ContactSphere` for collision detection
4. **DOF Locking** [tests/test.obstacles.py:38-39](): Lock all 6 coordinates to fix position
5. **Dynamic Repositioning** [tests/test.obstacles.py:50-64](): Every 10 frames:
   - Update ball position via `PhysicalOffsetFrame.set_translation()`
   - Change contact sphere radius
   - Re-initialize state
   - Unlock/re-lock coordinates

This pattern is relevant for implementing dynamic targets in custom environments.

Sources: [tests/test.obstacles.py:1-65]()

---

#### test.segfault.py

[tests/test.segfault.py:1-47]() is a regression test for segmentation faults that occurred with repeated model instantiation and environment creation.

**Test Pattern**:
- Create multiple `opensim.Body` objects before model loading [tests/test.segfault.py:4-5]()
- Call `test()` function twice to detect memory corruption [tests/test.segfault.py:36-37]()
- Create multiple `L2RunEnv` instances and call methods in specific order [tests/test.segfault.py:41-46]()

This test should pass without segfaults. If it fails, indicates issues with OpenSim Python bindings or memory management.

Sources: [tests/test.segfault.py:1-47]()

---

### Running Tests

**Individual Tests**:
```bash
python tests/test.env.py
python tests/test.rollback.py
python tests/test.manager.py
```

**All Tests** (if test discovery configured):
```bash
python -m unittest discover tests/
```

**Test Dependencies**:
- All tests require `opensim` module installed
- Most tests use `L2RunEnv`, requiring `gait9dof18musc.osim` model
- `test.rollback.py` requires display/X server for visualization

Sources: [tests/test.env.py:23-24](), [tests/test.simulation.py:15-16]()

---

## Documentation System

The documentation website is built using Jekyll, a static site generator. The site source lives in `docs/` and is deployed to https://osim-rl.kidzinski.com/.

### Documentation Build Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        Config["_config.yml<br/>Site configuration"]
        Docs["_docs/<br/>Documentation pages"]
        Posts["_posts/<br/>News items"]
        Tutorials["_tutorials/<br/>Tutorial pages"]
    end
    
    subgraph "Jekyll Processing"
        Bundler["bundle install<br/>Install dependencies"]
        Jekyll["bundle exec jekyll serve<br/>Build + serve"]
    end
    
    subgraph "Output"
        Site["_site/<br/>Generated HTML"]
        LocalServer["localhost:4000<br/>Development server"]
    end
    
    subgraph "Deployment"
        GitHub["GitHub Pages<br/>or static hosting"]
    end
    
    Config --> Jekyll
    Docs --> Jekyll
    Posts --> Jekyll
    Tutorials --> Jekyll
    
    Bundler --> Jekyll
    Jekyll --> Site
    Jekyll --> LocalServer
    Site --> GitHub
    
    style Config fill:#f9f9f9
    style Docs fill:#f9f9f9
    style Posts fill:#f9f9f9
    style Tutorials fill:#f9f9f9
```

**Documentation Build Pipeline**: Jekyll processes Markdown files from three collections (_docs, _posts, _tutorials) along with configuration to generate static HTML. The build process can serve locally for development or generate files for deployment.

Sources: [docs/README.md:1-8](), [docs/_config.yml:1-41]()

---

### Jekyll Configuration

[docs/_config.yml:1-41]() defines the site structure:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `version` | 1.5 | Current documentation version |
| `url` | https://osim-rl.kidzinski.com/ | Deployment URL |
| `repository` | https://github.com/stanfordnmbl/osim-rl | Source repository |
| `google_analytics_id` | UA-118917873-1 | Analytics tracking |

**Collections**:
- `_docs`: Permalink `/:collection/:path/`, used for technical documentation
- `_posts`: Permalink `/news/:year/:month/:day/:title/`, used for announcements
- `_tutorials`: Output-only collection for tutorial content

**Defaults**:
- All `_docs` pages use `layout: docs`
- All `_posts` pages use `layout: news_item` with Twitter card image

Sources: [docs/_config.yml:2-31]()

---

### Building Documentation Locally

**Setup** (one-time):
```bash
gem install bundler jekyll
cd osim-rl/docs
bundle install
```

**Build and Serve**:
```bash
bundle exec jekyll serve
```

The site will be available at `http://localhost:4000`. Jekyll watches for file changes and automatically rebuilds.

**Files to Edit**:
- `_docs/`: Technical documentation in Markdown
- `_posts/`: News items with YYYY-MM-DD-title.md naming
- `_config.yml`: Site-wide settings
- Layout templates (not shown in provided files)

Sources: [docs/README.md:1-8]()

---

### Contributing to Documentation

**Adding Documentation Pages**:
1. Create Markdown file in `docs/_docs/`
2. Add YAML front matter:
   ```yaml
   ---
   title: Page Title
   ---
   ```
3. Write content in Markdown
4. Test locally with `bundle exec jekyll serve`

**Adding News Posts**:
1. Create file `docs/_posts/YYYY-MM-DD-title.md`
2. Add front matter with `layout: news_item`
3. Content appears in news feed automatically

**Style Guidelines** (inferred):
- Technical accuracy over marketing language (see [docs/_docs/credits.md:1-50]())
- Include BibTeX citations for academic references
- Credit dependencies and collaborators

Sources: [docs/_config.yml:12-31](), [docs/_docs/credits.md:1-50]()

---

## Development Workflow

```mermaid
graph TB
    subgraph "1. Local Development"
        Clone["git clone<br/>stanfordnmbl/osim-rl"]
        Install["conda install<br/>dependencies"]
        Code["Edit code in<br/>osim/ or tests/"]
    end
    
    subgraph "2. Testing"
        UnitTest["Run relevant<br/>test files"]
        ManualTest["Manual testing<br/>with visualize=True"]
        EnvTest["Test with<br/>example environments"]
    end
    
    subgraph "3. Documentation"
        DocEdit["Edit _docs/<br/>if needed"]
        DocBuild["bundle exec jekyll serve<br/>Preview changes"]
    end
    
    subgraph "4. Submission"
        Commit["git commit"]
        Push["git push"]
        PR["Create Pull Request"]
    end
    
    Clone --> Install
    Install --> Code
    Code --> UnitTest
    UnitTest --> ManualTest
    ManualTest --> EnvTest
    EnvTest --> DocEdit
    DocEdit --> DocBuild
    DocBuild --> Commit
    Commit --> Push
    Push --> PR
    
    UnitTest -.fails.-> Code
    ManualTest -.issues.-> Code
    EnvTest -.issues.-> Code
    DocBuild -.errors.-> DocEdit
```

**Typical Development Cycle**:

1. **Setup**: Clone repository and install dependencies (see [Getting Started](#2))
2. **Development**: Make changes to environment implementations or core classes
3. **Testing**: 
   - Run relevant unit tests from `tests/`
   - Use `visualize=True` for visual verification
   - Test with example scripts from `examples/`
4. **Documentation**: Update docs if API changes
5. **Submission**: Commit, push, and create pull request

**Best Practices**:
- Always test with visualizer for environment modifications
- Add unit tests for new functionality
- Update documentation for user-facing changes
- Test state rollback if modifying `OsimModel`
- Verify NaN handling in action spaces

Sources: All test files, docs structure

---

## Test Coverage Summary

| Component | Tests | Coverage |
|-----------|-------|----------|
| **Environment Interface** | test.env.py, test.simulation.py | reset(), step(), action validation |
| **State Management** | test.rollback.py | get_state(), set_state() |
| **OpenSim Integration** | test.manager.py | Model loading, controller setup, integration |
| **Dynamic Modifications** | test.obstacles.py | Adding bodies/contacts at runtime |
| **Edge Cases** | test.segfault.py | Memory management, multiple instantiation |

**Coverage Gaps** (based on available files):
- No tests for `L2M2019Env`, `ProstheticsEnv`, `Arm2DEnv` specifically
- No tests for `VTgtField` system
- No tests for HTTP or Redis clients
- No tests for `OsimReflexCtrl` controller
- No integration tests combining multiple components

**Testing Recommendations**:
- Add environment-specific tests for reward calculation
- Test serialization/deserialization of states
- Add tests for submission system components
- Test controller parameter validation
- Add performance benchmarks for integration speed

Sources: All test files

---

## Code Quality Tools

Based on the available files, the repository does not include:
- Linting configuration (`.pylintrc`, `.flake8`)
- Code formatting configuration (`.black`, `.yapf`)
- Pre-commit hooks
- Continuous integration configuration

Contributors should follow existing code style and conventions observed in the codebase.

---

## Summary

This page documented the osim-rl development infrastructure:

- **Test Suite**: 6 test files covering environment behavior, state management, and OpenSim integration
- **Documentation**: Jekyll-based static site in `docs/` with three collections
- **Development Workflow**: Standard clone-develop-test-document-submit cycle

For testing specific features:
- Environment resets and actions: [tests/test.env.py:1-24]()
- State rollback: [tests/test.rollback.py:1-21]()
- OpenSim API usage: [tests/test.manager.py:1-88]()

For documentation contributions:
- Local build: `bundle exec jekyll serve` in `docs/`
- Configuration: [docs/_config.yml:1-41]()

Sources: All provided files

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test.activations.py](tests/test.activations.py)
- [tests/test.env.py](tests/test.env.py)
- [tests/test.manager.py](tests/test.manager.py)
- [tests/test.obstacles.py](tests/test.obstacles.py)
- [tests/test.rollback.py](tests/test.rollback.py)
- [tests/test.segfault.py](tests/test.segfault.py)
- [tests/test.simulation.py](tests/test.simulation.py)

</details>



## Purpose and Scope

The testing infrastructure validates the core simulation functionality, OpenSim integration, state management, and environment behavior of osim-rl. Tests are located in the `tests/` directory and cover low-level OpenSim API operations, environment implementations, muscle activation control, state rollback capabilities, and memory safety. These tests ensure that the simulation engine behaves correctly across different scenarios including normal operation, edge cases (NaN values), and complex state management patterns.

For information about specific environment implementations being tested, see [Environments Reference](#4). For state management details, see [State Management and Rollback](#10.1).

---

## Test Suite Overview

The repository includes seven test files covering different aspects of the simulation system:

| Test File | Primary Focus | Test Method | Key Components Tested |
|-----------|--------------|-------------|----------------------|
| `test.manager.py` | OpenSim Manager integration | Script execution | `opensim.Manager`, `PrescribedController`, muscle forces, ligaments |
| `test.activations.py` | Muscle activation state | `unittest` assertions | `OsimModel.set_activations()`, `get_activations()`, activation persistence |
| `test.rollback.py` | State save/restore | Visual validation | `OsimModel.get_state()`, `set_state()`, state consistency |
| `test.env.py` | Environment interface | `unittest` assertions | `env.reset()`, `env.step()`, NaN validation |
| `test.obstacles.py` | Dynamic contact geometry | Script execution | `ContactSphere`, dynamic radius, position updates |
| `test.simulation.py` | Basic simulation | `unittest` assertions | Action validation, NaN handling |
| `test.segfault.py` | Memory safety | Script execution | Multiple environment instantiation, component reuse |

**Sources:** All test files in `tests/` directory

---

## Test Architecture Overview

The following diagram shows how different test categories map to system components:

```mermaid
graph TB
    subgraph "Test Categories"
        IntegrationTests["OpenSim Integration Tests<br/>test.manager.py<br/>test.obstacles.py"]
        EnvTests["Environment Tests<br/>test.env.py<br/>test.simulation.py"]
        StateTests["State Management Tests<br/>test.rollback.py<br/>test.activations.py"]
        StabilityTests["Stability Tests<br/>test.segfault.py"]
    end
    
    subgraph "Core Components"
        OpenSimAPI["opensim.Manager<br/>opensim.Model<br/>opensim.PrescribedController"]
        OsimModel["OsimModel<br/>get_state/set_state<br/>set_activations/get_activations"]
        OsimEnv["OsimEnv subclasses<br/>L2RunEnv<br/>reset/step interface"]
    end
    
    IntegrationTests --> OpenSimAPI
    EnvTests --> OsimEnv
    StateTests --> OsimModel
    StabilityTests --> OpenSimAPI
    StabilityTests --> OsimEnv
    
    OsimEnv --> OsimModel
    OsimModel --> OpenSimAPI
```

**Sources:** [tests/test.manager.py](), [tests/test.env.py](), [tests/test.rollback.py](), [tests/test.activations.py](), [tests/test.segfault.py]()

---

## OpenSim Integration Tests

### test.manager.py - Manager and Controller Integration

This script validates low-level OpenSim API functionality required for simulation control. It tests:

**Model Loading and Initialization:**
- Loads `gait9dof18musc.osim` model [tests/test.manager.py:9]()
- Initializes system state with `model.initSystem()` [tests/test.manager.py:19]()

**Controller Setup:**
- Creates `opensim.PrescribedController` brain [tests/test.manager.py:15]()
- Adds all muscles to controller using `brain.addActuator()` [tests/test.manager.py:26]()
- Prescribes constant functions for each muscle [tests/test.manager.py:24-27]()

**Dynamic Component Addition:**
- Adds custom body (`blockos`) with mass and inertia [tests/test.manager.py:31]()
- Attaches body via `PinJoint` [tests/test.manager.py:32-38]()
- Adds contact geometry (`ContactSphere`) [tests/test.manager.py:47-48]()

**Simulation Loop:**
- Uses `opensim.Manager` for time integration [tests/test.manager.py:63-64]()
- Sets integrator accuracy to 5e-4 [tests/test.manager.py:64]()
- Updates muscle excitations dynamically [tests/test.manager.py:69-70]()
- Integrates forward in time with `manager.integrate()` [tests/test.manager.py:74]()

**State Queries:**
- Realizes dynamics with `model.realizeDynamics()` [tests/test.manager.py:77]()
- Queries muscle activation and excitation [tests/test.manager.py:78-79]()
- Calculates ligament limit forces [tests/test.manager.py:82-83]()

**State Rollback:**
- Stores initial state with `opensim.State(state0)` [tests/test.manager.py:52]()
- Resets to initial state every 100 frames [tests/test.manager.py:86-87]()

**Sources:** [tests/test.manager.py]()

---

### test.obstacles.py - Dynamic Contact Geometry

This script tests the ability to modify contact geometry properties during simulation:

**Dynamic Contact Properties:**
- Creates `ContactSphere` with radius `r` [tests/test.obstacles.py:32]()
- Updates radius during simulation with `ballContact.setRadius(r)` [tests/test.obstacles.py:58]()
- Increases radius from 0.000001 to ~0.5 over 100 frames [tests/test.obstacles.py:55]()

**Dynamic Position Updates:**
- Uses `PhysicalOffsetFrame.set_translation()` to move contact geometry [tests/test.obstacles.py:53]()
- Reinitializes state after geometry changes [tests/test.obstacles.py:60]()

**Joint Locking:**
- Locks all 6 coordinates of `FreeJoint` [tests/test.obstacles.py:38-39]()
- Maintains locked state after reinitialization [tests/test.obstacles.py:63-64]()

This test validates that contact geometry can be procedurally generated and modified, which is useful for obstacle-based environments.

**Sources:** [tests/test.obstacles.py]()

---

## Environment Functionality Tests

### test.env.py - Environment Interface Validation

This unittest suite validates the `OsimEnv` interface contract:

```mermaid
graph LR
    TestReset["test_reset()"] --> ResetLoop["Reset 10 times"]
    ResetLoop --> CheckConsistency["Verify no crashes"]
    
    TestActions["test_actions()"] --> SampleAction["action_space.sample()"]
    SampleAction --> ModifyAction["Set out-of-range values<br/>v[0]=1.5, v[1]=-0.5"]
    ModifyAction --> Step["env.step(v)"]
    Step --> VerifyClipping["Verify action clipping"]
    
    TestNaN["test_reset() branch"] --> CreateNaN["action[5] = np.NaN"]
    CreateNaN --> ExpectError["assertRaises(ValueError)"]
```

**Test: test_reset()**
- Creates `L2RunEnv` without visualization [tests/test.env.py:7]()
- Calls `env.reset()` 10 times in succession [tests/test.env.py:8-9]()
- Validates that NaN actions raise `ValueError` [tests/test.env.py:12-13]()

**Test: test_actions()**
- Tests action space clipping behavior [tests/test.env.py:15-21]()
- Sets action values outside [0, 1] range (1.5 and -0.5) [tests/test.env.py:19-20]()
- Verifies environment handles out-of-range actions gracefully [tests/test.env.py:21]()

The tests ensure environments properly validate inputs and maintain stable operation across multiple reset cycles.

**Sources:** [tests/test.env.py]()

---

### test.simulation.py - Basic Simulation Validation

Simplified test focusing on NaN detection:

**Test: test1()**
- Creates `L2RunEnv` instance [tests/test.simulation.py:8]()
- Resets environment [tests/test.simulation.py:9]()
- Samples action from action space [tests/test.simulation.py:11]()
- Injects NaN into action vector [tests/test.simulation.py:12]()
- Asserts that `env.step()` raises `ValueError` for NaN input [tests/test.simulation.py:13]()

This redundant test (duplicating `test.env.py` functionality) may have been an earlier version kept for reference.

**Sources:** [tests/test.simulation.py]()

---

## State Management Tests

### State Save and Restore Flow

The following diagram illustrates how state management tests validate save/restore functionality:

```mermaid
graph TB
    Start["env.reset()"] --> Step1["Step s=0 to s=29"]
    Step1 --> Save["s=30: state_old = env.osim_model.get_state()"]
    Save --> Step2["Step s=31 to s=48"]
    Step2 --> Restore["s=49: env.osim_model.set_state(state_old)"]
    Restore --> CheckState["Visual verification:<br/>Agent returns to s=30 pose"]
    CheckState --> Step3["Step s=50 to s=79<br/>(repeats from s=30)"]
    Step3 --> SecondRestore["s=99: set_state(state_old) again"]
    
    Save -.stores.-> StateObject["opensim.State object<br/>Contains:<br/>• Joint positions/velocities<br/>• Muscle activations<br/>• Time value"]
    Restore -.restores.-> StateObject
```

**Sources:** [tests/test.rollback.py]()

---

### test.rollback.py - State Persistence Validation

This visual test validates state save/restore functionality:

**Setup:**
- Creates `L2RunEnv` with visualization enabled [tests/test.rollback.py:4]()
- Resets environment [tests/test.rollback.py:5]()

**Test Sequence:**
- Steps through 80 frames with random actions [tests/test.rollback.py:8-20]()
- At frame 30, saves state with `env.osim_model.get_state()` [tests/test.rollback.py:12]()
- At frames 49 and 99, restores state with `env.osim_model.set_state(state_old)` [tests/test.rollback.py:16]()

**Validation Method:**
Visual inspection confirms the agent returns to the exact pose from frame 30 after rollback. The model's position, velocity, and muscle activations should be identical.

**Use Cases for State Management:**
- Trajectory replay for debugging
- Monte Carlo tree search implementations
- Parallel environment evaluation from consistent starting points
- Error recovery in training pipelines

**Sources:** [tests/test.rollback.py]()

---

### test.activations.py - Muscle Activation State Tests

This unittest suite validates muscle activation persistence and modification:

```mermaid
graph TB
    subgraph "test_activations()"
        SetZero["set_activations([0.0]*18)"]
        GetZero["current = get_activations()"]
        CheckZero["Assert ||newact - current|| < 0.05"]
        
        SetOne["set_activations([1.0]*18)"]
        GetOne["current = get_activations()"]
        CheckOne["Assert ||newact - current|| < 0.05"]
        
        SetZero --> GetZero --> CheckZero
        SetOne --> GetOne --> CheckOne
    end
    
    subgraph "test_activations_changes()"
        Reset1["reset()<br/>set_activations([0.9]*18)"]
        Step1["5 steps with action=[0.5]*18<br/>Store withoutAct"]
        
        Reset2["reset()<br/>set_activations([0.1]*18)"]
        Step2["5 steps with action=[0.5]*18<br/>Store withAct"]
        
        Compare["Calculate ||withAct - withoutAct||"]
        Assert["Assert dist >= 1e-2<br/>(different initial conditions<br/>produce different results)"]
        
        Reset1 --> Step1 --> Reset2 --> Step2 --> Compare --> Assert
    end
```

**Test: test_activations()**
- Sets all 18 muscle activations to 0.0 [tests/test.activations.py:10-11]()
- Retrieves activations and verifies distance < 0.05 [tests/test.activations.py:13-15]()
- Repeats with activations set to 1.0 [tests/test.activations.py:17-22]()

**Test: test_activations_changes()**
- Runs two scenarios with different initial activations (0.9 vs 0.1) [tests/test.activations.py:28-41]()
- Steps 5 times with identical actions [0.5]*18 [tests/test.activations.py:31-33, 39-41]()
- Compares final activation states [tests/test.activations.py:43]()
- Asserts that different initial conditions produce different final states (distance ≥ 1e-2) [tests/test.activations.py:45]()

This test confirms that muscle activation dynamics depend on initial conditions and that the `set_activations()` method properly initializes muscle states.

**Sources:** [tests/test.activations.py]()

---

## Stability and Memory Safety Tests

### test.segfault.py - Memory Safety Validation

This script tests scenarios that previously caused segmentation faults:

**Multiple Body Creation:**
- Creates two `opensim.Body` objects in succession [tests/test.segfault.py:4-5]()
- Tests that repeated body creation doesn't cause memory corruption

**Component Addition Pattern:**
Tests the following sequence multiple times [tests/test.segfault.py:9-33]():
1. Load model and add controller [tests/test.segfault.py:10-12]()
2. Initialize system [tests/test.segfault.py:13]()
3. Add muscles to controller [tests/test.segfault.py:16-19]()
4. Add new body and joint [tests/test.segfault.py:21-30]()
5. Reinitialize system [tests/test.segfault.py:31]()
6. Access joint coordinates [tests/test.segfault.py:32]()

**Multiple Environment Instantiation:**
- Creates two `L2RunEnv` instances [tests/test.segfault.py:41-42]()
- Calls `reset()` and `reward()` on both in different orders [tests/test.segfault.py:43-46]()
- Validates that multiple environment instances don't interfere

The test function is called twice [tests/test.segfault.py:36-37]() to verify that cleanup between runs works correctly.

**Historical Context:**
These patterns previously caused segmentation faults due to OpenSim's memory management. The tests ensure that fixes for these issues remain stable.

**Sources:** [tests/test.segfault.py]()

---

## Test Execution Patterns

### Running Tests

The test suite uses Python's `unittest` framework for structured tests:

**Unit Tests with Assertions:**
```bash
python tests/test.env.py
python tests/test.activations.py
python tests/test.simulation.py
```

**Visual/Script Tests:**
```bash
python tests/test.rollback.py  # Visual verification required
python tests/test.manager.py   # Prints activation/excitation values
python tests/test.obstacles.py # Visual verification of dynamic geometry
python tests/test.segfault.py  # Exit code verification
```

### Test Coverage by Component

| Component | Test Files | Validation Type |
|-----------|------------|-----------------|
| `OsimModel.get_state()` / `set_state()` | `test.rollback.py`, `test.manager.py` | Visual, state consistency |
| `OsimModel.set_activations()` / `get_activations()` | `test.activations.py` | Numeric assertions |
| `OsimEnv.reset()` / `step()` | `test.env.py`, `test.simulation.py` | Exception handling |
| `opensim.Manager` | `test.manager.py` | Integration loop |
| `opensim.PrescribedController` | `test.manager.py` | Muscle control |
| Contact geometry | `test.obstacles.py` | Dynamic properties |
| Memory safety | `test.segfault.py` | Crash prevention |

**Sources:** All test files in `tests/` directory

---

## Common Test Patterns

### NaN Validation Pattern

Multiple tests validate NaN handling in action vectors:

```python
action = env.action_space.sample()
action[5] = np.NaN
self.assertRaises(ValueError, env.step, action)
```

This pattern appears in:
- [tests/test.env.py:12-13]()
- [tests/test.simulation.py:12-13]()

The validation prevents simulation instability from invalid inputs.

---

### State Rollback Pattern

State save and restore for trajectory replay:

```python
state_old = env.osim_model.get_state()
# ... perform steps ...
env.osim_model.set_state(state_old)
```

Implemented in:
- [tests/test.rollback.py:12-16]()
- [tests/test.manager.py:52, 87]()

---

### Activation Setting Pattern

Initialize or modify muscle activation states:

```python
newact = np.array([0.0] * 18)
env.osim_model.set_activations(newact)
current = np.array(env.osim_model.get_activations())
```

Used in [tests/test.activations.py:10-13]() to control initial muscle states.

**Sources:** [tests/test.env.py](), [tests/test.simulation.py](), [tests/test.rollback.py](), [tests/test.activations.py]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Gemfile](docs/Gemfile)
- [docs/README.md](docs/README.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/_data/docs.yml](docs/_data/docs.yml)
- [docs/_docs/credits.md](docs/_docs/credits.md)
- [docs/_docs/nips2019/controller1.md](docs/_docs/nips2019/controller1.md)
- [docs/_docs/nips2019/experimental.md](docs/_docs/nips2019/experimental.md)
- [docs/_docs/nips2019/training.md](docs/_docs/nips2019/training.md)
- [docs/_docs/quickstart.md](docs/_docs/quickstart.md)
- [docs/_includes/primary-nav-items.html](docs/_includes/primary-nav-items.html)
- [docs/index.html](docs/index.html)
- [docs/team/index.md](docs/team/index.md)

</details>



## Purpose and Scope

This document describes the Jekyll-based documentation website system for the osim-rl repository. It covers the file organization, navigation structure, build process, content authoring workflows, and how to run the documentation site locally. For information about the actual content of the documentation (environments, controllers, etc.), see the other wiki pages. For the testing infrastructure used to validate code examples, see [Testing Infrastructure](#11.1).

---

## Jekyll Static Site Generator Architecture

The documentation system uses Jekyll, a Ruby-based static site generator that transforms Markdown and HTML files into a complete website. Jekyll processes template files with Liquid syntax and generates static HTML that can be served from any web host.

```mermaid
graph TB
    subgraph "Source Files"
        Config["_config.yml<br/>Site configuration"]
        Data["_data/docs.yml<br/>Navigation structure"]
        Docs["_docs/*.md<br/>Documentation pages"]
        Posts["_posts/*.md<br/>News articles"]
        Includes["_includes/*.html<br/>Reusable templates"]
        Layouts["_layouts/*.html<br/>Page layouts"]
        Index["index.html<br/>Homepage"]
    end
    
    subgraph "Jekyll Build Process"
        Jekyll["jekyll build<br/>or<br/>jekyll serve"]
    end
    
    subgraph "Generated Output"
        Site["_site/<br/>Static HTML/CSS/JS"]
    end
    
    Config --> Jekyll
    Data --> Jekyll
    Docs --> Jekyll
    Posts --> Jekyll
    Includes --> Jekyll
    Layouts --> Jekyll
    Index --> Jekyll
    
    Jekyll --> Site
    
    Site --> |"Served at"| URL["http://localhost:4000<br/>or production URL"]
```

**Diagram: Jekyll Build Pipeline**

The build process reads configuration, processes Liquid templates, converts Markdown to HTML, and generates a complete static website in the `_site/` directory.

**Sources:** [docs/README.md:1-8](), [docs/_config.yml:1-42]()

---

## Directory Structure and File Organization

The documentation system follows Jekyll's conventional directory structure:

| Directory/File | Purpose |
|----------------|---------|
| `_config.yml` | Site-wide configuration (title, URL, plugins, collections) |
| `_data/docs.yml` | Navigation menu structure and page ordering |
| `_docs/` | Documentation page content (Markdown files) |
| `_posts/` | News articles with date-based permalinks |
| `_includes/` | Reusable HTML fragments (headers, navigation) |
| `_layouts/` | Page layout templates |
| `index.html` | Homepage with custom HTML/CSS |
| `Gemfile` | Ruby gem dependencies |
| `_site/` | Generated static site (git-ignored) |

```mermaid
graph TB
    subgraph "docs/ Root"
        README["README.md<br/>Local setup instructions"]
        Config["_config.yml<br/>Jekyll configuration"]
        Gemfile["Gemfile<br/>Ruby dependencies"]
        Index["index.html<br/>Homepage template"]
    end
    
    subgraph "Collections"
        DocsDir["_docs/<br/>Documentation pages"]
        PostsDir["_posts/<br/>News articles"]
        TutorialsDir["_tutorials/<br/>Tutorial content"]
    end
    
    subgraph "Templates"
        IncludesDir["_includes/<br/>HTML fragments"]
        LayoutsDir["_layouts/<br/>Page layouts"]
    end
    
    subgraph "Data Files"
        DataDir["_data/<br/>docs.yml"]
    end
    
    subgraph "Generated"
        SiteDir["_site/<br/>Built website"]
    end
    
    Config --> |"configures"| Jekyll["Jekyll Build"]
    DocsDir --> Jekyll
    PostsDir --> Jekyll
    TutorialsDir --> Jekyll
    IncludesDir --> Jekyll
    LayoutsDir --> Jekyll
    DataDir --> Jekyll
    Index --> Jekyll
    
    Jekyll --> SiteDir
```

**Diagram: Documentation Directory Structure**

**Sources:** [docs/_config.yml:12-20](), [docs/README.md:1-8]()

---

## Navigation System and Content Organization

The navigation structure is defined in `_data/docs.yml`, which controls the sidebar menu displayed on documentation pages. This YAML file defines sections and their contained pages using a hierarchical structure.

### Navigation Structure

```mermaid
graph LR
    DocsYML["_data/docs.yml"]
    
    DocsYML --> GettingStarted["Getting Started<br/>• home<br/>• quickstart<br/>• training"]
    DocsYML --> Models["Models<br/>• models<br/>• models/interface<br/>• models/advanced"]
    DocsYML --> NeurIPS2019["NeurIPS 2019<br/>• nips2019<br/>• nips2019/environment<br/>• nips2019/track_ML<br/>• nips2019/track_NM<br/>• nips2019/controller1<br/>• nips2019/experimental<br/>• nips2019/training"]
    DocsYML --> NIPS2018["NIPS 2018<br/>• nips2018<br/>• nips2018/evaluation<br/>• nips2018/interface<br/>• nips2018/observation<br/>• nips2018/submission"]
    DocsYML --> NIPS2017["NIPS 2017<br/>• nips2017<br/>• nips2017/evaluation<br/>• nips2017/interface<br/>• nips2017/physics<br/>• nips2017/solutions"]
    DocsYML --> Meta["Meta<br/>• faq<br/>• resources<br/>• credits"]
    
    GettingStarted --> |"maps to"| QuickstartFile["_docs/quickstart.md"]
    NeurIPS2019 --> |"maps to"| Controller1File["_docs/nips2019/controller1.md"]
    NeurIPS2019 --> |"maps to"| ExperimentalFile["_docs/nips2019/experimental.md"]
    NeurIPS2019 --> |"maps to"| TrainingFile["_docs/nips2019/training.md"]
    Meta --> |"maps to"| CreditsFile["_docs/credits.md"]
```

**Diagram: Navigation Mapping from YAML to Files**

Each entry in `docs.yml` corresponds to a Markdown file in `_docs/` with a matching name. For example, the entry `nips2019/controller1` maps to the file `_docs/nips2019/controller1.md`.

**Sources:** [docs/_data/docs.yml:1-45]()

### docs.yml Structure

The navigation file uses this YAML structure:

```yaml
- title: Section Name
  docs:
  - page_id
  - subsection/page_id
```

For example:

```yaml
- title: 'NeurIPS 2019: Learn to move - Walk around'
  docs:
  - nips2019
  - nips2019/environment
  - nips2019/track_ML
```

**Sources:** [docs/_data/docs.yml:14-22]()

---

## Content Pages and Collections

Jekyll uses "collections" to organize different types of content. The configuration defines three collections:

### Collections Configuration

| Collection | Output | Permalink Pattern | Purpose |
|------------|--------|-------------------|---------|
| `_docs` | Yes | `/:collection/:path/` | Documentation pages |
| `_posts` | Yes | `/news/:year/:month/:day/:title/` | News articles |
| `_tutorials` | Yes | (default) | Tutorial content |

```mermaid
graph TB
    subgraph "Jekyll Configuration"
        ConfigCollections["collections:<br/>_docs, _posts, _tutorials"]
        ConfigDefaults["defaults:<br/>layout assignments"]
    end
    
    subgraph "_docs Collection"
        DocsFile1["quickstart.md"]
        DocsFile2["nips2019/controller1.md"]
        DocsFile3["nips2019/training.md"]
        DocsFile4["credits.md"]
    end
    
    subgraph "_posts Collection"
        PostsFile["YYYY-MM-DD-title.md"]
    end
    
    ConfigCollections --> |"defines"| DocsFile1
    ConfigCollections --> |"defines"| DocsFile2
    ConfigCollections --> |"defines"| PostsFile
    
    ConfigDefaults --> |"layout: docs"| DocsFile1
    ConfigDefaults --> |"layout: news_item"| PostsFile
    
    DocsFile1 --> |"permalink"| DocsURL["/docs/quickstart/"]
    DocsFile2 --> |"permalink"| ControllerURL["/docs/nips2019/controller1/"]
    PostsFile --> |"permalink"| NewsURL["/news/2023/01/15/title/"]
```

**Diagram: Collections and Permalink Generation**

**Sources:** [docs/_config.yml:12-31]()

### Page Front Matter

Each documentation page includes YAML front matter that defines metadata:

```markdown
---
title: Page Title
---
```

More complex pages may include custom layouts or other metadata:

```markdown
---
layout: page
title: The core osim-rl team
coreteam:
  - github: smsong
    name: Seungmoon Song
---
```

**Sources:** [docs/_docs/quickstart.md:1-3](), [docs/team/index.md:1-51]()

---

## Site Configuration

The `_config.yml` file contains site-wide settings and Jekyll configuration:

### Key Configuration Parameters

```yaml
version: 1.5
name: 'osim-rl • OpenSim RL: Reinforcement learning environments...'
description: 'OpenSim RL: Reinforcement learning environments...'
url: https://osim-rl.kidzinski.com/
repository: https://github.com/stanfordnmbl/osim-rl
timezone: America/Los_Angeles
google_analytics_id: UA-118917873-1
```

### Jekyll Plugins

The site uses several Jekyll plugins defined in the `Gemfile`:

| Plugin | Purpose |
|--------|---------|
| `jekyll-paginate` | Pagination for post listings |
| `jekyll-avatar` | GitHub avatar image generation |
| `jekyll-picture-tag` | Responsive image handling |
| `pygments.rb` | Syntax highlighting |

**Sources:** [docs/_config.yml:1-42](), [docs/Gemfile:1-10]()

---

## Primary Navigation Template

The site's main navigation menu is defined in `_includes/primary-nav-items.html`. This template generates the top navigation bar with active state highlighting:

```mermaid
graph LR
    Template["_includes/<br/>primary-nav-items.html"]
    
    Template --> Home["Home<br/>(/)"]
    Template --> Docs["Docs<br/>(/docs/home/)"]
    Template --> News["News<br/>(/news/)"]
    Template --> Help["Help<br/>(/help/)"]
    Template --> Team["Team<br/>(/team/)"]
    
    Home -.current if.--> OverviewPage["page.overview = true"]
    Docs -.current if.--> DocsPage["page.url contains '/docs/'"]
    News -.current if.--> PostPage["page.author exists"]
    Help -.current if.--> HelpPage["page.url contains '/help/'"]
    Team -.current if.--> TeamPage["page.url contains '/team/'"]
```

**Diagram: Navigation Menu Logic**

The template uses Liquid conditionals to highlight the current section based on page properties.

**Sources:** [docs/_includes/primary-nav-items.html:1-18]()

---

## Local Development Workflow

To run the documentation website locally for development and testing:

### Setup Steps

1. **Install Ruby dependencies** (first time only):
   ```bash
   gem install bundler jekyll
   ```

2. **Clone repository and navigate to docs**:
   ```bash
   git clone https://github.com/stanfordnmbl/osim-rl.git
   cd osim-rl/docs
   ```

3. **Install Jekyll and gems**:
   ```bash
   bundle install
   ```

4. **Start local server**:
   ```bash
   bundle exec jekyll serve
   ```

5. **Access site** at `http://localhost:4000`

```mermaid
graph TB
    Clone["git clone repository"]
    Navigate["cd osim-rl/docs"]
    BundleInstall["bundle install"]
    JekyllServe["bundle exec jekyll serve"]
    Browser["Open http://localhost:4000"]
    
    Clone --> Navigate
    Navigate --> BundleInstall
    BundleInstall --> JekyllServe
    JekyllServe --> Browser
    
    JekyllServe -.watches files.-> Changes["File changes<br/>detected"]
    Changes -.auto-rebuild.-> JekyllServe
```

**Diagram: Local Development Workflow**

Jekyll's serve command watches for file changes and automatically rebuilds the site, enabling live preview during development.

**Sources:** [docs/README.md:1-8]()

---

## Adding New Documentation Pages

To add a new documentation page to the site:

### Step-by-Step Process

1. **Create Markdown file** in appropriate subdirectory of `_docs/`:
   ```
   _docs/new-section/my-page.md
   ```

2. **Add front matter** with title:
   ```markdown
   ---
   title: My Page Title
   ---
   
   Page content here...
   ```

3. **Add entry to navigation** in `_data/docs.yml`:
   ```yaml
   - title: Section Name
     docs:
     - new-section/my-page
   ```

4. **Build and verify** locally with `bundle exec jekyll serve`

```mermaid
graph TB
    CreateFile["Create .md file in _docs/"]
    AddFrontMatter["Add YAML front matter"]
    WriteContent["Write Markdown content"]
    UpdateNav["Add entry to _data/docs.yml"]
    BuildSite["Run bundle exec jekyll serve"]
    Verify["Verify at localhost:4000"]
    
    CreateFile --> AddFrontMatter
    AddFrontMatter --> WriteContent
    WriteContent --> UpdateNav
    UpdateNav --> BuildSite
    BuildSite --> Verify
    
    Verify -.if issues.-> WriteContent
```

**Diagram: Adding New Documentation Page**

The navigation entry in `docs.yml` must match the file path (without extension) for Jekyll to correctly link to the page.

**Sources:** [docs/_data/docs.yml:1-45](), [docs/_config.yml:12-16]()

---

## Homepage and Landing Page

The homepage (`docs/index.html`) uses custom HTML/CSS rather than Markdown to provide a more visually rich landing page with:

- Animated GIF demonstrations
- Quick-start code snippet in styled terminal
- Feature sections for challenges
- Logo gallery with sponsors
- Embedded YouTube video

### Homepage Structure

```mermaid
graph TB
    IndexHTML["index.html"]
    
    IndexHTML --> FrontMatter["YAML front matter<br/>layout: default<br/>overview: true"]
    IndexHTML --> CustomCSS["Custom CSS<br/>.logos styling"]
    IndexHTML --> IntroSection["Intro Section<br/>GIF + description"]
    IndexHTML --> FeaturesSection["Features Section<br/>NeurIPS 2019 & OpenSim RL"]
    IndexHTML --> QuickstartSection["Quickstart Section<br/>Styled terminal commands"]
    IndexHTML --> VideoSection["Video Section<br/>YouTube embed"]
    
    IntroSection --> GIF["running.gif from S3"]
    FeaturesSection --> ChallengeLink["/docs/nips2019/"]
    FeaturesSection --> DocsLink["/docs/home/"]
    QuickstartSection --> CondaCommands["conda create/install commands"]
    QuickstartSection --> PythonExample["Python code sample"]
    VideoSection --> YouTube["Learning to Run video"]
```

**Diagram: Homepage Component Structure**

The homepage demonstrates environment setup and basic usage through an interactive-looking terminal display.

**Sources:** [docs/index.html:1-130]()

---

## Team Page Architecture

The team page uses Jekyll's data iteration features to dynamically generate team member profiles from YAML front matter:

### Team Data Structure

```yaml
coreteam:
  - github: smsong
    name: Seungmoon Song
    task: Project leader
  - github: kidzik
    name: Łukasz Kidziński
    task: Project initiator & co-lead
contributors:
  - github: syllogismos
  - github: ctmakro
```

The template iterates over these arrays to generate profile cards with GitHub avatars using the `jekyll-avatar` plugin.

**Sources:** [docs/team/index.md:1-107]()

---

## Citation and Credits Page

The credits page (`_docs/credits.md`) provides BibTeX citations for academic use of the repository:

```bibtex
@incollection{kidzinski2018learningtorun,
  author    = "Kidzi\'nski, {\L}ukasz and ...",
  title     = "Learning to Run challenge: ...",
  booktitle = "NIPS 2017 Competition Book",
  publisher = "Springer",
  year      = 2018
}
```

This page also acknowledges dependencies and related projects like OpenSim, CrowdAI, and keras-rl.

**Sources:** [docs/_docs/credits.md:1-50]()

---

## Build Output and Deployment

When Jekyll builds the site, it generates a complete static website in the `_site/` directory:

### Generated Structure

```
_site/
├── index.html                    # Homepage
├── docs/
│   ├── home/
│   │   └── index.html           # /docs/home/ page
│   ├── quickstart/
│   │   └── index.html           # /docs/quickstart/ page
│   ├── nips2019/
│   │   ├── index.html
│   │   ├── controller1/
│   │   │   └── index.html
│   │   └── training/
│   │       └── index.html
│   └── credits/
│       └── index.html
├── news/                         # Blog posts by date
├── team/
│   └── index.html               # Team page
└── assets/                      # CSS, JS, images
```

The `_site/` directory is excluded from version control (via `.gitignore`) since it can be regenerated from source files.

**Sources:** [docs/_config.yml:35-39]()

---

## Summary: Key Files Reference

| File | Purpose | Modify When... |
|------|---------|----------------|
| `_config.yml` | Site configuration | Changing site metadata, adding plugins, modifying collections |
| `_data/docs.yml` | Navigation structure | Adding/removing/reordering documentation pages |
| `_docs/*.md` | Page content | Writing or updating documentation |
| `_includes/*.html` | Reusable templates | Changing site header, footer, or navigation |
| `Gemfile` | Ruby dependencies | Adding Jekyll plugins or updating gem versions |
| `README.md` | Local setup instructions | Changing development workflow or dependencies |

**Sources:** [docs/README.md:1-8](), [docs/_config.yml:1-42](), [docs/_data/docs.yml:1-45]()

---

# Page: API Quick Reference

# API Quick Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/_docs/nips2019/fig/L2M2019.png](docs/_docs/nips2019/fig/L2M2019.png)
- [docs/_docs/nips2019/index.md](docs/_docs/nips2019/index.md)
- [envs/control/loco_reflex_song2019.py](envs/control/loco_reflex_song2019.py)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [examples/submission.py](examples/submission.py)
- [osim/control/osim_loco_reflex_song2019.py](osim/control/osim_loco_reflex_song2019.py)
- [osim/control/params_2D.txt](osim/control/params_2D.txt)
- [osim/env/osim.py](osim/env/osim.py)
- [osim/redis/__init__.py](osim/redis/__init__.py)
- [osim/redis/client.py](osim/redis/client.py)
- [osim/redis/messages.py](osim/redis/messages.py)
- [osim/redis/service.py](osim/redis/service.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides a condensed reference of the most important classes, methods, and their signatures in the osim-rl repository for quick lookup during development. For detailed implementation guides, see [Getting Started](#2) and [Core Architecture](#3). For environment-specific details, see [Environments Reference](#4).

---

## Core Simulation Layer

### OsimModel Class

**Purpose:** Low-level wrapper around OpenSim C++ API for model loading, state management, and muscle actuation.

**Location:** [osim/env/osim.py:19-256]()

#### Constructor

```python
OsimModel(model_path, visualize, integrator_accuracy=5e-5)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_path` | str | Path to `.osim` model file |
| `visualize` | bool | Enable OpenSim visualizer |
| `integrator_accuracy` | float | Integration accuracy tolerance |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `actuate()` | `actuate(action: array-like)` | None | Apply muscle activations (clipped to [0,1]) |
| `integrate()` | `integrate()` | None | Advance simulation by one timestep |
| `reset()` | `reset()` | None | Initialize state and equilibrate muscles |
| `get_state()` | `get_state()` | opensim.State | Get copy of current simulation state |
| `set_state()` | `set_state(state: opensim.State)` | None | Restore simulation to a saved state |
| `get_state_desc()` | `get_state_desc()` | dict | Get comprehensive state description |
| `compute_state_desc()` | `compute_state_desc()` | dict | Compute state dictionary with joints, bodies, muscles, forces |
| `get_activations()` | `get_activations()` | list[float] | Get current muscle activations |
| `set_activations()` | `set_activations(activations: list)` | None | Directly set muscle activations |
| `set_strength()` | `set_strength(strength: list)` | None | Scale muscle maximum isometric forces |
| `get_action_space_size()` | `get_action_space_size()` | int | Number of controllable muscles |

**State Description Structure:** [osim/env/osim.py:122-192]()

```python
{
    'joint_pos': {joint_name: [coordinates]},
    'joint_vel': {joint_name: [velocities]},
    'joint_acc': {joint_name: [accelerations]},
    'body_pos': {body_name: [x, y, z]},
    'body_vel': {body_name: [vx, vy, vz]},
    'body_pos_rot': {body_name: [roll, pitch, yaw]},
    'body_vel_rot': {body_name: [angular velocities]},
    'forces': {force_name: [force_values]},
    'muscles': {muscle_name: {
        'activation': float,
        'fiber_length': float,
        'fiber_velocity': float,
        'fiber_force': float
    }},
    'markers': {marker_name: {'pos': [x,y,z], 'vel': [...], 'acc': [...]}},
    'misc': {
        'mass_center_pos': [x, y, z],
        'mass_center_vel': [vx, vy, vz],
        'mass_center_acc': [ax, ay, az]
    }
}
```

**Sources:** [osim/env/osim.py:19-256]()

---

### OsimEnv Class

**Purpose:** Abstract base class providing OpenAI Gym interface over OsimModel.

**Location:** [osim/env/osim.py:266-360]()

#### Constructor

```python
OsimEnv(visualize=True, integrator_accuracy=5e-5)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `visualize` | bool | Enable visualization |
| `integrator_accuracy` | float | Integration tolerance |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `reset()` | `reset(project=True, obs_as_dict=True)` | observation | Reset environment to initial state |
| `step()` | `step(action, project=True, obs_as_dict=True)` | tuple | Execute action, return (obs, reward, done, info) |
| `get_observation()` | `get_observation()` | array or dict | Get observation in vector or dict form |
| `get_observation_dict()` | `get_observation_dict()` | dict | Get observation as dictionary |
| `get_state_desc()` | `get_state_desc()` | dict | Get full state description from OsimModel |
| `get_prev_state_desc()` | `get_prev_state_desc()` | dict | Get previous timestep's state |
| `get_reward()` | `get_reward()` | float | **Abstract method** - compute reward |
| `is_done()` | `is_done()` | bool | **Abstract method** - check termination |
| `get_observation_space_size()` | `get_observation_space_size()` | int | **Abstract method** - observation dimensions |

**Sources:** [osim/env/osim.py:266-360]()

---

## Environment Classes

### L2M2019Env Class

**Purpose:** NeurIPS 2019 challenge environment for 3D locomotion with velocity targets.

**Location:** [osim/env/osim.py:367-876]()

#### Constructor

```python
L2M2019Env(visualize=True, integrator_accuracy=5e-5, difficulty=3, seed=None, report=None)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `visualize` | bool | True | Enable visualization |
| `integrator_accuracy` | float | 5e-5 | Integration tolerance |
| `difficulty` | int | 3 | 0=const vel, 1=forward, 2=Round1, 3=Round2 |
| `seed` | int or None | None | Random seed for target generation |
| `report` | str or None | None | File prefix for observation/action logging |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `reset()` | `reset(project=True, seed=None, init_pose=None, obs_as_dict=True)` | observation | Reset with optional seed and initial pose |
| `step()` | `step(action, project=True, obs_as_dict=True)` | tuple | Step with action mapped through `act2mus` |
| `get_observation()` | `get_observation()` | np.array | 339-dimensional observation vector |
| `get_observation_dict()` | `get_observation_dict()` | dict | Observation as nested dictionary |
| `get_observation_clipped()` | `get_observation_clipped()` | np.array | Observation clipped to valid range |
| `get_reward()` | `get_reward()` | float | Compute reward (switches between Round 1/2) |
| `is_done()` | `is_done()` | bool | True if pelvis height < 0.6m |
| `change_model()` | `change_model(model='3D', difficulty=3, seed=0)` | None | Switch between 2D/3D models |
| `set_difficulty()` | `set_difficulty(difficulty)` | None | Set difficulty and time limits |

#### Constants

| Name | Value | Description |
|------|-------|-------------|
| `MASS` | 75.16 kg | Total body mass |
| `G` | 9.80665 m/s² | Gravitational acceleration |
| `LENGTH0` | 1 m | Leg length normalization |
| `act2mus` | [0,1,4,7,3,2,5,6,8,9,10,11,12,15,18,14,13,16,17,19,20,21] | Action to muscle mapping |

**Observation Structure:** [osim/env/osim.py:605-711]()

```python
{
    'v_tgt_field': np.array([2, 11, 11]),  # 242 values
    'pelvis': {
        'height': float,
        'pitch': float,
        'roll': float,
        'vel': [dx, dy, dz, dpitch, droll, dyaw]  # 6 values
    },
    'r_leg' / 'l_leg': {  # × 2 legs
        'ground_reaction_forces': [fx, fy, fz],  # 3 values
        'joint': {'hip_abd', 'hip', 'knee', 'ankle': float},  # 4 values
        'd_joint': {'hip_abd', 'hip', 'knee', 'ankle': float},  # 4 values
        muscle_name: {'f', 'l', 'v': float}  # 3 × 11 muscles = 33 values
    }
}
# Total: 242 + 9 + 2*(3 + 4 + 4 + 33) = 339 values
```

**Muscle Abbreviations:** [osim/env/osim.py:384-402]()

| Code | Full Name | Code | Full Name |
|------|-----------|------|-----------|
| HAB | hip abductors | HAD | hip adductors |
| HFL | hip flexors | GLU | gluteus maximus |
| HAM | hamstrings | RF | rectus femoris |
| VAS | vasti | BFSH | biceps femoris short head |
| GAS | gastrocnemius | SOL | soleus |
| TA | tibialis anterior | | |

**Sources:** [osim/env/osim.py:367-876]()

---

### Other Environment Classes

**Brief reference - see [Environments Reference](#4) for details.**

| Class | Location | Model | DOF | Muscles | Purpose |
|-------|----------|-------|-----|---------|---------|
| `Arm2DEnv` | osim/env | 2D arm | 2 | 6 | Tutorial target reaching |
| `ProstheticsEnv` | osim/env | 3D human + prosthetic | 14 | 19 | NIPS 2018 prosthetic control |
| `L2RunEnv` | osim/env | 2D human | 9 | 18 | NIPS 2017 running |

**Sources:** [README.md:1-121](), architecture diagrams

---

## Class Hierarchy Diagram

```mermaid
graph TB
    GymEnv["gym.Env<br/>(OpenAI Gym)"]
    OsimModel["OsimModel<br/>osim/env/osim.py:19"]
    OsimEnv["OsimEnv<br/>osim/env/osim.py:266"]
    L2M2019["L2M2019Env<br/>osim/env/osim.py:367"]
    Arm2D["Arm2DEnv<br/>osim/env/arm.py"]
    Prosthetics["ProstheticsEnv<br/>osim/env/prosthetics.py"]
    L2Run["L2RunEnv<br/>osim/env/run.py"]
    
    OpenSimModel["opensim.Model<br/>(C++ API)"]
    OpenSimState["opensim.State<br/>(C++ API)"]
    PrescribedController["opensim.PrescribedController<br/>(C++ API)"]
    
    GymEnv -.implements.-> OsimEnv
    OsimEnv --> OsimModel
    OsimModel --> OpenSimModel
    OsimModel --> OpenSimState
    OsimModel --> PrescribedController
    
    OsimEnv <|-- L2M2019
    OsimEnv <|-- Arm2D
    OsimEnv <|-- Prosthetics
    OsimEnv <|-- L2Run
```

**Sources:** [osim/env/osim.py:1-876]()

---

## Submission Clients

### HTTP Client

**Purpose:** Submit solutions to AIcrowd platform via HTTP API.

**Location:** [osim/http/client.py]() (referenced in [examples/submission.py:1-28]())

#### Constructor

```python
from osim.http.client import Client
client = Client(remote_base)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `remote_base` | str | Base URL (e.g., "http://osim-rl-grader.aicrowd.com/") |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `env_create()` | `env_create(token, env_id='L2M2019Env')` | observation | Create environment with AIcrowd token |
| `env_step()` | `env_step(action)` | tuple | Send action, get (obs, reward, done, info) |
| `env_reset()` | `env_reset()` | observation or False | Reset environment (False if trials exhausted) |
| `submit()` | `submit()` | response | Finalize submission |

**Example Usage:**

```python
client = Client("http://osim-rl-grader.aicrowd.com/")
observation = client.env_create(aicrowd_token, env_id='L2M2019Env')
while True:
    action = my_controller(observation)
    observation, reward, done, info = client.env_step(action)
    if done:
        observation = client.env_reset()
        if not observation:
            break
client.submit()
```

**Sources:** [examples/submission.py:1-28]()

---

### Redis Client

**Purpose:** Connect to Redis-based grading service for parallel evaluation.

**Location:** [osim/redis/client.py:19-153]()

#### Constructor

```python
from osim.redis.client import Client
client = Client(remote_host='127.0.0.1', remote_port=6379, remote_db=0, remote_password=None, verbose=False)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `remote_host` | str | '127.0.0.1' | Redis server hostname |
| `remote_port` | int | 6379 | Redis server port |
| `remote_db` | int | 0 | Redis database number |
| `remote_password` | str or None | None | Redis password |
| `verbose` | bool | False | Enable debug logging |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `env_create()` | `env_create()` | observation | Create environment instance |
| `env_step()` | `env_step(action, render=False)` | tuple | Execute step, return (obs, reward, done, info) |
| `env_reset()` | `env_reset()` | observation | Reset to next trial |
| `submit()` | `submit()` | dict | Submit and get evaluation results |
| `ping_pong()` | `ping_pong()` | bool | Verify connection (automatic in __init__) |

**Message Protocol:** [osim/redis/messages.py:1-13]()

| Message Type | Direction | Description |
|--------------|-----------|-------------|
| `OSIM_RL.PING` | Client → Service | Handshake request |
| `OSIM_RL.PONG` | Service → Client | Handshake response |
| `OSIM_RL.ENV_CREATE` | Client → Service | Create environment |
| `OSIM_RL.ENV_CREATE_RESPONSE` | Service → Client | Initial observation |
| `OSIM_RL.ENV_STEP` | Client → Service | Action submission |
| `OSIM_RL.ENV_STEP_RESPONSE` | Service → Client | Step results |
| `OSIM_RL.ENV_RESET` | Client → Service | Reset request |
| `OSIM_RL.ENV_RESET_RESPONSE` | Service → Client | New trial observation |
| `OSIM_RL.ENV_SUBMIT` | Client → Service | Finalize submission |
| `OSIM_RL.ENV_SUBMIT_RESPONSE` | Service → Client | Evaluation metrics |
| `OSIM_RL.ERROR` | Service → Client | Error message |

**Sources:** [osim/redis/client.py:19-153](), [osim/redis/messages.py:1-13]()

---

### OsimRlRedisService

**Purpose:** Server-side grading service for parallel evaluation.

**Location:** [osim/redis/service.py:22-299]()

#### Constructor

```python
from osim.redis.service import OsimRlRedisService
service = OsimRlRedisService(
    osim_rl_redis_service_id='osim_rl_redis_service_id',
    seed_map=False,
    max_steps=1000,
    remote_host='127.0.0.1',
    remote_port=6379,
    remote_db=0,
    remote_password=None,
    difficulty=1,
    max_obstacles=10,
    visualize=False,
    report=None,
    verbose=False
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `osim_rl_redis_service_id` | str | Service identifier for Redis channels |
| `seed_map` | str or False | Comma-separated seeds (e.g., "11,22,33") |
| `max_steps` | int | Maximum steps per trial |
| `remote_host` | str | Redis server host |
| `remote_port` | int | Redis server port |
| `difficulty` | int | Environment difficulty level |
| `visualize` | bool | Enable visualization |
| `verbose` | bool | Enable debug logging |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `run()` | `run()` | dict | Main service loop, returns final results |
| `get_next_command()` | `get_next_command(_redis)` | bytes | Blocking read from command channel |
| `initalize_seed_map()` | `initalize_seed_map(seed_map_string)` | None | Parse seed list |

**Command Channels:**

- Listen: `osim-rl::{service_id}::commands`
- Respond: `osim-rl::{service_id}::response::{hash}`

**Sources:** [osim/redis/service.py:22-299]()

---

## Submission Systems Diagram

```mermaid
graph LR
    Controller["User Controller<br/>my_controller()"]
    HTTPClient["osim.http.client.Client<br/>osim/http/client.py"]
    RedisClient["osim.redis.client.Client<br/>osim/redis/client.py"]
    
    AIcrowd["AIcrowd Platform<br/>osim-rl-grader.aicrowd.com"]
    RedisServer["Redis Server<br/>port 6379"]
    RedisService["OsimRlRedisService<br/>osim/redis/service.py:22"]
    
    L2M2019["L2M2019Env<br/>evaluation instance"]
    
    Controller -->|"env_create()<br/>env_step(action)<br/>env_reset()<br/>submit()"| HTTPClient
    Controller -->|"env_create()<br/>env_step(action)<br/>env_reset()<br/>submit()"| RedisClient
    
    HTTPClient -->|HTTP POST| AIcrowd
    
    RedisClient -->|"LPUSH commands<br/>BLPOP responses"| RedisServer
    RedisServer -->|"BRPOP commands<br/>RPUSH responses"| RedisService
    
    AIcrowd --> L2M2019
    RedisService --> L2M2019
```

**Sources:** [osim/http/client.py](), [osim/redis/client.py:19-153](), [osim/redis/service.py:22-299](), [examples/submission.py:1-28]()

---

## Control Systems

### OsimReflexCtrl Class

**Purpose:** Reflex-based controller implementing Song & Geyer 2015 physiologically plausible locomotion control.

**Location:** [osim/control/osim_loco_reflex_song2019.py:13-135]()

#### Constructor

```python
from osim.control.osim_loco_reflex_song2019 import OsimReflexCtrl
controller = OsimReflexCtrl(dt=0.01, mode='3D')
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dt` | float | 0.01 | Simulation timestep |
| `mode` | str | '3D' | '2D' or '3D' control mode |

#### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `n_par` | int | 45 (3D) or 37 (2D) control parameters |
| `par_space` | tuple | (lower_bounds, upper_bounds) for parameters |
| `cp_map` | dict | Parameter name to index mapping |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `reset()` | `reset()` | None | Reset internal controller state |
| `update()` | `update(obs_dict)` | list[float] | Compute muscle stimulations from observation |
| `set_control_params()` | `set_control_params(params)` | None | Set all 45/37 control parameters |
| `set_control_params_RL()` | `set_control_params_RL(s_leg, params)` | None | Set parameters for one leg |

**Parameter Structure (45 for 3D, 37 for 2D):** [osim/control/osim_loco_reflex_song2019.py:20-28](), [envs/control/loco_reflex_song2019.py:69-117]()

| Index Range | Parameter Group | Count | Description |
|-------------|----------------|-------|-------------|
| 0-7 | Gait targets | 8 | theta_tgt, c0, cv, alpha_delta, knee targets, ankle_tgt |
| 8-12 | HFL gains | 5 | Hip flexor proportional/derivative/feedback gains |
| 13-17 | GLU gains | 5 | Gluteus proportional/derivative/feedback gains |
| 18-19 | HAM gains | 2 | Hamstring gains |
| 20-21 | RF gains | 2 | Rectus femoris gains |
| 22-24 | VAS gains | 3 | Vasti gains |
| 25-32 | BFSH gains | 8 | Biceps femoris short head gains |
| 33 | GAS gain | 1 | Gastrocnemius gain |
| 34 | SOL gain | 1 | Soleus gain |
| 35-36 | TA gains | 2 | Tibialis anterior gains |
| 37-44 | 3D-specific | 8 | Frontal plane control (HAB, HAD gains) |

**Example Usage:**

```python
controller = OsimReflexCtrl(mode='3D', dt=0.01)
params = np.loadtxt('osim/control/params_3D_init.txt')  # 45 values
controller.set_control_params(params)

obs_dict = env.reset(obs_as_dict=True)
while True:
    action = controller.update(obs_dict)  # Returns [22] muscle activations
    obs_dict, reward, done, info = env.step(action, obs_as_dict=True)
    if done:
        break
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:13-135](), [envs/control/loco_reflex_song2019.py:1-600]()

---

## Target Generation

### VTgtField Class

**Purpose:** Generate dynamic velocity target fields for navigation tasks.

**Location:** [envs/target/v_tgt_field.py:11-228]()

#### Constructor

```python
from envs.target import VTgtField
vtgt = VTgtField(visualize=True, version=1, dt=0.01, dt_visualize=0.5, seed=None)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `visualize` | bool | True | Enable matplotlib visualization |
| `version` | int | 1 | Target version (0-3) |
| `dt` | float | 0.01 | Timestep |
| `dt_visualize` | float | 0.5 | Visualization update interval |
| `seed` | int or None | None | Random seed |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `reset()` | `reset(version=1, seed=None, pose_agent=[0,0,0])` | None | Initialize target field |
| `update()` | `update(pose)` | tuple | Update field, return (v_tgt_field, flag_new_target) |
| `get_vtgt()` | `get_vtgt(xy)` | np.array([2]) | Get target velocity at [x,y] position |
| `get_vtgt_field_local()` | `get_vtgt_field_local(pose)` | np.array([2,11,11]) | Get 11×11 grid in body frame |

**Target Versions:** [envs/target/v_tgt_field.py:14-56]()

| Version | Name | Description | Target Range | Velocity Range |
|---------|------|-------------|--------------|----------------|
| 0 | Constant | Fixed forward velocity | N/A | [1.4, 0] m/s |
| 1 | Forward Sinks | Consecutive forward targets | r∈[5,7]m, θ=0° | [0.8, 1.8] m/s |
| 2 | ±90° Sinks | Targets in front hemisphere | r∈[5,7]m, θ∈[-90°,90°] | [0.8, 1.8] m/s |
| 3 | 360° Sinks | Targets in all directions | r∈[5,7]m, θ∈[-180°,180°] | [0.8, 1.8] m/s |

**Target Achievement:**

- Target radius: 0.3m
- Time required in target: uniformly sampled from [2, 4] seconds
- Upon achievement: `flag_new_target=1`, new target generated

**Velocity Field Structure:**

```python
v_tgt_field = vtgt.get_vtgt_field_local(pose)
# shape: (2, 11, 11)
# [0, :, :] = forward velocities in body frame
# [1, :, :] = leftward velocities in body frame
# Grid: 11×11 points spanning [-5, 5]m × [-5, 5]m around agent
```

**Sources:** [envs/target/v_tgt_field.py:11-372]()

---

## Target Generation Class Hierarchy

```mermaid
graph TB
    VTgtField["VTgtField<br/>envs/target/v_tgt_field.py:11"]
    VTgt0["VTgt0<br/>Base class<br/>v_tgt_field.py:230"]
    VTgtSink["VTgtSink<br/>Sink-based targets<br/>v_tgt_field.py:311"]
    VTgtConst["VTgtConst<br/>Constant velocity<br/>v_tgt_field.py:353"]
    
    VTgtField -->|"version=0"| VTgtConst
    VTgtField -->|"version=1,2,3"| VTgtSink
    
    VTgtSink --|inherits| VTgt0
    VTgtConst --|inherits| VTgt0
    
    VTgt0 -->|"create_map()<br/>_generate_grid()"| Grid["Coordinate Grid<br/>mgrid[-x:x, -y:y]"]
    VTgt0 -->|"get_vtgt_field_local()"| BodyFrame["Body Frame Transform<br/>rotation by yaw angle"]
    
    VTgtSink -->|"create_vtgt_sink()"| SinkField["Velocity Sink Field<br/>points toward target<br/>modulated by distance"]
    VTgtConst -->|"create_vtgt_const()"| ConstField["Constant Field<br/>uniform velocity"]
```

**Sources:** [envs/target/v_tgt_field.py:11-372]()

---

## Installation and Dependencies

**Primary Dependencies:** [setup.py:22](), [requirements.txt:1-6]()

```python
# Core dependencies
numpy >= 1.14.2
gym >= 0.10.4
redis >= 2.10.6
timeout-decorator >= 0.4.0
matplotlib >= 3.0.3
msgpack >= 0.6.1
msgpack-numpy >= 0.4.4.3
```

**Installation:**

```bash
# Create conda environment with OpenSim
conda create -n opensim-rl -c kidzik -c conda-forge opensim python=3.6.1
conda activate opensim-rl  # or 'source activate' on Linux/Mac

# Install osim-rl
pip install osim-rl
```

**Version:** 3.0.11 [setup.py:10]()

**Sources:** [setup.py:1-30](), [requirements.txt:1-6](), [README.md:27-48]()

---

## Quick Start Code Snippet

```python
# Basic simulation loop
from osim.env import L2M2019Env

env = L2M2019Env(visualize=True, difficulty=3, seed=0)
observation = env.reset()

total_reward = 0.0
for i in range(200):
    # Random action (replace with your controller)
    action = env.action_space.sample()
    
    # Execute step
    observation, reward, done, info = env.step(action)
    total_reward += reward
    
    if done:
        break

print(f"Total reward: {total_reward}")
```

**Sources:** [README.md:50-77](), [examples/sim_L2M2019_randomrun.py:1-34]()

---

## Common Patterns

### Pattern 1: Dictionary vs. Vector Observations

```python
# Dictionary observations (human-readable)
obs_dict = env.reset(obs_as_dict=True)
pelvis_height = obs_dict['pelvis']['height']
right_knee_angle = obs_dict['r_leg']['joint']['knee']

# Vector observations (for neural networks)
obs_vec = env.reset(obs_as_dict=False)  # 339-dimensional array
```

### Pattern 2: State Management for Rollback

```python
# Save state
state = env.osim_model.get_state()

# Execute some steps
for _ in range(10):
    env.step(action)

# Restore state
env.osim_model.set_state(state)
```

### Pattern 3: Muscle Activation Mapping

```python
# L2M2019Env uses different muscle ordering than model
# action[i] corresponds to muscle act2mus[i] in the model
act2mus = [0,1,4,7,3,2,5,6,8,9,10,11,12,15,18,14,13,16,17,19,20,21]

# Action ordering (22 muscles):
# [HAB_r, HAD_r, HFL_r, GLU_r, HAM_r, RF_r, VAS_r, BFSH_r, GAS_r, SOL_r, TA_r,
#  HAB_l, HAD_l, HFL_l, GLU_l, HAM_l, RF_l, VAS_l, BFSH_l, GAS_l, SOL_l, TA_l]
```

**Sources:** [osim/env/osim.py:367-876](), [README.md:50-77]()