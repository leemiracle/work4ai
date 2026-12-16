<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/D4RL · page 3 Environment Domains · fetched 2026-11-13 -->

# Environment Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/__init__.py](d4rl/__init__.py)

</details>



This document provides an overview of the different categories of environments available in D4RL, organized by domain and functionality. Each domain represents a distinct category of offline reinforcement learning tasks with associated datasets.

For detailed information about specific environment implementations, see [Locomotion Environments](#3.1), [Manipulation Environments](#3.2), and [Driving and Traffic Environments](#3.3). For physics engine specifics, see [Physics Engine Support](#3.4).

## Domain Architecture Overview

D4RL organizes environments into distinct domains based on task type and physics requirements. Each domain is implemented as a separate Python module with its own registration system and dependencies.

### D4RL Domain Structure

```mermaid
graph TD
    subgraph "MuJoCo-Based Domains"
        A["d4rl.locomotion"]
        B["d4rl.hand_manipulation_suite"]
        C["d4rl.pointmaze"]
        D["d4rl.gym_minigrid"]
        E["d4rl.gym_mujoco"]
        F["d4rl.kitchen"]
    end
    
    subgraph "Specialized Simulation Domains"
        G["d4rl.flow"]
        H["d4rl.carla"]
    end
    
    subgraph "PyBullet-Based Domains"
        I["d4rl.gym_bullet"]
        J["d4rl.pointmaze_bullet"]
    end
    
    subgraph "Core Infrastructure"
        K["d4rl.__init__"]
        L["OfflineEnv"]
        M["gym.register()"]
    end
    
    K --> A
    K --> B
    K --> C
    K --> D
    K --> E
    K --> F
    K --> G
    K --> H
    K --> I
    K --> J
    
    A --> L
    B --> L
    C --> L
    D --> L
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    
    L --> M
```

Sources: [d4rl/__init__.py:19-57]()

## Core Domain Categories

D4RL environments are organized into several primary domains, each targeting different aspects of offline reinforcement learning research:

| Domain | Module | Description | Physics Engine |
|--------|--------|-------------|----------------|
| **Locomotion** | `d4rl.locomotion` | Navigation and maze-solving tasks | MuJoCo |
| **Manipulation** | `d4rl.hand_manipulation_suite` | Robotic hand manipulation tasks | MuJoCo |
| **Kitchen Tasks** | `d4rl.kitchen` | Multi-task kitchen manipulation | MuJoCo |
| **Point Navigation** | `d4rl.pointmaze` | 2D navigation and pathfinding | MuJoCo |
| **Grid Worlds** | `d4rl.gym_minigrid` | Discrete grid-based environments | MuJoCo |
| **Classic Control** | `d4rl.gym_mujoco` | Standard MuJoCo locomotion tasks | MuJoCo |
| **Traffic Control** | `d4rl.flow` | Traffic simulation and control | SUMO |
| **Autonomous Driving** | `d4rl.carla` | Urban driving scenarios | CARLA |
| **Bullet Locomotion** | `d4rl.gym_bullet` | PyBullet-based locomotion | PyBullet |
| **Bullet Navigation** | `d4rl.pointmaze_bullet` | PyBullet point navigation | PyBullet |

### Import Structure and Dependencies

```mermaid
graph TD
    subgraph "Primary Import Groups"
        A["MuJoCo Environments"]
        B["Flow Environments"]
        C["Kitchen Environments"]
        D["CARLA Environments"]
        E["Bullet Environments"]
    end
    
    subgraph "MuJoCo Group Modules"
        A --> F["d4rl.locomotion"]
        A --> G["d4rl.hand_manipulation_suite"]
        A --> H["d4rl.pointmaze"]
        A --> I["d4rl.gym_minigrid"]
        A --> J["d4rl.gym_mujoco"]
    end
    
    subgraph "Specialized Modules"
        B --> K["d4rl.flow"]
        C --> L["d4rl.kitchen"]
        D --> M["d4rl.carla"]
    end
    
    subgraph "Bullet Group Modules"
        E --> N["d4rl.gym_bullet"]
        E --> O["d4rl.pointmaze_bullet"]
    end
    
    subgraph "Error Handling"
        P["SUPPRESS_MESSAGES"]
        Q["ImportError handling"]
    end
    
    F --> Q
    G --> Q
    H --> Q
    I --> Q
    J --> Q
    K --> Q
    L --> Q
    M --> Q
    N --> Q
    O --> Q
    
    P --> Q
```

Sources: [d4rl/__init__.py:15-57]()

## Domain Characteristics

### Task Complexity Distribution

Each domain addresses different aspects of offline RL challenges:

- **Locomotion Domains**: Focus on navigation, pathfinding, and motor control
- **Manipulation Domains**: Target dexterous control and multi-object interaction
- **Autonomous Systems**: Address real-world applications like driving and traffic control
- **Grid-Based Domains**: Provide discrete action spaces for algorithmic development

### Physics Engine Requirements

The domains are distributed across different physics engines based on their simulation needs:

```mermaid
graph LR
    subgraph "MuJoCo Physics"
        A["locomotion"]
        B["hand_manipulation_suite"]
        C["pointmaze"]
        D["gym_minigrid"]
        E["gym_mujoco"]
        F["kitchen"]
    end
    
    subgraph "PyBullet Physics"
        G["gym_bullet"]
        H["pointmaze_bullet"]
    end
    
    subgraph "Specialized Simulators"
        I["flow (SUMO)"]
        J["carla (CARLA)"]
    end
    
    subgraph "Registration System"
        K["gym.register()"]
        L["OfflineEnv wrapper"]
    end
    
    A --> L
    B --> L
    C --> L
    D --> L
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    
    L --> K
```

Sources: [d4rl/__init__.py:19-57]()

## Environment Registration Pattern

All domains follow a consistent registration pattern where each module registers its environments with the Gym registry during import. This enables access through the standard `gym.make()` interface while maintaining domain-specific implementations.

The registration process involves:
1. **Module Import**: Domain modules are imported in `d4rl.__init__.py`
2. **Automatic Registration**: Each module registers its environments during import
3. **Error Handling**: Import failures are caught and reported with domain-specific messages
4. **Environment Wrapping**: All environments are made available as `OfflineEnv` instances

This architecture allows D4RL to support diverse simulation backends while maintaining a unified interface for offline RL research.

Sources: [d4rl/__init__.py:1-57]()

---

