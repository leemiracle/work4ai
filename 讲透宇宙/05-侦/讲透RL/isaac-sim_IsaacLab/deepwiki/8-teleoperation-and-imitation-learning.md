<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacLab · page 8 Teleoperation and Imitation Learning · fetched 2026-11-13 -->

# Teleoperation and Imitation Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/features/isaac_teleop.rst](docs/source/features/isaac_teleop.rst)
- [docs/source/how-to/cloudxr_teleoperation.rst](docs/source/how-to/cloudxr_teleoperation.rst)
- [scripts/environments/teleoperation/teleop_replay_agent.py](scripts/environments/teleoperation/teleop_replay_agent.py)
- [scripts/environments/teleoperation/teleop_se3_agent.py](scripts/environments/teleoperation/teleop_se3_agent.py)
- [scripts/tools/record_demos.py](scripts/tools/record_demos.py)
- [source/isaaclab_teleop/docs/CHANGELOG.rst](source/isaaclab_teleop/docs/CHANGELOG.rst)
- [source/isaaclab_teleop/docs/README.md](source/isaaclab_teleop/docs/README.md)
- [source/isaaclab_teleop/isaaclab_teleop/__init__.pyi](source/isaaclab_teleop/isaaclab_teleop/__init__.pyi)
- [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py](source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py)
- [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py](source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py)
- [source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py](source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py)
- [source/isaaclab_teleop/pyproject.toml](source/isaaclab_teleop/pyproject.toml)
- [source/isaaclab_teleop/test/test_cloudxr_lifecycle.py](source/isaaclab_teleop/test/test_cloudxr_lifecycle.py)

</details>



This page provides an overview of the teleoperation and imitation-learning pipeline in Isaac Lab, moving from human demonstration collection and data annotation to synthetic dataset generation and policy training. As a parent page, it introduces core subsystems and links to specialized child pages for deep technical details.

Sources: [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:32-156](), [source/isaaclab_mimic/config/extension.toml:1-30]()

---

## Pipeline Overview

The end-to-end data collection, augmentation, and imitation learning workflow in Isaac Lab consists of five primary stages:

### Pipeline Flow Diagram
```mermaid
graph TB
    subgraph "Stage1Teleop"
        TeleDevice["IsaacTeleopDevice"]
        TeleInterface["TeleoperationInput"]
        Robot["RobotSim"]
        RecorderMgr["RecorderManager"]
        RawHDF5["RawDemonstrationsHDF5"]
        
        TeleDevice --> TeleInterface
        TeleInterface --> Robot
        Robot --> RecorderMgr
        RecorderMgr --> RawHDF5
    end
    
    subgraph "Stage2Annotation"
        AnnotateScript["annotate_demos.py"]
        AutoMode["AutoAnnotationSignal"]
        ManualMode["ManualAnnotationKeyboard"]
        AnnotatedHDF5["AnnotatedHDF5Dataset"]
        
        RawHDF5 --> AnnotateScript
        AnnotateScript --> AutoMode
        AnnotateScript --> ManualMode
        AutoMode --> AnnotatedHDF5
        ManualMode --> AnnotatedHDF5
    end
    
    subgraph "Stage3DataGen"
        GenScript["generate_dataset.py"]
        DataGenPool["DataGenInfoPool"]
        DataGen["DataGenerator"]
        SubtaskCfg["SubTaskConfig"]
        WaypointTraj["WaypointTrajectory"]
        SynthHDF5["SyntheticDatasetHDF5"]
        
        AnnotatedHDF5 --> GenScript
        GenScript --> DataGenPool
        DataGenPool --> DataGen
        SubtaskCfg --> DataGen
        DataGen --> WaypointTraj
        WaypointTraj --> SynthHDF5
    end
    
    subgraph "Stage4Training"
        Robomimic["robomimicTrain"]
        Policy["TrainedPolicyModel"]
        
        SynthHDF5 --> Robomimic
        RawHDF5 --> Robomimic
        Robomimic --> Policy
    end
    
    subgraph "Stage5Deployment"
        PlayScript["play.py"]
        Policy --> PlayScript
    end
```
Sources: [source/isaaclab_mimic/config/extension.toml:1-30](), [scripts/imitation_learning/isaaclab_mimic/annotate_demos.py:1-210](), [scripts/imitation_learning/isaaclab_mimic/generate_dataset.py:1-206](), [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:32-156]()

---

## Isaac Capture Teleoperation (`isaaclab_teleop`)

The modern teleoperation stack is built on **Isaac Capture** (`isaaccapture`), integrating XR input devices, OpenXR handle acquisition, XR anchor management, and NVIDIA CloudXR streaming. The primary entry point is :class:`~isaaclab_teleop.IsaacTeleopDevice`, which manages the session lifecycle via :class:`~isaaclab_teleop.session_lifecycle.TeleopSessionLifecycle` and handles coordinate frames via :class:`~isaaclab_teleop.xr_anchor_manager.XrAnchorSynchronizer`.

For details, see [Isaac Capture Teleoperation (isaaclab_teleop)](#8.1).

Sources: [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:32-156](), [source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py:1-169](), [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py:1-166]()

---

## Devices and Retargeting

Isaac Lab provides support for diverse input modalities including keyboards, gamepads, SpaceMice, OpenXR hand tracking, Manus gloves, and Haply exoskeletons. The device factory maps configuration objects into active pipelines, while retargeters (such as :class:`Se3AbsRetargeter` and :class:`GripperRetargeter`) translate tracking data into normalized action tensors.

For details, see [Devices and Retargeting](#8.2).

Sources: [scripts/environments/teleoperation/teleop_se3_agent.py:1-25](), [docs/source/features/isaac_teleop.rst:1-166]()

---

## MimicEnv and Data Generation

The `isaaclab_mimic` extension introduces :class:`~isaaclab.envs.ManagerBasedRLMimicEnv` and :class:`~isaaclab.envs.MimicEnvCfg`, enabling task demonstration replay and trajectory synthesis. The :class:`DataGenerator` uses :class:`DataGenInfoPool` and task configurations to stitch and transform subtask segments into large synthetic demonstration datasets.

For details, see [MimicEnv and Data Generation](#8.3).

Sources: [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:20-160](), [source/isaaclab/isaaclab/envs/mimic_env_cfg.py:80-207](), [scripts/imitation_learning/isaaclab_mimic/generate_dataset.py:120-180]()

---

## Recording, Annotation and Datasets

Demonstration recording is driven by `record_demos.py`, saving simulation states and actions into structured HDF5 datasets. Recorded files are processed via `annotate_demos.py` using automatic environment signal detectors or manual keyboard marking to define subtask boundaries. Replay workflows are supported through `replay_demos.py`.

For details, see [Recording, Annotation and Datasets](#8.4).

Sources: [scripts/tools/record_demos.py:1-25](), [scripts/imitation_learning/isaaclab_mimic/annotate_demos.py:1-210](), [scripts/tools/replay_demos.py:1-25]()

---

## Imitation Learning with Robomimic

Isaac Lab integrates the `robomimic` framework for behavior cloning and visuomotor policy training. Training scripts like `train.py` load raw or synthetic HDF5 datasets to optimize neural network policies, which are subsequently evaluated and deployed via `play.py`.

For details, see [Imitation Learning with Robomimic](#8.5).

Sources: [scripts/imitation_learning/robomimic/train.py:1-140](), [scripts/imitation_learning/robomimic/play.py:1-185]()

---

## SkillGen, Locomanipulation SDG and Cosmos

Advanced dataset generation pipelines include SkillGen (leveraging cuRobo motion planning for smooth waypoint synthesis), the locomanipulation Skill Domain Generator (SDG) pipeline for occupancy maps and scene utilities, and Cosmos visual augmentation for robust visuomotor policy learning.

For details, see [SkillGen, Locomanipulation SDG and Cosmos](#8.6).

Sources: [scripts/imitation_learning/isaaclab_mimic/generate_dataset.py:40-55](), [source/isaaclab_mimic/docs/CHANGELOG.rst:20-80]()

---

## Architecture to Code Mapping

### Teleop and Imitation Learning Code Architecture
```mermaid
graph TD
    subgraph "IsaacCaptureTeleop"
        A1["IsaacTeleopDevice\n(isaaclab_teleop.IsaacTeleopDevice)"]
        A2["TeleopSessionLifecycle\n(isaaclab_teleop.session_lifecycle)"]
        A3["XrAnchorManager\n(isaaclab_teleop.XrAnchorManager)"]
        A4["CloudXRProfiles\n(isaaclab_teleop.isaac_teleop_cfg)"]
    end
    
    subgraph "DevicesAndRetargeting"
        B1["DeviceFactory\n(isaaclab.devices)"]
        B2["LegacyDevices\n(keyboard, gamepad, SpaceMouse)"]
        B3["OpenXRPlugins\n(isaaclab.devices.openxr)"]
        B4["RetargeterGraphs\n(isaacteleop.retargeters)"]
    end
    
    subgraph "MimicEnvAndDataGen"
        C1["ManagerBasedRLMimicEnv\n(isaaclab.envs.ManagerBasedRLMimicEnv)"]
        C2["DataGenerator\n(scripts.imitation_learning.isaaclab_mimic.generate_dataset)"]
        C3["MimicEnvCfg\n(isaaclab.envs.MimicEnvCfg)"]
    end
    
    subgraph "RecordingAndDatasets"
        D1["RecordDemosScript\n(scripts.tools.record_demos)"]
        D2["AnnotateDemosScript\n(scripts.imitation_learning.isaaclab_mimic.annotate_demos)"]
        D3["HDF5DatasetHandlers\n(h5py)"]
    end
    
    subgraph "RobomimicTraining"
        E1["TrainScript\n(scripts.imitation_learning.robomimic.train)"]
        E2["PlayScript\n(scripts.imitation_learning.robomimic.play)"]
    end
    
    A1 --> A2
    A1 --> A3
    A1 --> A4
    B1 --> B2
    B1 --> B3
    B3 --> B4
    C1 --> C2
    C2 --> C3
    D1 --> D3
    D2 --> D3
    E1 --> E2
```
Sources: [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:32-156](), [source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py:1-169](), [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:20-160]()

---

## Summary and Links to Child Pages

- For device setup, XR anchors, CloudXR streaming, and session management, see [Isaac Capture Teleoperation (isaaclab_teleop)](#8.1).
- For supported input devices, the device factory, and retargeting graphs, see [Devices and Retargeting](#8.2).
- For environment integration, the Mimic environment interface, data generators, and subtask trajectory synthesis, see [MimicEnv and Data Generation](#8.3).
- For demonstration recording workflows, annotation operations, and HDF5 dataset handling, see [Recording, Annotation and Datasets](#8.4).
- For training imitation learning policies using robomimic, evaluation scripts, and visuomotor pipelines, see [Imitation Learning with Robomimic](#8.5).
- For SkillGen motion planning, locomanipulation SDG pipelines, and Cosmos visual augmentation, see [SkillGen, Locomanipulation SDG and Cosmos](#8.6).

Sources: [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:32-156](), [source/isaaclab_mimic/config/extension.toml:1-30]()

---

