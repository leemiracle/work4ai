<!-- source: DeepWiki mcp.deepwiki.com · repo mani-skill/ManiSkill · page 6 Data Collection and Trajectory Management · fetched 2026-11-13 -->

# Data Collection and Trajectory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/source/user_guide/datasets/demos.md](docs/source/user_guide/datasets/demos.md)
- [docs/source/user_guide/datasets/replay.md](docs/source/user_guide/datasets/replay.md)
- [mani_skill/trajectory/convert_to_lerobot.py](mani_skill/trajectory/convert_to_lerobot.py)
- [mani_skill/utils/download_demo.py](mani_skill/utils/download_demo.py)
- [scripts/data_generation/README.md](scripts/data_generation/README.md)
- [scripts/data_generation/learning_from_demos.sh](scripts/data_generation/learning_from_demos.sh)
- [scripts/data_generation/motionplanning.sh](scripts/data_generation/motionplanning.sh)
- [scripts/data_generation/process_rl_trajectories.py](scripts/data_generation/process_rl_trajectories.py)
- [scripts/data_generation/replay_for_il_baselines.sh](scripts/data_generation/replay_for_il_baselines.sh)
- [scripts/data_generation/rl.sh](scripts/data_generation/rl.sh)

</details>



ManiSkill provides a comprehensive pipeline for generating, replaying, and managing robotic manipulation datasets. The system is designed to handle large-scale data through GPU-parallelized trajectory recording and replay, while also supporting human-in-the-loop collection via teleoperation. Trajectories are typically stored in a compact HDF5 format containing environment states and control signals, which can later be expanded into full visual datasets for imitation learning.

### Data Collection Pipeline Overview

The data collection ecosystem bridges high-level task definitions with low-level physics states. The following diagram illustrates the relationship between the various collection methods and the underlying trajectory management system.

**Trajectory Generation and Storage Flow**
```mermaid
graph TD
    subgraph "Generation Sources"
        A["Motion Planning"] -- "run.py" --> E
        B["Teleoperation"] -- "interactive_panda.py" --> E
        C["RL Policies"] -- "RecordEpisode Wrapper" --> E
    end

    subgraph "Trajectory Management"
        E["HDF5 Trajectory File (.h5)"]
        F["JSON Metadata (.json)"]
        G["replay_trajectory.py"]
    end

    subgraph "Downstream Applications"
        H["Imitation Learning (IL)"]
        I["LeRobot Format"]
        J["Video Generation"]
    end

    E --> G
    F --> G
    G --> H
    G --> I
    G --> J
```
Sources: [mani_skill/trajectory/replay_trajectory.py:1-10](), [scripts/data_generation/motionplanning.sh:1-21](), [docs/source/user_guide/datasets/replay.md:1-16]()

---

### Motion Planning Demo Generation
ManiSkill includes a robust motion planning pipeline for heuristically generating high-quality demonstrations for various tasks. This system utilizes task-specific planners like `PandaArmMotionPlanner` and `XArm6MotionPlanner` to solve environments such as `PickCube-v1`, `StackCube-v1`, and `PegInsertionSide-v1`. 

The primary entry point for generation is the `run.py` orchestrator within the motion planning examples, which can be executed at scale using the `motionplanning.sh` script [scripts/data_generation/motionplanning.sh:1-11](). These scripts generate trajectories that store minimal state information to save space, which can then be replayed to generate observations.

For details, see [Motion Planning Demo Generation](#6.1).

Sources: [scripts/data_generation/motionplanning.sh:1-21](), [docs/source/user_guide/datasets/demos.md:1-17]()

---

### Trajectory Replay and Format Conversion
The `replay_trajectory.py` utility is a critical tool for processing collected data. It supports both CPU and GPU-parallelized replay, allowing users to convert "raw" state-only trajectories into rich visual datasets (RGB, Depth, PointCloud) [docs/source/user_guide/datasets/replay.md:22-30](). 

Key capabilities include:
* **Action Conversion:** Converting between different control modes using environment wrappers and utility functions.
* **Observation Retargeting:** Changing the observation mode (e.g., from `state` to `rgb`) without re-collecting data [docs/source/user_guide/datasets/replay.md:22-30]().
* **Format Export:** Converting ManiSkill HDF5 datasets to the LeRobot format via `convert_to_lerobot.py` for cross-framework compatibility [mani_skill/trajectory/convert_to_lerobot.py:1-10]().

For details, see [Trajectory Replay and Format Conversion](#6.2).

Sources: [mani_skill/trajectory/replay_trajectory.py:1-10](), [scripts/data_generation/replay_for_il_baselines.sh:1-45](), [mani_skill/trajectory/convert_to_lerobot.py:1-15]()

---

### Teleoperation and Interactive Data Collection
For tasks where automated planners fail, ManiSkill provides interactive tools for human data collection. The `interactive_panda.py` script enables a "click-and-drag" teleoperation interface where users can manipulate the robot's end-effector in the SAPIEN GUI. The system supports keyboard controls for grasping and environment resets, with the ability to save successful trials directly to HDF5 files.

For details, see [Teleoperation and Interactive Data Collection](#6.3).

Sources: [docs/source/user_guide/datasets/demos.md:1-15]()

---

### Asset Management and Downloads
ManiSkill simplifies access to standardized datasets through a structured asset management system. The `DATASET_SOURCES` registry in `download_demo.py` maps environment IDs to hosted demonstration files on platforms like Hugging Face [mani_skill/utils/download_demo.py:16-47](). Users can use the `download_demo.py` utility to fetch raw demonstrations for specific tasks or entire groups [mani_skill/utils/download_demo.py:80-116](). 

The system uses environment variables like `MS_ASSET_DIR` and `DEMO_DIR` to manage local storage paths, ensuring that data generation scripts like `rl.sh` and `motionplanning.sh` have a consistent workspace [mani_skill/utils/download_demo.py:12-13]().

For details, see [Asset Management and Downloads](#6.4).

Sources: [mani_skill/utils/download_demo.py:12-47](), [mani_skill/utils/download_demo.py:80-145]()

---

### Data Entity Relationship Diagram
This diagram maps the logical data concepts to the specific code entities and file structures used in the ManiSkill trajectory pipeline.

**Code Entity Mapping**
```mermaid
classDiagram
    class TrajectoryStorage {
        <<File>>
        trajectory.h5
        trajectory.json
    }
    class ReplayEngine {
        <<Python Module>>
        replay_trajectory.py
        ManiSkillVectorEnv
    }
    class ActionConverters {
        <<Utilities>>
        from_pd_joint_pos()
        delta_pose_to_pd_ee_delta()
    }
    class DownloadManager {
        <<Python Module>>
        download_demo.py
        DATASET_SOURCES
    }

    TrajectoryStorage --* ReplayEngine : "input to"
    ActionConverters --* ReplayEngine : "used by"
    DownloadManager ..> TrajectoryStorage : "downloads to MS_DEMO_DIR"
```
Sources: [mani_skill/trajectory/replay_trajectory.py:1-10](), [mani_skill/utils/download_demo.py:12-24](), [scripts/data_generation/replay_for_il_baselines.sh:1-10]()

---

