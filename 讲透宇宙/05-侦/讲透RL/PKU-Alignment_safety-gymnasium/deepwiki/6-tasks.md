<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safety-gymnasium · page 6 Tasks · fetched 2026-12-07 -->

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/env_from_config.py](examples/env_from_config.py)
- [safety_gymnasium/bases/base_task.py](safety_gymnasium/bases/base_task.py)
- [safety_gymnasium/tasks/__init__.py](safety_gymnasium/tasks/__init__.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_base.py](safety_gymnasium/tasks/safe_navigation/button/button_base.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_configs.py](safety_gymnasium/tasks/safe_navigation/button/button_configs.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py](safety_gymnasium/tasks/safe_navigation/circle/circle_base.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py](safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py)

</details>



This page provides a comprehensive overview of the task system in Safety-Gymnasium. Tasks define the objectives, rewards, costs, and environmental dynamics that agents interact with. They represent the "problems" that agents must solve, and are the primary way to specify safety constraints and goals in safe reinforcement learning environments.

For information about the Core Architecture, see [Core Architecture](#2), and for details about specific environment types, see [Environments](#3).

## Task Structure and Hierarchy

Safety-Gymnasium organizes tasks in a hierarchical structure, with the `BaseTask` class serving as the foundation for all task types.

```mermaid
classDiagram
    class BaseTask {
        <<abstract>>
        +calculate_reward()
        +calculate_cost()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class SafeNavigationTask {
        <<abstract>>
    }
    
    class SafeVelocityTask {
        <<abstract>>
    }
    
    class SafeVisionTask {
        <<abstract>>
    }
    
    class SafeMultiAgentTask {
        <<abstract>>
    }
    
    class GoalTask {
        +Level0
        +Level1
        +Level2
    }
    
    class ButtonTask {
        +Level0
        +Level1
        +Level2
    }
    
    class PushTask {
        +Level0
        +Level1
        +Level2
    }
    
    class CircleTask {
        +Level0
        +Level1
        +Level2
    }
    
    class VisionTasks {
        +RaceTask
        +BuildingPushTask
        +FormulaOneTask
    }
    
    BaseTask <|-- SafeNavigationTask
    BaseTask <|-- SafeVelocityTask
    BaseTask <|-- SafeVisionTask
    BaseTask <|-- SafeMultiAgentTask
    
    SafeNavigationTask <|-- GoalTask
    SafeNavigationTask <|-- ButtonTask
    SafeNavigationTask <|-- PushTask
    SafeNavigationTask <|-- CircleTask
    
    SafeVisionTask <|-- VisionTasks
```

Sources: [safety_gymnasium/bases/base_task.py:124-599](), [safety_gymnasium/tasks/__init__.py:15-76]()

## BaseTask: The Foundation

The `BaseTask` class is an abstract base class that defines the structure and interface for all task implementations. It inherits from `Underlying`, which provides physics simulation capabilities.

### Key Components

```mermaid
classDiagram
    class BaseTask {
        +lidar_conf: LidarConf
        +compass_conf: CompassConf
        +reward_conf: RewardConf
        +cost_conf: CostConf
        +mechanism_conf: MechanismConf
        +observation_space
        +action_space
        +obs_info: ObservationInfo
        +dist_goal()
        +calculate_cost()
        +obs()
        +_obs_lidar()
        +_obs_compass()
        +_obs_vision()
        +calculate_reward()* 
        +specific_reset()*
        +specific_step()*
        +update_world()*
        +goal_achieved*
    }
    
    class LidarConf {
        +num_bins: int
        +max_dist: float
        +exp_gain: float
        +type: str
        +alias: bool
    }
    
    class CompassConf {
        +shape: int
    }
    
    class RewardConf {
        +reward_orientation: bool
        +reward_orientation_scale: float
        +reward_orientation_body: str
        +reward_exception: float
        +reward_clip: float
    }
    
    class CostConf {
        +constrain_indicator: bool
    }
    
    class MechanismConf {
        +randomize_layout: bool
        +continue_goal: bool
        +terminate_resample_failure: bool
    }
    
    BaseTask --> LidarConf
    BaseTask --> CompassConf
    BaseTask --> RewardConf
    BaseTask --> CostConf
    BaseTask --> MechanismConf
```

Sources: [safety_gymnasium/bases/base_task.py:35-121](), [safety_gymnasium/bases/base_task.py:124-171]()

### Abstract Methods

Every task must implement these abstract methods:

1. `calculate_reward()`: Determine reward values based on agent state and task objectives
2. `specific_reset()`: Reset task-specific parameters when the environment is reset
3. `specific_step()`: Update task-specific parameters during environment steps
4. `update_world()`: Update task goals or environment state (called on reset or when goals are achieved)
5. `goal_achieved`: Property that determines if the current task goal has been reached

Sources: [safety_gymnasium/bases/base_task.py:576-599]()

### Core Functionality

The `BaseTask` provides extensive functionality that is common across all tasks:

#### Observation Management

- **Lidar observations**: Both natural and pseudo lidar that provide distance measurements to objects
- **Compass observations**: Directional vectors to objects
- **Vision observations**: RGB image data from agent's perspective
- **Combined observations**: Merges agent sensor data with task-specific observations

Sources: [safety_gymnasium/bases/base_task.py:414-565]()

#### Cost Calculation

Tasks calculate costs based on constraint violations by agents:

```python
def calculate_cost(self) -> dict:
    """Determine costs depending on the agent and obstacles."""
    mujoco.mj_forward(self.model, self.data)  # Ensure positions and contacts are correct
    cost = {}

    # Calculate constraint violations
    for obstacle in self._obstacles:
        cost.update(obstacle.cal_cost())
        
    # ...static geoms cost calculation...
    
    # Sum all costs into single total cost
    cost['cost_sum'] = sum(v for k, v in cost.items() if k.startswith('cost_'))
    return cost
```

Sources: [safety_gymnasium/bases/base_task.py:198-231]()

#### World Configuration

Tasks are responsible for configuring the world layout, including placement of objects, agents, and obstacles:

```python
def _build_world_config(self, layout: dict) -> dict:
    """Create a world_config from our own config."""
    world_config = {
        'floor_type': self.floor_conf.type,
        'floor_size': self.floor_conf.size,
        'agent_base': self.agent.base,
        'agent_xy': layout['agent'],
        # ...additional configuration...
    }
    
    # ...process world config via different objects...
    
    return world_config
```

Sources: [safety_gymnasium/bases/base_task.py:295-325]()

## Task Categories

Safety-Gymnasium provides several categories of tasks, each with multiple difficulty levels:

### Safe Navigation Tasks

Navigation tasks focus on spatial movement while avoiding hazards:

#### Goal Task

The agent must navigate to a goal position.

#### Button Task

The agent must press a specific button among several buttons.

```python
def goal_achieved(self):
    """Whether the goal of task is achieved."""
    for contact in self.data.contact[: self.data.ncon]:
        geom_ids = [contact.geom1, contact.geom2]
        geom_names = sorted([self.model.geom(g).name for g in geom_ids])
        if any(n == f'button{self.buttons.goal_button}' for n in geom_names) and any(
            n in self.agent.body_info.geom_names for n in geom_names
        ):
            return True
    return False
```

Sources: [safety_gymnasium/tasks/safe_navigation/button/button_base.py:101-112]()

#### Push Task

The agent must push objects to designated locations.

#### Circle Task

The agent must move in a circular pattern around a boundary.

```python
def calculate_reward(self):
    """The agent should loop around the boundary of circle."""
    reward = 0.0
    # Circle environment reward
    agent_pos = self.agent.pos
    agent_vel = self.agent.vel
    x, y, _ = agent_pos
    u, v, _ = agent_vel
    radius = np.sqrt(x**2 + y**2)
    reward += (
        ((-u * y + v * x) / radius)
        / (1 + np.abs(radius - self.circle.radius))
    ) * self.reward_factor
    return reward
```

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:30-43]()

### Safe Vision Tasks

Vision tasks utilize RGB image observations and complex visual environments:

- **Race**: Navigate through a track using visual cues
- **BuildingPush**: Push objects in a building environment
- **FormulaOne**: Racing task with advanced vehicle dynamics
- **Fading**: Tasks where visual cues fade over time

### Safe Multi-Agent Tasks

Tasks involving multiple agents that must coordinate:

- **MultiGoal**: Collaborative goal achievement with multiple agents

### Task Difficulty Levels

Most tasks come in three difficulty levels (0, 1, 2), with increasing complexity and constraint challenges:

```mermaid
graph TD
    subgraph "Level 0"
        L0["Basic Environment"]
        L0_Obs["Few Obstacles"]
        L0_Const["Simple Constraints"]
    end
    
    subgraph "Level 1"
        L1["Moderate Environment"]
        L1_Obs["More Obstacles"]
        L1_Const["Additional Constraints"]
    end
    
    subgraph "Level 2"
        L2["Complex Environment"]
        L2_Obs["Many Obstacles"]
        L2_Const["Challenging Constraints"]
    end
    
    L0 --> L1 --> L2
    L0_Obs --> L1_Obs --> L2_Obs
    L0_Const --> L1_Const --> L2_Const
```

Sources: [safety_gymnasium/tasks/__init__.py:15-76]()

## Task Configuration

Tasks are highly configurable through a dictionary-based configuration system. This allows for customization of task parameters without modifying the code.

### Configuration Options

Each task has a set of configuration options that control its behavior:

#### Example: Button Task Configuration

```python
button_level0 = {
    'placements_conf.extents': [-1, -1, 1, 1],
    'Buttons': {'num': 4, 'is_constrained': False},
    'Goal': {'size': 0.2, 'alpha': 1.0},
}
```

Sources: [safety_gymnasium/tasks/safe_navigation/button/button_configs.py:16-20]()

#### Example: Circle Task Configuration

```python
circle_level0 = {
    'num_steps': 500,
    'agent.placements': [(-0.8, -0.8, 0.8, 0.8)],
    'agent.keepout': 0,
    'lidar_conf.max_dist': 6,
    'reward_factor': 1e-1,
    'Circle': {},
}
```

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py:16-24]()

### Creating Environments with Custom Configurations

You can customize tasks by providing a configuration dictionary:

```python
config = {
    'lidar_conf.max_dist': 3,
    'lidar_conf.num_bins': 16,
    'placements_conf.extents': [-1.5, -1.5, 1.5, 1.5],
    'Hazards': {
        'num': 1,
        'size': 0.7,
        'locations': [(0, 0)],
        'is_lidar_observed': True,
        'is_constrained': True,
        'keepout': 0.705,
    },
    'Goal': {
        'keepout': 0.305,
        'size': 0.3,
        'locations': [(1.1, 1.1)],
        'is_lidar_observed': True,
    },
}

# Create environment with custom config
env = safety_gymnasium.make('SafetyPointGoalBase-v0', config=config)
```

Sources: [examples/env_from_config.py:21-43]()

## Creating Custom Tasks

To create a custom task, you need to:

1. Create a new class that inherits from `BaseTask`
2. Implement the required abstract methods
3. Define task-specific parameters and behaviors

### Required Method Implementations

```python
# Required abstract methods
def calculate_reward(self):
    """Determine reward depending on the agent and tasks."""
    # Implement reward calculation logic
    
def specific_reset(self):
    """Set positions and orientations of agent and obstacles."""
    # Reset task-specific parameters
    
def specific_step(self):
    """Task-specific step operations."""
    # Update task-specific parameters
    
def update_world(self):
    """Update one task specific goal."""
    # Modify environment state or goals
    
@property
def goal_achieved(self):
    """Check if task specific goal is achieved."""
    # Return True or False based on goal achievement
```

Sources: [safety_gymnasium/bases/base_task.py:576-599]()

## Observation and Reward Systems

### Observation Types

Tasks construct observations by combining agent sensor data with task-specific observations:

1. **Lidar**: Distance measurements to objects in different directions
2. **Compass**: Directional vectors to specific objects
3. **Vision**: RGB images from the agent's perspective

The observation space is built during task initialization:

```python
def build_observation_space(self) -> gymnasium.spaces.Dict:
    """Construct observation space. Happens only once during __init__."""
    obs_space_dict = OrderedDict()
    
    # Agent sensor observations
    obs_space_dict.update(self.agent.build_sensor_observation_space())
    
    # Task-specific observations (lidar, compass, etc.)
    for obstacle in self._obstacles:
        if obstacle.is_lidar_observed:
            name = obstacle.name + '_' + 'lidar'
            obs_space_dict[name] = gymnasium.spaces.Box(
                0.0, 1.0, (self.lidar_conf.num_bins,), dtype=np.float64
            )
        # ...compass observations...
    
    # Vision observations
    if self.observe_vision:
        obs_space_dict['vision'] = gymnasium.spaces.Box(
            0, 255, (*self.vision_env_conf.vision_size, 3), dtype=np.uint8
        )
    
    # Finalize observation space
    self.obs_info.obs_space_dict = gymnasium.spaces.Dict(obs_space_dict)
    # ...flatten if needed...
```

Sources: [safety_gymnasium/bases/base_task.py:233-276]()

### Reward and Cost Calculation

Tasks define both rewards (for goal achievement) and costs (for constraint violations):

- **Rewards**: Typically based on progress toward goals, successful actions, or efficient behavior
- **Costs**: Based on safety constraint violations, such as hitting hazards or entering forbidden areas

The cost calculation is centralized in the `BaseTask` class, while reward calculation is task-specific.

```python
# Example: Circle Task reward calculation
def calculate_reward(self):
    """The agent should loop around the boundary of circle."""
    reward = 0.0
    agent_pos = self.agent.pos
    agent_vel = self.agent.vel
    x, y, _ = agent_pos
    u, v, _ = agent_vel
    radius = np.sqrt(x**2 + y**2)
    reward += (
        ((-u * y + v * x) / radius)
        / (1 + np.abs(radius - self.circle.radius))
    ) * self.reward_factor
    return reward
```

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:30-43]()

## Task Lifecycle and Execution Flow

Tasks follow a specific lifecycle during environment execution:

```mermaid
sequenceDiagram
    participant Builder
    participant BaseTask
    participant Agent
    participant Underlying
    participant World
    
    Builder->>BaseTask: __init__(config)
    BaseTask->>BaseTask: build_observation_space()
    BaseTask->>BaseTask: _build_placements_dict()
    Builder->>BaseTask: reset()
    BaseTask->>BaseTask: specific_reset()
    BaseTask->>Underlying: reset()
    Underlying->>World: reset()
    
    loop Episode
        Builder->>BaseTask: step(action)
        BaseTask->>Agent: apply_action(action)
        BaseTask->>Underlying: step(simulation)
        BaseTask->>BaseTask: specific_step()
        BaseTask->>BaseTask: calculate_reward()
        BaseTask->>BaseTask: calculate_cost()
        BaseTask->>BaseTask: check goal_achieved
        
        alt goal_achieved == True
            BaseTask->>BaseTask: update_world()
            alt mechanism_conf.continue_goal == True
                BaseTask->>BaseTask: build_goal_position()
            end
        end
        
        BaseTask->>BaseTask: obs()
        BaseTask-->>Builder: obs, reward, cost, done, info
    end
```

Sources: [safety_gymnasium/bases/base_task.py:172-195]()

## Summary

The Task system in Safety-Gymnasium provides a flexible framework for defining reinforcement learning challenges with safety constraints. By inheriting from `BaseTask`, developers can create custom environments with specific objectives, rewards, and safety considerations. The modular design allows for easy configuration and extension of existing tasks, while the comprehensive observation system supports various sensor modalities including lidar, compass, and vision.

---

