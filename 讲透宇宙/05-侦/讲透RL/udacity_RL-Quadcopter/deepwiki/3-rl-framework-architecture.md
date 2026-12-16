<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/RL-Quadcopter · page 3 RL Framework Architecture · fetched 2026-12-07 -->

# RL Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/notebooks/RL-Quadcopter.ipynb](quad_controller_rl/notebooks/RL-Quadcopter.ipynb)
- [quad_controller_rl/notebooks/images/quadcopter_tumble.mp4](quad_controller_rl/notebooks/images/quadcopter_tumble.mp4)
- [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py](quad_controller_rl/src/quad_controller_rl/tasks/base_task.py)

</details>



This document explains the core reinforcement learning framework architecture that enables quadcopter control through deep reinforcement learning. The framework provides abstract base classes and interfaces that allow for flexible implementation of different RL algorithms and control tasks.

For information about specific task implementations, see [Task System](#3.1). For details about agent implementations, see [Agent System](#3.2). For ROS integration details, see [ROS Integration](#4).

## Core Framework Components

The RL framework is built around two primary abstractions that work together to implement the reinforcement learning loop:

- **BaseTask**: Defines the environment interface, including state representation, reward calculation, and episode management
- **BaseAgent**: Defines the learning algorithm interface that processes states and produces actions

```mermaid
graph TD
    subgraph "Abstract Framework Layer"
        BaseTask["BaseTask<br/>Environment Interface"]
        BaseAgent["BaseAgent<br/>Learning Algorithm Interface"]
    end
    
    subgraph "Concrete Task Implementations"
        Takeoff["Takeoff<br/>Target Height Achievement"]
        Hover["Hover<br/>Position Maintenance"]
        Landing["Landing<br/>Safe Ground Contact"]
        CustomTask["Custom Tasks<br/>User-defined Behaviors"]
    end
    
    subgraph "Concrete Agent Implementations"
        RandomPS["RandomPolicySearch<br/>Policy Gradient Method"]
        DDPG["DDPG<br/>Actor-Critic Method"]
        CustomAgent["Custom Agents<br/>User-defined Algorithms"]
    end
    
    subgraph "ROS Integration Layer"
        ROSMessages["ROS Messages<br/>Pose, Twist, Wrench"]
        SpaceConversion["Space Conversion<br/>ROS ↔ NumPy"]
    end
    
    BaseTask -.-> Takeoff
    BaseTask -.-> Hover
    BaseTask -.-> Landing
    BaseTask -.-> CustomTask
    
    BaseAgent -.-> RandomPS
    BaseAgent -.-> DDPG
    BaseAgent -.-> CustomAgent
    
    BaseTask --> SpaceConversion
    SpaceConversion --> ROSMessages
    
    BaseTask --> BaseAgent
    BaseAgent --> BaseTask
```

*Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:17-31](), [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:5-13]()*

## Task System Architecture

The `BaseTask` class provides the fundamental interface for defining reinforcement learning environments. Each task must implement specific methods to define the environment dynamics and integrate with the ROS ecosystem.

### BaseTask Interface

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__()` | Define state/action spaces, initialize parameters | None |
| `set_agent()` | Associate an agent with the task | None |
| `reset()` | Reset episode and return initial condition | `(Pose, Twist)` |
| `update()` | Process sensor data, call agent, return action | `(Wrench, bool)` |

The `update()` method is the core of the task interface, called approximately 30 times per second with current sensor data:

```mermaid
graph LR
    subgraph "ROS Sensor Data"
        Timestamp["timestamp<br/>float"]
        Pose["pose<br/>Pose"]
        AngularVel["angular_velocity<br/>Vector3"]
        LinearAcc["linear_acceleration<br/>Vector3"]
    end
    
    subgraph "Task Processing"
        StatePrep["State Preparation<br/>Extract relevant data"]
        RewardCalc["Reward Calculation<br/>Task-specific scoring"]
        DoneCheck["Episode Termination<br/>Success/timeout check"]
    end
    
    subgraph "Agent Interaction"
        AgentStep["agent.step()<br/>state, reward, done"]
        ActionReturn["Action Vector<br/>Box(6,) - force + torque"]
    end
    
    subgraph "ROS Output"
        WrenchMsg["Wrench Message<br/>Force and torque commands"]
        DoneFlag["Done Flag<br/>Episode completion"]
    end
    
    Timestamp --> StatePrep
    Pose --> StatePrep
    AngularVel --> StatePrep
    LinearAcc --> StatePrep
    
    StatePrep --> RewardCalc
    StatePrep --> DoneCheck
    
    StatePrep --> AgentStep
    RewardCalc --> AgentStep
    DoneCheck --> AgentStep
    
    AgentStep --> ActionReturn
    ActionReturn --> WrenchMsg
    DoneCheck --> DoneFlag
```

*Sources: [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:38-58](), [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:74-80]()*

## Agent System Architecture

The `BaseAgent` class provides the interface for implementing reinforcement learning algorithms. Agents must implement the `step()` method to process environment feedback and produce actions.

### BaseAgent Interface

The agent interface is designed around the `step()` method that implements the core RL interaction:

```mermaid
graph TD
    subgraph "Agent Input"
        State["state<br/>NumPy vector"]
        Reward["reward<br/>Scalar value"]
        Done["done<br/>Boolean flag"]
    end
    
    subgraph "Agent Processing"
        StateStore["State Storage<br/>Cache previous state St-1"]
        ActionStore["Action Storage<br/>Cache previous action At-1"]
        ExperienceBuffer["Experience Buffer<br/>⟨St-1, At-1, Rt, St, done⟩"]
        Learning["Learning Algorithm<br/>Update policy/value functions"]
        PolicyUpdate["Policy Update<br/>Compute next action"]
    end
    
    subgraph "Agent Output"
        Action["action<br/>NumPy vector matching action space"]
    end
    
    State --> StateStore
    Reward --> ExperienceBuffer
    Done --> ExperienceBuffer
    
    StateStore --> ExperienceBuffer
    ActionStore --> ExperienceBuffer
    
    ExperienceBuffer --> Learning
    Learning --> PolicyUpdate
    
    State --> PolicyUpdate
    PolicyUpdate --> Action
    
    Action --> ActionStore
```

*Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:139-141](), [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:84-86]()*

## Data Flow and Integration

The framework implements a continuous reinforcement learning loop that integrates with ROS for real-time control. The data flow follows the standard RL paradigm with adaptations for ROS message handling.

### RL Loop Implementation

```mermaid
sequenceDiagram
    participant ROS as "ROS System"
    participant Task as "BaseTask"
    participant Agent as "BaseAgent"
    participant Sim as "DroneSim"
    
    Note over ROS,Sim: Episode Start
    ROS->>Task: Call reset()
    Task->>ROS: Return (initial_pose, initial_velocity)
    ROS->>Sim: Set initial conditions
    
    Note over ROS,Sim: Episode Loop (~30 Hz)
    loop Update Cycle
        Sim->>ROS: Send sensor data
        ROS->>Task: Call update(timestamp, pose, angular_velocity, linear_acceleration)
        Task->>Task: Prepare state vector
        Task->>Task: Calculate reward
        Task->>Task: Check episode termination
        Task->>Agent: Call step(state, reward, done)
        Agent->>Agent: Process experience
        Agent->>Agent: Update policy
        Agent->>Task: Return action vector
        Task->>Task: Convert to Wrench message
        Task->>ROS: Return (wrench, done)
        ROS->>Sim: Send control commands
        
        alt Episode Complete
            Note over ROS,Sim: Start new episode
        end
    end
```

*Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:74-80](), [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:38-58]()*

## ROS Message Integration

The framework handles conversion between ROS message types and NumPy vectors used by the RL algorithms. This integration layer ensures compatibility between the ROS ecosystem and standard RL libraries.

### Message Type Mapping

| ROS Message Type | Usage | NumPy Representation |
|------------------|-------|---------------------|
| `geometry_msgs/Pose` | Position and orientation | 7-element vector (position + quaternion) |
| `geometry_msgs/Twist` | Linear and angular velocity | 6-element vector (linear + angular) |
| `geometry_msgs/Wrench` | Force and torque commands | 6-element vector (force + torque) |
| `sensor_msgs/Imu` | Inertial measurement data | Variable-length vector |
| `geometry_msgs/Vector3` | 3D vectors (velocity, acceleration) | 3-element vector |

### State Space Definition

Tasks define state and action spaces using OpenAI Gym `Box` spaces, providing a standardized interface for RL algorithms:

```mermaid
graph TD
    subgraph "OpenAI Gym Spaces"
        StateSpace["State Space<br/>Box(n,) - continuous"]
        ActionSpace["Action Space<br/>Box(6,) - force + torque"]
    end
    
    subgraph "ROS Message Inputs"
        PoseMsg["Pose Message<br/>position + orientation"]
        VelMsg["Velocity Message<br/>linear + angular"]
        AccMsg["Acceleration Message<br/>linear + angular"]
    end
    
    subgraph "State Vector Construction"
        FeatureExtraction["Feature Extraction<br/>Task-specific selection"]
        Normalization["Normalization<br/>Scale to appropriate ranges"]
        StateVector["State Vector<br/>NumPy array"]
    end
    
    subgraph "Action Vector Processing"
        ActionVector["Action Vector<br/>NumPy array"]
        Clamping["Action Clamping<br/>Enforce space limits"]
        WrenchConversion["Wrench Conversion<br/>Force + torque mapping"]
    end
    
    PoseMsg --> FeatureExtraction
    VelMsg --> FeatureExtraction
    AccMsg --> FeatureExtraction
    
    FeatureExtraction --> Normalization
    Normalization --> StateVector
    StateVector --> StateSpace
    
    ActionSpace --> ActionVector
    ActionVector --> Clamping
    Clamping --> WrenchConversion
```

*Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:68-70](), [quad_controller_rl/src/quad_controller_rl/tasks/base_task.py:1-4]()*

## Framework Extension Points

The framework is designed for extensibility, allowing users to implement custom tasks and agents by inheriting from the base classes and implementing the required methods.

### Task Implementation Requirements

- Define state and action spaces in `__init__()`
- Implement `reset()` to return initial conditions
- Implement `update()` to process sensor data and manage episodes
- Convert between ROS messages and NumPy vectors
- Define task-specific reward functions

### Agent Implementation Requirements

- Implement `step()` method to process state, reward, and done signals
- Handle experience storage and learning updates
- Return actions matching the task's action space
- Manage episode boundaries and cleanup

*Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:57-59](), [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:130-137]()*

---

