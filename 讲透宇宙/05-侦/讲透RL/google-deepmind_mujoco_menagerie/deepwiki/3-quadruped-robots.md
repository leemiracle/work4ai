<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_menagerie · page 3 Quadruped Robots · fetched 2026-11-13 -->

# Quadruped Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [google_barkour_v0/barkour_v0.xml](google_barkour_v0/barkour_v0.xml)
- [google_barkour_v0/scene_barkour.xml](google_barkour_v0/scene_barkour.xml)
- [google_barkour_vb/README.md](google_barkour_vb/README.md)
- [google_barkour_vb/assets/hfield.png](google_barkour_vb/assets/hfield.png)
- [google_barkour_vb/barkour_vb.png](google_barkour_vb/barkour_vb.png)
- [google_barkour_vb/barkour_vb.xml](google_barkour_vb/barkour_vb.xml)
- [google_barkour_vb/barkour_vb_mjx.xml](google_barkour_vb/barkour_vb_mjx.xml)
- [google_barkour_vb/scene.xml](google_barkour_vb/scene.xml)
- [google_barkour_vb/scene_hfield_mjx.xml](google_barkour_vb/scene_hfield_mjx.xml)
- [google_barkour_vb/scene_mjx.xml](google_barkour_vb/scene_mjx.xml)
- [google_robot/robot.xml](google_robot/robot.xml)
- [unitree_go2/CHANGELOG.md](unitree_go2/CHANGELOG.md)
- [unitree_go2/README.md](unitree_go2/README.md)
- [unitree_go2/go2.xml](unitree_go2/go2.xml)
- [unitree_go2/go2_mjx.png](unitree_go2/go2_mjx.png)
- [unitree_go2/go2_mjx.xml](unitree_go2/go2_mjx.xml)
- [unitree_go2/scene_mjx.xml](unitree_go2/scene_mjx.xml)

</details>



This page provides an overview of the quadruped robot models available in the MuJoCo Menagerie repository. These models represent four-legged robotic systems from various manufacturers, standardized for simulation in the MuJoCo physics engine and optimized for JAX-based acceleration via MJX. 

For detailed technical specifications, derivation pipelines, and scene configurations, refer to the child pages linked below.

---

## Overview of Quadruped Architecture and Conventions

Most quadruped models in the repository share a common kinematic and dynamic layout. They consist of a floating base (`freejoint`) representing the torso, connected to four limbs (Front Left, Front Right, Rear Left, Rear Right). Each limb typically features three degrees of freedom: hip abduction/adduction, hip flexion/extension, and knee flexion/extension.

**Diagram: Quadruped Kinematic Hierarchy and Code Entities**

```mermaid
graph TD
    subgraph "Root and Limb Hierarchy"
        base["base / torso (freejoint)"] --> FL_hip["FL_hip (body)"]
        base --> FR_hip["FR_hip (body)"]
        base --> RL_hip["RL_hip (body)"]
        base --> RR_hip["RR_hip (body)"]

        FL_hip --> FL_hip_joint["FL_hip_joint (abduction)"]
        FL_hip_joint --> FL_thigh["FL_thigh (body)"]
        FL_thigh --> FL_thigh_joint["FL_thigh_joint (hip)"]
        FL_thigh_joint --> FL_calf["FL_calf (body)"]
        FL_calf --> FL_calf_joint["FL_calf_joint (knee)"]
        FL_calf_joint --> FL_foot["FL (geom / site)"]
    end
```

Sources: [unitree_go2/go2.xml:64-104](), [google_barkour_vb/barkour_vb_mjx.xml:78-133]()

### Actuation, Sensors, and MJX Variants

Quadruped models use either general or position-controlled actuators configured with appropriate force ranges, damping, and armature [unitree_go2/go2.xml:9-10](), [google_barkour_vb/barkour_vb_mjx.xml:27-40](). Standard inertial measurement units (IMUs) are attached to the torso via `<site>` elements to provide orientation, gyro, and accelerometer feedback [unitree_go2/go2_mjx.xml:85](), [google_barkour_vb/barkour_vb_mjx.xml:89]().

To support fast reinforcement learning and hardware-in-the-loop simulation, many models provide dedicated MJX variants (`*_mjx.xml`) featuring simplified collision spheres, pyramidal friction cones, and adjusted solver parameters [unitree_go2/README.md:37-49](), [google_barkour_vb/README.md:22-30]().

---

## Child Pages

- ## 3.1 Unitree Go2
  The Unitree Go2 package provides models for the modern Go2 quadruped robot [unitree_go2/README.md:10-16](). It includes `go2.xml`, `scene.xml`, and the optimized `go2_mjx.xml` variant [unitree_go2/README.md:37-39](). For complete details on its URDF-to-MJCF conversion, foot contact parameter tuning, and MJX modifications, see [Unitree Go2](#3.1).

- ## 3.2 Google Barkour vB
  The Google Barkour vB package models the agile quadruped developed by Google, along with its earlier v0 variant [google_barkour_vb/README.md:1-12](), [google_barkour_v0/barkour_v0.xml:1-5](). It features detailed camera sensors, Vicon marker sites [google_barkour_vb/barkour_vb_mjx.xml:80-118](), and specialized terrain integration scenes like heightfields (`scene_hfield_mjx.xml`) [google_barkour_vb/scene_hfield_mjx.xml:1-18](). For details on its sensor suite and MJX integration, see [Google Barkour vB](#3.2).

- ## 3.3 ANYbotics ANYmal C
  The ANYbotics ANYmal models provide robust descriptions for the ANYmal B and C quadrupeds [anybotics_anymal_c/anymal_c_mjx.xml:1-10](). These industrial quadrupeds feature specialized position-controlled series elastic actuators and rugged collision meshes optimized for wheeled-legged or quadrupedal locomotion research. For details, see [ANYbotics ANYmal C](#3.3).

- ## 3.4 Boston Dynamics Spot and Unitree A1/Go1
  This section covers classic and commercial quadruped platforms, including the Boston Dynamics Spot model (with and without its manipulator arm attachment) as well as Unitree's earlier research platforms, the A1 and Go1 [unitree_a1/README.md](), [unitree_go1/README.md](). For kinematic trees, joint limits, and controller setups for these platforms, see [Boston Dynamics Spot and Unitree A1/Go1](#3.4).

Sources: [unitree_go2/README.md](), [google_barkour_vb/README.md](), [anybotics_anymal_c/anymal_c_mjx.xml]()

---

