<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-MARL/DexterousHands · page 4 Task Environments · fetched 2026-12-07 -->

# Task Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments.md](docs/environments.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the manipulation task environments available in the Bi-DexHands framework. It provides an overview of the task architecture, common observation and action spaces, and the categorization of available manipulation tasks. For detailed information about specific task categories, see [Object Manipulation Tasks](#4.1), [Spatial Coordination Tasks](#4.2), and [Environmental Interaction Tasks](#4.3). For the training system that executes these environments, see [Training System](#3).

## Architecture Overview

The task environment system is built on a hierarchical architecture with `BaseTask` as the foundation and `MultiVecTaskPython` providing multi-agent coordination capabilities. All manipulation tasks inherit from this base structure and implement specific observation spaces, action spaces, and reward functions.

### Task Environment Class Hierarchy

```mermaid
graph TB
    BaseTask["BaseTask<br/>Abstract base class"]
    MultiVec["MultiVecTaskPython<br/>Multi-agent wrapper"]
    
    subgraph "Object Manipulation"
        HandOver["ShadowHandOver<br/>Fixed base passing"]
        BottleCap["ShadowHandBottleCap<br/>Bottle cap opening"]
        Scissors["ShadowHandOpenScissors<br/>Cooperative opening"]
        PenCap["ShadowHandPen<br/>Pen cap removal"]
    end
    
    subgraph "Spatial Coordination"
        CatchUnder["ShadowHandCatchUnderarm<br/>Movable base catching"]
        CatchOver["ShadowHandCatchOver2Underarm<br/>Throwing coordination"]
        CatchAbreast["ShadowHandCatchAbreast<br/>Side-by-side passing"]
        TwoCatch["ShadowHandTwoCatchUnderarm<br/>Dual object coordination"]
    end
    
    subgraph "Environmental Interaction"
        DoorOpen["ShadowHandDoorOpen*<br/>Door opening variants"]
        DoorClose["ShadowHandDoorClose*<br/>Door closing variants"]
        Lift["ShadowHandLiftUnderarm<br/>Pot lifting"]
        PushBlock["ShadowHandPushBlock<br/>Block pushing"]
        SwingCup["ShadowHandSwingCup<br/>Cup swinging"]
        BlockStack["ShadowHandBlockStack<br/>Stacking task"]
        PourWater["ShadowHandPourWater<br/>Water pouring"]
        Switch["ShadowHandSwitch<br/>Button pressing"]
        ReOrientation["ShadowHandReOrientation<br/>Object reorientation"]
    end
    
    subgraph "Multi-Task Variants"
        MetaMT4["ShadowHandMetaMT4<br/>2000+ objects"]
        PointCloud["Point Cloud variants<br/>Visual observations"]
    end
    
    BaseTask --> MultiVec
    MultiVec --> HandOver
    MultiVec --> BottleCap
    MultiVec --> Scissors
    MultiVec --> PenCap
    MultiVec --> CatchUnder
    MultiVec --> CatchOver
    MultiVec --> CatchAbreast
    MultiVec --> TwoCatch
    MultiVec --> DoorOpen
    MultiVec --> DoorClose
    MultiVec --> Lift
    MultiVec --> PushBlock
    MultiVec --> SwingCup
    MultiVec --> BlockStack
    MultiVec --> PourWater
    MultiVec --> Switch
    MultiVec --> ReOrientation
    
    HandOver --> MetaMT4
    BottleCap --> MetaMT4
    CatchUnder --> MetaMT4
    
    BaseTask --> PointCloud
```

Sources: [docs/environments.md:1-902]()

## Observation and Action Space Structure

The framework uses a standardized observation and action space structure across all tasks, with variations based on task complexity and hand mobility requirements.

### Standard Observation Space Components

```mermaid
graph TB
    subgraph "Dual Hand State (398 dimensions)"
        RightHand["Right Hand State<br/>Indices 0-198<br/>• DOF positions (0-23)<br/>• DOF velocities (24-47)<br/>• DOF forces (48-71)<br/>• Fingertip data (72-136)<br/>• Fingertip forces (137-166)<br/>• Base pose (167-172)<br/>• Actions (173-198)"]
        
        LeftHand["Left Hand State<br/>Indices 199-397<br/>• DOF positions (199-222)<br/>• DOF velocities (223-246)<br/>• DOF forces (247-270)<br/>• Fingertip data (271-335)<br/>• Fingertip forces (336-365)<br/>• Base pose (366-371)<br/>• Actions (372-397)"]
    end
    
    subgraph "Task-Specific Observations"
        ObjectState["Object State<br/>• Pose (7D)<br/>• Linear velocity (3D)<br/>• Angular velocity (3D)"]
        
        GoalState["Goal State<br/>• Target pose (7D)<br/>• Rotation difference (4D)"]
        
        TaskSpecific["Task-Specific<br/>• Handle positions<br/>• Additional objects<br/>• Environmental features"]
    end
    
    RightHand --> ObjectState
    LeftHand --> ObjectState
    ObjectState --> GoalState
    GoalState --> TaskSpecific
```

### Action Space Variations

| Task Type | Action Dimensions | Description |
|-----------|------------------|-------------|
| Fixed Base | 40 | Joint control only (`ShadowHandOver`) |
| Movable Base | 52 | Joint control + base translation/rotation |
| Multi-Object | 52 | Base mobility for complex coordination |

Sources: [docs/environments.md:9-28](), [docs/environments.md:32-51](), [docs/environments.md:68-91]()

## Task Categories

The manipulation tasks are organized into three primary categories based on their coordination requirements and interaction patterns:

### Object Manipulation Tasks
Tasks involving direct manipulation of objects with specific grasp and manipulation patterns:
- `ShadowHandOver` - Object passing between fixed hands
- `ShadowHandBottleCap` - Bottle cap opening with coordination
- `ShadowHandOpenScissors` - Scissors opening task
- `ShadowHandPen` - Pen cap removal

### Spatial Coordination Tasks
Tasks requiring dynamic spatial coordination and throwing/catching behaviors:
- `ShadowHandCatchUnderarm` - Basic catching with movable base
- `ShadowHandCatchOver2Underarm` - Vertical to horizontal throwing
- `ShadowHandCatchAbreast` - Side-by-side coordination
- `ShadowHandTwoCatchUnderarm` - Dual object simultaneous catching

### Environmental Interaction Tasks
Tasks involving interaction with environmental objects and complex scenes:
- `ShadowHandDoorOpen*` / `ShadowHandDoorClose*` - Door manipulation variants
- `ShadowHandLiftUnderarm` - Pot lifting with dual handles
- `ShadowHandPushBlock` - Block pushing coordination
- `ShadowHandSwingCup` - Cup swinging with rotational control
- `ShadowHandBlockStack` - Precision stacking task
- `ShadowHandPourWater` - Water pouring simulation
- Additional specialized tasks for switches, reorientation, etc.

Sources: [docs/environments.md:29-902]()

## Reward Function Patterns

Most tasks follow common reward function patterns that combine multiple objectives:

### Common Reward Components

```mermaid
graph LR
    subgraph "Distance Rewards"
        PosDist["Position Distance<br/>torch.norm(target_pos - object_pos)"]
        RotDist["Rotation Distance<br/>quat_mul + torch.asin"]
    end
    
    subgraph "Coordination Rewards"
        HandDist["Hand-Object Distance<br/>Fingertip proximity"]
        BimanualCoord["Bimanual Coordination<br/>Both hands engaged"]
    end
    
    subgraph "Task-Specific Rewards"
        TaskSuccess["Task Success<br/>Threshold-based bonuses"]
        ActionPenalty["Action Penalty<br/>Smoothness incentives"]
    end
    
    PosDist --> FinalReward["Final Reward<br/>Exponential combination"]
    RotDist --> FinalReward
    HandDist --> FinalReward
    BimanualCoord --> FinalReward
    TaskSuccess --> FinalReward
    ActionPenalty --> FinalReward
```

### Typical Reward Formula Pattern
```python
# Common pattern across tasks
goal_dist = torch.norm(target_pos - object_pos, p=2, dim=-1)
quat_diff = quat_mul(object_rot, quat_conjugate(target_rot))
rot_dist = 2.0 * torch.asin(torch.clamp(torch.norm(quat_diff[:, 0:3], p=2, dim=-1), max=1.0))
reward = torch.exp(-0.2*(goal_dist * dist_reward_scale + rot_dist))
```

Sources: [docs/environments.md:52-63](), [docs/environments.md:94-104](), [docs/environments.md:135-146]()

## Task Registration and Usage

Tasks are registered through the task parsing system and can be accessed via command line interface or Python API:

### Command Line Usage
```bash
# Single task execution
python train.py --task=ShadowHandOver --algo=ppo

# Multi-task training
python train.py --task=ShadowHandMetaMT4 --algo=mtppo
```

### Python API Usage
```python
import bidexhands
env = bidexhands.make(task="ShadowHandCatchUnderarm", 
                      num_envs=1024, 
                      sim_device="cuda:0")
```

The task registration system supports both individual task execution and multi-task scenarios with thousands of object variations for generalization research.

Sources: [docs/environments.md:32](), [docs/environments.md:68](), [docs/environments.md:109]()

---

