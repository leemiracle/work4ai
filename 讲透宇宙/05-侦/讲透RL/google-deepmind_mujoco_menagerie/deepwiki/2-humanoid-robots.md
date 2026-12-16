<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_menagerie · page 2 Humanoid Robots · fetched 2026-11-13 -->

# Humanoid Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apptronik_apollo/CHANGELOG.md](apptronik_apollo/CHANGELOG.md)
- [apptronik_apollo/README.md](apptronik_apollo/README.md)
- [apptronik_apollo/apptronik_apollo.xml](apptronik_apollo/apptronik_apollo.xml)
- [berkeley_humanoid/CHANGELOG.md](berkeley_humanoid/CHANGELOG.md)
- [berkeley_humanoid/berkeley_humanoid.xml](berkeley_humanoid/berkeley_humanoid.xml)
- [booster_t1/CHANGELOG.md](booster_t1/CHANGELOG.md)
- [booster_t1/t1.xml](booster_t1/t1.xml)
- [fourier_n1/CHANGELOG.md](fourier_n1/CHANGELOG.md)
- [fourier_n1/n1.xml](fourier_n1/n1.xml)
- [pal_talos/CHANGELOG.md](pal_talos/CHANGELOG.md)
- [pal_tiago/CHANGELOG.md](pal_tiago/CHANGELOG.md)
- [pal_tiago_dual/CHANGELOG.md](pal_tiago_dual/CHANGELOG.md)
- [unitree_g1/CHANGELOG.md](unitree_g1/CHANGELOG.md)
- [unitree_g1/README.md](unitree_g1/README.md)
- [unitree_g1/g1.png](unitree_g1/g1.png)
- [unitree_g1/g1.xml](unitree_g1/g1.xml)
- [unitree_g1/g1_mjlab.xml](unitree_g1/g1_mjlab.xml)
- [unitree_g1/g1_mjx.xml](unitree_g1/g1_mjx.xml)
- [unitree_g1/g1_mjx_colliders.png](unitree_g1/g1_mjx_colliders.png)
- [unitree_g1/g1_with_hands.xml](unitree_g1/g1_with_hands.xml)
- [unitree_g1/scene.xml](unitree_g1/scene.xml)
- [unitree_g1/scene_mjx.xml](unitree_g1/scene_mjx.xml)

</details>



This page provides an overview of the humanoid and musculoskeletal humanoid models available in the MuJoCo Menagerie. Humanoid robots share common architectural patterns, including a 6-DOF floating base joint (`type="free"`), integrated IMU sensors for orientation and motion feedback, and standardized position or motor actuator classes configured for stable PD control under the `implicitfast` integrator [apptronik_apollo/apptronik_apollo.xml:1-91](), [unitree_g1/g1.xml:1-70](), [fourier_n1/n1.xml:1-81]().

```mermaid
graph TD
    Humanoids["Humanoid Robots Category"] --> Apollo["Apptronik Apollo"]
    Humanoids --> G1["Unitree G1"]
    Humanoids --> Others["Other Humanoids & Bipeds"]
    Humanoids --> MSHuman["MS-Human-700 Musculoskeletal"]
```

Sources: [apptronik_apollo/apptronik_apollo.xml:1-91](), [unitree_g1/g1.xml:1-70](), [fourier_n1/n1.xml:1-81]()

---

## 2.1. Apptronik Apollo

The **Apptronik Apollo** model is a full-size humanoid robot featuring over 35 degrees of freedom, detailed kinematic chains for the torso, arms, and legs, and integrated Ability Hand assets [apptronik_apollo/apptronik_apollo.xml:1-73](). It uses precise inertial properties and collision geometries paired with explicit joint limits and damping parameters [apptronik_apollo/apptronik_apollo.xml:6-112]().

For detailed documentation, kinematics, and configuration, see [Apptronik Apollo](#2.1).

Sources: [apptronik_apollo/apptronik_apollo.xml:1-112]()

---

## 2.2. Unitree G1

The **Unitree G1** is a compact 29-DOF humanoid robot [unitree_g1/g1.xml:1-70]() available in several variants, including the standard model (`g1.xml`) [unitree_g1/g1.xml:1-30](), the hand-equipped version (`g1_with_hands.xml`) [unitree_g1/g1_with_hands.xml:1-25](), the reinforcement learning optimized MJX version (`g1_mjx.xml`) [unitree_g1/g1_mjx.xml:1-27](), and the programmatic `mjlab` variant (`g1_mjlab.xml`) [unitree_g1/g1_mjlab.xml:1-18]().

For detailed documentation of variants, colliders, and keyframes, see [Unitree G1](#2.2).

Sources: [unitree_g1/g1.xml:1-70](), [unitree_g1/g1_mjx.xml:1-27](), [unitree_g1/g1_mjlab.xml:1-18]()

---

## 2.3. Other Humanoids and Bipeds

The menagerie includes a wide selection of alternative bipedal and humanoid systems spanning research platforms and commercial robots. This includes the Unitree H1, Booster T1 [booster_t1/t1.xml](), Fourier N1 [fourier_n1/n1.xml:1-35](), Berkeley Humanoid, PAL Talos, PNDbotics Adam Lite, Robotis OP3, Agility Cassie, and the ToddlerBot 2XC/2XM families.

For detailed breakdowns of these systems, see [Other Humanoids and Bipeds](#2.3).

Sources: [fourier_n1/n1.xml:1-35]()

---

## 2.4. MS-Human-700 Musculoskeletal Model

The `ms_human_700` model provides a biomechanically detailed musculoskeletal human representation. It leverages modular assets for muscle-tendon units, equality constraints, complex geometries, and specialized base, locomotion, and manipulation variants complete with dedicated simulation scenes.

For comprehensive details on muscle definitions and scene variants, see [MS-Human-700 Musculoskeletal Model](#2.4).

Sources: [apptronik_apollo/apptronik_apollo.xml:1-25]()

---

