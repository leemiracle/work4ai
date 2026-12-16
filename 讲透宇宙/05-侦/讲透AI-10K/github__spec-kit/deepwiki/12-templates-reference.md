<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 12 Templates Reference · fetched 2026-11-19 -->

# Templates Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [spec-driven.md](spec-driven.md)
- [templates/commands/analyze.md](templates/commands/analyze.md)
- [templates/commands/checklist.md](templates/commands/checklist.md)
- [templates/commands/clarify.md](templates/commands/clarify.md)
- [templates/commands/constitution.md](templates/commands/constitution.md)
- [templates/commands/implement.md](templates/commands/implement.md)
- [templates/commands/plan.md](templates/commands/plan.md)
- [templates/commands/specify.md](templates/commands/specify.md)
- [templates/commands/tasks.md](templates/commands/tasks.md)
- [templates/plan-template.md](templates/plan-template.md)
- [templates/spec-template.md](templates/spec-template.md)
- [templates/tasks-template.md](templates/tasks-template.md)

</details>



This page documents the template system in Spec Kit, which consists of two types of templates: **document templates** that define the structure of specification artifacts (`spec.md`, `plan.md`, `tasks.md`), and **command templates** that define the slash commands AI agents execute to run the Spec-Driven Development (SDD) workflow.

For information about template resolution and customization through presets, see [Preset System](#8). For details on how slash commands execute the workflow, see [Slash Commands Reference](#5).

---

## Template Directory Structure

Templates are organized in the `.specify/templates/` directory:

```text
.specify/templates/
├── commands/           # Command templates (source for slash commands)
│   ├── specify.md
│   ├── plan.md
│   ├── tasks.md
│   ├── implement.md
│   ├── clarify.md
│   ├── analyze.md
│   ├── checklist.md
│   ├── constitution.md
│   └── converge.md
├── spec-template.md    # Document template for spec.md
├── plan-template.md    # Document template for plan.md
├── tasks-template.md   # Document template for tasks.md
├── constitution-template.md # Template for project core principles
└── checklist-template.md    # Template for generated quality checklists
```

During `specify init`, templates are copied to the project structure. **Document templates** are placed in `.specify/templates/` for runtime use, while **command templates** are processed into agent-specific directories (e.g., `.claude/commands/`, `.github/agents/`).

**Sources:** [templates/commands/specify.md:94-96](), [templates/commands/tasks.md:82](), [templates/plan-template.md:7-8](), [templates/commands/constitution.md:77-80](), [templates/commands/checklist.md:84]()

---

## Document Templates

Document templates define the structure and required sections for specification artifacts created during the SDD workflow. These templates are referenced by slash commands when generating new artifacts.

### Core Document Templates

| Template File | Purpose | Used By Command | Output Location |
|--------------|---------|-----------------|-----------------|
| `spec-template.md` | Feature specification structure | `speckit.specify` | `specs/NNN-feature/spec.md` |
| `plan-template.md` | Technical plan structure | `speckit.plan` | `specs/NNN-feature/plan.md` |
| `tasks-template.md` | Task breakdown structure | `speckit.tasks` | `specs/NNN-feature/tasks.md` |
| `constitution-template.md` | Project core principles | `speckit.constitution` | `.specify/memory/constitution.md` |
| `checklist-template.md` | Requirements quality unit tests | `speckit.checklist` | `specs/NNN-feature/checklists/*.md` |

**Sources:** [templates/plan-template.md:1-113](), [templates/tasks-template.md:1-200](), [templates/commands/constitution.md:77-80](), [templates/commands/checklist.md:4-6](), [templates/commands/specify.md:96-98]()

### Template Resolution

Commands locate and load these templates to ensure consistent formatting. For example, `speckit.specify` loads `spec-template.md` to understand required sections like User Scenarios and Functional Requirements. For details on how the resolution stack handles custom templates, see [Document Templates](#12.1).

**Diagram: SDD Artifact Generation Flow**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserDesc["User Feature Description"]
    end

    subgraph "Code Entity Space"
        CmdSpecify["templates/commands/specify.md"]
        TmplSpec["spec-template.md"]
        SpecMD["specs/001-feature/spec.md"]
        
        CmdPlan["templates/commands/plan.md"]
        TmplPlan["templates/plan-template.md"]
        PlanMD["specs/001-feature/plan.md"]
    end

    UserDesc --> CmdSpecify
    CmdSpecify -- "resolves" --> TmplSpec
    TmplSpec -- "populates" --> SpecMD
    SpecMD --> CmdPlan
    CmdPlan -- "loads" --> TmplPlan
    TmplPlan -- "populates" --> PlanMD
```

**Sources:** [templates/commands/specify.md:95-97,113-117](), [templates/commands/plan.md:62,64](), [templates/commands/tasks.md:82]()

---

## Command Template Format

Command templates in `templates/commands/*.md` define the slash commands that AI agents execute. These templates are processed during package builds to generate agent-specific command files.

### YAML Frontmatter Structure

Every command template begins with YAML frontmatter enclosed in `---` delimiters, defining metadata, handoffs to other agents, and script associations.

```yaml
---
description: Brief description of what this command does
handoffs:
  - label: Human-readable label
    agent: target.command
    prompt: Default prompt text
    send: true
scripts:
  sh: scripts/bash/check-prerequisites.sh --json
  ps: scripts/powershell/check-prerequisites.ps1 -Json
  py: scripts/python/check_prerequisites.py --json
---
```

**Sources:** [templates/commands/specify.md:1-11](), [templates/commands/plan.md:1-15](), [templates/commands/tasks.md:1-16](), [templates/commands/implement.md:1-7]()

### Placeholder Syntax

Command templates use placeholders that are replaced during the build process:

| Placeholder | Replaced With | Example |
|------------|---------------|---------|
| `{SCRIPT}` | Value from `scripts.sh`, `scripts.ps`, or `scripts.py` | `scripts/bash/setup-plan.sh --json` |
| `{ARGS}` | Agent-specific argument format | `$ARGUMENTS` or `{{args}}` |
| `__AGENT__` | Agent identifier | `claude`, `gemini`, `kimi`, etc. |

For a deep dive into placeholder replacement and formatting, see [Command Template Format](#12.2).

**Sources:** [templates/commands/plan.md:62](), [templates/commands/tasks.md:63](), [templates/commands/implement.md:54]()

---

## Template Processing Pipeline

The build system transforms generic command templates into specialized formats for 30+ different AI agents.

**Diagram: Command Template Build Pipeline**

```mermaid
graph TB
    subgraph "Source"
        Src["templates/commands/*.md"]
    end

    subgraph "Processing Logic (Code Space)"
        Parse["Parse Frontmatter"]
        ScriptMap["Map {SCRIPT} to sh/ps/py path"]
        Rewrite["Rewrite paths to .specify/"]
        Format["Apply Agent Formatting"]
    end

    subgraph "Agent-Specific Code Entities"
        Claude[".claude/commands/*.md"]
        Kimi[".kimi/skills/*/SKILL.md"]
        Gemini[".google/agents/*.toml"]
    end

    Src --> Parse
    Parse --> ScriptMap
    ScriptMap --> Rewrite
    Rewrite --> Format
    Format --> Claude
    Format --> Kimi
    Format --> Gemini
```

**Sources:** [templates/commands/specify.md:1-11](), [templates/commands/plan.md:11-15](), [templates/commands/tasks.md:12-16](), [templates/commands/implement.md:3-7]()

### Extension Hooks in Templates

Templates include logic for executing extension hooks before and after main execution. This ensures modular extensions can inject logic into the core SDD workflow.

| Hook Point | Command Template | Source |
|------------|------------------|--------|
| `before_specify` | `specify.md` | [templates/commands/specify.md:23-53]() |
| `before_plan` | `plan.md` | [templates/commands/plan.md:27-58]() |
| `after_plan` | `plan.md` | [templates/commands/plan.md:78-107]() |
| `before_tasks` | `tasks.md` | [templates/commands/tasks.md:28-59]() |
| `after_tasks` | `tasks.md` | [templates/commands/tasks.md:99-128]() |
| `before_implement` | `implement.md` | [templates/commands/implement.md:19-50]() |
| `before_constitution` | `constitution.md` | [templates/commands/constitution.md:42-73]() |
| `before_analyze` | `analyze.md` | [templates/commands/analyze.md:19-50]() |
| `before_checklist` | `checklist.md` | [templates/commands/checklist.md:49-80]() |

**Sources:** [templates/commands/specify.md:23-53](), [templates/commands/plan.md:27-58,78-107](), [templates/commands/tasks.md:28-59,99-128](), [templates/commands/implement.md:19-50](), [templates/commands/constitution.md:42-73](), [templates/commands/analyze.md:19-50](), [templates/commands/checklist.md:49-80]()

---

## Agent-Specific Output Formats

### Markdown vs. Structured Data

While most agents use Markdown, the template system supports several output variants:

- **Markdown (Default)**: Used by Claude, Cursor, and Windsurf. Uses `$ARGUMENTS` for input. [templates/commands/specify.md:16-19]()
- **TOML**: Used by Gemini and Tabnine. Wraps instructions in structured TOML strings.
- **Skills**: Used by Kimi. Organizes commands into individual skill directories using specific invocation prefixes like `/skill:speckit-` or `$speckit-`. [templates/commands/specify.md:53]()

For more details on agent-specific formatting, see [Command Template Format](#12.2).

---

## Summary

| Template Type | Location | Purpose |
|--------------|----------|---------|
| Document Templates | `.specify/templates/` | Define artifact structure (`spec.md`, `plan.md`, `tasks.md`) |
| Command Templates | `templates/commands/` | Define slash commands and execution logic |

For more details, see [Document Templates](#12.1) and [Command Template Format](#12.2).

---

