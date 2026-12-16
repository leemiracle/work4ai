<!-- source: DeepWiki mcp.deepwiki.com · repo mpSchrader/gym-sokoban · page 5 Developer Guide · fetched 2026-12-07 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy.sh](deploy.sh)
- [gym_sokoban/__init__.py](gym_sokoban/__init__.py)
- [gym_sokoban/envs/__init__.py](gym_sokoban/envs/__init__.py)
- [setup.py](setup.py)

</details>



This guide is intended for developers who want to extend or modify the gym-sokoban package. It covers the package structure, environment registration process, and instructions for creating new environment variations. If you're looking for information about using existing environments, see [Examples & Usage](#4).

## Package Structure

The gym-sokoban repository is organized as follows:

```mermaid
graph TD
    Root["gym-sokoban/"] --> Setup["setup.py: Package configuration"]
    Root --> Package["gym_sokoban/: Main package"]
    Root --> Examples["example/: Usage examples"]
    Root --> Deploy["deploy.sh: Deployment script"]
    
    Package --> Init["__init__.py: Environment registration"]
    Package --> Envs["envs/: Environment implementations"]
    
    Envs --> EnvsInit["__init__.py: Exports classes"]
    Envs --> Base["sokoban_env.py: SokobanEnv class"]
    Envs --> Variations["sokoban_env_variations.py: Variations"]
    Envs --> RoomUtils["room_utils.py: Room generation"]
    Envs --> RenderUtils["render_utils.py: Rendering functions"]
    Envs --> Surface["surface/: Image assets"]
    Envs --> EnvJSON["available_envs.json: Environment registry"]
    
    Init -->|"reads"| EnvJSON
    EnvsInit -->|"imports"| Base
    EnvsInit -->|"imports"| Variations
    Init -->|"registers with"| GymRegistry["gym.envs.registration"]
```

Sources: [setup.py:1-30](), [gym_sokoban/__init__.py:1-20](), [gym_sokoban/envs/__init__.py:1-6](), [deploy.sh:1-4]()

### Key Components

- **Main Package** (`gym_sokoban/`): Contains all environment code
- **Environment Module** (`gym_sokoban/envs/`): Contains environment implementations
- **Setup Script** (`setup.py`): Defines package metadata and dependencies
- **Environment Registry** (`available_envs.json`): Configures environment registration

## Environment Registration

Environments are registered with OpenAI Gym through a dynamic registration process:

```mermaid
flowchart TD
    A["gym_sokoban/__init__.py"] -->|"imports"| B["gym.envs.registration"]
    A -->|"loads"| C["available_envs.json"]
    C -->|"provides"| D["Environment Definitions"]
    D -->|"for each env"| E["register(id, entry_point)"]
    B -->|"provides"| E
    E -->|"makes available"| F["gym.make('Sokoban-v0')"]
```

Sources: [gym_sokoban/__init__.py:1-20]()

The registration process works as follows:

1. When the package is imported, `gym_sokoban/__init__.py` executes
2. It loads environment definitions from `available_envs.json`
3. For each environment definition, it calls the Gym `register` function
4. This makes environments available through the `gym.make()` function

The registration code in `gym_sokoban/__init__.py` reads environment definitions from a JSON file and registers each one:

```python
# Load environment configurations
with open(env_json) as f:
    envs = json.load(f)
    
    # Register each environment with Gym
    for env in envs:
        register(
            id=env["id"],
            entry_point=env["entry_point"]
        )
```

## Creating New Environment Variations

### Environment Class Hierarchy

To extend the package, you need to understand the inheritance structure of the environments:

```mermaid
classDiagram
    class "gym.Env" {
        +step(action)
        +reset()
        +render(mode)
        +close()
    }
    
    class "SokobanEnv" {
        +room_state
        +room_fixed
        +player_position
        +step(action, observation_mode)
        +reset(second_player, render_mode)
        +render(mode, close, scale)
        -_push(action)
        -_move(action)
        -_calc_reward()
        -_check_if_done()
    }
    
    class "FixedTargetsSokobanEnv" {
        -_calc_reward()
        -_check_if_all_boxes_on_target()
    }
    
    class "TwoPlayerSokobanEnv" {
        +step(action, observation_mode)
        +reset(render_mode, second_player)
    }
    
    class "PushAndPullSokobanEnv" {
        +step(action, observation_mode)
        -_pull(action)
    }
    
    class "BoxobanEnv" {
        +reset()
        -select_room()
    }
    
    class "NewEnvironment" {
        -_custom_behavior()
    }
    
    "gym.Env" <|-- "SokobanEnv"
    "SokobanEnv" <|-- "FixedTargetsSokobanEnv"
    "SokobanEnv" <|-- "TwoPlayerSokobanEnv"
    "SokobanEnv" <|-- "PushAndPullSokobanEnv"
    "SokobanEnv" <|-- "BoxobanEnv"
    "SokobanEnv" <|-- "NewEnvironment"
```

Sources: [gym_sokoban/envs/__init__.py:1-6]()

The `SokobanEnv` class is the base class for all Sokoban environments and implements the core game mechanics. Various environment variations extend this base class to provide different functionalities.

### Implementation Steps

Follow these steps to create a new environment:

1. **Create a New Environment Class**:
   
   Create a new Python class that inherits from `SokobanEnv` or one of its variations:

   ```python
   from gym_sokoban.envs import SokobanEnv, ACTION_LOOKUP, CHANGE_COORDINATES
   
   class MySokobanEnv(SokobanEnv):
       def __init__(self, dim_room=(10, 10), max_steps=120, num_boxes=4, num_gen_steps=None):
           super(MySokobanEnv, self).__init__(
               dim_room=dim_room, max_steps=max_steps, 
               num_boxes=num_boxes, num_gen_steps=num_gen_steps
           )
           # Initialize custom properties
   
       def _calc_reward(self):
           # Override to implement custom reward calculation
           reward = super(MySokobanEnv, self)._calc_reward()
           # Add custom reward logic
           return reward
   
       def step(self, action, observation_mode='rgb_array'):
           # Override to implement custom step behavior
           return super(MySokobanEnv, self).step(action, observation_mode)
   ```

2. **Add Your Environment to the Package**:
   
   Add your new environment class to `gym_sokoban/envs/sokoban_env_variations.py` or create a new file.

3. **Import Your Environment**:
   
   Make sure your environment is imported in `gym_sokoban/envs/__init__.py`:

   ```python
   from gym_sokoban.envs.sokoban_env import SokobanEnv, ACTION_LOOKUP, CHANGE_COORDINATES
   from gym_sokoban.envs.sokoban_env_variations import *
   from gym_sokoban.envs.my_sokoban_env import MySokobanEnv  # If in a separate file
   ```

4. **Register Your Environment**:
   
   Add your environment to `gym_sokoban/envs/available_envs.json`:

   ```json
   {
     "id": "MySokoban-v0",
     "entry_point": "gym_sokoban.envs:MySokobanEnv"
   }
   ```

Sources: [gym_sokoban/__init__.py:1-20](), [gym_sokoban/envs/__init__.py:1-6]()

### Common Customization Points

When creating a new environment variation, you may want to customize:

| Component | Purpose | Common Customizations |
|-----------|---------|------------------------|
| Initialization | Set up environment parameters | Room dimensions, number of boxes, maximum steps |
| Step Function | Handle agent actions | Add new action types, modify state transitions |
| Reward Calculation | Define reinforcement signal | Change incentives, add penalties or bonuses |
| Observation Space | Define what agent perceives | Modify rendering, add/remove information |
| Room Generation | Create puzzle layouts | Custom room topologies, special constraints |

## Environment Registration Flow

The complete flow from creating an environment to using it follows this sequence:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Pkg as "gym_sokoban Package"
    participant Gym as "OpenAI Gym"
    participant User as "End User"
    
    Dev->>Pkg: Create new environment class
    Dev->>Pkg: Add entry to available_envs.json
    Dev->>Dev: Build & distribute package
    User->>Pkg: import gym_sokoban
    Pkg->>Gym: Register environments
    User->>Gym: gym.make("MySokoban-v0")
    Gym->>User: Return environment instance
```

Sources: [gym_sokoban/__init__.py:1-20]()

## Building and Deploying

To build and deploy the package, use the provided scripts or standard Python package tools:

```bash
# Build the package
python setup.py sdist bdist_wheel

# Install locally for development
pip install -e .

# Deploy to PyPI test server
python -m twine upload --repository-url https://test.pypi.org/legacy/ dist/*

# Deploy to production PyPI
twine upload dist/*
```

The `deploy.sh` script provides a shorthand for building and deploying to the test PyPI server.

Sources: [setup.py:1-30](), [deploy.sh:1-4]()

## Best Practices

1. **Maintain Gym Compatibility**: Your environment should follow the OpenAI Gym interface
2. **Document Your Code**: Add docstrings and comments to explain your implementation
3. **Follow Naming Conventions**: Use consistent naming with the rest of the package
4. **Test Your Environment**: Verify that your environment works correctly with different actions
5. **Update Documentation**: Add information about your environment to the repository documentation

By following these guidelines, you can extend the gym-sokoban package with new environment variations that maintain compatibility with the existing codebase and the OpenAI Gym framework.

Sources: [gym_sokoban/__init__.py:1-20](), [setup.py:1-30]()

---

