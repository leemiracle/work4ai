<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_menagerie · page 7 Aerial Robots · fetched 2026-11-13 -->

# Aerial Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitcraze_crazyflie_2/LICENSE](bitcraze_crazyflie_2/LICENSE)
- [bitcraze_crazyflie_2/README.md](bitcraze_crazyflie_2/README.md)
- [bitcraze_crazyflie_2/cf2.png](bitcraze_crazyflie_2/cf2.png)
- [bitcraze_crazyflie_2/cf2.xml](bitcraze_crazyflie_2/cf2.xml)
- [skydio_x2/LICENSE](skydio_x2/LICENSE)
- [skydio_x2/README.md](skydio_x2/README.md)
- [skydio_x2/assets/X2_lowpoly.obj](skydio_x2/assets/X2_lowpoly.obj)
- [skydio_x2/assets/X2_lowpoly_texture_SpinningProps_1024.png](skydio_x2/assets/X2_lowpoly_texture_SpinningProps_1024.png)
- [skydio_x2/scene.xml](skydio_x2/scene.xml)
- [skydio_x2/x2.png](skydio_x2/x2.png)
- [skydio_x2/x2.xml](skydio_x2/x2.xml)

</details>



## Purpose and Scope

This document provides an overview of aerial robot models available in the MuJoCo Menagerie repository, specifically covering unmanned aerial vehicles (UAVs) like quadrotors. Currently, the collection includes models such as the Bitcraze Crazyflie 2 [bitcraze_crazyflie_2/README.md:12]() and the Skydio X2 [skydio_x2/README.md:12](). This parent page gives a high-level overview of their rotor and thrust actuator modeling, scene layouts, and shared simulation conventions. 

For detailed technical specifications, model files, and scenes, see the child pages:
- [Bitcraze Crazyflie 2](#7.1) — Detailed documentation of the Crazyflie 2 quadrotor model.
- [Skydio X2](#7.2) — Detailed documentation of the Skydio X2 drone model and its scene.

For other robot categories, refer to:
- Legged Robots: [Quadruped Robots](#3)
- Arm Manipulators: [Manipulator Arms](#4)
- Mobile Ground Robots: [Mobile Platforms and Specialty Models](#6)

Sources: [bitcraze_crazyflie_2/README.md:1-27](), [skydio_x2/README.md:1-20]()

## Overview of Aerial Models

Aerial robots in MuJoCo Menagerie represent UAV systems with realistic physics settings, inertia parameters, visual/collision geometries, and specialized motor/thrust control mappings. 

```mermaid
graph TD
    subgraph "Aerial Robots Overview"
        CF2["Bitcraze Crazyflie 2\n[bitcraze_crazyflie_2/cf2.xml]()"]
        X2["Skydio X2\n[skydio_x2/x2.xml]()"]
        
        CF2 --> CF2Act["Body Thrust + Body Moments\n[bitcraze_crazyflie_2/cf2.xml:117-122]()"]
        X2 --> X2Act["Individual Rotor Motors\n[skydio_x2/x2.xml:54-59]()"]
    end
```

Sources: [bitcraze_crazyflie_2/cf2.xml:1-133](), [skydio_x2/x2.xml:1-70]()

## Models in Collection

### Bitcraze Crazyflie 2

The Bitcraze Crazyflie 2 is a compact, lightweight research quadrotor. Its MJCF model is defined in `bitcraze_crazyflie_2/cf2.xml` and features combined body thrust and rotational moments acting on an inertial frame site [bitcraze_crazyflie_2/cf2.xml:117-122](). For detailed information, see [Bitcraze Crazyflie 2](#7.1).

Sources: [bitcraze_crazyflie_2/README.md:10-18](), [bitcraze_crazyflie_2/cf2.xml:1-133]()

### Skydio X2

The Skydio X2 drone model is defined in `skydio_x2/x2.xml` with assets provided under the Apache 2.0 license [skydio_x2/README.md:12](). It uses explicit individual rotor geoms and motor actuators mapped to four thrust sites (`thrust1` through `thrust4`) [skydio_x2/x2.xml:47-59](). For detailed information, see [Skydio X2](#7.2).

Sources: [skydio_x2/README.md:10-20](), [skydio_x2/x2.xml:1-70]()

## Rotor and Thrust Actuator Modeling

Aerial models in the collection adopt different abstraction levels for propulsion:

1. **Body-Frame Aggregate Actuation (`cf2.xml`)**: Combines total vertical thrust and 3-axis moments into a single actuation site (`actuation`) using configuration gear matrices [bitcraze_crazyflie_2/cf2.xml:117-122]().
2. **Individual Rotor Actuation (`x2.xml`)**: Maps separate motor instances directly to individual propeller sites (`thrust1` to `thrust4`) with explicit torque coefficients via the `gear` attribute [skydio_x2/x2.xml:54-59]().

```mermaid
graph TD
    subgraph "Actuation Paradigms"
        CF2_Approach["Aggregate Body Actuation\n[bitcraze_crazyflie_2/cf2.xml:117-122]()"]
        X2_Approach["Distributed Rotor Actuation\n[skydio_x2/x2.xml:54-59]()"]
        
        CF2_Approach --> CF2_Motors["Motors for body_thrust,\nx_moment, y_moment, z_moment"]
        X2_Approach --> X2_Motors["Motors for thrust1,\nthrust2, thrust3, thrust4"]
    end
```

Sources: [bitcraze_crazyflie_2/cf2.xml:117-122](), [skydio_x2/x2.xml:54-59]()

---

