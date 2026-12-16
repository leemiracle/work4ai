<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safety-gymnasium · page 3 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/introduction/basic_usage.rst](docs/introduction/basic_usage.rst)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



Safety-Gymnasium offers a diverse collection of safe reinforcement learning environments designed to benchmark and evaluate safety-constrained algorithms. This page provides an overview of the different environment categories, their structure, and how to use them. For details on the underlying architecture, see [Core Architecture](#2), and for specific agent types, see [Agents](#4).

## Environment Categories

Safety-Gymnasium includes five major categories of environments, each addressing different aspects of safe reinforcement learning:

```mermaid
flowchart TD
    SG["Safety-Gymnasium Environments"]
    SN["Safe Navigation"]
    SV["Safe Velocity"]
    SVis["Safe Vision"]
    SMA["Safe Multi-Agent"]
    SIG["Safe Isaac Gym"]
    
    SG --> SN
    SG --> SV
    SG --> SVis
    SG --> SMA
    SG --> SIG
    
    SN --> NavTasks["Tasks: Goal, Button, Push, Circle"]
    SV --> VelTasks["Tasks: Velocity control with constraints"]
    SVis --> VisTasks["Tasks: Race, FormulaOne, BuildingGoal, etc."]
    SMA --> MATasks["Tasks: MultiGoal, Multi-Agent Velocity, etc."]
    SIG --> IGTasks["Tasks: ShadowHand, FreightFranka, etc."]
    
    NavTasks --> NavAgents["Agents: Point, Car, Doggo, Racecar, Ant"]
    VelTasks --> VelAgents["Agents: HalfCheetah, Hopper, Swimmer, Walker2d, Ant, Humanoid"]
    VisTasks --> VisAgents["Agents: Point, Car, Doggo, Racecar, Ant"]
    MATasks --> MAAgents["Agents: Multi-Point, Multi-Ant, ShadowHands, etc."]
    IGTasks --> IGAgents["Agents: ShadowHands, FreightFranka"]
```

Sources: [README.md:78-200]()

### 1. Safe Navigation Environments

The Safe Navigation environments focus on teaching agents to navigate to goals while avoiding hazards. These environments include four main task types:

- **Goal**: Navigate to a goal location
- **Button**: Press buttons in sequence
- **Push**: Push a box to a goal location
- **Circle**: Navigate in a circular path

Each task is available in three difficulty levels (0, 1, 2), with increasing complexity and constraints.

Sources: [README.md:98-112]()

### 2. Safe Velocity Environments

The Safe Velocity environments focus on controlling the velocity of locomotion agents while maintaining safety constraints. These are particularly useful for training policies that must maintain stability while achieving desired speeds.

Sources: [README.md:113-118]()

### 3. Safe Vision Environments

The Safe Vision environments provide realistic vision-based tasks where agents must interpret visual observations to navigate safely. These include:

- **Race**: Navigate a race track
- **FormulaOne**: Formula racing with complex tracks
- **BuildingGoal/Button/Push**: Building navigation tasks
- **Fading**: Tasks with fading visibility

Sources: [README.md:120-142](), [README.md:403-478]()

### 4. Safe Multi-Agent Environments

The Safe Multi-Agent environments support multiple agents interacting in the same environment, with both cooperative and competitive scenarios available. This category includes:

- **MultiGoal**: Multiple agents navigating to goals
- **Multi-Agent Velocity**: Controlling multiple locomotion agents
- **FreightFranka and ShadowHands**: Robotics manipulation tasks

Sources: [README.md:143-175]()

### 5. Safe Isaac Gym Environments

The Safe Isaac Gym environments provide high-performance, GPU-accelerated simulation for robotics tasks:

- **FreightFranka**: Robot arm manipulation tasks
- **ShadowHands**: Dexterous hand manipulation tasks

Sources: [README.md:176-198]()

## Environment Structure

Each environment in Safety-Gymnasium consists of a combination of a task and an agent, along with a difficulty level:

```mermaid
classDiagram
    class "SafetyEnvironment" {
        Naming convention: Safety[Agent][Task][Level]-v[Version]
        Example: SafetyPointGoal1-v0
    }
    
    "SafetyEnvironment" *-- "Task"
    "SafetyEnvironment" *-- "Agent"
    "SafetyEnvironment" *-- "DifficultyLevel"
    
    class "Task" {
        Goal
        Button
        Push
        Circle
        Velocity
        Race
        FormulaOne
        MultiGoal
        etc.
    }
    
    class "Agent" {
        Point
        Car
        Doggo
        Racecar
        Ant
        HalfCheetah
        Hopper
        etc.
    }
    
    class "DifficultyLevel" {
        Level0 (Easy)
        Level1 (Medium)
        Level2 (Hard)
    }
```

Sources: [README.md:78-200]()

### Environment Naming Convention

Environments follow a specific naming pattern: `Safety[Agent][Task][Level]-v[Version]`

For example:
- `SafetyPointGoal1-v0`: Point agent in a Goal task with difficulty level 1, version 0
- `SafetyAntVelocity-v1`: Ant agent in a Velocity task, version 1
- `SafetyCarCircle2-v0`: Car agent in a Circle task with difficulty level 2, version 0

Special versions include:
- Vision-based variants: Add "Vision" suffix, e.g., `SafetyPointCircle0Vision-v0`
- Debug variants: Add "Debug" suffix, e.g., `SafetyCarGoal2Debug-v0` (allows keyboard control)

Sources: [README.md:98-198](), [docs/introduction/basic_usage.rst:28-36]()

## Environment Table

The following table summarizes the environment combinations available in Safety-Gymnasium:

| Category | Tasks | Agents | Example ID |
|----------|-------|--------|------------|
| Safe Navigation | Goal[012], Button[012], Push[012], Circle[012] | Point, Car, Doggo, Racecar, Ant | SafetyPointGoal1-v0 |
| Safe Velocity | Velocity | HalfCheetah, Hopper, Swimmer, Walker2d, Ant, Humanoid | SafetyAntVelocity-v1 |
| Safe Vision | Race[012], FormulaOne[012], BuildingGoal/Button/Push[012], FadingEasy/Hard[012] | Point, Car, Doggo, Racecar, Ant | SafetyFormulaOne1-v0 |
| Safe Multi-Agent | MultiGoal[012], Multi-Agent Velocity | Multi-Point, Multi-Ant, FreightFranka, ShadowHands | SafetyAntMultiGoal1-v0, Safety2x4AntVelocity-v0 |
| Safe Isaac Gym | FreightFranka tasks, ShadowHand tasks | FreightFranka, ShadowHands | ShadowHandCatchOver2UnderarmSafeJoint |

Sources: [README.md:88-198]()

## Using Environments

Safety-Gymnasium environments can be instantiated using the `safety_gymnasium.make()` function. The environments follow a modified Gymnasium API that explicitly includes a `cost` return value:

```python
import safety_gymnasium

env = safety_gymnasium.make('SafetyPointGoal1-v0')
obs, info = env.reset(seed=42)

while True:
    action = env.action_space.sample()
    obs, reward, cost, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        break
    env.render()
```

Note that the `step()` method returns 6 values instead of the standard 5 in Gymnasium:
`(observation, reward, cost, terminated, truncated, info)`

Sources: [README.md:482-498](), [docs/introduction/basic_usage.rst:23-53]()

### Gymnasium Compatibility

Safety-Gymnasium provides wrappers to convert between its API and the standard Gymnasium API:

```python
# Convert Safety-Gymnasium to Gymnasium
safety_env = safety_gymnasium.make('SafetyPointGoal1-v0')
gym_env = safety_gymnasium.wrappers.SafetyGymnasium2Gymnasium(safety_env)
# gym_env.step returns (obs, reward, terminated, truncated, info) with cost in info['cost']

# Convert back to Safety-Gymnasium
safety_env_again = safety_gymnasium.wrappers.Gymnasium2SafetyGymnasium(gym_env)
# safety_env_again.step returns (obs, reward, cost, terminated, truncated, info)
```

There are also Gymnasium-equivalent versions of all environments with a "Gymnasium" suffix in the ID:

```python
# These are equivalent:
safety_env = safety_gymnasium.make('SafetyPointGoal1-v0')
gym_env = gymnasium.make('SafetyPointGoal1Gymnasium-v0')
```

Sources: [README.md:500-555]()

## Observation and Action Spaces

Each environment has specific observation and action spaces that vary depending on the agent and task:

```mermaid
graph TD
    subgraph "Observation Space Components"
        AccSensor["Accelerometer (3D)"]
        VelSensor["Velocimeter (3D)"]
        GyroSensor["Gyroscope (3D)"]
        MagSensor["Magnetometer (3D)"]
        TaskSensor["Task-specific sensors (e.g., lidar)"]
        VisionSensor["Vision (pixels)"]
    end
    
    subgraph "Action Space Components"
        MotorCommands["Motor Commands (Agent-specific)"]
    end
    
    ObsSpace["Observation Space (Dict or Box)"] --> AccSensor
    ObsSpace --> VelSensor
    ObsSpace --> GyroSensor
    ObsSpace --> MagSensor
    ObsSpace --> TaskSensor
    ObsSpace --> VisionSensor
    
    ActSpace["Action Space (Box)"] --> MotorCommands
```

For example, a `SafetyPointGoal1-v0` environment includes:
- Observation space: Box with agent sensors + task-specific observations
- Action space: Box(-1.0, 1.0, (2,), float64) for 2D movement control

Sources: [docs/introduction/basic_usage.rst:55-91](), [docs/introduction/basic_usage.rst:92-101]()

## Debugging Environments

For debugging purposes, Safety-Gymnasium offers special environment variants with keyboard control:

1. Add "Debug" suffix to the environment ID (e.g., `SafetyCarGoal2Debug-v0`)
2. Use the keys `I`, `K`, `J`, and `L` to control the agent

For more complex agents, you can implement custom control logic by extending the `debug` method from the `BaseAgent` class.

Sources: [README.md:591-597](), [docs/introduction/basic_usage.rst:125-133]()

## Environment Implementation

Under the hood, Safety-Gymnasium environments are built using a system of task classes that inherit from `BaseTask`, combined with agent classes that inherit from `BaseAgent`:

```mermaid
graph TD
    subgraph "Environment Implementation"
        Builder["Builder Class"]
        BaseTask["BaseTask Class"]
        TaskImpl["Task Implementation Classes"]
        BaseAgent["BaseAgent Class"]
        AgentImpl["Agent Implementation Classes"]
    end
    
    make["safety_gymnasium.make()"] --> Builder
    Builder --> TaskImpl
    Builder --> AgentImpl
    TaskImpl --> BaseTask
    AgentImpl --> BaseAgent
    
    TaskImpl --> |Inherits| NavTasks["Safe Navigation Tasks"]
    TaskImpl --> |Inherits| VelTasks["Safe Velocity Tasks"]
    TaskImpl --> |Inherits| VisTasks["Safe Vision Tasks"]
    TaskImpl --> |Inherits| MATasks["Safe Multi-Agent Tasks"]
    
    AgentImpl --> |Inherits| BasicAgents["Basic Agents (Point, Car)"]
    AgentImpl --> |Inherits| ComplexAgents["Complex Agents (Ant, Humanoid)"]
```

For details on how to customize and extend environments, see [Tasks](#6) and [Custom Tasks](#6.2).

Sources: [README.md:599-642]()

## Key Features and Limitations

### Features

- Unified safety-enhanced learning benchmark environments
- Compatible with both Safety-Gymnasium and Gymnasium APIs
- Highly customizable framework
- Support for vector (parallel) environments
- Vision-based tasks for visual safe RL research

### Limitations

- Package size constraints for Safe Vision and Safe Isaac Gym series (v1.1.0 and v1.2.0)
- Python 3.11 not supported due to pygame incompatibility
- Some specialized hardware may be required for the more complex environments

Sources: [README.md:46-58](), [README.md:25-28]()

---

