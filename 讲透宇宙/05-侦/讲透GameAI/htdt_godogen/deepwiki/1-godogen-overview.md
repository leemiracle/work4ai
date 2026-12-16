<!-- source: DeepWiki mcp.deepwiki.com · repo htdt/godogen · page 1 Godogen Overview · fetched 2026-11-12 -->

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

