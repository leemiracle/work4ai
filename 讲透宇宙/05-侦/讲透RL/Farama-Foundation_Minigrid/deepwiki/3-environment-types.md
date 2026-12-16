<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Minigrid · page 3 Environment Types · fetched 2026-11-13 -->

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [minigrid/envs/babyai/goto.py](minigrid/envs/babyai/goto.py)
- [minigrid/envs/babyai/open.py](minigrid/envs/babyai/open.py)
- [minigrid/envs/babyai/other.py](minigrid/envs/babyai/other.py)
- [minigrid/envs/babyai/pickup.py](minigrid/envs/babyai/pickup.py)
- [minigrid/envs/babyai/putnext.py](minigrid/envs/babyai/putnext.py)
- [minigrid/envs/babyai/synth.py](minigrid/envs/babyai/synth.py)
- [minigrid/envs/babyai/unlock.py](minigrid/envs/babyai/unlock.py)
- [minigrid/envs/blockedunlockpickup.py](minigrid/envs/blockedunlockpickup.py)
- [minigrid/envs/distshift.py](minigrid/envs/distshift.py)
- [minigrid/envs/doorkey.py](minigrid/envs/doorkey.py)
- [minigrid/envs/fetch.py](minigrid/envs/fetch.py)
- [minigrid/envs/keycorridor.py](minigrid/envs/keycorridor.py)
- [minigrid/envs/lavagap.py](minigrid/envs/lavagap.py)
- [minigrid/envs/obstructedmaze.py](minigrid/envs/obstructedmaze.py)
- [minigrid/envs/unlock.py](minigrid/envs/unlock.py)

</details>



This page provides an overview of the different types of environments available in the Minigrid library. Minigrid offers a diverse collection of discrete grid-world environments for reinforcement learning research, each designed with specific challenges and learning objectives. For information about using these environments in your code, see [Usage Guide](#4).

## Overview of Environment Categories

Minigrid environments can be broadly classified into two major groups:

1. **Minigrid Environments**: The original collection of grid-world environments featuring a triangle-shaped agent that navigates 2D maps with various obstacles and objectives.

2. **BabyAI Environments**: A set of environments derived from Minigrid, designed specifically for research on grounded language learning with synthetic natural-looking instructions.

```mermaid
graph TD
    subgraph "Environment Types"
        MG["Minigrid Environments"]
        BA["BabyAI Environments"]
        
        MG --> SimpleGrid["Simple Grid Environments"]
        MG --> MultiRoom["Multi-Room Environments"]
        
        BA --> Language["Language-based Instruction Environments"]
        
        SimpleGrid --> SimpleEnv["Empty, CrossingEnv, DynamicObstacles"]
        SimpleGrid --> DoorKey["DoorKey, UnlockPickup"]
        SimpleGrid --> ObstacleEnv["LavaGap, DistShift"]
        SimpleGrid --> FetchEnv["Fetch"]
        
        MultiRoom --> MM["MultiRoom"]
        MultiRoom --> FM["FourRooms"]
        MultiRoom --> OM["ObstructedMaze"]
        
        Language --> Goto["GoTo (navigation)"]
        Language --> Pickup["Pickup (object interaction)"]
        Language --> PutNext["PutNext (object placement)"]
        Language --> Open["Open (door interaction)"]
        Language --> Unlock["Unlock (key usage)"]
        Language --> Synth["Synth (combined tasks)"]
    end
```

Sources: [README.md:26-34]()

## Environment Architecture

All Minigrid environments inherit from the core `MiniGridEnv` class, which provides the basic functionality for grid-world environments. The `RoomGrid` class extends this to create environments with multiple connected rooms.

```mermaid
classDiagram
    class MiniGridEnv {
        +Grid grid
        +Agent agent_pos, agent_dir
        +Mission mission
        +reset()
        +step(action)
        +_gen_grid(width, height)
    }
    
    class RoomGrid {
        +rooms[][]
        +room_size
        +add_door(i, j, dir)
        +add_object(i, j, kind, color)
        +connect_all()
        +connect_rooms(room1, room2)
    }
    
    class SimpleGridEnv {
        +_gen_grid(width, height)
    }
    
    class RoomGridLevel {
        +RoomGrid roomgrid
        +gen_mission()
    }
    
    MiniGridEnv <|-- RoomGrid
    MiniGridEnv <|-- SimpleGridEnv
    RoomGrid <|-- RoomGridLevel
    
    class DoorKeyEnv {
        +_gen_grid(width, height)
    }
    
    class LavaGapEnv {
        +_gen_grid(width, height)
    }
    
    class ObstructedMazeEnv {
        +_gen_grid(width, height)
        +add_door(i, j, door_idx, color, locked, key_in_box, blocked)
    }
    
    SimpleGridEnv <|-- DoorKeyEnv
    SimpleGridEnv <|-- LavaGapEnv
    RoomGrid <|-- ObstructedMazeEnv
    
    class BabyAIEnv {
        +instrs
        +gen_mission()
    }
    
    RoomGridLevel <|-- BabyAIEnv
```

Sources: [minigrid/envs/doorkey.py:9-99](), [minigrid/envs/obstructedmaze.py:9-196](), [minigrid/envs/lavagap.py:11-135]()

## Simple Grid Environments

Simple Grid Environments are the basic building blocks of Minigrid. They typically consist of a single room or simple layout with specific challenges.

### Key Characteristics

- Usually a single room or simple layout
- Focused on a specific challenge or skill (navigation, key usage, obstacle avoidance)
- Often used as building blocks for more complex environments

### Common Simple Grid Environments

| Environment | Description | Key Challenge |
|-------------|-------------|---------------|
| DoorKey | Agent must find a key to unlock a door and reach the goal | Sparse reward problem requiring planning |
| LavaGap | Agent must navigate through a narrow gap in deadly lava | Safety exploration, risk assessment |
| DistShift | Agent must reach goal while avoiding lava, with two variants for testing generalization | Generalization testing |
| Fetch | Agent must pick up a specific object described in the mission | Following instructions |

### Example: DoorKey Environment

The DoorKey environment is a classic example that requires the agent to find a key, unlock a door, and navigate to the goal.

```mermaid
graph TD
    subgraph "DoorKey Environment Flow"
        A["Environment Initialization"] --> B["Generate Grid with Wall, Door, Key"]
        B --> C["Agent Takes Action"]
        C --> D{"Agent Picked Up Key?"}
        D -->|"No"| C
        D -->|"Yes"| E{"Agent Unlocked Door?"}
        E -->|"No"| C
        E -->|"Yes"| F{"Agent Reached Goal?"}
        F -->|"No"| C
        F -->|"Yes"| G["Episode Success"]
    end
```

Sources: [minigrid/envs/doorkey.py:9-99](), [minigrid/envs/lavagap.py:11-135](), [minigrid/envs/distshift.py:9-120](), [minigrid/envs/fetch.py:10-175]()

## Multi-Room Environments

Multi-room environments feature multiple connected rooms that the agent must navigate between to complete its objective. These environments test an agent's exploration and navigation capabilities in more complex spaces.

### Key Characteristics

- Multiple connected rooms
- Requires navigation between rooms to complete objectives
- Often involves unlocking doors and solving puzzles across rooms
- Tests longer-horizon planning and exploration

### Common Multi-Room Environments

| Environment | Description | Key Challenge |
|-------------|-------------|---------------|
| MultiRoom | Multiple rooms connected by doors with random layouts | Exploration and navigation |
| ObstructedMaze | Agent must find a key, navigate around obstacles, unlock doors, and reach a goal | Complex puzzle solving with sequential steps |
| KeyCorridor | Agent must find a key in one room to unlock a door in another | Exploration and memory |
| BlockedUnlockPickup | Agent must move a blocking object, get a key, unlock a door, and pick up an object | Sequential problem-solving |

### Example: ObstructedMaze Environment

The ObstructedMaze environment presents a complex challenge where the agent must navigate a maze with locked doors, find keys (sometimes hidden in boxes), and deal with obstacles blocking doors.

```mermaid
graph TD
    subgraph "ObstructedMaze Environment Structure"
        A["Initialize Environment"] --> B["Generate Room Grid"]
        B --> C["Add Locked Doors"]
        C --> D["Add Keys (Possibly in Boxes)"]
        D --> E["Add Blocking Balls"]
        E --> F["Place Goal Object"]
        F --> G["Agent Explores"]
        G --> H{"Find Key?"}
        H -->|"No"| G
        H -->|"Yes"| I{"Clear Obstacles?"}
        I -->|"No"| G
        I -->|"Yes"| J{"Unlock Door?"}
        J -->|"No"| G
        J -->|"Yes"| K{"Reach Goal Object?"}
        K -->|"No"| G
        K -->|"Yes"| L["Episode Success"]
    end
```

Sources: [minigrid/envs/obstructedmaze.py:9-271](), [minigrid/envs/keycorridor.py:8-137](), [minigrid/envs/blockedunlockpickup.py:9-116](), [minigrid/envs/unlock.py:7-97]()

## BabyAI Language Environments

BabyAI environments extend Minigrid with a focus on language-grounded reinforcement learning. These environments provide the agent with natural language instructions that specify the task to be completed.

### Key Characteristics

- Natural language instructions guide the agent
- Instructions may specify objects, actions, and spatial relationships
- Environments test language understanding and following
- Often involve multiple steps or complex reasoning

### Mission Space to Environment Mapping

```mermaid
graph LR
    subgraph "Natural Language to Environment Action Flow"
        A["Mission String"] --> B["Instruction Parsing"]
        B --> C["Instruction Verification"]
        C --> D["Environment Observation"]
        D --> E["Agent Policy"]
        E --> F["Action Selection"]
        F --> G["Environment Update"]
        G --> D
    end
```

### Common BabyAI Environment Types

| Environment Type | Example Mission | Primary Challenge |
|------------------|----------------|-------------------|
| GoTo | "go to the red ball" | Navigation to specific objects |
| Pickup | "pick up the green key" | Object interaction and identification |
| Open | "open the blue door" | Interacting with specific environmental elements |
| PutNext | "put the red ball next to the blue box" | Object placement and spatial reasoning |
| Unlock | "unlock the yellow door" | Complex sequential actions |
| Synth | Combined instructions of various types | Following complex instruction sequences |

### BabyAI Environment Structure

BabyAI environments use a specialized `RoomGridLevel` class that extends `RoomGrid` with additional functionality for instruction-following tasks.

```mermaid
graph TD
    subgraph "BabyAI Environment Architecture"
        A["RoomGridLevel"] --> B["Environment Types"]
        
        B --> C["GoTo Environments"]
        B --> D["Pickup Environments"]
        B --> E["Open Environments"]
        B --> F["PutNext Environments"]
        B --> G["Unlock Environments"]
        B --> H["Synth Environments"]
        
        C --> C1["GoToRedBall"]
        C --> C2["GoToObj"]
        C --> C3["GoToLocal"]
        C --> C4["GoToObjDoor"]
        
        D --> D1["Pickup"]
        D --> D2["UnblockPickup"]
        D --> D3["PickupLoc"]
        
        E --> E1["Open"]
        E --> E2["OpenDoor"]
        E --> E3["OpenTwoDoors"]
        
        F --> F1["PutNextLocal"]
        F --> F2["PutNext"]
        
        G --> G1["Unlock"]
        G --> G2["UnlockPickup"]
        G --> G3["BlockedUnlockPickup"]
        
        H --> H1["Synth"]
        H --> H2["SynthLoc"]
        H --> H3["SynthSeq"]
        H --> H4["BossLevel"]
    end
```

Sources: [minigrid/envs/babyai/goto.py:13-816](), [minigrid/envs/babyai/pickup.py:13-363](), [minigrid/envs/babyai/open.py:19-424](), [minigrid/envs/babyai/putnext.py:12-203](), [minigrid/envs/babyai/unlock.py:14-473](), [minigrid/envs/babyai/synth.py:12-577]()

### Example: Instruction Following in GoTo Environment

```mermaid
flowchart TD
    subgraph "Instruction Following Process"
        A["Mission: 'go to the red ball'"] --> B["Environment Creation"]
        B --> C["Parse Instruction"]
        C --> D["Identify Target Object (red ball)"]
        D --> E["Agent Observes Environment"]
        E --> F["Agent Navigates"]
        F --> G{"Agent at Target?"}
        G -->|"No"| E
        G -->|"Yes"| H["Success"]
    end
```

The GoTo environments require the agent to navigate to a specific object described in the mission. The environment verifies success when the agent is adjacent to the target object.

Sources: [minigrid/envs/babyai/goto.py:13-816]()

## Complexity Progression and Curriculum Learning

Minigrid environments are designed to support curriculum learning, with a progression from simple to complex tasks. This allows researchers to train agents on increasingly difficult challenges.

```mermaid
graph LR
    subgraph "Curriculum Progression"
        A["Simple Navigation: Empty"] --> B["Basic Object Interaction: DoorKey"]
        B --> C["Multi-Room Navigation: MultiRoom"]
        C --> D["Complex Puzzles: ObstructedMaze"]
        D --> E["Language Understanding: BabyAI GoTo"]
        E --> F["Complex Language Tasks: BabyAI Synth"]
    end
```

For the most complex environments, like BabyAI BossLevel, agents need to understand complex language instructions and perform sequences of actions involving multiple objects and rooms.

Sources: [minigrid/envs/babyai/synth.py:388-577](), [README.md:26-34]()

## Environment Registration System

All environments are registered with Gymnasium, allowing them to be created using the standard `gym.make()` API. The registration system uses a naming convention to identify different environment variants.

### Naming Convention for Registered Environments

- Minigrid environments: `MiniGrid-[EnvName]-[Parameters]-v0`
- BabyAI environments: `BabyAI-[EnvName]-v0`

For example:
- `MiniGrid-DoorKey-8x8-v0`: An 8x8 grid with the DoorKey environment
- `BabyAI-GoToRedBall-v0`: A BabyAI environment where the agent needs to go to a red ball

Most environments have multiple registered configurations with different parameters (like size, number of rooms, etc.).

Sources: [minigrid/envs/doorkey.py:55-58](), [minigrid/envs/babyai/goto.py:59-67]()

## Custom Environment Creation

Researchers can create custom environments by extending the `MiniGridEnv` class or one of its subclasses. The main requirements are to implement the `_gen_grid` method to define the environment layout and override the `step` method if needed to define custom reward and termination conditions.

Creating a custom environment typically involves:
1. Inheriting from `MiniGridEnv` or a subclass
2. Defining a mission space
3. Implementing the `_gen_grid` method to create the environment layout
4. Optionally overriding the `step` method to define custom dynamics

For more details on creating custom environments, see [Creating Custom Environments](#3.4).

Sources: [minigrid/envs/doorkey.py:9-99](), [minigrid/envs/obstructedmaze.py:9-271]()

---

