<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ravens · page 5 Manipulation Tasks · fetched 2026-11-24 -->

# Manipulation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/tasks/align_box_corner.py](ravens/tasks/align_box_corner.py)
- [ravens/tasks/place_red_in_green.py](ravens/tasks/place_red_in_green.py)

</details>



This document covers the manipulation tasks available in the Ravens framework, which define the specific robotic manipulation problems that agents can learn to solve. Tasks specify object arrangements, goal conditions, and reward structures for training and evaluation.

For information about the task execution framework and environment integration, see [Task Framework](#2.2). For details about agent training on these tasks, see [Learning Agents](#4).

## Task System Architecture

The Ravens task system is built around a hierarchical class structure where all manipulation tasks inherit from a common `Task` base class. Each task defines its own object placement, goal conditions, and success criteria.

```mermaid
classDiagram
    class Task {
        +reset(env)
        +get_random_pose(env, size)
        +add_goal(goal_spec)
        +goals: List
        +max_steps: int
        +pos_eps: float
    }
    
    class PlaceRedInGreen {
        +max_steps: 10
        +pos_eps: 0.05
        +reset(env)
        +"Sorting red blocks into green bowls"
    }
    
    class AlignBoxCorner {
        +max_steps: 3
        +reset(env)
        +fill_template(template, replace)
        +"Align box with corner fixture"
    }
    
    class AssemblingKits {
        +reset(env)
        +"Multi-object assembly tasks"
    }
    
    class TowersOfHanoi {
        +reset(env)
        +"Classic puzzle with disks"
    }
    
    Task <|-- PlaceRedInGreen
    Task <|-- AlignBoxCorner
    Task <|-- AssemblingKits
    Task <|-- TowersOfHanoi
```

**Sources:** [ravens/tasks/place_red_in_green.py:25-32](), [ravens/tasks/align_box_corner.py:25-31]()

## Task Categories

Ravens provides manipulation tasks across several categories of increasing complexity:

| Category | Description | Example Tasks | Characteristics |
|----------|-------------|---------------|-----------------|
| **Basic Manipulation** | Fundamental pick-and-place operations | `PlaceRedInGreen`, `AlignBoxCorner` | Single-step goals, color/shape matching |
| **Assembly Tasks** | Multi-object construction and fitting | `BlockInsertion`, `AssemblingKits` | Precise positioning, multi-step sequences |
| **Stacking Tasks** | Vertical arrangement and balancing | `TowersOfHanoi`, `StackBlockPyramid` | Sequential dependencies, stability |
| **Logistics Tasks** | Warehouse and packing operations | `PackingBoxes`, `Palletizing` | Spatial reasoning, efficiency optimization |

For detailed documentation of specific task categories, see [Basic Manipulation Tasks](#5.1), [Assembly and Stacking Tasks](#5.2), and [Logistics and Packing Tasks](#5.3).

## Task Reset and Object Placement

Every task implements a `reset(env)` method that defines the initial scene configuration. This method follows a consistent pattern of object placement and goal specification:

```mermaid
flowchart TD
    A["Task.reset(env)"] --> B["super().reset(env)"]
    B --> C["Determine object counts<br/>(randomized)"]
    C --> D["Place fixed objects<br/>(bowls, fixtures)"]
    D --> E["Place moveable objects<br/>(blocks, tools)"]
    E --> F["Add distractor objects<br/>(optional)"]
    F --> G["Define goals<br/>self.goals.append()"]
    
    subgraph "Object Placement Methods"
        H["get_random_pose(env, size)"]
        I["env.add_object(urdf, pose)"]
        J["fill_template(template, params)"]
    end
    
    D --> H
    E --> H
    H --> I
    J --> I
```

**Sources:** [ravens/tasks/place_red_in_green.py:33-78](), [ravens/tasks/align_box_corner.py:32-72]()

## Goal System Architecture

Tasks define success conditions through a structured goal system that specifies object relationships and target configurations:

```mermaid
graph LR
    subgraph "Goal Specification"
        A["objects: List[Tuple]<br/>Objects to manipulate"]
        B["matches: np.ndarray<br/>Valid target assignments"]  
        C["poses: List[Tuple]<br/>Target poses/positions"]
        D["rotations: bool<br/>Rotation constraints"]
        E["metric: str<br/>Success criteria"]
    end
    
    subgraph "Goal Types"
        F["'pose'<br/>Exact positioning"]
        G["'zone'<br/>Region containment"]
        H["'distance'<br/>Proximity matching"]
    end
    
    A --> I["self.goals.append()"]
    B --> I
    C --> I
    D --> I
    E --> I
    
    E --> F
    E --> G
    E --> H
```

The goal specification follows this pattern in the code:
```python
self.goals.append((objects, matches, poses, rotations, matching, metric, params, step))
```

**Sources:** [ravens/tasks/place_red_in_green.py:56-58](), [ravens/tasks/align_box_corner.py:69-72]()

## Task Implementation Patterns

### Randomization and Variability

Tasks incorporate randomization to create diverse training scenarios:

- **Object Counts**: `np.random.randint(1, 4)` for variable numbers of objects
- **Poses**: `get_random_pose(env, size)` for spatial randomization  
- **Colors**: Random assignment from `utils.COLORS` palettes
- **Distractors**: Additional objects that increase visual complexity

### Template-Based Object Generation

Complex tasks use URDF templates for procedural object creation:

```mermaid
graph LR
    A["Template URDF<br/>'box-template.urdf'"] --> B["fill_template(template, params)"]
    B --> C["Generated URDF<br/>Specific dimensions"]
    C --> D["env.add_object(urdf, pose)"]
    D --> E["Object in simulation"]
    E --> F["os.remove(urdf)<br/>Cleanup temp file"]
```

**Sources:** [ravens/tasks/align_box_corner.py:42-47](), [ravens/tasks/align_box_corner.py:62-66]()

### Multi-Pose Goals

Advanced tasks define multiple valid target configurations:

```python
# Multiple valid poses for box alignment
poses = [corner_pose, pose1, pose2, pose3]  # 4 valid orientations
matches = np.int32([[1, 1, 1, 1]])  # All poses are valid targets
```

This allows tasks to have multiple correct solutions, making them more robust and realistic.

**Sources:** [ravens/tasks/align_box_corner.py:69-72]()

## Oracle Integration

Tasks work seamlessly with oracle agents that provide expert demonstrations for training. The task's goal specification directly informs the oracle's action selection, creating a tight coupling between task definition and expert behavior.

```mermaid
sequenceDiagram
    participant Oracle as "Oracle Agent"
    participant Task as "Task Instance"
    participant Env as "Environment"
    
    Oracle->>Task: "Query goal information"
    Task->>Oracle: "Return goal poses/objects"
    Oracle->>Oracle: "Compute optimal action"
    Oracle->>Env: "Execute action"
    Env->>Task: "Check goal completion"
    Task->>Oracle: "Return reward/success"
```

This integration enables automatic generation of training demonstrations for any task without manual programming of expert policies.

**Sources:** [ravens/tasks/place_red_in_green.py:56-58](), [ravens/tasks/align_box_corner.py:69-72]()

---

