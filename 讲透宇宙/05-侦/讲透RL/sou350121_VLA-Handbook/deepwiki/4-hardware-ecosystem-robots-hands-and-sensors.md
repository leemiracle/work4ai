<!-- source: DeepWiki mcp.deepwiki.com · repo sou350121/VLA-Handbook · page 4 Hardware Ecosystem: Robots, Hands, and Sensors · fetched 2026-11-13 -->

# Hardware Ecosystem: Robots, Hands, and Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/BOOK.md](book/BOOK.md)
- [deployment/dexterous_hand_wuji.md](deployment/dexterous_hand_wuji.md)
- [deployment/optimus_hand_v2.md](deployment/optimus_hand_v2.md)
- [deployment/robot_hardware_selection_pricing.md](deployment/robot_hardware_selection_pricing.md)
- [product/README.md](product/README.md)
- [product/arms.md](product/arms.md)
- [product/do_we_need_humanoid_robots.md](product/do_we_need_humanoid_robots.md)
- [product/grippers.md](product/grippers.md)
- [product/hands.md](product/hands.md)
- [product/humanoids.md](product/humanoids.md)
- [product/mobile_bases.md](product/mobile_bases.md)
- [product/pmf_for_embodied_robotics.md](product/pmf_for_embodied_robotics.md)
- [product/sensors.md](product/sensors.md)

</details>



This page provides a high-level technical overview of the hardware ecosystem supported by the VLA-Handbook. It covers the full physical stack—from humanoid bodies and mobile bases to the End-of-Arm Tooling (EOAT) including dexterous hands, parallel grippers, and multi-modal tactile sensors. 

The repository organizes hardware information within the `product/` directory (11 files) and specific deployment guides in `deployment/`. This section serves as the entry point for understanding how VLA models interface with the physical world.

## The Hardware Hierarchy and Code Mapping

The following diagram bridges the "Natural Language Space" of hardware components to the "Code Entity Space" within the repository, focusing on how different hardware classes are represented and controlled.

**Diagram 1: Hardware-to-Code Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        H1["Humanoid Platform"]
        DH["Dexterous Hand"]
        TS["Tactile Sensor"]
        MA["Manipulator Arm"]
    end

    subgraph "Code Entity Space (product/ & deployment/)"
        direction TB
        URDF["URDF/MJCF Models"]
        SDK["wujihandros2 / wujihandpy"]
        DRV["EtherCAT / CAN / TPDO Protocols"]
        SIM["Xense_Sim (Isaac Sim)"]
        
        subgraph "Hardware Controllers"
            PI0["openpi.serving.server"]
            AVP["wuji-retargeting (AVP)"]
        end
    end

    H1 -->|Represented by| URDF
    DH -->|Controlled via| SDK
    DH -->|Communication| DRV
    TS -->|Simulated in| SIM
    MA -->|Action Stream| PI0
    DH -->|Teleop| AVP
```
Sources: [product/README.md:1-24](), [deployment/dexterous_hand_wuji.md:63-73](), [product/sensors.md:42-47]()

---

## 1. Dexterous Hands: Wuji, Optimus V2, and Tendon-Driven Designs
Dexterous hands are the primary execution units for complex VLA tasks. The handbook categorizes hands by their actuation lineages: **Integrated Direct-Drive** (e.g., Wuji 20-DOF) and **Tendon-Driven** (e.g., Tesla Optimus V2, Shadow Hand).

*   **Wuji Hand (20-DOF):** Features a "fully independent drive" system using motors, planetary gearsets, and bevel gears embedded directly in the finger joints [deployment/dexterous_hand_wuji.md:31-50](). It supports 1000Hz real-time feedback via the TPDO protocol [deployment/dexterous_hand_wuji.md:70-73]().
*   **Optimus V2 (22-DOF):** Utilizes a tendon-driven, under-actuated design with 17 actuators located in the forearm [deployment/optimus_hand_v2.md:6-10](). It relies on passive extension via O-rings and active flexion via Dyneema cables [deployment/optimus_hand_v2.md:17-24]().
*   **Comparison:** Direct-drive systems offer higher linearity and lower latency for VLA models, while tendon-driven designs achieve higher bio-mimicry and impact resistance [deployment/robot_hardware_selection_pricing.md:15-33]().

For details, see [Dexterous Hands: Wuji, Optimus V2, Shadow, and More](#4.1).

**Sources:** [deployment/dexterous_hand_wuji.md:1-50](), [deployment/optimus_hand_v2.md:1-30](), [deployment/robot_hardware_selection_pricing.md:9-50]()

---

## 2. Tactile Sensors: Visuo-Tactile, Magnetic, and ITPU Arrays
Tactile sensing is critical for resolving "visual occlusion" and achieving "delicate manipulation" in VLA closed-loop control [deployment/robot_hardware_selection_pricing.md:51-53]().

*   **Visuo-Tactile (Optical):** Sensors like **GelSight Mini** and **Daimon DM-Tac** use internal cameras to capture gel deformation at micron-level resolution [product/sensors.md:50-61]().
*   **Magnetic/ITPU Arrays:** **Xela uSkin** (magnetic) and **Parsen/PaXini** (ITPU) provide flexible, thin skins capable of 3-axis force sensing with high response frequencies (~1000Hz) [product/sensors.md:141-151](), [product/sensors.md:191-194]().
*   **Multi-modal Platforms:** The **XENSE-G1** series offers high-density sensing (50,000 points/cm²) and Wedge Shape (WS) variants for narrow-space operations [product/sensors.md:9-29]().

For details, see [Tactile Sensors: GelSight, DIGIT, uSkin, and More](#4.2).

**Sources:** [product/sensors.md:1-195](), [deployment/robot_hardware_selection_pricing.md:51-71]()

---

## 3. Humanoid Platforms, Arms, Grippers, and Mobile Bases
This section covers the "body" of the robot and simpler end-effectors used in mobile manipulation.

*   **Humanoid Platforms:** Includes **Tesla Optimus**, **Figure 02/03**, and the highly competitive **Unitree G1** (99k RMB) [product/humanoids.md:13-46](). The handbook includes Product-Market Fit (PMF) analysis debating the ROI of humanoid vs. wheeled forms [product/do_we_need_humanoid_robots.md:1-41]().
*   **Robotic Arms:** Covers research standards like the **WidowX 250** (ALOHA setup) and **UR5e**, as well as force-control leaders like **Franka Emika Research 3** [product/arms.md:3-65]().
*   **Parallel Grippers:** Highlights the industrial standard **Robotiq 2F-85** and high-precision alternatives like the **Daimon DM-Tac G** visuo-tactile gripper [product/grippers.md:5-30]().
*   **Mobile Bases:** Features the **AgileX LIMO/Scout** and the **Unitree Go2** quadruped used as a high-mobility base [product/mobile_bases.md:5-16]().

For details, see [Humanoid Platforms, Arms, Grippers, and Mobile Bases](#4.3).

**Sources:** [product/humanoids.md:1-86](), [product/arms.md:1-100](), [product/grippers.md:1-30](), [product/mobile_bases.md:1-21]()

---

## EOAT and Hardware Integration Architecture

The interaction between the VLA policy and hardware is managed through a "Brain-Cerebellum" split, where the high-level policy (Brain) generates action chunks that the low-level controller (Cerebellum) executes on specific hardware drivers.

**Diagram 2: EOAT Integration Pipeline**

```mermaid
graph LR
    subgraph "Action Generation"
        VLA["VLA Policy (π0/RT-2)"]
        CHUNKS["Action Chunks (HDF5/RLDS)"]
    end

    subgraph "Cerebellum (Deployment Layer)"
        ROS["ROS2 Node / Controller"]
        CALIB["Calibration (Hand-Eye/Zero)"]
        INTERP["Linear Interpolation"]
    end

    subgraph "Physical Hardware (EOAT)"
        WUJI["Wuji (1000Hz TPDO)"]
        ROBOTIQ["Robotiq (Modbus/RTU)"]
        GELSIGHT["GelSight (OpenCV/PyTouch)"]
    end

    VLA --> CHUNKS
    CHUNKS --> ROS
    ROS --> CALIB
    CALIB --> INTERP
    INTERP --> WUJI
    INTERP --> ROBOTIQ
    GELSIGHT -->|Feedback| VLA
```
Sources: [deployment/dexterous_hand_wuji.md:70-73](), [product/grippers.md:5-13](), [product/sensors.md:132-135]()

### Hardware Selection Matrix
| Category | High Performance | High Cost-Effectiveness | Research Standard |
| :--- | :--- | :--- | :--- |
| **Dexterous Hand** | Shadow Hand [product/hands.md:5-11]() | Agibot OmniHand [product/hands.md:29-35]() | Wonik Allegro [product/hands.md:57-63]() |
| **Tactile Sensor** | Daimon DM-Tac [product/sensors.md:74-81]() | Meta DIGIT [product/sensors.md:124-135]() | GelSight Mini [product/sensors.md:54-61]() |
| **Robotic Arm** | Franka Research 3 [product/arms.md:57-64]() | UFACTORY xArm 6 [product/arms.md:49-55]() | WidowX 250 [product/arms.md:3-7]() |

**Sources:** [product/hands.md:1-86](), [product/sensors.md:1-195](), [product/arms.md:1-123]()

---

