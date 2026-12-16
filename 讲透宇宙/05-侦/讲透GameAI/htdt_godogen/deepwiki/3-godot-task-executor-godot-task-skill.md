<!-- source: DeepWiki mcp.deepwiki.com · repo htdt/godogen · page 3 Godot Task Executor (godot-task skill) · fetched 2026-11-12 -->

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

