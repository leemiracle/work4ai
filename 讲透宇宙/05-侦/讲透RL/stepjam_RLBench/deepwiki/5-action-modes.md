<!-- source: DeepWiki mcp.deepwiki.com · repo stepjam/RLBench · page 5 Action Modes · fetched 2026-11-13 -->

# Action Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/action_modes/action_mode.py](rlbench/action_modes/action_mode.py)
- [rlbench/action_modes/arm_action_modes.py](rlbench/action_modes/arm_action_modes.py)
- [rlbench/action_modes/gripper_action_modes.py](rlbench/action_modes/gripper_action_modes.py)

</details>



Action Modes in RLBench define how control commands are interpreted and executed by the robot. They provide an abstraction layer between a reinforcement learning agent's output actions and the actual robot control mechanisms. This page explains the architecture of the action mode system, available action modes, and how to select or create custom action modes.

For information about observation configuration, refer to [Observation System](#4).

## Action Mode Architecture

The action mode system in RLBench is designed to be modular and extensible, separating the control of the robot arm from the control of the gripper. This separation allows for flexible combinations of different arm and gripper control strategies.

```mermaid
classDiagram
    class ActionMode {
        +arm_action_mode: ArmActionMode
        +gripper_action_mode: GripperActionMode
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class ArmActionMode {
        +action(scene, action)
        +action_shape(scene)
        +set_control_mode(robot)
    }
    
    class GripperActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    ActionMode o-- ArmActionMode : contains
    ActionMode o-- GripperActionMode : contains
    
    class MoveArmThenGripper {
        +action(scene, action)
        +action_shape(scene)
    }
    
    class JointPositionActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    ActionMode <|-- MoveArmThenGripper
    ActionMode <|-- JointPositionActionMode
```

Sources: [rlbench/action_modes/action_mode.py:10-29](), [rlbench/action_modes/arm_action_modes.py:45-66](), [rlbench/action_modes/gripper_action_modes.py:16-37]()

At the core of the action mode system are three main abstract classes:

1. **ActionMode**: The base class that combines an arm action mode with a gripper action mode.
2. **ArmActionMode**: Defines how to control the robot arm.
3. **GripperActionMode**: Defines how to control the robot gripper.

Each action mode must implement at minimum:
- `action(scene, action)`: Applies the action to the robot
- `action_shape(scene)`: Returns the shape of the action vector
- `action_bounds()`: Returns the minimum and maximum values for the action vector (for `ActionMode` and `GripperActionMode`)

## Arm Action Modes

RLBench provides several arm action modes that offer different levels of control abstraction, from low-level joint control to high-level end-effector positioning.

```mermaid
classDiagram
    class ArmActionMode {
        +action(scene, action)
        +action_shape(scene)
        +set_control_mode(robot)
    }
    
    class JointVelocity {
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
    }
    
    class JointPosition {
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
    }
    
    class JointTorque {
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
    }
    
    class EndEffectorPoseViaPlanning {
        +action(scene, action)
    }
    
    class EndEffectorPoseViaIK {
        +action(scene, action)
    }
    
    class ERJointViaIK {
        +action(scene, action)
    }
    
    class RelativeFrame {
        WORLD
        EE
    }
    
    ArmActionMode <|-- JointVelocity
    ArmActionMode <|-- JointPosition
    ArmActionMode <|-- JointTorque
    ArmActionMode <|-- EndEffectorPoseViaPlanning
    ArmActionMode <|-- EndEffectorPoseViaIK
    ArmActionMode <|-- ERJointViaIK
    
    EndEffectorPoseViaPlanning -- RelativeFrame
    EndEffectorPoseViaIK -- RelativeFrame
    ERJointViaIK -- RelativeFrame
```

Sources: [rlbench/action_modes/arm_action_modes.py:45-506]()

### Joint-Level Control Modes

1. **JointVelocity**: Controls the joint velocities of the arm. Action vector is a list of velocities for each joint.
   - Shape: (number of joints,) - typically 7 for a 7-DOF arm
   - Similar to continuous control spaces in many OpenAI Gym environments

2. **JointPosition**: Controls the target joint positions of the arm.
   - Can operate in absolute mode (target positions) or delta mode (changes to current positions)
   - Shape: (number of joints,) - typically 7 for a 7-DOF arm

3. **JointTorque**: Controls the joint torques of the arm.
   - Shape: (number of joints,) - typically 7 for a 7-DOF arm

Sources: [rlbench/action_modes/arm_action_modes.py:68-166]()

### End-Effector Level Control Modes

1. **EndEffectorPoseViaPlanning**: High-level action mode where a target pose is given and reached via path planning.
   - Action shape: (7,) - representing position (x,y,z) and orientation (quaternion)
   - Uses path planning to find a collision-free path to the target pose
   - Can operate in different reference frames (world or end-effector)
   - Used in the paper "Q-attention: Enabling Efficient Learning for Vision-based Robotic Manipulation"

2. **EndEffectorPoseViaIK**: Similar to the above, but uses inverse kinematics (IK) directly without path planning.
   - Action shape: (7,) - representing position (x,y,z) and orientation (quaternion)
   - Faster but may fail if the target pose is too far from the current pose
   - No collision avoidance guarantees

3. **ERJointViaIK**: Controls both end-effector pose and specific joint angles (like elbow position) simultaneously.
   - Action shape: (7 + number of commanded joints,)
   - Useful for more precise control of redundant manipulators

Sources: [rlbench/action_modes/arm_action_modes.py:172-506]()

## Gripper Action Modes

RLBench provides two main gripper action modes:

```mermaid
classDiagram
    class GripperActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class Discrete {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class GripperJointPosition {
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
    }
    
    GripperActionMode <|-- Discrete
    GripperActionMode <|-- GripperJointPosition
```

Sources: [rlbench/action_modes/gripper_action_modes.py:16-154]()

1. **Discrete**: Controls the gripper in a binary manner (open/closed).
   - Action shape: (1,)
   - Values > 0.5 are interpreted as "open", values <= 0.5 as "closed"
   - Can automatically handle object grasping and releasing

2. **GripperJointPosition**: Controls the target joint positions of the gripper.
   - Action shape: (1,)
   - Can operate in absolute mode (target positions) or delta mode (changes to current positions)
   - Similar to `JointPosition` for the arm, but specific to the gripper

Sources: [rlbench/action_modes/gripper_action_modes.py:40-154]()

## Combined Action Modes

RLBench provides ways to combine arm and gripper action modes:

1. **MoveArmThenGripper**: First applies the arm action, then the gripper action.
   - This is a sequential execution of the arm and gripper actions
   - Action shape: Combined shape of arm and gripper actions

2. **JointPositionActionMode**: A pre-defined action mode that:
   - Uses `JointPosition` in delta mode for the arm
   - Uses `GripperJointPosition` in absolute mode for the gripper
   - Applies arm and gripper actions simultaneously

Sources: [rlbench/action_modes/action_mode.py:31-80]()

## Action Execution Flow

The action mode system follows a specific flow when executing actions:

```mermaid
sequenceDiagram
    participant Agent as "Agent/Policy"
    participant ActionMode as "ActionMode"
    participant ArmActionMode as "ArmActionMode"
    participant GripperActionMode as "GripperActionMode"
    participant Scene as "Scene"
    participant Robot as "Robot"
    
    Agent->>ActionMode: action(scene, action)
    
    alt MoveArmThenGripper
        ActionMode->>ArmActionMode: action(scene, arm_action)
        ArmActionMode->>ArmActionMode: action_pre_step(scene, arm_action)
        ArmActionMode->>Scene: step()
        ArmActionMode->>ArmActionMode: action_post_step(scene, arm_action)
        ActionMode->>GripperActionMode: action(scene, gripper_action)
    else JointPositionActionMode
        ActionMode->>ArmActionMode: action_pre_step(scene, arm_action)
        ActionMode->>GripperActionMode: action_pre_step(scene, gripper_action)
        ActionMode->>Scene: step()
        ActionMode->>ArmActionMode: action_post_step(scene, arm_action)
        ActionMode->>GripperActionMode: action_post_step(scene, gripper_action)
    end
    
    Scene->>Robot: Apply control commands
```

Sources: [rlbench/action_modes/action_mode.py:31-80](), [rlbench/action_modes/arm_action_modes.py:47-59](), [rlbench/action_modes/gripper_action_modes.py:22-29]()

## Selecting an Action Mode

When initializing your RLBench environment, you need to specify which action mode to use. Here's a table summarizing the available action modes and their characteristics:

| Action Mode | Description | Pros | Cons | Action Shape |
|-------------|-------------|------|------|-------------|
| JointVelocity | Controls joint velocities | Direct, low-level control | Requires continuous control | (num_joints,) |
| JointPosition | Controls joint positions | More stable than velocity | Less dynamic | (num_joints,) |
| JointTorque | Controls joint torques | Direct force control | Complex dynamics | (num_joints,) |
| EndEffectorPoseViaPlanning | Plans path to target pose | Collision-free paths | Slow, may fail | (7,) |
| EndEffectorPoseViaIK | IK to target pose | Fast | No collision checking | (7,) |
| ERJointViaIK | IK with specific joint constraints | Control redundant DOFs | Complex | (7+n,) |
| Discrete (Gripper) | Binary gripper control | Simple | Limited precision | (1,) |
| GripperJointPosition | Controls gripper joint positions | Precise control | More complex | (1,) |

Sources: [rlbench/action_modes/arm_action_modes.py:68-506](), [rlbench/action_modes/gripper_action_modes.py:40-154]()

## Creating Custom Action Modes

To create custom action modes, you can extend the base classes provided by RLBench:

1. For custom arm actions, extend `ArmActionMode` and implement:
   - `action(scene, action)`
   - `action_shape(scene)`
   - Optionally override `set_control_mode(robot)`

2. For custom gripper actions, extend `GripperActionMode` and implement:
   - `action(scene, action)`
   - `action_shape(scene)`
   - `action_bounds()`

3. For custom combined action modes, extend `ActionMode` and implement:
   - `action(scene, action)`
   - `action_shape(scene)`
   - `action_bounds()`

Custom action modes can be useful for task-specific control strategies or for implementing specialized robot control methods.

Sources: [rlbench/action_modes/action_mode.py:10-29](), [rlbench/action_modes/arm_action_modes.py:45-66](), [rlbench/action_modes/gripper_action_modes.py:16-37]()

---

