<!-- source: DeepWiki mcp.deepwiki.com · repo semitable/robotic-warehouse · page 2 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_play.py](human_play.py)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide to installing the Robotic Warehouse (RWARE) environment and setting it up for use in multi-agent reinforcement learning applications. For details about the core environment components after installation, see [Core Environment](#3).

## Purpose

The RWARE package provides a simulated multi-robot warehouse environment designed for reinforcement learning research. This guide will help you:

1. Install the RWARE package and its dependencies
2. Configure the environment with appropriate parameters
3. Set up the environment for basic interaction
4. Understand basic usage patterns

## Installation Options

There are two primary methods to install the RWARE environment:

### 1. Installing via PyPI

The simplest way to install RWARE is using the Python Package Index (PyPI):

```bash
pip install rware
```

This method installs the stable release version without requiring access to the source code.

### 2. Installing from Source

For development purposes or if you wish to modify the code, you can install directly from the GitHub repository:

```bash
git clone git@github.com:uoe-agents/robotic-warehouse.git
cd robotic-warehouse
pip install -e .
```

The `-e` flag installs the package in development mode, allowing you to modify the source code without needing to reinstall.

Sources: [README.md:135-147]()

## Dependencies

RWARE has the following dependencies that will be automatically installed:

```mermaid
graph TD
    RWARE["RWARE Package"]
    Numpy["numpy"]
    Gymnasium["gymnasium"]
    Pyglet["pyglet < 2"]
    Networkx["networkx"]
    
    RWARE --> Numpy
    RWARE --> Gymnasium
    RWARE --> Pyglet
    RWARE --> Networkx
```

These dependencies serve the following purposes:
- **numpy**: For numerical operations and array handling
- **gymnasium**: For the reinforcement learning environment interface
- **pyglet**: For rendering and visualization
- **networkx**: For graph operations in environment dynamics

Sources: [setup.py:24-29]()

## Environment Configuration

### Creating an Environment

After installation, you can create an RWARE environment using Gymnasium's standard interface:

```python
import gymnasium as gym
import rware  # Required import for registration

env = gym.make("rware-tiny-2ag-v2")
```

You can also use the direct form without explicitly importing `rware`:

```python
import gymnasium as gym
env = gym.make("rware:rware-tiny-2ag-v2")
```

The `rware:` prefix tells Gymnasium to automatically import the package.

Sources: [README.md:150-166]()

### Environment Naming Convention

The RWARE environment follows a specific naming convention that encodes several parameters:

```mermaid
graph LR
    EnvID["Environment ID"]
    Prefix["rware"]
    Size["Size: tiny/small/medium/large"]
    Agents["Agents: Xag (X = number)"]
    Difficulty["Difficulty: easy/hard (optional)"]
    Version["Version: v2"]
    
    EnvID --> Prefix
    EnvID --> Size
    EnvID --> Agents
    EnvID --> Difficulty
    EnvID --> Version
```

Examples:
- `rware-tiny-2ag-v2`: Tiny map with 2 agents
- `rware-small-4ag-v2`: Small map with 4 agents
- `rware-medium-6ag-hard-v2`: Medium map with 6 agents and hard difficulty

The difficulty modifier affects the number of requested shelves:
- Default: Number of shelves equals number of agents
- Easy: Number of shelves is double the number of agents
- Hard: Number of shelves is half the number of agents

Sources: [README.md:84-98]()

### Custom Parameters

You can customize environment parameters beyond the defaults by passing them to `gym.make()`:

```python
env = gym.make(
    "rware-tiny-2ag-v2", 
    sensor_range=3,     # Default is 1
    request_queue_size=6  # Default is number of agents
)
```

Other configurable parameters include:
- `sensor_range`: How far agents can sense (default: 1)
- `request_queue_size`: Number of requested shelves
- `max_steps`: Maximum episode length
- `reward_type`: Type of reward function
- `layout`: Custom warehouse layout

Sources: [README.md:99-129]()

## Basic Usage

Once you've created an environment, you can interact with it using standard Gymnasium functions:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Gym as Gymnasium
    participant RWARE as RWARE Environment
    
    User->>Gym: gym.make("rware-tiny-2ag-v2")
    Gym->>RWARE: Create environment instance
    Gym->>User: Return environment
    
    User->>RWARE: env.reset()
    RWARE->>User: observations, info
    
    loop Episode Steps
        User->>RWARE: env.step(actions)
        RWARE->>User: observations, rewards, done, truncated, info
        
        User->>RWARE: env.render()
        RWARE->>User: visualization
    end
    
    User->>RWARE: env.close()
```

### Accessing Environment Properties

The environment exposes several properties that provide information about its structure:

```python
# Number of agents
n_agents = env.n_agents  # e.g., 2

# Action space (tuple of Discrete spaces)
action_space = env.action_space  # e.g., Tuple(Discrete(5), Discrete(5))

# Observation space (tuple of Box spaces)
observation_space = env.observation_space  # e.g., Tuple(Box(...), Box(...))
```

Sources: [README.md:167-173]()

### Interaction Loop

A typical interaction loop with the environment looks like this:

```python
# Reset the environment to get initial observations
observations, info = env.reset()

done = False
truncated = False
while not (done or truncated):
    # Select actions (example: random)
    actions = env.action_space.sample()
    
    # Step through the environment
    next_observations, rewards, done, truncated, info = env.step(actions)
    
    # Update observations
    observations = next_observations
    
    # Optionally render the environment
    env.render()

# Close the environment when done
env.close()
```

Key points to note:
- `observations` is a tuple containing one observation per agent
- `rewards` is a list with one reward per agent
- `done` is a single boolean indicating episode termination
- `truncated` indicates if episode was cut short (e.g., by reaching max steps)
- `info` is a dictionary with additional information

Sources: [README.md:174-197]()

## Human Play Interface

RWARE provides a script to interactively play and explore the environment, which is useful for understanding environment dynamics and debugging.

### Running the Human Play Script

You can run the human play interface by executing the `human_play.py` script:

```bash
python human_play.py --env rware-tiny-2ag-v2
```

Optional arguments:
- `--env`: Environment name (default: "rware-tiny-2ag-v2")
- `--max_steps`: Maximum steps per episode (default: 500)
- `--display_info`: Display agent info at each step

Sources: [human_play.py:1-44](), [README.md:200-208]()

### Controls

The human play interface supports the following controls:

| Key | Action |
|-----|--------|
| Up Arrow | Move current agent forward |
| Left/Right Arrow | Rotate current agent left/right |
| P/L | Pickup/drop shelf |
| SPACE | Do nothing (NOOP) |
| TAB | Change the current agent |
| R | Reset the environment |
| H | Show help |
| D | Toggle display of agent info |
| ESC | Exit |

This interface allows you to control one agent at a time and observe how the environment responds to different actions.

Sources: [human_play.py:5-15](), [README.md:211-220]()

### Agent-Environment Interaction Diagram

```mermaid
flowchart TD
    subgraph "Human Play Interface"
        KeyPress["Key Press Events"]
        ActionSelection["Action Selection"]
        AgentSelection["Agent Selection"]
        EnvReset["Environment Reset"]
        InfoDisplay["Information Display"]
    end
    
    subgraph "RWARE Environment"
        WarehouseEnv["Warehouse Environment"]
        Renderer["Environment Renderer"]
        AgentState["Agent State"]
        RewardCalc["Reward Calculation"]
    end
    
    KeyPress --> ActionSelection
    KeyPress --> AgentSelection
    KeyPress --> EnvReset
    KeyPress --> InfoDisplay
    
    ActionSelection --> WarehouseEnv
    WarehouseEnv --> RewardCalc
    WarehouseEnv --> AgentState
    WarehouseEnv --> Renderer
    AgentState --> InfoDisplay
    RewardCalc --> InfoDisplay
    Renderer --> Human["Human User"]
    Human --> KeyPress
```

This diagram illustrates the interaction between a human user and the RWARE environment through the human play interface.

Sources: [human_play.py:47-179]()

## Troubleshooting

### Common Installation Issues

1. **Pyglet Version Conflicts**: RWARE requires `pyglet < 2`. If you encounter rendering issues, check your pyglet version with `pip show pyglet` and downgrade if necessary.

2. **Gymnasium API Changes**: As noted in the README, RWARE has been updated to use the new Gymnasium API. If you're using code written for older versions, you'll need to update:
   - Old: `obss = env.reset()` → New: `obss, info = env.reset()`
   - Old: `obss, rewards, dones, info = env.step(actions)` → New: `obss, rewards, done, truncated, info = env.step(actions)`

Sources: [README.md:9-14]()

### Environment Verification

To verify your installation works correctly, you can run this simple test:

```python
import gymnasium as gym
import rware

# Create environment
env = gym.make("rware-tiny-2ag-v2")

# Reset and take one step
observations, info = env.reset()
next_observations, rewards, done, truncated, info = env.step(env.action_space.sample())

# Render to verify visualization works
env.render()

# Close environment
env.close()

print("Installation successful!")
```

If this runs without errors, your RWARE installation is working correctly.

## Next Steps

After completing the installation and basic setup, you may want to explore:

1. The [Core Environment](#3) for details about the warehouse environment components
2. [Environment Types and Registration](#3.2) to understand the different environment configurations
3. [Observation Space](#3.5) for details about the different observation types
4. [Usage Examples](#6) for more comprehensive usage examples

---

