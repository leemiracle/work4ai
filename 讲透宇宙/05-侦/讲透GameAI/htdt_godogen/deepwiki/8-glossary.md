<!-- source: DeepWiki mcp.deepwiki.com · repo htdt/godogen · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CLAUDE.md
- PROJECT.md
- README.md
- skills/godogen/SKILL.md
- skills/godogen/asset-gen.md
- skills/godogen/asset-planner.md
- skills/godogen/decomposer.md
- skills/godogen/scaffold.md
- skills/godogen/tools/tripo3d.py
- skills/godot-task/SKILL.md
- skills/godot-task/capture.md

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Godogen project. It serves as a technical reference for engineers to understand the system's architecture, data flow, and specialized terminology.

## 1. Core System Entities

The Godogen architecture is divided into two primary "skills" that operate within the Claude Code environment.

| Term | Definition | Implementation |
|:---|:---|:---|
| **Orchestrator** | The high-level controller (the `godogen` skill) that manages the game development pipeline from natural language to final project. | [skills/godogen/SKILL.md:1-56]() |
| **Task Executor** | The worker (the `godot-task` skill) that implements individual tasks. It runs in a `context: fork` to ensure a clean state for every task. | [skills/godot-task/SKILL.md:1-28]() |
| **Skill** | A packaged set of instructions and tools that extend the AI's capabilities within the development environment. | [CLAUDE.md:1-16]() |
| **Teleforge** | A Telegram-based bridge used to monitor the long-running autonomous generation process and receive updates. | [README.md:41-46]() |

**Sources:** [CLAUDE.md:1-16](), [README.md:41-46](), [skills/godogen/SKILL.md:1-56](), [skills/godot-task/SKILL.md:1-28]()

---

## 2. Document-Driven Protocol

Godogen uses specific Markdown files to maintain state and communicate between the Orchestrator and the Task Executor. This is referred to as "Document-Driven Protocol" to avoid context window pollution.

### Key State Files
*   **`PLAN.md` (Task DAG):** The master schedule. It contains the game description and a Directed Acyclic Graph (DAG) of tasks. Each task defines its dependencies, goals, and verification criteria. [skills/godogen/decomposer.md:47-78]()
*   **`STRUCTURE.md` (Architecture Map):** A complete map of the Godot project's technical design, including scene hierarchies, script attachments, signal connections, and input actions. [skills/godogen/scaffold.md:93-140]()
*   **`ASSETS.md` (Asset Manifest):** Contains the global art direction and tables for all generated 2D/3D assets, including their intended in-game physical sizes. [skills/godogen/asset-planner.md:65-102]()
*   **`MEMORY.md` (Institutional Memory):** A persistent log where the Task Executor records discoveries, Godot-specific workarounds, and technical specifics for future tasks to reference. [skills/godot-task/SKILL.md:96-98]()

### Natural Language to Code Entity Mapping
The following diagram illustrates how natural language concepts in the `PLAN.md` are translated into concrete code entities by the `godot-task` executor.

**Diagram: Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (PLAN.md)"
        A["Task Goal"] 
        B["Verify Criteria"]
        C["Assets Needed"]
    end

    subgraph "Code Entity Space (Filesystem)"
        D["scenes/build_{name}.gd"]
        E["scripts/{name}.gd"]
        F["test/test_{task_id}.gd"]
        G["assets/glb/{name}.glb"]
    end

    A -- "Determines" --> D
    A -- "Determines" --> E
    C -- "Asset Planner" --> G
    B -- "Implementation" --> F
    D -- "Generates" --> H[".tscn File"]
    F -- "Captures" --> I["screenshots/"]
```
**Sources:** [skills/godogen/decomposer.md:47-78](), [skills/godogen/scaffold.md:93-140](), [skills/godot-task/SKILL.md:32-52]()

---

## 3. Implementation Concepts

### Scene Builder
A specialized GDScript (extending `SceneTree`) used to programmatically generate `.tscn` files. This avoids the fragility of the AI trying to write Godot's serialized text format directly.
*   **Key Function:** `_initialize()` where the node tree is constructed. [skills/godogen/scaffold.md:191-206]()
*   **Key Function:** `_set_owners()` ensures nodes are correctly saved into the packed scene. [skills/godogen/scaffold.md:208]()

### Test Harness
A GDScript (typically `test/test_{task_id}.gd`) that loads a generated scene and simulates inputs or movements to verify the task's requirements visually. [skills/godot-task/SKILL.md:43-44]()

### Visual QA (VQA)
The process of using a vision-capable LLM (Gemini Flash) to analyze screenshots captured from the running game. It compares the current state against the `reference.png` to identify bugs like z-fighting or broken physics. [PROJECT.md:21-23](), [skills/godot-task/SKILL.md:51]()

**Diagram: Implementation Loop**
```mermaid
sequenceDiagram
    participant O as godogen (Orchestrator)
    participant E as godot-task (Executor)
    participant G as Godot Engine
    participant V as Gemini Vision (VQA)

    O->>E: Dispatch Task (PLAN.md block)
    E->>E: Write scripts/ & scenes/build_*.gd
    E->>G: Run build_*.gd --headless
    G-->>E: Output .tscn
    E->>E: Write test/test_*.gd
    E->>G: Run test --write-movie
    G-->>E: Save screenshots/
    E->>V: Analyze screenshots vs reference.png
    V-->>E: Verdict (Pass/Fail)
    E->>O: Task Result + VQA Report
```
**Sources:** [skills/godogen/SKILL.md:25-56](), [skills/godot-task/SKILL.md:32-52](), [skills/godot-task/capture.md:22-41]()

---

## 4. Asset Generation Terminology

| Term | Definition |
|:---|:---|
| **Visual Target** | The initial `reference.png` generated at the start of the pipeline that defines the art style and camera angle. [PROJECT.md:29]() |
| **Sprite Sheet (4x4)** | A 1024x1024 image containing 16 cells (256x256 each). Used for animations or collections of items. [skills/godogen/asset-gen.md:36-44]() |
| **Alpha Matting** | A post-processing step using `rembg_matting.py` to remove solid backgrounds and create clean transparency for sprites. [skills/godogen/asset-gen.md:21-34]() |
| **Tripo3D** | The third-party API used to convert 2D reference images into 3D `.glb` models. [skills/godogen/tools/tripo3d.py:1-9]() |
| **Smart Low-Poly** | A Tripo3D setting that generates hand-crafted topology suitable for game performance rather than raw high-density meshes. [skills/godogen/tools/tripo3d.py:46]() |

**Sources:** [skills/godogen/asset-gen.md:1-125](), [skills/godogen/tools/tripo3d.py:1-50]()

---

## 5. Technical Abbreviations & Jargon

*   **DAG (Directed Acyclic Graph):** The structure of `PLAN.md` where tasks must follow a specific order without circular dependencies. [skills/godogen/decomposer.md:11]()
*   **Headless Mode:** Running Godot without a visible window (`--headless`) for importing assets, building scenes, or validating scripts. [skills/godot-task/SKILL.md:79-88]()
*   **xvfb (X Virtual Framebuffer):** A display server that performs all graphical operations in memory, used for capturing screenshots on servers without a physical monitor. [skills/godot-task/capture.md:36]()
*   **Lavapipe:** A software-based Vulkan rasterizer used as a fallback when no physical GPU is detected. [skills/godot-task/capture.md:20]()
*   **Forward+:** Godot 4's high-end clustering renderer, required for advanced visual effects during screenshot capture. [skills/godot-task/capture.md:31]()
*   **RID (Resource ID):** A low-level Godot identifier. "RID leaks" are a known quirk where the engine reports benign warnings during headless execution. [skills/godot-task/SKILL.md:21]()

**Sources:** [skills/godogen/decomposer.md:11](), [skills/godot-task/SKILL.md:21, 79-88](), [skills/godot-task/capture.md:1-41]()