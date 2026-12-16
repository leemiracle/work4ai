<!-- source: DeepWiki mcp.deepwiki.com · repo gazebosim/gz-sim · page 7 System Plugins · fetched 2026-11-19 -->

# System Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/worlds/lift_drag_battery.sdf](examples/worlds/lift_drag_battery.sdf)
- [examples/worlds/linear_battery_demo.sdf](examples/worlds/linear_battery_demo.sdf)
- [src/systems/battery_plugin/CMakeLists.txt](src/systems/battery_plugin/CMakeLists.txt)
- [src/systems/battery_plugin/LinearBatteryPlugin.cc](src/systems/battery_plugin/LinearBatteryPlugin.cc)
- [src/systems/battery_plugin/LinearBatteryPlugin.hh](src/systems/battery_plugin/LinearBatteryPlugin.hh)
- [src/systems/user_commands/UserCommands.cc](src/systems/user_commands/UserCommands.cc)
- [test/integration/battery_plugin.cc](test/integration/battery_plugin.cc)
- [test/integration/user_commands.cc](test/integration/user_commands.cc)
- [test/worlds/battery.sdf](test/worlds/battery.sdf)
- [test/worlds/battery_thruster_consumer.sdf](test/worlds/battery_thruster_consumer.sdf)
- [tutorials/battery.md](tutorials/battery.md)

</details>



System plugins are the primary mechanism for extending simulation logic in Gazebo. They operate on entities and components within the Entity-Component-System (ECS) framework, providing functionality ranging from physics integration and sensor simulation to complex robot controllers.

Built-in systems are located in the `src/systems/` directory and are loaded as shared libraries at runtime.

## Core Built-in Systems

The following diagrams illustrate the relationship between high-level simulation concepts and the underlying code entities for major built-in systems.

### Control and Kinematics Mapping
This diagram bridges natural language concepts of vehicle control to the specific C++ classes and components used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        DDRIVE["Differential Drive"]
        BATTERY["Battery Management"]
        USER_CMD["User Interaction"]
    end

    subgraph "Code Entity Space (gz-sim)"
        direction LR
        class_DD["gz::sim::systems::DiffDrive"]
        class_BAT["gz::sim::systems::LinearBatteryPlugin"]
        class_UC["gz::sim::systems::UserCommands"]
        
        comp_VEL["components::JointVelocityCmd"]
        comp_SOC["components::BatterySoC"]
        comp_LOAD["components::BatteryPowerLoad"]
        
        func_EXE["UserCommandBase::Execute()"]
        func_CRE["CreateCommand::CreateFromMsg()"]
    end

    DDRIVE -.-> class_DD
    BATTERY -.-> class_BAT
    USER_CMD -.-> class_UC

    class_UC --> func_EXE
    func_EXE --> func_CRE
    
    class_BAT --> comp_SOC
    class_BAT --> comp_LOAD
```
Sources: [src/systems/user_commands/UserCommands.cc:108-180](), [src/systems/battery_plugin/LinearBatteryPlugin.cc:56-187]()

### System Interface Implementation
How built-in systems map to the simulation lifecycle interfaces.

```mermaid
graph TD
    subgraph "ISystem Interfaces"
        ISC["ISystemConfigure"]
        ISPU["ISystemPreUpdate"]
        ISU["ISystemUpdate"]
        ISPO["ISystemPostUpdate"]
        ISR["ISystemReset"]
    end

    subgraph "System Implementations"
        UC["UserCommands"]
        BAT["LinearBatteryPlugin"]
    end

    UC --- ISC
    UC --- ISPU

    BAT --- ISC
    BAT --- ISPU
    BAT --- ISU
    BAT --- ISPO
    BAT --- ISR
```
Sources: [src/systems/user_commands/UserCommands.hh:44-75](), [src/systems/battery_plugin/LinearBatteryPlugin.hh:73-118]()

---

## Detailed System Categories

### User Commands System
The `UserCommands` system provides a transport-based API for modifying the simulation world at runtime. It utilizes a command queue pattern where requests like `CreateCommand` [src/systems/user_commands/UserCommands.cc:160-180]() or `RemoveCommand` [src/systems/user_commands/UserCommands.cc:183-193]() are executed during the simulation update loop. It supports both asynchronous and blocking variants for services such as `/create`, `/remove`, and `/set_pose`.

For details, see [User Commands System](#7.1).

### Battery Simulation
The `LinearBatteryPlugin` tracks the State of Charge (SoC) using an open-circuit voltage model [src/systems/battery_plugin/LinearBatteryPlugin.cc:103-130](). It interacts with `BatteryPowerLoad` components to calculate discharge rates based on consumer requirements. When the SoC reaches zero, the system can automatically disable model joints by setting their forces to zero [tutorials/battery.md:5-7]().
* **Key Component**: `components::BatterySoC` [src/systems/battery_plugin/LinearBatteryPlugin.cc:43]()
* **Interface**: Supports recharging via `OnEnableRecharge` [src/systems/battery_plugin/LinearBatteryPlugin.cc:67]() and `OnDisableRecharge` [src/systems/battery_plugin/LinearBatteryPlugin.cc:71]().

For details, see [Battery Plugin](#7.2).

### Vehicle Controllers
Gazebo ships with several standard vehicle controllers:
* **Differential Drive**: Controls models with two or more wheels using `Twist` messages. It calculates odometry and can publish transforms (TF).
* **Multicopter Systems**: Includes `MulticopterMotorModel` for rotor physics and `MulticopterVelocityControl` for high-level flight control using Lee velocity controllers.

For details, see [Differential Drive](#7.3) and [Multicopter Systems](#7.4).

### State and Data Publication
Systems dedicated to streaming simulation data to external tools or other plugins:
* **Pose Publisher**: Periodically publishes the poses of selected entities (links, models, etc.) over Gazebo Transport using the `Pose` or `Pose_V` message types.
* **Scene Broadcaster**: Essential for GUI synchronization, broadcasting the entire state of the world to the `/world/<name>/scene/info` and `/world/<name>/state` topics.

For details, see [Pose Publisher](#7.5).

### Specialized Physics and Sensors
This category covers environmental effects and non-rendering sensors:
* **Environmental**: `Buoyancy`, `Hydrodynamics`, `LiftDrag`, and `WindEffects`.
* **Sensors**: `Imu`, `Altimeter`, `Magnetometer`, and `AirPressure`. These operate as non-rendering sensors within the ECS.
* **Mechanisms**: `DetachableJoint`, `TriggeredPublisher`, and `Breadcrumbs` for deploying entities during simulation.

For details, see [Additional System Plugins](#7.6).

### Custom Plugin Development
Developers can implement the `ISystem` interfaces (such as `ISystemConfigure`, `ISystemPreUpdate`, etc.) to create domain-specific logic. This involves using the `GZ_ADD_PLUGIN` macro to register the class [src/systems/battery_plugin/LinearBatteryPlugin.cc:34]().

For details, see [Creating System Plugins](#7.7).

Sources: [src/systems/user_commands/UserCommands.cc:132-157](), [src/systems/battery_plugin/LinearBatteryPlugin.hh:40-71](), [tutorials/battery.md:1-11](), [src/systems/battery_plugin/CMakeLists.txt:1-6]()

---

