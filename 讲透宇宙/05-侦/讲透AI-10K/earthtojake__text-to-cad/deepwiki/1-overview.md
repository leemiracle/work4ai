<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 1 Overview · fetched 2026-11-19 -->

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

