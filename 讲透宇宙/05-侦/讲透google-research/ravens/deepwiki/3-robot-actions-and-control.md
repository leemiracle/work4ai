<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ravens · page 3 Robot Actions and Control · fetched 2026-11-24 -->

# Robot Actions and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/environments/environment_test.py](ravens/environments/environment_test.py)
- [ravens/tasks/block_insertion.py](ravens/tasks/block_insertion.py)
- [ravens/tasks/grippers.py](ravens/tasks/grippers.py)
- [ravens/tasks/primitives.py](ravens/tasks/primitives.py)

</details>



This document covers the low-level robot control system in Ravens, focusing on action primitives and end-effector control. It explains how high-level manipulation commands are translated into specific robot movements and gripper operations. For detailed information about motion planning and trajectory generation, see [Motion Planning and Trajectories](#2.3). For task-level orchestration of these actions, see [Task Framework](#2.2).

## System Architecture Overview

The Ravens robot control system consists of two main components: **action primitives** that define manipulation behaviors, and **end-effectors** (grippers) that provide physical interaction capabilities. The system supports both discrete actions (complete pick-and-place sequences) and continuous actions (incremental control steps).

### Action Primitive and Gripper Integration

```mermaid
graph TB
    subgraph "Action Primitives"
        PP["PickPlace<br/>Discrete Complete Sequence"]
        PUSH["push()<br/>Discrete Push Motion"]
        PPC["PickPlaceContinuous<br/>Incremental Control"]
        PUSHC["PushContinuous<br/>Variable Speed Control"]
    end
    
    subgraph "End Effectors"
        SUCTION["Suction<br/>Gripper for Picking"]
        SPATULA["Spatula<br/>Tool for Pushing"]
        BASE["Gripper<br/>Base Class"]
    end
    
    subgraph "Robot Interface"
        MOVEJ["movej()<br/>Joint Movement"]
        MOVEP["movep()<br/>Pose Movement"]
        EE["ee<br/>End Effector Instance"]
    end
    
    subgraph "PyBullet Physics"
        ROBOT["Robot Body"]
        CONSTRAINTS["Constraint System"]
        CONTACTS["Contact Detection"]
    end
    
    PP --> SUCTION
    PUSH --> SPATULA
    PPC --> SUCTION
    PUSHC --> SPATULA
    
    BASE <|-- SUCTION
    BASE <|-- SPATULA
    
    PP --> MOVEJ
    PP --> MOVEP
    PP --> EE
    
    SUCTION --> CONSTRAINTS
    SUCTION --> CONTACTS
    SPATULA --> ROBOT
    
    MOVEJ --> ROBOT
    MOVEP --> ROBOT
    EE --> BASE
```

**Sources:** [ravens/tasks/primitives.py:22-170](), [ravens/tasks/grippers.py:30-256]()

## Action Primitive Types

Ravens implements two paradigms for robot control: discrete actions that execute complete manipulation sequences, and continuous actions that provide incremental control.

### Discrete vs Continuous Control Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Env as "Environment"
    participant Primitive as "Action Primitive"
    participant EE as "End Effector"
    participant Robot as "Robot"
    
    Note over Agent,Robot: Discrete Action Flow
    Agent->>Env: "step(action)"
    Env->>Primitive: "PickPlace(pose0, pose1)"
    Primitive->>Robot: "movep(prepick_pose)"
    Primitive->>EE: "detect_contact()"
    Primitive->>EE: "activate()"
    Primitive->>EE: "check_grasp()"
    Primitive->>Robot: "movep(place_pose)"
    Primitive->>EE: "release()"
    Primitive->>Env: "timeout status"
    
    Note over Agent,Robot: Continuous Action Flow  
    Agent->>Env: "step(move_cmd)"
    Env->>Primitive: "PickPlaceContinuous(action)"
    Primitive->>Robot: "movep(action['move_cmd'])"
    alt Suction Command
        Primitive->>EE: "activate() or release()"
    end
    Primitive->>Env: "timeout status"
```

**Sources:** [ravens/tasks/primitives.py:28-86](), [ravens/tasks/primitives.py:141-152]()

## Discrete Action Primitives

Discrete primitives execute complete manipulation sequences in a single call. The `PickPlace` class implements a full pick-and-place operation with predefined waypoints and contact detection.

| Primitive | Purpose | Key Features |
|----------|---------|--------------|
| `PickPlace` | Complete pick-and-place sequence | Contact detection, grasp verification, timeout handling |
| `push()` | Linear pushing motion | Spatula alignment, trajectory segmentation |

The `PickPlace` primitive follows a structured sequence:
1. Move to pre-pick position above target
2. Descend until contact detection
3. Activate gripper and verify grasp
4. Move to pre-place position 
5. Descend to place position
6. Release object and retreat

**Sources:** [ravens/tasks/primitives.py:22-86](), [ravens/tasks/primitives.py:89-128]()

## Continuous Action Primitives

Continuous primitives provide incremental control, allowing agents to build complex behaviors through sequences of small actions. These primitives maintain internal state to track operation progress.

The `PickPlaceContinuous` class uses a suction state bit (`s_bit`) to track whether the gripper is currently grasping an object, toggling between activate and release operations based on suction commands.

```mermaid
stateDiagram-v2
    [*] --> Ready
    Ready --> Moving : move_cmd
    Moving --> Ready : movement complete
    Ready --> Activating : suction_cmd & s_bit=0
    Ready --> Releasing : suction_cmd & s_bit=1
    Activating --> Ready : gripper activated
    Releasing --> Ready : gripper released
    
    note right of Activating : s_bit = 1
    note right of Releasing : s_bit = 0
```

**Sources:** [ravens/tasks/primitives.py:131-169]()

## End-Effector Control System

The gripper system provides the physical interface between robot actions and manipulated objects. The base `Gripper` class defines the interface, with specialized implementations for different manipulation modes.

### Gripper Class Hierarchy

```mermaid
classDiagram
    class Gripper {
        +assets_root: str
        +activated: bool
        +step()
        +activate(objects)
        +release()
    }
    
    class Suction {
        +body: int
        +obj_ids: dict
        +contact_constraint: int
        +def_grip_anchors: list
        +activate()
        +release()
        +detect_contact()
        +check_grasp()
    }
    
    class Spatula {
        +__init__(robot, ee, obj_ids)
    }
    
    Gripper <|-- Suction
    Gripper <|-- Spatula
    
    note for Suction : "Handles both rigid and<br/>deformable objects"
    note for Spatula : "Attached via fixed<br/>constraint to robot"
```

**Sources:** [ravens/tasks/grippers.py:30-47](), [ravens/tasks/grippers.py:49-69](), [ravens/tasks/grippers.py:71-256]()

## Suction Gripper Implementation

The `Suction` class implements physics-based grasping using PyBullet constraints. It creates a fixed constraint between the gripper body and contacted objects, simulating suction attachment.

The gripper uses contact point detection to identify graspable objects and creates constraints only with objects in the `obj_ids['rigid']` list. The constraint system allows realistic pick-and-place operations with proper physics simulation.

**Key Methods:**
- `activate()`: Detects contact and creates constraint with rigid objects
- `release()`: Removes active constraints and resets state
- `detect_contact()`: Checks for contact with any rigid body
- `check_grasp()`: Verifies successful grasp by checking constraint existence

**Sources:** [ravens/tasks/grippers.py:158-191](), [ravens/tasks/grippers.py:192-224](), [ravens/tasks/grippers.py:225-247](), [ravens/tasks/grippers.py:249-256]()

## Integration with Environment System

The action primitives integrate with the environment through standardized function interfaces. Each primitive receives `movej`, `movep`, and `ee` parameters that provide access to robot joint control, pose control, and end-effector operations respectively.

This design allows primitives to work across different environment implementations while maintaining consistent control interfaces. The environment handles the translation from high-level primitive commands to low-level PyBullet physics operations.

**Sources:** [ravens/tasks/primitives.py:28-40](), [ravens/environments/environment_test.py:28-58]()

---

