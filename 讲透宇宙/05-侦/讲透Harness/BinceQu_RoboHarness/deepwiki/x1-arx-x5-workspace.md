<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · extra page ARX X5 Workspace · fetched 2026-11-13 -->

# ARX X5 Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/robot_asset.json](configs/robot_asset.json)

</details>



## Purpose and Scope
This page details the **ARX X5 Workspace** within the RoboHarness V2 architecture (`harness/v2/`), contrasting its implementation, robot configuration, tool suite, perception stack, and skill execution model with the R1 Pro workspace [`README.md:36-50](). While the R1 Pro workspace targets household embodied manipulation inside the BEHAVIOR-1K simulator (`eval/behavior/`), the ARX X5 workspace is engineered for agile benchtop and manipulation primitives hosted on the RoboDojo backend (`eval/robodojo/`) [`README.md:61]().

---

## 1. Robot Configuration and Backend Integration

The ARX X5 workspace differs fundamentally from R1 Pro in its physical kinematics, URDF/USD asset definitions, and simulation backend binding. 

* **Simulation Backend**: R1 Pro binds to the OmniGibson/BEHAVIOR-1K evaluator stack (`eval/behavior/`), whereas ARX X5 interfaces with the RoboDojo runtime environment (`eval/robodojo/`) [`README.md:61-64]().
* **Kinematic Chain**: The ARX X5 features a distinct joint configuration optimized for compact arm manipulation, contrasting with the multi-DOF humanoid/wheeled bimanual morphology of R1 Pro configured via `configs/robot_asset.json` [`configs/robot_asset.json:1-6]().

### Natural Language to Code Entity Space: Configuration & Backend Routing

The following diagram bridges natural language task descriptions and agent intent to the underlying code entities governing the ARX X5 workspace setup and execution:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1[""Load ARX X5 workspace and initialize benchtop task""
        NL2[""Connect agent to RoboDojo backend""]
    end

    subgraph "Code Entity Space"
        CE1[""harness/v2/session.py:WorkspaceSession""]
        CE2[""eval/robodojo/server.py:RoboDojoServer""]
        CE3[""configs/robot_asset.json""]
    end

    NL1 --> CE1
    NL2 --> CE2
    CE1 -.-> CE3
```
*Sources: [README.md:36-50](), [configs/robot_asset.json:1-6]()*,

---

## 2. Workspace Tool Suite

Unlike the R1 Pro workspace—which exposes bimanual height adjustment, chassis locomotion, and pitch tools [`README.md:46-50]()—the ARX X5 tool suite focuses on direct cartesian end-effector control, joint-space commands, and specialized gripper actuation native to the X5 hardware profile.

| Tool Category | R1 Pro Workspace (`eval/behavior`) | ARX X5 Workspace (`eval/robodojo`) |
| --- | --- | --- |
| **Locomotion / Base** | Chassis translation & height adjustment | Fixed base or simplified mobile platform bindings |
| **Arm Control** | 8-DOF humanoid bimanual IK & torso pitch | 6-DOF / 5-DOF specialized arm joint commands |
| **End-Effector** | Parallel jaw / suction grasp planning | ARX X5 gripper state and force/position feedback |
| **Transport Layer** | Shared transport via `eval/behavior/` | Direct gRPC/HTTP transport via `eval/robodojo/` |

### Data Flow Comparison: R1 Pro vs. ARX X5 Execution

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Agent requests pick action using ARX X5""]
    end

    subgraph "Code Entity Space"
        B[""harness/v2/serve_robot.py""] --> C[""eval/robodojo/run.py""]
        C --> D[""eval/robodojo/server.py""]
        D --> E[""ARX X5 Hardware / RoboDojo Simulation""]
    end

    A --> B
```
*Sources: [README.md:42-55](), [eval/README.md]()*,

---

## 3. Skills and Perception Pipeline

### Perception and Optical Flow
The ARX X5 workspace utilizes camera feeds and depth back-projection tailored to the RoboDojo viewport. While R1 Pro processes RGB-D observations through the BEHAVIOR interface server [`README.md:63`](), the ARX X5 workspace maps visual click-to-3D keypoints directly to the RoboDojo coordinate frames using integrated geometry estimators.

### Skills Implementation
Task execution within the ARX X5 workspace relies on lightweight Python skill wrappers located in `harness/v2/` that translate high-level agent primitives into atomic joint-space trajectories or cartesian pose goals compatible with the RoboDojo backend (`eval/robodojo/`) [`README.md:64]().

---

## Sources
- [README.md]()
- [configs/robot_asset.json]()

---

