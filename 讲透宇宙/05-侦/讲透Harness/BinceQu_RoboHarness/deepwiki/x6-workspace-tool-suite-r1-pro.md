<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · extra page Workspace Tool Suite (R1 Pro) · fetched 2026-11-13 -->

# Workspace Tool Suite (R1 Pro)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/perception.json](configs/perception.json)

</details>



## Purpose and Scope

This page documents the Workspace Tool Suite (R1 Pro) under the V2 robot workspace architecture (`harness/v2`). The tool suite provides per-tool Python interfaces enabling embodied LLM agents to execute fine-grained manipulation tasks within the BEHAVIOR-1K simulation environment. This includes chassis control (height and pitch adjustment), end-effector (EEF) pose control, RGB-D camera captures, grasp and press planning, visual tracking, proprioceptive state queries, and shared transport and geometry utilities located under `tools/util`.

Sources: [`README.md:36-61`](), [`configs/perception.json:1-47`]()

---

## Workspace Architecture and Tool Mapping

The V2 workspace-as-interface paradigm replaces external tool plugins with an agent-accessible directory structure containing readable Python tools, robot configurations, and joint manuals. The LLM interacts directly with these workspace tools via function calls and code execution.

The following diagram bridges the natural language conceptual space of robot workspace operations to the concrete code entities and modules within the repository.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Chassis["Chassis Height/Pitch Control"]
        NL_EEF["End-Effector Pose Control"]
        NL_Vision["RGB-D Camera Captures & Tracking"]
        NL_Grasp["Grasp/Press Planning"]
    end

    subgraph "CodeEntitySpace"
        CE_Chassis["harness/v2/tools/chassis.py"]
        CE_EEF["harness/v2/tools/eef_control.py"]
        CE_Vision["harness/v2/tools/camera.py"]
        CE_Grasp["harness/v2/tools/grasp_planner.py"]
        CE_Util["harness/v2/tools/util/"]
    end

    NL_Chassis -->|"Adjusts base height & pitch"| CE_Chassis
    NL_EEF -->|"Commands Cartesian EEF poses"| CE_EEF
    NL_Vision -->|"Captures frames & SAM2 tracking"| CE_Vision
    NL_Grasp -->|"Computes 6DOF grasp/press vectors"| CE_Grasp
    CE_Chassis --> CE_Util
    CE_EEF --> CE_Util
    CE_Vision --> CE_Util
    CE_Grasp --> CE_Util

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [`README.md:36-61`](), [`configs/perception.json:1-47`]()

---

## Tool Suite Components

The R1 Pro workspace tool suite is decomposed into specialized functional modules. Each module exposes high-level Python functions designed to translate high-level agent intentions into validated low-level control commands sent to the BEHAVIOR simulation interface.

### Chassis and Base Adjustment (`chassis.py`)
Handles mobile base mobility parameters, enabling the LLM agent to modify base height, wheel configurations, and pitch adjustments to facilitate reaching low or high targets in household environments.

### End-Effector Pose Control (`eef_control.py`)
Exposes inverse kinematics (IK) solvers and Cartesian trajectory generation wrappers. Agents use these functions to specify target positions and orientations for the R1 Pro manipulator arms, translating 2D visual clicks and depth back-projection into 3D end-effector poses.

### Camera Captures and Visual Observations (`camera.py`)
Interfaces with simulation rendering pipelines to capture RGB-D image streams, semantic segmentation masks, and point cloud data. It coordinates with perception backends (such as SAM2 configured via `configs/perception.json`) to track points of interest across simulation steps.

### Grasp and Press Planning (`grasp_planner.py`)
Analyzes local geometry and point cloud data around designated 2D keypoints to compute collision-free grasp orientations, approach vectors, and surface-pressing forces.

### Proprioception and State Tracking (`proprioception.py`)
Queries current joint angles, velocities, end-effector positions, base odometry, and force-torque sensor readings, providing the agent with real-time feedback on robot state.

Sources: [`README.md:23-41`](), [`configs/perception.json:1-47`]()

---

## Shared Transport and Geometry Utilities (`tools/util`)

Underpinning all workspace tools is a shared utility layer (`tools/util`) responsible for inter-process communication, coordinate transformations, and geometric constraint calculations. 

The data flow between the LLM agent, the workspace tools, and the underlying shared transport and geometry primitives is illustrated below.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N_Agent["LLM Agent Tool Call"]
    end

    subgraph "CodeEntitySpace"
        C_Tool["harness/v2/tools/*.py"]
        C_Transport["tools/util/transport.py"]
        C_Geometry["tools/util/geometry.py"]
        C_Eval["eval/behavior/"]
    end

    N_Agent -->|"Invokes function"| C_Tool
    C_Tool -->|"Serializes request"| C_Transport
    C_Tool -->|"Computes frames/transforms"| C_Geometry
    C_Transport -->|"Sends HTTP/Socket command"| C_Eval
    C_Geometry -->|"Back-projects depth/poses"| C_Eval

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

### Key Functions and Modules
* `transport.py`: Manages robust client-server communication between workspace tool execution contexts and the evaluation runner or simulator backend.
* `geometry.py`: Implements coordinate frame transformations, depth back-projection equations, and pose interpolation algorithms necessary for mapping pixel coordinates to 3D workspace coordinates.

Sources: [`README.md:23-65`](), [`configs/perception.json:1-47`]()

---

