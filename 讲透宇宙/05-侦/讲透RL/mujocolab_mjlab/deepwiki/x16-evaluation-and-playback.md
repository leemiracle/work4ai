<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Evaluation and Playback · fetched 2026-12-07 -->

# Evaluation and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/tasks/tracking/mdp/__init__.py](src/mjlab/tasks/tracking/mdp/__init__.py)
- [src/mjlab/tasks/tracking/mdp/metrics.py](src/mjlab/tasks/tracking/mdp/metrics.py)
- [src/mjlab/tasks/tracking/scripts/evaluate.py](src/mjlab/tasks/tracking/scripts/evaluate.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [src/mjlab/viewer/debug_visualizer.py](src/mjlab/viewer/debug_visualizer.py)
- [src/mjlab/viewer/native/visualizer.py](src/mjlab/viewer/native/visualizer.py)
- [src/mjlab/viewer/viser/__init__.py](src/mjlab/viewer/viser/__init__.py)
- [src/mjlab/viewer/viser/overlays.py](src/mjlab/viewer/viser/overlays.py)
- [src/mjlab/viewer/viser/scene.py](src/mjlab/viewer/viser/scene.py)
- [src/mjlab/viewer/viser/term_plotter.py](src/mjlab/viewer/viser/term_plotter.py)
- [src/mjlab/viewer/viser/viewer.py](src/mjlab/viewer/viser/viewer.py)
- [tests/test_tracking_metrics.py](tests/test_tracking_metrics.py)
- [tests/test_viser_conversions.py](tests/test_viser_conversions.py)
- [tests/test_viser_update_policy.py](tests/test_viser_update_policy.py)

</details>



This page covers how to evaluate trained policies and replay them with visualization. It explains the `play` command, checkpoint loading mechanisms from W&B, dummy agent modes, and interactive controls for observing agent behavior.

## Purpose and Scope

The evaluation and playback system allows you to:
- Load and execute trained policies in simulation using `MjlabOnPolicyRunner` [src/mjlab/scripts/play.py:15]().
- Visualize agent behavior with interactive 3D viewers (Native MuJoCo or Viser) [src/mjlab/scripts/play.py:22](), [src/mjlab/scripts/play.py:49]().
- Record videos of policy execution via `VideoRecorder` [src/mjlab/scripts/play.py:21](), [src/mjlab/scripts/play.py:175-181]().
- Test environments with dummy agents returning zero or random actions [src/mjlab/scripts/play.py:35](), [src/mjlab/scripts/play.py:184-194]().
- Monitor per-term reward and metric values during playback using `ViserTermPlotter` [src/mjlab/viewer/viser/term_plotter.py:43-53]().
- Debug agent behavior with visualization tools like arrows and ghost meshes via the `DebugVisualizer` protocol [src/mjlab/viewer/debug_visualizer.py:15-20]().

**Sources:** [src/mjlab/scripts/play.py:1-214](), [src/mjlab/viewer/viser/viewer.py:64-215]()

## Play Command Overview

The `play` command is the entry point for evaluation. It uses `tyro` to parse `PlayConfig` [src/mjlab/scripts/play.py:34-53]() and coordinates configuration loading, environment creation, and policy loading.

### Playback Data Flow

The following diagram illustrates the relationship between the CLI, configuration loading, and the instantiation of the environment and runner.

**Playback Initialization Flow**
```mermaid
graph TD
    subgraph "CLI Entry"
        A["run_play(task_id, cfg: PlayConfig)"]
    end

    subgraph "Config Loading"
        B["load_env_cfg(task_id, play=True)"]
        C["load_rl_cfg(task_id)"]
    end

    subgraph "Environment Setup"
        D["ManagerBasedRlEnv(env_cfg)"]
        E["RslRlVecEnvWrapper(env)"]
        F["VideoRecorder(env)"]
    end

    subgraph "Policy Setup"
        G{"cfg.agent"}
        H["PolicyZero"]
        I["PolicyRandom"]
        J["MjlabOnPolicyRunner"]
    end

    A --> B
    A --> C
    B --> D
    D --> E
    E --> F
    A --> G
    G -->|"zero"| H
    G -->|"random"| I
    G -->|"trained"| J
    J --> K["runner.load(checkpoint)"]
    K --> L["runner.get_inference_policy()"]
```

**Sources:** [src/mjlab/scripts/play.py:59-170](), [src/mjlab/tasks/registry.py:17]()

## Checkpoint Loading

`mjlab` supports loading checkpoints directly from Weights & Biases (W&B) or local files.

### WandB Integration
If `wandb_run_path` is provided, the script uses `get_wandb_checkpoint_path` to resolve and download the model [src/mjlab/scripts/play.py:146-155](). It automatically selects the latest `model_*.pt` file unless a specific `wandb_checkpoint_name` is requested [src/mjlab/utils/os.py:63-104]().

### Local Files
If `checkpoint_file` is provided, the script loads the specific `.pt` file directly from the filesystem [src/mjlab/scripts/play.py:136-141]().

### Checkpoint Manager
The `ViserPlayViewer` includes a `CheckpointManager` that holds discovery and loading callbacks, allowing the viewer to potentially switch models interactively [src/mjlab/viewer/viser/viewer.py:39-48]().

**Sources:** [src/mjlab/scripts/play.py:134-157](), [src/mjlab/utils/os.py:63-104](), [src/mjlab/viewer/viser/viewer.py:39-48]()

## Dummy Agents

For testing environment logic or visualization without a trained model, the script provides dummy policies:

*   **`PolicyZero`**: Returns a tensor of zeros matching the action space shape [src/mjlab/scripts/play.py:188-190]().
*   **`PolicyRandom`**: Samples actions uniformly from `-1.0` to `1.0` [src/mjlab/scripts/play.py:192-194]().

These are triggered by setting `--agent zero` or `--agent random` in the CLI [src/mjlab/scripts/play.py:35]().

**Sources:** [src/mjlab/scripts/play.py:184-194]()

## Viser Interactive Viewer

The `ViserPlayViewer` provides a web-based interface for interactive playback [src/mjlab/viewer/viser/viewer.py:64](). It leverages `MjlabViserScene` for 3D rendering and several "Overlay" managers for GUI organization.

### Viewer Entity Association
This diagram maps viewer components to their implementation classes and roles.

**Viewer System Architecture**
```mermaid
graph BT
    subgraph "UI & Controls"
        V["ViserPlayViewer"]
        TM["ViserTermOverlays"]
        CO["ViserCameraOverlays"]
        DO["ViserDebugOverlays"]
    end

    subgraph "3D Rendering"
        S["MjlabViserScene"]
        DV["DebugVisualizer (Protocol)"]
        MS["ViserMujocoScene (Base)"]
    end

    subgraph "Data Sources"
        SIM["Simulation"]
        ENV["ManagerBasedRlEnv"]
    end

    V --> TM
    V --> CO
    V --> DO
    V --> S
    S --"implements"--> DV
    S --"extends"--> MS
    S --"reads"--> SIM
    TM --"reads managers from"--> ENV
```

### Key Features
*   **Simulation Controls**: Play/Pause, Single-step, Reset, and Speed adjustment (Slower/1x/Faster) [src/mjlab/viewer/viser/viewer.py:125-167]().
*   **Command GUI**: If the environment has active `CommandManager` terms, they can inject custom sliders or buttons into the "Commands" folder [src/mjlab/viewer/viser/viewer.py:170-178]().
*   **Term Plotting**: `ViserTermPlotter` creates live uPlot charts for rewards and metrics [src/mjlab/viewer/viser/term_plotter.py:43-53](). It supports filtering terms and bulk selection [src/mjlab/viewer/viser/term_plotter.py:92-143]().
*   **Debug Visualizer**: The `MjlabViserScene` implements the `DebugVisualizer` protocol, allowing the environment to draw arrows, spheres, and coordinate frames using batched mesh handles [src/mjlab/viewer/viser/scene.py:218-224](), [src/mjlab/viewer/debug_visualizer.py:15-20]().
*   **Camera Overlays**: Real-time streaming of `CameraSensor` data into the web UI via `ViserCameraOverlays` [src/mjlab/viewer/viser/viewer.py:195-198]().

**Sources:** [src/mjlab/viewer/viser/viewer.py:64-215](), [src/mjlab/viewer/viser/scene.py:218-224](), [src/mjlab/viewer/viser/term_plotter.py:43-143](), [src/mjlab/viewer/viser/overlays.py:132-176]()

## Evaluation Metrics

For tracking tasks, a specialized `evaluate.py` script is provided to compute performance metrics over multiple episodes [src/mjlab/tasks/tracking/scripts/evaluate.py:1-49]().

### Computed Metrics
*   **MPKPE**: Mean Per-Joint Keypoint Position Error [src/mjlab/tasks/tracking/scripts/evaluate.py:186]().
*   **Root-Relative MPKPE**: MPKPE calculated in the robot's local frame [src/mjlab/tasks/tracking/scripts/evaluate.py:187]().
*   **EE Pos/Ori Error**: Position and orientation errors for end-effectors [src/mjlab/tasks/tracking/scripts/evaluate.py:189-190]().
*   **Success Rate**: Percentage of episodes that reached the target duration without termination [src/mjlab/tasks/tracking/scripts/evaluate.py:185]().

**Sources:** [src/mjlab/tasks/tracking/scripts/evaluate.py:107-191](), [src/mjlab/tasks/tracking/mdp/metrics.py:1-100]()

## Visualization Implementation Detail

### Batched Mesh Rendering
`MjlabViserScene` optimizes visualization by grouping geometries. It uses `_BatchedPrimitive` to manage single mesh handles for multiple instances (e.g., arrows or spheres), updating only the `batched_positions`, `batched_wxyzs`, `batched_scales`, and `batched_colors` arrays to maintain high performance [src/mjlab/viewer/viser/scene.py:88-138]().

### Coordinate Frames
The `add_frame` method creates a 3D coordinate axis visualization using three arrows [src/mjlab/viewer/debug_visualizer.py:97-106](). The implementation in `MjlabViserScene` (via `ViserMujocoScene`) calculates necessary quaternions to rotate default primitives to the target orientation [src/mjlab/viewer/viser/scene.py:55-71]().

### Performance Considerations
The `MjlabViserScene` includes logic for "per-world-mesh groups" when `expanded_fields` contains geometry or appearance fields, allowing efficient rendering of large-scale environments where geometry properties might be randomized per-instance [src/mjlab/viewer/viser/scene.py:239-242]().

**Sources:** [src/mjlab/viewer/viser/scene.py:55-138](), [src/mjlab/viewer/debug_visualizer.py:97-123](), [src/mjlab/viewer/viser/scene.py:235-242]()

---

