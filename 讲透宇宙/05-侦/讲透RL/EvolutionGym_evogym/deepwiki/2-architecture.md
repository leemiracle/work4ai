<!-- source: DeepWiki mcp.deepwiki.com · repo EvolutionGym/evogym · page 2 Architecture · fetched 2026-12-07 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evogym/simulator/SimulatorCPP/Environment.cpp](evogym/simulator/SimulatorCPP/Environment.cpp)
- [evogym/simulator/SimulatorCPP/Environment.h](evogym/simulator/SimulatorCPP/Environment.h)
- [evogym/simulator/SimulatorCPP/Interface.h](evogym/simulator/SimulatorCPP/Interface.h)
- [evogym/simulator/SimulatorCPP/Sim.cpp](evogym/simulator/SimulatorCPP/Sim.cpp)
- [evogym/simulator/SimulatorCPP/Sim.h](evogym/simulator/SimulatorCPP/Sim.h)
- [images/teaser-low-res.gif](images/teaser-low-res.gif)

</details>



This page provides an overview of Evolution Gym's architecture, explaining the system's major components and how they interact. The architecture is designed to provide a high-performance soft-body physics simulator (written in C++) with an intuitive Python interface for creating, simulating, and visualizing soft robots.

For details about specific core components, see [Core Components](#2.1). For information about the C++ simulator implementation, see [C++ Simulator](#2.2).

## System Layers

Evolution Gym is organized into a layered architecture that separates concerns between the user interface, the Python API, and the C++ simulation backend:

```mermaid
graph BT
    subgraph "User Layer"
        UserCode["User Code"]
        Examples["Example Scripts"]
        Tutorials["Tutorials"]
        OptScripts["Optimization Scripts"]
    end
    
    subgraph "Python API Layer"
        EvoWorldPy["EvoWorld"]
        EvoSimPy["EvoSim"]
        EvoViewerPy["EvoViewer"]
        EnvClasses["Environment Classes"]
    end
    
    subgraph "Python-C++ Binding Layer"
        PyBindings["simulator_cpp Module"]
    end
    
    subgraph "C++ Simulation Layer"
        SimCPP["Sim Class"]
        EnvironmentCPP["Environment Class"]
        PhysicsEngineCPP["PhysicsEngine Class"]
        ObjectsCPP["Simulation Objects"]
    end
    
    UserCode --> EvoWorldPy & EvoSimPy & EvoViewerPy & EnvClasses
    Examples --> EvoWorldPy & EvoSimPy & EvoViewerPy & EnvClasses
    Tutorials --> EvoWorldPy & EvoSimPy & EvoViewerPy & EnvClasses
    OptScripts --> EvoWorldPy & EvoSimPy & EvoViewerPy & EnvClasses
    
    EvoWorldPy & EvoSimPy & EvoViewerPy --> PyBindings
    
    PyBindings --> SimCPP
    
    SimCPP --> EnvironmentCPP
    EnvironmentCPP --> PhysicsEngineCPP
    EnvironmentCPP --> ObjectsCPP
```

Sources: [README.md:6-12](), [evogym/simulator/SimulatorCPP/Sim.h:1-61]()

## High-Level Component Architecture

The core components of Evolution Gym and their relationships are shown in the following diagram:

```mermaid
graph TD
    subgraph "Python API Components"
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
        EvoViewer["EvoViewer"]
        Environments["Gym Environments"]
    end
    
    subgraph "C++ Simulator Components"
        Sim["Sim Class"]
        Environment["Environment Class"]
        PhysicsEngine["PhysicsEngine Class"]
        Objects["SimObjects"]
        Camera["Camera"]
        Interface["Interface"]
    end
    
    EvoWorld --> |"creates/loads worlds"| Sim
    EvoSim --> |"steps simulation"| Sim
    EvoViewer --> |"renders simulation"| Interface
    Environments --> |"uses"| EvoWorld & EvoSim
    
    Sim --> |"manages"| Environment
    Sim --> |"creates objects"| Objects
    Environment --> |"simulates physics"| PhysicsEngine
    Environment --> |"contains"| Objects
    Interface --> |"references"| Sim
    Interface --> |"uses"| Camera
```

Sources: [evogym/simulator/SimulatorCPP/Sim.h:12-32](), [evogym/simulator/SimulatorCPP/Environment.h:26-116](), [evogym/simulator/SimulatorCPP/Interface.h:23-76]()

## Key Class Relationships

The diagram below shows the key class relationships in the C++ simulator:

```mermaid
classDiagram
    class Sim {
        +Environment environment
        +ObjectCreator creator
        +int sim_time
        +bool is_rendering_enabled
        +init(int x, int y)
        +step()
        +set_action(string robot_name, MatrixXd action)
        +read_robot_from_file()
        +read_object_from_file()
    }
    
    class Environment {
        +PhysicsEngine physics_handler
        +vector~SimObject*~ objects
        +map~string, int~ object_name_to_index
        +Matrix~double, 2, Dynamic~ points_pos
        +vector~Edge~ edges
        +init()
        +step()
        +set_robot_action()
        +create_points()
        +create_edges()
    }
    
    class PhysicsEngine {
        +resolve_collisions()
        +update_actuators()
        +step_rk4(double dt)
        +resolve_edge_constraints()
        +update_true_vel()
    }
    
    class SimObject {
        +bool is_robot
        +int min_point_index
        +int max_point_index
    }
    
    class Robot {
        +init()
        +get_actuator(int index)
        +get_actuator_indicies()
    }
    
    class Interface {
        +render(Camera camera)
        +show_debug_window()
        +hide_debug_window()
    }
    
    Sim *-- Environment : contains
    Sim -- Interface : renders through
    Environment *-- PhysicsEngine : uses
    Environment o-- "many" SimObject : contains
    SimObject <|-- Robot : extends
    Interface -- Camera : uses
```

Sources: [evogym/simulator/SimulatorCPP/Sim.cpp:8-180](), [evogym/simulator/SimulatorCPP/Environment.cpp:7-452]()

## Simulation Data Flow

The following diagram illustrates the data flow during a simulation step:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant EvoEnv as "EvoGym Environment"
    participant EvoSim as "EvoSim"
    participant PyBind as "simulator_cpp Module"
    participant SimCPP as "Sim Class (C++)"
    participant EnvCPP as "Environment Class (C++)"
    participant Physics as "PhysicsEngine"
    
    User->>EvoEnv: step(action)
    EvoEnv->>EvoSim: step(action)
    EvoSim->>PyBind: set_action(robot_name, action)
    PyBind->>SimCPP: set_action(robot_name, action)
    SimCPP->>EnvCPP: set_robot_action(robot_name, action)
    
    EvoSim->>PyBind: step()
    PyBind->>SimCPP: step()
    
    loop physics_updates_per_step times
        SimCPP->>EnvCPP: step()
        EnvCPP->>Physics: resolve_collisions()
        EnvCPP->>Physics: update_actuators()
        EnvCPP->>Physics: step_rk4(dt)
        EnvCPP->>Physics: resolve_edge_constraints()
        EnvCPP->>Physics: update_true_vel(dt)
    end
    
    SimCPP->>EnvCPP: save_snapshot(sim_time)
    SimCPP-->>PyBind: Return result
    PyBind-->>EvoSim: Return result
    EvoSim-->>EvoEnv: Return new state
    EvoEnv-->>User: Return observation, reward, done, truncated, info
```

Sources: [evogym/simulator/SimulatorCPP/Sim.cpp:105-115](), [evogym/simulator/SimulatorCPP/Environment.cpp:166-202]()

## Physical Model

Evolution Gym uses a mass-spring model for soft body simulation. The physical representation consists of:

```mermaid
graph LR
    subgraph "Physical Model"
        Points["Points (mass points)"]
        Edges["Edges (springs)"]
        Objects["SimObjects (collections of points and edges)"]
        Robots["Robots (SimObjects with actuators)"]
    end
    
    Points --> Edges
    Points & Edges --> Objects
    Objects --> Robots
```

Each point has:
- Position (2D vector)
- Velocity (2D vector)
- Mass
- Fixed status (boolean)

Each edge has:
- Two endpoints (point indices)
- Rest length
- Spring constant
- Actuation parameters (for robot actuators)

Sources: [evogym/simulator/SimulatorCPP/Environment.h:30-50]()

## Simulation Storage and History

Evolution Gym maintains simulation history through snapshots:

```mermaid
graph TD
    subgraph "Simulation History"
        Snapshots["Snapshots (indexed by sim_time)"]
        PointsPos["Points Positions"]
        PointsVel["Points Velocities"]
    end
    
    Environment["Environment"] --> |"save_snapshot()"| Snapshots
    Snapshots --> PointsPos
    Snapshots --> PointsVel
    
    Environment --> |"revert_to_snapshot()"| Snapshots
```

This allows the simulation to revert to previous states, which is useful for optimization algorithms that need to evaluate different designs or control policies from the same starting point.

Sources: [evogym/simulator/SimulatorCPP/Environment.h:63-64](), [evogym/simulator/SimulatorCPP/Environment.cpp:239-263]()

## Summary

Evolution Gym's architecture is designed to provide:

1. **Efficiency**: The physics simulation is implemented in C++ for performance.
2. **Usability**: A Python API provides a user-friendly interface.
3. **Compatibility**: The system follows the OpenAI Gym interface for reinforcement learning.
4. **Flexibility**: The architecture supports different optimization algorithms and rendering options.
5. **Modularity**: Clear separation between world definition, simulation, and visualization.

This architecture enables Evolution Gym to serve as a platform for co-optimizing the design and control of soft robots, supporting a variety of research and development approaches.

Sources: [README.md:6-12]()

---

