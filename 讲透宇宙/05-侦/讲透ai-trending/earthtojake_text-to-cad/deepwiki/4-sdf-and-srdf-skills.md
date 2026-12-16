<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 4 SDF and SRDF Skills · fetched 2026-11-19 -->

# SDF and SRDF Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/sdf/SKILL.md](skills/sdf/SKILL.md)
- [skills/srdf/SKILL.md](skills/srdf/SKILL.md)

</details>



The **SDF (Simulation Description Format)** and **SRDF (Semantic Robot Description Format)** subsystems provide the necessary bridge between static robot geometry and active simulation or motion planning environments. While the [URDF Skill](#3) defines the kinematic tree and visual/collision properties, SDF extends this for physics engines like Gazebo, and SRDF provides the semantic metadata required by MoveIt2 for path planning and manipulation.

### Format Boundaries

The codebase maintains a clear separation of concerns between these formats:
*   **URDF**: Owns physical robot structure: links, joints, geometry, inertials, limits, and robot-state publishing [skills/srdf/SKILL.md:18-18]().
*   **SDF**: Owns simulator/world semantics: physics, sensors, lights, plugins, worlds, and simulation-specific metadata [skills/srdf/SKILL.md:20-20]().
*   **SRDF**: Owns MoveIt planning semantics: virtual joints, passive joints, planning groups, group states, end effectors, and disabled collision pairs [skills/srdf/SKILL.md:19-19]().

### System Architecture

The following diagram illustrates how natural language requests for simulation or planning are transformed into specific code entities and output artifacts.

**Natural Language to Simulation/Planning Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_SDF["'Add a Gazebo plugin to the robot'"]
        NL_SRDF["'Define a planning group for the arm'"]
    end

    subgraph "Code Entity Space (SDF)"
        SDF_VAL["python scripts/validate"]
        SDF_SNAP["python scripts/snapshot"]
        SDF_LEDGER["design-ledger.md"]
    end

    subgraph "Code Entity Space (SRDF)"
        SRDF_VAL["python scripts/validate"]
        SRDF_SNAP["python scripts/snapshot"]
        SRDF_PLAN["planning-ledger.md"]
    end

    subgraph "Artifact Space"
        SDF_OUT[".sdf XML"]
        SRDF_OUT[".srdf XML"]
    end

    NL_SDF --> SDF_VAL
    SDF_VAL --> SDF_OUT
    SDF_LEDGER -.-> SDF_OUT
    SDF_SNAP -.-> SDF_OUT

    NL_SRDF --> SRDF_VAL
    SRDF_VAL --> SRDF_OUT
    SRDF_PLAN -.-> SRDF_OUT
    SRDF_SNAP -.-> SRDF_OUT
```
**Sources:** [skills/sdf/SKILL.md:12-25](), [skills/srdf/SKILL.md:12-22](), [skills/sdf/SKILL.md:56-62](), [skills/srdf/SKILL.md:50-57]()

---

## 4.1. SDF Generation Workflow

The SDF skill is used to author **SDFormat XML** for simulators like Gazebo or Ignition. It supports both model-level descriptions (individual robots/parts) and world-level descriptions (environments with multiple models, lighting, and physics properties) [skills/sdf/SKILL.md:12-12]().

Unlike the CAD skill, the `.sdf` file is the source of truth; agents author and edit the XML directly [skills/sdf/SKILL.md:16-16](). The `scripts/validate` CLI tool checks document shape, name scopes, and pose/frame graphs [skills/sdf/SKILL.md:56-62](). This process defaults to **SDFormat version 1.12** and strictly enforces **SI unit conventions** (meters, kilograms, seconds, radians) to ensure compatibility with modern physics engines [skills/sdf/SKILL.md:23-24]().

Key features include:
*   **Design Ledger Pattern**: Before authoring, agents establish a design ledger to track poses, frames, and joint axes [skills/sdf/SKILL.md:25-25]().
*   **Libsdformat Handoff**: Supports optional external checking via `gz sdf --check` [skills/sdf/SKILL.md:67-72]().
*   **CAD Viewer Integration**: After modification, the file path must be handed to `$cad-viewer` for visual verification [skills/sdf/SKILL.md:37-39]().
*   **Snapshot Tool**: The `scripts/snapshot` tool renders the robot to PNG or GIF to match the CAD Viewer output [skills/sdf/SKILL.md:92-101]().

For details on the CLI flags and plugin integration, see [SDF Generation Workflow](#4.1).

**Sources:** [skills/sdf/SKILL.md:12-25](), [skills/sdf/SKILL.md:37-39](), [skills/sdf/SKILL.md:56-72](), [skills/sdf/SKILL.md:92-101]()

---

## 4.2. SRDF Generation and MoveIt2 Integration

The SRDF skill provides the semantic layer required for **MoveIt2** motion planning. While a URDF describes what a robot *is*, the SRDF describes how it should be *used* by a motion planner [skills/srdf/SKILL.md:12-12]().

The SRDF XML is authored directly and defines:
*   **Planning Groups**: Collections of joints and links defined from URDF topology [skills/srdf/SKILL.md:36-36]().
*   **Virtual and Passive Joints**: Defining planning constraints that aren't part of the physical URDF tree [skills/srdf/SKILL.md:35-35]().
*   **Group States**: Named poses stored in URDF-native units (radians/meters) [skills/srdf/SKILL.md:38-38]().
*   **Collision Disabling**: Generating pairs of links that should ignore collision checks based on adjacency or evidence [skills/srdf/SKILL.md:39-39]().

The generation process relies on a **Planning Ledger**, which documents the intended manipulation strategy and kinematic constraints [skills/srdf/SKILL.md:33-33](). The resulting `.srdf` file is validated against the paired URDF—resolved by matching the robot name and folder location—before reporting completion [skills/srdf/SKILL.md:30-34]().

For details on MoveIt2 integration and group definitions, see [SRDF Generation and MoveIt2 Integration](#4.2).

**Sources:** [skills/srdf/SKILL.md:12-14](), [skills/srdf/SKILL.md:30-40](), [skills/srdf/SKILL.md:59-65]()

---

### Format Interoperability

The following diagram shows how the different skills collaborate to produce a complete robot simulation package.

**Robot Description Data Flow**
```mermaid
graph LR
    subgraph "CAD Skill"
        STEP[".step / .stl"]
    end

    subgraph "URDF Skill"
        URDF_SRC["gen_urdf()"]
        URDF_XML[".urdf"]
    end

    subgraph "SDF Skill"
        SDF_XML[".sdf"]
    end

    subgraph "SRDF Skill"
        SRDF_XML[".srdf"]
    end

    STEP --> URDF_XML
    URDF_XML --> SDF_XML
    URDF_XML --> SRDF_XML
    
    SDF_XML -- "Physics" --> GAZEBO["Gazebo Simulator"]
    SRDF_XML -- "Planning" --> MOVEIT["MoveIt2 / IK"]
```
**Sources:** [skills/sdf/SKILL.md:28-28](), [skills/srdf/SKILL.md:18-20](), [skills/srdf/SKILL.md:30-30]()

---

