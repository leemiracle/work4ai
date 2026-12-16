<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacGymEnvs · page 4 Environment Tasks · fetched 2026-11-13 -->

# Environment Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/domain_randomization.md](docs/domain_randomization.md)
- [docs/rl_examples.md](docs/rl_examples.md)
- [isaacgymenvs/tasks/allegro_hand.py](isaacgymenvs/tasks/allegro_hand.py)
- [isaacgymenvs/tasks/anymal_terrain.py](isaacgymenvs/tasks/anymal_terrain.py)
- [isaacgymenvs/tasks/ball_balance.py](isaacgymenvs/tasks/ball_balance.py)
- [isaacgymenvs/tasks/cartpole.py](isaacgymenvs/tasks/cartpole.py)
- [isaacgymenvs/tasks/franka_cabinet.py](isaacgymenvs/tasks/franka_cabinet.py)
- [isaacgymenvs/tasks/ingenuity.py](isaacgymenvs/tasks/ingenuity.py)
- [isaacgymenvs/tasks/shadow_hand.py](isaacgymenvs/tasks/shadow_hand.py)

</details>



This page provides an overview of the various environment tasks available in IsaacGymEnvs. Environment tasks are the core simulation environments used for reinforcement learning, each implementing specific physics-based challenges with custom observations, actions, rewards, and reset conditions. For information about domain randomization techniques that can be applied to these tasks, see [Domain Randomization](#5). For details on the base task architecture, see [VecTask Class](#3.2).

## Task Architecture

Environment tasks in IsaacGymEnvs are implementations of the `VecTask` base class, each creating a specific simulation environment with unique properties and learning objectives. Each task follows a common structure while defining its specific simulation details.

```mermaid
classDiagram
    class VecTask {
        <<Abstract Base Class>>
        +create_sim()
        +reset_idx(env_ids)
        +pre_physics_step(actions)
        +post_physics_step()
        +compute_observations()
        +compute_reward(actions)
    }
    
    VecTask <|-- LocomotionTasks
    VecTask <|-- ManipulationTasks
    VecTask <|-- ControlTasks
    VecTask <|-- FactoryTasks
    
    LocomotionTasks <|-- Ant
    LocomotionTasks <|-- Humanoid
    LocomotionTasks <|-- AnymalTerrain
    
    ManipulationTasks <|-- ShadowHand
    ManipulationTasks <|-- AllegroHand
    
    ControlTasks <|-- Cartpole
    ControlTasks <|-- BallBalance
    
    FactoryTasks <|-- IndustReal
```

Sources: [isaacgymenvs/tasks/base/vec_task.py](), [isaacgymenvs/tasks/allegro_hand.py:41-604](), [isaacgymenvs/tasks/anymal_terrain.py:43-475]()

## Task Lifecycle

Each environment task follows a common execution pattern during reinforcement learning. The diagram below shows the typical lifecycle of a task and the key methods that are called at each stage.

```mermaid
flowchart TD
    subgraph "Initialization"
        A["Initialize Task"] --> B["create_sim()"]
        B --> C["_create_ground_plane()"]
        C --> D["_create_envs()"]
    end
    
    subgraph "Training Loop"
        E["reset_idx()"] --> F["pre_physics_step(actions)"]
        F --> G["Physics Simulation Step"]
        G --> H["post_physics_step()"]
        H --> I["compute_observations()"]
        I --> J["compute_reward()"]
        J --> K["Check reset conditions"]
        K --> E
    end
    
    subgraph "Tensors"
        L["Actor Root State Tensor"]
        M["DOF State Tensor"]
        N["Rigid Body State Tensor"]
        O["Force Sensor Tensor"]
    end
    
    D --> E
    L --> I
    M --> I
    N --> I
    O --> I
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:198-302](), [isaacgymenvs/tasks/anymal_terrain.py:163-205](), [isaacgymenvs/tasks/shadow_hand.py:203-414]()

## Categories of Environment Tasks

IsaacGymEnvs provides a diverse range of environment tasks that can be grouped into the following categories:

### Locomotion Tasks

Locomotion tasks focus on training agents to control robotic systems for efficient movement across various terrains. These tasks typically involve developing gaits and balance control for legged robots.

**Key examples:**
- **Ant**: Trains a quadruped robot to run forward as fast as possible
- **Humanoid**: Similar to Ant but with a bipedal humanoid model
- **AnymalTerrain**: Trains the ANYmal quadruped to traverse rough terrain with advanced sim-to-real capabilities

```mermaid
graph TD
    subgraph "Locomotion Tasks"
        direction LR
        A["Ant"] --> |"Observations"| A1["DOF states, root states, forces"]
        A --> |"Actions"| A2["Joint torques"]
        A --> |"Reward"| A3["Forward velocity, energy efficiency"]
        
        H["Humanoid"] --> |"Observations"| H1["DOF states, root states, forces"]
        H --> |"Actions"| H2["Joint torques"]
        H --> |"Reward"| H3["Forward velocity, energy efficiency"]
        
        AT["AnymalTerrain"] --> |"Observations"| AT1["DOF states, terrain height, gravity"]
        AT --> |"Actions"| AT2["Joint targets"]
        AT --> |"Reward"| AT3["Velocity tracking, energy efficiency"]
        
        I["Ingenuity"] --> |"Observations"| I1["Root state"]
        I --> |"Actions"| I2["Rotor thrust forces"]
        I --> |"Reward"| I3["Position and orientation"]
    end
```

Sources: [docs/rl_examples.md:34-67](), [docs/rl_examples.md:68-89](), [docs/rl_examples.md:207-232](), [isaacgymenvs/tasks/anymal_terrain.py:43-467]()

### Manipulation Tasks

Manipulation tasks involve controlling robotic hands or arms to interact with objects. These tasks range from simple grasping to complex dexterous manipulation.

**Key examples:**
- **ShadowHand**: Trains a dexterous Shadow Hand to manipulate objects (cube, egg, or pen)
- **AllegroHand**: Similar to Shadow Hand but using the Allegro hand model
- **FrankaCabinet**: Trains a Franka arm to open a cabinet drawer

```mermaid
graph TD
    subgraph "Manipulation Tasks"
        direction LR
        SH["ShadowHand"] --> |"Observations"| SH1["Hand DOF states, object pose, fingertip states"]
        SH --> |"Actions"| SH2["Joint position targets"]
        SH --> |"Reward"| SH3["Object orientation matching, contact forces"]
        
        AH["AllegroHand"] --> |"Observations"| AH1["Hand DOF states, object pose"]
        AH --> |"Actions"| AH2["Joint position targets"]
        AH --> |"Reward"| AH3["Object orientation matching"]
        
        FC["FrankaCabinet"] --> |"Observations"| FC1["Arm DOF states, cabinet state, grasp positions"]
        FC --> |"Actions"| FC2["Arm joint position targets"]
        FC --> |"Reward"| FC3["Drawer opening distance"]
    end
```

Sources: [docs/rl_examples.md:91-176](), [docs/rl_examples.md:179-190](), [docs/rl_examples.md:298-315](), [isaacgymenvs/tasks/shadow_hand.py:42-505](), [isaacgymenvs/tasks/allegro_hand.py:41-201](), [isaacgymenvs/tasks/franka_cabinet.py:39-378]()

### Control Tasks

Control tasks focus on fundamental control problems, generally simpler than locomotion or manipulation tasks. They serve as excellent starting points for understanding RL in physics simulations.

**Key examples:**
- **Cartpole**: The classic inverted pendulum problem
- **BallBalance**: Control a table to balance a ball on its surface

```mermaid
graph TD
    subgraph "Control Tasks"
        direction LR
        CP["Cartpole"] --> |"Observations"| CP1["Cart position/velocity, pole angle/velocity"]
        CP --> |"Actions"| CP2["Cart force"]
        CP --> |"Reward"| CP3["Pole balance, minimal movement"]
        
        BB["BallBalance"] --> |"Observations"| BB1["Table DOF states, ball position/velocity, sensor data"]
        BB --> |"Actions"| BB2["Table leg position targets"]
        BB --> |"Reward"| BB3["Ball distance from center"]
    end
```

Sources: [docs/rl_examples.md:271-282](), [docs/rl_examples.md:284-297](), [isaacgymenvs/tasks/cartpole.py:36-196](), [isaacgymenvs/tasks/ball_balance.py:57-466]()

### Factory and Industrial Tasks

These tasks focus on industrial robot applications, particularly assembly tasks that require precise manipulation and contact-rich interactions.

**Key examples:**
- **Factory**: Tasks for robotic assembly including nut-bolt pick, place, and screwing
- **IndustReal**: Industrial robot tasks with transfer from simulation to reality

```mermaid
graph TD
    subgraph "Factory Tasks"
        direction LR
        F1["FactoryTaskNutBoltPick"] --> |"Observations"| F1_1["Robot states, object poses"]
        F1 --> |"Actions"| F1_2["Robot joint commands"]
        F1 --> |"Reward"| F1_3["Grasp success, alignment"]
        
        F2["FactoryTaskNutBoltPlace"] --> |"Observations"| F2_1["Robot states, object poses"]
        F2 --> |"Actions"| F2_2["Robot joint commands"]
        F2 --> |"Reward"| F2_3["Placement success, alignment"]
        
        IR["IndustReal"] --> |"Observations"| IR1["Robot states, object poses"]
        IR --> |"Actions"| IR2["Robot joint commands"]
        IR --> |"Reward"| IR3["Assembly success, contact forces"]
    end
```

Sources: [docs/rl_examples.md:400-428](), [docs/rl_examples.md:517-562]()

### Motion-Based Tasks

Tasks that leverage motion capture data or other reference motions to train physically simulated characters.

**Key example:**
- **HumanoidAMP**: Trains a humanoid to imitate motion capture data using Adversarial Motion Priors

```mermaid
graph TD
    subgraph "Motion-Based Tasks"
        direction LR
        HA["HumanoidAMP"] --> |"Observations"| HA1["Humanoid state, motion reference"]
        HA --> |"Actions"| HA2["Joint position targets"]
        HA --> |"Reward"| HA3["Motion matching, discriminator score"]
    end
```

Sources: [docs/rl_examples.md:344-395]()

## Task Implementation Structure

Each environment task follows a common implementation pattern. Below is a diagram showing the key components and methods of a typical task implementation.

```mermaid
classDiagram
    class EnvironmentTask {
        +__init__(cfg, devices)
        +create_sim()
        +_create_ground_plane()
        +_create_envs(num_envs, spacing, num_per_row)
        +compute_reward(actions)
        +compute_observations()
        +reset_idx(env_ids)
        +pre_physics_step(actions)
        +post_physics_step()
    }
    
    class SimulationData {
        +actor_root_state_tensor
        +dof_state_tensor
        +rigid_body_tensor
        +force_sensor_tensor
        +contact_force_tensor
    }
    
    class Buffers {
        +obs_buf
        +rew_buf
        +reset_buf
        +progress_buf
    }
    
    EnvironmentTask --> SimulationData : "acquires & uses"
    EnvironmentTask --> Buffers : "maintains"
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:42-600](), [isaacgymenvs/tasks/shadow_hand.py:42-505](), [isaacgymenvs/tasks/anymal_terrain.py:44-250]()

### Common Task Implementation Components

1. **Initialization**: Each task defines its specific parameters and acquires necessary tensor handles from Isaac Gym.
2. **Simulation Creation**: The `create_sim()` method initializes the physics simulation and loads assets.
3. **Environment Creation**: `_create_envs()` creates multiple parallel environments with the required actors.
4. **Observation Computation**: `compute_observations()` extracts the relevant state information for the agent.
5. **Reward Computation**: `compute_reward()` calculates the reward based on the task objectives.
6. **Reset Logic**: `reset_idx()` handles resetting environments when episodes terminate.
7. **Physics Step Hooks**: `pre_physics_step()` and `post_physics_step()` handle actions and updates before and after physics simulation.

## Creating Custom Tasks

To create a custom environment task, you need to:

1. Create a new class inheriting from `VecTask`
2. Implement the required methods (`create_sim`, `compute_reward`, etc.)
3. Define the observation and action spaces
4. Configure the task through YAML configuration files

The task should be added to the `isaacgymenvs/tasks` directory and referenced in the appropriate configuration files.

## Task Configuration

Tasks are configured through YAML files in the `isaacgymenvs/cfg/task` directory. These files define parameters such as:

- Number of environments
- Task-specific parameters
- Observation and action spaces
- Physics parameters
- Domain randomization settings (if applicable)

```
Task Configuration
|
├── Common Parameters
|   ├── numEnvs
|   ├── envSpacing
|   └── episodeLength
|
├── Observation Parameters
|   ├── numObservations
|   └── observationType
|
├── Action Parameters
|   ├── numActions
|   └── actionScale
|
└── Task-Specific Parameters
    ├── rewardScales
    ├── resetParameters
    └── physicsParameters
```

Sources: [isaacgymenvs/tasks/allegro_hand.py:45-126](), [isaacgymenvs/tasks/anymal_terrain.py:47-100](), [isaacgymenvs/tasks/shadow_hand.py:46-133]()

## Summary

IsaacGymEnvs provides a comprehensive set of environment tasks for RL research, ranging from simple control problems to complex dexterous manipulation and locomotion tasks. Each task follows a common structure derived from the `VecTask` base class while implementing its unique simulation requirements, observations, actions, and reward calculations.

The vectorized implementation enables highly efficient parallel simulation, allowing researchers to train with thousands of environments simultaneously on a single GPU, dramatically accelerating reinforcement learning.

---

