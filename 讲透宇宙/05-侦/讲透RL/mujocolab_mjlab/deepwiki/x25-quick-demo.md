<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Quick Demo · fetched 2026-12-07 -->

# Quick Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/_static/tutorials/cartpole_swingup.mp4](docs/source/_static/tutorials/cartpole_swingup.mp4)
- [docs/source/_static/tutorials/cartpole_training_curve.png](docs/source/_static/tutorials/cartpole_training_curve.png)
- [docs/source/installation.rst](docs/source/installation.rst)
- [docs/source/tutorials.rst](docs/source/tutorials.rst)
- [docs/source/tutorials/cartpole.rst](docs/source/tutorials/cartpole.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/tasks/cartpole/__init__.py](src/mjlab/tasks/cartpole/__init__.py)
- [src/mjlab/tasks/cartpole/cartpole.xml](src/mjlab/tasks/cartpole/cartpole.xml)
- [src/mjlab/tasks/cartpole/cartpole_env_cfg.py](src/mjlab/tasks/cartpole/cartpole_env_cfg.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)

</details>



This page guides you through running mjlab's demo to verify your installation and see the framework in action. The demo showcases a pre-trained Unitree G1 humanoid robot tracking a reference motion using GPU-accelerated MuJoCo Warp physics.

For installation instructions, see [Installation](2.1). For information about training your own policies, see [Training Workflows](4.1).

---

## Purpose and Scope

The demo serves two purposes:
1. **Verification**: Confirm that mjlab is correctly installed and can access GPU resources [README.md:18-19]().
2. **Showcase**: Demonstrate a complete RL task with physics simulation, policy inference, and interactive 3D visualization.

The demo runs a pre-trained policy without requiring manual checkpoint management. It automatically downloads the necessary assets (checkpoint and motion file) from cloud storage [src/mjlab/scripts/demo.py:1-5]().

---

## Running the Demo

### Command-Line Demo

The simplest way to run the demo is using `uvx` (no installation required):

```bash
uvx --from mjlab --refresh demo
```

If you have mjlab installed from source, you can run:

```bash
uv run demo
```

**Expected Behavior:**
The script `mjlab.scripts.demo:main` [src/mjlab/scripts/demo.py:14-41]() performs the following:
1. Downloads the default checkpoint and motion file using `ensure_default_checkpoint` and `ensure_default_motion` [src/mjlab/scripts/demo.py:19-20]().
2. Configures `PlayConfig` with 8 environments and the `viser` viewer [src/mjlab/scripts/demo.py:26-36]().
3. Executes `run_play` for the task `Mjlab-Tracking-Flat-Unitree-G1` [src/mjlab/scripts/demo.py:37]().

**Sources:** [README.md:22-26](), [README.md:33-35](), [src/mjlab/scripts/demo.py:1-41]()

---

## Interactive Notebook Demo

For users who prefer Jupyter notebooks or lack a local GPU, mjlab provides a Google Colab notebook.

### Accessing the Notebook

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mujocolab/mjlab/blob/main/notebooks/demo.ipynb)

The primary demo notebook is located at `notebooks/demo.ipynb` [notebooks/demo.ipynb:1-99](). A detailed tutorial for creating new tasks (CartPole) is also available as a notebook [notebooks/create_new_task.ipynb:1-30]().

### Notebook Contents

| Step | Purpose | Code Symbol / Action |
|------|---------|----------------------|
| 1 | W&B Configuration | `!wandb offline` or `!wandb login` [notebooks/demo.ipynb:16-32]() |
| 2 | Launch Demo | `subprocess.Popen(["uvx", ..., "demo"])` [notebooks/demo.ipynb:53]() |
| 3 | Display Viewer | `output.serve_kernel_port_as_iframe(8081)` [notebooks/demo.ipynb:70]() |

**Sources:** [notebooks/demo.ipynb:1-72](), [README.md:28-29](), [notebooks/create_new_task.ipynb:1-30]()

---

## Demo Execution Flow

### System Architecture During Demo

```mermaid
graph TB
    User["User runs 'demo' command"]
    DemoScript["mjlab.scripts.demo:main"]
    
    subgraph "Asset_Management"
        GCS["Cloud_Storage_(GCS)"]
        ensure_ckpt["ensure_default_checkpoint()"]
        ensure_motion["ensure_default_motion()"]
    end

    subgraph "Registry_and_Config"
        Registry["mjlab.tasks.registry:load_env_cfg()"]
        G1_Cfg["unitree_g1_flat_tracking_env_cfg()"]
    end
    
    subgraph "Core_Runtime"
        RunPlay["mjlab.scripts.play:run_play()"]
        Env["ManagerBasedRlEnv"]
        Runner["MjlabOnPolicyRunner"]
        Sim["Simulation_(MuJoCo_Warp)"]
    end
    
    Viewer["ViserPlayViewer_(Port_8081)"]
    
    User --> DemoScript
    DemoScript --> ensure_ckpt & ensure_motion
    GCS -.-> ensure_ckpt & ensure_motion
    
    DemoScript --> RunPlay
    RunPlay --> Registry
    Registry --> G1_Cfg
    
    RunPlay --> Env
    RunPlay --> Runner
    Env --> Sim
    
    RunPlay --> Viewer
    Viewer --> Sim
```

**Diagram: Demo execution pipeline from command to visualization**

**Sources:** [src/mjlab/scripts/demo.py:10-37](), [src/mjlab/scripts/play.py:59-170](), [src/mjlab/tasks/registry.py:17]()

---

## Demo Components Mapping

### Code Entity Relationships

```mermaid
graph TB
    subgraph "Entry_Point"
        demo_main["mjlab.scripts.demo:main"]
    end
    
    subgraph "Task_Definition"
        task_id["'Mjlab-Tracking-Flat-Unitree-G1'"]
        load_env["load_env_cfg()"]
        load_rl["load_rl_cfg()"]
    end
    
    subgraph "MDP_Structure"
        MBRLEnvCfg["ManagerBasedRlEnvCfg"]
        MotionCmd["MotionCommandCfg"]
        PlayCfg["PlayConfig"]
    end
    
    subgraph "Simulation_and_Assets"
        G1_Robot["EntityCfg"]
        Scene["SceneCfg"]
    end
    
    demo_main -- "Configures" --> PlayCfg
    demo_main --> task_id
    task_id -- "Resolved via" --> load_env
    task_id -- "Resolved via" --> load_rl
    
    load_env -- "Returns" --> MBRLEnvCfg
    MBRLEnvCfg -- "Contains" --> MotionCmd
    MBRLEnvCfg -- "Contains" --> Scene
    Scene -- "Includes" --> G1_Robot
```

**Diagram: Mapping of demo task configuration to code entities**

### Key Code References

| Component | File/Symbol | Purpose |
|-----------|-------------|---------|
| Demo Entry | `mjlab.scripts.demo:main` [src/mjlab/scripts/demo.py:14]() | Orchestrates asset download and play script |
| Play Configuration | `PlayConfig` [src/mjlab/scripts/play.py:34]() | Dataclass for agent type, checkpoints, and viewer settings |
| Task Loading | `load_env_cfg` [src/mjlab/tasks/registry.py:17]() | Utility to retrieve environment configurations by ID |
| Robot Asset | `EntityCfg` [src/mjlab/asset_zoo/robots/cartpole/cartpole_constants.py:21]() | Configuration class for MuJoCo entities (XML, articulation) |
| Motion Cmd | `MotionCommandCfg` [src/mjlab/tasks/tracking/mdp.py:18]() | Configures reference motion tracking parameters |

**Sources:** [src/mjlab/scripts/demo.py:14-37](), [src/mjlab/scripts/play.py:34-58](), [src/mjlab/tasks/registry.py:17]()

---

## What You Should See

### Browser Viewer
The interactive viewer (Viser) will launch at `http://localhost:8081`. You will see:
- **Unitree G1 Humanoid**: Performing complex tracking motions (e.g., a cartwheel as noted in [src/mjlab/scripts/demo.py:4]()).
- **Reference Visualization**: Debug markers showing the target motion anchors.
- **Interactive Controls**: Ability to change playback speed and camera perspective through the `ViserPlayViewer` [src/mjlab/scripts/play.py:22]().

### Task Details
The demo environment tracks high-dimensional motion data:
- **Motion File**: A `.npz` file containing root and joint reference trajectories [src/mjlab/scripts/csv_to_npz.py:206-214]().
- **Tracking Logic**: Uses `MotionCommandCfg` to feed target states to the reward and observation managers [src/mjlab/scripts/play.py:75-85]().
- **Environment**: `ManagerBasedRlEnv` manages the batched simulation and manager updates [src/mjlab/scripts/play.py:170]().

**Sources:** [src/mjlab/scripts/demo.py:1-5](), [src/mjlab/scripts/play.py:59-183](), [src/mjlab/scripts/csv_to_npz.py:195-214]()

---

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `Failed to download demo assets` | Network or GCS connectivity | Check internet connection [src/mjlab/scripts/demo.py:21-24](). |
| `No NVIDIA GPU found` | Hardware/Driver mismatch | Ensure Linux + NVIDIA GPU (CUDA 12.4+) [docs/source/installation.rst:17](). |
| Port `8081` in use | Previous demo or other app | Close other Viser instances or use CLI to override port. |

**Sources:** [src/mjlab/scripts/demo.py:21-24](), [docs/source/installation.rst:13-21]()

---

## Next Steps

1. **Create Your Own Task**: Follow the [CartPole Tutorial](notebooks/create_new_task.ipynb) to learn how to define custom robots and MDPs [notebooks/create_new_task.ipynb:19-28]().
2. **Train from Scratch**: Run `uv run train Mjlab-Velocity-Flat-Unitree-G1` to start a new training run [README.md:45-46]().
3. **Preprocess Motions**: Use `csv_to_npz.py` to convert custom CSV motion data into the format required for tracking tasks [src/mjlab/scripts/csv_to_npz.py:1-22]().

---

