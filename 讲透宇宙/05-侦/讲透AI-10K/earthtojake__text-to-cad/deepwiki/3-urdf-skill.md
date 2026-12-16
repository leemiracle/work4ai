<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 3 URDF Skill · fetched 2026-11-19 -->

# URDF Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/urdf/SKILL.md](skills/urdf/SKILL.md)
- [skills/urdf/references/validation.md](skills/urdf/references/validation.md)
- [skills/urdf/requirements.txt](skills/urdf/requirements.txt)

</details>



The `urdf` skill provides a specialized subsystem for robot description authoring and validation. While the CAD skill focuses on geometry (STEP, STL, DXF), the URDF skill manages kinematic structures, joint limits, and parent/child link relationships [skills/urdf/SKILL.md:3-8]().

The primary interface for this skill is direct XML authoring supported by a robust validation engine. Coding agents establish a design ledger to track spatial assumptions before editing the `.urdf` source [skills/urdf/SKILL.md:16-17]().

### Subsystem Relationship

The URDF skill works in tandem with the CAD skill but remains decoupled. URDF files reference visual and collision meshes (typically STL or GLB files) produced by the CAD skill. If a change in the URDF involves a change in the underlying geometry, the CAD assets must be prepared first by the owning CAD/mesh workflow before the URDF references them [skills/urdf/SKILL.md:33-33]().

#### System Architecture: Natural Language to URDF Code

The following diagram illustrates how natural language requests are transformed into structured robot descriptions through the URDF skill entities.

**URDF Generation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Add a revolute joint to the elbow'"]
    end

    subgraph "Code Entity Space"
        B["URDF XML Source (e.g., robot.urdf)"]
        C["Design Ledger (Comment Block)"]
        D["scripts/validate (Validator)"]
        E["scripts/snapshot (Renderer)"]
        F["PNG/GIF Artifact"]
    end

    A -->|"Agent Edits"| B
    B -->|"Documents Assumptions"| C
    B -->|"Validated by"| D
    D -->|"Verified by"| E
    E -->|"Produces"| F
```
Sources: [skills/urdf/SKILL.md:16-17](), [skills/urdf/SKILL.md:47-50](), [skills/urdf/SKILL.md:60-67]()

### Key Components

| Component | Role | File/Reference |
| :--- | :--- | :--- |
| **`.urdf` File** | The canonical source of truth for the robot description. | [skills/urdf/SKILL.md:16-16]() |
| **`scripts/validate`** | CLI tool that checks XML structure, topology, and joint semantics. | [skills/urdf/SKILL.md:42-54]() |
| **`scripts/snapshot`** | Renders the robot to PNG/GIF using the headless browser runtime. | [skills/urdf/SKILL.md:60-63]() |
| **Design Ledger** | A comment block within the URDF tracking frames and joint axes. | [skills/urdf/SKILL.md:17-17]() |

### Workflow Overview

The URDF workflow follows a strict "Source-of-Truth" model where the XML file is authored directly. This ensures that the robot description remains the primary artifact for simulators and drivers.

1.  **Identify**: Determine the target consumers (e.g., RViz, Gazebo, MoveIt) [skills/urdf/SKILL.md:31-31]().
2.  **Ledger**: Create or update the design ledger to document frames and units [skills/urdf/SKILL.md:32-32]().
3.  **Author**: Edit the URDF XML directly, computing inertials rather than guessing [skills/urdf/SKILL.md:34-35]().
4.  **Validate**: Run `scripts/validate` to catch structural and kinematic errors [skills/urdf/SKILL.md:36-36]().
5.  **Handoff**: Pass the file path to the `$cad-viewer` for visual joint sweeping [skills/urdf/SKILL.md:27-27]().

For a detailed breakdown of the generation lifecycle and pose presets, see **[URDF Generation Workflow (#3.1)]**.

### Validation and Integrity

The skill enforces strict structural rules to ensure the resulting URDF is compatible with reference parsers and the internal CAD Explorer viewer. These checks include:
*   **Graph Topology**: Ensuring exactly one root link and an acyclic connected graph [skills/urdf/references/validation.md:20-23]().
*   **Joint Semantics**: Validation of types (`fixed`, `continuous`, `revolute`, `prismatic`) and finite axis values [skills/urdf/references/validation.md:27-29]().
*   **Inertial Physics**: Verifying mass is positive and the inertia tensor is positive semidefinite [skills/urdf/references/validation.md:41-44]().

For the full list of integrity checks and supported joint types, see **[URDF Validation Rules (#3.2)]**.

#### Entity Mapping: Validation Logic
This diagram bridges the conceptual "Robot Rules" to the specific validation checks performed by the codebase.

**URDF Integrity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Rules"
        R1["'Must have one base'"]
        R2["'No circular joints'"]
        R3["'Joints need limits'"]
    end

    subgraph "Code Validation (scripts/validate)"
        V1["'exactly one root link'"]
        V2["'acyclic connected graph'"]
        V3["'finite lower <= upper limits'"]
    end

    R1 --- V1
    R2 --- V2
    R3 --- V3
```
Sources: [skills/urdf/references/validation.md:20-23](), [skills/urdf/references/validation.md:30-30]()

---
**Child Pages:**
*   [URDF Generation Workflow](#3.1)
*   [URDF Validation Rules](#3.2)

---

