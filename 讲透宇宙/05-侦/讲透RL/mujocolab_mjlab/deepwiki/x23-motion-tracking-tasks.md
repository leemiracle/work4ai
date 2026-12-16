<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Motion Tracking Tasks · fetched 2026-12-07 -->

# Motion Tracking Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mjlab/asset_zoo/robots/__init__.py](src/mjlab/asset_zoo/robots/__init__.py)
- [src/mjlab/managers/command_manager.py](src/mjlab/managers/command_manager.py)
- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/tasks/registry.py](src/mjlab/tasks/registry.py)
- [src/mjlab/tasks/tracking/config/g1/__init__.py](src/mjlab/tasks/tracking/config/g1/__init__.py)
- [src/mjlab/tasks/tracking/config/g1/env_cfgs.py](src/mjlab/tasks/tracking/config/g1/env_cfgs.py)
- [src/mjlab/tasks/tracking/mdp/__init__.py](src/mjlab/tasks/tracking/mdp/__init__.py)
- [src/mjlab/tasks/tracking/mdp/commands.py](src/mjlab/tasks/tracking/mdp/commands.py)
- [src/mjlab/tasks/tracking/mdp/metrics.py](src/mjlab/tasks/tracking/mdp/metrics.py)
- [src/mjlab/tasks/tracking/scripts/evaluate.py](src/mjlab/tasks/tracking/scripts/evaluate.py)
- [src/mjlab/tasks/tracking/tracking_env_cfg.py](src/mjlab/tasks/tracking/tracking_env_cfg.py)
- [src/mjlab/tasks/velocity/config/g1/__init__.py](src/mjlab/tasks/velocity/config/g1/__init__.py)
- [src/mjlab/tasks/velocity/config/go1/__init__.py](src/mjlab/tasks/velocity/config/go1/__init__.py)
- [src/mjlab/tasks/velocity/mdp/velocity_command.py](src/mjlab/tasks/velocity/mdp/velocity_command.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [tests/test_tracking_metrics.py](tests/test_tracking_metrics.py)

</details>



Motion tracking tasks train robots to imitate reference motion sequences through reinforcement learning. These tasks use motion capture data as reference targets, with the policy learning to minimize tracking errors across joint positions, velocities, and body poses.

---

## Overview

Motion tracking tasks differ from velocity tracking tasks by providing explicit pose and velocity targets at each timestep rather than abstract velocity commands. The robot learns to match joint positions, velocities, and root body poses from a reference motion trajectory.

### Key Components

| Component | Description |
|-----------|-------------|
| `MotionLoader` | Class that loads `.npz` files and provides tensor-based access to motion data [src/mjlab/tasks/tracking/mdp/commands.py:36-39](). |
| `MotionCommand` | Command term that manages motion sampling, metrics calculation, and reference frame updates [src/mjlab/tasks/tracking/mdp/commands.py:63-68](). |
| `MotionCommandCfg` | Configuration for the motion command, including motion file path and body names [src/mjlab/tasks/tracking/mdp/commands.py:140-159](). |
| `csv_to_npz.py` | Script to process raw CSV motion data into the optimized NPZ format [src/mjlab/scripts/csv_to_npz.py:1-21](). |
| `MotionTrackingOnPolicyRunner` | Specialized runner for tracking tasks that handles motion artifact logging to W&B [src/mjlab/tasks/tracking/rl.py:1-15](). |

**Sources:** [src/mjlab/tasks/tracking/mdp/commands.py:36-83](), [src/mjlab/scripts/csv_to_npz.py:1-21](), [src/mjlab/tasks/tracking/rl.py:1-15]()

---

## Motion Data Preparation

### CSV to NPZ Conversion
Raw motion capture data is typically provided in CSV format and must be converted to the NPZ format expected by `MotionLoader`.

```bash
MUJOCO_GL=egl uv run src/mjlab/scripts/csv_to_npz.py \
  --input-file /path/to/motion.csv \
  --output-name motion_name \
  --input-fps 30 \
  --output-fps 50 \
  --render  # Optional: generates preview video
```

The conversion script `csv_to_npz.py` performs several critical steps:
1. **Interpolation**: Resamples motion from input FPS to target simulation FPS using linear interpolation for positions and SLERP for rotations [src/mjlab/scripts/csv_to_npz.py:69-90]().
2. **Velocity Computation**: Derives linear and angular velocities from the interpolated pose sequences [src/mjlab/scripts/csv_to_npz.py:124-133]().
3. **Validation**: Runs the motion through a simulation to verify physical feasibility and generates a video using `OffscreenRenderer` [src/mjlab/scripts/csv_to_npz.py:183-217]().

**Sources:** [src/mjlab/scripts/csv_to_npz.py:69-133](), [src/mjlab/scripts/csv_to_npz.py:183-217]()

---

## Motion Command Configuration

The `MotionCommand` manages the reference state for the environment. It tracks the current `time_steps` for each environment and provides the corresponding reference data [src/mjlab/tasks/tracking/mdp/commands.py:84-91]().

### Configuration Structure
In the environment configuration (e.g., `unitree_g1_flat_tracking_env_cfg`), the `MotionCommandCfg` defines which bodies are tracked and which body acts as the anchor (usually the torso) [src/mjlab/tasks/tracking/tracking_env_cfg.py:139-159]().

```python
commands: dict[str, CommandTermCfg] = {
    "motion": MotionCommandCfg(
        entity_name="robot",
        anchor_body_name="torso_link",
        body_names=("pelvis", "left_knee_link", "right_knee_link", "torso_link", ...),
        motion_file="path/to/motion.npz",
        resampling_time_range=(1.0e9, 1.0e9), # Effectively infinite
    )
}
```

### Data Flow and Entity Mapping
The `MotionCommand` maps body names from the configuration to indices within the robot `Entity` using `find_bodies` [src/mjlab/tasks/tracking/mdp/commands.py:70-79]().

```mermaid
graph TD
    subgraph "MotionCommand_Initialization"
        Cfg["MotionCommandCfg"]
        Robot["Robot_Entity"]
        ML["MotionLoader"]
        
        Cfg -->|entity_name| Robot
        Cfg -->|body_names| Robot
        Robot -->|"find_bodies()"| BIdx["body_indexes"]
        ML -->|"np.load(motion_file)"| MData["Motion_Data_Tensors"]
        
        BIdx --> MComm["MotionCommand_Instance"]
        MData --> MComm
    end

    subgraph "Runtime_Loop"
        TS["time_steps"]
        MComm -->|"Index with time_steps"| MData
        MData -->|"joint_pos / joint_vel"| Obs["ObservationManager"]
        Robot -->|"robot.data.joint_pos"| Obs
        Obs -->|Error| Rew["RewardManager"]
    end
```
**Diagram: Motion Command Entity Mapping and Data Flow**

**Sources:** [src/mjlab/tasks/tracking/mdp/commands.py:70-83](), [src/mjlab/tasks/tracking/tracking_env_cfg.py:139-159]()

---

## Tracking Rewards and Observations

Tracking tasks rely on minimizing the exponential error between the robot's current state and the reference motion state.

### Reward Terms
Standard tracking rewards include:
*   **Root Position/Orientation**: Errors between the robot anchor and reference anchor in the global frame [src/mjlab/tasks/tracking/tracking_env_cfg.py:210-219]().
*   **Body Position/Orientation**: Errors for all tracked bodies relative to the anchor [src/mjlab/tasks/tracking/tracking_env_cfg.py:220-229]().
*   **Joint State**: Errors in joint positions and velocities [src/mjlab/tasks/tracking/tracking_env_cfg.py:240-249]().

### Observation Groups
Observations typically include:
*   **Reference Commands**: Current joint positions/velocities from the motion file [src/mjlab/tasks/tracking/tracking_env_cfg.py:48-50]().
*   **Relative Anchor State**: Reference anchor position and orientation relative to the robot's current base frame [src/mjlab/tasks/tracking/tracking_env_cfg.py:51-60]().

**Sources:** [src/mjlab/tasks/tracking/tracking_env_cfg.py:48-107](), [src/mjlab/tasks/tracking/tracking_env_cfg.py:210-249]()

---

## Evaluation and Metrics

### Policy Evaluation
The `evaluate.py` script provides a rigorous way to measure tracking performance. It computes several key metrics over a set number of episodes [src/mjlab/tasks/tracking/scripts/evaluate.py:50-108]():

*   **MPKPE**: Mean Per-Joint Position Error [src/mjlab/tasks/tracking/scripts/evaluate.py:25]().
*   **R-MPKPE**: Root-relative MPKPE [src/mjlab/tasks/tracking/scripts/evaluate.py:26]().
*   **EE Error**: End-effector position and orientation error [src/mjlab/tasks/tracking/scripts/evaluate.py:22-23]().
*   **Success Rate**: Percentage of episodes that reach the end of the motion without triggering termination [src/mjlab/tasks/tracking/scripts/evaluate.py:185]().

### Evaluation Data Flow
The evaluation script interfaces with W&B to download the specific motion artifact and checkpoint used during training [src/mjlab/tasks/tracking/scripts/evaluate.py:63-70]().

```mermaid
sequenceDiagram
    participant CLI as "evaluate.py"
    participant WB as "W&B API"
    participant Env as "ManagerBasedRlEnv"
    participant Cmd as "MotionCommand"

    CLI->>WB: "run.used_artifacts()"
    WB-->>CLI: Download "motion.npz"
    CLI->>Env: "ManagerBasedRlEnv(cfg)"
    Env->>Cmd: "MotionLoader(motion_file)"
    loop Every Step
        CLI->>Env: "env.step(actions)"
        Env->>Cmd: "command.body_pos_w"
        CLI->>CLI: "compute_mpkpe(ref, robot)"
    end
    CLI->>CLI: "json.dump(metrics)"
```
**Diagram: Evaluation Script Data Flow**

### Visualization
*   **Viser Playback**: `MotionCommand` visualizes a "ghost" robot representing the reference pose [src/mjlab/tasks/tracking/mdp/commands.py:122-123]().
*   **Demo Mode**: `demo.py` script downloads a pretrained cartwheel policy and launches `viser` [src/mjlab/scripts/demo.py:14-37]().
*   **Play Script**: `play.py` allows disabling terminations (`--no-terminations`) to observe long-term tracking behavior [src/mjlab/scripts/play.py:71-74]().

**Sources:** [src/mjlab/tasks/tracking/scripts/evaluate.py:50-190](), [src/mjlab/scripts/demo.py:14-37](), [src/mjlab/scripts/play.py:71-74](), [src/mjlab/tasks/tracking/mdp/commands.py:122-123]()

---

