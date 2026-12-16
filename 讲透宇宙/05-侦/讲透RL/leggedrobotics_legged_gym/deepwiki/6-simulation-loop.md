<!-- source: DeepWiki mcp.deepwiki.com · repo leggedrobotics/legged_gym · page 6 Simulation Loop · fetched 2026-11-13 -->

# Simulation Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



The Simulation Loop in the legged_gym framework represents the core execution cycle that drives the robot simulation during training and inference. This page documents the structure, components, and flow of this loop, which connects the reinforcement learning policy's actions to the physics simulation and resulting observations.

For information about the specific control mechanisms used within the loop, see [Control System](#6.1).

## Overview

The simulation loop is the heart of the legged_gym environment, bridging between the reinforcement learning policy and the physics simulator. At a high level, it:

1. Takes actions from the policy
2. Computes appropriate torques based on the control scheme
3. Steps the physics simulation forward
4. Computes observations, rewards, and termination conditions
5. Returns results to the policy

The entire process operates at multiple timescales to balance control frequency and simulation precision.

Sources: [legged_gym/envs/base/legged_robot.py:79-103]()

## Simulation Loop Flow

```mermaid
sequenceDiagram
    participant "RL Policy" as Policy
    participant "LeggedRobot" as Robot
    participant "Physics Simulator" as Physics

    Policy->>Robot: actions (tensor)
    Note over Robot: Clip actions

    rect rgba(240, 240, 240, 0.5)
        loop For decimation steps
            Robot->>Robot: _compute_torques(actions)
            Robot->>Physics: set_dof_actuation_force_tensor
            Robot->>Physics: simulate()
            Robot->>Physics: fetch_results (if CPU)
            Robot->>Physics: refresh_dof_state_tensor
        end
    end

    Robot->>Robot: post_physics_step()
    Note over Robot: Refresh state tensors
    Note over Robot: Update episode counter
    Note over Robot: Compute derived quantities
    Robot->>Robot: check_termination()
    Robot->>Robot: compute_reward()
    Robot->>Robot: reset_idx() for terminated environments
    Robot->>Robot: compute_observations()

    Robot->>Policy: Return (obs, privileged_obs, rewards, resets, extras)
```

Sources: [legged_gym/envs/base/legged_robot.py:79-103](), [legged_gym/envs/base/legged_robot.py:105-137]()

## Core Components

### Action Processing

The simulation loop begins by receiving actions from the reinforcement learning policy. These actions are first clipped to ensure they remain within the defined range:

```mermaid
flowchart TD
    A["Actions from policy"] --> B["Clip actions to ±clip_actions"]
    B --> C["Scale actions by action_scale"]
    C --> D["Compute torques based on control type"]
```

Sources: [legged_gym/envs/base/legged_robot.py:86-87](), [legged_gym/envs/base/legged_robot.py:365]()

### Decimation Loop

One of the key concepts in the simulation loop is the "decimation" process, which allows the physics to be simulated at a higher frequency than the control updates:

```mermaid
flowchart LR
    subgraph "Policy Step (dt_policy)"
        subgraph "Decimation Loop (repeat cfg.control.decimation times)"
            A["Compute torques"] --> B["Apply torques to simulator"]
            B --> C["Step physics simulation"]
            C --> D["Update DOF state tensors"]
        end
    end
```

The policy operates at a lower frequency (dt_policy), while the physics simulation runs at a higher frequency (dt_sim), with:
- dt_policy = dt_sim * decimation

Sources: [legged_gym/envs/base/legged_robot.py:89-96](), [legged_gym/envs/base/legged_robot_config.py:97]()

### Torque Computation

The `_compute_torques` method translates high-level actions into actual joint torques based on the selected control type:

```mermaid
flowchart TD
    A["actions_scaled = actions * action_scale"] --> B{"Control Type?"}
    B -->|"P (Position)" | C["torques = p_gains * (actions_scaled + default_dof_pos - dof_pos) - d_gains * dof_vel"]
    B -->|"V (Velocity)" | D["torques = p_gains * (actions_scaled - dof_vel) - d_gains * (dof_vel - last_dof_vel)/dt"]
    B -->|"T (Torque)" | E["torques = actions_scaled"]
    C & D & E --> F["Clip torques to torque limits"]
```

Sources: [legged_gym/envs/base/legged_robot.py:353-375](), [legged_gym/envs/base/legged_robot_config.py:90-97]()

### Post-Physics Processing

After the physics simulation steps, the environment performs several post-processing operations:

```mermaid
flowchart TD
    A["Refresh tensor states from simulator"] --> B["Update episode counters"]
    B --> C["Compute derived quantities (base velocities, gravity projection)"]
    C --> D["call _post_physics_step_callback()"]
    D --> E["check_termination()"]
    E --> F["compute_reward()"]
    F --> G["reset_idx() for terminated environments"]
    G --> H["compute_observations()"]
    H --> I["Update last_actions, last_dof_vel, last_root_vel"]
```

Sources: [legged_gym/envs/base/legged_robot.py:105-137]()

## Timescales and Configuration

The simulation loop operates at multiple timescales, controlled by several configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `sim.dt` | Physics simulation timestep | 0.005s |
| `control.decimation` | Number of physics steps per policy step | 4 |
| `dt` (derived) | Policy timestep (sim.dt * decimation) | 0.02s |

The effective control frequency (policy frequency) is therefore:
- Policy frequency = 1 / (sim.dt * decimation) = 50Hz (with defaults)
- Physics simulation frequency = 1 / sim.dt = 200Hz (with defaults)

Sources: [legged_gym/envs/base/legged_robot.py:89-96](), [legged_gym/envs/base/legged_robot_config.py:97](), [legged_gym/envs/base/legged_robot_config.py:184]()

## Control Types

The framework supports three control modes that determine how actions are transformed into joint torques:

### Position Control (P)

In position control mode, actions specify target joint positions. The PD controller computes torques to reach these positions:

```
torques = p_gains * (target_pos - current_pos) - d_gains * current_vel
```

Where:
- target_pos = actions_scaled + default_dof_pos
- p_gains and d_gains are the stiffness and damping parameters

### Velocity Control (V)

In velocity control mode, actions specify target joint velocities. The controller computes torques to reach these velocities:

```
torques = p_gains * (target_vel - current_vel) - d_gains * acceleration
```

Where:
- target_vel = actions_scaled
- acceleration = (current_vel - last_vel)/dt

### Torque Control (T)

In torque control mode, actions directly specify joint torques, which are scaled by action_scale.

Sources: [legged_gym/envs/base/legged_robot.py:353-375](), [legged_gym/envs/base/legged_robot_config.py:90-97]()

## Observation and Reward Computation

After the physics steps, the environment computes:

1. **Termination conditions**: Checks if any environment needs to be reset
2. **Rewards**: Calls each reward function configured with non-zero scale
3. **Observations**: Constructs observation vector including:
   - Base linear velocity
   - Base angular velocity
   - Projected gravity
   - Commands
   - Joint positions
   - Joint velocities
   - Last actions
   - Optionally height measurements

```mermaid
flowchart TD
    A["Physics simulation step"] --> B["check_termination()"]
    B --> C["compute_reward()"]
    C --> D["reset_idx() for terminated environments"]
    D --> E["compute_observations()"]
    E --> F["Return to policy"]
```

Sources: [legged_gym/envs/base/legged_robot.py:138-144](), [legged_gym/envs/base/legged_robot.py:190-207](), [legged_gym/envs/base/legged_robot.py:209-226]()

## Reset Handling

When environments terminate (due to robot falling, time limits, etc.), they are reset within the simulation loop:

```mermaid
flowchart TD
    A["check_termination()"] --> B["Identify terminated environments"]
    B --> C["reset_idx() for terminated environments"]
    
    subgraph "reset_idx()"
        D["Update terrain curriculum (if enabled)"] --> E["Update command curriculum (if enabled)"]
        E --> F["_reset_dofs()"]
        F --> G["_reset_root_states()"]
        G --> H["_resample_commands()"]
        H --> I["Reset buffers (actions, velocities, etc.)"]
        I --> J["Log episode statistics"]
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:145-188]()

## Integration with Training System

The simulation loop is typically called by the training system (PPO runner) which:
1. Collects experiences by repeatedly calling the `step()` method
2. Processes experiences into batches
3. Updates the policy
4. Repeats the process

```mermaid
flowchart TD
    A["OnPolicyRunner"] --> B["Policy produces actions"]
    B --> C["Environment.step(actions)"]
    C --> D["Simulation loop processes actions"]
    D --> E["Return observations, rewards, etc."]
    E --> F["Runner collects experiences"]
    F --> G["Policy update"]
    G --> B
```

Sources: [legged_gym/envs/base/legged_robot.py:79-103](), [legged_gym/envs/base/legged_robot_config.py:202-244]()

## Key Configuration Parameters

The simulation loop behavior can be configured through various parameters:

| Parameter | Description | File Location |
|-----------|-------------|---------------|
| `control.control_type` | Control mode (P, V, or T) | [legged_robot_config.py:90]() |
| `control.stiffness` | PD controller stiffness (p_gain) | [legged_robot_config.py:92]() |
| `control.damping` | PD controller damping (d_gain) | [legged_robot_config.py:93]() |
| `control.action_scale` | Scaling factor for actions | [legged_robot_config.py:95]() |
| `control.decimation` | Physics steps per policy step | [legged_robot_config.py:97]() |
| `sim.dt` | Physics simulation timestep | [legged_robot_config.py:184]() |
| `sim.substeps` | Physics substeps | [legged_robot_config.py:185]() |
| `normalization.clip_actions` | Action clipping range | [legged_robot_config.py:164]() |

Sources: [legged_gym/envs/base/legged_robot_config.py:89-98](), [legged_gym/envs/base/legged_robot_config.py:184-186](), [legged_gym/envs/base/legged_robot_config.py:163-164]()

---

