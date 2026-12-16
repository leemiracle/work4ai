<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/community/walkthroughs.md](docs/community/walkthroughs.md)
- [docs/guides/evolving-specs.md](docs/guides/evolving-specs.md)
- [docs/guides/existing-projects.md](docs/guides/existing-projects.md)
- [docs/install/pypi.md](docs/install/pypi.md)
- [docs/installation.md](docs/installation.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/toc.yml](docs/toc.yml)
- [docs/upgrade.md](docs/upgrade.md)
- [pyproject.toml](pyproject.toml)
- [src/specify_cli/__init__.py](src/specify_cli/__init__.py)

</details>



## Purpose and Scope

This page provides a high-level overview of setting up a new Spec Kit project and understanding the basic workflow. It covers the essential steps from installation through your first feature implementation.

For detailed installation instructions and options, see [Installation](#2.1). For a comprehensive guide to the `specify init` command and all its options, see [Initializing a Project](#2.2). For in-depth information about the Spec-Driven Development methodology, see [Spec-Driven Development](#3).

## Quick Start Workflow

The typical path from zero to a working project follows this sequence:

```mermaid
flowchart TD
    Install["Install specify-cli<br/>(uv tool install)"]
    Init["Initialize project<br/>(specify init)"]
    Constitution["Establish principles<br/>(/speckit.constitution)"]
    Specify["Create spec<br/>(/speckit.specify)"]
    Plan["Generate plan<br/>(/speckit.plan)"]
    Tasks["Break down tasks<br/>(/speckit.tasks)"]
    Implement["Execute implementation<br/>(/speckit.implement)"]
    Converge["Verify completeness<br/>(/speckit.converge)"]
    
    Install --> Init
    Init --> Constitution
    Constitution --> Specify
    Specify --> Plan
    Plan --> Tasks
    Tasks --> Implement
    Implement --> Converge
```

**Installation and Initialization Diagram**

Sources: [docs/quickstart.md:15-36](), [docs/installation.md:11-31](), [README.md:59-77]()

### Step 1: Install the CLI

Install the `specify-cli` command globally using `uv` (recommended) or `pipx`. Spec Kit is distributed through the [github/spec-kit](https://github.com/github/spec-kit) repository and the `specify-cli` package on PyPI [docs/installation.md:13-14]().

```bash
# Recommended: Install using uv
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git@vX.Y.Z
```

Or install directly from PyPI:

```bash
uv tool install specify-cli
```

See [Installation](#2.1) for alternative methods, including enterprise/air-gapped options using locally built wheels [docs/installation.md:139-142]().

Sources: [docs/installation.md:11-31](), [docs/install/pypi.md:8-21](), [README.md:128-136]()

### Step 2: Initialize Your Project

Create a new project or initialize in an existing directory. The `init` command sets up the necessary scaffolding for your chosen AI agent. The `--integration` flag replaces the deprecated `--ai` flag [docs/installation.md:65-67]().

```bash
# New project with specific integration
specify init my-project --integration claude

# Initialize in current directory
specify init . --integration copilot
```

The `--integration` flag selects your AI agent. Supported values include `claude`, `copilot`, `gemini`, `codebuddy`, `pi`, `omp`, and many others [docs/installation.md:69-78]().

See [Initializing a Project](#2.2) for all options including `--script` (sh/ps/py), `--no-git`, `--force`, and `--preset` [src/specify_cli/__init__.py:115-215]().

Sources: [docs/installation.md:42-80](), [src/specify_cli/__init__.py:84-97](), [README.md:63-67]()

### Step 3: Use Slash Commands in Your AI Agent

After initialization, launch your AI agent in the project directory. The agent will have access to `/speckit.*` commands that guide the Spec-Driven Development workflow.

See [Spec-Driven Development](#3) for the methodology and [Slash Commands Reference](#5) for command documentation.

Sources: [docs/quickstart.md:54-125](), [docs/installation.md:118-130]()

## Project Structure After Initialization

When you run `specify init`, the CLI extracts core assets into your directory, including templates, scripts, and agent-specific configurations.

```mermaid
graph TB
    subgraph "Project Root"
        AgentDir["Agent Directory<br/>.claude/, .github/, .zed/, etc."]
        SpecifyDir[".specify/"]
    end
    
    subgraph "Agent Directory Contents"
        Commands["commands/ or skills/ or workflows/<br/>(slash command definitions)"]
        AgentContext["CLAUDE.md, GEMINI.md, etc.<br/>(agent context files)"]
    end
    
    subgraph ".specify/ Contents"
        Memory["memory/<br/>constitution.md"]
        Scripts["scripts/<br/>bash/, powershell/, python/"]
        Templates["templates/<br/>spec, plan, tasks templates"]
        Integrations["integrations/<br/>*.manifest.json"]
    end
    
    subgraph "Output (Created during workflow)"
        Specs["specs/NNN-feature-name/"]
    end
    
    AgentDir --> Commands
    AgentDir --> AgentContext
    SpecifyDir --> Memory
    SpecifyDir --> Scripts
    SpecifyDir --> Templates
    SpecifyDir --> Integrations
    Specs -.-> SpecifyDir
```

**Project Directory Structure**

| Directory/File | Purpose |
|----------------|---------|
| `.claude/commands/`, `.github/skills/`, etc. | Agent-specific slash command definitions. Path varies by agent integration [AGENTS.md:31-45](). |
| `CLAUDE.md`, `GEMINI.md`, etc. | Agent context files providing project metadata and instructions [AGENTS.md:23](). |
| `.specify/memory/constitution.md` | Project governing principles created by `/speckit.constitution` [docs/quickstart.md:54-60](). |
| `.specify/scripts/` | Automation scripts in `bash/`, `powershell/`, and `python/` variants [docs/installation.md:131-136](). |
| `.specify/templates/` | Markdown templates for specs, plans, and tasks [pyproject.toml:32-37](). |
| `.specify/integrations/` | Manifest files for installed agent integrations [AGENTS.md:51-68](). |
| `specs/NNN-feature-name/` | Feature-specific artifacts (`spec.md`, `plan.md`, `tasks.md`) [docs/quickstart.md:13-14](). |

Sources: [docs/installation.md:131-136](), [AGENTS.md:31-73](), [pyproject.toml:29-54]()

## Understanding Agent-Specific Directories

The `specify init` command determines where to place command files based on the selected `INTEGRATION_REGISTRY` entry.

```mermaid
graph LR
    Init["specify init --integration X"]
    
    Init --> Registry["INTEGRATION_REGISTRY Lookup"]
    Registry --> Folder["Target Agent Folder<br/>(.claude, .github, etc.)"]
    Registry --> Format["Command Format<br/>(Markdown, TOML, YAML, Skills)"]
    
    Folder --> CreateDir["Create agent directory"]
    Format --> PlaceCommands["Place /speckit.* command files"]
```

**Agent Configuration Flow**

Key mappings for common agents:

| Agent Key | Folder | Commands Subdir | Context File |
|-----------|--------|-----------------|--------------|
| `claude` | `.claude/` | `commands` | `CLAUDE.md` |
| `copilot` | `.github/` | `skills` | `.github/copilot-instructions.md` |
| `gemini` | `.gemini/` | `commands` | `GEMINI.md` |
| `windsurf` | `.windsurf/` | `workflows` | `.windsurf/rules/specify-rules.md` |
| `zed` | `.zed/` | `agents` | `ZED.md` |

Sources: [AGENTS.md:31-45](), [AGENTS.md:77-117](), [docs/installation.md:69-78]()

## The Spec-Driven Development Workflow

After initialization, you follow a structured workflow using slash commands. The process is defined as **Constitution → Specify → Clarify → Plan → Checklist → Tasks → Analyze → Implement → Converge** [docs/quickstart.md:15-35]().

### Phase Mapping to Code Entities

| Phase | Slash Command | Primary Artifact |
|-------|---------------|------------------|
| **Constitution** | `/speckit.constitution` | `.specify/memory/constitution.md` |
| **Specify** | `/speckit.specify` | `specs/NNN-feature/spec.md` |
| **Clarify** | `/speckit.clarify` | `specs/NNN-feature/spec.md` |
| **Plan** | `/speckit.plan` | `specs/NNN-feature/plan.md` |
| **Checklist** | `/speckit.checklist` | `specs/NNN-feature/checklist.md` |
| **Tasks** | `/speckit.tasks` | `specs/NNN-feature/tasks.md` |
| **Analyze** | `/speckit.analyze` | N/A (Validation) |
| **Implement** | `/speckit.implement` | Application Source Code |
| **Converge** | `/speckit.converge` | `specs/NNN-feature/tasks.md` |

Sources: [docs/quickstart.md:54-125](), [docs/installation.md:118-130](), [README.md:71-76]()

## Next Steps

After initializing your project:

1. **Launch your AI agent** in the project directory.
2. **Verify tools** by running `specify version` [docs/installation.md:108-114]() or `specify check` [docs/upgrade.md:79-80]().
3. **Start the workflow**:
   - Run `/speckit.constitution` to establish project principles.
   - Run `/speckit.specify` to create your first feature specification.

For detailed command documentation, see:
- [Slash Commands Reference](#5) for `/speckit.*` command details.
- [Spec-Driven Development](#3) for methodology and best practices.
- [AI Agent Integration](#6) for agent-specific configuration.
- [Upgrade Guide](#2.3) for keeping the CLI and project files up to date [docs/upgrade.md:1-16]().

Sources: [docs/quickstart.md:54-125](), [docs/installation.md:108-130](), [docs/upgrade.md:1-16]()

---

