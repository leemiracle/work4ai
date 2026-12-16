<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_playground · page 4 Task Suite · fetched 2026-11-22 -->

# Task Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/docs/agentic.rst](mujoco_playground/docs/agentic.rst)
- [mujoco_playground/docs/rl_training.rst](mujoco_playground/docs/rl_training.rst)
- [mujoco_playground/docs/sysid.rst](mujoco_playground/docs/sysid.rst)
- [mujoco_playground/docs/teleop.rst](mujoco_playground/docs/teleop.rst)
- [mujoco_playground/tasks/agentic/tabletop_v0/README.md](mujoco_playground/tasks/agentic/tabletop_v0/README.md)
- [mujoco_playground/tasks/sysid/so101/README.md](mujoco_playground/tasks/sysid/so101/README.md)
- [mujoco_playground/tasks/teleop/so101/README.md](mujoco_playground/tasks/teleop/so101/README.md)
- [mujoco_playground/tasks/whole_body/tracking/README.md](mujoco_playground/tasks/whole_body/tracking/README.md)

</details>



The `mujoco_playground/tasks` package houses the core application suites built on top of the REAF simulation framework (`reaf-sim`) and PyTorch. It spans reinforcement learning tasks (such as pick-and-place manipulation and humanoid motion tracking), interactive teleoperation collection loops, VLM-driven agentic tabletop harnesses, and system identification pipelines designed to bridge the sim-to-real gap. 

For detailed technical specifications, base classes, reward formulations, and per-task implementations, refer to the child pages:
- [Manipulation: Pick Cube](#4.1)
- [Whole-Body Motion Tracking](#4.2)
- [Agentic Tabletop Manipulation](#4.3)
- [Teleoperation](#4.4)
- [System Identification](#4.5)

```mermaid
graph TB
    subgraph "Task Suite Architecture [mujoco_playground/tasks]"
        MANIP["pick_cube<br/>mujoco_playground/tasks/manipulation/pick_cube"]
        TRACK["tracking<br/>mujoco_playground/tasks/whole_body/tracking"]
        AGENT["tabletop_v0<br/>mujoco_playground/tasks/agentic/tabletop_v0"]
        TELEOP["so101 teleop<br/>mujoco_playground/tasks/teleop/so101"]
        SYSID["sysid<br/>mujoco_playground/tasks/sysid"]
    end

    subgraph "Core Execution Targets"
        RL["RSL-RL PPO Train/Play<br/>mujoco_playground/rl/rsl_rl"]
        HTTP["VLM Agent HTTP Bridge<br/>tabletop_v0/run.py"]
        MCAP["MCAP Episodic Logging<br/>safari-sdk"]
        OPT["Mujoco Sysid Toolbox<br/>mujoco.sysid"]
    end

    MANIP --> RL
    TRACK --> RL
    AGENT --> HTTP
    TELEOP --> MCAP
    SYSID --> OPT
```

Sources: [mujoco_playground/tasks/agentic/tabletop_v0/README.md:1-25](), [mujoco_playground/tasks/teleop/so101/README.md:83-95](), [mujoco_playground/tasks/whole_body/tracking/README.md:44-55]()

## 4.1. Manipulation: Pick Cube

The `pick_cube` task family implements standard pick-and-lift manipulation workflows across multiple robotic embodiments, including the SO-101 arm (state and vision variants) and the Trossen WXAI arm [mujoco_playground/docs/rl_training.rst:23-28](). These tasks share core task and Markov Decision Process (MDP) modules while providing specialized observation groups, reward shaping terms, and success criteria tailored for reinforcement learning training via RSL-RL.

For detailed information on shared MDP structures, observation configurations, and per-robot variants, see [Manipulation: Pick Cube](#4.1).

Sources: [mujoco_playground/docs/rl_training.rst:23-28]()

## 4.2. Whole-Body Motion Tracking

The whole-body motion tracking suite implements `BeyondMimic`-style motion tracking for humanoid platforms such as the Unitree G1 [mujoco_playground/tasks/whole_body/tracking/README.md:1-5](). This suite manages reference motion trajectory datasets (`.npz` files converted from retargeted motion capture CSVs), specialized MDP tracking rewards, ghost visualization plugins for the simulation viewer, and distributed training configurations [mujoco_playground/tasks/whole_body/tracking/README.md:10-43]().

For detailed information on dataset handling, MDP terms, and task configurations, see [Whole-Body Motion Tracking](#4.2).

Sources: [mujoco_playground/tasks/whole_body/tracking/README.md:1-43](), [mujoco_playground/docs/rl_training.rst:29-31]()

## 4.3. Agentic Tabletop Manipulation

The `tasks/agentic/tabletop_v0` harness enables vision-language models (VLMs) to control tabletop robotic arms in simulation (`--mode=sim`) or on physical hardware (`--mode=real`) [mujoco_playground/tasks/agentic/tabletop_v0/README.md:1-22](). The local HTTP bridge serves observation states (`obs.json`) and annotated wrist camera frames (`wrist_cam.png`) while executing VLM-generated Python execution plans using high-level inverse kinematics (IK) primitives (`look_at`, `grasp`, `place`, `goto`, `move_by`, `move_until_contact`, `sweep`) [mujoco_playground/docs/agentic.rst:4-10]().

For detailed specifications on the VLM agent loop, embodiment abstractions, IK controller, calibration routines, and run entrypoints, see [Agentic Tabletop Manipulation](#4.3).

```mermaid
graph LR
    subgraph "Natural Language & VLM Space"
        PROMPT["AGENT_PROMPT.md<br/>VLM Task Prompt"]
        VLM["Vision-Language Model<br/>Gemini / External API"]
    end

    subgraph "Code Entity Space [mujoco_playground/tasks/agentic/tabletop_v0]"
        BRIDGE["run.py<br/>HTTP Server Bridge"]
        OBS["obs.json + wrist_cam.png<br/>State & Annotated Image"]
        PLAN["POST /plan<br/>Python Execution Plan"]
        IK["embodiment.py + IK Controller<br/>Primitive Execution"]
    end

    PROMPT --> VLM
    VLM -->|Requests| BRIDGE
    BRIDGE --> OBS
    OBS --> VLM
    VLM -->|Replies| PLAN
    PLAN -->|Executes via exec| IK
```

Sources: [mujoco_playground/tasks/agentic/tabletop_v0/README.md:1-22](), [mujoco_playground/docs/agentic.rst:4-10]()

## 4.4. Teleoperation

The `tasks/teleop/so101` package provides a leader-follower teleoperation pipeline for collecting expert demonstrations using physical or simulated SO-101 arms [mujoco_playground/tasks/teleop/so101/README.md:1-6](). Both simulation and real hardware share the identical runloop, leader agent interface, three-button foot-pedal episode gating (`a`/`s`/`d`), and MCAP logging integrations via the `safari-sdk` [mujoco_playground/tasks/teleop/so101/README.md:3-6, 56-61]().

For detailed information on teleoperation runloop operations, environment wiring, and MCAP data collection, see [Teleoperation](#4.4).

Sources: [mujoco_playground/tasks/teleop/so101/README.md:1-6, 56-61]()

## 4.5. System Identification

The `tasks/sysid` suite closes the sim-to-real gap for robotic platforms like the SO-101 and i2rt YAM by tuning simulated joint dynamics parameters to match trajectories recorded on hardware [mujoco_playground/docs/sysid.rst:1-7](). Utilizing the `mujoco.sysid` toolbox end-to-end, the optimization pipelines fit parameters such as `armature`, `frictionloss`, `stiffness`, `damping`, `kp`, and `kv` from teleoperation MCAP logs and generate interactive diagnostic HTML reports [mujoco_playground/docs/sysid.rst:6-45]().

For detailed information on excitation trajectory generation, data loaders, preflight checks, and optimization runloops, see [System Identification](#4.5).

```mermaid
graph LR
    subgraph "Data Acquisition Space"
        LOGS[".local/so101_teleop_logs<br/>MCAP Teleoperation Logs"]
        COLLECT["collect.py<br/>Excitation Trajectory Verification"]
    end

    subgraph "Code Entity Space [mujoco_playground/tasks/sysid]"
        RUN["run.py<br/>Sysid Optimization Entrypoint"]
        SYSID["mujoco.sysid Toolbox<br/>Gauss-Newton Optimization"]
        REPORT[".local/sysid_results/report.html<br/>Interactive Diagnostic Report"]
    end

    LOGS --> RUN
    COLLECT --> LOGS
    RUN --> SYSID
    SYSID --> REPORT
```

Sources: [mujoco_playground/docs/sysid.rst:1-45](), [mujoco_playground/tasks/sysid/so101/README.md:30-43]()

---

