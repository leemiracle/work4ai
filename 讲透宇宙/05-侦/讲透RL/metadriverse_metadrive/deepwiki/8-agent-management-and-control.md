<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 8 Agent Management and Control · fetched 2026-11-13 -->

# Agents and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/engine/core/manual_controller.py](metadrive/engine/core/manual_controller.py)
- [metadrive/manager/agent_manager.py](metadrive/manager/agent_manager.py)
- [metadrive/obs/top_down_obs_impl.py](metadrive/obs/top_down_obs_impl.py)
- [metadrive/policy/manual_control_policy.py](metadrive/policy/manual_control_policy.py)

</details>



The Agents and Policies system in MetaDrive provides the framework for creating, managing, and controlling vehicles and other traffic participants in the simulation. This page documents how agents are managed throughout their lifecycle and how different policies control their behavior.

For information about vehicle physics and state management, see [Vehicles and Objects](#5.1). For details on maps and road networks that agents navigate, see [Road Networks and Maps](#5.3).

## Agent System Overview

Agents in MetaDrive refer to traffic participants, primarily vehicles, that interact within the simulation environment. Each agent has an associated policy that determines how it behaves. The VehicleAgentManager is responsible for creating, tracking, and recycling agents throughout the simulation.

```mermaid
graph TD
    subgraph "Agent Lifecycle"
        A["Agent Creation"] --> B["Active Agent"]
        B --> C["Terminated Agent"]
        C --> D["Agent Recycling"]
        D --> |"Respawn if allowed"| A
    end

    subgraph "Agent Management"
        AM["VehicleAgentManager"] --> |"Creates"| A
        AM --> |"Tracks"| B
        AM --> |"Manages Termination"| C
        AM --> |"Handles Recycling"| D
        AM --> |"Assigns"| P["Policies"]
    end

    P --> |"Controls"| B
    OBS["Observation System"] --> |"Provides State"| B
    B --> |"Acts On"| ENV["Environment"]
```

Sources: [metadrive/manager/agent_manager.py:12-292]()

The agent manager maintains several important mappings:
- Agent names to object IDs (e.g., "agent0" → vehicle object ID)
- Object IDs to agent names
- Active agents and their current state
- Terminated agents waiting to be recycled

When an agent is created, it is assigned a policy which determines how it will behave in the environment. The agent manager is responsible for calling the appropriate policy methods at each step of the simulation.

## Agent Manager

The VehicleAgentManager class extends BaseAgentManager and manages the complete lifecycle of vehicle agents within the simulation:

```mermaid
classDiagram
    class BaseAgentManager {
        +observations
        +action_spaces
        +observation_spaces
        +reset()
        +before_step()
        +after_step()
    }
    
    class VehicleAgentManager {
        -_agent_to_object: dict
        -_object_to_agent: dict
        -_active_objects: dict
        -_dying_objects: dict
        -_allow_respawn: bool
        -_delay_done: int
        -next_agent_count: int
        +INITIALIZED: bool
        +reset()
        +before_reset()
        +after_reset()
        +_create_agents()
        +propose_new_vehicle()
        +try_actuate_agent()
        +_finish()
        +agent_policy: PolicyClass
    }
    
    BaseAgentManager <|-- VehicleAgentManager
```

Sources: [metadrive/manager/agent_manager.py:12-22](), [metadrive/manager/agent_manager.py:23-74]()

Key responsibilities of the agent manager include:
- **Agent creation**: Spawning vehicles based on configurations
- **Policy assignment**: Attaching appropriate policies to agents
- **Agent actuation**: Actuating agents according to their policies
- **Agent termination**: Handling finished agents and recycling resources
- **Respawn management**: Creating new agents when old ones are terminated (if allowed)

### Agent Lifecycle

An agent in MetaDrive goes through several stages:

1. **Creation**: An agent is created through the `_create_agents()` method with a specific vehicle configuration
2. **Active state**: Agent is active in the environment and controlled by its policy
3. **Termination**: When an agent completes its task or fails, it's moved to the dying queue
4. **Dying state**: Agent remains in the simulation but is marked for removal after a delay (controlled by `_delay_done`)
5. **Recycling**: Agent is finally removed from the simulation and its resources are freed

Sources: [metadrive/manager/agent_manager.py:122-134](), [metadrive/manager/agent_manager.py:272-282]()

## Policy Framework

Policies in MetaDrive define how agents behave and interact with the environment. The system provides several built-in policies for different purposes:

```mermaid
graph TD
    subgraph "Policy Hierarchy"
        BP["BasePolicy"]
        EIP["EnvInputPolicy"]
        MCP["ManualControlPolicy"]
        TOP["TakeoverPolicy"]
        TOPWB["TakeoverPolicyWithoutBrake"]
        AIP["AIProtectPolicy"]
        TIDMP["TrajectoryIDMPolicy"]
        RTPP["ReplayTrafficParticipantPolicy"]
        REP["ReplayEgoCarPolicy"]
    end

    BP --> EIP
    EIP --> MCP
    EIP --> TOP
    TOP --> TOPWB
    BP --> AIP
    BP --> TIDMP
    BP --> RTPP
    RTPP --> REP

    subgraph "Policy Categories"
        MC["Manual Control"]
        AS["Autonomous Simulation"]
        RP["Replay"]
    end

    MCP -.-> MC
    TOP -.-> MC
    TOPWB -.-> MC
    AIP -.-> AS
    TIDMP -.-> AS
    RTPP -.-> RP
    REP -.-> RP
```

Sources: [metadrive/policy/manual_control_policy.py:38-96](), [metadrive/policy/replay_policy.py:10-88](), [metadrive/policy/manual_control_policy.py:98-144]()

### Key Policy Types

1. **Manual Control Policies**:
   - `ManualControlPolicy`: Allows direct human control via keyboard or other input devices
   - `TakeoverPolicy`: Enables switching between autonomous and manual control
   - `TakeoverPolicyWithoutBrake`: Similar to TakeoverPolicy but disables brake in human actions

2. **Autonomous Simulation Policies**:
   - `TrajectoryIDMPolicy`: Implements the Intelligent Driver Model for realistic traffic behavior
   - `AIProtectPolicy`: Provides a safety layer over manual control

3. **Replay Policies**:
   - `ReplayTrafficParticipantPolicy`: Replays pre-recorded trajectories for non-ego agents
   - `ReplayEgoCarPolicy`: Specifically for replaying trajectories of the ego vehicle

Sources: [metadrive/policy/manual_control_policy.py:38-144](), [metadrive/policy/replay_policy.py:10-88]()

## Manual Control System

The manual control system enables human interaction with the simulation through various input devices:

```mermaid
graph TD
    subgraph "Controller Hierarchy"
        C["Controller"] --> KC["KeyboardController"]
        C --> SWC["SteeringWheelController"]
        C --> XC["XboxController"]
    end

    subgraph "Input Processing"
        IP["process_input()"] --> |"Steering"| S["steering"]
        IP --> |"Throttle/Brake"| TB["throttle_brake"]
    end

    subgraph "Manual Control Policy"
        MCP["ManualControlPolicy"]
        TC["Toggle Control"]
        EO["Expert Override"]
    end

    KC --> IP
    SWC --> IP
    XC --> IP
    IP --> MCP
    MCP --> TC
    MCP --> EO

    KC --> |"Keyboard Inputs"| PG["Pygame/Panda3D Events"]
    SWC --> |"Steering Wheel Inputs"| PG
    XC --> |"Xbox Controller Inputs"| PG
```

Sources: [metadrive/engine/core/manual_controller.py:26-202](), [metadrive/policy/manual_control_policy.py:38-96]()

### Controller Types

MetaDrive supports multiple input device types:

1. **KeyboardController**: 
   - Uses WASD keys for basic control
   - Gradually increases/decreases steering and throttle for smooth control
   - Supports takeover functionality with spacebar

2. **SteeringWheelController**:
   - Interfaces with physical steering wheel peripherals
   - Provides force feedback based on vehicle speed
   - Maps additional buttons for various functions

3. **XboxController**:
   - Support for Xbox/gamepad controllers
   - Analog inputs for smooth control
   - Additional button mappings for enhanced functionality

Each controller handles the translation of physical inputs into numerical actions that can be understood by the vehicle model.

Sources: [metadrive/engine/core/manual_controller.py:34-127](), [metadrive/engine/core/manual_controller.py:137-201](), [metadrive/engine/core/manual_controller.py:204-287]()

## Replay Policies

Replay policies allow the simulation to reproduce pre-recorded agent trajectories, which is particularly useful for scenario testing and evaluation:

```mermaid
graph TD
    subgraph "Replay Policy Framework"
        RPP["ReplayTrafficParticipantPolicy"]
        REP["ReplayEgoCarPolicy"]
    end

    RPP --> |"Extends"| REP
    
    subgraph "Replay Process"
        TI["Trajectory Information"] --> |"Extract"| S["State"]
        S --> |"Apply"| V["Vehicle"]
        S --> P["Position"]
        S --> VEL["Velocity"]
        S --> H["Heading"]
        S --> AV["Angular Velocity"]
    end

    RPP --> TI
    DM["Data Manager"] --> |"Provides"| TI
```

Sources: [metadrive/policy/replay_policy.py:10-88]()

### Key Functionality

The replay policy system:

1. Loads trajectory data from scenario files
2. Extracts position, velocity, heading, and other state information for each timestep
3. Directly applies these states to the controlled objects
4. Handles different types of traffic participants (vehicles, pedestrians, cyclists)
5. Provides mechanisms to check validity of state data

The replay system is essential for reproducing real-world scenarios and creating predictable test environments.

Sources: [metadrive/policy/replay_policy.py:41-75](), [metadrive/scenario/parse_object_state.py:28-86]()

## Policy Integration with Agent Management

The agent manager and policy system work together to control agent behavior throughout the simulation:

```mermaid
graph TD
    subgraph "Agent Creation and Policy Assignment"
        AM["VehicleAgentManager"] --> |"Creates"| A["Agent"]
        AM --> |"Assigns"| P["Policy"]
        P --> |"Controls"| A
    end

    subgraph "Policy Selection Process"
        GC["Global Config"] --> |"manual_control"| MC["Manual Control?"]
        GC --> |"agent_policy"| PS["Policy Selection"]
        GC --> |"use_AI_protector"| AIP["AI Protection?"]
    end

    MC --> |"Yes"| MCP["ManualControlPolicy or AIProtectPolicy"]
    MC --> |"No"| PS
    PS --> |"Config Policy"| CP["Configured Policy"]
    AIP --> |"Yes"| AIPP["AIProtectPolicy"]
    AIP --> |"No"| MCP2["ManualControlPolicy"]

    subgraph "Policy Actuation"
        BP["Before Step"] --> |"Non-Replay Policies"| PA["Policy Act"]
        AP["After Step"] --> |"Replay Policies"| PA
    end

    AM --> BP
    AM --> AP
```

Sources: [metadrive/manager/agent_manager.py:54-75](), [metadrive/manager/agent_manager.py:170-193]()

### Policy Selection Logic

The agent manager determines which policy to assign to an agent based on the global configuration:

1. If `takeover_policy` is configured, use that policy type
2. If `manual_control` is enabled:
   - Use `AIProtectPolicy` if `use_AI_protector` is enabled
   - Otherwise use `ManualControlPolicy`
3. Otherwise, use the policy specified in `agent_policy` configuration

Sources: [metadrive/manager/agent_manager.py:54-75]()

### Policy Actuation

Policies are actuated at different points in the simulation step:

1. **Before Step**: Most policies make decisions before the physics world updates
   - These include IDM policies and manual control policies
   - The policy produces an action that is applied to the vehicle

2. **After Step**: Replay policies are actuated after the physics update
   - These policies already know the final state
   - They directly set the vehicle state rather than producing control actions

Sources: [metadrive/manager/agent_manager.py:170-193]()

## Scenario Traffic Management

For scenario-based simulations, MetaDrive includes the ScenarioTrafficManager which handles traffic participants with appropriate policies:

```mermaid
graph TD
    subgraph "Scenario Traffic Management"
        STM["ScenarioTrafficManager"]
        DM["Data Manager"] --> |"Provides Scenario Data"| STM
        STM --> |"Spawns"| V["Vehicles"]
        STM --> |"Spawns"| P["Pedestrians"]
        STM --> |"Spawns"| C["Cyclists"]
        STM --> |"Spawns"| SO["Static Objects"]
    end

    subgraph "Policy Assignment"
        STM --> |"Determines"| PL["Policy Logic"]
        PL --> |"If reactive traffic enabled\nand non-static"| TIDM["TrajectoryIDMPolicy"]
        PL --> |"Otherwise"| RP["ReplayTrafficParticipantPolicy"]
    end

    subgraph "Object Tracking"
        STM --> |"Tracks"| SC["Static Cars"]
        STM --> |"Tracks"| MC["Moving Cars"]
        STM --> |"Tracks"| STO["Static Objects"]
    end
```

Sources: [metadrive/manager/scenario_traffic_manager.py:26-249]()

The ScenarioTrafficManager provides these key functions:

1. Creates traffic participants from scenario data
2. Differentiates between static and moving vehicles
3. Assigns appropriate policies (IDM for reactive traffic, Replay for exact reproduction)
4. Handles cleaning up objects when they're no longer needed
5. Manages transitions between different parts of scenarios

Sources: [metadrive/manager/scenario_traffic_manager.py:94-148](), [metadrive/manager/scenario_traffic_manager.py:241-385]()

## Top-Down Observation for Agents

MetaDrive provides top-down observation capabilities for agents, which is a key input for many policies:

```mermaid
graph TD
    subgraph "Top-Down Observation Hierarchy"
        TDO["TopDownObservation"]
        TDMC["TopDownMultiChannel"]
    end

    TDO --> |"Extends"| TDMC

    subgraph "Observation Components"
        WS["WorldSurface"]
        OW["ObservationWindow"]
        OWMC["ObservationWindowMultiChannel"]
        OG["ObjectGraphics"]
        LG["LaneGraphics"]
    end

    TDO --> |"Uses"| WS
    TDO --> |"Uses"| OW
    TDMC --> |"Uses"| OWMC
    TDO --> |"Uses"| OG
    TDO --> |"Uses"| LG

    subgraph "Observation Process"
        RM["Render Map"] --> RS["Render Scene"]
        RS --> |"Process"| OBS["Observation Array"]
    end
```

Sources: [metadrive/obs/top_down_obs.py:22-236](), [metadrive/obs/top_down_obs_multi_channel.py:27-308]()

The top-down observation system:

1. Renders the road network and environment
2. Renders vehicles and other objects in the scene
3. Applies transformation based on ego vehicle perspective
4. Produces observation arrays that can be used by policies

This observation mechanism is particularly important for learning-based policies and providing sensory input to agents.

Sources: [metadrive/obs/top_down_obs_impl.py:19-525]()

## Conclusion

The Agents and Policies system forms the backbone of MetaDrive's traffic simulation capabilities, enabling a wide range of behaviors from manually controlled vehicles to automated traffic participants and scenario replay. The flexible policy framework allows for easy extension with new behaviors while maintaining a consistent interface for agent management.

Key takeaways:
- The VehicleAgentManager handles the complete lifecycle of agents
- Multiple policy types support different use cases (manual control, automated driving, replay)
- Various controller types enable different input methods for manual control
- Replay policies reproduce recorded trajectories for testing and evaluation
- The observation system provides sensory input to agents and policies

This modular design makes MetaDrive suitable for a wide range of applications from reinforcement learning experiments to traffic scenario testing.

---

