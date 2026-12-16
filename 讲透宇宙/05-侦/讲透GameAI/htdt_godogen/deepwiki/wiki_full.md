# Page: Godogen Overview

# Godogen Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CLAUDE.md
- LICENSE.md
- PROJECT.md
- README.md

</details>



Godogen is an AI-powered autonomous development pipeline designed to transform a natural language description into a fully functional, playable Godot 4 game. Unlike simple code generators, Godogen manages the entire lifecycle of game creation: architectural design, 2D/3D asset generation, GDScript implementation, and automated visual quality assurance (VQA).

The system is built as a set of specialized skills for **Claude Code**, leveraging high-level orchestration to coordinate complex, interdependent tasks across different domains of game development.

## System Architecture

Godogen operates through two primary skills that separate high-level planning from low-level execution. This separation ensures that the context window remains focused and prevents "hallucination" caused by accumulating too much project state.

| Skill | Role | Key Responsibilities |
| :--- | :--- | :--- |
| `godogen` | **Orchestrator** | Visual targeting, project decomposition (`PLAN.md`), architectural scaffolding (`STRUCTURE.md`), and asset budgeting. |
| `godot-task` | **Executor** | Scene building, GDScript logic, test harness creation, and Visual QA loops. |

### End-to-End Flow: From Prompt to Project

The following diagram illustrates how a natural language request moves through the system entities and code-level definitions.

**Godogen Pipeline Flow**
```mermaid
graph TD
    User["User Prompt"] --> G["godogen skill"]
    
    subgraph "Planning Phase (godogen)"
        G --> VT["Visual Target (Gemini)"]
        VT --> REF["reference.png"]
        REF --> DEC["Decomposer"]
        DEC --> PLAN["PLAN.md (Task DAG)"]
        PLAN --> SCA["Scaffold Generator"]
        SCA --> STR["STRUCTURE.md"]
    end

    subgraph "Execution Phase (godot-task)"
        PLAN --> EXEC["Task Dispatcher"]
        EXEC --> GT["godot-task skill (Forked Context)"]
        GT --> SB["Scene Builder (SceneTree)"]
        GT --> RS["Runtime Scripts (.gd)"]
        SB --> TSCN[".tscn Files"]
        RS --> TSCN
    end

    subgraph "Verification Loop"
        TSCN --> TH["Test Harness"]
        TH --> CAP["Screenshot Capture"]
        CAP --> VQA["Visual QA (Gemini Flash)"]
        VQA -- "Fail" --> GT
        VQA -- "Pass" --> EXEC
    end
```
Sources: [PROJECT.md:25-48](), [CLAUDE.md:10-14](), [README.md:9-16]()

## Key Concepts

### Document-Driven State
Godogen does not rely on conversational memory. Instead, it uses structured Markdown files to maintain state across the pipeline. This allows the system to scale to complex projects without losing track of requirements.
*   **`PLAN.md`**: A directed acyclic graph (DAG) of tasks with specific goals and dependencies [PROJECT.md:31-31]().
*   **`STRUCTURE.md`**: A technical map of the scene hierarchy, script responsibilities, and signal flows [PROJECT.md:33-33]().
*   **`ASSETS.md`**: A manifest of all required 2D/3D assets, including their dimensions and art direction [PROJECT.md:35-35]().

### Visual QA (VQA)
The system "closes the loop" by looking at the game. The `godot-task` executor captures screenshots from the running engine and uses vision models (Gemini Flash) to compare the output against the `reference.png` and task requirements. It detects issues like z-fighting, broken physics, or missing textures that text-based analysis would miss [PROJECT.md:21-22](), [README.md:15-15]().

### GDScript Expertise
To overcome the limited training data for GDScript, Godogen includes a custom-built language reference and a lazy-loaded API converter that provides documentation for over 850 Godot classes on demand [PROJECT.md:52-60]().

## Getting Started

To use Godogen, you must have **Godot 4** and **Claude Code** installed, along with API keys for Gemini (Google) and Tripo3D.

### Deployment Workflow
The codebase is designed to be "published" into a target game directory. This process initializes the environment and installs the necessary skills.

1.  **Publish**: Run `./publish.sh ~/my-new-game` to create a project folder [README.md:32-37]().
2.  **Initialize**: Open Claude Code in the new folder.
3.  **Generate**: Invoke the orchestrator by describing your game (e.g., `/godogen Create a 3D racing game`).

For detailed installation steps, hardware requirements, and environment variable configuration, see **[Getting Started & Deployment](#1.1)**.

## Example Capabilities

Godogen is capable of generating various genres, from 2D platformers to complex 3D simulations. The repository includes several demo prompts used to test the pipeline's robustness:
*   **CartoRally**: A stylized 3D kart racer.
*   **Alpine Snowboard Simulator**: Procedural terrain and physics-based movement.
*   **Amsterdam Cyclist**: Urban environment generation and navigation.

For a full walkthrough of these examples and the prompts used to generate them, see **[Demo Prompts & Example Games](#1.2)**.

Sources: [README.md:20-40](), [PROJECT.md:5-5](), [CLAUDE.md:8-8]()

---

# Page: Getting Started & Deployment

# Getting Started & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CLAUDE.md
- publish.sh

</details>



This page details the process of installing and deploying the Godogen system into a target game project directory. Godogen is designed as a set of "skills" for LLM-based agents (specifically Claude Code) that reside within a project's `.claude/` directory.

## Deployment Architecture

Godogen is deployed using a "push" model. The source repository contains the skill definitions and tool scripts, which are then published to a target directory where the actual Godot game development occurs.

### The `publish.sh` Script
The primary deployment mechanism is the `publish.sh` script. This script automates the creation of a development-ready game folder by:
1.  Creating the necessary `.claude/skills/` directory structure in the target path [publish.sh:21-21]().
2.  Synchronizing the `skills/` source directory to the target, while excluding build artifacts like `__pycache__` and raw documentation sources [publish.sh:22-23]().
3.  Installing a `CLAUDE.md` file (typically `teleforge.md`) which defines the agent's behavior and skill access [publish.sh:25-25]().
4.  Initializing a Git repository if one does not exist [publish.sh:40-40]().
5.  Setting up a default `.gitignore` to prevent generated assets and engine metadata from being tracked if a ignore file is missing [publish.sh:28-38]().

### Data Flow: Source to Project
The following diagram illustrates how `publish.sh` transforms the source repository into a functional Godogen project environment.

**Deployment Data Flow**
```mermaid
graph TD
    subgraph "Godogen Source Repository"
        [ROOT] --> [skills_dir]
        [ROOT] --> [teleforge_md]
        [ROOT] --> [publish_sh]
    end

    [publish_sh] -- "rsync (exclude doc_source)" --> [target_skills]
    [teleforge_md] -- "cp" --> [target_claude_md]

    subgraph "Target Game Project"
        [target_claude_md] --> ["CLAUDE.md"]
        [target_skills] --> [".claude/skills/"]
        [".claude/skills/"] --> ["godogen/"]
        [".claude/skills/"] --> ["godot-task/"]
    end
```
Sources: [publish.sh:1-43](), [CLAUDE.md:1-14]()

## Configuration & Environment

Godogen requires specific environment variables to interact with AI model providers and asset generation APIs. These must be configured in the environment where the agent (Claude Code) is running.

| Variable | Purpose | Required For |
| :--- | :--- | :--- |
| `GOOGLE_API_KEY` | Access to Gemini models (Flash/Pro) | Orchestration, VQA, Asset Planning |
| `GEMINI_API_KEY` | Alias for `GOOGLE_API_KEY` | Various tool scripts |
| `TRIPO3D_API_KEY` | Access to Tripo3D API | 3D GLB model generation |

### Project Structure
Once deployed via `publish.sh`, the target directory will contain:
- `.claude/skills/godogen`: The orchestrator skill responsible for the high-level pipeline [CLAUDE.md:12-12]().
- `.claude/skills/godot-task`: The worker skill for executing individual GDScript and scene tasks [CLAUDE.md:13-13]().
- `CLAUDE.md`: The entry point for the agent, defining how to use the skills [publish.sh:25-26]().

## Teleforge Remote Operation

The `teleforge.md` file serves as the default `CLAUDE.md` for published projects [publish.sh:17-17](). It is optimized for "remote-operation mode," which facilitates a Telegram connection (though the specific Telegram bot implementation resides in the agent's runtime environment rather than the skill scripts).

### Implementation Details
When `publish.sh` is invoked without a second argument, it defaults to using `teleforge.md` [publish.sh:17-17](). This file configures the agent to act as the Godogen orchestrator, bridging the gap between natural language prompts and the execution of the `godogen` and `godot-task` skills.

**Skill Association Diagram**
```mermaid
graph LR
    subgraph "Agent Runtime (Claude Code)"
        ["CLAUDE.md (teleforge.md)"] -- "loads" --> ["godogen_skill"]
        ["CLAUDE.md (teleforge.md)"] -- "loads" --> ["godot_task_skill"]
    end

    subgraph "Skill Definitions"
        ["godogen_skill"] -- "orchestrates" --> ["PLAN.md"]
        ["godot_task_skill"] -- "implements" --> ["GDScript/TSCN"]
    end

    ["godogen_skill"] -. "forks context" .-> ["godot_task_skill"]
```
Sources: [CLAUDE.md:1-16](), [publish.sh:17-17]()

## Installation Steps

To install Godogen into a new or existing Godot project:

1.  **Navigate to the Godogen source repository.**
2.  **Execute the publish script**, providing the path to your game project:
    ```bash
    ./publish.sh /path/to/your/godot_project
    ```
3.  **Verify the installation**:
    - Ensure `.claude/skills/` contains `godogen` and `godot-task`.
    - Ensure `CLAUDE.md` exists in the project root.
    - Check that `.gitignore` includes entries for `.claude`, `assets`, and `screenshots` [publish.sh:29-36]().

### Exclusions
The deployment process explicitly excludes certain directories to keep the project size manageable:
- `doc_source/`: Raw XML documentation from Godot is excluded; only the converted Markdown in `doc_api/` is intended for the agent [publish.sh:22-23](), [.gitignore:4-6]().
- `__pycache__/`: Python bytecode is stripped during `rsync` [publish.sh:22-23]().

Sources: [publish.sh:1-43](), [.gitignore:1-7](), [CLAUDE.md:1-16]()

---

# Page: Demo Prompts & Example Games

# Demo Prompts & Example Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo_prompts.md

</details>



This page provides a technical walkthrough of the four bundled demo prompts included in the Godogen repository. These prompts serve as the initial "Natural Language Space" input that the **Godogen Orchestrator** (the `godogen` skill) consumes to generate a complete Godot project.

The demos are designed to exercise different capabilities of the pipeline, ranging from complex 3D physics and heightmap generation to 2D parallax systems and procedural shader work.

## Overview of Demo Prompts

The prompts are located in [demo_prompts.md:1-48](). Each prompt is structured to provide specific instructions for the **Visual Target Generation** stage ([2.1]()) and the **Game Decomposer** ([2.2]()).

| Demo Name | Genre | Key Technical Focus |
| :--- | :--- | :--- |
| **CartoRally** | 3D Racing | Heightmap-based terrain, contour line shaders, vehicle physics. |
| **Ultra Realistic Nature** | Environment | Advanced shaders (water, wind), 3D model integration, lighting. |
| **Amsterdam Cyclist** | 2D Side-scroller | Parallax layers, lane-switching logic, sprite animation loops. |
| **3D Alpine Snowboard** | 3D Sports | Carving physics, particle systems (snow spray), chase camera. |

Sources: [demo_prompts.md:3-47]()

---

## 1. CartoRally (Top-down Racing)

**CartoRally** focuses on the intersection of stylized aesthetics and 3D physics. It challenges the orchestrator to generate a heightmap that serves both as a visual element (contour lines) and a physical one (ramps and valleys).

### Technical Implementation Details
*   **Terrain Generation**: The system must generate a `MeshInstance3D` with a heightmap. The prompt specifies "visible contour lines following elevation changes" [demo_prompts.md:6-6](), which requires a custom spatial shader that uses the `world_position.y` to calculate steps for line rendering.
*   **Vehicle Physics**: Uses `VehicleBody3D` or a raycast-based suspension system. The prompt explicitly requires "suspension compression on landing" and "shadow separation" [demo_prompts.md:7-7]().
*   **Environment**: The "Mountain border walls" [demo_prompts.md:7-7]() act as the world boundary, which the **Scaffold Generator** ([2.3]()) must define in `STRUCTURE.md` as static collision bodies.

### Data Flow: Natural Language to Code
The following diagram shows how the CartoRally prompt influences specific code entities during the orchestration loop.

**CartoRally Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language (demo_prompts.md)"
        P1["'Visible contour lines'"]
        P2["'Car launches into air'"]
        P3["'Closed-loop circuit'"]
    end

    subgraph "Code Entity Space (STRUCTURE.md / GDScript)"
        S1["TerrainShader.gdshader"]
        S2["PlayerVehicle.gd (VehicleBody3D)"]
        S3["TrackGenerator.gd (Path3D + CSGPolygon3D)"]
    end

    P1 -->|Informs| S1
    P2 -->|Informs| S2
    P3 -->|Informs| S3
```
Sources: [demo_prompts.md:5-8]()

---

## 2. Ultra Realistic Nature Scene

This demo is a benchmark for the **Asset Generation Pipeline** ([4.0]()) and shader complexity. Unlike the other games, this is a "scene" focus, emphasizing visual fidelity over mechanics.

### Key Components
*   **Water Shader**: Requires reflection, refraction, and "edge foam" [demo_prompts.md:15-15](). This triggers the task executor to look for `_common.md` documentation on `StandardMaterial3D` and custom shader passes.
*   **Vertex Animation**: The "procedural grass with wind-animated vertex shaders" [demo_prompts.md:17-17]() requires the generator to write code that manipulates the `VERTEX` property in the `vertex()` function of a shader.
*   **3D Assets**: The prompt lists specific models (boat, log, tree) [demo_prompts.md:23-23](). These are dispatched to the `asset_gen.py glb` tool which interfaces with Tripo3D.

Sources: [demo_prompts.md:13-26]()

---

## 3. Amsterdam Cyclist (2D Side-scroller)

The **Amsterdam Cyclist** prompt tests the pipeline's ability to handle 2D coordinates, sprite sheet generation, and parallax scrolling.

### Implementation Logic
*   **Parallax System**: The prompt defines a "Three-layer parallax" [demo_prompts.md:32-32](). The **Scaffold Generator** maps this to `ParallaxBackground` and `ParallaxLayer` nodes in Godot.
*   **Lane Logic**: Instead of free movement, the prompt specifies "4 horizontal lanes stacked vertically" [demo_prompts.md:31-31](). This requires a discrete state-based movement script (W/S keys) rather than a standard 2D platformer controller.
*   **Asset Slicing**: The "caricature types" [demo_prompts.md:31-31]() are generated as 4x4 grids via `asset_gen.py spritesheet` and then processed by `spritesheet_slice.py` to create individual animation frames.

**Amsterdam Cyclist Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language (demo_prompts.md)"
        N1["'Canal water... scrolls fastest'"]
        N2["'Selfie Walker', 'Lost Map Reader'"]
        N3["'Red bike lane - 4 horizontal lanes'"]
    end

    subgraph "Code Entity Space (STRUCTURE.md / GDScript)"
        C1["Background.tscn (ParallaxLayer)"]
        C2["TouristManager.gd (Spawner)"]
        C3["CyclistController.gd (Discrete Lerp)"]
    end

    N1 -->|Maps to| C1
    N2 -->|Maps to| C2
    N3 -->|Maps to| C3
```
Sources: [demo_prompts.md:30-34]()

---

## 4. 3D Alpine Snowboard Simulator

This prompt is the most complex in terms of "feel" and physics. It introduces the concept of "carving," which is a non-trivial physics interaction.

### Technical Challenges
*   **Carving Physics**: The prompt specifies "turns should feel carved with angular momentum, not instant snaps" [demo_prompts.md:42-42](). This instructs the **Script Generation** stage ([3.2]()) to avoid simple rotation and instead use `apply_central_force()` or `look_at()` with heavy interpolation.
*   **Particle Systems**: "Snow spray" [demo_prompts.md:43-43]() requires the creation of `GPUParticles3D` nodes. The script must dynamically adjust the `emitting` property and particle `amount` based on the player's turn velocity.
*   **VQA Verification**: For this game, the **Visual QA** ([3.4]()) uses the "dynamic mode" to record a video of the snowboarder moving down the slope to verify that the "chase cam" [demo_prompts.md:44-44]() follows correctly.

### Pipeline Flow for Alpine Snowboard
1.  **Visual Target**: Gemini generates a screenshot of a snowy slope with a snowboarder [demo_prompts.md:45-45]().
2.  **Decomposition**: `PLAN.md` is created with tasks for: `snow_material`, `board_physics`, `tree_spawner`, and `chase_camera`.
3.  **Execution**: `godot-task` generates the `Snowboarder.gd` script, ensuring it uses `@onready` for camera references and avoids the `:=` operator with polymorphic math [demo_prompts.md:42-43]().

Sources: [demo_prompts.md:38-47]()

---

# Page: Godogen Orchestrator (godogen skill)

# Godogen Orchestrator (godogen skill)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- PROJECT.md
- skills/godogen/SKILL.md

</details>



The **Godogen Orchestrator** (implemented as the `godogen` skill) is the high-level control plane of the pipeline. It is responsible for transforming a natural language prompt into a structured development plan and managing the execution of that plan until a playable Godot project is delivered.

Rather than attempting to generate a game in a single step, the orchestrator decomposes the process into focused, sequential stages. Each stage is governed by specific instructions loaded from sub-files within the skill directory, ensuring the context window remains focused on the current objective.

### The Pipeline Architecture

The orchestrator follows a document-driven workflow where each stage consumes and produces specific Markdown files. These files (`PLAN.md`, `STRUCTURE.md`, `ASSETS.md`) serve as the "source of truth" and the communication interface between the orchestrator and the task executors.

```mermaid
graph TD
    User["User Prompt"] --> VT["Visual Target Generation"]
    VT -->|reference.png| DEC["Game Decomposer"]
    DEC -->|PLAN.md| SCA["Scaffold Generator"]
    SCA -->|STRUCTURE.md| AP["Asset Planner"]
    AP -->|ASSETS.md| LOOP["Orchestration Loop"]
    
    subgraph "Orchestration Loop (Task Dispatch)"
        LOOP -->|Ready Task| GT["godot-task Skill (Forked)"]
        GT -->|Success/Failure| LOOP
        LOOP -->|Commit| GIT["Git History"]
    end
    
    GIT -->|Final Project| Done["Playable Game"]

    style VT stroke-width:2px
    style DEC stroke-width:2px
    style SCA stroke-width:2px
    style AP stroke-width:2px
    style LOOP stroke-width:2px
```
**Sources:** [PROJECT.md:25-56](), [skills/godogen/SKILL.md:23-56]()

---

### Pipeline Stages

#### 2.1 Visual Target Generation
The first step in any project is creating a visual anchor. The system uses Gemini to generate `reference.png`, a high-fidelity mockup of what the final game should look like. This image is not just a reference; it dictates the art direction, camera perspective, and UI style for every subsequent stage.
*   **Key Output:** `reference.png`, `ASSETS.md` (Art Direction section).
*   **For details, see [Visual Target Generation](#2.1).**

#### 2.2 Game Decomposer & PLAN.md
The decomposer analyzes the user's request and the visual target to create a development roadmap. It generates `PLAN.md`, a Directed Acyclic Graph (DAG) of tasks. The philosophy here is pragmatic: routine features are bundled to minimize integration overhead, while complex systems (like custom physics) are isolated.
*   **Key Output:** `PLAN.md`.
*   **For details, see [Game Decomposer & PLAN.md](#2.2).**

#### 2.3 Scaffold Generator & STRUCTURE.md
This stage designs the technical architecture of the Godot project. It creates the `project.godot` file, input mappings, and a complete directory hierarchy. It also produces `STRUCTURE.md`, which maps every scene and script to its intended responsibility, providing a blueprint for the task executors.
*   **Key Output:** `STRUCTURE.md`, `project.godot`, script/scene stubs.
*   **For details, see [Scaffold Generator & STRUCTURE.md](#2.3).**

#### 2.4 Asset Planner & ASSETS.md
Once the architecture is set, the orchestrator identifies every 2D and 3D asset required. It works within a specified cent-based budget, prioritizing "hero" assets over background elements. It populates `ASSETS.md` with specific dimensions and prompts, ensuring visual consistency across the project.
*   **Key Output:** `ASSETS.md` (Asset Tables), updated `PLAN.md`.
*   **For details, see [Asset Planner & ASSETS.md](#2.4).**

#### 2.5 Orchestration Loop & Task Dispatch
The final and longest stage is the execution loop. The orchestrator identifies "ready" tasks from `PLAN.md` (those whose dependencies are met) and dispatches them to the `godot-task` skill. Each task is executed in a forked context to prevent state pollution. The orchestrator handles VQA (Visual QA) failures, performs mid-pipeline recovery if the architecture needs to change, and commits progress to Git after every successful task.
*   **Key Actions:** Task selection, `Skill(skill="godot-task")` invocation, Git commits.
*   **For details, see [Orchestration Loop & Task Dispatch](#2.5).**

---

### Orchestrator State Management

The orchestrator relies on the filesystem and specific Markdown files to maintain state, allowing it to resume interrupted builds or recover from errors.

| File | Role in Orchestration | Code Identifier |
| :--- | :--- | :--- |
| `PLAN.md` | The Task DAG and execution status | [skills/godogen/SKILL.md:58-58]() |
| `STRUCTURE.md` | The architectural map of the project | [skills/godogen/SKILL.md:34-34]() |
| `MEMORY.md` | Persistent log of workarounds and discoveries | [skills/godogen/SKILL.md:94-94]() |
| `ASSETS.md` | Asset manifest and art direction | [skills/godogen/SKILL.md:32-32]() |

### Bridge: Natural Language to Code Entity Space

The following diagram illustrates how the `godogen` skill translates high-level user intent into the concrete files and skill calls used during execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["'Make a 3D racing game'"]
    end

    subgraph "Orchestrator Logic (godogen skill)"
        direction TB
        Init["check_resume_status"]
        Stage1["load: visual-target.md"]
        Stage2["load: decomposer.md"]
        Stage3["load: scaffold.md"]
        Stage4["load: asset-planner.md"]
    end

    subgraph "Code Entity Space (Files & Skills)"
        RefImg["reference.png"]
        PlanMD["PLAN.md"]
        StructMD["STRUCTURE.md"]
        AssetMD["ASSETS.md"]
        TaskSkill["Skill: godot-task"]
    end

    UserReq --> Init
    Init --> Stage1
    Stage1 --> RefImg
    Stage2 --> PlanMD
    Stage3 --> StructMD
    Stage4 --> AssetMD
    PlanMD --> TaskSkill
    StructMD --> TaskSkill
    AssetMD --> TaskSkill

```
**Sources:** [skills/godogen/SKILL.md:13-56](), [PROJECT.md:25-50]()

---

# Page: Visual Target Generation

# Visual Target Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/SKILL.md
- skills/godogen/visual-target.md

</details>



The **Visual Target Generation** stage is the first active step in the Godogen pipeline after a user request is received. Its primary objective is to anchor the project's art direction by generating a single, high-fidelity reference image (`reference.png`) and initializing the `ASSETS.md` file. This visual anchor serves as the "ground truth" for all subsequent stages, including scene scaffolding, asset planning, and Visual QA (VQA) verification.

### Purpose and Scope
By generating a visual target early, Godogen ensures that the AI agents responsible for 3D modeling, UI design, and environment building have a consistent stylistic reference [skills/godogen/visual-target.md:3-4](). This prevents "artistic drift" where different components of the game (e.g., a player character and the environment) are generated in conflicting styles.

---

### Implementation and Data Flow

The orchestrator invokes the `visual-target` stage to produce two primary outputs: a PNG image and a Markdown specification.

#### Visual Target Logic Flow
The following diagram illustrates how the `godogen` orchestrator transitions from a natural language prompt to the creation of the visual target.

**Diagram: Visual Target Data Flow**
```mermaid
graph TD
    UserPrompt["User Request (Natural Language)"] --> Orchestrator["godogen Skill Orchestrator"]
    Orchestrator --> VT_Stage["visual-target.md Logic"]
    
    subgraph "Natural Language Space"
        VT_Stage --> PromptEng["Prompt Engineering (Genre + Style)"]
    end

    subgraph "Code Entity Space"
        PromptEng --> AssetGen["tools/asset_gen.py (image)"]
        AssetGen --> RefPNG["reference.png (1K 16:9)"]
        VT_Stage --> AssetsMD["ASSETS.md (Art Direction)"]
    end

    RefPNG --> Decomposer["decomposer.md (PLAN.md generation)"]
    AssetsMD --> AssetPlanner["asset-planner.md (Asset Tables)"]
```
**Sources:** [skills/godogen/SKILL.md:32-33](), [skills/godogen/visual-target.md:7-11](), [skills/godogen/visual-target.md:25-33]()

---

### Prompt Engineering Strategy

The quality of the entire game's visuals depends on the prompt used to generate `reference.png`. Godogen uses a specific template designed to force the image generator (Gemini) to produce "in-game" aesthetics rather than abstract concept art.

#### The "In-Game" Constraint
The prompt must explicitly describe a screenshot of a game in motion, including UI elements and specific camera perspectives [skills/godogen/visual-target.md:15-19]().

| Component | Description |
| :--- | :--- |
| **Genre/Dimension** | Explicitly states if the game is 2D or 3D and its genre (e.g., "3D Alpine Snowboard Simulator"). |
| **Gameplay Moment** | Focuses on peak action or a representative gameplay loop rather than a title screen or menu. |
| **Perspective** | Defines the camera (First-person, isometric, side-scroller) to match the genre. |
| **Rendering Style** | Keywords like "Clean digital rendering" and "game engine output" are used to avoid painterly or sketchy styles. |

**Sources:** [skills/godogen/visual-target.md:13-21]()

---

### Technical Execution

The visual target is generated using the `asset_gen.py` tool located in the skill's tools directory.

#### CLI Invocation
The orchestrator executes the following command structure:
```bash
python3 ${CLAUDE_SKILL_DIR}/tools/asset_gen.py image \
  --prompt "{engineered_prompt}" \
  --size 1K --aspect-ratio 16:9 -o reference.png
```
**Sources:** [skills/godogen/visual-target.md:7-11]()

#### Art Direction Persistence
Once the image is generated, the orchestrator extracts the core stylistic description and writes it to `ASSETS.md`. This file acts as a persistent memory of the art style that the `asset-planner` will later use to generate individual asset prompts [skills/godogen/visual-target.md:27-33]().

**File Structure: ASSETS.md (Initial State)**
```markdown
# Assets

**Art direction:** <the art style description generated during visual-target stage>
```
**Sources:** [skills/godogen/visual-target.md:29-33]()

---

### Integration with Downstream Stages

The visual target is not merely a preview; it is a functional requirement for the rest of the pipeline.

1.  **Decomposer (`PLAN.md`)**: The decomposer reads `reference.png` to understand the scale and complexity of the game, which informs the number of tasks in the DAG [skills/godogen/SKILL.md:33]().
2.  **Asset Planner**: Uses the "Art direction" block in `ASSETS.md` to ensure that generated 2D sprites and 3D models match the reference [skills/godogen/visual-target.md:27-28]().
3.  **Visual QA**: During the execution of individual tasks, the `godot-task` agent compares its output screenshots against the style established in `reference.png` [skills/godogen/visual-target.md:21]().

**Diagram: System Entity Mapping**
```mermaid
classDiagram
    class Orchestrator["godogen:SKILL.md"] {
        +run_pipeline()
        +generate_visual_target()
    }
    class VisualTargetLogic["visual-target.md"] {
        +prompt_template
        +output_path: reference.png
    }
    class AssetGenTool["tools/asset_gen.py"] {
        +subcommand: image
        +generate(prompt, size, ratio)
    }
    class AssetsDoc["ASSETS.md"] {
        +art_direction: String
    }

    Orchestrator --> VisualTargetLogic : "Stage 1"
    VisualTargetLogic --> AssetGenTool : "Executes CLI"
    AssetGenTool --> AssetsDoc : "Writes initial metadata"
```
**Sources:** [skills/godogen/SKILL.md:15-21](), [skills/godogen/visual-target.md:7-11](), [skills/godogen/visual-target.md:27-33]()

---

# Page: Game Decomposer & PLAN.md

# Game Decomposer & PLAN.md

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/SKILL.md
- skills/godogen/decomposer.md

</details>



The **Game Decomposer** is the second stage of the `godogen` orchestrator pipeline. Its purpose is to transform the high-level natural language game description and the previously generated `reference.png` into a structured, executable development plan stored in `PLAN.md` [skills/godogen/SKILL.md:18-18]().

This stage defines the Task Directed Acyclic Graph (DAG) that the `godot-task` skill will eventually execute. The decomposer prioritizes **task bundling** for routine features and **isolation** for high-risk algorithmic components to minimize integration friction and maximize LLM efficiency [skills/godogen/decomposer.md:13-17]().

## Decomposition Strategy

The decomposer follows a two-phase approach to balance the need for clean signals on difficult problems with the efficiency of broad context for routine tasks [skills/godogen/decomposer.md:81-86]().

### 1. Identify Algorithmic Risks (Isolate)
The system scans for "Hard" features that fail unpredictably or require multiple iteration cycles. These are isolated into early, independent tasks to ensure they work in a vacuum before being integrated into the larger game [skills/godogen/decomposer.md:9-9]().

| Category | Examples of "Hard" Features (Isolate) |
| :--- | :--- |
| **Generation** | Procedural terrain, dungeon layouts, runtime meshes [skills/godogen/decomposer.md:23-23](). |
| **Physics** | Complex vehicle physics (suspension, drifting), motorcycle balance [skills/godogen/decomposer.md:25-25](). |
| **Graphics** | Custom shaders (water, portals), screen-space effects [skills/godogen/decomposer.md:26-26](). |
| **Animation** | Procedural IK, ragdoll blending, runtime bone manipulation [skills/godogen/decomposer.md:24-24](). |
| **Logic** | Dynamic pathfinding that adapts to runtime obstacles [skills/godogen/decomposer.md:28-28](). |

### 2. Bundle Routine Logic (Consolidate)
Patterns that Godot handles natively or that LLMs implement with high reliability are bundled together. Splitting these into small tasks is discouraged as it creates unnecessary merge friction and loss of holistic context [skills/godogen/decomposer.md:13-13]().

**Routine features include:**
*   `CharacterBody` movement (walking, jumping, gravity) [skills/godogen/decomposer.md:35-35]().
*   UI with `Control` nodes (HUDs, menus, health bars) [skills/godogen/decomposer.md:40-40]().
*   Standard collision/triggers and `Area` signals [skills/godogen/decomposer.md:36-36]().
*   `AnimationPlayer` and `AnimationTree` state transitions [skills/godogen/decomposer.md:37-37]().
*   Basic spawning, timers, and wave progression [skills/godogen/decomposer.md:41-41]().

**Sources:** [skills/godogen/decomposer.md:19-44](), [skills/godogen/decomposer.md:81-86]()

## Data Flow: From Description to DAG

The following diagram illustrates how the `godogen` orchestrator uses the `decomposer.md` logic to process input and generate the `PLAN.md` file.

**Decomposer Logic Flow**
```mermaid
graph TD
    UserDesc["User Game Description"] --> Decomposer["godogen/decomposer.md"]
    RefPNG["reference.png (Visual Target)"] --> Decomposer
    
    subgraph Analysis["Decomposition Logic"]
        RiskCheck{"Identify Algorithmic Risks?"}
        RiskCheck -- "Yes" --> Isolate["Create Early Isolated Tasks"]
        RiskCheck -- "No" --> Bundle["Bundle Routine Logic"]
        Isolate --> DAG["Build Task DAG"]
        Bundle --> DAG
    end
    
    Decomposer --> Analysis
    DAG --> PLAN["PLAN.md (Task List)"]
    
    subgraph PlanFields["PLAN.md Structure"]
        PLAN --> Goal["**Goal:**"]
        PLAN --> Req["**Requirements:**"]
        PLAN --> Assets["**Assets needed:**"]
        PLAN --> Verify["**Verify:**"]
    end
```
**Sources:** [skills/godogen/decomposer.md:1-11](), [skills/godogen/decomposer.md:47-69]()

## PLAN.md Structure

The `PLAN.md` file serves as the source of truth for the entire orchestration loop. Each task within it must be independently verifiable via screenshots or video [skills/godogen/decomposer.md:3-3]().

### Mandatory Task Fields
*   **Depends on:** Specifies task numbers that must complete first. Root tasks are marked `(none)` [skills/godogen/decomposer.md:73-73]().
*   **Goal:** A high-level explanation of what the task achieves [skills/godogen/decomposer.md:75-75]().
*   **Requirements:** Testable behaviors. Focuses on *what* the player experiences rather than implementation recipes [skills/godogen/decomposer.md:75-75]().
*   **Assets needed:** Initial description of visual assets. This is later replaced by the **Asset Planner** with concrete file paths [skills/godogen/decomposer.md:76-76]().
*   **Verify:** Specific visual criteria used by the `Visual QA` system to judge pass/fail based on screenshots [skills/godogen/decomposer.md:77-77]().

### The Presentation Video Task
The final task in every `PLAN.md` is a mandatory presentation video task [skills/godogen/SKILL.md:89-89](). This task requires a script that showcases the gameplay in a cinematic ~30-second MP4 format to demonstrate the completed project [skills/godogen/SKILL.md:89-89]().

**Sources:** [skills/godogen/decomposer.md:49-78](), [skills/godogen/SKILL.md:89-89]()

## Orchestrator Integration

Once `PLAN.md` is generated, the orchestrator begins the execution loop. It identifies "ready" tasks (those with all dependencies marked `done`) and dispatches them to the `godot-task` skill [skills/godogen/SKILL.md:47-53]().

**Task Execution State Machine**
```mermaid
stateDiagram-v2
    [*] --> pending: Decomposer Writes PLAN.md
    pending --> in_progress: Orchestrator identifies ready task
    in_progress --> godot_task: Skill(skill='godot-task')
    godot_task --> done: VQA Pass
    godot_task --> fail: VQA Fail (3 cycles)
    fail --> Replan: Orchestrator Analysis
    Replan --> pending: Rewrite PLAN.md
    done --> [*]: All Tasks Finished
```

### Task Status Lifecycle
The orchestrator tracks progress using the `**Status:**` field in `PLAN.md`. Valid statuses include:
*   `pending`: Waiting for dependencies or dispatch [skills/godogen/SKILL.md:58-58]().
*   `in_progress`: Currently being handled by a `godot-task` worker [skills/godogen/SKILL.md:58-58]().
*   `done` / `done (partial)`: Successfully verified [skills/godogen/SKILL.md:58-58]().
*   `skipped`: Task no longer necessary due to a replan [skills/godogen/SKILL.md:58-58]().

**Sources:** [skills/godogen/SKILL.md:39-58](), [skills/godogen/SKILL.md:82-88]()

---

# Page: Scaffold Generator & STRUCTURE.md

# Scaffold Generator & STRUCTURE.md

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/SKILL.md
- skills/godogen/scaffold.md

</details>



The **Scaffold Generator** is the third stage of the `godogen` pipeline. Its primary purpose is to design the Godot project architecture and produce a fully compilable project skeleton. This stage translates the high-level goals in `PLAN.md` and the visual direction from `reference.png` into concrete technical entities: `project.godot` configuration, the `STRUCTURE.md` architecture map, script stubs, and scene builder scripts.

## Purpose and Scope

The scaffold stage defines **what exists and how it connects**, rather than implementing behavior [skills/godogen/scaffold.md:1-4](). It ensures that the project is in a valid state for subsequent tasks to begin implementing specific features. It handles both fresh project creation and incremental updates to existing architectures [skills/godogen/scaffold.md:5-6]().

### Key Responsibilities
*   **Architecture Design**: Mapping the game concept to a node hierarchy and script organization.
*   **Input Mapping**: Defining the `project.godot` input actions required for gameplay.
*   **Compilable Skeleton**: Creating script stubs (`.gd`) and generating scenes (`.tscn`) via builder scripts to ensure the project can be opened in Godot without errors.
*   **Dependency Management**: Importing assets and building scenes in the correct order (leaf scenes first) [skills/godogen/scaffold.md:19-20]().

---

## Technical Workflow

The scaffold process follows a strict sequence to ensure that resources are available before they are referenced by scenes or scripts.

### Build Order and Data Flow

The following diagram illustrates how the scaffold stage transforms natural language and visual targets into a Godot skeleton.

**Scaffold Generation Flow**
```mermaid
graph TD
    subgraph "Input Space"
        REF["reference.png"]
        PLAN["PLAN.md"]
        DESC["Game Description"]
    end

    subgraph "Scaffold Stage (scaffold.md)"
        INIT["Assess Project State"]
        DESIGN["Design Architecture"]
        PROJ["Write project.godot"]
        STRUCT["Write STRUCTURE.md"]
        STUBS["Write Script Stubs"]
        IMPORT["Import Assets (godot --import)"]
        BUILDERS["Write & Run Scene Builders"]
    end

    subgraph "Code Entity Space"
        GODOT_PROJ["project.godot"]
        S_MD["STRUCTURE.md"]
        GD_STUBS["res://scripts/*.gd"]
        TSCN["res://scenes/*.tscn"]
    end

    REF --> DESIGN
    PLAN --> DESIGN
    DESC --> DESIGN
    
    DESIGN --> PROJ
    DESIGN --> STRUCT
    DESIGN --> STUBS
    
    PROJ --> GODOT_PROJ
    STRUCT --> S_MD
    STUBS --> GD_STUBS
    
    GD_STUBS --> BUILDERS
    IMPORT --> BUILDERS
    BUILDERS --> TSCN
```
**Sources:** [skills/godogen/scaffold.md:7-21](), [skills/godogen/SKILL.md:34-35]()

---

## Core Components

### 1. STRUCTURE.md
This file serves as the "source of truth" for the project's architecture. It is always written in full, even during incremental updates, to prevent architectural drift [skills/godogen/scaffold.md:95-96]().

| Section | Content |
| :--- | :--- |
| **Dimension** | Specifies 2D or 3D project type [skills/godogen/scaffold.md:100](). |
| **Input Actions** | Table mapping actions (e.g., `move_forward`) to physical keys [skills/godogen/scaffold.md:102-108](). |
| **Scenes** | List of `.tscn` files, their root types, and child node names [skills/godogen/scaffold.md:109-119](). |
| **Scripts** | Mapping of `.gd` files to scenes, including signal definitions and instantiations [skills/godogen/scaffold.md:120-129](). |
| **Signal Map** | Explicit connections between nodes and script methods [skills/godogen/scaffold.md:130-134](). |
| **Asset Hints** | Contextual clues for the Asset Planner (e.g., "1.8m tall humanoid") [skills/godogen/scaffold.md:135-140](). |

**Sources:** [skills/godogen/scaffold.md:93-142]()

### 2. project.godot & Input Mapping
The scaffold generator creates a `project.godot` file with standardized settings for resolution (1280x720), physics (120 Hz), and rendering [skills/godogen/scaffold.md:31-62]().

Crucially, it declares `[input]` actions using physical keycodes to ensure cross-platform compatibility.
*   **W**: 87, **A**: 65, **S**: 83, **D**: 68 [skills/godogen/scaffold.md:83]().
*   **Mouse Buttons**: Uses `InputEventMouseButton` with specific `button_index` and `button_mask` [skills/godogen/scaffold.md:85-91]().

### 3. Script Stubs
For every script defined in `STRUCTURE.md`, the generator creates a stub file. These stubs include:
*   Correct `extends` keywords [skills/godogen/scaffold.md:166]().
*   Signal declarations [skills/godogen/scaffold.md:169-170]().
*   `@export` variables with default values [skills/godogen/scaffold.md:172-173]().
*   Empty lifecycle methods like `_ready()` and `_physics_process()` [skills/godogen/scaffold.md:175-179]().

### 4. Scene Builder Stubs
Instead of writing `.tscn` files directly (which are prone to serialization errors), Godogen writes GDScript files (e.g., `scenes/build_player.gd`) that extend `SceneTree` [skills/godogen/scaffold.md:187-192]().

These scripts:
1.  Instantiate the root node [skills/godogen/scaffold.md:196]().
2.  Attach the appropriate script [skills/godogen/scaffold.md:200]().
3.  Add children and set their owners [skills/godogen/scaffold.md:203-208]().
4.  Save the result using `ResourceSaver` [skills/godogen/scaffold.md:211]().

**Sources:** [skills/godogen/scaffold.md:163-211]()

---

## Verification and Compilation

The final step of the scaffold stage is the **Compilable Skeleton Requirement**. The generator runs a headless check to ensure the project is valid.

**Verification Command:**
```bash
timeout 60 godot --headless --quit 2>&1
```
The project is considered valid if there are no `ERROR` or `Parser Error` lines in the output [skills/godogen/scaffold.md:21]().

### Scene Dependency Resolution
Scenes must be built in "leaf-first" order. For example, if `main.tscn` contains `player.tscn`, the `build_player.gd` script must be executed before `build_main.gd` [skills/godogen/scaffold.md:20]().

**Entity Association Diagram**
```mermaid
classDiagram
    class StructureMD {
        +Dimension
        +InputActions
        +SceneHierarchy
        +SignalMap
    }
    class ProjectGodot {
        +application/run/main_scene
        +display/window/size
        +input/action_name
    }
    class ScriptStub {
        +extends
        +signals
        +exports
    }
    class SceneBuilder {
        +_initialize()
        +PackedScene.pack()
        +ResourceSaver.save()
    }

    StructureMD ..> ProjectGodot : defines inputs
    StructureMD ..> ScriptStub : defines exports/signals
    StructureMD ..> SceneBuilder : defines hierarchy
    SceneBuilder ..> ScriptStub : loads script
```
**Sources:** [skills/godogen/scaffold.md:93-211](), [skills/godogen/SKILL.md:34-35]()

---

# Page: Asset Planner & ASSETS.md

# Asset Planner & ASSETS.md

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/SKILL.md
- skills/godogen/asset-planner.md

</details>



The **Asset Planner** is the fourth stage of the Godogen orchestrator pipeline [skills/godogen/SKILL.md:20-20](). Its purpose is to analyze the game's architectural requirements and development plan to create a concrete list of 2D and 3D assets. It operates within a strict cost-per-asset budget and updates `ASSETS.md` and `PLAN.md` with specific file paths and metadata (such as real-world scale) to ensure the subsequent coding tasks have all necessary resources.

## Input and Integration

The planner is triggered by the orchestrator after the scaffold stage has defined the project structure [skills/godogen/SKILL.md:36-37](). It consumes several high-level documents to synthesize the asset list:

1.  **PLAN.md**: Reads the "Game Description" and the "Assets needed" fields within individual tasks [skills/godogen/asset-planner.md:11-11, 23-28]().
2.  **STRUCTURE.md**: Extracts "Asset Hints" provided by the scaffold generator to understand which scenes require specific textures or models [skills/godogen/asset-planner.md:23-28]().
3.  **reference.png**: Analyzes the visual composition, proportions, and environment layers to ensure generated assets match the initial visual target [skills/godogen/asset-planner.md:21-22]().
4.  **ASSETS.md (Initial)**: Reads the "Art direction" string generated during the Visual Target stage [skills/godogen/asset-planner.md:41-42]().

### Data Flow Diagram
The following diagram illustrates how the Asset Planner reconciles natural language requirements into concrete file assignments.

**Asset Planning Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REF["reference.png (Visual Target)"]
        PLAN["PLAN.md (Task Requirements)"]
        STRUC["STRUCTURE.md (Asset Hints)"]
        AD["ASSETS.md (Art Direction)"]
    end

    subgraph "Asset Planner Logic"
        RECON["Reconcile & Prioritize"]
        PROMPT["Prompt Engineering per Type"]
        COST["Budget Tracking (cents)"]
    end

    subgraph "Code & File Entity Space"
        PNG["assets/img/*.png"]
        GLB["assets/glb/*.glb"]
        UPD_PLAN["PLAN.md (Updated Assets field)"]
        UPD_ASSETS["ASSETS.md (Asset Tables)"]
    end

    REF --> RECON
    PLAN --> RECON
    STRUC --> RECON
    AD --> PROMPT
    
    RECON --> COST
    COST --> PROMPT
    PROMPT --> PNG
    PNG --> GLB
    
    GLB --> UPD_ASSETS
    PNG --> UPD_ASSETS
    UPD_ASSETS --> UPD_PLAN
```
Sources: [skills/godogen/asset-planner.md:19-54](), [skills/godogen/asset-planner.md:104-115]()

## Cost Model and Budgeting

The planner operates on a "cents per asset" model to prevent unbounded API usage. It is instructed to reserve approximately 10% of the total `budget_cents` for retries [skills/godogen/asset-planner.md:30-38]().

| Asset Type | Cost (Cents) | Technical Detail |
| :--- | :--- | :--- |
| **Texture** | 7¢ | Standard 1K image [skills/godogen/asset-planner.md:33-33]() |
| **HQ Texture / BG** | 10¢ | 2K image using `--size 2K` [skills/godogen/asset-planner.md:34-34]() |
| **Large Map / Panorama** | 15¢ | 4K image using `--size 4K` [skills/godogen/asset-planner.md:35-35]() |
| **3D Model** | 37¢ | 7¢ (Reference Image) + 30¢ (Tripo3D GLB) [skills/godogen/asset-planner.md:36-36]() |

## Art Direction Propagation

The planner does not blindly prepend the global "Art direction" string to every asset prompt. Instead, it translates the style according to the technical requirements of the asset type [skills/godogen/asset-planner.md:40-49]():

*   **Textures**: Focus on tiling properties and material descriptions; style language is often omitted to ensure clean repetition [skills/godogen/asset-planner.md:43-43]().
*   **3D Models**: Prompts prioritize "clean studio lighting" and "neutral presentation" to assist the image-to-mesh conversion process [skills/godogen/asset-planner.md:44-44]().
*   **Backgrounds**: These receive the most heavy-handed application of the art direction language to anchor the scene's atmosphere [skills/godogen/asset-planner.md:45-45]().

## ASSETS.md Specification

The primary output of this stage is the completion of `ASSETS.md`. A critical requirement is the **Size** column, which provides the `godot-task` agent with physical dimensions for the game world [skills/godogen/asset-planner.md:65-73]().

### Asset Metadata Requirements
*   **3D Models**: Dimensions in meters (e.g., `1.8m tall`) [skills/godogen/asset-planner.md:69-69]().
*   **Textures**: UV tile scale in meters (e.g., `2m tile`) [skills/godogen/asset-planner.md:70-70]().
*   **Sprites**: Viewport pixel dimensions (e.g., `128x128 px`) [skills/godogen/asset-planner.md:72-72]().
*   **Backgrounds**: Target resolution and behavior (e.g., `1920x1080, fullscreen`) [skills/godogen/asset-planner.md:71-71]().

Sources: [skills/godogen/asset-planner.md:65-102]()

## Updating the Plan

Once assets are generated and paths are finalized, the planner updates `PLAN.md`. It replaces the abstract `**Assets needed**` field with a concrete `**Assets:**` field [skills/godogen/asset-planner.md:104-112](). This ensures that when a `godot-task` worker begins a task, it has direct references to the files it must load and the scales it must apply.

**Orchestrator Asset Mapping Logic**
```mermaid
classDiagram
    class AssetPlanner {
        +analyzeInputs(PLAN, STRUCTURE, reference_png)
        +prioritize(budget_cents)
        +generateAssets()
        +updatePlan()
    }

    class PLAN_md {
        +GameDescription
        +Tasks[]
        +updateTaskAssets(taskId, assetPaths)
    }

    class ASSETS_md {
        +ArtDirection
        +ModelTable
        +TextureTable
        +SpriteTable
    }

    AssetPlanner --> PLAN_md : Reads requirements
    AssetPlanner --> ASSETS_md : Writes asset tables
    AssetPlanner ..> PLAN_md : Injects concrete paths into Tasks
```
Sources: [skills/godogen/asset-planner.md:19-30](), [skills/godogen/asset-planner.md:104-115]()

## Common Implementation Pitfalls

The Asset Planner is designed to avoid several common generative AI failures in game development:
1.  **Detail Oversaturation**: Avoiding high-detail images for small tiles which result in visual noise [skills/godogen/asset-planner.md:58-58]().
2.  **Procedural Overuse**: Ensuring that characters and artistic props use generated assets rather than poor-quality procedural code shapes [skills/godogen/asset-planner.md:61-61]().
3.  **Character Inconsistency**: Enforcing that all animations for a single character are placed in one sprite sheet, as the generator cannot maintain character consistency across separate sessions [skills/godogen/asset-planner.md:63-63]().

Sources: [skills/godogen/asset-planner.md:56-64]()

---

# Page: Orchestration Loop & Task Dispatch

# Orchestration Loop & Task Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- PROJECT.md
- skills/godogen/SKILL.md

</details>



The **godogen** orchestrator is the high-level brain of the pipeline. Its primary responsibility is managing the lifecycle of a game project by iterating through the `PLAN.md` task Directed Acyclic Graph (DAG), dispatching work to the specialized `godot-task` skill, and ensuring the project reaches a "done" state through visual verification and git-backed persistence.

## The Orchestration Lifecycle

The orchestrator operates as a state machine that reads from and writes to the project's Markdown state files. It is designed to be resumable; if the process is interrupted, it checks for the existence of `PLAN.md` to determine whether to start a fresh pipeline or continue from the last pending task [skills/godogen/SKILL.md:28-30]().

### High-Level Execution Flow
The following diagram illustrates the transition from the initial planning stages to the core execution loop.

**Orchestrator Control Flow**
```mermaid
graph TD
    A["User Prompt"] --> B{"PLAN.md exists?"}
    B -- "No" --> C["1. Visual Target (visual-target.md)"]
    C --> D["2. Decomposition (decomposer.md)"]
    D --> E["3. Architecture (scaffold.md)"]
    E --> F["4. Asset Planning (asset-planner.md)"]
    F --> G["PLAN.md Initialized"]
    B -- "Yes" --> G
    
    G --> H["Find Next Ready Task (Status: pending & Deps: done)"]
    H --> I{"Ready Task Found?"}
    I -- "Yes" --> J["Set Status: in_progress"]
    J --> K["Skill(skill='godot-task')"]
    K --> L["Handle VQA Result / Update PLAN.md"]
    L --> M["git add . && git commit"]
    M --> H
    I -- "No" --> N["Final Summary & Presentation Video"]
```
Sources: [skills/godogen/SKILL.md:25-56](), [PROJECT.md:27-56]()

## Task Dispatch & Context Isolation

Godogen uses a "forked context" strategy for task execution. When the orchestrator identifies a ready task, it invokes the `godot-task` skill using `context: fork` [PROJECT.md:39-40](). 

### Dispatch Mechanism
1.  **Dependency Resolution**: The orchestrator scans `PLAN.md` for tasks where `Status: pending` and all IDs listed in `Depends on:` have `Status: done` [skills/godogen/SKILL.md:47-48]().
2.  **Target Inference**: Before dispatching, the orchestrator fills the `Targets:` field in `PLAN.md`. It uses the `STRUCTURE.md` map to identify which concrete files (e.g., `scenes/player.tscn`, `scripts/enemy.gd`) are expected to change for that specific task [skills/godogen/SKILL.md:41-43]().
3.  **The Skill Call**: The entire task block from `PLAN.md` is passed as the argument to the `godot-task` skill [skills/godogen/SKILL.md:62-72](). This ensures the worker has the goal, requirements, and verification criteria without needing the full history of previous tasks.

**Task Dispatch Data Flow**
```mermaid
graph LR
    subgraph "Orchestrator Space (godogen)"
        PLAN["PLAN.md (Task DAG)"]
        STRUC["STRUCTURE.md (File Map)"]
        LOOP["Orchestration Loop"]
    end

    subgraph "Worker Space (godot-task)"
        EXEC["Task Executor"]
        VQA["Visual QA Loop"]
    end

    LOOP -- "Reads Task ID" --> PLAN
    LOOP -- "Infers Targets" --> STRUC
    PLAN -- "Task Block (Goal/Reqs)" --> EXEC
    EXEC -- "Screenshots & VQA Report" --> VQA
    VQA -- "Pass/Fail/Warning" --> LOOP
    LOOP -- "Update Status" --> PLAN
```
Sources: [skills/godogen/SKILL.md:39-53](), [PROJECT.md:39-48]()

## Handling VQA and Recovery

The orchestrator does not blindly accept task completion. It evaluates the outcome of the `godot-task` run, specifically focusing on the Visual QA (VQA) verdict [skills/godogen/SKILL.md:80-82]().

### VQA Verdict Responses
*   **Pass / Warning**: The orchestrator marks the task as `done` and moves to the next task [skills/godogen/SKILL.md:84]().
*   **Fail**: If `godot-task` fails after its internal 3-cycle limit, the orchestrator must perform **Mid-Pipeline Recovery** [skills/godogen/SKILL.md:85-87]().

### Recovery Strategies
If a task reveals a fundamental flaw in the architecture or plan, the orchestrator can:
1.  **Reset Scenes/Scripts**: Regenerate the project skeleton if the files have become corrupted or the architecture is no longer fit for purpose [skills/godogen/SKILL.md:76]().
2.  **Rewrite the Plan**: Edit `PLAN.md` to change the implementation order or add intermediate debugging tasks [skills/godogen/SKILL.md:77]().
3.  **Regenerate Assets**: If VQA fails due to visual assets (e.g., "character is a white cube"), the orchestrator triggers a new asset generation cycle [skills/godogen/SKILL.md:78]().

Sources: [skills/godogen/SKILL.md:74-89](), [PROJECT.md:21-22]()

## Progress Persistence

To maintain a clean and revertible state, the orchestrator performs a git commit after every successful task completion [skills/godogen/SKILL.md:52]().

| Action | Purpose |
| :--- | :--- |
| `git add .` | Stages all changes, including generated `.tscn`, `.gd`, and `.png` files. |
| `git commit -m "Task N done"` | Creates a checkpoint. This allows the orchestrator (or a human) to roll back if a later task introduces a regression that VQA catches. |
| `MEMORY.md` Update | The orchestrator and task executor log discoveries and workarounds here to ensure "institutional memory" persists across the forked contexts [skills/godogen/SKILL.md:94](). |

Sources: [skills/godogen/SKILL.md:52](), [skills/godogen/SKILL.md:94]()

---

# Page: Godot Task Executor (godot-task skill)

# Godot Task Executor (godot-task skill)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godot-task/SKILL.md
- skills/godot-task/coordination.md

</details>



The **Godot Task Executor** (`godot-task` skill) is the worker component of the Godogen pipeline. While the Orchestrator manages the high-level project plan, the Task Executor is responsible for the ground-level implementation of individual tasks defined in `PLAN.md`. It operates in a specialized "forked" context, focusing on a tight loop of code generation, automated testing, and visual verification.

### Purpose and Scope
The primary goal of the `godot-task` skill is to transform a task's **Goal** and **Requirements** into functional Godot assets (scenes and scripts). It ensures that every contribution to the codebase is not only syntactically correct but also visually and logically aligned with the project's art direction and mechanics.

The executor follows a strict **implement → screenshot → verify → VQA** loop to minimize regressions and ensure high-quality output before reporting back to the Orchestrator.

### The Task Execution Workflow
The executor processes a task through a sequence of phases, moving from environment preparation to final evidence storage.

| Phase | Action | Key Command / Tool |
| :--- | :--- | :--- |
| **1. Analysis** | Read `PLAN.md` targets and `MEMORY.md` for context. | N/A |
| **2. Import** | Generate `.import` files for new textures/models. | `godot --headless --import` |
| **3. Implementation** | Generate `.tscn` (scenes) and `.gd` (scripts). | Scene Builders / Script Templates |
| **4. Validation** | Check for GDScript parse errors. | `godot --headless --quit` |
| **5. Testing** | Run the test harness and capture visual output. | `test/test_{id}.gd` + `--write-movie` |
| **6. Visual QA** | Compare output against `reference.png` via VQA. | `visual_qa.py` |

Sources: [skills/godot-task/SKILL.md:32-52](), [skills/godot-task/SKILL.md:79-88]()

### System Bridge: Natural Language to Code Entity
The following diagram illustrates how the Task Executor bridges high-level requirements from `PLAN.md` into concrete Godot engine entities.

**Task Implementation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (PLAN.md)"
        A["Task Goal & Requirements"]
        B["Verify Scenario"]
    end

    subgraph "Code Entity Space (Godot Project)"
        C["Scene Builder (extends SceneTree)"]
        D["Runtime Script (extends Node)"]
        E["Test Harness (test/test_*.gd)"]
        F[".tscn File (PackedScene)"]
    end

    A -->|"Generates"| C
    A -->|"Generates"| D
    C -->|"Produces"| F
    B -->|"Implemented by"| E
    E -->|"Loads & Validates"| F
    E -->|"Tests Behavior of"| D
```
Sources: [skills/godot-task/SKILL.md:34-44](), [skills/godot-task/coordination.md:1-10]()

### Coordination of Scenes and Scripts
A critical aspect of the executor's role is ensuring that programmatically generated scenes and scripts interface correctly. Because scenes are built headlessly via GDScript "builders," the executor must maintain strict naming conventions so that scripts can find nodes at runtime.

*   **Order of Operations:** Scenes are always generated first to define the hierarchy.
*   **Node Naming:** Builders must set `.name` explicitly to match `@onready` path expectations in scripts.
*   **Signal Logic:** Signals are connected within the script's `_ready()` function, not inside the scene builder, to ensure reliability.

For details on the implementation of these components, see:
*   **[Scene Generation](#3.1)**: Building `.tscn` files programmatically.
*   **[Script Generation](#3.2)**: Writing runtime behavior and logic.

Sources: [skills/godot-task/coordination.md:1-33]()

### Verification and Quality Assurance
The executor does not consider a task "Done" simply because the code compiles. It uses a visual feedback loop to confirm that the implementation matches the intended design.

**The Verification Loop**
```mermaid
graph LR
    subgraph "Iteration Loop"
        direction TB
        STEP1["Generate/Fix Code"]
        STEP2["Capture Screenshot/Video"]
        STEP3["Visual QA (Gemini VQA)"]
        
        STEP1 --> STEP2
        STEP2 --> STEP3
        STEP3 -->|"FAIL (Iterate)"| STEP1
    end
    
    STEP3 -->|"PASS"| DONE["Report to Orchestrator"]
    STEP3 -->|"3x FAIL"| ESCALATE["Escalate to Orchestrator"]
```
Sources: [skills/godot-task/SKILL.md:54-62]()

For details on the testing and QA infrastructure, see:
*   **[Test Harness & Screenshot Capture](#3.3)**: Capturing frames and video from headless Godot.
*   **[Visual QA (VQA)](#3.4)**: Automated visual auditing using Gemini Flash.

### Error Handling and Memory
The executor is equipped to handle common Godot-specific errors, such as type inference issues with `:=` or missing `.import` files. Discoveries made during a task (e.g., a specific workaround for a physics bug) are recorded in `MEMORY.md` to inform future tasks.

Sources: [skills/godot-task/SKILL.md:90-98]()

---

# Page: Scene Generation

# Scene Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godot-task/SKILL.md
- skills/godot-task/coordination.md

</details>



In the Godogen pipeline, scenes are not created manually via the Godot Editor GUI. Instead, they are programmatically generated using **headless GDScript scene builders**. These builders are standalone scripts that extend `SceneTree` and, when executed, instantiate nodes, configure properties, and serialize the resulting hierarchy into a `.tscn` file.

## Scene Builder Implementation

A scene builder is a transient script responsible for constructing the static or initial state of a game scene. It must follow a specific execution pattern to ensure the engine properly serializes the node tree.

### Key Requirements
*   **Inheritance:** The script must `extends SceneTree` to run headlessly via the `--script` flag [skills/godot-task/SKILL.md:83-84]().
*   **Entry Point:** Logic is placed in the `_initialize()` function.
*   **The Owner Chain:** For a node to be saved into a `.tscn` file, it must have its `owner` property set to the root node of the scene being saved [skills/godot-task/scene-generation.md:15-20]().
*   **Termination:** The script must call `quit()` at the end of `_initialize()` to prevent the headless process from hanging [skills/godot-task/SKILL.md:94-94]().

### Technical Workflow Diagram
The following diagram illustrates the flow from a task definition to a generated scene file.

**Scene Generation Process**
```mermaid
graph TD
    subgraph "Input Space"
        A["PLAN.md Task"] -- "Targets: scenes/map.tscn" --> B["STRUCTURE.md"]
        B -- "Node Hierarchy & Scripts" --> C["Scene Builder Script"]
    end

    subgraph "Code Entity Space (GDScript)"
        C -- "extends SceneTree" --> D["_initialize()"]
        D --> E["Asset Loading: load()"]
        E --> F["Node Instantiation: .new()"]
        F --> G["Set .name & Properties"]
        G --> H["Set .owner = root"]
        H --> I["PackedScene.pack(root)"]
        I --> J["ResourceSaver.save()"]
    end

    subgraph "Output"
        J --> K[".tscn File"]
    end
```
Sources: [skills/godot-task/SKILL.md:34-39](), [skills/godot-task/scene-generation.md:5-25](), [skills/godot-task/coordination.md:5-8]()

---

## Asset Loading & Import Patterns

Before a scene builder can utilize external assets (such as `.glb` models or `.png` textures), they must be imported by the Godot engine to generate the necessary `.import` metadata files.

1.  **Mandatory Import:** Run `godot --headless --import` before executing any scene builder [skills/godot-task/SKILL.md:38-38](). Failure to do this causes `load()` to return null or "No loader found" errors [skills/godot-task/SKILL.md:80-81]().
2.  **GLB Orientation:** When instantiating 3D models from GLB files, builders often need to apply a 180-degree Y-axis rotation if the model's forward vector (Z+) does not align with Godot's forward vector (Z-).
3.  **Material Overrides:** Programmatic scenes frequently use `set_surface_override_material()` to apply generated textures to specific mesh slots of an imported GLB.

Sources: [skills/godot-task/SKILL.md:38-38](), [skills/godot-task/SKILL.md:80-81](), [skills/godot-task/scene-generation.md:40-45]()

---

## Coordinating Scenes and Scripts

Scene builders define the "skeleton" of the game object, while runtime scripts provide the "brain." This separation requires strict naming conventions.

| Requirement | Implementation Detail |
| :--- | :--- |
| **Node Naming** | The builder MUST set `node.name = "String"` to match the `@onready` path in the runtime script [skills/godot-task/coordination.md:5-6](). |
| **Script Attachment** | Use `node.set_script(load("res://scripts/path.gd"))` within the builder [skills/godot-task/coordination.md:7-7](). |
| **Signal Connection** | Do NOT connect signals in the builder. Connect them in the runtime script's `_ready()` function [skills/godot-task/coordination.md:8-8](). |
| **Type Matching** | The script's `extends` type (e.g., `CharacterBody3D`) must match the class instantiated in the builder [skills/godot-task/coordination.md:9-9](). |

### Entity Association Diagram
This diagram shows how the Scene Builder's property assignments map to the Runtime Script's variable declarations.

**Builder-to-Script Mapping**
```mermaid
classDiagram
    class SceneBuilder {
        +String node_name = "Player"
        +GDScript script_path = "player.gd"
        +create_hierarchy()
        +set_script()
    }
    class RuntimeScript {
        +@onready var player_node
        +extends CharacterBody3D
        +_ready()
        +connect_signals()
    }
    SceneBuilder --|> RuntimeScript : "node.name matches $NodeName"
    SceneBuilder --|> RuntimeScript : "node.set_script() attaches"
```
Sources: [skills/godot-task/coordination.md:11-33]()

---

## Prototyping and Environment

### CSG (Constructive Solid Geometry)
For structural elements like walls, floors, or simple placeholders, scene builders use CSG nodes (e.g., `CSGBox3D`, `CSGCombiner3D`). This allows for rapid prototyping of level geometry without requiring external 3D models [skills/godot-task/scene-generation.md:50-55]().

### Collision Shape Selection
Scene builders are responsible for generating physics collision shapes. 
*   **Simple:** `CollisionShape3D` with a `BoxShape3D` or `SphereShape3D`.
*   **Complex:** For GLB models, builders call `create_trimesh_collision()` or `create_convex_collision()` on the `MeshInstance3D` nodes [skills/godot-task/scene-generation.md:60-65]().

### Environment and Lighting
A dedicated "World" or "Main" scene builder typically handles:
*   **WorldEnvironment:** Setting up the `Sky` and `Environment` (Glow, Tonemapping).
*   **DirectionalLight3D:** Configuring the "Sun" with shadows enabled.
*   **Camera3D:** Placing the initial viewpoint based on the visual target [skills/godot-task/scene-generation.md:70-75]().

Sources: [skills/godot-task/scene-generation.md:50-75](), [skills/godot-task/SKILL.md:47-48]()

---

# Page: Script Generation

# Script Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godot-task/SKILL.md
- skills/godot-task/coordination.md

</details>



Script generation is the phase where runtime logic is implemented for Godot nodes. This process follows the creation of scenes to ensure that scripts can correctly reference the node hierarchy and types defined in the `.tscn` files. The primary goal is to produce functional, type-safe GDScript files (`.gd`) that implement the behaviors described in `PLAN.md` and adhere to the architecture in `STRUCTURE.md`.

## Workflow and Integration

Script generation is the fourth step in the **godot-task** executor workflow [skills/godot-task/SKILL.md:40-40](). It occurs after scene generation because scripts often rely on specific node names and types established during the scene building process [skills/godot-task/coordination.md:5-5]().

### Execution Steps
1.  **Analyze Targets**: Identify `.gd` files required by the task [skills/godot-task/SKILL.md:36-36]().
2.  **Scene Alignment**: Ensure the script's `extends` clause matches the node type it will be attached to in the scene [skills/godot-task/coordination.md:9-9]().
3.  **Implementation**: Write the logic, focusing on `@onready` variable initialization and signal connections.
4.  **Validation**: Run `godot --headless --quit` to check for parse errors across the project [skills/godot-task/SKILL.md:86-88]().
5.  **Test Harness**: Create a verification script in `test/` to execute the logic and capture visual evidence [skills/godot-task/SKILL.md:43-44]().

### Script Generation Data Flow
The following diagram illustrates how the `godot-task` executor transforms architectural requirements into functional runtime scripts.

**Script Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PLAN["PLAN.md Task Goal"]
        STRUCT["STRUCTURE.md Signal Map"]
    end

    subgraph "Code Entity Space"
        TASK_EXEC["godot-task Executor"]
        SCENE_BUILDER["Scene Builder Script"]
        RUNTIME_SCRIPT["Runtime .gd Script"]
        NODE["Godot Node Instance"]
    end

    PLAN --> TASK_EXEC
    STRUCT --> TASK_EXEC
    TASK_EXEC --> SCENE_BUILDER
    SCENE_BUILDER -- "node.set_script()" --> RUNTIME_SCRIPT
    SCENE_BUILDER -- "node.name = 'X'" --> NODE
    RUNTIME_SCRIPT -- "@onready var x = $X" --> NODE
    RUNTIME_SCRIPT -- "signal.connect()" --> RUNTIME_SCRIPT
```
Sources: [skills/godot-task/coordination.md:1-33](), [skills/godot-task/SKILL.md:32-52]()

## Coordination with Scenes

A critical requirement for script generation is predictability in node naming. Because scripts use the `$` operator or `get_node()` to access children, the scene builder must explicitly set the `.name` property of nodes [skills/godot-task/coordination.md:6-6]().

| Aspect | Requirement | Rationale |
| :--- | :--- | :--- |
| **Node Naming** | `node.name = "PredictableName"` | Allows `@onready var n = $PredictableName` [skills/godot-task/coordination.md:17-19]() |
| **Attachment** | `node.set_script(load("path"))` | Done in the scene builder to link logic to the node [skills/godot-task/coordination.md:7-7]() |
| **Inheritance** | `extends NodeTypeName` | Must match the class instantiated in the builder [skills/godot-task/coordination.md:9-9]() |
| **Signals** | `signal.connect(callable)` | Must be done in `_ready()`, not in the scene builder [skills/godot-task/coordination.md:8-8]() |

Sources: [skills/godot-task/coordination.md:1-33]()

## Technical Implementation Patterns

### @onready Usage
Scripts should use `@onready` for node references to ensure that the scene tree is fully initialized before the script attempts to access its children. This prevents "null instance" errors during the `_ready()` call [skills/godot-task/coordination.md:28-28]().

### Signal Connection Timing
Signals must be connected programmatically within the script's `_ready()` function [skills/godot-task/coordination.md:31-31](). Since scripts are not instantiated during the headless scene building phase (where `.tscn` files are written), connections made in the builder would not persist or function correctly at runtime.

### Critical Rule: Type Inference (`:=`)
A strict rule exists regarding the use of the static type inference operator `:=`. It must **not** be used with `instantiate()` or polymorphic math functions where the engine might struggle to determine the exact class at compile time [skills/godot-task/SKILL.md:93-93](). Failure to follow this results in "Cannot infer type" parser errors.

### Code Structure Example
This example demonstrates the relationship between a scene builder and the generated runtime script.

**System Entity Mapping**
```mermaid
graph LR
    subgraph "Scene Builder (Build Time)"
        SB_VAR["var player := CharacterBody3D.new()"]
        SB_NAME["player.name = 'Player'"]
        SB_SCRIPT["player.set_script(...)"]
    end

    subgraph "Runtime Script (Execution Time)"
        RS_EXT["extends CharacterBody3D"]
        RS_REF["@onready var hitbox: Area3D = $Hitbox"]
        RS_SIG["hitbox.body_entered.connect(...)"]
    end

    SB_NAME -.-> RS_REF
    SB_SCRIPT -.-> RS_EXT
```
Sources: [skills/godot-task/coordination.md:11-33]()

## Common Patterns and Quirks

### VehicleBody3D Patterns
When generating scripts for vehicles, the logic must interface with `VehicleBody3D` properties such as `engine_force`, `brake`, and `steering`. These scripts typically reside in the `scripts/` directory and are attached to the root `VehicleBody3D` node created by the scene builder.

### Error Handling during Generation
If the Godot parser returns errors during the validation step (`godot --headless --quit`), the executor must:
1.  Read the stderr/stdout for the specific line number [skills/godot-task/SKILL.md:90-91]().
2.  Check for `Invalid call` errors, which usually indicate a mismatch between the script's `extends` type and the methods being called [skills/godot-task/SKILL.md:92-92]().
3.  Consult the `doc_api/` for the correct method signatures [skills/godot-task/SKILL.md:92-92]().

Sources: [skills/godot-task/SKILL.md:77-95](), [skills/godot-task/coordination.md:1-10]()

---

# Page: Test Harness & Screenshot Capture

# Test Harness & Screenshot Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godot-task/SKILL.md
- skills/godot-task/capture.md

</details>



The Test Harness and Screenshot Capture system provides the visual verification loop for the Godot Task Executor. It enables headless execution of Godot scenes with frame-perfect capture, allowing the system to "see" the results of code generation through both manual inspection and automated Visual QA (VQA).

## System Overview

The capture process is designed to work in diverse environments, ranging from local workstations with dedicated GPUs to headless CI/CD servers. It utilizes Godot's `--write-movie` feature to ensure deterministic frame capture regardless of system performance.

### Logic Flow: Implement to Verify

The following diagram illustrates the transition from code generation to visual evidence:

**Visual Verification Pipeline**
```mermaid
graph TD
    subgraph "Implementation Phase"
        A["Generate Scene (.tscn)"] --> B["Generate Script (.gd)"]
        B --> C["godot --headless --import"]
    end

    subgraph "Test Phase"
        C --> D["Write test/test_{id}.gd"]
        D --> E{"GPU Detected?"}
        E -- "Yes" --> F["Run with Hardware Vulkan"]
        E -- "No" --> G["Run with xvfb + lavapipe"]
    end

    subgraph "Capture Phase"
        F --> H["--write-movie frame.png"]
        G --> H
        H --> I["screenshots/{task}/frameNNNN.png"]
        I --> J["Visual QA (VQA)"]
    end

    style A stroke-width:2px
    style D stroke-width:2px
    style I stroke-width:2px
```
Sources: [skills/godot-task/SKILL.md:32-52](), [skills/godot-task/capture.md:7-21]()

## GPU Detection & Fallback

To provide high-quality visuals (shadows, SSR, SSAO, volumetric fog), the harness attempts to detect a hardware-accelerated X11 display.

*   **Hardware Path:** If a display with NVIDIA/AMD drivers is found via `glxinfo`, the system uses `--rendering-method forward_plus` [skills/godot-task/capture.md:11-20]().
*   **Software Path:** If no GPU is found, it falls back to `xvfb-run` using the `lavapipe` software rasterizer with `--rendering-driver vulkan` [skills/godot-task/capture.md:35-40]().

| Feature | Hardware (GPU) | Software (xvfb) |
| :--- | :--- | :--- |
| **Rendering Method** | `forward_plus` | `vulkan` |
| **Visual Effects** | Full (Global Illumination, Fog) | Basic Rasterization |
| **Performance** | High | Low |
| **Video Support** | Supported | Not Recommended |

Sources: [skills/godot-task/capture.md:7-21](), [skills/godot-task/capture.md:53-56]()

## Writing Test Scripts

Test scripts are specialized `SceneTree` scripts located in the `test/` directory. They are responsible for setting up the environment, instantiating the scene under test, and controlling the camera or simulation.

### Key Requirements
1.  **Inheritance:** Must extend `SceneTree` or a node that can run as a script [skills/godot-task/SKILL.md:19-19]().
2.  **Scene Setup:** Manually load and instantiate the `.tscn` files generated in the task [skills/godot-task/SKILL.md:34-37]().
3.  **Assertions:** Use console output (e.g., `print("ASSERT FAIL: ...")`) to signal logic errors during the run [skills/godot-task/SKILL.md:49-49]().
4.  **Termination:** The script must eventually call `quit()` or be terminated by the `--quit-after {N}` flag in the command line [skills/godot-task/SKILL.md:94-94]().

Sources: [skills/godot-task/SKILL.md:43-50](), [skills/godot-task/SKILL.md:90-95]()

## Capture Configurations

The system uses different frame rates and durations based on the nature of the task. This ensures that static scenes don't waste disk space, while dynamic physics-based scenes remain stable.

### Static vs. Dynamic Timing

| Scene Type | Flag: `--fixed-fps` | Flag: `--quit-after` | Purpose |
| :--- | :--- | :--- | :--- |
| **Static** | `1` | `1-8` | Terrain, UI, or single models. Multiple frames allow for camera orbits. |
| **Dynamic** | `10` | `30-100` | Physics, character movement, or VFX. Higher FPS prevents physics tunneling. |

Sources: [skills/godot-task/capture.md:47-52]()

### Screenshot Execution
The command below is the standard execution pattern for capturing task evidence:
```bash
# Example for a dynamic task
timeout 30 xvfb-run -a -s '-screen 0 1280x720x24' godot --rendering-driver vulkan \
    --write-movie screenshots/{task_folder}/frame.png \
    --fixed-fps 10 --quit-after 50 \
    --script test/test_{task_id}.gd
```
Sources: [skills/godot-task/capture.md:35-41]()

## Video Presentation & FFmpeg

For the final "Presentation" task in `PLAN.md`, the system generates a high-quality video. This requires a GPU display and involves a post-processing step to convert Godot's raw output into a web-friendly format.

1.  **Capture:** Godot outputs a sequence or a MJPEG AVI using `--write-movie` [skills/godot-task/capture.md:61-64]().
2.  **Transcode:** `ffmpeg` converts the AVI to H.264 MP4 with specific flags for streaming compatibility [skills/godot-task/capture.md:65-71]().
    *   `-pix_fmt yuv420p`: Ensures compatibility with most video players.
    *   `-movflags +faststart`: Allows the video to begin playing before it is fully downloaded (useful for LLM/Web interfaces).
    *   `-crf 28`: Balances file size (targeting 2-5MB) and visual quality.

Sources: [skills/godot-task/capture.md:53-74]()

## Data Flow: Test to Orchestrator

The capture system feeds data back to the Orchestrator to determine if a task is complete or requires another iteration.

**Capture Data Flow**
```mermaid
graph LR
    subgraph "Godot Worker"
        T["test/test_task.gd"] -- "stdout" --> P["Process Output"]
        T -- "--write-movie" --> S["screenshots/task/"]
    end

    subgraph "Analysis"
        P -- "Search for 'ASSERT FAIL'" --> V["Validation Result"]
        S -- "Gemini Vision" --> VQA["Visual QA Verdict"]
    end

    subgraph "Reporting"
        V --> R["Task Report"]
        VQA --> R
        R -- "Success/Failure" --> O["PLAN.md Status"]
    end

    style T stroke-width:2px
    style S stroke-width:2px
    style R stroke-width:2px
```
Sources: [skills/godot-task/SKILL.md:43-52](), [skills/godot-task/SKILL.md:63-75]()

---

# Page: Visual QA (VQA)

# Visual QA (VQA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godot-task/SKILL.md
- skills/godot-task/capture.md

</details>



The Visual QA (VQA) phase is the final automated validation step in the **implement → screenshot → verify → VQA** loop. It utilizes multimodal LLMs (specifically Gemini Flash) to analyze captured engine output against the original art direction and task requirements. This process ensures that generated scenes not only function correctly but also adhere to the project's aesthetic goals.

## Overview and Purpose

The VQA loop serves as a bridge between raw engine output (screenshots) and the high-level goals defined in `PLAN.md` and `reference.png`. It is designed to catch "soft" failures that automated unit tests cannot detect, such as poor lighting, geometry clipping, or deviations from the established color palette.

### Key Objectives
*   **Artistic Alignment:** Compare the current task output against `reference.png` for consistency in style and scale [skills/godot-task/SKILL.md:45-48]().
*   **Requirement Verification:** Confirm that the visual evidence matches the "Verify" description in the task [skills/godot-task/SKILL.md:45-46]().
*   **Regression Detection:** Identify obvious bugs like floating objects, UI overlap, or missing textures [skills/godot-task/SKILL.md:47-49]().

## The VQA Workflow

The VQA process is triggered after the `godot-task` executor has successfully generated a scene and captured screenshots via the test harness.

### Logic Flow Diagram
The following diagram illustrates the transition from the "Natural Language Space" (Requirements/Plans) to the "Code Entity Space" (Screenshots/QA Reports).

Title: VQA Implementation Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        PLAN["PLAN.md (Task Requirements)"]
        REF_PNG["reference.png (Visual Target)"]
    end

    subgraph "Code Entity Space"
        TEST_HARNESS["test/test_{task_id}.gd"]
        CAPTURE["capture.md Logic"]
        SCREENSHOTS["screenshots/{task_folder}/*.png"]
        VQA_SCRIPT["visual_qa.py"]
        VQA_REPORT["visual-qa/{N}.md"]
    end

    PLAN -->|Defines Verify Scenario| TEST_HARNESS
    TEST_HARNESS -->|Executed by| CAPTURE
    CAPTURE -->|Produces| SCREENSHOTS
    SCREENSHOTS -->|Input to| VQA_SCRIPT
    REF_PNG -->|Input to| VQA_SCRIPT
    VQA_SCRIPT -->|Generates| VQA_REPORT
    VQA_REPORT -->|Feedback to| PLAN
```
Sources: [skills/godot-task/SKILL.md:32-52](), [skills/godot-task/capture.md:22-41]()

## Implementation Details

### Capture Modes: Static vs. Dynamic
The VQA loop handles two distinct types of visual evidence based on the nature of the task [skills/godot-task/capture.md:47-51]():

| Mode | Scene Type | Configuration | Purpose |
| :--- | :--- | :--- | :--- |
| **Static** | Terrain, UI, Decoration | `--fixed-fps 1` | Captures multiple angles/views of a non-moving scene. |
| **Dynamic** | Physics, Gameplay, AI | `--fixed-fps 10` | Captures a sequence of movement to verify logic and physics stability. |

### The `visual_qa.py` Script
While the primary logic is orchestrated by the `godot-task` skill, the heavy lifting of visual analysis is performed by `visual_qa.py`. This script integrates with **Gemini Flash** to perform multimodal reasoning.

1.  **Input Gathering:** The script reads the `reference.png` (if available) and the latest frames from `screenshots/{task_folder}/` [skills/godot-task/SKILL.md:45-48]().
2.  **Prompting:** It sends these images along with the task description to Gemini.
3.  **Verdict Generation:** The model returns a structured report including a verdict and severity level.

### Verdict Types and Severity
VQA results are categorized to determine the next step in the orchestration loop:

*   **PASS:** The task meets all visual and functional requirements.
*   **WARNING:** Minor visual issues exist (e.g., slight texture misalignment) but do not break the game. The executor may proceed or attempt one quick fix.
*   **FAIL:** Significant issues detected (e.g., critical objects missing, crash evidence in logs, or complete aesthetic mismatch).

## The 3-Cycle Fix Limit

To prevent infinite loops where the LLM attempts to fix a visual issue it doesn't fundamentally understand, the system enforces a strict iteration policy [skills/godot-task/SKILL.md:58-62]().

1.  **Iterative Progress:** If the VQA report shows improvement (e.g., "The objects are no longer floating, but the lighting is still dark"), the executor continues the loop [skills/godot-task/SKILL.md:59-59]().
2.  **Stagnation Check:** If the executor makes the same fix repeatedly without convergence, it must stop [skills/godot-task/SKILL.md:61-61]().
3.  **Escalation:** After approximately 3 failed cycles (or upon recognizing a fundamental limitation like a missing engine feature), the `godot-task` executor stops and reports the failure to the **Godogen Orchestrator** [skills/godot-task/SKILL.md:60-60]().

### Escalation Data Flow
When a task fails VQA and hits the limit, it provides a detailed report to the orchestrator to decide the recovery path.

Title: VQA Failure Escalation
```mermaid
graph TD
    subgraph "godot-task (Worker)"
        LOOP["Implement -> Screenshot -> VQA Loop"]
        LIMIT{"3-Cycle Limit Hit?"}
        REPORT["Generate Failure Report"]
    end

    subgraph "godogen (Orchestrator)"
        DECIDE{"Orchestrator Decision"}
        RE_SCAFFOLD["Re-Scaffold STRUCTURE.md"]
        ADJUST["Adjust PLAN.md Task"]
        ACCEPT["Accept Current State"]
    end

    LOOP --> LIMIT
    LIMIT -- "No" --> LOOP
    LIMIT -- "Yes" --> REPORT
    REPORT -->|VQA Report + Root Cause| DECIDE
    DECIDE --> RE_SCAFFOLD
    DECIDE --> ADJUST
    DECIDE --> ACCEPT
```
Sources: [skills/godot-task/SKILL.md:70-75](), [skills/godot-task/SKILL.md:58-62]()

## Reporting Requirements

Every VQA cycle must be documented in the final task response. This includes:
*   **Screenshot Path:** The location of the evidence (e.g., `screenshots/task_01_terrain/`) [skills/godot-task/SKILL.md:66-66]().
*   **Frame Analysis:** A one-line description of what each key frame represents [skills/godot-task/SKILL.md:67-67]().
*   **VQA Report Path:** The markdown file containing the Gemini verdict (e.g., `visual-qa/1.md`) [skills/godot-task/SKILL.md:68-68]().
*   **Failure Context:** If the task failed, a best guess at the root cause and a summary of attempted fixes [skills/godot-task/SKILL.md:70-74]().

Sources: [skills/godot-task/SKILL.md:63-75](), [skills/godot-task/capture.md:1-74]()

---

# Page: Asset Generation Pipeline

# Asset Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/asset-gen.md
- skills/godogen/tools/asset_gen.py
- skills/godogen/tools/tripo3d.py

</details>



The Asset Generation Pipeline is a suite of CLI tools and Python scripts designed to automate the creation of 2D and 3D game assets. It leverages Gemini (via `google-genai`) for image and sprite sheet generation and Tripo3D for 2D-to-3D model conversion [skills/godogen/asset-gen.md:3-3](). The pipeline is designed to be cost-aware, with built-in budget tracking and specific prompt engineering strategies to ensure assets are suitable for game engine integration.

### Pipeline Architecture

The pipeline bridges high-level natural language prompts to concrete file entities like `.png` and `.glb` files.

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Animation: knight swinging sword'"]
        B["'3D model of a red car'"]
        C["'Seamless stone texture'"]
    end

    subgraph "Code Entity Space (asset_gen.py)"
        A -->|"spritesheet subcommand"| D["knight_raw.png (4x4 Grid)"]
        B -->|"image + glb subcommands"| E["car.png (Ref) -> car.glb"]
        C -->|"image subcommand"| F["stone_tex.png (1K)"]
    end

    subgraph "Post-Processing Space"
        D -->|"spritesheet_slice.py"| G["knight.png (Sheet) / items/ (Split)"]
        E -->|"rembg_matting.py"| H["car_nobg.png (Alpha)"]
    end
```
Sources: [skills/godogen/asset-gen.md:9-83](), [skills/godogen/tools/asset_gen.py:5-7]()

### Core CLI Tools

The pipeline is primarily driven by `asset_gen.py`, which acts as a unified interface for external AI services.

| Tool | Primary Function | Key Dependencies |
| :--- | :--- | :--- |
| `asset_gen.py` | Main entry point for Image, Spritesheet, and GLB generation. | `google-genai`, `tripo3d.py` |
| `spritesheet_slice.py` | Slices 4x4 grids into usable Godot sheets or individual files. | `Pillow` |
| `rembg_matting.py` | Removes backgrounds using alpha matting for clean edges. | `rembg`, `isnet-anime` model |
| `tripo3d.py` | API client for the Tripo3D service. | `requests` |

Sources: [skills/godogen/asset-gen.md:7-34](), [skills/godogen/tools/asset_gen.py:17-20](), [skills/godogen/tools/tripo3d.py:15-16]()

### Generation Workflow

The pipeline follows a strict "Budget -> Generate -> Process" flow to ensure financial limits are respected and assets are game-ready.

**Asset Generation Logic**

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant AG as asset_gen.py
    participant B as budget.json
    participant AI as AI Services (Gemini/Tripo3D)

    O->>AG: Call subcommand (image/glb/spritesheet)
    AG->>B: check_budget(cost_cents)
    B-->>AG: Budget OK
    AG->>AI: generate_content() / create_task()
    AI-->>AG: Binary Data / Task ID
    AG->>B: record_spend(cost, service)
    AG-->>O: JSON Result {"ok": true, "path": "..."}
```
Sources: [skills/godogen/tools/asset_gen.py:37-55](), [skills/godogen/tools/asset_gen.py:101-107](), [skills/godogen/tools/tripo3d.py:32-87]()

---

### 4.1 Image & Sprite Sheet Generation
This stage handles the creation of raw 2D content. It uses size presets ranging from `512` to `4K` and supports a variety of aspect ratios [skills/godogen/asset-gen.md:16-17](). Sprite sheets are generated using a mandatory 4x4 grid template, ensuring exactly 16 frames or items per generation [skills/godogen/asset-gen.md:38-38]().
*   **Key Concept:** Always use a solid background color (e.g., `#00FF00`) instead of prompting for transparency to avoid "checkerboard" artifacts [skills/godogen/asset-gen.md:128-128]().
*   **For details, see [Image & Sprite Sheet Generation](#4.1)**

### 4.2 Sprite Sheet Post-Processing
Raw generations often contain grid lines or unwanted backgrounds. `spritesheet_slice.py` provides modes like `clean-bg` (removes background and grid) and `split-clean` (extracts 16 individual files) [skills/godogen/asset-gen.md:59-73](). For high-quality alpha channels, `rembg_matting.py` uses the `isnet-anime` model to handle fine details like hair or glass [skills/godogen/asset-gen.md:23-29]().
*   **Key Concept:** Background removal is performed locally to save costs and provide better control over fringing.
*   **For details, see [Sprite Sheet Post-Processing](#4.2)**

### 4.3 3D Model Generation (GLB via Tripo3D)
3D assets are created by first generating a 2D reference image (ideally a 3/4 front elevated view on a white background) and then passing it to Tripo3D [skills/godogen/asset-gen.md:168-170](). The pipeline supports quality presets from `lowpoly` (5k faces) to `ultra` (detailed geometry and textures) [skills/godogen/tools/asset_gen.py:69-97]().
*   **Key Concept:** The `smart_low_poly` flag is used for game-ready topology [skills/godogen/tools/tripo3d.py:46-46]().
*   **For details, see [3D Model Generation (GLB via Tripo3D)](#4.3)**

---
**Sources:**
- [skills/godogen/asset-gen.md:1-174]()
- [skills/godogen/tools/asset_gen.py:1-113]()
- [skills/godogen/tools/tripo3d.py:1-164]()

---

# Page: Image & Sprite Sheet Generation

# Image & Sprite Sheet Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/asset-gen.md
- skills/godogen/tools/asset_gen.py
- skills/godogen/tools/spritesheet_template.py

</details>



The asset generation pipeline provides a unified interface for creating 2D images and structured sprite sheets using the Gemini API. These tools are designed to produce game-ready assets with predictable dimensions, consistent backgrounds, and strict budget tracking.

## Core Architecture

The primary entry point for asset generation is the `asset_gen.py` CLI tool. It abstracts the complexity of prompt engineering for specific game asset types (textures, sprites, UI) and manages the communication with the Gemini `gemini-3.1-flash-image-preview` model.

### System Flow: Image Generation
The following diagram illustrates the flow from a natural language prompt to a generated asset on disk, including the budget validation step.

**Asset Generation Pipeline Flow**
```mermaid
graph TD
    "User/Orchestrator" -- "cmd_image / cmd_spritesheet" --> "asset_gen.py"
    "asset_gen.py" -- "check_budget()" --> "Budget_Manager"
    "Budget_Manager" -- "read" --> "assets/budget.json"
    "asset_gen.py" -- "generate_content()" --> "Gemini_API"
    "Gemini_API" -- "IMAGE_data" --> "asset_gen.py"
    "asset_gen.py" -- "write_bytes()" --> "Local_Disk_(assets/)"
    "asset_gen.py" -- "record_spend()" --> "Budget_Manager"
    "Budget_Manager" -- "update" --> "assets/budget.json"
    "asset_gen.py" -- "stdout_JSON" --> "User/Orchestrator"
```
**Sources:** [skills/godogen/tools/asset_gen.py:116-157](), [skills/godogen/tools/asset_gen.py:37-55]()

## Image Generation (`image`)

The `image` subcommand generates standalone PNG files. It supports various size presets and aspect ratios to accommodate different game needs, from small icons to panoramic backgrounds.

### Size Presets and Costs
Costs are calculated in cents and tracked in `assets/budget.json`.

| Preset | Resolution | Cost | Use Case |
| :--- | :--- | :--- | :--- |
| `512` | 512x512 | 5¢ | Quick tests, low-detail icons |
| `1K` | 1024x1024 | 7¢ | Default: Textures, sprites, 3D references |
| `2K` | 2048x2048 | 10¢ | HQ objects, title screens, backgrounds |
| `4K` | 4096x4096 | 15¢ | Large game maps, panoramic skyboxes |

**Sources:** [skills/godogen/asset-gen.md:101-115](), [skills/godogen/tools/asset_gen.py:110-113]()

### Implementation Details
The `cmd_image` function [skills/godogen/tools/asset_gen.py:116-157]() configures the `genai.Client` with `response_modalities=["IMAGE"]`. It validates the requested aspect ratio against `IMAGE_ASPECT_RATIOS` [skills/godogen/tools/asset_gen.py:113]().

## Sprite Sheet Generation (`spritesheet`)

Sprite sheets are generated as a fixed 4x4 grid (16 cells total). To ensure the LLM places subjects correctly, the system uses a template-based prompting strategy.

### The Template System
Before calling Gemini, `asset_gen.py` invokes `spritesheet_template.py` to generate a 1024x1024 guide image. This guide contains:
1.  A 4x4 grid of red lines [skills/godogen/tools/spritesheet_template.py:28-31]().
2.  Numbered circles (1-16) in the center of each cell [skills/godogen/tools/spritesheet_template.py:53-72]().

The generated template is passed to Gemini as an `inline_data` part alongside the prompt [skills/godogen/tools/asset_gen.py:189-192]().

### Prompt Injection
The `SPRITESHEET_SYSTEM_TPL` [skills/godogen/tools/asset_gen.py:57-67]() enforces strict rules:
*   **Grid Adherence:** Red lines must be kept exactly as they appear in the template.
*   **Containment:** Content must be centered and must not cross cell boundaries.
*   **Background:** All empty space must be filled with a flat solid background color (default `#00FF00`).

### Code-to-Entity Mapping: Spritesheet Logic
This diagram maps the logical sprite sheet requirements to the specific code entities responsible for them.

**Spritesheet Implementation Mapping**
```mermaid
graph LR
    subgraph "Grid Logic"
        "CELL_SIZE_(256px)" --> "spritesheet_template.py"
        "RED_LINES" --> "make_template()"
    end

    subgraph "LLM Guidance"
        "SPRITESHEET_SYSTEM_TPL" --> "cmd_spritesheet()"
        "Template_Image_Bytes" --> "types.Part.from_bytes()"
    end

    subgraph "Output Processing"
        "Raw_PNG" --> "spritesheet_slice.py"
        "Slicing_Modes" --> "clean-bg_/_split-clean"
    end
```
**Sources:** [skills/godogen/tools/asset_gen.py:57-67](), [skills/godogen/tools/spritesheet_template.py:7-12](), [skills/godogen/asset-gen.md:49-74]()

## Background Color Strategy

A critical requirement for downstream processing (like background removal) is the use of solid background colors.

*   **Rule:** Never prompt for "transparent background," as the generator often produces checkerboard patterns that are difficult to remove [skills/godogen/asset-gen.md:128]().
*   **Strategy:** Prompt for a specific solid color (e.g., "centered on a solid #00FF00 background") [skills/godogen/asset-gen.md:161]().
*   **Detection:** Post-processing tools like `rembg_matting.py` auto-detect the background color by sampling corner pixels [skills/godogen/asset-gen.md:23]().

## Budget and JSON Output

The pipeline maintains a strict financial ledger to prevent runaway costs during automated orchestration.

### Budget Management
*   **Storage:** Budget is stored in `assets/budget.json` [skills/godogen/tools/asset_gen.py:24]().
*   **Enforcement:** The `check_budget(cost_cents)` function is called at the start of every generation. If `spent + cost > budget_cents`, the process exits with an error [skills/godogen/tools/asset_gen.py:37-46]().
*   **Recording:** After a successful generation, `record_spend()` appends the cost to the log [skills/godogen/tools/asset_gen.py:49-55]().

### Output Format
All `asset_gen.py` subcommands output a JSON object to `stdout` for the orchestrator to parse:

```json
{
  "ok": true,
  "path": "assets/img/knight.png",
  "cost_cents": 7
}
```
Failures include an `error` field and a `cost_cents` of 0 [skills/godogen/tools/asset_gen.py:101-107]().

**Sources:** [skills/godogen/tools/asset_gen.py:24-55](), [skills/godogen/asset-gen.md:93-98]()

---

# Page: Sprite Sheet Post-Processing

# Sprite Sheet Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/asset-gen.md
- skills/godogen/tools/rembg_matting.py
- skills/godogen/tools/spritesheet_slice.py

</details>



This page details the technical implementation of the asset post-processing pipeline, specifically focusing on sprite sheet manipulation and high-quality background removal. These tools ensure that generated assets are ready for immediate use in the Godot engine by handling grid cropping, alpha matting, and frame extraction.

## Background Removal and Alpha Matting

Godogen uses `rembg_matting.py` to convert images with solid-color backgrounds into transparent RGBA PNGs. Unlike standard background removal which often leaves "fringing" (pixels of the old background color around the edges), this tool uses a multi-signal alpha blending approach to ensure smooth transitions for semi-transparent elements like hair, glass, or particles [skills/godogen/tools/rembg_matting.py:1-9]().

### The Multi-Signal Alpha Algorithm
The script `rembg_matting.py` calculates the final alpha channel by merging three distinct signals [skills/godogen/tools/rembg_matting.py:89-108]():

1.  **Color-based physical lower bound**: Derived from the compositing equation $pixel = \alpha \cdot fg + (1-\alpha) \cdot bg$. It calculates the minimum alpha required to explain the pixel color given the sampled background color [skills/godogen/tools/rembg_matting.py:34-49]().
2.  **Pymatting (Closed-form)**: Applied to an "unknown" band around the mask edge (trimap). It uses the `isnet-anime` model via `rembg` to generate the initial mask [skills/godogen/tools/rembg_matting.py:94-103]().
3.  **Blurred mask floor**: A Gaussian-blurred version of the raw mask that preserves small elements and prevents harsh aliasing [skills/godogen/tools/rembg_matting.py:106-107]().

### Background Sampling
The tool automatically detects the background color by averaging 2x2 blocks at all four corners of the image (16 pixels total) [skills/godogen/tools/rembg_matting.py:23-31](). This is why the asset generation prompt must specify a solid background color [skills/godogen/asset-gen.md:128]().

### Data Flow: rembg_matting.py
The following diagram illustrates how an input image is transformed into a transparent asset.

**Alpha Matting Pipeline**
```mermaid
graph TD
    "InputImage"["Input Image (RGB)"] --> "SampleBG"["sample_bg_color()"]
    "InputImage" --> "RembgSession"["rembg.new_session('isnet-anime')"]
    "RembgSession" --> "RawMask"["Initial Mask"]
    
    "SampleBG" --> "AlphaColor"["compute_alpha_color()"]
    "RawMask" --> "Trimap"["build_trimap()"]
    "AlphaColor" --> "Trimap"
    
    "Trimap" --> "Pymatting"["pymatting.estimate_alpha_cf()"]
    "RawMask" --> "MaskFloor"["gaussian_filter()"]
    
    "Pymatting" --> "Merge"["Merge Signals (np.maximum)"]
    "AlphaColor" --> "Merge"
    "MaskFloor" --> "Merge"
    
    "Merge" --> "FGRecover"["recover_foreground()"]
    "FGRecover" --> "Output"["Final RGBA PNG"]
```
**Sources:** [skills/godogen/tools/rembg_matting.py:23-149]()

## Sprite Sheet Processing

The `spritesheet_slice.py` tool handles the 4x4 (16-cell) grid format generated by the system [skills/godogen/asset-gen.md:38](). It performs two primary tasks: removing the red grid lines used by the generator and either reassembling the frames for animation or splitting them into individual files [skills/godogen/tools/spritesheet_slice.py:2-9]().

### Processing Modes
The tool supports four operational modes [skills/godogen/tools/spritesheet_slice.py:140-146]():

| Mode | Description | Output Type |
| :--- | :--- | :--- |
| `keep-bg` | Crops grid lines and reassembles the sheet. | Single PNG |
| `clean-bg` | Crops grid lines, runs `rembg_matting.py` on every cell, and reassembles. | Single PNG (Transparent) |
| `split-bg` | Crops grid lines and saves 16 individual files. | Directory of PNGs |
| `split-clean` | Crops grid lines, runs `rembg_matting.py` on every cell, and saves 16 files. | Directory of PNGs (Transparent) |

### Implementation Details
*   **Grid Cropping**: The tool extracts the interior of each cell, removing a 4-pixel margin (`LINE_W`) to ensure no red grid artifacts remain [skills/godogen/tools/spritesheet_slice.py:20-39]().
*   **Parallel Processing**: For "clean" modes, the script iterates through all 16 frames, saving them to a temporary directory and invoking `rembg_matting.py` as a subprocess for each [skills/godogen/tools/spritesheet_slice.py:106-117]().
*   **Naming**: In split modes, users can provide a comma-separated list of 16 names via `--names` [skills/godogen/tools/spritesheet_slice.py:72-80]().

### Entity Mapping: Sprite Sheet Logic
This diagram maps the natural language requirements for animations and collections to the specific code functions.

**Sprite Sheet Logic Entities**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        "Anim"["Animation Sequence"]
        "Coll"["Item Collection"]
    end

    subgraph "spritesheet_slice.py Entities"
        "Crop"["crop_grid_lines()"]
        "Ext"["extract_frames()"]
        "Reas"["reassemble()"]
        "SaveS"["save_split()"]
        "Rembg"["rembg_frame()"]
    end

    "Anim" --> "Crop"
    "Coll" --> "Crop"
    "Crop" --> "Ext"
    "Ext" --> "Rembg"
    "Rembg" --> "Reas"
    "Rembg" --> "SaveS"

    style "Anim" stroke-dasharray: 5 5
    style "Coll" stroke-dasharray: 5 5
```
**Sources:** [skills/godogen/tools/spritesheet_slice.py:25-80]()

## Integration with Asset Kits

The post-processing tools are typically called immediately after `asset_gen.py`.

### Animation Workflow
For character animations (e.g., a knight swinging a sword), the workflow targets a single sheet compatible with Godot's `Sprite2D` (setting `hframes=4, vframes=4`) [skills/godogen/asset-gen.md:53-62]().
```bash
python3 tools/asset_gen.py spritesheet --prompt "Knight swing" --bg "#00FF00" -o raw.png
python3 tools/spritesheet_slice.py clean-bg raw.png -o knight.png
```

### Collection Workflow
For item sets (e.g., 16 different fruit icons), the workflow splits the sheet into named individual assets [skills/godogen/asset-gen.md:70-74]().
```bash
python3 tools/spritesheet_slice.py split-clean raw.png -o assets/items/ --names "apple,banana,..."
```

**Sources:** [skills/godogen/asset-gen.md:53-76](), [skills/godogen/tools/spritesheet_slice.py:82-125]()

---

# Page: 3D Model Generation (GLB via Tripo3D)

# 3D Model Generation (GLB via Tripo3D)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/asset-gen.md
- skills/godogen/tools/asset_gen.py
- skills/godogen/tools/tripo3d.py

</details>



The 3D asset generation pipeline in Godogen converts 2D reference images into high-quality GLB models using the Tripo3D API. This process is orchestrated by the `asset_gen.py` CLI, which manages the transition from Natural Language prompts to 2D image generation (via Gemini) and finally to 3D model synthesis.

## Pipeline Overview

The generation of a 3D asset is a two-step process:
1.  **Reference Generation**: A 2D PNG is generated using Gemini with specific prompts optimized for 3D reconstruction (e.g., "3/4 front elevated camera angle", "solid white background") [skills/godogen/asset-gen.md:168-172]().
2.  **GLB Conversion**: the `asset_gen.py glb` command sends the PNG to Tripo3D to produce a textured GLB file [skills/godogen/tools/asset_gen.py:220-244]().

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual generation request to the specific Python entities and API constants used in the implementation.

**Diagram: Asset Generation Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_PROMPT["'Generate a low-poly red car'"]
        NL_QUALITY["'Quality: lowpoly'"]
    end

    subgraph "Code Entity Space (asset_gen.py)"
        CMD_GLB["cmd_glb(args)"]
        PRESETS["QUALITY_PRESETS dict"]
        MAP_LOW["'lowpoly': {face_limit: 5000, smart_low_poly: True}"]
    end

    subgraph "API Client Space (tripo3d.py)"
        V3["MODEL_V3 = 'v3.0-20250812'"]
        IMG_TO_GLB["image_to_glb()"]
        CREATE_TASK["create_task()"]
    end

    NL_PROMPT --> CMD_GLB
    NL_QUALITY --> PRESETS
    PRESETS --> MAP_LOW
    MAP_LOW --> IMG_TO_GLB
    IMG_TO_GLB --> V3
    IMG_TO_GLB --> CREATE_TASK
```
Sources: [skills/godogen/tools/asset_gen.py:69-98](), [skills/godogen/tools/tripo3d.py:20-22](), [skills/godogen/tools/tripo3d.py:125-134]()

## Quality Presets and Cost Model

Godogen defines four standard quality presets that map to specific Tripo3D API parameters. Costs are tracked in cents to ensure the generation stays within the user-defined budget [skills/godogen/tools/asset_gen.py:37-46]().

| Preset | Cost | Face Limit | Smart Low-Poly | Texture/Geometry Quality |
| :--- | :--- | :--- | :--- | :--- |
| `lowpoly` | 40¢ | 5,000 | True | standard / standard |
| `medium` | 30¢ | 20,000 | False | standard / standard |
| `high` | 40¢ | None | False | detailed / standard |
| `ultra` | 60¢ | None | False | detailed / detailed |

Sources: [skills/godogen/tools/asset_gen.py:69-98](), [skills/godogen/asset-gen.md:110-113]()

## Implementation Details

### The tripo3d.py Client
The client handles the multi-stage interaction with the Tripo3D REST API:
1.  **Authentication**: Retrieves the key from `TRIPO3D_API_KEY` [skills/godogen/tools/tripo3d.py:25-29]().
2.  **Upload**: Uploads the reference PNG to `/upload` to receive an `image_token` [skills/godogen/tools/tripo3d.py:54-61]().
3.  **Task Creation**: Submits the `image_to_model` task with parameters like `pbr: True` and the selected `model_version` (defaulting to `MODEL_V3`) [skills/godogen/tools/tripo3d.py:64-87]().
4.  **Polling**: Polls the `/task/{task_id}` endpoint until the status is `success` [skills/godogen/tools/tripo3d.py:90-110]().
5.  **Download**: Fetches the resulting `pbr_model` (or `base_model` fallback) and saves it to the local disk [skills/godogen/tools/tripo3d.py:113-122]().

### Data Flow: Image to 3D
The flow of data from the local file system to the remote API and back is illustrated below.

**Diagram: 3D Generation Data Flow**
```mermaid
sequenceDiagram
    participant CLI as asset_gen.py
    participant T3D as tripo3d.py
    participant API as Tripo3D API
    
    CLI->>T3D: image_to_glb(img_path, quality)
    T3D->>API: POST /upload (PNG file)
    API-->>T3D: image_token
    T3D->>API: POST /task (image_to_model)
    API-->>T3D: task_id
    loop Every 5s
        T3D->>API: GET /task/{task_id}
        API-->>T3D: status: success/running
    end
    T3D->>API: GET pbr_model (URL)
    API-->>T3D: GLB binary data
    T3D->>CLI: Save .glb to assets/
```
Sources: [skills/godogen/tools/tripo3d.py:125-163](), [skills/godogen/tools/asset_gen.py:220-244]()

## Critical Requirements for Reference Images

For successful conversion, the input image must adhere to strict visual constraints. These are typically enforced by the `asset-planner` when generating the prompt for the 2D reference [skills/godogen/asset-gen.md:168-172]().

*   **White Background**: Tripo3D requires a solid white or gray background for clean object separation. **Do not** use `rembg_matting.py` on the reference image before sending it to the GLB command [skills/godogen/asset-gen.md:170]().
*   **Camera Angle**: A 3/4 front elevated angle provides the best balance of depth and silhouette information [skills/godogen/asset-gen.md:172]().
*   **Material Properties**: Matte finishes are preferred; reflections or highly transparent glass (which should be prompted as "solid tinted") can confuse the reconstruction algorithm [skills/godogen/asset-gen.md:168-172]().

## Usage Example

To generate a 3D car model at medium quality:

```bash
# 1. Generate the reference image
python3 tools/asset_gen.py image \
  --prompt "3D model reference of a red sports car, 3/4 front elevated camera angle, solid white background, matte finish" \
  -o assets/img/car_ref.png

# 2. Convert to GLB
python3 tools/asset_gen.py glb \
  --image assets/img/car_ref.png \
  --quality medium \
  -o assets/glb/car.glb
```
Sources: [skills/godogen/asset-gen.md:81-83](), [skills/godogen/asset-gen.md:168-172]()

---

# Page: GDScript Reference & Godot Quirks

# GDScript Reference & Godot Quirks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godot-task/SKILL.md
- skills/godot-task/doc_api/AABB.md

</details>



This section serves as the primary knowledge base for the `godot-task` skill when generating code and scenes. It bridges the gap between standard engine documentation and the specific patterns, limitations, and "tribal knowledge" required for automated Godot 4 development.

The reference material is divided into three main categories: language syntax, engine-specific behaviors (quirks), and a searchable API reference.

### High-Level Architecture

The `godot-task` executor relies on these references to navigate the **implement → screenshot → verify → VQA** loop. Before writing any code, the executor is instructed to consult `quirks.md` and `gdscript.md` to avoid common pitfalls that lead to parse errors or runtime crashes [skills/godot-task/SKILL.md:14-15]().

```mermaid
graph TD
    subgraph "Knowledge Base"
        G["GDScript Guide (#5.1)"]
        Q["Godot Quirks (#5.2)"]
        A["API Reference (#5.3)"]
    end

    subgraph "Task Execution (godot-task)"
        T["Analyze Task Targets"] --> P["Pre-code Check"]
        P -->|Consult| G
        P -->|Consult| Q
        P --> C["Generate .tscn / .gd"]
        C -->|Lookup Classes| A
        C --> V["Validate & Test"]
    end

    V -->|Failure| P
    V -->|Success| M["Update MEMORY.md"]
```
Sources: [skills/godot-task/SKILL.md:10-24](), [skills/godot-task/SKILL.md:34-52]()

---

### [GDScript Language Guide](#5.1)

The language guide provides a comprehensive syntax reference tailored for Godot 4. It emphasizes strict typing and specific coding patterns used by Godogen to ensure maintainability and reduce LLM hallucinations.

Key areas covered include:
*   **Type Inference Rules:** Critical instructions on when to use `:=` and when to avoid it (e.g., with polymorphic math functions or `instantiate()`) [skills/godot-task/SKILL.md:93-93]().
*   **Node Patterns:** Standardized ways to handle `@onready` variables, signal connections, and lifecycle methods.
*   **Common Game Logic:** Templates for state machines, 3D navigation, and physics-based movement (e.g., `VehicleBody3D`).

For the full syntax and pattern library, see [GDScript Language Guide (#5.1)]().

---

### [Known Godot Quirks & Workarounds](#5.2)

Godot, like any complex engine, has undocumented behaviors and edge cases that can break automated workflows. The Quirks database tracks these "gotchas" to prevent the agent from getting stuck in infinite fix loops.

Notable entries include:
*   **Headless Mode Limitations:** Behaviors like `_ready()` skipping or GPU-specific capture requirements in headless environments [skills/godot-task/SKILL.md:44-44]().
*   **Serialization Bugs:** Issues with `MultiMeshInstance3D` and `GLB` material overrides.
*   **Resource Management:** Handling RID leaks and the necessity of running `--import` before loading assets to avoid "No loader found" errors [skills/godot-task/SKILL.md:38-38]().

For the database of engine-level workarounds, see [Known Godot Quirks & Workarounds (#5.2)]().

---

### [Godot API Reference (doc_api)](#5.3)

To keep the LLM context window efficient, Godogen uses a lazy-loaded, Markdown-optimized version of the Godot 4 API reference. Instead of providing the entire engine documentation at once, the system uses a tiered lookup strategy.

| Component | Content | Usage |
| :--- | :--- | :--- |
| `_common.md` | ~128 common classes | Quick scan to identify correct node types [skills/godot-task/SKILL.md:22-22](). |
| `_other.md` | ~732 specialized classes | Fallback for niche engine components [skills/godot-task/SKILL.md:23-23](). |
| `{ClassName}.md` | Full class details | Detailed property/method reference for a specific class (e.g., `AABB.md`) [skills/godot-task/SKILL.md:24-24](). |

#### Example: Class Reference Structure
Individual class files like `AABB.md` provide a condensed view of properties and methods, including crucial notes on behavior (e.g., `AABB` does not support negative sizes) [skills/godot-task/doc_api/AABB.md:3-3]().

```mermaid
classDiagram
    class AABB {
        +Vector3 position
        +Vector3 size
        +abs() AABB
        +encloses(with: AABB) bool
        +intersects(with: AABB) bool
    }
    note for AABB "Negative values for size are not supported.\nEvaluates to false if position and size are zero."
```
Sources: [skills/godot-task/doc_api/AABB.md:1-35]()

For details on the API conversion pipeline and how to use the reference, see [Godot API Reference (#5.3)]().

---

# Page: GDScript Language Guide

# GDScript Language Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godot-task/SKILL.md
- skills/godot-task/doc_api/AABB.md
- skills/godot-task/doc_api/Array.md

</details>



This guide provides a comprehensive reference for GDScript as utilized within the Godogen framework. It covers core syntax, Godot-specific patterns for scene and script generation, and critical type inference rules necessary for successful automated task execution.

## Core Syntax and Types

GDScript is a high-level, object-oriented, imperative, and gradually typed programming language built for Godot. In Godogen, strict adherence to typing is preferred to ensure script stability during automated validation.

### Built-in Types (Variants)
Godot uses the `Variant` type as a container for various data types. Common types used in Godogen tasks include:

| Type | Description | Key Methods/Properties |
| :--- | :--- | :--- |
| `int` / `float` | Scalar numeric types. | `abs()`, `sign()`, `clamp()` |
| `Vector2` / `Vector3` | 2D/3D vectors for positions and directions. | `length()`, `normalized()`, `dot()`, `cross()` |
| `Color` | RGBA color representation. | `Color.RED`, `html()`, `lerp()` |
| `String` | Unicode string sequences. | `format()`, `split()`, `begins_with()` |
| `Array` | Sequential list of elements. | `append()`, `pop_back()`, `size()`, `pick_random()` |
| `Dictionary` | Key-value pairs (associative arrays). | `keys()`, `values()`, `has()`, `get()` |
| `AABB` | Axis-Aligned Bounding Box (3D). | `intersects()`, `encloses()`, `get_center()` |

### Data Flow: Natural Language to Code Entities
The following diagram illustrates how high-level game concepts from a `PLAN.md` are translated into concrete GDScript entities by the `godot-task` skill.

**Entity Mapping: Intent to Implementation**
```mermaid
graph TD
    subgraph "Natural Language Space (PLAN.md)"
        A["'Player Movement'"]
        B["'Enemy Spawner'"]
        C["'Health UI'"]
    end

    subgraph "Code Entity Space (scripts/ & scenes/)"
        A -->|Implements| A_S["CharacterBody3D script"]
        A_S -->|Uses| A_M["_physics_process(delta)"]
        
        B -->|Implements| B_S["Node3D script"]
        B_S -->|Calls| B_F["instantiate()"]
        B_F -->|Loads| B_T[".tscn Resource"]

        C -->|Implements| C_S["Control/ProgressBar"]
        C_S -->|Connects| C_Sig["signal health_changed"]
    end

    style A_S stroke-dasharray: 5 5
    style B_S stroke-dasharray: 5 5
    style C_S stroke-dasharray: 5 5
```
Sources: [skills/godot-task/SKILL.md:34-40](), [skills/godot-task/doc_api/Array.md:1-56](), [skills/godot-task/doc_api/AABB.md:1-36]()

---

## Critical Type Inference Rules

Godogen's `godot-task` executor frequently encounters `Cannot infer type` errors when using the `:=` operator. To avoid these, follow these specific rules:

1.  **Polymorphic Math:** Do not use `:=` with math functions that return different types based on input (e.g., `lerp`, `clamp`).
2.  **Instantiate:** Do not use `:=` with `instantiate()`. The engine cannot always determine the specific script class at compile time.
3.  **Explicit Typing:** Always prefer explicit type hints `var name: Type = value` over inference `var name := value` when dealing with engine classes.

Sources: [skills/godot-task/SKILL.md:93-93]()

---

## Control Flow and Logic

### Conditionals and Loops
```gdscript
# Standard if/else
if velocity.length() > 0:
    state = "moving"
else:
    state = "idle"

# For loops (Arrays/Ranges)
for i in range(10):
    spawn_enemy(i)

for item in inventory_array:
    print(item)
```

### Signal Pattern
Signals are the primary way to handle decoupled communication between nodes.
```gdscript
signal task_completed(result_data)

func finish_work():
    task_completed.emit({"status": "success"})
```

Sources: [skills/godot-task/doc_api/Array.md:3-3]()

---

## Scene Generation Patterns

In Godogen, scenes (`.tscn`) are often generated programmatically using "Scene Builder" scripts that extend `SceneTree`. These scripts run in `--headless` mode.

### Implementation Logic: Scene Builder to TSCN
```mermaid
graph LR
    subgraph "Headless Execution"
        SB["Scene Builder Script"] -->|1. Create| N["Node3D/Node2D"]
        N -->|2. Set| P["Properties (transform, mesh)"]
        N -->|3. Set Owner| R["Root Node"]
        R -->|4. Pack| PS["PackedScene"]
        PS -->|5. Save| F[".tscn File"]
    end
```

### Key Functions for Scene Builders
*   `Node.new()`: Instantiate a node.
*   `add_child(node)`: Add to tree.
*   `set_owner(root)`: **Crucial.** Nodes without an owner are not persisted to the `.tscn` file.
*   `ResourceSaver.save(packed_scene, path)`: Commit to disk.

Sources: [skills/godot-task/SKILL.md:34-39](), [skills/godot-task/SKILL.md:83-84]()

---

## Common Patterns in Godogen

### 1. State Machines
Used for character AI and game flow control. Typically implemented using an `enum` and a `match` statement inside `_process` or `_physics_process`.

### 2. Spawning Objects
The standard pattern for dynamic object creation:
1.  `load()` or `@export` a `PackedScene`.
2.  Call `.instantiate()`.
3.  Add to the scene tree via `add_child()`.
4.  Set global transform.

### 3. Physics and Navigation
*   **CharacterBody3D:** Uses `move_and_slide()` for player/NPC movement.
*   **NavigationAgent3D:** Used for pathfinding. Requires a `NavigationRegion3D` in the scene.

### 4. Memory Management
*   **Reference Counted:** Classes inheriting from `RefCounted` (like `Resource`, `Array`, `Dictionary`) are freed automatically.
*   **Nodes:** Must be freed manually using `queue_free()` to avoid memory leaks.

Sources: [skills/godot-task/SKILL.md:14-24](), [skills/godot-task/doc_api/Array.md:3-3]()

---

## Automated Task Workflow

The `godot-task` skill follows a strict loop to ensure GDScript quality:

1.  **Import:** `godot --headless --import` to register assets.
2.  **Build:** Execute scene builders to create `.tscn`.
3.  **Validate:** `godot --headless --quit` to check for syntax/parse errors.
4.  **Test:** Run `test/test_{task_id}.gd` to verify logic.
5.  **Capture:** Record frames using `--write-movie`.

Sources: [skills/godot-task/SKILL.md:32-53](), [skills/godot-task/SKILL.md:79-88]()

---

# Page: Known Godot Quirks & Workarounds

# Known Godot Quirks & Workarounds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godot-task/SKILL.md
- skills/godot-task/doc_api/AnimatableBody2D.md
- skills/godot-task/doc_api/Area2D.md

</details>



This page serves as a technical database of engine-level behaviors, bugs, and non-obvious constraints encountered during the Godogen development process. These entries supplement the official Godot documentation, focusing on issues specific to programmatic scene generation, headless execution, and automated asset integration.

## Core Engine Quirks

### RID Leaks in Tooling
When using `PhysicsServer3D` or `RenderingServer` directly within scene builders or test harnesses, RIDs (Resource IDs) are not automatically garbage collected. Failure to manually free RIDs results in memory bloat during long orchestration loops.
- **Workaround**: Always use `RenderingServer.free_rid(rid)` or the equivalent physics server call in a `_notification(what)` block or before the script calls `quit()`.

### MultiMeshInstance3D Serialization
There is a known issue where `MultiMeshInstance3D` settings, specifically custom data and instance counts, may not serialize correctly when saved via `ResourceSaver` in a headless environment if the `multimesh` property is not assigned a fully initialized `MultiMesh` resource before being added to the tree.
- **Workaround**: Initialize the `MultiMesh` resource, set its `instance_count`, and populate all instance transforms *before* assigning it to the `MultiMeshInstance3D.multimesh` property.

### _ready() Skipping in Headless Mode
In certain versions of Godot 4, nodes added to the `SceneTree` via `add_child()` in a script extending `SceneTree` (common in scene builders) may not trigger their `_ready()` functions immediately or at all if the tree is not allowed to process for at least one frame.
- **Workaround**: Use `await get_tree().process_frame` after adding nodes if initialization logic inside `_ready()` is required for the builder to proceed.

## UI and Input Quirks

### Collision Bitmask vs. UI Index
Godot's UI represents collision layers and masks as 1-based indices (1-32), but the API and underlying engine use 0-based bitmasks.
- **Workaround**: When setting `collision_layer` or `collision_mask` in scripts, use bitwise shifts: `1 << (layer_number - 1)`.

### Camera2D make_current()
In Godot 4, `Camera2D.make_current()` does not always behave predictably if multiple cameras exist in the scene, especially when nodes are instantiated via script.
- **Workaround**: Explicitly set `enabled = true` on the target camera and `enabled = false` on all other cameras in the same `CanvasLayer` to ensure the correct viewport transformation.

## Asset and Material Quirks

### GLB material_override Serialization
When instantiating a GLB as a `MeshInstance3D`, applying a `material_override` via a scene builder often fails to persist in the generated `.tscn` if the material is a local resource.
- **Workaround**: Save the `StandardMaterial3D` as a separate `.tres` file and load it using `load()` before assigning it to `material_override`.

### UV Tiling Pitfalls
When programmatically generating planes or meshes, setting `uv1_scale` on a material often results in unexpected stretching if the mesh primitives are not normalized.
- **Workaround**: Ensure `Mesh.size` and `material.uv1_scale` are calculated relative to each other. For `CSGBox3D`, use the `uv` property instead of material overrides where possible.

## System Interaction Map

The following diagram maps Godot engine classes and concepts to the specific workarounds implemented in the Godogen task executor.

**Engine-to-Code Workaround Mapping**
```mermaid
graph TD
    subgraph "Godot Engine Entities"
        RID["RID (Resource ID)"]
        MMI["MultiMeshInstance3D"]
        ST["SceneTree (_ready)"]
        COL["Collision Mask"]
    end

    subgraph "Godogen Implementation (godot-task)"
        GH["test-harness.md"]
        SG["scene-generation.md"]
        QU["quirks.md"]
    end

    RID -- "Manual Freeing" --> QU
    MMI -- "Init sequence" --> SG
    ST -- "await process_frame" --> GH
    COL -- "Bitwise shift (1 << N)" --> SG
```
Sources: [skills/godot-task/SKILL.md:14-19](), [skills/godot-task/SKILL.md:90-95]()

## Logic and Physics Quirks

### Spawn Immunity Patterns
When spawning physics bodies (e.g., `CharacterBody3D` or `RigidBody3D`) via script, they may immediately collide with the floor or the spawner, causing physics "explosions."
- **Workaround**: Implement a "spawn immunity" by setting `collision_layer = 0` for the first 0.1 seconds or until the body has moved a minimum distance from the spawn point.

### Area2D Signal Reliability
`Area2D` signals like `body_entered` can be unreliable if a body is instantiated directly inside the area's shape without moving.
- **Workaround**: Use `get_overlapping_bodies()` inside the `_physics_process` or after a short timer to catch bodies that started inside the area.

**Physics Interaction Flow**
```mermaid
sequenceDiagram
    participant B as Scene Builder
    participant P as PhysicsServer
    participant A as Area2D/CollisionObject
    
    B->>P: Create Body/Shape
    B->>A: set_collision_layer(1 << (layer-1))
    Note over A: Quirk: UI index != Bitmask
    B->>B: await get_tree().process_frame
    Note over B: Quirk: _ready() skipping
    A->>A: get_overlapping_bodies()
    Note over A: Quirk: Signal missed on spawn
```
Sources: [skills/godot-task/doc_api/Area2D.md:1-43](), [skills/godot-task/doc_api/AnimatableBody2D.md:1-8]()

## Summary Table of Quirks

| Quirk Category | Affected Entity | Symptoms | Workaround |
| :--- | :--- | :--- | :--- |
| **Physics** | `Area2D` | `body_entered` signal missed | Use `get_overlapping_bodies()` [skills/godot-task/doc_api/Area2D.md:23-23]() |
| **Serialization** | `GLB` / `Mesh` | Materials missing in `.tscn` | Save materials as `.tres` [skills/godot-task/SKILL.md:38-38]() |
| **Lifecycle** | `SceneTree` | Scripts don't initialize | `await get_tree().process_frame` [skills/godot-task/SKILL.md:94-94]() |
| **Types** | `GDScript` | `Cannot infer type` | Avoid `:=` with polymorphic math [skills/godot-task/SKILL.md:93-93]() |
| **Input** | `Camera2D` | Wrong view in test harness | Explicitly toggle `enabled` property |

Sources: [skills/godot-task/SKILL.md:1-99](), [skills/godot-task/doc_api/Area2D.md:1-43](), [skills/godot-task/doc_api/AnimatableBody2D.md:1-8]()

---

# Page: Godot API Reference (doc_api)

# Godot API Reference (doc_api)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- skills/godot-task/doc_api/AABB.md
- skills/godot-task/doc_api/AnimationPlayer.md
- skills/godot-task/doc_api/AnimationTree.md
- skills/godot-task/doc_api/Area2D.md

</details>



The Godot API Reference system provides a lazy-loaded, LLM-optimized version of the Godot 4 engine documentation. It ensures that the `godot-task` executor has access to precise class definitions, properties, methods, and signals without overwhelming the context window with the entire engine API at once.

## Overview and Purpose

Godogen uses a "Just-In-Time" documentation approach. Instead of including thousands of pages of Godot documentation in every prompt, it maintains a structured library of Markdown files derived from Godot's XML source. The system relies on a bootstrap script to fetch the documentation and a conversion pipeline to format it for machine readability.

### Key Components
- **`ensure_doc_api.sh`**: A shell script that bootstraps the documentation environment.
- **`godot_api_converter.py`**: The core logic for transforming Godot's XML documentation into compact Markdown.
- **Index Files**: `_common.md` (high-priority classes) and `_other.md` (low-priority classes) serve as the entry points for the LLM to discover available APIs.

## The Documentation Pipeline

The pipeline converts raw Godot XML data into a directory-based Markdown API. This process is essential for reducing token usage while maintaining technical accuracy.

### 1. Bootstrapping (`ensure_doc_api.sh`)
The `ensure_doc_api.sh` script checks for the existence of the `doc_api` directory. If missing, it performs the following:
1. Downloads or locates the Godot 4 XML documentation source.
2. Invokes the `godot_api_converter.py` script.
3. Populates `skills/gdscript-doc/doc_api/` and `skills/godot-task/doc_api/`.

Sources: [skills/gdscript-doc/ensure_doc_api.sh:1-15](), [.gitignore:4-7]()

### 2. XML-to-Markdown Conversion (`godot_api_converter.py`)
The converter processes Godot's `doc/classes/*.xml` files. It uses a `ConversionConfig` to strip unnecessary metadata and focus on what an LLM needs to write code.

**Key Conversion Steps:**
- **BBCode Stripping**: Godot's documentation uses BBCode (e.g., `[b]`, `[method]`). The converter strips these or converts them to standard Markdown.
- **Inheritance Mapping**: Every generated file includes the inheritance chain (e.g., `## AnimationPlayer <- AnimationMixer`).
- **Member Filtering**: It extracts `Props`, `Methods`, `Signals`, and `Enums` into distinct, easy-to-parse sections.

Sources: [skills/godot-task/doc_api/AnimationPlayer.md:1-1]()

### 3. Class Indexing and Priority
To help the LLM navigate the 800+ classes in Godot, the system splits them into two index files based on `class_list.py`:
- **`_common.md`**: Contains 128 essential classes (e.g., `Node3D`, `CharacterBody3D`, `Vector3`).
- **`_other.md`**: Contains 732 specialized classes (e.g., `GraphEdit`, `WebRTCPeerConnection`).

## Data Flow: From XML to Task Executor

The following diagram illustrates how the documentation moves from the Godot source into the active context of a task execution.

### API Documentation Flow
```mermaid
graph TD
    subgraph "External Source"
        XML["Godot XML Docs (*.xml)"]
    end

    subgraph "Build Phase (ensure_doc_api.sh)"
        CONV["godot_api_converter.py"]
        MD_DIR["/doc_api/*.md"]
    end

    subgraph "Task Execution (godot-task)"
        PLAN["PLAN.md"]
        EXEC["Task Executor"]
        CTX["LLM Context Window"]
    end

    XML -->|Parse| CONV
    CONV -->|Generate| MD_DIR
    MD_DIR -->|Lazy Load| EXEC
    PLAN -->|Target Class| EXEC
    EXEC -->|Inject Class MD| CTX
```
Sources: [skills/gdscript-doc/ensure_doc_api.sh:1-10](), [skills/godot-task/doc_api/AABB.md:1-10]()

## Markdown Format Specification

Each generated file (e.g., `AABB.md`, `Area2D.md`) follows a strict schema to ensure the LLM can parse it reliably.

| Section | Content | Example |
| :--- | :--- | :--- |
| **Header** | Class Name and Inheritance | `## Area2D <- CollisionObject2D` |
| **Description** | Concise summary of usage | `Area2D is a region of 2D space...` |
| **Props** | Properties with types and defaults | `- monitoring: bool = true` |
| **Methods** | Signatures with return types | `- get_overlapping_bodies() -> Node2D[]` |
| **Signals** | Signal names and parameters | `- body_entered(body: Node2D)` |
| **Enums** | Constant values and names | `SPACE_OVERRIDE_DISABLED=0` |

### Example: Area2D Reference
The following shows how the converter represents the `Area2D` class for the LLM.

```markdown
## Area2D <- CollisionObject2D

Area2D is a region of 2D space defined by one or multiple CollisionShape2D...

**Props:**
- monitoring: bool = true
- gravity: float = 980.0

**Methods:**
- get_overlapping_areas() -> Area2D[]
- overlaps_body(body: Node) -> bool

**Signals:**
- area_entered(area: Area2D)
- body_entered(body: Node2D)
```
Sources: [skills/godot-task/doc_api/Area2D.md:1-42]()

## Task Executor Lookup Logic

When the `godot-task` skill processes a task from `PLAN.md`, it identifies the necessary nodes and classes mentioned in the requirements.

1. **Discovery**: The executor checks `_common.md` to see if the required class is a standard node.
2. **Retrieval**: If the LLM needs specific details (e.g., the methods of `AnimationPlayer`), the system reads the individual file `skills/godot-task/doc_api/AnimationPlayer.md`.
3. **Context Injection**: The content of that file is injected into the prompt as a "Reference" block.

### Logic Mapping: LLM to Code Entity
```mermaid
graph LR
    subgraph "LLM Prompt Space"
        REQ["Requirement: 'Animate the player'"]
        SEARCH["Lookup: AnimationPlayer"]
    end

    subgraph "File System (Code Entity Space)"
        API_DIR["skills/godot-task/doc_api/"]
        AP_FILE["AnimationPlayer.md"]
        AT_FILE["AnimationTree.md"]
    end

    SEARCH -->|Matches| AP_FILE
    AP_FILE -->|Contains| PROP1["assigned_animation: StringName"]
    AP_FILE -->|Contains| METH1["play(name: StringName)"]
    
    API_DIR --- AP_FILE
    API_DIR --- AT_FILE
```
Sources: [skills/godot-task/doc_api/AnimationPlayer.md:1-10](), [skills/godot-task/doc_api/AnimationTree.md:1-10]()

## Maintenance

- **Regeneration**: If the Godot version changes, deleting the `doc_api` directory and running `ensure_doc_api.sh` will refresh the reference files.
- **Customization**: The `godot_api_converter.py` can be adjusted to include more or less detail (e.g., toggling `DescriptionMode`) to balance between documentation clarity and token economy.

Sources: [.gitignore:4-7](), [skills/gdscript-doc/ensure_doc_api.sh:1-15]()

---

# Page: State & Memory Files

# State & Memory Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/SKILL.md
- skills/godogen/asset-planner.md
- skills/godogen/decomposer.md
- skills/godogen/scaffold.md

</details>



Godogen operates as a document-driven pipeline where the current state of the game project, its requirements, and its history are persisted in a set of Markdown files. These files serve as the "source of truth" that carries state across pipeline stages and facilitates communication between the **Orchestrator** (`godogen` skill) and the **Task Executor** (`godot-task` skill).

## Document-Driven Architecture

The pipeline is designed to be resumable and observable. By reading `PLAN.md`, `STRUCTURE.md`, and `MEMORY.md`, the orchestrator can determine if a project is in progress and skip directly to the next pending task [skills/godogen/SKILL.md:28-30]().

### Core State Files

| File | Role | Primary Creator | Primary Consumer |
| :--- | :--- | :--- | :--- |
| `PLAN.md` | Task DAG and project status | Decomposer | Orchestrator / Task Executor |
| `STRUCTURE.md` | Architecture and node mapping | Scaffold Generator | Task Executor |
| `ASSETS.md` | Art direction and asset metadata | Asset Planner | Task Executor |
| `MEMORY.md` | Technical workarounds and logs | Task Executor | Orchestrator |
| `reference.png` | Visual anchor for art direction | Visual Target Gen | All stages |

### Information Flow Diagram
The following diagram illustrates how natural language requirements are transformed into structured state files that guide the `godot-task` execution.

**System State Flow**
```mermaid
graph TD
    User["User Prompt"] --> VT["visual-target.md"]
    VT --> Ref["reference.png"]
    VT --> AssetsMD["ASSETS.md (Art Direction)"]
    
    Ref & User --> Decomp["decomposer.md"]
    Decomp --> Plan["PLAN.md (Task DAG)"]
    
    Plan & Ref --> Scaf["scaffold.md"]
    Scaf --> Struct["STRUCTURE.md (Node Map)"]
    Scaf --> Proj["project.godot"]
    
    Plan & Struct --> AP["asset-planner.md"]
    AP --> AssetsMD
    AP --> PlanUpdate["PLAN.md (Asset Assignments)"]
    
    PlanUpdate & Struct & AssetsMD --> TaskExec["godot-task skill"]
    TaskExec --> Mem["MEMORY.md (Workarounds)"]
    TaskExec --> Screenshots["screenshots/ (VQA)"]
```
Sources: [skills/godogen/SKILL.md:25-56](), [skills/godogen/asset-planner.md:19-28](), [skills/godogen/decomposer.md:7-11](), [skills/godogen/scaffold.md:3-21]()

---

## PLAN.md — Task DAG
`PLAN.md` is the central coordination document. It contains the original game description and a list of tasks organized as a Directed Acyclic Graph (DAG) using dependency fields [skills/godogen/decomposer.md:3-11]().

The orchestrator iterates through this file, identifying tasks where all dependencies are marked as `done`, then dispatches them to the executor [skills/godogen/SKILL.md:47-53]().

**For details on task fields and the status lifecycle, see [PLAN.md — Task DAG](#6.1).**

---

## STRUCTURE.md — Architecture Map
`STRUCTURE.md` defines the technical blueprint of the Godot project. It maps scenes to their file paths, defines the node hierarchy, and specifies which scripts attach to which nodes [skills/godogen/scaffold.md:93-129]().

It also includes a **Signal Map** to ensure the task executor connects events (like `area_entered`) to the correct handler methods across different nodes [skills/godogen/scaffold.md:130-134]().

**For details on scene/script mapping and signal definitions, see [STRUCTURE.md, ASSETS.md & MEMORY.md](#6.2).**

---

## ASSETS.md — Asset Metadata
`ASSETS.md` stores the art direction string and tables for all generated 2D and 3D assets. Crucially, it includes **Size** metadata (e.g., "4m long" for a car or "128x128 px" for a sprite) [skills/godogen/asset-planner.md:65-102](). This prevents the task executor from scaling assets incorrectly during scene construction.

**For details on asset tables and size specifications, see [STRUCTURE.md, ASSETS.md & MEMORY.md](#6.2).**

---

## MEMORY.md — Institutional Memory
`MEMORY.md` acts as a persistent log for the project. When the `godot-task` executor encounters engine bugs, specific Godot quirks, or successful workarounds, it records them here [skills/godogen/SKILL.md:94](). This allows the orchestrator and subsequent task executions to avoid repeating the same mistakes or failing on known engine limitations.

**For details on how discoveries are logged, see [STRUCTURE.md, ASSETS.md & MEMORY.md](#6.2).**

---

## Entity Mapping: Document to Code
This diagram shows how the Markdown state files relate to the actual generated code entities and engine configurations.

**State-to-Entity Mapping**
```mermaid
classDiagram
    class PLAN_md {
        +GameDescription
        +Task_Goal
        +Task_Verify
        +Status_Enum
    }
    class STRUCTURE_md {
        +Scene_File_Path
        +Root_Node_Type
        +Script_Attachment
        +Signal_Connections
    }
    class ASSETS_md {
        +Art_Direction_Prompt
        +Asset_Size_Meters
        +Asset_Path_PNG_GLB
    }
    class Godot_Project {
        +project_godot
        +scenes_tscn
        +scripts_gd
    }

    PLAN_md --> Godot_Project : defines task goals
    STRUCTURE_md --> Godot_Project : defines node hierarchy
    ASSETS_md --> Godot_Project : defines scale and visuals
    STRUCTURE_md --|> Godot_Project : project_godot [input] section
```
Sources: [skills/godogen/scaffold.md:29-81](), [skills/godogen/scaffold.md:93-140](), [skills/godogen/asset-planner.md:74-102]()

---

# Page: PLAN.md — Task DAG

# PLAN.md — Task DAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/SKILL.md
- skills/godogen/decomposer.md

</details>



The `PLAN.md` file serves as the central coordination document for the Godogen orchestrator. It defines a Directed Acyclic Graph (DAG) of development tasks derived from the initial natural language game description and the visual target. Each task represents a verifiable unit of work that the `godot-task` skill executes independently.

## Purpose and Scope

The `PLAN.md` is generated by the **Game Decomposer** stage and is subsequently updated by the **Asset Planner** and the **Orchestrator** [skills/godogen/SKILL.md:18-37](). It acts as the "source of truth" for the project's state, allowing the system to resume from interruptions by reading the current status of each task [skills/godogen/SKILL.md:28-30]().

The decomposition strategy emphasizes **minimizing task boundaries** to reduce integration friction, bundling routine Godot features (like `CharacterBody` movement or UI) while isolating "hard" algorithmic risks (like procedural generation or complex vehicle physics) into early, independent tasks [skills/godogen/decomposer.md:13-21]().

## Task Specification Format

A `PLAN.md` consists of a verbatim copy of the original game description followed by a numbered list of tasks [skills/godogen/decomposer.md:49-69]().

### Core Task Fields

| Field | Description | Source |
| :--- | :--- | :--- |
| **Depends on** | Task numbers that must be completed before this task can start. Use `(none)` for root tasks. | [skills/godogen/decomposer.md:73]() |
| **Goal** | High-level objective explaining what the task achieves and its importance to the game. | [skills/godogen/decomposer.md:74]() |
| **Requirements** | A list of testable behaviors. Focuses on *what* the player experiences rather than implementation recipes. | [skills/godogen/decomposer.md:75]() |
| **Assets** | Concrete asset assignments (file paths) provided by the Asset Planner. | [skills/godogen/SKILL.md:37]() |
| **Verify** | Specific visual criteria that screenshots must demonstrate to prove the task works. | [skills/godogen/decomposer.md:77]() |
| **Status** | The current lifecycle state of the task (see Lifecycle section). | [skills/godogen/SKILL.md:58]() |
| **Targets** | Project-relative files (scenes, scripts, configs) expected to be created or modified. | [skills/godogen/SKILL.md:41-43]() |

### The Status Lifecycle

The orchestrator manages the `**Status:**` field of each task to track progress and handle the execution loop.

*   **`pending`**: The initial state for all tasks. The orchestrator identifies these as candidates for execution if their dependencies are met [skills/godogen/SKILL.md:40-47]().
*   **`in_progress`**: Set immediately before the orchestrator invokes `Skill(skill="godot-task")` for that specific task [skills/godogen/SKILL.md:49-50]().
*   **`done`**: Set after the `godot-task` executor returns a success and the orchestrator commits the changes to git [skills/godogen/SKILL.md:51-52]().
*   **`done (partial)`**: Used when a task is mostly complete but has non-critical warnings.
*   **`skipped`**: Used if a task becomes redundant due to a mid-pipeline plan rewrite.

## Orchestration Logic

The orchestrator follows a strict loop to process the `PLAN.md`. It uses the `godot-task` skill as a worker, passing the entire task block as context.

### Execution Flow Diagram

This diagram illustrates how the `godogen` orchestrator interacts with the `PLAN.md` file and the `godot-task` executor.

**Orchestrator Task Dispatch Loop**
```mermaid
graph TD
    START["Start Orchestrator"] --> READ_PLAN["Read PLAN.md"]
    READ_PLAN --> FIND_READY["Find next 'pending' task where all 'Depends on' are 'done'"]
    
    FIND_READY -- "Task Found" --> MARK_IP["Update PLAN.md: Status = 'in_progress'"]
    MARK_IP --> CALL_WORKER["Invoke Skill(skill='godot-task')"]
    
    CALL_WORKER --> WAIT_WORKER["Wait for VQA Report & Screenshots"]
    
    WAIT_WORKER -- "VQA Pass/Warning" --> MARK_DONE["Update PLAN.md: Status = 'done'"]
    MARK_DONE --> GIT_COMMIT["git add . && git commit -m 'Task N done'"]
    GIT_COMMIT --> FIND_READY
    
    WAIT_WORKER -- "VQA Fail (after 3 cycles)" --> REPLAN{"Orchestrator Decides"}
    REPLAN -- "Recoverable" --> REWRITE_PLAN["Rewrite PLAN.md / Reset Architecture"]
    REWRITE_PLAN --> FIND_READY
    REPLAN -- "Critical" --> ESCALATE["Surface to User"]
    
    FIND_READY -- "No Ready Tasks" --> FINISH["Summary of completed game"]
```
Sources: [skills/godogen/SKILL.md:25-56](), [skills/godogen/SKILL.md:82-88]()

## Data Flow: From Description to DAG

The transformation of natural language into a structured DAG involves analyzing "Hard" vs "Routine" features to determine the dependency structure.

**Decomposition and Asset Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        DESC["User Description"]
        REF["reference.png"]
    end

    subgraph "Logic: decomposer.md"
        IDENTIFY["Identify Algorithmic Risks"]
        BUNDLE["Bundle Routine Features"]
    end

    subgraph "Code Entity Space: PLAN.md"
        TASK_1["Task 1: Isolated Risk (e.g., Procedural Generation)"]
        TASK_2["Task 2: Bundled Logic (e.g., Player + UI + Enemies)"]
        TASK_V["Final Task: Presentation Video"]
    end

    DESC --> IDENTIFY
    REF --> IDENTIFY
    IDENTIFY --> TASK_1
    BUNDLE --> TASK_2
    TASK_1 -.->|Depends on| TASK_2
    TASK_2 -.->|Depends on| TASK_V
```
Sources: [skills/godogen/decomposer.md:7-17](), [skills/godogen/decomposer.md:81-86](), [skills/godogen/SKILL.md:89]()

## Mid-Pipeline Recovery and Updates

`PLAN.md` is not static. The orchestrator can perform several recovery actions that involve modifying the file:

1.  **Re-planning**: If a task fails its Visual QA (VQA) after the maximum 3 internal fix cycles in `godot-task`, the orchestrator may edit `PLAN.md` to change the approach or add intermediate tasks [skills/godogen/SKILL.md:77-87]().
2.  **Asset Integration**: The `asset-planner` stage reads the `**Assets needed:**` field (text description) and replaces it with a concrete `**Assets:**` field containing project-relative paths (e.g., `assets/models/player.glb`) once the assets are generated [skills/godogen/SKILL.md:37](), [skills/godogen/decomposer.md:76]().
3.  **Target Inference**: Before running a task, the orchestrator fills the `**Targets:**` field by cross-referencing the task requirements with the scene and script mappings defined in `STRUCTURE.md` [skills/godogen/SKILL.md:41-43]().

Sources: [skills/godogen/SKILL.md:37-52](), [skills/godogen/SKILL.md:74-88](), [skills/godogen/decomposer.md:71-78]()

---

# Page: STRUCTURE.md, ASSETS.md & MEMORY.md

# STRUCTURE.md, ASSETS.md & MEMORY.md

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/SKILL.md
- skills/godogen/asset-planner.md
- skills/godogen/scaffold.md

</details>



This page provides the detailed technical specification for the three primary state-carrying documents in the Godogen pipeline (excluding `PLAN.md`). These files serve as the persistent "source of truth" for the project's architecture, visual resources, and institutional knowledge, ensuring consistency across the multi-stage orchestration loop.

## 1. STRUCTURE.md: Architecture Map

`STRUCTURE.md` is generated during the **Scaffold** stage and serves as the blueprint for the Godot project's hierarchy. It defines the relationships between scenes, scripts, signals, and input actions without describing specific behaviors.

### Implementation and Data Flow
The `godogen` orchestrator uses `scaffold.md` to design the architecture based on the initial game description and `reference.png` [skills/godogen/scaffold.md:1-15](). It acts as a bridge between the high-level plan and the low-level implementation tasks dispatched to `godot-task`.

### Structure Specification
The file must contain the following sections:
- **Dimension:** Specifies `2D` or `3D` to set the engine context [skills/godogen/scaffold.md:100]().
- **Input Actions:** A table mapping logical actions (e.g., `jump`) to physical keys [skills/godogen/scaffold.md:102-108]().
- **Scenes:** A list of all `.tscn` files, their root node types, and expected child nodes [skills/godogen/scaffold.md:109-119]().
- **Scripts:** A mapping of `.gd` files to the nodes they attach to, including signals emitted and received [skills/godogen/scaffold.md:120-130]().
- **Signal Map:** A explicit list of connections between nodes, used by the task executor to set up `connect()` calls [skills/godogen/scaffold.md:131-134]().
- **Asset Hints:** High-level descriptions of required visual assets (e.g., "1.8m tall humanoid") used by the Asset Planner [skills/godogen/scaffold.md:135-140]().

### Architecture-to-Code Mapping
The following diagram illustrates how `STRUCTURE.md` entities map to actual Godot filesystem entities.

**Diagram: Structure to Entity Mapping**
```mermaid
graph TD
    subgraph "STRUCTURE.md (Natural Language Space)"
        S_SCENE["Scenes Section"]
        S_SCRIPT["Scripts Section"]
        S_INPUT["Input Actions"]
        S_HINTS["Asset Hints"]
    end

    subgraph "Code Entity Space (Godot Project)"
        T_TSCN["res://scenes/*.tscn"]
        T_GD["res://scripts/*.gd"]
        T_CFG["project.godot [input]"]
        T_ASSET["res://assets/"]
    end

    S_SCENE -- "Defines Hierarchy" --> T_TSCN
    S_SCRIPT -- "Defines Logic" --> T_GD
    S_INPUT -- "Defines Mappings" --> T_CFG
    S_HINTS -- "Informs Generation" --> T_ASSET
```
Sources: [skills/godogen/scaffold.md:97-142](), [skills/godogen/SKILL.md:19-20]()

---

## 2. ASSETS.md: Art Direction & Metadata

`ASSETS.md` is the central registry for all generated visual content. It is initialized with art direction during the **Visual Target** stage and populated with concrete metadata during the **Asset Planner** stage.

### Asset Budgeting and Metadata
Every asset entry in `ASSETS.md` must include a **Size** column. This is a critical technical requirement to prevent the "tiny sprite" or "blurry background" issues common in LLM-generated game code [skills/godogen/asset-planner.md:65-67]().

| Asset Category | Metadata Requirement | Example |
| :--- | :--- | :--- |
| **3D Models** | Target size in meters | `4m long` (car) |
| **Textures** | Tile size in meters (UV scale) | `2m tile` |
| **Backgrounds** | Pixel dimensions / Viewport behavior | `1920x1080, fullscreen` |
| **Sprites** | Per-frame display size in pixels | `128x128 px` |

Sources: [skills/godogen/asset-planner.md:69-72]()

### Art Direction Propagation
The **Art direction** string is extracted from the `reference.png` analysis and used to guide the `asset_gen.py` tool. However, the system does not blindly prepend this string to prompts; it adapts the language based on whether it is generating a tiling texture, a 3D model reference, or a parallax background [skills/godogen/asset-planner.md:40-48]().

**Diagram: Asset Generation Flow**
```mermaid
graph LR
    subgraph "Input"
        REF["reference.png"]
        HINTS["STRUCTURE.md: Asset Hints"]
    end

    subgraph "Orchestration"
        PLANNER["asset-planner.md"]
        GEN["asset_gen.py"]
    end

    subgraph "Output"
        AMD["ASSETS.md (Tables)"]
        GLB["assets/glb/*.glb"]
        PNG["assets/img/*.png"]
    end

    REF --> PLANNER
    HINTS --> PLANNER
    PLANNER -- "Calculates Budget" --> GEN
    GEN -- "Produces Files" --> PNG
    GEN -- "Tripo3D API" --> GLB
    PNG --> AMD
    GLB --> AMD
```
Sources: [skills/godogen/asset-planner.md:19-54](), [skills/godogen/SKILL.md:20-21]()

---

## 3. MEMORY.md: Institutional Memory

`MEMORY.md` serves as a persistent log of discoveries, technical workarounds, and project-specific quirks encountered during the execution of tasks.

### Purpose and Usage
Unlike `PLAN.md`, which tracks *what* to do, `MEMORY.md` tracks *how* it was done and what failed.
- **Task Logging:** The `godot-task` skill appends discoveries (e.g., "The physics engine requires a collision margin of 0.05 for this character") to this file [skills/godogen/SKILL.md:94]().
- **Context Preservation:** Because each task runs in a clean forked context, `MEMORY.md` is the primary mechanism for a task to "warn" future tasks about engine bugs or specific implementation patterns [skills/godogen/SKILL.md:62](), [skills/godogen/SKILL.md:94]().
- **Debugging:** If the orchestrator detects a VQA (Visual QA) failure, it consults `MEMORY.md` to see if previous attempts at a fix were logged [skills/godogen/SKILL.md:93-94]().

### Common Content
Typical entries in `MEMORY.md` include:
1.  **Workarounds:** Fixes for known Godot quirks, such as `Camera2D` current-setting bugs or `RID` leaks [skills/godogen/SKILL.md:94]().
2.  **Asset Scaling:** Specific scale factors found to work best for the generated `.glb` files.
3.  **Signal Logic:** Clarifications on complex signal chains that were not fully captured in `STRUCTURE.md`.

Sources: [skills/godogen/SKILL.md:29](), [skills/godogen/SKILL.md:94]()

---

# Page: Python Tools & Dependencies

# Python Tools & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/tools/asset_gen.py
- skills/godogen/tools/rembg_matting.py
- skills/godogen/tools/requirements.txt
- skills/godogen/tools/spritesheet_slice.py

</details>



Godogen relies on a specialized Python tooling layer to bridge the gap between Large Language Models (LLMs) and the Godot Engine. These tools handle heavy-duty asset generation (2D/3D), image post-processing, and the conversion of Godot's internal documentation into formats optimized for LLM context windows.

## Overview of the Tooling Layer

The Python tools are primarily located within the `tools/` directories of the respective skills. They are invoked as CLI utilities by the Orchestrator and Task Executor.

### Key Tooling Categories

| Category | Primary Tools | Purpose |
| :--- | :--- | :--- |
| **Asset Generation** | `asset_gen.py`, `tripo3d.py` | Interfaces with Gemini (Images) and Tripo3D (GLB) to create game assets. |
| **Image Processing** | `rembg_matting.py`, `spritesheet_slice.py` | Handles background removal, alpha matting, and sprite sheet slicing. |
| **Documentation** | `godot_api_converter.py` | Converts Godot XML docs to LLM-friendly Markdown. |
| **Verification** | `visual_qa.py` | Automated visual analysis of screenshots and videos using Gemini Flash. |

### Tool Invocation & Integration

The tools are designed to be modular. For example, `asset_gen.py` is used by the `asset-planner` stage of the Orchestrator to generate initial files [skills/godogen/tools/asset_gen.py:1-10](), while `visual_qa.py` is invoked by the `godot-task` skill to verify task completion [skills/godot-task/tools/visual_qa.py:1-15]().

## System Architecture: Tooling Flow

The following diagram illustrates how Python tools facilitate the transition from high-level natural language requests to concrete code and assets.

**Tooling Integration Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["User Prompt"]
        PLAN["PLAN.md"]
    end

    subgraph "Python Tooling Layer"
        AG["asset_gen.py"]
        RM["rembg_matting.py"]
        SS["spritesheet_slice.py"]
        GAC["godot_api_converter.py"]
        VQA["visual_qa.py"]
    end

    subgraph "Code & Asset Space"
        IMG["PNG Assets"]
        GLB["GLB Models"]
        DOCS["doc_api/*.md"]
        SCENE["SceneTree (.tscn)"]
    end

    PROMPT --> AG
    AG -->|Generates| IMG
    IMG --> RM
    RM -->|Alpha Matting| SS
    SS -->|Slices| IMG
    AG -->|Tripo3D API| GLB
    
    GAC -->|Converts XML| DOCS
    DOCS -->|Context for| SCENE
    
    SCENE -->|Screenshot| VQA
    VQA -->|Verdict| PLAN
```
**Sources:** [skills/godogen/tools/asset_gen.py:1-10](), [skills/godogen/tools/rembg_matting.py:1-9](), [skills/godogen/tools/spritesheet_slice.py:1-9]().

## Core Tool Descriptions

### Asset Generation (`asset_gen.py`)
This CLI tool manages the creation of 2D images and 3D models. It includes a budget tracking system [skills/godogen/tools/asset_gen.py:27-56]() to prevent runaway API costs.
*   **Subcommands:** `image`, `spritesheet`, and `glb` [skills/godogen/tools/asset_gen.py:4-7]().
*   **3D Workflow:** Uses the `tripo3d.py` client to convert generated 2D images into GLB files with specific quality presets like `lowpoly` or `ultra` [skills/godogen/tools/asset_gen.py:69-98]().

### Image Post-Processing
To make generated assets usable in Godot, the pipeline performs automated "cleanup":
*   **`rembg_matting.py`**: Uses `rembg` and `pymatting` to remove solid backgrounds. It employs a three-signal alpha merge (color-based, closed-form matting, and blurred mask) to ensure clean edges even on complex sprites [skills/godogen/tools/rembg_matting.py:1-9]().
*   **`spritesheet_slice.py`**: Handles 4x4 grid templates. It can crop grid lines (`keep-bg`), remove backgrounds (`clean-bg`), or split a sheet into 16 individual files (`split-clean`) [skills/godogen/tools/spritesheet_slice.py:1-9]().

## Environment & Requirements

The Python layer requires several external libraries and API keys to function. These are defined in the `requirements.txt` file and managed via environment variables.

**Tooling Dependencies**
```mermaid
graph LR
    subgraph "Requirements"
        REQ["requirements.txt"]
    end

    subgraph "External APIs"
        G_API["GOOGLE_API_KEY"]
        T_API["TRIPO3D_API_KEY"]
    end

    subgraph "Python Libraries"
        GENAI["google-genai"]
        PIL["Pillow"]
        REM["rembg"]
        PYM["pymatting"]
    end

    REQ --> GENAI
    REQ --> PIL
    REQ --> REM
    REQ --> PYM
    
    GENAI -.-> G_API
    REM -.-> ONNX["onnxruntime"]
```
**Sources:** [skills/godogen/tools/requirements.txt:1-9]().

## Child Pages

For detailed technical specifications of these tools, refer to the following sub-pages:

*   **[Asset Tool Dependencies (requirements.txt)](#7.1)**: Detailed breakdown of Python package roles (Pillow, rembg, etc.) and required environment variables for Gemini and Tripo3D.
*   **[Godot API Converter Tool](#7.2)**: Technical details on `godot_api_converter.py`, including BBCode stripping, class priority systems, and how Godot's XML documentation is compressed for LLM usage.

**Sources:**
- [skills/godogen/tools/asset_gen.py:1-158]()
- [skills/godogen/tools/rembg_matting.py:1-186]()
- [skills/godogen/tools/spritesheet_slice.py:1-150]()
- [skills/godogen/tools/requirements.txt:1-9]()

---

# Page: Asset Tool Dependencies (requirements.txt)

# Asset Tool Dependencies (requirements.txt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/tools/asset_gen.py
- skills/godogen/tools/requirements.txt

</details>



The asset generation pipeline in Godogen relies on a specific set of Python libraries to interface with generative AI models (Gemini, Tripo3D) and perform local image post-processing (background removal, matting). These dependencies are managed within the `skills/godogen/tools/` directory.

## Dependency Stack

The following packages are required for the execution of `asset_gen.py`, `rembg_matting.py`, and `spritesheet_slice.py`.

| Package | Role in Godogen |
| :--- | :--- |
| `google-genai` | Official SDK for Gemini 2.0/3.1. Used for text-to-image and sprite sheet generation [skills/godogen/tools/asset_gen.py:17-18](). |
| `requests` | Handles HTTP communication with the Tripo3D API for 3D model generation [skills/godogen/tools/requirements.txt:2](). |
| `Pillow` | Core image processing library for saving generated bytes, handling templates, and cropping [skills/godogen/tools/requirements.txt:4](). |
| `rembg` | Background removal tool used to isolate subjects from generated images [skills/godogen/tools/requirements.txt:6](). |
| `pymatting` | Used in conjunction with `rembg` for high-quality alpha matting [skills/godogen/tools/requirements.txt:7](). |
| `onnxruntime` | Execution engine for the AI models used by `rembg` [skills/godogen/tools/requirements.txt:8](). |
| `numpy` / `scipy` | Numerical backends for image array manipulations [skills/godogen/tools/requirements.txt:3-5](). |

**Sources:**
- [skills/godogen/tools/requirements.txt:1-9]()
- [skills/godogen/tools/asset_gen.py:12-20]()

## Environment Variable Requirements

The tools require specific API keys to be exported in the shell environment. Without these, the `genai.Client()` and Tripo3D requests will fail.

*   `GOOGLE_API_KEY`: Required by the `google-genai` client to authenticate with Google Cloud/AI Studio [skills/godogen/tools/asset_gen.py:134-134]().
*   `GEMINI_API_KEY`: Often used as an alias or specific requirement for the Gemini-specific tools.
*   `TRIPO3D_API_KEY`: Required by the `tripo3d.py` client (imported by `asset_gen.py`) to authenticate with the Tripo3D service for `image_to_glb` conversions [skills/godogen/tools/asset_gen.py:20-20]().

**Sources:**
- [skills/godogen/tools/asset_gen.py:134-134]()
- [skills/godogen/tools/asset_gen.py:20-20]()

## Implementation & Data Flow

The `asset_gen.py` script acts as the primary entry point, orchestrating calls between the Google GenAI SDK and the Tripo3D integration.

### Natural Language to Code Entity Mapping

This diagram illustrates how user-facing commands and high-level concepts map to specific Python classes and functions.

**Title: Asset Generation Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Generate Image"
        "Generate Sprite Sheet"
        "Generate 3D Model"
        "Check Budget"
    end

    subgraph "Code Entity Space (asset_gen.py)"
        "Generate Image" --> cmd_image["cmd_image(args)"]
        "Generate Sprite Sheet" --> cmd_spritesheet["cmd_spritesheet(args)"]
        "Generate 3D Model" --> cmd_glb["cmd_glb(args)"]
        "Check Budget" --> check_budget["check_budget(cost_cents)"]
        
        cmd_image --> genai_client["genai.Client()"]
        cmd_spritesheet --> genai_client
        cmd_glb --> tripo_client["image_to_glb()"]
        
        check_budget --> budget_file["BUDGET_FILE (assets/budget.json)"]
    end
```
**Sources:**
- [skills/godogen/tools/asset_gen.py:116-116]()
- [skills/godogen/tools/asset_gen.py:175-175]()
- [skills/godogen/tools/asset_gen.py:37-37]()
- [skills/godogen/tools/asset_gen.py:24-24]()

### Data Flow for Sprite Sheet Generation

Sprite sheet generation involves a specialized workflow where a local Python script (`spritesheet_template.py`) generates a visual guide that is sent to Gemini as a system instruction.

**Title: Sprite Sheet Generation Pipeline**
```mermaid
graph LR
    subgraph "Local Execution"
        A["asset_gen.py"] -- calls --> B["generate_template()"]
        B -- invokes --> C["spritesheet_template.py"]
        C -- returns --> D["PNG Bytes (4x4 Grid)"]
    end

    subgraph "Cloud API (Gemini)"
        D -- "types.Part.from_bytes" --> E["Gemini 3.1 Flash"]
        F["SPRITESHEET_SYSTEM_TPL"] -- "system_instruction" --> E
        G["User Prompt"] -- "contents" --> E
    end

    E -- returns --> H["Generated PNG"]
    H -- writes --> I["output.write_bytes()"]
```
**Sources:**
- [skills/godogen/tools/asset_gen.py:160-172]()
- [skills/godogen/tools/asset_gen.py:57-67]()
- [skills/godogen/tools/asset_gen.py:182-201]()

## Key Functions & Logic

### Budget Management
The tool enforces a strict cost-tracking mechanism to prevent runaway API spending. Before any generation starts, `check_budget` is called.

*   `_load_budget()`: Reads `assets/budget.json` [skills/godogen/tools/asset_gen.py:27-30]().
*   `check_budget(cost_cents)`: Calculates remaining funds. If the cost of the requested operation (e.g., 40¢ for a High-quality GLB) exceeds the limit, the process exits with a JSON error [skills/godogen/tools/asset_gen.py:37-46]().
*   `record_spend(cost_cents, service)`: Appends the transaction to the budget log after a successful API response [skills/godogen/tools/asset_gen.py:49-55]().

### Image Configuration
The tool uses `google.genai.types` to strictly define the output format:
*   **Models**: Defaults to `gemini-3.1-flash-image-preview` [skills/godogen/tools/asset_gen.py:110-110]().
*   **Aspect Ratios**: Supports 14 different ratios including `16:9`, `9:16`, and `1:1` [skills/godogen/tools/asset_gen.py:113-113]().
*   **Sizes**: Maps presets (`1K`, `2K`, `4K`) to specific costs [skills/godogen/tools/asset_gen.py:111-112]().

**Sources:**
- [skills/godogen/tools/asset_gen.py:27-55]()
- [skills/godogen/tools/asset_gen.py:110-113]()

---

# Page: Godot API Converter Tool

# Godot API Converter Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- skills/godogen/tools/requirements.txt
- skills/godot-task/doc_api/AABB.md

</details>



The `godot_api_converter.py` script is a specialized utility designed to transform Godot's voluminous XML class documentation into a compact, Markdown-based format optimized for Large Language Model (LLM) context windows. By stripping unnecessary metadata and prioritizing essential API surfaces, it enables the `godot-task` skill to access a comprehensive engine reference without exhausting token limits.

### Overview and Purpose

Godot's native documentation consists of thousands of XML files containing detailed descriptions, tutorials, and versioning information. For an LLM agent, this raw data is too noisy. The converter tool filters this data into a structured Markdown format, specifically targeting:
1.  **Compactness**: Removing verbose descriptions while keeping critical signatures.
2.  **Formatting**: Converting Godot-specific BBCode (e.g., `[b]`, `[code]`, `[method]`) into standard Markdown.
3.  **Organization**: Splitting the API into high-priority "Common" classes and lower-priority "Other" classes to manage LLM attention.

The output of this tool populates the `skills/godot-task/doc_api/` directory [skills/godot-task/doc_api/AABB.md:1-37]().

### Data Flow: XML to Markdown

The conversion process follows a linear pipeline from raw XML source to prioritized Markdown files.

#### Pipeline Diagram
"Godot API Conversion Pipeline"
```mermaid
graph TD
    subgraph "Natural Language & Metadata Space"
        XML["Godot XML Docs (classes/*.xml)"]
        CL["class_list.py (Priority Definitions)"]
    end

    subgraph "Code Entity Space (godot_api_converter.py)"
        Parser["XML Parser (ElementTree)"]
        BBStrip["BBCode Stripper"]
        Cfg["ConversionConfig"]
        Gen["Markdown Generator"]
    end

    subgraph "Output Space (doc_api/)"
        Common["_common.md (128 Classes)"]
        Other["_other.md (732 Classes)"]
        Indiv["Individual .md files (e.g., AABB.md)"]
    end

    XML --> Parser
    CL --> Cfg
    Parser --> BBStrip
    BBStrip --> Gen
    Cfg --> Gen
    Gen --> Common
    Gen --> Other
    Gen --> Indiv
```
**Sources:** [skills/godot-task/doc_api/AABB.md:1-37](), [skills/gdscript-doc/doc_source/:5-5]()

### Key Configuration Components

The tool's behavior is governed by several internal structures that determine how much detail is preserved for each class.

#### ConversionConfig and DescriptionMode
The converter supports different "modes" of verbosity. This allows the system to generate extremely terse summaries for well-known types while providing more detail for complex nodes.
*   **Full**: Includes complete descriptions for the class, properties, and methods.
*   **Summary**: Includes only the class-level brief description.
*   **Signatures Only**: Removes all descriptions, leaving only property names, types, and method signatures.

#### BBCode Stripping
Godot XML uses a custom BBCode-like syntax for cross-referencing. The converter processes these tags:
*   `[code]text[/code]` → `` `text` ``
*   `[method name]` → `` `name()` ``
*   `[member name]` → `` `name` ``
*   `[b]` / `[i]` → Standard Markdown bold/italic.

### Class Priority System (`class_list.py`)

To prevent the LLM from being overwhelmed by the thousands of available Godot classes (many of which are internal or highly specific), the tool uses a priority system defined in `class_list.py`.

| Category | Count | Description | Output Target |
| :--- | :--- | :--- | :--- |
| **Common** | ~128 | Essential nodes (Node3D, Control, RigidBody3D) and Math types (Vector3, Transform3D). | `_common.md` |
| **Other** | ~732 | Specialized nodes (NavigationAgent3D, GPUParticles3D) and resources. | `_other.md` |
| **Internal** | Variable | Low-level classes (Editor-only, specific OS wrappers) often excluded. | Individual files only |

**Sources:** [skills/gdscript-doc/doc_api/:6-6]()

### Output Format: Split-Dir Structure

The tool generates a "split-dir" output located in `skills/godot-task/doc_api/`. This structure is designed for "lazy loading" by the `godot-task` executor.

1.  **Individual Files**: Every class (e.g., `AABB`, `Node3D`) gets its own `.md` file. These are used when the agent specifically requests documentation for a single class.
2.  **Aggregated Indexes**:
    *   `_common.md`: A concatenation of the most frequently used classes. This is often injected into the LLM's system prompt or "memory" by default.
    *   `_other.md`: A list of available classes with minimal descriptions to act as a searchable index.

#### Example Output: `AABB.md`
The resulting Markdown is stripped of XML tags and presented as a clean reference:
```markdown
## AABB
The AABB built-in Variant type represents an axis-aligned bounding box... [skills/godot-task/doc_api/AABB.md:1-3]

**Props:**
- end: Vector3 = Vector3(0, 0, 0)
- position: Vector3 = Vector3(0, 0, 0) [skills/godot-task/doc_api/AABB.md:5-8]

**Methods:**
- abs() -> AABB
- encloses(with: AABB) -> bool
- intersects(with: AABB) -> bool [skills/godot-task/doc_api/AABB.md:10-35]
```

### Implementation Logic

The converter's internal logic bridges the gap between structured XML data and the unstructured natural language required by the LLM.

"Converter Internal Logic"
```mermaid
flowchart LR
    subgraph "XML Element Processing"
        E_Class["Class Element"]
        E_Brief["brief_description"]
        E_Members["members (Properties)"]
        E_Methods["methods"]
    end

    subgraph "Processing Logic (godot_api_converter.py)"
        L_Strip["strip_bbcode()"]
        L_Fmt["format_signature()"]
        L_Filter["filter_by_priority()"]
    end

    subgraph "LLM-Ready Markdown"
        M_H2["## ClassName"]
        M_Desc["> Brief Description"]
        M_List["- method_name(args) -> type"]
    end

    E_Brief --> L_Strip --> M_Desc
    E_Members --> L_Fmt --> M_List
    E_Methods --> L_Fmt --> M_List
    E_Class --> L_Filter --> M_H2
```
**Sources:** [skills/godot-task/doc_api/AABB.md:1-37]()

### Usage in Godogen Pipeline

The converter is typically invoked via the `ensure_doc_api.sh` bootstrap script. This script:
1.  Checks if `skills/gdscript-doc/doc_api/` exists.
2.  If not, it downloads/extracts the Godot XML source to `doc_source/` [skills/gdscript-doc/doc_source/:5-5]().
3.  Runs `godot_api_converter.py` to generate the Markdown files.
4.  Ensures the `.gitignore` correctly handles these generated files to keep the repository lean [ .gitignore:4-6]().

**Sources:** [ .gitignore:4-6](), [skills/gdscript-doc/doc_source/:5-5](), [skills/godot-task/doc_api/AABB.md:1-37]()

---

# Page: Glossary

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