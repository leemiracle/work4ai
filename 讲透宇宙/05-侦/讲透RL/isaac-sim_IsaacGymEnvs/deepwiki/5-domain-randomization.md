<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacGymEnvs · page 5 Domain Randomization · fetched 2026-11-13 -->

# Domain Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dextreme.md](docs/dextreme.md)
- [docs/domain_randomization.md](docs/domain_randomization.md)
- [docs/rl_examples.md](docs/rl_examples.md)
- [isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml](isaacgymenvs/cfg/train/AllegroHandDextremeADRPPO.yaml)
- [isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml](isaacgymenvs/cfg/train/AllegroHandDextremeManualDRPPO.yaml)
- [isaacgymenvs/tasks/base/vec_task.py](isaacgymenvs/tasks/base/vec_task.py)
- [isaacgymenvs/tasks/dextreme/adr_vec_task.py](isaacgymenvs/tasks/dextreme/adr_vec_task.py)
- [isaacgymenvs/utils/dr_utils.py](isaacgymenvs/utils/dr_utils.py)

</details>



## Purpose and Scope

This page documents the domain randomization systems in IsaacGymEnvs, which provide methods to make reinforcement learning policies more robust to different physics parameters than those used during training. Domain randomization is particularly important for sim-to-real transfer, allowing policies trained in simulation to perform well in the real world by being exposed to a wide range of simulation conditions. 

For information about DeXtreme, which extends domain randomization capabilities with a practical application to dexterous manipulation tasks, see the DeXtreme Framework documentation in the wiki.

## Overview

Domain randomization works by varying simulation parameters (such as friction, mass, damping, etc.) during training to help policies generalize across different environmental conditions. IsaacGymEnvs supports two approaches to domain randomization:

1. **Manual Domain Randomization**: User-defined fixed ranges for various physics parameters
2. **Automatic Domain Randomization (ADR)**: Dynamically adjusted parameter ranges based on agent performance

The implementation allows for "on the fly" domain randomization, where dynamics can be changed when resetting the environment without needing to reload assets. This makes the randomization process computationally efficient.

```mermaid
flowchart TD
    A["RL Training Loop"] --> B["Environment Reset"]
    B --> C["apply_randomizations()"]
    C --> D["Sample Parameters from Distributions"]
    D --> E["Apply Parameters to Environment"]
    E --> F["Continue Training"]
    F --> B
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:610-840](), [docs/domain_randomization.md:4-32]()

## Domain Randomization Dictionary

The domain randomization system uses a nested dictionary structure to specify parameters, distributions, and scheduling options. This dictionary can be configured in the YAML files or programmatically.

### Parameter Groups

Four main parameter groups can be randomized:

| Parameter Group | Description | Example |
|---|---|---|
| `observations` | Adds noise to agent observations | Camera noise, sensor errors |
| `actions` | Adds noise to agent actions | Control imprecision |
| `sim_params` | Physics parameters for the entire scene | Gravity, contact parameters |
| `actor_params` | Properties of specific actors | Joint friction, mass, damping |

### Randomization Options

For each parameter to randomize, you can specify:

| Option | Description | Possible Values |
|---|---|---|
| `distribution` | Distribution type to sample from | `uniform`, `loguniform`, `gaussian` |
| `range` | Range of values | `[a, b]` for min/max or mean/variance |
| `operation` | How to apply the sampled value | `additive`, `scaling` |
| `schedule` | How to change randomization over time | `constant`, `linear` |
| `schedule_steps` | Frames until full randomization | Integer frame count |
| `setup_only` | Randomize only during setup | `True`, `False` (default) |

```mermaid
flowchart TD
    A["Domain Randomization Dictionary"] --> B["observations"]
    A --> C["actions"]
    A --> D["sim_params"]
    A --> E["actor_params"]
    
    B --> B1["distribution: 'uniform'"]
    B --> B2["range: [0, 0.05]"]
    B --> B3["operation: 'additive'"]
    B --> B4["schedule: 'linear'"]
    
    D --> D1["gravity"]
    D1 --> D1a["range: [0, 0.4]"]
    D1 --> D1b["operation: 'additive'"]
    D1 --> D1c["distribution: 'uniform'"]
    
    E --> E1["actor_name"]
    E1 --> E2["dof_properties"]
    E2 --> E2a["damping"]
    E2a --> E2a1["range: [0.3, 3.0]"]
    E2a --> E2a2["operation: 'scaling'"]
    E2a --> E2a3["distribution: 'loguniform'"]
    
    E1 --> E3["rigid_body_properties"]
    E3 --> E3a["mass"]
    E3a --> E3a1["range: [0.5, 1.5]"]
    E3a --> E3a2["operation: 'scaling'"]
    E3a --> E3a3["setup_only: True"]
```

Sources: [docs/domain_randomization.md:35-107](), [isaacgymenvs/utils/dr_utils.py:70-132]()

## Manual Domain Randomization

Manual domain randomization involves explicitly specifying the ranges for parameters you want to randomize during training.

### Configuration in YAML

To enable domain randomization, add the following to your task's YAML config file:

```yaml
task:
  randomize: True
  randomization_params:
    frequency: 600  # How many frames between randomizations
    
    # Add noise to observations
    observations:
      range: [0, .05]
      operation: "additive"
      distribution: "uniform"
      schedule: "constant"
      schedule_steps: 5000
    
    # Add noise to actions
    actions:
      range: [0., .05]
      operation: "additive"
      distribution: "uniform"
      schedule: "linear"
      schedule_steps: 5000
    
    # Randomize simulation parameters
    sim_params: 
      gravity:
        range: [0, 0.4]
        operation: "additive"
        distribution: "uniform"
    
    # Randomize actor properties
    actor_params:
      hand:  # Actor name must match what's used in gym.create_actor
        dof_properties:
          damping:
            range: [0.3, 3.0]
            operation: "scaling"
            distribution: "loguniform"
```

### Implementation in Task Code

To use manual domain randomization in your task class:

1. Load the randomization parameters in your task's `__init__` method:
   ```python
   self.randomization_params = self.cfg["task"]["randomization_params"]
   ```

2. Call `apply_randomizations` in the `create_sim()` method for initial randomization (required for properties like mass and scale that can't be changed during simulation):
   ```python
   def create_sim(self):
       # Create sim code...
       self.apply_randomizations(self.randomization_params)
   ```

3. Update the randomize buffer in your task's `post_physics_step` method:
   ```python
   def post_physics_step(self):
       self.randomize_buf += 1
       # Rest of post_physics_step code...
   ```

4. Apply randomizations during reset:
   ```python
   def reset(self, env_ids):
       self.apply_randomizations(self.randomization_params)
       # Rest of reset code...
   ```

```mermaid
sequenceDiagram
    participant Task as "RL Task"
    participant VecTask as "VecTask.apply_randomizations()"
    participant Utils as "dr_utils"
    participant Sim as "Isaac Gym Simulation"
    
    Task->>VecTask: Call with randomization_params
    VecTask->>VecTask: Determine environments to randomize
    VecTask->>Utils: get_property_setter_map()
    VecTask->>Utils: get_property_getter_map()
    
    loop For each randomization type
        alt Observations/Actions
            VecTask->>Utils: generate_random_samples()
            VecTask->>VecTask: Store randomization function
        else Sim params
            VecTask->>Sim: Get simulation parameters
            VecTask->>Utils: apply_random_samples()
            VecTask->>Sim: Update simulation parameters
        else Actor params
            loop For each environment and actor
                VecTask->>Sim: Find actor handle
                VecTask->>Sim: Get current properties
                VecTask->>Utils: apply_random_samples()
                VecTask->>Sim: Set updated properties
            end
        end
    end
```

Sources: [isaacgymenvs/tasks/base/vec_task.py:610-840](), [docs/domain_randomization.md:108-238]()

## Automatic Domain Randomization (ADR)

Automatic Domain Randomization (ADR) extends manual domain randomization by automatically adjusting the parameter ranges based on agent performance. This creates a natural curriculum where randomization ranges gradually increase as the agent improves.

### How ADR Works

ADR dedicates a portion of environments (typically around 40%) to evaluate agent performance at the boundaries of the current parameter ranges. Based on performance:

1. If the agent performs well at the upper/lower boundary, the range is expanded
2. If the agent performs poorly, the range is contracted

This adaptation allows policies to gradually handle increasing diversity of environments.

```mermaid
flowchart TD
    subgraph "Parameter Range Adaptation"
        A["Test Parameter at Lower Bound"] -->|"Performance < Threshold"| B["Shrink Range (Increase Lower Bound)"]
        A -->|"Performance > Threshold"| C["Expand Range (Decrease Lower Bound)"]
        
        D["Test Parameter at Upper Bound"] -->|"Performance > Threshold"| E["Expand Range (Increase Upper Bound)"]
        D -->|"Performance < Threshold"| F["Shrink Range (Decrease Upper Bound)"]
    end
```

### ADR Configuration in YAML

ADR is configured in your task's YAML file under the `adr` section:

```yaml
task:
  adr:
    use_adr: True
    update_adr_ranges: True  # Set to false for evaluation only
    worker_adr_boundary_fraction: 0.4  # Fraction of environments for boundary testing
    adr_queue_threshold_length: 256  # Statistics window size
    adr_objective_threshold_low: 5  # Lower performance threshold
    adr_objective_threshold_high: 20  # Upper performance threshold
    
    params:
      hand_damping:  # Parameter name
        range_path: actor_params.hand.dof_properties.damping.range
        init_range: [0.5, 2.0]  # Initial range
        limits: [0.01, 20.0]  # Min/max possible values
        delta: 0.01  # Increment for range adjustments
        delta_style: 'additive'  # How to apply the delta
```

### Implementation Details

The ADR system is implemented through the `ADRVecTask` class, which extends the base `VecTask` class to add ADR functionality:

```mermaid
classDiagram
    class VecTask {
        -dr_randomizations: dict
        -original_props: dict
        +apply_randomizations(dr_params)
    }
    
    class dr_utils {
        +generate_random_samples()
        +apply_random_samples()
        +get_property_setter_map()
        +get_property_getter_map()
    }
    
    class ADRVecTask {
        -use_adr: bool
        -adr_params: dict
        -worker_types: tensor
        -adr_objective_queues: list
        +get_current_adr_params(dr_params)
        +get_dr_params_by_env_id(env_id, default_dr_params, current_adr_params)
        +adr_update(...)
    }
    
    class RolloutWorkerModes {
        <<enumeration>>
        ADR_ROLLOUT
        ADR_BOUNDARY
        TEST_ENV
    }
    
    VecTask --> dr_utils: uses
    ADRVecTask --|> VecTask: extends
    ADRVecTask --> RolloutWorkerModes: uses
```

The ADR system uses different worker types:
- `ADR_ROLLOUT`: Standard training environments using current parameter ranges
- `ADR_BOUNDARY`: Environments used to evaluate performance at range boundaries
- `TEST_ENV`: Environments for measuring overall performance metrics

Sources: [isaacgymenvs/tasks/dextreme/adr_vec_task.py:57-61](), [isaacgymenvs/tasks/dextreme/adr_vec_task.py:489-611](), [docs/domain_randomization.md:253-274]()

## Available Randomizable Properties

The domain randomization system can randomize various properties for different components of the simulation.

### Rigid Body Properties
- `mass`: Mass value in kg 
- `invMass`: Inverse of mass value

### Rigid Shape Properties
- `friction`: Coefficient of static friction
- `rolling_friction`: Coefficient of rolling friction
- `torsion_friction`: Coefficient of torsion friction
- `restitution`: Coefficient of restitution
- `compliance`: Material compliance coefficient
- `thickness`: Object rest distance from surface

### DOF Properties
- `lower`: Lower limit of DOF (radians/meters)
- `upper`: Upper limit of DOF (radians/meters)
- `velocity`: Maximum velocity of DOF
- `effort`: Maximum effort/force
- `stiffness`: DOF stiffness
- `damping`: DOF damping
- `friction`: DOF friction coefficient
- `armature`: DOF armature (added inertia)

### Tendon Properties
- `stiffness`: Tendon spring stiffness
- `damping`: Tendon and limit damping
- `fixed_spring_rest_length`: Fixed tendon spring rest length
- `fixed_lower_limit`: Fixed tendon length lower limit
- `fixed_upper_limit`: Fixed tendon length upper limit

Sources: [docs/domain_randomization.md:175-207](), [isaacgymenvs/utils/dr_utils.py:145-208]()

## Practical Use Cases

Domain randomization has been successfully used in several tasks in IsaacGymEnvs:

### DeXtreme Framework

The DeXtreme framework uses advanced domain randomization techniques to transfer policies for dexterous manipulation from simulation to real Allegro Hand robots. It offers both manual domain randomization and ADR variants.

Example for training with manual domain randomization:

```bash
python train.py task=AllegroHandDextremeManualDR task.env.resetTime=8 task.env.successTolerance=0.4
```

Example for training with ADR:

```bash
python train.py task=AllegroHandDextremeADR num_envs=8192 task.env.resetTime=8 task.env.controlFrequencyInv=2
```

### ANYmal Rough Terrain

The ANYmal Rough Terrain environment uses domain randomization to train policies that can handle various terrain types and robot dynamics:

```bash
python train.py task=AnymalTerrain
```

Sources: [docs/dextreme.md:90-145](), [docs/rl_examples.md:207-231]()

## Conclusion

Domain randomization is a powerful technique for training robust policies that can transfer from simulation to the real world. IsaacGymEnvs provides a comprehensive framework for both manual domain randomization and automatic domain randomization, with extensive configuration options to tailor the randomization to specific tasks.

The implementation is highly efficient, allowing for "on the fly" randomization without the computational overhead of reloading assets. This makes it practical to use domain randomization at scale, with thousands of parallel environments.

By using the domain randomization capabilities in IsaacGymEnvs, you can significantly improve the robustness of your policies and increase the likelihood of successful sim-to-real transfer.

---

