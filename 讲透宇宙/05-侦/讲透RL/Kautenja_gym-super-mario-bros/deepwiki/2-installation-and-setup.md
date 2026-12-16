<!-- source: DeepWiki mcp.deepwiki.com · repo Kautenja/gym-super-mario-bros · page 2 Installation and Setup · fetched 2026-12-07 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_super_mario_bros/actions.py](gym_super_mario_bros/actions.py)
- [gym_super_mario_bros/smb_random_stages_env.py](gym_super_mario_bros/smb_random_stages_env.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the installation process for the gym-super-mario-bros package and its initial setup for reinforcement learning environments. For information about using the environments after installation, see [Core Environment Architecture](#3) and [Action Spaces](#4).

## System Requirements

Before installing, ensure your system meets the following requirements:

```mermaid
graph TD
    A["System Requirements"] --> B["Operating System"]
    A --> C["Python Version"]
    A --> D["Dependencies"]
    
    B --> B1["Linux"]
    B --> B2["macOS"]
    B --> B3["Windows"]
    
    C --> C1["Python 3.5+"]
    C --> C2["Python 3.6+"]
    C --> C3["Python 3.7+"]
    C --> C4["Python 3.8+"]
    
    D --> D1["nes-py >= 8.1.4"]
    D --> D2["OpenAI Gym >= 0.10.9"]
```

Sources: [setup.py:24-37](), [setup.py:45]()

## Installation Methods

### Pip Installation (Recommended)

The simplest way to install gym-super-mario-bros is via pip:

```bash
pip install gym-super-mario-bros
```

This command installs the package and its dependencies automatically.

### Installation from Source

For the latest development version or if you need to modify the code:

```bash
git clone https://github.com/Kautenja/gym-super-mario-bros.git
cd gym-super-mario-bros
pip install -e .
```

The `-e` flag installs in development mode, allowing you to modify the source code without reinstalling.

Sources: [README.md:27-33](), [setup.py:10-51]()

## Package Architecture

The following diagram shows the main components installed with the package:

```mermaid
classDiagram
    class gym_super_mario_bros {
        Package entry point
        +make(env_id) Environment
    }
    
    class SuperMarioBrosEnv {
        Core environment class
        +reset() observation
        +step(action) observation, reward, done, info
        +render(mode) image
    }
    
    class SuperMarioBrosRandomStagesEnv {
        Random stage environment
        +reset(seed, options) observation
        +step(action) observation, reward, done, info
    }
    
    class ActionSpaces {
        +RIGHT_ONLY
        +SIMPLE_MOVEMENT
        +COMPLEX_MOVEMENT
    }
    
    class JoypadSpace {
        Action space wrapper
        +step(action) translates discrete to binary
    }
    
    gym_super_mario_bros --> SuperMarioBrosEnv : registers
    gym_super_mario_bros --> SuperMarioBrosRandomStagesEnv : registers
    gym_super_mario_bros --> ActionSpaces : provides
    ActionSpaces --> JoypadSpace : used with
    JoypadSpace --> SuperMarioBrosEnv : wraps
    JoypadSpace --> SuperMarioBrosRandomStagesEnv : wraps
```

Sources: [gym_super_mario_bros/actions.py:1-40](), [gym_super_mario_bros/smb_random_stages_env.py:1-181]()

## Basic Setup

After installation, you must import the package before using any environments:

```python
import gym_super_mario_bros
```

This import registers all the environments with OpenAI Gym, making them available through the `gym.make()` function.

### Environment Creation

To create a Super Mario Bros environment:

```python
env = gym_super_mario_bros.make('SuperMarioBros-v0')
```

Note that `gym_super_mario_bros.make` is just an alias for `gym.make` provided for convenience.

Sources: [README.md:39-66]()

### Action Space Configuration

By default, environments use the full NES action space (256 discrete actions). To create a more manageable action space, use the `JoypadSpace` wrapper with one of the predefined action sets:

```python
from nes_py.wrappers import JoypadSpace
from gym_super_mario_bros.actions import SIMPLE_MOVEMENT

env = gym_super_mario_bros.make('SuperMarioBros-v0')
env = JoypadSpace(env, SIMPLE_MOVEMENT)
```

Available action spaces:

| Action Space | Description | Actions |
|--------------|-------------|---------|
| `RIGHT_ONLY` | Only movement to the right | NOOP, right, right+A, right+B, right+A+B |
| `SIMPLE_MOVEMENT` | Basic movement | NOOP, right, right+A, right+B, right+A+B, A, left |
| `COMPLEX_MOVEMENT` | Advanced movement | NOOP, right, right+A, right+B, right+A+B, A, left, left+A, left+B, left+A+B, down, up |

Sources: [gym_super_mario_bros/actions.py:5-40](), [README.md:42-46]()

## Verification

To verify that the installation works correctly, run this simple example:

```python
from nes_py.wrappers import JoypadSpace
import gym_super_mario_bros
from gym_super_mario_bros.actions import SIMPLE_MOVEMENT

env = gym_super_mario_bros.make('SuperMarioBros-v0')
env = JoypadSpace(env, SIMPLE_MOVEMENT)

done = True
for step in range(5000):
    if done:
        state = env.reset()
    state, reward, done, info = env.step(env.action_space.sample())
    env.render()

env.close()
```

This creates a Super Mario Bros environment, applies the `SIMPLE_MOVEMENT` action space, and runs random actions while rendering the game.

Sources: [README.md:48-63]()

## Command Line Interface

The package includes a command-line interface for playing environments directly:

```mermaid
flowchart TD
    A["Command Line Interface"] --> B["Human Play Mode"]
    A --> C["Random Play Mode"]
    
    B --> D["gym_super_mario_bros -e SuperMarioBros-v0 -m human"]
    C --> E["gym_super_mario_bros -e SuperMarioBros-v0 -m random"]
    
    A --> F["Options"]
    F --> G["-e: environment ID"]
    F --> H["-m: mode (human or random)"]
    F --> I["-S: stages to sample from"]
```

Usage:

```bash
gym_super_mario_bros -e <environment ID> -m <mode>
```

Where:
- `-e, --env-id`: Environment ID (default: `SuperMarioBros-v0`)
- `-m, --mode`: Mode (`human` or `random`, default: `human`)
- `-S, --stages`: For random stage environments, specify which stages to include (e.g., `-S 1-4 2-4 3-4 4-4`)

Sources: [README.md:71-84](), [setup.py:46-50]()

## Troubleshooting

### Common Installation Issues

1. **Missing Dependencies**: If you encounter errors about missing dependencies, install them manually:
   ```bash
   pip install nes-py>=8.1.4 gym>=0.10.9
   ```

2. **Import Errors**: If you see `ModuleNotFoundError: No module named 'gym_super_mario_bros'`, verify the installation:
   ```bash
   pip list | grep gym-super-mario-bros
   ```

3. **Rendering Issues**: If rendering doesn't work, ensure you have the appropriate display libraries for your OS.

Sources: [setup.py:45](), [requirements.txt:1-11]()

## Next Steps

After successful installation and setup:
- Learn about the available environments in [Environment IDs](#5.1)
- Explore action spaces in more detail in [Action Spaces](#4)
- Understand the reward structure in [Reward Structure](#3.3)
- Learn about game state information in [Game State Information](#3.4)

---

