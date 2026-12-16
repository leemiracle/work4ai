<!-- source: DeepWiki mcp.deepwiki.com · repo xlang-ai/CUA-Gym · page 5 Domain Skills · fetched 2026-12-07 -->

# Domain Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/create-skill.md](.claude/commands/create-skill.md)
- [.claude/skills/libreoffice-calc/SKILL.md](.claude/skills/libreoffice-calc/SKILL.md)
- [.claude/skills/libreoffice-impress/SKILL.md](.claude/skills/libreoffice-impress/SKILL.md)
- [.claude/skills/libreoffice-writer/SKILL.md](.claude/skills/libreoffice-writer/SKILL.md)

</details>



Domain Skills are the specialized knowledge base of CUA-Gym. They provide the **setup-gen** and **reward-gen** agents with the precise Python patterns required to programmatically manipulate and verify the state of various desktop applications, browsers, and mock websites. 

Rather than relying on general LLM knowledge which may be hallucinated or outdated, these skills are structured as `SKILL.md` files that contain runnable code snippets, library-specific "Bitter Lessons," and verification templates.

## The SKILL.md System

Each domain (e.g., `libreoffice-calc`, `chrome`, `gimp`) has a dedicated directory in `.claude/skills/` containing a `SKILL.md` file. This file serves two primary audiences:
1.  **setup-gen**: Uses the "Creating & Writing" sections to generate `initial_setup.py` and `golden_patch.py`.
2.  **reward-gen**: Uses the "Reading & Verifying" sections to synthesize `reward.py`.

### Skill Lifecycle and Generation
Skills are generated using the `/create-skill` slash command, which triggers a multi-step mining process. This process extracts knowledge from the **OSWorld** source code (metrics, controllers, and getters) and supplements it with targeted web searches for the specific Python libraries involved.

For details on the creation process and schema, see [Creating Domain Skills (/create-skill command)](#5.1).

### Bridge: Natural Language Space to Code Entity Space

The following diagram illustrates how the `SKILL.md` knowledge base bridges the gap between high-level task descriptions and the concrete Python entities used by the agents.

**Knowledge Mapping: From Domain to Python Implementation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Create a red bar chart in Calc'"]
        Verify["'Check if cell A1 is bold'"]
    end

    subgraph "Skill Knowledge Base (.claude/skills/)"
        SkillFile["SKILL.md (e.g. libreoffice-calc)"]
        Lessons["Bitter Lessons (ARGB hex, formula evaluation)"]
        Patterns["Code Patterns (openpyxl, pandas)"]
    end

    subgraph "Code Entity Space (VM Execution)"
        SetupAgent["setup-gen"]
        RewardAgent["reward-gen"]
        Library["openpyxl.styles.Font"]
        Chart["openpyxl.chart.BarChart"]
        Value["cell.font.bold"]
    end

    Task --> SetupAgent
    Verify --> RewardAgent
    SkillFile --> SetupAgent
    SkillFile --> RewardAgent
    
    SetupAgent -- "Generates" --> Chart
    RewardAgent -- "Queries" --> Value
    Lessons -- "Prevents bugs in" --> SetupAgent
```
Sources: [.claude/commands/create-skill.md:9-21](), [.claude/skills/libreoffice-calc/SKILL.md:7-12]()

## Skill Categories

### Desktop Application Skills
These skills focus on heavy-duty desktop productivity suites. They primarily use specialized Python libraries to bypass the GUI for setup and verification, ensuring that the environment is perfectly prepared before the agent takes control.

*   **LibreOffice Suite**: Uses `openpyxl` (Calc), `python-pptx` (Impress), and `python-docx` (Writer).
*   **Media & Graphics**: Uses `Pillow` for GIMP/image tasks, `python-vlc` for media, and `bpy` for Blender.
*   **System & IDE**: Covers `os`, `shutil`, and `subprocess` for file-system level tasks and VS Code configurations.

For details, see [Desktop Application Skills](#5.2).

### Browser and Diagramming Skills
Browser skills handle complex web-based state. This includes manipulating Chrome via the Chrome DevTools Protocol (CDP), editing SQLite history/cookie databases directly, and handling specialized diagramming formats like `mxGraphModel` XML for draw.io or `localStorage` injection for Excalidraw.

For details, see [Browser and Diagramming Skills](#5.3).

### Mock Website Skills and Schemas
CUA-Gym interacts with 60+ mock websites. These skills utilize a specialized `state_diff` API and the `/go` endpoint to perform "teleportation" setups—injecting complex user histories, shopping carts, or email threads instantly via JSON schemas.

For details, see [Mock Website Skills and Schemas](#5.4).

## Interaction Architecture

The following diagram shows how `setup-gen` and `reward-gen` consume `SKILL.md` content to produce the artifacts required for a CUA-Gym task.

**Agent-Skill Interaction Flow**
```mermaid
sequenceDiagram
    participant S as SKILL.md
    participant SG as setup-gen (Agent)
    participant RG as reward-gen (Agent)
    participant VM as Dual-VM Environment

    S->>SG: Provide 'Creating & Writing' patterns
    S->>SG: Provide 'GUI Startup' templates (DISPLAY=:0)
    SG->>VM: Execute initial_setup.py (openpyxl/pptx/etc)
    
    S->>RG: Provide 'Reading & Verifying' templates
    S->>RG: Provide 'Bitter Lessons' (Gotchas)
    RG->>VM: Deploy reward.py (Verification logic)
    
    Note over VM: Task execution and reward scoring
```
Sources: [.claude/skills/libreoffice-calc/SKILL.md:16-44](), [.claude/skills/libreoffice-impress/SKILL.md:16-40](), [.claude/skills/libreoffice-writer/SKILL.md:16-40]()

## Key Implementation Patterns

| Domain | Primary Library | Critical Code Entities |
| :--- | :--- | :--- |
| **Calc** | `openpyxl` | `Workbook`, `PatternFill` (ARGB), `BarChart` |
| **Impress** | `python-pptx` | `Presentation`, `RGBColor`, `MSO_SHAPE_TYPE` |
| **Writer** | `python-docx` | `Document`, `WD_PARAGRAPH_ALIGNMENT`, `Run` |
| **GUI Launch** | `subprocess` | `Popen`, `env={"DISPLAY": ":0"}` |

Sources: [.claude/skills/libreoffice-calc/SKILL.md:58-61](), [.claude/skills/libreoffice-impress/SKILL.md:53-60](), [.claude/skills/libreoffice-writer/SKILL.md:53-60]()

---

