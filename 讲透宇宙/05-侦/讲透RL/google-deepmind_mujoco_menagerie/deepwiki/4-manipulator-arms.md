<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_menagerie · page 4 Manipulator Arms · fetched 2026-11-13 -->

# Manipulator Arms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flexiv_rizon4/CHANGELOG.md](flexiv_rizon4/CHANGELOG.md)
- [flexiv_rizon4/LICENSE](flexiv_rizon4/LICENSE)
- [flexiv_rizon4/README.md](flexiv_rizon4/README.md)
- [flexiv_rizon4/compute_gains.py](flexiv_rizon4/compute_gains.py)
- [flexiv_rizon4/flexiv_rizon4.png](flexiv_rizon4/flexiv_rizon4.png)
- [flexiv_rizon4/flexiv_rizon4.xml](flexiv_rizon4/flexiv_rizon4.xml)
- [flexiv_rizon4/scene.xml](flexiv_rizon4/scene.xml)
- [franka_fr3/CHANGELOG.md](franka_fr3/CHANGELOG.md)
- [franka_fr3/README.md](franka_fr3/README.md)
- [franka_fr3/fr3.xml](franka_fr3/fr3.xml)
- [franka_fr3_v2/CHANGELOG.md](franka_fr3_v2/CHANGELOG.md)
- [franka_fr3_v2/fr3v2.xml](franka_fr3_v2/fr3v2.xml)

</details>



This page provides an overview of the robot arm models in the MuJoCo Menagerie repository, detailing their shared architectural patterns, actuator and gain conventions, and gain-computation utilities. For exhaustive details on specific arm models, consult the linked child pages.

## Architecture and Shared Conventions

Manipulator arms in MuJoCo Menagerie follow consistent MJCF structuring principles, utilizing kinematic chains of links connected by rotational joints (`<joint>`), separating visual meshes from collision geometries via `<default>` classes, and defining standard attachment points for grippers [franka_fr3/fr3.xml:6-19](), [flexiv_rizon4/flexiv_rizon4.xml:6-20]().

```mermaid
graph TD
    Root["World Body / Base"] --> J1["Joint 1 (Base Rotation)"]
    J1 --> L1["Link 1"]
    L1 --> J2["Joint 2 (Shoulder)"]
    J2 --> L2["Link 2"]
    L2 --> J3["Joint 3 (Elbow)"]
    J3 --> L3["Link 3"]
    L3 --> J4["Joint 4-7 (Wrist / End-Effector Chain)"]
    J4 --> Attachment["attachment_site"]
```
Sources: [franka_fr3/fr3.xml:70-130](), [flexiv_rizon4/flexiv_rizon4.xml:43-93]()

### Actuator Conventions and PD Gain Derivation

Arms use position-based actuators (`<position>`) or general actuators with affine bias, configured with parameters such as damping, armature, and friction loss [franka_fr3/fr3.xml:6-10](), [flexiv_rizon4/flexiv_rizon4.xml:95-103](). Advanced arms like the Flexiv Rizon 4 use explicit PD gain derivation workflows based on the joint-space mass matrix diagonal (`compute_gains.py`) [flexiv_rizon4/compute_gains.py:36-86](), [flexiv_rizon4/README.md:27-37]().

```mermaid
graph LR
    subgraph "Gain Derivation Workflow [flexiv_rizon4/compute_gains.py]"
        Model["mj_forward(model, data)"] --> MassMatrix["mj_fullM -> M"]
        MassMatrix --> Diag["Effective Inertia M_ii = diag(M)"]
        Diag --> Saturation["Saturation Angle & Frc Max"]
        Saturation --> Freq["Class Natural Frequency w_n"]
        Freq --> KP["kp = M_ii * w_n^2"]
        Freq --> KD["kd = 2 * zeta * M_ii * w_n"]
    end
```
Sources: [flexiv_rizon4/compute_gains.py:36-86](), [flexiv_rizon4/README.md:27-37]()

## Franka Emika Panda and FR3
For detailed documentation on the Franka Panda (`panda.xml`, `hand.xml`, MJX variants) and Franka Research 3 v1/v2 arm models [franka_fr3/fr3.xml:1-166](), [franka_fr3_v2/fr3v2.xml:1-169](), see [Franka Emika Panda and FR3](#4.1).

Sources: [franka_fr3/fr3.xml:1-166](), [franka_fr3_v2/fr3v2.xml:1-169]()

## AgileX PiPER
For detailed documentation on the AgileX PiPER 6-DOF arm model with integrated gripper, see [AgileX PiPER](#4.2).

Sources: [flexiv_rizon4/README.md:1-45]()

## uFactory Arms
For detailed documentation on the uFactory xArm7 and Lite6 arms along with their modular gripper options, see [uFactory Arms](#4.3).

Sources: [flexiv_rizon4/README.md:1-45]()

## Flexiv Rizon 4 and 4S
For documentation on the Flexiv Rizon 4 and 4S models, their joint actuator classes (`joint1`, `joint2`, `joint3`), and the `compute_gains.py` workflow [flexiv_rizon4/flexiv_rizon4.xml:1-108](), [flexiv_rizon4/compute_gains.py:1-89](), see [Flexiv Rizon 4 and 4S](#4.4).

Sources: [flexiv_rizon4/flexiv_rizon4.xml:1-108](), [flexiv_rizon4/compute_gains.py:1-89]()

## Universal Robots, KUKA, Kinova, FANUC and Sawyer
For industrial arm models including UR5e/UR10e, KUKA iiwa 14, Kinova Gen3, FANUC CRX-5iA, Rethink Sawyer, and Robotis OM-Y 3M, see [Universal Robots, KUKA, Kinova, FANUC and Sawyer](#4.5).

Sources: [flexiv_rizon4/README.md:1-45]()

## Low-Cost and Research Arms
For low-cost and research arms including SO-ARM100 variants, low_cost_robot_arm, ARX L5, I2RT YAM, Trossen WX250s/VX300s/WXAI, Unitree Z1, and Dynamixel 2R, see [Low-Cost and Research Arms](#4.6).

Sources: [flexiv_rizon4/README.md:1-45]()

---

