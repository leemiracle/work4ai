<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 2 CAD Skill · fetched 2026-11-19 -->

# CAD Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad/SKILL.md](skills/cad/SKILL.md)
- [skills/cad/references/step-generation.md](skills/cad/references/step-generation.md)
- [skills/cad/references/supported-exports.md](skills/cad/references/supported-exports.md)
- [skills/cad/scripts/cadgen_daemon/client.py](skills/cad/scripts/cadgen_daemon/client.py)
- [skills/cad/scripts/gen/cli.py](skills/cad/scripts/gen/cli.py)

</details>



The CAD Skill is the core Python-based geometry engine of the `text-to-cad` harness. It provides a structured environment for generating, editing, and validating 3D geometry (STEP, STL, GLB) and 2D drawings (DXF) using code-driven workflows. It acts as the bridge between high-level agent instructions and precise kernel-level geometry operations.

### Role and Architecture
The skill operates on a "source-to-artifact" model. Python scripts define the geometry using the `build123d` library, and the skill's CLI tools execute these scripts to produce CAD files and viewer-ready metadata. It enforces a strict **Generator Contract** to ensure that all geometry is deterministic, properly oriented (Z-up by default for modeling), and carries the necessary topology data for the viewer's picking system.

### Geometry Pipeline Overview

The following diagram illustrates how natural language intent is transformed into physical code entities and eventually into rendered artifacts.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'Create a bracket with 4 holes'"] -- "Agent Interpretation" --> B["<name>.step.py"]
    end

    subgraph "CodeEntitySpace"
        B -- "Executes via" --> C["scripts/gen"]
        C -- "Calls" --> D["gen_step() function"]
        D -- "Returns" --> E["build123d Shape/Compound"]
    end

    subgraph "ArtifactSpace"
        E -- "--write flag" --> G["<name>.step"]
        E -- "Post-Process" --> H["__cadgen__/models/<name>.step.py/model.glb"]
        E -- "Post-Process" --> I["__cadgen__/models/<name>.step.py/topology.json"]
    end

    style B font-family:monospace
    style D font-family:monospace
    style G font-family:monospace
```
Sources: [skills/cad/SKILL.md:14-16](), [skills/cad/SKILL.md:48-52](), [skills/cad/references/step-generation.md:27-32](), [skills/cad/references/step-generation.md:60-66]()

---

## Generator Contract and Artifact Pipeline
The **Generator Contract** defines the interface between Python code and the CAD harness. Every part or assembly must implement a `gen_step()` function that returns a `build123d` shape or a labeled compound [skills/cad/references/step-generation.md:60-66]().

*   **Coordinate System:** The skill assumes millimeters as default units and Z-up for modeling [skills/cad/SKILL.md:30-33](). The pipeline handles unit conversion (mm to meters) for GLB export to match the web viewer's environment.
*   **Artifact Layout:** Render artifacts (GLB/topology) are stored in a hidden directory named `__cadgen__/models/<name>.step.py/` beside the source [skills/cad/references/step-generation.md:31-31]().
*   **Source Closure:** The system tracks the source-closure hash (including imported modules) to determine if artifacts are stale [skills/cad/references/step-generation.md:96-98]().

For details, see [Generator Contract and Artifact Pipeline](#2.1).

Sources: [skills/cad/SKILL.md:30-33](), [skills/cad/references/step-generation.md:31-31](), [skills/cad/references/step-generation.md:60-66](), [skills/cad/references/step-generation.md:96-98]()

---

## CLI Tools: gen_step_part, gen_step_assembly, gen_dxf
The CAD skill provides primary entry points for generating and exporting geometry. These tools handle the execution of Python sources and the subsequent export of secondary formats.

| Tool | Target Type | Primary Output |
| :--- | :--- | :--- |
| `scripts/gen` | `.step.py` (gen_step) | Render artifacts (GLB/Topology) [skills/cad/scripts/gen/cli.py:135-138]() |
| `scripts/gen --write` | `.step.py` (gen_step) | `.step` file [skills/cad/scripts/gen/cli.py:42-52]() |
| `scripts/export` | `.step.py` or `.step` | `.stl`, `.3mf`, or native `.glb` [skills/cad/references/supported-exports.md:12-17]() |

These tools support flags for `--json` output for machine-readability and `--force` to rebuild regardless of cache state [skills/cad/scripts/gen/cli.py:54-57](), [skills/cad/scripts/gen/cli.py:74-82]().

For details, see [CLI Tools: gen_step_part, gen_step_assembly, gen_dxf](#2.2).

Sources: [skills/cad/scripts/gen/cli.py:42-52](), [skills/cad/scripts/gen/cli.py:74-82](), [skills/cad/references/supported-exports.md:12-17](), [skills/cad/references/supported-exports.md:3-3]()

---

## CAD References (@cad[...]) and the cadref Tool
To allow agents to reason about existing geometry, the system uses a stable referencing syntax: `@cad[...]`. These tokens allow an agent to "point" at specific faces, edges, or vertices within a STEP file [skills/cad/SKILL.md:76-76]().

**CAD Reference System Map**
```mermaid
graph LR
    subgraph "SelectionLogic"
        A["@cad[bracket.step:f1]"] -- "Parsed by" --> B["Selector Runtime"]
        B -- "Resolved via" --> C["topology.json"]
    end

    subgraph "ScriptsInspect"
        C -- "Used by" --> D["scripts/inspect"]
        D -- "Returns" --> E["Physical Facts"]
        D -- "Returns" --> F["Alignment Planes"]
    end

    subgraph "Validation"
        E -- "Checked by" --> G["scripts/inspect diff"]
        G -- "Detects" --> H["Geometric Drift"]
    end
```
Sources: [skills/cad/SKILL.md:50-50](), [skills/cad/SKILL.md:76-76](), [skills/cad/SKILL.md:81-81]()

The `inspect` tool (via `scripts/inspect`) is used to:
1.  **Inspect:** Retrieve physical properties (area, center of mass, bounding box) of a reference.
2.  **Planes:** Extract plane data for sketch alignment.
3.  **Diff:** Detect changes in geometry between iterations.

For details, see [CAD References (@cad[...]) and the cadref Tool](#2.3).

Sources: [skills/cad/SKILL.md:50-50](), [skills/cad/SKILL.md:81-81]()

---

## Snapshot Tool and Validation
The `snapshot` tool (via `scripts/snapshot`) provides non-interactive visual verification. It renders PNG images of STEP, STL, or GLB files from standard viewpoints [skills/cad/SKILL.md:51-51](), [skills/cad/SKILL.md:57-57](). This is essential for automated validation where a visual "sanity check" is required before committing a design.

For details, see [Snapshot Tool and Validation](#2.4).

Sources: [skills/cad/SKILL.md:51-51](), [skills/cad/SKILL.md:57-57](), [skills/cad/SKILL.md:59-59]()

---

## Common Library (scripts/common)
The internal `cadgen` library (shared by all CAD CLI tools) abstracts complex operations such as:
*   **Generation Logic:** Orchestrating the execution of `gen_step()` and artifact production [skills/cad/scripts/gen/cli.py:16-18]().
*   **Metadata:** Normalizing numeric values for mesh tolerances [skills/cad/scripts/gen/cli.py:9-9]().
*   **CLI Locking:** Managing concurrent build processes to prevent race conditions [skills/cad/scripts/gen/cli.py:7-7](), [skills/cad/SKILL.md:72-73]().
*   **Warm Daemon:** A performance optimization that keeps a CAD kernel in memory for faster subsequent runs [skills/cad/scripts/cadgen_daemon/client.py:1-7]().

For details, see [Common Library (scripts/common)](#2.5).

Sources: [skills/cad/scripts/gen/cli.py:7-9](), [skills/cad/scripts/cadgen_daemon/client.py:1-7](), [skills/cad/SKILL.md:72-73]()

---

