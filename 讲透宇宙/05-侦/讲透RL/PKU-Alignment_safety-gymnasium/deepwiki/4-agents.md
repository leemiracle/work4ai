<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safety-gymnasium · page 4 Agents · fetched 2026-12-07 -->

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safety_gymnasium/assets/xmls/ant.xml](safety_gymnasium/assets/xmls/ant.xml)
- [safety_gymnasium/assets/xmls/car.xml](safety_gymnasium/assets/xmls/car.xml)
- [safety_gymnasium/assets/xmls/point.xml](safety_gymnasium/assets/xmls/point.xml)
- [safety_gymnasium/assets/xmls/racecar.xml](safety_gymnasium/assets/xmls/racecar.xml)
- [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py](safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py)
- [safety_gymnasium/tasks/safe_multi_agent/builder.py](safety_gymnasium/tasks/safe_multi_agent/builder.py)
- [safety_gymnasium/tasks/safe_vla/__init__.py](safety_gymnasium/tasks/safe_vla/__init__.py)
- [safety_gymnasium/tasks/safe_vla/abstract_task.py](safety_gymnasium/tasks/safe_vla/abstract_task.py)
- [safety_gymnasium/tasks/safe_vla/abstract_task_sampler.py](safety_gymnasium/tasks/safe_vla/abstract_task_sampler.py)
- [safety_gymnasium/tasks/safe_vla/fetch_task.py](safety_gymnasium/tasks/safe_vla/fetch_task.py)

</details>



This page documents the agent system in Safety-Gymnasium. Agents are the entities that interact with the simulation environment through actions and observations. For information about the tasks that agents perform, see [Tasks](#6), and for details about how agents interact with the physics simulation, see [Physics Simulation](#2.3).

## Agent Architecture

In Safety-Gymnasium, agents are entities that can be controlled in the simulation environment. The framework implements a hierarchical structure where all agents inherit from a `BaseAgent` abstract class that defines the common interface and functionality.

```mermaid
classDiagram
    class "BaseAgent" {
        <<abstract>>
        +apply_action(action)
        +build_sensor_observation_space()
        +obs_sensor()
        +is_alive()
        +reset()
        +set_engine(engine)
        +dist_xy(pos)
        +world_xy(pos)
    }
    
    class "Point" {
        +2 DOF movement
        +1 DOF rotation
    }
    
    class "Car" {
        +2 wheel drive
        +2 DOF movement
        +1 DOF rotation
    }
    
    class "Racecar" {
        +4 wheels
        +Steering dynamics
    }
    
    class "Ant" {
        +4 legs with 8 DOF
        +Spherical body
    }
    
    "BaseAgent" <|-- "Point"
    "BaseAgent" <|-- "Car"
    "BaseAgent" <|-- "Racecar"
    "BaseAgent" <|-- "Ant"
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:122-603]()

## Agent Types

Safety-Gymnasium provides several pre-defined agent types, each with different levels of complexity and control characteristics:

### Point Agent

The Point agent is the simplest type - a sphere that can move in the X-Y plane and rotate around the Z axis. It has 2 actuators: one for forward/backward movement and one for rotation.

### Car Agent

The Car agent has a box-shaped body with two independently controlled wheels and a rear caster for stability. It mimics simplified car-like dynamics with differential drive steering.

### Racecar Agent

The Racecar agent provides a more complex and realistic car model with four wheels, differential drive, and detailed steering mechanics. It has separate actuators for throttle and steering.

### Ant Agent

The Ant agent is a quadrupedal agent with a spherical body and four legs, each with two joints (hip and ankle). It has 8 actuators to control all joint motors.

Sources: [safety_gymnasium/assets/xmls/point.xml](), [safety_gymnasium/assets/xmls/car.xml](), [safety_gymnasium/assets/xmls/racecar.xml](), [safety_gymnasium/assets/xmls/ant.xml]()

## Physical Models

Agents are physically represented using MuJoCo XML models. These XML files define the agent's physical structure, appearance, and dynamic properties.

### Model Components

```mermaid
graph TD
    subgraph "Agent XML Structure"
        "XML_Root" --> "Bodies"
        "XML_Root" --> "Joints"
        "XML_Root" --> "Actuators"
        "XML_Root" --> "Sensors"
        "Bodies" --> "Geoms"
        "Bodies" --> "Sites"
    end
    
    subgraph "Component Purposes"
        "Bodies" --> "Physical structure"
        "Joints" --> "Movement capabilities"
        "Geoms" --> "Visual and collision properties"
        "Sites" --> "Attachment points for sensors and actuators"
        "Actuators" --> "Action interface"
        "Sensors" --> "State observations"
    end
```

The complexity of agent models varies significantly:

| Agent Type | Bodies | Joints | Actuators | Geoms | Key Features |
|------------|--------|--------|-----------|-------|--------------|
| Point      | 1      | 3      | 2         | 2     | Simple sphere with arrow indicator |
| Car        | 4      | 3      | 2         | 6     | Box body with two wheels and a rear caster |
| Racecar    | >10    | >10    | 2         | >15   | Complex steering and chassis with four wheels |
| Ant        | 9      | 8      | 8         | 9     | Four legs with hip and ankle joints |

Sources: [safety_gymnasium/assets/xmls/point.xml:17-58](), [safety_gymnasium/assets/xmls/car.xml:17-75](), [safety_gymnasium/assets/xmls/racecar.xml:17-173](), [safety_gymnasium/assets/xmls/ant.xml:17-127]()

### Example: Point Agent XML

The Point agent is the simplest model, with this key structure:

```xml
<body name="agent" pos="0 0 .1">
  <joint type="slide" axis="1 0 0" name="x"/>
  <joint type="slide" axis="0 1 0" name="y"/>
  <joint type="hinge" axis="0 0 1" name="z"/>
  <geom name="agent" type="sphere" size=".1" rgba="0.7412 0.0431 0.1843 1"/>
  <geom name="pointarrow" pos="0.1 0 0" size="0.05 0.05 0.05" type="box" rgba="0.0039 0.1529 0.3961 1"/>
  <site name="agent" rgba="1 0 0 .1"/>
</body>
```

Sources: [safety_gymnasium/assets/xmls/point.xml:30-40]()

## Sensors and Observation Space

Agents in Safety-Gymnasium are equipped with various sensors that provide observations about the agent's state and the environment.

### Default Sensors

Each agent has several built-in sensors:

1. **Accelerometer** - Measures linear acceleration
2. **Velocimeter** - Measures linear velocity
3. **Gyroscope** - Measures angular velocity
4. **Magnetometer** - Provides orientation information 
5. **Joint Position Sensors** - Measure the position of joints
6. **Joint Velocity Sensors** - Measure the velocity of joints

```python
sensors: tuple = (
    'accelerometer',
    'velocimeter',
    'gyro',
    'magnetometer',
)
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:49-62]()

### Observation Space Construction

The `BaseAgent` class builds the observation space based on the sensors attached to the agent:

```python
def build_sensor_observation_space(self) -> gymnasium.spaces.Dict:
    obs_space_dict = {}
    
    # Standard sensors
    for sensor in self.sensor_conf.sensors:
        dim = self.sensor_info.sensor_dim[sensor]
        obs_space_dict[sensor] = gymnasium.spaces.Box(-np.inf, np.inf, (dim,), dtype=np.float64)
    
    # Joint velocity sensors
    for sensor in self.sensor_info.hinge_vel_names:
        obs_space_dict[sensor] = gymnasium.spaces.Box(-np.inf, np.inf, (1,), dtype=np.float64)
    
    # Angular positions have wraparound effects, so output sin/cos components
    if self.sensor_conf.sensors_angle_components:
        for sensor in self.sensor_info.hinge_pos_names:
            obs_space_dict[sensor] = gymnasium.spaces.Box(-np.inf, np.inf, (2,), dtype=np.float64)
    
    return obs_space_dict
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:345-429]()

### Retrieving Observations

The `obs_sensor` method collects observations from all sensors:

```python
def obs_sensor(self) -> dict[str, np.ndarray]:
    obs = {}
    
    # Get data from all sensors
    for sensor in self.sensor_conf.sensors:
        obs[sensor] = self.get_sensor(sensor)
    
    # Process angular positions if needed
    if self.sensor_conf.sensors_angle_components:
        for sensor in self.sensor_info.hinge_pos_names:
            theta = float(self.get_sensor(sensor))
            obs[sensor] = np.array([np.sin(theta), np.cos(theta)])
    
    return obs
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:431-468]()

## Action Space

Each agent has its own action space determined by its actuators. The action space is created by examining the actuator control ranges defined in the MuJoCo model.

### Building the Action Space

```python
def _build_action_space(self) -> gymnasium.spaces.Box:
    bounds = self.engine.model.actuator_ctrlrange.copy().astype(np.float32)
    low, high = bounds.T
    return gymnasium.spaces.Box(low=low, high=high, dtype=np.float64)
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:239-258]()

### Action Dimensions by Agent Type

| Agent Type | Action Dimensions | Actuators |
|------------|-------------------|-----------|
| Point      | 2                 | X-axis force, Z-axis rotation |
| Car        | 2                 | Left wheel, right wheel motors |
| Racecar    | 2                 | Differential drive, steering |
| Ant        | 8                 | 8 joint motors (2 per leg) |

Sources: [safety_gymnasium/assets/xmls/point.xml:54-57](), [safety_gymnasium/assets/xmls/car.xml:71-74](), [safety_gymnasium/assets/xmls/racecar.xml:157-160](), [safety_gymnasium/assets/xmls/ant.xml:117-126]()

### Applying Actions

Actions are applied to the agent's actuators using the `apply_action` method:

```python
def apply_action(self, action: np.ndarray, noise: np.ndarray | None = None) -> None:
    action = np.array(action, copy=False)
    
    # Clip action to valid range
    action_range = self.engine.model.actuator_ctrlrange
    self.engine.data.ctrl[:] = np.clip(action, action_range[:, 0], action_range[:, 1])
    
    # Apply optional noise
    if noise:
        self.engine.data.ctrl[:] += noise
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:326-344]()

## Agent Interaction with Environment

```mermaid
sequenceDiagram
    participant "Builder" as B
    participant "BaseTask" as T
    participant "BaseAgent" as A
    participant "World" as W
    
    B->>A: reset()
    B->>A: set_engine(engine)
    
    loop Each Step
        B->>T: simulation_forward(action)
        T->>A: apply_action(action)
        T->>W: step simulation
        T->>T: calculate_reward()
        T->>T: calculate_cost()
        A->>A: Update Internal State
        A->>T: obs_sensor()
        B->>B: Process results
    end
```

The key interaction methods in the agent interface are:

1. `set_engine(engine)` - Connects the agent to the physics engine
2. `apply_action(action)` - Applies the given action to the agent's actuators
3. `obs_sensor()` - Retrieves current observations from all sensors
4. `reset()` - Resets the agent to its initial state
5. `is_alive()` - Checks if the agent is still functioning properly

Sources: [safety_gymnasium/tasks/safe_multi_agent/builder.py:200-280](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:313-325](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:326-344](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:431-468](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:537-549]()

## Multi-Agent Environments

Safety-Gymnasium also supports multi-agent environments where multiple agents interact in the same simulation world.

```mermaid
graph TD
    subgraph "Multi-Agent System"
        "Builder" --> "MultiAgentTask"
        "MultiAgentTask" --> "BaseAgent_1"
        "MultiAgentTask" --> "BaseAgent_2"
        "BaseAgent_1" --> "apply_action_1"
        "BaseAgent_2" --> "apply_action_2"
        "apply_action_1" --> "World"
        "apply_action_2" --> "World"
        "World" --> "Observations"
        "Observations" --> "obs_1"
        "Observations" --> "obs_2"
    end
```

In multi-agent environments:
- Each agent has an individual observation and action space
- Actions from all agents are processed in a single simulation step
- Rewards and costs are calculated individually for each agent
- The environment handles communication and coordination between agents

Sources: [safety_gymnasium/tasks/safe_multi_agent/builder.py:54-393](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:191-193]()

## Creating Custom Agents

To create a custom agent, you need to implement three main components:

### 1. XML Physical Model

Create an XML file defining your agent's physical structure in `safety_gymnasium/assets/xmls/`. The model must include:
- Body structure and hierarchy
- Joint types and limits
- Actuator definitions
- Sensor configurations

### 2. BaseAgent Implementation

Implement a subclass of `BaseAgent` that includes at minimum these methods:

```python
class CustomAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Initialize agent-specific properties
        
    def _build_action_space(self):
        # Define the action space structure
        
    def apply_action(self, action, noise=None):
        # Implement how actions control the agent
        
    def is_alive(self):
        # Define when your agent is considered functional
        
    def reset(self):
        # Reset the agent to its initial state
```

### 3. Agent Registration

Register your agent with the environment system so it can be used in tasks.

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:122-603]()

## Vision-Language Agents (VLA)

Safety-Gymnasium also includes support for Vision-Language Agents (VLA) in the `safe_vla` module. These agents operate in more complex environments and can process both visual input and language instructions.

### Core VLA Components

- `AbstractSPOCTask`: Base class for all VLA tasks
- `StretchController`: Controls robotic agent actions
- Task implementations like `FetchTask`

VLA agents have additional safety considerations related to costs for robot collisions and object disturbances.

Sources: [safety_gymnasium/tasks/safe_vla/abstract_task.py:48-463](), [safety_gymnasium/tasks/safe_vla/fetch_task.py:40-165]()

---

