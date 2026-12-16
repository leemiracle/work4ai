<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 5 Slash Commands Reference · fetched 2026-11-19 -->

# Slash Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/walkthroughs.md](docs/community/walkthroughs.md)
- [docs/guides/evolving-specs.md](docs/guides/evolving-specs.md)
- [docs/guides/existing-projects.md](docs/guides/existing-projects.md)
- [docs/install/pypi.md](docs/install/pypi.md)
- [docs/installation.md](docs/installation.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/toc.yml](docs/toc.yml)
- [docs/upgrade.md](docs/upgrade.md)
- [templates/commands/analyze.md](templates/commands/analyze.md)
- [templates/commands/checklist.md](templates/commands/checklist.md)
- [templates/commands/clarify.md](templates/commands/clarify.md)
- [templates/commands/constitution.md](templates/commands/constitution.md)
- [templates/commands/implement.md](templates/commands/implement.md)
- [templates/commands/plan.md](templates/commands/plan.md)
- [templates/commands/specify.md](templates/commands/specify.md)
- [templates/commands/tasks.md](templates/commands/tasks.md)

</details>



## Purpose and Scope

This page provides an overview of the `/speckit.*` slash commands that AI agents use to execute the Spec-Driven Development (SDD) workflow. These commands are available to supported AI coding assistants after running `specify init` and provide structured workflows for creating specifications, technical plans, task breakdowns, and implementations.

For detailed information about specific commands:
- **Command Overview and Architecture**: Explain how slash commands work, their relationship to `templates/commands/*.md` files, and the command template format. For details, see [Command Overview and Architecture](#5.1).
- **speckit.specify - Feature Specification**: Document the specify command workflow: feature description → branch creation → `spec.md` generation → validation checklist. For details, see [speckit.specify - Feature Specification](#5.2).
- **speckit.tasks - Task Generation**: Document the tasks command workflow: parsing design docs → generating dependency-ordered tasks → phase organization. For details, see [speckit.tasks - Task Generation](#5.3).
- **Other Commands**: Briefly document remaining commands: `constitution`, `clarify`, `plan`, `analyze`, `implement`, `checklist`, `taskstoissues`, `converge`, and the `assess` pipeline. For details, see [Other Commands](#5.4).

## Available Commands

Spec Kit provides two categories of slash commands that guide AI agents through the Spec-Driven Development workflow:

### Core Workflow Commands

These commands form the primary SDD workflow and should generally be executed in sequence:

| Command | Description | Typical Output |
|---------|-------------|----------------|
| `/speckit.constitution` | Create or update project governing principles and development guidelines. [templates/commands/constitution.md:2-6]() | `.specify/memory/constitution.md` |
| `/speckit.specify` | Define feature requirements from natural language description. [templates/commands/specify.md:2]() | `specs/NNN-feature-name/spec.md` |
| `/speckit.plan` | Create technical implementation plan with chosen tech stack. [templates/commands/plan.md:2]() | `specs/NNN-feature-name/plan.md`, `data-model.md`, `contracts/` |
| `/speckit.tasks` | Generate dependency-ordered, actionable task breakdown. [templates/commands/tasks.md:2]() | `specs/NNN-feature-name/tasks.md` |
| `/speckit.implement` | Execute tasks to build the feature according to plan. [templates/commands/implement.md:2]() | Application source code files |

### Optional Enhancement Commands

These commands provide additional quality validation and refinement capabilities:

| Command | Description | When to Use |
|---------|-------------|-------------|
| `/speckit.clarify` | Identify underspecified areas through structured questioning. [templates/commands/clarify.md:2]() | After `/speckit.specify`, before `/speckit.plan` |
| `/speckit.analyze` | Cross-artifact consistency and quality analysis. [templates/commands/analyze.md:2]() | After `/speckit.tasks`, before `/speckit.implement` |
| `/speckit.checklist` | Generate custom quality validation checklists ("Unit Tests for English"). [templates/commands/checklist.md:9-11]() | Any time to validate requirements completeness |
| `/speckit.converge` | Assess codebase against artifacts and append missing work as new tasks. [docs/quickstart.md:118-124]() | During implementation or finalization to close gaps |
| `/speckit.taskstoissues` | Convert tasks defined in `tasks.md` to GitHub/GitLab issues. [docs/installation.md:129]() | After `/speckit.tasks` for project management sync |

**Sources:** [templates/commands/constitution.md:1-7](), [templates/commands/specify.md:1-14](), [templates/commands/plan.md:1-17](), [templates/commands/tasks.md:1-15](), [templates/commands/implement.md:1-6](), [templates/commands/clarify.md:1-10](), [templates/commands/analyze.md:1-6](), [templates/commands/checklist.md:1-7](), [docs/quickstart.md:15-35](), [docs/installation.md:118-130]()

## Command Architecture

### Template-Based Command System

```mermaid
graph TB
    subgraph "Command_Definition_Layer"
        [TemplateDir] -- "templates/commands/" --> [TemplateFiles]
        [TemplateFiles] -- "*.md files" --> [SpecifyMD]
        [TemplateFiles] -- "*.md files" --> [TasksMD]
    end
    
    subgraph "YAML_Frontmatter_Structure"
        [Frontmatter] -- "Parsed by AI Agent" --> [Metadata]
        [Metadata] -- "description" --> [Purpose]
        [Metadata] -- "handoffs" --> [NextSteps]
        [Metadata] -- "scripts" --> [ShellScripts]
    end
    
    subgraph "Command_Content"
        [UserInput] -- "$ARGUMENTS" --> [Outline]
        [Outline] -- "Execution Logic" --> [Placeholders]
        [Placeholders] -- "{SCRIPT}" --> [BashOrPS]
    end

    [SpecifyMD] --> [Frontmatter]
    [TasksMD] --> [Frontmatter]
    [Frontmatter] --> [UserInput]
```

Slash commands are defined as template files in `templates/commands/` and transformed into agent-specific formats during project initialization. Each template contains YAML frontmatter defining the command's behavior and scripts.

**Sources:** [templates/commands/specify.md:1-14](), [templates/commands/tasks.md:1-15](), [templates/commands/plan.md:1-17]()

### Command Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Agent as "AI Agent"
    participant Script as "Shell Script (.specify/scripts/*)"
    participant FS as "File System (specs/)"
    participant ExtHooks as "Extension Hooks (.specify/extensions.yml)"
    
    User->>Agent: /speckit.specify "add user login"
    Agent->>ExtHooks: Check hooks.before_specify [templates/commands/specify.md:23-30]
    ExtHooks-->>Agent: Optional/Mandatory Hooks
    
    Agent->>Script: Run scripts/bash/create-new-feature.sh --json [templates/commands/specify.md:12]
    Script-->>Agent: Return JSON {FEATURE_DIR, SPEC_FILE}
    
    Agent->>FS: Load spec-template via resolve-template [templates/commands/specify.md:96-97]
    Agent->>FS: Write specs/001-user-login/spec.md [templates/commands/specify.md:97]
    
    Agent->>ExtHooks: Check hooks.after_specify [templates/commands/specify.md:154]
    Agent-->>User: Report completion & suggest /speckit.plan [templates/commands/specify.md:3-6]
```

**Sources:** [templates/commands/specify.md:12, 23-30, 96-97, 154](), [templates/commands/tasks.md:28-59, 99-128]()

## YAML Frontmatter Structure

Each command template begins with YAML frontmatter that defines metadata and execution parameters.

### Frontmatter Fields

```yaml
---
description: Brief description of command purpose
handoffs: 
  - label: User-facing label for next step
    agent: speckit.next-command
    prompt: Suggested prompt text
    send: true|false
scripts:
  sh: path/to/bash-script.sh "{ARGS}"
  ps: path/to/powershell-script.ps1 "{ARGS}"
  py: path/to/python-script.py "{ARGS}"
---
```

| Field | Purpose | Example |
|-------|---------|---------|
| `description` | Command purpose for agent UI. | `"Create or update the feature specification"` [templates/commands/specify.md:2]() |
| `handoffs` | Suggested next workflow steps. | `speckit.plan` [templates/commands/specify.md:3-6]() |
| `scripts.sh` | Bash script path with argument syntax. | `scripts/bash/check-prerequisites.sh --json` [templates/commands/tasks.md:13]() |
| `scripts.ps` | PowerShell script path with argument syntax. | `scripts/powershell/check-prerequisites.ps1 -Json` [templates/commands/tasks.md:14]() |
| `scripts.py` | Python script path with argument syntax. | `scripts/python/check_prerequisites.py --json` [templates/commands/tasks.md:15]() |

**Sources:** [templates/commands/specify.md:1-14](), [templates/commands/tasks.md:1-16]()

## Template Placeholder Syntax

Command templates use placeholder syntax that gets replaced during `specify init` based on the target environment.

| Placeholder | Purpose | Usage Example |
|-------------|---------|---------------|
| `{SCRIPT}` | Replaced with the path to the `sh`, `ps`, or `py` script defined in frontmatter. | `Run {SCRIPT} from repo root` [templates/commands/tasks.md:63]() |
| `{ARGS}` | Replaced with the raw user input arguments. | `check-prerequisites.sh --json` (via scripts mapping) [templates/commands/tasks.md:13]() |
| `__AGENT__` | Used in `templates/commands/*.md` to refer to the specific AI agent being targeted. | `agent: speckit.plan` [templates/commands/specify.md:5]() |
| `$ARGUMENTS`| Marker for the agent to inject user input into the prompt body. | `$ARGUMENTS` [templates/commands/specify.md:16]() |

**Sources:** [templates/commands/specify.md:5, 16](), [templates/commands/tasks.md:63](), [templates/commands/plan.md:20]()

## Script Execution Patterns

### JSON Output Parsing
Scripts are typically invoked with a `--json` (Bash/Python) or `-Json` (PowerShell) flag. This ensures the agent receives a machine-readable payload containing critical environment variables like `FEATURE_DIR`, `FEATURE_SPEC`, or `AVAILABLE_DOCS`.

**Example:**
- `scripts/bash/check-prerequisites.sh --json` [templates/commands/tasks.md:13]()
- `scripts/powershell/setup-plan.ps1 -Json` [templates/commands/plan.md:13]()

### Pre-Execution Checks
Most commands perform automated checks for extension hooks located in `.specify/extensions.yml`. These hooks allow external tools to inject logic before or after a command executes (e.g., `hooks.before_tasks` or `hooks.before_implement`).

**Sources:** [templates/commands/tasks.md:28-59](), [templates/commands/implement.md:19-50]()

## Command Workflow Sequence

The SDD workflow follows a specific progression, where the output of one command serves as the input for the next.

1.  **/speckit.constitution**: Establishes project rules in `.specify/memory/constitution.md`. [templates/commands/constitution.md:77-79]()
2.  **/speckit.specify**: Creates the feature directory and `spec.md`. [templates/commands/specify.md:80-107]()
3.  **/speckit.plan**: Generates `plan.md`, `data-model.md`, and interface `contracts/`. [templates/commands/plan.md:66-73]()
4.  **/speckit.tasks**: Parses design docs to create a dependency-ordered `tasks.md`. [templates/commands/tasks.md:71-80]()
5.  **/speckit.implement**: Processes `tasks.md` and verifies `checklists/` before coding. [templates/commands/implement.md:54-89]()
6.  **/speckit.converge**: Verifies codebase against requirements and appends missing tasks. [docs/quickstart.md:118-124]()

**Sources:** [templates/commands/constitution.md:77-79](), [templates/commands/specify.md:80-107](), [templates/commands/plan.md:66-73](), [templates/commands/tasks.md:71-80](), [templates/commands/implement.md:54-89](), [docs/quickstart.md:118-124]()

---

