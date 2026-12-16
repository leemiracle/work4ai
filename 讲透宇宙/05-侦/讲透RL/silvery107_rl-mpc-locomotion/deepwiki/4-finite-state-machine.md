<!-- source: DeepWiki mcp.deepwiki.com · repo silvery107/rl-mpc-locomotion · page 4 Finite State Machine · fetched 2026-12-07 -->

# Finite State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/FSM_states/ControlFSM.py](MPC_Controller/FSM_states/ControlFSM.py)
- [MPC_Controller/FSM_states/ControlFSMData.py](MPC_Controller/FSM_states/ControlFSMData.py)
- [MPC_Controller/FSM_states/FSM_State.py](MPC_Controller/FSM_states/FSM_State.py)
- [MPC_Controller/FSM_states/FSM_State_Passive.py](MPC_Controller/FSM_states/FSM_State_Passive.py)
- [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py](MPC_Controller/FSM_states/FSM_State_RecoveryStand.py)
- [MPC_Controller/FSM_states/__init__.py](MPC_Controller/FSM_states/__init__.py)
- [MPC_Controller/common/DesiredStateCommand.py](MPC_Controller/common/DesiredStateCommand.py)
- [MPC_Controller/common/StateEstimator.py](MPC_Controller/common/StateEstimator.py)

</details>



The Finite State Machine (FSM) component in the RL-MPC Locomotion framework serves as the behavioral control layer for quadruped robots. It manages transitions between different operational states and ensures the appropriate controllers are active based on the robot's current state. This page provides a comprehensive overview of the FSM design, implementation, and integration with other system components. For details about the MPC controller that works in conjunction with the FSM, see [MPC Controller](#3).

## Overview

The Finite State Machine is implemented as a hierarchical control structure that coordinates the robot's behavior across different states. It manages state transitions, executes state-specific behaviors, and provides a clean interface between high-level commands and low-level controllers.

```mermaid
stateDiagram-v2
    [*] --> "PASSIVE": "Initial State"
    
    "PASSIVE" --> "RECOVERY_STAND": "Parameters.control_mode = RECOVERY_STAND"
    "RECOVERY_STAND" --> "PASSIVE": "Parameters.control_mode = PASSIVE"
    "RECOVERY_STAND" --> "LOCOMOTION": "Parameters.control_mode = LOCOMOTION"
    "LOCOMOTION" --> "PASSIVE": "Parameters.control_mode = PASSIVE"
    
    state "RECOVERY_STAND" {
        [*] --> "FoldLegs"
        "FoldLegs" --> "StandUp": "Not upside down"
        "FoldLegs" --> "RollOver": "Upside down"
        "StandUp" --> "FoldLegs": "Body height too low"
        "RollOver" --> "FoldLegs": "After rollover complete"
    }
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:57-139](), [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:12-236]()

## FSM Architecture

The FSM follows an object-oriented design pattern with a base state class and derived concrete state implementations. This architecture enables modular state behaviors while sharing common functionality.

```mermaid
classDiagram
    class "ControlFSM" {
        +initialize()
        +runFSM()
        +getNextState()
        +printInfo()
        -statesList: FSM_StatesList
        -currentState: FSM_State
        -nextState: FSM_State
        -operatingMode: FSM_OperatingMode
    }
    
    class "FSM_State" {
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
        +jointPDControl()
        #_data: ControlFSMData
        #stateName: FSM_StateName
        #nextStateName: FSM_StateName
    }
    
    class "FSM_State_Passive" {
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
    }
    
    class "FSM_State_RecoveryStand" {
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
        -_StandUp()
        -_FoldLegs()
        -_RollOver()
        -_UpsideDown()
    }
    
    class "FSM_State_Locomotion" {
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
    }
    
    class "ControlFSMData" {
        +_quadruped: Quadruped
        +_stateEstimator: StateEstimator
        +_legController: LegController
        +_desiredStateCommand: DesiredStateCommand
    }
    
    "ControlFSM" --> "FSM_State"
    "FSM_State" <|-- "FSM_State_Passive"
    "FSM_State" <|-- "FSM_State_RecoveryStand"
    "FSM_State" <|-- "FSM_State_Locomotion"
    "FSM_State" --> "ControlFSMData"
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:20-196](), [MPC_Controller/FSM_states/FSM_State.py:7-83](), [MPC_Controller/FSM_states/ControlFSMData.py:1-16]()

## FSM Operating Modes

The FSM operates in three distinct modes that determine its execution behavior:

| Mode | Description |
|------|-------------|
| NORMAL | Regular operation within a state. The current state's behavior is executed and transition conditions are checked. |
| TRANSITIONING | Managing transitions between states. The current state's transition logic is executed until the transition is complete. |
| TEST | Special testing mode where the current state's behavior is executed without checking transitions. |

Sources: [MPC_Controller/FSM_states/ControlFSM.py:76-126]()

## FSM States

### FSM_State Base Class

The `FSM_State` class serves as the abstract base class for all concrete state implementations. It defines the interface that all states must implement and provides common utility methods.

Key methods in the base state class:
- `onEnter()`: Initialization when entering the state
- `run()`: Main execution logic for the state
- `onExit()`: Cleanup when exiting the state
- `checkTransition()`: Determines if a transition to another state is needed
- `transition()`: Handles the transition process
- `jointPDControl()`: Utility method for joint position control

Sources: [MPC_Controller/FSM_states/FSM_State.py:7-83]()

### Passive State

The Passive state (`FSM_State_Passive`) is a safe state where minimal control is applied. It's used as the initial state and for emergency stops.

Key characteristics:
- Applies minimal joint commands
- Can only transition to Recovery Stand state
- Serves as a safety fallback state

Sources: [MPC_Controller/FSM_states/FSM_State_Passive.py:7-86]()

### Recovery Stand State

The Recovery Stand state (`FSM_State_RecoveryStand`) helps the robot get into a stable standing position. It includes sophisticated recovery behaviors based on the robot's orientation and position.

```mermaid
flowchart TD
    subgraph "Recovery Stand State"
        direction TB
        Entry["onEnter()"] --> CheckOrientation{"Check orientation \n and body height"}
        CheckOrientation -->|"Upside down"| FoldLegs["Set _flag = FoldLegs"]
        CheckOrientation -->|"Not upside down,\n0.2 < height < 0.45"| StandUp["Set _flag = StandUp"]
        CheckOrientation -->|"Not upside down,\nheight outside range"| FoldLegsAlt["Set _flag = FoldLegs"]
        
        Run["run()"] --> FlagCheck{"Check _flag"}
        FlagCheck -->|"_flag = StandUp"| StandUpAction["_StandUp()"]
        FlagCheck -->|"_flag = FoldLegs"| FoldLegsAction["_FoldLegs()"]
        FlagCheck -->|"_flag = RollOver"| RollOverAction["_RollOver()"]
        
        StandUpAction --> CheckHeight{"Check if\nbody height\ntoo low"}
        CheckHeight -->|"Yes"| ResetToFold["Reset to FoldLegs"]
        
        FoldLegsAction --> CheckComplete{"Check if\nfolding complete"}
        CheckComplete -->|"Complete and\nupside down"| SetRollOver["Set _flag = RollOver"]
        CheckComplete -->|"Complete and\nnot upside down"| SetStandUp["Set _flag = StandUp"]
        
        RollOverAction --> CheckRollComplete{"Check if\nroll complete"}
        CheckRollComplete -->|"Complete"| SetFoldLegs["Set _flag = FoldLegs"]
    end
```

Key features:
- Sub-states for different recovery behaviors:
  - **FoldLegs**: Configures legs in a tucked position
  - **StandUp**: Extends legs to stand the robot up
  - **RollOver**: Executes a roll-over maneuver when upside down
- Transition logic based on robot orientation
- Can transition to Passive or Locomotion states

Sources: [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:12-236]()

### Locomotion State

The Locomotion state is responsible for active movement using the MPC controller. While not fully detailed in the provided code, it interfaces with the MPC system to generate optimal foot trajectories and forces.

Key characteristics:
- Uses MPC controller for locomotion
- Handles gait selection and foot trajectory planning
- Transitions back to Passive state when commanded

Sources: [MPC_Controller/FSM_states/ControlFSM.py:42-45]()

## FSM Execution Flow

The FSM's execution is managed by the `runFSM()` method in the `ControlFSM` class. This method handles state execution, transition checks, and mode switching.

```mermaid
sequenceDiagram
    participant "External System" as External
    participant "ControlFSM" as FSM
    participant "Current State" as Current
    participant "Next State" as Next
    
    External->>FSM: "runFSM()"
    
    alt "operatingMode == NORMAL"
        FSM->>Current: "checkTransition()"
        Current-->>FSM: "nextStateName"
        
        alt "nextStateName != currentStateName"
            FSM->>FSM: "operatingMode = TRANSITIONING"
            FSM->>FSM: "nextState = getNextState(nextStateName)"
            FSM->>FSM: "printInfo(1)"
        else "No transition"
            FSM->>Current: "run()"
        end
        
    else "operatingMode == TRANSITIONING"
        FSM->>Current: "transition()"
        Current-->>FSM: "transitionDone"
        
        alt "transitionDone == true"
            FSM->>Current: "onExit()"
            FSM->>FSM: "printInfo(2)"
            FSM->>FSM: "currentState = nextState"
            FSM->>Next: "onEnter()"
            FSM->>FSM: "operatingMode = NORMAL"
        end
        
    else "operatingMode == TEST"
        FSM->>Current: "run()"
    end
    
    FSM->>FSM: "printInfo(0)"
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:78-139]()

## State Transition Logic

State transitions are managed through a combination of parameter changes and state-specific transition checks:

1. The `Parameters.control_mode` value is changed externally to request a state transition
2. The `checkTransition()` method in the current state detects this change
3. The FSM switches to TRANSITIONING mode
4. The `transition()` method in the current state prepares for the transition
5. Once complete, the FSM calls `onExit()` for the current state and `onEnter()` for the new state

This process ensures clean transitions between states with proper initialization and cleanup.

Sources: [MPC_Controller/FSM_states/FSM_State_Passive.py:52-86](), [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:114-160](), [MPC_Controller/FSM_states/ControlFSM.py:78-126]()

## Integration with Other Components

The FSM integrates with other system components through the `ControlFSMData` class, which provides access to:

- **Quadruped**: Robot model with physical parameters
- **StateEstimator**: Provides robot state information (position, orientation, velocity)
- **LegController**: Interfaces with joint-level control
- **DesiredStateCommand**: Contains command inputs from user or RL policy

Each state uses these components to implement its specific behavior, ensuring coordinated control across the system.

Sources: [MPC_Controller/FSM_states/ControlFSMData.py:1-16](), [MPC_Controller/common/StateEstimator.py:27-144](), [MPC_Controller/common/DesiredStateCommand.py:1-34]()

## Conclusion

The Finite State Machine provides a robust framework for managing robot behaviors in different situations. By separating control logic into distinct states and providing a clean transition mechanism, it enables sophisticated behaviors while maintaining safety and reliability. This design allows the robot to recover from falls, stand up, and engage in locomotion in a controlled manner.

---

