<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 7 DXF Skill · fetched 2026-11-19 -->

# DXF Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad/scripts/packages/cadjs/bin/dxf-artifact.mjs](skills/cad/scripts/packages/cadjs/bin/dxf-artifact.mjs)
- [skills/dxf/SKILL.md](skills/dxf/SKILL.md)
- [skills/dxf/references/generator-templates.md](skills/dxf/references/generator-templates.md)
- [skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs](skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs)

</details>



The `skills/dxf` subsystem manages the generation, validation, and visualization of 2D DXF (Drawing Exchange Format) files. It serves as the bridge between Python-based vector drafting (using `ezdxf`) and the manufacturing-ready outputs required for laser, plasma, or waterjet cutting.

## Purpose and Scope

The DXF skill provides a structured workflow for creating 2D profiles. Unlike static DXF files, the system treats a dedicated Python generator (`<name>.dxf.py`) as the source of truth [skills/dxf/SKILL.md:14-14](). This allows for parametric drawings that can be automatically regenerated when their 3D counterparts or underlying parameters change.

### Key Capabilities
*   **Automated Artifact Pipeline**: Generates a drawing package containing the DXF and a 3D GLB preview for the CAD Viewer [skills/dxf/SKILL.md:16-23]().
*   **Layer Semantics**: Enforces manufacturing conventions via layer naming (e.g., `CUT` for closed profiles, `BEND` for fold lines) [skills/dxf/SKILL.md:70-70]().
*   **Validation**: Ensures geometric integrity, such as verifying that cut profiles are closed loops [skills/dxf/SKILL.md:67-67]().

---

## The Three DXF Workflows

The system supports three primary patterns for generating DXF data, depending on the source of the geometry.

| Workflow | Use Case | Implementation Pattern |
| :--- | :--- | :--- |
| **Standalone Drafting** | Gaskets, panels, or simple templates with no 3D model. | Build an `ezdxf` document directly in `gen_dxf()`. |
| **STEP Projection** | Flat patterns or profiles derived from a `$cad` model. | Path-load a `.step.py` and project its topology using `cadgen.flatten`. |
| **Imported STEP** | Vendor parts or legacy files without Python sources. | Import `.step` via `build123d` and project planar faces. |

For implementation details and code templates, see **[DXF Generation Workflow](#7.1)**.

**Sources:** [skills/dxf/SKILL.md:31-53](), [skills/dxf/references/generator-templates.md:1-121]()

---

## Code Entity Mapping: NL to Code Space

The following diagrams bridge natural language concepts to specific code entities and file structures.

### DXF Generation Flow
This diagram shows how a user request for a drawing translates into the execution of specific Python scripts and the production of artifacts.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Create a laser-cut bracket'"]
    end

    subgraph "Code Entity Space"
        B["scripts/gen_dxf"]
        C["gen_dxf()"]
        D["ezdxf.document"]
        E["__cadgen__ artifact"]
    end

    A -->|"Invokes CLI"| B
    B -->|"Executes Source"| C
    C -->|"Returns"| D
    D -->|"Processed into"| E
```
**Sources:** [skills/dxf/SKILL.md:78-91](), [skills/dxf/references/generator-templates.md:5-8]()

### Artifact Layout and Preview Pipeline
This diagram illustrates the relationship between the Python generator and the resulting file structure used by the viewer.

```mermaid
graph LR
    subgraph "Source"
        PY["bracket.dxf.py"]
    end

    subgraph "Drawing Package (__cadgen__)"
        JSON["drawing.json"]
        DXF["drawing.dxf"]
        GLB["preview.glb"]
    end

    subgraph "Preview Engine"
        NODE["dxf-artifact.mjs"]
    end

    PY -->|"python scripts/gen"| DXF
    DXF --> NODE
    NODE --> GLB
    JSON -.->|"Freshness metadata"| PY
```
**Sources:** [skills/dxf/SKILL.md:16-29](), [skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs:1-10]()

---

## Subsystems and Child Pages

### DXF Generation Workflow
The generation subsystem handles the execution of `gen_dxf()` entry points. It manages units (defaulting to millimeters), scale (1:1), and the resolution of target paths. It also provides the `cadgen.flatten` utility for projecting 3D solids into 2D paths while maintaining topological links.
*   For details, see **[DXF Generation Workflow](#7.1)**.

### DXF Artifact Pipeline and GLB Preview
Once a DXF is generated, it is processed by a Node.js-based pipeline (`dxf-artifact.mjs`). This tool parses DXF entities (LINE, ARC, CIRCLE, LWPOLYLINE), applies 3D extrusion logic based on layer names (e.g., giving "CUT" layers thickness), and exports a compressed GLB for high-performance rendering in the browser.
*   For details, see **[DXF Artifact Pipeline and GLB Preview](#7.2)**.

---

## Summary of CLI Tools

| Tool | Purpose | Primary Files |
| :--- | :--- | :--- |
| `scripts/gen` | Runs `gen_dxf()` to build drawing packages. | [skills/dxf/SKILL.md:79-79]() |
| `scripts/artifact` | Manually builds/debugs a package from a `.dxf` or `.dxf.py`. | [skills/dxf/SKILL.md:80-80]() |
| `scripts/snapshot` | Renders a PNG image of the DXF or its GLB preview. | [skills/dxf/SKILL.md:81-81]() |

**Sources:** [skills/dxf/SKILL.md:73-115]()

---

