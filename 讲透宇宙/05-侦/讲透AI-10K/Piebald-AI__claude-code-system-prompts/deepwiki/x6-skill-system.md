<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · extra page Skill System · fetched 2026-11-19 -->

# Skill System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-determine-which-memory-files-to-attach.md](system-prompts/agent-prompt-determine-which-memory-files-to-attach.md)
- [system-prompts/data-data-visualization-anti-patterns.md](system-prompts/data-data-visualization-anti-patterns.md)
- [system-prompts/data-data-visualization-reference-palette.md](system-prompts/data-data-visualization-reference-palette.md)
- [system-prompts/skill-artifact-dashboard.md](system-prompts/skill-artifact-dashboard.md)
- [system-prompts/skill-artifact-data-table.md](system-prompts/skill-artifact-data-table.md)
- [system-prompts/skill-artifact-explainer.md](system-prompts/skill-artifact-explainer.md)
- [system-prompts/skill-artifact-report.md](system-prompts/skill-artifact-report.md)
- [system-prompts/skill-data-visualization.md](system-prompts/skill-data-visualization.md)
- [system-prompts/skill-plan-artifact.md](system-prompts/skill-plan-artifact.md)
- [system-prompts/skill-setup-cowork-role-selection.md](system-prompts/skill-setup-cowork-role-selection.md)
- [system-prompts/skill-setup-cowork.md](system-prompts/skill-setup-cowork.md)
- [system-prompts/tool-description-invoke-skill.md](system-prompts/tool-description-invoke-skill.md)
- [system-prompts/tool-description-searchplugins.md](system-prompts/tool-description-searchplugins.md)
- [system-prompts/tool-description-searchskills.md](system-prompts/tool-description-searchskills.md)

</details>



The Skill System provides Claude Code with a mechanism for invoking specialized, packaged capabilities and slash commands. Skills are distinct from standard tools; they represent high-level workflows—such as generating data visualizations, creating interactive dashboards, or performing codebase walkthroughs—that often involve specialized instructions, templates, or sub-agent execution.

## Overview

The skill system is accessed primarily through the `invoke_skill` tool. This tool allows the agent to load a set of instructions tailored for a specific task. Skills can be built-in (like `data-visualization`), project-specific (scoped to a directory), or provided by plugins.

**Key Technical Specifications:**
- **Invocation Pattern:** Skills are triggered by explicit user request (slash commands like `/run-app`) or when the agent determines a task matches a skill's description [system-prompts/tool-description-invoke-skill.md:10-15]().
- **Blocking Requirement:** If a skill is relevant, it must be called immediately. If the skill instructions are already present in the context (wrapped in XML tags), the agent follows them directly instead of re-invoking [system-prompts/tool-description-invoke-skill.md:15-16]().
- **Execution Modes:** Some skills load instructions into the current session, while others spawn a sub-agent to perform the task in the background [system-prompts/tool-description-invoke-skill.md:10-15]().

Sources: [system-prompts/tool-description-invoke-skill.md:1-16]()

## Skill Invocation Architecture

The `invoke_skill` tool acts as a router between the Natural Language Space (user intent) and the specialized logic of the Skill System.

**Skill Discovery and Invocation Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User: 'Visualize this data' or '/data-viz'"]
    end

    subgraph "Claude Code Core"
        SystemReminder["System Reminder: List of Available Skills"]
        ToolPicker["Tool Selection Logic"]
        InvokeSkill["Tool: invoke_skill"]
    end

    subgraph "Skill Registry & Execution"
        SkillRegistry["Skill Registry (Built-in, Scoped, Plugin)"]
        SubAgent["Sub-agent (Background Tasks)"]
        InstructionSet["Instruction Injection (Current Session)"]
    end

    UserIntent --> ToolPicker
    SystemReminder -.-> ToolPicker
    ToolPicker -->|skill: 'data-visualization'| InvokeSkill
    InvokeSkill --> SkillRegistry
    SkillRegistry -->|Background Skill| SubAgent
    SkillRegistry -->|Instructional Skill| InstructionSet
```

Sources: [system-prompts/tool-description-invoke-skill.md:8-16](), [system-prompts/skill-setup-cowork.md:49-55]()

## The Skill Catalog

Claude Code includes a robust catalog of specialized skills, ranging from UI setup to complex data rendering.

### 1. Data Visualization and Dashboards
This skill set focuses on producing accessible, brand-neutral visualizations. It uses a design-system-agnostic method that separates the data structure from the visual theme [system-prompts/skill-data-visualization.md:26-37]().

*   **`data-visualization`**: A procedural method for creating charts (bar, line, area, etc.) with a focus on colorblind safety and accessibility [system-prompts/skill-data-visualization.md:41-74]().
*   **`artifact-dashboard`**: Creates a layout containing KPI tiles, a primary time-series chart, and a breakdown table [system-prompts/skill-artifact-dashboard.md:7-12]().
*   **`artifact-data-table`**: Generates interactive, sortable, and filterable tables for exploring large datasets [system-prompts/skill-artifact-data-table.md:7-11]().

### 2. Conceptual and Technical Documentation
*   **`artifact-explainer`**: A skill for creating step-by-step walkthroughs or conceptual tours of a system [system-prompts/skill-artifact-explainer.md:7-12]().
*   **`artifact-report`**: Used for long-form typographic documents, design docs, or technical memos [system-prompts/skill-artifact-report.md:7-12]().
*   **`plan-artifact`**: Specifically designed to turn implementation plans or RFCs into shareable, restyled pages [system-prompts/skill-plan-artifact.md:7-13]().

### 3. Setup and Configuration
*   **`setup-cowork`**: A multi-step guided flow to configure the user's role, install plugins, and connect data sources [system-prompts/skill-setup-cowork.md:8-10]().

Sources: [system-prompts/skill-data-visualization.md:6-22](), [system-prompts/skill-artifact-dashboard.md:7-12](), [system-prompts/skill-artifact-explainer.md:7-12](), [system-prompts/skill-setup-cowork.md:8-10]()

## Implementation Detail: Data Visualization Method

The `data-visualization` skill enforces a strict procedure where color selection is treated as a computable validation step rather than a stylistic choice [system-prompts/skill-data-visualization.md:38-40]().

**Visualization Generation Data Flow**

```mermaid
graph LR
    subgraph "Data Input"
        RawData["Raw Dataset"]
    end

    subgraph "Skill: Data Visualization"
        FormHeuristic["Pick Form (Magnitude, Polarity, etc.)"]
        ColorFormula["Assign Color Roles (Categorical, Sequential)"]
        Validator["scripts/validate_palette.js"]
    end

    subgraph "Code Entity Space"
        PaletteMD["data-data-visualization-reference-palette.md"]
        AntiPatterns["data-data-visualization-anti-patterns.md"]
        ArtifactTool["Tool: Artifact"]
    end

    RawData --> FormHeuristic
    FormHeuristic --> ColorFormula
    PaletteMD --> ColorFormula
    ColorFormula --> Validator
    Validator -->|Pass| AntiPatterns
    AntiPatterns -->|Clear| ArtifactTool
```

**Non-Negotiable Rules:**
- **Categorical Hues:** Must be assigned in a fixed order, never cycled [system-prompts/skill-data-visualization.md:81-82]().
- **Colorblind Safety:** Must clear a CVD (Color Vision Deficiency) ΔE ≥ 8 target [system-prompts/skill-data-visualization.md:90-95]().
- **Dual-Axis Charts:** Strictly forbidden as they mislead readers by inventing arbitrary correlations [system-prompts/data-data-visualization-anti-patterns.md:14-19]().

Sources: [system-prompts/skill-data-visualization.md:41-102](), [system-prompts/data-data-visualization-anti-patterns.md:14-52](), [system-prompts/data-data-visualization-reference-palette.md:52-100]()

## Interactive Artifact Templates

Skills that generate "Artifacts" (shareable HTML pages) rely on a template-filling mechanism. The agent reads a base template and replaces specific `SLOT` markers with content.

| Artifact Type | Key Slots | Core Functionality |
| :--- | :--- | :--- |
| **Dashboard** | `KPI_TILES`, `PRIMARY_CHART_SPEC`, `BREAKDOWN_ROWS` | Operational monitoring [system-prompts/skill-artifact-dashboard.md:25-34]() |
| **Data Table** | `COLUMNS`, `ROWS` (JSON) | Interactive sorting and filtering [system-prompts/skill-artifact-data-table.md:24-29]() |
| **Explainer** | `STEPS` or `SECTIONS`, `LEDE`, `RECAP` | Conceptual teaching [system-prompts/skill-artifact-explainer.md:31-38]() |
| **Report** | `KEY_TAKEAWAYS`, `TOC_ITEMS`, `SECTIONS` | Long-form prose [system-prompts/skill-artifact-report.md:25-34]() |

**Security Note:** When embedding data into JSON slots (especially in `artifact-data-table`), the agent must escape `</` as `<\/` and `<!--` as `<\u0021--` to prevent breaking the HTML script block or allowing injection [system-prompts/skill-artifact-data-table.md:39-39]().

Sources: [system-prompts/skill-artifact-dashboard.md:14-19](), [system-prompts/skill-artifact-data-table.md:13-18](), [system-prompts/skill-artifact-explainer.md:13-18](), [system-prompts/skill-artifact-report.md:13-19]()

---

