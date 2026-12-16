<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_menagerie · page 6 Mobile Platforms and Specialty Models · fetched 2026-11-13 -->

# Mobile Platforms and Specialty Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hello_robot_stretch/README.md](hello_robot_stretch/README.md)
- [hello_robot_stretch/stretch.xml](hello_robot_stretch/stretch.xml)
- [hello_robot_stretch_3/README.md](hello_robot_stretch_3/README.md)
- [hello_robot_stretch_3/stretch.xml](hello_robot_stretch_3/stretch.xml)
- [robot_soccer_kit/README.md](robot_soccer_kit/README.md)
- [robot_soccer_kit/config.json](robot_soccer_kit/config.json)
- [robot_soccer_kit/robot_soccer_kit.xml](robot_soccer_kit/robot_soccer_kit.xml)
- [robot_soccer_kit/scene.xml](robot_soccer_kit/scene.xml)
- [ufactory_xarm7/README.md](ufactory_xarm7/README.md)

</details>



## Purpose and Scope

This page provides an overview of mobile manipulation platforms, wheeled mobile robots, and non-standard biomechanical or specialty models available in the MuJoCo Menagerie repository. These systems combine mobile bases, multi-DoF arms, omnidirectional wheels, compliant foot structures, and specialized sensor modules. 

Because this is a parent page, it covers high-level concepts and structural relationships. For detailed configuration parameters, URDF-to-MJCF derivation steps, joint limits, and actuator maps, refer to the child pages:
- [Hello Robot Stretch](#6.1)
- [PAL TIAGo, Tidybot and Rainbow RB-Y1](#6.2)
- [Specialty Models: flybody, IIT SoftFoot, Robot Soccer Kit, RealSense D435i](#6.3)

Sources: [hello_robot_stretch/README.md:1-32](), [hello_robot_stretch_3/README.md:1-32](), [robot_soccer_kit/README.md:1-21]()

---

## 6.1 Hello Robot Stretch

The `hello_robot_stretch` and `hello_robot_stretch_3` packages model the Hello Robot Stretch 2 and Stretch 3 mobile manipulators [hello_robot_stretch/README.md:1-13](), [hello_robot_stretch_3/README.md:1-13](). These systems feature a differential drive mobile base, a vertical lift joint, a telescoping arm, a multi-DoF wrist (in version 3), and an end-effector/gripper [hello_robot_stretch/stretch.xml:12-46](), [hello_robot_stretch_3/stretch.xml:12-62]().

The models utilize implicit fast integrators, elliptic friction cones, and specialized contact exclusions to handle tight telescoping mechanisms and caster wheels [hello_robot_stretch/stretch.xml:4-6](), [hello_robot_stretch_3/stretch.xml:4-6](). For deep technical coverage of joint hierarchies, tendon-coupled extension, actuator configurations, and camera sensors, see [Hello Robot Stretch](#6.1).

Sources: [hello_robot_stretch/stretch.xml:1-59](), [hello_robot_stretch_3/stretch.xml:1-77]()

---

## 6.2 PAL TIAGo, Tidybot and Rainbow RB-Y1

This category encompasses sophisticated wheeled mobile manipulators designed for indoor service, logistics, and mobile manipulation research. It includes the `pal_tiago` and `pal_tiago_dual` models (with motor, position, and velocity actuator variants), Stanford's `stanford_tidybot`, the `rainbow_robotics_rby1` dual-arm platform, and the `google_robot` mobile manipulator.

These models bridge the gap between wheeled base navigation and articulated manipulation, requiring robust contact modeling, torso elevation joints, and complex kinematic trees. For full details on their actuator variants and scene configurations, see [PAL TIAGo, Tidybot and Rainbow RB-Y1](#6.2).

Sources: [robot_soccer_kit/README.md:1-7]()

---

## 6.3 Specialty Models: flybody, IIT SoftFoot, Robot Soccer Kit, RealSense D435i

The repository also houses non-standard specialty entries that do not fit neatly into humanoid, quadruped, or traditional arm categories. Notable models include:
- **flybody**: A detailed biomechanical fruit-fly simulation model.
- **IIT SoftFoot**: A compliant, underactuated robotic foot design.
- **Robot Soccer Kit**: An omnidirectional robot platform featuring passive rollers on each wheel [robot_soccer_kit/README.md:1-5](), configured via `config.json` [robot_soccer_kit/config.json:1-29]() and loaded within `scene.xml` [robot_soccer_kit/scene.xml:1-21]().
- **RealSense D435i**: A standalone depth-sensor and IMU module.

```mermaid
graph TD
    subgraph "Specialty_Models_Space"
        RSK["robot_soccer_kit/robot_soccer_kit.xml"]
        SCN["robot_soccer_kit/scene.xml"]
        CFG["robot_soccer_kit/config.json"]
        
        RSK -->|Included in| SCN
        CFG -->|Generated via| RSK
        
        SFT["IIT SoftFoot"]
        FLY["flybody Model"]
        CAM["RealSense D435i"]
    end
```

For complete descriptions of these specialty hardware models, derivation pipelines, and sensor definitions, see [Specialty Models: flybody, IIT SoftFoot, Robot Soccer Kit, RealSense D435i](#6.3).

Sources: [robot_soccer_kit/README.md:1-21](), [robot_soccer_kit/config.json:1-29](), [robot_soccer_kit/scene.xml:1-21](), [robot_soccer_kit/robot_soccer_kit.xml:1-15]()

---

## Summary of Mobile and Specialty Models

| Model Directory | Category | Key Components / Actuators | Primary Reference |
|-----------------|----------|-----------------------------|-------------------|
| `hello_robot_stretch` | Mobile Manipulator | Differential drive, lift, telescoping arm, gripper | [hello_robot_stretch/stretch.xml:1-59]() |
| `hello_robot_stretch_3` | Mobile Manipulator | Updated wrist (pitch/roll), D405/nav cameras, IMU | [hello_robot_stretch_3/stretch.xml:1-77]() |
| `robot_soccer_kit` | Specialty Mobile Base | Omnidirectional wheels, passive roller joints | [robot_soccer_kit/robot_soccer_kit.xml:1-15]() |

Sources: [hello_robot_stretch/stretch.xml:1-59](), [hello_robot_stretch_3/stretch.xml:1-77](), [robot_soccer_kit/robot_soccer_kit.xml:1-15]()

---

