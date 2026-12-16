<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 17 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [assets/text-to-cad-demo.gif](assets/text-to-cad-demo.gif)
- [scripts/test/test-docs.sh](scripts/test/test-docs.sh)
- [skills/cad-viewer/SKILL.md](skills/cad-viewer/SKILL.md)
- [skills/cad/SKILL.md](skills/cad/SKILL.md)
- [skills/cad/scripts/gen/cli.py](skills/cad/scripts/gen/cli.py)
- [skills/dxf/SKILL.md](skills/dxf/SKILL.md)
- [skills/dxf/references/generator-templates.md](skills/dxf/references/generator-templates.md)
- [skills/implicit-cad/SKILL.md](skills/implicit-cad/SKILL.md)
- [skills/sdf/SKILL.md](skills/sdf/SKILL.md)
- [skills/srdf/SKILL.md](skills/srdf/SKILL.md)
- [skills/urdf/SKILL.md](skills/urdf/SKILL.md)
- [skills/urdf/references/validation.md](skills/urdf/references/validation.md)
- [skills/urdf/requirements.txt](skills/urdf/requirements.txt)

</details>



This glossary provides technical definitions for domain-specific terms, abbreviations, and implementation concepts used throughout the Text-to-CAD harness. It serves as a reference for onboarding engineers to map conceptual jargon to specific code entities and data structures.

## Core Concepts and Data Flow

The harness bridges the gap between **Natural Language Space** (LLM instructions) and **Code Entity Space** (Python geometry kernels and React visualization).

### System Mapping: Natural Language to Code Entities

The following diagram illustrates how high-level concepts mentioned in agent prompts map to specific implementation files and classes.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        NL_PART["'Create a bracket part'"]
        NL_ASSY["'Assemble these parts'"]
        NL_REF["'Fillet this edge @cad[...]'"]
        NL_HARDWARE["'Download an M3 screw'"]
    end

    subgraph "Code-Entity-Space"
        GEN_STEP["gen_step()"]
        PART_ENV["Part Envelope"]
        ASSY_ENV["Assembly Envelope"]
        CAD_REF["@cad Token"]
        STEP_PARTS["download_step_part.py"]
        
        NL_PART --> GEN_STEP
        GEN_STEP --> PART_ENV
        NL_ASSY --> ASSY_ENV
        NL_REF --> CAD_REF
        NL_HARDWARE --> STEP_PARTS
    end

    subgraph "Execution-Layer"
        CLI_GEN["scripts/gen"]
        CLI_EXPORT["scripts/export"]
        CLI_DXF["scripts/gen (DXF)"]
        
        PART_ENV --> CLI_GEN
        ASSY_ENV --> CLI_GEN
    end
```
**Sources:** [skills/cad/SKILL.md:43-53](), [skills/cad/scripts/gen/cli.py:15-18](), [AGENTS.md:48-60]()

---

## Glossary of Terms

### @cad Reference (Token)
A stable identifier string used by agents to refer to specific geometric entities (faces, edges, vertices) or assembly occurrences. These tokens allow for "geometry-aware" follow-up edits.
*   **Syntax:** `@cad[occurrence_id:selector_type:index]`
*   **Implementation:** Used in the `scripts/inspect` tool to resolve and diff geometry [skills/cad/SKILL.md:47-50]().
*   **Selectors:** Includes occurrence, face, edge, and vertex types.

### Assembly Composition
The data structure defining how parts are positioned and nested within an assembly. It supports hierarchical or flat structures of component instances.
*   **Helper:** Managed via `cadgen.assembly.AssemblyHelper` for source-level build123d joints and native labels [skills/cad/SKILL.md:14-14]().

### Assembly Envelope
The dictionary returned by a `gen_step()` function in an assembly generator script.
*   **Key Fields:** Typically includes `instances`, `children`, and `transform` [skills/cad/SKILL.md:35-36]().

### build123d
The underlying Python CAD library used for procedural geometry generation. It provides the geometry kernel for `gen_step()` implementations [skills/cad/SKILL.md:14-16]().

### CAD Explorer / Viewer
The React/Vite web application used for inspecting generated geometry. It handles STEP, GLB, DXF, URDF, SRDF, and SDF assets [skills/cad-viewer/SKILL.md:2-4]().
*   **Port:** Default is `3245` (0xCAD) [skills/cad-viewer/SKILL.md:24-24]().
*   **Launch:** Started via `npm --prefix scripts/viewer run start` [skills/cad-viewer/SKILL.md:28-30]().

### Design Ledger
A comment block embedded at the top of robot-description files (`.urdf`, `.srdf`, `.sdf`) that establishes frames, joint axes, units, and modeling assumptions [skills/urdf/SKILL.md:16-17]().

### Drawing Package
A hidden render artifact directory (`__cadgen__/models/<name>.dxf.py/`) produced during DXF generation. It contains the `drawing.dxf` and a `preview.glb` for viewer rendering [skills/dxf/SKILL.md:16-23]().

### DXF Preview
A 3D visualization of 2D DXF paths. The viewer renders a baked `preview.glb` flat pattern from the DXF package [skills/dxf/SKILL.md:22-23]().

### Generator Contract
The formal interface requirement for Python scripts. Scripts must implement specific functions (e.g., `gen_step`, `gen_dxf`) to be compatible with the harness CLI tools [skills/cad/SKILL.md:16-17](), [skills/dxf/SKILL.md:88-92]().

### Kinematics (URDF)
The mathematical resolution of robot link positions based on joint values.
*   **Validation:** Verified by `scripts/validate` which checks tree topology, joint limits, and mimic cycles [skills/urdf/SKILL.md:44-54]().

### Look Settings / Theme Settings
A configuration system defining the visual style of the 3D viewport.
*   **CLI Flag:** Pass `--theme` to `scripts/snapshot` to set visual styles like `snapshot` or `workbench-light` [skills/cad/SKILL.md:59-60]().

### Part Envelope
The dictionary returned by a `gen_step()` function in a part generator script, typically containing a `shape` (build123d object) [skills/cad/SKILL.md:14-16]().

### STEP Artifact
The collection of files produced from a STEP source. Treat STEP as the primary artifact; STL, 3MF, and GLB are secondary exports [skills/cad/SKILL.md:14-14]().
*   **Generation:** Handled by `scripts/gen` which builds render GLB/topology packages [skills/cad/SKILL.md:48-48]().

### step.parts
A hosted catalog of standard hardware components (screws, bearings, etc.) accessible via the `download_step_part` CLI [README.md:73-73]().

### Topology (.json / .bin)
Sidecar files generated alongside STEP files that contain metadata for vertex/edge/face selection.
*   **Locking:** Generation uses a lock mechanism to prevent concurrent build races [skills/cad/SKILL.md:72-72]().

---

## Implementation Diagram: Data Flow

The following diagram shows the data flow from a Python generator to the browser-based Viewer.

**Artifact Pipeline**
```mermaid
graph LR
    subgraph "Python-Skill-(Backend)"
        PY_SRC["Generator (.py)"]
        GEN_TOOL["scripts/gen / scripts/artifact"]
        CADGEN["packages/cadgen"]
    end

    subgraph "Artifact-Storage-(models/)"
        STEP[".step file"]
        GLB[".glb (Render)"]
        TOPO["topology.json"]
        DXF_PKG["__cadgen__ package"]
    end

    subgraph "Viewer-(Frontend)"
        WS["CadWorkspace"]
        BACKEND["localAssetBackend"]
        THREE["Three.js Scene"]
    end

    PY_SRC --> GEN_TOOL
    GEN_TOOL --> CADGEN
    CADGEN --> STEP
    CADGEN --> GLB
    CADGEN --> TOPO
    CADGEN --> DXF_PKG
    
    GLB --> BACKEND
    TOPO --> BACKEND
    DXF_PKG --> BACKEND
    BACKEND --> WS
    WS --> THREE
```
**Sources:** [skills/cad/SKILL.md:43-53](), [skills/dxf/SKILL.md:16-23](), [AGENTS.md:74-85]()

---

## Reference Table: CLI Tools

| Tool | Purpose | Key Source File |
| :--- | :--- | :--- |
| `scripts/gen` | Builds CAD Viewer render packages (GLB/topology) | `skills/cad/scripts/gen/cli.py` |
| `scripts/export` | Writes STL/3MF/GLB mesh files from CAD | `skills/cad/SKILL.md` |
| `scripts/inspect` | Resolves CAD refs and performs measurements | `skills/cad/SKILL.md` |
| `scripts/validate` | Validates URDF/SRDF structure and kinematics | `skills/urdf/SKILL.md` |
| `download_step_part` | Fetches standard hardware from step.parts | `README.md` |
| `scripts/snapshot` | Renders PNG/GIF visual review packets | `skills/cad/SKILL.md` |

**Sources:** [skills/cad/scripts/gen/cli.py:131-141](), [skills/urdf/SKILL.md:44-54](), [skills/cad/SKILL.md:43-53]()