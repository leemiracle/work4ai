<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_menagerie · page 5 Grippers and Hands · fetched 2026-11-13 -->

# Grippers and Hands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leap_hand/CHANGELOG.md](leap_hand/CHANGELOG.md)
- [leap_hand/README.md](leap_hand/README.md)
- [leap_hand/assets/palm_left.obj](leap_hand/assets/palm_left.obj)
- [leap_hand/assets/palm_right.obj](leap_hand/assets/palm_right.obj)
- [leap_hand/assets/thumb_mp_left.obj](leap_hand/assets/thumb_mp_left.obj)
- [leap_hand/left_hand.xml](leap_hand/left_hand.xml)
- [leap_hand/right_hand.png](leap_hand/right_hand.png)
- [leap_hand/right_hand.xml](leap_hand/right_hand.xml)
- [leap_hand/scene_left.xml](leap_hand/scene_left.xml)
- [leap_hand/scene_right.xml](leap_hand/scene_right.xml)
- [robotiq_2f85_v4/2f85.png](robotiq_2f85_v4/2f85.png)
- [robotiq_2f85_v4/2f85.xml](robotiq_2f85_v4/2f85.xml)
- [robotiq_2f85_v4/LICENSE](robotiq_2f85_v4/LICENSE)
- [robotiq_2f85_v4/README.md](robotiq_2f85_v4/README.md)
- [robotiq_2f85_v4/assets/base.stl](robotiq_2f85_v4/assets/base.stl)
- [robotiq_2f85_v4/assets/base_coupling.stl](robotiq_2f85_v4/assets/base_coupling.stl)
- [robotiq_2f85_v4/assets/c-a01-85-open.stl](robotiq_2f85_v4/assets/c-a01-85-open.stl)
- [robotiq_2f85_v4/assets/coupler.stl](robotiq_2f85_v4/assets/coupler.stl)
- [robotiq_2f85_v4/assets/driver.stl](robotiq_2f85_v4/assets/driver.stl)
- [robotiq_2f85_v4/assets/follower.stl](robotiq_2f85_v4/assets/follower.stl)

</details>



This page provides a high-level overview of the end-effector models available in the MuJoCo Menagerie repository, ranging from simple parallel industrial grippers to complex anthropomorphic multi-finger dexterous hands. Because this is a parent documentation page, detailed descriptions of specific robot platforms are delegated to dedicated child pages. 

For technical details regarding individual systems, see the child pages:
- [ALOHA Bimanual System](#5.1)
- [Shadow Hand and Shadow DexEE](#5.2)
- [LEAP Hand](#5.3)
- [Robotiq 2F85 Gripper](#5.4)
- [Sharpa Wave Tactile Hand](#5.5)
- [Other Hands and Grippers](#5.6)

---

## End-Effector Taxonomy and Code Mapping

The repository organizes end-effectors by their mechanical architecture and control complexity. Parallel grippers typically utilize a 1-DOF linkage or direct linear drive coupled via equality constraints or tendons, whereas dexterous hands feature high-dimensional joint hierarchies requiring specialized solvers and implicit integrators.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ParallelGripper["Parallel Industrial Grippers"]
        DexterousHand["Multi-Finger Dexterous Hands"]
        BimanualSystem["Bimanual End-Effector Set"]
    end

    subgraph "Code Entity Space"
        RobotiqModel["robotiq_2f85_v4/2f85.xml"]
        LeapModel["leap_hand/right_hand.xml"]
        ShadowModel["shadow_hand/right_hand.xml"]
        AlohaModel["aloha/aloha.xml"]
    end

    ParallelGripper --> RobotiqModel
    DexterousHand --> LeapModel
    DexterousHand --> ShadowModel
    BimanualSystem --> AlohaModel

    classDef default stroke-width:1px
```
Sources: [robotiq_2f85_v4/2f85.xml](), [leap_hand/right_hand.xml](), [shadow_hand/right_hand.xml]()

---

## Summary of End-Effector Models

### ALOHA Bimanual System
The ALOHA bimanual setup integrates custom single-DoF parallel grippers at the end of dual 6-DoF arms. Finger motion is synchronized using equality constraints and tendon definitions within the system architecture.
For details, see [ALOHA Bimanual System](#5.1).
Sources: [aloha/aloha.xml]()

### Shadow Hand and Shadow DexEE
The Shadow Hand models provide highly articulated anthropomorphic end-effectors with 22 degrees of freedom, featuring complex tendon routings and detailed contact geometries for dexterous manipulation.
For details, see [Shadow Hand and Shadow DexEE](#5.2).
Sources: [shadow_hand/right_hand.xml]()

### LEAP Hand
The LEAP Hand models (`right_hand.xml` and `left_hand.xml`) provide anthropomorphic 16-DoF configurations derived from public URDF files. They implement specialized joint classes (`mcp`, `rot`, `pip`, `dip`) and position actuators [leap_hand/right_hand.xml:46-133]().
For details, see [LEAP Hand](#5.3).
Sources: [leap_hand/right_hand.xml](), [leap_hand/README.md]()

### Robotiq 2F85 Gripper
The Robotiq 2F85 v4 gripper uses a 4-bar linkage mechanism driven by a single motor tendon. It defines default classes for driver, follower, and spring link elements, alongside custom collision boxes (`pad_box1`, `pad_box2`) for finger pads [robotiq_2f85_v4/2f85.xml:23-54]().
For details, see [Robotiq 2F85 Gripper](#5.4).
Sources: [robotiq_2f85_v4/2f85.xml](), [robotiq_2f85_v4/README.md]()

### Sharpa Wave Tactile Hand
The Sharpa Wave hand models a 22-DoF anthropomorphic system equipped with elastomer tactile pads, supported by automated asset mirroring pipelines (`make_right.py`).
For details, see [Sharpa Wave Tactile Hand](#5.5).
Sources: [leap_hand/README.md]()

### Other Hands and Grippers
Includes alternative end-effectors such as the Wonik Allegro, Tetheria Aero Hand Open, UMI gripper, Unitree Z1 gripper, and the Franka hand module.
For details, see [Other Hands and Grippers](#5.6).
Sources: [robotiq_2f85_v4/2f85.xml]()

---

## Shared Contact, Friction, and Simulation Modeling

Accurate simulation of end-effectors requires careful tuning of constraint parameters, friction cones, and integrators. Most complex hands and grippers configure elliptic friction cones and high impedance ratios (`impratio`) to handle multi-contact grasping stability.

```mermaid
graph TD
    subgraph "Physics Options & Solvers"
        Option["mujoco option\n- cone=elliptic\n- impratio=100\n- integrator=implicitfast"]
        Defaults["mujoco default\n- geom solimp/solref\n- joint damping/frictionloss\n- position kp/kv"]
        Geom["Geom Classes\n- collision (group 3)\n- visual (group 2)\n- high friction fingertips"]
    end

    Option --> Defaults
    Defaults --> Geom

    classDef default stroke-width:1px
```
Sources: [leap_hand/right_hand.xml:3-44](), [robotiq_2f85_v4/2f85.xml:4-54]()

---

