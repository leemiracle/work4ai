# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.gitattributes](.gitattributes)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [assets/text-to-cad-demo.gif](assets/text-to-cad-demo.gif)
- [scripts/test/test-docs.sh](scripts/test/test-docs.sh)
- [skills/cad-viewer/SKILL.md](skills/cad-viewer/SKILL.md)

</details>



The **text-to-cad** harness is an open-source development environment designed to facilitate the generation of 3D CAD models and robot descriptions using LLM coding agents (such as Claude Code, Cursor, or OpenAI Codex). It bridges the gap between natural language descriptions and precise geometric kernels by providing a structured iteration loop, a local visualizer, and a suite of CLI tools for geometry generation, validation, and manufacturing preflight.

## System Concept

The core philosophy of the harness is to treat CAD as code. Instead of manual GUI interaction, models are defined in Python scripts using libraries like `build123d` and `ezdxf` [README.md:71-74](). This allows agents to manipulate geometry through standard file-editing workflows.

### The Iteration Loop

1.  **Describe**: The user provides a natural language prompt to a coding agent [README.md:37-39]().
2.  **Edit**: The agent writes or updates Python source files within the repository, typically under `models/` [AGENTS.md:84-86]().
3.  **Regenerate**: The agent invokes CLI tools (like `gen_step_part` or `gen_urdf`) to produce STEP, STL, 3MF, DXF, GLB, URDF, SRDF, or SDF artifacts [README.md:71-81]().
4.  **Inspect**: The developer reviews the output in the **CAD Explorer** viewer [README.md:72](), [skills/cad-viewer/SKILL.md:6-16]().
5.  **Reference**: Stable `@cad[...]` tokens are used to provide the agent with precise geometric context for follow-up edits.

## Major Subsystems

The harness is composed of several specialized "skills" that work together to transform code into visualizable 3D assets and manufacturing data.

### 1. Python CAD Backend (`skills/cad`)
The CAD skill acts as the geometry engine. It leverages `build123d` to provide a high-level API for creating parts and assemblies [README.md:71](). It is responsible for exporting standard exchange formats and generating the metadata required for the viewer, such as topology maps and GLB meshes [AGENTS.md:56]().
*   **For details, see [CAD Skill](#2)**.

### 2. Robot Description Skills (`skills/urdf`, `skills/sdf`, `skills/srdf`)
These subsystems handle robotics-specific data.
*   **URDF**: Generates robot structure files with links, joints, and kinematic limits [README.md:75]().
*   **SDF**: Creates simulator models and worlds for Gazebo [README.md:77]().
*   **SRDF**: Adds MoveIt2 planning groups and collision semantics [README.md:76]().
*   **For details, see [URDF Skill](#3)** and **[SDF and SRDF Skills](#4)**.

### 3. CAD Explorer Viewer (`viewer/`)
A React-based web application that provides a real-time preview of the project workspace [AGENTS.md:52](). It handles complex tasks like PBR rendering, part selection (picking), and kinematic joint animation for URDFs.
*   **For details, see [CAD Explorer Viewer](#5)**.

### 4. Manufacturing & Utilities
*   **step.parts**: A search and download utility for off-the-shelf components like fasteners and bearings [README.md:73]().
*   **DXF**: Creates 2D drawings like cut layouts from Python or CAD geometry [README.md:74]().
*   **SendCutSend**: A preflight tool that checks DXF/STEP files against manufacturing specs [README.md:78]().
*   **G-code & Bambu Labs**: Slicing meshes into G-code and handing off to 3D printers [README.md:79-80]().
*   **Implicit CAD**: Experimental browser-native models using GLSL signed-distance fields [README.md:81]().

## High-Level Architecture

The following diagrams illustrate how natural language prompts transition into code entities and eventually into visual artifacts.

### From Intent to Entity
This diagram maps the conceptual flow of a user request to the specific code-level artifacts and tools involved in the process.

```mermaid
graph TD
    User["User Prompt (Natural Language)"] --> Agent["Coding Agent (e.g., Claude Code)"]
    
    subgraph "Code Entity Space"
        Agent -- "Edits" --> PySource["models/*.step.py (Python Source)"]
        PySource -- "Executed by" --> GenTools["skills/cad/scripts/gen_step_part.py"]
        GenTools -- "Produces" --> Artifacts["Artifact Directory (.part.step/)"]
    end

    subgraph "Artifact Components"
        Artifacts --> STEP["model.step (Geometry)"]
        Artifacts --> GLB["model.glb (Visual)"]
        Artifacts --> TOPO_JSON["topology.json (Metadata)"]
        Artifacts --> TOPO_BIN["topology.bin (Geometry)"]
    end

    Artifacts -- "Loaded by" --> Viewer["viewer/src/components/CadViewer"]
    Viewer -- "Visual Feedback" --> User
```
Sources: [README.md:37-39](), [.gitattributes:18-20](), [AGENTS.md:84-86]()

### Subsystem Integration
This diagram shows how the major software components communicate via the file system and environment variables.

```mermaid
graph LR
    subgraph "Python Environment"
        CAD["skills/cad (Geometry Engine)"]
        URDF["skills/urdf (Robot Logic)"]
        SCS["skills/sendcutsend (Preflight)"]
    end

    subgraph "Node.js Environment"
        VitePlugin["cadCatalogPlugin (Vite Plugin)"]
        ReactApp["viewer/ (React/Three.js)"]
    end

    CAD -- "Writes .step / .glb" --> ModelsDir["models/ (Shared Fixtures)"]
    URDF -- "Writes .urdf" --> ModelsDir
    ModelsDir -- "Watched by" --> VitePlugin
    VitePlugin -- "Serves /__cad/catalog" --> ReactApp
    
    ENV["CAD_DIR / VIEWER_PORT"] -.-> VitePlugin
    ENV -.-> CAD
```
Sources: [README.md:69-81](), [AGENTS.md:48-60](), [skills/cad-viewer/SKILL.md:20-30]()

## Getting Started & Project Structure

To begin using the harness, you must set up both the Python and Node.js environments. The repository uses a specific layout to manage source code and generated binary assets (tracked via Git LFS).

*   **Setup Instructions**: See [Getting Started](#1.1) for environment variables and dependency installation.
*   **Project Organization**: See [Repository Layout and Asset Management](#1.2) for details on the `models/` directory and the hidden `.part.step/` artifact convention.

---
**Sources:**
* [README.md:37-39]() - System purpose.
* [README.md:69-81]() - Skill catalog.
* [AGENTS.md:3-13]() - Branching and layout rules.
* [AGENTS.md:48-60]() - Repository map.
* [AGENTS.md:84-86]() - Artifact storage policy.
* [.gitattributes:1-21]() - LFS and artifact patterns.
* [skills/cad-viewer/SKILL.md:20-30]() - Viewer execution and port configuration.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [skills/cad-viewer/SKILL.md](skills/cad-viewer/SKILL.md)

</details>



The **text-to-cad** harness provides a local development environment for generating, inspecting, and iterating on 3D geometry using LLM coding agents. The system bridges the gap between natural language descriptions and precise CAD kernels by providing a suite of CLI tools and a real-time web viewer [AGENTS.md:3-5]().

## Environment Setup

The project requires a dual-environment setup: a **Python 3.12+** environment for the CAD/URDF generation kernels and a **Node.js** environment for the React-based CAD Explorer viewer [CONTRIBUTING.md:17-23]().

### Python Environment
The Python environment handles the heavy lifting of geometry kernels (OpenCascade/build123d) and robot description parsing [CONTRIBUTING.md:25-30]().

1.  **Creation**: Use a virtual environment to manage dependencies.
2.  **Installation**: The Python stack is built on `build123d` and `OCP` (OpenCascade). The primary developer requirements are in `requirements-dev.txt`, while specific skills have their own requirements [CONTRIBUTING.md:22-26]().

| Requirement File | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `requirements-cad.txt` | Core CAD kernel | `build123d`, `OCP` |
| `skills/cad/requirements.txt` | CAD Skill runtime | `cadgen` package, `build123d` |
| `skills/urdf/requirements.txt` | Robot descriptions | `yourdfpy` |

**Setup Commands:**
```bash
python3.12 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements-dev.txt
```
**Sources:** [CONTRIBUTING.md:17-23](), [CONTRIBUTING.md:25-30]()

### Node.js Viewer Setup
The CAD Explorer is a React/Vite application located in the `viewer/` directory. It provides visual feedback and `@cad[...]` reference selection [AGENTS.md:52-53]().

1.  **Installation**: Run `npm install` within the `viewer/` directory [CONTRIBUTING.md:32-36]().
2.  **Execution**: Launch the development server using `npm run dev` [viewer/package.json:7-7]().
3.  **Access**: By default, the viewer is served on port `4178`.

**Sources:** [CONTRIBUTING.md:32-36](), [viewer/package.json:7-7]()

---

## Configuration & Environment Variables

The harness relies on specific environment variables to resolve project paths and network ports.

*   **`CAD_DIR`**: Defines the root directory where the viewer scans for CAD models. The viewer uses the `cadCatalogPlugin` Vite plugin to watch this directory for changes and hot-reload the catalog.
*   **`VIEWER_PORT`**: Sets the port for the local CAD Explorer. Defaults to `4178` for the development server, or `3245` (0xCAD) for the prebuilt production viewer [skills/cad-viewer/SKILL.md:24-24]().

**Sources:** [skills/cad-viewer/SKILL.md:24-26]()

---

## Models Directory Layout

All CAD source files and generated artifacts are stored within the `models/` directory. This directory is the primary workspace for coding agents [AGENTS.md:84-86]().

### Artifact Convention
When a model is generated, the harness produces a set of artifacts in a specific layout, utilizing hidden directories to keep the workspace clean [AGENTS.md:56-56]().

*   **Source**: `.py` files containing the generation logic (e.g., `gen_step()`).
*   **Artifacts**: 
    *   `.part.step/`: Hidden directory containing the primary STEP geometry.
    *   `topology.bin` / `topology.json`: Data for stable geometry referencing and B-Rep mapping.
    *   `model.glb`: Optimized glTF binary for the 3D viewer.

### Git LFS Tracking
Binary assets like `.step`, `.stl`, and `.glb` files are tracked via Git LFS to prevent repository bloat. Agents are encouraged to use path-targeted search to avoid broad scans over these large binary artifacts [AGENTS.md:119-120]().

**Sources:** [AGENTS.md:84-86](), [AGENTS.md:119-120]()

---

## System Architecture

The following diagrams illustrate how natural language prompts translate into code entities and physical artifacts.

### From Prompt to Python Execution
This diagram shows how agent-driven edits interact with the Python skill kernels.

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    Prompt["'Add a 5mm hole to the bracket'"]
  end

  subgraph "Code_Entity_Space_Python"
    Agent["Coding Agent (Claude/Codex)"]
    ModelSrc["models/step/parts/bracket.step.py"]
    GenStep["gen_step() Function"]
    CADSkill["skills/cad/scripts/gen_step_part.py"]
    
    Prompt --> Agent
    Agent -- "Edits" --> ModelSrc
    ModelSrc -- "Defines" --> GenStep
    CADSkill -- "Invokes" --> GenStep
  end

  subgraph "Artifact_Space"
    STEP[".part.step/"]
    GLB["model.glb"]
    CADSkill -- "Produces" --> STEP
    CADSkill -- "Produces" --> GLB
  end
```
**Sources:** [AGENTS.md:48-48](), [AGENTS.md:84-86](), [CONTRIBUTING.md:104-108]()

### Viewer Data Flow
This diagram illustrates how the Node.js viewer consumes the generated artifacts.

```mermaid
graph LR
  subgraph "Artifact_Space"
    GLB["model.glb"]
    URDF["robot.urdf"]
    Topo["topology.json"]
  end

  subgraph "Viewer_Entity_Space_React_Vite"
    VitePlugin["cadCatalogPlugin"]
    Workspace["CadWorkspace"]
    ThreeJS["CadViewer (Three.js)"]
    PickPipeline["Picking Pipeline"]

    GLB --> Workspace
    URDF --> Workspace
    Topo --> PickPipeline
    Workspace --> ThreeJS
  end

  subgraph "User_Interaction"
    Click["Click Face/Edge"]
    CadRef["@cad[...] Token"]
    PickPipeline -- "Resolves" --> CadRef
    CadRef -- "Copy to Clipboard" --> Click
  end
```
**Sources:** [AGENTS.md:52-53](), [AGENTS.md:105-106](), [skills/cad-viewer/SKILL.md:15-16]()

---

## Verification

To ensure the environment is correctly configured, you can run the integrated test suites:

*   **Python Tests**: Run tests for `skills/cad` and `skills/urdf` to validate generation logic [AGENTS.md:58-59]().
*   **Node.js Tests**: Run `npm run test:node` in the `viewer/` directory to verify mesh processing, kinematics, and selector runtimes [viewer/package.json:18-18]().

**Sources:** [AGENTS.md:58-59](), [viewer/package.json:18-18]()

---

# Page: Repository Layout and Asset Management

# Repository Layout and Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.lfsconfig](.lfsconfig)
- [README.md](README.md)
- [assets/text-to-cad-demo.gif](assets/text-to-cad-demo.gif)
- [scripts/test/test-docs.sh](scripts/test/test-docs.sh)

</details>



The **text-to-cad** harness utilizes a specific directory structure and artifact convention to facilitate a seamless iteration loop between LLM coding agents, Python-based CAD kernels, and the React-based 3D viewer. This page details the organization of the repository, the lifecycle of generated CAD artifacts, and the strategy for managing large binary assets using Git LFS.

## Top-Level Directory Structure

The repository is organized into distinct subsystems that separate model source code, core geometry logic, robot descriptions, and the visualization frontend.

| Directory | Purpose | Key Contents |
| :--- | :--- | :--- |
| `models/` | The primary workspace for CAD projects. | Python source files (`.py`), imported STEP files (`.step`), and generated artifacts. |
| `skills/` | Domain-specific logic engines. | `skills/cad/` (geometry), `skills/urdf/` (robotics), `skills/step-parts/` (catalog), `skills/sendcutsend/` (manufacturing). |
| `viewer/` | The React/Vite web application. | 3D rendering pipeline, workspace UI, and CAD catalog scanner. |
| `assets/` | Documentation and project-wide static assets. | Demo GIFs and repository images. |
| `benchmarks/` | Evaluation tasks for agents. | Task prompts, expected test cases, and reference GIF outputs. |
| `harness/` | Agent configuration and instructions. | Agent-facing rule files (`SKILL.md`) and interface definitions. |
| `docs/` | Next.js documentation site. | Public-facing portal for the CAD Skills suite. |

Sources: [README.md:37-40](), [README.md:69-81](), [.gitignore:42-43]()

## Artifact Convention: The Hidden Directory Pattern

To keep the `models/` workspace clean while providing the viewer with high-fidelity 3D data and topological metadata, the system employs a **hidden-directory artifact convention**. 

When a CAD target (e.g., `part.step` or `part.py`) is processed by the CAD skill, it generates a hidden sidecar directory named after the target with a leading dot and a trailing slash (e.g., `.*.step/`). Note that while the `__cadgen__/` directory is used for temporary generation locks and caches [.gitignore:8-11](), the primary visual artifacts reside in these hidden folders.

### Hidden Directory Contents
This directory serves as the source of truth for the viewer and contains the following artifacts:

*   **`model.glb`**: A GLB (glTF Binary) file used for 3D rendering. It includes PBR materials and is converted from CAD units (mm) to viewer units (meters).
*   **`topology.json`**: A JSON manifest mapping geometry IDs to CAD entities (faces, edges, vertices).
*   **`topology.bin`**: A binary buffer containing the precise geometric data required for high-performance picking and selection in the viewer.

### Data Flow: Generation to Visualization

The following diagram illustrates how a Python source file is transformed into these artifacts and consumed by the system.

**CAD Artifact Pipeline**
```mermaid
graph TD
    subgraph "SourceSpace[/models/]"
        A["part.py (Source)"] -- "gen_step_part" --> B["part.step (CAD Exchange)"]
    end

    subgraph "ArtifactSpace[/models/.*.step/]"
        B -- "Export Pipeline" --> C["model.glb (Visual)"]
        B -- "Topology Extraction" --> D["topology.json (Metadata)"]
        B -- "Topology Extraction" --> E["topology.bin (Geometry)"]
    end

    subgraph "ViewerSpace[/viewer/]"
        F["cadDirectoryScanner"] --> G["virtual:cad-catalog"]
        G --> H["CadWorkspace UI"]
        C & D & E -- "useCadAssets" --> H
    end

    style B stroke-dasharray: 5 5
```

Sources: [.gitattributes:16-20](), [.gitignore:62-67](), [README.md:71-72]()

## Git LFS and Binary Asset Management

Because CAD files (`.step`, `.stl`) and their visual artifacts (`.glb`, `topology.bin`) are binary and can grow significantly in size, the repository uses **Git LFS (Large File Storage)**. This prevents the `.git` object history from becoming bloated while allowing these files to be version-controlled alongside the source code.

### Tracking Rules
The `.gitattributes` file defines which patterns are handled by LFS. This ensures that when a user commits a generated model, only the pointer is stored in the main history.

| Pattern | Description |
| :--- | :--- |
| `*.step` / `*.stp` | Standard CAD exchange formats. |
| `*.stl` / `*.3mf` | Mesh export formats for 3D printing. |
| `*.dxf` | 2D drawing exchange format. |
| `.*.step.glb` | Visual meshes for STEP files. |
| `**/.*.step/**/*.glb` | Visual meshes inside hidden artifact directories. |
| `**/.*.step/topology.bin` | Binary topology buffers. |
| `**/.*.step/topology.json` | Topology manifests. |
| `assets/**` | Documentation GIFs and images. |

### Sparse Hydration
To keep clones lightweight, the repository excludes `assets/` and `models/` from default LFS pulls via `.lfsconfig`. Users can hydrate these specifically when needed, such as during documentation builds.

```bash
# Example hydration from documentation check script
git lfs pull --include="docs/public/hero/**"
```

Sources: [.gitattributes:1-20](), [.lfsconfig:1-3](), [scripts/test/test-docs.sh:10-14]()

## System Entity Mapping

This diagram bridges the natural language concepts of "Models" and "Skills" to the specific code entities that manage them.

**System Entity Relationship**
```mermaid
classDiagram
    class Models_Dir {
        <<Directory>>
        "part.py"
        "part.step"
        ".*.step/"
    }
    class CAD_Skill {
        <<Python Subsystem>>
        "gen_step_part"
        "gen_step_assembly"
        "gen_dxf"
    }
    class URDF_Skill {
        <<Python Subsystem>>
        "gen_urdf"
        "scripts/gen_urdf"
    }
    class Viewer {
        <<React App>>
        "cadDirectoryScanner"
        "useCadAssets"
        "CadViewer"
    }
    class Manufacturing_Skills {
        <<Python/CLI>>
        "gcode_tool.py"
        "bambu_lan_print.py"
    }

    Models_Dir --|> CAD_Skill : "Input to scripts"
    CAD_Skill --|> Models_Dir : "Produces artifacts"
    Models_Dir --|> Viewer : "Scanned by Vite plugin"
    URDF_Skill --|> Models_Dir : "Generates .urdf"
    Models_Dir --|> Manufacturing_Skills : "Slices .stl to .gcode"
```

Sources: [README.md:69-81](), [.gitattributes:5-13](), [.gitignore:8-11](), [.gitignore:42-48]()

---

# Page: CAD Skill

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

# Page: Generator Contract and Artifact Pipeline

# Generator Contract and Artifact Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad/SKILL.md](skills/cad/SKILL.md)
- [skills/cad/references/step-generation.md](skills/cad/references/step-generation.md)
- [skills/cad/references/supported-exports.md](skills/cad/references/supported-exports.md)
- [skills/cad/scripts/artifact/__main__.py](skills/cad/scripts/artifact/__main__.py)
- [skills/cad/scripts/cadgen_daemon/client.py](skills/cad/scripts/cadgen_daemon/client.py)
- [skills/cad/scripts/cadgen_daemon/server.py](skills/cad/scripts/cadgen_daemon/server.py)
- [skills/cad/scripts/export/__main__.py](skills/cad/scripts/export/__main__.py)
- [skills/cad/scripts/gen/__main__.py](skills/cad/scripts/gen/__main__.py)
- [skills/cad/scripts/gen/cli.py](skills/cad/scripts/gen/cli.py)

</details>



The text-to-cad system operates on a "generator contract" that defines how Python scripts and STEP files are transformed into high-fidelity CAD assets and viewer-ready artifacts. This pipeline ensures that geometry generated by LLM coding agents or imported from external tools is consistently processed, oriented, and indexed for selection within the React-based CAD Explorer.

### 1. The Generator Contract

The generator contract is an envelope-based interface that allows the CAD skill to invoke Python scripts and receive structured geometry data. Every generator must be idempotent and deterministic.

#### Part Generators (`gen_step`)
A part generator is a Python script, typically named `<name>.step.py`, that defines a `gen_step()` function [skills/cad/references/step-generation.md:27-29](). It returns a geometric shape (a `build123d` object) or a labeled compound [skills/cad/references/step-generation.md:60-66]().

| Field | Source | Description |
| :--- | :--- | :--- |
| `shape` | `gen_step()` return | The primary geometry object (Solid, Compound, or AssemblyHelper) [skills/cad/references/step-generation.md:63-66](). |
| `step_output` | `--write` flag | The path to the physical `.step` file, managed by the CLI rather than the script [skills/cad/references/step-generation.md:16-16](). |
| `mesh_tolerance` | `--mesh-tolerance` | Linear deflection for the render GLB/topology artifacts [skills/cad/scripts/gen/cli.py:59-62](). |
| `mesh_angular_tolerance` | `--mesh-angular-tolerance` | Angular deflection for the render GLB/topology artifacts [skills/cad/scripts/gen/cli.py:64-67](). |

#### Assembly Generators
Assemblies define relationships between parts using `cadgen.assembly.AssemblyHelper` [skills/cad/SKILL.md:14-14](). This preserves source-level joints, named mating datums, and native labels before STEP export [skills/cad/references/step-generation.md:76-77]().

#### DXF Generators (`gen_dxf`)
For 2D profiles, a generator defines `gen_dxf()`. This contract lives in a dedicated `<name>.dxf.py` file, separate from the 3D STEP generators [skills/cad/references/supported-exports.md:3-3]().

**Sources:** [skills/cad/references/step-generation.md:27-66](), [skills/cad/scripts/gen/cli.py:59-67](), [skills/cad/SKILL.md:14-16]()

---

### 2. Coordinate System and Units

To maintain consistency between the CAD kernel, the export pipeline, and the viewer, the harness enforces specific conventions:

*   **Up-Axis**: The default CAD modeling axis is **positive Z** [skills/cad/SKILL.md:33-33](). However, for external tool compatibility, native GLB exports are converted to **Y-up** [skills/cad/references/supported-exports.md:9-9]().
*   **Units**: Internal geometry is handled in **millimeters (mm)** [skills/cad/SKILL.md:30-30](). Native GLB exports are auto-scaled to **meters** to comply with the glTF specification [skills/cad/references/supported-exports.md:9-9]().
*   **Base Plane**: Modeling typically starts on the **XY plane** [skills/cad/SKILL.md:32-32]().

**Sources:** [skills/cad/SKILL.md:30-33](), [skills/cad/references/supported-exports.md:9-10]()

---

### 3. Artifact Pipeline and Layout

When a generator is executed via `scripts/gen`, it triggers a pipeline that populates a hidden artifact directory used by the CAD Explorer.

#### Data Flow: Natural Language to Code Entities
The following diagram illustrates how an agent's intent to "generate a part" flows through the system's code entities, utilizing the warm-daemon for performance.

**Part Generation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent: 'Create a 10mm cube'"]
    end

    subgraph "CLI Entry (Python)"
        B["scripts/gen/__main__.py"] -- "calls" --> C["run_via_daemon()"]
        C -- "requests" --> D["cadgen_daemon/server.py"]
    end

    subgraph "Generator Execution"
        D -- "invokes" --> E["gen.cli:main()"]
        E -- "calls" --> F["generate_step_targets()"]
        F -- "executes" --> G["gen_step() in .step.py"]
    end

    subgraph "Artifact Space"
        F --> H[".__cadgen__/models/<name>.step.py/model.glb"]
        F --> I[".__cadgen__/models/<name>.step.py/topology.json"]
    end

    A -.-> B
```
**Sources:** [skills/cad/scripts/gen/__main__.py:14-18](), [skills/cad/scripts/cadgen_daemon/server.py:12-28](), [skills/cad/scripts/gen/cli.py:144-170](), [skills/cad/references/step-generation.md:31-32]()

#### The Hidden Directory Convention
Render artifacts for a generator source (e.g., `widget.step.py`) are stored in a content-addressed hidden directory [skills/cad/references/step-generation.md:31-31]().

| Artifact | Role |
| :--- | :--- |
| `model.glb` | The 3D mesh used for rendering in the viewer. |
| `topology.json` | Metadata mapping GLB mesh IDs to CAD selectors (faces, edges, vertices). |
| `topology.bin` | Binary geometry data for high-performance picking. |

#### Warm-Process Daemon
To avoid the multi-second overhead of importing the CAD kernel (OCP/build123d) on every call, the pipeline uses a long-lived daemon [skills/cad/scripts/cadgen_daemon/server.py:3-9]().
*   **Activation**: Triggered by setting `CADGEN_WARM=1` [skills/cad/scripts/cadgen_daemon/server.py:5-6]().
*   **Hygiene**: The daemon evicts first-party modules after each request to ensure model code does not linger between builds [skills/cad/scripts/cadgen_daemon/server.py:22-24]().

**Daemon Communication**
```mermaid
graph LR
    subgraph "Client Process"
        P1["scripts/gen"]
        P2["scripts/inspect"]
    end

    subgraph "cadgen-daemon (Warm)"
        S["server.py"]
        OCP["OCP / build123d (Loaded)"]
        S --- OCP
    end

    P1 -- "JSON over Unix Socket" --> S
    P2 -- "JSON over Unix Socket" --> S
```
**Sources:** [skills/cad/scripts/cadgen_daemon/server.py:1-28](), [skills/cad/scripts/cadgen_daemon/client.py:92-122]()

---

### 4. Key Implementation Details

#### The `skip_topology` Flag
Generating topology metadata (faces/edges) can be computationally expensive for complex parts. While not always exposed directly in the top-level CLI, the internal pipeline allows skipping this to emit only the `model.glb`. This improves generation speed at the cost of losing granular selection in the viewer.

#### Mesh Tolerance
Default mesh density is `0.02` linear deflection and `0.05` angular deflection [skills/cad/references/supported-exports.md:38-38](). These can be tuned via:
- `--mesh-tolerance`: Adjusts linear accuracy [skills/cad/scripts/gen/cli.py:59-62]().
- `--mesh-angular-tolerance`: Adjusts curvature smoothness [skills/cad/scripts/gen/cli.py:64-67]().

#### Output Policy
The `scripts/gen` tool writes the `.step` file only when the `--write` flag is provided [skills/cad/scripts/gen/cli.py:42-52](). It does not write mesh formats (STL/3MF); those are handled by `scripts/export` to maintain a clear boundary between primary CAD geometry and secondary manufacturing exports [skills/cad/references/supported-exports.md:11-13]().

**Sources:** [skills/cad/scripts/gen/cli.py:42-67](), [skills/cad/references/supported-exports.md:3-13]()

---

# Page: CLI Tools: gen_step_part, gen_step_assembly, gen_dxf

# CLI Tools: gen_step_part, gen_step_assembly, gen_dxf

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad/SKILL.md](skills/cad/SKILL.md)
- [skills/cad/scripts/artifact/__main__.py](skills/cad/scripts/artifact/__main__.py)
- [skills/cad/scripts/cadgen_daemon/server.py](skills/cad/scripts/cadgen_daemon/server.py)
- [skills/cad/scripts/export/__main__.py](skills/cad/scripts/export/__main__.py)
- [skills/cad/scripts/gen/__main__.py](skills/cad/scripts/gen/__main__.py)
- [skills/cad/scripts/gen/cli.py](skills/cad/scripts/gen/cli.py)

</details>



The text-to-cad harness provides a suite of Command Line Interface (CLI) tools for generating CAD assets from Python source files. These tools act as the bridge between high-level geometry definitions (using `build123d`) and serialized artifacts (STEP, GLB, STL, DXF) required by the viewer and downstream manufacturing workflows.

### Tool Overview

The CAD skill uses a unified entry point system where primary tools are located in `skills/cad/scripts/`.

| Tool | Primary Purpose | Primary Artifacts |
| :--- | :--- | :--- |
| `scripts/gen` | Generates render packages and STEP files from Python sources. | `.step`, `.glb`, `topology.json`, `topology.bin` |
| `scripts/export` | Exports mesh files (STL, 3MF, GLB) from Python or STEP. | `.stl`, `.3mf`, `.glb` |
| `scripts/inspect` | Resolves and measures geometry references. | JSON metadata, measurements |
| `scripts/snapshot` | Renders PNG/GIF visual review packets. | `.png`, `.gif` |

Sources: [skills/cad/SKILL.md:43-53](), [skills/cad/scripts/gen/cli.py:131-141]()

---

### Command Invocation and Target Resolution

Target paths resolve from the command's current working directory (CWD), not from the skill directory. Users should run commands from the workspace owning the artifacts [skills/cad/SKILL.md:73-77]().

#### Execution Syntax
```bash
# Standard generation
python scripts/gen models/parts/bracket.step.py --write

# Exporting meshes
python scripts/export models/parts/bracket.step --stl
```

#### Warm-Process Daemon
To avoid the multi-second overhead of OCP and build123d imports, the CLIs support a "warm" mode via `CADGEN_WARM=1`. This routes requests to a long-lived `cadgen_daemon/server.py` process over a Unix socket [skills/cad/scripts/cadpy_daemon/server.py:1-10]().
*   **Daemon Shim**: The launcher scripts (`gen/__main__.py`, etc.) check for the environment variable and invoke `run_via_daemon` before loading heavy dependencies [skills/cad/scripts/gen/__main__.py:10-18]().
*   **Hygiene**: The daemon evicts first-party modules after each request to ensure model code does not linger between runs [skills/cad/scripts/cadpy_daemon/server.py:183-194]().

Sources: [skills/cad/scripts/cadpy_daemon/server.py:1-28](), [skills/cad/scripts/gen/__main__.py:7-18]()

---

### Global Flags and Options

The `scripts/gen` tool accepts flags to control artifact quality and sidecar production.

| Flag | Description | Implementation Detail |
| :--- | :--- | :--- |
| `--write [OUTPUT]` | Writes the `.step` file during generation. | If no path is provided, it defaults to a sibling `<name>.step` [skills/cad/scripts/gen/cli.py:42-52](). |
| `--mesh-tolerance` | Sets linear deflection for render GLB. | Validated via `normalize_mesh_numeric` [skills/cad/scripts/gen/cli.py:59-62](). |
| `--mesh-angular-tolerance` | Sets angular deflection for render GLB. | Controls curved surface facet density [skills/cad/scripts/gen/cli.py:64-67](). |
| `--force` | Rebuilds packages even if source matches. | Overrides the source closure hash check [skills/cad/scripts/gen/cli.py:54-57](). |
| `--json` | Prints one JSON line per target status. | Useful for machine-readable output (`built`, `current`, `contended`) [skills/cad/scripts/gen/cli.py:74-82](). |

Sources: [skills/cad/scripts/gen/cli.py:35-85](), [skills/cad/SKILL.md:72-73]()

---

### Implementation and Data Flow

The generation process follows a pipeline: CLI Parsing -> Daemon Handoff (Optional) -> Generator Execution -> Serialization.

#### Natural Language to Code Entity Space: Generation Pipeline
This diagram maps the conceptual "Generation" steps to the specific Python functions and classes that handle the transformation.

**Title: "CAD Generation Pipeline"**
```mermaid
graph TD
    subgraph "Entry_Layer"
        A["CLI_Invocation"] --> B["gen/cli.py:main()"]
        B --> C["cadgen.generation:generate_step_targets()"]
    end

    subgraph "Execution_Layer"
        C --> D["run_script_generator()"]
        D --> E["gen_step()_Function"]
    end

    subgraph "Artifact_Layer"
        E --> F["StepImportOptions"]
        F --> G["cadgen.glb:export_glb()"]
        F --> H["cadgen.metadata:write_topology()"]
    end

    C -- "targets" --> D
    E -- "build123d.Compound" --> G
    G -- "model.glb" --> H
```
Sources: [skills/cad/scripts/gen/cli.py:15-18](), [skills/cad/scripts/gen/cli.py:144-170](), [skills/cad/scripts/cadpy_daemon/server.py:22-24]()

---

### Tool-Specific Artifact Production

#### 1. gen_step_part / scripts/gen
Focuses on producing high-fidelity geometry for a single component. It produces a hidden artifact directory (e.g., `.widget.step/`) containing `model.glb`, `topology.json`, and `topology.bin`. These artifacts are optimized for the CAD Viewer's picking and rendering systems.
*   **Topology**: The `topology.json` file contains the mapping between GLB mesh IDs and build123d topology references (faces, edges, vertices) [skills/cad/SKILL.md:76-77]().

#### 2. gen_step_assembly
Orchestrates complex multi-part hierarchies. It uses `cadgen.assembly.AssemblyHelper` to manage source-level build123d joints and named mating datums [skills/cad/SKILL.md:14-16]().
*   **Structure**: Produces a labeled assembly compound in the STEP file.
*   **Viewer Integration**: The viewer uses the generated GLB to visualize the hierarchy, respecting the nested transforms defined in the Python source [skills/cad/SKILL.md:35-36]().

#### 3. gen_dxf / scripts/gen_dxf
Generates 2D technical drawings from `ezdxf` sources.
*   **Workflows**: Supports standalone drafting, STEP-projection flat patterns, and CAD geometry export [skills/cad/SKILL.md:22-23]().
*   **Layer Semantics**: Enforces standard layers such as `CUT`, `BEND`, `ENGRAVE`, and `REFERENCE` for manufacturing compatibility.

---

### Entity Relationship: CLI to Internal Modules
This diagram bridges the CLI commands to the internal logic modules they depend on.

**Title: "CLI Tool Dependencies"**
```mermaid
graph LR
    subgraph "CLI_Launchers"
        GEN["scripts/gen"]
        EXP["scripts/export"]
        INS["scripts/inspect"]
    end

    subgraph "Internal_Packages"
        DAEMON["cadgen_daemon"]
        CADGEN["cadgen"]
        B123D["build123d"]
    end

    GEN --> DAEMON
    EXP --> DAEMON
    DAEMON --> CADGEN
    CADGEN --> B123D
```
Sources: [skills/cad/scripts/gen/__main__.py:10-18](), [skills/cad/scripts/export/__main__.py:10-18](), [skills/cad/scripts/cadpy_daemon/server.py:53-62]()

---

### Artifact Directory Convention
All render artifacts are stored in a hidden directory adjacent to the primary STEP file. This allows the CAD Viewer to load high-performance meshes without re-parsing raw STEP data.

Example for `bracket.step.py`:
*   `bracket.step`: The primary CAD deliverable (only if `--write` is used).
*   `.bracket.step/model.glb`: Y-up PBR mesh for the viewer.
*   `.bracket.step/topology.json`: Metadata mapping for `#o1.2.f1` style references.

Sources: [skills/cad/SKILL.md:73-77](), [skills/cad/scripts/gen/cli.py:42-52]()

---

# Page: CAD References (@cad[...]) and the cadref Tool

# CAD References (@cad[...]) and the cadref Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad/references/build123d-modeling.md](skills/cad/references/build123d-modeling.md)
- [skills/cad/references/inspection-and-validation.md](skills/cad/references/inspection-and-validation.md)
- [skills/cad/references/snapshot-review.md](skills/cad/references/snapshot-review.md)
- [skills/cad/scripts/cadgen_daemon/__init__.py](skills/cad/scripts/cadgen_daemon/__init__.py)
- [skills/cad/scripts/cadgen_daemon/__main__.py](skills/cad/scripts/cadgen_daemon/__main__.py)
- [skills/cad/scripts/inspect/__main__.py](skills/cad/scripts/inspect/__main__.py)
- [skills/cad/scripts/inspect/inspect_refs/cli.py](skills/cad/scripts/inspect/inspect_refs/cli.py)
- [skills/cad/scripts/inspect/inspect_refs/inspect.py](skills/cad/scripts/inspect/inspect_refs/inspect.py)

</details>



CAD References provide a stable, text-based syntax for identifying specific geometric entities within STEP-backed CAD models. This system allows LLM agents and developers to refer to occurrences, faces, edges, and vertices using a "token" format that remains consistent across code edits, enabling a precise geometry-aware feedback loop.

## The @cad[...] Token Syntax

The `@cad[...]` syntax is the primary mechanism for embedding CAD references into documentation, code comments, or LLM prompts. These tokens are parsed and resolved by the `inspect` tool to provide detailed geometric metadata [skills/cad/references/inspection-and-validation.md:39-40]().

### Selector Types
Tokens follow the pattern `@cad[<cad-path>#<selector>]`. If the selector is omitted, the token refers to the entire file [skills/cad/references/inspection-and-validation.md:31-37]().

| Selector Prefix | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `o<path>` | **Occurrence** | A specific instance of a part in an assembly hierarchy. | `@cad[models/robot.step.py#o1.2]` |
| `s<n>` | **Shape** | A specific solid body or shape index. | `@cad[models/part.step.py#s1]` |
| `f<n>` | **Face** | A specific topological face (e.g., a plane or cylinder). | `@cad[models/part.step.py#f5]` |
| `e<n>` | **Edge** | A specific topological edge (e.g., a line or circle). | `@cad[models/part.step.py#e12]` |
| `v<n>` | **Vertex** | A specific corner or vertex point. | `@cad[models/part.step.py#v2]` |

### Implementation and Resolution
The system resolves these tokens by looking up the corresponding STEP artifacts and their associated `topology.json` (or `topology.glb`) manifests [skills/cad/references/inspection-and-validation.md:29-30](). The `inspect_cad_refs` function in the Python backend handles the parsing of these tokens and orchestrates the loading of the `EntryContext` which contains the selector index [skills/cad/scripts/inspect/inspect_refs/inspect.py:53-66]().

**Data Flow: Token Resolution**
"Natural Language Space" to "Code Entity Space"

```mermaid
graph TD
    subgraph "Natural Language Space"
        Token["@cad[path/to/model.py#f1]"]
    end

    subgraph "Code Entity Space"
        Parser["syntax.parse_cad_tokens()"]
        Inspector["scripts/inspect/inspect_refs/inspect.py"]
        TargetRes["resolve_step_target()"]
        Manifest["topology.json / topology.glb"]
        SelectorIndex["lookup.SelectorIndex"]
    end

    Token --> Parser
    Parser --> Inspector
    Inspector --> TargetRes
    TargetRes --> Manifest
    Manifest --> SelectorIndex
```
Sources: [skills/cad/scripts/inspect/inspect_refs/inspect.py:7-27](), [skills/cad/scripts/inspect/inspect_refs/inspect.py:102-106](), [skills/cad/references/inspection-and-validation.md:29-30]()

## The inspect Tool

The `scripts/inspect` tool is the primary CLI utility used to analyze and validate CAD references [skills/cad/scripts/inspect/__main__.py:38-42](). It acts as the bridge between the static STEP files and the agent's understanding of the model's topology. It can be run as a "warm" daemon to reduce overhead [skills/cad/scripts/inspect/__main__.py:10-18]().

### Key Subcommands and Flags

#### 1. `inspect refs`
Used to retrieve metadata about specific tokens. It returns information such as surface types (for faces), curve types and lengths (for edges), and bounding boxes [skills/cad/scripts/inspect/inspect_refs/cli.py:50-60]().
*   **Flags**:
    *   `--facts`: Returns compact geometric "facts" like plane normals or cylinder radii [skills/cad/scripts/inspect/inspect_refs/cli.py:77-80]().
    *   `--planes`: Analyzes the model to find and group major coplanar faces [skills/cad/scripts/inspect/inspect_refs/cli.py:87-90]().
    *   `--positioning`: Includes placement-ready frame, point, plane, and coordinate facts [skills/cad/scripts/inspect/inspect_refs/cli.py:82-85]().

#### 2. `measure`, `align`, and `frame`
Targeted tools for verifying relationships between references. 
*   `measure`: Calculates the signed coordinate distance between two selectors [skills/cad/scripts/inspect/inspect_refs/cli.py:124-133]().
*   `align`: Calculates a read-only translation delta for simple selector alignment (flush or center) [skills/cad/scripts/inspect/inspect_refs/cli.py:135-146]().
*   `frame`: Returns the world frame for an occurrence or a selector's owning occurrence [skills/cad/scripts/inspect/inspect_refs/cli.py:115-122]().

#### 3. `diff`
Compares two versions of a model to identify selector-level changes. This is the primary tool for verifying that an edit (e.g., "move this hole 5mm") didn't accidentally change the topology of unrelated faces [skills/cad/scripts/inspect/inspect_refs/cli.py:100-113]().

Sources: [skills/cad/scripts/inspect/inspect_refs/cli.py:30-178](), [skills/cad/references/inspection-and-validation.md:13-18]()

## Stale-Ref Handling and the Edit Loop

Because CAD references are tied to the topology generated by the CAD kernel, code changes can sometimes "break" references. The system handles this by providing stable selectors where possible, but significant topology changes require re-inspection.

### The Geometry-Workflow Edit Loop
1.  **Identify**: Use `scripts/inspect refs` or the CAD Viewer to find the token for the geometry you want to modify [skills/cad/references/inspection-and-validation.md:78-85]().
2.  **Edit**: Modify the Python CAD source (e.g., `gen_step`) [skills/cad/references/build123d-modeling.md:7-7]().
3.  **Regenerate**: Run the generation CLI (e.g., `gen_step_part`) to update the STEP files and artifacts [skills/cad/references/inspection-and-validation.md:43-43]().
4.  **Validate**: Use `scripts/inspect validate` to ensure the geometry is sound (closed shells, positive volume) [skills/cad/references/inspection-and-validation.md:45-45]().
5.  **Re-inspect**: Use `scripts/inspect measure` or `diff` to verify the intended change [skills/cad/references/inspection-and-validation.md:145-153]().
6.  **Visual Confirmation**: Use `scripts/snapshot --focus '#o1.2'` to generate a PNG view perfectly aligned to the modified occurrence [skills/cad/references/snapshot-review.md:52-54]().

**System Interaction: Reference Lifecycle**

```mermaid
graph TD
    subgraph "Python CAD Backend"
        Gen["gen_step_part / gen_step_assembly"]
        STEP[".step / .stp"]
        Topo["topology.json / topology.glb"]
    end

    subgraph "Validation Tooling"
        Inspect["scripts/inspect refs"]
        Snapshot["scripts/snapshot"]
        Diff["scripts/inspect diff"]
        Validate["scripts/inspect validate"]
    end

    subgraph "Agent / User Loop"
        Token["@cad[...] Token"]
        Edit["Edit build123d Source"]
    end

    Gen --> STEP
    STEP --> Topo
    Topo --> Inspect
    Inspect --> Token
    Token --> Diff
    Token --> Snapshot
    Token --> Edit
    Edit --> Gen
    STEP --> Validate
```
Sources: [skills/cad/references/inspection-and-validation.md:41-48](), [skills/cad/references/snapshot-review.md:7-7](), [skills/cad/references/build123d-modeling.md:16-18]()

## Validation Policy

The project enforces a "Deterministic First" validation policy. Before relying solely on visual inspection, agents must use `scripts/inspect` to prove correctness through data [skills/cad/references/inspection-and-validation.md:7-8]().

*   **Deterministic Checks**: Use `inspect`, `measure`, and `align` to verify hole centers, offsets, and flush conditions [skills/cad/references/inspection-and-validation.md:110-134]().
*   **Visual Review**: Snapshots are mandatory for any created or visibly updated primary STEP artifact [skills/cad/references/snapshot-review.md:7-8](). Use `scripts/snapshot` to generate a "small packet" of views (ISO, Front, Top, etc.) for comprehensive review [skills/cad/references/snapshot-review.md:32-50]().
*   **Focus and Hide**: Use `--focus` in the snapshot tool to emphasize specific assembly occurrences by ghosting the rest of the model [skills/cad/references/snapshot-review.md:52-54]().

Sources: [skills/cad/references/inspection-and-validation.md:6-8](), [skills/cad/references/snapshot-review.md:5-18](), [skills/cad/references/snapshot-review.md:52-55]()

---

# Page: Snapshot Tool and Validation

# Snapshot Tool and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad/references/build123d-modeling.md](skills/cad/references/build123d-modeling.md)
- [skills/cad/references/inspection-and-validation.md](skills/cad/references/inspection-and-validation.md)
- [skills/cad/references/snapshot-review.md](skills/cad/references/snapshot-review.md)
- [skills/cad/scripts/inspect/inspect_refs/cli.py](skills/cad/scripts/inspect/inspect_refs/cli.py)
- [skills/cad/scripts/snapshot/__main__.py](skills/cad/scripts/snapshot/__main__.py)
- [skills/cad/scripts/snapshot/runtime/snapshot-render.js](skills/cad/scripts/snapshot/runtime/snapshot-render.js)

</details>



The Snapshot Tool provides a lightweight mechanism for rendering verification PNGs and GIFs from CAD artifacts. It is designed for quick visual confirmation of geometry and topology changes within the agent's iterative loop, complementing non-visual validation policies.

## Overview and Purpose

The tool, located at `scripts/snapshot`, operates on STEP models, their generators, and direct meshes. It is optimized for batch execution and headless environments, utilizing a Chromium-based runtime to generate high-quality renders with consistent lighting and "workbench" styling. The tool is shared across multiple skills (CAD, URDF, SDF) but maintains a local entry point in the CAD skill to handle specific formats like STEP and STL [skills/cad/scripts/snapshot/__main__.py:1-10]().

### Key Characteristics
- **Supported Inputs**: Accepts `step`, `stp`, `3mf`, `glb`, and `stl` [skills/cad/scripts/snapshot/__main__.py:41]().
- **Warm-Daemon Support**: Includes a shim to run via a daemon for STEP models, significantly reducing cold-start overhead caused by loading OCP (OpenCASCADE) [skills/cad/scripts/snapshot/__main__.py:18-30]().
- **Output**: Generates timestamped PNG images or GIFs for motion/animation reviews [skills/cad/references/snapshot-review.md:7-8]().
- **Visual Styles**: Supports modes such as `solid`, `transparent`, `hidden_edges`, `hidden_lines_removed`, and `wireframe` [skills/cad/references/snapshot-review.md:52-53]().

## Implementation Detail

The snapshot utility is implemented in `cadgen.snapshot_cli` and invoked by the skill-specific `__main__.py` [skills/cad/scripts/snapshot/__main__.py:38-49](). It orchestrates a headless browser to load a specialized runtime located in the `runtime/` directory [skills/cad/scripts/snapshot/__main__.py:40-48]().

### Data Flow and Job Resolution
The tool accepts either simple CLI flags or complex JSON "job" packets. A job packet can define multiple outputs (e.g., different camera angles) for a single input, ensuring every face of a model is covered by opposed isometric views [skills/cad/references/snapshot-review.md:34-50]().

#### Snapshot Rendering Data Flow
Title: Snapshot Rendering Job Pipeline
```mermaid
graph TD
    "CLI_Args"["scripts/snapshot CLI"] --> "run_snapshot_cli"["run_snapshot_cli()"]
    "run_snapshot_cli" --> "Browser"["Headless Browser (Playwright)"]
    "Browser" --> "SnapshotRender"["snapshot-render.js"]
    "SnapshotRender" --> "ThreeJS"["Three.js Scene"]
    "ThreeJS" --> "PNG_GIF"["Final PNG/GIF Output"]

    subgraph "skills/cad/scripts/snapshot/__main__.py"
        "KINDS"["Supported KINDS: step, stl, glb..."]
        "RUNTIME_DIR"["RUNTIME_DIR: ./runtime"]
    end

    subgraph "cadgen/snapshot_cli.py"
        "run_snapshot_cli"
    end

    "KINDS" -.-> "run_snapshot_cli"
    "RUNTIME_DIR" -.-> "run_snapshot_cli"
```
Sources: [skills/cad/scripts/snapshot/__main__.py:38-49](), [skills/cad/scripts/snapshot/runtime/snapshot-render.js:1-100]()

### View Presets and Size Profiles
The tool defines standard dimensions for different use cases, ensuring consistent aspect ratios for diagnostic vs. assembly renders [skills/cad/references/snapshot-review.md:46-52]().

| Profile | Dimensions (WxH) | Use Case |
| :--- | :--- | :--- |
| `diagnostic` | 1600 x 1200 | Default for labeled/section views |
| `assembly` | 1800 x 1200 | Complex assemblies |
| `assembly-large`| 1920 x 1440 | High-detail assembly review |

Sources: [skills/cad/references/snapshot-review.md:52-53]()

## Usage and Focus

### Focusing and Hiding Parts
In complex assemblies, the snapshot tool can isolate specific components using occurrence references. The `--focus` flag keeps the target at full opacity while ghosting the rest of the assembly, while `--hide` omits parts entirely [skills/cad/references/snapshot-review.md:54-55]().

### Canonical Commands
- **Basic View**: `python scripts/snapshot models/part.step`
- **Opposed Isometric Packet**: Use a JSON job with `iso` and `iso_opposite` camera presets [skills/cad/references/snapshot-review.md:36-48]().
- **Section View**: `python scripts/snapshot models/part.step --mode section` for internal cavity review [skills/cad/references/snapshot-review.md:63-63]().

## Validation Policy

Snapshot validation is mandatory for every created or updated primary STEP/STP artifact [skills/cad/references/snapshot-review.md:5-7](). However, visual review is diagnostic, not authoritative. Concerns raised by snapshots must be converted into deterministic geometry checks [skills/cad/references/snapshot-review.md:74-84]().

### Hierarchy of Verification
1.  **Generation Success**: Confirm the STEP/STP file exists [skills/cad/references/inspection-and-validation.md:43-43]().
2.  **Basic Facts**: `scripts/inspect refs --facts` confirms scale, labels, and major planes [skills/cad/references/inspection-and-validation.md:44-44]().
3.  **Geometric Integrity**: `scripts/inspect validate` confirms closed shells, positive volume, and valid topology [skills/cad/references/inspection-and-validation.md:45-45](), [skills/cad/references/inspection-and-validation.md:60-67]().
4.  **Spec-Driven Checks**: `measure`, `align`, and `frame` verify user-specified dimensions and clearances [skills/cad/references/inspection-and-validation.md:46-46]().
5.  **Visual Snapshot**: Final check for semantic errors and aesthetic features [skills/cad/references/inspection-and-validation.md:47-47]().

### Validation Logic Mapping
Title: Validation Escalation Path
```mermaid
graph TD
    "Edit"["Source Code Edit"] --> "Gen"["scripts/gen_step"]
    "Gen" --> "Validate"["scripts/inspect validate"]
    "Validate" -- "Pass" --> "Measure"["scripts/inspect measure"]
    "Measure" -- "Verify" --> "Snapshot"["scripts/snapshot"]
    "Snapshot" -- "Review" --> "FinalReport"["Validation Report"]

    subgraph "scripts/inspect/inspect_refs/cli.py"
        "run_validate"["run_validate()"]
        "run_measure"["run_measure()"]
    end

    "Validate" -.-> "run_validate"
    "Measure" -.-> "run_measure"
```
Sources: [skills/cad/references/inspection-and-validation.md:41-47](), [skills/cad/scripts/inspect/inspect_refs/cli.py:124-133](), [skills/cad/scripts/inspect/inspect_refs/cli.py:180-185]()

## Technical Constraints
- **Generator Resolution**: A `<name>.step.py` target resolves to the generator's entry package even if a `.step` file exists beside it [skills/cad/references/snapshot-review.md:52-52]().
- **Timestamping**: The CLI appends a UTC timestamp to output filenames (e.g., `iso_20260527T163012Z.png`) to maintain iteration history [skills/cad/references/snapshot-review.md:56-57]().
- **Volume Checks**: Deterministic validation uses volume signs to catch inverted solids, as topological validity alone (`BRepCheck_Analyzer`) may return true for reversed solids [skills/cad/references/inspection-and-validation.md:69-73]().

Sources: [skills/cad/references/snapshot-review.md:52-57](), [skills/cad/references/inspection-and-validation.md:69-73](), [skills/cad/scripts/snapshot/__main__.py:38-49]()

---

# Page: Common Library (scripts/common)

# Common Library (scripts/common)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad/references/parameters.md](skills/cad/references/parameters.md)
- [skills/cad/references/positioning.md](skills/cad/references/positioning.md)
- [skills/cad/references/repair-loop.md](skills/cad/references/repair-loop.md)
- [skills/cad/scripts/artifact/__init__.py](skills/cad/scripts/artifact/__init__.py)
- [skills/cad/scripts/artifact/cli.py](skills/cad/scripts/artifact/cli.py)
- [skills/cad/scripts/export/cli.py](skills/cad/scripts/export/cli.py)

</details>



The `scripts/common` directory (and its packaged equivalent `packages/cadpy`) serves as the core internal shared library for the CAD skill. It provides the foundational logic for assembly management, geometry generation orchestration, metadata parsing, and asset export. By centralizing these concerns, the library ensures consistent behavior across all CLI tools such as `gen_step_part`, `gen_step_assembly`, and `gen_dxf`.

## Core Responsibilities

The library is structured into several specialized modules that handle the lifecycle of a CAD asset from initial script parsing to final artifact generation:

*   **Assembly Specification (`assembly_spec.py`)**: Defines the data structures for hierarchical assemblies and handles the parsing of `gen_step()` return values.
*   **Flattening & Resolution (`assembly_flatten.py`)**: Resolves relative paths and nested sub-assemblies into a flat list of part instances with world-space transforms.
*   **Composition & Manifests (`assembly_composition.py`)**: Generates the JSON manifests used by the React viewer to reconstruct assembly hierarchies and associate them with GLB assets.
*   **Generation Orchestration (`generation.py`)**: Manages the high-level execution flow, including calling generator functions, handling status output, and coordinating the export of STEP, STL, and GLB files.
*   **Metadata & Settings (`metadata.py`)**: Statically analyzes generator scripts to extract metadata (like `DISPLAY_NAME`) and validates mesh tolerances.
*   **Assembly Export (`assembly_export.py`)**: Orchestrates the complex process of building a multi-part STEP file from an assembly specification, including color and transform application.
*   **STEP Scene Processing (`step_scene.py`)**: Provides high-performance loading and traversal of STEP files using OpenCascade (OCP), handling prototype shapes and occurrence trees.

## Data Flow: From Script to Assembly

The following diagram illustrates how the system transitions from a Natural Language request to concrete Python code entities and finally to a structured assembly.

### Natural Language to Code Entity Mapping
Title: "Assembly Definition Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Create a robot arm assembly'"]
        B["'Use the servo part at [0, 10, 0]'"]
    end

    subgraph "Code Entity Space (packages/cadpy)"
        C["gen_step() in generator script"]
        D["AssemblySpec"]
        E["AssemblyNodeSpec"]
        F["AssemblyInstanceSpec"]
        G["flatten_entry()"]
        H["ResolvedPartInstance"]
    end

    A --> C
    B --> C
    C -- "returns dict" --> D
    D -- "contains" --> E
    E -- "leaf nodes" --> F
    F -- "processed by" --> G
    G -- "produces" --> H
```
Sources: [packages/cadpy/src/cadpy/assembly_spec.py:65-69](), [packages/cadpy/src/cadpy/assembly_flatten.py:120-129](), [packages/cadpy/src/cadpy/assembly_flatten.py:37-47]()

## Assembly Specification and Validation

The `AssemblySpec` is the central contract for defining how parts and sub-assemblies are combined. It supports two modes of definition: `instances` (a flat list) and `children` (a recursive tree).

### Key Data Structures
| Class | Purpose | Source |
| :--- | :--- | :--- |
| `AssemblySpec` | Root container for an assembly definition, tracking the source path and nodes. | [packages/cadpy/src/cadpy/assembly_spec.py:65-69]() |
| `AssemblyNodeSpec` | A node in the assembly tree; can be a branch (with `children`) or a leaf (with a `path` to a STEP file). | [packages/cadpy/src/cadpy/assembly_spec.py:54-62]() |
| `AssemblyInstanceSpec` | A flattened representation of a part instance, used for legacy flat-list definitions. | [packages/cadpy/src/cadpy/assembly_spec.py:44-51]() |
| `CatalogEntry` | A resolved reference to a CAD asset (part or assembly) in the local filesystem or catalog. | [packages/cadpy/src/cadpy/assembly_flatten.py:25-33]() |
| `LoadedStepScene` | An in-memory representation of a STEP file's hierarchy and geometry, used for export and rendering. | [packages/cadpy/src/cadpy/step_scene.py:99-115]() |

The library enforces strict validation during parsing:
*   **Sibling Uniqueness**: Sibling nodes in the assembly tree must have unique names to prevent collision in the viewer and STEP exports [packages/cadpy/src/cadpy/assembly_spec.py:152-161]().
*   **Relative Paths**: All `path` references in an assembly must be relative to the assembly script's directory [packages/cadpy/src/cadpy/assembly_spec.py:273-277]().
*   **Transform Integrity**: Transforms are validated as 12-element or 16-element matrices [packages/cadpy/src/cadpy/assembly_spec.py:284-288]().

Sources: [packages/cadpy/src/cadpy/assembly_spec.py:44-69](), [packages/cadpy/src/cadpy/assembly_flatten.py:25-33](), [packages/cadpy/src/cadpy/step_scene.py:99-115]()

## Flattening and Composition

Before an assembly can be rendered or exported, it must be "flattened." The `assembly_flatten.py` module traverses the `AssemblySpec` tree, resolving all relative paths to absolute paths and calculating the cumulative world-space transform for every leaf part.

### Transformation Logic
Title: "Transform Accumulation"
```mermaid
graph TD
    subgraph "packages/cadpy/assembly_flatten.py"
        direction TB
        F1["_flatten_node(parent_transform)"]
        F2["multiply_transforms(parent, child)"]
        F3["ResolvedPartInstance"]
    end

    F1 --> F2
    F2 --> F3
```
Sources: [packages/cadpy/src/cadpy/assembly_flatten.py:183-186](), [packages/cadpy/src/cadpy/assembly_spec.py:97-105]()

The cumulative transform is calculated by multiplying the parent's world transform by the child's local transform using `multiply_transforms` [packages/cadpy/src/cadpy/assembly_spec.py:97-105]().

### Assembly Composition Modes
The `assembly_composition.py` module prepares the data for the frontend viewer in two modes:
1.  **Linked Mode**: References external GLB files for each part via `build_linked_assembly_composition`. Used for standard assemblies to allow for individual part updates [packages/cadpy/src/cadpy/assembly_composition.py:52-89]().
2.  **Native Mode**: Used when the assembly is treated as a single monolithic STEP file via `build_native_assembly_composition`. The library extracts individual "occurrences" from the STEP scene [packages/cadpy/src/cadpy/assembly_composition.py:94-146]().

Sources: [packages/cadpy/src/cadpy/assembly_composition.py:52-146](), [packages/cadpy/src/cadpy/assembly_flatten.py:120-169]()

## Generation Orchestration

The `generation.py` module coordinates with `build123d` and `OCP` (OpenCascade) to produce physical artifacts.

### The Generation Lifecycle
Title: "Generation Lifecycle and Artifact Flow"
```mermaid
graph LR
    subgraph "Input"
        S["Generator Script (.py)"]
    end

    subgraph "packages/cadpy/generation.py"
        G["gen_step()"]
        M["GeneratorMetadata"]
    end

    subgraph "Artifacts"
        ST["STEP File"]
        GL["GLB (Mesh)"]
        TP["topology.json"]
    end

    S --> M
    M --> G
    G --> ST
    G --> GL
    GL --> TP
```
Sources: [packages/cadpy/src/cadpy/generation.py:102-106](), [packages/cadpy/src/cadpy/metadata.py:102-182]()

1.  **Discovery**: `iter_cad_sources` scans the repository to find all `.py` files containing `gen_step`, `gen_dxf`, or `gen_urdf` [packages/cadpy/src/cadpy/catalog.py:64]().
2.  **Execution**: The generator function is executed, and its return (the "envelope") is captured.
3.  **Artifact Creation**:
    *   **STEP**: Exported via `build123d` or the internal `assembly_export` logic [packages/cadpy/src/cadpy/assembly_export.py:214-220]().
    *   **GLB**: Parts are converted to GLB using `export_part_glb_from_scene` [packages/cadpy/src/cadpy/glb.py:45]().
    *   **Topology**: Manifests are stored within the GLB or as separate files to enable B-Rep picking [packages/cadpy/src/cadpy/glb.py:42]().

### Status Reporting
The `InlineStatusBoard` provides real-time terminal feedback during long-running generation tasks, updating the status of each part in-place [packages/cadpy/src/cadpy/generation.py:144-186]().

Sources: [packages/cadpy/src/cadpy/generation.py:144-186](), [packages/cadpy/src/cadpy/assembly_export.py:214-220]()

## Mesh and Export Settings

Metadata parsing (`metadata.py`) allows the system to determine how to mesh a part without fully executing the script.

*   **Tolerances**: `resolve_mesh_settings` determines the linear and angular deflection used during triangulation [packages/cadpy/src/cadpy/metadata.py:83-99]().
*   **Defaults**: System defaults to `0.1` mm for linear and `0.1` radians for angular tolerances [packages/cadpy/src/cadpy/metadata.py:11-12]().
*   **Static Analysis**: `parse_generator_metadata` identifies generator functions (`gen_step`, `gen_dxf`, etc.) and extracts `DISPLAY_NAME` [packages/cadpy/src/cadpy/metadata.py:102-182]().
*   **Hashing**: `step_file_hash` and `python_source_hash` are used to track artifact staleness [packages/cadpy/src/cadpy/step_hash.py:7-12](), [packages/cadpy/src/cadpy/source_hash.py:19-25]().

Sources: [packages/cadpy/src/cadpy/metadata.py:11-182](), [packages/cadpy/src/cadpy/step_hash.py:7-12](), [packages/cadpy/src/cadpy/source_hash.py:19-25]()

## CLI Utilities and Error Handling

The library provides shared CLI infrastructure to ensure consistent argument parsing and error reporting across the `scripts/` toolset.

### Common CLI Pattern
Title: "CLI Command Pattern"
```mermaid
graph TD
    subgraph "CLI Scripts (scripts/*)"
        CS["scripts/artifact/cli.py"]
        EX["scripts/export/cli.py"]
    end

    subgraph "cadgen internal utils"
        NE["normalize_mesh_numeric()"]
        RE["report_cli_error()"]
    end

    CS -- "validates tolerance" --> NE
    EX -- "validates tolerance" --> NE
    CS -- "handles exceptions" --> RE
    EX -- "handles exceptions" --> RE
```
Sources: [skills/cad/scripts/artifact/cli.py:17-22](), [skills/cad/scripts/export/cli.py:26-31](), [skills/cad/scripts/artifact/cli.py:82-85]()

*   **Numeric Normalization**: The `normalize_mesh_numeric` function ensures that user-provided mesh tolerances are positive floats, raising a `ValueError` otherwise [skills/cad/scripts/artifact/cli.py:17-22](), [skills/cad/scripts/export/cli.py:26-31]().
*   **Error Reporting**: The `report_cli_error` utility provides a clean, user-friendly error message for the CLI boundary, suppressing full tracebacks unless the `--verbose` flag is provided [skills/cad/scripts/artifact/cli.py:125-126](), [skills/cad/scripts/export/cli.py:139-140]().
*   **Artifact Building**: The `build_step_artifact` function serves as the unified entry point for creating render packages for both imported STEP files and generated Python sources [skills/cad/scripts/artifact/cli.py:113-122]().

Sources: [skills/cad/scripts/artifact/cli.py:11-128](), [skills/cad/scripts/export/cli.py:20-146]()

---

# Page: URDF Skill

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

# Page: URDF Generation Workflow

# URDF Generation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/urdf/SKILL.md](skills/urdf/SKILL.md)
- [skills/urdf/references/urdf-workflow.md](skills/urdf/references/urdf-workflow.md)
- [skills/urdf/references/validation.md](skills/urdf/references/validation.md)
- [skills/urdf/requirements.txt](skills/urdf/requirements.txt)
- [skills/urdf/scripts/urdf/cli.py](skills/urdf/scripts/urdf/cli.py)
- [skills/urdf/scripts/urdf/source.py](skills/urdf/scripts/urdf/source.py)

</details>



The URDF generation workflow provides a structured pipeline for creating robot description files. While the core philosophy emphasizes that the `.urdf` XML file is the primary source of truth, the workflow incorporates Python-based validation, snapshot rendering, and a strict iteration loop to manage kinematic structures and mesh references [skills/urdf/SKILL.md:12-16](). This workflow ensures that the robot's physical properties, joint limits, and visual representations remain synchronized across the CAD and URDF subsystems [skills/urdf/SKILL.md:3-3]().

## The gen_urdf() Envelope Interface

Although the skill prioritizes direct XML authoring for simplicity, it supports a `gen_urdf()` envelope pattern for programmatic generation. This interface allows for the creation of complex or parametric models where a Python script acts as the generator for the canonical XML artifact [skills/urdf/SKILL.md:23-23]().

| Component | Description |
| :--- | :--- |
| **Source File** | A Python script (often placed near STEP generator sources) that produces the URDF XML [skills/urdf/SKILL.md:23-23](). |
| **Output File** | The generated `.urdf` XML file, which remains the canonical source for downstream consumers [skills/urdf/SKILL.md:16-16](). |
| **Contract** | The generator must maintain frame semantics, joint axes, and unit consistency (meters/radians) [skills/urdf/SKILL.md:12-12](). |

**Sources:** [skills/urdf/SKILL.md:12-23]()

## Generation Lifecycle

The URDF workflow follows a strict iteration loop. Because URDFs often reference CAD-generated meshes, changes to geometry usually necessitate a multi-step regeneration and verification process [skills/urdf/SKILL.md:37-37]().

### Iteration Loop
1.  **Establish Ledger**: Before editing, establish the robot's frame, joint, and unit assumptions in a design ledger comment block at the top of the `.urdf` [skills/urdf/SKILL.md:17-17]().
2.  **Edit Source**: Modify the URDF XML or the Python `gen_urdf()` script. This includes updating links, joints, limits, axes, and mesh references [skills/urdf/SKILL.md:34-34]().
3.  **Validate**: Invoke `scripts/validate` to perform structural checks (acyclic graph, unique names) and semantic validation (joint limits, axis normalization) [skills/urdf/scripts/urdf/cli.py:39-43](), [skills/urdf/references/validation.md:9-22]().
4.  **Sync CAD Meshes**: If the URDF references new meshes, they must be exported in the correct link frame by the CAD workflow [skills/urdf/SKILL.md:33-33]().
5.  **Viewer Sweep**: Use the CAD Viewer to sweep every movable joint through its limits to verify axis signs and motion against the ledger [skills/urdf/references/validation.md:11-11]().

### URDF Generation Data Flow
This diagram illustrates the transition from Natural Language intent into the code entities that manage the URDF lifecycle.

```mermaid
graph TD
    subgraph "Natural_Language_Intent"
        "User_Agent_Intent" -->|"Edit_XML_or_Script"| "URDF_Source_File"
    end

    subgraph "Code_Entity_Space: scripts/urdf"
        "URDF_Source_File" -->|"processed_by"| "validate_urdf_file()[source.py]"
        "validate_urdf_file()[source.py]" -->|"calls"| "validate_urdf_xml()[source.py]"
        "validate_urdf_xml()[source.py]" -->|"instantiates"| "UrdfSource[Dataclass]"
    end

    subgraph "Validation_and_Output"
        "UrdfSource[Dataclass]" -->|"checked_by"| "ValidationResult[findings.py]"
        "ValidationResult[findings.py]" -->|"reports_to"| "CLI_Output[scripts/validate]"
        "UrdfSource[Dataclass]" -->|"rendered_by"| "Snapshot_Tool[scripts/snapshot]"
    end
```
**Sources:** [skills/urdf/scripts/urdf/source.py:71-81](), [skills/urdf/scripts/urdf/cli.py:108-124](), [skills/urdf/SKILL.md:60-63]()

## CLI Usage and Summary Flag

The `scripts/validate` tool is the primary CLI for the URDF skill. It collects all findings (severity, code, XML path) in a single pass [skills/urdf/SKILL.md:54-54]().

*   **Validation**: `python scripts/validate path/to/robot.urdf` [skills/urdf/scripts/urdf/cli.py:44-48]().
*   **Strict Mode**: Use `--strict` to treat warnings (like non-unit axes or missing inertials) as failures [skills/urdf/scripts/urdf/cli.py:50-53]().
*   **Package Resolution**: Use `--package NAME=PATH` to resolve `package://` mesh URIs during validation [skills/urdf/scripts/urdf/cli.py:62-67]().
*   **Summary Output**: The tool provides a one-line summary of the robot structure (link count, joint count, total mass) upon successful validation [skills/urdf/scripts/urdf/cli.py:159-166]().

**Sources:** [skills/urdf/scripts/urdf/cli.py:39-85](), [skills/urdf/references/validation.md:9-14]()

## Viewer Pose Presets (texttocad: namespace)

The system integrates with the CAD Viewer for visual verification. While the URDF itself follows standard ROS/Gazebo XML schemas, the viewer supports specific interactions for robot descriptions.

| Feature | Specification |
| :--- | :--- |
| **Handoff Requirement** | After any URDF modification, the explicit path must be handed to `$cad-viewer` [skills/urdf/SKILL.md:27-27](). |
| **Joint Values** | The `scripts/snapshot` tool uses a `"jointValues"` job field (mapping names to degrees) to pose the robot for renders [skills/urdf/SKILL.md:69-71](). |
| **Namespace** | Extensions and viewer-specific configurations are handled via the `texttocad:` namespace or specific comment metadata. |

**Sources:** [skills/urdf/SKILL.md:25-28](), [skills/urdf/SKILL.md:60-72]()

## Implementation Details: Validation Rules

The `urdf.source` module implements a comprehensive validation suite that goes beyond simple XML schema checks [skills/urdf/scripts/urdf/source.py:120-126]().

### Structural Integrity
The validator enforces the following tree invariants:
*   **Unique Names**: Links and joints must have unique, non-empty names [skills/urdf/scripts/urdf/source.py:153-163]().
*   **Single Root**: Exactly one root link must be identified in the connected graph [skills/urdf/references/validation.md:23-23]().
*   **Acyclic Graph**: The robot must form a connected, acyclic tree with exactly `links - 1` joints [skills/urdf/references/validation.md:23-23]().

### Joint and Limit Validation
*   **Supported Types**: `fixed`, `continuous`, `revolute`, and `prismatic` [skills/urdf/scripts/urdf/source.py:15-15]().
*   **Axis Normalization**: Movable joints must have a nonzero, finite axis; warnings are issued for non-unit axes [skills/urdf/references/validation.md:29-29]().
*   **Limit Consistency**: Revolute and prismatic joints must have finite `lower <= upper` limits [skills/urdf/references/validation.md:30-30]().

### Kinematic Tree Validation Flow
This diagram maps the internal validation logic in `urdf/source.py` to the structural constraints of the URDF format.

```mermaid
graph TD
    subgraph "Validation_Logic: urdf/source.py"
        "validate_urdf_xml()" -->|"Step_1"| "Parse_XML_Structure"
        "Parse_XML_Structure" -->|"Step_2"| "Check_Root_Element"
        "Check_Root_Element" -->|"Step_3"| "Collect_Links_and_Joints"
        "Collect_Links_and_Joints" -->|"Step_4"| "Verify_Graph_Topology"
        "Verify_Graph_Topology" -->|"Step_5"| "Validate_Joint_Limits"
        "Validate_Joint_Limits" -->|"Step_6"| "Check_Inertial_Tensors"
    end

    subgraph "Result_Handling"
        "Check_Inertial_Tensors" -->|"All_Pass"| "Return_UrdfSource"
        "Any_Failure" -->|"Error_Found"| "Populate_ValidationResult"
    end
```
**Sources:** [skills/urdf/scripts/urdf/source.py:120-205](), [skills/urdf/references/validation.md:16-54]()

---

# Page: URDF Validation Rules

# URDF Validation Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/urdf/SKILL.md](skills/urdf/SKILL.md)
- [skills/urdf/references/validation.md](skills/urdf/references/validation.md)
- [skills/urdf/requirements.txt](skills/urdf/requirements.txt)
- [skills/urdf/scripts/urdf/findings.py](skills/urdf/scripts/urdf/findings.py)
- [skills/urdf/scripts/validate/__main__.py](skills/urdf/scripts/validate/__main__.py)

</details>



The URDF skill enforces a strict set of structural and kinematic rules to ensure that robot descriptions are valid for simulation, visualization, and planning. Validation is a "fail-fast" guardrail integrated into the workflow: every created or modified `.urdf` must pass the bundled validator before the task is considered complete [skills/urdf/SKILL.md:22-22](), [skills/urdf/references/validation.md:3-3]().

## Structural Integrity Rules

The validator ensures the URDF follows a strictly defined tree structure, preventing disconnected links or circular dependencies that break forward kinematics.

### Graph Topology
*   **Single Root Link**: The robot must have exactly one root link (a link with no parent) [skills/urdf/references/validation.md:23-23]().
*   **Acyclic Connected Graph**: The kinematic chain must be a connected tree with no cycles [skills/urdf/references/validation.md:23-23]().
*   **Joint-Link Ratio**: The tree must contain exactly `links - 1` joints [skills/urdf/references/validation.md:23-23]().
*   **Unique Naming**: Every `<link>` and `<joint>` must have unique, non-empty names [skills/urdf/references/validation.md:21-21]().
*   **Root Element**: The XML root must be the `<robot>` element with a non-empty name [skills/urdf/references/validation.md:20-20]().

### Element Relationships
*   **Parent/Child Validity**: Every joint must specify a `parent` and a `child` link that exist within the robot description [skills/urdf/references/validation.md:22-22]().
*   **Single Parent Constraint**: Each child link is permitted to have at most one parent joint [skills/urdf/references/validation.md:23-23]().
*   **Collision Naming**: Joint names colliding with link names trigger a warning, as this breaks URDF-to-SDF conversion [skills/urdf/references/validation.md:33-33]().

**Sources:** [skills/urdf/references/validation.md:16-34]()

## Kinematic and Joint Validation

The validator checks specific attributes based on the joint type to ensure physical realism. Supported types include `fixed`, `continuous`, `revolute`, and `prismatic` [skills/urdf/references/validation.md:27-27]().

### Joint Type Constraints
| Joint Type | Validation Requirements |
| :--- | :--- |
| `fixed` | Warns if it carries ignored position limits [skills/urdf/references/validation.md:30-30](). |
| `continuous` | Warns if it carries ignored position limits [skills/urdf/references/validation.md:30-30](). |
| `revolute` | **Mandatory** finite `lower <= upper` limits [skills/urdf/references/validation.md:30-30](). |
| `prismatic` | **Mandatory** finite `lower <= upper` limits [skills/urdf/references/validation.md:30-30](). |

### Attribute Checks
*   **Axes**: Movable joints must have a nonzero, finite axis. Omitted axes default to `1 0 0` with a warning [skills/urdf/references/validation.md:29-29]().
*   **Origins**: Must have three finite values for `xyz` and `rpy` when present [skills/urdf/references/validation.md:28-28]().
*   **Dynamics**: Damping and friction values must be non-negative [skills/urdf/references/validation.md:31-31]().
*   **Mimic**: Must reference an existing, non-fixed, non-self joint with no mimic cycles [skills/urdf/references/validation.md:32-32]().

**Sources:** [skills/urdf/references/validation.md:25-34]()

## Geometry and Inertial Checks

### Visual and Collision Geometry
*   **Supported Types**: Each visual/collision must have exactly one geometry child: `mesh`, `box`, `cylinder`, or `sphere` [skills/urdf/references/validation.md:37-37]().
*   **Primitives**: Dimensions must be positive and finite [skills/urdf/references/validation.md:38-38]().
*   **Meshes**: Local paths must resolve relative to the `.urdf`. Scale values must be nonzero and finite [skills/urdf/references/validation.md:38-39]().

### Inertial Data
*   **Mass**: Must be positive and finite [skills/urdf/references/validation.md:43-43]().
*   **Inertia Matrix**: Diagonal values must be positive. The full tensor must be positive semidefinite (eigenvalue check) [skills/urdf/references/validation.md:44-44]().
*   **Triangle Inequality**: Principal moments violating `l1 + l2 >= l3` trigger a warning (promoted to error in `--strict` mode) [skills/urdf/references/validation.md:45-45]().

**Sources:** [skills/urdf/references/validation.md:35-47]()

## Implementation and Data Flow

The validation logic is encapsulated in `scripts/validate` and its supporting modules. It uses a `Finding` dataclass to track errors, warnings, and info messages [skills/urdf/scripts/urdf/findings.py:9-15]().

### URDF Validation Data Flow
This diagram shows how `scripts/validate` processes a URDF file through the validation layer.

```mermaid
graph TD
    subgraph "Code Entity Space"
        URDF["Target .urdf File"]
        CLI["scripts/validate/__main__.py"]
        Runner["urdf.cli.main()"]
        Result["urdf.findings.ValidationResult"]
    end

    subgraph "Validation Phases"
        XML["XML Structure & Unknown Elements"]
        Topo["Tree Topology (Acyclic/Root)"]
        Joints["Joint Limits & Mimic Cycles"]
        Physics["Inertial Tensor & Mass Checks"]
    end

    URDF -->|"input path"| CLI
    CLI -->|"invokes"| Runner
    Runner --> XML
    XML --> Topo
    Topo --> Joints
    Joints --> Physics
    
    Physics -->|"collects findings"| Result
    Result -->|"ok=True"| Success["Exit 0"]
    Result -->|"ok=False"| Failure["Exit 1 (Print Summary)"]
```
**Sources:** [skills/urdf/scripts/validate/__main__.py:10-13](), [skills/urdf/scripts/urdf/findings.py:31-57](), [skills/urdf/references/validation.md:9-12]()

### Natural Language to Code Entity Mapping
This diagram bridges conceptual rules to the specific files and classes that enforce them.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Rule1["'links - 1 joints'"]
        Rule2["'Positive mass'"]
        Rule3["'Acyclic graph'"]
        Rule4["'Strict mode'"]
    end

    subgraph "Code Entities"
        ValRef["skills/urdf/references/validation.md"]
        Finding["urdf.findings.Finding"]
        ValRes["urdf.findings.ValidationResult"]
        CLI["scripts/validate"]
    end

    Rule1 --- ValRef
    Rule2 --- ValRef
    Rule3 --- ValRef
    
    ValRef -->|"Rule Definition"| Finding
    Finding -->|"Stored in"| ValRes
    Rule4 --- CLI
    CLI -->|"Controls Severity of"| ValRes
```
**Sources:** [skills/urdf/references/validation.md:9-54](), [skills/urdf/scripts/urdf/findings.py:9-40](), [skills/urdf/SKILL.md:47-52]()

## Tooling Usage

The validator is invoked via the `scripts/validate` entry point. It supports multiple files, strict enforcement, and JSON output [skills/urdf/SKILL.md:47-52]().

```bash
# Basic validation of a single file
python scripts/validate path/to/robot.urdf

# Strict validation (warnings treated as errors)
python scripts/validate path/to/robot.urdf --strict

# Machine-readable output for integration
python scripts/validate path/to/robot.urdf --format json
```

### Validation Findings
The validator returns a structured summary including:
1.  **Severity**: `error`, `warning`, or `info` [skills/urdf/scripts/urdf/findings.py:6-6]().
2.  **Code**: A unique identifier for the rule violation [skills/urdf/scripts/urdf/findings.py:12-12]().
3.  **XML Path**: The specific location in the document where the issue was found [skills/urdf/scripts/urdf/findings.py:14-14]().
4.  **Hint**: Actionable advice on how to fix the violation [skills/urdf/scripts/urdf/findings.py:15-15]().

**Sources:**
- [skills/urdf/scripts/urdf/findings.py:1-87]()
- [skills/urdf/references/validation.md:1-68]()
- [skills/urdf/SKILL.md:40-57]()

---

# Page: SDF and SRDF Skills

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

# Page: SDF Generation Workflow

# SDF Generation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/sdf/references/design-ledger.md](skills/sdf/references/design-ledger.md)
- [skills/sdf/references/frame-semantics.md](skills/sdf/references/frame-semantics.md)
- [skills/sdf/references/sdf-workflow.md](skills/sdf/references/sdf-workflow.md)
- [skills/sdf/references/smoke-tests.md](skills/sdf/references/smoke-tests.md)
- [skills/sdf/references/validation.md](skills/sdf/references/validation.md)
- [skills/sdf/scripts/sdf/cli.py](skills/sdf/scripts/sdf/cli.py)

</details>



The SDF (Simulation Description Format) skill provides a structured workflow for generating robot and environment descriptions for use in simulators like Gazebo. It bridges the gap between raw CAD geometry and physics-based simulation by providing a Python-based interface for defining model structures, sensor placements, and simulator-specific plugins while maintaining strict SI unit conventions.

## Overview and Purpose

The SDF generation workflow is centered around the `gen_sdf()` function, which serves as the entry point for defining simulation entities. This workflow allows for the creation of both **model-level** SDFs (representing a single robot or object) and **world-level** SDFs (representing an entire simulation environment).

### Key Characteristics
*   **SDFormat Version**: Defaults to version **1.12**, ensuring compatibility with modern Gazebo (formerly Ignition) distributions [skills/sdf/references/design-ledger.md:11-11]().
*   **SI Unit Conventions**: All generated SDFs strictly adhere to SI units: meters, kilograms, seconds, and radians [skills/sdf/references/design-ledger.md:14-14]().
*   **Integration**: Works in tandem with the CAD skill to reference generated meshes as visual and collision elements [skills/sdf/references/sdf-workflow.md:48-49]().

## Implementation and Data Flow

The workflow follows a "Source-to-Artifact" pattern. Users (or LLM agents) define the simulation structure in a Python script, which is then executed by the `scripts/sdf` CLI to produce the final XML.

### The gen_sdf() Envelope

The `gen_sdf()` function is the primary interface for the SDF skill. It is designed to be called by the generation harness, returning a structured representation of the SDF content. Developers are encouraged to use helper functions and named constants rather than large XML string literals to avoid "hidden numbers" [skills/sdf/references/sdf-workflow.md:13-13]().

### System Architecture Diagram

This diagram illustrates how the `scripts/validate` (invoked via `scripts/sdf`) interacts with user-defined source files and the underlying SDFormat generation logic.

"SDF Generation and Validation Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g., 'Add a LIDAR to the robot')"]
    end

    subgraph "Code Entity Space"
        SDFSource["SDF Source File (*.py)"]
        GenSDF["gen_sdf() function"]
        CLITool["scripts/validate CLI"]
        SdfSourceClass["SdfSource Class"]
        SDFormatXML["model.sdf / world.sdf"]
        DesignLedger["Design Ledger (Comment Block)"]
    end

    UserPrompt -->|"Agent Edit"| SDFSource
    SDFSource -->|"Contains"| GenSDF
    CLITool -->|"Invokes"| SdfSourceClass
    SdfSourceClass -->|"Parses"| SDFormatXML
    GenSDF -->|"Generates"| SDFormatXML
    SDFormatXML -->|"Contains"| DesignLedger
    SDFormatXML -->|"Handoff"| Gazebo["Gazebo / libsdformat"]
```
Sources: [skills/sdf/scripts/sdf/cli.py:40-84](), [skills/sdf/scripts/sdf/cli.py:155-167](), [skills/sdf/references/sdf-workflow.md:5-18](), [skills/sdf/references/design-ledger.md:3-3]()

## CLI Usage: scripts/validate

The `scripts/validate` tool (often aliased or called via the `sdf` skill harness) is the primary command-line interface for triggering the generation and validation process [skills/sdf/scripts/sdf/cli.py:41-44](). It automates the check of the XML against structural rules and optionally external simulator tools.

### Common Flags
*   **Targets**: Explicit `.sdf` files to validate [skills/sdf/scripts/sdf/cli.py:46-49]().
*   **--gz-check**: Optionally run `gz sdf --check` as external validation (`auto`, `required`, `never`) [skills/sdf/scripts/sdf/cli.py:51-55]().
*   **--strict**: Treat bundled validation warnings as failures [skills/sdf/scripts/sdf/cli.py:57-60]().
*   **--format**: Output format as `text` or `json` [skills/sdf/scripts/sdf/cli.py:62-67]().

### Data Flow for Validation Invocation

"Validation Data Flow"
```mermaid
flowchart LR
    A["scripts/validate"] --> B["_validate_target()"]
    B --> C["validate_sdf_xml()"]
    C --> D["run_gz_sdf_check()"]
    D --> E["parse_sdf_xml()"]
    E --> F["_summary_line()"]
    F --> G["JSON/Text Report"]
```
Sources: [skills/sdf/scripts/sdf/cli.py:20-37](), [skills/sdf/scripts/sdf/cli.py:95-141]()

## Model-Level vs. World-Level SDF

The workflow supports distinct scopes of simulation data [skills/sdf/references/sdf-workflow.md:19-36]():

| Feature | Model-Level SDF | World-Level SDF |
| :--- | :--- | :--- |
| **Primary Tag** | `<model>` | `<world>` |
| **Use Case** | Reusable robots or objects [skills/sdf/references/sdf-workflow.md:21-21](). | Environments, physics, and global scene setup [skills/sdf/references/sdf-workflow.md:23-31](). |
| **Components** | Links, Joints, Sensors [skills/sdf/references/design-ledger.md:39-54](). | Physics, Lights, Terrain, Includes [skills/sdf/references/sdf-workflow.md:25-30](). |
| **Recommendation** | Use for model packages [skills/sdf/references/sdf-workflow.md:21-21](). | Use for simulator scene setup [skills/sdf/references/sdf-workflow.md:31-31](). |

## The Design Ledger Pattern

To ensure traceability and facilitate follow-up edits by agents, the SDF skill utilizes a **Design Ledger**. Its canonical home is a comment block at the top of the `.sdf` file itself [skills/sdf/references/design-ledger.md:3-3]().

The ledger records critical simulation metadata:
*   **Frames**: Attachment chains and relative poses [skills/sdf/references/design-ledger.md:33-37]().
*   **Joints**: Parent/child relationships, axis vectors, and limits [skills/sdf/references/design-ledger.md:49-53]().
*   **Inertials**: Mass, Center of Mass (COM), and inertia tensors [skills/sdf/references/design-ledger.md:65-69]().
*   **Assumptions**: List of inferred values for transforms, mesh units, or plugin behaviors [skills/sdf/references/design-ledger.md:89-103]().

## Gazebo / libsdformat Handoff

The final stage of the workflow involves validation and viewer handoff:
1.  **Bundled Validation**: Checks root element shape, unique names, finite poses, and normalized axes [skills/sdf/references/validation.md:15-85]().
2.  **External Check**: Running `gz sdf --check` to verify compatibility with the specific simulator version [skills/sdf/references/smoke-tests.md:18-28]().
3.  **CAD Viewer Static Review**: Handing the explicit path to `$cad-viewer` for a live link to confirm visual/collision placement and metadata [skills/sdf/references/smoke-tests.md:51-57]().
4.  **Smoke Testing**: Verifying joint motion directions and plugin startup [skills/sdf/references/smoke-tests.md:42-68]().

Sources: [skills/sdf/scripts/sdf/cli.py:113-115](), [skills/sdf/references/validation.md:3-13](), [skills/sdf/references/smoke-tests.md:5-72](), [skills/sdf/references/sdf-workflow.md:5-18]()

---

# Page: SRDF Generation and MoveIt2 Integration

# SRDF Generation and MoveIt2 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/srdf/agents/openai.yaml](skills/srdf/agents/openai.yaml)
- [skills/srdf/references/authoring-contract.md](skills/srdf/references/authoring-contract.md)
- [skills/srdf/references/end-effectors.md](skills/srdf/references/end-effectors.md)
- [skills/srdf/references/srdf-workflow.md](skills/srdf/references/srdf-workflow.md)
- [skills/srdf/references/validation.md](skills/srdf/references/validation.md)
- [skills/srdf/scripts/srdf/cli.py](skills/srdf/scripts/srdf/cli.py)
- [skills/srdf/scripts/srdf/source.py](skills/srdf/scripts/srdf/source.py)
- [skills/srdf/scripts/validate/__main__.py](skills/srdf/scripts/validate/__main__.py)

</details>



This page details the `skills/srdf` subsystem, which provides the Semantic Robot Description Format (SRDF) generation and validation capabilities for the `text-to-cad` harness. SRDF complements URDF by defining high-level robot semantics such as planning groups, end effectors, and collision checking rules required by the MoveIt2 motion planning framework.

## Purpose and Scope

While URDF defines the physical structure (links, joints, visual/collision meshes) of a robot, SRDF defines how that robot should be used for planning. The SRDF generation workflow allows agents to specify robot-level intents—such as "this is a 6-DOF arm group" or "ignore collisions between these two adjacent links"—which are then compiled into a valid SRDF XML file linked to a specific URDF.

### Key Integration Points
*   **MoveIt2 Compatibility**: Generates the necessary semantic tags for MoveIt2's `move_group` node [skills/srdf/agents/openai.yaml:1-4]().
*   **Planning Groups**: Organizes joints and links into logical units for kinematic solvers [skills/srdf/scripts/srdf/source.py:42-48]().
*   **Collision Optimization**: Disables collision checking for pairs that are physically incapable of colliding, significantly improving planning performance [skills/srdf/scripts/srdf/source.py:74-79]().
*   **Viewer Integration**: The CAD Explorer viewer uses SRDF data to enable features like Inverse Kinematics (IK) and pose-to-pose path planning previews [skills/srdf/references/validation.md:8-9]().

Sources: [skills/srdf/agents/openai.yaml:1-4](), [skills/srdf/scripts/srdf/source.py:42-48](), [skills/srdf/scripts/srdf/source.py:74-79](), [skills/srdf/references/validation.md:8-9]()

---

## SRDF Generation Workflow

The SRDF skill follows a "Source-to-Artifact" pattern. A Python source file or direct XML authoring defines the SRDF specification [skills/srdf/references/authoring-contract.md:1-4]().

### The gen_srdf() Interface

While many SRDFs are authored as direct XML, the generation logic is structured around the `SrdfSource` data class and its components [skills/srdf/scripts/srdf/source.py:82-92]().

| Entity | Role |
| :--- | :--- |
| `SrdfPlanningGroup` | A named collection of joints, links, or chains (e.g., "manipulator") [skills/srdf/scripts/srdf/source.py:42-48](). |
| `SrdfVirtualJoint` | Connects the robot's root link to an external frame like "world" [skills/srdf/scripts/srdf/source.py:51-56](). |
| `SrdfEndEffector` | Designates a planning group as a tool attached to a parent link [skills/srdf/scripts/srdf/source.py:59-64](). |
| `SrdfGroupState` | Named poses for a group (e.g., "home", "ready") using URDF-native units [skills/srdf/scripts/srdf/source.py:67-71](). |
| `SrdfDisabledCollisionPair` | A ledger of link pairs to exclude from the Collision Matrix [skills/srdf/scripts/srdf/source.py:74-79](). |

### Data Flow: From Intent to XML

The following diagram illustrates how natural language intents are translated into SRDF entities via the validation and authoring pipeline.

**SRDF Generation Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Define a 6-DOF arm group'"]
        B["'Add a home position'"]
        C["'Disable adjacent collisions'"]
    end

    subgraph "Code Entity Space (srdf.source)"
        D["SrdfSource"]
        E["SrdfPlanningGroup(name='arm', chains=[...])"]
        F["SrdfGroupState(name='home', joint_values_by_name={...})"]
        G["SrdfDisabledCollisionPair(link1, link2, reason='Adjacent')"]
    end

    subgraph "Artifact Space"
        H["robot.urdf"]
        I["robot.srdf (XML)"]
        J["scripts/validate CLI"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    E & F & G --> I
    I --> J
    H -.-> J
```
Sources: [skills/srdf/scripts/srdf/source.py:41-92](), [skills/srdf/scripts/srdf/cli.py:42-46](), [skills/srdf/references/authoring-contract.md:41-66]()

---

## MoveIt2 Planning Groups and Semantics

Planning groups are the core of MoveIt2 integration. They define which parts of the robot are solved together during motion planning.

### Planning Groups and Solvers
The SRDF allows defining groups by chains (base/tip), joint lists, link lists, or subgroups [skills/srdf/scripts/srdf/source.py:42-48](). For serial manipulators, a `<chain>` is preferred, which must be a valid parent→child path in the URDF tree [skills/srdf/references/srdf-workflow.md:29-29]().

### Virtual and Passive Joints
*   **Virtual Joints**: Attaches the robot root to an external frame. Supported types are `fixed`, `floating`, and `planar` [skills/srdf/scripts/srdf/source.py:13](), [skills/srdf/references/authoring-contract.md:35-35]().
*   **Passive Joints**: Joints that exist in the URDF but should not be commanded by the planner [skills/srdf/references/authoring-contract.md:36-36]().

### Group States and Units
Group states must use URDF-native units: **radians** for revolute/continuous joints and **meters** for prismatic joints [skills/srdf/references/authoring-contract.md:33-33](). Fixed and mimic joints are excluded from group states [skills/srdf/references/srdf-workflow.md:34-34]().

### Collision Matrix (ACM)
The SRDF reduces CPU load by defining `disable_collisions` tags. These are typically generated for adjacent links or through sampling [skills/srdf/scripts/srdf/source.py:78-78](). The validator warns if more than 25 pairs are manually defined without automated reasoning [skills/srdf/scripts/srdf/cli.py:20-20]().

Sources: [skills/srdf/scripts/srdf/source.py:13-78](), [skills/srdf/references/srdf-workflow.md:29-34](), [skills/srdf/references/authoring-contract.md:33-36]()

---

## CAD Explorer and MoveIt2 Integration

The SRDF skill integrates with the viewer to provide interactive planning feedback.

### MoveIt2 Target Resolution
When requesting an IK solve, the viewer uses the `srdf.solvePose` protocol, specifying the `endEffector`, `targetLink`, and desired `planningGroup` [skills/srdf/references/end-effectors.md:52-71]().

### Planning Ledger
Before writing XML, agents are encouraged to maintain a planning ledger (often as a comment block in the `.srdf`) to record the intended kinematics and provenance of collision disables [skills/srdf/references/authoring-contract.md:10-10](), [skills/srdf/references/srdf-workflow.md:19-19]().

**System Entity Mapping: Viewer to SRDF**
```mermaid
graph LR
    subgraph "Viewer UI (skills/render)"
        UI_IK["Interactive IK Controls"]
        UI_Target["targetLink Selection"]
    end

    subgraph "MoveIt2 Protocol"
        P_Solve["srdf.solvePose"]
        P_Group["planningGroup"]
    end

    subgraph "SRDF Entities (srdf.source)"
        SRDF_Group["SrdfPlanningGroup"]
        SRDF_EE["SrdfEndEffector"]
    end

    UI_IK --> P_Solve
    UI_Target --> P_Solve
    P_Solve --> SRDF_Group
    P_Solve --> SRDF_EE
```
Sources: [skills/srdf/references/end-effectors.md:48-71](), [skills/srdf/references/authoring-contract.md:41-66]()

---

## Validation and URDF Pairing

The SRDF skill includes a rigorous validation suite that checks the SRDF against its paired URDF.

### Pairing Logic
An SRDF pairs with its URDF via **colocation and robot name** [skills/srdf/references/authoring-contract.md:18-24](). The `find_paired_urdf` function scans the directory for a `.urdf` file where the `<robot name="...">` attribute matches the SRDF [skills/srdf/scripts/srdf/cli.py:151-158]().

### The Bundled Validator
The `scripts/validate` tool performs structural and semantic checks [skills/srdf/scripts/srdf/cli.py:42-46]():
*   **Existence**: All links and joints referenced in SRDF must exist in the URDF [skills/srdf/references/validation.md:21-21]().
*   **Kinematics**: Chains must represent real parent→child paths in the URDF tree [skills/srdf/references/validation.md:22-22]().
*   **Limits**: Group state values must be within the `lower` and `upper` limits defined in the URDF [skills/srdf/references/validation.md:28-28]().
*   **Adjacency**: Warns if a collision is disabled for "Adjacent" reason but the links are not actually connected by a joint [skills/srdf/references/validation.md:29-29]().

### CLI Usage
```bash
# Basic validation
python scripts/validate path/to/robot.srdf

# Strict validation (warnings are failures)
python scripts/validate --strict path/to/robot.srdf
```

Sources: [skills/srdf/scripts/srdf/cli.py:42-158](), [skills/srdf/scripts/srdf/source.py:118-141](), [skills/srdf/references/validation.md:11-31](), [skills/srdf/references/authoring-contract.md:18-24]()

---

# Page: CAD Explorer Viewer

# CAD Explorer Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/references/viewer-features.md](skills/cad-viewer/references/viewer-features.md)
- [skills/cad-viewer/scripts/viewer/package.json](skills/cad-viewer/scripts/viewer/package.json)

</details>



The **CAD Explorer Viewer** is a React-based web application built with Vite that serves as the primary visual feedback loop for LLM coding agents and developers. It provides a real-time 3D environment to inspect generated STEP models, DXF drawings, and URDF robot assemblies. The viewer is designed to run locally, typically on port `4178`, allowing agents to "see" the results of their code changes through a hot-reloading catalog system.

The viewer is intentionally read-only regarding the active scan root; it discovers existing files and sidecar assets but does not execute CAD generation or Python scripts itself.

### System Context
The viewer bridges the gap between the **Natural Language Space** (agent prompts) and the **Code Entity Space** (Python generation scripts and binary artifacts).

**Viewer Data Flow**
The following diagram illustrates how the viewer resolves local file entities into visual workspace tabs.

```mermaid
graph TD
    subgraph "Local Filesystem (CAD_DIR)"
        A[".part.step/"] --> B["model.glb"]
        C["gen_urdf.py"] --> D["robot.urdf"]
        E["gen_dxf.py"] --> F["drawing.dxf"]
    end

    subgraph "Vite Dev Server (Port 4178)"
        G["cadCatalogPlugin"] -- "watches" --> A
        G -- "virtual:cad-catalog" --> H["cadManifestStore"]
        J["agent:start"] -- "launches" --> G
    end

    subgraph "React Application (CadWorkspace)"
        I["CadWorkspace.js"] -- "subscribes" --> H
        I -- "upsertTabRecord" --> K["Tab State"]
        K -- "useCadAssets" --> L["Three.js Scene"]
    end
```
Sources: [skills/cad-viewer/references/viewer-features.md:7-13](), [skills/cad-viewer/scripts/viewer/package.json:7]()

---

## 5.1 CadWorkspace: Tabs, Sessions, and Asset Loading
`CadWorkspace` is the root orchestrator of the viewer UI. It manages the lifecycle of workspace tabs and coordinates data fetching via specialized hooks.

*   **Session Management**: Synchronizes the active file and view state with the URL and `sessionStorage`. Per-file state is namespaced by the active scan root using `useCadWorkspaceSession`.
*   **Asset Orchestration**: Handles the asynchronous loading of GLB, DXF, and URDF assets via the `useCadAssets` hook.
*   **Live Reload**: Integrates with the `cadManifestStore` to update the file list and active views when the filesystem changes or when artifacts are regenerated.

For details, see [CadWorkspace: Tabs, Sessions, and Asset Loading](#5.1).

---

## 5.2 CadViewer: 3D Rendering and Interaction
The `CadViewer` component (often wrapped in a render pane) encapsulates the Three.js-based rendering engine. It translates raw geometry data into interactive scenes.

*   **Picking Pipeline**: Implements face, edge, and vertex picking. For STEP files, this utilizes topology attributes to resolve `@cad[...]` references [skills/cad-viewer/references/viewer-features.md:7,19]().
*   **Camera & Transitions**: Supports smooth transitions between perspective and orthographic views using the view sphere [skills/cad-viewer/references/viewer-features.md:17]().
*   **Drawing Overlay**: Allows freehand or surface-projected strokes to be drawn directly on the 3D model for annotation [skills/cad-viewer/references/viewer-features.md:20]().

For details, see [CadViewer: 3D Rendering and Interaction](#5.2).

---

## 5.3 Workbench UI Components
The Workbench provides the interface chrome surrounding the 3D viewport, including sidebars and file-specific sheets.

| Component | Purpose |
| :--- | :--- |
| `FileExplorerSidebar` | Tree view for searching and selecting files/ids/paths [skills/cad-viewer/references/viewer-features.md:18](). |
| `UrdfFileSheet` | Joint sliders and reset pose controls for robot descriptions [skills/cad-viewer/references/viewer-features.md:11,21](). |
| `DxfFileSheet` | 3D flat-pattern viewing for DXF drawings [skills/cad-viewer/references/viewer-features.md:9,21](). |
| `StepFileSheet` | Tree navigation for STEP assembly structures, part visibility, and parameters [skills/cad-viewer/references/viewer-features.md:7,21](). |

For details, see [Workbench UI Components](#5.3).

---

## 5.4 Look Settings and Visual Presets
The viewer features a "Look" system to toggle between different visual styles such as `Workbench`, `Cinematic`, `Terminal`, or `Clay`.

*   **Visual Categories**: Controls materials, edges, background, floor/grid, lighting, and color mode [skills/cad-viewer/references/viewer-features.md:22-23]().
*   **Presets**: Built-in read-only presets (e.g., "System") provide one-click visual overhauls [skills/cad-viewer/references/viewer-features.md:23]().
*   **Persistence**: Customizations are stored in a single "Custom" slot state [skills/cad-viewer/references/viewer-features.md:23]().

For details, see [Look Settings and Visual Presets](#5.4).

---

## 5.5 Vite Plugin and CAD Catalog
The integration between the filesystem and the browser is handled by a custom Vite architecture.

*   **Vite Plugin**: Discovers files and manages the `/__cad/catalog` dev-server endpoint.
*   **Environment Control**: Uses the `CAD_DIR` environment variable to define scanning boundaries.
*   **Hot Reload**: A file-watcher-driven mechanism triggers `cad-catalog:changed` events to refresh the UI.

For details, see [Vite Plugin and CAD Catalog](#5.5).

---

## 5.6 Viewer Backend: Local Filesystem and Vercel Blob
The viewer uses an abstraction layer to fetch assets from different backends.

*   **Local Backend**: Serves files from the local disk during development via the Vite dev server [skills/cad-viewer/scripts/viewer/package.json:7-8]().
*   **STEP Artifacts**: Resolves `.step` files through hidden GLB sidecars (`.part.step/model.glb`) [skills/cad-viewer/references/viewer-features.md:7]().
*   **Hosted Backend**: Supports Vercel Blob for cloud-hosted deployments of the catalog using the `upload-catalog-to-blob.mjs` script.

For details, see [Viewer Backend: Local Filesystem and Vercel Blob](#5.6).

---

## Code Entity Mapping
This diagram bridges the visual components to the underlying library logic and file formats.

```mermaid
graph LR
    subgraph "UI Components"
        CW["CadWorkspace"]
        CV["CadViewer"]
        UFS["UrdfFileSheet"]
        DFS["DxfFileSheet"]
    end

    subgraph "Logic & Parsers"
        CV -- "renders" --> GLB["model.glb"]
        UFS -- "parses" --> URDF[".urdf XML"]
        DFS -- "extrudes" --> DXF[".dxf Path"]
    end

    subgraph "State & Assets"
        CW --> UA["useCadAssets"]
        CW --> US["useCadWorkspaceSession"]
        CW --> CMS["cadManifestStore"]
    end
```
Sources: [skills/cad-viewer/references/viewer-features.md:7-13,21]()

---

# Page: CadWorkspace: Tabs, Sessions, and Asset Loading

# CadWorkspace: Tabs, Sessions, and Asset Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/dist/index.html](skills/cad-viewer/scripts/viewer/dist/index.html)
- [skills/cad-viewer/scripts/viewer/package.json](skills/cad-viewer/scripts/viewer/package.json)

</details>



The `CadWorkspace` component is the primary orchestrator for the CAD Explorer viewer. It manages the lifecycle of viewer tabs, synchronizes the application state with the browser session and URL, and coordinates the asynchronous loading of geometric assets (GLB, DXF, URDF).

## Workspace Orchestration

`CadWorkspace` serves as the central hub for the viewer's state. It manages a collection of `openTabs`, where each tab is represented by a `tabRecord` containing its selection state, camera perspective, and drawing data [viewer/src/client/components/CadWorkspace.js:1240-1241]().

### Tab Lifecycle
The workspace utilizes a set of functions to manage tab transitions:
*   **`upsertTabRecord`**: Updates an existing tab or adds a new one to the `openTabs` array [viewer/src/client/workbench/persistence.js:460-474]().
*   **`applyTabRecord`**: Hydrates the active workspace state (e.g., camera, selection, tools) from a saved `tabRecord` [viewer/src/client/components/CadWorkspace.js:1248-1265]().
*   **`buildActiveTabSnapshot`**: Captures the current live state of the viewer into a serializable object for persistence [viewer/src/client/components/CadWorkspace.js:1270-1282]().

### CadWorkspace Data Flow
The following diagram illustrates how `CadWorkspace` coordinates between the manifest, session storage, and the active UI state.

**CadWorkspace Orchestration**
```mermaid
graph TD
    subgraph "State_Sources"
        A["cadManifestStore"] -- "manifestEntries" --> CW["CadWorkspace"]
        B["URL_SearchParams"] -- "cad_/_cadref" --> CW
        C["LocalStorage/SessionStorage"] -- "restoredSession" --> CW
    end

    CW -- "upsertTabRecord" --> TABS["openTabs_State"]
    CW -- "applyTabRecord" --> ACTIVE["Active_Tab_State"]

    subgraph "Sub-Hooks"
        CW --> UA["useCadAssets"]
        CW --> US["useCadWorkspaceSession"]
        CW --> UL["useCadWorkspaceLayout"]
    end

    UA -- "meshData_/_dxfState" --> RENDER["CadRenderPane"]
    ACTIVE -- "camera_/_selection" --> RENDER
```
Sources: [viewer/src/client/components/CadWorkspace.js:1110-1282](), [viewer/src/client/workbench/persistence.js:460-474]()

## Session and URL Synchronization

The `useCadWorkspaceSession` hook ensures that the viewer's state is persisted across reloads and reflected in the URL for shareability.

### URL Sync
The system monitors the `cad` and `cadref` URL parameters to drive the active selection [viewer/src/client/workbench/sidebar.js:69-75]().
*   If a user navigates to a URL with `?cad=path/to/model.py`, `useCadWorkspaceSession` resolves this to a `manifestEntry` and activates the corresponding tab [viewer/src/client/components/workbench/hooks/useCadWorkspaceSession.js:129-133]().
*   Selection changes in the viewer are written back to the URL via `writeCadParam` and `writeCadRefQueryParams` [viewer/src/client/components/CadWorkspace.js:1208-1215]().

### Persistence and File Sessions
Workspace state is split between `localStorage` and `sessionStorage`:
*   **Global State**: UI preferences like `sidebarWidth`, `tabToolsWidth`, and `lookSettings` are stored in `localStorage` [viewer/src/client/workbench/persistence.js:15-16]().
*   **File Session State**: The viewer uses `sessionStorage` to track per-file state (e.g., DXF bend overrides, URDF joint positions) keyed by the file path and a versioned prefix `cad-explorer:file-session:v1` [viewer/src/client/workbench/fileSessionState.js:8-119]().
*   **Signatures**: To prevent applying stale state to modified geometry, `fileSessionSignaturesForEntry` generates a hash-based signature for the entry's assets [viewer/src/client/workbench/fileSessionState.js:200-207]().
*   **Color Scheme**: The entry-point HTML includes a blocking script to initialize the `dark` or `light` theme from `localStorage` using the `cad-viewer:color-scheme` key [skills/cad-viewer/scripts/viewer/dist/index.html:11-27]().

Sources: [viewer/src/client/components/workbench/hooks/useCadWorkspaceSession.js:77-157](), [viewer/src/client/workbench/persistence.js:14-23](), [viewer/src/client/workbench/fileSessionState.js:104-207](), [skills/cad-viewer/scripts/viewer/dist/index.html:8-28]()

## Asset Loading Pipeline

The `useCadAssets` hook manages the asynchronous fetching and processing of CAD files. It interacts with the `renderAssetClient` to retrieve cached or remote data.

### Supported Formats
| Format | Loader Function | Resulting State |
| :--- | :--- | :--- |
| **GLB** | `loadRenderGlb` | `meshData` for 3D rendering |
| **DXF** | `loadRenderDxf` | `dxfState` with path and bend data |
| **URDF** | `loadRenderUrdf` | `urdfState` with kinematic chain |
| **STEP/Assembly** | `loadRenderJson` | `topologyManifest` for part hierarchy |

### Assembly Loading Strategy
For assemblies, `useCadAssets` performs a multi-stage load:
1.  **Topology**: Loads the `topology.json` manifest via the `topology` asset link [viewer/src/client/components/workbench/hooks/useCadAssets.js:167-168]().
2.  **Composition**: Resolves all constituent part GLBs defined in the topology [viewer/src/client/components/workbench/hooks/useCadAssets.js:172-179]().
3.  **Mesh Building**: Calls `buildAssemblyMeshData` to merge individual part geometries into a single selectable scene [viewer/src/client/components/workbench/hooks/useCadAssets.js:137]().

### STEP Artifact Generation
The viewer can trigger on-the-fly generation of STEP artifacts (GLB, topology) if they are missing or stale [viewer/src/client/workbench/stepArtifactStatus.js:148-158]().
*   **`entryIconStatus`**: Determines if an artifact is buildable, generating, or stale [viewer/src/client/workbench/entryIconStatus.js:12-111]().
*   **`runStepArtifactGenerationWithRetries`**: Orchestrates the retry loop for generating missing assets when a user opens a file [viewer/src/client/workbench/stepArtifactStatus.js:148-219]().

**Natural Language to Code: Asset Loading**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        N1["'Load the robot model'"]
        N2["'Show the 2D drawing'"]
        N3["'Open the assembly'"]
    end

    subgraph "Code_Entity_Space"
        N1 --> F1["loadRenderUrdf()"]
        N2 --> F2["loadRenderDxf()"]
        N3 --> F3["assemblyCompositionMeshRequests()"]
        
        F1 --> H["useCadAssets"]
        F2 --> H
        F3 --> H
        
        H --> S["meshState_/_urdfState"]
    end
```
Sources: [viewer/src/client/components/workbench/hooks/useCadAssets.js:128-181](), [viewer/src/client/workbench/stepArtifactStatus.js:148-219](), [viewer/src/client/workbench/entryIconStatus.js:12-111]()

## Live Reload and Manifest Store

The viewer stays in sync with the filesystem via a Vite-based dev server plugin.
*   **`virtual:cad-catalog`**: A virtual module that provides the initial `manifestEntries` [viewer/src/client/components/CadWorkspace.js:1360]().
*   **`cad-catalog:changed`**: A custom event dispatched when the Python backend modifies an artifact. The `cadManifestStore` listens for this event to trigger a re-fetch of the manifest [viewer/src/client/components/CadWorkspace.js:1370-1375]().
*   **Revision Tracking**: Every manifest update increments a `manifestRevision`. `useCadWorkspaceSession` uses this revision to detect if the currently selected file has been updated, ensuring the UI refreshes to show the latest geometry [viewer/src/client/components/workbench/hooks/useCadWorkspaceSession.js:102-149]().

Sources: [viewer/src/client/components/CadWorkspace.js:1360-1375](), [viewer/src/client/components/workbench/hooks/useCadWorkspaceSession.js:97-149]()

---

# Page: CadViewer: 3D Rendering and Interaction

# CadViewer: 3D Rendering and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/packages/cadjs/package-lock.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package-lock.json)
- [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package.json)

</details>



The `CadViewer` component is the primary Three.js-based rendering engine for the text-to-cad workspace. It provides a high-performance, interactive 3D environment for inspecting CAD parts, assemblies, and URDF robot models. It handles the transition between geometric data and visual representation, including Physically Based Rendering (PBR), a complex picking pipeline for sub-element selection, and an integrated drawing system for visual feedback.

### Scene Construction and PBR Materials

The viewer initializes a Three.js scene using a custom `useViewerRuntime` hook [viewer/src/client/components/CadViewer.js:26](). It employs a Physically Based Rendering (PBR) approach to ensure consistent visual quality across different lighting environments. The underlying rendering engine utilizes `three` (v0.160.0) and `three-mesh-bvh` (v0.8.0) for optimized spatial queries and geometry processing [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:31-32]().

#### Material Configuration
The system uses a `BASE_VIEWER_THEME` to define the default aesthetic of CAD parts [viewer/src/client/components/CadViewer.js:80-128](). Key material properties include:
*   **Surface:** Uses `MeshStandardMaterial` with configurable roughness (default 0.92) and metalness (default 0.03) [viewer/src/client/components/CadViewer.js:83-84]().
*   **Edges:** Rendered as separate line segments with a default opacity of 0.84 and a threshold angle of 16 degrees to filter out coplanar edges [viewer/src/client/components/CadViewer.js:58-59, 89]().
*   **Floor:** A specialized stage floor with support for transmission, IOR (Index of Refraction), and attenuation to simulate realistic grounding [viewer/src/client/components/CadViewer.js:95-102]().

#### Lighting Rig
The default lighting rig consists of a multi-light setup designed to highlight geometric contours [viewer/src/client/components/CadViewer.js:131-142]():
*   **Hemisphere Light:** Provides ambient environment color (Sky: `#d3dde6`, Ground: `#090c16`) [viewer/src/client/components/CadViewer.js:133-134]().
*   **Key Light:** The primary directional light for shadows and definition [viewer/src/client/components/CadViewer.js:136-137]().
*   **Fill and Rim Lights:** Secondary lights to soften shadows and provide edge highlights [viewer/src/client/components/CadViewer.js:138-141]().

**Sources:** [viewer/src/client/components/CadViewer.js:80-142](), [viewer/src/client/components/CadViewer.js:26](), [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:31-32]()

### The Picking Pipeline

The picking pipeline enables users to interact with specific sub-elements of a CAD model, such as faces, edges, and vertices. This is orchestrated via the `useViewerPicking` hook [viewer/src/client/components/CadViewer.js:25]().

| Picking Element | Implementation | Behavior |
| :--- | :--- | :--- |
| **Faces** | `facePickMesh` | Uses a hidden mesh with per-face color coding for GPU-accelerated picking. |
| **Edges** | `edgePickLines` | Employs raycasting against expanded line geometry to allow for a more forgiving selection radius. |
| **Vertices** | `vertexPickPoints` | Renders vertices as point clouds for discrete selection of 3D coordinates. |

The pipeline maps these low-level Three.js intersections back to CAD reference tokens (e.g., `@cad[face:...]`) using the `selectorRuntime` built via `buildSelectorRuntime` [viewer/src/client/components/CadWorkspace.js:123](). Selection and hover states are visually represented by boosting opacity and applying highlight colors defined in the theme (e.g., `REFERENCE_HOVER_COLOR` `#8dc5ff`) [viewer/src/client/components/CadViewer.js:144-154]().

**Sources:** [viewer/src/client/components/CadViewer.js:25](), [viewer/src/client/components/CadViewer.js:109-121](), [viewer/src/client/components/CadViewer.js:144-154](), [viewer/src/client/components/CadWorkspace.js:123]()

### Camera and View Management

`CadViewer` supports sophisticated camera transitions and orientation management through two primary mechanisms: `ViewPlaneControl` and `PerspectiveSnapshot`.

#### ViewPlane and Orientations
The `ViewPlaneControl` component [viewer/src/client/components/CadViewer.js:23]() allows users to snap the camera to specific axes (X, Y, Z).
*   **Presets:** Six standard face views (Top, Bottom, Front, Back, Left, Right) are defined with specific `direction` and `up` vectors [viewer/src/client/components/CadViewer.js:168-211]().
*   **Transitions:** Smooth interpolation between camera states occurs over a 280ms duration [viewer/src/client/components/CadViewer.js:44]().

#### Perspective Snapshots
The system uses "snapshots" to capture and restore camera states. This is critical for maintaining context when switching between different files or sessions.
*   **Resolution:** `resolvePerspectiveSnapshot` converts a stored snapshot into actual Three.js camera parameters [viewer/src/client/components/CadViewer.js:10]().
*   **Comparison:** `perspectiveSnapshotEqual` is used to determine if the current view matches a saved state to avoid redundant updates [viewer/src/client/components/CadViewer.js:8]().

#### Rendering Data Flow
The following diagram illustrates how raw mesh data and perspective state flow into the `CadViewer`.

**Data Flow: Mesh to Screen**
```mermaid
graph TD
    subgraph "StateManagement [CadWorkspace.js]"
        A["CadWorkspace"] -- "meshData" --> B["CadRenderPane"]
        A -- "viewerPerspective" --> B
    end

    subgraph "CadViewerComponent [CadViewer.js]"
        B -- "meshData" --> C["useViewerRuntime"]
        B -- "perspective" --> D["useViewerPicking"]
        C -- "scene" --> E["Three.js WebGLRenderer"]
        D -- "raycast" --> E
        F["ViewPlaneControl"] -- "camera transition" --> E
    end

    subgraph "Output"
        E --> G["Canvas Display"]
    end
```

**Sources:** [viewer/src/client/components/CadViewer.js:23-26](), [viewer/src/client/components/CadViewer.js:44](), [viewer/src/client/components/CadViewer.js:168-211](), [viewer/src/client/components/workbench/CadRenderPane.js:45-100]()

### Drawing Overlay and Surface Projection

The drawing system allows for freehand annotation directly on the 3D model. This is managed by the `useViewerDrawingOverlay` hook [viewer/src/client/components/CadViewer.js:24]().

1.  **Freehand Strokes:** Users can draw 2D strokes on the screen overlay using colors like `DRAWING_STROKE_COLOR` (`#ef4444`) [viewer/src/client/components/CadViewer.js:62]().
2.  **Surface Projection:** If a stroke is drawn over a model, the system attempts to project the points onto the underlying geometry [viewer/src/client/components/CadViewer.js:122-125]().
3.  **Fill Analysis:** The viewer includes an engine to detect closed loops in drawings and apply a semi-transparent fill (`DRAWING_FILL_COLOR`) [viewer/src/client/components/CadViewer.js:70-77]().

**Sources:** [viewer/src/client/components/CadViewer.js:24](), [viewer/src/client/components/CadViewer.js:62-78](), [viewer/src/client/components/CadViewer.js:122-125]()

### Animation Engine and State

For URDF and complex assemblies, `CadViewer` implements an intro animation sequence to help the user understand the spatial relationship of parts.

*   **Staggering:** Parts are introduced with a stagger delay of 150ms [viewer/src/client/components/CadViewer.js:155]().
*   **Transformation:** Parts animate from an initial scale of 0.76 to 1.0, often accompanied by a slight tilt (up to `PI/16` radians) [viewer/src/client/components/CadViewer.js:157-158]().
*   **Step Animation Store:** Live animation states for assemblies are managed via `stepAnimationStore.js` [viewer/src/client/workbench/stepAnimationStore.js:6-9](). It uses `useSyncExternalStore` to provide a reactive `useStepAnimationSnapshot` hook for components like `CadRenderPane` [viewer/src/client/workbench/stepAnimationStore.js:85-87](), [viewer/src/client/components/workbench/CadRenderPane.js:101]().
*   **Time Control:** `StepFileSheet` includes a `StepModuleAnimationTimeControl` component that scrubs through the animation duration using the `useStepAnimationElapsed` hook [viewer/src/client/components/workbench/StepFileSheet.js:114-154]().

**Sources:** [viewer/src/client/components/CadViewer.js:155-160](), [viewer/src/client/workbench/stepAnimationStore.js:1-92](), [viewer/src/client/components/workbench/StepFileSheet.js:114-154]()

### Implicit CAD and Extended Rendering
The `cadjs` package provides extended capabilities for rendering Implicit CAD models via Signed Distance Fields (SDFs). It includes specialized modules for:
*   **Graphics Settings:** `graphicsSettings.js` for managing SDF-specific render quality [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:14]().
*   **Parameters:** `parameters.js` for handling live updates to implicit model variables [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:17]().
*   **GIF Export:** Integration with `gifenc` for capturing animated snapshots of models [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:28]().

**Sources:** [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:11-17](), [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:28-32]()

### Loading and Error States

While assets are loading, the viewer displays a specialized `ViewerLoadingOverlay`. This overlay features a cycling list of "Claude Code" loading verbs (e.g., "Architecting", "Combobulating", "Reticulating") and an ASCII spinner [viewer/src/client/components/workbench/ViewerLoadingOverlay.js:4-192, 202]().

If a rendering error occurs (e.g., invalid geometry), the `CadRenderPane` displays an `Alert` component containing the error message and, if available, the specific CLI command used to generate the faulty artifact (e.g., `CAD_BUILD_COMMANDS.step`) [viewer/src/client/components/CadWorkspace.js:149-154](), [viewer/src/client/components/workbench/CadRenderPane.js:171-178]().

**Sources:** [viewer/src/client/components/workbench/ViewerLoadingOverlay.js:4-202](), [viewer/src/client/components/workbench/CadRenderPane.js:171-178](), [viewer/src/client/components/CadWorkspace.js:149-154]()

---

# Page: Workbench UI Components

# Workbench UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/references/viewer-features.md](skills/cad-viewer/references/viewer-features.md)
- [skills/cad-viewer/scripts/viewer/dist/index.html](skills/cad-viewer/scripts/viewer/dist/index.html)

</details>



The Workbench UI provides the primary interface for interacting with CAD assets, robot descriptions, and 2D drawings. It is designed as a high-density "harness" that facilitates a rapid feedback loop between an LLM agent's code generation and the visual verification of geometry.

### Component Architecture Overview

The Workbench is composed of a persistent sidebar for file navigation and a series of context-aware "File Sheets" that provide specialized controls for different asset types.

Title: Workbench UI Component Hierarchy
```mermaid
graph TD
  subgraph "CadWorkspace [CadWorkspace.js]"
    WB["Workbench Layout"]
    WB --> FE["FileExplorerSidebar [FileViewerSidebar.js]"]
    WB --> FTB["FloatingToolBar [FloatingToolBar.js]"]
    WB --> DTB["DrawingToolbar [DrawingToolbar.js]"]
    WB --> Sheets["File Sheets Container"]
    
    subgraph "File Sheets"
      Sheets --> SFS["StepFileSheet [StepFileSheet.js]"]
      Sheets --> UFS["UrdfFileSheet [UrdfFileSheet.js]"]
      Sheets --> DFS["DxfFileSheet [DxfFileSheet.js]"]
      Sheets --> FS["FileSheet (Base) [FileSheet.js]"]
    end
    
    FE --> TREE["buildSidebarDirectoryTree [sidebar.js]"]
    WB --> TB["CadWorkspaceTopBar [CadWorkspaceTopBar.js]"]
  end
```

**Sources:** [skills/cad-viewer/references/viewer-features.md:18-24]()

---

### File Explorer and Sidebar

The `FileExplorerSidebar` manages the navigation of the `models/` directory. It provides a hierarchical view of the workspace, allowing users to search and toggle between different CAD assets.

*   **Asset Categorization:** The viewer supports several specific file types, each with its own icon and interaction model. Supported formats include `.step`, `.stl`, `.3mf`, `.glb`, `.dxf`, `.implicit.js`, `.urdf`, `.srdf`, and `.sdf` [skills/cad-viewer/references/viewer-features.md:7-13]().
*   **Status Indicators:** The sidebar reflects the state of the asset. For example, Python-backed STEP files indicate their generation status, while native imports are marked accordingly [skills/cad-viewer/references/viewer-features.md:7-9]().
*   **Navigation Controls:** Users can search files, expand folders, and switch between files using breadcrumb menus [skills/cad-viewer/references/viewer-features.md:18]().
*   **Sidebar Interaction:** The file explorer and the theme/settings sidebars are mutually exclusive; opening one replaces the other [skills/cad-viewer/references/viewer-features.md:24]().

**Sources:** [skills/cad-viewer/references/viewer-features.md:7-24]()

---

### File Sheets (Asset-Specific UI)

File sheets are slide-over panels that provide granular control over the currently active asset. They are divided into asset-specific controls and a general "Display" tab [skills/cad-viewer/references/viewer-features.md:21-22]().

#### StepFileSheet (Assemblies and Parts)
Specialized for STEP-derived geometry.
*   **Assembly Tree:** Supports assembly trees with part hide/show functionality and focus/inspect capabilities [skills/cad-viewer/references/viewer-features.md:7]().
*   **Clip Planes:** Located in the Display tab, providing X/Y/Z position sliders and flip controls to inspect internal geometry [skills/cad-viewer/references/viewer-features.md:27]().
*   **Exploded View:** A dedicated section that allows pulling assemblies apart using an "Amount" scrub, with support for automatic or custom layouts and various directions (X, Y, Z, Radial) [skills/cad-viewer/references/viewer-features.md:28]().

#### UrdfFileSheet / SrdfFileSheet / SdfFileSheet
*   **Joint Controls:** Provides movable joint sliders for robot links and the ability to copy joint values or reset to the default pose [skills/cad-viewer/references/viewer-features.md:11-13]().
*   **Planning Groups:** Specifically for SRDF, these sheets manage planning groups and group-state presets [skills/cad-viewer/references/viewer-features.md:12]().

#### DxfFileSheet
*   **3D Preview:** Displays a read-only 3D flat-pattern viewing of the DXF. Note that thickness and bend states are "baked" into the render package and are not live controls within the viewer [skills/cad-viewer/references/viewer-features.md:9]().

#### ImplicitFileSheet
*   **Live Controls:** Unlike baked meshes, implicit models support live parameter adjustments, animation playback, and raymarch graphics settings directly in the viewport [skills/cad-viewer/references/viewer-features.md:10]().

**Sources:** [skills/cad-viewer/references/viewer-features.md:7-28]()

---

### Look Settings and Presets

The theme and visual environment are managed through a global settings sidebar, separate from individual file sheets [skills/cad-viewer/references/viewer-features.md:22]().

*   **Theme Presets:** Includes a "System" default and built-in presets (e.g., Workbench, Cinematic, Terminal, Clay). Each preset defines backdrop and default part colors [skills/cad-viewer/references/viewer-features.md:23]().
*   **Customization:** Editing any individual setting (surface colors, lighting, floor/grid) moves the state to "Custom." Users can return to a read-only preset to reset their changes [skills/cad-viewer/references/viewer-features.md:23]().
*   **Display Modes:** The viewer supports multiple rendering modes: solid, rendered, x-ray, hidden, lines, flat, and wireframe [skills/cad-viewer/references/viewer-features.md:26]().

**Sources:** [skills/cad-viewer/references/viewer-features.md:22-26]()

---

### Selection and Hover Feedback Loop

The Workbench implements a bidirectional feedback loop between the UI list (sidebar/sheets) and the 3D viewport.

Title: Selection and CAD Reference Flow
```mermaid
sequenceDiagram
  participant User
  participant VP["3D Viewport (CadViewer)"]
  participant UI["Sidebar / FileSheet"]
  participant Clipboard["System Clipboard"]

  User->>VP: Clicks Face/Edge/Vertex
  VP->>VP: Highlights Geometry
  VP->>UI: Updates Selection State
  UI->>User: Shows "Copy #..." Button
  User->>UI: Clicks Copy
  UI->>Clipboard: Copies @cad[...] Reference
  Note over User, Clipboard: Reference used in LLM prompt for precise edits
```

*   **Selection Support:** The viewer allows for picking parts, faces, edges, and vertices on STEP geometry [skills/cad-viewer/references/viewer-features.md:7]().
*   **CAD References:** When a selection is made, the UI provides a button to copy the `#...` (cadRef) token. A one-shot tutorial tip explains how these references can be pasted into prompts to edit specific parts [skills/cad-viewer/references/viewer-features.md:19, 25]().
*   **Robot Poses:** For URDF/SRDF files, the `Select Pose` tool appears in the toolbar to facilitate robot target picking [skills/cad-viewer/references/viewer-features.md:19]().

**Sources:** [skills/cad-viewer/references/viewer-features.md:7-25]()

---

### Status and Toolbars

*   **FloatingToolBar:** Provides quick access to high-level actions:
    *   **Select:** For copying STEP topology references [skills/cad-viewer/references/viewer-features.md:19]().
    *   **Draw:** Opens the annotation tools [skills/cad-viewer/references/viewer-features.md:19]().
    *   **Orbit Preview:** Starts an auto-rotating camera preview [skills/cad-viewer/references/viewer-features.md:19]().
    *   **Capture:** Buttons for screenshots and mesh downloads [skills/cad-viewer/references/viewer-features.md:19]().
*   **DrawingToolbar:** Provides a suite of 2D annotation tools: freehand, line, arrow, rectangle, circle, fill, and erase [skills/cad-viewer/references/viewer-features.md:20]().
*   **Theme Initialization:** The application uses a blocking script in `index.html` to prevent theme flickering by reading the `cad-viewer:color-scheme` from `localStorage` before the React tree renders [skills/cad-viewer/scripts/viewer/dist/index.html:9-27]().

**Sources:** [skills/cad-viewer/references/viewer-features.md:19-20](), [skills/cad-viewer/scripts/viewer/dist/index.html:9-27]()

---

# Page: Look Settings and Visual Presets

# Look Settings and Visual Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package.json)

</details>



The visual appearance of models in the CAD Explorer Viewer is governed by a comprehensive settings system that controls PBR (Physically Based Rendering) materials, lighting, environment maps, and scene aesthetics. This system allows for rapid switching between high-fidelity "Cinematic" renders and functional "Workbench" views used during geometry editing.

## The LOOK_PRESETS System

The `LOOK_PRESETS` system (referred to as `THEME_PRESETS` in some UI contexts) is the central registry for all visual configurations. Each preset defines a complete scene state across six primary categories. Presets are identified by a unique ID and a display label.

### Preset Categories
Every preset provides a configuration object covering these six domains:
1.  **Materials**: Controls the default PBR properties of the CAD meshes (roughness, metalness, clearcoat, opacity, etc.) [viewer/src/client/workbench/persistence.js:39-40]().
2.  **Edges**: Configures the visibility, source (Topology/CAD vs Derived/Mesh), and thickness of wireframe/boundary edges.
3.  **Background**: Defines the viewport background (Solid, Linear Gradient, Radial Gradient, or Transparent).
4.  **Floor**: Manages the ground plane, including shadow opacity, reflectivity, and grid settings.
5.  **Environment**: Configures the IBL (Image Based Lighting) using HDRI maps and background blur.
6.  **Lighting**: Detailed control over Directional, Spot, Point, Ambient, and Hemisphere light sources.

### Core Presets
| Preset ID | Label | Primary Use Case |
| :--- | :--- | :--- |
| `workbench` | Workbench | Default functional view; high-contrast edges enabled. |
| `cinematic` | Cinematic | High-fidelity rendering with HDRI, clearcoat, and soft shadows. |
| `clay` | Clay | Matte finish with soft shadows for form validation. |
| `terminal` | Terminal | High-contrast, monochromatic green-on-black aesthetic. |

**Sources:** [viewer/src/client/workbench/sidebar.test.js:25-54](), [viewer/src/client/workbench/persistence.js:24-54]()

## Data Flow: From Settings to Renderer

The system uses a normalization pipeline to ensure that settings persisted in local storage or shared via URLs remain compatible with the current engine version.

### normalizeLookSettings Pipeline
The `normalizeLookSettings` function (aliased or used via `normalizeThemeSettings`) processes raw input objects through several stages:
-   **Type Safety**: Ensures numbers are finite and within range and colors are valid hex strings [viewer/src/client/workbench/sidebar.test.js:56-58]().
-   **Migration**: Handles legacy property names and ensures all required fields in the six categories exist.
-   **Defaults**: Fills in missing properties from the default preset.

### Identification by Signature
Because users can customize individual sliders, the system needs to identify if the current state matches a known preset. The `getAvailableThemePresetIdForSettings` function compares the signature of the normalized settings against the `THEME_PRESETS` registry to return the matching ID or `null` if the settings are "Custom" [viewer/src/client/workbench/sidebar.test.js:34-34]().

### Visual Preset Logic Flow
This diagram illustrates how natural language selections in the UI resolve to specific code entities and PBR parameters.

**Visual Preset Resolution**
```mermaid
graph TD
    UI["LookSettingsPopover Selection"] -->|presetId| CLONE["cloneThemePresetSettings(id)"]
    CLONE -->|Raw Object| NORM["normalizeThemeSettings()"]
    NORM -->|Sanitized State| PERSIST["persistence.js / writeThemeSettings"]
    
    subgraph "Code Entity Space"
        NORM -->|"materials.roughness"| THREE_MAT["MeshStandardMaterial.roughness"]
        NORM -->|"environment.presetId"| HDRI_MAP["ENVIRONMENT_PRESETS"]
        PERSIST -->|"localStorage"| THEME_KEY["THEME_STORAGE_KEY"]
    end

    THEME_KEY -->|"readThemeSettings"| UI_SYNC["UI Sync"]
```
**Sources:** [viewer/src/client/workbench/sidebar.test.js:34-58](), [viewer/src/client/workbench/persistence.js:31-54]()

## Environment and Materials

The system includes specific handling for environmental lighting and specialized material tones.

### ENVIRONMENT_PRESETS
Environment maps are managed via `ENVIRONMENT_PRESETS`, which map friendly IDs to HDRI map assets used for Image Based Lighting (IBL). These presets control the ambient mood and reflections on metallic surfaces.

### glassTone and Transparency
The `glassTone` setting (managed via `readCadWorkspaceGlassTone`) provides specific material overrides for transparent or translucent components, allowing for realistic glass or plastic rendering within the PBR pipeline [viewer/src/client/workbench/sidebar.test.js:37-37]().

## Persistence and Session Management

The viewer maintains visual state across reloads using `localStorage` and `sessionStorage`.

### Storage Keys
-   `THEME_STORAGE_KEY`: Stores the global theme settings and custom presets [viewer/src/client/workbench/sidebar.test.js:48-48]().
-   `CAD_WORKSPACE_SESSION_STORAGE_KEY`: Stores session-specific layout and theme slices [viewer/src/client/workbench/sidebar.test.js:30-30]().
-   `COLOR_SCHEME_STORAGE_KEY`: Tracks the light/dark mode preference of the UI [viewer/src/client/workbench/sidebar.test.js:96-97]().

### Custom Presets
Users can create and manage their own visual styles:
-   `saveCustomThemePreset`: Saves a new user-defined preset to storage [viewer/src/client/workbench/sidebar.test.js:46-46]().
-   `deleteCustomThemePreset`: Removes a user-defined preset [viewer/src/client/workbench/sidebar.test.js:33-33]().
-   `resetThemePresetToDefault`: Reverts a system preset to its factory settings if it was modified [viewer/src/client/workbench/sidebar.test.js:43-43]().

**Sources:** [viewer/src/client/workbench/sidebar.test.js:24-54](), [viewer/src/client/workbench/persistence.js:24-54]()

## The Look Settings UI

The user interface for look settings is managed through the `LookSettingsPopover`.

### UI Implementation Details
-   **Draft and Commit**: The system utilizes a "draft and commit" strategy to prevent performance degradation during slider movements.
-   **Appearance Query**: Settings can be initialized via URL parameters using `readThemeSettingsStateFromAppearanceQuery` [viewer/src/client/workbench/sidebar.test.js:41-41]().

### Component Hierarchy
```mermaid
graph BT
    subgraph "Persistence Layer [viewer/src/client/workbench/persistence.js]"
        READ["readThemeSettings"]
        WRITE["writeThemeSettings"]
        NORM["normalizeThemeSettings"]
    end
    
    subgraph "UI Layer"
        POPOVER["LookSettingsPopover"]
        SIDEBAR["Sidebar"]
    end
    
    POPOVER -->|update| WRITE
    SIDEBAR -->|read| READ
    WRITE -->|validate| NORM
```
**Sources:** [viewer/src/client/workbench/sidebar.test.js:31-54](), [viewer/src/client/workbench/persistence.js:31-54]()

## Technical Implementation Summary

### Key Functions
-   `cloneThemePresetSettings(settings)`: Returns a deep-cloned object of a preset to prevent accidental mutation of the constant registry [viewer/src/client/workbench/sidebar.test.js:56-56]().
-   `normalizeThemeSettings(settings)`: The primary validator for look data structures, ensuring all nested properties are present and typed correctly [viewer/src/client/workbench/sidebar.test.js:57-57]().
-   `updateThemePresetSettings(id, settings)`: Updates a specific preset's configuration in the user's library [viewer/src/client/workbench/sidebar.test.js:49-49]().

### Artifact Status Integration
Visual settings often interact with the generation state of models. The `entryIconStatus` function determines if a model is "Ready", "Generating", or "Stale", which affects how it is rendered in the viewport [viewer/src/client/workbench/entryIconStatus.js:12-111]().

-   **Artifact Buildable**: Indicates the STEP artifact can be generated [viewer/src/client/workbench/entryIconStatus.js:74-74]().
-   **Artifact Stale**: Indicates the rendered mesh is out of sync with the source [viewer/src/client/workbench/entryIconStatus.js:75-75]().
-   **Loading**: Triggers a spinner in the UI while the visual state is being prepared [viewer/src/client/workbench/entryIconStatus.js:88-88]().

**Sources:** [viewer/src/client/workbench/entryIconStatus.js:12-111](), [viewer/src/client/workbench/sidebar.test.js:120-253](), [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:1-35]()

---

# Page: Vite Plugin and CAD Catalog

# Vite Plugin and CAD Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bundle/skills/bundle-cad-viewer.sh](scripts/bundle/skills/bundle-cad-viewer.sh)
- [scripts/bundle/skills/bundle-cad.sh](scripts/bundle/skills/bundle-cad.sh)
- [skills/cad-viewer/scripts/viewer/package.json](skills/cad-viewer/scripts/viewer/package.json)

</details>



The `cadCatalogPlugin` is a custom Vite plugin that bridges the local filesystem containing CAD assets with the React-based CAD Explorer viewer. It implements a virtual module system for asset discovery, a dedicated development server endpoint for metadata retrieval, and a file-watcher mechanism to trigger hot reloads when CAD files are modified.

### Implementation and Data Flow

The plugin operates by scanning the workspace root determined by the `CAD_DIR` environment variable or the repository layout. It uses the `localAssetBackend` and `cadDirectoryScanner` to identify valid CAD assets and provides this data to the frontend via the `virtual:cad-catalog` module.

#### Data Flow Diagram: Asset Discovery and HMR

This diagram illustrates how the `cadCatalogPlugin` mediates between the physical filesystem and the `cadManifestStore` in the viewer.

"CAD Catalog Data Flow"
```mermaid
graph TD
    subgraph "Filesystem (CAD_DIR)"
        FS["Physical CAD Files (.py, .urdf, .step)"]
        Artifacts[".part.step/ / .asm.step/"]
    end

    subgraph "Vite Dev Server (cadCatalogPlugin)"
        Scanner["cadDirectoryScanner.mjs"]
        Backend["localAssetBackend.mjs"]
        Watcher["server.watcher"]
        VirtualMod["virtual:cad-catalog"]
        Endpoint["/__cad/catalog"]
    end

    subgraph "React Client"
        ManifestStore["cadManifestStore.js"]
        HMR["import.meta.hot.on('cad-catalog:changed')"]
    end

    FS --> Scanner
    Scanner --> Backend
    Backend --> VirtualMod
    Backend --> Endpoint
    Watcher -- "on('change/add/unlink')" --> Backend
    Watcher -- "Trigger" --> HMR
    VirtualMod -- "Initial Load" --> ManifestStore
    Endpoint -- "Fetch Refresh" --> ManifestStore
    HMR -- "Invalidate/Fetch" --> ManifestStore
```
Sources: [viewer/vite.config.mjs:129-338](), [viewer/src/server/localAssetBackend.mjs:1-13](), [viewer/src/server/catalog/cadDirectoryScanner.mjs:1-50]().

### The cadDirectoryScanner

The `cadDirectoryScanner` provides the core logic for traversing directories to find CAD-relevant files. It filters files based on supported extensions and ignores specific directories to optimize performance.

| Category | Values |
| :--- | :--- |
| **SOURCE_EXTENSIONS** | `.py`, `.urdf`, `.step`, `.stp`, `.stl`, `.3mf`, `.dxf`, `.sdf`, `.srdf`, `.implicit.js`, `.implicit.mjs` |
| **SKIPPED_DIRECTORIES** | `node_modules`, `.git`, `.venv`, `__pycache__`, and hidden directories (starting with `.`) |

#### Key Scanning Functions
*   **`scanCadDirectory(rootPath)`**: Recursively crawls the filesystem [viewer/src/server/catalog/cadDirectoryScanner.mjs:10-10](). It ignores any directory listed in `SKIPPED_DIRECTORIES` [viewer/src/server/catalog/cadDirectoryScanner.mjs:245-255]().
*   **`isServedCadAsset(filePath)`**: Validates if a file should be included in the catalog based on its extension [viewer/src/server/catalog/cadDirectoryScanner.mjs:154-184]().
*   **`scanCadFile(filePath)`**: Generates a `catalogEntry` for a specific file, including metadata like `bytes`, `hash`, and `kind` [viewer/src/server/catalog/cadDirectoryScanner.mjs:11-11]().

Sources: [viewer/src/server/catalog/cadDirectoryScanner.mjs:1-300]().

### Vite Plugin Components

The `cadCatalogPlugin` is defined in `vite.config.mjs` and implements several standard Vite plugin hooks.

#### 1. Virtual Module: `virtual:cad-catalog`
The plugin provides a virtual module that the client-side code can import to receive the initial state of the CAD library immediately upon load.
*   **Resolution**: Handles the `resolveId` hook for `virtual:cad-catalog` [viewer/vite.config.mjs:263-268]().
*   **Loading**: In the `load` hook, it calls `localAssetBackend.readCatalog()` and returns the results as a JSON-stringified ESM export [viewer/vite.config.mjs:270-280]().

#### 2. Dev-Server Endpoint: `/__cad/catalog`
The `configureServer` hook adds middleware for the `/__cad/catalog` GET endpoint [viewer/vite.config.mjs:283-295]().
*   **Purpose**: Allows the client to manually refetch the latest catalog state.
*   **Implementation**: It uses `createCadViewerApiMiddleware` to handle catalog requests and `createLocalAssetMiddleware` to serve the actual binary files [viewer/vite.config.mjs:28-29](), [viewer/vite.config.mjs:301-304]().

#### 3. File Watcher and HMR
The plugin utilizes the Vite `server.watcher` to monitor the filesystem for changes [viewer/vite.config.mjs:311-337]().
*   **Debounced Refresh**: It uses `scheduleCatalogRefresh` to debounce filesystem events before updating the catalog [viewer/vite.config.mjs:176-231]().
*   **Event**: When a file is modified, the plugin broadcasts a custom HMR event: `cad-catalog:changed` [viewer/vite.config.mjs:225-225]().
*   **Incremental Updates**: If supported, it calls `localAssetBackend.refreshCatalogForPath` to update only the changed file in the in-memory catalog [viewer/vite.config.mjs:209-215]().

### Code Entity Mapping

This diagram maps the internal plugin names and hooks to the specific functions and variables used in the implementation.

"Vite Plugin Entity Mapping"
```mermaid
graph LR
    subgraph "Plugin: cadCatalogPlugin"
        V_ID["VIRTUAL_MODULE_ID: 'virtual:cad-catalog'"]
        
        subgraph "Hooks"
            H_LOAD["load()"]
            H_CONF["configureServer()"]
            H_WATCH["server.watcher.on('all')"]
        end
    end

    subgraph "Backend: localAssetBackend"
        B_READ["readCatalog()"]
        B_REFRESH["refreshCatalogForPath()"]
        B_RESOLVE["resolveRoot()"]
    end

    H_LOAD --> B_READ
    H_CONF --> B_RESOLVE
    H_WATCH -- "Calls" --> B_REFRESH
    B_REFRESH -- "Broadcast" --> EV["'cad-catalog:changed'"]
    V_ID -- "Resolved by" --> H_LOAD
```
Sources: [viewer/vite.config.mjs:129-338](), [viewer/src/server/localAssetBackend.mjs:32-78]().

### Environment Configuration

The behavior of the plugin and the underlying backend is controlled by environment variables.

*   **`CAD_DIR`**: Defines the root directory for the CAD library. This is resolved via `resolveWorkspaceRoot` [viewer/vite.config.mjs:108-115]().
*   **`VIEWER_PORT`**: Sets the port for the Vite development server, defaulting to `4178` [viewer/vite.config.mjs:14-16]().
*   **`VIEWER_DEFAULT_FILE`**: Specifies a default file to open in the viewer upon launch [viewer/vite.config.mjs:47-47]().

Sources: [viewer/vite.config.mjs:39-63](), [viewer/src/server/workspaceRoot.mjs:1-20]().

### Build and Runtime Syncing

The viewer runtime is integrated into the CAD skill via bundling scripts. The `bundle-cad-viewer.sh` script ensures that the viewer's package dependencies (`cadjs`, `cadgen`, `implicitjs`) are synced and built correctly for production use [scripts/bundle/skills/bundle-cad-viewer.sh:14-20]().

The `bundle-cad.sh` script specifically handles the browser runtime used for generating headless snapshots and the Python `cadgen` package used by the CAD CLI tools [scripts/bundle/skills/bundle-cad.sh:22-25]().

Sources: [scripts/bundle/skills/bundle-cad-viewer.sh:1-46](), [scripts/bundle/skills/bundle-cad.sh:1-51]().

---

# Page: Viewer Backend: Local Filesystem and Vercel Blob

# Viewer Backend: Local Filesystem and Vercel Blob

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bundle/skills/bundle-cad-viewer.sh](scripts/bundle/skills/bundle-cad-viewer.sh)
- [scripts/bundle/skills/bundle-cad.sh](scripts/bundle/skills/bundle-cad.sh)
- [skills/cad-viewer/references/moveit2-server.md](skills/cad-viewer/references/moveit2-server.md)

</details>



The Viewer Backend provides a unified abstraction layer that allows the React-based CAD Viewer to interact with geometry files and metadata across different storage environments. It enables a seamless transition between a local development workflow (reading directly from the filesystem) and a hosted production deployment (reading from Vercel Blob storage).

## Backend Abstraction Interface

The system uses a common interface to decouple the UI from the underlying storage mechanism. This allows the client to request assets via standardized HTTP routes without concern for whether the data resides on a physical disk or a cloud bucket.

### Core Interface Methods
| Method | Description |
| :--- | :--- |
| `readCatalog({ rootDir, fileRef })` | Returns the current catalog JSON from the backend's source of truth. |
| `refreshCatalog({ rootDir, fileRef })` | Updates or regenerates the in-memory view of the catalog. |
| `resolveFileAssetAccess({ fileRef, asset, catalog })` | Determines the URL and filename for a specific asset type (e.g., `output`, `source`, `artifact`). |
| `openFileAsset({ fileRef, asset, catalog })` | (Local only) Opens the asset in the platform's native file manager (Finder/Explorer). |

Sources: [viewer/src/server/localAssetBackend.mjs:80-106](), [viewer/src/server/vercelBlobAssetBackend.mjs:20-54]()

## Local Filesystem Backend (`localAssetBackend`)

The `localAssetBackend` is the primary implementation for development. It scans directories in real-time to build a `catalog.json` in memory, ensuring the viewer stays in sync with the user's workspace without writing temporary files to disk.

### Key Features
*   **Directory Scanning:** Uses `scanCadDirectory` and `scanCadFile` to identify STEP, STL, DXF, and URDF files.
*   **Path Safety:** Implements `pathIsInsideOrEqual` and `ensurePathInsideRoot` to prevent path traversal attacks.
*   **Asset Resolution:** Automatically associates `.step` files with same-stem `.py` generators.

### Artifact Regeneration via `cadpy`
When a STEP file is out of sync with its Python source, the local backend can trigger regeneration. It invokes the `cadpy` package (a bundled version of the CAD skill) to produce new `.part.step/` artifacts including GLB meshes and topology data. The bundling of this runtime is handled by `scripts/bundle/skills/bundle-cad-viewer.sh` which vendors the `cadgen` Python package into the viewer's runtime environment [scripts/bundle/skills/bundle-cad-viewer.sh:15-20]().

Sources: [viewer/src/server/localAssetBackend.mjs:1-150](), [scripts/bundle/skills/bundle-cad-viewer.sh:129-146]()

## Vercel Blob Backend (`vercelBlobAssetBackend`)

The `vercelBlobAssetBackend` is used for hosted deployments. It operates primarily in a read-only mode, fetching a pre-computed `catalog.json` and serving assets via public Blob URLs.

### Data Flow: Natural Language to Code Entities

This diagram illustrates how a user request for a "Part Mesh" translates into specific code entities within the Vercel Blob architecture.

```mermaid
graph TD
    User["User Viewport"] -- "Request Mesh" --> Route["/__cad/download"]
    Route -- "Invoke" --> Middleware["createCadViewerApiMiddleware"]
    Middleware -- "Query" --> VBBackend["vercelBlobAssetBackend"]
    VBBackend -- "Fetch JSON" --> Catalog["catalog.json"]
    Catalog -- "Lookup" --> Entry["catalogEntryForFileRef"]
    Entry -- "Resolve URL" --> BlobURL["publicBlobUrlForRef"]
    BlobURL -- "Redirect" --> VStore["Vercel Blob Storage"]

    subgraph "Code Entities"
    VBBackend["vercelBlobAssetBackend"]
    Entry["catalogEntryForFileRef"]
    BlobURL["publicBlobUrlForRef"]
    Middleware["createCadViewerApiMiddleware"]
    end
```
Sources: [viewer/src/server/vercelBlobAssetBackend.mjs:20-54](), [viewer/src/server/httpHandlers.mjs:194-210]()

## HTTP Route Surface (`/__cad/*`)

The backend is exposed via a set of internal HTTP endpoints handled by `createCadViewerApiMiddleware`.

| Route | Method | Description |
| :--- | :--- | :--- |
| `/__cad/server` | GET | Returns server metadata, backend type, and generation capabilities. |
| `/__cad/catalog` | GET | Returns the full list of available CAD assets. |
| `/__cad/asset` | GET | Streams the raw bytes of a CAD file. |
| `/__cad/download` | GET | Similar to asset, but forces a browser download with `Content-Disposition`. |
| `/__cad/step-artifact` | POST | Triggers the Python regeneration pipeline (Local only). |
| `/__cad/reveal` | POST | Opens the local file explorer at the file's location. |

### Route Logic Flow

```mermaid
sequenceDiagram
    participant Browser
    participant Middleware as "httpHandlers:createCadViewerApiMiddleware"
    participant Backend as "localAssetBackend"
    participant Python as "cadpy:ensureStepTopologyArtifact"

    Browser->>Middleware: POST /__cad/step-artifact?file=bracket.step
    Middleware->>Backend: generateStepArtifact(fileRef)
    Backend->>Python: spawn(cadpy, [gen_step_part, ...])
    Python-->>Backend: Success (.part.step/ created)
    Backend-->>Middleware: Artifact Result
    Middleware-->>Browser: JSON { ok: true }
```
Sources: [viewer/src/server/httpHandlers.mjs:283-305](), [viewer/src/server/localAssetBackend.mjs:19-21]()

## Publishing to Vercel Blob

To transition from local development to a hosted environment, the `upload-catalog-to-blob.mjs` script (invoked via `npm run upload:blob`) is used.

1.  **Scanning:** The script scans the local `models/` directory using the same logic as the `localAssetBackend`.
2.  **Filtering:** It respects `.vieweruploadignore` to exclude large benchmarks or sensitive source files.
3.  **Uploading:** It uploads every CAD asset to Vercel Blob storage using the `BLOB_READ_WRITE_TOKEN`.
4.  **Catalog Generation:** It generates a final `catalog.json` where all local paths are replaced with public `https://...` URLs and writes this to the root of the Blob prefix.

The bundling of the viewer for production, including the necessary package copies for `cadjs`, `cadgen`, and `implicitjs`, is orchestrated by `bundle-cad-viewer.sh` [scripts/bundle/skills/bundle-cad-viewer.sh:181-228](). This ensures that when the viewer is deployed, it has access to the same logic used during local development.

Sources: [viewer/src/server/vercelBlobAssetBackend.mjs:200-212](), [scripts/bundle/skills/bundle-cad-viewer.sh:1-20]()

---

# Page: Viewer Libraries

# Viewer Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package.json)

</details>



The `viewer/lib` directory contains the core logic for processing CAD data, simulating kinematics, and managing the state of the 3D workbench. These modules are framework-agnostic utilities—primarily housed within `packages/cadjs` [packages/cadjs/package.json:2-6]()—used by the React components to transform raw assets (GLB, DXF, URDF) into interactive, selectable, and animatable scene entities.

### Data Flow Overview

The following diagram illustrates how natural language concepts are mapped to specific code modules and data structures within the viewer libraries.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_ASS["'Assembly structure'"]
        NL_JOINT["'Joint movement'"]
        NL_PICK["'Clicking a face'"]
        NL_PERSIST["'Saving my work'"]
    end

    subgraph "Code Entity Space"
        LIB_ASS["buildAssemblyMeshData()"]
        LIB_KIN["solveUrdfLinkWorldTransforms()"]
        LIB_SEL["runtime.js (Selector Runtime)"]
        LIB_PER["writeCadWorkspaceSessionState()"]
        
        DATA_TOP["topology.json"]
        DATA_URDF["urdfData"]
        DATA_REF["@cad[...] tokens"]
    end

    NL_ASS --> LIB_ASS
    LIB_ASS --> DATA_TOP
    
    NL_JOINT --> LIB_KIN
    LIB_KIN --> DATA_URDF
    
    NL_PICK --> LIB_SEL
    LIB_SEL --> DATA_REF
    
    NL_PERSIST --> LIB_PER
```
**Sources:** [packages/cadjs/package.json:6-18](), [packages/cadjs/src/index.js:1-15]()

---

## Assembly Mesh Data
The Assembly Mesh Data library handles the transformation of multi-part CAD assemblies into a single, GPU-optimized vertex buffer. It uses a two-pass memory allocation strategy to merge disparate GLB files into a unified mesh while maintaining the ability to select individual parts.

*   **Key Functions**: `buildAssemblyMeshData`, `flattenAssemblyLeafParts`, `assemblyCompositionMeshRequests`.
*   **Core Concepts**:
    *   **World-Transform Application**: Vertices are transformed from local part space to assembly world space to ensure correct positioning in the global scene.
    *   **Per-Part Selection**: The library tracks vertex and triangle offsets, enabling the GPU to map a clicked pixel back to a specific `nodeId` via the `buildAssemblyLeafToNodePickMap`.
    *   **Asset Signatures**: Uses specialized hashing to uniquely identify assembly versions for caching and persistence.

For details, see [Assembly Mesh Data](#6.1).

**Sources:** [packages/cadjs/src/lib/entryAssets.js:110-116](), [packages/cadjs/src/lib/entryAssets.test.js:51-60]()

---

## URDF Kinematics and Joint Animation
This library provides a forward kinematics (FK) engine for articulated robots. It parses URDF XML into a structured `urdfData` object and calculates the world-space positions of all links based on joint values.

*   **Key Functions**: `solveUrdfLinkWorldTransforms`, `poseUrdfMeshData`, `buildUrdfMeshData`, `parseUrdf`.
*   **Core Concepts**:
    *   **DFS Solver**: The engine uses a depth-first search to propagate transforms from the root link down the kinematic chain.
    *   **Joint Types**: Supports `revolute`, `continuous`, `prismatic`, and `fixed` joints, as well as `mimic` joint resolution.
    *   **Animation**: The `jointAnimation` module handles intro sequences and automated posing.

For details, see [URDF Kinematics and Joint Animation](#6.2).

**Sources:** [packages/cadjs/src/lib/entryAssets.js:102-108](), [packages/cadjs/src/lib/entryAssets.js:133-140](), [packages/cadjs/src/lib/entryAssets.test.js:89-104]()

---

## Selector Runtime and CAD Refs
The Selector Runtime is the bridge between the 3D viewport and the CAD code. It translates raw GPU intersection data into human-readable `@cad[...]` tokens.

*   **Key Files**: `viewer/lib/selectors/runtime.js`, `viewer/lib/selectors/cadRefs.js`.
*   **Core Concepts**:
    *   **Tokenization**: Functions like `buildCadRefToken` and `parseCadRefToken` manage the string representation of geometry references (occurrence, face, edge, vertex).
    *   **Topology Resolution**: Fetches mapping data required to resolve GPU indices to CAD features defined in the `topology.json` artifacts.
    *   **Caching**: `renderAssetClient` provides a caching layer for topology and mesh data.

For details, see [Selector Runtime and CAD Refs](#6.3).

**Sources:** [packages/cadjs/src/lib/entryAssets.js:94-96](), [packages/cadjs/src/lib/entryAssets.js:118-120](), [packages/cadjs/src/lib/entryAssets.js:141-147]()

---

## DXF Parsing and Preview
The DXF library enables the viewer to render 2D technical drawings and provide a 3D "preview" of sheet metal parts via extrusion.

*   **Key Functions**: `parseDxf`, `buildPreviewMesh`.
*   **Core Concepts**:
    *   **Entity Support**: Parses `LINE`, `ARC`, `CIRCLE`, and `LWPOLYLINE` entities.
    *   **Layer Semantics**: Distinguishes between "cut" layers and "bend" layers to simulate 3D folding using `DxfBendSettings`.
    *   **UI Integration**: Powers the `DxfFileSheet` component for interactive previewing.

For details, see [DXF Parsing and Preview](#6.4).

**Sources:** [packages/cadjs/src/lib/entryAssets.js:157-159](), [packages/cadjs/src/lib/entryAssets.test.js:83-83]()

---

## Workbench Persistence
Persistence utilities manage the serialization of the user's workspace, including open tabs, camera positions, and freehand annotations. It uses a schema-driven approach to normalize state stored in `localStorage` and `sessionStorage`.

*   **Key Functions**: `readCadWorkspaceSessionState`, `writeCadWorkspaceSessionState`.
*   **Core Concepts**:
    *   **Schema Validation**: Uses `TAB_STATE_SCHEMA` and `GLOBAL_STATE_SCHEMA` to ensure data integrity.
    *   **Drawing Persistence**: Stores `DrawingStrokes` including `SurfaceLine` data (UV coordinates and face tokens) to keep annotations pinned to geometry.
    *   **Overrides**: Handles file-specific overrides, such as DXF bend settings or URDF joint poses.

For details, see [Workbench Persistence](#6.5).

**Sources:** [packages/cadjs/src/lib/entryAssets.js:118-120](), [packages/cadjs/src/lib/entryAssets.test.js:89-90]()

---

### Library Inter-dependencies

The libraries interact to form the complete viewer runtime. `packages/cadjs` serves as the shared, UI-agnostic foundation exported for use in the main viewer and documentation site [packages/cadjs/package.json:1-19]().

**Internal Library Dependencies**
```mermaid
graph LR
    subgraph "viewer/lib & packages/cadjs"
        PERS["persistence.js"]
        SEL["selectors/runtime.js"]
        ASS["assembly/meshData.js"]
        KIN["urdf/kinematics.js"]
        DXF["dxf/parser.js"]
        ASSETS["entryAssets.js"]
    end

    PERS -- "Restores selection" --> SEL
    SEL -- "References parts in" --> ASS
    ASS -- "Uses math from" --> KIN
    DXF -- "Feeds 3D preview" --> ASS
    ASSETS -- "Provides URLs/Hashes to" --> PERS
    ASSETS -- "Provides URLs/Hashes to" --> SEL
```
**Sources:** [packages/cadjs/package.json:7-19](), [packages/cadjs/src/lib/entryAssets.js:1-5]()

---

# Page: Assembly Mesh Data

# Assembly Mesh Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package.json)

</details>



The `Assembly Mesh Data` library provides utilities for flattening, transforming, and composing hierarchical assembly structures into a unified mesh format suitable for GPU rendering. It handles the translation from a logical assembly tree (defined in a topology manifest or assembly composition) to a flat set of vertex, normal, and color buffers, while maintaining metadata for per-part selection and interaction.

## Assembly Structure and Flattening

Assemblies are represented as hierarchical trees where nodes are typically categorized as `assembly` or `part`. To process these for rendering, the library provides utilities to traverse and flatten this tree.

### Key Flattening Functions

*   **`flattenAssemblyLeafParts(root)`**: Performs a depth-first traversal to extract all nodes of `nodeType: "part"` that have no children.
*   **`flattenAssemblyNodes(root)`**: Returns every node in the tree (both assemblies and parts) in a flat array.
*   **`assemblyRootFromTopology(topologyManifest)`**: Extracts the root node from the `assembly` property of a topology manifest.

### Data Flow: Topology to Leaf Parts

The following diagram illustrates how the `topologyManifest` is processed into a list of leaf parts for mesh generation.

**Assembly Data Extraction Flow**
```mermaid
graph TD
    subgraph "Topology Space"
        TM["topologyManifest"]
    end

    subgraph "Logic: viewer/lib/assembly/meshData.js"
        ARFT["assemblyRootFromTopology()"]
        FALP["flattenAssemblyLeafParts()"]
    end

    subgraph "Entity Space"
        RN["Root Node"]
        LP["Leaf Part List"]
    end

    TM --> ARFT
    ARFT --> RN
    RN --> FALP
    FALP --> LP
```
Sources: `skills/cad/scripts/cadpy_common/assembly_composition.py:52-148`(), `packages/cadpy/src/cadpy/assembly_composition.py:52-148`()

## Two-Pass Memory Allocation Strategy

To optimize performance and minimize memory fragmentation when building large assembly meshes, the system employs a two-pass strategy. This is particularly relevant when merging multiple part meshes into a single global buffer.

1.  **Pass 1: Measurement**: The system iterates through all leaf parts to calculate the total number of vertices and indices required.
2.  **Pass 2: Allocation & Copying**: Typed arrays (`Float32Array`, `Uint32Array`) are allocated once. The system then iterates again, applying world transforms to geometry and copying data into the pre-allocated buffers.

### Vertex and Triangle Offsets
During the second pass, the library tracks `vertexOffset` and `triangleOffset` [packages/cadjs/src/common/cadScene.test.js:41-58](). These offsets allow the viewer to identify which range of the global buffer belongs to a specific `partId` or `occurrenceId`, enabling features like per-part highlighting and selection in the `CadViewer` [packages/cadjs/src/common/cadScene.test.js:91-119]().

Sources: [packages/cadjs/src/common/cadScene.test.js:41-119](), [packages/cadjs/src/common/cadScene.js:100-143]()

## World-Transform Application

Unlike simple parts, assembly components exist in their own local coordinate systems. The assembly composition logic applies the `worldTransform` matrix to every vertex and normal vector to place them in the global assembly space.

*   **Transform Multiplications**: Transforms are multiplied down the tree using `multiply_transforms` to compute the final world matrix for each leaf [skills/cad/scripts/cadpy_common/assembly_composition.py:170-171]().
*   **Identity Initialization**: Traversal begins with `IDENTITY_TRANSFORM` [skills/cad/scripts/cadpy_common/assembly_composition.py:74]().

| Transform Component | Type | File Reference |
| :--- | :--- | :--- |
| Identity Matrix | `IDENTITY_TRANSFORM` | [skills/cad/scripts/cadpy_common/assembly_spec.py:7-12]() |
| Matrix Multiplication | `multiply_transforms` | [skills/cad/scripts/cadpy_common/assembly_spec.py:7-12]() |
| World Matrix | `Matrix4` | [packages/cadjs/src/lib/viewer/topologyDisplayEdgeLine.js:91-93]() |

Sources: [skills/cad/scripts/cadpy_common/assembly_composition.py:74-171](), [packages/cadjs/src/lib/viewer/topologyDisplayEdgeLine.js:86-108]()

## Picking and Breadcrumbs

To support the UI's ability to navigate nested assemblies, the library provides mapping and breadcrumb utilities.

### Leaf-to-Node Pick Map
`buildAssemblyLeafToNodePickMap` creates a mapping where keys are leaf part IDs and values are the IDs of their parent assembly nodes. This allows the viewer to resolve a GPU-picked mesh (identified by `cadOccurrenceId`) back to its logical assembly grouping.

### Assembly Breadcrumb
`assemblyBreadcrumb` generates an array of nodes representing the path from the root to a specific target node. This is used in the UI to show the user's current location in the hierarchy.

**Navigation Logic Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        Pick["'Which assembly does this part belong to?'"]
        Path["'Show me the path to this component'"]
    end

    subgraph "Code Entity: viewer/lib/assembly/meshData.js"
        BALTNPM["buildAssemblyLeafToNodePickMap()"]
        AB["assemblyBreadcrumb()"]
    end

    subgraph "Data Structures"
        M["Map<LeafID, NodeID>"]
        PA["Node[] (Path Array)"]
    end

    Pick --> BALTNPM
    BALTNPM --> M
    Path --> AB
    AB --> PA
```

## Mesh Requests and Composition

The `build_linked_assembly_composition` and `build_native_assembly_composition` functions identify which assets need to be loaded to fulfill an assembly's mesh requirements.

*   **Linked Mode**: The assembly is composed of external parts. The composition manifest includes URLs and hashes for these external meshes [skills/cad/scripts/cadpy_common/assembly_composition.py:40-50]().
*   **Native Mode**: The assembly contains its own internal geometry definitions, often used when a single STEP file contains the entire assembly structure [skills/cad/scripts/cadpy_common/assembly_composition.py:94-148]().
*   **Mesh Payload**: Each composition includes a `mesh` object containing the `url`, `hash`, and `addressing` strategy (e.g., `gltf-node-extras`) [skills/cad/scripts/cadpy_common/assembly_composition.py:40-50]().

Sources: [skills/cad/scripts/cadpy_common/assembly_composition.py:40-148](), [packages/cadpy/src/cadpy/assembly_composition.py:40-148]()

## Hashing and Signatures

To ensure cache integrity and trigger re-renders only when necessary, the system uses SHA-256 hashing for assembly files.

*   **`step_file_hash`**: Computes a SHA-256 digest of the STEP source file [packages/cadpy/src/cadpy/step_hash.py:7-12]().
*   **Composition Versioning**: Relative URLs for meshes in an assembly composition are versioned using the content hash (e.g., `path/to/mesh.glb?v=HASH`) [skills/cad/scripts/cadpy_common/assembly_composition.py:35-38]().

Sources: [packages/cadpy/src/cadpy/step_hash.py:7-12](), [skills/cad/scripts/cadpy_common/assembly_composition.py:35-38]()

---

# Page: URDF Kinematics and Joint Animation

# URDF Kinematics and Joint Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/packages/cadjs/package-lock.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package-lock.json)
- [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package.json)

</details>



The URDF (Unified Robot Description Format) subsystem provides a complete kinematics engine and animation pipeline for the React viewer. It handles the parsing of XML robot descriptions, calculates forward kinematics using a depth-first search (DFS) over the joint-link tree, resolves complex joint relationships like mimics, and manages smooth interpolation for joint state transitions.

## URDF Parsing and Data Model

The `parseUrdf` module converts URDF XML into a structured JSON representation suitable for the viewer. It supports standard URDF tags (`link`, `joint`, `visual`, `material`) as well as a custom `texttocad:` namespace for viewer-specific metadata.

### Key Parsing Features
*   **Transform Calculation**: Converts URDF `origin` tags (RPY/XYZ) into 4x4 transformation matrices [packages/cadjs/src/lib/urdf/parseUrdf.js:77-87]().
*   **Coordinate Scaling**: Supports the `scale` attribute on meshes to handle units (e.g., mm to meters) [packages/cadjs/src/lib/urdf/parseUrdf.js:89-92]().
*   **Material Resolution**: Maps named materials to RGBA colors, prioritizing inline definitions over global robot materials [packages/cadjs/src/lib/urdf/parseUrdf.js:218-224]().
*   **Mesh Path Resolution**: Resolves `package://` and relative URLs for STL/GLB assets, with specific logic for handling local CAD asset URLs through the `/__cad/asset` endpoint [packages/cadjs/src/lib/urdf/parseUrdf.js:139-167]().
*   **Primitive Geometry**: Supports basic shapes including `box`, `cylinder`, and `sphere` when external meshes are not used [packages/cadjs/src/lib/urdf/parseUrdf.js:174-205]().

| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **Mimic Joints** | Supports multiplier and offset for joints following a master joint. | [packages/cadjs/src/lib/urdf/parseUrdf.test.js:158-162]() |
| **Joint Types** | Supports `fixed`, `continuous`, `revolute`, and `prismatic`. | [packages/cadjs/src/lib/urdf/parseUrdf.test.js:156-157]() |
| **Joint Normalization** | Ignores non-standard attributes like `default_deg` to maintain URDF compliance. | [packages/cadjs/src/lib/urdf/parseUrdf.test.js:116-133]() |

Sources: [packages/cadjs/src/lib/urdf/parseUrdf.js:1-224](), [packages/cadjs/src/lib/urdf/parseUrdf.test.js:45-163]()

## Kinematics and Forward Kinematics (FK)

The kinematics engine calculates the world-space position of every link in the robot tree based on current joint values.

### The Solve Pipeline
1.  **Joint Value Normalization**: Joint values are clamped based on URDF limits (`minValueDeg`, `maxValueDeg`) or treated as unbounded for `continuous` joints.
2.  **Mimic Resolution**: Before solving FK, mimic joints are updated based on their master joint's value using the formula: `value = (master * multiplier) + offset`.
3.  **Local Transforms**: Each joint calculates a 4x4 matrix based on its type. Revolute joints use axis-angle rotations; prismatic joints use translations along an axis.
4.  **World Transform DFS**: `solveUrdfLinkWorldTransforms` performs a depth-first search starting from the `rootLink`. It recursively multiplies the parent's world transform by the joint's local transform to find the child's world transform.

### Data Flow: From XML to World Space
The following diagram illustrates how XML definitions are transformed into the final posed mesh data used by the renderer.

Title: URDF Kinematics Data Flow
```mermaid
graph TD
    subgraph "Natural Language & Source"
        A["URDF XML Source"] --> B["parseUrdf"]
    end

    subgraph "Code Entity Space"
        B --> C["urdfData Object"]
        D["Joint Values Map"] --> E["solveUrdfLinkWorldTransforms"]
        C --> E
        
        E --> F["Link World Transforms"]
        F --> G["poseUrdfMeshData"]
        
        subgraph "Kinematics Logic"
            E --> H["posedJointLocalTransform"]
            H --> I["axisAngleTransform"]
            H --> J["translationAlongAxisTransform"]
        end
    end

    subgraph "Render Space"
        G --> K["GPU Buffer (Vertices/Normals)"]
    end
```
Sources: [packages/cadjs/src/lib/urdf/parseUrdf.js:1-87](), [packages/cadjs/src/lib/urdf/parseUrdf.test.js:135-163]()

## Joint Animation

The `jointAnimation` module manages the transition between joint states, ensuring smooth movement when a user selects a pose preset or manually adjusts a slider.

### Animation Methods
*   **`interpolateUrdfJointValues`**: Used for fixed-duration transitions (e.g., intro animations). It uses a quintic easing function (`easeUrdfJointAnimation`).
*   **`advanceUrdfJointValues`**: Used for "following" behavior where a target might change frequently. It uses exponential smoothing to converge on the target.
*   **Continuous Joint Wrapping**: For `continuous` joints, the animator calculates the shortest path across the -180/180 degree boundary to avoid "long way round" rotations.

Title: Joint Animation Sequence
```mermaid
sequenceDiagram
    participant UI as "React UI / Pose Selector"
    participant JA as "jointAnimation.js"
    participant K as "kinematics.js"
    participant R as "3D Renderer"

    UI->>JA: interpolateUrdfJointValues(start, target, progress)
    JA->>JA: wrapAngleDeltaDeg() (Shortest Path)
    JA->>JA: easeUrdfJointAnimation()
    JA-->>UI: { values, done }
    UI->>K: solveUrdfLinkWorldTransforms(urdfData, values)
    K->>R: Update Scene Graph
```

## Mesh Generation and Posing

The viewer manages large vertex buffers for the entire robot to ensure high-performance rendering of articulated assemblies.

### `buildUrdfMeshData`
This function performs the initial allocation. It fetches all meshes referenced by the URDF links and flattens them into a single `MeshData` structure. It calculates offsets for every visual element so they can be transformed independently in the shader or via CPU updates.

### `poseUrdfMeshData`
Once `solveUrdfLinkWorldTransforms` provides the matrices, `poseUrdfMeshData` applies these transforms to the vertex positions and normals. It iterates through every visual element in the URDF, retrieves its link's world transform, and updates the corresponding segment of the global vertex buffer.

| Function | Responsibility |
| :--- | :--- |
| `buildUrdfMeshGeometry` | Aggregates all STL/GLB geometries into a single Three.js BufferGeometry. |
| `mergeBounds` | Calculates the total bounding box of the robot in its current pose. |
| `clampJointValueDeg` | Ensures joint angles stay within physical limits defined in URDF. |
| `buildDefaultUrdfJointValues` | Initializes joint values to 0 or their specified home position. |

Sources: [packages/cadjs/src/lib/urdf/parseUrdf.js:169-172](), [packages/cadjs/src/lib/urdf/parseUrdf.test.js:45-67]()

---

# Page: Selector Runtime and CAD Refs

# Selector Runtime and CAD Refs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package.json)

</details>



The Selector Runtime and CAD Ref system provides the bridge between 3D GPU-accelerated pick results and the semantic CAD reference tokens (`@cad[...]`) used by LLM agents. This system handles the identification of occurrences, faces, edges, and vertices within both single-part and multi-part assembly contexts.

## CAD Reference Tokens

The `cadRefs.js` library defines the structure and manipulation of CAD reference tokens. These tokens are string identifiers that represent specific topological entities.

### Token Structure and API
Tokens are built and parsed using a standardized format: `@cad[selectorType:selectorId]`.

*   **`parseCadRefToken(token)`**: Deconstructs a string token into a structured object containing `selectorType` and `selectorId`.
*   **`buildCadRefToken(selectorType, selectorId)`**: Construct a valid reference string from components.
*   **`normalizeCadRefSelectors(selectors)`**: Ensures a collection of selectors is deduplicated and sorted for consistent state management.

### Selector Types
The system supports four primary selector types:

| Type | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Occurrence** | A specific instance of a part in an assembly. | Maps to assembly node IDs. |
| **Face** | A bounded surface on a part. | Derived from GPU color-coded picking or topology maps. |
| **Edge** | A boundary curve between faces. | Identified via line-segment picking. |
| **Vertex** | A point where edges meet. | Identified via point-cloud picking. |

Sources: `viewer/lib/selectors/runtime.js`, `viewer/lib/cadRefs.js`

## Selector Runtime Implementation

The `viewer/lib/selectors/runtime.js` module implements the logic for converting raw interaction data (like mouse clicks on specific meshes) into semantic CAD references.

### Picking Pipeline to CAD Ref
When a user interacts with the `CadViewer`, the picking pipeline identifies the underlying geometry. The `buildSelectorRuntime` function creates a runtime instance that manages this mapping.

1.  **Mesh Identification**: The runtime identifies which mesh was hit. In assemblies, it uses `buildAssemblyLeafToNodePickMap` to resolve which logical assembly node (occurrence) the specific mesh belongs to [viewer/lib/assembly/meshData.js:165-183]().
2.  **Topology Resolution**: For face/edge/vertex picking, the runtime queries the `renderAssetClient` to fetch the selector bundle associated with that specific part.
3.  **Token Generation**: Once the specific topological ID is found, `buildCadRefToken` is called to generate the final string.

### Data Flow: GPU Pick to Agent Token
The following diagram illustrates how a raw GPU pick result is transformed into a CAD reference.

**Pick Result Transformation Flow**
```mermaid
graph TD
    subgraph "Three.js Space"
        A["Raycaster Intersection"] --> B["Mesh.userData (partId/index)"]
    end

    subgraph "Selector Runtime (viewer/lib/selectors/runtime.js)"
        B --> C["resolveOccurrence()"]
        C --> D["loadRenderSelectorBundle()"]
        D --> E["Match Index to Topology ID"]
    end

    subgraph "CAD Ref Space (viewer/lib/cadRefs.js)"
        E --> F["buildCadRefToken()"]
        F --> G["@cad[face:12]"]
    end

    subgraph "Workspace State"
        G --> H["useCadWorkspaceSelectors"]
    end
```
Sources: `viewer/lib/selectors/runtime.js`, `viewer/lib/cadRefs.js`, `viewer/lib/assembly/meshData.js`

## Asset Metadata and Caching

The system relies on `entryAssets.js` to resolve the correct URLs and hashes for topological data required to resolve selectors. This ensures that the selector runtime always targets the correct version of the geometry.

*   **`entryReferenceAssetSignature(entry)`**: Returns the hash used to identify the topology version. It prefers the `selectorTopology` hash if available, falling back to the primary entry hash [packages/cadjs/src/lib/entryAssets.js:118-121]().
*   **`entryHasReferences(entry)`**: Validates if an entry is capable of supporting CAD references by checking for the presence of a GLB and a `selectorTopology` artifact [packages/cadjs/src/lib/entryAssets.js:141-147]().
*   **`entrySelectorTopologyAssetUrl(entry)`**: Resolves the specific URL for the topology data used by the selector runtime [packages/cadjs/src/lib/entryAssets.js:94-96]().

Sources: [packages/cadjs/src/lib/entryAssets.js:94-147](), [packages/cadjs/src/lib/entryAssets.test.js:89-90]()

## Assembly Selection Logic

In assemblies, selection is hierarchical. The `assembly/meshData.js` utilities facilitate mapping leaf-level geometry back to the assembly structure.

*   **`buildAssemblyLeafToNodePickMap(nodes)`**: Creates a lookup table mapping every leaf part ID to its parent assembly node ID [viewer/lib/assembly/meshData.js:165-183]().
*   **`representativeAssemblyLeafPartId(node)`**: Used to determine which specific mesh should represent a group or sub-assembly when a high-level occurrence is selected [viewer/lib/assembly/meshData.js:148-163]().

**Entity Mapping: Assembly to Selectors**
```mermaid
graph LR
    subgraph "Assembly Topology (topology.json)"
        ROOT["Assembly Root"] -- "children" --> NODE["Assembly Node (Occurrence)"]
        NODE -- "leafPartIds" --> LEAF["Leaf Part"]
    end

    subgraph "Selector Logic (runtime.js)"
        PICK["GPU Pick on Mesh"] -- "maps to" --> LEAF
        LEAF -- "lookup via buildAssemblyLeafToNodePickMap" --> NODE
        NODE -- "generates" --> REF["@cad[occurrence:node_id]"]
    end
```
Sources: [viewer/lib/assembly/meshData.js:148-183](), `viewer/lib/selectors/runtime.js`

## Integration with Workspace State

The `useCadWorkspaceSelectors` hook manages the active selection state within the UI. It consumes the output of the Selector Runtime and provides methods to update the current set of active CAD references.

### Persistence and Signatures
Selections and session state are persisted using signatures derived from asset hashes to ensure that selections remain valid even if the underlying geometry is regenerated, provided the topology remains stable.

*   **`entryUrdfAssetHash(entry)`**: Combines URDF, SRDF, and SDF hashes to create a unique signature for robot descriptions [packages/cadjs/src/lib/entryAssets.js:102-108]().
*   **`entryMeshAssetSignature(entry)`**: Returns the hash signature for the mesh data, handling assemblies and simple parts differently [packages/cadjs/src/lib/entryAssets.js:110-116]().

This state is then synchronized with the URL via `writeCadRefQueryParams` so that selections persist across page refreshes and can be shared with the LLM agent.

Sources: [packages/cadjs/src/lib/entryAssets.js:102-116](), [packages/cadjs/src/lib/entryAssets.test.js:89-104]()

---

# Page: DXF Parsing and Preview

# DXF Parsing and Preview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package.json)
- [skills/cad/scripts/packages/cadjs/bin/dxf-artifact.mjs](skills/cad/scripts/packages/cadjs/bin/dxf-artifact.mjs)
- [skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs](skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs)

</details>



The DXF parsing and preview system enables the CAD Explorer to visualize 2D vector data as 3D extruded geometry. This subsystem handles the ingestion of DXF files, semantic interpretation of layers (e.g., distinguishing between cuts and bends), and the generation of Three.js-compatible mesh data for real-time preview.

## DXF Parsing Architecture

The core of the DXF processing logic is responsible for converting raw DXF group codes into geometric primitives. The system uses a specialized artifact processor to handle large or complex DXF files efficiently.

### Supported Entity Types
The parser identifies and processes specific DXF entities to reconstruct the 2D profile:
*   **LINE**: Defined by start and end points.
*   **ARC**: Defined by center, radius, start angle, and end angle.
*   **CIRCLE**: Processed as a full 360-degree arc.
*   **LWPOLYLINE**: Light-weight polylines, which are decomposed into individual segments.

### Layer Semantics
The system uses layer naming conventions to assign manufacturing semantics to geometry:
*   **Cut Layers**: Typically represents the outer boundary or internal holes. These are used to form the base shape for extrusion.
*   **Bend Layers**: Lines on layers containing the string "bend" (case-insensitive) are treated as fold lines. These lines do not contribute to the outer boundary but define where the 3D preview should "fold" if bend settings are applied.

### DXF Generator Contract
While the viewer parses DXF for visualization, the generation of DXF files is handled by the `gen_dxf()` contract in Python sources. The `scripts/dxf` tool invokes these generators to produce `.dxf` sidecars.

**Sources:**
* `skills/cad/scripts/packages/cadjs/bin/dxf-artifact.mjs` [1-2]()
* `skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs` [1-2]()

---

## Natural Language to Code Entity Space: Parsing Pipeline

This diagram illustrates how raw DXF data structures are transformed into the internal representations used by the viewer, mapping user-facing concepts to specific code entities within the `cadjs` library.

```mermaid
graph TD
    subgraph "Natural Language / DXF File"
        A["DXF File (LINE, ARC, LWPOLYLINE)"]
        B["Layer Name: 'Cuts'"]
        C["Layer Name: 'Bends'"]
    end

    subgraph "Code Entity Space (cadjs/bin/)"
        D["dxf-artifact.mjs"]
        E["meshoptimizer (WASM)"]
        F["parseDxf() Logic"]
        G["DxfBendSettings"]
        H["writeGlb()"]
    end

    A --> D
    D --> F
    B --> F
    C --> F
    F --> E
    E --> H
    G -.-> D
```

**Sources:**
* `skills/cad-viewer/scripts/viewer/packages/cadjs/package.json` [27-33]()
* `skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs` [1-2]()

---

## 3D Preview Generation

The transformation of 2D paths into a 3D mesh simulates a physical part with thickness and optional mechanical bends. This process is optimized using `meshoptimizer` [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:30]().

### Extrusion Logic
1.  **Path Reconstruction**: The parser groups entities into closed loops or open paths.
2.  **Thickness Application**: The `thicknessMm` parameter defines the extrusion depth.
3.  **Mesh Construction**: A mesh is created by triangulating the faces and generating side-wall triangles for the extrusion. The system utilizes `three-mesh-bvh` for accelerated spatial queries [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:32]().

### Bend Simulation
The viewer supports simulating sheet metal bends via the `DxfBendSettings` structure.
*   **Angle**: `angleDeg` defines the fold angle, typically clamped between 0 and 180 degrees.
*   **Direction**: `direction` (up/down) determines the fold orientation.
*   **Implementation**: Bends are calculated by identifying "bend lines" from the DXF and applying transformations to the geometry during the artifact generation phase.

**Sources:**
* `skills/cad-viewer/scripts/viewer/packages/cadjs/package.json` [27-33]()
* `skills/cad/scripts/packages/cadjs/bin/dxf-artifact.mjs` [1-2]()

---

## UI Integration: DxfFileSheet

The `DxfFileSheet` component (integrated within the Workbench UI) provides the interface for interacting with DXF assets. It allows users to override the default parsing behavior and preview settings.

### Component Responsibilities
*   **Thickness Control**: Users can adjust the `thicknessMm` via the UI, which triggers a regeneration of the preview mesh.
*   **Bend Configuration**: For every line detected on a "bend" layer, the UI provides controls to set the `angleDeg` and `direction`.
*   **Persistence**: These overrides are stored in the viewer's session state to ensure visual consistency across reloads.

### Data Flow Diagram

```mermaid
graph LR
    subgraph "User Interface"
        UI["DxfFileSheet"]
        Input["Thickness / Bend Sliders"]
    end

    subgraph "State Management"
        FSS["Session State"]
        Store["Browser Storage"]
    end

    subgraph "Artifact Pipeline"
        DA["dxf-artifact.mjs"]
        MO["meshoptimizer"]
        GLB["GLB Preview"]
    end

    Input --> UI
    UI --> FSS
    FSS --> Store
    Store --> DA
    DA --> MO
    MO --> GLB
```

**Sources:**
* `skills/cad-viewer/scripts/viewer/packages/cadjs/package.json` [7-19, 30-32]()
* `skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs` [1-2]()

---

## Library Dependencies

The DXF parsing and rendering pipeline relies on several key libraries to perform geometry processing and optimization.

| Dependency | Purpose | File Reference |
| :--- | :--- | :--- |
| `three` | Core 3D engine for rendering the DXF preview. | [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:31]() |
| `meshoptimizer` | Provides WASM-based mesh simplification and optimization for the GLB preview. | [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:30]() |
| `three-mesh-bvh` | Enables fast raycasting and intersection testing for the extruded geometry. | [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:32]() |
| `implicitjs` | Used for integrating implicit geometry if the DXF is used as a base for SDFs. | [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:29]() |

**Sources:**
* `skills/cad-viewer/scripts/viewer/packages/cadjs/package.json` [27-33]()

---

# Page: Workbench Persistence

# Workbench Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package.json)

</details>



The Workbench Persistence system manages the serialization and restoration of the viewer's state across browser reloads and sessions. It employs a schema-driven normalization approach to ensure data integrity, splitting state between `localStorage` (for global preferences) and `sessionStorage` (for tab-specific and transient session data) [viewer/src/client/workbench/persistence.js:14-20]().

## State Schemas and Normalization

Persistence is governed by two primary schemas that define how the workbench state is structured and validated during read/write operations.

### GLOBAL_STATE_SCHEMA
This schema handles persistent user preferences stored in `localStorage`. It includes UI configuration such as sidebar widths and directory expansion states [viewer/src/client/workbench/persistence.js:338-348]().

| Property | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `expandedDirectoryIds` | `string[]` | `[]` | List of folder IDs open in the sidebar [viewer/src/client/workbench/persistence.js:340](). |
| `sidebarWidth` | `number` | `260` | Width of the navigation sidebar [viewer/src/client/workbench/persistence.js:25](). |
| `tabToolsWidth` | `number` | `260` | Width of the right-side tools panel [viewer/src/client/workbench/persistence.js:26](). |
| `urdfEntryAnimationEnabled`| `boolean`| `true` | Toggle for the URDF intro animation [viewer/src/client/workbench/persistence.js:347](). |

### TAB_STATE_SCHEMA
This schema defines the state for individual file tabs. It ensures that when a user returns to a specific file (e.g., a STEP part or DXF drawing), their camera view, selection, and annotations are preserved [viewer/src/client/workbench/persistence.js:255-274]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `key` | `string` | Unique identifier for the tab (usually the file path) [viewer/src/client/workbench/persistence.js:257](). |
| `perspective` | `PerspectiveSnapshot` | Camera position, target, and zoom levels [viewer/src/client/workbench/persistence.js:259](). |
| `selectedCadRefs` | `string[]` | List of currently selected `@cad[...]` tokens [viewer/src/client/workbench/persistence.js:261](). |
| `drawingStrokes` | `DrawingStroke[]` | User-drawn annotations and surface projections [viewer/src/client/workbench/persistence.js:265](). |
| `toolMode` | `TAB_TOOL_MODE` | Whether the tab is in `REFERENCES` or `DRAW` mode [viewer/src/client/workbench/persistence.js:149-152](). |

**Sources:** [viewer/src/client/workbench/persistence.js:25-26](), [viewer/src/client/workbench/persistence.js:255-348]()

## Persistence Data Flow

The system uses `readCadWorkspaceSessionState` and `writeCadWorkspaceSessionState` as the primary entry points for state synchronization.

### Persistence Bridge Diagram
```mermaid
graph TD
    subgraph "React Application Space"
        CW["CadWorkspace.jsx"]
        UTS["useTabState"]
    end

    subgraph "Code Entity Space (Persistence Layer)"
        RWS["readCadWorkspaceSessionState()"]
        WWS["writeCadWorkspaceSessionState()"]
        NS["normalizeFileSessionState()"]
        TSS["TAB_STATE_SCHEMA"]
        GSS["GLOBAL_STATE_SCHEMA"]
    end

    subgraph "Browser Storage"
        LS[("window.localStorage")]
        SS[("window.sessionStorage")]
    end

    CW -- "Initialization" --> RWS
    UTS -- "On State Change" --> WWS
    WWS -- "Validate" --> TSS
    WWS -- "Validate" --> GSS
    WWS -- "Persist" --> SS
    WWS -- "Persist" --> LS
    RWS -- "Retrieve" --> SS
    RWS -- "Retrieve" --> LS
    WWS -- "File Specific" --> NS
```
**Sources:** [viewer/src/client/workbench/persistence.js:424-516](), [viewer/src/client/workbench/fileSessionState.js:242-260]()

## DrawingStrokes Persistence

Annotations created via the `DrawingToolbar` are persisted within the `TAB_STATE_SCHEMA`. The system supports two types of strokes: freehand 2D strokes and surface-projected lines [viewer/src/client/workbench/persistence.js:223-236]().

### SurfaceLine Data Structure
When a user draws on a 3D model, the system captures a `SurfaceLine`. This allows annotations to "stick" to geometry even if the model is rotated or the camera moves [viewer/src/client/workbench/persistence.js:169-185]().

*   **`faceToken`**: Identifies the specific topological face the line is projected onto [viewer/src/client/workbench/persistence.js:177]().
*   **`startUv` / `endUv`**: The 2D coordinates on the face's UV map, ensuring the line stays anchored if the part's world position changes [viewer/src/client/workbench/persistence.js:182-183]().
*   **`normalizedSelector`**: The `@cad` selector associated with the surface [viewer/src/client/workbench/persistence.js:176]().

**Sources:** [viewer/src/client/workbench/persistence.js:169-185](), [viewer/src/client/workbench/persistence.js:223-236]()

## DXF Bend Override Pipeline

The viewer allows users to override bend parameters (angle and direction) for DXF files. These overrides are persisted separately to allow for quick iteration without modifying the underlying DXF source.

### DXF State Flow
```mermaid
graph LR
    subgraph "UI Layer"
        DFS["DxfFileSheet.jsx"]
    end

    subgraph "Logic Layer"
        NDB["normalizeDxfBendSettings()"]
        WFS["writeFileSessionState()"]
    end

    subgraph "Persistence"
        FSSK["fileSessionStorageKey()"]
        SS[("sessionStorage")]
    end

    DFS -- "Change Angle/Dir" --> NDB
    NDB -- "Sanitized Data" --> WFS
    WFS -- "Namespace: 'models'" --> FSSK
    FSSK --> SS
```

1.  **Normalization**: Values are passed through `normalizeDxfBendSettings` to ensure angles are between 0-180 degrees and directions are constrained to "up" or "down" [viewer/src/client/workbench/fileSessionState.js:223-240]().
2.  **Storage**: Overrides are stored in `sessionStorage` using a versioned key prefix `cad-explorer:file-session:v1` [viewer/src/client/workbench/fileSessionState.js:7-8]().
3.  **Application**: During DXF rendering, the `dxf` slice is read to apply `thicknessMm` and `bendSettings` [viewer/src/client/workbench/fileSessionState.js:242-251]().

**Sources:** [viewer/src/client/workbench/fileSessionState.js:7-8](), [viewer/src/client/workbench/fileSessionState.js:223-251]()

## Implementation Details

### Storage Split and Namespacing
*   **`localStorage`**: Used for `GLOBAL_STATE_SCHEMA` and `THEME_STORAGE_KEY`. This data survives browser restarts [viewer/src/client/workbench/persistence.js:15-17]().
*   **`sessionStorage`**: Used for `TAB_STATE_SCHEMA` and `FILE_SESSION_STORAGE_KEY_PREFIX`. This data is cleared when the tab is closed [viewer/src/client/workbench/fileSessionState.js:8]().
*   **Namespacing**: `fileSessionStorageKey` uses a namespace (defaulting to `__root__`) to isolate session states between different project contexts [viewer/src/client/workbench/fileSessionState.js:104-119]().

### The `resetPersistence` Parameter
The workbench supports a URL parameter `resetPersistence=1`. When detected, the system invokes `resetCadWorkspacePersistence()`, which clears all relevant keys from both `localStorage` and `sessionStorage` [viewer/src/client/workbench/persistence.js:547-561](). This is a critical recovery mechanism for corrupted state or schema migrations.

### Key Functions
*   `readCadWorkspaceSessionState()`: Aggregates data from multiple storage keys, applies defaults, and returns a unified state object [viewer/src/client/workbench/persistence.js:424-482]().
*   `writeCadWorkspaceSessionState(state)`: Decomposes the unified state object, normalizes values via schemas, and distributes them to the appropriate storage engines [viewer/src/client/workbench/persistence.js:484-516]().
*   `normalizeFileSessionState()`: Performs content-sensitive pruning. If a file's hash changes (e.g., the model was regenerated), it drops stale slices like `tab` (selections) and `stepModule` (parameters) while keeping user-centric slices like `theme` [viewer/src/client/workbench/fileSessionState.js:262-310]().

### Reusable CAD Library (`cadjs`)
The `cadjs` package provides shared rendering logic and implicit CAD loaders used by the viewer and other build tools [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:6-18](). It manages dependencies like `three`, `meshoptimizer`, and `implicitjs` to ensure consistent geometry handling across the persistence lifecycle [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:27-33]().

**Sources:** [viewer/src/client/workbench/persistence.js:424-561](), [viewer/src/client/workbench/fileSessionState.js:262-310](), [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:1-35]()

---

# Page: DXF Skill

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

# Page: DXF Generation Workflow

# DXF Generation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dxf/SKILL.md](skills/dxf/SKILL.md)
- [skills/dxf/references/generator-templates.md](skills/dxf/references/generator-templates.md)
- [skills/dxf/scripts/artifact/__init__.py](skills/dxf/scripts/artifact/__init__.py)
- [skills/dxf/scripts/artifact/__main__.py](skills/dxf/scripts/artifact/__main__.py)
- [skills/dxf/scripts/artifact/cli.py](skills/dxf/scripts/artifact/cli.py)
- [skills/dxf/scripts/gen/__init__.py](skills/dxf/scripts/gen/__init__.py)
- [skills/dxf/scripts/gen/__main__.py](skills/dxf/scripts/gen/__main__.py)
- [skills/dxf/scripts/gen/cli.py](skills/dxf/scripts/gen/cli.py)

</details>



The DXF Generation Workflow provides the infrastructure for creating, managing, and validating 2D technical drawings. It supports standalone drafting, flat-pattern projection from 3D CAD models, and the processing of imported DXF files into standardized drawing packages for the CAD Viewer.

## Overview

The DXF skill centers around a dedicated Python generator file convention (`<name>.dxf.py`) which implements a `gen_dxf()` interface [skills/dxf/SKILL.md:14-14](). Unlike standard CAD exports, DXF generation produces a **drawing package**—a content-addressed directory containing the exchange DXF and a 3D GLB preview for visual verification [skills/dxf/SKILL.md:16-23]().

### DXF Generation Logic Flow

The following diagram illustrates the flow from a natural language request to the generation of a validated DXF drawing package.

**Figure 1: Natural Language to DXF Code Entity Space**
```mermaid
graph TD
    User["User Requirement"] -- "NL Request" --> Agent["LLM Coding Agent"]
    Agent -- "Writes/Edits" --> Source[".dxf.py Generator"]
    
    subgraph "Code Entity Space (Python)"
        Source -- "Defines" --> gen_dxf["gen_dxf()"]
        gen_dxf -- "Uses" --> ezdxf["ezdxf Library"]
        gen_dxf -- "Returns" --> Doc["{'document': ezdxf.doc}"]
    end

    subgraph "CLI Entry Points"
        scripts_gen["scripts/gen CLI"] -- "Invokes" --> gen_dxf
        scripts_artifact["scripts/artifact CLI"] -- "Processes" --> Package
    end

    Doc -- "Validated by" --> drawing_checks["cadgen.drawing_checks"]
    drawing_checks -- "Produces" --> Package["__cadgen__ Drawing Package"]
    
    Package --> DXF["drawing.dxf"]
    Package --> GLB["preview.glb (3D Preview)"]
```
Sources: [skills/dxf/SKILL.md:14-23](), [skills/dxf/scripts/gen/cli.py:47-86](), [skills/dxf/scripts/artifact/cli.py:44-55]()

## The Three DXF Workflows

The system supports three primary workflows depending on the geometry source [skills/dxf/SKILL.md:31-31]().

| Workflow | Source Type | Implementation Detail |
| :--- | :--- | :--- |
| **Standalone Drafting** | Scratch | Builds an `ezdxf` document directly using parametric dimensions [skills/dxf/references/generator-templates.md:10-15](). |
| **STEP Projection** | Generated `.step.py` | Uses `cadgen.sources.load_source_module` to import geometry from a sibling 3D model [skills/dxf/SKILL.md:37-43](). |
| **Imported STEP** | `.step` / `.stp` | Reads binary STEP files via `build123d.import_step` and projects faces using `cadgen.flatten` [skills/dxf/references/generator-templates.md:76-86](). |

### Workflow Implementation Patterns
*   **Projection**: Uses `cadgen.flatten.planar_faces` to select geometry and `union_projected_faces` to generate 2D profiles [skills/dxf/references/generator-templates.md:107-115]().
*   **Freshness**: For STEP projections, the `.step.py` and its imports are recorded as freshness inputs; editing the 3D part automatically invalidates the DXF cache [skills/dxf/SKILL.md:49-50]().

Sources: [skills/dxf/SKILL.md:31-51](), [skills/dxf/references/generator-templates.md:1-121]()

## Layer Semantics and Validation

Layers in the DXF skill carry functional intent for manufacturing. Validation is enforced during generation to ensure compatibility with laser/plasma/waterjet cutting services [skills/dxf/SKILL.md:67-71]().

*   **`CUT`**: Must contain **closed** polylines or loops. Open contours on a CUT layer trigger validation errors [skills/dxf/SKILL.md:67-68]().
*   **`BEND`**: Used for fold lines. Layer names containing "bend" allow open geometry and are classified as bends by downstream tools [skills/dxf/SKILL.md:70-70](), [skills/dxf/references/generator-templates.md:125-127]().
*   **`ENGRAVE` / `REFERENCE`**: Used for markings or construction geometry; open geometry is permitted [skills/dxf/references/generator-templates.md:7-8]().

Sources: [skills/dxf/SKILL.md:67-71](), [skills/dxf/references/generator-templates.md:125-135]()

## CLI Tools and Interface

The skill provides two primary launchers: `scripts/gen` for generators and `scripts/artifact` for processing existing files [skills/dxf/SKILL.md:75-76]().

### `scripts/gen`
Used to run `gen_dxf()` Python generators.
*   `--write`: Exports a sibling `<name>.dxf` file for delivery [skills/dxf/scripts/gen/cli.py:67-70]().
*   `--force`: Rebuilds even if the source closure hasn't changed [skills/dxf/scripts/gen/cli.py:71-75]().
*   `--validate`: Runs drawing checks on existing files without generating [skills/dxf/scripts/gen/cli.py:77-80]().

### `scripts/artifact`
The bridge between raw files and the CAD Viewer. It is the only CLI that accepts an **imported** `.dxf` file [skills/dxf/scripts/artifact/cli.py:47-52]().
*   **Target**: Accepts `.dxf` or `.dxf.py` [skills/dxf/scripts/artifact/cli.py:17-22]().
*   **Output**: Produces the `__cadgen__` package required for the web viewer [skills/dxf/scripts/artifact/cli.py:48-49]().

Sources: [skills/dxf/scripts/gen/cli.py:47-86](), [skills/dxf/scripts/artifact/cli.py:44-55]()

## Artifact Layout

Generated artifacts are stored in a hidden directory structure to maintain a clean workspace while providing the Viewer with necessary metadata [skills/dxf/SKILL.md:16-23]().

```text
<model-folder>/__cadgen__/models/<name>.dxf.py/
  ├── drawing.json    # Metadata, provenance, and dxfHash for freshness
  ├── drawing.dxf     # The generated/exchange DXF artifact
  └── preview.glb     # 3D extrusion of the DXF for viewer rendering
```

### Determinism
To ensure `dxfHash` consistency for content-addressing, the CLI pins `PYTHONHASHSEED=0` before importing `ezdxf`. This prevents Python's object-section creation order from varying between runs [skills/dxf/scripts/gen/__main__.py:10-12]().

**Figure 2: Artifact Generation Pipeline**
```mermaid
graph LR
    subgraph "Input"
        PY[".dxf.py"]
        DXF_IN[".dxf (Imported)"]
    end

    subgraph "Generation (cadgen)"
        gen_dxf["gen_dxf()"]
        deterministic["PYTHONHASHSEED=0"]
    end

    subgraph "Artifact Package"
        JSON["drawing.json"]
        DXF_OUT["drawing.dxf"]
        GLB["preview.glb"]
    end

    PY --> deterministic --> gen_dxf
    DXF_IN --> deterministic
    gen_dxf --> DXF_OUT
    DXF_OUT --> GLB
    DXF_OUT --> JSON
```
Sources: [skills/dxf/SKILL.md:16-27](), [skills/dxf/scripts/gen/__main__.py:7-12](), [skills/dxf/scripts/artifact/cli.py:79-85]()

---

# Page: DXF Artifact Pipeline and GLB Preview

# DXF Artifact Pipeline and GLB Preview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bundle/lib/snapshot_runtime.sh](scripts/bundle/lib/snapshot_runtime.sh)
- [skills/cad/scripts/packages/cadjs/bin/dxf-artifact.mjs](skills/cad/scripts/packages/cadjs/bin/dxf-artifact.mjs)
- [skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs](skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs)
- [skills/dxf/scripts/snapshot/__init__.py](skills/dxf/scripts/snapshot/__init__.py)
- [skills/dxf/scripts/snapshot/__main__.py](skills/dxf/scripts/snapshot/__main__.py)
- [skills/dxf/scripts/snapshot/runtime/render.html](skills/dxf/scripts/snapshot/runtime/render.html)

</details>



The DXF artifact pipeline is responsible for transforming 2D vector drawings (DXF) into optimized 3D GLB previews. This enables the CAD Viewer to provide immediate spatial feedback—including 3D extrusions and bend simulations—without requiring a full CAD kernel round-trip. The pipeline is implemented as a high-performance Node.js child process that consumes raw DXF data and produces compressed glTF assets.

## Pipeline Architecture

The pipeline is orchestrated by `dxf-artifact.mjs`, a bundled standalone Node script. It operates within a "generation lock" context to ensure that multiple agents or processes do not corrupt the artifact directory during concurrent writes.

### Natural Language to Code Entity Space: Execution Flow

This diagram maps the high-level request for a 3D preview to the specific code entities in the `cadjs` package.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Generate 3D preview for bracket.dxf'"]
        B["'Optimize mesh for web performance'"]
        C["'Export to GLB with compression'"]
    end

    subgraph "Code Entity Space (dxf-artifact.mjs)"
        D["parseDxf()"]
        E["buildPreviewMesh()"]
        F["meshoptimizer (WASM)"]
        G["writeGlb()"]
    end

    A --> D
    D --> E
    B --> F
    E --> F
    C --> G
    F --> G
```

**Sources:** [skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs:1-10]()

---

## The parseDxf Pipeline

The parsing stage converts the ASCII or binary DXF format into an internal representation suitable for triangulation.

### 1. Group Codes and Sections
The parser scans the DXF file for specific sections (e.g., `HEADER`, `TABLES`, `ENTITIES`). It relies on "Group Codes" (integer keys) to identify properties like coordinates, layers, and entity types.

### 2. Supported Entity Types
The pipeline specifically targets entities relevant to manufacturing and sheet metal:
*   **LINE**: Simple start/end points.
*   **ARC / CIRCLE**: Converted to segmented polylines based on a resolution parameter.
*   **LWPOLYLINE**: Light-weight polylines, which are primary for closed-loop detection in "CUT" layers.

### 3. Layer Semantics
The pipeline assigns physical meaning to DXF layers:
*   **CUT**: Outer profiles and internal holes (used for 3D extrusion).
*   **BEND**: Lines indicating where material is folded; the pipeline uses these to segment the mesh and apply rotations.
*   **ENGRAVE / REFERENCE**: Visual markers that are mapped to textures or wireframes rather than solid geometry.

**Sources:** [viewer/lib/dxf/parser.js]() (Referenced logic), [skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs:1-10]()

---

## Optimization and Export

To ensure the CAD Viewer remains responsive, DXF-derived meshes undergo a multi-stage optimization layer.

### Meshoptimizer WASM Layer
The pipeline utilizes `meshoptimizer` compiled to WebAssembly to perform:
1.  **Simplification**: Reducing vertex counts on complex curves while maintaining visual fidelity.
2.  **Quantization**: Encoding vertex attributes (positions, normals) into smaller bit-depths.
3.  **Vertex Cache Optimization**: Reordering triangles to improve GPU rendering performance.

### GLB Export Features
The `writeGlb` function produces a binary `.glb` file using specific glTF extensions:
*   **KHR_mesh_quantization**: Allows using 16-bit or 8-bit integers for attributes instead of 32-bit floats.
*   **EXT_meshopt_compression**: Provides high-ratio compression for mesh data, which is decoded on-the-fly in the browser by the same `meshoptimizer` library.

### Communication and Locks
The pipeline communicates with the parent `cadgen` process via standard output (stdout) using a specific phase-reporting protocol:
1.  **Phase 1: LOCK**: Acquires a filesystem lock on the artifact directory.
2.  **Phase 2: PARSE**: Reports progress on DXF scanning.
3.  **Phase 3: OPTIMIZE**: Reports status of WASM-based mesh processing.
4.  **Phase 4: RESULT**: Final path to the generated `preview.glb` and metadata JSON.

---

## Snapshot Runtime Integration

The DXF skill uses the same artifact pipeline to generate headless snapshots for validation.

### System Mapping: Snapshot Generation

This diagram shows how the `snapshot_runtime` bridges the gap between the Python CLI and the Node.js rendering engine.

```mermaid
graph LR
    subgraph "Python Skill (Section 7.1)"
        P1["snapshot/__main__.py"]
        P2["cadgen.snapshot_cli"]
    end

    subgraph "Node Runtime (Section 7.2)"
        N1["render.html"]
        N2["snapshot-render.js"]
        N3["dxf-artifact.mjs"]
    end

    P1 -->|invokes| P2
    P2 -->|drives Playwright| N1
    N1 -->|loads| N2
    N2 -->|requests artifact| N3
    N3 -->|returns| GLB["preview.glb"]
```

**Sources:** [skills/dxf/scripts/snapshot/__main__.py:1-11](), [scripts/bundle/lib/snapshot_runtime.sh:1-10](), [skills/dxf/scripts/snapshot/runtime/render.html:1-21]()

### Key Files in the Pipeline
| File Path | Role |
| :--- | :--- |
| `dxf-artifact.mjs` | Primary CLI entrypoint for DXF to GLB conversion. |
| `render.html` | Headless browser container for snapshot rendering. |
| `snapshot_runtime.sh` | Shell utility for building the hermetic JS runtime. |
| `snapshot/__main__.py` | Python interface for triggering DXF snapshots. |

**Sources:** [skills/dxf/scripts/packages/cadjs/bin/dxf-artifact.mjs:1-10](), [skills/dxf/scripts/snapshot/__main__.py:26-35](), [scripts/bundle/lib/snapshot_runtime.sh:150-168]()

---

# Page: step.parts Catalog Skill

# step.parts Catalog Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/step-parts/SKILL.md](skills/step-parts/SKILL.md)
- [skills/step-parts/references/step-parts-api.md](skills/step-parts/references/step-parts-api.md)
- [skills/step-parts/scripts/download_step_part.py](skills/step-parts/scripts/download_step_part.py)

</details>



The `step-parts` skill provides the `text-to-cad` harness with the ability to discover, evaluate, and download standard hardware components from the [step.parts](https://www.step.parts) hosted catalog. This subsystem allows LLM agents to integrate real-world off-the-shelf parts—such as ISO/DIN fasteners, ball bearings, actuators, and electronic connectors—into generated CAD assemblies without needing to model them from scratch. [skills/step-parts/SKILL.md:1-10]()

### System Role and Architecture

The skill acts as a bridge between natural language hardware requests (e.g., "Find an M3 socket head screw 12mm long") and canonical STEP geometry. It utilizes a hosted REST API to perform fuzzy searches across metadata, standards, and physical attributes. [skills/step-parts/SKILL.md:12-14]()

**Code-to-Natural-Language Mapping**
The following diagram illustrates how high-level part requests are resolved through the code entities in the `step-parts` skill.

| User Request | Code Entity / API Logic | Result |
| :--- | :--- | :--- |
| "M3 screw" | `q` parameter in `search_parts` | Tokenized metadata search [skills/step-parts/scripts/download_step_part.py:88-89]() |
| "ISO 4762" | `standard` filter in `download_step_part.py` | Exact standard match [skills/step-parts/scripts/download_step_part.py:44-44]() |
| "Bearing" | `category` or `tag` facet | Filtered subset of parts [skills/step-parts/scripts/download_step_part.py:41-42]() |
| "Verify file" | `hashlib.sha256(data)` in `write_download` | Checksum integrity [skills/step-parts/scripts/download_step_part.py:143-145]() |

**Workflow Diagram**

```mermaid
graph TD
    subgraph "Agent / CLI Space"
        A["User/Agent Request"] --> B["download_step_part.py"]
        B --> C["argparse.Namespace"]
    end

    subgraph "Logic Space"
        C --> D["search_parts()"]
        C --> E["get_part() by ID"]
        D --> F["fetch_json()"]
        E --> F
    end

    subgraph "Remote API Space (api.step.parts)"
        F --> G["/v1/parts"]
        F --> H["/v1/parts/{id}"]
    end

    subgraph "Asset Acquisition"
        G --> I["stepUrl"]
        I --> J["request(stepUrl)"]
        J --> K["write_download()"]
        K --> L["SHA-256 Verification"]
    end

    L --> M[".step file in /tmp/step-parts"]
```
Sources: [skills/step-parts/scripts/download_step_part.py:23-46](), [skills/step-parts/scripts/download_step_part.py:83-112](), [skills/step-parts/SKILL.md:18-28]()

### Key Components

#### 1. Hosted REST API
The skill communicates with `https://api.step.parts` to retrieve enriched part records. These records include not only geometry links but also structured metadata such as `attributes` (e.g., `thread`, `lengthMm`, `bore1Mm`) and `standard` designations (e.g., `ISO 4762`). [skills/step-parts/references/step-parts-api.md:1-5]()

For details on endpoint schemas and search semantics, see [step.parts API Reference](#8.1).

#### 2. Python CLI Tool (`download_step_part.py`)
This is the primary interface used by coding agents. It handles the complexities of HTTP communication, URL encoding, and local file management. It supports:
*   **Fuzzy Search**: Passing a string query to the `/v1/parts` endpoint. [skills/step-parts/scripts/download_step_part.py:31-31]()
*   **Facet Filtering**: Narrowing results by `category`, `family`, `tag`, or `standard`. [skills/step-parts/scripts/download_step_part.py:41-44]()
*   **Integrity Checking**: Automatically calculating the SHA-256 hash of downloaded bytes and comparing it against the `sha256` field in the API response. [skills/step-parts/scripts/download_step_part.py:143-150]()

For details on CLI flags and usage examples, see [download_step_part CLI](#8.2).

### Data Flow and Provenance

When a part is downloaded, the system preserves its provenance by returning the `pageUrl` and `apiUrl` alongside the local file path. This ensures that the generated CAD model's bill of materials (BOM) can be traced back to a specific catalog entry. [skills/step-parts/scripts/download_step_part.py:151-162]()

| Field | Description | Source |
| :--- | :--- | :--- |
| `id` | Stable snake_case identifier (e.g., `iso4762_socket_head_cap_screw_m3x12`) | [skills/step-parts/scripts/download_step_part.py:121-121]() |
| `stepUrl` | Absolute URL to the STEP geometry | [skills/step-parts/references/step-parts-api.md:52-52]() |
| `sha256` | Checksum for download verification | [skills/step-parts/scripts/download_step_part.py:143-145]() |
| `attributes` | Family-specific facts (dimensions, materials) | [skills/step-parts/SKILL.md:69-70]() |

### CAD Viewer Handoff
After downloading a `.step` or `.stp` file, agents are instructed to hand the file path to the `$cad-viewer` skill. This ensures that the downloaded hardware is immediately visible to the user/agent in the 3D environment. [skills/step-parts/SKILL.md:29-32]()

### Sub-Pages

*   [step.parts API Reference](#8.1): Detailed documentation of the REST API, including machine endpoints like `/v1/catalog/schema` and the asset URL patterns for STEP and GLB files.
*   [download_step_part CLI](#8.2): Technical guide for the `download_step_part.py` script, covering search limits, output directory management, and overwrite policies.

Sources: [skills/step-parts/SKILL.md:33-52](), [skills/step-parts/references/step-parts-api.md:7-16](), [skills/step-parts/scripts/download_step_part.py:1-20]()

---

# Page: step.parts API Reference

# step.parts API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/step-parts/SKILL.md](skills/step-parts/SKILL.md)
- [skills/step-parts/agents/openai.yaml](skills/step-parts/agents/openai.yaml)
- [skills/step-parts/references/step-parts-api.md](skills/step-parts/references/step-parts-api.md)
- [skills/step-parts/scripts/download_step_part.py](skills/step-parts/scripts/download_step_part.py)

</details>



The `step.parts` API is a RESTful service designed to provide machine-readable access to a curated catalog of standard CAD components (fasteners, bearings, electronics, etc.). It serves as the primary data source for the `step-parts` skill, allowing LLM agents to search for, inspect, and download verified STEP files and their associated metadata.

## API Origins and Discovery

The API defaults to a hosted production origin, but supports environment-aware routing for assets like STEP files.

| Type | URL | Description |
| :--- | :--- | :--- |
| **API Origin** | `https://api.step.parts` | Canonical base for all REST endpoints. [skills/step-parts/references/step-parts-api.md:5-5]() |
| **Site Origin** | `https://www.step.parts` | Host for static HTML, documentation, and asset redirects. [skills/step-parts/references/step-parts-api.md:5-5]() |
| **Asset Origin** | Vercel Blob / GitHub LFS | Backing storage for GLB, PNG, and STEP binaries. [skills/step-parts/references/step-parts-api.md:5-5]() |

**Sources:** [skills/step-parts/references/step-parts-api.md:3-16](), [skills/step-parts/SKILL.md:12-14]()

## REST Endpoints

The API provides several endpoints for discovery, search, and detailed part inspection.

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/v1/parts` | GET | Search and filter the catalog. Returns paginated results and facets. [skills/step-parts/references/step-parts-api.md:12-12]() |
| `/v1/parts/{id}` | GET | Retrieve a single enriched part record by its stable ID. [skills/step-parts/references/step-parts-api.md:13-13]() |
| `/v1/catalog/schema` | GET | Provides JSON Schema for field semantics and family attribute definitions. [skills/step-parts/references/step-parts-api.md:14-14]() |
| `/v1/catalog/parts.index.json` | GET | A compact index for lightweight client-side discovery and lookups. [skills/step-parts/references/step-parts-api.md:15-15]() |
| `/v1/openapi.json` | GET | OpenAPI 3.1 specification for client generation. [skills/step-parts/references/step-parts-api.md:16-16]() |

**Sources:** [skills/step-parts/references/step-parts-api.md:7-16]()

## Search and Facet Semantics

The `/v1/parts` endpoint supports a combination of tokenized search and exact facet filtering.

### Query Parameters
*   **`q`**: Tokenized metadata search. Matches against ID, name, description, category, family, tags, aliases, standards, and attribute values. Every token must match (AND logic). [skills/step-parts/references/step-parts-api.md:20-20]()
*   **Facets (`tag`, `category`, `family`, `standard`)**: 
    *   Repeatable filters.
    *   Values within a single facet are **ORed**. [skills/step-parts/references/step-parts-api.md:21-21]()
    *   Different facet types are **ANDed** together. [skills/step-parts/references/step-parts-api.md:21-21]()
*   **`page` / `pageSize`**: Standard pagination. `pageSize` defaults to 100 (max 500). [skills/step-parts/references/step-parts-api.md:22-23]()

### Search Logic Flow
The following diagram illustrates how the `download_step_part.py` CLI interacts with the API search semantics.

**Part Search and Selection Logic**
```mermaid
graph TD
    subgraph "Client: download_step_part.py"
        A["parse_args()"] --> B{"Has --id?"}
        B -- "Yes" --> C["get_part(part_id)"]
        B -- "No" --> D["search_parts(query, facets)"]
    end

    subgraph "API: /v1/parts"
        D --> E["Tokenize 'q'"]
        E --> F["Apply AND(facets)"]
        F --> G["Apply OR(values in facet)"]
        G --> H["Return SearchResult"]
    end

    H --> I["selected_parts()"]
    C --> I
    I --> J["Return List[PartRecord]"]
    
    style A stroke-dasharray: 5 5
    style J stroke-width:2px
```
**Sources:** [skills/step-parts/scripts/download_step_part.py:83-112](), [skills/step-parts/references/step-parts-api.md:18-25]()

## Enriched Part Record Schema

Each part record returned by the API is "enriched" with absolute URLs and physical attributes.

### Core Fields
*   **`id`**: Stable `snake_case` identifier and asset filename base. [skills/step-parts/references/step-parts-api.md:48-48]()
*   **`attributes`**: A dictionary of family-specific facts (e.g., `thread`, `lengthMm`, `bore1Mm`, `material`). [skills/step-parts/references/step-parts-api.md:51-51]()
*   **`standard`**: Structured object containing `body`, `number`, and `designation`. [skills/step-parts/references/step-parts-api.md:50-50]()
*   **`sha256`**: The SHA-256 hash of the STEP file for integrity verification. [skills/step-parts/references/step-parts-api.md:53-53]()

### Asset URLs
The API provides absolute URLs for different representations of the part:
*   **`stepUrl`**: Canonical STEP file for CAD integration. [skills/step-parts/references/step-parts-api.md:52-52]()
*   **`glbUrl`**: GLB mesh for 3D viewer preview. [skills/step-parts/references/step-parts-api.md:52-52]()
*   **`pngUrl`**: 2D image preview. [skills/step-parts/references/step-parts-api.md:52-52]()

**Sources:** [skills/step-parts/references/step-parts-api.md:46-54](), [skills/step-parts/SKILL.md:57-62]()

## Asset Routing and Verification

Asset URLs follow specific patterns and require checksum verification upon download to ensure model integrity.

### URL Patterns
*   **STEP Files**: `/step/{id}.step`. In production, this redirects to commit-pinned GitHub LFS media. [skills/step-parts/references/step-parts-api.md:60-65]()
*   **Previews**: Served directly from Vercel Blob storage. [skills/step-parts/references/step-parts-api.md:61-61]()

### Download and Verification Pipeline
The `download_step_part.py` script implements the standard verification workflow.

**Data Flow: Asset Download & Verification**
```mermaid
sequenceDiagram
    participant CLI as "scripts/download_step_part.py"
    participant API as "api.step.parts"
    participant S3 as "Asset Host (LFS/Blob)"

    CLI->>API: GET /v1/parts?q=M3
    API-->>CLI: PartRecord { id, stepUrl, sha256 }
    CLI->>S3: GET stepUrl
    S3-->>CLI: Binary Data (bytes)
    Note over CLI: hashlib.sha256(data)
    CLI->>CLI: Compare actual vs expected sha256
    alt Checksum Match
        CLI->>CLI: write_bytes(path)
    else Mismatch
        CLI->>CLI: raise SystemExit(Checksum mismatch)
    end
```
**Sources:** [skills/step-parts/scripts/download_step_part.py:131-161](), [skills/step-parts/references/step-parts-api.md:67-75]()

## Implementation Details

### User-Agent Requirement
All requests to the API should include the `User-Agent: step-parts-skill/1.0` header. [skills/step-parts/scripts/download_step_part.py:20-20](), [skills/step-parts/scripts/download_step_part.py:64-64]()

### CLI Entry Points
The `download_step_part.py` script acts as the reference implementation for interacting with the API.
*   **`search_parts(args)`**: Constructs query parameters and fetches JSON from `/v1/parts`. [skills/step-parts/scripts/download_step_part.py:83-93]()
*   **`write_download(part, args)`**: Handles the HTTP request for the binary asset, writes to disk, and performs the `sha256` comparison. [skills/step-parts/scripts/download_step_part.py:131-161]()
*   **`filename_for(part)`**: Resolves the output filename, defaulting to `{id}.step` if the URL path is unresolvable. [skills/step-parts/scripts/download_step_part.py:114-122]()

**Sources:** [skills/step-parts/scripts/download_step_part.py:1-179]()

---

# Page: download_step_part CLI

# download_step_part CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/step-parts/SKILL.md](skills/step-parts/SKILL.md)
- [skills/step-parts/references/step-parts-api.md](skills/step-parts/references/step-parts-api.md)
- [skills/step-parts/scripts/download_step_part.py](skills/step-parts/scripts/download_step_part.py)

</details>



The `download_step_part.py` script is the primary command-line interface for interacting with the `step.parts` hosted catalog. It enables agents and users to search for standard hardware components (fasteners, bearings, connectors), inspect their metadata, and download canonical STEP files with automated checksum verification [skills/step-parts/SKILL.md:33-41]().

## Command-Line Arguments

The CLI is designed for both fuzzy search and deterministic retrieval using stable identifiers [skills/step-parts/scripts/download_step_part.py:23-46]().

### Positional Arguments
- `query`: A fuzzy search string (e.g., `"M3 socket head 12"`). Tokenized by the API to match metadata across names, descriptions, and attributes [skills/step-parts/scripts/download_step_part.py:31-31](), [skills/step-parts/references/step-parts-api.md:20-20]().

### Flag Options
| Flag | Type | Description |
| --- | --- | --- |
| `--id` | `string` | Fetch a specific part by its stable `snake_case` identifier instead of searching [skills/step-parts/scripts/download_step_part.py:32-32](). |
| `--download` | `bool` | Triggers the download of the STEP file for the selected part(s) [skills/step-parts/scripts/download_step_part.py:34-34](). |
| `--all` | `bool` | When combined with `--download`, downloads every result on the returned search page [skills/step-parts/scripts/download_step_part.py:35-35](). |
| `--out-dir` | `path` | Output directory. Defaults to the system active temporary directory [skills/step-parts/scripts/download_step_part.py:19-19](), [skills/step-parts/scripts/download_step_part.py:36-36](). |
| `--filename` | `string` | Override the default filename (only valid for single-part downloads) [skills/step-parts/scripts/download_step_part.py:37-37](). |
| `--overwrite` | `bool` | Forces overwrite if the target file already exists [skills/step-parts/scripts/download_step_part.py:38-38](). |
| `--origin` | `url` | Overrides the default API origin `https://api.step.parts` [skills/step-parts/scripts/download_step_part.py:18-18](), [skills/step-parts/scripts/download_step_part.py:33-33](). |
| `--limit` | `int` | Search page size (API max 500). Defaults to 10 [skills/step-parts/scripts/download_step_part.py:39-39](). |
| `--timeout` | `float` | HTTP timeout in seconds. Defaults to 30.0 [skills/step-parts/scripts/download_step_part.py:45-45](). |

### Filter Flags
These repeatable flags allow narrowing searches within specific facets. Values within one facet are ORed, while different facets are ANDed together [skills/step-parts/references/step-parts-api.md:21-21](), [skills/step-parts/scripts/download_step_part.py:41-44]():
- `--tag`: Filter by part tags.
- `--category`: Filter by broad category (e.g., `fastener`).
- `--family`: Filter by part family (e.g., `socket-head-cap-screw`).
- `--standard`: Filter by engineering standard (e.g., `ISO 4762`).

**Sources:**
- [skills/step-parts/scripts/download_step_part.py:18-46]()
- [skills/step-parts/SKILL.md:33-51]()
- [skills/step-parts/references/step-parts-api.md:20-23]()

## Implementation Details

### Data Flow and URL Construction
The script communicates with the `step.parts` REST API using Python's built-in `urllib` module. It enforces a specific `User-Agent` header (`step-parts-skill/1.0`) for all requests to the origin [skills/step-parts/scripts/download_step_part.py:20-20](), [skills/step-parts/scripts/download_step_part.py:63-64]().

#### CLI Execution Logic
Title: CLI Execution Flow
```mermaid
graph TD
    Start["main()"] --> Args["parse_args()"]
    Args --> Branch{"args.part_id?"}
    Branch -- "Yes" --> GetPart["get_part()"]
    Branch -- "No" --> Search["search_parts()"]
    GetPart --> Select["selected_parts()"]
    Search --> Select
    Select --> Download{"args.download?"}
    Download -- "No" --> PrintJSON["Print Compact JSON Metadata"]
    Download -- "Yes" --> Write["write_download()"]
    Write --> Checksum["Verify SHA-256"]
    Checksum --> Final["Print Download Result JSON"]
```
**Sources:**
- [skills/step-parts/scripts/download_step_part.py:179-195]()
- [skills/step-parts/scripts/download_step_part.py:101-111]()

### Filename Resolution Logic
The `filename_for` function resolves the local filename for a downloaded part using the following priority:
1. The `--filename` argument (if provided and `allow_requested` is true) [skills/step-parts/scripts/download_step_part.py:115-116]().
2. The filename extracted from the `stepUrl` path returned by the API record [skills/step-parts/scripts/download_step_part.py:117-120]().
3. A fallback to `{id}.step` if the URL path is empty or cannot be parsed [skills/step-parts/scripts/download_step_part.py:121-121]().

### SHA-256 Checksum Verification
To ensure data integrity, the script performs a mandatory checksum check in `write_download()`:
- It computes the `hashlib.sha256` of the downloaded bytes [skills/step-parts/scripts/download_step_part.py:143-143]().
- It compares this against the `sha256` field provided in the API's part record [skills/step-parts/scripts/download_step_part.py:144-144]().
- If the record contains a checksum and it does not match the actual file hash, the script raises `SystemExit` with a mismatch error [skills/step-parts/scripts/download_step_part.py:145-149]().

**Sources:**
- [skills/step-parts/scripts/download_step_part.py:114-121]()
- [skills/step-parts/scripts/download_step_part.py:131-161]()
- [skills/step-parts/references/step-parts-api.md:67-75]()

## Code Entity Mapping

This diagram bridges the Natural Language CLI interface to the internal Code Entity Space.

Title: CLI to Function Mapping
```mermaid
graph LR
    subgraph "Natural Language / CLI Space"
        Q["query positional"]
        ID["--id flag"]
        DL["--download flag"]
        FLT["--tag / --family filters"]
    end

    subgraph "Code Entity Space (download_step_part.py)"
        S_FUNC["search_parts()"]
        G_FUNC["get_part()"]
        W_FUNC["write_download()"]
        B_URL["build_url()"]
        REQ["request()"]
    end

    Q --> S_FUNC
    FLT --> S_FUNC
    ID --> G_FUNC
    DL --> W_FUNC
    S_FUNC --> B_URL
    G_FUNC --> B_URL
    W_FUNC --> REQ
    B_URL --> REQ
```

**Sources:**
- [skills/step-parts/scripts/download_step_part.py:56-61]()
- [skills/step-parts/scripts/download_step_part.py:63-73]()
- [skills/step-parts/scripts/download_step_part.py:83-93]()
- [skills/step-parts/scripts/download_step_part.py:96-98]()
- [skills/step-parts/scripts/download_step_part.py:131-141]()

## Usage Examples

### Search for a bearing
```bash
python skills/step-parts/scripts/download_step_part.py "bearing 608zz" --limit 5
```
This invokes `search_parts()` with a `pageSize` of 5 and prints the matched records to stdout [skills/step-parts/scripts/download_step_part.py:83-93]().

### Download a specific part by ID
```bash
python skills/step-parts/scripts/download_step_part.py --id iso4762_socket_head_cap_screw_m3x12 --download
```
This bypasses search, fetches the specific record via `get_part()`, and saves the file to the default temp directory after verifying the SHA-256 hash [skills/step-parts/scripts/download_step_part.py:96-98](), [skills/step-parts/scripts/download_step_part.py:131-161]().

### Bulk Download
```bash
python skills/step-parts/scripts/download_step_part.py "M3 socket head" --download --all --out-dir ./parts
```
This downloads every part returned on the first page of the search results into the `./parts` directory [skills/step-parts/scripts/download_step_part.py:109-111]().

**Sources:**
- [skills/step-parts/SKILL.md:35-41]()
- [skills/step-parts/scripts/download_step_part.py:179-210]()

---

# Page: SendCutSend Skill

# SendCutSend Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/sendcutsend/SKILL.md](skills/sendcutsend/SKILL.md)

</details>



The `sendcutsend` skill serves as a manufacturing preflight and validation subsystem within the `text-to-cad` harness. Its primary role is to audit DXF and STEP files against the live ordering rules, material catalogs, and engineering specifications provided by [SendCutSend.com](https://sendcutsend.com). 

This skill acts as a bridge between raw CAD geometry and real-world manufacturing constraints, ensuring that parts generated by agents are ready for production. It uses a conservative, evidence-backed reporting policy to identify risks such as insufficient flange lengths, illegal hole sizes, or unsupported secondary services [skills/sendcutsend/SKILL.md:12-14]().

### Core Role and Responsibility

| Feature | Description |
| --- | --- |
| **Preflight Reporting** | Generates structured validation reports using the `report-template.md` [skills/sendcutsend/references/report-template.md:1-5](). |
| **Source Management** | Fetches and caches live JSON/Markdown data from SendCutSend's production servers [skills/sendcutsend/SKILL.md:26-28](). |
| **Geometry Audit** | Uses `build123d` and `ezdxf` to measure physical facts (units, bounds, hole diameters) [skills/sendcutsend/SKILL.md:16-18](). |
| **Service Validation** | Cross-references geometry facts against SKU-specific engineering limits (e.g., `min_flange_length`) [skills/sendcutsend/SKILL.md:60-61](). |

Sources: [skills/sendcutsend/SKILL.md:1-18](), [skills/sendcutsend/references/report-template.md:1-10]()

---

## System Architecture

The SendCutSend skill operates by transforming "Natural Language Space" (order intent) into "Code Entity Space" (measured geometry facts and JSON lookups).

### Logic Flow: Intent to Verdict
The diagram below illustrates how the system processes a user's request to validate a part for manufacturing.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Intent["User Intent: 'Check if this 5052 Alum part can be bent'"]
    end

    subgraph "CodeEntitySpace"
        DL["scripts/download_sources.py"]
        CAT["sendcutsend-catalog.json"]
        SPEC["sendcutsend-specs.json"]
        
        subgraph "InspectionEngine"
            B123["build123d.import_step"]
            EZD["ezdxf.readfile"]
        end

        REP["report-template.md"]
    end

    Intent --> DL
    DL --> CAT
    DL --> SPEC
    
    Intent --> B123
    Intent --> EZD
    
    CAT --> REP
    SPEC --> REP
    B123 --> REP
    EZD --> REP
    
    REP --> Verdict["Final Preflight Report"]
```
Sources: [skills/sendcutsend/SKILL.md:12-32](), [skills/sendcutsend/references/report-template.md:26-33]()

---

## Source Refresh Workflow

To ensure validation is performed against current pricing and capability data, the skill utilizes a source downloader that maintains fresh evidence feeds.

1.  **`scripts/download_sources.py`**: This script fetches the three primary evidence feeds from official URLs [skills/sendcutsend/SKILL.md:26-28]():
    *   `sendcutsend-ordering-guide.md`: Plain-language workflow and general rules [skills/sendcutsend/SKILL.md:47-47]().
    *   `sendcutsend-catalog.json`: Orderability data including stock, SKUs, and available services [skills/sendcutsend/SKILL.md:45-45]().
    *   `sendcutsend-specs.json`: Engineering values such as tolerances, bend radii, and hardware specs [skills/sendcutsend/SKILL.md:46-46]().
2.  **Evidence Normalization**: The skill parses numeric strings, `N/A` values, and mixed types defensively to avoid incorrect pass/fail verdicts [skills/sendcutsend/SKILL.md:37-37]().

For details on the data structure and how it is used, see [SendCutSend Service Checks](#9.2).

Sources: [skills/sendcutsend/SKILL.md:26-47]()

---

## Preflight Report Structure

The skill produces a standardized Markdown report. This report is designed to be "evidence-backed," meaning every failure or pass must cite a specific line in the ordering guide or a specific key in the specs JSON [skills/sendcutsend/SKILL.md:53-56]().

### Report Sections
*   **Context**: File paths, assumed services (e.g., "DXF laser sheet cutting"), and material intent [skills/sendcutsend/references/report-template.md:30-38]().
*   **Geometry Facts**: Raw measurements from `build123d` or `ezdxf` (e.g., "Bounding Box: 100x50mm") [skills/sendcutsend/references/report-template.md:44-50]().
*   **Findings Table**: A row-by-row comparison of a "Check" (e.g., `min_hole_size`) against "Evidence" (measured fact) and "Rule Source" (JSON path) [skills/sendcutsend/references/report-template.md:65-75]().
*   **Verdict**: One of three states: `Ready to upload`, `Needs edits`, or `Insufficient context` [skills/sendcutsend/references/report-template.md:26-28]().

For details on how these reports are generated and the geometry inspection logic, see [Preflight Report Workflow](#9.1).

Sources: [skills/sendcutsend/references/report-template.md:1-75]()

---

## Geometry Inspection Pipeline

The skill avoids raw text parsing of CAD files. Instead, it leverages the same kernels used by the CAD skill to extract ground-truth facts [skills/sendcutsend/SKILL.md:16-18]().

### Inspection Mapping

| Input Format | Primary Tool | Key Measurements |
| --- | --- | --- |
| **DXF** | `ezdxf` | `$INSUNITS`, layers, bend-to-cut distances, open contours [skills/sendcutsend/SKILL.md:39-39](). |
| **STEP/STP** | `build123d` | Solid/surface validity, sheet thickness, cylindrical bend radii [skills/sendcutsend/SKILL.md:40-40](). |

### Integration with Viewer
After completing SendCutSend work that modifies an upload candidate, the skill must hand the file path to `$cad-viewer` for visual confirmation [skills/sendcutsend/SKILL.md:22-22]().

```mermaid
graph LR
    subgraph "GeometryLogic"
        STEP["STEP File"] --> B123["build123d.import_step"]
        DXF["DXF File"] --> EZD["ezdxf.readfile"]
    end

    subgraph "FeedbackLoop"
        B123 --> SNAP["$cad-viewer Handoff"]
        EZD --> SNAP
        SNAP --> Report["Preflight Report"]
    end
```

Sources: [skills/sendcutsend/SKILL.md:16-22](), [skills/sendcutsend/SKILL.md:39-40]()

---

## Child Pages

*   **[Preflight Report Workflow](#9.1)**: Deep dive into the `download_sources.py` workflow, the use of `build123d` for physical measurement, and the conservative reporting policy.
*   **[SendCutSend Service Checks](#9.2)**: Technical details on interpreting `catalog.json` and `specs.json`, and the specific validation rules for secondary operations like tapping, bending, and hardware insertion.

---

# Page: Preflight Report Workflow

# Preflight Report Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/sendcutsend/SKILL.md](skills/sendcutsend/SKILL.md)

</details>



The **Preflight Report Workflow** is a specialized subsystem within the `sendcutsend` skill designed to provide automated, evidence-backed manufacturing readiness reviews for DXF and STEP files intended for [SendCutSend.com](https://SendCutSend.com). It bridges the gap between raw CAD geometry and the specific manufacturing constraints (tolerances, material availability, service-specific rules) defined by the vendor.

## Workflow Overview

The workflow operates on a "conservative evidence-backed" policy [skills/sendcutsend/SKILL.md:12-14](). It avoids making assumptions when data is missing, instead reporting limitations or requesting user clarification. The system treats vendor data as evidence feeds rather than stable APIs, ensuring that missing or conflicting source data does not result in a false pass or fail [skills/sendcutsend/SKILL.md:14-14]().

### Data Flow Diagram
The following diagram illustrates how natural language intent and CAD geometry are transformed into a structured validation report.

"SendCutSend Preflight Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Order Intent (Material, SKU, Process)"]
    end

    subgraph "Code Entity Space (skills/sendcutsend)"
        DS["python scripts/download_sources.py"]
        ReportTemplate["references/report-template.md"]
        
        subgraph "Geometry Inspection (build123d)"
            ImportStep["build123d.import_step"]
            EzDxf["build123d.ezdxf"]
        end

        subgraph "Source Data (references/generated/)"
            Catalog["sendcutsend-catalog.json"]
            Specs["sendcutsend-specs.json"]
            Guide["sendcutsend-ordering-guide.md"]
        end
    end

    UserIntent --> ReportTemplate
    DS --> Catalog
    DS --> Specs
    DS --> Guide
    
    Catalog --> Comparison["Comparison Logic"]
    Specs --> Comparison
    Guide --> Comparison
    
    ImportStep --> Comparison
    EzDxf --> Comparison
    
    Comparison --> FinalReport["Final Validation Report"]
```
Sources: [skills/sendcutsend/SKILL.md:14-14](), [skills/sendcutsend/SKILL.md:24-28](), [skills/sendcutsend/SKILL.md:32-41]()

## Source Refresh

Before any review is conducted, the system synchronizes with the latest vendor data using `scripts/download_sources.py` [skills/sendcutsend/SKILL.md:26-28](). This script populates the reference directory with three primary evidence feeds:

| Source File | Content Type | Primary Use Case |
| :--- | :--- | :--- |
| `sendcutsend-catalog.json` | Orderability Data | Stock status, cutting processes, size limits, and available finishes [skills/sendcutsend/SKILL.md:45-45](). |
| `sendcutsend-specs.json` | Engineering Values | Tolerances, min hole sizes, bending radii, and tapping specs [skills/sendcutsend/SKILL.md:46-46](). |
| `sendcutsend-ordering-guide.md` | Plain-language Rules | General file-format rules and workflow instructions [skills/sendcutsend/SKILL.md:47-47](). |

The system uses these sources defensively, normalizing numeric strings and mixed types into explicit notes rather than relying on strict schema adherence [skills/sendcutsend/SKILL.md:37-37]().

Sources: [skills/sendcutsend/SKILL.md:26-28](), [skills/sendcutsend/SKILL.md:37-37](), [skills/sendcutsend/SKILL.md:42-47]()

## Geometry Inspection Logic

The workflow utilizes the `build123d` kernel for all geometric measurements. Raw text parsing of DXF or STEP files is strictly prohibited to ensure accuracy [skills/sendcutsend/SKILL.md:18-18]().

### Inspection Tools and Entities
"Geometry Inspection Entity Mapping"
```mermaid
graph LR
    subgraph "Code Entities"
        B123["build123d"]
        CAD["$cad skill"]
        VIEWER["$cad-viewer skill"]
    end

    subgraph "Geometry Facts"
        STEP["STEP/STP: Solid/Surface, BBox, Bend Radii"]
        DXF["DXF: Units ($INSUNITS), Layers, Flange Depths"]
    end

    CAD --> B123
    B123 -->|import_step| STEP
    B123 -->|ezdxf| DXF
    STEP --> VIEWER
    DXF --> VIEWER
```
Sources: [skills/sendcutsend/SKILL.md:18-18](), [skills/sendcutsend/SKILL.md:22-22](), [skills/sendcutsend/SKILL.md:38-41]()

### Key Inspection Requirements:
*   **DXF Units:** The system inspects `$INSUNITS`, header extents, and measured bounds. If units are not explicitly `1` (inches) or `4` (mm), a unit/scale error is reported and material-specific checks are deferred [skills/sendcutsend/SKILL.md:59-59]().
*   **Bend Validation:** For 2D files with bend lines, the system measures the "local flange depth" at every sample point along the bend, including notches and cutouts [skills/sendcutsend/SKILL.md:60-60](). It compares these against `bending_specs.min_flange_length_before_bend` and `bending_specs.min_flange_length_after_bend` [skills/sendcutsend/SKILL.md:60-60]().
*   **STEP Analysis:** Measures parseability, bounding boxes, and extracts cylindrical bend-face radii to verify compatibility with bending services [skills/sendcutsend/SKILL.md:40-40]().

Sources: [skills/sendcutsend/SKILL.md:39-41](), [skills/sendcutsend/SKILL.md:59-61]()

## The Validation Report

The final output is a structured report that prioritizes explicit comparisons between measured file facts and cited source requirements [skills/sendcutsend/SKILL.md:51-56]().

### Comparison Policy
The workflow enforces a strict evidence-pairing policy [skills/sendcutsend/SKILL.md:51-58]():
1.  **Trustworthy Pairs:** Compare only when both the source requirement and measured file fact are available and trustworthy [skills/sendcutsend/SKILL.md:56-56]().
2.  **Citations:** Every check must cite the source field path or guide section and the measured file fact [skills/sendcutsend/SKILL.md:54-55]().
3.  **Conservative Errors:** Treat every measured upload risk or requirement violation as an error; do not infer alternate classifications [skills/sendcutsend/SKILL.md:58-58]().
4.  **Separation of Concerns:** Keep findings separate by physical cause (e.g., distinguishing between a generic flange failure and a bend line crossing a cutout) [skills/sendcutsend/SKILL.md:61-61]().

### CAD Viewer Handoff
After any modification or final review of an upload candidate, the workflow must hand the file path to the `$cad-viewer` skill to provide visual confirmation to the user [skills/sendcutsend/SKILL.md:22-22]().

Sources: [skills/sendcutsend/SKILL.md:22-22](), [skills/sendcutsend/SKILL.md:51-61]()

---

# Page: SendCutSend Service Checks

# SendCutSend Service Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/sendcutsend/SKILL.md](skills/sendcutsend/SKILL.md)

</details>



The SendCutSend skill provides automated preflight validation for DXF and STEP files intended for manufacturing. This system implements a conservative, evidence-backed reporting engine that validates geometry against live manufacturing specifications. It bridges the gap between raw CAD geometry and the physical constraints of laser cutting, CNC routing, bending, and finishing services.

## Overview and Data Flow

The service check pipeline operates by fetching official manufacturing data, inspecting the geometry using specialized Python scripts, and performing a comparison between measured facts and service-specific rules.

### Service Check Pipeline
The following diagram illustrates the data flow from SendCutSend's official sources to the final preflight report.

**Data Flow: Source to Report**
```mermaid
graph TD
    subgraph "External Sources"
        A["SendCutSend API/CDN"]
    end

    subgraph "Source Refresh (scripts/download_sources.py)"
        B["sendcutsend-catalog.json"]
        C["sendcutsend-specs.json"]
        D["sendcutsend-ordering-guide.md"]
    end

    subgraph "Geometry Inspection (Python/build123d)"
        E["DXF/STEP Upload Candidate"]
        F["build123d.import_step"]
        G["build123d.ezdxf"]
        H["Measured Geometry Facts"]
    end

    subgraph "Comparison Engine"
        I["Service-Specific Validation Rules"]
        J["Preflight Report Template"]
    end

    A -- "download_sources.py" --> B & C & D
    E -- "Inspection Scripts" --> F & G
    F & G --> H
    B & C & D & H --> I
    I --> J
    J --> K["Final Preflight Report"]
```
Sources: [skills/sendcutsend/SKILL.md:18-32](), [skills/sendcutsend/SKILL.md:41-45]()

## Source Data Interpretation

The system relies on three primary files generated by `scripts/download_sources.py`. These files must be refreshed frequently to ensure validation against current manufacturing capabilities [skills/sendcutsend/SKILL.md:26-28]().

| Source File | Role in Service Checks | Key Data Fields |
| :--- | :--- | :--- |
| `sendcutsend-catalog.json` | Orderability and Stock | `stock`, `cutting_process`, `available_services`, `size_limits`, `hardware`, `finishes` |
| `sendcutsend-specs.json` | Engineering Tolerances | `min_hole_size`, `min_flange_length`, `tapping_specs`, `countersink_specs`, `bend_radii` |
| `sendcutsend-ordering-guide.md` | General Rules | File format rules, layer naming conventions, general workflow |

### SKU-Based Joins
The `SKU` is the only authoritative key used to join the catalog and specifications [skills/sendcutsend/SKILL.md:43-43](). If a user provides only material and thickness, the system performs a defensive lookup to find a unique matching SKU before proceeding with specific engineering checks [skills/sendcutsend/SKILL.md:44-44](). If multiple candidates exist, the system lists them with `photo_url` and `learn_more_url` from the specs JSON to allow user selection [skills/sendcutsend/SKILL.md:36-36]().

Sources: [skills/sendcutsend/SKILL.md:20-32](), [skills/sendcutsend/SKILL.md:36-36](), [skills/sendcutsend/SKILL.md:42-48]()

## Service-Specific Validation Rules

### 1. Laser and Waterjet Cutting
Validation focuses on the 2D profile and material-specific constraints defined in the `cutting_specs` block.

*   **Hole Size:** Comparison of measured internal diameters against `min_hole_size`.
*   **Bridge/Web Width:** Measurement of the minimum distance between any two cut paths.
*   **Degenerate Geometry:** Detection of zero-area contours, open paths, or duplicate geometry [skills/sendcutsend/SKILL.md:39-39]().

### 2. Bending and Sheet Metal
Bending checks require local geometry analysis along bend lines.

*   **Flange Depth:** For 2D DXF files, the system measures the nearest cut edge on both sides of every bend line [skills/sendcutsend/SKILL.md:60-60](). It compares the minimum local flange depth to `bending_specs.min_flange_length_before_bend` and `bending_specs.min_flange_length_after_bend`.
*   **Bend Contact:** The system checks for insufficient bend contact/support from nearby free edges or cutouts [skills/sendcutsend/SKILL.md:61-61]().
*   **Bend Radii:** For STEP files, the system extracts cylindrical face radii and compares them to the available tooling for the selected SKU [skills/sendcutsend/SKILL.md:40-40]().
*   **Feature-to-Bend:** Detection of holes or cutouts too close to the bend's deformation zone.

### 3. Secondary Services
*   **Tapping & Countersinking:** Validates hole diameters against the `tapping_specs` and `countersink_specs` for the specific material and thickness [skills/sendcutsend/SKILL.md:46-46]().
*   **Hardware Insertion:** Checks if the geometry contains the correct hole sizes for requested hardware SKUs as defined in the catalog JSON [skills/sendcutsend/SKILL.md:45-45]().

Sources: [skills/sendcutsend/SKILL.md:39-41](), [skills/sendcutsend/SKILL.md:60-61](), [skills/sendcutsend/references/report-template.md:22-24]()

## Implementation: Geometry Inspection

The system uses `build123d` and `ezdxf` to extract "Geometry Facts" without making pass/fail judgments within the script itself [skills/sendcutsend/SKILL.md:41-41]().

**Mapping: Logic to Code Entities**
```mermaid
classDiagram
    class GeometryInspector {
        +import_step(path)
        +ezdxf_read(path)
    }
    class DxfFacts {
        +units: INSUNITS
        +bounds: Extents
        +layers: List[str]
        +entities: List[Entity]
        +measure_flange_depth(bend_line)
        +detect_degenerate_contours()
    }
    class StepFacts {
        +volume: float
        +surface_area: float
        +bend_radii: List[float]
        +thickness: float
        +bounding_box: BoundingBox
    }
    class ReportGenerator {
        +compare_to_spec(fact, spec)
        +format_verdict()
    }

    GeometryInspector ..> DxfFacts : "Extracts"
    GeometryInspector ..> StepFacts : "Extracts"
    DxfFacts --o ReportGenerator
    StepFacts --o ReportGenerator
```

### DXF Unit Handling
Unit validation is a critical pre-requisite. The system inspects `$INSUNITS` in the DXF header. If the code is not `1` (inches) or `4` (mm), the check reports a unit/scale error [skills/sendcutsend/SKILL.md:59-59](). The system is prohibited from silently rescaling geometry or using uncertain scales to issue material-specific pass/fail checks.

Sources: [skills/sendcutsend/SKILL.md:18-18](), [skills/sendcutsend/SKILL.md:39-41](), [skills/sendcutsend/SKILL.md:59-59]()

## Reporting and Verdicts

The output is a structured preflight report based on `references/report-template.md`.

### Verdict Policy
The system follows a conservative "Ready to upload" policy:
1.  **Ready:** Every required check has sufficient context, source evidence, and passes.
2.  **Needs Edits:** Any check is marked `❌ fail`. This includes measured upload risks, manufacturability issues, or cited requirement violations [skills/sendcutsend/SKILL.md:58-58]().
3.  **Insufficient Context:** Missing order intent (e.g., unknown material or process) that prevents definitive validation [skills/sendcutsend/SKILL.md:36-36]().

### Evidence Requirements
Every finding must cite its source.
*   **JSON Source:** Link to the CDN URL and provide the field path (e.g., `materials[sku=ALU-063].cutting_specs.min_hole_size`).
*   **Manual Inspection:** If no external rule applies, the source is cited as `Direct file inspection` [skills/sendcutsend/SKILL.md:14-14]().

### CAD Viewer Handoff
After completing a preflight check that involves a valid DXF or STEP file, the skill must hand the file path to the `$cad-viewer` skill to provide visual feedback to the user [skills/sendcutsend/SKILL.md:22-22]().

Sources: [skills/sendcutsend/SKILL.md:14-14](), [skills/sendcutsend/SKILL.md:22-22](), [skills/sendcutsend/SKILL.md:36-36](), [skills/sendcutsend/SKILL.md:58-58](), [skills/sendcutsend/references/report-template.md:27-43]()

---

# Page: G-code and Bambu Labs Skills

# G-code and Bambu Labs Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/bambu-labs/SKILL.md](skills/bambu-labs/SKILL.md)
- [skills/bambu-labs/scripts/bambu_lan_print.py](skills/bambu-labs/scripts/bambu_lan_print.py)
- [skills/gcode/SKILL.md](skills/gcode/SKILL.md)
- [skills/gcode/references/slicer-backends.md](skills/gcode/references/slicer-backends.md)
- [skills/gcode/scripts/gcode_tool.py](skills/gcode/scripts/gcode_tool.py)

</details>



The `gcode` and `bambu-labs` subsystems provide a complete two-stage manufacturing pipeline for Fused Deposition Modeling (FDM) 3D printing. The `gcode` skill handles the geometry-to-toolpath conversion (slicing) using industry-standard engines, while the `bambu-labs` skill manages the secure delivery and execution of those toolpaths on physical hardware over a local area network (LAN).

### Manufacturing Pipeline Overview

The workflow begins with a validated 3D mesh and concludes with a physical print. This pipeline is designed with "safety-first" defaults, requiring explicit confirmation and execution flags before any physical action occurs.

#### Pipeline Flow
1.  **Mesh Preparation**: Confirm the input is a supported mesh format (STL/OBJ/3MF/PLY/GLB/GLTF) [skills/gcode/SKILL.md:16-16](). Non-mesh CAD files (STEP) must be exported to STL via the CAD skill first [skills/gcode/SKILL.md:123-123]().
2.  **Slicing (`gcode` skill)**: Generate printer-agnostic `.gcode` using a local slicer backend [skills/gcode/SKILL.md:12-12]().
3.  **Validation**: Statically analyze the G-code for safety bounds, temperature commands, and motion limits [skills/gcode/SKILL.md:52-59]().
4.  **Handoff (`bambu-labs` skill)**: Upload the validated G-code to a Bambu Lab printer and cautiously initiate the job [skills/bambu-labs/SKILL.md:12-13]().

**Natural Language to Code Entity Mapping: Manufacturing Workflow**

| Natural Language Concept | Code Entity / Command | File Path |
| :--- | :--- | :--- |
| **Slicer Discovery** | `gcode_tool.py discover` | [skills/gcode/scripts/gcode_tool.py:198-210]() |
| **G-code Generation** | `gcode_tool.py slice` | [skills/gcode/scripts/gcode_tool.py:734-802]() |
| **G-code Validation** | `gcode_tool.py validate` | [skills/gcode/scripts/gcode_tool.py:813-840]() |
| **Printer Status** | `bambu_lan_print.py status` | [skills/bambu-labs/scripts/bambu_lan_print.py:657-695]() |
| **Print Initiation** | `bambu_lan_print.py send` | [skills/bambu-labs/scripts/bambu_lan_print.py:530-655]() |

Sources: [skills/gcode/SKILL.md:14-60](), [skills/bambu-labs/SKILL.md:35-87](), [skills/gcode/scripts/gcode_tool.py:1-118]()

---

### G-code Skill: Slicing Workflow

The `gcode` skill acts as an orchestrator for real-world slicer CLIs. It abstracts the differences between OrcaSlicer, PrusaSlicer, and CuraEngine, providing a unified interface for agents to generate and validate toolpaths.

*   **Supported Inputs**: Directly accepts `.stl`, `.obj`, and unsliced `.3mf` [skills/gcode/scripts/gcode_tool.py:20-20](). Formats like `.glb`, `.ply`, and `.gltf` are converted to temporary STLs via `trimesh` at execution time [skills/gcode/SKILL.md:119-119]().
*   **Backend Preference**: Preferred order is `orcaslicer`, `prusa-slicer`, then `curaengine` [skills/gcode/scripts/gcode_tool.py:67-67]().
*   **Profile Contract**: Every slice requires a wrapper profile JSON containing `native_config` (absolute path to native slicer profile), `machine` bounds (bed size, Z height), and `filament` settings [skills/gcode/SKILL.md:61-85]().
*   **Static Validation**: The `validate` subcommand checks for non-empty content, temperature commands, extrusion moves, and XYZ motion within `motion_bounds_mm` [skills/gcode/SKILL.md:129-133]().

For details, see [G-code Skill: Slicing Workflow](#10.1).

**System Architecture: G-code Skill Orchestration**

```mermaid
graph TD
    subgraph "G-code Skill Entity Space"
        A["gcode_tool.py"] -- "validates" --> C["GCodeProfile"]
        A -- "inspects" --> I["InputInspection"]
        A -- "runs" --> V["validate_gcode()"]
    end
    
    subgraph "Slicer CLI Entities"
        D["OrcaSlicer --slice"]
        E["prusa-slicer --export-gcode"]
        F["CuraEngine slice"]
    end

    A -- "subprocess.run" --> D
    A -- "subprocess.run" --> E
    A -- "subprocess.run" --> F
    
    C -- "native_config path" --> D
    C -- "native_settings list" --> D
```

Sources: [skills/gcode/SKILL.md:61-117](), [skills/gcode/scripts/gcode_tool.py:129-163](), [skills/gcode/references/slicer-backends.md:1-85]()

---

### Bambu Labs Skill: LAN Print Handoff

The `bambu-labs` skill manages communication with Bambu Lab hardware via FTPS (for file upload) and MQTT (for status and control). It is strictly a delivery and control mechanism; it does not perform slicing.

*   **Safety Policy**: Default behavior is non-networked dry-run [skills/bambu-labs/scripts/bambu_lan_print.py:2-8](). Physical actions require `--execute`, and starting a print requires `--confirm-start-print` [skills/bambu-labs/SKILL.md:17-20]().
*   **Configuration**: Printer credentials (IP, Access Code, Serial) are stored in `bambu-printers.json` [skills/bambu-labs/scripts/bambu_lan_print.py:45-45](). The `serial` can be fetched automatically from the printer's TLS certificate [skills/bambu-labs/SKILL.md:26-26]().
*   **Handoff Modes**:
    *   `template-project`: Replaces G-code inside a known-good `.gcode.3mf` template [skills/bambu-labs/SKILL.md:91-95]().
    *   `plain`: Uploads raw `.gcode` and publishes `gcode_file` command [skills/bambu-labs/SKILL.md:120-124]().
    *   `bambox-project`: Packages G-code with `bambox` for specific validated profiles like `p1s-0.4` [skills/bambu-labs/scripts/bambu_lan_print.py:84-92]().

For details, see [Bambu Labs Skill: LAN Print Handoff](#10.2).

**System Architecture: Bambu LAN Communication**

```mermaid
graph LR
    subgraph "Local Code Space"
        G["bambu_lan_print.py"]
        H["load_config()"]
        I["ImplicitFTP_TLS"]
    end

    subgraph "Bambu Lab Hardware"
        J["FTPS (Port 990)"]
        K["MQTT (Port 8883)"]
        L["bblp (Username)"]
    end

    G -- "reads bambu-printers.json" --> H
    G -- "authenticates" --> I
    I -- "upload to /cache" --> J
    G -- "print.project_file" --> K
    J -- "Metadata/plate_1.gcode" --> L
```

Sources: [skills/bambu-labs/SKILL.md:35-67](), [skills/bambu-labs/scripts/bambu_lan_print.py:32-35](), [skills/bambu-labs/scripts/bambu_lan_print.py:128-156]()

---

### Integration and Safety

After completing Bambu work that creates or modifies a local `.3mf` print artifact, the system requires a handoff to the `$cad-viewer` skill to provide visual confirmation [skills/bambu-labs/SKILL.md:31-33]().

**Handoff Sequence**
1.  **Agent** calls `gcode_tool.py slice --dry-run` to inspect the command.
2.  **Agent** calls `gcode_tool.py slice --execute` to generate G-code.
3.  **Agent** calls `gcode_tool.py validate` to check safety bounds.
4.  **Agent** calls `bambu_lan_print.py status` to check printer availability and plate status.
5.  **Agent** calls `bambu_lan_print.py send --action upload-start --execute --confirm-start-print` for final handoff.

Sources: [skills/gcode/SKILL.md:14-60](), [skills/bambu-labs/SKILL.md:35-87]()

---

# Page: G-code Skill: Slicing Workflow

# G-code Skill: Slicing Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/bambu-labs/SKILL.md](skills/bambu-labs/SKILL.md)
- [skills/gcode/SKILL.md](skills/gcode/SKILL.md)
- [skills/gcode/references/slicer-backends.md](skills/gcode/references/slicer-backends.md)
- [skills/gcode/scripts/gcode_tool.py](skills/gcode/scripts/gcode_tool.py)

</details>



The G-code skill provides a standardized interface for generating, inspecting, and validating FDM G-code from 3D mesh files. It acts as an orchestration layer for real-world slicer CLIs, abstracting the differences between backends like OrcaSlicer, PrusaSlicer, and CuraEngine while enforcing a strict "Profile Contract" for safety and reproducibility.

## System Overview

The core of the skill is the `gcode_tool.py` CLI, which manages the transition from mesh geometry to machine-readable G-code. This workflow is strictly decoupled from printer communication; it produces plain `.gcode` files and validates them against machine bounds before any handoff to deployment skills like `bambu-labs`.

### Data Flow: Mesh to G-code

The following diagram illustrates the transition from natural language intent to G-code generation using the internal CLI structure defined in `gcode_tool.py`.

**Slicing Workflow Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Slice this part for my A1 Mini'"]
    end

    subgraph "Code Entity Space (gcode_tool.py)"
        B["discover_backends()"]
        C["inspect_input()"]
        D["slice --dry-run"]
        E["slice --execute"]
        F["validate_gcode()"]
    end

    subgraph "Slicer Backends"
        G["OrcaSlicer CLI"]
        H["PrusaSlicer CLI"]
        I["CuraEngine CLI"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> G
    E --> H
    E --> I
    G & H & I --> F
    F --> J["CAD Viewer Handoff"]
end
```
**Sources:** [skills/gcode/SKILL.md:14-63](), [skills/gcode/SKILL.md:119-128](), [skills/gcode/scripts/gcode_tool.py:198-210]()

---

## The Profile Contract

Every slicing operation requires a wrapper JSON profile. This contract ensures that the LLM or operator does not "invent" printer capabilities but instead refers to a verified machine and filament configuration. The `GCodeProfile` dataclass in `gcode_tool.py` enforces this structure.

### JSON Schema Structure
The profile includes backend-specific paths and machine physical constraints:

*   **`backend`**: Explicitly selects `orcaslicer`, `prusa-slicer`, or `curaengine`. [skills/gcode/SKILL.md:67-67]()
*   **`native_config`**: Absolute path to the slicer's primary internal profile file. [skills/gcode/SKILL.md:68-68]()
*   **`machine`**: Defines `bed_size_mm`, `z_height_mm`, and optional `motion_bounds_mm`. [skills/gcode/SKILL.md:69-78]()
*   **`filament`**: Metadata for validation including `type`, `nozzle_temp_c`, and `bed_temp_c`. [skills/gcode/SKILL.md:79-83]()

For advanced slicers like OrcaSlicer, the contract supports split profiles via `native_settings` and `native_filaments` lists. [skills/gcode/SKILL.md:95-101]()

**Sources:** [skills/gcode/SKILL.md:65-117](), [skills/gcode/scripts/gcode_tool.py:138-151]()

---

## Supported Formats and Backend Logic

The tool enforces a strict input policy to ensure geometry integrity.

### Input Format Support
| Category | Formats | Handling |
| :--- | :--- | :--- |
| **Native Mesh** | `.stl`, `.obj`, `.3mf` (unsliced) | Passed directly to slicer backends. |
| **Intermediate** | `.ply`, `.glb`, `.gltf` | Converted to temporary STL using `trimesh` at runtime. |
| **Rejected** | `.step`, `.dxf`, `.urdf`, `.sdf` | Must be converted via CAD Skill before slicing. |

**Sources:** [skills/gcode/scripts/gcode_tool.py:20-21](), [skills/gcode/SKILL.md:119-128]()

### Backend Preference Order
When the backend is set to `auto`, the system resolves slicers in the `PREFERRED_BACKEND_ORDER`:
1.  **OrcaSlicer**: Primary recommendation; checked in `PATH` and `/Applications`. [skills/gcode/scripts/gcode_tool.py:67-76]()
2.  **PrusaSlicer**: Secondary; uses `--load` for profiles. [skills/gcode/references/slicer-backends.md:55-59]()
3.  **CuraEngine**: Tertiary; used for lightweight CLI environments. [skills/gcode/references/slicer-backends.md:61-65]()

**Sources:** [skills/gcode/scripts/gcode_tool.py:67-81](), [skills/gcode/references/slicer-backends.md:5-17]()

---

## CLI Subcommands

The `gcode_tool.py` script provides four primary subcommands to guide the agent through a safe manufacturing loop.

### 1. `discover`
Scans the local environment using `find_backend_executable` to identify available slicer binaries via `PATH`, environment variables (e.g., `ORCASLICER_BIN`), and standard macOS app locations.
[skills/gcode/scripts/gcode_tool.py:191-210]()

### 2. `inspect`
Analyzes the input mesh file using `InputInspection`. It checks if the format is supported, whether it needs conversion, and detects if a `.3mf` is already a sliced Bambu plate.
[skills/gcode/scripts/gcode_tool.py:154-163]()

### 3. `slice`
The primary execution engine. It requires a `--profile` and follows a strict dry-run policy:
*   **Dry-run**: Invoked with `--dry-run`. Prints the exact shell command that will be executed without running the slicer. [skills/gcode/SKILL.md:30-39]()
*   **Execute**: Invoked with `--execute`. Performs the actual slicing and handles intermediate format conversion to STL. [skills/gcode/SKILL.md:41-50]()

### 4. `validate`
Performs static analysis on the generated `.gcode`.
*   **Commands**: Checks for supported commands like `G0`-`G4`, `M104`, etc. [skills/gcode/scripts/gcode_tool.py:83-118]()
*   **Temperature**: Verifies extruder and bed temperature commands match profile ranges. [skills/gcode/SKILL.md:131-131]()
*   **Bounds**: Verifies no coordinates exceed the `machine.motion_bounds_mm` or default bed size. [skills/gcode/SKILL.md:131-131]()

**Sources:** [skills/gcode/SKILL.md:18-59](), [skills/gcode/scripts/gcode_tool.py:67-163]()

---

## Integration and Handoffs

The G-code skill sits between geometry generation and physical manufacturing.

### CAD Viewer Handoff Requirement
Upon successful generation of a print artifact (specifically `.3mf` projects), the path must be handed to `$cad-viewer` for visual inspection. Note that the viewer does not open raw `.gcode`.
[skills/bambu-labs/SKILL.md:31-33]()

### Bambu Labs Boundary
The G-code skill is strictly "plain G-code." It does not handle `.gcode.3mf` packaging or network communication. Validated `.gcode` is handed off to the `bambu-labs` skill, which chooses the appropriate handoff mode (e.g., `template-project` or `bambox-project`).
[skills/gcode/SKILL.md:135-138](), [skills/bambu-labs/SKILL.md:89-130]()

**Skill Boundary Diagram**
```mermaid
graph LR
    subgraph "CAD Skill"
        A[".step / .py"] --> B["gen_step_part"]
        B --> C[".stl / .glb"]
    end

    subgraph "G-code Skill"
        C --> D["gcode_tool.py slice"]
        D --> E[".gcode"]
        E --> F["gcode_tool.py validate"]
    end

    subgraph "Bambu Skill"
        F --> G["bambu_lan_print.py send"]
        G --> H["Physical Printer"]
    end
    
    G -.-> I["CAD Viewer"]
end
```
**Sources:** [skills/gcode/SKILL.md:125-126](), [skills/gcode/SKILL.md:135-138](), [skills/bambu-labs/SKILL.md:31-33]()

---

# Page: Bambu Labs Skill: LAN Print Handoff

# Bambu Labs Skill: LAN Print Handoff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/bambu-labs/scripts/bambu_lan_print.py](skills/bambu-labs/scripts/bambu_lan_print.py)

</details>



The Bambu Labs skill provides a localized manufacturing handoff for Bambu Lab 3D printers. It facilitates the transfer of validated G-code to hardware via Local Area Network (LAN) protocols, specifically **FTPS** for file transfer and **MQTT** for job orchestration and status monitoring [skills/bambu-labs/scripts/bambu_lan_print.py:32-35](). This skill does not perform slicing; it expects a pre-validated `.gcode` file, typically generated by the G-code skill [skills/bambu-labs/scripts/bambu_lan_print.py:4-8]().

## System Architecture

The skill operates via the `bambu_lan_print.py` CLI, which manages printer credentials and state through a local configuration file named `bambu-printers.json` [skills/bambu-labs/scripts/bambu_lan_print.py:45-45]().

### Data Flow: G-Code to Print Start

The following diagram illustrates the transition from a raw G-code file to a live print job on the hardware, involving the `ImplicitFTP_TLS` client for file transfer and MQTT for command issuance.

**Print Handoff Logic Flow**
```mermaid
graph TD
    subgraph "Local Workspace"
        GCODE[".gcode File"]
        JSON["bambu-printers.json"]
        CLI["bambu_lan_print.py"]
    end

    subgraph "Bambu Printer (LAN)"
        FTPS["ImplicitFTP_TLS (Port 990)"]
        MQTT["MQTT Broker (Port 8883)"]
        PROC["Print Processor"]
    end

    CLI -->|1. load_config| JSON
    CLI -->|2. storbinary| FTPS
    CLI -->|3. publish project_file| MQTT
    MQTT --> PROC
    FTPS --> PROC
    PROC -->|4. device state| MQTT
    MQTT -->|5. cmd_status| CLI
```
Sources: [skills/bambu-labs/scripts/bambu_lan_print.py:128-156](), [skills/bambu-labs/scripts/bambu_lan_print.py:162-175](), [skills/bambu-labs/scripts/bambu_lan_print.py:32-35]()

## CLI Subcommands

The `bambu_lan_print.py` script provides several subcommands to manage the printer lifecycle.

| Subcommand | Purpose | Key Implementation |
| :--- | :--- | :--- |
| `config` | Manages printer profiles in `bambu-printers.json`. | `apply_printer_config` [skills/bambu-labs/scripts/bambu_lan_print.py:195-209]() |
| `status` | Fetches real-time printer telemetry via MQTT. | `cmd_status` |
| `send` | The primary tool for uploading and starting jobs. | `cmd_send` |
| `serial` | Retrieves the printer's serial via TLS certificate CN. | `cache_printer_serial` [skills/bambu-labs/scripts/bambu_lan_print.py:211-224]() |
| `pause` | Issues a pause request to the active print job. | `cmd_pause` |
| `cancel` | Issues a `stop` command to the printer. | `cmd_cancel` |
| `clear-error` | Clears stale error states on the printer UI. | `cmd_clear_error` |

Sources: [skills/bambu-labs/scripts/bambu_lan_print.py:195-224](), [skills/bambu-labs/scripts/bambu_lan_print.py:12-26]()

## Handoff Modes

Bambu printers require specific packaging for G-code depending on the model. The skill supports three primary handoff modes:

1.  **`template-project`**: Takes a `.gcode` file and injects it into a known-good `.gcode.3mf` template. It specifically replaces `Metadata/plate_1.gcode` within the zip archive and recalculates MD5 hashes [skills/bambu-labs/scripts/bambu_lan_print.py:36-36]().
2.  **`bambox-project`**: Uses `BamboxProfile` definitions to package plain G-code into a compatible 3MF project. Currently, the `p1s-0.4` profile is the primary enabled profile for this mode [skills/bambu-labs/scripts/bambu_lan_print.py:84-92]().
3.  **`plain`**: Directly uploads the `.gcode` file to the printer's `cache` directory via FTPS and publishes a `gcode_file` MQTT message [skills/bambu-labs/scripts/bambu_lan_print.py:4-8]().

## Safety and Execution Policy

To prevent hardware damage, the skill enforces a strict safety protocol:

*   **Dry-run by Default**: All commands that modify printer state default to a dry-run mode [skills/bambu-labs/scripts/bambu_lan_print.py:2-8]().
*   **Two-Factor Start**: Live print starts require explicit execution flags in the CLI arguments to move beyond simulation.
*   **Hash Verification**: The system calculates MD5 and file sizes for both G-code and Project files before transmission to ensure data integrity [skills/bambu-labs/scripts/bambu_lan_print.py:226-234]().

## Implementation Details

### Protocol Handoff
The skill implements `ImplicitFTP_TLS` to handle the specific requirements of the Bambu FTPS server, which requires wrapping the socket with SSL immediately upon connection [skills/bambu-labs/scripts/bambu_lan_print.py:128-149]().

**Code Entity Association: Protocol Drivers**
```mermaid
classDiagram
    class "bambu_lan_print.py" {
        +apply_printer_config()
        +cache_printer_serial()
        +md5_and_size()
    }
    class "ImplicitFTP_TLS" {
        +connect(host, port)
        +ntransfercmd(cmd)
    }
    class "BamboxProfile" {
        +machine: str
        +nozzle_diameter: str
        +allowed_filaments: set
    }
    class "ProjectInspection" {
        +plates: list~PlateInfo~
        +md5: str
    }

    "bambu_lan_print.py" ..> "ImplicitFTP_TLS" : manages file transfer
    "bambu_lan_print.py" ..> "BamboxProfile" : validates machine constraints
    "bambu_lan_print.py" ..> "ProjectInspection" : verifies 3mf integrity
```
Sources: [skills/bambu-labs/scripts/bambu_lan_print.py:128-130](), [skills/bambu-labs/scripts/bambu_lan_print.py:75-82](), [skills/bambu-labs/scripts/bambu_lan_print.py:67-72]()

### Configuration
The `bambu-printers.json` file is managed via `load_config` and `save_config` [skills/bambu-labs/scripts/bambu_lan_print.py:162-179](). It stores the `host`, `access_code`, and `serial` for each printer [skills/bambu-labs/scripts/bambu_lan_print.py:201-206]().

### Common Failure Modes
1.  **FTPS Connection Refused**: Often caused by the printer being in Cloud mode rather than LAN mode.
2.  **Invalid Access Code**: The `access_code` is required for both FTPS (as the password) and MQTT authentication [skills/bambu-labs/scripts/bambu_lan_print.py:32-35]().
3.  **Bambox Profile Mismatch**: If the G-code filament does not match the `allowed_filaments` in the `BamboxProfile`, the handoff will be blocked [skills/bambu-labs/scripts/bambu_lan_print.py:81-81]().
4.  **JSON Errors**: Corrupted `bambu-printers.json` will raise a `BambuPrintError` [skills/bambu-labs/scripts/bambu_lan_print.py:167-170]().

Sources: [skills/bambu-labs/scripts/bambu_lan_print.py:48-49](), [skills/bambu-labs/scripts/bambu_lan_print.py:162-175]()

---

# Page: Implicit CAD Skill

# Implicit CAD Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/implicit-cad/SKILL.md](skills/implicit-cad/SKILL.md)
- [skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs](skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs)
- [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js](skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js)

</details>



The **Implicit CAD Skill** provides a subsystem for generating and rendering geometry using Signed Distance Fields (SDFs) expressed in GLSL. Unlike traditional B-Rep (Boundary Representation) kernels that use explicit surfaces, Implicit CAD models geometry as a mathematical field, allowing for complex booleans, smooth blending, and infinite resolution rendering directly in the browser.

### Overview

The subsystem is centered around the `skills/implicit-cad` directory and the `packages/implicitjs` library. It enables a workflow where models are authored as ES modules (`.implicit.js` or `.implicit.mjs`) containing both the mathematical definition of the shape and the UI metadata required to manipulate it in the CAD Viewer.

#### System Architecture: From Code to Pixels

The following diagram illustrates how the Implicit CAD skill bridges the gap between natural language requests and the browser-native rendering pipeline.

**Implicit CAD Workflow Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Agent"] -- "Generates" --> B[".implicit.js File"]
    end

    subgraph "Code Entity Space"
        B -- "Exports" --> C["implicit.js/0.1.0 Object"]
        C --> D["GLSL sdf() & color()"]
        C --> E["params & animations"]
        
        subgraph "packages/implicitjs"
            F["Raymarcher Renderer"]
            G["implicit_* GLSL Helpers"]
        end

        subgraph "Viewer Runtime"
            H["CadViewer Component"]
            I["Live ES Module Loader"]
        end

        D --> F
        G --> F
        E --> I
        F --> H
    end
```
Sources: [skills/implicit-cad/SKILL.md:6-32](), [skills/implicit-cad/SKILL.md:39-72]()

---

### Implicit CAD File Format and Authoring

The `.implicit.js` format is a specialized ES module schema (version `0.1.0`) designed for interoperability between AI agents and the CAD Viewer. It encapsulates the geometry, its bounding volume, and interactive parameters.

*   **GLSL Fields**: The core geometry is defined using GLSL functions like `float sdf(vec3 p)` and `vec3 color(vec3 p, vec3 normal)` [skills/implicit-cad/SKILL.md:20-30]().
*   **Built-in Helpers**: The system provides a standard library of primitives such as `implicit_sphere`, `implicit_box_centered`, and smooth operations like `implicit_union_round` [skills/implicit-cad/SKILL.md:36-36]().
*   **Parameter Schema**: Authors can define `number`, `boolean`, `enum`, `color`, `string`, and `button` controls that appear as interactive widgets in the viewer [skills/implicit-cad/SKILL.md:34-34]().
*   **Animation**: Supports update functions that allow the geometry to react to time or parameter changes dynamically via `animations` [skills/implicit-cad/SKILL.md:52-60]().

For details on the schema and how to write these modules, see **[Implicit CAD File Format and Authoring](#11.1)**.

---

### implicitjs Package and Viewer Runtime

The `packages/implicitjs` package serves as the technical backbone for the skill, providing the runtime environment necessary to turn GLSL code into a visual 3D model.

*   **Raymarch Renderer**: A specialized fragment shader implementation that traverses the SDF to find surface intersections.
*   **Validation**: A schema validator ensures that `.implicit.js` files exported by agents conform to the expected interface before they are loaded.
*   **Snapshot CLI**: A tool for generating static PNG/GIF previews of implicit models for documentation and validation purposes using `scripts/snapshot` [skills/implicit-cad/SKILL.md:98-134]().
*   **Live Loading**: The CAD Viewer utilizes browser-native ES module imports to load these files, enabling immediate feedback during the authoring process.
*   **Artifact Generation**: The `implicit-artifact.mjs` script processes implicit modules into renderable packages [skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs:1-10]().

For details on the rendering engine and package internals, see **[implicitjs Package and Viewer Runtime](#11.2)**.

**Runtime Interaction Diagram**
```mermaid
sequenceDiagram
    participant V as "CAD Viewer"
    participant L as "ES Module Loader"
    participant R as "packages/implicitjs/Raymarcher"
    participant W as "meshWorkerEntry.js"

    V->>L: "Import .implicit.js"
    L->>V: "Return implicit.js/0.1.0 schema"
    V->>R: "Inject GLSL into Raymarcher"
    V->>W: "Spawn Worker for bounds/mesh"
    W->>W: "Compile GLSL to JS via FunctionEmitter"
    R-->>V: "Visual Feedback (Raymarched)"
    Note over V,W: "Parameter change updates Uniforms"
```
Sources: [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:1-10](), [skills/implicit-cad/SKILL.md:34-34]()

---

### Key Subsystems and Files

| Component | Role | Location |
| :--- | :--- | :--- |
| **Skill Logic** | Agent-facing rules and authoring workflow | `skills/implicit-cad/SKILL.md` |
| **Core Runtime** | SDF primitives and Raymarcher engine | `skills/implicit-cad/scripts/packages/cadjs/` |
| **Mesh Worker** | GLSL to JS transpiler for CPU-side calculations | `skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js` |
| **Artifact Pipeline** | CLI for exporting and snapshotted models | `skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs` |

Sources: [skills/implicit-cad/SKILL.md:1-4](), [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:1-10]()

---

# Page: Implicit CAD File Format and Authoring

# Implicit CAD File Format and Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/implicit-cad/SKILL.md](skills/implicit-cad/SKILL.md)
- [skills/implicit-cad/scripts/gen/cli.py](skills/implicit-cad/scripts/gen/cli.py)

</details>



The Implicit CAD subsystem provides a browser-native modeling environment leveraging Signed Distance Fields (SDFs) written in GLSL. Unlike B-Rep (Boundary Representation) used in the standard CAD skill, Implicit CAD defines geometry through mathematical functions, allowing for infinite resolution, complex blending, and real-time animation of parametric shapes directly within the CAD Viewer.

## The .implicit.js Format

The `.implicit.js` (or `.implicit.mjs`) file is an ES module that defines the geometry, parameters, and metadata for an implicit model. This format acts as a bridge between the high-level parameter definitions and the low-level GLSL execution.

### Schema Overview (v0.1.0)

A valid implicit model must export a default object conforming to the `implicit.js/0.1.0` schema. The source of truth for this schema resides in the `implicitjs` package [skills/implicit-cad/SKILL.md:12-15]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `schema` | `string` | Must be `"implicit.js/0.1.0"` [skills/implicit-cad/SKILL.md:18-18](). |
| `name` | `string` | Human-readable name for the model [skills/implicit-cad/SKILL.md:19-19](). |
| `glsl` | `string` | The GLSL source code containing the `sdf(vec3 p)` and optional `color(vec3 p, vec3 normal)` functions [skills/implicit-cad/SKILL.md:20-30](). |
| `params` | `Object` | Key-value map of UI control definitions [skills/implicit-cad/SKILL.md:42-51](). |
| `animations` | `Object` | Map of animation definitions with labels and `update` functions [skills/implicit-cad/SKILL.md:52-60](). |
| `bounds` | `Object/Func` | Optional `[min, max]` vectors. Estimated from SDF if omitted [skills/implicit-cad/SKILL.md:34-34](). |
| `render` | `Object/Func` | Optional rendering hints like `steps` or `epsilon` [skills/implicit-cad/SKILL.md:61-61](). |

Sources: [skills/implicit-cad/SKILL.md:12-34](), [skills/implicit-cad/SKILL.md:39-71]()

### Parameter Control Schema

The `params` object defines how the CAD Viewer renders UI controls. Parameter names automatically become GLSL uniforms [skills/implicit-cad/SKILL.md:34-34]().

*   **Number**: `type: "number"`, with `min`, `max`, `default`, and `unit` [skills/implicit-cad/SKILL.md:43-50]().
*   **Boolean**: `type: "boolean"`.
*   **Enum/Select**: `type: "enum"` or `"select"`.
*   **Color**: `type: "color"`.
*   **String**: `type: "string"`.
*   **Button**: `type: "button"`.

Sources: [skills/implicit-cad/SKILL.md:34-34](), [skills/implicit-cad/SKILL.md:42-51]()

## Built-in GLSL Helpers

The runtime provides optimized SDF primitives and operations under the `implicit_*` namespace [skills/implicit-cad/SKILL.md:36-37]().

### Primitives and Operations
*   **Primitives**: `implicit_sphere(p, center, radius)`, `implicit_box_centered(p, size, center)` [skills/implicit-cad/SKILL.md:22-23]().
*   **Booleans/Blends**: `implicit_union_round(d1, d2, radius)` [skills/implicit-cad/SKILL.md:24-24]().
*   **Library Access**: Authors can use `scripts/lib/implicit-cad.mjs` for a wider range of primitives (capsule, torus, cone) and TPMS fields (gyroid, diamond) [skills/implicit-cad/SKILL.md:80-85]().

Sources: [skills/implicit-cad/SKILL.md:20-30](), [skills/implicit-cad/SKILL.md:79-85]()

## Authoring Workflow

The workflow emphasizes a tight feedback loop between code generation and visual verification.

### Data Flow: Authoring to Render
The following diagram illustrates how an `.implicit.js` file is processed by the system.

**Implicit Authoring Pipeline**
```mermaid
graph TD
    subgraph "Authoring Space"
        A[".implicit.js Source"] --> B["ES Module Export"]
    end

    subgraph "Build System"
        B --> C["scripts/gen/cli.py"]
        C --> D["cadgen:implicit_artifact"]
        D --> E["Render Package"]
    end

    subgraph "Viewer Runtime"
        E --> F["CAD Viewer"]
        G["params uniform update"] -->|Update| F
        H["animation:update()"] -->|Tick| G
    end

    style A stroke-dasharray: 5 5
```
Sources: [skills/implicit-cad/scripts/gen/cli.py:1-12](), [skills/implicit-cad/SKILL.md:89-90]()

### Iteration Loop
1.  **Write**: Create the `.implicit.js` module [skills/implicit-cad/SKILL.md:79-79]().
2.  **Generate**: Run `python scripts/gen <model.implicit.js>` to build the render package for the viewer [skills/implicit-cad/scripts/gen/cli.py:109-113]().
3.  **Inspect**: Open in the CAD Viewer to interact with parameters and playback animations [skills/implicit-cad/SKILL.md:86-86]().
4.  **Export**: Use `node scripts/export.mjs` or `scripts/gen --write` to produce a sibling `.glb` for manufacturing [skills/implicit-cad/scripts/gen/cli.py:115-124]().
5.  **Snapshot**: Use `python scripts/snapshot` for automated visual verification packets [skills/implicit-cad/SKILL.md:105-119]().

## Animation and Dynamic Updates

Animations are defined in the `animations` object. Each animation includes a `duration` and an `update` function [skills/implicit-cad/SKILL.md:52-60]().

```javascript
// Example animation definition
animations: {
  breathe: {
    label: "Breathe",
    duration: 3,
    update({ progress, set }) {
      // Modifies 'radius' param which is a GLSL uniform
      set("radius", 18 + Math.sin(progress * Math.PI) * 10);
    },
  },
}
```
Sources: [skills/implicit-cad/SKILL.md:52-60]()

### System Integration Map
This diagram bridges Natural Language concepts to the code entities that implement them.

**Implicit CAD System Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        direction TB
        NL1["'Adjustable Radius'"]
        NL2["'Rounded Union'"]
        NL3["'Breathing Motion'"]
    end

    subgraph "Code Entity Space"
        direction TB
        CE1["params: { radius: { type: 'number' } }"]
        CE2["implicit_union_round()"]
        CE3["animations: { update({set}) { set('radius', ...) } }"]
        CE4["float sdf(vec3 p)"]
    end

    NL1 <--> CE1
    NL2 <--> CE2
    NL3 <--> CE3
    CE1 --> CE4
    CE2 --> CE4
    CE3 --> CE1
```
Sources: [skills/implicit-cad/SKILL.md:42-60](), [skills/implicit-cad/SKILL.md:62-65]()

## Implementation Details

The CLI tool `scripts/gen` (implemented in `skills/implicit-cad/scripts/gen/cli.py`) orchestrates the creation of render packages.

*   **Artifact Building**: It calls `cadgen.implicit_artifact.build_implicit_artifact` to process the source [skills/implicit-cad/scripts/gen/cli.py:30-33]().
*   **Resolution**: The `--resolution` flag allows controlling the longest-axis sampling resolution for the baked mesh [skills/implicit-cad/scripts/gen/cli.py:131-134]().
*   **GLB Export**: While the render package is always built for the viewer, the `--write` flag triggers a sibling `.glb` export suitable for slicers [skills/implicit-cad/scripts/gen/cli.py:9-12]().
*   **Parallelism**: The tool supports multi-threaded sampling and polygonizing via the `--threads` argument [skills/implicit-cad/scripts/gen/cli.py:136-139]().

Sources: [skills/implicit-cad/scripts/gen/cli.py:1-12](), [skills/implicit-cad/scripts/gen/cli.py:101-145]()

---

# Page: implicitjs Package and Viewer Runtime

# implicitjs Package and Viewer Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dxf/scripts/snapshot/runtime/snapshot-render.js](skills/dxf/scripts/snapshot/runtime/snapshot-render.js)
- [skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs](skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs)
- [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js](skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js)
- [skills/implicit-cad/scripts/snapshot/runtime/snapshot-render.js](skills/implicit-cad/scripts/snapshot/runtime/snapshot-render.js)
- [skills/sdf/scripts/snapshot/runtime/snapshot-render.js](skills/sdf/scripts/snapshot/runtime/snapshot-render.js)
- [skills/srdf/scripts/snapshot/runtime/snapshot-render.js](skills/srdf/scripts/snapshot/runtime/snapshot-render.js)
- [skills/urdf/scripts/snapshot/runtime/snapshot-render.js](skills/urdf/scripts/snapshot/runtime/snapshot-render.js)

</details>



The `implicitjs` package provides the core infrastructure for browser-native implicit CAD modeling. It combines a GLSL-based Signed Distance Field (SDF) library with a high-performance raymarch renderer and a runtime environment within the CAD Viewer. This allows users to author CAD models as ES modules (`.implicit.js`) that execute directly on the GPU, featuring live parameter controls and real-time animation playback.

## Implicit CAD Architecture

The system bridges the gap between high-level JavaScript definitions and low-level GLSL execution. A model is defined as an ES module exporting a schema that includes geometry logic, UI parameters, and animation hooks.

### Natural Language to Code Entity Space: Runtime Handoff

The following diagram illustrates how the "Implicit CAD" concept is realized through specific code entities during the loading and rendering process.

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Model Definition** | `.implicit.js` Module | Exports `glsl`, `params`, and `animations` for the runtime. |
| **Mesh Generation** | `meshWorkerEntry.js` | Worker thread handling complex geometry logic and GLSL compilation [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:1-10](). |
| **Artifact Generation** | `implicit-artifact.mjs` | CLI tool and logic for processing implicit models into viewable artifacts [skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs:1-10](). |
| **SDF Snapshot** | `snapshot-render.js` | Headless Three.js runtime for generating verification images [skills/implicit-cad/scripts/snapshot/runtime/snapshot-render.js:1-5](). |

### Runtime Data Flow

```mermaid
graph TD
    subgraph "Browser Runtime"
        A[".implicit.js File"] --> B["ES Module Loader"]
        B --> C["ImplicitFileSheet Component"]
        C --> D["GLSL Compiler / Worker"]
        C --> E["Parameter Store"]
        C --> F["Animation Loop"]
    end

    subgraph "GPU Execution"
        D --> G["Raymarch Fragment Shader"]
        E --> G
        F --> G
        G --> H["Canvas Output"]
    end

    subgraph "Worker Logic"
        D --> W["meshWorkerEntry.js"]
        W -->|Compiles| G
    end
```
**Sources:** [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:1-50](), [skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs:1-10]()

## Viewer Runtime Implementation

The CAD Viewer treats `.implicit.js` files as first-class citizens. The runtime utilizes a specialized worker to handle the conversion of JavaScript-defined SDFs into GLSL-compatible structures.

### GLSL Compilation and Worker Thread
To maintain UI responsiveness, the system offloads geometry compilation to `meshWorkerEntry.js`.
1.  **Function Emitter**: The `FunctionEmitter` class in the worker transforms JS function representations into GLSL strings [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:45-55]().
2.  **Type Safety**: The compiler tracks shapes (float, vec2, vec3, vec4) to ensure mathematical operations like `dot` or `cross` are valid [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:15-35]().
3.  **Built-in Injection**: Standard GLSL functions (abs, sign, floor, sin, cos) are mapped and validated during the emission process [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:20-25]().

### Artifact Status and Generation
The `implicit-artifact.mjs` script acts as the bridge between the source code and the viewer's asset pipeline. It encapsulates the bundled runtime required to interpret the implicit module and prepare it for rendering [skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs:1-15]().

```mermaid
graph LR
    subgraph "Code Transformation"
        T1["emitExpression"]
        T2["emitArith"]
        T3["emitAssign"]
    end

    subgraph "GLSL Output"
        G1["vec3 l_pos"]
        G2["float d = implicit_sphere(...)"]
    end

    T1 -->|Recursion| T2
    T2 -->|String Concatenation| G1
    T3 -->|Variable Tracking| G2
```
**Sources:** [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:115-180](), [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:80-100]()

## Implementation Details

### Key Components and Functions

| Symbol | Location | Description |
| :--- | :--- | :--- |
| `FunctionEmitter` | [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:45-45]() | Core class for converting JS AST-like objects into GLSL code. |
| `emitArith` | [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:80-80]() | Handles vector-scalar and vector-vector arithmetic in GLSL [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:80-113](). |
| `emitExpression` | [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:115-115]() | Recursively processes JS expressions into shader logic [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:115-200](). |
| `snapshot-render.js` | [skills/implicit-cad/scripts/snapshot/runtime/snapshot-render.js]() | A bundled Three.js environment used for headless rendering and verification. |

### GLSL Primitive Library
The worker and runtime support a standard set of SDF primitives. The `meshWorkerEntry.js` identifies these as `builtins` and ensures they are properly declared in the final shader output [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:20-30]().
*   **Unary Operations**: Support for negation and logical NOT [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:140-155]().
*   **Swizzling**: Support for property access like `.xyz` or `.rbg` which are converted to GLSL swizzles [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:125-138]().

### Snapshot and Validation
The `snapshot-render.js` file found across multiple skills (SDF, SRDF, URDF, DXF, Implicit) provides a unified Three.js-based rendering engine [skills/implicit-cad/scripts/snapshot/runtime/snapshot-render.js:1-10](). For implicit CAD, this allows the system to:
1.  Load the compiled GLSL.
2.  Setup a `Raymarcher` material.
3.  Render a high-resolution PNG for the design ledger or agent feedback.

**Sources:** [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:1-200](), [skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs:1-50](), [skills/implicit-cad/scripts/snapshot/runtime/snapshot-render.js:1-5]()

---

# Page: Agent Integration

# Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.claude/launch.json](.claude/launch.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [AGENTS.md](AGENTS.md)
- [VERSION](VERSION)
- [skills/cad-viewer/SKILL.md](skills/cad-viewer/SKILL.md)

</details>



The **text-to-cad** harness is designed to function as a high-fidelity interface between LLM coding agents (such as Claude Code, OpenAI Codex, Cursor, or Windsurf) and a CAD kernel [.claude-plugin/marketplace.json:9-12](). By providing structured rule files, explicit CLI tools, and a visual feedback loop, the system enables agents to perform iterative geometry generation and refinement [AGENTS.md:1-4]().

### The Agent Interaction Loop

The integration follows a strict "Edit → Regenerate → Validate → Inspect" loop. Agents do not directly manipulate binary CAD files; instead, they modify Python source files that define geometry using the `build123d` library, then invoke the harness to materialize artifacts [AGENTS.md:74-76]().

#### Loop Stages
1.  **Edit**: The agent modifies a `.py` source file in the `models/` directory or a robot description source file [AGENTS.md:74-85]().
2.  **Regenerate**: The agent calls a CLI tool (e.g., `gen_step_part` or `gen_urdf`) to update STEP, GLB, and topology data [skills/cad-viewer/SKILL.md:72-76]().
3.  **Validate**: The agent parses the CLI output (summaries, validation errors) to ensure the model is structurally sound.
4.  **Inspect**: The agent uses the CAD Explorer viewer or the `snapshot` tool for visual verification [skills/cad-viewer/SKILL.md:2-3]().

**Agent Interaction Pipeline**
"Bridging Natural Language to Code Entity Space"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User Prompt"]
        B["LLM Agent (Claude/Codex/Cursor)"]
    end

    subgraph "Code_Entity_Space"
        C["Python Source (gen_step)"]
        D["CLI: gen_step_part"]
        E["CLI: gen_urdf"]
        I["CLI: download_step_part"]
    end

    subgraph "Artifact_Space"
        F[".part.step/topology.json"]
        G["model.glb"]
        H["robot.urdf"]
    end

    A --> B
    B -- "Edits" --> C
    B -- "Invokes" --> D
    B -- "Invokes" --> E
    B -- "Invokes" --> I
    D -- "Produces" --> F
    D -- "Produces" --> G
    E -- "Produces" --> H
    F & G & H -- "Visual Feedback" --> B
```
Sources: [AGENTS.md:1-4](), [AGENTS.md:74-76](), [skills/cad-viewer/SKILL.md:2-3]()

### Agent-Facing Rule Files (`SKILL.md`)

The harness uses `SKILL.md` files located in each skill directory to provide context and constraints to the agent [AGENTS.md:64-66](). These files act as "system prompts" that define the provenance and runtime rules for the specific domain [skills/cad-viewer/SKILL.md:8-13]().

Key constraints defined in these files include:
*   **Self-Containment**: Each skill must be independent at runtime and not import code from siblings [AGENTS.md:74-81]().
*   **Path Handling**: Always using absolute paths when building viewer URLs to ensure consistency across different agent working directories [skills/cad-viewer/SKILL.md:41-43]().
*   **Artifact Layout**: Writing all generated artifacts under the `models/` directory [AGENTS.md:84-86]().

### Interface Definitions (`plugin.json`)

Formal interface definitions, such as those found in `.claude-plugin/plugin.json` or `.codex-plugin/plugin.json`, define how agents should discover and use the packaged skills [.claude-plugin/plugin.json:1-4](). These files provide:
*   **Capabilities**: Defines the plugin as having "Write" and "Interactive" capabilities [.codex-plugin/plugin.json:29-32]().
*   **Default Prompts**: Suggested starting points like "Create a CAD model and open it in CAD Viewer" or "Slice a mesh into printer-ready G-code" [.codex-plugin/plugin.json:34-38]().

### Geometry-Aware Edits with `@cad[...]`

A core feature of the integration is the `@cad[...]` reference system. This allows agents to bridge the gap between abstract code and concrete geometry by referencing specific occurrences, faces, edges, or vertices.

1.  **Selection**: A user or agent selects a feature in the CAD Viewer.
2.  **Reference Generation**: The viewer generates a stable token based on the topology of the artifact.
3.  **Inspection**: The agent uses the `cadref` tool to resolve this token into geometric facts (e.g., planes, facts, or positioning).
4.  **Refinement**: The agent uses these facts to write precise code, such as mating two parts based on identified faces.

**Reference Resolution Flow**
"Mapping CAD References to Code Entities"
```mermaid
graph LR
    subgraph "Viewer_Frontend"
        P["GPU Pick Result"]
        T["@cad[...] Token"]
    end

    subgraph "Harness_Tooling"
        I["CLI: cadref inspect"]
        G["Geometry Facts (JSON)"]
    end

    subgraph "Code_Entity_Space"
        S["Python Source (gen_step)"]
    end

    P -- "Map to Topology" --> T
    T -- "Input to" --> I
    I -- "Extracts" --> G
    G -- "Informs Edit" --> S
```
Sources: [skills/cad-viewer/SKILL.md:15-16](), [AGENTS.md:48-56]()

### Interface Definitions

The integration is formalized through CLI interfaces that provide machine-readable feedback and visual review links [skills/cad-viewer/SKILL.md:63-66]().

| Tool | Input | Key Output Artifacts | Purpose |
| :--- | :--- | :--- | :--- |
| `gen_step_part` | `.py` source | STEP, GLB, Topology | Generate a single CAD part. |
| `cadref` | `@cad[...]` | Geometry Facts | Extract dimensions and planes from artifacts. |
| `snapshot` | `.step` / `.py` | PNG/GIF | Fast visual verification. |
| `gen_urdf` | `.py` source | URDF | Generate robot description files. |

### Recommended Edit Loop

To maintain consistency, agents are instructed to follow a strict order of operations:
1.  **Branch**: Always branch from `develop` for new work [AGENTS.md:8-9]().
2.  **Edit Source**: Modify the source target of symlinks in the `develop` layout [AGENTS.md:10-11]().
3.  **Regenerate**: Run the appropriate generation CLI tool to refresh artifacts.
4.  **Launch Viewer**: Use `npm run start` within the `cad-viewer` skill to get a review link [skills/cad-viewer/SKILL.md:20-22]().
5.  **Verify**: Confirm file existence before returning links to the user [skills/cad-viewer/SKILL.md:70-77]().

Sources: [AGENTS.md:1-123](), [skills/cad-viewer/SKILL.md:1-91](), [.codex-plugin/plugin.json:1-41]()

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [assets/text-to-cad-demo.gif](assets/text-to-cad-demo.gif)
- [scripts/test/test-docs.sh](scripts/test/test-docs.sh)

</details>



The `benchmarks/` directory contains a curated set of ten modeling tasks designed to evaluate the performance of LLM coding agents using the Text-to-CAD harness. These benchmarks range from simple calibration blocks to complex mechanical assemblies like planetary gear stages. They serve as both evaluation targets for agentic workflows and reference modeling patterns for developers.

### Purpose and Scope

Benchmarks in this repository provide a standardized way to measure an agent's ability to translate natural language requirements into valid, functional CAD code using the `build123d` library [README.md:25-25](). Each benchmark includes a specific natural language prompt, a set of verifiable geometric test cases, and a reference GIF preview for visual confirmation [README.md:3-3](), [README.md:41-62]().

Because benchmark assets (STEP files, GLBs, and GIFs) are binary-heavy, they are managed via **Git LFS** [.gitattributes:1-20](). By default, these are excluded from lightweight clones to keep the repository size manageable; developers must explicitly pull them for local testing [scripts/test/test-docs.sh:10-14]().

### Benchmark Workflow

The interaction between the Natural Language Space (the prompt) and the Code Entity Space (the generated CAD script) follows a structured evaluation loop where the agent invokes CLI tools like `gen_step_part` to produce artifacts.

**Agent Evaluation Loop**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Benchmark Prompt"]
        B["Test Case Requirements"]
    end

    subgraph "CodeEntitySpace"
        C["gen_step_part / gen_step_assembly"]
        D["build123d Script"]
        E[".part.step / topology.json"]
    end

    A -->|"Agent interprets"| C
    C -->|"Executes"| D
    D -->|"Produces Artifacts"| E
    E -->|"Validated against"| B
```
**Sources:** [README.md:37-39](), [README.md:71-71](), [.gitattributes:18-20]()

### Task Catalog Overview

The benchmarks are organized by increasing difficulty to test different aspects of the CAD skill, such as hole patterns, chamfers, complex sweeps, and assembly constraints.

| # | Target | Key Features Tested |
|---|---|---|
| 1 | **Rectangular Calibration Block** | Centering, vertical through-holes, perimeter chamfers. |
| 2 | **Circular Flange** | Polar bolt-hole patterns, boss extrusions. |
| 5 | **Spiral Staircase** | Mathematical loops, polar arrays, z-axis translations. |
| 10 | **Planetary Gear Stage** | Complex assemblies, gear tooth geometry, component relationships. |

For a complete list of all ten tasks and their specific prompts, see [Benchmark Task Catalog](#13.1).

### Evaluation and Verification

Evaluation is performed by checking the generated artifacts against a "Design Ledger" of expected properties. This includes verifying the number of solids, bounding box dimensions, and the presence of specific features like holes or fillets. The harness uses specialized topology and mesh artifacts for these checks [.gitattributes:18-20]().

**Geometry Validation Mapping**

```mermaid
graph LR
    subgraph "ValidationLogic"
        V["scripts/common/validators.py"]
    end

    subgraph "CADArtifacts"
        STEP[".step file"]
        TOPO["topology.json"]
    end

    subgraph "SuccessCriteria"
        BB["Bounding Box Match"]
        HC["Hole Count Match"]
        CC["Chamfer/Fillet Check"]
    end

    STEP --> V
    TOPO --> V
    V --> BB
    V --> HC
    V --> CC
```
**Sources:** [README.md:71-72](), [.gitattributes:5-10](), [.gitattributes:19-20]()

For details on the specific pass/fail criteria and how visual previews are generated, see [Benchmark Evaluation Methodology](#13.2).

### Reference Modeling Patterns

Beyond evaluation, the benchmarks serve as a "Gold Set" of examples. Developers can use the benchmark source files to understand:
*   **Coordinate Conventions:** How to properly center parts and use the Y-up convention required by the generator contract.
*   **API Usage:** Best practices for using `gen_step_part` and `gen_step_assembly` to return valid part or assembly shapes [README.md:71-71]().
*   **Topology Referencing:** How stable `@cad[...]` references are generated for the benchmark models to enable follow-up edits.

**Sources:**
- [README.md:37-39]()
- [README.md:71-75]()
- [.gitattributes:1-20]()
- [scripts/test/test-docs.sh:10-15]()

---

# Page: Benchmark Task Catalog

# Benchmark Task Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [assets/text-to-cad-demo.gif](assets/text-to-cad-demo.gif)
- [scripts/test/test-docs.sh](scripts/test/test-docs.sh)

</details>



The `benchmarks/` directory contains a curated set of ten tasks designed to evaluate and guide LLM coding agents through the process of generating mechanical hardware [README.md:120-122](). These tasks serve as both a regression suite for the CAD skill and a reference library for modeling patterns, ranging from simple prismatic parts to multi-component assemblies with kinematic constraints.

## Overview and Execution

Benchmarks are defined in Markdown files that specify a natural language prompt and a set of test cases used for verification. Because these benchmarks often involve heavy binary artifacts (STEP, GLB, GIF), they are tracked via Git LFS [README.md:122-127]().

### Running an Agent Against a Benchmark
To execute a benchmark task, an agent typically follows this iteration loop:
1.  **Read Prompt**: Parse the requirement from the `benchmarks/*.md` file [README.md:133]().
2.  **Generate Source**: Create a Python script (usually using `build123d`) in a target directory [README.md:47]().
3.  **Regenerate Artifacts**: Invoke `gen_step_part` or `gen_step_assembly` to produce the STEP and GLB files [README.md:71]().
4.  **Validate**: Compare the generated geometry against the "Test Cases" table in the benchmark file (e.g., solid count, bounding box dimensions) [README.md:128-136]().

### Data Flow: Benchmark to Code Entity
The following diagram illustrates how a benchmark prompt is transformed into validated CAD entities within the system.

**Benchmark Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        B_MD["benchmarks/*.md"]
        PROMPT["Task Prompt"]
        TESTS["Test Case Table"]
    end

    subgraph "Code Entity Space"
        AGENT["LLM Agent"]
        PY_SRC["Python Source (build123d)"]
        GEN_STEP["gen_step_part / gen_step_assembly"]
        CAD_CORE["skills/cad/scripts/common/generation.py"]
        VAL["Test Runner / Validator"]
    end

    B_MD --> PROMPT
    B_MD --> TESTS
    PROMPT --> AGENT
    AGENT --> PY_SRC
    PY_SRC --> GEN_STEP
    GEN_STEP --> CAD_CORE
    CAD_CORE --> VAL
    TESTS -.->|"Reference"| VAL
```
Sources: [README.md:47-71](), [README.md:120-136](), [.gitattributes:1-15]()

---

## Task Catalog

The tasks are ordered by increasing geometric and structural complexity.

### 1. Rectangular Calibration Block
*   **Prompt**: Create a 100 x 60 x 20 mm block with four 8 mm vertical through-holes and a 2 mm top chamfer [README.md:133]().
*   **Difficulty**: Simple (Calibration).
*   **Verification**: 1 Solid, Bounding Box (100, 60, 20), Hole count (4).

### 2. Circular Flange
*   **Prompt**: Circular flange with a specific bolt-hole pattern [README.md:133]().
*   **Difficulty**: Simple (Patterning).
*   **Verification**: Polar array consistency, center bore diameter.

### 3. L-Bracket with Gusset
*   **Prompt**: Structural bracket with reinforcement [README.md:133]().
*   **Difficulty**: Moderate (Sketching/Boolean).
*   **Verification**: Gusset thickness, mounting hole alignment.

### 4. Hexagonal Standoff
*   **Prompt**: Internal/External threaded standoff [README.md:133]().
*   **Difficulty**: Moderate (Primitives).
*   **Verification**: Flat-to-flat width, internal bore depth.

### 5. Heat Sink
*   **Prompt**: Extruded fin array on a base plate [README.md:133]().
*   **Difficulty**: Moderate (Repetitive Features).
*   **Verification**: Fin count, surface area approximation.

### 6. Enclosure with Lid
*   **Prompt**: Two-part assembly with screw bosses [README.md:133]().
*   **Difficulty**: Advanced (Multi-part/Fit).
*   **Verification**: Solid count (2), clearance gap, alignment.

### 7. NEMA 17 Motor Mount
*   **Prompt**: Mounting plate for a standard NEMA 17 stepper motor [README.md:133]().
*   **Difficulty**: Advanced (Standards Compliance).
*   **Verification**: Bolt circle diameter (31mm), center pilot hole (22mm).

### 8. Spiral Staircase (Parametric)
*   **Prompt**: Helical step arrangement [README.md:133]().
*   **Difficulty**: Advanced (Mathematical/Loops).
*   **Verification**: Step count, total height, angular sweep.

### 9. Planetary Gear Stage
*   **Prompt**: Sun, planet, and ring gear assembly [README.md:133]().
*   **Difficulty**: Expert (Complex Geometry/Assemblies).
*   **Verification**: Gear mesh, tooth count per part, assembly hierarchy.

### 10. Robotic Arm Link
*   **Prompt**: Structural link with bearing seats and motor interface [README.md:133]().
*   **Difficulty**: Expert (Integration).
*   **Verification**: Weight reduction pockets, bearing fit tolerances.

---

## Technical Implementation of Benchmarks

Benchmarks utilize the `skills/cad` common library to perform geometric queries for verification.

**Benchmark Verification Logic**
```mermaid
graph LR
    subgraph "Verification Utilities"
        VAL_MOD["scripts/common/validators.py"]
        STEP_SCENE["scripts/common/step_scene.py"]
    end

    subgraph "Target Artifacts"
        STEP_FILE[".step file"]
        GLB_FILE[".glb file"]
    end

    STEP_FILE --> STEP_SCENE
    STEP_SCENE -->|"Extract Solids"| VAL_MOD
    STEP_SCENE -->|"Measure BBox"| VAL_MOD
    VAL_MOD -->|"Compare"| RESULTS["Pass/Fail"]
```
Sources: [README.md:71](), [README.md:120-128]()

### Key Classes and Functions
*   `gen_step_part`: The primary entry point for generating single-part benchmarks [README.md:71]().
*   `gen_step_assembly`: Used for complex benchmarks like the Planetary Gear Stage or Enclosure [README.md:71]().
*   `scripts/common/validators.py`: Contains the logic for checking solid counts and bounding boxes against the benchmark spec.

### Asset Storage
Benchmark assets are stored in the `benchmarks/` directory. To save bandwidth, these are not pulled by default. Users must run `git lfs pull --include="benchmarks/**"` to view the reference GIFs and STEP files locally [README.md:122-127]().

Sources: [README.md:120-143](), [.gitattributes:1-15]()

---

# Page: Benchmark Evaluation Methodology

# Benchmark Evaluation Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [assets/text-to-cad-demo.gif](assets/text-to-cad-demo.gif)
- [scripts/test/test-docs.sh](scripts/test/test-docs.sh)

</details>



The benchmark evaluation methodology provides a structured framework for assessing the performance of LLM coding agents in generating valid CAD geometry. This system uses a combination of deterministic geometric property validation and visual verification to ensure that generated models meet the design intent described in natural language prompts.

### Overview of Assessment
Benchmarks are stored in the `benchmarks/` directory as Markdown files containing the task description and a tabular test-case format [README.md:120-127](). The evaluation loop compares the artifacts produced by the CAD skill (STEP, GLB, and topology data) against these predefined constraints.

## Tabular Test-Case Format

Each benchmark task includes a "Validation" section containing a table of geometric expectations. This format allows the evaluation harness to parse specific requirements that the generated `gen_step()` function must satisfy.

| Property | Description | Implementation Source |
| :--- | :--- | :--- |
| **Solid Count** | The number of distinct solid bodies in the part or assembly. | `skills/cad/scripts/common/validators.py` |
| **Bounding Box** | The [min, max] extents in X, Y, and Z axes (in mm). | `skills/cad/scripts/common/validators.py` |
| **Hole Count** | Number of cylindrical interior faces (subtractive features). | `skills/cad/scripts/common/validators.py` |
| **Chamfer/Fillet** | Presence of specific transition geometry on edges. | `skills/cad/scripts/common/validators.py` |

Sources: [README.md:128-136](), [README.md:71-71]()

## Pass/Fail Criteria

The evaluation engine applies a strict multi-stage validation policy to the generated artifacts.

### 1. Geometric Property Validation
The system first extracts topological data from the generated `.step` file and the associated `topology.json`. 
- **Bounding Box Check**: Validates that the model fits within the specified dimensions (e.g., 100 x 60 x 20 mm) within a tolerance.
- **Feature Counts**: Uses the `SelectorBundle` logic to count specific geometry types like holes or faces.
- **Negative Checks**: The validator ensures no "extra" geometry exists that wasn't requested in the prompt, such as stray sketches or construction planes left in the final export.

### 2. Topological Integrity
The harness verifies that the `topology.bin` and `topology.json` files are correctly generated in the hidden `.part.step/` directory [.gitattributes:18-20](). These files must contain valid UUIDs for every face, edge, and vertex to support future `@cad[...]` references [README.md:37-39]().

Sources: [.gitattributes:1-21](), [README.md:38-40](), [README.md:71-71]()

## Visual Verification and GIF Generation

While geometric checks are deterministic, visual verification is used for qualitative assessment (e.g., "does the planetary gear stage rotate correctly?").

### GIF Preview Pipeline
The system generates orbit GIFs for every benchmark to provide a quick reference for human reviewers [README.md:3-3]().

**Figure 1: Generation to Preview Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Prompt (Markdown)"] --> ["Agent Action"]
    end

    subgraph "Code Entity Space"
        ["Agent Action"] --> ["gen_step() in Python Source"]
        ["gen_step() in Python Source"] --> ["gen_step_part CLI"]
        ["gen_step_part CLI"] --> ["scripts/snapshot CLI"]
        ["scripts/snapshot CLI"] --> ["benchmark_XX.gif"]
    end
```

Sources: [README.md:3-3](), [README.md:120-127](), [README.md:100-118]()

### Implementation Details
- **Snapshot Tool**: The `scripts/snapshot` tool (referenced as a CAD skill capability) captures high-quality PNGs of the model from multiple angles.
- **Orbit Generation**: These PNGs are then sequenced into an animated GIF. The GIF assets are tracked via Git LFS to keep the repository size manageable [.gitattributes:2-14]().
- **Visual Consistency**: The snapshots ensure lighting and materials are consistent across all benchmark results, making it easier to spot regressions in geometry generation [README.md:3-3]().

## Data Flow: Evaluation Loop

The following diagram illustrates how the system transitions from a natural language prompt to a validated code entity.

**Figure 2: Benchmark Iteration Flow**
```mermaid
sequenceDiagram
    participant B as ["Benchmark Task"]
    participant A as ["LLM Agent (Claude/Codex)"]
    participant C as ["CAD Skill (skills/cad)"]
    participant V as ["Validator (scripts/common/validators)"]

    B->>A: Provides Prompt & Test Cases
    A->>C: Writes gen_step() code
    C->>C: Executes CAD Engine
    C->>V: Sends Generated Topology & STEP
    V->>V: Checks Bounding Box
    V->>V: Checks Feature Counts
    V-->>A: Return Pass/Fail + Errors
    Note over A,V: Iteration continues until Pass
```

Sources: [README.md:37-57](), [README.md:92-94](), [README.md:120-127]()

---

# Page: Documentation Site (docs/)

# Documentation Site (docs/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [assets/text-to-cad-demo.gif](assets/text-to-cad-demo.gif)
- [scripts/test/test-docs.sh](scripts/test/test-docs.sh)

</details>



The `docs/` directory contains a Next.js-based documentation site that serves as the public portal for the **CAD Skills** suite. It provides a landing page for developers, integration guides for LLM coding agents, and an interactive "Hero" 3D viewer that demonstrates the system's ability to render complex assemblies generated from natural language.

## Purpose and Scope

The documentation site is designed to bridge the gap between the low-level Python CAD kernels and the high-level developer experience. It emphasizes the `skills.sh` CLI integration, allowing users to quickly add CAD capabilities to their local AI agents [README.md:88-98]().

Key features of the site include:
- **Agent Integration Hub**: Lists supported coding agents like Claude Code, Cursor, and Windsurf, linking them to their respective configuration rules.
- **Skill Directory**: High-level summaries of the core subsystems: CAD, Render, step.parts, URDF, SRDF, SDF, and SendCutSend [README.md:69-81]().
- **Hero 3D Viewer**: A high-performance 3D viewport on the landing page that renders a planetary gear assembly, demonstrating the integration of shared viewer logic.
- **Installation CLI**: Promotes the primary entry point for users: `npx skills install earthtojake/text-to-cad` [README.md:92-94]().

## System Architecture

The site is built with Next.js using the App Router and is deployed via Vercel. It leverages a shared codebase with the `packages/cadjs` and `skills/render` subsystems by aliasing internal packages during the build process.

### Site Structure and Navigation
The site utilizes a standard Next.js layout with a custom theme initialization script to prevent "dark mode flicker" during page loads. It manages theme state via the `cad-skills-theme-v2` localStorage key. The site configuration is centralized to handle SEO, social previews, and navigation links.

For details, see [Site Structure and Navigation](#14.1).

### Hero 3D Viewer and @render-viewer Integration
The landing page features a specialized component that loads a pre-rendered STEP-derived GLB file (`planetary_gear_assembly.step.glb`). This component utilizes the `StepModuleRuntime` animation system and core rendering APIs like `buildCadScene` and `fitCameraToScene` shared with the internal CAD Viewer.

For details, see [Hero 3D Viewer and @render-viewer Integration](#14.2).

## Documentation Data Flow

The following diagram illustrates how the documentation site interfaces with the broader repository and external agent ecosystems.

### Natural Language to Site Content
| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Skill Config** | `skillGroups` | Maps human-readable skill names to their GitHub source paths. |
| **Agent Registry** | `supportedAgents` | Defines the list of compatible LLM agents and their icons. |
| **Site Config** | `siteConfig` | Centralized metadata for SEO and social previews. |

### Build and Alias Pipeline
The site bridges the "Code Entity Space" of the viewer by aliasing the internal `cadjs` package and `three.js` dependencies to ensure version consistency across the documentation and the rendering engine.

```mermaid
graph TD
    subgraph "docs/ (Next.js App)"
        A["next.config.ts"] -- "turbopack.resolveAlias" --> B["cadjs"]
        A -- "resolveAlias" --> C["three/examples"]
        D["HeroStepRender"] -- "uses" --> B
    end

    subgraph "packages/cadjs/src"
        E["buildCadScene"]
        F["StepModuleRuntime"]
    end

    B -.-> E
    B -.-> F

    subgraph "External"
        G["skills.sh CLI"] -- "npx skills install" --> H["Agent Workspace"]
        I["Vercel"] -- "npm run build" --> A
    end
```
**Sources:** [README.md:93-94](), [scripts/test/test-docs.sh:15-15]()

## Deployment and Configuration

The site is configured for Vercel deployment, utilizing `@vercel/analytics` for performance monitoring.

### Asset Management and Git LFS
Because the documentation site includes heavy 3D assets for the Hero viewer, it utilizes Git LFS for binary storage. Specifically, GLB files located in `docs/public/hero/` are tracked via LFS to keep the main repository history light [ .gitattributes:15-15](). The documentation test suite includes a check to ensure these LFS assets are correctly pulled before running build validation [scripts/test/test-docs.sh:10-14]().

### Development Configuration
- **External Directory**: Next.js is configured to allow imports from outside the `docs/` root (specifically to access `packages/` and `skills/`) to share logic with the main viewer.
- **Turbopack**: The `turbopack.root` is set to the repository root to ensure that aliased imports like `cadjs` are correctly resolved during development and build.
- **LFS Integration**: The build pipeline explicitly pulls LFS assets for the `docs/public/hero/` path to ensure the 3D models are available for the production bundle [scripts/test/test-docs.sh:12-12]().

**Sources:** [.gitattributes:1-20](), [scripts/test/test-docs.sh:1-16](), [README.md:18-24]()

---

# Page: Site Structure and Navigation

# Site Structure and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [assets/text-to-cad-demo.gif](assets/text-to-cad-demo.gif)
- [scripts/test/test-docs.sh](scripts/test/test-docs.sh)
- [scripts/viewer/sync-cad-viewer-repo.sh](scripts/viewer/sync-cad-viewer-repo.sh)

</details>



This section details the architectural implementation of the `docs/` site, a Next.js-based documentation portal and landing page for the Text-to-CAD harness. It covers the layout orchestration, theme management, and external integrations used to provide a public-facing interface for the CAD skills ecosystem.

## Root Layout and App Router

The documentation site utilizes the Next.js App Router. The `RootLayout` serves as the entry point, wrapping all pages in a `TooltipProvider` for UI consistency and an `Analytics` component for Vercel-based usage tracking [docs/src/app/layout.tsx:101-119]().

The layout is responsible for:
- Injecting the **Theme Initialization Script** to prevent flash-of-unstyled-content (FOUC) [docs/src/app/layout.tsx:109-113]().
- Managing site-wide **Metadata** via the `siteConfig` object [docs/src/app/layout.tsx:50-99]().
- Defining global styles through `globals.css` [docs/src/app/layout.tsx:6]().

### Metadata and Site Configuration
The `siteConfig` object centralizes the site's identity, including its name ("CAD Skills"), SEO keywords, and description [docs/src/lib/site.ts:16-29](). It dynamically resolves the site origin based on the `NEXT_PUBLIC_SITE_URL` environment variable, falling back to `https://www.texttocad.dev` [docs/src/lib/site.ts:1-14]().

**Site Configuration Mapping**
| Key | Value / Source | Purpose |
| :--- | :--- | :--- |
| `name` | "CAD Skills" | Brand name used in titles and headers [docs/src/lib/site.ts:17](). |
| `title` | `SITE_TITLE` | SEO title template including description [docs/src/lib/site.ts:4,18](). |
| `description` | `SITE_DESCRIPTION` | Summary of the agent skills collection [docs/src/lib/site.ts:3,19](). |
| `origin` | `normalizeOrigin()` | Base URL for canonical links and social previews [docs/src/lib/site.ts:28](). |

Sources: [docs/src/app/layout.tsx:50-99](), [docs/src/lib/site.ts:1-34]()

---

## Theme Management

The site implements a dark/light mode system that persists user preferences across sessions. It uses a specific localStorage key, `cad-skills-theme-v2`, to avoid collisions with other applications [docs/src/components/theme-toggle.tsx:11]().

### Flicker-Free Initialization
To prevent a "white flash" on page load for dark mode users, a blocking script is injected into the `<head>` using the `beforeInteractive` strategy [docs/src/app/layout.tsx:109-113]().

**Theme Initialization Logic (`themeScript`)**
1. Checks `localStorage` for the `cad-skills-theme-v2` key [docs/src/app/layout.tsx:23-32]().
2. Defaults to `dark` mode if no preference is found [docs/src/app/layout.tsx:34]().
3. Applies the `.dark` class to the `document.documentElement` and sets the `color-scheme` CSS property [docs/src/app/layout.tsx:19-22]().
4. Listens for system-level theme changes via `matchMedia` to update the UI if the user has not set a manual override [docs/src/app/layout.tsx:36-46]().

### ThemeToggle Component
The `ThemeToggle` component is a client-side button that toggles the `.dark` class on the root element and updates the `localStorage` value [docs/src/components/theme-toggle.tsx:14-27](). It uses `lucide-react` icons (`Sun`, `Moon`) to reflect the current state based on the presence of the `.dark` class [docs/src/components/theme-toggle.tsx:40-41]().

Sources: [docs/src/app/layout.tsx:15-48](), [docs/src/components/theme-toggle.tsx:1-47]()

---

## Navigation and Site Header

The site navigation is split into a server-side data fetcher (`SiteHeader`) and a client-side interactive layer (`SiteHeaderClient`).

### GitHub Integration
The `SiteHeader` performs a server-side fetch to the GitHub API to retrieve the current star count for the `earthtojake/text-to-cad` repository [docs/src/components/site-header.tsx:4-28]().
- **Caching**: The request is cached for 60 minutes using Next.js `revalidate` [docs/src/components/site-header.tsx:14]().
- **Display**: The star count is formatted using `Intl.NumberFormat` and displayed within the GitHub link button in the client component [docs/src/components/site-header-client.tsx:28-30, 127-131]().

### Header Structure
The `SiteHeaderClient` provides:
- **Logo/Home Link**: Navigates back to the landing page [docs/src/components/site-header-client.tsx:70-77]().
- **Primary Nav**: Anchors to `#skills` and `#installation` sections [docs/src/components/site-header-client.tsx:79-96]().
- **External Links**: A link to the GitHub repository and social links [docs/src/components/site-header-client.tsx:99-133]().
- **Version Display**: Renders the current package version from `package.json` with a link to GitHub releases [docs/src/components/site-header-client.tsx:32-51, 95]().

**Header Data Flow**
```mermaid
graph TD
    subgraph "Server Space (Next.js)"
        SH["SiteHeader (docs/src/components/site-header.tsx)"]
        GAPI["GitHub API (api.github.com)"]
        PJ["package.json"]
    end

    subgraph "Client Space (Browser)"
        SHC["SiteHeaderClient (docs/src/components/site-header-client.tsx)"]
        TT["ThemeToggle (docs/src/components/theme-toggle.tsx)"]
        LST["localStorage (cad-skills-theme-v2)"]
    end

    GAPI -- "JSON stargazers_count" --> SH
    PJ -- "version" --> SH
    SH -- "githubStars & version props" --> SHC
    SHC -- "render" --> TT
    TT -- "getItem / setItem" --> LST
```
Sources: [docs/src/components/site-header.tsx:1-38](), [docs/src/components/site-header-client.tsx:1-143](), [docs/src/components/theme-toggle.tsx:11-27]()

---

## Deployment and Assets

### Vercel Configuration
The site is deployed via Vercel, utilizing the `deploy-vercel-app.sh` script for production rollouts [docs/.github/workflows/deploy-docs.yml:85-88]().
- **Analytics**: Integrated via `@vercel/analytics/next` in the `RootLayout` [docs/src/app/layout.tsx:3, 115]().
- **Ref Restrictions**: The deployment workflow restricts builds to source refs (e.g., `develop` or release source commits) because the `main` branch drops the `docs/` and `packages/` directories required for the build [docs/.github/workflows/deploy-docs.yml:3-13, 51-63]().
- **LFS Integration**: Assets such as the planetary gear assembly and demo GIFs are tracked via Git LFS [.gitattributes:2-20](). The test suite ensures LFS files are pulled before verification [scripts/test/test-docs.sh:10-14]().

### Social and Favicons
The site defines a comprehensive set of icons, including standard favicons, Apple touch icons, and a specialized social preview showing the planetary gear assembly [docs/src/app/layout.tsx:76-86]().

**Site Structure to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Landing Page"
        "Site Config"
        "Theme State"
        "Header Navigation"
        "Deployment Logic"
    end

    subgraph "Code Entity Space"
        ROOT["RootLayout (docs/src/app/layout.tsx)"]
        SCONF["siteConfig (docs/src/lib/site.ts)"]
        THEME["themeScript (docs/src/app/layout.tsx)"]
        SHC["SiteHeaderClient (docs/src/components/site-header-client.tsx)"]
        VDEPL["deploy-vercel-app.sh (scripts/github-workflows/deploy-vercel-app.sh)"]
    end

    "Landing Page" --> ROOT
    "Site Config" --> SCONF
    "Theme State" --> THEME
    "Header Navigation" --> SHC
    "Deployment Logic" --> VDEPL
```

Sources: [docs/src/app/layout.tsx:1-99](), [docs/src/lib/site.ts:16-29](), [.github/workflows/deploy-docs.yml:1-89](), [.gitattributes:1-21](), [scripts/test/test-docs.sh:1-16]()

---

# Page: Hero 3D Viewer and @render-viewer Integration

# Hero 3D Viewer and @render-viewer Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package.json)

</details>



The Hero 3D Viewer is a specialized implementation of the CAD rendering pipeline designed for the documentation site's landing page. It showcases high-performance 3D visualization and complex kinematic animations by integrating the `cadjs` library (aliased as `@render-viewer` in the main CAD Explorer) into a Next.js environment.

## System Architecture and Integration

The Hero viewer bridges the Next.js documentation frontend with the core rendering logic located in `skills/cad-viewer/scripts/viewer/packages/cadjs`. This is achieved through a combination of Turbopack aliasing and specialized API routes.

### Package Configuration
The core rendering logic is housed in the `cadjs` package, which provides reusable CAD render/viewer runtimes for documentation, the CAD Viewer, and generated snapshot assets [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:2-6](). It relies on `three` for 3D rendering and `meshoptimizer` for geometry compression [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:30-31]().

### Data Flow Diagram: Hero Component Initialization
The following diagram illustrates how the `HeroStepRender` component initializes the 3D scene by fetching assets and invoking the rendering API.

"Hero Component Initialization"
```mermaid
graph TD
    subgraph "Next.js Frontend [docs/src/components]"
        A["HeroStepRender.tsx"]
        B["createHeroStepParameterRuntime()"]
    end

    subgraph "API Routes / Static Assets [docs/src/app/api]"
        C["/api/hero-step"]
        D["/api/hero-step-module"]
        E["planetary_gear_assembly.step.glb"]
        F["planetary_gear_assembly.step.js"]
    end

    subgraph "cadjs/src Library [packages/cadjs/src]"
        G["buildModel()"]
        H["renderModel()"]
        I["loadSource()"]
    end

    A -- "Fetch" --> C
    C -- "307 Redirect" --> E
    E -- "ArrayBuffer" --> G
    
    A -- "Fetch" --> D
    D -- "307 Redirect" --> F
    F -- "Import" --> I
    
    I -- "StepModuleDefinition" --> B
    B -- "StepParameterRuntime" --> A
    G -- "ModelGroup" --> H
    H -- "Three.js Objects" --> A
```
Sources: [docs/src/components/hero-step-render.tsx:12-20](), [docs/src/components/hero-step-render.tsx:162-192](), [docs/src/app/api/hero-step/route.ts:3-8](), [docs/src/app/api/hero-step-module/route.ts:3-8](), [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:6-18]()

## HeroStepRender Implementation

The `HeroStepRender` component is the primary entry point for the 3D hero section. It manages the Three.js lifecycle, including scene creation, lighting, and the animation loop.

### Key Lifecycle Functions
- **`buildWorkbenchTheme(scheme)`**: Generates a theme object compatible with the renderer by cloning the "workbench" preset and applying custom palette colors for dark/light modes. It configures `materials`, `edges`, `background`, and `lighting` (including `ambient` and `directionalLights`) [docs/src/components/hero-step-render.tsx:98-160]().
- **`createHeroStepParameterRuntime(definition, parameterUrl)`**: Initializes the animation state machine. It selects the `meshCycle` animation by default and sets the initial `parameterValues` using `normalizeStepModuleParameterValues` [docs/src/components/hero-step-render.tsx:162-192]().
- **`advanceStepParameterRuntime(runtime, deltaSeconds)`**: Updates the animation state. It calculates the `nextElapsed` time using `GEAR_MESH_ANIMATION_SPEED` and calls the `animation.update` function defined in the step module to drive parameter values [docs/src/components/hero-step-render.tsx:194-233]().

### Rendering APIs
The component utilizes core APIs from `cadjs`:
- **`buildModel`**: Processes the GLB buffer to create the Three.js scene structure [docs/src/components/hero-step-render.tsx:12-13]().
- **`renderModel`**: Handles the actual drawing and material application within the Three.js context [docs/src/components/hero-step-render.tsx:14]().
- **`loadSource`**: Fetches and parses the `.step.js` sidecar file [docs/src/components/hero-step-render.tsx:15]().

Sources: [docs/src/components/hero-step-render.tsx:1-20](), [docs/src/components/hero-step-render.tsx:98-233](), [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:7-19]()

## Kinematic Animation System

The planetary gear animation is driven by a "Step Module"—a JavaScript file that defines parameters, features, and an update loop.

### Planetary Gear Logic (`planetary_gear_assembly.step.js`)
The hero animation simulates a fixed-ring planetary gear set with the following properties:
- **Sun Teeth**: 24 [docs/public/hero/planetary_gear_assembly.step.js:5]()
- **Planet Teeth**: 18 [docs/public/hero/planetary_gear_assembly.step.js:6]()
- **Ring Teeth**: 60 [docs/public/hero/planetary_gear_assembly.step.js:7]()
- **Carrier Ratio**: Derived as `SUN_TEETH / (SUN_TEETH + RING_TEETH)` [docs/public/hero/planetary_gear_assembly.step.js:9]().

The `update` function in the module calculates the rotation and translation of each component based on the `drive` and `explode` parameters:
1. **Sun Gear**: Rotates by the `drive` angle and translates along Z by the `lift` (explode) value [docs/public/hero/planetary_gear_assembly.step.js:167-172]().
2. **Carrier**: Rotates by `sunAngle * CARRIER_RATIO_FIXED_RING` [docs/public/hero/planetary_gear_assembly.step.js:173-178]().
3. **Planet Gears**: Calculate spin relative to the carrier to maintain meshing contact: `-(SUN_TEETH / PLANET_TEETH) * (sunAngle - carrierAngle)` [docs/public/hero/planetary_gear_assembly.step.js:129](). They also translate radially based on `explode` [docs/public/hero/planetary_gear_assembly.step.js:180-189]().

### Animation State Mapping
The system maps high-level "Natural Language" concepts (like "Explode" or "Mesh Highlight") to specific code entities and effects.

"Kinematic State Mapping"
```mermaid
graph LR
    subgraph "UI / Parameter Space [HeroStepRender.tsx]"
        P1["'drive' (0-1260°)"]
        P2["'explode' (0-1)"]
        P3["'viewMode' (cutaway)"]
    end

    subgraph "StepModule Runtime [planetary_gear_assembly.step.js]"
        E1["effects.transform('sun', ...)"]
        E2["effects.transform(PLANETS, ...)"]
        E3["effects.style('ring', { opacity })"]
        E4["effects.highlight(...)"]
    end

    subgraph "Three.js Scene [cadjs/src/glb]"
        T1["modelGroup"]
        T2["planetary-gear-orbit-guide"]
    end

    P1 --> E1
    P1 --> E2
    P2 --> E1
    P2 --> E2
    P3 --> E3
    E1 --> T1
    E2 --> T1
    T2 -- "rotation.z" --> P1
```
Sources: [docs/public/hero/planetary_gear_assembly.step.js:124-201](), [docs/src/components/hero-step-render.tsx:43-59]()

## Asset Routing and Static Files

The hero viewer relies on two primary assets located in the `docs/public/hero/` directory:
1. **`planetary_gear_assembly.step.glb`**: The binary geometry file containing the meshes for the sun, planets, carrier, and ring gear [docs/public/hero/planetary_gear_assembly.step.glb:1](). It includes a `STEP_topology` extension which is validated for version consistency [docs/scripts/check-hero-step-assets.mjs:21-28]().
2. **`planetary_gear_assembly.step.js`**: The sidecar logic file defining the assembly manifest, parameters (drive, explode, ringVisible, etc.), and animation functions [docs/public/hero/planetary_gear_assembly.step.js:53-108]().

To maintain a clean URL structure, the site provides API routes that redirect to these assets:
- `/api/hero-step` $\rightarrow$ `/hero/planetary_gear_assembly.step.glb` [docs/src/app/api/hero-step/route.ts:3-8]()
- `/api/hero-step-module` $\rightarrow$ `/hero/planetary_gear_assembly.step.js` [docs/src/app/api/hero-step-module/route.ts:3-8]()

Sources: [docs/src/app/api/hero-step/route.ts:1-9](), [docs/src/app/api/hero-step-module/route.ts:1-9](), [docs/scripts/check-hero-step-assets.mjs:1-31](), [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:1-35]()

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/viewer/sync-cad-viewer-repo.sh](scripts/viewer/sync-cad-viewer-repo.sh)

</details>



This section provides an overview of the automation and branch strategy that governs the development and release of the text-to-cad harness. The system uses a dual-branch architecture (`develop` and `main`) to balance developer experience (using symlinks) with production reliability (using bundled, self-contained assets).

## Branch Architecture and Strategy

The repository operates on a strict branch separation policy to ensure that the "Natural Language Space" of coding agents can interact with a stable "Code Entity Space."

*   **`develop`**: The primary branch for active development. It uses a **development layout** where shared code in `packages/` is symlinked into various `skills/` and the `viewer/` to allow for immediate feedback during editing [CONTRIBUTING.md:128-135]().
*   **`main`**: The production-ready branch. It uses a **release layout** where all symlinks are replaced by physical copies of their targets via the bundling process [CONTRIBUTING.md:173-182](). This branch is publish-only and should never be pushed to directly [CONTRIBUTING.md:188-189]().
*   **`build-test`**: A rehearsal branch used by the `Release` workflow to validate production bundles before they are merged into `main` [.github/workflows/release.yml:25-32]().

### Development vs. Production Layouts

| Feature | Development (`develop`) | Production (`main`) |
| :--- | :--- | :--- |
| **Code Sharing** | Symlinks via `setup-symlinks.sh` | Physical copies via `bundle.sh` |
| **Viewer** | Source-mapped Vite dev server | Minified assets in `viewer/dist` |
| **Validation** | `setup-symlinks.sh --check` | `check-builds.sh` |
| **Dependencies** | `requirements-dev.txt` | Skill-local `requirements.txt` |

**Sources:** [CONTRIBUTING.md:17-30](), [CONTRIBUTING.md:153-156](), [CONTRIBUTING.md:186-189]()

## GitHub Actions Workflows

The automation suite is divided into three primary functional areas: testing, release orchestration, and documentation deployment.

### Workflow Orchestration

```mermaid
graph TD
    subgraph "CI Pipeline (test.yml)"
        A["Push to develop"] --> B["check-version.sh"]
        B --> B1["setup-symlinks.sh --check"]
        B1 --> B2["scripts/test/test.sh"]
    end

    subgraph "Release Pipeline (release.yml)"
        C["workflow_dispatch"] --> D["bump-version.sh"]
        D --> E["sync-version.mjs"]
        E --> F["Release PR to develop"]
        F -- "Auto-merge" --> G["Publish Job"]
        G --> H["bundle.sh --clean"]
        H --> I["Production Release (main)"]
    end
```
**Sources:** [.github/workflows/release.yml:4-52](), [.github/workflows/release.yml:126-130](), [CONTRIBUTING.md:153-156]()

### Workflow Definitions

*   **Release (`release.yml`)**: A unified workflow that handles both release preparation and publishing. It manages version bumping (via `bump-version.sh`), metadata synchronization (via `sync-version.mjs`), and the final production bundling [.github/workflows/release.yml:110-140]().
*   **Deploy Docs (`deploy-docs.yml`)**: Deploys the Next.js documentation site to Vercel. Crucially, this must run from a **source ref** (like `develop` or a release source commit) because the `main` branch drops the `docs/` and `packages/` directories required for the build [.github/workflows/deploy-docs.yml:3-13]().
*   **Sync CAD Viewer**: While not a GitHub Action, `sync-cad-viewer-repo.sh` is used to mirror the `viewer/` source into the standalone `cad-viewer` repository, dereferencing symlinks into real directories [scripts/viewer/sync-cad-viewer-repo.sh:4-15]().

**Sources:** [.github/workflows/release.yml:1-60](), [.github/workflows/deploy-docs.yml:51-63]()

## Release Lifecycle and Gates

The release process is protected by several "gates" to prevent broken builds from reaching `main`.

1.  **Version Gate**: `check-version.sh` ensures that the version in `VERSION` has been incremented relative to both the `main` branch and the latest Git tag [.github/workflows/release.yml:141-155]().
2.  **Symlink Gate**: `setup-symlinks.sh --check` ensures that the development branch maintains its expected symlink structure and hasn't drifted into a "bundled" state [.github/workflows/release.yml:157-158]().
3.  **Publish Source Gate**: The `Publish` job within `release.yml` performs a "generated merge commit" to `main`. It ensures the production bundle is committed while preserving the source history from `develop` as a parent commit [.github/workflows/release.yml:235-248]().

For a detailed walkthrough of the release steps, see **[Release Workflow: develop → main](#15.1)**.

**Sources:** [.github/workflows/release.yml:141-158](), [scripts/viewer/sync-cad-viewer-repo.sh:229-232]()

## Bundling and Vercel Deployment

The bundling process transforms the modular development environment into a set of self-contained skills and a static viewer.

### The Bundling Pipeline

```mermaid
graph LR
    subgraph "Source Space (develop)"
        P["packages/*"]
        V["viewer/"]
        S["skills/*"]
    end

    subgraph "Bundling (bundle.sh --clean)"
        B1["Dereference Symlinks"]
        B2["Copy Package Sources"]
        B3["Vite Production Build"]
    end

    subgraph "Production Space (main)"
        S_PROD["skills/ (Self-Contained)"]
        V_DIST["skills/cad-viewer/scripts/viewer/dist"]
    end

    P -- "Copy to Skill" --> S_PROD
    S -- "Physical Copy" --> S_PROD
    V -- "Build & Copy" --> V_DIST
```
**Sources:** [CONTRIBUTING.md:123-140](), [scripts/viewer/sync-cad-viewer-repo.sh:229-236]()

### Vercel Configuration
The repository includes configuration for deploying the documentation and the CAD Viewer to Vercel. 
*   **Docs**: The documentation site is deployed using the Vercel CLI via `deploy-vercel-app.sh`, targeting a specific `VERCEL_DOCS_PROJECT_ID` [.github/workflows/deploy-docs.yml:73-89]().
*   **Viewer**: The viewer's Vercel deployment handles asset hosting and is referenced in the release process for publishing the production runtime.

For technical details on the symlink-to-physical-copy transformation and the isolation rules, see **[Bundling, Symlinks, and Skill Isolation](#15.2)**.

**Sources:** [.github/workflows/deploy-docs.yml:85-88](), [scripts/viewer/sync-cad-viewer-repo.sh:4-15]()

---

# Page: Release Workflow: develop → main

# Release Workflow: develop → main

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [scripts/release/bump-version.sh](scripts/release/bump-version.sh)
- [scripts/release/check-version.sh](scripts/release/check-version.sh)
- [scripts/release/publish-github-release.sh](scripts/release/publish-github-release.sh)
- [scripts/release/sync-version.mjs](scripts/release/sync-version.mjs)
- [scripts/viewer/sync-cad-viewer-repo.sh](scripts/viewer/sync-cad-viewer-repo.sh)

</details>



The release workflow orchestrates the transition of the codebase from the development-centric layout (using symlinks for immediate feedback) to the production-centric layout (using physical copies and bundled assets) required for the `main` branch. This process ensures version consistency, validates production builds, and automates deployment to Vercel and GitHub Releases.

## Overview of the Release Lifecycle

The repository operates on a two-branch architecture: `develop` is the primary branch for feature work and agent interaction, while `main` is a publish-only branch containing flattened, production-ready artifacts [.github/workflows/release.yml:25-32]().

### Release Pipeline Stages

1.  **Prepare Release**: A manual workflow that bumps the canonical version and creates a release PR [.github/workflows/release.yml:170-185]().
2.  **Validation**: CI checks that enforce versioning rules and rehearse the production bundle [.github/workflows/test.yml:30-34]().
3.  **Publish**: The final workflow that constructs a generated merge commit, pushes to `main`, tags the release, and deploys [.github/workflows/release.yml:217-230]().

## 1. Release PR Workflow

The `Release` workflow initiates the release cycle. It is triggered via `workflow_dispatch` and targets a base branch (usually `develop`) [.github/workflows/release.yml:4-24]().

### Version Bumping and Synchronization
The workflow uses `scripts/release/bump-version.sh` to update the canonical version file at `VERSION` [.github/workflows/release.yml:123-129](). This file is the single source of truth for the entire project's versioning [scripts/release/bump-version.sh:6-7]().

After the bump, `scripts/release/sync-version.mjs` is executed to propagate this version to all derived metadata files [.github/workflows/release.yml:130](). It targets:
*   `package.json` and `package-lock.json` files across `docs/`, `packages/`, `viewer/`, and `skills/` [scripts/release/sync-version.mjs:12-38]().
*   Python `pyproject.toml` files in `packages/cadgen/`, `viewer/moveit2_server/`, and various skill subdirectories [scripts/release/sync-version.mjs:40-47]().
*   Plugin manifests like `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` [scripts/release/sync-version.mjs:27-28]().

### Release PR Construction
If changes are detected, the workflow creates or updates a release branch and opens a Pull Request [.github/workflows/release.yml:171-185](). This PR allows for final code review and triggers the `Test` workflow to validate the new version metadata.

**Sources:** [.github/workflows/release.yml:1-185](), [scripts/release/bump-version.sh:1-100](), [scripts/release/sync-version.mjs:1-60]()

## 2. Validation Gates

Before a release can be published, it must pass several automated gates.

### Version Consistency Checks
The `check-version.sh` script performs read-only validation of the versioning state. It ensures that:
*   The version in `VERSION` is semver-compliant [scripts/release/check-version.sh:12]().
*   With `--incremented-from`, it checks that the current version is strictly greater than the version at the specified REF (usually `origin/main` or the latest tag) [scripts/release/check-version.sh:13-14]().

### Production Bundle Rehearsal
The `Test` workflow includes a series of bundle checks [.github/workflows/test.yml:49-56](). This job:
1.  Executes `scripts/bundle/bundle.sh --check` to ensure generated outputs are in sync with sources [.github/workflows/test.yml:50]().
2.  Runs `scripts/bundle/bundle.sh --clean` to generate a production layout [.github/workflows/test.yml:53]().
3.  Executes `scripts/github-workflows/check-builds.sh --skip-bundle-check` to verify the production bundle layout is correct [.github/workflows/test.yml:56]().

**Sources:** [.github/workflows/test.yml:1-63](), [scripts/release/check-version.sh:1-57]()

## 3. Publish Job: The Final Release

The `publish` job in the `Release` workflow is the high-stakes automation that updates the `main` branch [.github/workflows/release.yml:217-230]().

### The Generated Merge Commit
The publish process constructs a specialized commit on the target branch:
1.  **Flattening**: The `bundle.sh` script (called during validation) replaces all development symlinks with physical file copies.
2.  **Commit Construction**: The workflow performs a merge of the `source_sha` (the commit from the release PR) into the `target_branch` [.github/workflows/release.yml:256-271]().
3.  **Ancestry**: It uses `git merge-base --is-ancestor` to ensure the `target_branch` (e.g., `main`) is already contained within the history of the `source_sha`, preventing regressions [.github/workflows/release.yml:251-254]().

### Release Automation Flow
The diagram below illustrates the association between the high-level workflow and the specific scripts/entities involved.

**Release Implementation Mapping**
```mermaid
graph TD
    subgraph "Natural Language: Release Phase"
        P1["1. Versioning"]
        P2["2. Validation"]
        P3["3. Deployment"]
    end

    subgraph "Code Entity: Scripts & Workflows"
        S1["scripts/release/bump-version.sh"]
        S2["scripts/release/sync-version.mjs"]
        S3["scripts/release/check-version.sh"]
        S4["scripts/bundle/bundle.sh"]
        S5["scripts/release/publish-github-release.sh"]
        W1[".github/workflows/release.yml"]
    end

    P1 -.-> S1
    P1 -.-> S2
    P2 -.-> S3
    P2 -.-> S4
    P3 -.-> S5
    W1 -- "orchestrates" --> S1
    W1 -- "orchestrates" --> S2
    W1 -- "orchestrates" --> S5
```
**Sources:** [.github/workflows/release.yml:1-300](), [scripts/release/sync-version.mjs:1-50](), [scripts/release/publish-github-release.sh:1-50]()

## 4. Deployment and Distribution

Once the `main` branch is updated, the workflow triggers external deployments and tags.

### Vercel and Docs Deployment
The `Deploy Docs` workflow (`.github/workflows/deploy-docs.yml`) is triggered to update the production site [.github/workflows/deploy-docs.yml:1-13](). It requires a source ref (never `main`) because the publish tree drops the `docs/` and `packages/` source directories required for the build [.github/workflows/deploy-docs.yml:49-63]().

### GitHub Releases
The `scripts/release/publish-github-release.sh` script is called to:
1.  Verify the version is greater than the latest local semver tag [scripts/release/publish-github-release.sh:23]().
2.  Create and push an immutable git tag for the version [scripts/release/publish-github-release.sh:24]().
3.  Create a GitHub Release using `gh release create` with auto-generated notes based on the commit delta [scripts/release/publish-github-release.sh:162-166]().

**Publish Process Data Flow**
```mermaid
graph TD
    Dispatch["workflow_dispatch"] --> Bump["bump-version.sh"]
    Bump --> Sync["sync-version.mjs"]
    Sync --> PR["Create Release PR"]
    PR -- "Merge" --> Publish["Publish Job"]
    
    subgraph "Release Execution"
        Publish --> Ancestry["git merge-base --is-ancestor"]
        Ancestry --> Tag["publish-github-release.sh"]
        Tag --> DeployDocs[".github/workflows/deploy-docs.yml"]
        Tag --> Vercel["Vercel Deployment"]
    end
```

**Sources:** [.github/workflows/release.yml:217-300](), [.github/workflows/deploy-docs.yml:1-89](), [scripts/release/publish-github-release.sh:1-168]()

## Summary of Release Scripts

| Script | Purpose |
| :--- | :--- |
| `bump-version.sh` | Bumps or sets the canonical version in the `VERSION` file [scripts/release/bump-version.sh:37](). |
| `sync-version.mjs` | Propagates version from `VERSION` to all `package.json` and `pyproject.toml` files [scripts/release/sync-version.mjs:53-56](). |
| `check-version.sh` | Validates `VERSION` format and ensures increments relative to a base ref [scripts/release/check-version.sh:12-14](). |
| `publish-github-release.sh` | Handles git tagging, pushing tags to remote, and creating GitHub Releases [scripts/release/publish-github-release.sh:20-25](). |
| `sync-cad-viewer-repo.sh` | Mirrors the `viewer/` source into the standalone `cad-viewer` repository [scripts/viewer/sync-cad-viewer-repo.sh:4-9](). |

**Sources:** [scripts/release/bump-version.sh:1-55](), [scripts/release/sync-version.mjs:1-50](), [scripts/release/check-version.sh:1-20](), [scripts/release/publish-github-release.sh:1-40](), [scripts/viewer/sync-cad-viewer-repo.sh:1-60]()

---

# Page: Bundling, Symlinks, and Skill Isolation

# Bundling, Symlinks, and Skill Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bundle/bundle.sh](scripts/bundle/bundle.sh)
- [scripts/bundle/lib/vendor.sh](scripts/bundle/lib/vendor.sh)
- [scripts/bundle/skills/bundle-cad-viewer.sh](scripts/bundle/skills/bundle-cad-viewer.sh)
- [scripts/bundle/skills/bundle-cad.sh](scripts/bundle/skills/bundle-cad.sh)
- [scripts/bundle/skills/bundle-implicit-cad.sh](scripts/bundle/skills/bundle-implicit-cad.sh)
- [scripts/dev/setup-symlinks.sh](scripts/dev/setup-symlinks.sh)
- [scripts/github-workflows/check-builds.sh](scripts/github-workflows/check-builds.sh)

</details>



The text-to-cad harness employs a dual-layout strategy to balance developer ergonomics with production reliability. In development, the repository uses a **Symlink Layout** to provide a "live" editing experience across packages. In production, it transitions to a **Physical Bundle Layout** where every skill is a self-contained, hermetically sealed unit ready for distribution to LLM agents.

## Dual Layout Architecture

The codebase alternates between two distinct filesystem states managed by specialized scripts.

### 1. Development Layout (Symlinks)
The development layout is established via `scripts/dev/setup-symlinks.sh` [scripts/dev/setup-symlinks.sh:1-21](). It links shared internal packages (like `packages/cadgen`) into the `scripts/packages/` directory of individual skills. This allows developers to edit shared logic and see immediate effects across all dependent skills without a build step.

### 2. Production Layout (Bundled)
The production layout is generated by `scripts/bundle/bundle.sh --clean` [scripts/bundle/bundle.sh:1-20](). This process replaces symlinks with physical copies of the source code. This is mandatory because agent environments (like Claude Code or GitHub Copilot) often run in restricted environments where symlinks to external directories are ignored or broken [scripts/github-workflows/check-builds.sh:62-72]().

### Layout Transition Flow

The following diagram illustrates how entities move from the shared `packages/` space into specific `skills/` during the bundling process.

**Diagram: Package to Skill Bundling Flow**
```mermaid
graph TD
    subgraph "Source Space"
        P_CADGEN["packages/cadgen"]
        P_IMPLICIT["packages/implicitjs"]
        P_CADJS["packages/cadjs"]
    end

    subgraph "Development (Symlinks)"
        S_CAD_DEV["skills/cad/scripts/packages/cadgen"]
        S_IMPLICIT_DEV["skills/implicit-cad/scripts/packages/implicitjs"]
        
        P_CADGEN -- "setup-symlinks.sh" --> S_CAD_DEV
        P_IMPLICIT -- "setup-symlinks.sh" --> S_IMPLICIT_DEV
    end

    subgraph "Production (Physical)"
        S_CAD_PROD["skills/cad/scripts/packages/cadgen"]
        S_IMPLICIT_PROD["skills/implicit-cad/scripts/packages/implicitjs"]
        
        P_CADGEN -- "rsync (bundle-cad.sh)" --> S_CAD_PROD
        P_IMPLICIT -- "rsync (bundle-implicit-cad.sh)" --> S_IMPLICIT_PROD
    end

    style S_CAD_DEV stroke-dasharray: 5 5
    style S_IMPLICIT_DEV stroke-dasharray: 5 5
```
**Sources:** [scripts/bundle/skills/bundle-cad.sh:104-106](), [scripts/bundle/skills/bundle-implicit-cad.sh:112-126](), [scripts/dev/setup-symlinks.sh:15-16](), [scripts/bundle/lib/vendor.sh:60-65]()

---

## Skill Isolation and Self-Containment

A core architectural invariant is **Skill Isolation**. At runtime, a skill must never import code from outside its own directory tree. This ensures that when a skill is installed into an agent's environment, it remains functional regardless of the presence of the rest of the repository.

### Enforcement Rules
1. **No Cross-Skill Imports**: A skill cannot reach into another skill's files; each gets its own generated copy of shared logic [scripts/bundle/skills/bundle-implicit-cad.sh:38-39]().
2. **Internalized Dependencies**: All shared packages must be bundled into the skill's local `scripts/packages/` directory [scripts/bundle/skills/bundle-cad.sh:24-25]().
3. **CI Validation**: Production bundle paths must contain **zero symlinks** to ensure compatibility with plugin managers that silently drop links [scripts/github-workflows/check-builds.sh:73-79]().

### Per-Skill Bundlers
The `scripts/bundle/bundle-skill.sh` script acts as a router that delegates bundling logic to specialized sub-scripts:

| Skill ID | Bundler Script | Primary Task |
| :--- | :--- | :--- |
| `cad` | `bundle-cad.sh` | Bundles `cadgen` and builds the headless `cadjs` snapshot runtime [scripts/bundle/skills/bundle-cad.sh:40-41](). |
| `implicit-cad` | `bundle-implicit-cad.sh` | Vendors `implicitjs`, `cadgen`, and builds the specialized implicit snapshot runtime [scripts/bundle/skills/bundle-implicit-cad.sh:18-40](). |
| `cad-viewer` | `bundle-cad-viewer.sh` | Builds the production Vite/React bundle and vendors `cadjs`/`cadgen` for the viewer backend [scripts/bundle/skills/bundle-cad-viewer.sh:14-21](). |

**Sources:** [scripts/bundle/skills/bundle-cad.sh:20-33](), [scripts/bundle/skills/bundle-cad-viewer.sh:14-21](), [scripts/bundle/skills/bundle-implicit-cad.sh:18-42]()

---

## The Vendoring Pipeline

Shared Python and JavaScript logic is "vendored" into skills using `rsync`. The `scripts/bundle/lib/vendor.sh` library provides the single source of truth for what files are included or excluded during this process.

### Excluded Patterns
To keep skill bundles lean, the following are stripped during vendoring [scripts/bundle/lib/vendor.sh:18-30]():
- `__pycache__`, `.pytest_cache`, and `*.pyc`
- `tests`, `__tests__`, and `test_*.py`
- `build` and `dist` directories
- Documentation (`*.md`)

### Headless Runtime Bundling
For skills requiring visual snapshots (like `cad` and `implicit-cad`), a headless browser runtime is built from the `packages/cadjs` entrypoint `headlessRenderEntry.js` [scripts/bundle/skills/bundle-cad.sh:22-23](). This ensures the snapshot tool and the web viewer render geometry identically.

**Diagram: Headless Runtime Construction**
```mermaid
graph TD
    subgraph "Shared Packages"
        ENTRY["cadjs/common/headlessRenderEntry.js"]
        CORE["cadjs/src/"]
    end

    subgraph "Build Process"
        ESB["esbuild (bundle_snapshot_runtime)"]
    end

    subgraph "Skill Runtime"
        RT_CAD["skills/cad/scripts/snapshot/runtime/"]
        RT_IMPL["skills/implicit-cad/scripts/snapshot/runtime/"]
    end

    ENTRY --> ESB
    CORE --> ESB
    ESB -- "build_snapshot_runtime" --> RT_CAD
    ESB -- "build_snapshot_runtime" --> RT_IMPL
```
**Sources:** [scripts/bundle/skills/bundle-cad.sh:88-92](), [scripts/bundle/skills/bundle-implicit-cad.sh:36-40](), [scripts/bundle/skills/bundle-cad.sh:133-134]()

---

## CI Enforcement and Verification

To prevent "split-brain" scenarios where the bundled code deviates from the source, CI runs rigorous checks using two primary gates:

### 1. `check-symlinks.sh`
Used in the development workflow to ensure that a developer's environment is correctly linked. It verifies development symlinks are intact without changing files [scripts/dev/setup-symlinks.sh:19-20]().

### 2. `check-builds.sh`
This script verifies the production bundle integrity [scripts/github-workflows/check-builds.sh:1-23]():
- **Path Discovery**: Dynamically asks bundle scripts for their output paths via `--print-outputs` to avoid hardcoding generated paths in CI [scripts/github-workflows/check-builds.sh:46-48]().
- **Symlink Check**: Recursively scans generated paths (like `skills/cad/scripts/packages/`) to ensure no symlinks remain [scripts/github-workflows/check-builds.sh:73-79]().
- **Freshness Rebuild**: Runs `bundle.sh --check`, which performs a `diff` between the committed code and a fresh temporary bundle to ensure all generated outputs are up to date [scripts/bundle/bundle.sh:48-50]().

### Version Synchronization
The release process uses `scripts/release/sync-version.mjs` to ensure the version string in `VERSION` is propagated to all derived metadata across the repository before bundling [scripts/bundle/bundle.sh:50-54]().

**Sources:** [scripts/github-workflows/check-builds.sh:46-84](), [scripts/bundle/bundle.sh:48-54](), [scripts/bundle/lib/vendor.sh:70-87]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/test/common.sh](scripts/test/common.sh)
- [scripts/test/test-global.sh](scripts/test/test-global.sh)
- [scripts/test/test-python.sh](scripts/test/test-python.sh)

</details>



The text-to-cad codebase employs a dual-language testing strategy to verify the integrity of geometry generation, assembly composition, and viewer state management. The test suites are divided between Python (powering the CAD and URDF skills) and JavaScript (powering the React-based viewer).

### Testing Philosophy
Testing focuses on verifying invariants across the transformation pipeline:
1.  **Python Suite**: Ensures that geometry kernels produce valid STEP/GLB files, assemblies maintain correct hierarchy, and URDF sources follow kinematic constraints.
2.  **JavaScript Suite**: Validates that the viewer correctly parses these assets, applies world transforms for assemblies, solves forward kinematics for URDFs, and maintains UI state consistency.
3.  **Global Policy**: Enforces architectural rules such as skill self-containment, ensuring that skills do not have forbidden cross-imports [scripts/test/test-global.sh:9-10]().

---

## Python Test Suite (skills/cad and skills/urdf)

The Python test suite covers the core CAD generation logic, the URDF skill, and global repository policies. These tests are executed via `scripts/test/test-python.sh` and `scripts/test/test-global.sh`, which utilize a common test runner `run_python_unittest` [scripts/test/common.sh:18-47]().

### Key Coverage Areas
*   **Skill Self-Containment**: A global policy test that ensures each skill's Python and JavaScript files do not import from forbidden roots like other skills or the viewer.
*   **Assembly Composition**: Verifies that `build_native_assembly_composition` correctly declares self-contained meshes and preserves hierarchy labels.
*   **Assembly Export**: Ensures that `export_assembly_step_scene` maintains distinct occurrence names for repeated parts and handles color suppression.
*   **CAD References**: Tests the `cadref inspect` logic, ensuring that topology tables (faces, edges, vertices) are correctly indexed from STEP files.
*   **URDF Validation**: The `read_urdf_source` function is tested to ensure it catches duplicate links or missing mesh files.
*   **Generation Locks**: The suite enforces strict lock checks in CI via `CADGEN_STRICT_LOCKS=1`, ensuring that concurrent generation processes do not collide [scripts/test/test-python.sh:14-14]().
*   **Viewer Backend**: Covers the Python-based viewer server and its interaction with the `cadgen` package [scripts/test/test-python.sh:31-39]().

For details, see [Python Test Suite (skills/cad and skills/urdf)](#16.1).

**Sources:** [scripts/test/common.sh:1-47](), [scripts/test/test-python.sh:1-40](), [scripts/test/test-global.sh:1-10]().

---

## JavaScript Test Suite (viewer/lib)

The viewer library tests are written using the Node.js native test runner (`node:test`). They verify the data processing layer that sits between the raw assets and the Three.js renderer, as well as the persistence layer for the workbench.

### Key Coverage Areas
*   **File Session State**: Tests the `readFileSessionState` and `writeFileSessionState` logic to ensure per-file records are stored in isolated namespaces.
*   **Mesh Composition**: `buildAssemblyMeshData` is tested to ensure it correctly applies `worldTransform` matrices to source mesh vertices.
*   **Kinematics**: Tests for `solveUrdfLinkWorldTransforms` verify that rotating a parent joint correctly updates the entire subtree in the 3D scene.
*   **URDF Parsing**: Validates that `parseUrdf` correctly extracts custom `texttocad:` namespace extensions, such as pose presets.
*   **Look Settings**: Ensures that `normalizeLookSettings` correctly migrates legacy settings and that presets like `workbench` have the expected defaults.

For details, see [JavaScript Test Suite (viewer/lib)](#16.2).

---

## System Integration Mapping

The following diagrams illustrate how the test suites bridge the gap between Natural Language requirements and the Code Entities that implement and verify them.

### Assembly Data Flow and Validation
This diagram shows how the Python `AssemblySpec` is verified before being consumed by the JS `buildAssemblyMeshData`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Create an assembly with two brackets'"]
    end

    subgraph "Code Entity Space (Python)"
        B["AssemblySpec"]
        C["run_python_unittest"]
        D["build_native_assembly_composition"]
    end

    subgraph "Code Entity Space (JavaScript)"
        E["buildAssemblyMeshData"]
        F["assemblyCompositionMeshRequests"]
        G["npm_run_test_node"]
    end

    A --> B
    B -- "Validated by" --> C
    B --> D
    D -- "JSON Output" --> E
    E -- "Verified by" --> G
    E -- "Triggers" --> F
```
**Sources:** [scripts/test/common.sh:18-20](), [scripts/test/test-python.sh:11-12]().

### Policy and Self-Containment Verification
This diagram shows how repository-wide rules are enforced to ensure skill isolation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["'Keep the CAD skill independent from the URDF skill'"]
    end

    subgraph "Code Entity Space (Python)"
        I["test_skill_self_containment.py"]
        J["run_python_unittest"]
        K["list-skills.sh"]
        L["test-global.sh"]
    end

    H --> I
    I -- "Executed by" --> J
    J -- "Called by" --> L
    L -- "Scans via" --> K
```
**Sources:** [scripts/test/test-global.sh:9-10](), [scripts/test/test-python.sh:7-7](), [scripts/test/common.sh:18-47]().

---

## Running Tests

### Global and Policy Tests
Run repository-wide policy checks (e.g., self-containment):
```bash
./scripts/test/test-global.sh
```

### Python Tests
Run the CAD, URDF, and package tests using the provided wrapper script:
```bash
./scripts/test/test-python.sh
```
This script automatically discovers tests in `tests/python/skills/` and package directories using `list-skills.sh` [scripts/test/test-python.sh:7-27]().

### JavaScript Tests
Run the Node.js library tests from the viewer directory:
```bash
cd viewer
npm run test:node
```
This command executes all `*.test.js` files using the `node --test` runner.

**Sources:** [scripts/test/test-global.sh:1-10](), [scripts/test/test-python.sh:1-40](), [scripts/test/common.sh:1-47]().

---

# Page: Python Test Suite (skills/cad and skills/urdf)

# Python Test Suite (skills/cad and skills/urdf)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/test/test-python.sh](scripts/test/test-python.sh)
- [skills/urdf/SKILL.md](skills/urdf/SKILL.md)
- [skills/urdf/references/validation.md](skills/urdf/references/validation.md)
- [skills/urdf/requirements.txt](skills/urdf/requirements.txt)

</details>



This page provides a technical overview of the Python test suites located in `skills/cad` and `skills/urdf`. These tests ensure the integrity of CAD geometry generation, assembly composition, reference resolution, and URDF robot descriptions.

## Overview and Execution

The Python test suite uses the standard `unittest` framework. It verifies invariants across geometry kernels, artifact exporters, and CLI tools. The tests are distributed across the `tests/python` directory and package-specific `tests` directories.

### Running Tests
To run the full suite, the repository provides a shell script `scripts/test/test-python.sh` which orchestrates the execution of unit tests for all skills and core packages [scripts/test/test-python.sh:1-40]().

Alternatively, you can run specific suites:
```bash
python3 -m unittest discover tests/python/skills/cad
python3 -m unittest discover tests/python/skills/urdf
```

### Key Invariants Verified
*   **Geometry Integrity**: Ensuring STEP and GLB exports contain valid manifolds and expected topology counts.
*   **Reference Stability**: Validating that `@cad[...]` tokens resolve to the correct geometric entities even after transformations.
*   **URDF Correctness**: Enforcing acyclic kinematic chains, unique link/joint names, and mandatory joint limits [skills/urdf/references/validation.md:16-34]().
*   **CLI Robustness**: Ensuring CLI entry points like `scripts/validate` for URDF handle strict mode and machine-readable output formats correctly [skills/urdf/SKILL.md:44-54]().
*   **Generation Locking**: Ensuring the `CADGEN_STRICT_LOCKS` contract is enforced in CI to prevent concurrent artifact corruption [scripts/test/test-python.sh:11-14]().

**Sources:** [scripts/test/test-python.sh:1-40](), [skills/urdf/SKILL.md:44-54](), [skills/urdf/references/validation.md:16-34]()

---

## CAD Skill Tests

### Assembly and Composition
The assembly tests verify how individual STEP parts are combined into complex hierarchies. This includes testing the `assembly_spec`, `assembly_composition`, and `assembly_export` modules.

*   **Composition Validation**: Verifies that part vs. assembly return shapes from `gen_step()` are correctly handled and that child shapes retain their color metadata during flattening.
*   **Catalog Discovery**: Validates the logic in `scripts/common/catalog.py` ensuring that specialized generators are identified or ignored based on the target workflow.
*   **CLI Tooling**: Tests the `gen_step_part` and `gen_step_assembly` tools, verifying that flags like `--summary`, `--glb-tolerance`, and `--skip-topology` are correctly parsed.

### CAD Reference Resolution
The `cadref` tool (implemented in `scripts/cadref`) is critical for the agent edit loop. Tests verify selection logic for faces, edges, and vertices.

| Test Case | Invariant Verified |
| :--- | :--- |
| **Face Selection** | Maps a face token to geometric properties (area, normal, surface type). |
| **Edge Selection** | Maps an edge token to its curve type (Line, Circle, etc.) and length. |
| **Occurrence Selection** | Validates occurrence hierarchy resolution and bounding box calculation for nested assemblies. |

### Snapshot and Visual Validation
The `snapshot` tool (implemented in `scripts/snapshot`) renders verification PNGs/GIFs using a headless browser. Tests verify:
*   **View Presets**: Correct application of view presets (Front, Top, Isometric).
*   **Theme Settings**: Ensures the `snapshot` theme (Workbench Light without grid/axis) is applied correctly [skills/urdf/SKILL.md:73-77]().
*   **URDF Posing**: Verifies that the `jointValues` field in the job correctly poses the robot before rendering [skills/urdf/SKILL.md:69-72]().

**Sources:** [skills/urdf/SKILL.md:58-82](), [scripts/test/test-python.sh:16-27]()

---

## URDF Skill Tests

The URDF tests ensure that robot descriptions are kinematically sound and that the validator correctly identifies structural issues.

### URDF Logic Flow: NL Space to Code Entities
The following diagram illustrates how natural language robot definitions are processed into validated URDF artifacts and how the validator (Python) ensures correctness.

**Diagram: URDF Validation and Metadata Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["AgentPrompt: 'Create a 4-DOF manipulator'"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        B["robot.urdf (XML Source)"]
        C["scripts/validate (Python)"]
        D["check_urdf (External Tool)"]
        E["scripts/snapshot (Python)"]
    end

    A --> B
    B --> C
    C -- "Check Topology" --> F["Acyclic Graph?"]
    C -- "Check Limits" --> G["lower <= upper?"]
    B --> D
    B --> E
    E -- "Headless Render" --> H["review.png"]
```
**Sources:** [skills/urdf/SKILL.md:40-54](), [skills/urdf/references/validation.md:1-15]()

### Verification Logic
The URDF validator (`skills/urdf/scripts/validate`) enforces several structural and physical invariants:
*   **Topology**: Exactly one root link; connected, acyclic graph with exactly `links - 1` joints [skills/urdf/references/validation.md:23-23]().
*   **Joint Semantics**: Validates types (`fixed`, `continuous`, `revolute`, `prismatic`) and ensures finite limits for revolute/prismatic joints [skills/urdf/references/validation.md:27-30]().
*   **Inertial Physics**: Ensures mass is positive and the inertia tensor is positive semidefinite (via eigenvalue check) [skills/urdf/references/validation.md:41-44]().
*   **Geometry**: Verifies that mesh paths resolve to existing files and that primitive dimensions are positive [skills/urdf/references/validation.md:37-39]().

**Sources:** [skills/urdf/references/validation.md:16-55]()

---

## Implementation Details: Test Execution

The `test-python.sh` script sets up the environment and executes tests across different skill directories.

**Diagram: Test Execution Environment**
```mermaid
graph LR
    subgraph "TestHarness" ["scripts/test/test-python.sh"]
        ENV["CADGEN_STRICT_LOCKS=1"]
        RUNNER["run_python_unittest"]
    end

    subgraph "SkillTests" ["Skill Python Tests"]
        T1["tests/python/skills/cad"]
        T2["tests/python/skills/urdf"]
        T3["tests/python/skills/dxf"]
    end

    subgraph "PackageTests" ["Package Python Tests"]
        P1["packages/cadgen/src"]
        P2["viewer/server_py/tests"]
    end

    RUNNER --> T1
    RUNNER --> T2
    RUNNER --> T3
    RUNNER --> P1
    RUNNER --> P2
```

### Data Flow in URDF Validation
1.  **Input**: The `scripts/validate` tool receives one or more `.urdf` file paths [skills/urdf/SKILL.md:47-48]().
2.  **Resolution**: If `--package` flags are provided, it resolves `package://` URIs to local paths [skills/urdf/SKILL.md:51-51]().
3.  **Parsing**: The validator parses the XML structure and builds the kinematic tree.
4.  **Verification**: It runs checks for unique names, acyclic topology, and valid joint limits [skills/urdf/references/validation.md:18-34]().
5.  **Output**: Returns a per-file summary and exits nonzero if any failures (or warnings in `--strict` mode) are found [skills/urdf/SKILL.md:54-54]().

**Sources:** [scripts/test/test-python.sh:11-39](), [skills/urdf/SKILL.md:40-56](), [skills/urdf/references/validation.md:1-68]()

---

# Page: JavaScript Test Suite (viewer/lib)

# JavaScript Test Suite (viewer/lib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json](skills/cad-viewer/scripts/viewer/packages/cadjs/package.json)

</details>



The JavaScript test suite provides comprehensive coverage for the Node.js-compatible logic within the `viewer/lib` and `viewer/src/client/workbench` directories. It ensures the integrity of geometric processing, kinematic solvers, URDF parsing, and UI state management without requiring a full browser environment or GPU.

## Overview

The test suite is executed via `npm run test:node` and utilizes the native `node:test` runner and `node:assert` modules. It focuses on validating the "math and logic" layer of the viewer, specifically how raw data from the CAD and URDF skills is transformed into renderable mesh data and interactive UI states.

### Data Flow and Testing Architecture

The tests generally follow a pattern of taking mock skill outputs (e.g., a JSON topology or URDF XML) and verifying the output of processing functions used by the React frontend.

1.  **Input Mocking**: Creating fake URDF XML or assembly topology objects.
2.  **Processing**: Invoking libraries like `buildAssemblyMeshData` or `solveUrdfLinkWorldTransforms`.
3.  **Assertion**: Verifying vertex coordinates, transformation matrices, or normalized UI settings.

## Assembly and Mesh Data

The `meshData.test.js` suite validates the transformation of hierarchical assembly structures into flattened, renderable buffers.

### Key Implementation Details
*   **World Transforms**: Tests verify that `buildAssemblyMeshData` correctly applies `worldTransform` matrices to source mesh vertices [viewer/lib/assembly/meshData.test.js:16-77]().
*   **Color Suppression**: Ensures that parts can selectively ignore source colors based on the `useSourceColors` flag in the topology [viewer/lib/assembly/meshData.test.js:79-142]().
*   **Native Components**: Validates the "native" assembly mode where meshes are requested by occurrence ID rather than source path [viewer/lib/assembly/meshData.test.js:144-186]().
*   **Tree Navigation**: Helpers like `flattenAssemblyLeafParts` and `assemblyBreadcrumb` are tested for their ability to traverse nested assembly nodes [viewer/lib/assembly/meshData.test.js:245-271]().

**Assembly Data Flow**

```mermaid
graph TD
    subgraph "Input Space"
        A["Topology JSON"]
        B["Source Meshes (Map)"]
    end

    subgraph "Code Entity Space (meshData.js)"
        C["buildAssemblyMeshData"]
        D["flattenAssemblyLeafParts"]
        E["assemblyCompositionMeshRequests"]
    end

    subgraph "Output Space"
        F["Flattened Vertices"]
        G["Pick Map (Leaf-to-Node)"]
        H["Part Bounds"]
    end

    A --> C
    B --> C
    C --> F
    C --> G
    C --> H
    A --> D
    A --> E
```
Sources: [viewer/lib/assembly/meshData.test.js:4-14](), [viewer/lib/assembly/meshData.test.js:16-17]()

## URDF Kinematics and Animation

The URDF test suite covers the mathematical foundations of robot visualization, including Forward Kinematics (FK) and joint interpolation.

### Kinematics Implementation
*   **Forward Kinematics**: `solveUrdfLinkWorldTransforms` is tested to ensure that rotating a parent joint (e.g., a shoulder) correctly updates the world position of all child links (e.g., the tool) [viewer/lib/urdf/kinematics.test.js:178-191]().
*   **Joint Clamping**: Tests verify that `clampJointValueDeg` respects `revolute` limits while allowing `continuous` joints to rotate freely [viewer/lib/urdf/kinematics.test.js:200-205]().
*   **Mimic Joints**: Validates complex relationships where a prismatic joint's movement is driven by a revolute master joint using multipliers and offsets [viewer/lib/urdf/kinematics.test.js:207-240]().

### Animation Implementation
The `jointAnimation.test.js` suite focuses on the temporal aspect of joint movement.
*   **Shortest Path Rotation**: For continuous joints, the interpolator is tested to ensure it takes the shortest angular path (e.g., -170° to 170° should rotate 20° across the boundary, not 340°) [viewer/lib/urdf/jointAnimation.test.js:48-61]().
*   **Easing**: Validates the `easeUrdfJointAnimation` progress clamping and smooth duration constants [viewer/lib/urdf/jointAnimation.test.js:19-32]().

**Kinematic Solver Logic**

```mermaid
graph LR
    subgraph "Input State"
        J["Joint Values (Map)"]
        U["URDF Data Structure"]
    end

    subgraph "Logic (kinematics.js)"
        FK["solveUrdfLinkWorldTransforms"]
        CJ["clampJointValueDeg"]
        MJ["Mimic Joint Resolution"]
    end

    subgraph "Visual State"
        WT["Link World Transforms"]
        PM["Posed Mesh Data"]
    end

    J --> CJ
    CJ --> FK
    U --> FK
    FK --> WT
    WT --> PM
    U --> MJ
    MJ --> CJ
```
Sources: [viewer/lib/urdf/kinematics.test.js:4-13](), [viewer/lib/urdf/jointAnimation.test.js:4-11]()

## URDF Parsing

The `parseUrdf.test.js` suite uses a `FakeDOMParser` to validate the extraction of data from XML robot descriptions [viewer/lib/urdf/parseUrdf.test.js:31-43]().

*   **Material Resolution**: Verifies that RGBA colors in the XML are correctly converted to hex triplets for the viewer [viewer/lib/urdf/parseUrdf.test.js:45-67]().
*   **Viewer Poses**: Validates the `texttocad:poses` extension, ensuring that custom poses are captured and that references to non-existent joints trigger errors [viewer/lib/urdf/parseUrdf.test.js:116-165]().
*   **Joint Defaults**: Ensures `default_deg` attributes are prioritized over standard URDF zero-positions [viewer/lib/urdf/parseUrdf.test.js:69-84]().

Sources: [viewer/lib/urdf/parseUrdf.test.js:4-4]()

## UI and Workspace State

### Step Artifact Status and Generation
The `stepArtifactStatus.test.js` suite validates the logic for handling GLB artifacts generated from STEP/Python sources.
*   **Generation Retries**: `runStepArtifactGenerationWithRetries` is tested to ensure it hides initial failures and only surfaces errors after reaching the `STEP_ARTIFACT_GENERATION_FAILURE_DISPLAY_THRESHOLD` [viewer/src/client/workbench/stepArtifactStatus.test.js:163-215]().
*   **Issue Suppression**: Validates that `stepArtifactIssueShouldSuppress` correctly hides regenerable warnings while an active generation is in progress [viewer/src/client/workbench/stepArtifactStatus.test.js:97-120]().
*   **Payload Validation**: `validateGeneratedStepArtifactPayload` ensures that the viewer rejects artifacts that are missing renderable meshes or still report critical errors after a generation attempt [viewer/src/client/workbench/stepArtifactStatus.test.js:122-148]().

### File Status and Notifications
The `fileStatusItems.test.js` suite covers the normalization of backend errors into UI-friendly status items.
*   **Level Normalization**: Ensures that missing STEP files are treated as warnings (since GLB might still exist) while missing GLB artifacts are treated as errors [viewer/src/client/workbench/fileStatusItems.test.js:29-93]().
*   **Renderability Checks**: Validates that issues like `stale_step_artifact` or `missing_step_topology` are downgraded to warnings if a renderable GLB is still available [viewer/src/client/workbench/fileStatusItems.test.js:125-159]().
*   **Message Cleaning**: Tests the removal of obsolete regeneration prompts from artifact error messages to keep the UI clean [viewer/src/client/workbench/fileStatusItems.test.js:181-197]().

### Sidebar and Entry Icons
The `sidebar.test.js` file includes tests for entry metadata and icon status logic.
*   **Icon Status Mapping**: `entryIconStatus` is tested to ensure correct labeling (e.g., "generating artifact", "artifact generates on open", "artifact stale") based on the current artifact and generation state [viewer/src/client/workbench/sidebar.test.js:120-253]().
*   **Python-Backed Detection**: Validates `entryIsPythonBackedStep` which identifies if a `.step` file originates from a Python script [viewer/src/client/workbench/sidebar.test.js:88-89]().

### Workspace Layout and Breakpoints
Responsive layout logic defined in `breakpoints.js` is also validated.
*   **Layout Modes**: Validates that `getCadWorkspaceLayoutMode` identifies `MOBILE` vs `DESKTOP` based on viewport width [viewer/src/client/workbench/sidebar.test.js:71-82]().
*   **Default Panel States**: Ensures that the file settings and file explorer panels respect their respective "default open" breakpoints [viewer/src/client/workbench/sidebar.test.js:84-85]().

### Persistence and Session State
*   **Namespace Isolation**: Verifies that state is stored in isolated namespaces using `writeCadWorkspaceSessionState` [viewer/src/client/workbench/sidebar.test.js:50-50]().
*   **Theme Normalization**: Tests `normalizeThemeSettings` for migrating legacy properties into modern structures [viewer/src/client/workbench/sidebar.test.js:57-58]().

**File Status Processing Flow**

```mermaid
graph TD
    subgraph "Backend Input"
        AI["Artifact Issue (JSON)"]
        SS["Step Source Status"]
    end

    subgraph "Code Entity Space (fileStatusItems.js)"
        NS["normalizeFileStatusItem"]
        SF["stepFileStatusItems"]
        MI["mostIntenseFileStatusLevel"]
    end

    subgraph "UI Component Space"
        ST["StatusToast"]
        SI["Sidebar Icon"]
        FS["FileSheet Header"]
    end

    AI --> SF
    SS --> SF
    SF --> NS
    NS --> MI
    MI --> ST
    NS --> SI
    NS --> FS
```

Sources: [viewer/src/client/workbench/stepArtifactStatus.test.js:6-16](), [viewer/src/client/workbench/fileStatusItems.test.js:7-15](), [viewer/src/client/workbench/fileStatusItems.test.js:169-187](), [viewer/src/client/workbench/sidebar.test.js:4-23](), [viewer/src/client/workbench/entryIconStatus.js:12-24]()

## Core Libraries and Utilities

The `cadjs` package provides shared rendering logic used across the documentation site and the viewer [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:1-6]().

### Test Coverage in cadjs
The `cadjs` suite, executed via `node scripts/run-tests.mjs`, validates the headless rendering and asset processing capabilities [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:20-21]().
*   **Implicit CAD Export**: Tests the `exportModel` and `export` utilities for converting GLSL-based implicit models into static assets [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:11-13]().
*   **Mesh Optimization**: Ensures that the `meshoptimizer` integration correctly quantizes and compresses geometry for efficient web delivery [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:30-30]().
*   **Headless Rendering**: Validates the `headlessRenderEntry.js` which allows the system to generate snapshots without a visible browser window [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:23-24]().

Sources: [skills/cad-viewer/scripts/viewer/packages/cadjs/package.json:1-35]()

---

# Page: Glossary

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