<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 2 Getting Started · fetched 2026-12-07 -->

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

