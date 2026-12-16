# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.zenodo.json](.zenodo.json)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/community/friends.md](docs/community/friends.md)
- [docs/community/walkthroughs.md](docs/community/walkthroughs.md)
- [docs/concepts/sdd.md](docs/concepts/sdd.md)
- [docs/concepts/spec-persistence.md](docs/concepts/spec-persistence.md)
- [docs/docfx.json](docs/docfx.json)
- [docs/guides/evolving-specs.md](docs/guides/evolving-specs.md)
- [docs/guides/existing-projects.md](docs/guides/existing-projects.md)
- [docs/history.md](docs/history.md)
- [docs/images/spec-kit-logo.webp](docs/images/spec-kit-logo.webp)
- [docs/index.md](docs/index.md)
- [docs/install/pypi.md](docs/install/pypi.md)
- [docs/installation.md](docs/installation.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/template/public/main.css](docs/template/public/main.css)
- [docs/toc.yml](docs/toc.yml)
- [docs/upgrade.md](docs/upgrade.md)
- [pyproject.toml](pyproject.toml)
- [src/specify_cli/__init__.py](src/specify_cli/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of Spec Kit, an open-source toolkit that implements **Spec-Driven Development (SDD)** for AI-assisted software development. It explains the system's core components, how they interact, and the key code entities that implement the functionality.

Spec Kit flips the traditional software development script by making **specifications executable**, directly generating working implementations through AI agents rather than just guiding them [README.md:55-58](). One year after its inception, Spec Kit has reached the **v1.0.0 milestone** [README.md:24-26](), evolving from a set of templates into a coherent, adaptable process harness shaped by its community [README.md:28-30]().

This overview covers:
- The Spec-Driven Development methodology and workflow [README.md:55-80](), [docs/quickstart.md:15-36]().
- System architecture and major components [src/specify_cli/__init__.py:14-27](), [AGENTS.md:27-48]().
- How the `specify` CLI orchestrates project initialization [src/specify_cli/__init__.py:601]().
- Integration with 30+ AI coding agents via the `INTEGRATION_REGISTRY` [AGENTS.md:29-30](), [AGENTS.md:47-48]().
- The modular extension, preset, workflow, and bundle systems for ecosystem customization [src/specify_cli/__init__.py:601](), [CHANGELOG.md:9-34]().

**Sources:** [README.md:1-80](), [src/specify_cli/__init__.py:14-27](), [AGENTS.md:3-11](), [docs/index.md:22-64]()

---

## What is Spec-Driven Development?

Spec-Driven Development is a structured methodology where specifications and implementation plans serve as the primary artifacts that generate code [README.md:57-58](). SDD eliminates the gap between intent and implementation by making natural language requirements precise enough for AI transformation.

The workflow progresses through core phases, often refined with quality gates [docs/quickstart.md:25-36]():

| Phase | Slash Command | Output Artifact | Purpose |
|-------|---------|--------|---------|
| **Constitution** | `/speckit.constitution` | `.specify/memory/constitution.md` | Ground rules and principles [docs/quickstart.md:54-60]() |
| **Specify** | `/speckit.specify` | `specs/NNN-feature/spec.md` | Natural language feature description [docs/quickstart.md:62-68]() |
| **Clarify** | `/speckit.clarify` | Refined `spec.md` | Resolve ambiguities before planning [docs/quickstart.md:70-76]() |
| **Plan** | `/speckit.plan` | `specs/NNN-feature/plan.md` | Technical stack and architecture [docs/quickstart.md:78-84]() |
| **Checklist** | `/speckit.checklist` | `specs/NNN-feature/checklist.md` | Quality gates for requirements [docs/quickstart.md:86-92]() |
| **Tasks** | `/speckit.tasks` | `specs/NNN-feature/tasks.md` | Actionable, dependency-ordered tasks [docs/quickstart.md:94-100]() |
| **Analyze** | `/speckit.analyze` | Consistency Report | Cross-artifact gap detection [docs/quickstart.md:102-108]() |
| **Implement** | `/speckit.implement` | Working Code | Build the feature based on tasks [docs/quickstart.md:110-116]() |
| **Converge** | `/speckit.converge` | New Tasks (if needed) | Verify codebase against spec/plan [docs/quickstart.md:118-124]() |

**Sources:** [README.md:55-80](), [docs/quickstart.md:25-36](), [docs/installation.md:118-130](), [CHANGELOG.md:122-122]()

---

## System Architecture Overview

The following diagram maps natural language concepts to their code implementations and shows how the `specify` CLI bootstraps the environment for AI agents.

### System Components and Code Entities

```mermaid
graph TB
    subgraph CLI["specify_CLI_(src/specify_cli/)"]
        InitCmd["specify_init<br/>(init_project_function)"]
        IntegCmd["specify_integration<br/>(integration_subcommands)"]
        ExtMgr["ExtensionManager<br/>(extensions.py)"]
        WorkflowEng["WorkflowEngine<br/>(workflows/)"]
        Bundler["Bundler<br/>(bundler/)"]
    end
    
    subgraph AgentRegistry["INTEGRATION_REGISTRY_(src/specify_cli/integrations/)"]
        Base["IntegrationBase<br/>(base.py)"]
        Claude["ClaudeIntegration<br/>(claude/__init__.py)"]
        Copilot["CopilotIntegration<br/>(copilot/__init__.py)"]
        Zed["ZedIntegration<br/>(zed/__init__.py)"]
    end
    
    subgraph SlashCommands["Slash_Commands_(templates/commands/*.md)"]
        Constitution["speckit.constitution.md"]
        Specify["speckit.specify.md"]
        Plan["speckit.plan.md"]
        Tasks["speckit.tasks.md"]
        Implement["speckit.implement.md"]
        Converge["speckit.converge.md"]
    end
    
    subgraph Scripts["Shell_Scripts_(.specify/scripts/)"]
        CreateFeature["create-new-feature.sh/.ps1/.py"]
        CheckPrereq["check-prerequisites.sh/.ps1/.py"]
        UpdateContext["update-agent-context.sh/.ps1/.py"]
    end
    
    subgraph ProjectArtifacts["Project_Artifacts"]
        SpecFiles["specs/NNN-feature/spec.md"]
        PlanFiles["specs/NNN-feature/plan.md"]
        TaskFiles["specs/NNN-feature/tasks.md"]
        ConstitutionFile[".specify/memory/constitution.md"]
        Templates[".specify/templates/*.md"]
    end
    
    subgraph Catalogs["Catalogs_&_Ecosystem"]
        ExtCatalog["catalog.community.json"]
        BundleCatalog["bundles/catalog.community.json"]
    end
    
    InitCmd -->|"queries"| AgentRegistry
    InitCmd -->|"installs"| SlashCommands
    InitCmd -->|"installs"| Scripts
    InitCmd -->|"configures"| Templates
    
    AgentRegistry -->|"subclasses"| Base
    Base -->|"implements"| Claude
    Base -->|"implements"| Copilot
    Base -->|"implements"| Zed
    
    Claude -->|"hosts"| SlashCommands
    Copilot -->|"hosts"| SlashCommands
    
    Specify -->|"invokes"| CreateFeature
    Tasks -->|"invokes"| CheckPrereq
    Plan -->|"invokes"| UpdateContext
    
    CreateFeature -->|"initializes"| SpecFiles
    Plan -->|"writes"| PlanFiles
    Tasks -->|"writes"| TaskFiles
    Constitution -->|"writes"| ConstitutionFile
    
    ExtMgr -->|"reads"| ExtCatalog
    Bundler -->|"reads"| BundleCatalog
    WorkflowEng -->|"runs"| ProjectArtifacts
```

**Key Code Entities:**

| Component | Primary Implementation | Purpose |
|-----------|----------------------|---------|
| `specify` CLI | [src/specify_cli/__init__.py:91-97]() | Main entry point; handles CLI arguments and command routing via `typer`. |
| `INTEGRATION_REGISTRY` | [AGENTS.md:29-30]() | Single source of truth for agent metadata and capability mapping [AGENTS.md:47-48](). |
| `init_project()` | [src/specify_cli/__init__.py:601]() | Core logic for scaffolding projects and installing templates. |
| `WorkflowEngine` | [src/specify_cli/workflows/]() | Executes multi-step automation pipelines [CHANGELOG.md:135-135](). |
| `ExtensionManager` | [src/specify_cli/extensions.py]() | Manages modular extensions and hook execution. |
| `Bundler` | [src/specify_cli/bundler/]() | Composes extensions, presets, and workflows into role-oriented packages [CHANGELOG.md:95-95](). |
| Slash commands | [templates/commands/]() | Markdown/TOML templates defining AI agent capabilities [pyproject.toml:38-39](). |

**Sources:** [src/specify_cli/__init__.py:601](), [AGENTS.md:27-48](), [pyproject.toml:31-54](), [CHANGELOG.md:9-104]()

---

## Core Components

### 1. The `specify` CLI

The `specify` command-line tool, implemented in [src/specify_cli/__init__.py](), is the primary interface for developers to bootstrap their projects for SDD. It is built using the `typer` library [pyproject.toml:8-9]().

**Commands:**

| Command | Implementation | Purpose |
|---------|---------------|---------|
| `specify init` | [src/specify_cli/__init__.py:601]() | Bootstraps a project with templates, scripts, and agent config. |
| `specify integration` | [src/specify_cli/__init__.py:601]() | Manages agent integration lifecycle (install, switch, upgrade). |
| `specify workflow` | [src/specify_cli/workflows/]() | Runs and manages SDD automation pipelines [CHANGELOG.md:135-135](). |
| `specify extension` | [src/specify_cli/__init__.py:601]() | Subcommands for managing modular extensions. |
| `specify bundle` | [src/specify_cli/bundler/]() | Manages role-based component bundles [CHANGELOG.md:95-95](). |
| `specify self` | [src/specify_cli/_version.py:73-76]() | Handles CLI version checks and self-upgrades [docs/upgrade.md:24-40](). |

**Key Functions:**

- `init_project()` [src/specify_cli/__init__.py:601]() — Orchestrates directory creation and script installation.
- `_install_shared_infra()` [src/specify_cli/__init__.py:135-188]() — Installs core scripts and templates into the project.
- `generate_commands()` [src/specify_cli/__init__.py:601]() — Processes generic command templates into agent-specific formats.

**Sources:** [src/specify_cli/__init__.py:91-115](), [src/specify_cli/__init__.py:601](), [docs/upgrade.md:24-87](), [CHANGELOG.md:95-95]()

### 2. AI Agent Integration Architecture

Spec Kit supports 30+ AI agents by abstracting their directory conventions and command formats. Each agent is a self-contained subpackage under `src/specify_cli/integrations/` [AGENTS.md:29-30]().

**Base Classes for Integrations [AGENTS.md:79-85]():**

- `MarkdownIntegration`: For standard markdown commands (`.md`).
- `TomlIntegration`: For TOML-format commands (e.g., Gemini).
- `YamlIntegration`: For YAML recipe files.
- `SkillsIntegration`: For skill-based agents (e.g., Claude Code, Codex, Kimi).

**Agent Metadata Example (Markdown agent) [AGENTS.md:93-117]():**
- **Key**: `kilocode`
- **Folder**: `.kilo/`
- **Commands Subdir**: `commands`
- **Format**: `markdown`

**Sources:** [AGENTS.md:13-156](), [src/specify_cli/__init__.py:77-83](), [CHANGELOG.md:9-10]()

### 3. Slash Commands and Artifact Templates

Slash commands are the primary way users interact with Spec Kit through an AI agent's chat interface. These are defined as templates in [templates/commands/]() and processed during initialization into the agent's native format [src/specify_cli/__init__.py:601]().

**Core Workflow Commands:**

| Command File | Slash Command | Purpose |
|-------------|-------------|---------|
| [templates/commands/constitution.md]() | `/speckit.constitution` | Establishes project principles [docs/quickstart.md:54-60](). |
| [templates/commands/specify.md]() | `/speckit.specify` | Creates a new feature branch and spec file [docs/quickstart.md:62-68](). |
| [templates/commands/plan.md]() | `/speckit.plan` | Generates a technical implementation plan [docs/quickstart.md:78-84](). |
| [templates/commands/tasks.md]() | `/speckit.tasks` | Generates a dependency-ordered task list [docs/quickstart.md:94-100](). |
| [templates/commands/converge.md]() | `/speckit.converge` | Resolves implementation/spec drift [docs/quickstart.md:118-124](). |
| [templates/commands/implement.md]() | `/speckit.implement` | Executes implementation tasks [docs/quickstart.md:110-116](). |

**Sources:** [templates/commands/]() , [src/specify_cli/__init__.py:601](), [README.md:91-133](), [docs/quickstart.md:15-36]()

---

## Developer Workflow Sequence

The following diagram illustrates the interaction between the developer, the CLI, and the AI agent during a typical feature development cycle.

### Developer Journey Through Code Entities

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "specify_CLI<br/>(src/specify_cli)"
    participant Agent as "AI_Agent<br/>(e.g.,_Copilot)"
    participant Scripts as "Shell_Scripts<br/>(.specify/scripts)"
    participant FS as "Filesystem"
    
    Note over Dev,FS: 1. Setup
    Dev->>CLI: specify init . --integration copilot
    CLI->>FS: Create .specify/ and agent skills
    
    Note over Dev,FS: 2. Specification
    Dev->>Agent: /speckit.specify "Build a photo album"
    Agent->>Scripts: run create-new-feature.sh "photo-album"
    Scripts->>FS: create specs/001-photo-album/spec.md
    FS-->>Agent: Spec File Created
    
    Note over Dev,FS: 3. Planning & Tasks
    Dev->>Agent: /speckit.plan "Use SQLite"
    Agent->>FS: Write specs/001-photo-album/plan.md
    Dev->>Agent: /speckit.tasks
    Agent->>Scripts: run check-prerequisites.sh
    Scripts-->>Agent: Valid (spec.md and plan.md exist)
    Agent->>FS: Write specs/001-photo-album/tasks.md
    
    Note over Dev,FS: 4. Implementation
    Dev->>Agent: /speckit.implement
    Agent->>FS: Execute tasks from tasks.md
```

**Key Integration Points:**
- **CLI → FS**: `init_project()` populates the infrastructure [src/specify_cli/__init__.py:601]().
- **Agent → Scripts**: Slash commands execute shell scripts via agent tool-calling capabilities [templates/commands/]().
- **Scripts → FS**: Scripts handle directory management and feature tracking state in `.specify/feature.json` [docs/quickstart.md:13]().

**Sources:** [README.md:91-133](), [src/specify_cli/__init__.py:601](), [docs/quickstart.md:13-36]()

---

## Summary

Spec Kit provides a robust foundation for **Spec-Driven Development** by:
1. **Abstracting AI Agents**: Providing a unified `INTEGRATION_REGISTRY` for 30+ coding assistants [AGENTS.md:27-48]().
2. **Standardizing Workflows**: Defining a clear path from natural language intent to working code via slash commands [README.md:91-133]().
3. **Providing Cross-Platform Logic**: Offering a multi-variant script layer (Bash/PowerShell/Python) for core operations [src/specify_cli/__init__.py:145-150]().
4. **Enabling Customization**: Offering extension, preset, and bundle systems to adapt the workflow to specific project needs [src/specify_cli/__init__.py:601]().

For more information, see the following pages:
- **Getting Started**: Initial setup and your first project.
- **Spec-Driven Development**: Deep dive into the SDD methodology.
- **specify CLI Reference**: Detailed command documentation.
- **Slash Commands Reference**: Documentation of `/speckit.*` agent commands.
- **AI Agent Integration**: Details on configuration and agent context management.
- **Extension, Preset, and Bundle Systems**: Documentation on the modular ecosystem.

**Sources:** [README.md:1-47](), [src/specify_cli/__init__.py:14-27](), [AGENTS.md:3-11]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/overview.md](docs/community/overview.md)
- [docs/community/walkthroughs.md](docs/community/walkthroughs.md)
- [docs/guides/evolving-specs.md](docs/guides/evolving-specs.md)
- [docs/guides/existing-projects.md](docs/guides/existing-projects.md)
- [docs/install/air-gapped.md](docs/install/air-gapped.md)
- [docs/install/one-time.md](docs/install/one-time.md)
- [docs/install/pipx.md](docs/install/pipx.md)
- [docs/install/pypi.md](docs/install/pypi.md)
- [docs/installation.md](docs/installation.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/reference/bundles.md](docs/reference/bundles.md)
- [docs/toc.yml](docs/toc.yml)
- [docs/upgrade.md](docs/upgrade.md)

</details>



This page covers how to install the `specify` CLI, the system prerequisites it requires, and how to verify a working installation. Spec Kit is distributed through two official channels: the GitHub repository and the `specify-cli` package on PyPI [docs/installation.md:13-14]().

---

## Prerequisites

The `specify` CLI and the SDD workflow it sets up require the following tools on the host system.

| Prerequisite | Minimum version | Notes |
|---|---|---|
| Python | 3.11+ | Required for CLI execution [docs/installation.md:8-8]() |
| [uv](https://docs.astral.sh/uv/) | latest | Recommended for package management and `uv tool` [docs/installation.md:7-7]() |
| [pipx](https://pipx.pypa.io/) | latest | Alternative for persistent installation [docs/installation.md:7-7]() |
| Git | latest | Required for feature branch workflows (if git extension is enabled) [docs/installation.md:9-9]() |
| AI agent | varies | Supported coding assistants (Claude Code, Copilot, Gemini, etc.) [docs/installation.md:6-6]() |

Sources: [docs/installation.md:3-9]()

---

## Supported AI Agents

Spec Kit supports over 30 AI agent integrations [docs/installation.md:6-6](). During initialization, the CLI verifies the availability of these tools unless `--ignore-agent-tools` is passed [docs/installation.md:98-103]().

| Agent Category | Examples | Integration Logic |
|---|---|---|
| **CLI-based** | Claude Code, Gemini CLI, Codebuddy CLI | Requires binary availability on the `PATH` [docs/installation.md:6-6]() |
| **IDE/Skills-based** | GitHub Copilot, Windsurf, Zed, Pi | Uses specialized directory structures like `.claude/skills/` [docs/installation.md:131-136]() |

### Integration Architecture
The system manages these via an `INTEGRATION_REGISTRY`. Integrations are categorized by their output format (Markdown, TOML, or Skills) and handle specific lifecycle events via the `events.py` dispatcher.

**Diagram: Natural Language Agent to Code Entity Mapping**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ["Claude Code"]
        ["GitHub Copilot"]
        ["Zed"]
        ["Hermes"]
        ["Command Code"]
        ["Windsurf"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        REG["INTEGRATION_REGISTRY"]
        
        SKILLS["SkillsIntegration"]
        MD["MarkdownIntegration"]
        TOML["TomlIntegration"]

        CLAUDE_I["ClaudeIntegration"]
        COPILOT_I["CopilotIntegration"]
        ZED_I["ZedIntegration"]
        HERMES_I["HermesIntegration"]
        CC_I["CommandCodeIntegration"]
        WINDSURF_I["WindsurfIntegration"]

        SKILLS --> CLAUDE_I
        MD --> COPILOT_I
        MD --> ZED_I
        SKILLS --> HERMES_I
        SKILLS --> CC_I
        MD --> WINDSURF_I

        CLAUDE_I -.-> REG
        COPILOT_I -.-> REG
        ZED_I -.-> REG
        HERMES_I -.-> REG
        CC_I -.-> REG
        WINDSURF_I -.-> REG
    end

    ["Claude Code"] --> CLAUDE_I
    ["GitHub Copilot"] --> COPILOT_I
    ["Zed"] --> ZED_I
    ["Hermes"] --> HERMES_I
    ["Command Code"] --> CC_I
    ["Windsurf"] --> WINDSURF_I
```
Sources: [docs/installation.md:6-6](), [docs/installation.md:131-136]()

---

## Installation Methods

Spec Kit supports two primary install routes: **GitHub (Source)** and **PyPI** [docs/installation.md:16-19]().

### 1. Install from Source (Recommended)
This method allows you to pin to specific release tags from the GitHub repository.

**Using uv:**
```bash
# Replace vX.Y.Z with a release tag (e.g., v0.12.11)
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git@vX.Y.Z
```
Sources: [docs/installation.md:21-30]()

**Using pipx:**
```bash
pipx install git+https://github.com/github/spec-kit.git@vX.Y.Z
```
Sources: [docs/install/pipx.md:5-12]()

### 2. Install from PyPI
The `specify-cli` package is published to PyPI and can be installed using standard Python tooling [docs/install/pypi.md:1-3]().

```bash
# Using uv
uv tool install specify-cli

# Using pipx
pipx install specify-cli

# Using pip
pip install specify-cli
```
Sources: [docs/install/pypi.md:8-21]()

### 3. One-time Usage
Run `specify` without permanent installation using `uvx`. This downloads the tool into a temporary environment [docs/install/one-time.md:1-3]().
```bash
uvx --from git+https://github.com/github/spec-kit.git specify init <PROJECT_NAME>
```
Sources: [docs/install/one-time.md:8-23]()

---

## Air-Gapped / Enterprise Installation

For environments without internet access, you can build a portable wheel bundle and transfer it [docs/installation.md:139-141]().

**Diagram: Offline Installation Data Flow**

```mermaid
graph TD
    subgraph "ConnectedMachine"
        direction TB
        CLONE["git clone spec-kit"]
        BUILD["python -m build --wheel"]
        DL["pip download -d dist/ specify_cli-*.whl"]
        DIST["dist/ folder (WHL + Deps)"]
    end

    subgraph "Transfer"
        USB["USB / Portable Media"]
    end

    subgraph "AirGappedTarget"
        direction TB
        INST["pip install --no-index --find-links=./dist specify-cli"]
        CLI["specify CLI"]
        INIT["specify init (Local Assets)"]
    end

    CLONE --> BUILD
    BUILD --> DL
    DL --> DIST
    DIST --> USB
    USB --> INST
    INST --> CLI
    CLI --> INIT
```
Sources: [docs/installation.md:139-141](), [docs/install/air-gapped.md:1-38]()

---

## Verifying the Installation

After installation, run these commands to confirm availability and health.

```bash
# Confirm command availability and version
specify version

# Verify tool environment (Git, Agent tools, etc.)
specify check

# Check for updates (read-only)
specify self check
```
Sources: [docs/installation.md:106-116](), [docs/upgrade.md:76-86]()

---

## Script Type Selection

Spec Kit provides automation scripts in Bash (`.sh`), PowerShell (`.ps1`), and Python (`.py`) variants [docs/installation.md:80-82]().

| OS | Default Type | Path |
|---|---|---|
| **Windows** | `ps` | `.specify/scripts/powershell/` |
| **Linux/macOS** | `sh` | `.specify/scripts/bash/` |
| **Cross-platform** | `py` | `.specify/scripts/python/` |

You can force a specific type during initialization using the `--script` flag [docs/installation.md:91-96]().

Sources: [docs/installation.md:80-96](), [docs/installation.md:131-136]()

---

# Page: Initializing a Project

# Initializing a Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/walkthroughs.md](docs/community/walkthroughs.md)
- [docs/guides/evolving-specs.md](docs/guides/evolving-specs.md)
- [docs/guides/existing-projects.md](docs/guides/existing-projects.md)
- [docs/guides/monorepo.md](docs/guides/monorepo.md)
- [docs/install/pypi.md](docs/install/pypi.md)
- [docs/installation.md](docs/installation.md)
- [docs/local-development.md](docs/local-development.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/toc.yml](docs/toc.yml)
- [docs/upgrade.md](docs/upgrade.md)
- [src/specify_cli/_console.py](src/specify_cli/_console.py)
- [src/specify_cli/_project.py](src/specify_cli/_project.py)
- [src/specify_cli/bundler/lib/project.py](src/specify_cli/bundler/lib/project.py)
- [src/specify_cli/commands/init.py](src/specify_cli/commands/init.py)
- [src/specify_cli/integrations/_scaffold_commands.py](src/specify_cli/integrations/_scaffold_commands.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_bundler_security_paths.py](tests/integration/test_bundler_security_paths.py)
- [tests/integrations/test_cli.py](tests/integrations/test_cli.py)
- [tests/test_console_imports.py](tests/test_console_imports.py)
- [tests/test_live_transient_windows.py](tests/test_live_transient_windows.py)

</details>



This page covers the `specify init` command: its flags, interactive prompts, the files it installs, and the project layout produced. For installation of the `specify` CLI itself (prerequisites, `uv tool install`, `specify check`), see [2.1 Installation](). For a full flag-by-flag reference including edge cases, see [4.1 specify init]().

---

## Overview

`specify init` bootstraps a directory for Spec-Driven Development (SDD). It:

1.  Determines the target AI agent and script type (interactively or from flags) [src/specify_cli/commands/init.py:79-131]().
2.  Extracts bundled assets (templates, scripts, commands, and workflows) from the package wheel to the project directory [src/specify_cli/commands/init.py:138-168]().
3.  Sets up the appropriate **Integration** (using the `--integration` flag, which replaced the deprecated `--ai` flag) to connect the project to an AI coding assistant [src/specify_cli/commands/init.py:126-130](), [tests/integrations/test_cli.py:46-56]().
4.  Initializes project-wide infrastructure, including shared templates and the `.specify/memory/constitution.md` file [src/specify_cli/commands/init.py:33-70]().
5.  Scaffolds a managed `.specify/.gitignore` to ensure machine-local state is not committed [docs/quickstart.md:13]().
6.  Records the initialization state in `.specify/init-options.json` and `.specify/integration.json` [tests/integrations/test_cli.py:79-83]().

**Sources:** [src/specify_cli/commands/init.py:138-168](), [tests/integrations/test_cli.py:79-83](), [docs/quickstart.md:13]()

---

## Basic Usage

```bash
# Create a new project directory
specify init <project-name>

# Initialize in the current directory (Brownfield adoption)
specify init --here
# or equivalently
specify init .
```

When run without `--integration`, the CLI presents an interactive menu to select the agent if the session is interactive [src/specify_cli/commands/init.py:32-43](). In non-interactive sessions (e.g., CI or agent harnesses), it defaults to `copilot` (defined by `DEFAULT_INIT_INTEGRATION`) [src/specify_cli/commands/init.py:21-22](), [tests/integrations/test_cli.py:100-117]().

**Sources:** [src/specify_cli/commands/init.py:32-43](), [tests/integrations/test_cli.py:100-117](), [docs/quickstart.md:37-46]()

---

## Flags Reference

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--integration` | string | *(interactive)* | AI agent integration key (e.g. `claude`, `copilot`, `gemini`) [src/specify_cli/commands/init.py:126-130]() |
| `--script` | `sh`, `ps`, `py` | OS-detected | Script variant to install (`sh` for Bash, `ps` for PowerShell, `py` for Python) [src/specify_cli/commands/init.py:79-81]() |
| `--here` | flag | false | Initialize in current working directory [src/specify_cli/commands/init.py:87-91]() |
| `--force` | flag | false | Overwrite existing project files and skip confirmation [src/specify_cli/commands/init.py:92-96]() |
| `--no-git` | flag | false | Disable Git-specific features even if Git is present [docs/quickstart.md:13]() |
| `--branch-numbering` | string | `sequential` | Strategy for naming feature branches (sequential or timestamp) [docs/quickstart.md:13]() |
| `--preset` | string | None | Install a specific preset during initialization [src/specify_cli/commands/init.py:121-125]() |
| `--ignore-agent-tools` | flag | false | Skip CLI tool availability checks for the chosen agent [src/specify_cli/commands/init.py:82-86]() |
| `--non-interactive` | flag | false | Skip all pickers and confirmations, using defaults [src/specify_cli/commands/init.py:36-43]() |

**Sources:** [src/specify_cli/commands/init.py:74-136](), [tests/integrations/test_cli.py:125-159](), [docs/quickstart.md:5-13]()

---

## Selecting an AI Integration

### Interactive Selection
When `--integration` is omitted in an interactive terminal, the CLI uses `select_with_arrows` to render a selection menu [src/specify_cli/commands/init.py:138-145](). This function uses `readchar` to capture arrow keys and `rich.live` for the display [src/specify_cli/_console.py:150-194]().

### Non-Interactive Behavior
If `sys.stdin.isatty()` is false or `--non-interactive` is passed, the CLI skips the picker and applies the default integration [src/specify_cli/commands/init.py:32-43](). If a non-empty directory is targeted with `--here` in non-interactive mode, the command fails unless `--force` is provided [tests/integrations/test_cli.py:160-182]().

### Integration Architecture
Each integration maps to specific filesystem structures used by different AI assistants.

**Integration Key to Directory Mapping**

```mermaid
flowchart LR
    subgraph "INTEGRATION_REGISTRY (Code Entity Space)"
        A["CopilotIntegration"]
        B["ClaudeIntegration"]
        C["GeminiIntegration"]
        D["ZedIntegration"]
        E["CommandCodeIntegration"]
    end
    subgraph "Filesystem (Natural Language Space)"
        A --> A1[".github/skills/"]
        B --> B1[".claude/skills/"]
        C --> C1[".gemini/commands/"]
        D --> D1[".zed/settings.json"]
        E --> E1[".commandcode/skills/"]
    end
```

**Sources:** [src/specify_cli/commands/init.py:32-43](), [src/specify_cli/_console.py:150-194](), [tests/integrations/test_cli.py:72-75]()

---

## Script Type and Execution

Spec Kit provides automation scripts in three flavors [docs/quickstart.md:5-7]():
- `sh`: POSIX Shell (Default for Linux/macOS).
- `ps`: PowerShell (Default for Windows).
- `py`: Python (Cross-platform).

The CLI ensures that shell scripts are executable on POSIX systems by setting the execute bit during the initialization phase [docs/local-development.md:90-97]().

**Sources:** [docs/quickstart.md:5-7](), [docs/installation.md:80-96](), [docs/local-development.md:90-97]()

---

## Brownfield Adoption and Monorepos

### Adopting in Existing Projects (`--here --force`)
To add Spec Kit to a project that already contains code, use `specify init --here` [docs/quickstart.md:50-52](). If the directory is not empty, `typer.confirm` will ask for permission unless `--force` is used [src/specify_cli/commands/init.py:92-96](). This process:
- Preserves existing source code and Git history [docs/upgrade.md:104-113]().
- Merges settings into `.vscode/settings.json` if present.
- Creates `.specify/memory/constitution.md` only if it doesn't exist [src/specify_cli/commands/init.py:33-70]().

### Monorepo Support
Spec Kit supports monorepos by allowing initialization in subdirectories. The environment variable `SPECIFY_INIT_DIR` can be used to control the target directory for initialization logic in automated environments. The active feature context is tracked in `.specify/feature.json`, which can be overridden by `SPECIFY_FEATURE_DIRECTORY` [docs/quickstart.md:13]().

**Sources:** [src/specify_cli/commands/init.py:92-96](), [docs/quickstart.md:13](), [docs/upgrade.md:104-113]()

---

## Initialization Logic Flow

The following diagram illustrates the internal logic of the `init` command, showing how the `StepTracker` provides live feedback during the process [src/specify_cli/_console.py:44-127]().

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as "specify_cli.commands.init"
    participant ST as "StepTracker"
    participant FS as "Filesystem"

    U ->> CLI: "specify init project --integration copilot"
    CLI ->> ST: "add('infra', 'Install shared infrastructure')"
    CLI ->> ST: "start('infra')"
    CLI ->> FS: "Create .specify/ directory"
    CLI ->> FS: "Write .specify/integration.json"
    CLI ->> FS: "Write .specify/init-options.json"
    CLI ->> ST: "complete('infra')"
    
    CLI ->> ST: "add('integration', 'Install integration')"
    CLI ->> ST: "start('integration')"
    CLI ->> FS: "Install Copilot skills to .github/skills/"
    CLI ->> ST: "complete('integration')"
    
    CLI ->> U: "Print 'Next Steps' panel"
```

**Sources:** [src/specify_cli/commands/init.py:138-185](), [src/specify_cli/_console.py:44-127](), [tests/integrations/test_cli.py:79-83]()

---

## Project Directory Layout

A successfully initialized project follows this structure:

| Path | Purpose |
| :--- | :--- |
| `.specify/memory/constitution.md` | Project-wide principles and standards [docs/quickstart.md:54-57]() |
| `.specify/scripts/` | Automation scripts (bash/powershell/python) [docs/installation.md:131-136]() |
| `.specify/templates/` | Markdown templates for specs, plans, and tasks [docs/quickstart.md:141-142]() |
| `.<agent-folder>/` | Agent-specific skills or commands (e.g., `.claude/skills/`) [tests/integrations/test_cli.py:72-74]() |
| `.specify/integration.json` | Active integration metadata [tests/integrations/test_cli.py:79-80]() |
| `.specify/init-options.json` | Persisted CLI flags from initialization [tests/integrations/test_cli.py:82-83]() |
| `.specify/feature.json` | Tracks the currently active feature directory [docs/quickstart.md:13]() |
| `.specify/.gitignore` | Managed ignore rules for machine-local state [docs/quickstart.md:13]() |

**Sources:** [docs/quickstart.md:13-57](), [docs/installation.md:131-136](), [tests/integrations/test_cli.py:72-83]()

---

## Next Steps

After initialization, verify the setup and begin the SDD cycle:

1.  **Verify**: Run `specify version` to ensure the CLI is responsive [docs/installation.md:108-114]().
2.  **Check**: Run `specify check` to verify that required tools (like `uv` or `git`) are found [docs/upgrade.md:78-80]().
3.  **Constitution**: Use the `/speckit.constitution` slash command to set ground rules [docs/quickstart.md:54-57]().
4.  **Specify**: Use `/speckit.specify` to define your first feature [docs/quickstart.md:62-69]().

For detailed methodology, see [3. Spec-Driven Development]().

---

# Page: Spec-Driven Development

# Spec-Driven Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/community/friends.md](docs/community/friends.md)
- [docs/community/walkthroughs.md](docs/community/walkthroughs.md)
- [docs/concepts/complex-features.md](docs/concepts/complex-features.md)
- [docs/concepts/sdd.md](docs/concepts/sdd.md)
- [docs/concepts/spec-of-specs.md](docs/concepts/spec-of-specs.md)
- [docs/concepts/spec-persistence.md](docs/concepts/spec-persistence.md)
- [docs/docfx.json](docs/docfx.json)
- [docs/guides/evolving-specs.md](docs/guides/evolving-specs.md)
- [docs/guides/existing-projects.md](docs/guides/existing-projects.md)
- [docs/history.md](docs/history.md)
- [docs/images/spec-kit-logo.webp](docs/images/spec-kit-logo.webp)
- [docs/index.md](docs/index.md)
- [docs/install/pypi.md](docs/install/pypi.md)
- [docs/installation.md](docs/installation.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/template/public/main.css](docs/template/public/main.css)
- [docs/toc.yml](docs/toc.yml)
- [docs/upgrade.md](docs/upgrade.md)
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



This page explains the Spec-Driven Development (SDD) methodology implemented by Spec Kit. It covers the philosophy of executable specifications, the structured workflow phases (constitution → specify → plan → tasks → implement), and the technical implementation via commands, scripts, and templates.

## The Core Philosophy: Power Inversion

Traditional software development treats code as the primary source of truth. Specifications (PRDs, design docs) are often discarded or become outdated as the "real work" of coding progresses. SDD inverts this relationship: **specifications don't serve code; code serves specifications** [[spec-driven.md:5-7]]().

Key tenets of this inversion include:
*   **Specifications as Executable Assets**: Specifications and implementation plans are precise enough to generate working code via AI agents [[spec-driven.md:9-11]]().
*   **Intent-Driven Development**: The development team focuses on expressing the **what** and **why** (intent) in natural language, rather than just the tech stack [[spec-driven.md:13-13]]().
*   **The Single Source of Truth**: Maintaining software means evolving the `spec.md` and `plan.md`. Debugging involves fixing the specification or the implementation plan that generated the incorrect code [[spec-driven.md:15-15]]().

**Sources:** [[spec-driven.md:5-17]]()

---

## The SDD Workflow Phases

The workflow is a structured pipeline that transforms a vague idea into a verified implementation through a series of artifacts. Spec Kit provides a built-in workflow system to orchestrate these steps [[docs/toc.yml:38-41]]().

### 1. Constitution Phase (`/speckit.constitution`)
Before any features are built, the project establishes its governing principles. This creates a `constitution.md` file (typically in `.specify/memory/`) that acts as a permanent context for the AI agent [[docs/quickstart.md:54-56]]().
*   **Logic**: The command establishes project-specific values, such as architecture style and security requirements [[docs/quickstart.md:59-60]]().
*   **Persistence**: The constitution is written to `.specify/memory/constitution.md` [[templates/commands/constitution.md:77-78]]() and is read by all downstream commands to ensure compliance [[templates/commands/plan.md:64-64]]().

### 2. Specification Phase (`/speckit.specify`)
The user provides a natural language description. The agent creates a new feature directory and initializes a `spec.md` file [[templates/commands/specify.md:80-98]]().
*   **Directory Scaffolding**: Spec Kit tracks the active feature via `.specify/feature.json` [[templates/commands/specify.md:99-105]]().
*   **Resolution**: The `spec-template` is resolved through the resolution stack (overrides → presets → extensions → core) [[templates/commands/specify.md:96-97]]().
*   **Refinement**: Users use `/speckit.clarify` to detect ambiguity using a structured taxonomy (Functional, Domain, UX, Non-Functional) and fold answers back into the spec [[templates/commands/clarify.md:58-97]]().

### 3. Planning Phase (`/speckit.plan`)
The agent maps requirements to a specific tech stack. It generates a `plan.md` using the resolved `plan-template.md` [[templates/commands/plan.md:2-15]]().
*   **Phased Research (Phase 0)**: The agent identifies unknowns and documents technical context in `research.md` [[templates/commands/plan.md:114-135]]().
*   **Design Artifacts (Phase 1)**: It defines the `data-model.md`, interface `contracts/`, and a `quickstart.md` validation guide [[templates/commands/plan.md:137-158]]().
*   **Constitution Check**: A mandatory gate that evaluates the design against the principles in `constitution.md` [[templates/commands/plan.md:68-69]]().

### 4. Task Generation Phase (`/speckit.tasks`)
The agent breaks the plan into actionable, dependency-ordered tasks in `tasks.md` [[templates/commands/tasks.md:2-15]]().
*   **Dependency Ordering**: Tasks are organized into phases: Setup, Foundational, and one phase per User Story in priority order [[templates/commands/tasks.md:84-86]]().
*   **Verification**: Each phase must include independent test criteria to ensure the story is testable in isolation [[templates/commands/tasks.md:87-87]]().

### 5. Implementation Phase (`/speckit.implement`)
The agent executes the tasks in `tasks.md` in dependency order [[templates/commands/implement.md:2-7]]().
*   **Gatekeeping**: Before implementation, it reads the `checklists/` directory. If any checklist (like `requirements.md` or `ux.md`) has unchecked items, it stops and prompts the user [[templates/commands/implement.md:56-85]]().
*   **Verification**: The process concludes with `/speckit.converge`, which checks the codebase against the artifacts and appends missing tasks if gaps are found [[docs/quickstart.md:118-125]]().

**Sources:** [[docs/quickstart.md:15-125]](), [[templates/commands/specify.md:1-115]](), [[templates/commands/plan.md:1-158]](), [[templates/commands/tasks.md:1-141]](), [[templates/commands/implement.md:1-133]]()

---

## Technical Architecture: Data Flow

The following diagram illustrates how Spec Kit bridges "Natural Language Space" (User Intent) to "Code Entity Space" (Files and Scripts).

**Artifact Pipeline and Code Entity Mapping**
```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        Intent["User Feature Description"]
        ConstInput["Project Principles"]
    end

    subgraph Logic_Layer ["Logic Layer (Scripts & CLI)"]
        SpecifyCLI["specify CLI"]
        UpdateContext["update-agent-context script"]
        CheckPrereq["check-prerequisites script"]
    end

    subgraph Code_Entity_Space ["Code Entity Space (Artifacts)"]
        ConstFile[".specify/memory/constitution.md"]
        FeatureJSON[".specify/feature.json"]
        SpecFile["specs/NNN-name/spec.md"]
        PlanFile["specs/NNN-name/plan.md"]
        TasksFile["specs/NNN-name/tasks.md"]
        AgentFile["CLAUDE.md / GEMINI.md / .windsurf/..."]
        SourceCode["/src/**/*"]
    end

    Intent -->|"/speckit.specify"| SpecFile
    ConstInput -->|"/speckit.constitution"| ConstFile
    
    SpecFile -->|"/speckit.plan"| PlanFile
    PlanFile -->|Update Context| UpdateContext
    
    UpdateContext -->|Syncs Path| AgentFile
    FeatureJSON -.->|Reference| SpecFile
    
    PlanFile -->|"/speckit.tasks"| TasksFile
    
    TasksFile -->|"/speckit.implement"| CheckPrereq
    CheckPrereq -->|Verifies Tasks| SourceCode
    
    SpecifyCLI -->|Orchestrates| Logic_Layer
```
**Sources:** [[docs/quickstart.md:13-15]](), [[docs/quickstart.md:51-121]](), [[CONTRIBUTING.md:77-82]](), [[templates/commands/specify.md:99-105]]()

---

## Spec Persistence Models

Spec Kit supports different ways of evolving specifications over time [[docs/toc.yml:60-61]]():

*   **Flow-Forward**: Artifacts are generated sequentially. Changes to the spec require re-running planning and task generation to propagate changes.
*   **Flow-Back**: As implementation details emerge, the agent updates the `plan.md` or `spec.md` to reflect the reality of the code [[spec-driven.md:15-17]]().
*   **Living Spec**: The specification remains the primary source of truth for the lifetime of the feature. The `/speckit.converge` command ensures the code and spec stay in sync [[docs/quickstart.md:118-120]]().

**Sources:** [[docs/quickstart.md:118-125]](), [[spec-driven.md:15-17]]()

---

## Handling Complexity: Spec-of-Specs

For large features, Spec Kit encourages decomposition via the **Spec-of-Specs** model [[docs/toc.yml:62-65]]().
*   **Decomposition**: A high-level feature is broken into sub-features, each with its own directory under `specs/` [[templates/commands/specify.md:80-93]]().
*   **Phased Implementation**: Implementation can be scoped to specific user stories or sub-phases to maintain manageable context windows for AI agents [[templates/commands/implement.md:112-113]]().

**Sources:** [[templates/commands/specify.md:80-93]](), [[templates/commands/implement.md:112-113]]()

---

## Implementation Detail: Task Execution

The `/speckit.tasks` command uses `check-prerequisites` scripts to gather context about the current feature directory and available documentation.

**Task Parsing and Implementation Flow**
```mermaid
flowchart LR
    subgraph Input_Processing ["Input Processing"]
        Prereq["check-prerequisites script"]
        ReadPlan["Read plan.md\n(Extracts Tech Stack)"]
    end

    subgraph Task_Generation ["Task Generation"]
        direction TB
        Tmpl["tasks-template.md"]
        Rules["Task Rules:\n1. Group by Story\n2. Priority Order\n3. File Paths"]
    end

    subgraph Implementation_Loop ["Implementation Loop"]
        Parse["Parse tasks.md"]
        Gate["Check checklist/ state"]
        Code["Write Code"]
        Update["Mark [x] in tasks.md"]
    end

    Prereq --> ReadPlan
    ReadPlan --> Tmpl
    Tmpl --> Rules
    Rules -->|Generates| TasksFile["tasks.md"]
    TasksFile --> Parse
    Parse --> Gate
    Gate --> Code
    Code --> Update
    Update --> Parse
```
**Sources:** [[templates/commands/tasks.md:12-15]](), [[templates/commands/tasks.md:62-93]](), [[templates/commands/implement.md:56-85]]()

### The Task Format
Tasks generated into `tasks.md` serve as the execution plan. They must follow a strict checklist format including:
*   **Checkbox and ID**: For tracking progress.
*   **Labels**: Such as `[P]` for parallelizable tasks.
*   **File Paths**: Explicit paths for every implementation task to minimize agent navigation errors [[templates/commands/tasks.md:89-92]]().

**Sources:** [[templates/commands/tasks.md:82-93]](), [[templates/commands/implement.md:91-98]]()

---

# Page: specify CLI Reference

# specify CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/reference/core.md](docs/reference/core.md)
- [pyproject.toml](pyproject.toml)
- [src/specify_cli/__init__.py](src/specify_cli/__init__.py)
- [src/specify_cli/_utils.py](src/specify_cli/_utils.py)
- [tests/test_check_tool.py](tests/test_check_tool.py)
- [tests/test_cli_version.py](tests/test_cli_version.py)
- [tests/test_merge.py](tests/test_merge.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The `specify` CLI manages the full lifecycle of Spec-Driven Development — from project initialization to workflow automation. This page documents the architecture and shared internals of the CLI: the command structure, the `BannerGroup` display, the integration registry, and the `StepTracker` progress renderer.

For command-specific details, see the child pages:
- [specify init](#4.1) — Detailed documentation of `specify init` command, covering all options like `--integration` (replacing deprecated `--ai`), `--script`, `--here`, `--force`, `--no-git`, `--branch-numbering`, `--preset`, etc.
- [specify check and specify version](#4.2) — Document the `check` command for verifying tool installation and `version` command for displaying release information.
- [specify preset](#4.3) — Document preset management commands: `preset list`, `add`, `remove`, `search`, `resolve`, `info`, and `catalog` subcommands.
- [specify extension](#4.4) — Document extension management commands: `extension list`, `add`, `remove`, `search`, `info`, `update`, `enable`, `disable`, and `catalog` subcommands.
- [specify integration](#4.5) — Document the specify integration command group: `integration list`, `install`, `uninstall`, `switch`, `upgrade`, and `catalog` subcommands. Explain the integration lifecycle management system and how it differs from the `--ai` flag.
- [specify workflow](#4.6) — Document the specify workflow command group: `workflow run`, `resume`, `status`, `list`, `add`, `remove`, `search`, `info`, and `catalog` subcommands. Explain workflow inputs, state management, and the catalog system.
- [specify bundle](#4.7) — Document the specify bundle command group: `bundle search`, `info`, `install`, `update`, `remove`, `validate`, `build`, and `catalog` subcommands. Explain the bundle lifecycle, `bundle.yml` manifest format, component resolution, conflict detection, and the catalog stack.
- [Authentication Configuration](#4.8) — Document the opt-in authentication system for HTTP requests to catalog sources, extension downloads, and release checks. Cover `~/.specify/auth.json` configuration, supported providers (GitHub, Azure DevOps), auth schemes (bearer, basic-pat, azure-cli, azure-ad), and the `AUTH_REGISTRY` architecture.

---

## Entry Point and Dependencies

The CLI is distributed as the `specify-cli` Python package. The entry point is defined in `pyproject.toml` and points to the `main` function in the `specify_cli` package:

```toml
[project.scripts]
specify = "specify_cli:main"
```
Sources: [pyproject.toml:19-20]()

The CLI logic is implemented across several modules, with `src/specify_cli/__init__.py` serving as the primary command definition site. Key runtime dependencies include:

| Package | Role |
|---|---|
| `typer` | CLI framework and argument parsing [pyproject.toml:8]() |
| `rich` | Styled terminal output, panels, and tree rendering [pyproject.toml:10]() |
| `readchar` | Cross-platform single-keypress input for interactive menus [pyproject.toml:12]() |
| `pyyaml` | Parsing extension/preset/workflow manifests and command frontmatter [pyproject.toml:13]() |
| `platformdirs` | Managing platform-specific configuration and data paths [pyproject.toml:11]() |
| `json5` | Parsing and merging configuration files with comments [pyproject.toml:16]() |
| `packaging` | Version comparison for CLI and integration updates [pyproject.toml:14]() |

Sources: [pyproject.toml:7-17](), [src/specify_cli/__init__.py:4-12]()

---

## CLI Architecture

The `specify` CLI uses a hierarchical command structure powered by `typer`. The main `app` uses a custom `BannerGroup` to handle the visual identity of the tool, ensuring the `BANNER` and `TAGLINE` are displayed when no subcommand is provided.

**CLI architecture of `specify`**

```mermaid
graph TD
    entrypoint["specify_cli:main"]
    app["app\n(typer.Typer, cls=BannerGroup)"]
    BannerGroup["BannerGroup\n(TyperGroup)"]
    init_cmd["@app.command: init"]
    check_cmd["@app.command: check"]
    version_cmd["@app.command: version"]
    extension_app["extension_app\n(specify_cli.commands.extension)"]
    preset_app["preset_app\n(specify_cli.commands.preset)"]
    integration_app["integration_app\n(specify_cli.commands.integration)"]
    workflow_app["workflow_app\n(specify_cli.commands.workflow)"]
    bundle_app["bundle_app\n(specify_cli.commands.bundle)"]

    entrypoint --> app
    app --> BannerGroup
    app --> init_cmd
    app --> check_cmd
    app --> version_cmd
    app --> extension_app
    app --> preset_app
    app --> integration_app
    app --> workflow_app
    app --> bundle_app
    BannerGroup --> show_banner["show_banner()"]
```
Sources: [src/specify_cli/__init__.py:91-97](), [src/specify_cli/__init__.py:104-114](), [CHANGELOG.md:30-30]()

---

## Integration Registry

The CLI maintains a registry of supported AI agents. The `INTEGRATION_REGISTRY` is the single source of truth for agent metadata, mapping unique keys to `IntegrationBase` instances.

**Agent-to-Code Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User selects --integration commandcode"]
    end

    subgraph "Code Entity Space"
        Registry["INTEGRATION_REGISTRY\n(src/specify_cli/integrations/__init__.py)"]
        Base["CommandCodeIntegration\n(src/specify_cli/integrations/commandcode/__init__.py)"]
        Config["IntegrationBase.config\n(src/specify_cli/integrations/base.py)"]
    end

    User --> Registry
    Registry --> Base
    Base --> Config
```
Sources: [AGENTS.md:13-33](), [CHANGELOG.md:135-135]()

### Supported Agents and Formats

Each agent is a self-contained subpackage under `src/specify_cli/integrations/`. The registry determines the command format and directory structure. For example, `MarkdownIntegration` provides standard `.md` commands, while `SkillsIntegration` creates directory-based skills.

| Agent Key | Name | Folder | Format | CLI Required |
|---|---|---|---|---|
| `claude` | Claude Code | `.claude/` | Skills | Yes |
| `copilot` | GitHub Copilot | `.github/` | Markdown | No |
| `gemini` | Gemini CLI | `.gemini/` | TOML | Yes |
| `commandcode`| Command Code | `.commandcode/`| Skills | Yes |
| `zed` | Zed | `.zed/` | Markdown | No |
| `hermes` | Hermes Agent | `.hermes/` | Skills | Yes |
| `mistral-vibe`| Mistral Vibe | `.mistral/` | Markdown | No |

Sources: [AGENTS.md:32-47](), [AGENTS.md:77-147](), [CHANGELOG.md:102-102](), [CHANGELOG.md:135-135]()

---

## StepTracker and UI Components

To provide a high-quality terminal experience, the CLI uses a `StepTracker` class to render a live, hierarchical status tree during initialization and workflow execution.

**StepTracker Integration**

```mermaid
sequenceDiagram
    participant CLI as "specify CLI Command"
    participant ST as "StepTracker Instance"
    participant Live as "rich.live.Live"
    
    CLI->>ST: add("constitution", "Constitution setup")
    ST->>Live: render() Tree
    Note right of Live: ○ Constitution setup (pending)
    CLI->>ST: complete("constitution", "available")
    ST->>Live: render() Tree
    Note right of Live: ● Constitution setup (available)
```
Sources: [src/specify_cli/_console.py:47-47](), [src/specify_cli/__init__.py:135-144]()

---

## Asset Management (Core Pack)

Core templates, scripts, and workflows are bundled directly into the Python wheel to support air-gapped environments. This is configured via `force-include` in the build system.

**Asset Bundling Configuration**
```toml
[tool.hatch.build.targets.wheel.force-include]
"templates/spec-template.md" = "specify_cli/core_pack/templates/spec-template.md"
"scripts/bash" = "specify_cli/core_pack/scripts/bash"
"workflows/speckit" = "specify_cli/core_pack/workflows/speckit"
"presets/lean" = "specify_cli/core_pack/presets/lean"
"extensions/git" = "specify_cli/core_pack/extensions/git"
```
Sources: [pyproject.toml:29-54]()

---

## Command Summary

| Command | Description | Child Page |
|---|---|---|
| `specify init` | Initialize a new SDD project with integrations and presets. | [specify init](#4.1) |
| `specify check` | Verify system prerequisites (Agent CLIs). | [specify check and specify version](#4.2) |
| `specify version` | Display version and release information. | [specify check and specify version](#4.2) |
| `specify integration` | Manage AI agent integration lifecycles (install, switch). | [specify integration](#4.5) |
| `specify workflow` | Run and manage automated SDD pipelines. | [specify workflow](#4.6) |
| `specify extension` | Manage modular workflow extensions and catalogs. | [specify extension](#4.4) |
| `specify preset` | Manage template and script customization layers. | [specify preset](#4.3) |
| `specify bundle` | Manage versioned component bundles. | [specify bundle](#4.7) |

Sources: [src/specify_cli/__init__.py:91-97](), [docs/reference/core.md:1-97](), [CHANGELOG.md:30-31]()

---

# Page: specify init

# specify init

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/local-development.md](docs/local-development.md)
- [src/specify_cli/_console.py](src/specify_cli/_console.py)
- [src/specify_cli/commands/init.py](src/specify_cli/commands/init.py)
- [src/specify_cli/integrations/manifest.py](src/specify_cli/integrations/manifest.py)
- [src/specify_cli/shared_infra.py](src/specify_cli/shared_infra.py)
- [tests/integrations/test_cli.py](tests/integrations/test_cli.py)
- [tests/integrations/test_manifest.py](tests/integrations/test_manifest.py)
- [tests/test_console_imports.py](tests/test_console_imports.py)
- [tests/test_live_transient_windows.py](tests/test_live_transient_windows.py)

</details>



## Purpose and Scope

The `specify init` command is the primary entry point for bootstrapping a new Spec Kit project. It scaffolds the directory structure, installs templates and scripts, and configures AI agent integrations required for Spec-Driven Development (SDD). [src/specify_cli/commands/init.py:1-10]().

As of v1.0.0, `specify init` manages the project lifecycle through bundled assets (enabling air-gapped support), hash-tracked manifests, and a modular integration system supporting over 30 AI coding assistants. [src/specify_cli/commands/init.py:101-118](), [src/specify_cli/integrations/manifest.py:1-7](). The command is designed to be idempotent, allowing users to re-run it to refresh infrastructure, apply new presets, or switch integrations. [src/specify_cli/shared_infra.py:111-134]().

## Command Syntax

```bash
specify init [PROJECT_NAME] [OPTIONS]
```

**Arguments:**
- `PROJECT_NAME`: Name for the new project directory. Use `.` or the `--here` flag to initialize in the current directory. [src/specify_cli/commands/init.py:280-285]()

**Key Options:**

| Option | Type | Description |
|--------|------|-------------|
| `--integration` | String | AI agent integration to use (e.g., `copilot`, `claude`, `windsurf`). Replaces deprecated `--ai`. [src/specify_cli/commands/init.py:321-325](), [tests/integrations/test_cli.py:46-56]() |
| `--script` | String | Force script runtime: `sh` (POSIX/Bash), `ps` (PowerShell), or `py` (Python). [src/specify_cli/commands/init.py:286-290](), [src/specify_cli/_agent_config.py:20-20]() |
| `--here` | Flag | Initialize in the current directory instead of creating a new one. [src/specify_cli/commands/init.py:295-299]() |
| `--force` | Flag | Skip confirmation when using `--here` on a non-empty directory; forces overwrite of unmodified managed files. [src/specify_cli/commands/init.py:300-304](), [tests/integrations/test_cli.py:160-165]() |
| `--preset` | String | Install a configuration preset (e.g., `lean`) during initialization. [src/specify_cli/commands/init.py:341-345]() |
| `--extension` | String | Opt-in to specific extensions (e.g., `git`, `assess`) at init time. [src/specify_cli/commands/init.py:346-350]() |
| `--no-git` | Flag | Disable automatic Git repository detection/initialization. [src/specify_cli/commands/init.py:356-360]() |
| `--branch-numbering` | String | Configure how feature branches are numbered (e.g., `sequential`). [src/specify_cli/commands/init.py:351-355]() |
| `--ignore-agent-tools` | Flag | Skip system checks for agent CLI binaries (e.g., checking if `gh` is in PATH). [src/specify_cli/commands/init.py:291-294]() |
| `--non-interactive` | Flag | Suppress all interactive pickers and confirmations, applying defaults. [src/specify_cli/commands/init.py:305-309](), [tests/integrations/test_cli.py:125-131]() |

**Sources:** [src/specify_cli/commands/init.py:270-365](), [src/specify_cli/_agent_config.py:18-22](), [tests/integrations/test_cli.py:46-100]()

## Implementation and Data Flow

The `init` command orchestrates several subsystems to ensure a consistent project state. It uses a `StepTracker` to provide visual feedback during execution. [src/specify_cli/_console.py:44-53](), [src/specify_cli/commands/init.py:28-30]().

### Initialization Workflow Diagram

```mermaid
graph TB
    Start["specify init [PROJECT_NAME]"]
    Banner["Show Banner<br/>show_banner()"]
    CheckPath["Validate Path<br/>_ensure_safe_shared_directory()"]
    SelectIntegration["Resolve Integration<br/>resolve_default_init_integration()"]
    
    subgraph "Infrastructure Setup"
        InstallShared["_install_shared_infra_impl()<br/>Deploy scripts & templates"]
        SetExec["ensure_executable_scripts()<br/>chmod +x for .sh files"]
        GitIgnore["Scaffold .specify/.gitignore<br/>SPECIFY_GITIGNORE_CONTENT"]
    end
    
    subgraph "Agent Integration"
        AgentSetup["IntegrationBase.setup()<br/>Create agent folders/files"]
        ManifestWrite["IntegrationManifest.save()<br/>Record file hashes"]
        UpdateCtx["update-agent-context script<br/>Sync project metadata"]
    end
    
    subgraph "Customization"
        ApplyPreset["_install_preset_during_init()<br/>If --preset provided"]
        ApplyExt["_install_extension_during_init()<br/>If --extension provided"]
    end

    Start --> Banner
    Banner --> CheckPath
    CheckPath --> SelectIntegration
    SelectIntegration --> InstallShared
    InstallShared --> SetExec
    SetExec --> GitIgnore
    GitIgnore --> AgentSetup
    AgentSetup --> ManifestWrite
    ManifestWrite --> UpdateCtx
    UpdateCtx --> ApplyPreset
    ApplyPreset --> ApplyExt
```

**Sources:** [src/specify_cli/commands/init.py:400-600](), [src/specify_cli/shared_infra.py:179-187](), [src/specify_cli/integrations/manifest.py:104-132](), [src/specify_cli/_console.py:27-37]()

### Natural Language to Code Entity Mapping

This diagram maps user-facing CLI concepts to the underlying Python implementation architecture.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserInt["'--integration copilot'"]
        UserScript["'--script sh'"]
        UserPreset["'--preset lean'"]
        UserExt["'--extension git'"]
    end

    subgraph "Code Entity Space"
        Registry["AGENT_CONFIG<br/>(_agent_config.py)"]
        Manifest["IntegrationManifest<br/>(integrations/manifest.py)"]
        InfraFunc["_install_shared_infra_impl()<br/>(shared_infra.py)"]
        ExtFunc["_install_extension_during_init()<br/>(commands/init.py)"]
        AssetLoc["_locate_bundled_preset()<br/>(_assets.py)"]
    end

    UserInt --> Registry
    Registry --> Manifest
    UserScript --> InfraFunc
    UserPreset --> AssetLoc
    UserExt --> ExtFunc
```

**Sources:** [src/specify_cli/_agent_config.py:18-22](), [src/specify_cli/integrations/manifest.py:104-112](), [src/specify_cli/shared_infra.py:1-12](), [src/specify_cli/commands/init.py:101-110](), [src/specify_cli/_assets.py:23-27]()

## Key Implementation Details

### 1. Shared Infrastructure & Manifests
Core SDD files (scripts and templates) are deployed and tracked via `IntegrationManifest`. This system records SHA-256 hashes of every file created. [src/specify_cli/integrations/manifest.py:20-26](), [src/specify_cli/shared_infra.py:111-134]().
- **Integrity Checks**: The CLI verifies downloaded archives against catalog-declared SHA-256 digests before installation. [src/specify_cli/shared_infra.py:42-66]().
- **Safe Overwrites**: The manifest system prevents overwriting user-modified files during a refresh unless `--force` is used. It detects modifications by comparing current file hashes against the recorded manifest values. [src/specify_cli/integrations/manifest.py:208-225]().

### 2. Script Runtimes
The CLI supports three script runtimes: Bash (`sh`), PowerShell (`ps`), and Python (`py`). [src/specify_cli/_agent_config.py:20-20]().
- **Default Selection**: In interactive mode, the user is prompted. In non-interactive mode, the CLI defaults based on the host OS. [src/specify_cli/commands/init.py:32-43](), [docs/local-development.md:5-5]().
- **Permissions**: On POSIX systems, `.sh` scripts are automatically marked as executable (`chmod +x`). [docs/local-development.md:90-98]().

### 3. Integration Setup
Each integration (e.g., Copilot, Claude) defines its own directory structure and required files. [tests/integrations/test_cli.py:57-75]().
- **Copilot**: Creates `.github/skills/speckit-plan/SKILL.md`. [tests/integrations/test_cli.py:72-74]().
- **State Persistence**: The active integration and its options are persisted in `.specify/integration.json` and `.specify/init-options.json`. [tests/integrations/test_cli.py:79-84]().

### 4. Interactive vs. Non-Interactive
The CLI uses `select_with_arrows` for interactive prompts. [src/specify_cli/_console.py:150-170]().
- **TTY Detection**: If `stdin` is not a TTY (e.g., in a CI environment or agent harness), the CLI fails fast instead of hanging, unless `--non-interactive` is provided to use defaults. [src/specify_cli/_console.py:174-186](), [tests/test_console_imports.py:47-66]().
- **Windows Compatibility**: On Windows, `rich.live` is configured with `transient=False` to avoid cursor restoration hangs in legacy consoles. [tests/test_live_transient_windows.py:1-10]().

**Sources:** [src/specify_cli/commands/init.py:32-185](), [src/specify_cli/integrations/manifest.py:1-103](), [src/specify_cli/shared_infra.py:19-33](), [src/specify_cli/_console.py:130-150](), [tests/integrations/test_cli.py:100-124]()

## Step Tracking and Console Output

The `StepTracker` class provides a hierarchical view of the initialization progress, using symbols to denote status (pending, running, done, error). [src/specify_cli/_console.py:44-127]().

| Symbol | Status | Description |
|--------|--------|-------------|
| `○` (dim) | `pending` | Step is queued. |
| `○` (cyan) | `running` | Step is currently executing. |
| `●` (green) | `done` | Step completed successfully. |
| `●` (red) | `error` | Step failed. |
| `○` (yellow) | `skipped` | Step was skipped (e.g., already installed). |

**Sources:** [src/specify_cli/_console.py:99-112](), [src/specify_cli/commands/init.py:101-185]()

---

# Page: specify check and specify version

# specify check and specify version

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/core.md](docs/reference/core.md)
- [src/specify_cli/_utils.py](src/specify_cli/_utils.py)
- [src/specify_cli/_version.py](src/specify_cli/_version.py)
- [tests/http_helpers.py](tests/http_helpers.py)
- [tests/self_upgrade_helpers.py](tests/self_upgrade_helpers.py)
- [tests/test_check_tool.py](tests/test_check_tool.py)
- [tests/test_cli_version.py](tests/test_cli_version.py)
- [tests/test_merge.py](tests/test_merge.py)
- [tests/test_self_upgrade_detection.py](tests/test_self_upgrade_detection.py)
- [tests/test_self_upgrade_execution.py](tests/test_self_upgrade_execution.py)
- [tests/test_self_upgrade_verification.py](tests/test_self_upgrade_verification.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents the `specify check` and `specify version` commands—the diagnostic and informational pillars of the `specify` CLI. `specify check` validates the local environment (Git, AI agent CLIs) using the `StepTracker` display system. `specify version` reports the installed CLI version, machine-readable feature flags, and platform architecture.

---

## specify check

`specify check` verifies that the tools required for Spec-Driven Development are present and functional on the current machine. It runs a sequence of validation steps and renders each step's result using the `StepTracker` component. [docs/reference/core.md:67-70](), [src/specify_cli/_utils.py:110-116]()

### What Is Checked

| Category | Details |
|---|---|
| **Git** | Verifies `git` is available on `PATH` via `shutil.which`. [src/specify_cli/_utils.py:141-141]() |
| **AI agent CLIs** | Checks for CLI-based AI coding agents registered in the integration registry. IDE-based agents are skipped. [docs/reference/core.md:70-70](), [src/specify_cli/_utils.py:127-139]() |

The CLI performs these checks to ensure that the environment is ready for SDD workflows. After the checks complete, it provides a tip to run `specify self check` for CLI version verification. [tests/test_check_tool.py:127-136]()

### Special-Case Tool Detection

Certain agents have non-standard detection logic implemented in `src/specify_cli/_utils.py` to handle diverse installation methods:

**Claude Code** — The Claude CLI can be installed in multiple locations that might not be on the system `PATH`. The check logic explicitly looks for the `migrate-installer` path and the `npm-local` path:

```python
CLAUDE_LOCAL_PATH = Path.home() / ".claude" / "local" / "claude"
CLAUDE_NPM_LOCAL_PATH = Path.home() / ".claude" / "local" / "node_modules" / ".bin" / "claude"
```
[src/specify_cli/_utils.py:17-18]()

**Kiro CLI** — Uses an alias mapping to accommodate naming variations, checking for both `kiro-cli` and `kiro`. [src/specify_cli/_utils.py:134-137]()

**Rovodev** — Resolves through the shared `acli` executable, as Rovodev is often associated with the Atlassian CLI (`acli`). [src/specify_cli/_utils.py:138-139]()

### check_tool() Function

The `check_tool()` function performs the following:

1. Applies special-case logic for `claude` (checking `CLAUDE_LOCAL_PATH` and `CLAUDE_NPM_LOCAL_PATH`). [src/specify_cli/_utils.py:127-131]()
2. Handles `kiro-cli` fallbacks by checking both `kiro-cli` and `kiro`. [src/specify_cli/_utils.py:134-137]()
3. Calls `shutil.which(tool)` for standard tools. [src/specify_cli/_utils.py:141-141]()
4. Updates the `tracker` (typically a `StepTracker`) with status updates if provided. [src/specify_cli/_utils.py:143-149]()

Sources: [src/specify_cli/_utils.py:110-150](), [tests/test_check_tool.py:22-123]()

### StepTracker Rendering

`specify check` uses a tracker to render each check as a tree node with a live-updating status symbol. [src/specify_cli/_utils.py:143-149]()

| Symbol | Meaning | Code Entity |
|---|---|---|
| `available` | Tool found | `tracker.complete(tool, "available")` |
| `not found` | Tool missing | `tracker.error(tool, "not found")` |

Sources: [src/specify_cli/_utils.py:143-149](), [tests/test_check_tool.py:75-93]()

**Diagram: specify check execution flow**

```mermaid
flowchart TD
    A["specify check"] --> B["StepTracker"]
    B --> C["check_tool(\"git\", tracker)"]
    C --> D{"shutil.which(\"git\")"}
    D -- "found" --> E["tracker.complete(\"git\", \"available\")"]
    D -- "not found" --> F["tracker.error(\"git\", \"not found\")"]
    B --> G["Check Agent CLIs"]
    G --> H{"tool == \"claude\"?"}
    H -- "yes" --> I{"CLAUDE_LOCAL_PATH.is_file()<br/>or CLAUDE_NPM_LOCAL_PATH.is_file()"}
    I -- "yes" --> J["tracker.complete(\"claude\", \"available\")"]
    I -- "no" --> K["shutil.which(\"claude\")"]
    H -- "no" --> L{"tool == \"kiro-cli\"?"}
    L -- "yes" --> M["shutil.which(\"kiro-cli\") or shutil.which(\"kiro\")"]
    L -- "no" --> N["shutil.which(tool)"]
    M --> O["tracker.complete / tracker.error"]
    N --> O
    K --> O
```

Sources: [src/specify_cli/_utils.py:110-150](), [tests/test_check_tool.py:19-123]()

---

## specify version and self check

`specify version` and the `specify self` command group provide release information and update status. [docs/reference/core.md:74-80](), [src/specify_cli/_version.py:1-9]()

### specify version
Displays the Spec Kit CLI version, Python version, platform, and architecture. [docs/reference/core.md:80-80]()
*   **Version Flags:** A quick version check is available via `specify --version` or `specify -V`. [docs/reference/core.md:92-97](), [tests/test_cli_version.py:17-29]()
*   **Feature Flags:** Running `specify version --features` displays local capability flags (e.g., `self check command`, `workflow catalog`). [docs/reference/core.md:82-87](), [tests/test_cli_version.py:42-52]()
*   **JSON Output:** The `--json` flag (used with `--features`) provides machine-readable capabilities for AI agents. [docs/reference/core.md:89-90](), [tests/test_cli_version.py:54-72]()

### specify self check
Checks for newer releases on GitHub. It is a read-only command that compares the installed distribution version against the latest GitHub release tag. [docs/reference/core.md:72-72](), [src/specify_cli/_version.py:55-63]()

### specify self upgrade
Upgrades the CLI tool in place to the latest stable release.
1. **Auto-Detection:** Detects the installation method (e.g., `uv-tool`, `pipx`) by inspecting `sys.argv[0]` and searching for tool-specific path prefixes. [src/specify_cli/_version.py:180-193](), [tests/test_self_upgrade_detection.py:27-35]()
2. **Release Fetching:** Fetches the latest tag from the GitHub API (`releases/latest`). [src/specify_cli/_version.py:35-35](), [src/specify_cli/_version.py:108-134]()
3. **Verification:** After the installer runs, the CLI executes a verification check to ensure the new version is correctly reported by the binary. [src/specify_cli/_version.py:18-18](), [tests/test_self_upgrade_verification.py:28-53]()

**Diagram: Version and Self-Check Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "specify self check"
    participant FS as "Local Installation"
    participant GH as "GitHub API"

    User->>CLI: Run check
    CLI->>FS: _get_installed_version()
    CLI->>GH: _fetch_latest_release_tag()
    GH-->>CLI: "v1.2.3"
    CLI->>CLI: _is_newer("1.2.3", current)
    alt Up to date
        CLI-->>User: "Up to date: 1.2.2"
    else Update available
        CLI-->>User: "New version available: 1.2.3"
    end
```

Sources: [src/specify_cli/_version.py:55-145](), [tests/test_cli_version.py:39-72](), [docs/reference/core.md:72-97]()

---

## Implementation Details

### Component Locations

| Component | Role | File |
|---|---|---|
| `check_tool` | Logic for binary existence check (including Claude/Kiro paths) | [src/specify_cli/_utils.py:110-150]() |
| `CLAUDE_LOCAL_PATH` | Path for Claude migrate-installer binary | [src/specify_cli/_utils.py:17-17]() |
| `_get_installed_version` | Retrieves version via `importlib.metadata` | [src/specify_cli/_version.py:55-74]() |
| `_detect_install_method` | Determines if CLI was installed via `uv`, `pipx`, etc. | [src/specify_cli/_version.py:17-17](), [tests/test_self_upgrade_detection.py:31-35]() |
| `run_command` | Secure subprocess wrapper (no shell injection) | [src/specify_cli/_utils.py:81-92]() |

### Path Safety and Command Execution
The CLI uses `run_command` to execute system tools and installers. This function enforces `shell=False` and requires an argv `list[str]` to prevent shell-injection vulnerabilities. [src/specify_cli/_utils.py:88-92](), [tests/test_utils.py:12-21]()

**Diagram: Code Entity Mapping**

```mermaid
classDiagram
    class _utils {
        +check_tool(tool, tracker)
        +run_command(cmd, capture)
        +CLAUDE_LOCAL_PATH
        +CLAUDE_NPM_LOCAL_PATH
    }
    class _version {
        +_get_installed_version()
        +_fetch_latest_release_tag()
        +_detect_install_method()
        +self_app
    }
    class StepTracker {
        +complete(name, status)
        +error(name, status)
    }
    class TyperApp {
        +check()
        +version()
    }

    TyperApp ..> _utils : calls check_tool
    TyperApp ..> _version : calls version helpers
    _utils ..> StepTracker : updates
    _version ..> GitHubAPI : fetches releases
```

Sources: [src/specify_cli/_utils.py:81-150](), [src/specify_cli/_version.py:1-160](), [tests/test_cli_version.py:8-12]()

---

# Page: specify preset

# specify preset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/extensions.md](docs/reference/extensions.md)
- [presets/catalog.json](presets/catalog.json)
- [presets/constitution-sync/README.md](presets/constitution-sync/README.md)
- [presets/constitution-sync/commands/speckit.constitution.md](presets/constitution-sync/commands/speckit.constitution.md)
- [presets/constitution-sync/preset.yml](presets/constitution-sync/preset.yml)
- [presets/lean/README.md](presets/lean/README.md)
- [presets/lean/preset.yml](presets/lean/preset.yml)
- [src/specify_cli/agents.py](src/specify_cli/agents.py)
- [src/specify_cli/extensions/__init__.py](src/specify_cli/extensions/__init__.py)
- [src/specify_cli/extensions/_commands.py](src/specify_cli/extensions/_commands.py)
- [src/specify_cli/presets/__init__.py](src/specify_cli/presets/__init__.py)
- [src/specify_cli/presets/_commands.py](src/specify_cli/presets/_commands.py)
- [tests/contract/test_wheel_bundled_presets.py](tests/contract/test_wheel_bundled_presets.py)
- [tests/test_extension_skills.py](tests/test_extension_skills.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_presets.py](tests/test_presets.py)

</details>



This page documents the `specify preset` command group for managing presets in Spec Kit projects. Presets are stackable, versioned collections of template and command overrides that customize the Spec-Driven Development (SDD) workflow without modifying core framework files.

---

## Overview

The preset system allows for domain-specific customization (e.g., healthcare compliance, mobile-first development) by overriding the artifacts produced by the workflow and the commands that guide the AI agents. Unlike extensions which add logic, presets primarily focus on content and prompt customization. [src/specify_cli/presets/__init__.py:1-8]()

### Key Capabilities
- **Template Overrides**: Replace or augment standard `spec-template.md`, `plan-template.md`, etc. [src/specify_cli/presets/__init__.py:4-7]()
- **Command Overrides**: Customize the AI agent prompts (slash commands) like `speckit.specify`. [src/specify_cli/presets/__init__.py:115-115]()
- **Composition Strategies**: Presets can `replace`, `prepend`, `append`, or `wrap` existing content. [src/specify_cli/presets/__init__.py:135-143]()
- **Priority Stacking**: Multiple presets can be installed; a priority system determines which one wins during resolution. [src/specify_cli/presets/_commands.py:62-68]()

Sources: [src/specify_cli/presets/__init__.py:1-8](), [src/specify_cli/presets/_commands.py:62-68](), [src/specify_cli/presets/__init__.py:135-143]()

---

## Command Architecture

The `specify preset` command group is implemented across `src/specify_cli/presets/__init__.py` and `src/specify_cli/presets/_commands.py`. It handles the lifecycle of preset packages, from discovery in catalogs to installation and registration with AI agents.

### Code Entity Mapping

| System Concept | Code Entity | Role |
|:---|:---|:---|
| **Manifest** | `PresetManifest` | Validates `preset.yml` structure, version requirements, and ID format. [src/specify_cli/presets/__init__.py:142-143]() |
| **Registry** | `PresetRegistry` | Manages the persistent record of installed presets in `.specify/presets/.registry.json`. [src/specify_cli/presets/__init__.py:456-458]() |
| **Manager** | `PresetManager` | Orchestrates installation, removal, and command registration across agent directories. [src/specify_cli/presets/__init__.py:557-560]() |
| **Catalog** | `PresetCatalog` | Handles fetching, caching, and searching of remote/local preset catalogs. [src/specify_cli/presets/__init__.py:1102-1105]() |
| **Resolver** | `PresetResolver` | Walks the 4-layer stack to find and compose templates at runtime. [src/specify_cli/presets/__init__.py:1335-1338]() |

### Command Data Flow

The following diagram illustrates how the system processes a preset addition, mapping natural language concepts to the internal class structures and file interactions.

**Diagram: Preset Management Logic Flow**
```mermaid
flowchart TD
    subgraph "CLI_Layer"
        CMD["preset_add (specify_cli/presets/_commands.py)"]
    end

    subgraph "Logic_Layer"
        PM["PresetManager (src/specify_cli/presets/__init__.py)"]
        PMF["PresetManifest (src/specify_cli/presets/__init__.py)"]
        PC["PresetCatalog (src/specify_cli/presets/__init__.py)"]
    end

    subgraph "Auth_&_Network"
        OU["open_url (src/specify_cli/authentication/http.py)"]
        GRA["resolve_github_release_asset_api_url"]
    end

    subgraph "Storage"
        REG[".specify/presets/.registry.json"]
        FS[".specify/presets/id/"]
        AGENT_DIR[".claude/commands/ or .github/agents/"]
    end

    CMD --> PC
    PC -- "Fetch_Archive" --> OU
    OU -- "GitHub_Auth" --> GRA
    GRA -- "Download" --> FS
    FS --> PMF
    PMF -- "Validate" --> PM
    PM -- "Register" --> REG
    PM -- "Materialize_Commands" --> AGENT_DIR
```
Sources: [src/specify_cli/presets/_commands.py:89-118](), [src/specify_cli/presets/__init__.py:557-600](), [src/specify_cli/presets/__init__.py:1102-1150]()

---

## Core Commands

### preset list
Lists all installed presets, their versions, descriptions, and current priority. [src/specify_cli/presets/_commands.py:46-77]()

### preset add
Installs a preset from a catalog ID, a URL, or a local directory.
- **Validation**: `PresetManifest` ensures the `id` follows the `[a-z0-9-]+` pattern [src/specify_cli/presets/__init__.py:231-235]() and version requirements are satisfied via `version_satisfies` [src/specify_cli/presets/__init__.py:220-225]().
- **Priority**: Users can specify `--priority` (lower = higher precedence). Default is 10. [src/specify_cli/presets/_commands.py:98-98]()
- **Security**: URL downloads are restricted to HTTPS or localhost HTTP [src/specify_cli/presets/_commands.py:150-156](). Archives are extracted using `safe_extract_archive` to prevent path traversal [src/specify_cli/presets/__init__.py:37-38]().

### preset remove
Removes an installed preset and cleans up any materialized command files in agent directories. [src/specify_cli/presets/_commands.py:302-320]()

### preset search
Searches for available presets across the active catalog stack. It uses a 1-hour cache for remote catalogs. [src/specify_cli/presets/_commands.py:364-375]()

### preset resolve
Displays exactly which file a template name (e.g., `spec-template`) resolves to based on the current stack. [src/specify_cli/presets/_commands.py:441-455]()

### preset catalog
Manages the list of JSON catalogs used for discovery.
- **subcommands**: `list`, `add`, `remove`. [src/specify_cli/presets/_commands.py:489-580]()
- **Catalog Stack**: Includes built-in defaults, user-level (`~/.specify/preset-catalogs.yml`), and project-level (`.specify/preset-catalogs.yml`). [src/specify_cli/presets/__init__.py:1152-1165]()

Sources: [src/specify_cli/presets/_commands.py:46-580](), [src/specify_cli/presets/__init__.py:1102-1165]()

---

## Template Resolution Stack

Template resolution happens at runtime. When a script or command requests a template, the `PresetResolver` walks the 4-layer resolution stack.

**Diagram: 4-Layer Resolution Logic**
```mermaid
flowchart TD
    REQ["PresetResolver.resolve_template('spec-template')"] --> L1{"1. Overrides?"}
    L1 -- "Found" --> F1[".specify/templates/overrides/"]
    L1 -- "Not Found" --> L2{"2. Presets?"}
    
    L2 -- "Found" --> P_PRIO{"Check Priority (Registry)"}
    P_PRIO --> F2[".specify/presets/id/templates/"]
    
    L2 -- "Not Found" --> L3{"3. Extensions?"}
    L3 -- "Found" --> F3[".specify/extensions/id/templates/"]
    
    L3 -- "Not Found" --> L4["4. Core Templates"]
    L4 --> F4["_locate_core_pack() / templates/"]

    F1 --> EXIT["Use File"]
    F2 --> EXIT
    F3 --> EXIT
    F4 --> EXIT
```
Sources: [src/specify_cli/presets/__init__.py:1335-1400]()

---

## Composition Strategies

Presets use strategies to control how content is combined. This allows multiple presets to augment the same document. [src/specify_cli/presets/__init__.py:135-143]()

| Strategy | Description | Supported Types |
|:---|:---|:---|
| `replace` | (Default) Fully replaces the lower-priority template. | template, command, script |
| `prepend` | Places content **before** the lower-priority template. | template, command |
| `append` | Places content **after** the lower-priority template. | template, command |
| `wrap` | Replaces `{CORE_TEMPLATE}` (for commands) or `$CORE_SCRIPT` (for scripts) with lower-priority content. | template, command, script |

### The `{CORE_TEMPLATE}` Substitution
The `_substitute_core_template` function performs the substitution for the `wrap` strategy. It identifies the placeholder and resolves the next layer in the stack to inject content. [src/specify_cli/presets/__init__.py:163-185]()

Sources: [src/specify_cli/presets/__init__.py:135-185]()

---

## Preset Manifest (`preset.yml`)

Every preset must include a `preset.yml` file. The `PresetManifest` class validates this file. [src/specify_cli/presets/__init__.py:142-143]()

### Required Fields
- `schema_version`: Must be "1.0". [src/specify_cli/presets/__init__.py:212-215]()
- `preset`: Contains `id`, `name`, `version`, and `description`. [src/specify_cli/presets/__init__.py:228-235]()
- `requires`: Defines dependencies on `speckit_version`. [src/specify_cli/presets/__init__.py:217-220]()
- `provides`: List of templates/commands provided, including `type`, `name`, `file`, and optional `strategy`. [src/specify_cli/presets/__init__.py:237-245]()

Sources: [src/specify_cli/presets/__init__.py:142-250](), [presets/lean/preset.yml:1-51]()

---

## Constitution Lifecycle

Initialization resolves `constitution-template` through the full stack and seeds `.specify/memory/constitution.md` once.

### Provenance Tracking
To protect authored constitutions, Spec Kit uses a `.constitution-template.json` provenance file to track the SHA256 of the generated content. [src/specify_cli/presets/__init__.py:58-60]()
- If the live constitution matches the provenance hash, it is considered "generated" and safe to update during preset operations. [src/specify_cli/presets/__init__.py:66-70]()
- If the file has been edited, Spec Kit will not overwrite it. [src/specify_cli/presets/__init__.py:89-92]()

Sources: [src/specify_cli/presets/__init__.py:58-161]()

---

# Page: specify extension

# specify extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/extensions.md](docs/reference/extensions.md)
- [extensions/EXTENSION-API-REFERENCE.md](extensions/EXTENSION-API-REFERENCE.md)
- [extensions/EXTENSION-DEVELOPMENT-GUIDE.md](extensions/EXTENSION-DEVELOPMENT-GUIDE.md)
- [extensions/EXTENSION-USER-GUIDE.md](extensions/EXTENSION-USER-GUIDE.md)
- [extensions/README.md](extensions/README.md)
- [extensions/RFC-EXTENSION-SYSTEM.md](extensions/RFC-EXTENSION-SYSTEM.md)
- [extensions/template/extension.yml](extensions/template/extension.yml)
- [presets/README.md](presets/README.md)
- [src/specify_cli/agents.py](src/specify_cli/agents.py)
- [src/specify_cli/extensions/__init__.py](src/specify_cli/extensions/__init__.py)
- [src/specify_cli/extensions/_commands.py](src/specify_cli/extensions/_commands.py)
- [src/specify_cli/presets/__init__.py](src/specify_cli/presets/__init__.py)
- [src/specify_cli/presets/_commands.py](src/specify_cli/presets/_commands.py)
- [tests/test_extension_skills.py](tests/test_extension_skills.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_presets.py](tests/test_presets.py)

</details>



This page documents the `specify extension` CLI commands for discovering, installing, and managing extensions that add commands and functionality to spec-kit projects. Extensions are modular packages that extend the core framework without bloating the codebase [src/specify_cli/extensions/__init__.py:4-7]().

## Command Overview

The `specify extension` command provides subcommands for the complete extension lifecycle:

| Command | Purpose |
|---------|---------|
| `extension list` | List installed extensions with metadata [src/specify_cli/extensions/_commands.py:116-120]() |
| `extension add <id>` | Install an extension from catalog or URL [src/specify_cli/extensions/_commands.py:228-232]() |
| `extension remove <id>` | Uninstall an extension [src/specify_cli/extensions/_commands.py:349-353]() |
| `extension search [query]` | Search available extensions across catalogs [src/specify_cli/extensions/_commands.py:440-444]() |
| `extension info <id>` | Show detailed information about an extension [src/specify_cli/extensions/_commands.py:488-492]() |
| `extension update <id>` | Update an installed extension to latest version [src/specify_cli/extensions/_commands.py:554-558]() |
| `extension enable <id>` | Enable hooks for an extension [src/specify_cli/extensions/_commands.py:612-616]() |
| `extension disable <id>` | Disable hooks for an extension [src/specify_cli/extensions/_commands.py:648-652]() |
| `extension catalog list` | List active extension catalogs [src/specify_cli/extensions/_commands.py:721-725]() |

Sources: [src/specify_cli/extensions/__init__.py:1-7](), [src/specify_cli/extensions/_commands.py:38-49](), [extensions/README.md:110-123]()

## Core Architecture

### System Component Diagram
This diagram maps Natural Language concepts to the Python classes and directory structures used in the codebase.

```mermaid
graph TB
    subgraph "CLI Layer"
        ["extension_app"] -- "src/specify_cli/extensions/_commands.py" --> ExtCmd
    end
    
    subgraph "Extension Manager"
        ["ExtensionManager"] -- "src/specify_cli/extensions/__init__.py" --> ExtMgr
        ["ExtensionRegistry"] -- ".specify/extensions/.registry" --> ExtReg
        ["ExtensionManifest"] -- "extension.yml validator" --> ExtManifest
    end
    
    subgraph "Discovery Layer"
        ["ExtensionCatalog"] -- "src/specify_cli/extensions/__init__.py" --> ExtCat
        ["CatalogStackBase"] -- "src/specify_cli/catalogs.py" --> CatStack
        ["Cache"] -- ".specify/extensions/.cache/" --> CacheDir
    end
    
    subgraph "Integration Layer"
        ["CommandRegistrar"] -- "src/specify_cli/agents.py" --> CmdReg
        ["HookExecutor"] -- "src/specify_cli/extensions/__init__.py" --> HookExec
        ["ConfigManager"] -- "src/specify_cli/extensions/__init__.py" --> CfgMgr
    end
    
    subgraph "Project Files"
        ExtDir[".specify/extensions/<ext-id>/"]
        AgentDirs[".claude/skills/<br/>.github/agents/<br/>.kimi/skills/<br/>etc."]
        HookFile[".specify/extensions.yml"]
    end
    
    ExtCmd --> ExtMgr
    ExtCmd --> ExtCat
    
    ExtMgr --> ExtReg
    ExtMgr --> ExtManifest
    ExtMgr --> CmdReg
    ExtMgr --> HookExec
    
    ExtCat --> CatStack
    ExtCat --> CacheDir
    
    CmdReg --> AgentDirs
    HookExec --> HookFile
    CfgMgr --> ExtDir
    
    ExtMgr --> ExtDir
    ExtReg --> ExtDir
```

**Key Components:**

- **ExtensionManager**: Orchestrates installation/removal lifecycle, including zip extraction and compatibility checks [src/specify_cli/extensions/__init__.py:1008-1015]().
- **ExtensionRegistry**: Persists installed extension metadata to a `.registry` JSON file to track state across CLI sessions [src/specify_cli/extensions/__init__.py:521-526]().
- **ExtensionCatalog**: Fetches and caches catalog data from multiple sources, supporting the "Your Catalog" (`catalog.json`) and "Community Catalog" (`catalog.community.json`) split [src/specify_cli/extensions/__init__.py:1718-1725](), [extensions/README.md:5-15]().
- **ExtensionManifest**: Validates `extension.yml` against schema version 1.0, ensuring required fields like `id`, `version`, and `provides` are present [src/specify_cli/extensions/__init__.py:219-224]().
- **CommandRegistrar**: Handles writing command files to agent-specific directories in Markdown or TOML format [src/specify_cli/agents.py:22-52]().
- **HookExecutor**: Manages lifecycle hook registration (e.g., `after_tasks`) and execution priority [src/specify_cli/extensions/__init__.py:1509-1515]().

Sources: [src/specify_cli/extensions/__init__.py:219-224](), [src/specify_cli/extensions/__init__.py:521-526](), [src/specify_cli/extensions/__init__.py:1008-1015](), [src/specify_cli/agents.py:22-52](), [extensions/README.md:5-15]()

## extension list

Lists all installed extensions with their metadata:

```bash
specify extension list
```

**Implementation:** The command queries the `ExtensionRegistry` to retrieve the list of installed IDs and then loads the local `ExtensionManifest` for each to display current status, command counts, and hook counts [src/specify_cli/extensions/_commands.py:116-141]().

Sources: [src/specify_cli/extensions/_commands.py:116-141](), [extensions/EXTENSION-USER-GUIDE.md:267-282]()

## extension search

Searches available extensions across all active catalogs:

```bash
# Search all extensions in the default catalog
specify extension search

# Search by query
specify extension search jira
```

**Catalog Curation:** Spec Kit uses a dual-catalog system. `catalog.json` is the default upstream catalog, while `catalog.community.json` serves as a reference for discovery [extensions/README.md:9-13](). Organizations can override the default by setting `SPECKIT_CATALOG_URL` [extensions/README.md:15-22]().

Sources: [src/specify_cli/extensions/_commands.py:440-486](), [extensions/README.md:9-22](), [extensions/EXTENSION-USER-GUIDE.md:78-87]()

## extension info

Shows detailed information about a specific extension:

```bash
specify extension info <extension-id>
```

**Implementation:** Retrieves metadata from either the local registry (if installed) or the catalog stack via `_resolve_catalog_extension` [src/specify_cli/extensions/_commands.py:488-552](). It displays the author, repository, required `speckit_version`, and the list of commands/hooks provided [src/specify_cli/extensions/__init__.py:1221-1230]().

Sources: [src/specify_cli/extensions/__init__.py:1221-1230](), [src/specify_cli/extensions/_commands.py:488-552](), [extensions/EXTENSION-USER-GUIDE.md:123-138]()

## extension add

Installs an extension from a catalog, URL, or local directory:

```bash
# Install from catalog by ID
specify extension add jira

# Install from direct URL (bypasses catalog)
specify extension add my-ext --from https://github.com/org/repo/archive/refs/tags/v1.0.0.zip

# Install from local directory (development mode)
specify extension add --dev ./my-extension/
```

### Installation Flow

```mermaid
sequenceDiagram
    participant CLI as specify extension add
    participant Catalog as ExtensionCatalog
    participant Manager as ExtensionManager
    participant Manifest as ExtensionManifest
    participant Registry as ExtensionRegistry
    participant Registrar as CommandRegistrar
    participant Hooks as HookExecutor
    
    CLI->>Catalog: get_extension_info(id)
    Catalog-->>CLI: extension metadata
    
    alt install_allowed=false
        CLI-->>CLI: Error: Cannot install<br/>from this catalog
    end
    
    CLI->>Catalog: download_extension(id)
    Catalog-->>CLI: /tmp/ext.zip
    
    CLI->>Manager: install_from_zip(zip_path)
    Manager->>Manager: Extract ZIP safely<br/>(Zip Slip prevention)
    Manager->>Manifest: Validate extension.yml
    Manifest-->>Manager: ExtensionManifest
    
    Manager->>Manager: check_compatibility(speckit_version)
    
    Manager->>Manager: Copy to .specify/extensions/<id>/<br/>Apply .extensionignore
    
    Manager->>Registrar: register_commands()
    loop For each detected agent integration
        Registrar->>Registrar: Write command files<br/>(Markdown/TOML/Skill)
    end
    
    Manager->>Hooks: register_hooks(manifest)
    Hooks->>Hooks: Update .specify/extensions.yml
    
    Manager->>Registry: add(id, metadata)
    Registry->>Registry: Save .registry JSON
    
    Manager-->>CLI: Extension installed
```

### Automatic Agent Skill Registration
If the project has AI skills enabled, extension commands are automatically registered as agent skills [extensions/EXTENSION-USER-GUIDE.md:190-193](). The `ExtensionManager` checks for skill support via `is_ai_skills_enabled` [src/specify_cli/extensions/__init__.py:41](), `is_dollar_skills_agent`, and `is_slash_skills_agent` [src/specify_cli/extensions/__init__.py:42-43]() before writing skill files into the agent's skills directory [src/specify_cli/extensions/__init__.py:1076-1085]().

Sources: [src/specify_cli/extensions/__init__.py:1076-1085](), [extensions/EXTENSION-USER-GUIDE.md:190-204](), [src/specify_cli/extensions/__init__.py:41-43]()

## extension remove

Uninstalls an extension and cleans up agent directories:

```bash
specify extension remove <extension-id>

# Preserve configuration files for future re-installation
specify extension remove <extension-id> --keep-config
```

**Removal Process:**
1. **Unregister Commands**: Removes command files from agent-specific directories (e.g., `.claude/skills/`) [src/specify_cli/extensions/__init__.py:1181-1184]().
2. **Backup/Cleanup**: Removes the extension directory. If `--keep-config` is not provided, it attempts to backup configuration files to `.specify/extensions/.backup/` [src/specify_cli/extensions/__init__.py:1186-1200]().
3. **Unregister Hooks**: Cleans up hook entries from the project's `extensions.yml` [src/specify_cli/extensions/__init__.py:1211-1215]().
4. **Registry Update**: Removes the entry from `.registry` [src/specify_cli/extensions/__init__.py:1218-1220]().

Sources: [src/specify_cli/extensions/__init__.py:1159-1220](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:113-122]()

## extension update

Updates an installed extension to the latest version found in the catalog:

```bash
specify extension update <extension-id>
```

**Implementation:** The update process is a composite operation that performs a removal followed by a new installation. The system utilizes a rollback mechanism where it attempts to restore the previous version from backup if the update fails [src/specify_cli/extensions/__init__.py:272-280]().

Sources: [src/specify_cli/extensions/__init__.py:272-280](), [extensions/EXTENSION-USER-GUIDE.md:283-304]()

## Catalog Stack System

Extension catalogs are resolved through a stack with precedence rules. Spec Kit provides `CatalogEntry` to manage these entries [src/specify_cli/extensions/__init__.py:214-216]().

| Layer | Source | Precedence |
|-------|--------|------------|
| 1 | `SPECKIT_CATALOG_URL` | Highest (Overrides all) |
| 2 | `.specify/extension-catalogs.yml` | Project-level |
| 3 | `~/.specify/extension-catalogs.yml` | User-level |
| 4 | Built-in Defaults | Lowest (Official + Community) |

### Catalog Entry Schema
Each entry in the catalog stack is represented by the `CatalogEntry` dataclass [src/specify_cli/extensions/__init__.py:214-216]():
```python
@dataclass
class CatalogEntry(BaseCatalogEntry):
    """Represents a single catalog entry in the catalog stack."""
```

Sources: [src/specify_cli/extensions/__init__.py:214-216](), [extensions/README.md:15-23]()

## Command Registration System

The `CommandRegistrar` [src/specify_cli/agents.py:48]() is responsible for translating extension commands (stored as Markdown with YAML frontmatter) into agent-specific formats.

### Agent-Code Association Diagram
This diagram shows how the CLI maps extension commands to specific file formats and directories based on the detected agent integration.

```mermaid
graph LR
    ExtCmd["Extension Command<br/>(Markdown + YAML FM)"] --> Registrar["CommandRegistrar<br/>src/specify_cli/agents.py"]
    
    Registrar -->|format: markdown| Claude[".claude/skills/<br/>Markdown + $ARGUMENTS"]
    Registrar -->|format: toml| Gemini[".gemini/commands/<br/>TOML + {{args}}"]
    Registrar -->|format: skill| Kimi[".kimi/skills/<name>/<br/>SKILL.md structure"]
    Registrar -->|format: markdown| Copilot[".github/agents/<br/>.agent.md + .prompt.md"]

    subgraph "Agent Configs"
        ["Claude Config"] -- "dir: .claude/skills, ext: .md" --> ClaudeConfig
        ["Gemini Config"] -- "dir: .gemini/commands, ext: .toml" --> GeminiConfig
        ["Kimi Config"] -- "dir: .kimi/skills, ext: /SKILL.md" --> KimiConfig
    end
```

**Key Registration Logic:**
- **Path Rewriting**: Extension commands use relative paths that get rewritten during registration to project-relative paths (e.g., `.specify/scripts/`) [src/specify_cli/agents.py:168-192]().
- **Frontmatter Parsing**: The registrar extracts YAML frontmatter to determine command metadata and script requirements via `parse_frontmatter` [src/specify_cli/agents.py:105-144]().
- **Placeholders**: The registrar handles substitution of `$ARGUMENTS` (Markdown) or `{SCRIPT}` based on the target agent's requirements [src/specify_cli/agents.py:200-210]().

Sources: [src/specify_cli/agents.py:24-52](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:251-286](), [src/specify_cli/agents.py:105-144]()

## Configuration System

Extensions use a 4-layer configuration system managed by `ConfigManager` [src/specify_cli/extensions/__init__.py:1310-1320]().

1.  **Defaults**: Defined in the `extension.yml` manifest [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:246-249]().
2.  **Project Config**: `.specify/extensions/<id>/<id>-config.yml`.
3.  **Local Config**: `.specify/extensions/<id>/local-config.yml` (gitignored for sensitive data).
4.  **Environment Variables**: `SPECKIT_<EXT_ID>_<KEY>` (highest precedence).

**Priority Normalization**: Priority values used for sorting hooks are normalized to positive integers (default: 10) to handle corrupted registry data via `normalize_priority` [src/specify_cli/extensions/__init__.py:185-204]().

Sources: [src/specify_cli/extensions/__init__.py:185-204](), [src/specify_cli/extensions/__init__.py:1310-1320](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:246-249]()

---

# Page: specify integration

# specify integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/agent_request.yml](.github/ISSUE_TEMPLATE/agent_request.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [docs/reference/integrations.md](docs/reference/integrations.md)
- [docs/reference/presets.md](docs/reference/presets.md)
- [extensions/agent-context/agent-context-defaults.json](extensions/agent-context/agent-context-defaults.json)
- [integrations/catalog.json](integrations/catalog.json)
- [src/specify_cli/_init_options.py](src/specify_cli/_init_options.py)
- [src/specify_cli/integration_scaffold.py](src/specify_cli/integration_scaffold.py)
- [src/specify_cli/integrations/__init__.py](src/specify_cli/integrations/__init__.py)
- [src/specify_cli/integrations/_commands.py](src/specify_cli/integrations/_commands.py)
- [src/specify_cli/integrations/_helpers.py](src/specify_cli/integrations/_helpers.py)
- [src/specify_cli/integrations/_migrate_commands.py](src/specify_cli/integrations/_migrate_commands.py)
- [src/specify_cli/integrations/_query_commands.py](src/specify_cli/integrations/_query_commands.py)
- [tests/integrations/test_integration_scaffold.py](tests/integrations/test_integration_scaffold.py)
- [tests/integrations/test_integration_subcommand.py](tests/integrations/test_integration_subcommand.py)
- [tests/integrations/test_registry.py](tests/integrations/test_registry.py)
- [tests/test_agent_config_consistency.py](tests/test_agent_config_consistency.py)

</details>



The `specify integration` command group provides a lifecycle management system for AI agent integrations. It allows users to list, install, uninstall, switch, and upgrade integrations after a project has been initialized. This system replaces the legacy `--ai` flag (deprecated in favor of `--integration`) with a more robust, registry-backed architecture that supports community catalogs and versioned updates [src/specify_cli/integrations/__init__.py:1-5]().

## Overview

Integrations in Spec Kit are self-contained subpackages located in `src/specify_cli/integrations/` [src/specify_cli/integrations/__init__.py:1-5](). Each integration defines how Spec Kit commands (slash commands) are formatted and where they are stored for a specific AI assistant (e.g., Claude, GitHub Copilot, Gemini).

### Key Differences from `--ai` Flag
*   **Post-Init Management**: While `--ai` was primarily used during `specify init`, the `integration` command group allows changing or adding assistants to an existing project.
*   **Registry-Backed**: All logic is driven by the `INTEGRATION_REGISTRY` [src/specify_cli/integrations/__init__.py:16](), which maps integration keys to `IntegrationBase` instances.
*   **Multi-Install Support**: Modern Spec Kit supports having multiple integrations installed simultaneously, provided they are "Multi-install Safe" (i.e., they use distinct directories and context files) [tests/integrations/test_registry.py:166-177]().
*   **Catalog Support**: Supports fetching integration metadata from remote JSON catalogs [integrations/catalog.json:1-5]().

Sources: [src/specify_cli/integrations/__init__.py:1-16](), [tests/integrations/test_registry.py:166-177](), [integrations/catalog.json:1-5]()

---

## Integration Architecture

The integration system relies on a class-based hierarchy where each agent inherits from a base class suited to its communication format.

### Code Entity Map: Integration Hierarchy

```mermaid
classDiagram
    class IntegrationBase {
        <<abstract>>
        +key: str
        +config: dict
        +registrar_config: dict
        +multi_install_safe: bool
        +setup(project_root, manifest)
        +teardown(project_root, manifest)
    }
    class MarkdownIntegration {
        +registrar_config: format="markdown"
    }
    class TomlIntegration {
        +registrar_config: format="toml"
    }
    class SkillsIntegration {
        +registrar_config: extension="/SKILL.md"
        +invoke_separator: "-"
    }

    IntegrationBase <|-- MarkdownIntegration
    IntegrationBase <|-- TomlIntegration
    IntegrationBase <|-- SkillsIntegration
    
    MarkdownIntegration <|-- CopilotIntegration
    MarkdownIntegration <|-- FirebenderIntegration
    TomlIntegration <|-- GeminiIntegration
    SkillsIntegration <|-- ClaudeIntegration
    SkillsIntegration <|-- HermesIntegration
```

Sources: [src/specify_cli/integrations/__init__.py:50-87](), [src/specify_cli/integrations/base.py:16-17](), [tests/integrations/test_registry.py:21-32]()

### Data Flow: Integration Lifecycle

The lifecycle is managed via the `INTEGRATION_REGISTRY` and state persisted in `.specify/integration.json` [src/specify_cli/integrations/_helpers.py:19-25]().

```mermaid
sequenceDiagram
    participant CLI as "specify integration install"
    participant Registry as "INTEGRATION_REGISTRY"
    participant Helpers as "_helpers.py"
    participant Integration as "IntegrationInstance"
    
    CLI->>Registry: get_integration(key)
    Registry-->>CLI: return IntegrationBase
    CLI->>Integration: setup(project_root, manifest)
    CLI->>Helpers: _write_integration_json(project_root, key, ...)
    Helpers-->>CLI: write .specify/integration.json
    Integration-->>CLI: Installation Complete
```

Sources: [src/specify_cli/integrations/__init__.py:32-34](), [src/specify_cli/integrations/_helpers.py:19-25](), [src/specify_cli/integrations/_helpers.py:77-91]()

---

## Command Reference

### integration list
Lists all integrations currently registered and their installation status in the project.
*   **Usage**: `specify integration list [--catalog]`
*   **Local Mode**: Shows built-in integrations, their CLI requirements, and if they are "Multi-install Safe" [tests/integrations/test_integration_subcommand.py:164-175]().
*   **Catalog Mode**: Displays integrations available for discovery from remote catalogs like `integrations/catalog.json` [integrations/catalog.json:5-225]().

### integration status
Reports the health and configuration of installed integrations, verifying if command files exist in the expected agent directories [tests/integrations/test_integration_subcommand.py:201-210]().

### integration switch
Changes the primary (default) integration for the project.
*   **Usage**: `specify integration switch <target> [--force]`
*   **Behavior**: Updates the `integration_key` in `.specify/integration.json` and updates the project's `init-options.json` [src/specify_cli/integrations/_migrate_commands.py:43-45]().

### integration upgrade
Updates the current integration's commands and scripts to the latest version bundled with the CLI.
*   **Usage**: `specify integration upgrade <target> [--force]`
*   **Behavior**: Refreshes the command artifacts in the agent-specific directories. For dual-mode agents like IBM Bob, it can handle layout migrations (e.g., from legacy commands to skills) [docs/reference/integrations.md:28-31](), [src/specify_cli/integrations/_migrate_commands.py:48-60]().

### integration catalog
Manages the integration catalogs for discovering third-party agents.
*   **Subcommands**: `list`, `add`, `remove`.
*   **Default Catalogs**: Includes `catalog.json` (official) [integrations/catalog.json:1-5]().

Sources: [integrations/catalog.json:1-225](), [tests/integrations/test_integration_subcommand.py:127-197](), [src/specify_cli/integrations/_helpers.py:77-91](), [src/specify_cli/integrations/_migrate_commands.py:48-60]()

---

## State Management and Safety

### Supported Agents Registry
The system maintains a comprehensive mapping of agent keys to their specific configuration requirements. The `INTEGRATION_REGISTRY` contains over 30+ built-in integrations [src/specify_cli/integrations/__init__.py:90-127]().

### Multi-Install Safety
Integrations are categorized by their ability to coexist. For example, `claude`, `zed`, and `cursor-agent` are designed to use isolated directories, preventing file collisions [tests/integrations/test_registry.py:187-201]().

| Agent Key | Commands Directory | Format |
|---|---|---|
| `claude` | `.claude/skills/` | Markdown / Skills [docs/reference/integrations.md:13]() |
| `copilot` | `.github/skills/` | Markdown [docs/reference/integrations.md:24]() |
| `gemini` | `.gemini/commands/` | TOML [docs/reference/integrations.md:23]() |
| `cursor-agent` | `.cursor/rules/` | Markdown [docs/reference/integrations.md:18]() |
| `command-code`| `.commandcode/skills/`| Skills [docs/reference/integrations.md:17]() |

Sources: [src/specify_cli/integrations/__init__.py:90-127](), [tests/integrations/test_registry.py:187-201](), [docs/reference/integrations.md:7-53]()

---

# Page: specify workflow

# specify workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/workflows.md](docs/reference/workflows.md)
- [src/specify_cli/bundler/services/references.py](src/specify_cli/bundler/services/references.py)
- [src/specify_cli/workflows/__init__.py](src/specify_cli/workflows/__init__.py)
- [src/specify_cli/workflows/_commands.py](src/specify_cli/workflows/_commands.py)
- [src/specify_cli/workflows/base.py](src/specify_cli/workflows/base.py)
- [src/specify_cli/workflows/catalog.py](src/specify_cli/workflows/catalog.py)
- [src/specify_cli/workflows/engine.py](src/specify_cli/workflows/engine.py)
- [src/specify_cli/workflows/steps/gate/__init__.py](src/specify_cli/workflows/steps/gate/__init__.py)
- [src/specify_cli/workflows/steps/shell/__init__.py](src/specify_cli/workflows/steps/shell/__init__.py)
- [tests/test_workflow_run_without_project.py](tests/test_workflow_run_without_project.py)
- [tests/test_workflows.py](tests/test_workflows.py)
- [tests/unit/test_bundler_references.py](tests/unit/test_bundler_references.py)
- [workflows/ARCHITECTURE.md](workflows/ARCHITECTURE.md)
- [workflows/PUBLISHING.md](workflows/PUBLISHING.md)
- [workflows/README.md](workflows/README.md)
- [workflows/speckit/workflow.yml](workflows/speckit/workflow.yml)
- [workflows/step-catalog.community.json](workflows/step-catalog.community.json)
- [workflows/step-catalog.json](workflows/step-catalog.json)

</details>



The `specify workflow` command group, introduced in v0.7.0, manages multi-step, resumable automation pipelines defined in YAML [workflows/README.md:1-3](). These workflows orchestrate Spec-Driven Development (SDD) cycles by chaining Spec Kit commands, AI prompts, shell scripts, and human review gates into repeatable sequences [workflows/README.md:5-7]().

### 1. Command Reference

The workflow system provides a suite of commands for managing the lifecycle of automation pipelines, from discovery to execution and state management.

| Command | Description | Key Options |
| :--- | :--- | :--- |
| `run` | Executes a workflow from a catalog ID, URL, or local path [docs/reference/workflows.md:8-16]() | `-i`, `--input`: Pass `key=value` inputs [docs/reference/workflows.md:13](); `--json`: Machine-readable output [docs/reference/workflows.md:14]() |
| `resume` | Restarts a `paused` or `failed` run from the point of interruption [docs/reference/workflows.md:59-62]() | `<run_id>`: The ID of the specific run [docs/reference/workflows.md:62](); `--input`: Merge new values into stored inputs [docs/reference/workflows.md:67-72]() |
| `status` | Displays the state of a specific run or lists all runs [docs/reference/workflows.md:78-81]() | `<run_id>`: Optional specific run ID [docs/reference/workflows.md:81]() |
| `list` | Lists all workflows installed in the current project [docs/reference/workflows.md:90-93]() | — |
| `add` | Installs a workflow into the project from a source [docs/reference/workflows.md:98-102]() | `<source>`: ID, URL, or local path [docs/reference/workflows.md:101](); `--dev`: Local install [docs/reference/workflows.md:106]() |
| `remove` | Uninstalls a workflow from the project [workflows/README.md:52-53]() | `<workflow_id>` |
| `search` | Queries active catalogs for available workflows [workflows/README.md:31-32]() | — |
| `info` | Shows detailed steps, inputs, and requirements for a workflow [workflows/README.md:49-50]() | `<workflow_id>` |
| `catalog` | Manages catalog sources (list, add, remove) [src/specify_cli/workflows/_commands.py:42-47]() | `catalog add`, `catalog list` |

**Sources:** [docs/reference/workflows.md:5-112](), [src/specify_cli/workflows/catalog.py:1-9](), [src/specify_cli/workflows/_commands.py:36-68]()

---

### 2. Workflow Execution Architecture

The `WorkflowEngine` is the central orchestrator responsible for loading, validating, and executing workflow definitions [src/specify_cli/workflows/engine.py:1-9](). It manages state persistence to ensure that workflows can be resumed after pausing at a gate or failing due to an error [src/specify_cli/workflows/engine.py:7]().

#### Workflow Execution Flow
```mermaid
graph TD
    subgraph "CLI_Layer_[Natural_Language_Space]"
        CMD["specify workflow run"]
    end

    subgraph "Engine_Space_[Code_Entity_Space]"
        DEF["WorkflowDefinition.from_yaml()"]
        VAL["validate_workflow()"]
        REG["WorkflowRegistry"]
        ENG["WorkflowEngine.execute()"]
        STATE["RunState.save()"]
    end

    subgraph "Step_Registry_[STEP_REGISTRY]"
        S_CMD["CommandStep"]
        S_SHELL["ShellStep"]
        S_GATE["GateStep"]
        S_IF["IfThenStep"]
        S_INIT["InitStep"]
    end

    CMD --> DEF
    DEF --> VAL
    VAL --> REG
    REG --> ENG
    ENG --> S_CMD
    ENG --> S_SHELL
    ENG --> S_GATE
    ENG --> S_IF
    ENG --> S_INIT

    S_GATE -- "PAUSED" --> STATE
    S_CMD -- "COMPLETED" --> ENG
    S_SHELL -- "FAILED" --> STATE
```
**Sources:** [src/specify_cli/workflows/engine.py:1-9](), [src/specify_cli/workflows/engine.py:37-73](), [src/specify_cli/workflows/engine.py:143-182](), [src/specify_cli/workflows/base.py:17-36](), [src/specify_cli/workflows/catalog.py:62-77]()

---

### 3. Step Types and Control Flow

The engine supports 11 built-in step types registered in the `STEP_REGISTRY` via `_register_builtin_steps()` [src/specify_cli/workflows/__init__.py:45-72](). Every step type implements the `StepBase` abstract interface [src/specify_cli/workflows/base.py:101-116]().

| Type Key | Class | Purpose |
| :--- | :--- | :--- |
| `command` | `CommandStep` | Invokes a Spec Kit command via the integration CLI [workflows/README.md:83-94]() |
| `prompt` | `PromptStep` | Sends an arbitrary inline prompt to an integration [workflows/README.md:96-105]() |
| `shell` | `ShellStep` | Runs a shell command and captures output [src/specify_cli/workflows/steps/shell/__init__.py:15-21]() |
| `init` | `InitStep` | Bootstraps a project (equivalent to `specify init`) [workflows/README.md:135-151]() |
| `gate` | `GateStep` | Pauses for human review; resumes via CLI [src/specify_cli/workflows/steps/gate/__init__.py:20-31]() |
| `if` | `IfThenStep` | Conditional branching based on an expression [workflows/README.md:165-181]() |
| `switch` | `SwitchStep` | Multi-branch dispatch based on expression values [workflows/README.md:183-203]() |
| `while` | `WhileStep` | Repeat steps while a condition is truthy [workflows/README.md:205-217]() |
| `do-while` | `DoWhileStep` | Execute steps at least once, then repeat while condition holds [workflows/README.md:219-231]() |
| `fan-out` | `FanOutStep` | Dispatch a step template for each item in a collection [workflows/README.md:233-245]() |
| `fan-in` | `FanInStep` | Aggregate results from fan-out steps [workflows/README.md:247-256]() |

**Custom Steps:** The system supports loading community-installed custom step types from `.specify/workflows/steps/` via `load_custom_steps()` [src/specify_cli/workflows/__init__.py:83-114]().

**Sources:** [src/specify_cli/workflows/base.py:101-132](), [workflows/README.md:79-256](), [src/specify_cli/workflows/__init__.py:22-81](), [src/specify_cli/workflows/steps/shell/__init__.py:1-21](), [src/specify_cli/workflows/steps/gate/__init__.py:1-31]()

---

### 4. Expression Engine and State Management

Workflow definitions use `{{ expression }}` syntax for dynamic values, evaluated by a sandboxed engine [src/specify_cli/workflows/expressions.py:1-6]().

#### Data Scoping
Expressions access the `StepContext` through specific namespaces [src/specify_cli/workflows/expressions.py:166-186]():
*   **`inputs`**: Values provided at runtime via `--input` or defaults [src/specify_cli/workflows/expressions.py:170]().
*   **`steps`**: Results from previously executed steps (e.g., `{{ steps.specify.output.file }}`) [src/specify_cli/workflows/expressions.py:172]().
*   **`item`**: The current element in a `fan-out` iteration [src/specify_cli/workflows/expressions.py:174]().
*   **`fan_in`**: Aggregated data available during a `fan-in` step [src/specify_cli/workflows/expressions.py:176]().
*   **`context`**: Engine-managed runtime metadata, such as `{{ context.run_id }}` [src/specify_cli/workflows/expressions.py:184-185]().

#### Persistence
Every workflow run persists state to `.specify/workflows/runs/<run_id>/` [docs/reference/workflows.md:57](). The system tracks the lifecycle via `RunStatus` [src/specify_cli/workflows/base.py:28-36]():
*   **`CREATED`**: Initialized but not yet started [src/specify_cli/workflows/base.py:31]().
*   **`RUNNING`**: Currently executing steps [src/specify_cli/workflows/base.py:32]().
*   **`PAUSED`**: Waiting at a human review `gate` [src/specify_cli/workflows/base.py:33]().
*   **`COMPLETED`**: Successfully finished all steps [src/specify_cli/workflows/base.py:34]().
*   **`FAILED`**: Stopped due to an error [src/specify_cli/workflows/base.py:35]().
*   **`ABORTED`**: Terminated by user or `gate` rejection [src/specify_cli/workflows/base.py:36]().

**Sources:** [src/specify_cli/workflows/expressions.py:19-186](), [src/specify_cli/workflows/base.py:17-36](), [docs/reference/workflows.md:57]()

---

### 5. The Catalog System

Spec Kit uses a hierarchical catalog stack to manage workflows [src/specify_cli/workflows/catalog.py:1-9]().

#### Workflow Registry
The `WorkflowRegistry` tracks installed workflows in `.specify/workflows/workflow-registry.json` [src/specify_cli/workflows/catalog.py:62-70](). It handles atomic writes and prevents corruption through symlink detection [src/specify_cli/workflows/catalog.py:101-105]().

#### Catalog Data Flow
```mermaid
graph LR
    subgraph "Discovery_[Natural_Language_Space]"
        USER["User Query: 'speckit'"]
    end

    subgraph "Resolution_[Code_Entity_Space]"
        REG_OBJ["WorkflowRegistry"]
        REG_FILE["workflow-registry.json"]
        CAT_ERR["WorkflowCatalogError"]
        CLI_CMD["_open_workflow_registry"]
    end

    USER --> CLI_CMD
    CLI_CMD --> REG_OBJ
    REG_OBJ --> REG_FILE
    REG_FILE -- "Missing/Corrupt" --> CAT_ERR
    REG_FILE -- "Success" --> RESULT["Workflow metadata"]
```

#### Community Contributions
Workflows are distributed via `catalog.json` (official) and `catalog.community.json` (community) [workflows/PUBLISHING.md:142-147](). Submission involves a Pull Request to update the `workflows` object in the community catalog, sorted alphabetically by ID [workflows/PUBLISHING.md:156-162]().

**Sources:** [src/specify_cli/workflows/catalog.py:62-105](), [src/specify_cli/workflows/_commands.py:79-96](), [workflows/PUBLISHING.md:140-189]()

---

# Page: specify bundle

# specify bundle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/add-community-bundle.md](.github/workflows/add-community-bundle.md)
- [.github/workflows/catalog-assign.yml](.github/workflows/catalog-assign.yml)
- [bundles/catalog.community.json](bundles/catalog.community.json)
- [docs/community/bundles.md](docs/community/bundles.md)
- [src/specify_cli/bundler/services/installer.py](src/specify_cli/bundler/services/installer.py)
- [src/specify_cli/commands/bundle/__init__.py](src/specify_cli/commands/bundle/__init__.py)
- [tests/contract/test_bundle_cli.py](tests/contract/test_bundle_cli.py)
- [tests/integration/test_bundler_install_flow.py](tests/integration/test_bundler_install_flow.py)
- [tests/integration/test_bundler_local_install.py](tests/integration/test_bundler_local_install.py)
- [tests/unit/test_bundle_download_url.py](tests/unit/test_bundle_download_url.py)

</details>



The `specify bundle` command group manages the lifecycle of **Bundles**: curated, versioned stacks of Spec Kit primitives (extensions, presets, workflows, and steps). Bundles act as a distribution and composition layer that allows teams to provision a complete role-oriented environment (e.g., "Business Analyst" or "Security Engineer") in a single operation [src/specify_cli/commands/bundle/__init__.py:1-7]().

## Overview and Lifecycle

A bundle is defined by a `bundle.yml` manifest [src/specify_cli/bundler/models/manifest.py:1-6](). When installed, the system resolves all declared components, performs conflict detection (specifically for the active integration), and applies each component idempotently. The system tracks these installations via a provenance record system to allow for clean updates and removals without collateral damage to components required by other bundles [src/specify_cli/bundler/models/records.py:1-10]().

### Bundle Lifecycle
1.  **Discovery**: Locating bundles via the catalog stack (`search`) [src/specify_cli/commands/bundle/__init__.py:151-157]().
2.  **Inspection**: Viewing expanded component sets and metadata (`info`) [src/specify_cli/commands/bundle/__init__.py:208-215]().
3.  **Installation**: Initializing the project (if needed) and installing primitives (`install`) [src/specify_cli/commands/bundle/__init__.py:264-275]().
4.  **Maintenance**: Refreshing components to pinned versions (`update`) [src/specify_cli/commands/bundle/__init__.py:329-340]().
5.  **Removal**: Uninstalling bundle-owned components while preserving shared dependencies (`remove`) [src/specify_cli/commands/bundle/__init__.py:364-375]().
6.  **Authoring**: Creating manifests, verifying references (`validate`), and packaging (`build`) [src/specify_cli/commands/bundle/__init__.py:387-420]().

Sources: [src/specify_cli/commands/bundle/__init__.py:1-420](), [src/specify_cli/bundler/models/manifest.py:1-83](), [src/specify_cli/bundler/models/records.py:1-25]()

---

## Architecture and Data Flow

The bundle system utilizes a service-layer architecture that separates CLI command logic from the core installation engine [src/specify_cli/commands/bundle/__init__.py:3-7]().

### Code Entity Mapping: Bundler Components

The following diagram maps the logical bundle operations to the internal code entities and data structures.

Title: Bundle System Architecture Mapping
```mermaid
graph TD
    subgraph "CLI Layer (src/specify_cli/commands/bundle/__init__.py)"
        B_APP["bundle_app: Typer"]
        B_CAT["bundle_catalog_app: Typer"]
        FAIL["_fail()"]
        INIT_WRAP["_run_init()"]
    end

    subgraph "Core Logic (src/specify_cli/bundler/)"
        B_ERR["BundlerError"]
        STACK["CatalogStack"]
        RECORDS["load_records()"]
        PACK["build_bundle()"]
        MANIFEST_MOD["BundleManifest"]
        INSTALLER["install_bundle()"]
        RESOLVER["resolve_install_plan()"]
    end

    subgraph "Data Structures"
        MANIFEST_FILE["bundle.yml"]
        REC_FILE[".specify/bundles/.records.json"]
        CAT_CONFIG["bundle-catalogs.yml"]
    end

    B_APP --> STACK
    B_APP --> RECORDS
    B_APP --> MANIFEST_MOD
    B_APP --> INSTALLER
    INSTALLER --> RESOLVER
    B_CAT --> CAT_CONFIG
    STACK --> MANIFEST_FILE
    RECORDS --> REC_FILE
    B_APP --> FAIL
    B_APP --> PACK
    B_APP --> INIT_WRAP
```
Sources: [src/specify_cli/commands/bundle/__init__.py:19-38](), [src/specify_cli/bundler/services/installer.py:59-65](), [src/specify_cli/bundler/services/resolver.py:1-10](), [src/specify_cli/bundler/models/records.py:25-25]()

### Data Flow: Catalog Resolution and Trust

When a user searches for or inspects a bundle, the system builds a `CatalogStack` which merges built-in, user, and project-scoped catalogs [src/specify_cli/commands/bundle/__init__.py:65-70]().

Title: Catalog Data Flow and Trust Validation
```mermaid
graph LR
    subgraph "Input Sources"
        BUILTIN["Built-in Defaults"]
        USER["~/.specify/bundle-catalogs.yml"]
        PROJ[".specify/bundle-catalogs.yml"]
    end

    subgraph "Processing (CatalogStack)"
        LOAD["CatalogStack.load()"]
        FETCH["make_catalog_fetcher()"]
        TRUST["_trust_badge()"]
    end

    BUILTIN --> LOAD
    USER --> LOAD
    PROJ --> LOAD
    LOAD --> FETCH
    FETCH --> TRUST
    TRUST -->|"verified"| OUT["Rich Console Output"]
    TRUST -->|"community"| OUT
```
Sources: [src/specify_cli/commands/bundle/__init__.py:57-89](), [src/specify_cli/commands/bundle/__init__.py:158-161]()

---

## The bundle.yml Manifest

The `bundle.yml` is the core configuration file for a bundle. It defines metadata, requirements, and the components to be installed.

### Manifest Schema and Validation
The system validates manifests using `specify bundle validate`. This command ensures the YAML structure is correct and that component references are resolvable [src/specify_cli/bundler/models/manifest.py:162-170]().

| Field | Description | Source |
| :--- | :--- | :--- |
| `schema_version` | Version of the bundle schema (currently "1.0"). | [src/specify_cli/bundler/models/manifest.py:69]() |
| `bundle.id` | Unique identifier (filesystem-safe slug). | [src/specify_cli/bundler/models/manifest.py:58]() |
| `bundle.version` | Semantic version of the bundle. | [src/specify_cli/bundler/models/manifest.py:60]() |
| `bundle.role` | Target persona (e.g., `developer`, `security-engineer`). | [src/specify_cli/bundler/models/manifest.py:61]() |
| `requires` | Constraints such as `speckit_version` or required `tools`. | [src/specify_cli/bundler/models/manifest.py:50-54]() |
| `provides` | Declared components (extensions, presets, steps, workflows). | [src/specify_cli/bundler/models/manifest.py:73-76]() |

Sources: [src/specify_cli/bundler/models/manifest.py:21-83](), [src/specify_cli/bundler/models/manifest.py:162-200](), [bundles/catalog.community.json:6-11]()

---

## Command Reference

### bundle search
Lists matching bundles across the active catalog stack [src/specify_cli/commands/bundle/__init__.py:151-157]().
*   **Implementation**: Calls `stack.search(query)` and renders a list with trust badges and source IDs [src/specify_cli/commands/bundle/__init__.py:160-206]().

### bundle info
Shows full metadata and the fully expanded component set that `install` would apply [src/specify_cli/commands/bundle/__init__.py:208-215]().
*   **Behavior**: Displays requirements (Spec Kit version, tools, MCP) and all provided primitives [src/specify_cli/commands/bundle/__init__.py:230-260]().

### bundle install
Installs a bundle's full component set through each primitive's machinery [src/specify_cli/commands/bundle/__init__.py:264-275]().
*   **Initialization**: If the directory is not a Spec Kit project, it idempotently scaffolds one via `_run_init` [src/specify_cli/commands/bundle/__init__.py:99-129]().
*   **Integration Precedence**: Uses explicit `--integration` override, then bundle-declared integration, then system default [src/specify_cli/commands/bundle/__init__.py:137-145]().
*   **Local Installs**: Supports installation from local directories, `bundle.yml` files, or `.zip` artifacts [tests/integration/test_bundler_local_install.py:28-55]().

### bundle update
Re-resolves a bundle and refreshes its components [src/specify_cli/commands/bundle/__init__.py:329-335]().
*   **Behavior**: Updates installed components to the versions pinned in the latest bundle manifest. It re-applies owned components through primitive machinery [src/specify_cli/bundler/services/installer.py:74-86]().

### bundle remove
Uninstalls only the components this bundle contributed, leaving any component that another installed bundle still needs [src/specify_cli/commands/bundle/__init__.py:364-370]().
*   **Implementation**: Delegates to `remove_bundle` which consults provenance records to avoid collateral removal [src/specify_cli/bundler/services/installer.py:144-157]().

### bundle validate
Reports whether a `bundle.yml` is well-formed and whether every declared component reference resolves [src/specify_cli/commands/bundle/__init__.py:387-393]().
*   **Structural Checks**: Validates slugs, semver, and required metadata fields [src/specify_cli/bundler/models/manifest.py:162-200]().

### bundle build
Produces a single versioned, distributable `.zip` artifact [src/specify_cli/commands/bundle/__init__.py:404-410]().
*   **Implementation**: Invokes `build_bundle` to package the manifest and local assets [src/specify_cli/commands/bundle/__init__.py:414-425]().

### bundle catalog
Manages bundle catalog sources via subcommands: `add`, `remove`, `list` [src/specify_cli/commands/bundle/__init__.py:33-38]().

Sources: [src/specify_cli/commands/bundle/__init__.py:151-425](), [src/specify_cli/bundler/services/installer.py:59-157](), [tests/integration/test_bundler_local_install.py:28-55]()

---

## Technical Details

### Provenance and Records
The system maintains `.specify/bundles/.records.json` to track which bundle "owns" which installed component. This is loaded via `load_records` and ensures that removing one bundle does not break another that shares the same extension or preset [src/specify_cli/bundler/models/records.py:25-25]().
*   **Refcounting**: Components are only removed from disk if no other installed bundle record requires them [src/specify_cli/bundler/services/installer.py:146-157]().

### Conflict Detection
Conflict detection focuses on `active_integration`. The `_resolve_init_integration` function manages the precedence of integration selection during project initialization triggered by a bundle install [src/specify_cli/commands/bundle/__init__.py:137-145](). The system blocks installation if a bundle requires an integration that clashes with the active project integration [src/specify_cli/bundler/services/installer.py:90-93]().

### UI/UX Implementation
The CLI uses a `StepTracker` (from `_console.py`) to render hierarchical installation steps with status symbols [src/specify_cli/_console.py:41-124]().
*   **Error Handling**: The `_fail` helper ensures error messages are escaped and written to `stderr` to avoid corrupting `--json` output on `stdout` [src/specify_cli/commands/bundle/__init__.py:44-54]().

Sources: [src/specify_cli/_console.py:41-124](), [src/specify_cli/commands/bundle/__init__.py:44-145](), [src/specify_cli/bundler/services/installer.py:88-157](), [src/specify_cli/bundler/models/records.py:1-25]()

---

# Page: Authentication Configuration

# Authentication Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/specify_cli/_github_http.py](src/specify_cli/_github_http.py)
- [src/specify_cli/authentication/__init__.py](src/specify_cli/authentication/__init__.py)
- [src/specify_cli/authentication/azure_devops.py](src/specify_cli/authentication/azure_devops.py)
- [src/specify_cli/authentication/base.py](src/specify_cli/authentication/base.py)
- [src/specify_cli/authentication/config.py](src/specify_cli/authentication/config.py)
- [src/specify_cli/authentication/github.py](src/specify_cli/authentication/github.py)
- [src/specify_cli/authentication/http.py](src/specify_cli/authentication/http.py)
- [tests/test_authentication.py](tests/test_authentication.py)
- [tests/test_github_http.py](tests/test_github_http.py)
- [tests/test_self_upgrade_guidance.py](tests/test_self_upgrade_guidance.py)
- [tests/test_upgrade.py](tests/test_upgrade.py)

</details>



The specify CLI implements an **opt-in authentication** system for HTTP requests [src/specify_cli/authentication/http.py:1-10](). This system ensures that credentials are only sent to trusted hosts for operations such as fetching catalog sources, downloading extensions, or performing release checks [src/specify_cli/authentication/__init__.py:1-7](). By default, all requests are unauthenticated unless a user explicitly configures a provider [src/specify_cli/authentication/config.py:95-96]().

### Configuration Architecture

Authentication is governed by a local configuration file located at `~/.specify/auth.json` [src/specify_cli/authentication/config.py:34-36](). This file maps target hostnames to specific authentication providers and schemes [src/specify_cli/authentication/config.py:1-6]().

#### Data Flow and Entity Mapping

The following diagram illustrates how the system resolves a URL to an authenticated request by matching it against the configuration and dispatching it to the appropriate code entities.

**Figure 1: URL to Authenticated Request Resolution**
```mermaid
graph TD
    URL["URL (e.g., dev.azure.com)"] --> open_url["open_url() (http.py)"]
    open_url --> load_cfg["_load_config() (http.py)"]
    load_cfg --> load_auth["load_auth_config() (config.py)"]
    load_auth -- "reads" --> AuthJSON["~/.specify/auth.json"]
    
    AuthJSON -- "parsed into" --> AuthConfigEntry["class AuthConfigEntry (config.py)"]
    
    open_url --> find["find_entries_for_url() (config.py)"]
    find -- "matches hostname" --> Entry["Matched AuthConfigEntry"]
    
    Entry -- "provider key" --> Registry["AUTH_REGISTRY (authentication/__init__.py)"]
    Registry -- "returns" --> Provider["class AuthProvider (base.py)"]
    
    Provider -- "resolve_token()" --> Token["Resolved Token"]
    Provider -- "auth_headers()" --> Headers["Authorization Header"]
    
    Headers --> Opener["urllib.request.build_opener()"]
    Opener --> Request["Authenticated HTTP Request"]
```
Sources: [src/specify_cli/authentication/http.py:138-147](), [src/specify_cli/authentication/http.py:164-184](), [src/specify_cli/authentication/config.py:19-32](), [src/specify_cli/authentication/__init__.py:17-18]()

### Supported Providers and Schemes

The system utilizes an extensible `AUTH_REGISTRY` where providers are registered during initialization [src/specify_cli/authentication/__init__.py:17-18](). Providers inherit from the `AuthProvider` base class [src/specify_cli/authentication/base.py:12-24]().

| Provider (`provider`) | Auth Scheme (`auth`) | Implementation Details |
| :--- | :--- | :--- |
| `github` | `bearer` | Uses `Authorization: Bearer <token>` for PATs and OAuth tokens [src/specify_cli/authentication/github.py:18-24](). |
| `azure-devops` | `basic-pat` | Base64 encodes `:<PAT>` for Basic auth [src/specify_cli/authentication/azure_devops.py:52-54](). |
| `azure-devops` | `bearer` | Standard Bearer token for pre-acquired tokens [src/specify_cli/authentication/azure_devops.py:55-56](). |
| `azure-devops` | `azure-cli` | Dynamically acquires tokens via `az account get-access-token` [src/specify_cli/authentication/azure_devops.py:72-111](). |
| `azure-devops` | `azure-ad` | Executes OAuth2 client credentials flow using `tenant_id` and `client_id` [src/specify_cli/authentication/azure_devops.py:126-177](). |

Sources: [src/specify_cli/authentication/github.py:8-16](), [src/specify_cli/authentication/azure_devops.py:36-48](), [src/specify_cli/authentication/__init__.py:41-50](), [src/specify_cli/authentication/base.py:12-24]()

### Implementation Details

#### 1. Configuration Loading and Validation
The `load_auth_config` function parses the JSON configuration and enforces strict security and schema rules:
* **Permissions:** On POSIX systems, it issues a warning if `auth.json` is world-readable [src/specify_cli/authentication/config.py:98-111]().
* **Host Patterns:** Only exact hostnames or leading wildcards (e.g., `*.visualstudio.com`) are permitted to prevent "host-squatting" attacks [src/specify_cli/authentication/config.py:39-56]().
* **Normalization:** Fields like `token_env`, `tenant_id`, and `client_id` are stripped of whitespace during loading to prevent silent environment lookup failures [src/specify_cli/authentication/config.py:67-77]().
* **Validation:** It verifies that the specified provider and scheme are registered in the `AUTH_REGISTRY` [src/specify_cli/authentication/config.py:163-175]().

#### 2. Authenticated HTTP Helpers
The `open_url` function in `src/specify_cli/authentication/http.py` manages the request lifecycle:
* **Fallthrough Logic:** If a request fails with a 401 or 403, the system automatically attempts the next matching entry in `auth.json`, finally falling back to an unauthenticated request [src/specify_cli/authentication/http.py:170-205]().
* **Redirect Safety:** The `_StripAuthOnRedirect` class ensures that the `Authorization` header is stripped if a redirect target leaves the entry's declared hosts or if an HTTPS-to-HTTP downgrade occurs [src/specify_cli/authentication/http.py:77-124]().

**Figure 2: Redirect Protection Logic**
```mermaid
sequenceDiagram
    participant CLI as "open_url() (http.py)"
    participant Handler as "class _StripAuthOnRedirect"
    participant Remote as "Remote Server"
    
    CLI->>Remote: "GET /resource (with Auth Header)"
    Remote-->>Handler: "302 Redirect to target.com"
    Note over Handler: "Check if target.com in self._hosts AND scheme is HTTPS"
    alt "Host not in list OR HTTPS downgrade"
        Handler->>Remote: "GET /resource (Auth Header REMOVED)"
    else "Host in list AND safe scheme"
        Handler->>Remote: "GET /resource (Auth Header KEPT)"
    end
```
Sources: [src/specify_cli/authentication/http.py:77-124](), [src/specify_cli/authentication/http.py:164-205]()

### GitHub-Specific Handling

Beyond the general auth system, the CLI provides specialized helpers for GitHub to handle release asset resolution. The `resolve_github_release_asset_api_url` function translates browser download URLs into REST API asset URLs, which are required for authenticated downloads of private assets [src/specify_cli/_github_http.py:67-74]().

It enforces a security gate using the `github_hosts` allowlist derived from `auth.json` [src/specify_cli/_github_http.py:75-82](). This prevents SSRF attacks where a malicious catalog might attempt to induce an authenticated API request to an arbitrary host [src/specify_cli/_github_http.py:81-82]().

Sources: [src/specify_cli/_github_http.py:1-9](), [src/specify_cli/_github_http.py:67-167](), [src/specify_cli/authentication/http.py:150-161]()

### Release and Upgrade Integration

Authentication is critical for release checks to avoid GitHub API rate limits. The `_fetch_latest_release_tag` function utilizes the authenticated `open_url` helper to check for updates [tests/test_upgrade.py:22-27](). If rate limited, the CLI provides guidance on configuring `~/.specify/auth.json` with a GitHub token [tests/test_upgrade.py:39-41]().

For Azure DevOps, the CLI supports dynamic token acquisition via the Azure CLI (`az`) [src/specify_cli/authentication/azure_devops.py:72-111](). On Windows, it uses `shutil.which` to resolve the `az.cmd` shim to ensure compatibility with standard installations [src/specify_cli/authentication/azure_devops.py:91-92]().

Sources: [src/specify_cli/authentication/azure_devops.py:72-111](), [tests/test_upgrade.py:114-126](), [src/specify_cli/authentication/http.py:164-171]()

---

# Page: Slash Commands Reference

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

# Page: Command Overview and Architecture

# Command Overview and Architecture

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



## Purpose and Scope

This page documents the architecture of Spec Kit's slash commands (`/speckit.*`) — the executable instructions that AI agents use to orchestrate the Spec-Driven Development (SDD) workflow. It explains:

- How command templates in `templates/commands/*.md` are transformed into agent-specific formats.
- The relationship between the template system, the `CommandRegistrar`, and the `IntegrationBase` hierarchy.
- The command template format and placeholder system.
- How AI agents execute commands at runtime using shell scripts, extension hooks, and composition strategies.

Sources: [templates/commands/specify.md:1-11](), [templates/commands/tasks.md:1-15](), [src/specify_cli/agents.py:1-7](), [src/specify_cli/integrations/base.py:1-12]()

---

## Command Lifecycle

Slash commands follow a lifecycle from generic Markdown templates to platform-specific AI agent execution files. This process is managed by the `CommandRegistrar` which abstracts the differences between agents like Claude, Gemini, and Copilot.

### Diagram: Command Lifecycle and Entity Mapping
This diagram bridges the Natural Language templates to the Code Entities responsible for their management and installation.

```mermaid
graph TB
    subgraph "Natural Language Space (Templates)"
        ["GenericTemplate"]
        ["YAMLFrontmatter"]
        ["MarkdownInstructions"]
        
        ["GenericTemplate"] --> ["YAMLFrontmatter"]
        ["GenericTemplate"] --> ["MarkdownInstructions"]
    end
    
    subgraph "Code Entity Space (specify_cli)"
        ["CommandRegistrar"]
        ["IntegrationBase"]
        ["ExtensionManager"]
        ["PresetManager"]
        ["ExtensionManifest"]
        
        ["CommandRegistrar"] -- "uses" --> ["IntegrationBase"]
        ["CommandRegistrar"] -- "used by" --> ["ExtensionManager"]
        ["CommandRegistrar"] -- "used by" --> ["PresetManager"]
        ["ExtensionManager"] -- "validates" --> ["ExtensionManifest"]
    end
    
    subgraph "Filesystem Space (Agent Runtime)"
        ["AgentConfigDir"]
        ["CommandFile"]
        ["AgentSpecificFormat"]
        
        ["AgentConfigDir"] --> ["CommandFile"]
        ["CommandFile"] -- "is" --> ["AgentSpecificFormat"]
    end
    
    ["GenericTemplate"] -- "processed by" --> ["CommandRegistrar"]
    ["CommandRegistrar"] -- "installs to" --> ["AgentConfigDir"]
    ["ExtensionManifest"] -- "defines" --> ["GenericTemplate"]
```

Sources: [src/specify_cli/agents.py:48-54](), [src/specify_cli/integrations/base.py:102-116](), [src/specify_cli/agents.py:72-76](), [src/specify_cli/agents.py:105-144]()

---

## Command Template Format

Command templates are Markdown files with YAML frontmatter. Core templates reside in `templates/commands/*.md`, while extensions and presets provide their own via the resolution stack.

### Template Structure

```markdown
---
description: Create or update the feature specification.
handoffs: 
  - label: Build Technical Plan
    agent: speckit.plan
    prompt: Create a plan for the spec...
scripts:
  sh: scripts/bash/check-prerequisites.sh --json
  ps: scripts/powershell/check-prerequisites.ps1 -Json
  py: scripts/python/check_prerequisites.py --json
---

## User Input
$ARGUMENTS

## Outline
1. Run {SCRIPT} from repo root...
```

### Frontmatter Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `description` | string | Yes | One-line description of the command purpose. |
| `handoffs` | array | No | Suggested next steps for the agent to present to the user. |
| `scripts.sh` | string | Yes* | Bash script command invoked by `{SCRIPT}` placeholder. |
| `scripts.ps` | string | Yes* | PowerShell script command invoked by `{SCRIPT}` placeholder. |
| `scripts.py` | string | Yes* | Python script command invoked by `{SCRIPT}` placeholder. |

*\*Note: Required if the `{SCRIPT}` placeholder is used in the body.*

Sources: [templates/commands/specify.md:1-11](), [templates/commands/tasks.md:1-15](), [templates/commands/plan.md:1-15](), [src/specify_cli/agents.py:105-144](), [src/specify_cli/agents.py:168-192]()

### Placeholder System

The `CommandRegistrar` replaces placeholders based on the target agent's configuration:

| Placeholder | Replaced With | Logic Provider |
|-------------|---------------|----------------|
| `{SCRIPT}` | Path from `scripts.sh/ps/py` | `CommandRegistrar._adjust_script_paths()` |
| `$ARGUMENTS` | Runtime user input placeholder | `CommandRegistrar.AGENT_CONFIGS[key]["args"]` |
| `__AGENT__` | Target agent key (e.g., `claude`) | Derived from `INTEGRATION_REGISTRY` |
| `__SPECKIT_COMMAND_*__` | Agent-specific slash command | `CommandRegistrar.render_markdown_command()` |

Sources: [src/specify_cli/agents.py:168-192](), [src/specify_cli/agents.py:24-45](), [src/specify_cli/agents.py:78-93](), [src/specify_cli/integrations/base.py:131-133]()

---

## Architecture: Command Registration

Spec Kit uses the `CommandRegistrar` and `IntegrationBase` to handle the diversity of 30+ AI agents. It maps agent keys to specific directory structures and file formats.

### Diagram: Registrar and Integration Mapping
This diagram shows how the code entities interact to place commands in the correct locations.

```mermaid
graph TD
    ["CommandRegistrar"] -- "reads" --> ["INTEGRATION_REGISTRY"]
    ["INTEGRATION_REGISTRY"] -- "instantiates" --> ["IntegrationBase"]

    subgraph "Integration Specializations"
        ["MarkdownIntegration"]
        ["TomlIntegration"]
        ["SkillsIntegration"]
    end

    ["IntegrationBase"] <|-- ["MarkdownIntegration"]
    ["IntegrationBase"] <|-- ["TomlIntegration"]
    ["IntegrationBase"] <|-- ["SkillsIntegration"]

    ["MarkdownIntegration"] -- "writes" --> ["AgentMDFile"]
    ["TomlIntegration"] -- "writes" --> ["AgentTOMLFile"]
    ["SkillsIntegration"] -- "writes" --> ["SKILL_md"]
```

Sources: [src/specify_cli/agents.py:24-45](), [src/specify_cli/integrations/base.py:1-12](), [src/specify_cli/integrations/base.py:102-116](), [src/specify_cli/integrations/copilot/__init__.py:94-114]()

### Skills vs. Commands Mode

Some integrations, like Copilot, support multiple layouts:
- **Skills Mode**: Uses a directory-per-command structure (e.g., `.github/skills/speckit-plan/SKILL.md`).
- **Commands Mode**: Uses flat files (e.g., `.github/agents/speckit-plan.agent.md`).

The `invoke_separator` (e.g., `.` vs `-`) is dynamically resolved based on the active mode.

Sources: [src/specify_cli/integrations/copilot/__init__.py:3-17](), [src/specify_cli/integrations/copilot/__init__.py:167-173](), [src/specify_cli/integrations/base.py:189-200]()

---

## Runtime Execution and Extension Hooks

At runtime, AI agents execute the instructions within the generated command files. These instructions include logic for running shell scripts and checking for extension hooks.

### Extension Hooks

Slash commands support a hook system defined in `.specify/extensions.yml`. Agents are instructed to check this file at specific lifecycle points:

- **Pre-Execution**: `hooks.before_specify`, `hooks.before_plan`, `hooks.before_tasks`, `hooks.before_implement`, `hooks.before_constitution`, `hooks.before_clarify`, `hooks.before_checklist`, `hooks.before_analyze`.
- **Post-Execution**: `hooks.after_plan`, `hooks.after_tasks`, `hooks.after_constitution`.

Hooks can be:
1. **Mandatory** (`optional: false`): The agent MUST execute the hook command (indicated by `EXECUTE_COMMAND`) and wait for the result before proceeding.
2. **Optional** (`optional: true`): The agent presents the hook command as a suggestion to the user.

Sources: [templates/commands/specify.md:23-53](), [templates/commands/plan.md:27-58](), [templates/commands/tasks.md:28-59](), [templates/commands/implement.md:19-50](), [templates/commands/constitution.md:42-73](), [templates/commands/clarify.md:23-54](), [templates/commands/checklist.md:49-80](), [templates/commands/analyze.md:19-50](), [templates/commands/plan.md:74-106](), [templates/commands/tasks.md:95-127]()

### Script Output Contract

Scripts like `check-prerequisites.sh` or `setup-plan.sh` are typically invoked with a `--json` flag. The agent is instructed to parse the resulting JSON to populate its internal state.

Example JSON mapping:
- `FEATURE_DIR`: Path to the current feature directory.
- `AVAILABLE_DOCS`: List of design artifacts (e.g., `plan.md`, `spec.md`, `research.md`) available for processing.
- `FEATURE_SPEC`: Path to the feature specification file.
- `IMPL_PLAN`: Path to the implementation plan file.
- `TASKS_TEMPLATE`: Path to the resolved tasks template.
- `BRANCH`: Current active feature branch.

Sources: [templates/commands/implement.md:3-6](), [templates/commands/plan.md:11-14](), [templates/commands/tasks.md:12-15](), [templates/commands/tasks.md:63-69](), [templates/commands/plan.md:62-64](), [templates/commands/specify.md:80-106](), [templates/commands/clarify.md:64-70](), [templates/commands/analyze.md:64-73]()

---

# Page: speckit.specify - Feature Specification

# speckit.specify - Feature Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bash/common.sh](scripts/bash/common.sh)
- [scripts/bash/create-new-feature.sh](scripts/bash/create-new-feature.sh)
- [scripts/powershell/common.ps1](scripts/powershell/common.ps1)
- [scripts/powershell/create-new-feature.ps1](scripts/powershell/create-new-feature.ps1)
- [templates/commands/analyze.md](templates/commands/analyze.md)
- [templates/commands/checklist.md](templates/commands/checklist.md)
- [templates/commands/clarify.md](templates/commands/clarify.md)
- [templates/commands/constitution.md](templates/commands/constitution.md)
- [templates/commands/implement.md](templates/commands/implement.md)
- [templates/commands/plan.md](templates/commands/plan.md)
- [templates/commands/specify.md](templates/commands/specify.md)
- [templates/commands/tasks.md](templates/commands/tasks.md)
- [tests/test_init_dir.py](tests/test_init_dir.py)
- [tests/test_timestamp_branches.py](tests/test_timestamp_branches.py)

</details>



`speckit.specify` is the entry point for the Spec-Driven Development (SDD) workflow. It transforms a natural language feature description into a structured feature environment, including a feature directory, a populated `spec.md` file, and a requirements quality checklist. This page covers the command's full execution sequence, the branch and directory naming algorithms, and the specification quality validation process.

For the subsequent commands that consume the spec produced by this command, see [speckit.plan](5.4) and [speckit.tasks](5.3).

---

## Invocation

The command is triggered with a natural language feature description passed as `$ARGUMENTS`:

```text
/speckit.specify Add user authentication with OAuth2 support
```

The text provided after the command identifier is treated as the primary feature description. The agent **MUST** consider this input before proceeding and should not ask the user to repeat it unless the command was empty. [templates/commands/specify.md:13-19](), [templates/commands/specify.md:57-58]()

---

## Execution Flow

**Diagram: speckit.specify execution sequence**

```mermaid
flowchart TD
    A["User invokes /speckit.specify DESCRIPTION"] --> B["Generate short name\n(2-4 words, action-noun)"]
    B --> C["Check .specify/init-options.json\nfor feature_numbering mode"]
    C --> D["Pre-Execution Hook Check\n(hooks.before_specify)"]
    D --> E["Run Branch/Feature Hook\n(if configured)"]
    E --> F["Resolve SPECIFY_FEATURE_DIRECTORY\n(Sequential or Timestamp)"]
    F --> G["Create Directory &\nCopy spec-template.md"]
    G --> H["Persist path to\n.specify/feature.json"]
    H --> I["Parse DESCRIPTION &\nExtract Key Concepts"]
    I --> J["Fill spec.md sections\nInsert [NEEDS CLARIFICATION] markers\n(max 3)"]
    J --> K["Create Spec Quality Checklist\n(checklists/requirements.md)"]
    K --> L{All checks pass?}
    L -->|"Yes"| M["Post-Execution Hook Check\n(hooks.after_specify)"]
    M --> N["Report: branch, spec path,\nchecklist results"]
    L -->|"Has NEEDS CLARIFICATION"| O["Request Clarification\n(Max 3 markers)"]
    O --> P["User responds"]
    P --> Q["Update spec.md\nand re-validate"]
    Q --> L
```

Sources: [templates/commands/specify.md:21-55](), [templates/commands/specify.md:56-107](), [templates/commands/specify.md:117-136](), [templates/commands/specify.md:139-160](), [templates/commands/specify.md:198-217]()

---

## Branch and Directory Generation

The command manages the initialization of the feature environment. While the agent handles the logic, it may trigger external hooks to perform git operations or use the built-in scripts like `create-new-feature.sh`.

### Feature Numbering Modes

The system supports two numbering strategies for directory and branch naming, determined by the `feature_numbering` (or legacy `branch_numbering`) value in `.specify/init-options.json`: [templates/commands/specify.md:86-92]()

1.  **Sequential (Default)**: Uses 3-digit padded integers (e.g., `003`). The system scans existing directories in `specs/` to find the next available number via `get_highest_from_specs`. [templates/commands/specify.md:89-91](), [scripts/bash/create-new-feature.sh:112-134](), [scripts/powershell/create-new-feature.ps1:53-69]()
2.  **Timestamp**: Uses a `YYYYMMDD-HHMMSS` prefix (e.g., `20260319-143022`). [templates/commands/specify.md:88-88](), [scripts/bash/create-new-feature.sh:56-58](), [scripts/powershell/create-new-feature.ps1:183-185]()

### Script Logic and Data Flow

The agent resolves the `SPECIFY_FEATURE_DIRECTORY` using a specific resolution order: [templates/commands/specify.md:83-91]()
1. Use explicit user-provided `SPECIFY_FEATURE_DIRECTORY` if available.
2. Auto-generate under `specs/` using the format `<prefix>-<short-name>`.

**Diagram: Feature Creation Data Flow**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserDesc["User Feature Description"]
        ShortName["Short Name\n(e.g. 'user-auth')"]
    end

    subgraph "Code Entity Space"
        Agent["AI Agent\n(speckit.specify)"]
        HookExec["HookExecutor\n(Extension Hooks)"]
        InitOpts[".specify/init-options.json"]
        FeatureJSON[".specify/feature.json"]
        SpecTemplate["templates/spec-template.md"]
        SpecFile["specs/NNN-short-name/spec.md"]
        BashScript["scripts/bash/create-new-feature.sh"]
        PWSHScript["scripts/powershell/create-new-feature.ps1"]
        CommonSH["scripts/bash/common.sh"]
    end

    UserDesc --> Agent
    Agent --> ShortName
    InitOpts --> Agent
    Agent --> HookExec
    HookExec -- "BRANCH_NAME" --> Agent
    Agent -- "mkdir -p" --> SpecFile
    SpecTemplate -- "copy" --> SpecFile
    Agent -- "write resolved path" --> FeatureJSON
    Agent -- "Optional Trigger" --> BashScript
    Agent -- "Optional Trigger" --> PWSHScript
    BashScript --> CommonSH
```

Sources: [templates/commands/specify.md:57-73](), [templates/commands/specify.md:81-93](), [templates/commands/specify.md:94-106](), [templates/commands/specify.md:23-54](), [scripts/bash/create-new-feature.sh:1-12](), [scripts/bash/common.sh:135-161]()

---

## Spec Population and Validation

### Content Generation
The agent populates `spec.md` by mapping the user's natural language description to the sections defined in the resolved `spec-template.md`. [templates/commands/specify.md:113-137]()

*   **User Scenarios**: Prioritized stories (P1, P2, P3) that are independently testable. [templates/commands/specify.md:130-132]()
*   **Functional Requirements**: Testable requirements using MUST/SHOULD terminology. [templates/commands/specify.md:133-135]()
*   **Success Criteria**: Measurable, technology-agnostic outcomes. [templates/commands/specify.md:136-138]()
*   **Assumptions**: Documentation of defaults used for unspecified details. [templates/commands/specify.md:123-127]()

### [NEEDS CLARIFICATION] Markers
If aspects of the description are unclear, the agent inserts up to **three** `[NEEDS CLARIFICATION: specific question]` markers. The agent is instructed to make informed guesses based on industry standards for ambiguities beyond this limit. [templates/commands/specify.md:122-129]()

### Quality Checklist
The agent generates a validation checklist at `SPECIFY_FEATURE_DIRECTORY/checklists/requirements.md` to ensure the spec meets SDD standards. [templates/commands/specify.md:141-160]()

| Category | Validation Items |
| :--- | :--- |
| **Content Quality** | Focuses on user value; avoids implementation details like specific libraries. [templates/commands/specify.md:146-147]() |
| **Completeness** | All mandatory sections filled; maximum 3 clarification markers. [templates/commands/specify.md:148-149]() |
| **Testability** | Every requirement is testable; success criteria are measurable. [templates/commands/specify.md:150-152]() |

---

## Extension Hooks

The `speckit.specify` workflow integrates with the modular extension system via `.specify/extensions.yml`. [templates/commands/specify.md:23-25]()

1.  **Pre-Execution Hooks (`hooks.before_specify`)**: Often used for branch creation. If a hook is mandatory (`optional: false`), the agent executes it and waits for the result before proceeding. [templates/commands/specify.md:43-53]()
2.  **Post-Execution Hooks (`hooks.after_specify`)**: Triggered after the spec and checklist are successfully written to disk. [templates/commands/specify.md:198-217]()

Hooks can be skipped if `enabled: false` is set in the extension configuration. [templates/commands/specify.md:27]()

---

## Outputs and Handoffs

Upon completion, the agent reports the resolved path to the **`spec.md`** file and the results of the **Quality Checklist**. The path is persisted to `.specify/feature.json` to allow downstream commands to locate the active feature. [templates/commands/specify.md:99-106](), [templates/commands/specify.md:219-224]()

**Diagram: Command Handoff Space**

```mermaid
flowchart TD
    subgraph "speckit.specify"
        SpecOut["spec.md created"]
        CheckOut["requirements.md created"]
    end

    subgraph "Handoff Logic"
        AgentSpecify["speckit.specify Agent"]
        AgentClarify["speckit.clarify Agent"]
        AgentPlan["speckit.plan Agent"]
    end

    AgentSpecify -- "Clarify Spec Requirements" --> AgentClarify
    AgentSpecify -- "Build Technical Plan" --> AgentPlan
    SpecOut --> AgentClarify
    SpecOut --> AgentPlan
```

The command defines primary handoffs in its frontmatter: [templates/commands/specify.md:3-11]()
*   **Clarify Spec Requirements**: Hands off to `speckit.clarify` if the user needs to resolve ambiguity. [templates/commands/specify.md:7-10]()
*   **Build Technical Plan**: Hands off to `speckit.plan` to begin architectural design. [templates/commands/specify.md:4-6]()

Sources: [templates/commands/specify.md:3-11](), [templates/commands/specify.md:219-224](), [scripts/bash/common.sh:163-184](), [scripts/bash/common.sh:135-161]()

---

# Page: speckit.tasks - Task Generation

# speckit.tasks - Task Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bash/check-prerequisites.sh](scripts/bash/check-prerequisites.sh)
- [scripts/bash/setup-tasks.sh](scripts/bash/setup-tasks.sh)
- [scripts/powershell/check-prerequisites.ps1](scripts/powershell/check-prerequisites.ps1)
- [scripts/powershell/setup-tasks.ps1](scripts/powershell/setup-tasks.ps1)
- [templates/commands/analyze.md](templates/commands/analyze.md)
- [templates/commands/checklist.md](templates/commands/checklist.md)
- [templates/commands/clarify.md](templates/commands/clarify.md)
- [templates/commands/constitution.md](templates/commands/constitution.md)
- [templates/commands/implement.md](templates/commands/implement.md)
- [templates/commands/plan.md](templates/commands/plan.md)
- [templates/commands/specify.md](templates/commands/specify.md)
- [templates/commands/tasks.md](templates/commands/tasks.md)
- [tests/test_setup_tasks.py](tests/test_setup_tasks.py)

</details>



`speckit.tasks` is the fifth command in the Spec Kit SDD workflow. It reads the design artifacts produced by `speckit.plan` — along with the feature spec from `speckit.specify` — and generates a fully structured, dependency-ordered `tasks.md` file that the `speckit.implement` command can execute directly. [templates/commands/tasks.md:2-11]()

This page covers the command's inputs, execution steps, output format, task ID conventions, phase organization, and parallelism markers.

---

## Role in the SDD Workflow

`speckit.tasks` bridges the design phase and the implementation phase. It translates the intent in `spec.md` (what to build) and the technical decisions in `plan.md` (how to build it) into a concrete, ordered checklist of implementation actions. [templates/commands/tasks.md:70-80]()

**Workflow position diagram:**

```mermaid
flowchart LR
  A["speckit.specify\n(spec.md)"] --> B["speckit.clarify\n(clarified spec.md)"]
  B --> C["speckit.plan\n(plan.md, data-model.md,\ncontracts/, research.md,\nquickstart.md)"]
  C --> D["speckit.tasks\n(tasks.md)"]
  D --> E["speckit.analyze\n(analysis report)"]
  D --> F["speckit.implement\n(working code)"]
```

Sources: [templates/commands/tasks.md:3-11]()

---

## Inputs and Prerequisites

### Prerequisites Script

The command begins by running the prerequisites check script to discover the feature directory and available documents: [templates/commands/tasks.md:12-15](), [templates/commands/tasks.md:63-63]()

| Platform   | Script invocation                                               |
|------------|-----------------------------------------------------------------|
| Bash/sh    | `scripts/bash/setup-tasks.sh --json`                            |
| PowerShell | `scripts/powershell/setup-tasks.ps1 -Json`                      |
| Python     | `scripts/python/setup_tasks.py --json`                          |

The script validates that the environment is ready for task generation by ensuring `plan.md` and `spec.md` exist in the `FEATURE_DIR`. [templates/commands/tasks.md:65-67](), [scripts/powershell/setup-tasks.ps1:35-47]()

The JSON output provides key values consumed by the rest of the command:
- `FEATURE_DIR`: Absolute path to the feature's directory under `specs/`. [templates/commands/tasks.md:63-63](), [scripts/powershell/setup-tasks.ps1:75-75]()
- `TASKS_TEMPLATE_CONTENT`: The composed content of the task template resolved from the override stack. [templates/commands/tasks.md:82-82](), [scripts/powershell/setup-tasks.ps1:78-78]()
- `AVAILABLE_DOCS`: List of documents that exist in `FEATURE_DIR` (e.g., `research.md`, `data-model.md`). [templates/commands/tasks.md:63-63](), [scripts/powershell/setup-tasks.ps1:76-76]()

Sources: [templates/commands/tasks.md:12-15](), [templates/commands/tasks.md:62-69](), [templates/commands/tasks.md:82-82](), [scripts/powershell/setup-tasks.ps1:28-80](), [scripts/bash/check-prerequisites.sh:182-201]()

### Document Inputs

Once `FEATURE_DIR` is known, the command loads design documents in two tiers: [templates/commands/tasks.md:65-69]()

| Document              | Tier     | Purpose in task generation                              |
|-----------------------|----------|---------------------------------------------------------|
| `plan.md`             | Required | Tech stack, libraries, project structure. [templates/commands/tasks.md:66-66]() |
| `spec.md`             | Required | User stories with priorities (P1, P2, P3…). [templates/commands/tasks.md:66-66]() |
| `data-model.md`       | Optional | Entities — mapped to user stories. [templates/commands/tasks.md:67-67]() |
| `contracts/`          | Optional | Interface contracts — mapped to user stories. [templates/commands/tasks.md:67-67]() |
| `research.md`         | Optional | Architectural decisions — used for setup tasks. [templates/commands/tasks.md:67-67]() |
| `quickstart.md`       | Optional | Test scenarios — referenced in Polish phase. [templates/commands/tasks.md:67-67]() |
| `constitution.md`     | Optional | Project principles and governance constraints. [templates/commands/tasks.md:68-68]() |

Sources: [templates/commands/tasks.md:65-80]()

**Natural Language to Code Entity Space: Artifact Discovery**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Generate tasks for my feature'"]
    end

    subgraph "Code Entity Space"
        TasksCmd["templates/commands/tasks.md"]
        BashSetup["scripts/bash/setup-tasks.sh"]
        PSSetup["scripts/powershell/setup-tasks.ps1"]
        CommonPS["scripts/powershell/common.ps1"]
        
        TasksCmd -- "invokes" --> BashSetup
        TasksCmd -- "invokes" --> PSSetup
        PSSetup -- "calls Get-FeaturePathsEnv" --> CommonPS
        PSSetup -- "returns JSON" --> FEATURE_DIR["FEATURE_DIR"]
        FEATURE_DIR -- "contains" --> PlanMD["plan.md"]
        FEATURE_DIR -- "contains" --> SpecMD["spec.md"]
        PSSetup -- "calls Resolve-TemplateContent" --> TASKS_TEMPLATE_CONTENT["TASKS_TEMPLATE_CONTENT"]
    end

    UserIntent -- "Slash Command /speckit.tasks" --> TasksCmd
```

Sources: [templates/commands/tasks.md:12-15](), [templates/commands/tasks.md:62-69](), [scripts/powershell/setup-tasks.ps1:25-80](), [scripts/powershell/common.ps1:1-10]()

---

## Execution Workflow

The command follows sequential steps:

1. **Run setup script**: Obtain `FEATURE_DIR`, `TASKS_TEMPLATE_CONTENT`, and `AVAILABLE_DOCS`. [templates/commands/tasks.md:63-63]()
2. **Check Extension Hooks**: Check for `hooks.before_tasks` in `.specify/extensions.yml`. [templates/commands/tasks.md:28-36]()
3. **Load design documents**: Read required and optional documents from `FEATURE_DIR`. [templates/commands/tasks.md:65-69]()
4. **Execute task generation workflow**:
    - Extract tech stack from `plan.md`. [templates/commands/tasks.md:72-72]()
    - Extract user stories and priorities (P1, P2, etc.) from `spec.md`. [templates/commands/tasks.md:73-73]()
    - Map `data-model.md` entities and `contracts/` to specific stories. [templates/commands/tasks.md:74-75]()
    - Generate dependency graph and parallel execution examples. [templates/commands/tasks.md:78-79]()
5. **Generate `tasks.md`**: Use `TASKS_TEMPLATE_CONTENT` as the base structure. [templates/commands/tasks.md:82-82]()
6. **Check Post-Execution Hooks**: Check for `hooks.after_tasks` in `.specify/extensions.yml`. [templates/commands/tasks.md:99-107]()

Sources: [templates/commands/tasks.md:26-128]()

---

## Task Format

Every task in `tasks.md` must follow a strict checklist format. Deviations are considered format violations. [templates/commands/tasks.md:89-90](), [templates/commands/tasks.md:137-137]()

### Format Specification

```text
- [ ] [TaskID] [P?] [Story?] Description with file path
```

| Component       | Required?                              | Details                                                                                   |
|-----------------|----------------------------------------|-------------------------------------------------------------------------------------------|
| `- [ ]`         | Always                                 | Standard Markdown checkbox. [templates/commands/tasks.md:89-89]()                        |
| `TaskID`        | Always                                 | Sequential integer with `T` prefix: `T001`, `T002`, `T003`…                               |
| `[P]`           | Only if parallelizable                 | Task operates on different files with no dependencies on incomplete tasks. [templates/commands/tasks.md:92-92]() |
| `[Story]`       | Required in User Story phases only     | Maps task to a user story: `[US1]`, `[US2]`, `[US3]`…                                     |
| Description     | Always                                 | Clear action statement with exact file path. [templates/commands/tasks.md:90-90]()         |

Sources: [templates/commands/tasks.md:89-92]()

---

## Phase Organization

`tasks.md` is organized into a fixed sequence of phases to ensure logical build-up. [templates/commands/tasks.md:82-88]()

**Task Generation Logic: Phase Mapping**

```mermaid
graph TD
    subgraph "Design Inputs"
        PlanMD["plan.md"]
        SpecMD["spec.md"]
        ResearchMD["research.md"]
        DataModelMD["data-model.md"]
    end

    subgraph "Generated tasks.md Phases"
        Phase1["Phase 1: Setup\n(Initializes Project)"]
        Phase2["Phase 2: Foundational\n(Shared Infra)"]
        Phase3["Phase 3+: User Story Phases\n(Ordered by Priority)"]
        PhaseN["Final Phase: Polish\n(Refactoring/Security)"]
    end

    ResearchMD -- "defines decisions" --> Phase1
    PlanMD -- "defines tech stack" --> Phase2
    DataModelMD -- "maps entities" --> Phase3
    SpecMD -- "defines P1 stories" --> Phase3
    SpecMD -- "defines P2 stories" --> Phase3
```

Sources: [templates/commands/tasks.md:72-77](), [templates/commands/tasks.md:84-88]()

### Phase Definitions

| Phase           | Story Label | Description                                                                 |
|-----------------|-------------|-----------------------------------------------------------------------------|
| Phase 1: Setup  | None        | Project initialization, directory creation, tooling configuration. [templates/commands/tasks.md:84-84]() |
| Phase 2: Foundational | None  | Shared infrastructure that must be complete before any user story begins. [templates/commands/tasks.md:85-85]() |
| Phase 3+: User Story n | `[USn]` | One phase per user story, in priority order from `spec.md` (P1 → P2 → P3…). [templates/commands/tasks.md:86-87]() |
| Phase N: Polish | None        | Documentation, refactoring, performance, security, cross-cutting concerns. [templates/commands/tasks.md:88-88]() |

Sources: [templates/commands/tasks.md:82-88]()

---

## User Story Organization

Tasks are organized by user story so that each story can be implemented, tested, and delivered as an independent increment. [templates/commands/tasks.md:77-80]() Each User Story phase contains:

| Section                 | Contents                                                    |
|-------------------------|-------------------------------------------------------------|
| **Goal**                | Brief description of what this story delivers. [templates/commands/tasks.md:87-87]() |
| **Independent Test**    | How to verify this story works in isolation. [templates/commands/tasks.md:87-87]() |
| **Tests** (optional)    | Generated only if requested. [templates/commands/tasks.md:87-87]() |
| **Implementation**      | Specific tasks with file paths. [templates/commands/tasks.md:87-87]() |

Sources: [templates/commands/tasks.md:87-87]()

---

## Output: `tasks.md`

The generated file is written to the feature directory. [templates/commands/tasks.md:131-131]() The command provides a completion report with:

- Total task count. [templates/commands/tasks.md:132-132]()
- Task count per user story. [templates/commands/tasks.md:133-133]()
- Parallel opportunities identified via the `[P]` marker. [templates/commands/tasks.md:134-134]()
- Suggested MVP scope (typically User Story 1). [templates/commands/tasks.md:136-136]()
- Format validation: Confirming ALL tasks follow the checklist format (checkbox, ID, labels, file paths). [templates/commands/tasks.md:137-137]()

Sources: [templates/commands/tasks.md:129-141]()

---

## Handoffs

After `speckit.tasks` completes, the command provides two handoff options: [templates/commands/tasks.md:3-11]()

| Handoff label            | Next command        | Action                                           |
|--------------------------|---------------------|--------------------------------------------------|
| Analyze For Consistency  | `speckit.analyze`   | Runs a project analysis for consistency. [templates/commands/tasks.md:4-7]() |
| Implement Project        | `speckit.implement` | Begins implementation in phases. [templates/commands/tasks.md:8-11]() |

Sources: [templates/commands/tasks.md:3-11]()

---

# Page: Other Commands

# Other Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/agentic-bugfix.md](docs/reference/agentic-bugfix.md)
- [docs/reference/agentic-sdd.md](docs/reference/agentic-sdd.md)
- [docs/reference/overview.md](docs/reference/overview.md)
- [extensions/assess/README.md](extensions/assess/README.md)
- [extensions/assess/commands/speckit.assess.decide.md](extensions/assess/commands/speckit.assess.decide.md)
- [extensions/assess/commands/speckit.assess.define.md](extensions/assess/commands/speckit.assess.define.md)
- [extensions/assess/commands/speckit.assess.intake.md](extensions/assess/commands/speckit.assess.intake.md)
- [extensions/assess/commands/speckit.assess.research.md](extensions/assess/commands/speckit.assess.research.md)
- [extensions/assess/commands/speckit.assess.shape.md](extensions/assess/commands/speckit.assess.shape.md)
- [extensions/assess/extension.yml](extensions/assess/extension.yml)
- [extensions/bug/README.md](extensions/bug/README.md)
- [extensions/bug/commands/speckit.bug.assess.md](extensions/bug/commands/speckit.bug.assess.md)
- [extensions/bug/commands/speckit.bug.fix.md](extensions/bug/commands/speckit.bug.fix.md)
- [extensions/bug/commands/speckit.bug.test.md](extensions/bug/commands/speckit.bug.test.md)
- [extensions/bug/extension.yml](extensions/bug/extension.yml)
- [templates/checklist-template.md](templates/checklist-template.md)
- [templates/commands/converge.md](templates/commands/converge.md)
- [templates/commands/taskstoissues.md](templates/commands/taskstoissues.md)
- [tests/extensions/assess/__init__.py](tests/extensions/assess/__init__.py)
- [tests/extensions/assess/test_assess_extension.py](tests/extensions/assess/test_assess_extension.py)
- [tests/extensions/bug/__init__.py](tests/extensions/bug/__init__.py)
- [tests/extensions/bug/test_bug_extension.py](tests/extensions/bug/test_bug_extension.py)
- [tests/test_command_template_py_scripts.py](tests/test_command_template_py_scripts.py)

</details>



This page documents the remaining `/speckit.*` slash commands that support the Spec-Driven Development (SDD) workflow. These commands handle project governance, technical planning, implementation execution, quality assurance, codebase convergence, and the assessment pipeline for new ideas.

## Command Overview

The commands documented here fall into seven functional categories:

| Command | Category | Purpose | Primary Artifacts |
|---------|----------|---------|-------------------|
| `/speckit.constitution` | Foundation | Define project principles and governance | `.specify/memory/constitution.md` |
| `/speckit.clarify` | Planning | Resolve underspecified areas in requirements | `spec.md` (Clarifications) |
| `/speckit.plan` | Planning | Generate technical design and architecture | `plan.md`, `research.md`, `data-model.md` |
| `/speckit.analyze` | Quality | Cross-artifact consistency and coverage analysis | Analysis Report |
| `/speckit.checklist` | Quality | Generate "Unit Tests for English" (requirements validation) | `checklists/*.md` |
| `/speckit.implement` | Execution | Execute the task list and generate code | Application Code, Tests |
| `/speckit.converge` | Execution | Sync codebase state back to feature intent (v0.11.2+) | `tasks.md` (Convergence Phase) |
| `/speckit.taskstoissues` | Integration | Export tasks to GitHub Issues | GitHub Issues |
| `/speckit.assess.*` | Discovery | Five-stage pipeline to evaluate ideas before SDD (v0.13+) | `.specify/assessments/<slug>/` |
| `/speckit.bug.*` | Maintenance | Bug triage extension (assess, fix, test) | Bug reports and fixes |

**Sources:** [docs/reference/overview.md:41-55](), [docs/reference/agentic-sdd.md:14-114](), [templates/commands/taskstoissues.md:1-3](), [templates/commands/converge.md:1-2](), [extensions/assess/README.md:1-20]()

---

## Technical Data Flow

The following diagram bridges the **Natural Language Space** (User Intent) to the **Code Entity Space** (Templates and Scripts).

### Command Execution Architecture

```mermaid
graph TD
    User["User Input ($ARGUMENTS)"]
    Template["Command Template<br/>(e.g., converge.md)"]
    PrereqScript["check-prerequisites.sh / .ps1 / check_prerequisites.py"]
    Context["Feature Context<br/>(spec.md, plan.md, tasks.md)"]
    Agent["AI Agent Execution"]

    User --> Template
    Template -->|"1. Run {SCRIPT}"| PrereqScript
    PrereqScript -->|"2. Return JSON"| Agent
    Agent -->|"3. Load"| Context
    Agent -->|"4. Execute"| Logic["Command Logic<br/>(Goal / Outline)"]

    subgraph "Code Entities"
        Template
        PrereqScript
        Test["test_command_template_py_scripts.py"]
    end
```

**Sources:** [templates/commands/converge.md:3-7](), [templates/commands/taskstoissues.md:4-8](), [tests/test_command_template_py_scripts.py:76-84]()

---

## `/speckit.constitution` - Project Principles

### Implementation Detail
The constitution is the "North Star" for the AI agent. It defines the guiding principles that every later phase is evaluated against [docs/reference/agentic-sdd.md:14-16]().

- **File Path**: `.specify/memory/constitution.md`.
- **Function**: Keeps dependent templates in sync and provides project governance constraints [docs/reference/agentic-sdd.md:16-17]().
- **Usage**: Run once up front and update whenever principles change [docs/reference/agentic-sdd.md:16-17]().

**Sources:** [docs/reference/agentic-sdd.md:14-20]()

---

## `/speckit.clarify` - Specification Refinement

### Implementation Detail
This command asks targeted questions about underspecified areas of the current spec and encodes answers back into `spec.md` [docs/reference/agentic-sdd.md:32-34]().

- **Constraint**: Asks up to five targeted questions [docs/reference/agentic-sdd.md:32-33]().
- **Quality Gate**: Prevents designing on top of ambiguity. It may also update the evaluated state of `checklists/requirements.md` [docs/reference/agentic-sdd.md:40-43]().

**Sources:** [docs/reference/agentic-sdd.md:32-43]()

---

## `/speckit.plan` - Technical Design

### Implementation Detail
The planning command transitions from requirements to technical architecture, architecture, and technical constraints [docs/reference/agentic-sdd.md:44-46]().

- **Artifacts**: Generates design artifacts from the specification [docs/reference/agentic-sdd.md:44-45]().
- **Prerequisites**: Requires `/speckit.specify` to be run first [docs/reference/agentic-sdd.md:5-5]().

**Sources:** [docs/reference/agentic-sdd.md:44-50]()

---

## `/speckit.analyze` - Cross-Artifact Analysis

### Implementation Detail
A **read-only** command that performs consistency and quality analysis across `spec.md`, `plan.md`, and `tasks.md` [docs/reference/agentic-sdd.md:78-80]().

- **Logic**: Reports conflicts, gaps, and ambiguities without editing files [docs/reference/agentic-sdd.md:80-81]().
- **Remediation**: Suggests remediations for the user to approve at the source (e.g., fixing `spec.md` via `/speckit.specify`) [docs/reference/agentic-sdd.md:85-86]().

**Sources:** [docs/reference/agentic-sdd.md:78-87]()

---

## `/speckit.implement` - Execution

### Implementation Detail
Executes the tasks in `tasks.md` in dependency order, respecting parallel markers [docs/reference/agentic-sdd.md:88-90]().

- **Quality Gates**: Reads checklist checkbox state as a gate before execution. It must not modify these markers [docs/reference/agentic-sdd.md:91-93]().
- **Scoping**: Large features can be scoped via arguments to avoid overwhelming the agent context [docs/reference/agentic-sdd.md:99-101]().

**Sources:** [docs/reference/agentic-sdd.md:88-110]()

---

## `/speckit.converge` - Intent Synchronization

### Implementation Detail
Assesses the codebase against the feature's `spec.md`, `plan.md`, and `tasks.md` to identify unmet work [templates/commands/converge.md:59-64]().

- **Operating Constraint**: It is **APPEND-ONLY**. It MUST NOT modify existing tasks, code, or other artifacts [templates/commands/converge.md:73-80]().
- **Gap Classification**: Findings are classified as `missing`, `partial`, `contradicts`, or `unrequested` [templates/commands/converge.md:148-157]().
- **Prerequisite**: Requires `tasks.md` to have been produced and `implement` to have run [templates/commands/converge.md:65-66]().

**Sources:** [templates/commands/converge.md:1-168]()

---

## `/speckit.checklist` - Quality Validation

### The "Unit Tests for English" Concept
Generates a quality checklist to ensure the spec itself is complete, clear, and consistent [docs/reference/agentic-sdd.md:52-54]().

- **Reviewer Ownership**: Custom checklists are reviewer-owned. `[x]` means the reviewer (not the agent) satisfied the requirements-quality criterion [templates/checklist-template.md:8-9]().
- **Implementation Gate**: `/speckit.implement` reads these markers as a gate [templates/checklist-template.md:41-41]().

**Sources:** [docs/reference/agentic-sdd.md:52-68](), [templates/checklist-template.md:1-45]()

---

## `/speckit.taskstoissues` - GitHub Integration

### Implementation Detail
Converts existing tasks into actionable, dependency-ordered GitHub issues [templates/commands/taskstoissues.md:2-3]().

- **Deduplication**: Fetches existing issues using the GitHub MCP server (`list_issues`) to match against task IDs (e.g., `T001`) before creation [templates/commands/taskstoissues.md:67-67]().
- **Constraint**: Only proceeds if the Git remote is a GitHub URL [templates/commands/taskstoissues.md:64-65]().

**Sources:** [templates/commands/taskstoissues.md:1-76]()

---

## `/speckit.assess` - Idea Assessment Pipeline

Added in v0.13, this extension provides a five-stage "discovery track" to evaluate ideas before SDD [extensions/assess/README.md:1-5]().

### Pipeline Stages
Each stage produces a specific artifact under `.specify/assessments/<slug>/`:

1. **`intake`**: Capture raw ideas (text, URL, codebase) [extensions/assess/commands/speckit.assess.intake.md:7-9]().
2. **`research`**: Gather evidence and "Evidence Against the Idea" [extensions/assess/commands/speckit.assess.research.md:7-9]().
3. **`define`**: Define the problem, goals, and success metrics [extensions/assess/commands/speckit.assess.define.md:7-9]().
4. **`shape`**: Outline 2–3 concept-level options with appetite [extensions/assess/commands/speckit.assess.shape.md:7-9]().
5. **`decide`**: Render a verdict (go/clarify/kill) [extensions/assess/README.md:40-40]().

### URL Trust Policy
`intake` and `research` apply a strict policy:
- **Refuse**: Loopback, RFC1918 private space, and cloud metadata endpoints [extensions/assess/commands/speckit.assess.intake.md:61-65]().
- **Allowlist**: Widely-used public sources like `github.com` or `linear.app` [extensions/assess/commands/speckit.assess.intake.md:67-67]().

**Sources:** [extensions/assess/README.md:1-105](), [extensions/assess/commands/speckit.assess.intake.md:1-72](), [extensions/assess/commands/speckit.assess.research.md:37-43]()

---

## Entity Relationship Diagram

This diagram maps the relationships between the commands and the specific files they interact with in the codebase.

```mermaid
erDiagram
    CONSTITUTION_CMD ||--|| CONSTITUTION_MD : "manages"
    CLARIFY_CMD ||--|| SPEC_MD : "refines"
    PLAN_CMD ||--|| PLAN_MD : "generates"
    CHECKLIST_CMD ||--o{ CHECKLIST_FILES : "generates"
    ANALYZE_CMD ||--|| SPEC_MD : "reads"
    ANALYZE_CMD ||--|| PLAN_MD : "reads"
    ANALYZE_CMD ||--|| TASKS_MD : "reads"
    IMPLEMENT_CMD ||--|| TASKS_MD : "executes"
    CONVERGE_CMD ||--|| TASKS_MD : "appends to"
    ASSESS_INTAKE_CMD ||--|| INTAKE_MD : "creates"
    TASKS_TO_ISSUES_CMD ||--|| TASKS_MD : "parses"

    CONSTITUTION_MD {
        string principles
    }
    SPEC_MD {
        string requirements
        string clarifications
    }
    TASKS_MD {
        string task_list
        string phase_numbering
    }
    INTAKE_MD {
        string slug
        string raw_idea
    }
```

**Sources:** [docs/reference/agentic-sdd.md:14-114](), [templates/commands/converge.md:92-99](), [extensions/assess/commands/speckit.assess.intake.md:7-9](), [templates/checklist-template.md:7-9]()

---

# Page: AI Agent Integration

# AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/agent_request.yml](.github/ISSUE_TEMPLATE/agent_request.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/reference/integrations.md](docs/reference/integrations.md)
- [extensions/agent-context/agent-context-defaults.json](extensions/agent-context/agent-context-defaults.json)
- [integrations/catalog.json](integrations/catalog.json)
- [pyproject.toml](pyproject.toml)
- [src/specify_cli/__init__.py](src/specify_cli/__init__.py)
- [src/specify_cli/integrations/__init__.py](src/specify_cli/integrations/__init__.py)
- [tests/integrations/test_registry.py](tests/integrations/test_registry.py)
- [tests/test_agent_config_consistency.py](tests/test_agent_config_consistency.py)

</details>



Spec Kit integrates with 30+ different AI coding assistants by managing agent-specific directory structures, command file formats, and synchronization scripts. This integration is driven by a centralized registry and a modular class hierarchy that defines how the `specify` CLI should initialize projects for each supported assistant.

---

## Integration Registry and Supported Agents

The system uses a dynamic `INTEGRATION_REGISTRY` managed in the `src/specify_cli/integrations/` package. Every supported agent (e.g., Claude, Copilot, Gemini, Hermes, Zed, Shai, Command Code) is implemented as a self-contained subpackage that registers an instance of `IntegrationBase`.

**Diagram: Integration Registration Architecture**

```mermaid
graph TD
    subgraph "Registry_Core [src/specify_cli/integrations/__init__.py]"
        REG["INTEGRATION_REGISTRY"]
        REG_FUNC["_register(integration)"]
    end

    subgraph "Built_in_Integrations [src/specify_cli/integrations/]"
        CL["ClaudeIntegration"]
        CO["CopilotIntegration"]
        GE["GeminiIntegration"]
        ZE["ZedIntegration"]
        HE["HermesIntegration"]
        SH["ShaiIntegration"]
        CC["CommandCodeIntegration"]
    end

    CL -- "Registers" --> REG_FUNC
    CO -- "Registers" --> REG_FUNC
    GE -- "Registers" --> REG_FUNC
    ZE -- "Registers" --> REG_FUNC
    HE -- "Registers" --> REG_FUNC
    SH -- "Registers" --> REG_FUNC
    CC -- "Registers" --> REG_FUNC
    REG_FUNC -- "Populates" --> REG
```

The registry maps a unique integration key (matching the CLI tool name) to its implementation instance [src/specify_cli/integrations/__init__.py:16-29](). This registry is populated by `_register_builtins()` which imports and initializes standard integrations, including `Command Code` added in v0.16.2 [src/specify_cli/integrations/__init__.py:59](), `Hermes Agent` added in v0.8.17 [src/specify_cli/integrations/__init__.py:70](), `Zed` [src/specify_cli/integrations/__init__.py:87](), and `Shai` [src/specify_cli/integrations/__init__.py:82]().

For details on the registry structure and the distinction between CLI, IDE, and Skills-based agents, see [Integration Registry and Supported Agents](#6.1).

Sources: [src/specify_cli/integrations/__init__.py:1-130](), [docs/reference/integrations.md:7-40](), [AGENTS.md:27-49]()

---

## Agent Directory Structures

Spec Kit supports a diverse set of directory conventions required by different agents. When `specify init --integration <agent>` is run, the CLI creates the appropriate hierarchy based on the integration's `config`.

**Diagram: Mapping Project Space to Agent Command Space**

```mermaid
graph TD
    subgraph "Project_Root"
        DOT_SPEC[".specify/"]
        DOT_SPEC --> SCRIPTS["scripts/update-agent-context.sh"]
        DOT_SPEC --> TEMPLATES["templates/commands/"]
    end

    subgraph "Agent_Spaces"
        CLAUDE[".claude/skills/"]
        WINDSURF[".windsurf/rules/"]
        KIMI[".kimi-code/skills/"]
        ZED[".zed/rules/"]
        COPILOT[".github/agents/"]
        HERMES["~/.hermes/skills/"]
        CC[".commandcode/skills/"]
    end

    SCRIPTS -- "Updates Context" --> CLAUDE_MD["CLAUDE.md"]
    SCRIPTS -- "Updates Context" --> GEMINI_MD["GEMINI.md"]
    
    TEMPLATES -- "Scaffolds Logic" --> CLAUDE
    TEMPLATES -- "Scaffolds Logic" --> WINDSURF
    TEMPLATES -- "Scaffolds Logic" --> KIMI
    TEMPLATES -- "Scaffolds Logic" --> ZED
    TEMPLATES -- "Scaffolds Logic" --> COPILOT
    TEMPLATES -- "Scaffolds Logic" --> HERMES
    TEMPLATES -- "Scaffolds Logic" --> CC
```

The `IntegrationBase` and its subclasses define where commands are stored via the `config["folder"]` and `registrar_config["dir"]` attributes [AGENTS.md:103-116](). While most agents use project-local directories, `HermesIntegration` installs skills globally into `~/.hermes/skills/` [docs/reference/integrations.md:27](). `Command Code` installs into `.commandcode/skills/` [docs/reference/integrations.md:17]().

For a full list of directory mappings and format types (Markdown, TOML, YAML, Skills), see [Agent Directory Structures](#6.2).

Sources: [AGENTS.md:77-150](), [docs/reference/integrations.md:7-40](), [tests/integrations/test_registry.py:77-85]()

---

## Agent Context Management

Spec Kit uses specialized scripts to keep the AI agent informed about the project state. The `update-agent-context` scripts parse project metadata and update agent-specific "memory" files like `CLAUDE.md` or `GEMINI.md`.

Project metadata is synchronized by these scripts to ensure the agent understands the active feature branch and technology stack. The toolkit provides a bundled `agent-context` extension to manage these files [AGENTS.md:23](). Context updates often include managed sections bounded by `SPECKIT START` and `SPECKIT END` markers to allow Spec Kit to safely update files without overwriting user notes.

For details on the synchronization logic and the managed context markers, see [Agent Context Management](#6.3).

Sources: [AGENTS.md:23-25](), [pyproject.toml:45](), [docs/reference/integrations.md:32]()

---

## Runtime Events System

Introduced in v0.14, the runtime events layer allows integrations to handle lifecycle hooks natively. The system maps canonical Spec Kit events (e.g., `session_start`, `pre_tool_use`, `post_tool_use`, `session_end`, `user_prompt_submit`, `stop`) to agent-specific native events.

Integrations register these hooks to trigger specific behaviors, such as cleaning up temporary files or updating context immediately after a tool execution. The `events.py` dispatcher handles the routing of these signals to the registered integration handlers.

For details on `CANONICAL_EVENTS` and the `events.py` dispatcher, see [Runtime Events System](#6.4).

Sources: [CHANGELOG.md:68](), [README.md:71-77]()

---

## Integration Lifecycle and Formats

Spec Kit uses a class-based approach to handle different command formats. The system supports four primary integration strategies:

*   **MarkdownIntegration**: Standard format using Markdown files for agents like `kilocode` or `auggie` [AGENTS.md:81]().
*   **TomlIntegration**: Used by agents like `gemini` and `tabnine` to store commands in TOML format [AGENTS.md:82]().
*   **YamlIntegration**: Used for agents like `goose` that consume YAML recipe files [AGENTS.md:83]().
*   **SkillsIntegration**: Used for agents where commands are installed as `SKILL.md` files within unique subdirectories, such as `Claude`, `Codex`, `Kimi`, or `Command Code` [AGENTS.md:84]().

The `IntegrationManifest` class records every file an integration installs, ensuring that `specify integration uninstall` is reliable and does not clobber user-modified files [AGENTS.md:51-68]().

For details, see [Integration Registry and Supported Agents](#6.1).

Sources: [AGENTS.md:51-85](), [src/specify_cli/integrations/__init__.py:1-130](), [docs/reference/integrations.md:7-40]()

---

## Adding a New Agent

The integration system is designed for extensibility. Adding a new agent involves creating a subpackage that inherits from the appropriate base class and updating the registration logic.

1.  **Choose a Base Class**: Select `MarkdownIntegration`, `TomlIntegration`, `YamlIntegration`, or `SkillsIntegration` [AGENTS.md:77-86]().
2.  **Subpackage Creation**: Create `src/specify_cli/integrations/<package_dir>/__init__.py`. Use Python-safe identifiers for the directory name [AGENTS.md:89-92]().
3.  **Define Configuration**: Set `key`, `config`, and `registrar_config` class attributes [AGENTS.md:101-117]().
4.  **Registration**: Import the new class and call `_register()` in `src/specify_cli/integrations/__init__.py` [src/specify_cli/integrations/__init__.py:19-29]().

For a step-by-step guide, see [Adding a New Agent](#6.5).

Sources: [AGENTS.md:13-25](), [AGENTS.md:75-150](), [src/specify_cli/integrations/__init__.py:37-128]()

---

# Page: Integration Registry and Supported Agents

# Integration Registry and Supported Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/agent_request.yml](.github/ISSUE_TEMPLATE/agent_request.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [docs/reference/integrations.md](docs/reference/integrations.md)
- [extensions/agent-context/agent-context-defaults.json](extensions/agent-context/agent-context-defaults.json)
- [integrations/catalog.json](integrations/catalog.json)
- [src/specify_cli/catalogs.py](src/specify_cli/catalogs.py)
- [src/specify_cli/integrations/__init__.py](src/specify_cli/integrations/__init__.py)
- [src/specify_cli/integrations/catalog.py](src/specify_cli/integrations/catalog.py)
- [src/specify_cli/integrations/hermes/__init__.py](src/specify_cli/integrations/hermes/__init__.py)
- [src/specify_cli/integrations/kimi/__init__.py](src/specify_cli/integrations/kimi/__init__.py)
- [tests/integrations/test_integration_catalog.py](tests/integrations/test_integration_catalog.py)
- [tests/integrations/test_integration_hermes.py](tests/integrations/test_integration_hermes.py)
- [tests/integrations/test_integration_kimi.py](tests/integrations/test_integration_kimi.py)
- [tests/integrations/test_registry.py](tests/integrations/test_registry.py)
- [tests/integrations/test_skill_frontmatter_quoting.py](tests/integrations/test_skill_frontmatter_quoting.py)
- [tests/test_agent_config_consistency.py](tests/test_agent_config_consistency.py)

</details>



This page documents the Spec Kit integration architecture, which manages connections to over 30 AI coding assistants. It covers the `INTEGRATION_REGISTRY` structure, the base class hierarchy for different agent types, the dual-catalog system (built-in and community) used for discovery, and the distinction between CLI-based, IDE-based, and Skills-based agents. This includes the Command Code integration (v0.16.2), Hermes Agent integration (v0.8.17), Zed integration (v0.11.0), and Shai integration.

---

## The Integration Registry

The `INTEGRATION_REGISTRY` is the central source of truth for all active AI integrations [src/specify_cli/integrations/__init__.py:16](). It is a dictionary that maps a unique integration key (e.g., `"claude"`, `"copilot"`, `"gemini"`) to an instance of an `IntegrationBase` subclass.

### Registration Lifecycle
Integrations are registered during the package initialization phase. The `_register_builtins()` function imports and instantiates all standard integrations, ensuring that their hyphenated keys (matching CLI binary names for tools like `kiro-cli` or `cursor-agent`) are used for user-facing commands [src/specify_cli/integrations/__init__.py:40-127](). The registry enforces uniqueness and non-empty keys through the `_register` helper [src/specify_cli/integrations/__init__.py:19-30]().

**Sources:** [src/specify_cli/integrations/__init__.py:1-130](), [tests/integrations/test_registry.py:104-134](), [src/specify_cli/integrations/__init__.py:19-30]()

---

## Integration Architecture

All integrations inherit from `IntegrationBase`, which defines the contract for setup, teardown, and command dispatch.

### Base Class Hierarchy

Spec Kit uses specialized base classes to handle the diverse conventions and file formats required by different AI agents:

| Base Class | Purpose | Key Agents |
|---|---|---|
| `MarkdownIntegration` | Standard Markdown files with YAML frontmatter. | Claude, Cursor, Windsurf, Roo, Zed, OMP, Shai, CodeBuddy |
| `TomlIntegration` | Structured TOML files with `description` and `prompt` keys. | Gemini, Tabnine |
| `YamlIntegration` | Structured YAML recipe files. | Goose |
| `SkillsIntegration` | Directory-per-command structure with `SKILL.md` files. | Codex, Kimi, Trae, Devin, Hermes, Agy, Lingma, Command Code |

### Command Code Integration (v0.16.2)
The `CommandCodeIntegration` is a `SkillsIntegration` that installs skills into `.commandcode/skills/` [docs/reference/integrations.md:17](). It is registered under the `command-code` key [src/specify_cli/integrations/__init__.py:99]().

### Hermes Agent Integration (v0.8.17)
The `HermesIntegration` is a specialized `SkillsIntegration`. Unlike other integrations that store skills in a project-local directory, Hermes installs skills globally into `~/.hermes/skills/` [src/specify_cli/integrations/hermes/__init__.py:47](). A project-local marker directory (`.hermes/skills/`) is created for detection [src/specify_cli/integrations/hermes/__init__.py:48]().

### Zed Integration (v0.11.0)
The `ZedIntegration` is a `MarkdownIntegration` subclass [src/specify_cli/integrations/__init__.py:87](). It targets the `.zed/` folder and is explicitly registered during initialization [src/specify_cli/integrations/__init__.py:127]().

### Shai Integration
The `ShaiIntegration` is a `MarkdownIntegration` that uses the `shai` key [src/specify_cli/integrations/__init__.py:82](). It installs into the `.shai/` folder and provides standard markdown-based command support [integrations/catalog.json:168-176]().

**Sources:** [src/specify_cli/integrations/__init__.py:50-127](), [integrations/catalog.json:6-245](), [tests/integrations/test_registry.py:21-32](), [docs/reference/integrations.md:17-27](), [src/specify_cli/integrations/hermes/__init__.py:25-53](), [src/specify_cli/integrations/hermes/__init__.py:76-115]()

---

## Supported Agents (Built-in)

Spec Kit supports 30+ built-in integrations. The following table summarizes the primary agents and their technical profiles.

| Key | Name | Folder | Format | CLI Dispatch |
|---|---|---|---|---|
| `claude` | Claude Code | `.claude/` | Markdown | Supported |
| `copilot` | GitHub Copilot | `.github/` | Markdown | Supported |
| `gemini` | Gemini CLI | `.gemini/` | TOML | Supported |
| `cursor-agent`| Cursor | `.cursor/` | Markdown | No |
| `shai` | SHAI | `.shai/` | Markdown | Supported |
| `zed` | Zed | `.zed/` | Markdown | No |
| `hermes` | Hermes Agent | `~/.hermes/` | Skill | Supported |
| `kimi` | Kimi Code | `.kimi-code/` | Skill | Supported |
| `command-code` | Command Code | `.commandcode/` | Skill | Supported |
| `codebuddy` | CodeBuddy | `.codebuddy/` | Markdown | Supported |
| `devin` | Devin for Terminal | `.devin/` | Skill | Supported |
| `tabnine` | Tabnine CLI | `.tabnine/` | TOML | Supported |

**Sources:** [src/specify_cli/integrations/__init__.py:50-127](), [integrations/catalog.json:5-245](), [docs/reference/integrations.md:7-40](), [tests/test_agent_config_consistency.py:15-53]()

---

## The Catalog System

Spec Kit uses a tiered catalog system to manage integration discovery and versioning, managed by the `IntegrationCatalog` class [src/specify_cli/integrations/catalog.py:76]().

### Catalog Stack Resolution
The `IntegrationCatalog.get_active_catalogs()` method resolves sources in the following order [src/specify_cli/integrations/catalog.py:95-152]():
1.  `SPECKIT_INTEGRATION_CATALOG_URL` environment variable.
2.  Project-level `.specify/integration-catalogs.yml`.
3.  User-level `~/.specify/integration-catalogs.yml`.
4.  Built-in defaults (`catalog.json` and `catalog.community.json`).

### Catalog Files
*   **`catalog.json`**: Official integrations maintained by the core team [integrations/catalog.json:1-245]().
*   **`catalog.community.json`**: Community-contributed integrations [src/specify_cli/integrations/catalog.py:82]().

**Sources:** [src/specify_cli/integrations/catalog.py:76-152](), [integrations/catalog.json:1-245](), [src/specify_cli/catalogs.py:29-67]()

---

## Data Flow: From Registry to Filesystem

The following diagram illustrates how the `INTEGRATION_REGISTRY` and `CommandRegistrar` transform abstract command templates into agent-specific code entities.

**Diagram: Integration Translation Flow**

```mermaid
graph TD
    "INTEGRATION_REGISTRY" -- "get_integration('hermes')" --> H["HermesIntegration"]
    "INTEGRATION_REGISTRY" -- "get_integration('zed')" --> Z["ZedIntegration"]
    "INTEGRATION_REGISTRY" -- "get_integration('command-code')" --> CC["CommandCodeIntegration"]

    subgraph "Natural-Language-Space"
        T1["spec-template.md"]
        T2["plan-template.md"]
    end

    H -- "setup()" --> TH["~/.hermes/skills/speckit-plan/SKILL.md"]
    Z -- "setup()" --> TZ[".zed/prompts/speckit.plan.md"]
    CC -- "setup()" --> TCC[".commandcode/skills/speckit-plan/SKILL.md"]

    subgraph "Code-Entity-Space"
        TH -- "FileSystem: Global" --> OUT1["~/.hermes/skills/"]
        TZ -- "FileSystem: Local" --> OUT2[".zed/prompts/"]
        TCC -- "FileSystem: Local" --> OUT3[".commandcode/skills/"]
        H -- "setup()" --> MARKER[".hermes/skills/"]
    end
```

**Sources:** [src/specify_cli/integrations/__init__.py:16-34](), [src/specify_cli/integrations/hermes/__init__.py:76-115](), [integrations/catalog.json:87-95](), [src/specify_cli/integrations/hermes/__init__.py:25-53]()

---

## CLI-Based vs. IDE-Based Agents

Spec Kit distinguishes between agents that support direct execution (CLI-based) and those that provide passive context or "skills" (IDE-based or Skills-based).

### CLI-Based Agents (`requires_cli: True`)
These integrations allow Spec Kit to invoke the agent binary directly.
*   **Claude Code**: Uses the `claude` binary.
*   **Hermes Agent**: Verified via `requires_cli: True` in config [src/specify_cli/integrations/hermes/__init__.py:44]().
*   **Gemini CLI**: Uses `gemini` binary with TOML command formats [integrations/catalog.json:42-50]().

### IDE-Based & Skills-Based Agents
These agents primarily consume files generated in specific directories [docs/reference/integrations.md:3]().
*   **Skills-based**: Use the `SkillsIntegration` base to create `speckit-<name>/SKILL.md` structures. Examples include **Agy**, **Hermes**, and **Command Code** [docs/reference/integrations.md:11-27]().
*   **Zed**: Uses `.zed/prompts/` for markdown-based prompt discovery [integrations/catalog.json:239-242]().

**Diagram: Dispatch and Skill Architecture**

```mermaid
flowchart LR
    subgraph "Spec-Kit-CLI-Core"
        I["IntegrationBase"]
        REG["INTEGRATION_REGISTRY"]
        CR["CommandRegistrar"]
    end

    subgraph "External-Agent-Space"
        H["~/.hermes/skills/ (Global)"]
        CL[".claude/skills/ (Local)"]
        ZD[".zed/prompts/ (Local)"]
        CC[".commandcode/skills/ (Local)"]
    end

    REG -- "get_integration()" --> I
    I -- "setup()" --> CR
    CR -- "register_commands()" --> H
    CR -- "register_commands()" --> CL
    CR -- "register_commands()" --> ZD
    CR -- "register_commands()" --> CC
```

**Sources:** [src/specify_cli/integrations/__init__.py:40-127](), [docs/reference/integrations.md:17-27](), [src/specify_cli/integrations/hermes/__init__.py:38-53](), [src/specify_cli/agents.py:10-12]()

---

# Page: Agent Directory Structures

# Agent Directory Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/specify_cli/integrations/base.py](src/specify_cli/integrations/base.py)
- [src/specify_cli/integrations/claude/__init__.py](src/specify_cli/integrations/claude/__init__.py)
- [src/specify_cli/integrations/codex/__init__.py](src/specify_cli/integrations/codex/__init__.py)
- [src/specify_cli/integrations/copilot/__init__.py](src/specify_cli/integrations/copilot/__init__.py)
- [src/specify_cli/integrations/cursor_agent/__init__.py](src/specify_cli/integrations/cursor_agent/__init__.py)
- [src/specify_cli/integrations/devin/__init__.py](src/specify_cli/integrations/devin/__init__.py)
- [src/specify_cli/integrations/gemini/__init__.py](src/specify_cli/integrations/gemini/__init__.py)
- [src/specify_cli/integrations/qwen/__init__.py](src/specify_cli/integrations/qwen/__init__.py)
- [src/specify_cli/integrations/tabnine/__init__.py](src/specify_cli/integrations/tabnine/__init__.py)
- [tests/integrations/test_integration_base_markdown.py](tests/integrations/test_integration_base_markdown.py)
- [tests/integrations/test_integration_base_skills.py](tests/integrations/test_integration_base_skills.py)
- [tests/integrations/test_integration_base_toml.py](tests/integrations/test_integration_base_toml.py)
- [tests/integrations/test_integration_base_yaml.py](tests/integrations/test_integration_base_yaml.py)
- [tests/integrations/test_integration_claude.py](tests/integrations/test_integration_claude.py)
- [tests/integrations/test_integration_cline.py](tests/integrations/test_integration_cline.py)
- [tests/integrations/test_integration_codex.py](tests/integrations/test_integration_codex.py)
- [tests/integrations/test_integration_copilot.py](tests/integrations/test_integration_copilot.py)
- [tests/integrations/test_integration_cursor_agent.py](tests/integrations/test_integration_cursor_agent.py)
- [tests/integrations/test_integration_generic.py](tests/integrations/test_integration_generic.py)

</details>



This page documents the diverse directory conventions used by the 30+ AI agents supported by Spec Kit. Each agent has its own conventions for organizing command files, with variations in directory names, subdirectory structures, and file naming patterns.

For information about the `INTEGRATION_REGISTRY` that defines these structures, see [Integration Registry and Supported Agents](). For information about the agent context files that live alongside these directories, see [Agent Context Management](). For a guide on adding a new agent, see [Adding a New Agent]().

Sources: [src/specify_cli/integrations/base.py:1-12](), [src/specify_cli/integrations/base.py:102-116]()

---

## Overview of Directory Patterns

Each AI agent integration creates a unique directory structure in the project root. The directory structure is determined by the `registrar_config` defined in each integration class, which is used by the `CommandRegistrar` to deploy slash commands.

Key fields governing the structure include:
1. **`dir`**: The full path to the directory where commands are stored (e.g., `.claude/skills`, `.github/agents`, `.windsurf/workflows`). [src/specify_cli/integrations/base.py:109-110]()
2. **`format`**: The file format used: `markdown`, `toml`, or `yaml`. [src/specify_cli/integrations/base.py:151-162]()
3. **`extension`**: The file extension or naming pattern (e.g., `.md`, `.toml`, `.yaml`, or `/SKILL.md` for skill-based agents). [src/specify_cli/integrations/base.py:145-150]()
4. **`args`**: The placeholder string used for runtime arguments (e.g., `$ARGUMENTS` or `{{args}}`). [src/specify_cli/integrations/base.py:30-33]()

Sources: [src/specify_cli/integrations/base.py:102-132](), [src/specify_cli/integrations/copilot/__init__.py:127-140](), [src/specify_cli/integrations/claude/__init__.py:38-54]()

---

## AGENT_CONFIG to Directory Mapping

The following diagram shows how system configurations map to the final directory structure for command entities:

**Title: Configuration to Entity Mapping**
```mermaid
graph TB
    subgraph "Code Entity: IntegrationBase.registrar_config"
        Config["Integration Config Entry"]
        Config --> Dir["dir: '.agent/path'"]
        Config --> Format["format: 'markdown' | 'toml' | 'yaml'"]
        Config --> Ext["extension: '.md' | '.toml' | '/SKILL.md'"]
    end
    
    subgraph "Natural Language Space: File System"
        Dir --> BasePath["Target Directory: .agent/path/"]
        
        BasePath --> FileGen["File Generation Logic"]
        Format --> FileGen
        Ext --> FileGen
        
        FileGen --> StandardMD["Standard Markdown:\nspeckit.{name}.md"]
        FileGen --> TOML["TOML Format:\nspeckit.{name}.toml"]
        FileGen --> YAML["YAML Format:\nspeckit.{name}.yaml"]
        FileGen --> SkillMD["Skill Format:\nspeckit.{name}/SKILL.md"]
        FileGen --> CopilotMD["Copilot Format:\nspeckit.{name}.agent.md"]
    end
    
    subgraph "Implementation Examples"
        StandardMD --> Ex1[".kimi/skills/\nspeckit.plan.md"]
        TOML --> Ex2[".gemini/commands/\nspeckit.specify.toml"]
        YAML --> Ex3[".goose/recipes/\nspeckit.analyze.yaml"]
        SkillMD --> Ex4[".claude/skills/\nspeckit-specify/SKILL.md"]
        CopilotMD --> Ex5[".github/agents/\nspeckit.plan.agent.md"]
    end
```

Sources: [src/specify_cli/integrations/base.py:102-132](), [src/specify_cli/integrations/claude/__init__.py:49-54](), [src/specify_cli/integrations/copilot/__init__.py:135-140]()

---

## Complete Agent Directory Reference

The following table documents the primary directory structures used by core supported agents:

| Agent | Directory (`dir`) | Format | Extension | Argument Placeholder |
|-------|-------------------|--------|-----------|----------------------|
| **claude** | `.claude/skills` | markdown | `/SKILL.md` | `$ARGUMENTS` |
| **copilot** | `.github/agents` | markdown | `.agent.md` | `$ARGUMENTS` |
| **cursor-agent**| `.cursor/skills` | markdown | `/SKILL.md` | `$ARGUMENTS` |
| **codex** | `.agents/skills` | markdown | `/SKILL.md` | `$ARGUMENTS` |
| **gemini** | `.gemini/commands` | toml | `.toml` | `{{args}}` |
| **goose** | `.goose/recipes` | yaml | `.yaml` | `{{args}}` |

Sources: [src/specify_cli/integrations/copilot/__init__.py:127-140](), [src/specify_cli/integrations/claude/__init__.py:49-54](), [src/specify_cli/integrations/codex/__init__.py:19-28](), [src/specify_cli/integrations/cursor_agent/__init__.py:32-37](), [tests/integrations/test_integration_base_toml.py:56-62]()

---

## Special Case Structures

### Skill-Based Architecture (Claude, Codex, Cursor)
These agents use a "Skill" architecture where each command is its own directory containing a `SKILL.md` file. The `SkillsIntegration` base class handles this layout. [src/specify_cli/integrations/base.py:10-12]()

**Title: Skill-Based File Generation**
```mermaid
graph LR
    subgraph "Input Space"
        Tmpl["templates/commands/plan.md"]
    end

    subgraph "Logic: SkillsIntegration"
        Setup["setup()"]
        Dest["skills_dest()"]
        Render["_render_skill()"]
    end

    subgraph "Entity Space: .claude/skills/"
        Dir["speckit-plan/"]
        File["SKILL.md"]
        Dir --> File
    end

    Tmpl --> Setup
    Setup --> Dest
    Dest --> Render
    Render --> File
```

Key features of the skill-based layout:
- **Directory naming**: Directories are typically prefixed with `speckit-` (e.g., `speckit-plan`). [src/specify_cli/integrations/claude/__init__.py:142]()
- **Normalization**: Slash commands replace dots with hyphens (e.g., `speckit.git.commit` → `/speckit-git-commit`). [src/specify_cli/integrations/base.py:38-42]()
- **Frontmatter**: `SKILL.md` files contain mandatory YAML frontmatter including `name`, `description`, and `metadata`. [src/specify_cli/integrations/claude/__init__.py:147-151]()
- **Claude Specifics**: Claude integration allows injecting `argument-hint` into frontmatter to guide user input in the Claude Code CLI. [src/specify_cli/integrations/claude/__init__.py:12-22](), [src/specify_cli/integrations/claude/__init__.py:69-138]()

Sources: [src/specify_cli/integrations/base.py:10-11](), [src/specify_cli/integrations/claude/__init__.py:38-54](), [tests/integrations/test_integration_base_skills.py:89-109]()

### GitHub Copilot Integration
Copilot supports two layouts. The default is skills mode, but a commands layout remains supported for legacy projects. [src/specify_cli/integrations/copilot/__init__.py:3-10]()

- **Agents Directory (Commands Mode)**: `.github/agents/speckit.{name}.agent.md` [src/specify_cli/integrations/copilot/__init__.py:135-140]()
- **Skills Directory (Skills Mode)**: `.github/skills/speckit-{name}/SKILL.md` [src/specify_cli/integrations/copilot/__init__.py:102-114]()
- **Prompts Directory**: In commands mode, each agent file gets a companion `.prompt.md` file in `.github/prompts/`. [src/specify_cli/integrations/copilot/__init__.py:15]()
- **VS Code Integration**: Installs `.vscode/settings.json` with prompt file recommendations. [src/specify_cli/integrations/copilot/__init__.py:16]()

Sources: [src/specify_cli/integrations/copilot/__init__.py:1-17](), [tests/integrations/test_integration_copilot.py:27-38]()

### Cline Integration
Cline uses a specific hyphenated naming convention for both files and slash-command invocations to ensure compatibility with shell environments. [tests/integrations/test_integration_cline.py:11-43]()

- **Name Normalization**: Replaces dots with hyphens (e.g., `speckit.plan` → `speckit-plan`). [tests/integrations/test_integration_cline.py:22-24]()
- **Hook Instruction**: Injects a specific note into command content instructing the agent to replace dots with hyphens when calling hooks. [tests/integrations/test_integration_cline.py:85-92]()

Sources: [tests/integrations/test_integration_cline.py:45-84](), [src/specify_cli/integrations/base.py:38-42]()

### Generic Integration
The `GenericIntegration` is used for agents not explicitly supported by a dedicated class. It requires a `--commands-dir` option during setup. [tests/integrations/test_integration_generic.py:12-43]()

- **Commands Directory**: User-defined via `commands_dir` option. [tests/integrations/test_integration_generic.py:114-129]()
- **Requirement**: The `setup()` method raises a `ValueError` if `--commands-dir` is missing or empty. [tests/integrations/test_integration_generic.py:46-56]()

Sources: [tests/integrations/test_integration_generic.py:12-47](), [src/specify_cli/integrations/base.py:6-7]()

### Structured Format Integrations (TOML & YAML)
Agents requiring structured formats like YAML (Goose) or TOML (Gemini, Tabnine) use specialized base classes that ensure placeholders like `{ARGS}` are correctly transformed into format-specific syntax. [src/specify_cli/integrations/base.py:8-9]()

- **TOML (Gemini)**: Must use `{{args}}` as the argument placeholder and escapes control characters. [tests/integrations/test_integration_base_toml.py:125-140](), [src/specify_cli/integrations/base.py:31-32]()
- **YAML (Goose)**: Generated recipes must include a `prompt` block scalar and a `title`. [tests/integrations/test_integration_base_yaml.py:104-123]()

Sources: [src/specify_cli/integrations/base.py:8-9](), [tests/integrations/test_integration_base_toml.py:56-62](), [tests/integrations/test_integration_base_yaml.py:55-61]()

---

## Execution Arguments and Environment Overrides

Spec Kit allows operators to inject extra CLI flags into the spawned agent subprocesses or override the executable path via environment variables.

- **Executable Override**: `SPECKIT_INTEGRATION_<KEY>_EXECUTABLE` (e.g., `SPECKIT_INTEGRATION_CLAUDE_EXECUTABLE`).
- **Extra Arguments**: `SPECKIT_INTEGRATION_<KEY>_EXTRA_ARGS`. Values are appended to the command line during dispatch.
- **Normalization**: Integration keys are uppercased and hyphens are replaced with underscores for the environment variable name.

Sources: [src/specify_cli/integrations/base.py:102-116](), [src/specify_cli/integrations/copilot/__init__.py:47-54](), [src/specify_cli/integrations/copilot/__init__.py:57-78]()

---

# Page: Agent Context Management

# Agent Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/agent-context/README.md](extensions/agent-context/README.md)
- [extensions/agent-context/agent-context-config.yml](extensions/agent-context/agent-context-config.yml)
- [extensions/agent-context/commands/speckit.agent-context.update.md](extensions/agent-context/commands/speckit.agent-context.update.md)
- [extensions/agent-context/scripts/bash/update-agent-context.sh](extensions/agent-context/scripts/bash/update-agent-context.sh)
- [extensions/agent-context/scripts/powershell/update-agent-context.ps1](extensions/agent-context/scripts/powershell/update-agent-context.ps1)
- [extensions/agent-context/scripts/python/update_agent_context.py](extensions/agent-context/scripts/python/update_agent_context.py)
- [tests/extensions/test_extension_agent_context.py](tests/extensions/test_extension_agent_context.py)
- [tests/extensions/test_update_agent_context_feature_json.py](tests/extensions/test_update_agent_context_feature_json.py)
- [tests/extensions/test_update_agent_context_python_parity.py](tests/extensions/test_update_agent_context_python_parity.py)

</details>



## Purpose and Scope

Agent Context Management maintains AI agent context files by synchronizing project metadata from feature specifications into agent-specific configuration files. This system ensures that AI coding assistants have up-to-date information about the project's technology stack, recent changes, and development conventions.

The system is implemented via cross-platform scripts and Python-based integration classes that manage Markdown, TOML, or YAML-based instructions used by over 30 different AI agents. It leverages a dedicated `agent-context` extension to provide users with granular control over how and when agent files are updated.

**Sources:** [extensions/agent-context/README.md:1-15](), [extensions/agent-context/scripts/bash/update-agent-context.sh:2-10]()

---

## Agent Context Files and Managed Sections

Agent context files are documents that provide AI coding assistants with project-specific information. Spec Kit uses a "Managed Context" approach where specific blocks of text are delimited by markers.

### Managed Context Markers
The `agent-context` extension defines standard markers used to wrap Spec Kit-managed content:
- `DEFAULT_START = "<!-- SPECKIT START -->"` [extensions/agent-context/scripts/bash/update-agent-context.sh:21-21](), [extensions/agent-context/scripts/python/update_agent_context.py:27-27]()
- `DEFAULT_END = "<!-- SPECKIT END -->"` [extensions/agent-context/scripts/bash/update-agent-context.sh:22-22](), [extensions/agent-context/scripts/python/update_agent_context.py:28-28]()

These markers allow the `update-agent-context` logic to perform surgical updates to project metadata while preserving manual instructions added by developers outside these markers. The markers are configurable via the extension's YAML configuration [extensions/agent-context/agent-context-config.yml:18-20]().

### Common Agent Files

| File Path | Agent | Format |
|-----------|-------|--------|
| `CLAUDE.md` | Claude Code | Markdown |
| `GEMINI.md` | Gemini CLI | Markdown/TOML |
| `.github/copilot-instructions.md` | GitHub Copilot | Markdown |
| `AGENTS.md` | Shared Agent Anchor | Markdown |
| `.cursor/rules/*.mdc` | Cursor | Markdown + Frontmatter |

**Sources:** [extensions/agent-context/README.md:3-5](), [extensions/agent-context/agent-context-config.yml:5-9](), [extensions/agent-context/scripts/powershell/update-agent-context.ps1:23-30]()

---

## The agent-context Extension

The `agent-context` extension (bundled in `extensions/agent-context/`) encapsulates the logic for refreshing agent instructions. It allows users to opt-out of context management or synchronize multiple files simultaneously.

### Configuration
The extension is configured via `.specify/extensions/agent-context/agent-context-config.yml`.

| Key | Description |
|-----|-------------|
| `context_file` | Primary project-relative path to the agent context file (e.g., `CLAUDE.md`) [extensions/agent-context/agent-context-config.yml:6-6](). |
| `context_files` | A list of files to update. If non-empty, this takes precedence over `context_file` [extensions/agent-context/agent-context-config.yml:14-14](). |
| `context_markers` | Custom start/end delimiters for the managed section [extensions/agent-context/agent-context-config.yml:22-24](). |

If `context_file` is empty, the extension attempts to "self-seed" by reading the active integration from `.specify/init-options.json` and mapping it to a default filename using `agent-context-defaults.json` [extensions/agent-context/scripts/bash/update-agent-context.sh:122-140](), [extensions/agent-context/scripts/python/update_agent_context.py:74-85]().

**Sources:** [extensions/agent-context/agent-context-config.yml:1-24](), [extensions/agent-context/README.md:22-45](), [extensions/agent-context/scripts/bash/update-agent-context.sh:141-150]()

---

## The update-agent-context Scripts

The system provides cross-platform scripts for updating agent context files, located within the extension's `scripts/` directory. These include Bash, PowerShell, and Python implementations to ensure parity across environments [tests/extensions/test_update_agent_context_python_parity.py:1-8]().

### Script Logic and Data Flow

The scripts prioritize `.specify/feature.json` to identify the active feature directory before falling back to a filesystem scan of `specs/*/plan.md` based on modification time (`mtime`) [extensions/agent-context/scripts/python/update_agent_context.py:141-164]().

```mermaid
sequenceDiagram
    participant User as "Developer / Hook"
    participant JSON as ".specify/feature.json"
    participant Config as "agent-context-config.yml"
    participant Script as "update_agent_context.py"
    participant Plan as "specs/NNN/plan.md"
    participant AgentFile as "CLAUDE.md"
    
    User->>Script: "Invoke with [plan_path]"
    Script->>Config: "Read context_file(s) and markers"
    
    alt "plan_path provided"
        Note over Script: "Use explicit path"
    else "plan_path omitted"
        Script->>JSON: "Read feature_directory"
        alt "feature.json exists"
            Script->>Plan: "Verify plan.md exists in feature_directory"
        else "feature.json missing"
            Script->>Script: "Find most recent specs/*/plan.md via mtime"
        end
    end
    
    Script->>Plan: "Extract Technology Stack"
    Script->>AgentFile: "Upsert section between markers"
    AgentFile-->>User: "Updated context file"
```

**Sources:** [extensions/agent-context/scripts/bash/update-agent-context.sh:11-16](), [extensions/agent-context/scripts/python/update_agent_context.py:141-173](), [extensions/agent-context/commands/speckit.agent-context.update.md:27]()

### Security Constraints
The scripts implement strict path validation to prevent directory traversal or writes outside the project root:
- Absolute paths, Windows drive paths, and backslash separators are rejected in configuration strings [extensions/agent-context/commands/speckit.agent-context.update.md:20-21](), [extensions/agent-context/scripts/python/update_agent_context.py:112-128]().
- `..` path segments are prohibited [extensions/agent-context/scripts/python/update_agent_context.py:124-128]().
- The PowerShell implementation includes `Test-IsSubPath` to ensure operations remain within the `$ProjectRoot` [extensions/agent-context/scripts/powershell/update-agent-context.ps1:149-167]().

**Sources:** [extensions/agent-context/scripts/powershell/update-agent-context.ps1:109-147](), [extensions/agent-context/scripts/python/update_agent_context.py:112-138]()

---

## Cursor Rules (.mdc) Integration

For the Cursor agent, the system handles the specific requirements of `.mdc` files, which require YAML frontmatter with `alwaysApply: true` to be active.

### MDC Frontmatter Management
The `Add-MdcFrontmatter` function in the PowerShell script ensures that any managed context file ending in `.mdc` carries the correct frontmatter [extensions/agent-context/scripts/powershell/update-agent-context.ps1:23-30](). It preserves existing comments while repairing or prepending the `alwaysApply` key [extensions/agent-context/scripts/powershell/update-agent-context.ps1:57-70]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Ensure Cursor rules are active'"]
    end

    subgraph "Code Entity Space"
        PS_Script["update-agent-context.ps1"]
        MDC_Func["Add-MdcFrontmatter"]
        MDC_File[".cursor/rules/spec-kit.mdc"]
        FM_Regex["'alwaysApply: true'"]
    end

    UserReq --> PS_Script
    PS_Script -->|processes| MDC_File
    PS_Script -->|calls| MDC_Func
    MDC_Func -->|validates via| FM_Regex
    MDC_Func -->|updates| MDC_File
```

**Sources:** [extensions/agent-context/scripts/powershell/update-agent-context.ps1:23-71](), [extensions/agent-context/scripts/powershell/update-agent-context.ps1:172-173]()

---

## Automation and Hooks

Agent context updates are typically automated via extension hooks defined in `extension.yml`.

| Hook | Trigger |
|------|---------|
| `after_specify` | Runs after `/speckit.specify` creates a new feature directory. |
| `after_plan` | Runs after `/speckit.plan` or manual plan updates. |

Developers can also manually trigger an update using the `/speckit.agent-context.update` command, which executes the underlying shell scripts [extensions/agent-context/commands/speckit.agent-context.update.md:5-8]().

**Sources:** [extensions/agent-context/README.md:16-16](), [extensions/agent-context/commands/speckit.agent-context.update.md:22-27](), [extensions/agent-context/extension.yml:1-20]()

---

## Requirements and Dependencies

The bundled update scripts require **Python 3** with **PyYAML** for parsing the extension's YAML configuration and performing the upsert [extensions/agent-context/README.md:49-51]().

### Python Environment Resolution
The scripts search for a suitable Python interpreter using several candidates:
1. `SPECKIT_PYTHON` environment variable [extensions/agent-context/scripts/bash/update-agent-context.sh:32-32](), [extensions/agent-context/scripts/powershell/update-agent-context.ps1:205-207]().
2. `python3` on the system PATH [extensions/agent-context/scripts/bash/update-agent-context.sh:33-33]().
3. `python` on the system PATH [extensions/agent-context/scripts/bash/update-agent-context.sh:33-33]().

If PyYAML is missing, the script provides troubleshooting instructions rather than failing silently [extensions/agent-context/scripts/bash/update-agent-context.sh:51-55](), [extensions/agent-context/scripts/bash/update-agent-context.sh:75-81]().

**Sources:** [extensions/agent-context/scripts/bash/update-agent-context.sh:29-48](), [extensions/agent-context/README.md:53-59]()

---

# Page: Runtime Events System

# Runtime Events System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/specify_cli/commands/event.py](src/specify_cli/commands/event.py)
- [src/specify_cli/events.py](src/specify_cli/events.py)
- [src/specify_cli/integrations/vibe/__init__.py](src/specify_cli/integrations/vibe/__init__.py)
- [tests/integrations/test_events.py](tests/integrations/test_events.py)
- [tests/integrations/test_integration_vibe.py](tests/integrations/test_integration_vibe.py)

</details>



The Runtime Events System, introduced in v0.14, provides an agent-native layer for executing Spec Kit logic in response to AI agent lifecycle events. This system allows integrations to hook into specific moments—such as when a session starts, before a tool is used, or when a user submits a prompt—to inject context, perform validation, or trigger automated workflows.

## Overview and Architecture

The system operates via a decoupled dispatcher model. When an integration is installed, Spec Kit generates a self-contained dispatcher script in the project root. The AI agent is then configured to call this dispatcher when specific events occur.

### Data Flow

1.  **Agent Trigger**: The AI agent hits a lifecycle hook (e.g., `PreToolUse`).
2.  **Native Hook**: The agent executes the command defined in its local configuration (e.g., `.cursor/hooks.json` or `.clauderc`).
3.  **Dispatcher (`.specify/events.py`)**: The native hook calls the dispatcher script. The dispatcher is designed to be self-contained, falling back to a stdlib-only resolver if the `specify_cli` package is not in the environment [src/specify_cli/events.py:71-83]().
4.  **Command Resolution**: The dispatcher locates the appropriate `.md` command template within `.specify/templates/commands/` or installed extensions [src/specify_cli/events.py:109-182]().
5.  **Script Execution**: The dispatcher extracts the script (Bash, PowerShell, or Python) from the template's frontmatter and executes it [src/specify_cli/events.py:199-220]().

### Code Entity Space: Dispatcher Logic
The following diagram illustrates how the `events.py` module manages the transition from agent-native events to Spec Kit command execution.

```mermaid
graph TD
    subgraph "Agent Runtime"
        A["Agent Hook Trigger"] --> B["Native Command Execution"]
    end

    subgraph "Code Entity: events.py"
        B --> C["_EVENTS_DISPATCHER_TEMPLATE"]
        C --> D["_find_command_template()"]
        D --> E["_extract_scripts()"]
        E --> F["subprocess.run()"]
    end

    subgraph "Project Files"
        D -.-> G[".specify/templates/commands/*.md"]
        D -.-> H[".specify/extensions/*/commands/*.md"]
    end
```
**Sources:** [src/specify_cli/events.py:71-220](), [src/specify_cli/events.py:109-182]()

## Canonical Events

Spec Kit defines a set of `CANONICAL_EVENTS` that represent universal agent lifecycle stages. Each integration maps these canonical names to the agent's specific native hook names.

| Canonical Event | Description |
| :--- | :--- |
| `session_start` | Fired when the agent session begins. Often used for context injection. |
| `pre_tool_use` | Fired immediately before the agent executes a tool (e.g., `shell_execute`). |
| `post_tool_use` | Fired after a tool execution completes. |
| `user_prompt_submit` | Fired when the user sends a message but before the LLM processes it. |
| `session_end` | Fired when the session is closed or deleted. |
| `stop` | Fired when the agent stops processing (e.g., after a turn). |

**Sources:** [src/specify_cli/events.py:60-67]()

## Integration Mapping

Integrations register their event handling capabilities via the `CANONICAL_TO_NATIVE` mapping and specify the format of their configuration files.

### Mapping Examples

| Integration | Native Config File | Event Format | Timeout Unit |
| :--- | :--- | :--- | :--- |
| **Cursor** | `.cursor/hooks.json` | `json-flat` | `s` (default) |
| **Gemini** | `.gemini/settings.json` | `json-nested` | `ms` |
| **Vibe** | `.vibe/hooks.toml` | `toml-vibe` | `s` (default) |
| **Opencode** | `opencode.json` | `ts-plugin` | `s` (default) |

**Sources:** [src/specify_cli/integrations/cursor_agent/__init__.py:41-50](), [src/specify_cli/integrations/gemini/__init__.py:23-49](), [src/specify_cli/integrations/vibe/__init__.py:54-60](), [src/specify_cli/integrations/opencode/__init__.py:23-38]()

### Code Entity Space: Integration Definitions
This diagram shows how integration classes define their relationship to the runtime events system.

```mermaid
classDiagram
    class IntegrationBase {
        +CANONICAL_TO_NATIVE: dict
        +events_config_file: str
        +events_format: str
        +events_timeout_unit: str
        +setup()
    }
    class CursorAgentIntegration {
        +CANONICAL_TO_NATIVE: sessionStart, etc.
        +events_config_file: .cursor/hooks.json
    }
    class VibeIntegration {
        +CANONICAL_TO_NATIVE: pre_tool, post_tool, post_agent
        +events_config_file: .vibe/hooks.toml
        +events_format: toml-vibe
    }
    IntegrationBase <|-- CursorAgentIntegration
    IntegrationBase <|-- VibeIntegration
```
**Sources:** [src/specify_cli/integrations/cursor_agent/__init__.py:18-50](), [src/specify_cli/integrations/vibe/__init__.py:30-67]()

## Event Resolution Layers

Spec Kit uses a 4-layer resolution chain via `resolve_events` to determine which command(s) to run for a given event. Layers are processed in the following priority (highest to lowest):

1.  **CLI Flag**: Using `--events false` during `specify integration install` disables all events [tests/integrations/test_events.py:36-44]().
2.  **YAML Override**: Definitions in `.specify/integration-events.yml` replace lower layers entirely [tests/integrations/test_events.py:91-110]().
3.  **Extension Events**: Events declared in the `events:` block of an `extension.yml` file. Multiple extensions can subscribe to the same event, and their commands will be accumulated [tests/integrations/test_events.py:56-89]().
4.  **Built-in Defaults**: Hardcoded baseline defaults provided by the integration itself [tests/integrations/test_events.py:46-55]().

**Sources:** [src/specify_cli/events.py:4-7](), [tests/integrations/test_events.py:33-152]()

## Manual Execution: `specify event run`

The `specify event run` command allows for manual testing or debugging of event handlers. It simulates an agent trigger by resolving the command and running it with a provided stdin payload.

**Usage:**
```bash
specify event run <command_name> <event_name> [timeout]
```

The command reads a JSON payload from `stdin` (capped at 1 MiB) and passes it to `resolve_and_run_event_command` [src/specify_cli/commands/event.py:17-46]().

**Sources:** [src/specify_cli/commands/event.py:1-50]()

## Implementation Details

### The `integration-events.yml` Override
Users can customize event behavior without modifying extension code by creating a `.specify/integration-events.yml` file [src/specify_cli/events.py:48]().

```yaml
integrations:
  claude:
    events:
      post_tool_use:
        command: speckit.tdd.validate
      stop:
        command: speckit.custom.cleanup
```
If an event is defined as an empty dictionary (`events: {}`), event handling for that integration is disabled [tests/integrations/test_events.py:112-129]().

### Timeout Management
Because AI agents often have their own timeouts for hooks, Spec Kit adds an `EVENT_TIMEOUT_BUFFER` (5 seconds) to the native configuration. This ensures the internal dispatcher can kill its child processes cleanly before the agent kills the dispatcher itself [src/specify_cli/events.py:52-57]().

For integrations like Gemini or Tabnine that use milliseconds, the system automatically converts the seconds-based configuration to milliseconds using the `events_timeout_unit` property [src/specify_cli/integrations/gemini/__init__.py:45-49]().

**Sources:** [src/specify_cli/events.py:52-57](), [src/specify_cli/integrations/gemini/__init__.py:45-49]()

---

# Page: Adding a New Agent

# Adding a New Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/agent_request.yml](.github/ISSUE_TEMPLATE/agent_request.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [docs/reference/integrations.md](docs/reference/integrations.md)
- [extensions/agent-context/agent-context-defaults.json](extensions/agent-context/agent-context-defaults.json)
- [integrations/catalog.json](integrations/catalog.json)
- [src/specify_cli/integrations/__init__.py](src/specify_cli/integrations/__init__.py)
- [src/specify_cli/integrations/base.py](src/specify_cli/integrations/base.py)
- [src/specify_cli/integrations/cline/__init__.py](src/specify_cli/integrations/cline/__init__.py)
- [src/specify_cli/integrations/copilot/__init__.py](src/specify_cli/integrations/copilot/__init__.py)
- [src/specify_cli/integrations/forge/__init__.py](src/specify_cli/integrations/forge/__init__.py)
- [src/specify_cli/integrations/generic/__init__.py](src/specify_cli/integrations/generic/__init__.py)
- [tests/integrations/test_base.py](tests/integrations/test_base.py)
- [tests/integrations/test_integration_forge.py](tests/integrations/test_integration_forge.py)
- [tests/integrations/test_registry.py](tests/integrations/test_registry.py)
- [tests/test_agent_config_consistency.py](tests/test_agent_config_consistency.py)
- [tests/test_post_process.py](tests/test_post_process.py)

</details>



## Purpose

This page is a complete guide for adding a new AI coding assistant to Spec Kit. It covers every file that must be changed, the specific functions and variables involved in each change, and the design constraints to observe.

Spec Kit's integration architecture uses a registry-based system where each agent is defined as a self-contained class. For a reference of currently supported agents and the integration catalog system, see [6.1 Integration Registry and Supported Agents](). For how per-agent context files are structured and updated during development, see [6.3 Agent Context Management]().

---

## Integration Points Overview

Adding a new agent requires creating a new integration subpackage, registering it in the global registry, and updating the integration catalog.

**Diagram: Integration Registration and Catalog Flow**

This diagram illustrates how a new integration key bridges from the "Natural Language Space" (catalog descriptions) to the "Code Entity Space" (class instances and registration).

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space (Metadata)"]
        ID["integration.id (e.g., 'claude')"]
        DESC["catalog.json / catalog.community.json"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (Implementation)"]
        REG["INTEGRATION_REGISTRY (dict)"]
        BASE["IntegrationBase (ABC)"]
        CLASS["NewIntegrationClass"]
        BUILTIN["_register_builtins()"]
    end

    ID -.->|Identifies| CLASS
    DESC -.->|References| ID
    CLASS --|>|Inherits| BASE
    BUILTIN -->|Calls| _register["_register(NewIntegrationClass())"]
    _register -->|Inserts into| REG
```

Sources: [src/specify_cli/integrations/base.py:102-116](), [src/specify_cli/integrations/__init__.py:16-29]()

| File | What Changes | Required? |
|---|---|---|
| `src/specify_cli/integrations/<package_dir>/` | New integration subpackage containing the class implementation | Yes |
| `src/specify_cli/integrations/__init__.py` | Import and call `_register()` for the new class | Yes |
| `integrations/catalog.json` | New entry in the `integrations` object for discovery | Yes |
| `docs/reference/integrations.md` | New row in the Supported AI Coding Agents table | Yes |
| `tests/integrations/test_integration_<name>.py` | New test file for the specific agent | Yes |
| `tests/test_agent_config_consistency.py` | Update `ISSUE_TEMPLATE_AGENT_KEYS` to include the new agent key | Yes |

---

## Step 1: Create Integration Class

Manually create a new subpackage in `src/specify_cli/integrations/`. The directory name should be a Python-safe identifier (e.g., `kiro_cli`), while the `key` attribute remains hyphenated (e.g., `kiro-cli`) to match the CLI binary. [src/specify_cli/integrations/__init__.py:40-48]()

### Base Class Selection
- **`MarkdownIntegration`**: Standard for agents using `.md` files (e.g., Claude, Cursor). [src/specify_cli/integrations/base.py:6-7]()
- **`TomlIntegration`**: For agents requiring TOML-formatted commands (e.g., Gemini, Tabnine). [src/specify_cli/integrations/base.py:8-9]()
- **`SkillsIntegration`**: For agents using the `speckit-<name>/SKILL.md` layout (e.g., Devin, Kimi, Hermes). [src/specify_cli/integrations/base.py:10-11]()
- **`IntegrationBase`**: The abstract root class for integrations with non-standard requirements (e.g., Copilot). [src/specify_cli/integrations/base.py:102-103]()

### Configuration Fields
The class must define `key`, `config`, and `registrar_config`. [src/specify_cli/integrations/base.py:105-110]()

| Field | Description |
|---|---|
| `key` | Unique identifier matching the CLI tool name (e.g., `"copilot"`). [src/specify_cli/integrations/base.py:120-122]() |
| `config` | Metadata dict defining `folder`, `commands_subdir`, `install_url`, and `requires_cli`. [src/specify_cli/integrations/base.py:123-125]() |
| `registrar_config` | Dict defining `dir`, `format`, `extension`, and `args` placeholder for the `CommandRegistrar`. [src/specify_cli/integrations/base.py:126-128]() |

### Advanced Implementation
For agents that support runtime events (added in v0.14), define `CANONICAL_TO_NATIVE` mapping and `events_config_file`. [src/specify_cli/integrations/copilot/__init__.py:143-162]()

For complex formatting, override `post_process_command_content()` to inject agent-specific content after rendering but before writing to disk. [src/specify_cli/integrations/base.py:151-162]()

Sources: [src/specify_cli/integrations/base.py:102-162](), [src/specify_cli/integrations/copilot/__init__.py:127-162]()

---

## Step 2: Register the Integration

Open `src/specify_cli/integrations/__init__.py` and add your new integration to the `_register_builtins()` function.

1. Add an alphabetical import: `from .<package_dir> import <Name>Integration`. [src/specify_cli/integrations/__init__.py:50-87]()
2. Add an alphabetical registration call: `_register(<Name>Integration())`. [src/specify_cli/integrations/__init__.py:90-127]()

This registration ensures the integration is available to the `specify integration` command group and is correctly mapped in the `INTEGRATION_REGISTRY`. [src/specify_cli/integrations/__init__.py:29-34]()

---

## Step 3: Update the Integration Catalog

Spec Kit uses a catalog system for discovery. The built-in catalog is located at `integrations/catalog.json`. [integrations/catalog.json:1-5]()

Add a new entry to the `integrations` object:
```json
"my-agent": {
  "id": "my-agent",
  "name": "My Agent",
  "version": "1.0.0",
  "description": "Integration for My Agent",
  "author": "spec-kit-core",
  "repository": "https://github.com/github/spec-kit",
  "tags": ["cli"]
}
```
Sources: [integrations/catalog.json:5-221]()

---

## Step 4: Adding Tests

Every new integration should include a test file in `tests/integrations/` that verifies registration and file scaffolding.

**Diagram: Integration Test Architecture**

This diagram shows how test mixins bridge the gap between abstract requirements and concrete integration implementations.

```mermaid
classDiagram
    class SkillsIntegrationTests {
        +KEY: str
        +FOLDER: str
        +COMMANDS_SUBDIR: str
        +REGISTRAR_DIR: str
        +test_registered()
        +test_setup_creates_files()
    }
    class TestDevinIntegration {
        +KEY = "devin"
        +FOLDER = ".devin/"
        +COMMANDS_SUBDIR = "skills"
    }
    class TestForgeIntegration {
        +test_forge_key_and_config()
        +test_setup_creates_md_files()
        +test_directory_structure()
    }
    SkillsIntegrationTests <|-- TestDevinIntegration : Inherits Verification Logic
    TestForgeIntegration --|> ForgeIntegration : Tests Implementation
```

Sources: [tests/integrations/test_integration_forge.py:48-140](), [tests/integrations/test_registry.py:135-159]()

### Test Implementation
1. **Consistency Checks**: Update `ISSUE_TEMPLATE_AGENT_KEYS` in `tests/test_agent_config_consistency.py` to ensure GitHub issue templates stay synchronized with the runtime registry. [tests/test_agent_config_consistency.py:15-53]()
2. **Registry Alignment**: Verify that the `CommandRegistrar` correctly derives its internal `AGENT_CONFIGS` from your new integration. [tests/integrations/test_registry.py:150-159]()
3. **Scaffolding**: For Markdown agents, verify that `setup()` creates files in the correct directories with correct extensions. [tests/integrations/test_integration_forge.py:63-74]()

---

## Integration Checklist

| # | Task | File |
|---|---|---|
| 1 | Create `IntegrationBase` subclass | `src/specify_cli/integrations/<package_dir>/` |
| 2 | Register in `_register_builtins()` | `src/specify_cli/integrations/__init__.py` |
| 3 | Add to `catalog.json` | `integrations/catalog.json` |
| 4 | Add to `ISSUE_TEMPLATE_AGENT_KEYS` | `tests/test_agent_config_consistency.py` |
| 5 | Add integration tests | `tests/integrations/test_integration_<name>.py` |
| 6 | Update supported agents list | `docs/reference/integrations.md` |
| 7 | Update GitHub Issue Templates | `.github/ISSUE_TEMPLATE/*.yml` |

Sources: [src/specify_cli/integrations/base.py:102-143](), [src/specify_cli/integrations/__init__.py:40-130](), [tests/test_agent_config_consistency.py:15-53](), [docs/reference/integrations.md:7-53](), [.github/ISSUE_TEMPLATE/agent_request.yml:11-12]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/extensions.md](docs/reference/extensions.md)
- [extensions/EXTENSION-API-REFERENCE.md](extensions/EXTENSION-API-REFERENCE.md)
- [extensions/EXTENSION-DEVELOPMENT-GUIDE.md](extensions/EXTENSION-DEVELOPMENT-GUIDE.md)
- [extensions/EXTENSION-USER-GUIDE.md](extensions/EXTENSION-USER-GUIDE.md)
- [extensions/README.md](extensions/README.md)
- [extensions/RFC-EXTENSION-SYSTEM.md](extensions/RFC-EXTENSION-SYSTEM.md)
- [extensions/template/extension.yml](extensions/template/extension.yml)
- [presets/README.md](presets/README.md)
- [src/specify_cli/agents.py](src/specify_cli/agents.py)
- [src/specify_cli/extensions/__init__.py](src/specify_cli/extensions/__init__.py)
- [src/specify_cli/extensions/_commands.py](src/specify_cli/extensions/_commands.py)
- [src/specify_cli/presets/__init__.py](src/specify_cli/presets/__init__.py)
- [src/specify_cli/presets/_commands.py](src/specify_cli/presets/_commands.py)
- [tests/test_extension_skills.py](tests/test_extension_skills.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_presets.py](tests/test_presets.py)

</details>



The Extension System provides a modular framework for adding commands, hooks, and functionality to Spec Kit without modifying the core codebase. Extensions are packaged as ZIP or tarball archives, distributed through catalogs, and installed into `.specify/extensions/`. Each extension can contribute slash commands for AI agents, lifecycle hooks, and custom configurations.

For details on usage, see **[Using Extensions](#7.1)**.
For details on catalogs, see **[Extension Catalogs](#7.2)**.
For details on development, see **[Developing Extensions](#7.3)**.
For details on internal logic, see **[Extension Architecture](#7.4)**.

---

## Extension Manifest

Every extension must include an `extension.yml` manifest that defines metadata, requirements, and provided functionality. The manifest is validated on installation using the `ExtensionManifest` class [src/specify_cli/extensions/__init__.py:217-218]().

### Manifest Structure Example

```yaml
schema_version: "1.0"

extension:
  id: "adrkit"                 # Lowercase alphanumeric with hyphens
  name: "adrkit"
  version: "0.1.2"
  description: "Pulls decisions into agent context..."
  author: "Mark Beacom"
  license: "Apache-2.0"

requires:
  speckit_version: ">=0.13.0"
  tools:                       # Optional external tool dependencies
    - name: "adr"
      version: ">=0.3.0"
      required: true

provides:
  commands:
    - name: "speckit.adrkit.draft"
      file: "commands/draft-adr.md"
      description: "Draft an ADR from a plan"

hooks:
  after_tasks:
    command: "speckit.adrkit.draft"
    optional: true
    prompt: "Draft ADR from this plan?"
```

### Manifest Validation Pipeline

The system enforces strict naming and structure rules to ensure compatibility across AI agents.

Title: Extension Manifest Validation Logic
```mermaid
graph TB
    subgraph "Natural Language Space"
        User["Extension Developer"]
        ID["Extension ID: 'my-ext'"]
        Cmd["Command: 'speckit.my-ext.run'"]
    end

    subgraph "Code Entity Space"
        Manifest["ExtensionManifest [src/specify_cli/extensions/__init__.py]"]
        RegexID["EXTENSION_COMMAND_NAME_PATTERN [src/specify_cli/extensions/__init__.py:62]"]
        ValidEffects["VALID_EFFECTS [src/specify_cli/extensions/__init__.py:71]"]
        CoreCmds["CORE_COMMAND_NAMES [src/specify_cli/extensions/__init__.py:119]"]
    end

    User -- "defines" --> Manifest
    Manifest -- "validates ID" --> RegexID
    Manifest -- "checks effect" --> ValidEffects
    Manifest -- "prevents collision with" --> CoreCmds
```

**Validation Rules:**
- **Extension ID**: Must match `^[a-z0-9-]+$` (lowercase alphanumeric with hyphens) [src/specify_cli/extensions/__init__.py:67-67]().
- **Command Name Pattern**: Must follow `speckit.{ext-id}.{cmd}` pattern [src/specify_cli/extensions/__init__.py:62-62]().
- **Effect**: Must be either `read-only` or `read-write` [src/specify_cli/extensions/__init__.py:71-71]().

**Sources:**
- [src/specify_cli/extensions/__init__.py:62-218]()
- [tests/test_extensions.py:108-142]()

---

## Extension Lifecycle

Extensions are managed by `ExtensionManager`, which coordinates installation, removal, and registry persistence.

### Installation Flow

Title: Extension Installation and Agent Registration
```mermaid
graph TB
    subgraph "CLI Operation"
        Add["specify extension add"]
    end

    subgraph "Management Layer"
        Manager["ExtensionManager [src/specify_cli/extensions/__init__.py]"]
        Registry["ExtensionRegistry [src/specify_cli/extensions/__init__.py]"]
        Registrar["CommandRegistrar [src/specify_cli/agents.py]"]
    end

    subgraph "Persistence"
        FileReg[".specify/extensions/.registry"]
        DiskExt[".specify/extensions/{id}/"]
    end

    Add --> Manager
    Manager -- "validates" --> Registry
    Manager -- "extracts to" --> DiskExt
    Manager -- "records in" --> FileReg
    Manager -- "invokes" --> Registrar
```

**Installation Steps:**
1. **Source Resolution**: Downloads from URL (HTTPS enforced) or copies from local directory [src/specify_cli/extensions/_commands.py:133-160]().
2. **Security Checks**: Validates archive integrity (SHA256) and prevents directory traversal during extraction [src/specify_cli/extensions/__init__.py:31-40]().
3. **Compatibility Check**: Verifies `speckit_version` requirements using `version_satisfies` [src/specify_cli/extensions/__init__.py:43-43]().
4. **Command Registration**: Distributes command templates to agent-specific directories via `CommandRegistrar` [src/specify_cli/agents.py:48-54]().
5. **Event Refresh**: Updates native agent event hooks via `refresh_integration_events` [src/specify_cli/extensions/_commands.py:109-118]().

**Sources:**
- [src/specify_cli/extensions/__init__.py:167-215]()
- [src/specify_cli/extensions/_commands.py:74-160]()
- [src/specify_cli/agents.py:48-54]()
- [tests/test_extensions.py:4-10]()

---

## Catalog System

The catalog system enables discovery of extensions through a multi-catalog stack. It supports both official and community-contributed extensions.

| Catalog Type | Purpose | Source File |
| :--- | :--- | :--- |
| **Org Catalog** | Curated list of approved extensions for a team | `catalog.json` |
| **Community Catalog** | Reference list of community extensions | `catalog.community.json` |

**Resolution Logic:**
- **Priority**: Catalogs are resolved in a stack; higher priority (lower integer) catalogs can override entries in lower priority ones [src/specify_cli/extensions/__init__.py:185-205]().
- **Trust Model**: Catalogs are marked as `install_allowed: true` (trusted sources) or `install_allowed: false` (discovery-only) [src/specify_cli/extensions/_commands.py:48-53]().

**Sources:**
- [extensions/README.md:5-35]()
- [src/specify_cli/extensions/__init__.py:185-205]()
- [src/specify_cli/extensions/_commands.py:48-53]()

---

## Extension Capabilities

Extensions can extend the system in three primary ways:

1.  **Slash Commands**: New `/speckit.{ext}.{cmd}` commands for AI agents.
2.  **Hooks**: Automated triggers that run before or after core phases (e.g., `after_tasks`) [src/specify_cli/extensions/__init__.py:207-213]().
3.  **Artifacts**: Custom templates for specs, plans, or scripts that can be used by the Preset system [src/specify_cli/presets/__init__.py:39-43]().

### Hook Priority
Hooks use a priority system (default `10`) to determine execution order. Lower numbers run first [src/specify_cli/extensions/__init__.py:73-73](). The `normalize_priority` helper ensures corrupted registry data defaults safely [src/specify_cli/extensions/__init__.py:185-205]().

**Sources:**
- [src/specify_cli/extensions/__init__.py:73-213]()
- [src/specify_cli/presets/__init__.py:39-43]()
- [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:215-240]()

---

# Page: Using Extensions

# Using Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/EXTENSION-API-REFERENCE.md](extensions/EXTENSION-API-REFERENCE.md)
- [extensions/EXTENSION-DEVELOPMENT-GUIDE.md](extensions/EXTENSION-DEVELOPMENT-GUIDE.md)
- [extensions/EXTENSION-USER-GUIDE.md](extensions/EXTENSION-USER-GUIDE.md)
- [extensions/README.md](extensions/README.md)
- [extensions/RFC-EXTENSION-SYSTEM.md](extensions/RFC-EXTENSION-SYSTEM.md)
- [extensions/catalog.json](extensions/catalog.json)
- [extensions/selftest/commands/selftest.md](extensions/selftest/commands/selftest.md)
- [extensions/selftest/extension.yml](extensions/selftest/extension.yml)
- [extensions/template/extension.yml](extensions/template/extension.yml)
- [presets/README.md](presets/README.md)

</details>



This page guides users through discovering, installing, and managing Spec Kit extensions. Extensions are modular packages that add new commands and hooks to the Spec-Driven Development (SDD) workflow without bloating the core framework [extensions/README.md:1-3]().

For technical details on how the system resolves these extensions, see **7.4 Extension Architecture**. For the catalog data format, see **7.2 Extension Catalogs**.

---

## Extension Capabilities

Extensions are self-contained packages installed into the `.specify/extensions/` directory [extensions/RFC-EXTENSION-SYSTEM.md:35-36](). They allow for integration with external tools (Jira, Linear, GitHub), automation via hooks, and custom workflow sharing [extensions/EXTENSION-USER-GUIDE.md:21-29]().

They extend the environment in three primary ways:

1.  **Slash Commands**: New `/speckit.*` commands registered into the AI agent's command directory (e.g., `.claude/commands/`). These must follow the namespaced pattern `speckit.{extension-id}.{command-name}` [extensions/EXTENSION-API-REFERENCE.md:121-123]().
2.  **Hooks**: Optional or mandatory prompts that execute at lifecycle events like `after_tasks` or `after_implement` [extensions/EXTENSION-API-REFERENCE.md:68-80]().
3.  **Templates and Scripts**: Extensions can provide reusable templates and scripts that are resolved as `replace` strategies in the project [extensions/EXTENSION-API-REFERENCE.md:49-60]().

**Sources:** [extensions/EXTENSION-USER-GUIDE.md:21-36](), [extensions/EXTENSION-API-REFERENCE.md:42-80](), [extensions/RFC-EXTENSION-SYSTEM.md:35-36]()

---

## Extension Lifecycle

The following diagram bridges the user-facing CLI commands to the underlying Python classes and the resulting filesystem state.

**CLI to Code Entity Mapping**

```mermaid
flowchart TD
    subgraph "CLI Space"
        CMD_SEARCH["specify extension search"]
        CMD_ADD["specify extension add"]
        CMD_LIST["specify extension list"]
        CMD_INFO["specify extension info"]
    end

    subgraph "Code Entity Space"
        MGR["ExtensionManager"]
        REG["ExtensionRegistry"]
        CAT["ExtensionCatalog"]
        MAN["ExtensionManifest"]
    end

    subgraph "Filesystem Space"
        REG_FILE[".specify/extensions/.registry"]
        EXT_DIR[".specify/extensions/{id}/"]
        MANIFEST_FILE["extension.yml"]
        AGENT_CMD[".claude/commands/speckit.{id}.{cmd}.md"]
    end

    CMD_SEARCH --> CAT
    CMD_INFO --> MAN
    CMD_ADD --> MGR
    MGR --> MAN
    MGR --> REG
    REG --> REG_FILE
    CMD_LIST --> REG
    MGR --> EXT_DIR
    MAN --> MANIFEST_FILE
    MGR --> AGENT_CMD
```

**Sources:** [extensions/EXTENSION-API-REFERENCE.md:163-185](), [extensions/EXTENSION-USER-GUIDE.md:39-75](), [extensions/RFC-EXTENSION-SYSTEM.md:106-125]()

---

## Finding Extensions

### Searching Catalogs
The `specify extension search` command queries all active catalogs simultaneously, including the community catalog by default [extensions/EXTENSION-USER-GUIDE.md:79](). Results are annotated with their source catalog and installation status [extensions/EXTENSION-USER-GUIDE.md:79]().

| Command | Description |
|---|---|
| `specify extension search` | List all extensions across all active catalogs [extensions/EXTENSION-USER-GUIDE.md:83-87]() |
| `specify extension search <keyword>` | Search by name or description (e.g., `jira`) [extensions/EXTENSION-USER-GUIDE.md:89-97]() |
| `specify extension search --tag <tag>` | Filter by specific tags (e.g., `issue-tracking`) [extensions/EXTENSION-USER-GUIDE.md:99-107]() |
| `specify extension info <id>` | Show detailed manifest, requirements, and provided commands [extensions/EXTENSION-USER-GUIDE.md:123-138]() |

### Core and Community Catalogs
Spec Kit uses a dual-catalog system to balance trust and discovery [extensions/README.md:5-8]():
*   **Your Catalog (`catalog.json`)**: Default upstream catalog. Organizations often fork this to provide a curated list of approved extensions [extensions/README.md:9-16](). Core bundled extensions like `agent-context`, `assess`, `bug`, and `git` are managed here [extensions/catalog.json:6-65]().
*   **Community Reference Catalog (`catalog.community.json`)**: A reference for discovering community-contributed extensions [extensions/README.md:25-34]().

**Sources:** [extensions/EXTENSION-USER-GUIDE.md:79-138](), [extensions/README.md:9-35](), [extensions/catalog.json:1-67]()

---

## Installing Extensions

### Installation Methods
The CLI handles several installation flows to support both production use and local development:

1.  **From Catalog**: `specify extension add <id>` - Automatically downloads from the catalog's repository URL [extensions/EXTENSION-USER-GUIDE.md:143-148]().
2.  **Direct URL**: `specify extension add <id> --from <url>` - Installs from a specific ZIP or GitHub release URL [extensions/EXTENSION-USER-GUIDE.md:159-163]().
3.  **Development Mode**: `specify extension add --dev <path>` - Installs from a local directory for testing [extensions/EXTENSION-USER-GUIDE.md:166-171]().

**Data Flow during Installation**

```mermaid
flowchart TD
    START["specify extension add {id}"] --> FETCH["Download ZIP / Copy Dir"]
    FETCH --> VAL["ExtensionManifest Validation"]
    VAL --> COMPAT["Compatibility Check (speckit_version)"]
    COMPAT --> EXTRACT["Extract to .specify/extensions/{id}"]
    EXTRACT --> CONFIG["Create config from template"]
    EXTRACT --> REG_CMD["Register Agent Commands"]
    REG_CMD --> SKILLS["Auto-register Agent Skills (if --integration claude/codex/hermes)"]
    SKILLS --> DONE["Update .registry metadata"]
```

**Sources:** [extensions/EXTENSION-USER-GUIDE.md:141-203](), [extensions/EXTENSION-API-REFERENCE.md:16-41](), [extensions/RFC-EXTENSION-SYSTEM.md:138-141]()

---

## Using Extensions

### Extension Commands
Extensions add commands that appear in your AI agent (e.g., Claude Code). These commands are defined in the `provides.commands` section of the `extension.yml` manifest and must follow the namespaced format `speckit.{extension-id}.{command-name}` [extensions/EXTENSION-API-REFERENCE.md:42-48]().

**Example Usage in AI Agent:**
```text
/speckit.jira.specstoissues
```

### Extension Hooks
Some extensions provide hooks that execute after core commands. For instance, a Jira extension might hook into `after_tasks` to prompt the user to create Jira issues once the task list is generated [extensions/EXTENSION-USER-GUIDE.md:241-261](). Hooks can be mandatory or optional (prompting the user before execution) and are ordered by `priority` [extensions/EXTENSION-API-REFERENCE.md:68-80]().

Available hook points include `before_specify`, `after_specify`, `before_plan`, `after_plan`, `before_tasks`, `after_tasks`, `before_implement`, and `after_implement` [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:221-230]().

### Automatic Skill Registration
If your project uses a skills-based integration (e.g., `--integration claude`, `--integration codex`), extension commands are automatically registered as agent skills during installation [extensions/EXTENSION-USER-GUIDE.md:190-193](). This ensures that extensions are discoverable by agents using the [agentskills.io](https://agentskills.io) specification [extensions/EXTENSION-USER-GUIDE.md:192]().

**Sources:** [extensions/EXTENSION-USER-GUIDE.md:190-201](), [extensions/EXTENSION-USER-GUIDE.md:209-261](), [extensions/EXTENSION-API-REFERENCE.md:42-80](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:219-230]()

---

## Managing Extensions

The `specify extension` command group provides management utilities:

*   **List**: `specify extension list` - Shows all installed extensions, versions, and enabled status [extensions/EXTENSION-USER-GUIDE.md:267-281]().
*   **Update**: `specify extension update <id>` - Checks for updates and performs an in-place upgrade [extensions/EXTENSION-USER-GUIDE.md:283-304]().
*   **Disable/Enable**: `specify extension disable <id>` - Temporarily disables an extension without removing its files [extensions/EXTENSION-USER-GUIDE.md:306-309]().
*   **Remove**: `specify extension remove <id>` - Deletes the extension and unregisters its commands [extensions/EXTENSION-USER-GUIDE.md:315-322]().

**Sources:** [extensions/EXTENSION-USER-GUIDE.md:265-322](), [extensions/RFC-EXTENSION-SYSTEM.md:135]()

---

## Configuration Management

Most extensions require configuration to function (e.g., API keys for Jira). When an extension is installed, it typically creates a configuration file from a template [extensions/EXTENSION-USER-GUIDE.md:221-238]().

| Component | Purpose |
|---|---|
| `extension.yml` | Manifest defining metadata, commands, and default values [extensions/EXTENSION-API-REFERENCE.md:16-87](). |
| `config-template.yml` | A template file provided by the extension developer [extensions/template/extension.yml:67-71](). |
| `{id}-config.yml` | The active configuration file for the extension, typically located in `.specify/extensions/{id}/` [extensions/EXTENSION-USER-GUIDE.md:227-234](). |

**Sources:** [extensions/EXTENSION-USER-GUIDE.md:221-238](), [extensions/EXTENSION-API-REFERENCE.md:62-67](), [extensions/template/extension.yml:67-71]()

---

## Version Control Recommendations

To ensure team consistency while protecting secrets, follow these conventions [extensions/RFC-EXTENSION-SYSTEM.md:108-125]():

**Track in Git:**
*   `.specify/extensions.yml` (The project-wide extension configuration) [extensions/RFC-EXTENSION-SYSTEM.md:123]()
*   `.specify/extensions/<id>/extension.yml` (The manifest for the installed version) [extensions/RFC-EXTENSION-SYSTEM.md:117]()
*   `.specify/extensions/<id>/<id>-config.template.yml`

**Ignore in Git (`.gitignore`):**
*   `.specify/extensions/.registry/` (Local machine installation metadata) [extensions/RFC-EXTENSION-SYSTEM.md:115]()
*   `.specify/extensions/<id>/<id>-config.yml` (If it contains sensitive keys or personal settings) [extensions/RFC-EXTENSION-SYSTEM.md:124]()

**Sources:** [extensions/RFC-EXTENSION-SYSTEM.md:108-125](), [extensions/EXTENSION-USER-GUIDE.md:221-238]()

---

# Page: Extension Catalogs

# Extension Catalogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/skills/add-community-extension/SKILL.md](.github/skills/add-community-extension/SKILL.md)
- [docs/community/extensions.md](docs/community/extensions.md)
- [extensions/catalog.community.json](extensions/catalog.community.json)
- [src/specify_cli/catalogs.py](src/specify_cli/catalogs.py)
- [src/specify_cli/integrations/catalog.py](src/specify_cli/integrations/catalog.py)
- [tests/integrations/test_integration_catalog.py](tests/integrations/test_integration_catalog.py)

</details>



This page documents the extension catalog system in Spec Kit, which enables discovery and installation of extensions from multiple sources. For information about using extensions once installed, see [7.1 Using Extensions](). For developing your own extensions, see [7.3 Developing Extensions]().

The catalog system provides a hierarchical, multi-source registry of available extensions with organizational control, community discovery, and security policies.

---

## Catalog Stack Architecture

Spec Kit uses a **catalog stack** that resolves extension sources from multiple layers with priority-based merging. This architecture is shared across extensions, integrations, presets, and workflows via the `CatalogStackBase` class [src/specify_cli/catalogs.py:29-35]().

### Resolution Hierarchy

The `ExtensionCatalog.get_active_catalogs()` method resolves catalogs in the following order (first match wins):

Title: Catalog Resolution Stack
```mermaid
graph TB
    Request["ExtensionCatalog.get_active_catalogs()"]
    
    Request --> Layer1["1. SPECKIT_CATALOG_URL<br/>environment variable"]
    Layer1 -->|set| SingleCatalog["Return single CatalogEntry<br/>install_allowed=true"]
    Layer1 -->|not set| Layer2
    
    Layer2["2. Project-level config<br/>.specify/extension-catalogs.yml"]
    Layer2 -->|exists| ProjectStack["Parse catalogs list<br/>Sort by priority"]
    Layer2 -->|not exists| Layer3
    
    Layer3["3. User-level config<br/>~/.specify/extension-catalogs.yml"]
    Layer3 -->|exists| UserStack["Parse catalogs list<br/>Sort by priority"]
    Layer3 -->|not exists| Layer4
    
    Layer4["4. Built-in defaults"]
    Layer4 --> DefaultStack["List of CatalogEntry:<br/>1. DEFAULT_CATALOG_URL priority=1 install=true<br/>2. COMMUNITY_CATALOG_URL priority=2 install=false"]
    
    ProjectStack --> Return["Return List[CatalogEntry]"]
    UserStack --> Return
    DefaultStack --> Return
    SingleCatalog --> Return
```

**Sources:** [src/specify_cli/extensions.py:909-956](), [src/specify_cli/catalogs.py:84-115](), [src/specify_cli/integrations/catalog.py:95-152](), [tests/integrations/test_integration_catalog.py:137-182]()

### CatalogEntry Dataclass

Each catalog in the stack is represented by a `CatalogEntry` instance [src/specify_cli/catalogs.py:18-26](). The `IntegrationCatalog` uses a specific subclass `IntegrationCatalogEntry` [src/specify_cli/integrations/catalog.py:67-69]():

| Field | Type | Description |
|-------|------|-------------|
| `url` | `str` | HTTPS URL to catalog JSON file |
| `name` | `str` | Human-readable catalog name |
| `priority` | `int` | Sort order (lower = higher priority) |
| `install_allowed` | `bool` | Whether extensions/integrations can be installed from this catalog |
| `description` | `str` | Optional catalog description |

**Sources:** [src/specify_cli/catalogs.py:18-26](), [src/specify_cli/integrations/catalog.py:67-69](), [tests/integrations/test_integration_catalog.py:51-75]()

---

## Built-in Catalogs

Spec Kit provides two built-in catalog files with distinct purposes:

### catalog.json (Default Catalog)

- **Purpose:** Organization-controlled installable extensions.
- **Default state:** Contains core bundled extensions such as `agent-context`, `bug`, and `git` [extensions/catalog.json:5-66]().
- **URL:** `https://raw.githubusercontent.com/github/spec-kit/main/extensions/catalog.json` [src/specify_cli/extensions.py:797-797]()
- **Policy:** `install_allowed=true`
- **Priority:** 1 (highest)
- **Use case:** Organizations fork the repo and populate this with approved extensions.

**Sources:** [extensions/catalog.json:1-67](), [src/specify_cli/extensions.py:797-798]()

### catalog.community.json (Community Catalog)

- **Purpose:** Community extension discovery (browse-only).
- **State:** Contains community-contributed extensions like `adrkit`, `aide`, `agent-assign`, and `agent-governance` [extensions/catalog.community.json:6-182]().
- **URL:** `https://raw.githubusercontent.com/github/spec-kit/main/extensions/catalog.community.json` [src/specify_cli/extensions.py:798-798]()
- **Policy:** `install_allowed=false` (Default for community to encourage curation).
- **Priority:** 2
- **Use case:** Discover extensions, then add approved ones to your organization's `catalog.json`.

Title: Discovery to Installation Flow
```mermaid
graph LR
    subgraph "Built-in Stack"
        Default["catalog.json<br/>DEFAULT_CATALOG_URL<br/>priority=1<br/>install_allowed=true<br/>(Contains git, bug)"]
        Community["catalog.community.json<br/>COMMUNITY_CATALOG_URL<br/>priority=2<br/>install_allowed=false<br/>(aide, arch, etc.)"]
    end
    
    subgraph "Organization Fork"
        OrgCatalog["catalog.json<br/>Populated with<br/>approved extensions"]
    end
    
    subgraph "Discovery Flow"
        Browse["User browses<br/>catalog.community.json"]
        Review["Organization reviews<br/>extension code"]
        Copy["Copy entry to<br/>org catalog.json"]
        Install["Team members<br/>can install"]
    end
    
    Community --> Browse
    Browse --> Review
    Review --> Copy
    Copy --> OrgCatalog
    OrgCatalog --> Install
```

**Sources:** [extensions/catalog.community.json:1-182](), [src/specify_cli/extensions.py:797-798](), [docs/community/extensions.md:8-16]()

---

## Catalog Configuration Files

### Project-Level Configuration

Create `.specify/extension-catalogs.yml` (or `integration-catalogs.yml` for integrations) to define project-specific catalog sources. The `CatalogStackBase._load_catalog_config` method parses this file to build the stack [src/specify_cli/catalogs.py:98-185]().

```yaml
catalogs:
  - name: "org-approved"
    url: "https://example.com/spec-kit/catalog.json"
    priority: 1
    install_allowed: true
    description: "Organization approved extensions"
  
  - name: "community"
    url: "https://raw.githubusercontent.com/github/spec-kit/main/extensions/catalog.community.json"
    priority: 10
    install_allowed: false
    description: "Browse-only community extensions"
```

**Important:** If this file exists but contains no catalogs or all catalogs lack URLs, the system raises a `VALIDATION_ERROR_TYPE` (fail-closed for security) [src/specify_cli/catalogs.py:125-129]().

### Environment Variable Override

Set `SPECKIT_CATALOG_URL` (or `SPECKIT_INTEGRATION_CATALOG_URL`) to replace the entire catalog stack with a single source. This is handled at the start of `get_active_catalogs()` [src/specify_cli/extensions.py:927-938](), [src/specify_cli/integrations/catalog.py:106-126]().

---

## Catalog JSON Structure

Each catalog is a JSON file conforming to the schema version `1.0` [extensions/catalog.json:2-2](), [extensions/catalog.community.json:2-2]().

```json
{
  "schema_version": "1.0",
  "updated_at": "2026-06-05T00:00:00Z",
  "catalog_url": "https://raw.githubusercontent.com/github/spec-kit/main/extensions/catalog.json",
  "extensions": {
    "git": {
      "name": "Git Branching Workflow",
      "id": "git",
      "version": "1.0.0",
      "description": "Feature branch creation...",
      "author": "spec-kit-core",
      "repository": "https://github.com/github/spec-kit",
      "bundled": true,
      "tags": ["git", "branching", "workflow", "core"]
    }
  }
}
```

### Shape Validation

The system uses `_catalog_shape_error` to ensure the JSON contains the required `schema_version` and `extensions` (or `integrations`) keys [src/specify_cli/integrations/catalog.py:44-60]().

**Sources:** [extensions/catalog.json:1-67](), [extensions/catalog.community.json:1-182](), [src/specify_cli/integrations/catalog.py:44-60](), [tests/integrations/test_integration_catalog.py:22-45]()

---

## Multi-Catalog Search and Merge

### Search Flow

The `ExtensionCatalog.search()` method iterates through the resolved stack, fetching and merging data [src/specify_cli/extensions.py:1045-1094]().

Title: Multi-Catalog Search Logic
```mermaid
graph TB
    Search["ExtensionCatalog.search(query, tag, author)"]
    
    Search --> GetActive["ExtensionCatalog.get_active_catalogs()"]
    GetActive --> CatalogList["List[CatalogEntry]<br/>sorted by priority"]
    
    CatalogList --> Loop["For each catalog entry<br/>(in priority order)"]
    
    Loop --> Fetch["ExtensionCatalog._fetch_single_catalog(entry)"]
    Fetch --> CheckCache{"Check cache via<br/>catalog-{hash}.json"}
    CheckCache -->|yes| ReturnCache["Return cached data"]
    CheckCache -->|no| Network["urllib.request.urlopen(url)"]
    Network --> SaveCache["Save to cache:<br/>catalog-{hash}.json<br/>catalog-{hash}-metadata.json"]
    
    ReturnCache --> Merge
    SaveCache --> Merge
    
    Merge["ExtensionCatalog._get_merged_extensions()"]
    Merge --> Annotate["Annotate each extension:<br/>_catalog_name<br/>_install_allowed"]
    Annotate --> Filter["Apply filters:<br/>query, tag, author, verified"]
    Filter --> Results["Return List[Dict[str, Any]]"]
    
    Fetch -->|error| Skip["Print warning<br/>Continue to next catalog"]
    Skip --> Merge
```

**Sources:** [src/specify_cli/extensions.py:1045-1094](), [src/specify_cli/extensions.py:1166-1219](), [src/specify_cli/integrations/catalog.py:156-200]()

### Conflict Resolution

When the same ID appears in multiple catalogs, **higher priority (lower priority number) wins**. This is implemented in `_get_merged_extensions()` [src/specify_cli/extensions.py:1082-1089]().

---

## Security and Validation

### HTTPS Enforcement

The `_validate_catalog_url()` method (defined in `CatalogStackBase`) enforces HTTPS for all remote catalogs. HTTP is only permitted for `localhost`, `127.0.0.1`, and `::1` [src/specify_cli/catalogs.py:70-96]().

### install_allowed Policy

The `install_allowed` flag in `CatalogEntry` is checked during the installation flow [src/specify_cli/extensions.py:1256-1259](). If an extension is found in a catalog where `install_allowed` is `false` (like the community catalog), the CLI prevents the installation unless a manual `--from <url>` override is provided [extensions/selftest/commands/selftest.md:27-38]().

Title: Installation Policy Enforcement
```mermaid
graph TB
    Add["specify extension add aide"]
    
    Add --> Resolve["ExtensionCatalog.get_extension_info('aide')"]
    Resolve --> Found["Extension found<br/>with _install_allowed"]
    
    Found --> Check{"_install_allowed<br/>== true?"}
    
    Check -->|yes| Download["ExtensionCatalog.download_extension('aide')"]
    Download --> Install["ExtensionManager.install_from_zip()"]
    
    Check -->|no| Error["Error: Installation not allowed<br/>from this catalog"]
    
    Install --> Success["Extension installed"]
```

**Sources:** [src/specify_cli/extensions.py:1256-1259](), [src/specify_cli/catalogs.py:70-96](), [tests/integrations/test_integration_catalog.py:81-130](), [extensions/selftest/commands/selftest.md:27-38]()

---

## Key Classes and Methods

| Class | Method | Purpose |
|-------|--------|---------|
| `CatalogStackBase` | `_validate_catalog_url()` | Shared HTTPS enforcement logic [src/specify_cli/catalogs.py:70](). |
| `ExtensionCatalog` | `get_active_catalogs()` | Resolve catalog stack based on environment and config [src/specify_cli/extensions.py:909](). |
| `IntegrationCatalog` | `get_active_catalogs()` | Resolve integration catalog stack [src/specify_cli/integrations/catalog.py:95](). |
| `ExtensionCatalog` | `_fetch_single_catalog()` | Fetch catalog JSON with per-URL caching [src/specify_cli/extensions.py:1166](). |
| `IntegrationCatalog` | `_fetch_single_catalog()` | Fetch integration catalog with caching [src/specify_cli/integrations/catalog.py:156](). |
| `ExtensionManager` | `install_from_zip()` | Extract, validate, and register extension in the project [src/specify_cli/extensions.py:505](). |

**Sources:** [src/specify_cli/catalogs.py:29-185](), [src/specify_cli/extensions.py:794-1308](), [src/specify_cli/integrations/catalog.py:76-200]()

---

# Page: Developing Extensions

# Developing Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bundle_submission.yml](.github/ISSUE_TEMPLATE/bundle_submission.yml)
- [.github/ISSUE_TEMPLATE/extension_submission.yml](.github/ISSUE_TEMPLATE/extension_submission.yml)
- [.github/ISSUE_TEMPLATE/preset_submission.yml](.github/ISSUE_TEMPLATE/preset_submission.yml)
- [extensions/EXTENSION-API-REFERENCE.md](extensions/EXTENSION-API-REFERENCE.md)
- [extensions/EXTENSION-DEVELOPMENT-GUIDE.md](extensions/EXTENSION-DEVELOPMENT-GUIDE.md)
- [extensions/EXTENSION-PUBLISHING-GUIDE.md](extensions/EXTENSION-PUBLISHING-GUIDE.md)
- [extensions/EXTENSION-USER-GUIDE.md](extensions/EXTENSION-USER-GUIDE.md)
- [extensions/README.md](extensions/README.md)
- [extensions/RFC-EXTENSION-SYSTEM.md](extensions/RFC-EXTENSION-SYSTEM.md)
- [extensions/template/extension.yml](extensions/template/extension.yml)
- [presets/PUBLISHING.md](presets/PUBLISHING.md)
- [presets/README.md](presets/README.md)

</details>



This page provides a technical guide for creating Spec Kit extensions. It covers the `extension.yml` manifest structure, command file format, hook definitions, and the configuration system. For information about installing and using extensions, see [7.1 Using Extensions](). For catalog submission and distribution, see [7.2 Extension Catalogs](). For architectural details about the extension system implementation, see [7.4 Extension Architecture]().

## Extension Manifest Structure

Every extension requires an `extension.yml` manifest file in its root directory. The `ExtensionManifest` class [src/specify_cli/extensions.py:142-142]() validates this file against a strict schema.

### Manifest Schema

Title: Extension Manifest Components
```mermaid
graph TB
    Manifest["extension.yml"]
    
    Manifest --> SchemaVer["schema_version: '1.0'"]
    Manifest --> Extension["extension: {...}"]
    Manifest --> Requires["requires: {...}"]
    Manifest --> Provides["provides: {...}"]
    Manifest --> Hooks["hooks: {...}<br/>(optional)"]
    Manifest --> Config["config: {...}<br/>(optional)"]
    
    Extension --> ExtID["id: 'my-extension'<br/>(lowercase, alphanumeric, hyphens)"]
    Extension --> ExtName["name: 'My Extension'"]
    Extension --> ExtVersion["version: '1.0.0'<br/>(semantic versioning)"]
    Extension --> ExtDesc["description: '...'"]
    Extension --> ExtAuthor["author: '...'"]
    Extension --> ExtRepo["repository: 'https://...'<br/>(optional)"]
    Extension --> ExtLicense["license: 'MIT'<br/>(optional)"]
    
    Requires --> SpecVer["speckit_version: '>=0.1.0'<br/>(version specifier)"]
    Requires --> Tools["tools: [...]<br/>(optional)"]
    
    Provides --> Commands["commands: [...]"]
    Provides --> Templates["templates: [...]"]
    Provides --> Scripts["scripts: [...]"]
    
    Commands --> Cmd1["- name: 'speckit.{ext}.{cmd}'<br/>  file: 'commands/cmd.md'<br/>  description: '...'<br/>  aliases: [...]"]
    
    Hooks --> Hook1["after_tasks:<br/>  command: 'speckit.{ext}.{cmd}'<br/>  optional: true/false<br/>  prompt: '...'<br/>  condition: '...'"]
    
    Config --> Defaults["defaults:<br/>  {nested config}"]
```
**Sources:** [src/specify_cli/extensions.py:142-208](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:16-61](), [extensions/EXTENSION-API-REFERENCE.md:22-87]()

### Required Fields

The `ExtensionManifest` class enforces these required top-level fields [src/specify_cli/extensions.py:185-188]():

| Field | Type | Validation | Example |
|-------|------|------------|---------|
| `schema_version` | string | Must be `"1.0"` [src/specify_cli/extensions.py:191-195]() | `"1.0"` |
| `extension.id` | string | Lowercase alphanumeric + hyphens: `^[a-z0-9-]+$` [src/specify_cli/extensions.py:204-209]() | `"jira"` |
| `extension.name` | string | Human-readable name [src/specify_cli/extensions.py:199-199]() | `"Jira Integration"` |
| `extension.version` | string | Semantic version (X.Y.Z) [src/specify_cli/extensions.py:211-214]() | `"1.0.0"` |
| `extension.description` | string | Brief description [src/specify_cli/extensions.py:199-199]() | `"Create Jira issues from specs"` |
| `requires.speckit_version` | string | Version specifier (e.g., `>=0.1.0`) [src/specify_cli/extensions.py:146-146]() | `">=0.1.0"` |
| `provides` | object | At least one of `commands`, `templates`, `scripts`, `hooks`, or `events` is required [extensions/EXTENSION-API-REFERENCE.md:43-43]() | See [Provides section](#provides-and-resources) |

**Sources:** [src/specify_cli/extensions.py:142-214](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:136-190](), [extensions/EXTENSION-API-REFERENCE.md:22-43]()

## Provides and Resources

Extensions can provide commands, templates, and scripts. Unlike presets, extension-provided templates and scripts always resolve using the `replace` strategy; composable strategies like `wrap` or `append` are rejected for extensions [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:211-211](), [extensions/EXTENSION-API-REFERENCE.md:138-142]().

### Command Naming Convention
All command names must follow the pattern `speckit.{extension-id}.{command-name}` [src/specify_cli/extensions.py:49-49](). This is validated with the regex `^speckit\.([a-z0-9-]+)\.([a-z0-9-]+)$` [src/specify_cli/extensions.py:49-49]().

### Templates and Scripts
Templates and scripts use a plain slug pattern `^[a-z0-9-]+$` rather than the namespaced command pattern [extensions/EXTENSION-API-REFERENCE.md:127-133]().

```yaml
provides:
  templates:
    - name: "myext-template"
      file: "templates/myext-template.md"
  scripts:
    - name: "myext-collect"
      file: "scripts/collect.py"
      runtimes: ["python"] # Informational metadata
```

**Sources:** [extensions/EXTENSION-API-REFERENCE.md:49-60](), [extensions/EXTENSION-API-REFERENCE.md:127-149]()

## Creating Commands

Extension commands are markdown files with YAML frontmatter that get registered in AI agent directories by the `CommandRegistrar` [src/specify_cli/agents.py:43-49]().

### Command Registration Data Flow

Title: Extension Command Registration Logic
```mermaid
graph LR
    SourceFile["commands/hello.md<br/>(in extension)"]
    
    SourceFile --> Parser["CommandRegistrar.parse_frontmatter"]
    
    Parser --> Frontmatter["YAML Frontmatter<br/>---<br/>description: '...'<br/>tools: [...]<br/>---"]
    Parser --> Body["Command Body<br/>(markdown)<br/><br/>$ARGUMENTS"]
    
    Frontmatter --> Rewriter["CommandRegistrar.rewrite_project_relative_paths"]
    Rewriter --> Register["CommandRegistrar.render_markdown_command"]
    Body --> Register
    
    Register --> ClaudeFile[".claude/commands/<br/>speckit.ext.hello.md"]
    Register --> GitHubFile[".github/agents/<br/>speckit.ext.hello.agent.md"]
    Register --> SkillsFile["Automatic Agent Skill Registration"]
```
**Sources:** [src/specify_cli/agents.py:100-130](), [src/specify_cli/agents.py:172-195](), [extensions/EXTENSION-USER-GUIDE.md:190-203]()

### Frontmatter Structure

The frontmatter section uses YAML [src/specify_cli/agents.py:100-128]():

```markdown
---
description: "Say hello command"
tools:                              # Optional: AI tools this command uses
  - 'some-tool/function'
scripts:                            # Optional: Helper scripts
  sh: ../../scripts/bash/helper.sh
  ps: ../../scripts/powershell/helper.ps1
---

# Hello Command

This command says hello!

The AI agent will receive: $ARGUMENTS
```

The `description` field is required for the agent to understand the command purpose. Scripts can reference core spec-kit scripts via relative paths that are rewritten by `rewrite_project_relative_paths` to point to `.specify/scripts/` [src/specify_cli/agents.py:172-195]().

**Sources:** [src/specify_cli/agents.py:100-195](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:231-287]()

### Argument Placeholder

Use `$ARGUMENTS` in markdown-based commands. This placeholder is handled by the AI agent at runtime to pass user input to the scripts [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:246-265]().

**Sources:** [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:246-265](), [extensions/template/extension.yml:89-98]()

## Hook System

Hooks allow extensions to execute commands at specific lifecycle events in the core workflow. The `HookExecutor` class manages these triggers [tests/test_extensions.py:32-32]().

### Hook Events

Extensions can register hooks for these events [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:197-207](), [extensions/EXTENSION-API-REFERENCE.md:219-229]():

| Event | Triggered After | Use Case |
|-------|----------------|----------|
| `after_specify` | `/speckit.specify` completes | Validate specification format |
| `after_plan` | `/speckit.plan` completes | Sync design to external tools |
| `after_tasks` | `/speckit.tasks` completes | Create project management tickets [extensions/template/extension.yml:77-81]() |
| `after_implement` | `/speckit.implement` completes | Run quality checks |
| `after_analyze` | `/speckit.analyze` completes | Update external analysis dashboards |
| `after_checklist` | `/speckit.checklist` completes | Post-process generated checklists |
| `after_clarify` | `/speckit.clarify` completes | Sync clarifications to external systems |
| `after_constitution` | `/speckit.constitution` completes | Update external governance docs |
| `after_taskstoissues` | `/speckit.taskstoissues` completes | Link external issues back to Spec Kit |

**Sources:** [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:197-207](), [extensions/template/extension.yml:75-81](), [extensions/EXTENSION-API-REFERENCE.md:219-229]()

### Hook Configuration Diagram

Title: Hook Registration Architecture
```mermaid
graph TB
    Manifest["extension.yml<br/>hooks section"]
    
    Manifest --> HookDef["after_tasks:<br/>  command: 'speckit.jira.specstoissues'<br/>  optional: true<br/>  prompt: 'Create Jira issues?'<br/>  description: 'Auto-create tickets'"]
    
    HookDef --> Register["ExtensionManager.install_from_directory"]
    
    Register --> ProjectHooks["ExtensionRegistry<br/>(event-to-command mapping)"]
```
**Sources:** [src/specify_cli/extensions.py:128-134](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:52-57]()

### Hook Definition Structure

A hook event can be a single mapping or a list of mappings [src/specify_cli/extensions.py:128-134]().

```yaml
hooks:
  after_tasks:
    command: speckit.my-ext.hello
    priority: 10            # Run order (default: 10)
    optional: true          # User will be prompted
    prompt: "Run hello command?"
    description: "Demonstrates hook functionality"
```

| Field | Required | Description |
|-------|----------|-------------|
| `command` | Yes | Command to execute (typically from `provides.commands`) [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:211-212]() |
| `priority` | No | Execution order (lower runs first, default 10) [src/specify_cli/extensions.py:53-53]() |
| `optional` | No | If true, prompt user before executing [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:213-213]() |
| `prompt` | No | Prompt text for optional hooks [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:214-214]() |

**Sources:** [src/specify_cli/extensions.py:53-53](), [src/specify_cli/extensions.py:128-134](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:209-217]()

## Configuration System

Extensions use a layered configuration hierarchy to merge settings. The `ConfigManager` handles the merging of these layers [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:307-314]().

### Configuration Layer Diagram

Title: Extension Configuration Priority
```mermaid
graph TB
    Request["Config Resolution"]
    
    Request --> Layer1["Layer 1: Defaults<br/>extension.yml → defaults"]
    
    Layer1 --> Layer2["Layer 2: Project Config<br/>.specify/extensions/{ext-id}/{ext-id}-config.yml"]
    
    Layer2 --> Layer3["Layer 3: Local Config<br/>.specify/extensions/{ext-id}/local-config.yml"]
    
    Layer3 --> Layer4["Layer 4: Environment Variables<br/>SPECKIT_{EXT_ID}_{SECTION}_{KEY}"]
    
    Layer4 --> Final["Final Merged Config Object"]
```
**Sources:** [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:307-314](), [extensions/template/extension.yml:105-113]()

### Default Configuration in Manifest

Define defaults in `extension.yml` to provide baseline settings [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:221-223]():

```yaml
defaults:
  feature:
    enabled: true
    auto_sync: false
```

**Sources:** [extensions/template/extension.yml:105-113](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:221-223]()

## Extension File Structure

### Directory Layout

Extensions should follow a standard directory structure to ensure compatibility with `ExtensionManager` [extensions/EXTENSION-PUBLISHING-GUIDE.md:31-52]().

```text
your-extension/
├── extension.yml              # Required: Extension manifest
├── README.md                  # Required: Documentation
├── LICENSE                    # Required: License file
├── CHANGELOG.md               # Recommended: Version history
├── commands/                  # Extension commands
│   ├── command1.md
│   └── command2.md
├── config-template.yml        # Config template (if needed)
└── docs/                      # Additional documentation
```

**Sources:** [extensions/EXTENSION-PUBLISHING-GUIDE.md:31-52](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:63-81]()

## Validation and Compatibility

### Manifest Validation

The `ExtensionManifest` class validates manifests on installation [src/specify_cli/extensions.py:183-214]():

1.  **Required Fields**: Checks for `schema_version`, `extension`, `requires`, and `provides` [src/specify_cli/extensions.py:185-188]().
2.  **ID Format**: Validates `extension.id` against lowercase alphanumeric with hyphens [src/specify_cli/extensions.py:204-209]().
3.  **Version Format**: Ensures `extension.version` is a valid semantic version [src/specify_cli/extensions.py:211-214]().
4.  **Schema Version**: Validates against `SCHEMA_VERSION = "1.0"` [src/specify_cli/extensions.py:191-195]().

**Sources:** [src/specify_cli/extensions.py:142-214](), [extensions/EXTENSION-PUBLISHING-GUIDE.md:84-92]()

### Version Compatibility Check

Spec Kit validates version requirements during installation [src/specify_cli/extensions.py:146-146]():

```yaml
requires:
  speckit_version: ">=0.1.0"
```

This ensures the extension is compatible with the installed version of the CLI [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:30-31]().

**Sources:** [src/specify_cli/extensions.py:142-146](), [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:162-173]()

## Testing Extensions

### Local Development Installation

Install from a local directory during development to test changes immediately using the `--dev` flag [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:105-110](). This bypasses the catalog download process.

```bash
cd /path/to/spec-kit-project
specify extension add --dev /path/to/my-extension
```

### Verification

Check the status of your installed extension using the CLI [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:112-121]():

```bash
specify extension list
```

Verify that the commands are correctly registered and visible to the agent. If using Claude, commands will be available in `.claude/commands/speckit.ext.hello.md` [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:123-132]().

**Sources:** [extensions/EXTENSION-DEVELOPMENT-GUIDE.md:105-134](), [extensions/EXTENSION-USER-GUIDE.md:166-171]()

---

# Page: Extension Architecture

# Extension Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/extensions.md](docs/reference/extensions.md)
- [src/specify_cli/_download_security.py](src/specify_cli/_download_security.py)
- [src/specify_cli/agents.py](src/specify_cli/agents.py)
- [src/specify_cli/extensions/__init__.py](src/specify_cli/extensions/__init__.py)
- [src/specify_cli/extensions/_commands.py](src/specify_cli/extensions/_commands.py)
- [src/specify_cli/presets/__init__.py](src/specify_cli/presets/__init__.py)
- [src/specify_cli/presets/_commands.py](src/specify_cli/presets/_commands.py)
- [tests/test_download_security.py](tests/test_download_security.py)
- [tests/test_extension_skills.py](tests/test_extension_skills.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_presets.py](tests/test_presets.py)

</details>



This page provides a deep dive into the internal architecture of Spec Kit's extension system. It covers the implementation details of core classes (`ExtensionManager`, `CommandRegistrar`, `HookExecutor`, `ConfigManager`), data flow patterns, and the 4-layer configuration hierarchy.

For information about **using** extensions as an end user, see [7.1 Using Extensions](). For details on **developing** extensions, see [7.3 Developing Extensions](). For catalog management, see [7.2 Extension Catalogs]().

---

## Core Architecture Overview

The extension system is built around five primary classes that handle different aspects of the extension lifecycle.

### System Component Map

Title: Extension System Component Interaction
```mermaid
graph TB
    subgraph "Public API Layer"
        EM["ExtensionManager<br/>Installation/Removal Coordinator"]
        EC["ExtensionCatalog<br/>Discovery & Download"]
    end
    
    subgraph "Validation & Metadata Layer"
        EMF["ExtensionManifest<br/>extension.yml Parser"]
        ER["ExtensionRegistry<br/>.registry Persistence"]
    end
    
    subgraph "Integration Layer"
        CR["CommandRegistrar<br/>AI Agent Command Files"]
        HE["HookExecutor<br/>Lifecycle Events"]
        CM["ConfigManager<br/>4-Layer Config Resolution"]
    end
    
    subgraph "Storage"
        FS[".specify/extensions/<br/>Extension Files"]
        REG[".specify/extensions/.registry<br/>JSON Metadata"]
        HOOKS[".specify/extensions.yml<br/>Hook Definitions"]
        CMDS["AI Agent Dirs<br/>.claude/skills/<br/>.github/agents/<br/>etc."]
    end
    
    EM --> EMF
    EM --> ER
    EM --> CR
    EM --> HE
    EM --> FS
    
    CR --> CMDS
    HE --> HOOKS
    HE --> CM
    ER --> REG
    
    EC --> EM
```

**Sources:** [src/specify_cli/extensions/__init__.py:4-46](), [src/specify_cli/extensions/__init__.py:328-685]()

---

## Class Responsibilities

### ExtensionManager

The `ExtensionManager` class is the primary coordinator for extension operations. It orchestrates installation, removal, and updates by delegating to specialized components.

| Method | Purpose |
|--------|---------|
| `install_from_directory()` | Install extension from local path, validate compatibility, copy files, register commands/hooks [src/specify_cli/extensions/__init__.py:439-514]() |
| `install_from_zip()` | Extract ZIP safely (Zip Slip prevention), delegate to `install_from_directory()` [src/specify_cli/extensions/__init__.py:516-557]() |
| `remove()` | Unregister commands/hooks, backup configs, delete extension directory [src/specify_cli/extensions/__init__.py:623-685]() |
| `list_installed()` | Query registry and return extension metadata with counts [src/specify_cli/extensions/__init__.py:559-586]() |
| `get_extension()` | Load and parse manifest for specific extension [src/specify_cli/extensions/__init__.py:588-604]() |

**Key attributes:**
- `project_root`: Path to project directory [src/specify_cli/extensions/__init__.py:346-347]()
- `extensions_dir`: Resolves to `.specify/extensions/` [src/specify_cli/extensions/__init__.py:349-350]()
- `registry`: Instance of `ExtensionRegistry` [src/specify_cli/extensions/__init__.py:355-356]()

**Sources:** [src/specify_cli/extensions/__init__.py:328-685]()

---

### ExtensionManifest

The `ExtensionManifest` class validates and parses `extension.yml` files according to a strict schema.

Title: ExtensionManifest Validation Pipeline
```mermaid
graph LR
    YAML["extension.yml<br/>Raw YAML File"]
    PARSE["_load_yaml()<br/>YAML Parser"]
    VALIDATE["_validate()<br/>Schema Validator"]
    PROPS["Properties<br/>id, name, version<br/>commands, hooks"]
    
    YAML --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> PROPS
    
    VALIDATE -->|ValidationError| FAIL["Raise ValidationError"]
```

**Validation rules:**
- Schema version must be `"1.0"` [src/specify_cli/extensions/__init__.py:161-161]()
- Extension ID: lowercase alphanumeric + hyphens only (regex: `^[a-z0-9-]+$`) [src/specify_cli/extensions/__init__.py:204-208]()
- Version: valid semantic version (validated via `packaging.version.Version`) [src/specify_cli/extensions/__init__.py:211-214]()
- Command names: must follow pattern `speckit.{extension}.{command}` [src/specify_cli/extensions/__init__.py:62-62]()
- At least one command or hook required [src/specify_cli/extensions/__init__.py:238-241]()

**Sources:** [src/specify_cli/extensions/__init__.py:158-245](), [tests/test_extensions.py:108-142]()

---

### ExtensionRegistry

The `ExtensionRegistry` manages persistent metadata about installed extensions in `.specify/extensions/.registry` (JSON format) [src/specify_cli/extensions/__init__.py:247-251]().

**Data structure:**
```json
{
  "schema_version": "1.0",
  "extensions": {
    "extension-id": {
      "version": "1.0.0",
      "source": "local|zip|catalog",
      "enabled": true,
      "installed_at": "2024-01-15T10:30:00+00:00",
      "manifest_hash": "sha256:abc123...",
      "registered_commands": {
        "claude": ["speckit.ext.cmd1"],
        "copilot": ["speckit.ext.cmd1"]
      }
    }
  }
}
```

**Key methods:**

| Method | Behavior | Use Case |
|--------|----------|----------|
| `add()` | Creates new entry with `installed_at` timestamp [src/specify_cli/extensions/__init__.py:304-326]() | Initial installation |
| `update()` | Merges new metadata, **preserves** `installed_at` [src/specify_cli/extensions/__init__.py:328-349]() | Enable/disable, metadata updates |
| `restore()` | Replaces entry completely (including timestamp) [src/specify_cli/extensions/__init__.py:351-362]() | Rollback after failed update |
| `get()` | Returns **deep copy** of entry [src/specify_cli/extensions/__init__.py:289-294]() | Safe read access |
| `list()` | Returns **deep copy** of all entries [src/specify_cli/extensions/__init__.py:282-287]() | Prevent mutation |

**Sources:** [src/specify_cli/extensions/__init__.py:247-365]()

---

## Installation Flow

The installation process follows a multi-stage pipeline with validation, file copying, and integration steps.

Title: Extension Installation Sequence
```mermaid
sequenceDiagram
    participant CLI as specify extension add
    participant EC as ExtensionCatalog
    participant EM as ExtensionManager
    participant EMF as ExtensionManifest
    participant FS as File System
    participant CR as CommandRegistrar
    participant HE as HookExecutor
    participant ER as ExtensionRegistry
    
    CLI->>EC: download_extension(ext_id)
    EC->>FS: Download ZIP to .cache/downloads/
    EC-->>CLI: zip_path
    
    CLI->>EM: install_from_zip(zip_path, version)
    EM->>FS: Extract ZIP to temp dir
    Note over EM,FS: Zip Slip prevention:<br/>validate all paths before extraction
    
    EM->>EMF: new ExtensionManifest(temp_dir/extension.yml)
    EMF->>EMF: _validate() schema & fields
    EMF-->>EM: manifest
    
    EM->>EM: check_compatibility(manifest, version)
    Note over EM: Verify speckit_version specifier
    
    EM->>ER: is_installed(manifest.id)?
    ER-->>EM: false
    
    EM->>FS: Load .extensionignore (if exists)
    EM->>FS: copytree(temp_dir, .specify/extensions/ext-id/)<br/>with ignore function
    
    EM->>CR: register_commands_for_all_agents()
    CR->>CR: Detect active agents
    loop For each agent
        CR->>FS: Write command files to agent dir
        Note over CR,FS: .claude/commands/*.md<br/>.github/agents/*.agent.md<br/>etc.
    end
    CR-->>EM: registered_commands dict
    
    EM->>HE: register_hooks(manifest)
    HE->>FS: Update .specify/extensions.yml
    
    EM->>ER: add(ext_id, metadata)
    ER->>FS: Write .specify/extensions/.registry
    
    EM-->>CLI: manifest
```

**Key security and integrity measures:**
1. **Zip Slip Prevention** ([src/specify_cli/extensions/__init__.py:552-566]()): All paths validated before extraction using `Path.resolve()` and `Path.relative_to()`.
2. **Version Compatibility** ([src/specify_cli/extensions/__init__.py:431-463]()): Semantic version ranges validated with `packaging.specifiers.SpecifierSet`.
3. **Core Command Protection**: Extensions are prohibited from registering commands that conflict with core names like `tasks` or `specify` [src/specify_cli/extensions/__init__.py:119-119]().

**Sources:** [src/specify_cli/extensions/__init__.py:465-583](), [src/specify_cli/_download_security.py:25-50]()

---

## Command Registration Architecture

The `CommandRegistrar` class handles writing extension commands to AI agent directories, managing the diversity of agent-specific formats.

### Agent Configuration

The `AGENT_CONFIGS` dictionary is derived from the `INTEGRATION_REGISTRY` [src/specify_cli/agents.py:24-45](), which serves as the single source of truth for all supported agents.

Title: Bridge - CommandRegistrar to Code Entities
```mermaid
graph LR
    subgraph "Natural Language Space"
        AGENTS["AI Agents"]
        CMDS["Extension Commands"]
        FMT["File Formats"]
    end

    subgraph "Code Entity Space"
        CR["CommandRegistrar (src/specify_cli/agents.py)"]
        AC["AGENT_CONFIGS (src/specify_cli/agents.py)"]
        IR["INTEGRATION_REGISTRY (src/specify_cli/integrations/__init__.py)"]
        PMC["parse_frontmatter()"]
        RMC["render_frontmatter()"]
    end

    AGENTS -- "configured in" --> IR
    IR -- "derives" --> AC
    AC -- "used by" --> CR
    CMDS -- "parsed by" --> PMC
    CMDS -- "rendered by" --> RMC
```

**Sources:** [src/specify_cli/agents.py:24-66](), [src/specify_cli/agents.py:105-166]()

### Registration Flow

Title: CommandRegistrar Data Flow
```mermaid
graph TB
    START["register_commands_for_all_agents()"]
    DETECT["Detect active agents<br/>by scanning project root"]
    
    START --> DETECT
    
    subgraph "For each detected agent"
        READ["Read command file<br/>from extension dir"]
        PARSE["parse_frontmatter()<br/>Extract YAML frontmatter"]
        FORMAT{Agent format?}
        
        MD["Markdown Style<br/>Frontmatter + Context Comment + Body"]
        TOML["TOML Style<br/>TOML format with embedded comments"]
        
        WRITE["Write to agent directory<br/>with correct extension"]
        
        READ --> PARSE
        PARSE --> FORMAT
        FORMAT -->|Markdown| MD
        FORMAT -->|TOML| TOML
        MD --> WRITE
        TOML --> WRITE
    end
    
    DETECT --> READ
    WRITE --> SPECIAL{Special handling?}
    
    SPECIAL -->|copilot| COMPANION["Write companion .prompt.md<br/>in .github/prompts/"]
    SPECIAL -->|skills-based| SKILL["Create SKILL.md wrapper"]
    SPECIAL -->|other| DONE["Done"]
    
    COMPANION --> DONE
    SKILL --> DONE
```

**Context annotation:** Extension commands include metadata comments to track the source:
```markdown
<!-- Source: jira -->
```

**Path Normalization:** The `CommandRegistrar` includes `rewrite_project_relative_paths` to ensure that scripts and templates referenced in commands are correctly pointed to the `.specify/` directory structure within a generated project [src/specify_cli/agents.py:168-184]().

**Sources:** [src/specify_cli/agents.py:105-166](), [src/specify_cli/extensions/__init__.py:730-818](), [tests/test_extension_skills.py:44-57]()

---

## Hook System Architecture

The `HookExecutor` manages lifecycle hooks that extensions can register for events like `after_tasks`, `after_implement`, etc.

### Hook Storage

Hooks are stored in `.specify/extensions.yml` [src/specify_cli/extensions/__init__.py:1554-1558](). This file also maintains a list of `installed` extensions to ensure proper cleanup and alphabetical sorting.

### Hook Execution Flow

Title: Hook Execution Lifecycle
```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant CMD as Core Command<br/>(e.g., /speckit.tasks)
    participant HE as HookExecutor
    participant CM as ConfigManager
    participant Agent2 as AI Agent
    
    Agent->>CMD: Execute /speckit.tasks
    CMD->>CMD: Generate tasks.md
    
    CMD->>HE: check_hooks_for_event("after_tasks")
    HE->>HE: get_hooks_for_event("after_tasks")
    Note over HE: Reads .specify/extensions.yml
    
    loop For each hook
        HE->>HE: should_execute_hook(hook)?
        
        alt Has condition
            HE->>CM: Evaluate condition expression
            Note over CM: e.g., "config.jira.auto_create == 'true'"
            CM->>HE: condition result
        end
        
        alt Condition met
            HE->>HE: Add to executable_hooks[]
        end
    end
    
    HE->>HE: format_hook_message(event, executable_hooks)
    HE-->>CMD: {has_hooks: true, message: "..."}
    
    CMD-->>Agent: Return message with hook prompts
    
    alt Optional hook
        Agent->>Agent2: User decides to execute
        Agent2->>HE: Execute /speckit.jira.create-ticket
    else Automatic hook
        Agent->>HE: Auto-execute command
    end
```

**Sources:** [src/specify_cli/extensions/__init__.py:1547-1922]()

---

## 4-Layer Configuration System

The `ConfigManager` class implements a hierarchical configuration resolution system with four layers.

Title: Bridge - Config System to Code Entities
```mermaid
graph LR
    subgraph "Natural Language Space"
        ENV["Environment Variables"]
        LOCAL["Local Config"]
        PROJECT["Project Config"]
        DEFAULTS["Extension Defaults"]
    end

    subgraph "Code Entity Space"
        CM["ConfigManager (src/specify_cli/extensions/__init__.py)"]
        GC["get_config()"]
        LEC["_load_env_config()"]
        MC["_merge_configs()"]
        EV["SPECKIT_{EXT_ID}_ prefix"]
    end

    ENV -- "parsed by" --> LEC
    LEC -- "uses" --> EV
    DEFAULTS -- "merged into" --> GC
    PROJECT -- "merged into" --> GC
    LOCAL -- "merged into" --> GC
    LEC -- "merged into" --> GC
    GC -- "calls" --> MC
    CM -- "exposes" --> GC
```

### Resolution Algorithm

The `get_config()` method merges layers in the following order [src/specify_cli/extensions/__init__.py:1410-1431]():
1. **Extension Defaults**: Defined in `extension.yml` under `config.defaults`.
2. **Project Config**: Stored in `.specify/extensions/{ext-id}/{ext-id}-config.yml`.
3. **Local Config**: Stored in `.specify/extensions/{ext-id}/local-config.yml`.
4. **Environment Variables**: Prefixed with `SPECKIT_{EXT_ID}_`.

**Recursive merge behavior:**
- Nested dictionaries are merged recursively [src/specify_cli/extensions/__init__.py:1531-1545]().
- Scalar values (strings, numbers, booleans) are replaced.
- Lists are replaced (not merged).

**Sources:** [src/specify_cli/extensions/__init__.py:1348-1545]()

---

## .extensionignore System

Extensions can include a `.extensionignore` file (gitignore-compatible syntax) to exclude files during installation [src/specify_cli/extensions/__init__.py:367-370]().

### Implementation

The `_load_extensionignore()` method returns a callable compatible with `shutil.copytree(ignore=...)` [src/specify_cli/extensions/__init__.py:384-429]().

**Key features:**
- Backslash normalization for Windows-authored files [src/specify_cli/extensions/__init__.py:414-414]().
- Directory-only pattern support (trailing `/`) [src/specify_cli/extensions/__init__.py:418-419]().
- `.extensionignore` itself is always excluded [src/specify_cli/extensions/__init__.py:401-401]().
- Uses `pathspec.GitIgnoreSpec` for pattern matching [src/specify_cli/extensions/__init__.py:403-403]().

**Sources:** [src/specify_cli/extensions/__init__.py:367-429]()

---

## Data Persistence Patterns

The extension system uses three persistence mechanisms:

### 1. JSON Registry (Atomic Updates)

**File:** `.specify/extensions/.registry`
Metadata is managed via `ExtensionRegistry` methods like `add()` and `update()`, which serialize the internal state to JSON [src/specify_cli/extensions/__init__.py:247-365]().

### 2. YAML Hook Configuration

**File:** `.specify/extensions.yml`
Managed by `HookExecutor`, this file tracks installed extensions and their registered hooks [src/specify_cli/extensions/__init__.py:1554-1558]().

### 3. Extension Files (Directory-based)

**Structure:**
- `.specify/extensions/ext-id/`: Primary extension files.
- `.specify/extensions/.backup/ext-id/`: Configuration backups created during removal [src/specify_cli/extensions/__init__.py:676-684]().
- `.specify/extensions/.cache/downloads/`: Cached extension ZIP files [src/specify_cli/extensions/__init__.py:127-132]().

**Sources:** [src/specify_cli/extensions/__init__.py:247-365](), [src/specify_cli/extensions/__init__.py:1547-1668]()

---

## Error Handling Hierarchy

The extension system uses a typed exception hierarchy.

| Exception | Purpose |
|-----------|---------|
| `ExtensionError` | Base exception for all extension-related errors [src/specify_cli/extensions/__init__.py:167-171]() |
| `ValidationError` | Raised when manifest or configuration validation fails [src/specify_cli/extensions/__init__.py:173-176]() |
| `CompatibilityError` | Raised when extension is incompatible with the environment [src/specify_cli/extensions/__init__.py:179-182]() |

**Sources:** [src/specify_cli/extensions/__init__.py:167-182]()

---

# Page: Preset System

# Preset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [docs/community/presets.md](docs/community/presets.md)
- [docs/reference/extensions.md](docs/reference/extensions.md)
- [presets/catalog.community.json](presets/catalog.community.json)
- [src/specify_cli/agents.py](src/specify_cli/agents.py)
- [src/specify_cli/extensions/__init__.py](src/specify_cli/extensions/__init__.py)
- [src/specify_cli/extensions/_commands.py](src/specify_cli/extensions/_commands.py)
- [src/specify_cli/presets/__init__.py](src/specify_cli/presets/__init__.py)
- [src/specify_cli/presets/_commands.py](src/specify_cli/presets/_commands.py)
- [tests/test_extension_skills.py](tests/test_extension_skills.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_presets.py](tests/test_presets.py)

</details>



The preset system provides a modular mechanism for customizing and overriding templates, scripts, and commands in Spec Kit projects. Presets allow organizations to package their own standards, workflows, and templates while maintaining compatibility with the core Spec-Driven Development methodology.

For information about using presets as an end-user, see [Using Presets](#8.1). For details on the template resolution algorithm, see [Template Resolution](#8.2). For guidance on creating preset packages, see [Creating Presets](#8.3).

---

## Purpose and Design Goals

The preset system enables three primary use cases:

1.  **Organizational Standardization** - Package company-specific templates, quality gates, and coding standards as reusable presets.
2.  **Vertical Customization** - Tailor Spec Kit for specific domains such as fiction writing [docs/community/presets.md:21](), accessibility governance [docs/community/presets.md:10](), or architecture governance [docs/community/presets.md:13]().
3.  **Template Experimentation** - Test template variations without modifying the core template set.

Presets are installed into `.specify/presets/<preset-id>/` and participate in a 4-layer template resolution stack. Unlike extensions, which primarily add new functionality, presets focus on overriding existing artifacts and commands via priority-based merging.

**Sources:** [src/specify_cli/presets/__init__.py:4-8](), [docs/community/presets.md:6-30](), [tests/test_presets.py:8-10]()

---

## Architecture Overview

The preset system consists of several core components that handle the lifecycle from discovery to runtime resolution.

### Code Entity Space to System Logic

The following diagram associates the logical system components with their specific Python classes and storage locations.

**Preset System Architecture**
```mermaid
graph TB
    subgraph "Preset Management Layer"
        PresetManager["PresetManager (src/specify_cli/presets/__init__.py)"]
        PresetCatalog["PresetCatalog (src/specify_cli/presets/__init__.py)"]
        PresetRegistry["PresetRegistry (src/specify_cli/presets/__init__.py)"]
    end
    
    subgraph "Core Data Structures"
        PresetManifest["PresetManifest (src/specify_cli/presets/__init__.py)"]
        PresetResolver["PresetResolver (src/specify_cli/presets/__init__.py)"]
        PresetCatalogEntry["PresetCatalogEntry (src/specify_cli/presets/__init__.py)"]
    end
    
    subgraph "Storage Entities"
        PresetDir[".specify/presets/‹preset-id›/"]
        RegistryFile[".specify/presets/.registry"]
        CatalogFiles["presets/catalog.json<br/>presets/catalog.community.json"]
    end
    
    subgraph "CLI Entry Points"
        Add["specify preset add (src/specify_cli/presets/_commands.py)"]
        Search["specify preset search"]
        List["specify preset list"]
        Resolve["specify preset resolve"]
    end
    
    PresetManager --> PresetManifest
    PresetManager --> PresetRegistry
    PresetManager --> PresetCatalog
    PresetCatalog --> CatalogFiles
    
    PresetResolver --> PresetRegistry
    PresetResolver --> PresetDir
    
    Add --> PresetManager
    Search --> PresetCatalog
    List --> PresetRegistry
    Resolve --> PresetResolver
    
    PresetRegistry --> RegistryFile
```

**Sources:** [src/specify_cli/presets/__init__.py:16-41](), [src/specify_cli/presets/_commands.py:29-41](), [presets/catalog.community.json:1-5]()

---

## Core Components

### PresetManifest
The `PresetManifest` [src/specify_cli/presets/__init__.py:142]() validates the `preset.yml` file. It ensures the preset ID follows standard naming conventions and verifies that the provided artifacts have a valid type from `VALID_PRESET_TEMPLATE_TYPES` [tests/test_presets.py:40](). It handles UTF-8 encoding to support non-ASCII descriptions in manifests [tests/test_presets.py:169-183]().

### PresetRegistry
The `PresetRegistry` [src/specify_cli/presets/__init__.py:296]() maintains the state of installed presets in a local registry file. It tracks the priority of each preset, which determines the order of resolution when multiple presets provide the same template. It uses `normalize_priority` [src/specify_cli/extensions/__init__.py:185]() to ensure priority values are positive integers.

### PresetManager
The `PresetManager` [src/specify_cli/presets/__init__.py:476]() orchestrates installation and removal. When a preset is added, the manager extracts the package and validates the manifest. It handles local development installs via `install_from_directory` [src/specify_cli/presets/__init__.py:575]() and remote installs via `install_from_zip` [src/specify_cli/presets/__init__.py:656]().

### PresetCatalog
The `PresetCatalog` [src/specify_cli/presets/__init__.py:1102]() manages a stack of JSON catalogs. It supports an official catalog and a community-contributed catalog [presets/catalog.community.json:1-5](). Catalogs provide metadata for discovery, including required `speckit_version` [presets/catalog.community.json:18](), author info [presets/catalog.community.json:11](), and provided artifact counts [presets/catalog.community.json:20-23]().

**Sources:** [src/specify_cli/presets/__init__.py:142-1102](), [src/specify_cli/extensions/__init__.py:185-204](), [presets/catalog.community.json:1-37]()

---

## Template Resolution Logic

Template resolution determines which file content to use when a specific template name (e.g., `spec-template`) is requested.

### Resolution Stack Mapping

The diagram below bridges the resolution layers to the specific code paths and priorities.

**Template Resolution Stack**
```mermaid
flowchart TD
    Req["resolve_template('spec-template')"] --> L1{"1. Overrides?"}
    L1 -- ".specify/templates/overrides/" --> Found["Return File Content"]
    
    L1 -- "Not Found" --> L2{"2. Presets?"}
    L2 -- ".specify/presets/‹id›/templates/" --> Prio["Check Priority"]
    Prio -- "PresetRegistry Order" --> Found
    
    L2 -- "Not Found" --> L3{"3. Extensions?"}
    L3 -- ".specify/extensions/‹id›/templates/" --> Found
    
    L3 -- "Not Found" --> L4{"4. Core?"}
    L4 -- ".specify/templates/" --> Found

    subgraph "Logic Implementation"
        Py["PresetResolver (src/specify_cli/presets/__init__.py)"]
        Sh["resolve_template (common.sh)"]
        Ps["Resolve-Template (common.ps1)"]
    end
```

The resolution logic is implemented consistently across environments to support the CLI and shell-based hooks:
*   **Python**: `PresetResolver` in `src/specify_cli/presets/__init__.py` [src/specify_cli/presets/__init__.py:1218]().
*   **Bash**: `resolve_template()` in `.specify/scripts/common.sh`.
*   **PowerShell**: `Resolve-Template` in `.specify/scripts/common.ps1`.

### Composition Strategies
Presets support composition strategies via `resolve_content` [src/specify_cli/presets/__init__.py:1416]() that control how content is combined with lower-priority layers instead of fully replacing them:
* **replace**: Fully replaces the lower-priority template (default).
* **prepend**: Places content before the resolved lower-priority template.
* **append**: Places content after the resolved lower-priority template.
* **wrap**: Content contains a placeholder replaced with the lower-priority content.

**Sources:** [src/specify_cli/presets/__init__.py:1218-1450](), [tests/test_presets.py:74-83]()

---

## Command Overrides and Agent Integration

Unlike standard templates which are resolved at runtime, **Command Overrides** are applied at **install time** or during project initialization.

When a preset defines a template of `type: "command"`, the system ensures:
1.  **Core Substitution**: Presets can use the `{CORE_TEMPLATE}` placeholder to wrap or extend core command logic [src/specify_cli/presets/__init__.py:163-185]().
2.  **Constitution Sync**: Special handling for `constitution-template` ensures that if a preset overrides it, the live `memory/constitution.md` is updated while preserving user changes [src/specify_cli/presets/__init__.py:66-161]().
3.  **Agent Integration**: Preset-provided commands are materialized into agent-specific skill directories during `specify init --preset` or when added to an existing project [src/specify_cli/presets/_commands.py:117-118]().

**Sources:** [src/specify_cli/presets/__init__.py:66-294](), [src/specify_cli/presets/_commands.py:110-118]()

---

## Child Pages

*   [Using Presets](#8.1) — Guide for discovering, installing, and managing presets via `specify preset` commands.
*   [Template Resolution](#8.2) — Deep dive into the 4-layer resolution stack, priority-based merging, and composition strategies.
*   [Creating Presets](#8.3) — Technical guide for creating preset packages, defining `preset.yml` manifests, and artifact configuration.

---

# Page: Using Presets

# Using Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [docs/community/presets.md](docs/community/presets.md)
- [presets/catalog.community.json](presets/catalog.community.json)
- [presets/catalog.json](presets/catalog.json)
- [presets/constitution-sync/README.md](presets/constitution-sync/README.md)
- [presets/constitution-sync/commands/speckit.constitution.md](presets/constitution-sync/commands/speckit.constitution.md)
- [presets/constitution-sync/preset.yml](presets/constitution-sync/preset.yml)
- [presets/lean/README.md](presets/lean/README.md)
- [presets/lean/preset.yml](presets/lean/preset.yml)
- [tests/contract/test_wheel_bundled_presets.py](tests/contract/test_wheel_bundled_presets.py)

</details>



This page guides users through discovering, installing, and managing presets using the `specify preset` commands. Presets are stackable, priority-ordered collections of template and command overrides that customize the Spec-Driven Development (SDD) workflow without modifying core files.

---

## What Are Presets?

Presets are self-contained, versioned packages that customize both the artifacts produced by the workflow (specs, plans, tasks) and the commands that guide AI agents in creating them. Unlike extensions, which add new functionality, presets primarily focus on **customizing existing templates and prompts**.

**Key Capabilities:**
*   **Template Overrides**: Replace or augment files like `spec-template.md` or `plan-template.md`.
*   **Command Overrides**: Redefine how AI agents execute slash commands (e.g., `speckit.specify`) [presets/lean/preset.yml:15-46]().
*   **Stackable Resolution**: Multiple presets can be installed, with a priority system determining which override wins.

**Sources:** [presets/lean/preset.yml:1-51](), [presets/catalog.json:5-28]()

---

## Preset Architecture

The preset system relies on a resolution stack that determines which file is used when a template is requested. Resolution happens at runtime for templates, while command overrides are applied at install time.

### Template Resolution Stack
When a component (the CLI, a Bash script, or a PowerShell script) requests a template, the system walks this stack:

| Priority | Source | Path | Use Case |
| :--- | :--- | :--- | :--- |
| 1 (Highest) | Override | `.specify/templates/overrides/` | One-off project-local tweaks |
| 2 | **Preset** | `.specify/presets/<id>/templates/` | Shareable, stackable customizations |
| 3 | Extension | `.specify/extensions/<id>/templates/` | Extension-provided templates |
| 4 (Lowest) | Core | `.specify/templates/` | Shipped defaults |

**Diagram: Template Resolution Logic**
```mermaid
flowchart TD
    A["resolve_template('spec-template')"] --> B{"Override_exists?"}
    B -- "Yes" --> C[".specify/templates/overrides/spec-template.md"]
    B -- "No" --> D{"Preset_provides_it?"}
    D -- "Yes" --> E[".specify/presets/‹preset-id›/templates/spec-template.md"]
    D -- "No" --> F{"Extension_provides_it?"}
    F -- "Yes" --> G[".specify/extensions/‹ext-id›/templates/spec-template.md"]
    F -- "No" --> H[".specify/templates/spec-template.md"]

    E -- "multiple_presets?" --> I["lowest_priority_number_wins"]
    I --> E
```

### Code Entity Mapping: Preset Management

The following diagram maps high-level preset operations to internal system logic and file system entities.

**Diagram: Preset System Entity Mapping**
```mermaid
graph TD
    subgraph "CLI_Entry_Points"
        ["specify_preset_add"] -- "calls" --> ["PresetManager.add_preset"]
        ["specify_preset_resolve"] -- "calls" --> ["PresetResolver.resolve"]
        ["specify_preset_catalog"] -- "calls" --> ["PresetCatalog.fetch"]
    end

    subgraph "Logic_Layer"
        ["PresetManager"] -- "parses" --> ["preset.yml"]
        ["PresetResolver"] -- "queries" --> ["PresetRegistry"]
        ["PresetCatalog"] -- "loads" --> ["CatalogSource"]
        ["CommandRegistrar"] -- "renders" --> ["Agent_Formats"]
    end

    subgraph "Data_Layer"
        ["catalog.community.json"]
        ["catalog.json"]
        [".specify/presets/<id>/"]
        [".claude/commands/"]
        [".gemini/commands/"]
    end

    ["PresetManager"] --> [".specify/presets/<id>/"]
    ["PresetManager"] -- "uses" --> ["CommandRegistrar"]
    ["PresetCatalog"] --> ["catalog.community.json"]
    ["PresetCatalog"] --> ["catalog.json"]
    ["CommandRegistrar"] --> [".claude/commands/"]
    ["CommandRegistrar"] --> [".gemini/commands/"]
```
**Sources:** [presets/catalog.json:1-53](), [presets/catalog.community.json:1-63]()

---

## Discovering Presets

### Searching the Catalog
Presets are discovered via catalogs. Spec Kit uses a dual-catalog system: `catalog.json` for official/bundled presets and `catalog.community.json` for community-contributed ones [presets/catalog.json:1-5](), [presets/catalog.community.json:1-5]().

```bash
# Search for all available presets
specify preset search

# Search for a specific term
specify preset search governance
```

### Community Presets
The community catalog contains various specialized presets:
*   **AIDE In-Place Migration**: Adapts the AIDE extension workflow for technology migrations [presets/catalog.community.json:64-91]().
*   **Fiction Book Writing**: SDD for storytelling and novels [docs/community/presets.md:21-21]().
*   **Architecture Governance**: Adds secure architecture governance, threat modeling, and Zero Trust [presets/catalog.community.json:92-119]().
*   **Claude AskUserQuestion**: Upgrades prompts to use native Claude Code `AskUserQuestion` pickers [presets/catalog.community.json:173-181]().
*   **A11Y Governance**: Adds WCAG 2.2 AA accessibility checks and bilingual delivery [presets/catalog.community.json:6-33]().
*   **Agent Parity Governance**: Keeps shared AI-agent guidance aligned across agent instruction surfaces [presets/catalog.community.json:34-63]().

**Sources:** [presets/catalog.community.json:1-181](), [docs/community/presets.md:1-30]()

---

## Composition Strategies

Presets don't always have to fully replace content. They can use strategies to combine with lower-priority templates or commands [presets/constitution-sync/preset.yml:24-24]().

| Strategy | Description | Templates | Commands | Scripts |
| :--- | :--- | :--- | :--- | :--- |
| `replace` (default) | Fully replaces lower-priority content | ✓ | ✓ | ✓ |
| `prepend` | Places content **before** lower-priority content | ✓ | ✓ | — |
| `append` | Places content **after** lower-priority content | ✓ | ✓ | — |
| `wrap` | Content contains `{CORE_TEMPLATE}` (or `$CORE_SCRIPT`) placeholder | ✓ | ✓ | ✓ |

**Sources:** [presets/constitution-sync/preset.yml:19-25](), [presets/constitution-sync/commands/speckit.constitution.md:1-10]()

---

## Installing and Managing Presets

### Installation Methods
Presets can be installed from the catalog, a direct URL, or a local directory for development [presets/lean/README.md:23-29]().

```bash
# Install from catalog (Lean is a bundled preset)
specify preset add lean

# Install with a specific priority (lower = higher precedence)
specify preset add healthcare-compliance --priority 5

# Install from local directory (for development)
specify preset add --dev ./presets/lean
```

### Command Registration Flow
When a preset containing `type: "command"` is installed, the system detects agent directories and writes formatted command files [presets/lean/preset.yml:15-17]().

**Diagram: Command Registration Lifecycle**
```mermaid
flowchart TD
    A["specify preset add lean"] --> B{"Preset has type: command?"}
    B -- "No" --> Z["done (templates only)"]
    B -- "Yes" --> C{"Extension command?"}
    C -- "speckit.myext.cmd" --> D{"Extension installed?"}
    D -- "No" --> E["skip (extension not active)"]
    D -- "Yes" --> F["register command"]
    C -- "speckit.specify (core)" --> F
    F --> G["detect agent directories"]
    G --> H[".claude/commands/"]
    G --> I[".gemini/commands/"]
    G --> J[".github/agents/"]
    H --> L["write .md"]
    I --> M["write .toml"]
    J --> N["write .agent.md + .prompt.md"]
```
**Sources:** [presets/lean/preset.yml:15-46](), [presets/lean/README.md:30-41]()

### Inspection and Removal
```bash
# List installed presets
specify preset list

# Get detailed information about an installed preset
specify preset info lean

# See exactly which file a template resolves to
specify preset resolve spec-template

# Remove a preset and clean up its commands
specify preset remove lean
```
**Sources:** [presets/lean/README.md:30-41]()

---

## Technical Details

### The Preset Manifest (`preset.yml`)
Every preset must contain a `preset.yml` file that defines its identity, requirements, and the overrides it provides [presets/lean/preset.yml:1-3]().

| Field | Description |
| :--- | :--- |
| `preset.id` | Unique identifier (lowercase-hyphenated) [presets/lean/preset.yml:4]() |
| `requires.speckit_version` | Version compatibility range [presets/lean/preset.yml:12-13]() |
| `provides.templates` | List of overrides with `type`, `name`, `file`, and `strategy` [presets/lean/preset.yml:15-46]() |

### Constitution Lifecycle
Project initialization seeds `.specify/memory/constitution.md` once. Installing presets does not overwrite the live constitution by default. However, the **Constitution Template Sync** preset (`constitution-sync`) is a bundled opt-in that restores install-time reconciliation for teams that treat materialized templates as reviewed artifacts [presets/catalog.json:29-33](), [presets/constitution-sync/README.md:1-12]().

**Sources:** [presets/constitution-sync/preset.yml:1-30](), [presets/constitution-sync/README.md:32-58](), [tests/contract/test_wheel_bundled_presets.py:47-53]()

---

# Page: Template Resolution

# Template Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/extensions.md](docs/reference/extensions.md)
- [presets/ARCHITECTURE.md](presets/ARCHITECTURE.md)
- [presets/self-test/commands/speckit.wrap-test.md](presets/self-test/commands/speckit.wrap-test.md)
- [presets/self-test/preset.yml](presets/self-test/preset.yml)
- [scripts/bash/common.sh](scripts/bash/common.sh)
- [scripts/bash/create-new-feature.sh](scripts/bash/create-new-feature.sh)
- [scripts/powershell/common.ps1](scripts/powershell/common.ps1)
- [scripts/powershell/create-new-feature.ps1](scripts/powershell/create-new-feature.ps1)
- [src/specify_cli/agents.py](src/specify_cli/agents.py)
- [src/specify_cli/extensions/__init__.py](src/specify_cli/extensions/__init__.py)
- [src/specify_cli/extensions/_commands.py](src/specify_cli/extensions/_commands.py)
- [src/specify_cli/presets/__init__.py](src/specify_cli/presets/__init__.py)
- [src/specify_cli/presets/_commands.py](src/specify_cli/presets/_commands.py)
- [tests/test_extension_skills.py](tests/test_extension_skills.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_init_dir.py](tests/test_init_dir.py)
- [tests/test_presets.py](tests/test_presets.py)
- [tests/test_timestamp_branches.py](tests/test_timestamp_branches.py)

</details>



Template resolution is the mechanism by which Spec Kit determines which version of a template file to use when multiple sources (core templates, extensions, presets, and overrides) provide the same template. This system enables organizations to customize templates without modifying core files, and allows presets and extensions to provide alternative implementations.

For information about installing and managing presets, see **8.1 Using Presets**. For details on creating preset packages, see **8.3 Creating Presets**. For the extension system architecture, see **7.4 Extension Architecture**.

---

## Resolution Stack Overview

Template resolution follows a 4-layer waterfall search pattern, where each layer is checked in order until a match is found. This priority stack is enforced by the `PresetResolver` class in the Python implementation and mirrored by helper functions in the shell utility scripts.

Title: Template Resolution Stack
```mermaid
graph TD
    Request["Template Request<br/>(e.g., 'spec-template.md')"]
    
    Request --> Layer1["Layer 1: Overrides<br/>.specify/templates/overrides/"]
    Layer1 -->|"not found"| Layer2["Layer 2: Presets<br/>.specify/presets/*/templates/"]
    Layer2 -->|"not found"| Layer3["Layer 3: Extensions<br/>.specify/extensions/*/templates/"]
    Layer3 -->|"not found"| Layer4["Layer 4: Core<br/>.specify/templates/"]
    
    Layer1 -->|"found"| Return["Return template path"]
    Layer2 -->|"found"| Return["Return template path"]
    Layer3 -->|"found"| Return["Return template path"]
    Layer4 -->|"found"| Return["Return template path"]

    subgraph "Code Entity Space"
    Layer1 -.->|"Resolved by"| B1["resolve_template in common.sh/common.ps1"]
    Layer2 -.->|"Resolved by"| B2["PresetResolver.collect_all_layers in presets/__init__.py"]
    Layer4 -.->|"Source"| B3["CORE_COMMAND_NAMES in extensions/__init__.py"]
    end
```

**Sources:** [src/specify_cli/extensions/__init__.py:119-120](), [src/specify_cli/presets/__init__.py:129-130](), [tests/test_presets.py:111-136]()

---

## Resolution Layers

### Layer 1: Overrides
The highest-priority layer for one-off customizations without creating a full preset.

| Property | Value |
|----------|-------|
| **Directory** | `.specify/templates/overrides/` |
| **Purpose** | Project-specific template customizations |
| **Priority** | Always wins (highest) |
| **Managed by** | Manual file placement |

**Sources:** [tests/test_presets.py:111-136]()

### Layer 2: Presets
Priority-based resolution across installed presets. When multiple presets provide the same template, the preset with the **lowest priority number** wins. The `PresetRegistry` maintains this resolution order [tests/test_presets.py:6-9]().

| Property | Value |
|----------|-------|
| **Directory** | `.specify/presets/*/templates/` |
| **Purpose** | Reusable template collections |
| **Priority** | Configurable via `preset.yml` |
| **Managed by** | `PresetManager` class |

#### Priority Resolution Logic
The `normalize_priority` function ensures that corrupted or missing priority data defaults to a standard value (default: 10) [src/specify_cli/extensions/__init__.py:185-197](). Values are treated as positive integers where lower values indicate higher priority. Booleans and non-numeric strings fall back to the default [src/specify_cli/extensions/__init__.py:198-204]().

Title: Priority Comparison Logic
```mermaid
graph LR
    Request["resolve_template('spec-template.md')"]
    Request --> Scan["Scan .specify/presets/"]
    Scan --> Match1["Preset A<br/>priority: 10"]
    Scan --> Match2["Preset B<br/>priority: 5"]
    
    Match1 --> Compare["Compare priorities via normalize_priority()"]
    Match2 --> Compare
    Compare --> Winner["Winner: Preset B<br/>(lowest value)"]
```

**Sources:** [src/specify_cli/extensions/__init__.py:185-205](), [tests/test_extensions.py:190-236](), [src/specify_cli/presets/__init__.py:39-40]()

### Layer 3: Extensions
Extensions provide templates bundled with custom commands or hooks. The `ExtensionRegistry` manages the state of installed extensions, while `ExtensionManager` handles their lifecycle [src/specify_cli/extensions/__init__.py:4-7]().

| Property | Value |
|----------|-------|
| **Directory** | `.specify/extensions/*/templates/` |
| **Purpose** | Extension-specific templates |
| **Priority** | After presets, before core |
| **Managed by** | `ExtensionManager` and `ExtensionRegistry` |

**Sources:** [src/specify_cli/extensions/__init__.py:1-7](), [tests/test_extensions.py:146-172]()

### Layer 4: Core Templates
The default templates shipped with Spec Kit. Core command names are discovered from the packaged templates (either in the wheel's `core_pack` or the source `templates/commands` directory) to prevent extension collisions [src/specify_cli/extensions/__init__.py:78-119]().

| Property | Value |
|----------|-------|
| **Directory** | `.specify/templates/` |
| **Purpose** | Default Spec Kit behavior |
| **Priority** | Lowest (fallback) |

**Sources:** [src/specify_cli/extensions/__init__.py:78-119](), [tests/test_presets.py:120-136]()

---

## Composition Strategies

Spec Kit supports composing templates rather than just replacing them. The `PresetResolver.resolve_content` method implements these strategies [src/specify_cli/presets/__init__.py:139]().

| Strategy | Description | Supported Types |
|----------|-------------|-----------------|
| `replace` | Fully replaces the lower-priority template (default) [src/specify_cli/presets/__init__.py:135-137](). | All |
| `prepend` | Places content **before** the lower-priority template. | Template, Command |
| `append` | Places content **after** the lower-priority template. | Template, Command |
| `wrap` | Uses `{CORE_TEMPLATE}` (Markdown) or `$CORE_SCRIPT` (Shell) placeholder replaced with lower-priority content. | All |

The `_substitute_core_template` helper specifically handles the `{CORE_TEMPLATE}` substitution by stripping the `speckit.` prefix to find the matching core file [src/specify_cli/presets/__init__.py:163-188]().

**Sources:** [src/specify_cli/presets/__init__.py:134-160](), [src/specify_cli/presets/__init__.py:163-203]()

---

## Technical Implementation

### PresetResolver
The `PresetResolver` is the central class for managing the resolution stack. It collects layers and applies composition strategies [src/specify_cli/presets/__init__.py:129]().

```python
class PresetResolver:
    def collect_all_layers(self, name: str, template_type: str) -> List[Dict[str, Any]]:
        """Finds all providers of a template across the 4-layer stack."""
        # Implementation in src/specify_cli/presets/__init__.py:130
```

### Shell Resolution
For Bash and PowerShell scripts, resolution is anchored to the repository root. Scripts use `get_repo_root` to locate the project and then reference templates relative to the `.specify` directory.

1. **Bash**: Uses `scripts/bash/common.sh` functions like `find_specify_root` [scripts/bash/common.sh:6-25]() and `get_repo_root` [scripts/bash/common.sh:56-73]().
2. **PowerShell**: Uses `scripts/powershell/common.ps1` functions like `Find-SpecifyRoot` [scripts/powershell/common.ps1:6-25]() and `Get-RepoRoot` [scripts/powershell/common.ps1:79-96]().

### MONOREPO Support (SPECIFY_INIT_DIR)
The resolution system supports monorepos via the `SPECIFY_INIT_DIR` environment variable. If set, the system bypasses standard upward directory searching and forces the project root to the specified path, provided it contains a `.specify/` directory [scripts/bash/common.sh:38-52](), [scripts/powershell/common.ps1:39-75]().

**Sources:** [scripts/bash/common.sh:38-52](), [scripts/powershell/common.ps1:39-75](), [tests/test_init_dir.py:1-10]()

---

## Resolution Flow Diagram

The following diagram associates the logical resolution layers with specific code entities and file system paths during a typical template request.

Title: Resolution Execution Flow
```mermaid
sequenceDiagram
    participant CLI as "specify CLI / Scripts"
    participant Resolver as "PresetResolver / resolve_template"
    participant Registry as "PresetRegistry / registry.json"
    participant FS as "File System"

    CLI->>Resolver: resolve("spec-template.md")
    
    Resolver->>FS: Check .specify/templates/overrides/spec-template.md
    FS-->>Resolver: Not found
    
    Resolver->>Registry: Get installed presets (sorted by priority)
    Registry-->>Resolver: [preset-a (5), preset-b (10)]
    
    Resolver->>FS: Check .specify/presets/preset-a/templates/spec-template.md
    FS-->>Resolver: Found!
    
    Resolver-->>CLI: Return Path object
```

**Sources:** [src/specify_cli/presets/__init__.py:129-160](), [tests/test_presets.py:111-136](), [scripts/bash/common.sh:56-73]()

---

# Page: Creating Presets

# Creating Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bundle_submission.yml](.github/ISSUE_TEMPLATE/bundle_submission.yml)
- [.github/ISSUE_TEMPLATE/extension_submission.yml](.github/ISSUE_TEMPLATE/extension_submission.yml)
- [.github/ISSUE_TEMPLATE/preset_submission.yml](.github/ISSUE_TEMPLATE/preset_submission.yml)
- [docs/community/presets.md](docs/community/presets.md)
- [extensions/EXTENSION-PUBLISHING-GUIDE.md](extensions/EXTENSION-PUBLISHING-GUIDE.md)
- [presets/PUBLISHING.md](presets/PUBLISHING.md)
- [presets/catalog.community.json](presets/catalog.community.json)
- [presets/lean/commands/speckit.constitution.md](presets/lean/commands/speckit.constitution.md)
- [presets/lean/commands/speckit.implement.md](presets/lean/commands/speckit.implement.md)
- [presets/lean/commands/speckit.plan.md](presets/lean/commands/speckit.plan.md)
- [presets/lean/commands/speckit.specify.md](presets/lean/commands/speckit.specify.md)
- [presets/lean/commands/speckit.tasks.md](presets/lean/commands/speckit.tasks.md)

</details>



This page explains how to create custom preset packages for the Spec Kit preset system. A preset is a distributable package containing template files, command definitions, or script overrides that customize the behavior of a Spec Kit project. Presets enable organizations to standardize workflows, enforce compliance requirements, or adapt Spec-Driven Development to specific domains.

For information about installing and using presets, see **8.1 Using Presets**. For details on how template resolution works, see **8.2 Template Resolution**.

---

## Preset Package Structure

A preset package is a directory (or a ZIP archive) containing a `preset.yml` manifest and one or more artifact files. The directory structure follows this pattern:

```text
your-preset/
├── preset.yml                 # Required: Preset manifest
├── README.md                  # Required: Documentation
├── LICENSE                    # Required: License file
├── CHANGELOG.md               # Recommended: Version history
│
├── templates/                 # Template overrides
│   ├── spec-template.md
│   ├── plan-template.md
│   └── ...
│
└── commands/                  # Command overrides (optional)
    └── speckit.specify.md
```

**Key constraints:**
- `preset.yml` is mandatory and must be in the root directory [presets/PUBLISHING.md:37]().
- Artifact files are organized by type (`templates/`, `commands/`, `scripts/`) [presets/PUBLISHING.md:31-49]().
- Command names must follow the `speckit.{ext}.{cmd}` pattern for extension overrides or `speckit.{cmd}` for core overrides [presets/PUBLISHING.md:93]().
- The `id` must be lowercase with hyphens only [presets/PUBLISHING.md:87]().

**Sources:** [presets/PUBLISHING.md:31-49](), [presets/PUBLISHING.md:87-93]()

---

## Preset Manifest Format

The `preset.yml` file uses YAML format and defines the metadata, requirements, and provided templates.

```yaml
schema_version: "1.0"
preset:
  id: "my-preset"
  name: "My Preset"
  version: "1.0.0"
  description: "Brief description of what your preset provides"
  author: "Your Name"
  repository: "https://github.com/your-org/spec-kit-preset-my-preset"
  license: "MIT"

requires:
  speckit_version: ">=0.1.0"

provides:
  templates:
    - type: "template"
      name: "spec-template"
      file: "templates/spec-template.md"
      description: "Custom feature specification template"
      strategy: "replace"
```

### Manifest Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `schema_version` | string | Yes | Must be `"1.0"` [presets/PUBLISHING.md:58](). |
| `preset.id` | string | Yes | Unique lowercase-hyphenated ID [presets/PUBLISHING.md:61](). |
| `preset.version` | string | Yes | Semantic version string (X.Y.Z) [presets/PUBLISHING.md:63](). |
| `requires.speckit_version` | string | Yes | Minimum Spec Kit version required [presets/PUBLISHING.md:70](). |
| `provides.templates` | list | Yes | List of template/command objects [presets/PUBLISHING.md:72-79](). |

**Sources:** [presets/PUBLISHING.md:57-83]()

---

## Artifact Types and Composition

Presets support overrides for templates, commands, and scripts. Unlike simple overrides, presets support composition strategies that determine how content is merged with lower-priority layers.

### 1. Template Artifacts (`type: "template"`)
These override the document scaffolds used to generate files like `spec.md` or `plan.md`.
- **Resolution**: Handled via a priority stack where presets sit above extensions but below local overrides.
- **Targets**: Core templates (e.g., `spec-template`) or extension templates [presets/PUBLISHING.md:72-79]().

### 2. Command Artifacts (`type: "command"`)
These override the instructions (slash commands) given to AI agents.
- **Registration**: Applied at **install time**. The CLI writes these into agent-specific directories (e.g., `.claude/commands/`, `.github/agents/`) [presets/PUBLISHING.md:115-126]().
- **Example**: The `lean` preset provides overrides for `speckit.constitution`, `speckit.plan`, and `speckit.tasks` [presets/lean/commands/speckit.constitution.md:1-3](), [presets/lean/commands/speckit.plan.md:1-3](), [presets/lean/commands/speckit.tasks.md:1-3]().

### 3. Script Artifacts (`type: "script"`)
Allows presets to provide alternative versions or wrappers for core workflow scripts found in `.specify/scripts/`.

### Composition Strategies
Presets can declare a `strategy` per artifact to control how content is combined:

| Strategy | Description | Supported Types |
|----------|-------------|-----------------|
| `replace` | Fully replaces the lower-priority template (Default) | Template, Command, Script |
| `prepend` | Places content **before** the lower-priority content | Template, Command |
| `append` | Places content **after** the lower-priority content | Template, Command |
| `wrap` | Uses `{CORE_TEMPLATE}` or `$CORE_SCRIPT` as a placeholder for lower-priority content | Template, Command, Script |

**Sources:** [presets/PUBLISHING.md:72-79](), [presets/lean/commands/speckit.constitution.md:1-3](), [presets/lean/commands/speckit.plan.md:1-3](), [presets/lean/commands/speckit.tasks.md:1-3]()

---

## Implementation Architecture

The following diagrams illustrate the relationship between the Natural Language concepts (Presets, Commands) and the code entities that implement them.

### Preset Resolution and Priority Flow
This diagram shows how the system resolves template content across different layers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["spec-template.md"]
        PR["Priority(Layer)"]
    end

    subgraph "CodeEntitySpace"
        PRC["PresetResolver"]
        PM["preset.yml"]
        ADD["specify_preset_add"]
        RES["specify_preset_resolve"]
    end

    T1 --> PM
    PM --> ADD
    PR --> RES
    RES --> PRC
    PRC -->|"1. Overrides"| L1[".specify/templates/overrides/"]
    PRC -->|"2. Presets"| L2[".specify/presets/"]
    PRC -->|"3. Extensions"| L3[".specify/extensions/"]
    PRC -->|"4. Core"| L4[".specify/templates/"]
```
**Sources:** [presets/PUBLISHING.md:98-113](), [presets/PUBLISHING.md:196-202]()

### Command Registration Logic
This diagram bridges the concept of "Installing a Command" to the actual file operations performed.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        C1["CommandOverride"]
        A1["AIAgentDirectories"]
    end

    subgraph "CodeEntitySpace"
        INST["specify_preset_add"]
        PREM["PresetManager"]
        CREG["CommandRegistrar"]
        CL[".claude/commands/"]
        GE[".gemini/commands/"]
        CO[".github/agents/"]
    end

    C1 --> INST
    INST --> PREM
    PREM --> CREG
    CREG --> CL
    CREG --> GE
    CREG --> CO
    CL --> A1
    GE --> A1
    CO --> A1
```
**Sources:** [presets/PUBLISHING.md:115-126]()

---

## Priority and Resolution

When multiple presets provide the same template, the system uses a priority-based stack.
- **Local Overrides**: Highest priority; stored in `.specify/templates/overrides/`.
- **Presets**: Mid-level priority; resolve based on a priority field (lower number = higher precedence).
- **Extensions**: Lower priority than presets.
- **Core Defaults**: Lowest priority.

**Sources:** [presets/PUBLISHING.md:98-113]()

---

## Creating a Preset: Step-by-Step

### 1. Scaffold the Directory
Create a new directory containing a `preset.yml`, a `README.md`, and a `LICENSE` [presets/PUBLISHING.md:31-49]().

### 2. Configure the Manifest
Edit `preset.yml`. Ensure the `id` is unique and follows the `lowercase-hyphenated` convention [presets/PUBLISHING.md:61](). Define the `requires` section to specify the minimum Spec Kit version [presets/PUBLISHING.md:69-70]().

### 3. Implement Overrides
- **Templates**: Place Markdown files in `templates/` and map them in the `provides` section [presets/PUBLISHING.md:72-79]().
- **Commands**: Place in `commands/`. Use dot notation (e.g., `speckit.specify`) [presets/PUBLISHING.md:93]().

### 4. Local Testing
Install the preset from your local directory to verify it works as expected:
```bash
specify preset add --dev /path/to/your-preset
```
Verify resolution and info:
```bash
specify preset resolve spec-template
specify preset info your-preset
```
**Sources:** [presets/PUBLISHING.md:98-113]()

---

## Catalog Submission

To make a preset discoverable via `specify preset search`, it must be added to the community catalog.

### Submission Requirements
1. **Valid Manifest**: Must have a valid `preset.yml` [presets/PUBLISHING.md:20]().
2. **Documentation**: A README.md containing a valid `specify preset add` command [presets/PUBLISHING.md:22]().
3. **License**: An open-source license file [presets/PUBLISHING.md:23]().
4. **Release**: A GitHub release with a version tag (e.g., `v1.0.0`) [presets/PUBLISHING.md:128-136]().

### Submission Process
Submissions are handled via GitHub Issues using the **Preset Submission** template [.github/ISSUE_TEMPLATE/preset_submission.yml:1-5]().
1. **File Issue**: Provide Preset ID, Name, Version, Download URL, and Template/Command lists [.github/ISSUE_TEMPLATE/preset_submission.yml:19-140]().
2. **Review**: A maintainer reviews the metadata and applies the `preset-submission` label [.github/ISSUE_TEMPLATE/preset_submission.yml:17]().
3. **Automation**: Automated validation checks the manifest and installation [.github/ISSUE_TEMPLATE/preset_submission.yml:172-199]().
4. **Publication**: Once approved, the preset is added to `presets/catalog.community.json` [presets/PUBLISHING.md:199](), [presets/catalog.community.json:5-6]().

**Sources:** [presets/PUBLISHING.md:1-25](), [.github/ISSUE_TEMPLATE/preset_submission.yml:1-199](), [presets/catalog.community.json:1-33]()

---

# Page: Bundle System

# Bundle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/add-community-bundle.md](.github/workflows/add-community-bundle.md)
- [.github/workflows/catalog-assign.yml](.github/workflows/catalog-assign.yml)
- [bundles/catalog.community.json](bundles/catalog.community.json)
- [docs/community/bundles.md](docs/community/bundles.md)
- [src/specify_cli/bundler/services/installer.py](src/specify_cli/bundler/services/installer.py)
- [src/specify_cli/commands/bundle/__init__.py](src/specify_cli/commands/bundle/__init__.py)
- [tests/contract/test_bundle_cli.py](tests/contract/test_bundle_cli.py)
- [tests/integration/test_bundler_install_flow.py](tests/integration/test_bundler_install_flow.py)
- [tests/integration/test_bundler_local_install.py](tests/integration/test_bundler_local_install.py)
- [tests/unit/test_bundle_download_url.py](tests/unit/test_bundle_download_url.py)

</details>



The **Bundle System** is a composition and distribution layer for Spec Kit. It allows developers to package existing primitives—**extensions, presets, workflows, and steps**—into a single, versioned, and role-oriented unit [[src/specify_cli/commands/bundle/__init__.py:1-7]]().

Unlike extensions or presets, bundles do not add new runtime logic themselves; instead, they curate a "stack" that can be installed in one step [[docs/community/bundles.md:6-8]](). Bundles provide a mechanism for teams to enforce standardized toolsets and methodologies across different projects while maintaining full provenance tracking for clean updates and removals via a managed record system [[src/specify_cli/bundler/services/installer.py:9-11]]().

## System Overview

The bundle system bridges high-level roles (e.g., "Security Engineer") to the specific code entities required to support those roles by resolving manifests into an executable installation plan.

### Conceptual Architecture
This diagram illustrates how the `bundle_app` CLI group orchestrates various primitive installers to reach the desired project state via the `bundler` service layer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Role["Role: e.g., 'security-engineer'"]
        Stack["Curated Stack Definition"]
    end

    subgraph "Code Entity Space"
        CLI["bundle_app (src/specify_cli/commands/bundle/__init__.py)"]
        BM["BundleManifest (src/specify_cli/bundler/models/manifest.py)"]
        BC["Bundler (src/specify_cli/bundler/)"]
        IP["InstallPlan (src/specify_cli/bundler/services/resolver.py)"]
        
        subgraph "Primitive Installers"
            PI_ADAPTER["PrimitiveInstaller (src/specify_cli/bundler/services/installer.py)"]
            EI["ExtensionManager"]
            PI["PresetManager"]
            WI["WorkflowEngine"]
        end
    end

    Role --> Stack
    Stack --> BM
    BM --> CLI
    CLI --> BC
    BC --> IP
    IP --> PI_ADAPTER
    PI_ADAPTER --> EI
    PI_ADAPTER --> PI
    PI_ADAPTER --> WI
```
**Sources:** [[src/specify_cli/commands/bundle/__init__.py:27-38]](), [[src/specify_cli/bundler/services/installer.py:33-41]](), [[src/specify_cli/bundler/services/resolver.py:30-35]]().

### Component Resolution and Provenance
When a bundle is installed, the system generates an `InstallPlan` that resolves every reference against the `CatalogStack` [[src/specify_cli/commands/bundle/__init__.py:65-71]](). The results are recorded in a provenance file to ensure that removing a bundle only deletes the components it specifically contributed [[src/specify_cli/bundler/services/installer.py:66-87]]().

```mermaid
graph LR
    subgraph "Resolution Logic"
        Ref["ComponentRef (src/specify_cli/bundler/models/manifest.py)"]
        Cat["CatalogStack (src/specify_cli/bundler/services/catalog_stack.py)"]
        Local["_local_manifest_source (src/specify_cli/commands/bundle/__init__.py)"]
    end

    subgraph "Persistence"
        Record[".specify/bundles/.records.json"]
        Loader["load_records (src/specify_cli/bundler/models/records.py)"]
    end

    Ref --> Cat
    Ref --> Local
    Cat --> Loader
    Local --> Loader
    Loader --> Record
```
**Sources:** [[src/specify_cli/commands/bundle/__init__.py:25-25]](), [[src/specify_cli/bundler/services/installer.py:88-88]](), [[tests/integration/test_bundler_install_flow.py:14-16]]().

## Core Functionality

| Feature | Description |
| :--- | :--- |
| **Idempotency** | Components already present in a project are skipped unless a refresh is requested; `bundle update` re-applies pinned versions [[src/specify_cli/bundler/services/installer.py:59-87]](). |
| **Conflict Detection** | Detects integration mismatches, such as installing a bundle pinned to a specific AI integration into a project using a different one [[src/specify_cli/bundler/services/installer.py:90-94]](). |
| **Local Installation** | Supports installing from a directory, a `bundle.yml` file, or a `.zip` artifact fully offline [[tests/integration/test_bundler_local_install.py:28-56]](). |
| **Refcounted Removal** | Tracks which bundle "owns" which component; shared components are only removed when the last bundle using them is uninstalled [[tests/integration/test_bundler_install_flow.py:67-93]](). |
| **Project Bootstrapping** | Reuses the `init` command machinery to scaffold a project if a bundle is installed in a non-project directory [[src/specify_cli/commands/bundle/__init__.py:99-135]](). |
| **Community Catalog** | A curated list of bundles like `sicario-spec` and `specassay` available for discovery [[bundles/catalog.community.json:1-57]](). |

## Detailed Guides

### [Using Bundles](#9.1)
Covers the day-to-day lifecycle of bundles from a user perspective. This includes searching for bundles in the community catalog, inspecting metadata via `bundle info`, and managing updates [[src/specify_cli/commands/bundle/__init__.py:151-210]]().
*   **Key Command:** `specify bundle install <bundle_id>`
*   **For details, see [Using Bundles](#9.1).**

### [Creating and Publishing Bundles](#9.2)
Provides instructions for authors on how to write a `bundle.yml` manifest, validate it with `bundle validate`, and build distributable artifacts via `specify bundle build` [[tests/integration/test_bundler_local_install.py:42-56]](). Includes details on submitting to the community catalog via GitHub issues [[.github/workflows/catalog-assign.yml:1-19]]().
*   **Key Command:** `specify bundle build`
*   **For details, see [Creating and Publishing Bundles](#9.2).**

### [Bundle Architecture](#9.3)
A deep dive into the internal mechanics of the `src/specify_cli/bundler/` package, including the `BundleManifest` model, the `InstallPlan` resolution logic, and the `PrimitiveInstaller` protocol for dispatching to extensions and presets [[src/specify_cli/bundler/services/installer.py:33-41]](), [[src/specify_cli/bundler/services/resolver.py:1-20]]().
*   **Key Module:** `src/specify_cli/bundler/`
*   **For details, see [Bundle Architecture](#9.3).**

---
**Sources:**
* [[src/specify_cli/commands/bundle/__init__.py:1-210]]()
* [[src/specify_cli/bundler/services/installer.py:1-163]]()
* [[tests/contract/test_bundle_cli.py:1-137]]()
* [[tests/integration/test_bundler_local_install.py:1-193]]()
* [[bundles/catalog.community.json:1-57]]()
* [[docs/community/bundles.md:1-59]]()

---

# Page: Using Bundles

# Using Bundles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/add-community-bundle.md](.github/workflows/add-community-bundle.md)
- [.github/workflows/catalog-assign.yml](.github/workflows/catalog-assign.yml)
- [bundles/catalog.community.json](bundles/catalog.community.json)
- [docs/community/bundles.md](docs/community/bundles.md)
- [src/specify_cli/bundler/services/installer.py](src/specify_cli/bundler/services/installer.py)
- [src/specify_cli/commands/bundle/__init__.py](src/specify_cli/commands/bundle/__init__.py)
- [tests/contract/test_bundle_cli.py](tests/contract/test_bundle_cli.py)
- [tests/integration/test_bundler_install_flow.py](tests/integration/test_bundler_install_flow.py)
- [tests/integration/test_bundler_local_install.py](tests/integration/test_bundler_local_install.py)
- [tests/unit/test_bundle_download_url.py](tests/unit/test_bundle_download_url.py)

</details>



Bundles compose existing Spec Kit components—extensions, presets, workflows, and steps—into a single, versioned, installable unit [docs/community/bundles.md:6-6](). Rather than adding new behavior, a bundle curates a stack of primitives that a specific team or role needs and installs them in one step through each component's own machinery [docs/community/bundles.md:6-6]().

Bundles support full provenance tracking via the `.specify/bundles/.records.json` file, allowing for clean removal or refreshes without collateral damage to other installed components [src/specify_cli/commands/bundle/__init__.py:25-25]().

## Discovery and Information

Users discover bundles through a catalog stack similar to extensions and presets. The `specify bundle` command group provides tools for searching and inspecting these packages before installation.

### Search
The `specify bundle search` command queries active catalogs for available bundles [src/specify_cli/commands/bundle/__init__.py:151-157]().
* **Trust Indicators**: Search results display a trust indicator (`verified` for organization-curated entries, `community` otherwise) via the `_trust_badge` helper [src/specify_cli/commands/bundle/__init__.py:79-90]().
* **JSON Output**: Supports `--json` for machine-readable discovery, emitting fields like `id`, `role`, `version`, and `install_policy` [src/specify_cli/commands/bundle/__init__.py:166-182]().

### Info
The `specify bundle info <bundle_id>` command displays full metadata and the expanded component set [src/specify_cli/commands/bundle/__init__.py:208-210](). This includes:
* Metadata such as author, license, and repository [src/specify_cli/commands/bundle/__init__.py:236-241]().
* Every extension, preset, step, and workflow provided by the bundle [src/specify_cli/commands/bundle/__init__.py:246-270]().
* The source catalog and its installation policy [src/specify_cli/commands/bundle/__init__.py:273-275]().

### Data Flow: Discovery to Inspection
This diagram illustrates how the CLI layer interacts with the `CatalogStack` to provide bundle metadata.

"Bundle Discovery Flow"
```mermaid
graph TD
    User["User CLI"] -- "specify bundle search" --> Cmd["bundle_search (commands/bundle/__init__.py)"]
    Cmd -- "build_stack" --> CatStack["CatalogStack (bundler/services/catalog_stack.py)"]
    CatStack -- "fetch" --> Fetcher["make_catalog_fetcher (bundler/services/adapters.py)"]
    Fetcher -- "HTTP/Local" --> JSON["catalog.json"]
    JSON -- "CatalogEntry" --> CatStack
    CatStack -- "SearchResult" --> Cmd
    Cmd -- "render" --> UI["Rich Console Table"]
    
    User -- "specify bundle info" --> InfoCmd["bundle_info (commands/bundle/__init__.py)"]
    InfoCmd -- "resolve" --> CatStack
    CatStack -- "BundleManifest" --> InfoCmd
    InfoCmd -- "expand components" --> UI
```
Sources: [src/specify_cli/commands/bundle/__init__.py:65-71](), [src/specify_cli/commands/bundle/__init__.py:151-207](), [src/specify_cli/commands/bundle/__init__.py:208-278]()

---

## Installation and Lifecycle

The bundle installation process is designed to be idempotent and integration-aware.

### Installing a Bundle
Bundles can be installed from a catalog ID or a local path (zip artifact, directory, or `bundle.yml`) [tests/integration/test_bundler_local_install.py:28-56]().

* **Auto-Initialization**: If the current directory is not a Spec Kit project, `install` automatically invokes `_run_init`, which calls the `specify init` callback in-process with `--here --force` [src/specify_cli/commands/bundle/__init__.py:99-135]().
* **Integration Model**:
    * **Integration-Agnostic**: Inherits the project's active integration [src/specify_cli/commands/bundle/__init__.py:137-145]().
    * **Integration-Pinned**: If a bundle pins a specific integration, it will only install if the project matches. The `_resolve_init_integration` helper manages this precedence: explicit override → bundle-declared → default [src/specify_cli/commands/bundle/__init__.py:137-145]().
* **Idempotency**: The `install_bundle` service detects if components are already installed via `installer.is_installed` to avoid redundant operations [src/specify_cli/bundler/services/installer.py:117-131]().

### Updating and Removal
* **Update**: The `specify bundle update` command re-resolves the bundle and refreshes components to their newly pinned versions [src/specify_cli/commands/bundle/__init__.py:348-350](). It accepts an `--integration` override for projects where the active integration cannot be auto-detected [tests/contract/test_bundle_cli.py:81-89]().
* **Removal**: The `remove_bundle` function uninstalls components contributed by that specific bundle while using reference counting to avoid removing shared components still needed by other bundles [src/specify_cli/bundler/services/installer.py:144-157]().

### Implementation: Installation Logic
The following diagram maps the logical installation steps to the code entities and data persistence layers.

"Bundle Installation Logic"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Init["Auto-Init Project"]
        Conflict["Check Integration Conflict"]
        Apply["Apply Components Idempotently"]
        Track["Record Provenance"]
    end

    subgraph "Code Entity Space"
        B_Cmd["bundle_install (commands/bundle/__init__.py)"]
        Init_Fn["_run_init (commands/bundle/__init__.py)"]
        Rec_Load["load_records (bundler/models/records.py)"]
        Act_Int["active_integration (bundler/lib/project.py)"]
        Rec_File[".records.json (Data)"]
        Int_File["init-options.json (Data)"]
        Inst_Svc["install_bundle (bundler/services/installer.py)"]
    end

    B_Cmd --> Init_Fn
    Init_Fn --> Init
    B_Cmd -- "calls" --> Act_Int
    Act_Int -- "reads" --> Int_File
    Int_File --> Conflict
    B_Cmd -- "delegates" --> Inst_Svc
    Inst_Svc -- "calls" --> Rec_Load
    Rec_Load -- "reads/writes" --> Rec_File
    Rec_File --> Track
    Inst_Svc --> Apply
```
Sources: [src/specify_cli/commands/bundle/__init__.py:99-145](), [src/specify_cli/bundler/models/records.py:25-25](), [src/specify_cli/bundler/services/installer.py:59-87](), [tests/integration/test_bundler_local_install.py:153-159]()

---

## Role-Based Examples

Spec Kit provides role-based bundle examples to demonstrate composition across different user personas:
* **Developer**: General-purpose SDD tools for implementation and testing.
* **Product Manager**: Focuses on specification and high-level planning.
* **Business Analyst**: Emphasizes requirement gathering and analysis.
* **Security Researcher**: Curates security-focused extensions and verification gates.

Community examples listed in the catalog include:
* **SicarioSpec Security & Governance Bundle**: Enforces data classification, threat modeling, and code-owned verification gates [bundles/catalog.community.json:6-11]().
* **SpecAssay**: Provides durable-ID promotion, Gate 2 refusal, and trace-manifest emission [bundles/catalog.community.json:34-39]().

## Command Reference

The `specify bundle` group is implemented as a `typer.Typer` app with a nested `catalog` subcommand group [src/specify_cli/commands/bundle/__init__.py:27-38]().

| Command | Description | Key Options |
| :--- | :--- | :--- |
| `search` | Search catalogs for bundles [src/specify_cli/commands/bundle/__init__.py:151]() | `--json`, `--offline` |
| `info` | Show expanded component set [src/specify_cli/commands/bundle/__init__.py:208]() | `--json`, `--offline` |
| `install` | Install bundle and its components [src/specify_cli/commands/bundle/__init__.py:281]() | `--integration`, `--offline` |
| `update` | Refresh components to pinned versions [src/specify_cli/commands/bundle/__init__.py:348]() | `--integration`, `--offline` |
| `remove` | Uninstall bundle-owned components [src/specify_cli/commands/bundle/__init__.py:396]() | N/A |
| `list` | List installed bundles in project [src/specify_cli/commands/bundle/__init__.py:428]() | `--json` |
| `validate` | Check `bundle.yml` and references [src/specify_cli/commands/bundle/__init__.py:465]() | `--path`, `--offline` |
| `build` | Create a distributable `.zip` artifact [src/specify_cli/commands/bundle/__init__.py:504]() | `--path`, `--output` |
| `catalog list` | List bundle catalog sources [src/specify_cli/commands/bundle/__init__.py:33]() | N/A |

Sources: [src/specify_cli/commands/bundle/__init__.py:27-38](), [tests/contract/test_bundle_cli.py:73-80](), [src/specify_cli/commands/bundle/__init__.py:151-540]()

## Conflict and Idempotency Model

The bundle system relies on a management layer that delegates file operations to primitive installers via the `PrimitiveInstaller` protocol [src/specify_cli/bundler/services/installer.py:33-41]().

1.  **Pin Enforcement**: Version pins are checked during installation. If a component is already installed, the bundler skips it unless `refresh=True` (used during `update`) [src/specify_cli/bundler/services/installer.py:115-131]().
2.  **Conflict Detection**: Before installation, the system runs `detect_conflicts` to ensure the bundle's required integration does not clash with the project's active integration [src/specify_cli/bundler/services/installer.py:90-93]().
3.  **Rollback Mechanism**: If a component installation fails, `install_bundle` performs a bounded rollback, removing only the components newly installed during that specific call [src/specify_cli/bundler/services/installer.py:68-72]().
4.  **Provenance**: The system maintains a record of which bundle "owns" which component in `.specify/bundles/.records.json` [src/specify_cli/bundler/models/records.py:25-25](). This allows the `remove` command to safely delete only what it originally provided without collateral removal of independently installed items [src/specify_cli/bundler/services/installer.py:118-123]().

Sources: [src/specify_cli/bundler/models/records.py:25-25](), [src/specify_cli/bundler/services/installer.py:33-163](), [src/specify_cli/commands/bundle/__init__.py:99-145]()

---

# Page: Creating and Publishing Bundles

# Creating and Publishing Bundles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bundle_submission.yml](.github/ISSUE_TEMPLATE/bundle_submission.yml)
- [.github/ISSUE_TEMPLATE/extension_submission.yml](.github/ISSUE_TEMPLATE/extension_submission.yml)
- [.github/ISSUE_TEMPLATE/preset_submission.yml](.github/ISSUE_TEMPLATE/preset_submission.yml)
- [.github/workflows/add-community-bundle.md](.github/workflows/add-community-bundle.md)
- [.github/workflows/catalog-assign.yml](.github/workflows/catalog-assign.yml)
- [bundles/catalog.community.json](bundles/catalog.community.json)
- [docs/community/bundles.md](docs/community/bundles.md)
- [extensions/EXTENSION-PUBLISHING-GUIDE.md](extensions/EXTENSION-PUBLISHING-GUIDE.md)
- [presets/PUBLISHING.md](presets/PUBLISHING.md)
- [src/specify_cli/bundler/models/manifest.py](src/specify_cli/bundler/models/manifest.py)
- [tests/contract/test_manifest_schema.py](tests/contract/test_manifest_schema.py)

</details>



Bundles are the primary mechanism for distributing curated stacks of Spec Kit components. They compose **extensions**, **presets**, **workflows**, and **steps** into a single, versioned unit designed for specific roles or team personas. Unlike extensions which add logic, a bundle acts as a distribution and composition layer that installs its constituent parts through their respective primitive machineries.

## The bundle.yml Manifest

Every bundle is defined by a `bundle.yml` manifest located in the root of the bundle directory [src/specify_cli/bundler/models/manifest.py:1-6](). The manifest is responsible for structural normalization and mirrors the bundle manifest schema [src/specify_cli/bundler/models/manifest.py:3-5]().

### Manifest Schema
The manifest contains metadata, requirements, and the component set. The `BundleManifest` class handles parsing and validation [src/specify_cli/bundler/models/manifest.py:68-76]().

| Section | Key | Description |
| :--- | :--- | :--- |
| **Metadata** | `id`, `name`, `version`, `role` | Basic identification. `id` must be a filesystem-safe slug [src/specify_cli/bundler/models/manifest.py:57-64](). |
| **Requires** | `speckit_version`, `tools`, `mcp` | Environment constraints and external tool dependencies [src/specify_cli/bundler/models/manifest.py:50-54](). |
| **Integration** | `id` | Optional field to pin the bundle to a specific AI agent integration (e.g., `copilot`) [src/specify_cli/bundler/models/manifest.py:45-47](). |
| **Provides** | `extensions`, `presets`, `workflows`, `steps` | The list of `ComponentRef` objects to be installed [src/specify_cli/bundler/models/manifest.py:30-41](). |

### Component Reference Rules
- **Versioning**: Non-step components (extensions, presets, workflows) **must** be pinned to a specific version [tests/contract/test_manifest_schema.py:103-105](). Steps may remain unpinned [tests/contract/test_manifest_schema.py:110-112]().
- **Presets**: Must specify a `priority` (integer) and a `strategy` (`replace`, `prepend`, `append`, or `wrap`) [src/specify_cli/bundler/models/manifest.py:19-20](). Validation rejects invalid strategies like `merge` [tests/contract/test_manifest_schema.py:89-94]().
- **Safety**: The `bundle.id` is validated against a safe slug regex `^[a-z0-9](?:[a-z0-9._-]*[a-z0-9])?$` to prevent path traversal [src/specify_cli/bundler/models/manifest.py:26-26]().

Sources: [src/specify_cli/bundler/models/manifest.py:1-158](), [tests/contract/test_manifest_schema.py:1-127]()

---

## Authoring and Building

The lifecycle of a bundle moves from local definition to a distributable artifact using the `specify bundle` command group.

### 1. Validation
Before building, use `specify bundle validate`. The `structural_errors()` method in `BundleManifest` checks for structural errors such as invalid semver, missing required fields, or unsafe IDs [src/specify_cli/bundler/models/manifest.py:162-191]().

### 2. Building Artifacts
The build process produces a single versioned ZIP artifact.

- **Confinement**: All packaged files must live under the bundle source directory.
- **Determinism**: To ensure byte-for-byte reproducible builds, the packager uses fixed timestamps and sorts files by their canonical POSIX arcname.
- **Exclusions**: Standard metadata like `.git`, `__pycache__`, and prior build artifacts (matching `<id>-<version>.zip`) are automatically excluded.
- **Permissions**: File permissions are normalized to `0755` for executables and `0644` for others to maintain consistency across different build environments.

### Implementation Map: CLI to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Bundle Author"]
        Req["Publishing Requirements"]
    end

    subgraph "Code Entity Space"
        BM["BundleManifest [src/specify_cli/bundler/models/manifest.py]"]
        CR["ComponentRef [src/specify_cli/bundler/models/manifest.py]"]
        SE["structural_errors() [src/specify_cli/bundler/models/manifest.py]"]
        CV["catalog.community.json [bundles/catalog.community.json]"]
    end

    User -- "Defines" --> BM
    BM -- "Contains" --> CR
    Req -- "Enforced by" --> SE
    BM -- "Submitted to" --> CV
```
*Sources: [src/specify_cli/bundler/models/manifest.py:29-83](), [bundles/catalog.community.json:1-57]()*

---

## Publishing to the Community Catalog

Spec Kit uses a dual-catalog system for discovery. Community-contributed bundles are listed in `bundles/catalog.community.json` [bundles/catalog.community.json:1-5]().

### Submission Process
To submit a bundle, users must file an issue using the **Bundle Submission** GitHub Issue Template [.github/ISSUE_TEMPLATE/bundle_submission.yml:1-3]().

1.  **Prepare the Release**: Create a GitHub release and upload the artifact generated by `specify bundle build` [.github/ISSUE_TEMPLATE/bundle_submission.yml:14-15]().
2.  **Submit Metadata**: Fill out the template with the `bundle-id`, `download-url`, `documentation`, and a list of `components-provided` [.github/ISSUE_TEMPLATE/bundle_submission.yml:22-138]().
3.  **Required Component Catalogs**: If the bundle depends on components from non-default catalogs, these must be explicitly listed in the `required-catalogs` field [.github/ISSUE_TEMPLATE/bundle_submission.yml:141-149]().
4.  **Validation**: Maintainers apply a `bundle-submission` label, triggering automated catalog validation [.github/ISSUE_TEMPLATE/bundle_submission.yml:19-19]().

### Automation and Review
The `catalog-assign.yml` workflow notifies maintainers when a new `bundle-submission` label is applied [.github/workflows/catalog-assign.yml:9-19](). A maintenance agent then validates the submission metadata against the repository's `bundle.yml` [.github/workflows/add-community-bundle.md:112-117]().

Maintainers check that:
- The `download_url` is a valid HTTPS GitHub release asset [.github/workflows/add-community-bundle.md:121-123]().
- The `provides` counts match the manifest [.github/workflows/add-community-bundle.md:141-143]().
- `verified` is set to `false` (community entries are never marked verified by default) [.github/workflows/add-community-bundle.md:144-145]().

Sources: [.github/ISSUE_TEMPLATE/bundle_submission.yml:1-189](), [bundles/catalog.community.json:1-57](), [.github/workflows/add-community-bundle.md:1-163]()

---

## Technical Architecture

The bundle system bridges the gap between high-level distribution and low-level component management.

### Data Flow: From Manifest to Primitive

```mermaid
classDiagram
    class BundleManifest {
        +schema_version: str
        +bundle: BundleMeta
        +requires: Requires
        +integration: IntegrationRef
        +components: list[ComponentRef]
        +from_file(path)
        +structural_errors()
    }
    class ComponentRef {
        +kind: str
        +id: str
        +version: str
        +priority: int
        +strategy: str
        +label()
    }
    class IntegrationRef {
        +id: str
    }
    class BundleMeta {
        +id: str
        +name: str
        +version: str
        +role: str
    }

    BundleManifest "1" *-- "1" BundleMeta : describes
    BundleManifest "1" *-- "0..1" IntegrationRef : targets
    BundleManifest "1" *-- "many" ComponentRef : installs
```
*Sources: [src/specify_cli/bundler/models/manifest.py:29-83]()*

### Component Types in Bundles
Bundles can provide four types of components, defined in `COMPONENT_KINDS` [src/specify_cli/bundler/models/manifest.py:21-21]():
1.  **Extensions**: Logic-adding packages with commands and hooks.
2.  **Presets**: Template and command overrides with priority-based merging.
3.  **Workflows**: Multi-step automation pipelines.
4.  **Steps**: Individual reusable workflow steps.

Sources: [src/specify_cli/bundler/models/manifest.py:1-83](), [bundles/catalog.community.json:1-57]()

---

# Page: Bundle Architecture

# Bundle Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/specify_cli/bundler/commands_impl/catalog_config.py](src/specify_cli/bundler/commands_impl/catalog_config.py)
- [src/specify_cli/bundler/lib/yamlio.py](src/specify_cli/bundler/lib/yamlio.py)
- [src/specify_cli/bundler/models/catalog.py](src/specify_cli/bundler/models/catalog.py)
- [src/specify_cli/bundler/models/records.py](src/specify_cli/bundler/models/records.py)
- [src/specify_cli/bundler/services/adapters.py](src/specify_cli/bundler/services/adapters.py)
- [src/specify_cli/bundler/services/catalog_stack.py](src/specify_cli/bundler/services/catalog_stack.py)
- [src/specify_cli/bundler/services/packager.py](src/specify_cli/bundler/services/packager.py)
- [src/specify_cli/bundler/services/primitives.py](src/specify_cli/bundler/services/primitives.py)
- [src/specify_cli/bundler/services/resolver.py](src/specify_cli/bundler/services/resolver.py)
- [tests/contract/test_catalog_schema.py](tests/contract/test_catalog_schema.py)
- [tests/integration/test_bundler_catalog_stack.py](tests/integration/test_bundler_catalog_stack.py)
- [tests/integration/test_bundler_offline.py](tests/integration/test_bundler_offline.py)
- [tests/unit/test_bundler_adapters.py](tests/unit/test_bundler_adapters.py)
- [tests/unit/test_bundler_catalog_config.py](tests/unit/test_bundler_catalog_config.py)
- [tests/unit/test_bundler_packager.py](tests/unit/test_bundler_packager.py)
- [tests/unit/test_bundler_primitives.py](tests/unit/test_bundler_primitives.py)
- [tests/unit/test_bundler_records.py](tests/unit/test_bundler_records.py)
- [tests/unit/test_bundler_resolver.py](tests/unit/test_bundler_resolver.py)
- [tests/unit/test_bundler_yamlio.py](tests/unit/test_bundler_yamlio.py)

</details>



The bundle system in Spec Kit provides a high-level composition layer for packaging extensions, presets, workflows, and steps into versioned, role-oriented units. The architecture is designed around **idempotency**, **conflict detection**, and **provenance tracking**, ensuring that complex environments can be bootstrapped reliably across different AI agent integrations.

## System Overview

The bundle system follows a thin-CLI/service-layer separation. The bundler package (`src/specify_cli/bundler/`) contains the core logic, while the CLI commands act as a presentation layer. The system is designed to be "offline-first," fetching built-in catalogs and local files without network access whenever possible [src/specify_cli/bundler/services/adapters.py:1-10]().

### Core Components

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Manifest Model** | `BundleManifest` | Validates `bundle.yml` schema, metadata, and component requirements [src/specify_cli/bundler/models/manifest.py:1-50](). |
| **Primitive Installer** | `PrimitiveInstaller` | A protocol defining the bridge to Spec Kit's underlying component managers [src/specify_cli/bundler/services/adapters.py:8-10](). |
| **Installation Plan** | `InstallPlan` | A pre-computed sequence of operations including component resolution and integration pinning [src/specify_cli/bundler/services/resolver.py:1-30](). |
| **Provenance Record** | `.records.json` | Tracks installed components to enable refcounted removal and idempotency [src/specify_cli/bundler/models/records.py:1-40](). |
| **Catalog Stack** | `CatalogStack` | Manages the prioritized list of bundle sources (Project > User > Built-in) [src/specify_cli/bundler/models/catalog.py:1-7](). |
| **Packager** | `build_bundle` | Produces byte-stable, reproducible ZIP artifacts from bundle directories [src/specify_cli/bundler/services/packager.py:1-7](). |

**Sources:** [src/specify_cli/bundler/services/adapters.py:8-10](), [src/specify_cli/bundler/models/catalog.py:41-53](), [src/specify_cli/bundler/services/packager.py:1-7](), [src/specify_cli/bundler/models/manifest.py:1-50]()

## Data Flow: Bundle Installation

Installation is idempotent and stops on the first failure with a bounded rollback mechanism to prevent partial environment corruption.

### Installation Sequence Diagram
```mermaid
sequenceDiagram
    participant CLI as "specify bundle install"
    participant B as "install_bundle()"
    participant CS as "CatalogStack"
    participant PI as "DefaultPrimitiveInstaller"
    participant REC as ".records.json"

    CLI->>B: install_bundle(project_root, plan)
    B->>REC: load_records(project_root)
    B->>B: detect_conflicts(manifest, records)
    loop For each ComponentRef in Plan
        B->>PI: is_installed(component)
        alt Not Installed
            B->>PI: install(component)
        else Refresh is True and Owned
            B->>PI: refresh(component)
        end
    end
    B->>REC: save_records(project_root, new_record)
    B-->>CLI: InstallResult
```
**Sources:** [src/specify_cli/bundler/services/adapters.py:8-9](), [src/specify_cli/bundler/services/primitives.py:101-112]()

## Catalog Stack and Discovery

The `CatalogStack` resolves bundles across a prioritized hierarchy. The system uses an "offline-first" fetcher that prioritizes `builtin://` and `file://` sources [src/specify_cli/bundler/services/adapters.py:5-7]().

### Catalog Precedence
1.  **Project**: `.specify/bundle-catalogs.yml` [src/specify_cli/bundler/models/catalog.py:42-42]().
2.  **User**: `~/.specify/bundle-catalogs.yml` [src/specify_cli/bundler/models/catalog.py:43-43]().
3.  **Built-in**: `builtin://default` and `builtin://community` [src/specify_cli/bundler/models/catalog.py:48-53]().

The community catalog is loaded from a local packaged snapshot if network access is disabled or fails, ensuring discovery remains functional offline [src/specify_cli/bundler/services/adapters.py:30-32]().

### Security and Validation
*   **HTTPS Enforcement**: Remote catalogs are restricted to HTTPS (HTTP is only allowed for `localhost`) [src/specify_cli/bundler/services/adapters.py:86-91]().
*   **Payload Limits**: JSON catalog responses are bounded by `MAX_JSON_CATALOG_BYTES` to prevent memory exhaustion attacks [src/specify_cli/bundler/services/adapters.py:19-19]().
*   **Path Confinement**: All I/O helpers use `ensure_within` to refuse path-traversal payloads and symlink escapes [src/specify_cli/bundler/lib/yamlio.py:23-38]().
*   **Reproducible Builds**: The packager uses fixed timestamps and normalized permissions to ensure identical inputs yield byte-for-byte identical artifacts [src/specify_cli/bundler/services/packager.py:87-100]().

**Sources:** [src/specify_cli/bundler/services/adapters.py:67-99](), [src/specify_cli/bundler/lib/yamlio.py:1-7](), [src/specify_cli/bundler/services/packager.py:87-100]()

## Primitive Dispatch Bridge

The bundler does not reimplement installation logic for extensions or presets. Instead, it routes components to the existing Spec Kit primitive machinery via `DefaultPrimitiveInstaller` [src/specify_cli/bundler/services/primitives.py:3-6]().

### Component Routing Strategy
| Kind | Internal Manager | Logic Location |
| :--- | :--- | :--- |
| **Presets** | `_PresetKindManager` | Dispatches to `PresetManager.install_from_directory` [src/specify_cli/bundler/services/primitives.py:183-186](). |
| **Extensions** | `_ExtensionKindManager` | Dispatches to `ExtensionManager.install_from_zip` or directory [src/specify_cli/bundler/services/primitives.py:107-107](). |
| **Workflows** | `_WorkflowKindManager` | Delegates to CLI command callables in-process [src/specify_cli/bundler/services/primitives.py:108-108](). |
| **Steps** | `_StepKindManager` | Delegates to CLI command callables in-process [src/specify_cli/bundler/services/primitives.py:109-109](). |

**Sources:** [src/specify_cli/bundler/services/primitives.py:8-19](), [src/specify_cli/bundler/services/adapters.py:8-9]()

## Provenance and Idempotency

The provenance system uses `.specify/bundles/.records.json` to track which bundle "owns" which component.

*   **Refcounting**: A component is only uninstalled from disk if it is no longer required by *any* installed bundle.
*   **Collateral Protection**: Components installed independently (not via a bundle) are never attributed to a bundle record, preventing their accidental removal when a bundle is uninstalled.
*   **Version Pinning**: The bundler enforces pins at install-time. If the resolved version from a catalog or bundled asset differs from the manifest pin, installation is refused [src/specify_cli/bundler/services/primitives.py:33-43]().

**Sources:** [src/specify_cli/bundler/services/primitives.py:33-62]()

## Entity Mapping: Code to System Concepts

This diagram bridges the gap between natural language requirements and the internal code entities within the `bundler` package.

### Code Entity Space Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        BND["Bundle Logic"]
        CAT["Catalog Stack"]
        REC["Provenance Records"]
        ADPT["Environment Adapters"]
        PKG["Artifact Packager"]
    end

    subgraph "Code Entity Space"
        BND_M["BundleManifest"]
        CAT_S["CatalogSource"]
        REC_M["load_records"]
        ADPT_C["DefaultPrimitiveInstaller"]
        PKG_B["build_bundle"]
        YML_IO["yamlio.py"]
    end

    BND --- BND_M
    CAT --- CAT_S
    REC --- REC_M
    ADPT --- ADPT_C
    PKG --- PKG_B
    
    BND_M -->|validated by| PKG_B
    CAT_S -->|uses| YML_IO
    ADPT_C -->|uses| REC_M
    PKG_B -->|uses| YML_IO
```

**Sources:** [src/specify_cli/bundler/models/manifest.py:18-20](), [src/specify_cli/bundler/models/catalog.py:57-62](), [src/specify_cli/bundler/services/adapters.py:8-10](), [src/specify_cli/bundler/services/packager.py:34-57]()

### Implementation Detail: Path Confinement
The `yamlio` module implements strict path confinement to satisfy security principles regarding path traversal and symlink escapes.

```mermaid
graph LR
    subgraph "yamlio.py"
        EW["ensure_within(root, candidate)"]
        LY["load_yaml(path)"]
        DJ["dump_json(path, data)"]
    end

    LY --> EW
    DJ --> EW
    EW -->|raises| BE["BundlerError"]
```
**Sources:** [src/specify_cli/bundler/lib/yamlio.py:23-38](), [src/specify_cli/bundler/lib/yamlio.py:78-82](), [src/specify_cli/bundler/lib/yamlio.py:126-130]()

---

# Page: Workflow System

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/workflows.md](docs/reference/workflows.md)
- [src/specify_cli/bundler/services/references.py](src/specify_cli/bundler/services/references.py)
- [src/specify_cli/workflows/__init__.py](src/specify_cli/workflows/__init__.py)
- [src/specify_cli/workflows/_commands.py](src/specify_cli/workflows/_commands.py)
- [src/specify_cli/workflows/base.py](src/specify_cli/workflows/base.py)
- [src/specify_cli/workflows/catalog.py](src/specify_cli/workflows/catalog.py)
- [src/specify_cli/workflows/engine.py](src/specify_cli/workflows/engine.py)
- [src/specify_cli/workflows/steps/gate/__init__.py](src/specify_cli/workflows/steps/gate/__init__.py)
- [src/specify_cli/workflows/steps/shell/__init__.py](src/specify_cli/workflows/steps/shell/__init__.py)
- [tests/test_workflow_run_without_project.py](tests/test_workflow_run_without_project.py)
- [tests/test_workflows.py](tests/test_workflows.py)
- [tests/unit/test_bundler_references.py](tests/unit/test_bundler_references.py)
- [workflows/ARCHITECTURE.md](workflows/ARCHITECTURE.md)
- [workflows/PUBLISHING.md](workflows/PUBLISHING.md)
- [workflows/README.md](workflows/README.md)
- [workflows/speckit/workflow.yml](workflows/speckit/workflow.yml)
- [workflows/step-catalog.community.json](workflows/step-catalog.community.json)
- [workflows/step-catalog.json](workflows/step-catalog.json)

</details>



The **Workflow System** (introduced in v0.7.0) is a multi-step, resumable automation pipeline that orchestrates Spec Kit commands, AI interactions, and shell operations. It enables end-to-end Spec-Driven Development (SDD) cycles by defining sequences of steps in YAML, including control flow (loops, conditionals) and human review gates [workflows/README.md:1-24]().

### High-Level Architecture

The system is built around a `WorkflowEngine` that executes a `WorkflowDefinition` [src/specify_cli/workflows/engine.py:37-40](). Execution state is persisted to disk as `RunState`, allowing long-running processes to be paused and resumed across CLI sessions [src/specify_cli/workflows/engine.py:1-9](). The engine validates workflows against a schema (v1.0) before execution, checking for required fields like `workflow.id`, `workflow.name`, and `workflow.version` [src/specify_cli/workflows/engine.py:124-157]().

#### System Components Mapping

The following diagrams bridge the conceptual workflow steps to the internal code entities that handle them.

**Workflow Execution Logic**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Run["'specify workflow run'"]
        Resume["'specify workflow resume'"]
        Expr["'{{ inputs.spec }}'"]
        Context["'context.run_id'"]
    end

    subgraph "Code Entity Space"
        Engine["WorkflowEngine [src/specify_cli/workflows/engine.py]"]
        Def["WorkflowDefinition [src/specify_cli/workflows/engine.py]"]
        State["RunStatus [src/specify_cli/workflows/base.py]"]
        Eval["evaluate_expression() [src/specify_cli/workflows/expressions.py]"]
        Namespace["_build_namespace() [src/specify_cli/workflows/expressions.py]"]
        Registry["STEP_REGISTRY [src/specify_cli/workflows/__init__.py]"]
    end

    Run --> Engine
    Resume --> Engine
    Engine --> Def
    Engine --> State
    Def --> Eval
    Eval --> Namespace
    Namespace --> Context
    Engine --> Registry
```
Sources: [src/specify_cli/workflows/engine.py:1-9](), [src/specify_cli/workflows/engine.py:37-40](), [src/specify_cli/workflows/base.py:28-36](), [src/specify_cli/workflows/expressions.py:134-163](), [src/specify_cli/workflows/expressions.py:166-186](), [tests/test_workflows.py:97-101]()

**Step Type Implementation Mapping**
```mermaid
flowchart LR
    subgraph "YAML Step Type"
        S1["'command'"]
        S2["'gate'"]
        S3["'if'"]
        S4["'fan-out'"]
        S5["'while'"]
        S6["'init'"]
        S7["'shell'"]
    end

    subgraph "Code Entity (StepBase Subclasses)"
        C1["CommandStep [src/specify_cli/workflows/steps/command.py]"]
        C2["GateStep [src/specify_cli/workflows/steps/gate/__init__.py]"]
        C3["IfThenStep [src/specify_cli/workflows/steps/if_then.py]"]
        C4["FanOutStep [src/specify_cli/workflows/steps/fan_out.py]"]
        C5["WhileStep [src/specify_cli/workflows/steps/while_loop.py]"]
        C6["InitStep [src/specify_cli/workflows/steps/init/__init__.py]"]
        C7["ShellStep [src/specify_cli/workflows/steps/shell/__init__.py]"]
    end

    S1 --> C1
    S2 --> C2
    S3 --> C3
    S4 --> C4
    S5 --> C5
    S6 --> C6
    S7 --> C7
```
Sources: [workflows/README.md:81-239](), [tests/test_workflows.py:102-113](), [src/specify_cli/workflows/steps/gate/__init__.py:20-32](), [src/specify_cli/workflows/steps/init/__init__.py:28-72](), [src/specify_cli/workflows/steps/shell/__init__.py:15-21]()

### Key Concepts

*   **Resumability**: Every workflow run persists its state. If a step fails or hits a `gate`, the workflow enters a `paused` or `failed` state and can be restarted from the last successful step using `specify workflow resume <run_id>` [docs/reference/workflows.md:59-72](), [src/specify_cli/workflows/base.py:28-36]().
*   **Expression Engine**: A sandboxed evaluator supports Jinja2-like syntax `{{ }}` to access `inputs`, `steps` outputs, and `context` metadata (like `context.run_id`) [src/specify_cli/workflows/expressions.py:1-6](), [src/specify_cli/workflows/expressions.py:166-186](). It supports filters such as `default`, `join`, `map`, `contains`, and `from_json` [src/specify_cli/workflows/expressions.py:19-25]().
*   **Step Registry**: A central `STEP_REGISTRY` maps YAML step keys to implementation classes. The engine ships with 11 built-in types [tests/test_workflows.py:102-113]().
*   **Overlays**: Project-local customizations can extend or override installed workflows without editing the original files, using `insert_after`, `replace`, or `remove` operations [docs/reference/workflows.md:118-157]().
*   **Standalone Execution**: Workflows can be run from local YAML files without a pre-initialized project; in this mode, state is stored in a `.specify` directory relative to the workflow file [tests/test_workflow_run_without_project.py:12-50]().

### Workflow Lifecycle

Workflows transition through several states managed by the `RunStatus` and `StepStatus` enums [src/specify_cli/workflows/base.py:17-36]().

**State Transition Diagram**
```mermaid
stateDiagram-v2
    [*] --> CREATED: "workflow run"
    CREATED --> RUNNING: "Engine execution"
    RUNNING --> PAUSED: "GateStep / Error"
    PAUSED --> RUNNING: "workflow resume"
    RUNNING --> FAILED: "Exception / Non-zero exit"
    FAILED --> RUNNING: "workflow resume"
    RUNNING --> COMPLETED: "All steps finished"
    RUNNING --> ABORTED: "User cancel / Gate reject"
    COMPLETED --> [*]
    ABORTED --> [*]
```
Sources: [src/specify_cli/workflows/base.py:17-36](), [tests/test_workflows.py:183-202]()

### Feature Overview

| Feature | Description | Reference |
| :--- | :--- | :--- |
| **Step Types** | 11 built-in types including `command`, `prompt`, `shell`, `gate`, `if`, `switch`, `while`, `do-while`, `fan-out`, `fan-in`, and `init`. | [Workflow Step Types](#10.2) |
| **Resumability** | Workflows can be resumed from the exact point of interruption, with the ability to update inputs during resume. | [docs/reference/workflows.md:59-76]() |
| **Overlays** | Safe project-level overrides for installed workflows via `.specify/workflows/overlays/`. | [docs/reference/workflows.md:118-133]() |
| **Catalog** | Discovery and installation system for workflows and custom step types. | [src/specify_cli/workflows/catalog.py:1-9]() |
| **Custom Steps** | Ability to load community-installed step types from `.specify/workflows/steps/`. | [src/specify_cli/workflows/__init__.py:83-112]() |

---

### Child Pages

#### [Using Workflows](#10.1)
Guide for running, resuming, and managing workflows via the `specify workflow` command group. Covers the built-in `speckit` SDD cycle, input handling, and run status monitoring [docs/reference/workflows.md:5-94]().
*   **Key Files**: [docs/reference/workflows.md](), [workflows/README.md:28-78](), [src/specify_cli/workflows/_commands.py]()

#### [Workflow Step Types](#10.2)
Detailed documentation of the 11 built-in step types and the expression engine syntax. Explains how to use filters like `from_json` and access runtime context variables [src/specify_cli/workflows/expressions.py:19-25]().
*   **Key Files**: [src/specify_cli/workflows/expressions.py](), [workflows/README.md:79-254](), [src/specify_cli/workflows/steps/]()

#### [Workflow Architecture](#10.3)
Technical deep dive into the `WorkflowEngine`, `StepRegistry`, and `RunState` persistence. Covers recursive execution of nested steps and the `StepContext` data model [src/specify_cli/workflows/engine.py:1-9](), [src/specify_cli/workflows/base.py:39-83]().
*   **Key Files**: [src/specify_cli/workflows/engine.py](), [src/specify_cli/workflows/base.py](), [src/specify_cli/workflows/catalog.py]()

#### [Creating and Publishing Workflows](#10.4)
Instructions for authoring `workflow.yml` files, validating them against the schema, and submitting them to the community catalog [workflows/PUBLISHING.md:1-57]().
*   **Key Files**: [src/specify_cli/workflows/engine.py](), [workflows/PUBLISHING.md]()

---

# Page: Using Workflows

# Using Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/workflows.md](docs/reference/workflows.md)
- [src/specify_cli/integrations/rovodev/__init__.py](src/specify_cli/integrations/rovodev/__init__.py)
- [src/specify_cli/workflows/_commands.py](src/specify_cli/workflows/_commands.py)
- [src/specify_cli/workflows/base.py](src/specify_cli/workflows/base.py)
- [src/specify_cli/workflows/catalog.py](src/specify_cli/workflows/catalog.py)
- [src/specify_cli/workflows/engine.py](src/specify_cli/workflows/engine.py)
- [src/specify_cli/workflows/steps/command/__init__.py](src/specify_cli/workflows/steps/command/__init__.py)
- [src/specify_cli/workflows/steps/gate/__init__.py](src/specify_cli/workflows/steps/gate/__init__.py)
- [src/specify_cli/workflows/steps/prompt/__init__.py](src/specify_cli/workflows/steps/prompt/__init__.py)
- [src/specify_cli/workflows/steps/shell/__init__.py](src/specify_cli/workflows/steps/shell/__init__.py)
- [tests/integrations/test_integration_rovodev.py](tests/integrations/test_integration_rovodev.py)
- [tests/test_workflow_run_without_project.py](tests/test_workflow_run_without_project.py)
- [tests/test_workflows.py](tests/test_workflows.py)
- [workflows/PUBLISHING.md](workflows/PUBLISHING.md)
- [workflows/README.md](workflows/README.md)
- [workflows/speckit/workflow.yml](workflows/speckit/workflow.yml)

</details>



Workflows are multi-step, resumable automation pipelines defined in YAML. They orchestrate Spec Kit commands across integrations, evaluate control flow, and pause at human review gates—enabling end-to-end Spec-Driven Development (SDD) cycles without manual step-by-step invocation [workflows/README.md:1-3]().

## Workflow Management

Workflows are managed via the `specify workflow` command group. Users can discover workflows in the catalog, install them locally, and run them with custom inputs.

### Common Commands

| Command | Description |
|:---|:---|
| `specify workflow search` | Search available workflows in all active catalogs [workflows/README.md:32](). |
| `specify workflow add <source>` | Install a workflow from a catalog ID, URL, or local path [docs/reference/workflows.md:98-112](). |
| `specify workflow run <source>` | Execute a workflow by ID or local YAML file. Can run outside projects if a file path is provided [docs/reference/workflows.md:5-9](), [docs/reference/workflows.md:57](). |
| `specify workflow status` | Check the status of a specific run or list all runs [docs/reference/workflows.md:78-81](). |
| `specify workflow resume <run_id>` | Resume a paused or failed run from the exact point of interruption [docs/reference/workflows.md:59-63](). |
| `specify workflow info <id>` | View detailed workflow definition, steps, and requirements [workflows/README.md:49-51](). |

**Sources:** [docs/reference/workflows.md:5-117](), [workflows/README.md:30-54](), [src/specify_cli/workflows/_commands.py:36-69]()

## Running and Resuming

When a workflow is executed, the `WorkflowEngine` creates a unique `run_id` and persists the state to `.specify/workflows/runs/<run_id>/state.json` [src/specify_cli/workflows/engine.py:14-22](), [docs/reference/workflows.md:55-57]().

### Workflow Lifecycle States

The engine manages transitions between the following states defined in `RunStatus` and `StepStatus` [src/specify_cli/workflows/base.py:17-36]():
*   **`created`**: Run initialized but not yet started [src/specify_cli/workflows/base.py:31]().
*   **`running`**: Steps are currently being executed [src/specify_cli/workflows/base.py:32]().
*   **`paused`**: Execution stopped at a `gate` step awaiting human approval [src/specify_cli/workflows/base.py:33]().
*   **`failed`**: A step encountered an error; the run can be resumed from the failure point [src/specify_cli/workflows/base.py:35]().
*   **`completed`**: All steps finished successfully [src/specify_cli/workflows/base.py:34]().
*   **`aborted`**: Execution stopped by user or a `gate` rejection [src/specify_cli/workflows/base.py:36]().

### Providing Inputs
Workflows define required and optional inputs in their YAML. These are passed via the CLI using the `-i` or `--input` flag [docs/reference/workflows.md:11-16](). Inputs are parsed into a dictionary by `_parse_input_values` before being passed to the `WorkflowEngine` [src/specify_cli/workflows/_commands.py:169-186]().

```bash
specify workflow run speckit \
  --input spec="Build a login system" \
  --input scope="full"
```

The engine uses `WorkflowDefinition` to hold these inputs and validate them before execution [src/specify_cli/workflows/engine.py:37-88]().

**Sources:** [docs/reference/workflows.md:7-40](), [src/specify_cli/workflows/_commands.py:169-186](), [src/specify_cli/workflows/engine.py:37-88](), [src/specify_cli/workflows/base.py:17-36](), [tests/test_workflows.py:183-202]()

## Technical Architecture

### Step Execution and Context
Each step in a workflow is an instance of a class inheriting from `StepBase` [src/specify_cli/workflows/base.py:101-113](). The engine provides a `StepContext` to every step, which acts as the data store for the execution environment [src/specify_cli/workflows/base.py:40-45]().

**StepContext Properties:**
*   `inputs`: The global inputs provided at runtime [src/specify_cli/workflows/base.py:48]().
*   `steps`: A dictionary containing the `output` of all previously executed steps [src/specify_cli/workflows/base.py:54]().
*   `item`: The current iteration item (used in `fan-out` loops) [src/specify_cli/workflows/base.py:57]().
*   `run_id`: The runtime unique identifier for the execution [src/specify_cli/workflows/base.py:78]().
*   `workflow_dir`: Source directory of the workflow definition [src/specify_cli/workflows/base.py:81]().

**Step Registry and Execution Logic**
```mermaid
graph TD
    "CLI: workflow run" -->|"WorkflowEngine.execute()"| Engine["engine.py: WorkflowEngine"]
    Engine -->|"get_step_type()"| Registry["workflows/__init__.py: STEP_REGISTRY"]
    Registry -->|"returns"| StepImpl["base.py: StepBase"]
    StepImpl -->|"execute(config, context)"| Result["base.py: StepResult"]
    
    subgraph "Built-in Steps"
        S1["gate/__init__.py: GateStep"]
        S2["shell/__init__.py: ShellStep"]
        S3["steps/command.py: CommandStep"]
        S4["steps/prompt.py: PromptStep"]
    end
    
    StepImpl --- S1
    StepImpl --- S2
    StepImpl --- S3
    StepImpl --- S4
```
**Sources:** [src/specify_cli/workflows/base.py:40-113](), [src/specify_cli/workflows/engine.py:1-9](), [src/specify_cli/workflows/steps/gate/__init__.py:20-33](), [src/specify_cli/workflows/steps/shell/__init__.py:15-21](), [src/specify_cli/workflows/steps/command/__init__.py:13-29](), [src/specify_cli/workflows/steps/prompt/__init__.py:14-38]()

### Expression Engine
Workflows use a sandboxed expression evaluator in `expressions.py` to handle dynamic values within YAML fields [src/specify_cli/workflows/expressions.py:1-6](). It parses `{{ }}` blocks using `_EXPR_PATTERN` and evaluates them against the `StepContext` namespace [src/specify_cli/workflows/expressions.py:134-186]().

**Expression Syntax Examples:**
*   **Variable Access:** `{{ inputs.spec }}` or `{{ steps.step_id.output.data }}` [src/specify_cli/workflows/expressions.py:209-224]().
*   **Filters:** Supported filters include `default`, `join`, `map`, `contains`, and `from_json` [src/specify_cli/workflows/expressions.py:19-25]().
*   **Dot-Path Resolution:** Supports nested keys and list indexing like `task_list[0]` [src/specify_cli/workflows/expressions.py:137-163]().

**Data Flow: Natural Language to Context**
```mermaid
graph LR
    User["User: --input spec='...'"] -->|"_parse_input_values"| Inputs["StepContext.inputs"]
    Inputs -->|"evaluate_expression"| Evaluator["expressions.py: evaluate_expression"]
    Evaluator -->|"_resolve_dot_path"| FinalValue["Resolved Step Config"]
    FinalValue -->|"StepBase.execute()"| Shell["shell.py: subprocess.run"]
```
**Sources:** [src/specify_cli/workflows/expressions.py:19-186](), [src/specify_cli/workflows/base.py:40-83](), [src/specify_cli/workflows/steps/shell/__init__.py:23-28]()

## Overlays

Workflow overlays allow projects to extend or override an installed workflow without modifying the original `workflow.yml`. Overlays are stored in `.specify/workflows/overlays/<id>/*.yml` [docs/reference/workflows.md:118-132]().

Overlays support operations like `insert_after`, `insert_before`, `replace`, and `remove` to modify the step sequence [docs/reference/workflows.md:143-157](). They use a priority system where higher numbers are applied first [docs/reference/workflows.md:177]().

**Sources:** [docs/reference/workflows.md:118-185]()

## Workflow Catalogs and Registry

Spec Kit tracks installed workflows in a local registry file located at `.specify/workflows/workflow-registry.json` [src/specify_cli/workflows/catalog.py:62-70](). 

The `WorkflowRegistry` class ensures atomic writes using temporary files to prevent corruption and enforces security by refusing to operate on symlinked paths [src/specify_cli/workflows/catalog.py:101-105](), [src/specify_cli/workflows/catalog.py:144-156]().

Workflows are discovered through a stack of catalogs, typically including the official Spec Kit catalog and a community catalog [workflows/PUBLISHING.md:140-147]().

**Sources:** [src/specify_cli/workflows/catalog.py:62-177](), [docs/reference/workflows.md:90-101](), [workflows/PUBLISHING.md:138-189]()

---

# Page: Workflow Step Types

# Workflow Step Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/specify_cli/_agent_config.py](src/specify_cli/_agent_config.py)
- [src/specify_cli/workflows/expressions.py](src/specify_cli/workflows/expressions.py)
- [src/specify_cli/workflows/steps/do_while/__init__.py](src/specify_cli/workflows/steps/do_while/__init__.py)
- [src/specify_cli/workflows/steps/fan_in/__init__.py](src/specify_cli/workflows/steps/fan_in/__init__.py)
- [src/specify_cli/workflows/steps/fan_out/__init__.py](src/specify_cli/workflows/steps/fan_out/__init__.py)
- [src/specify_cli/workflows/steps/if_then/__init__.py](src/specify_cli/workflows/steps/if_then/__init__.py)
- [src/specify_cli/workflows/steps/init/__init__.py](src/specify_cli/workflows/steps/init/__init__.py)
- [src/specify_cli/workflows/steps/switch/__init__.py](src/specify_cli/workflows/steps/switch/__init__.py)
- [src/specify_cli/workflows/steps/while_loop/__init__.py](src/specify_cli/workflows/steps/while_loop/__init__.py)
- [tests/integration/test_bundler_init_install.py](tests/integration/test_bundler_init_install.py)
- [tests/test_commands_package.py](tests/test_commands_package.py)
- [tests/unit/test_condition_expression_block.py](tests/unit/test_condition_expression_block.py)

</details>



This page documents the 11 built-in step types provided by the Spec Kit Workflow System. Workflows are multi-step, resumable automation pipelines defined in YAML. The workflow engine loads a definition, resolves inputs, and dispatches steps through a centralized `STEP_REGISTRY` mapping `type_key` strings to `StepBase` implementations [[src/specify_cli/workflows/engine.py:132-141]]().

## Execution Model and Step Lifecycle

Each step implements an `execute()` method that receives a `StepContext` containing workflow inputs and results from previous steps [[src/specify_cli/workflows/base.py:112-127]](). Results are returned as a `StepResult` object which can include status, output data, and nested steps for control flow [[src/specify_cli/workflows/base.py:79-92]]().

### Natural Language to Code Entity Mapping: Execution Flow

The following diagram bridges high-level workflow concepts to the specific Python classes and methods that handle them.

**Workflow Execution Bridge**
```mermaid
flowchart TD
    subgraph "Natural Language / YAML Space"
        YAML["workflow.yml definition"]
        STEP["Step (command, gate, etc)"]
        EXPR["{{ expressions }}"]
    end

    subgraph "Code Entity Space (src/specify_cli/workflows/)"
        ENGINE["WorkflowEngine (engine.py)"]
        BASE["StepBase (base.py)"]
        CTX["StepContext (base.py)"]
        EVAL["evaluate_expression (expressions.py)"]
        REG["STEP_REGISTRY (__init__.py)"]
    end

    YAML -- "parsed and run by" --> ENGINE
    STEP -- "looked up in" --> REG
    REG -- "instantiates" --> BASE
    EXPR -- "resolved by" --> EVAL
    BASE -- "calls" --> EVAL
    ENGINE -- "passes state via" --> CTX
    CTX -- "provides namespace to" --> EVAL
```
Sources: [[src/specify_cli/workflows/base.py:40-129]](), [[src/specify_cli/workflows/engine.py:37-97]](), [[src/specify_cli/workflows/expressions.py:134-163]]()

---

## Built-in Step Reference

### 1. command
Invokes an installed Spec Kit command (e.g., `speckit.specify`) via an integration CLI. This is the primary step type for SDD automation. It resolves the integration and model from the context if not explicitly provided [[src/specify_cli/workflows/steps/command/__init__.py:69-89]]().

**YAML Syntax:**
```yaml
- id: generate_spec
  type: command
  command: "speckit.specify"
  input:
    args: "{{ inputs.spec }}"
  integration: "claude" # Optional override
```
**Technical Detail:** The step ensures the integration CLI is dispatched via `_try_dispatch` [[src/specify_cli/workflows/steps/command/__init__.py:133-135]]().

### 2. prompt
Sends an arbitrary natural language prompt to the integration CLI without needing a pre-defined command file.

**YAML Syntax:**
```yaml
- id: security-review
  type: prompt
  prompt: "Review {{ inputs.file }} for security vulnerabilities"
  integration: "claude"
```
**Technical Detail:** Unlike `CommandStep`, `PromptStep` sends an inline `prompt:` string directly to the integration CLI [[src/specify_cli/workflows/steps/prompt/__init__.py:17-21]]().

### 3. shell
Executes a system shell command and captures output, including exit code, stdout, and stderr. It supports an opt-in `output_format: json` to parse stdout into structured data [[src/specify_cli/workflows/steps/shell/__init__.py:76-80]]().

**YAML Syntax:**
```yaml
- id: run-tests
  type: shell
  run: "npm test"
  output_format: "json"
  timeout: 600
```
**Technical Detail:** `shell=True` is used in `subprocess.run` to support pipes and redirects [[src/specify_cli/workflows/steps/shell/__init__.py:51-64]]().

### 4. gate
An interactive human review point. In a TTY environment, it prompts the user; in non-interactive environments (CI), it returns `StepStatus.PAUSED` so it can be resumed later [[src/specify_cli/workflows/steps/gate/__init__.py:23-31]]().

**YAML Syntax:**
```yaml
- id: review-spec
  type: gate
  message: "Review the generated spec before planning."
  options: [approve, edit, reject]
  on_reject: abort # Options: abort, skip, retry
```
**Technical Detail:** `on_reject` controls the workflow's reaction to a negative user response [[src/specify_cli/workflows/steps/gate/__init__.py:88-101]](). It can display file contents via `show_file` [[src/specify_cli/workflows/steps/gate/__init__.py:123-132]]().

### 5. if
Provides conditional branching based on an expression. It evaluates a `condition` and returns either the `then` or `else` branch as `next_steps` [[src/specify_cli/workflows/steps/if_then/__init__.py:25-61]]().

**YAML Syntax:**
```yaml
- id: check-scope
  type: if
  condition: "{{ inputs.scope == 'full' }}"
  then:
    - id: full-plan
      type: command
      command: speckit.plan
  else:
    - id: quick-plan
      type: command
      command: speckit.plan
```
**Validation:** The engine rejects conditions that are not wrapped in `{{ }}` blocks, as bare strings (e.g., `condition: inputs.count > 10`) would otherwise be coerced to `True` by Python's `bool()` without evaluation [[src/specify_cli/workflows/steps/if_then/__init__.py:87-100]]().

### 6. switch
Multi-branch dispatch based on an expression value. It evaluates the expression once, string-coerces and trims the result, and matches it against `cases` keys [[src/specify_cli/workflows/steps/switch/__init__.py:22-37]]().

**YAML Syntax:**
```yaml
- id: route
  type: switch
  expression: "{{ steps.review.output.choice }}"
  cases:
    approve:
      - id: plan
        type: command
        command: speckit.plan
    reject:
      - id: log
        type: shell
        run: "echo 'Rejected'"
  default: []
```

### 7. while
Repeats nested steps while a condition is truthy, evaluating the condition *before* each iteration [[src/specify_cli/workflows/steps/while_loop/__init__.py:16-22]]().

**YAML Syntax:**
```yaml
- id: retry-loop
  type: while
  condition: "{{ steps.run-tests.output.exit_code != 0 }}"
  max_iterations: 5
  steps:
    - id: fix
      type: command
      command: speckit.implement
```

### 8. do-while
Similar to `while`, but executes the body at least once before checking the condition [[src/specify_cli/workflows/steps/do_while/__init__.py:16-24]](). The engine re-evaluates the condition after each iteration [[src/specify_cli/workflows/steps/do_while/__init__.py:59-69]]().

### 9. fan-out
Dispatches a step template for every item in a collection [[src/specify_cli/workflows/steps/fan_out/__init__.py:11-19]]().

**YAML Syntax:**
```yaml
- id: parallel-impl
  type: fan-out
  items: "{{ steps.tasks.output.task_list }}"
  step:
    type: command
    command: speckit.implement
```
**Technical Detail:** The engine iterates through `items` and executes the `step` template for each, setting the current item in `context.item` [[src/specify_cli/workflows/expressions.py:173-174]]().

### 10. fan-in
Aggregates results from preceding `wait_for:` steps [[src/specify_cli/workflows/steps/fan_in/__init__.py:12-17]]().

**YAML Syntax:**
```yaml
- id: collect
  type: fan-in
  wait_for: [parallel-impl]
  output:
    summary: "Processed {{ fan_in.results | length }} items"
```
**Technical Detail:** Results are collected into `output.results` and made available to the expression engine via `context.fan_in` [[src/specify_cli/workflows/steps/fan_in/__init__.py:90-98]]().

### 11. init (v0.11.x)
Bootstraps a project equivalent to running `specify init` from within a workflow [[src/specify_cli/workflows/steps/init/__init__.py:32-36]]().

**YAML Syntax:**
```yaml
- id: bootstrap
  type: init
  here: true
  integration: "copilot"
  script: "sh"
  preset: "healthcare-compliance"
  force: true
```
**Technical Detail:** This step invokes the `init` command in-process [[src/specify_cli/workflows/steps/init/__init__.py:3-6]](). It defaults to `ignore_agent_tools: true` because workflows typically run unattended [[src/specify_cli/workflows/steps/init/__init__.py:70-71]](). It also auto-adds `--force` if the only existing directory content is engine-owned (e.g., `.specify`) [[src/specify_cli/workflows/steps/init/__init__.py:136-138]]().

---

## Expression Engine

Spec Kit uses a custom expression evaluator for workflow templates, providing a safe Jinja2-like subset for dynamic configuration [[src/specify_cli/workflows/expressions.py:1-6]]().

### Data Flow and Namespace

The evaluator builds a namespace from the `StepContext`, allowing steps to access inputs, previous step results, and loop items [[src/specify_cli/workflows/expressions.py:166-187]]().

**Data Flow: Expression Namespace**
```mermaid
flowchart LR
    subgraph "StepContext (base.py)"
        IN["inputs"]
        RES["steps (StepResults)"]
        IT["item (Iteration)"]
        FI["fan_in"]
        RID["run_id"]
    end

    subgraph "ExpressionEvaluator (expressions.py)"
        EVAL["evaluate_expression()"]
        PATH["_resolve_dot_path()"]
        FILT["Filters (default, join, map, contains, from_json)"]
    end

    IN --> EVAL
    RES --> EVAL
    IT --> EVAL
    FI --> EVAL
    RID --> EVAL
    EVAL -- "resolves paths via" --> PATH
    EVAL -- "applies" --> FILT
    EVAL -- "returns" --> OUT["Resolved Value"]
```
Sources: [[src/specify_cli/workflows/expressions.py:166-187]](), [[src/specify_cli/workflows/base.py:40-75]]()

### Supported Syntax
| Feature | Syntax | Example |
|---------|--------|---------|
| Variable access | `{{ inputs.name }}` | Dot-path traversal [[src/specify_cli/workflows/expressions.py:137-142]]() |
| Step outputs | `{{ steps.id.output.key }}` | Access results from `id` [[src/specify_cli/workflows/expressions.py:137-142]]() |
| Context variables | `{{ context.run_id }}` | Global run identifier [[src/specify_cli/workflows/expressions.py:184-186]]() |
| List indexing | `{{ task_list[0] }}` | Zero-based index access [[src/specify_cli/workflows/expressions.py:146-148]]() |
| Filters | `\|` | `{{ list \| join(', ') }}` |

**Built-in Filters:**
*   `default(value, default_val)`: Returns `default_val` if `value` is `None` or empty string [[src/specify_cli/workflows/expressions.py:30-34]]().
*   `join(list, sep)`: Joins a list into a string with a separator [[src/specify_cli/workflows/expressions.py:37-53]]().
*   `map(list, attr)`: Maps a list of dicts to a specific attribute, supporting dot notation [[src/specify_cli/workflows/expressions.py:56-87]]().
*   `contains(value, sub)`: Checks if a string or list contains a substring/element [[src/specify_cli/workflows/expressions.py:90-112]]().
*   `from_json(value)`: Parses a JSON string into a typed Python value (list/dict/scalar) [[src/specify_cli/workflows/expressions.py:115-129]]().

Sources: [[src/specify_cli/workflows/expressions.py:19-129]](), [[src/specify_cli/workflows/expressions.py:137-163]](), [[src/specify_cli/workflows/expressions.py:166-187]]()

---

# Page: Workflow Architecture

# Workflow Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/workflows.md](docs/reference/workflows.md)
- [src/specify_cli/bundler/services/references.py](src/specify_cli/bundler/services/references.py)
- [src/specify_cli/workflows/__init__.py](src/specify_cli/workflows/__init__.py)
- [src/specify_cli/workflows/_commands.py](src/specify_cli/workflows/_commands.py)
- [src/specify_cli/workflows/base.py](src/specify_cli/workflows/base.py)
- [src/specify_cli/workflows/catalog.py](src/specify_cli/workflows/catalog.py)
- [src/specify_cli/workflows/engine.py](src/specify_cli/workflows/engine.py)
- [src/specify_cli/workflows/overlays/__init__.py](src/specify_cli/workflows/overlays/__init__.py)
- [src/specify_cli/workflows/overlays/_commands.py](src/specify_cli/workflows/overlays/_commands.py)
- [src/specify_cli/workflows/overlays/composer.py](src/specify_cli/workflows/overlays/composer.py)
- [src/specify_cli/workflows/overlays/layer_sources.py](src/specify_cli/workflows/overlays/layer_sources.py)
- [src/specify_cli/workflows/overlays/merge.py](src/specify_cli/workflows/overlays/merge.py)
- [src/specify_cli/workflows/overlays/schema.py](src/specify_cli/workflows/overlays/schema.py)
- [src/specify_cli/workflows/steps/gate/__init__.py](src/specify_cli/workflows/steps/gate/__init__.py)
- [src/specify_cli/workflows/steps/shell/__init__.py](src/specify_cli/workflows/steps/shell/__init__.py)
- [tests/test_workflow_run_without_project.py](tests/test_workflow_run_without_project.py)
- [tests/test_workflows.py](tests/test_workflows.py)
- [tests/unit/test_bundler_references.py](tests/unit/test_bundler_references.py)
- [tests/workflows/test_overlay_commands.py](tests/workflows/test_overlay_commands.py)
- [tests/workflows/test_overlay_layer_sources.py](tests/workflows/test_overlay_layer_sources.py)
- [tests/workflows/test_overlay_merge.py](tests/workflows/test_overlay_merge.py)
- [tests/workflows/test_overlay_schema.py](tests/workflows/test_overlay_schema.py)
- [workflows/ARCHITECTURE.md](workflows/ARCHITECTURE.md)
- [workflows/PUBLISHING.md](workflows/PUBLISHING.md)
- [workflows/README.md](workflows/README.md)
- [workflows/speckit/workflow.yml](workflows/speckit/workflow.yml)
- [workflows/step-catalog.community.json](workflows/step-catalog.community.json)
- [workflows/step-catalog.json](workflows/step-catalog.json)

</details>



The workflow system in Spec Kit provides a multi-step, resumable automation pipeline designed for complex Spec-Driven Development (SDD) tasks. It centers around a `WorkflowEngine` that orchestrates the execution of YAML-defined workflows, utilizing a pluggable `STEP_REGISTRY` and a persistent `RunState` to manage long-running or interactive processes.

## System Overview

The workflow architecture is modularized under `src/specify_cli/workflows/`. It separates the definition of a workflow from its execution state and the logic of individual steps.

### Core Components

| Component | Class / Symbol | Role |
|-----------|----------------|------|
| **Engine** | `WorkflowEngine` | Orchestrates loading, validation, and sequential execution of steps [src/specify_cli/workflows/engine.py:1-9](). |
| **Registry** | `STEP_REGISTRY` | A global mapping of `type_key` to `StepBase` instances [src/specify_cli/workflows/__init__.py:22-35](). |
| **Definition** | `WorkflowDefinition` | Parsed and validated representation of a `workflow.yml` file [src/specify_cli/workflows/engine.py:37-42](). |
| **Context** | `StepContext` | Data container passed to every step, holding inputs and previous results [src/specify_cli/workflows/base.py:40-45](). |
| **State** | `RunStatus` / `StepStatus` | Enums managing the lifecycle of the execution progress [src/specify_cli/workflows/base.py:17-36](). |

**Sources:** [src/specify_cli/workflows/engine.py:1-9](), [src/specify_cli/workflows/base.py:1-7](), [src/specify_cli/workflows/__init__.py:22-35]()

---

## Execution Model

When a user executes `specify workflow run`, the `WorkflowEngine` loads the `WorkflowDefinition`, resolves and coerces inputs, and begins sequential dispatching [src/specify_cli/workflows/engine.py:3-8]().

### Natural Language to Code Entity Mapping

The following diagram bridges the high-level workflow concepts to the specific code entities that handle them.

**Diagram: Workflow Execution Flow**
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        UserRun["'specify workflow run'"]
        Inputs["User Inputs / Defaults"]
        StepDef["Workflow YAML Steps"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        Engine["WorkflowEngine [engine.py]"]
        Def["WorkflowDefinition [engine.py]"]
        Validate["validate_workflow() [engine.py]"]
        Registry["STEP_REGISTRY [__init__.py]"]
        StepImpl["StepBase.execute() [base.py]"]
        Expr["evaluate_expression() [expressions.py]"]
    end

    UserRun --> Engine
    Engine --> Def
    Def --> Validate
    Validate --> Registry
    Registry --> StepImpl
    StepImpl -.-> Expr
    Expr -.-> StepImpl
```
**Sources:** [src/specify_cli/workflows/engine.py:1-18](), [src/specify_cli/workflows/base.py:101-132](), [src/specify_cli/workflows/expressions.py:134-163](), [src/specify_cli/workflows/__init__.py:22-35]()

---

## Step Registry and Built-in Types

The `STEP_REGISTRY` is populated with built-in step types during initialization via `_register_builtin_steps()` [src/specify_cli/workflows/__init__.py:45-72](). Every step must inherit from `StepBase` and provide a unique `type_key` [src/specify_cli/workflows/base.py:101-116]().

### Built-in Step Catalog
The system ships with 11 built-in step types [src/specify_cli/workflows/__init__.py:47-69]():

| Type Key | Class | Logic |
|----------|-------|-------|
| `command` | `CommandStep` | Invokes Spec Kit commands via the integration CLI [workflows/README.md:83-94](). |
| `prompt` | `PromptStep` | Sends arbitrary prompts to an AI integration [workflows/README.md:96-105](). |
| `shell` | `ShellStep` | Executes local shell commands via `subprocess.run` [src/specify_cli/workflows/steps/shell/__init__.py:15-27](). |
| `init` | `InitStep` | Bootstraps a project (equivalent to `specify init`) [workflows/README.md:135-151](). |
| `gate` | `GateStep` | Pauses for human approval; sets status to `PAUSED` when non-interactive [src/specify_cli/workflows/steps/gate/__init__.py:20-31](). |
| `if` | `IfThenStep` | Conditional branching based on expressions [workflows/README.md:165-181](). |
| `switch` | `SwitchStep` | Multi-way branching [workflows/README.md:183-203](). |
| `while` | `WhileStep` | Standard loop while condition is truthy [workflows/README.md:205-217](). |
| `do-while` | `DoWhileStep` | Executes at least once, then loops [workflows/README.md:219-231](). |
| `fan-out` | `FanOutStep` | Sequential expansion over a collection [workflows/README.md:233-245](). |
| `fan-in` | `FanInStep` | Aggregates results from fan-out steps [workflows/README.md:247-254](). |

### Custom Step Loading
The `load_custom_steps` function scans `.specify/workflows/steps/` for installed step packages [src/specify_cli/workflows/__init__.py:83-98](). Each valid package must contain `step.yml` and `__init__.py` [src/specify_cli/workflows/__init__.py:122-127](). Custom steps are treated as proper packages to allow relative imports [src/specify_cli/workflows/__init__.py:153-164](). Implementations must be thread-safe as a concurrent `fan-out` may invoke `execute` on the same instance from several threads [src/specify_cli/workflows/base.py:107-112]().

**Sources:** [src/specify_cli/workflows/base.py:101-146](), [workflows/README.md:79-254](), [src/specify_cli/workflows/steps/shell/__init__.py:15-108](), [src/specify_cli/workflows/steps/gate/__init__.py:20-101](), [src/specify_cli/workflows/__init__.py:83-185]()

---

## RunState Persistence and Catalog System

The workflow system ensures that runs can be resumed after a failure or a manual pause (e.g., at a `gate` step) by persisting state after each step [workflows/README.md:5-7]().

### Workflow Registry and Catalog
The `WorkflowRegistry` manages the metadata of installed workflows in `.specify/workflows/workflow-registry.json` [src/specify_cli/workflows/catalog.py:62-75](). The catalog system supports a multi-catalog stack (env var → project → user → built-in) and uses SHA256-hashed caching with a 1-hour TTL [src/specify_cli/workflows/catalog.py:1-9]().

### State File Locations
* **Registry:** `workflow-registry.json` tracks metadata for all installed workflows [src/specify_cli/workflows/catalog.py:69]().
* **Run Data:** Persistent run state is stored in `.specify/workflows/runs/<run_id>/` [docs/reference/workflows.md:57]().
* **Standalone Mode:** If run outside a project, state is stored in the current directory's `.specify/workflows/runs/<run_id>/` [docs/reference/workflows.md:57]().

### Lifecycle States
A workflow run transitions through several statuses defined in `RunStatus` [src/specify_cli/workflows/base.py:28-36]():
1. `CREATED`: Initialized but not yet started.
2. `RUNNING`: Currently executing steps.
3. `PAUSED`: Waiting for user input or approval (via `GateStep`).
4. `COMPLETED`: All steps finished successfully.
5. `FAILED`: A step returned an error or an exception occurred.
6. `ABORTED`: Run terminated by user or logic.

**Diagram: State Transition Logic**
```mermaid
stateDiagram-v2
    [*] --> CREATED
    CREATED --> RUNNING: "WorkflowEngine starts"
    RUNNING --> COMPLETED: "All steps finish"
    RUNNING --> PAUSED: "GateStep (Non-TTY)"
    RUNNING --> FAILED: "StepResult.status == FAILED"
    RUNNING --> ABORTED: "on_reject: abort"
    PAUSED --> RUNNING: "specify workflow resume"
    FAILED --> RUNNING: "specify workflow resume"
```
**Sources:** [src/specify_cli/workflows/base.py:17-37](), [docs/reference/workflows.md:57-88](), [src/specify_cli/workflows/_commands.py:137-166](), [src/specify_cli/workflows/catalog.py:62-138]()

---

## Expression Evaluator

The workflow engine uses a sandboxed expression evaluator in `src/specify_cli/workflows/expressions.py` supporting Jinja2-like `{{ ... }}` syntax [src/specify_cli/workflows/expressions.py:1-6](). It performs dot-path resolution for variables like `steps.specify.output.file` and supports list indexing [src/specify_cli/workflows/expressions.py:137-163]().

### Context Namespace
The evaluator builds a namespace from `StepContext` [src/specify_cli/workflows/expressions.py:166-186]():
* `inputs`: Values provided by the user [src/specify_cli/workflows/expressions.py:170]().
* `steps`: Results from previously executed steps [src/specify_cli/workflows/expressions.py:172]().
* `item`: The current object in a `fan-out` iteration [src/specify_cli/workflows/expressions.py:174]().
* `fan_in`: Aggregated data available during a `fan-in` step [src/specify_cli/workflows/expressions.py:176]().
* `context.run_id`: Engine-managed runtime metadata [src/specify_cli/workflows/expressions.py:184-185]().

### Built-in Filters
The evaluator supports several custom filters [src/specify_cli/workflows/expressions.py:15-25]():
* `default(val)`: Returns fallback if value is empty [src/specify_cli/workflows/expressions.py:30-34]().
* `join(sep)`: Joins a list into a string [src/specify_cli/workflows/expressions.py:37-53]().
* `map(attr)`: Extracts an attribute from a list of dicts, supporting dot notation [src/specify_cli/workflows/expressions.py:56-87]().
* `contains(sub)`: Checks for substring or membership [src/specify_cli/workflows/expressions.py:90-112]().
* `from_json`: Parses a JSON string into a typed value [src/specify_cli/workflows/expressions.py:115-129]().

**Sources:** [src/specify_cli/workflows/expressions.py:1-186](), [src/specify_cli/workflows/base.py:40-83]()

---

## Workflow Overlays

Workflow overlays allow projects to extend or override installed workflows without modifying the original `workflow.yml` [docs/reference/workflows.md:118-123]().

### Overlay Architecture
Overlays are YAML files stored in `.specify/workflows/overlays/<id>/*.yml` [docs/reference/workflows.md:132](). The system uses a priority-based merging strategy where lower priority numbers are applied first [docs/reference/workflows.md:126-127]().

**Diagram: Overlay Application Logic**
```mermaid
flowchart LR
    subgraph "Storage"["Overlay Storage"]
        Files[".specify/workflows/overlays/<id>/*.yml"]
    end

    subgraph "Processing"["Overlay Processor"]
        Composer["OverlayComposer [composer.py]"]
        Merge["merge_overlays() [merge.py]"]
        Schema["OverlaySchema [schema.py]"]
    end

    subgraph "Result"["Merged Workflow"]
        FinalDef["Validated WorkflowDefinition"]
    end

    Files --> Composer
    Composer --> Schema
    Schema --> Merge
    Merge --> FinalDef
```

| Operation | Requirement |
|-----------|-------------|
| `insert_after` | Anchor step ID + new step mapping [src/specify_cli/workflows/overlays/schema.py:144-148](). |
| `replace` | Anchor step ID + replacement step mapping [src/specify_cli/workflows/overlays/schema.py:150-157](). |
| `remove` | Anchor step ID only [src/specify_cli/workflows/overlays/schema.py:102-105](). |

**Sources:** [docs/reference/workflows.md:118-170](), [src/specify_cli/workflows/overlays/schema.py:1-181](), [src/specify_cli/workflows/overlays/composer.py:1-20](), [src/specify_cli/workflows/overlays/merge.py:1-15]()

---

# Page: Creating and Publishing Workflows

# Creating and Publishing Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/workflows.md](docs/reference/workflows.md)
- [src/specify_cli/bundler/services/references.py](src/specify_cli/bundler/services/references.py)
- [src/specify_cli/workflows/__init__.py](src/specify_cli/workflows/__init__.py)
- [src/specify_cli/workflows/_commands.py](src/specify_cli/workflows/_commands.py)
- [src/specify_cli/workflows/base.py](src/specify_cli/workflows/base.py)
- [src/specify_cli/workflows/catalog.py](src/specify_cli/workflows/catalog.py)
- [src/specify_cli/workflows/engine.py](src/specify_cli/workflows/engine.py)
- [src/specify_cli/workflows/steps/gate/__init__.py](src/specify_cli/workflows/steps/gate/__init__.py)
- [src/specify_cli/workflows/steps/shell/__init__.py](src/specify_cli/workflows/steps/shell/__init__.py)
- [tests/test_workflow_run_without_project.py](tests/test_workflow_run_without_project.py)
- [tests/test_workflows.py](tests/test_workflows.py)
- [tests/unit/test_bundler_references.py](tests/unit/test_bundler_references.py)
- [workflows/ARCHITECTURE.md](workflows/ARCHITECTURE.md)
- [workflows/PUBLISHING.md](workflows/PUBLISHING.md)
- [workflows/README.md](workflows/README.md)
- [workflows/catalog.community.json](workflows/catalog.community.json)
- [workflows/speckit/workflow.yml](workflows/speckit/workflow.yml)
- [workflows/step-catalog.community.json](workflows/step-catalog.community.json)
- [workflows/step-catalog.json](workflows/step-catalog.json)

</details>



This guide provides technical details for authoring `workflow.yml` definitions, testing them locally using the `specify` CLI, and submitting them to the Spec Kit community catalog. Workflows are multi-step, resumable automation pipelines that orchestrate Spec-Driven Development (SDD) cycles [workflows/README.md:1-3]().

## Workflow Definition Schema

Workflows are defined in YAML files using a structured schema that includes metadata, requirement checks, input definitions, and a sequence of execution steps. The `WorkflowDefinition` class in `src/specify_cli/workflows/engine.py` handles the parsing and validation of these files [src/specify_cli/workflows/engine.py:37-40]().

### Metadata and Requirements
The header of a `workflow.yml` defines the identity and compatibility of the workflow.

| Field | Type | Description |
| :--- | :--- | :--- |
| `schema_version` | String | Version of the workflow schema (currently "1.0") [src/specify_cli/workflows/engine.py:61]() |
| `workflow.id` | String | Unique lowercase-hyphenated identifier [src/specify_cli/workflows/engine.py:56]() |
| `workflow.version` | String | Semantic version (X.Y.Z) [src/specify_cli/workflows/engine.py:58]() |
| `requires.speckit_version` | String | Version constraint for the CLI [src/specify_cli/workflows/engine.py:129]() |
| `requires.integrations` | Object | Required AI agents (e.g., `any: ["claude", "gemini"]`) [src/specify_cli/workflows/engine.py:129]() |

### Input Types and Coercion
Inputs are defined in the `inputs` block. The engine validates these inputs before execution to ensure they match the declared types.

*   **`string`**: Standard text [workflows/PUBLISHING.md:66]().
*   **`number`**: Numeric values [workflows/PUBLISHING.md:95]().
*   **`boolean`**: Truthy/Falsy values [workflows/PUBLISHING.md:95]().
*   **`enum`**: Restricts input to a specific list of values [workflows/PUBLISHING.md:72]().

Sources: [src/specify_cli/workflows/engine.py:37-130](), [workflows/PUBLISHING.md:43-85](), [workflows/PUBLISHING.md:95-95]()

## Data Flow and Expressions

Workflows use a sandboxed expression engine to pass data between steps. This engine supports a subset of Jinja2 syntax for dynamic values.

### The Expression Evaluator
The `evaluate_expression` function in `src/specify_cli/workflows/expressions.py` processes strings wrapped in `{{ }}` [src/specify_cli/workflows/expressions.py:134-137](). It builds a namespace from the `StepContext` [src/specify_cli/workflows/base.py:40](), which includes:
*   `inputs`: Values provided at runtime [src/specify_cli/workflows/expressions.py:170]().
*   `steps`: Results from previously executed steps [src/specify_cli/workflows/expressions.py:172]().
*   `item`: The current element in a `fan-out` loop [src/specify_cli/workflows/expressions.py:174]().
*   `context.run_id`: The unique identifier for the current execution [src/specify_cli/workflows/expressions.py:184]().

### Data Flow Architecture
The following diagram illustrates how data flows from the CLI into the `WorkflowEngine` and between individual steps via the `StepContext`.

**Workflow Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User provides CLI args"] -- "--input spec='auth'" --> CLI["specify workflow run"]
    end

    subgraph "Code Entity Space"
        CLI -- "Args Dictionary" --> Engine["WorkflowEngine (src/specify_cli/workflows/engine.py)"]
        Engine -- "Initialize" --> SC["StepContext (src/specify_cli/workflows/base.py)"]
        SC -- "evaluate_expression" --> EE["evaluate_expression (src/specify_cli/workflows/expressions.py)"]
        
        Step1["Step 1: CommandStep"] -- "StepResult.output" --> SC
        SC -- "Jinja Interpolation" --> Step2["ShellStep (src/specify_cli/workflows/steps/shell/__init__.py)"]
    end

    subgraph "Persistence Space"
        Engine -- "JSON Serialization" --> JSON[".specify/workflows/runs/run_id/state.json"]
    end
```

### Shell Step Implementation
The `ShellStep` class executes local shell commands using `subprocess.run(shell=True)` [src/specify_cli/workflows/steps/shell/__init__.py:56](). It captures `exit_code`, `stdout`, and `stderr` [src/specify_cli/workflows/steps/shell/__init__.py:65-69](). If `output_format: json` is specified, it parses `stdout` into `output.data` [src/specify_cli/workflows/steps/shell/__init__.py:76-82]().

Sources: [src/specify_cli/workflows/expressions.py:1-200](), [src/specify_cli/workflows/steps/shell/__init__.py:15-108](), [src/specify_cli/workflows/base.py:39-82]()

## Local Development and Testing

Workflows can be tested locally even without a fully initialized project by running them directly from a YAML file [docs/reference/workflows.md:57](). In this mode, state is stored in the current directory's `.specify/workflows/runs/` folder [docs/reference/workflows.md:57]().

1.  **Validation**: Use `specify workflow info ./workflow.yml` to check the schema and step IDs [workflows/PUBLISHING.md:105]().
2.  **Execution**: Run the workflow with required inputs:
    ```bash
    specify workflow run ./workflow.yml --input spec="Build auth system"
    ```
    [workflows/README.md:38]()
3.  **State Inspection**: Check the status of the run using `specify workflow status` [workflows/README.md:44]().
4.  **Resuming**: If the workflow hits a `gate` step (pause for review) or fails, resume it with:
    ```bash
    specify workflow resume <run_id>
    ```
    [docs/reference/workflows.md:62]()

### Gate Steps and Human Review
The `GateStep` class implements human-in-the-loop checkpoints. It prompts the user for a choice in interactive terminals or pauses the workflow if stdin is not a TTY [src/specify_cli/workflows/steps/gate/__init__.py:20-31](). Resuming a gate step can be done non-interactively if a `verdict_input` is defined in the step configuration [src/specify_cli/workflows/steps/gate/__init__.py:30-31]().

Sources: [docs/reference/workflows.md:1-88](), [workflows/README.md:28-54](), [src/specify_cli/workflows/steps/gate/__init__.py:20-160](), [tests/test_workflow_run_without_project.py:12-50]()

## Publishing to the Catalog

Spec Kit uses a dual-catalog system: `catalog.json` for official workflows and `catalog.community.json` for community-contributed workflows [workflows/PUBLISHING.md:142-147]().

### Submission Process

**Community Catalog Submission Workflow**
```mermaid
graph TD
    subgraph "Development Phase"
        A["Author workflow.yml"] --> B["Test with 'specify workflow run'"]
    end

    subgraph "Code Entity Space"
        B --> C["GitHub Repository (LICENSE, README.md)"]
        C -- "git tag v1.0.0" --> D["GitHub Release"]
        D -- "Raw YAML URL" --> E["WorkflowCatalogEntry (src/specify_cli/workflows/catalog.py)"]
    end

    subgraph "Submission Phase"
        E -- "Add to catalog.community.json" --> F["Pull Request to github/spec-kit"]
    end
```

### Catalog Entry Requirements
Workflows are tracked via the `WorkflowRegistry` located at `.specify/workflows/workflow-registry.json` [src/specify_cli/workflows/catalog.py:62-75](). A valid submission to `catalog.community.json` must include:
*   **Unique ID**: A lowercase-hyphenated ID [workflows/PUBLISHING.md:169]().
*   **Semantic Versioning**: Following X.Y.Z format [workflows/PUBLISHING.md:173]().
*   **HTTPS URL**: Direct link to the raw YAML file [workflows/PUBLISHING.md:174]().
*   **Sorting**: Entries must be sorted alphabetically by workflow ID [workflows/PUBLISHING.md:160]().

### Verification Checklist
Maintainers review submissions for:
1.  **Definition Validation**: Valid `workflow.yml` passing `specify workflow info` [workflows/PUBLISHING.md:233]().
2.  **Step Correctness**: All step types used correctly with unique IDs [workflows/PUBLISHING.md:234]().
3.  **Security**: No malicious shell commands in `shell` steps [workflows/PUBLISHING.md:236]().
4.  **Documentation**: Presence of a README.md and LICENSE [workflows/PUBLISHING.md:237]().

Sources: [workflows/PUBLISHING.md:138-239](), [src/specify_cli/workflows/catalog.py:46-138](), [src/specify_cli/workflows/_commands.py:79-116]()

---

# Page: Scripts Reference

# Scripts Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bash/common.sh](scripts/bash/common.sh)
- [scripts/bash/create-new-feature.sh](scripts/bash/create-new-feature.sh)
- [scripts/powershell/common.ps1](scripts/powershell/common.ps1)
- [scripts/powershell/create-new-feature.ps1](scripts/powershell/create-new-feature.ps1)
- [scripts/python/check_prerequisites.py](scripts/python/check_prerequisites.py)
- [scripts/python/common.py](scripts/python/common.py)
- [scripts/python/create_new_feature.py](scripts/python/create_new_feature.py)
- [scripts/python/setup_plan.py](scripts/python/setup_plan.py)
- [scripts/python/setup_tasks.py](scripts/python/setup_tasks.py)
- [tests/parity_helpers.py](tests/parity_helpers.py)
- [tests/test_check_prerequisites_python_parity.py](tests/test_check_prerequisites_python_parity.py)
- [tests/test_create_new_feature_python_parity.py](tests/test_create_new_feature_python_parity.py)
- [tests/test_init_dir.py](tests/test_init_dir.py)
- [tests/test_setup_tasks_python_parity.py](tests/test_setup_tasks_python_parity.py)
- [tests/test_timestamp_branches.py](tests/test_timestamp_branches.py)

</details>



The `.specify/scripts/` directory contains shell and Python scripts that automate core workflow operations in Spec-Driven Development (SDD). These scripts handle feature creation, agent context management, prerequisite validation, and other operations invoked by slash commands and the `specify` CLI.

For detailed documentation of individual CLI commands, see [specify CLI Reference](#4). For information about slash commands that invoke these scripts, see [Slash Commands Reference](#5).

---

## Overview

Scripts provide the automation layer between AI agents and the project file system. They are organized into three parallel implementations to ensure compatibility across diverse environments:

| Directory | Runtime | Purpose |
|-----------|---------|---------|
| `scripts/bash/` | Bash | Unix/Linux/macOS execution [scripts/bash/common.sh:1-2]() |
| `scripts/powershell/` | PowerShell | Windows execution [scripts/powershell/common.ps1:1-2]() |
| `scripts/python/` | Python 3 | Cross-platform execution with high parity [scripts/python/common.py:1-10]() |

Each implementation mirrors the functionality of the others, ensuring consistent behavior across platforms. Scripts are invoked by:

1. **Slash commands**: e.g., `/speckit.specify` calls `create-new-feature.sh` [scripts/bash/create-new-feature.sh:1-71]().
2. **CLI commands**: e.g., `specify init` copies scripts to the project.
3. **Direct execution**: developers or agents can run scripts manually for automation or debugging [scripts/bash/check-prerequisites.sh:44-68]().

**Sources:** [scripts/bash/create-new-feature.sh:1-84](), [scripts/powershell/create-new-feature.ps1:1-42](), [scripts/python/create_new_feature.py:1-10](), [scripts/bash/check-prerequisites.sh:1-20]()

---

## Script Architecture

### Directory Structure

```mermaid
graph TB
    subgraph "Project_Root"
        SpecifyDir[".specify/"]
    end
    
    subgraph "Scripts_Directory"
        ScriptsDir[".specify/scripts/"]
        BashDir["bash/"]
        PSDir["powershell/"]
        PyDir["python/"]
    end
    
    subgraph "Bash_Scripts"
        CreateBash["create-new-feature.sh"]
        CheckBash["check-prerequisites.sh"]
        CommonBash["common.sh"]
    end
    
    subgraph "PowerShell_Scripts"
        CreatePS["create-new-feature.ps1"]
        CheckPS["check-prerequisites.ps1"]
        CommonPS["common.ps1"]
    end

    subgraph "Python_Scripts"
        CreatePy["create_new_feature.py"]
        CheckPy["check_prerequisites.py"]
        CommonPy["common.py"]
    end
    
    SpecifyDir --> ScriptsDir
    ScriptsDir --> BashDir
    ScriptsDir --> PSDir
    ScriptsDir --> PyDir
    
    BashDir --> CreateBash
    BashDir --> CheckBash
    BashDir --> CommonBash
    
    PSDir --> CreatePS
    PSDir --> CheckPS
    PSDir --> CommonPS

    PyDir --> CreatePy
    PyDir --> CheckPy
    PyDir --> CommonPy
    
    CreateBash -.mirrors.-> CreatePS
    CreatePS -.mirrors.-> CreatePy
```

**Cross-Platform Mirroring**: The codebase maintains strict parity between the three runtimes. The Python implementation serves as a robust cross-platform fallback, particularly for complex logic like JSON parsing on Windows where `jq` might be missing [scripts/bash/common.sh:107-118]().

**Sources:** [scripts/bash/common.sh:1-154](), [scripts/powershell/common.ps1:1-165](), [scripts/python/common.py:1-135](), [tests/test_check_prerequisites_python_parity.py:1-23]()

---

## Script Execution Flow

### Command Integration

The following diagram bridges the **Natural Language Space** (Slash Commands) to the **Code Entity Space** (Shell/Python entities).

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant SlashCmd as "Slash Command (/speckit.specify)"
    participant Script as "create_new_feature.py"
    participant Common as "common.py"
    participant FS as "File System"
    
    Agent->>SlashCmd: Execute command with arguments
    SlashCmd->>Script: Invoke main() with argv
    
    Note over Script,Common: Initialization
    Script->>Common: get_feature_paths()
    Common->>Common: get_repo_root()
    Common-->>Script: FeaturePaths object
    
    Note over Script,FS: Core Logic
    Script->>Common: resolve_template_content("spec-template")
    Common-->>Script: Template string
    
    Script->>FS: Create branch (via git)
    Script->>FS: Create specs/NNN-short-name/
    Script->>FS: Write spec.md
    
    Script-->>SlashCmd: JSON result {BRANCH_NAME, FEATURE_DIR}
    SlashCmd-->>Agent: Output for next step
```

**Sources:** [scripts/python/create_new_feature.py:1-50](), [scripts/python/common.py:136-183](), [scripts/bash/create-new-feature.sh:123-133](), [scripts/bash/common.sh:56-73]()

---

## Available Scripts

### Feature Creation: `create-new-feature`

Generates a new feature branch and specification directory.

**Key Responsibilities:**
- **Branch Numbering**: Auto-increments based on existing `specs/` directories using `get_highest_from_specs` [scripts/bash/create-new-feature.sh:112-134]().
- **Naming**: Generates clean branch names with stop-word filtering via `generate_branch_name` [scripts/bash/create-new-feature.sh:197-230]().
- **Context Support**: Supports sequential numbering (e.g., `001-`), custom short names, and timestamp-based prefixes (`YYYYMMDD-HHMMSS-`) [scripts/bash/create-new-feature.sh:56-68]().

**Invocation:**
```bash
./create-new-feature.sh [--json] [--short-name NAME] [--number N] [--timestamp] "Feature description"
```

For details, see [create-new-feature](#11.1).

**Sources:** [scripts/bash/create-new-feature.sh:60-75](), [scripts/powershell/create-new-feature.ps1:20-36](), [scripts/python/create_new_feature.py:30-40]()

---

### Prerequisite Validation: `check-prerequisites`

Validates environment and extracts feature context for workflow commands.

**Key Responsibilities:**
- **Feature Detection**: Resolves the current feature directory by branch prefix or `feature.json` via `get_feature_paths` [scripts/python/common.py:136-167]().
- **Dependency Checking**: Verifies existence of `plan.md` or `spec.md` for specific SDD phases [scripts/python/check_prerequisites.py:202-225]().
- **Document Discovery**: Lists available documentation files like `research.md`, `data-model.md`, or `contracts/` [scripts/python/check_prerequisites.py:122-134]().

**Invocation:**
```bash
python3 check_prerequisites.py [--json] [--require-tasks] [--paths-only]
```

For details, see [check-prerequisites](#11.2).

**Sources:** [scripts/python/check_prerequisites.py:34-56](), [scripts/bash/check-prerequisites.sh:44-68]()

---

### Agent Context Management: `update-agent-context`

Synchronizes AI agent context files (e.g., `CLAUDE.md`, `GEMINI.md`) with project metadata. This script parses `plan.md` to extract the active technology stack and updates agent instructions accordingly.

For details, see [update-agent-context](#11.3).

---

## Common Utilities Pattern

### Shared Logic and Parity

The scripts rely on `common.sh`, `common.ps1`, or `common.py` for standardized project resolution.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        ProjectRoot["Project Root"]
        FeatureCtx["Active Feature"]
        Templates["Templates"]
    end

    subgraph "Code Entities (common.py / common.sh)"
        FindRoot["find_specify_root()"]
        GetPaths["get_feature_paths()"]
        ResTemp["resolve_template_content()"]
        Persist["persist_feature_json()"]
    end
    
    ProjectRoot --> FindRoot
    FeatureCtx --> GetPaths
    Templates --> ResTemp
    GetPaths --> Persist
```

**Key Utilities:**

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_repo_root()` | Find project root, prioritizing `.specify` over `.git` | Absolute path [scripts/python/common.py:60-75]() |
| `get_feature_paths()` | Resolve `REPO_ROOT`, `FEATURE_DIR`, and document paths | `FeaturePaths` object / Env vars [scripts/python/common.py:136-183]() |
| `resolve_template()` | Find template in override stack (overrides → presets → core) | Template file path [scripts/python/common.py:230-250]() |
| `persist_feature_json()`| Store the active feature path in `.specify/feature.json` | None (Side effect) [scripts/python/common.py:98-119]() |

For details, see [Common Utilities](#11.4).

**Sources:** [scripts/python/common.py:1-183](), [scripts/bash/common.sh:1-154](), [scripts/powershell/common.ps1:1-155]()

---

## Next Steps

For detailed documentation of each script runtime and utility:

- **[create-new-feature](#11.1)** — Document the feature creation script: branch numbering, short name generation, spec.md initialization, and cross-platform implementation.
- **[check-prerequisites](#11.2)** — Document the prerequisites script that parses `FEATURE_DIR` and `AVAILABLE_DOCS` for commands like tasks.
- **[update-agent-context](#11.3)** — Document the agent context update scripts: `plan.md` parsing and agent file updates.
- **[Common Utilities](#11.4)** — Document helper functions like `get_feature_paths`, `resolve_template`, and shared utilities across Bash, PowerShell, and Python.

---

# Page: create-new-feature

# create-new-feature

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bash/common.sh](scripts/bash/common.sh)
- [scripts/bash/create-new-feature.sh](scripts/bash/create-new-feature.sh)
- [scripts/powershell/common.ps1](scripts/powershell/common.ps1)
- [scripts/powershell/create-new-feature.ps1](scripts/powershell/create-new-feature.ps1)
- [scripts/python/check_prerequisites.py](scripts/python/check_prerequisites.py)
- [scripts/python/common.py](scripts/python/common.py)
- [scripts/python/create_new_feature.py](scripts/python/create_new_feature.py)
- [scripts/python/setup_plan.py](scripts/python/setup_plan.py)
- [scripts/python/setup_tasks.py](scripts/python/setup_tasks.py)
- [tests/parity_helpers.py](tests/parity_helpers.py)
- [tests/test_check_prerequisites_python_parity.py](tests/test_check_prerequisites_python_parity.py)
- [tests/test_create_new_feature_python_parity.py](tests/test_create_new_feature_python_parity.py)
- [tests/test_init_dir.py](tests/test_init_dir.py)
- [tests/test_setup_tasks_python_parity.py](tests/test_setup_tasks_python_parity.py)
- [tests/test_timestamp_branches.py](tests/test_timestamp_branches.py)

</details>



## Purpose and Scope

This document describes the `create-new-feature` script, which implements the first step of the Spec-Driven Development (SDD) workflow by creating a feature branch and initializing the specification directory structure. The script is available in Bash ([scripts/bash/create-new-feature.sh:1-4]()), PowerShell ([scripts/powershell/create-new-feature.ps1:1-16]()), and Python ([scripts/python/create_new_feature.py:1-10]()) implementations that maintain functional parity.

The script automates the transition from a natural language feature description to a structured development environment, handling branch numbering (sequential or timestamp-based), short name generation, and template instantiation.

**Sources**: [scripts/bash/create-new-feature.sh:1-11](), [scripts/powershell/create-new-feature.ps1:1-15](), [scripts/python/create_new_feature.py:1-10]()

## Overview

The `create-new-feature` script performs four primary operations:

1.  **Auto-number detection**: Scans the `specs/` directory to find the next available feature number or generates a timestamp prefix.
2.  **Branch creation**: Creates a git branch with format `PREFIX-short-name` (if git is available).
3.  **Directory initialization**: Creates a corresponding directory under `specs/`.
4.  **Spec template instantiation**: Resolves and copies `spec-template.md` into the new directory as `spec.md`.

### Natural Language to Code Entity Mapping

The following diagram illustrates how user input is transformed into filesystem and version control entities by the script logic.

**Diagram: Feature Initialization Data Flow**
```mermaid
graph TD
    UserIn["User Description<br/>'Add user auth'"] --> Script["create-new-feature.sh/ps1/py"]
    
    subgraph "Input Processing"
        Script --> Clean["clean_branch_name() /<br/>ConvertTo-CleanBranchName /<br/>_clean_branch_name"]
        Script --> NumDetect["get_highest_from_specs() /<br/>Get-HighestNumberFromSpecs /<br/>_get_highest_from_specs"]
    end

    subgraph "Code Entities"
        Clean --> BName["BRANCH_NAME:<br/>001-user-auth"]
        NumDetect --> FNum["FEATURE_NUM:<br/>001"]
        BName --> GBranch["Git Branch:<br/>001-user-auth"]
        BName --> FDir["Directory:<br/>specs/001-user-auth/"]
        FDir --> SFile["File:<br/>spec.md"]
    end

    subgraph "Logic Implementation"
        NumDetect -.-> |"Scans"| SpecD["/specs/*"]
    end
```

**Sources**: [scripts/bash/create-new-feature.sh:148-151](), [scripts/powershell/create-new-feature.ps1:53-69](), [scripts/bash/create-new-feature.sh:112-134](), [scripts/powershell/create-new-feature.ps1:86-90]()

## Command Syntax

### Parameters and Options

| Option | Bash Flag | PowerShell Flag | Python Flag | Description |
| :--- | :--- | :--- | :--- | :--- |
| **JSON Mode** | `--json` | `-Json` | `--json` | Output results in JSON format for programmatic parsing. |
| **Dry Run** | `--dry-run` | `-DryRun` | `--dry-run` | Compute names and paths without making changes. |
| **Short Name** | `--short-name <name>` | `-ShortName <name>` | `--short-name <name>` | Provide a custom 2-4 word slug for the branch. |
| **Number** | `--number N` | `-Number N` | `--number N` | Manually specify branch number (overrides auto-detection). |
| **Timestamp** | `--timestamp` | `-Timestamp` | `--timestamp` | Use `YYYYMMDD-HHMMSS` prefix instead of sequential numbering. |
| **Allow Existing**| `--allow-existing-branch`| `-AllowExistingBranch`| `--allow-existing-branch`| Switch to branch if it exists instead of failing. |

**Sources**: [scripts/bash/create-new-feature.sh:14-82](), [scripts/powershell/create-new-feature.ps1:4-15](), [scripts/python/create_new_feature.py:10-25]()

## Execution Flow

The script follows a rigorous validation and initialization sequence to ensure project consistency. It utilizes `common` utility libraries for shared logic like repository root discovery and template resolution.

### High-Level Process Flow

```mermaid
flowchart TD
    Start["Script Entry"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> FindRoot["get_repo_root / Get-RepoRoot / get_repo_root<br/>(common.sh/ps1/py)"]
    
    FindRoot --> ResolveNum{"--timestamp<br/>enabled?"}
    ResolveNum -->|Yes| TS["Generate YYYYMMDD-HHMMSS"]
    ResolveNum -->|No| Seq["get_highest_from_specs / Get-HighestNumberFromSpecs / _get_highest_from_specs"]
    
    TS --> GenName["generate_branch_name / Get-BranchName / _generate_branch_name"]
    Seq --> GenName
    
    GenName --> GitOp{"HAS_GIT?"}
    GitOp -->|Yes| CreateBranch["git checkout -b BRANCH_NAME"]
    GitOp -->|No| WarnGit["Skip branch creation<br/>(Warn User)"]
    
    CreateBranch --> CreateDir["mkdir -p specs/BRANCH_NAME"]
    WarnGit --> CreateDir
    
    CreateDir --> ResolveTmpl["resolve_template / Resolve-Template / resolve_template"]
    ResolveTmpl --> CopySpec["Copy to spec.md"]
    
    CopySpec --> Output["Output Results<br/>(JSON or Text)"]
```

**Sources**: [scripts/bash/create-new-feature.sh:184-187](), [scripts/powershell/create-new-feature.ps1:110-113](), [scripts/python/common.py:60-75](), [scripts/bash/common.sh:56-73](), [scripts/powershell/common.ps1:79-96]()

## Branch Numbering Logic

The script supports two numbering strategies: **Sequential** (default) and **Timestamp**. 

### Sequential Numbering
The script calculates the next number by scanning the `specs/` directory for existing subdirectories that match the expected prefix pattern.

*   **Bash Implementation**: `get_highest_from_specs` iterates through directories in `specs/`, matching sequential prefixes (3 or more digits) while explicitly skipping timestamp-formatted directories [scripts/bash/create-new-feature.sh:112-134]().
*   **PowerShell Implementation**: `Get-HighestNumberFromSpecs` uses regex `^(\d{3,})-` to identify sequential folders and `[long]::TryParse` to track the maximum value [scripts/powershell/create-new-feature.ps1:53-69]().
*   **Safety Checks**: All implementations include `is_feature_number_in_range` or equivalent logic to prevent arithmetic overflow when comparing large numeric prefixes [scripts/bash/create-new-feature.sh:100-109]().

### Timestamp Numbering
When `--timestamp` is used, the script generates a prefix in `YYYYMMDD-HHMMSS` format [scripts/bash/create-new-feature.sh:68](), [scripts/powershell/create-new-feature.ps1:29](). This format is explicitly excluded from sequential numbering calculations to avoid collisions [scripts/bash/create-new-feature.sh:121](), [scripts/powershell/create-new-feature.ps1:60]().

**Sources**: [scripts/bash/create-new-feature.sh:112-134](), [scripts/powershell/create-new-feature.ps1:53-69](), [tests/test_timestamp_branches.py:1-15]()

## Short Name Generation

If a `--short-name` is not provided, the script applies intelligent word filtering to the feature description via `generate_branch_name` (Bash), `Get-BranchName` (PowerShell), or `_generate_branch_name` (Python).

### Intelligent Word Filtering
1.  **Stop Word Removal**: Filters out common articles and prepositions (e.g., "i", "a", "an", "the", "to", "for", "is", "do", "this") [scripts/bash/create-new-feature.sh:201-201](), [scripts/powershell/create-new-feature.ps1:127-133]().
2.  **Acronym Preservation**: Retains words that were originally uppercase in the description (like "UI" or "API") even if they are shorter than 3 characters [scripts/bash/create-new-feature.sh:220-223](), [scripts/powershell/create-new-feature.ps1:148-154]().
3.  **Clean Formatting**: Replaces non-alphanumeric characters with hyphens and trims leading/trailing dashes using `clean_branch_name` or `ConvertTo-CleanBranchName` [scripts/bash/create-new-feature.sh:148-151](), [scripts/powershell/create-new-feature.ps1:86-90]().

**Sources**: [scripts/bash/create-new-feature.sh:197-241](), [scripts/powershell/create-new-feature.ps1:123-168]()

## Repository and Feature State Management

The script relies on utility functions to maintain project awareness and persist state for subsequent workflow steps.

### Repository Root Resolution
The `get_repo_root` / `Get-RepoRoot` function ensures the script operates relative to the Spec Kit project root even in subdirectories by searching for the `.specify` directory [scripts/bash/common.sh:56-73](), [scripts/powershell/common.ps1:79-96]().

### Feature State Persistence
Upon successful creation, the script persists the `feature_directory` to `.specify/feature.json`. This allows subsequent commands (like `plan` or `tasks`) to identify the active feature context without requiring explicit path arguments [scripts/bash/common.sh:135-161](), [scripts/powershell/common.ps1:114-158](), [scripts/python/common.py:98-119]().

**Sources**: [scripts/bash/common.sh:56-73](), [scripts/powershell/common.ps1:79-96](), [scripts/python/common.py:82-91]()

## Validation and Constraints

### Branch Name Limits
The script enforces length limits on branch names (default 244 characters) to ensure compatibility with GitHub's ref length restriction. If the generated name is too long, the suffix is truncated via `fit_branch_name` or `Get-FittedBranchName` [scripts/bash/create-new-feature.sh:154-168](), [scripts/powershell/create-new-feature.ps1:92-108]().

### Git-Free Environments
The script detects the presence of git. If no git repository is detected, it skips branch creation but still initializes the `specs/` directory and `spec.md` file.

**Sources**: [scripts/bash/create-new-feature.sh:154-168](), [scripts/powershell/create-new-feature.ps1:92-108]()

## Cross-Platform Parity and Integration

The toolkit maintains three implementations to ensure compatibility across developer environments:
* **Bash**: Primary for Linux/macOS and Git Bash on Windows [scripts/bash/create-new-feature.sh:1-4]().
* **PowerShell**: Optimized for Windows-native environments, handling BOM-prefixed templates correctly [scripts/powershell/create-new-feature.ps1:1-16](), [tests/test_timestamp_branches.py:140-143]().
* **Python**: Provides a consistent runtime for AI agents and CI/CD pipelines, mirroring the shell logic exactly [scripts/python/create_new_feature.py:1-10]().

### Monorepo Support
The script supports `SPECIFY_INIT_DIR`, allowing it to target a specific project directory within a monorepo without changing the current working directory [scripts/bash/common.sh:38-52](), [scripts/powershell/common.ps1:39-75](), [scripts/python/common.py:31-57]().

**Sources**: [scripts/bash/common.sh:38-52](), [scripts/powershell/common.ps1:39-75](), [scripts/python/common.py:31-57](), [tests/test_init_dir.py:1-10]()

## Output Formats

### JSON Output
Required for AI agents and workflows to programmatically identify the created paths.
```json
{
  "BRANCH_NAME": "001-user-auth",
  "SPEC_FILE": "/path/to/specs/001-user-auth/spec.md",
  "FEATURE_NUM": "001",
  "FEATURE_DIR": "/path/to/specs/001-user-auth"
}
```
**Sources**: [scripts/bash/create-new-feature.sh:17-19](), [scripts/powershell/create-new-feature.ps1:5]()

### Text Output
Standard human-readable output including instructions for the user or agent regarding the next steps in the SDD cycle.

**Sources**: [scripts/bash/create-new-feature.sh:59-75](), [scripts/powershell/create-new-feature.ps1:20-37]()

---

# Page: check-prerequisites

# check-prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bash/check-prerequisites.sh](scripts/bash/check-prerequisites.sh)
- [scripts/bash/setup-tasks.sh](scripts/bash/setup-tasks.sh)
- [scripts/powershell/check-prerequisites.ps1](scripts/powershell/check-prerequisites.ps1)
- [scripts/powershell/setup-tasks.ps1](scripts/powershell/setup-tasks.ps1)
- [scripts/python/check_prerequisites.py](scripts/python/check_prerequisites.py)
- [scripts/python/common.py](scripts/python/common.py)
- [scripts/python/create_new_feature.py](scripts/python/create_new_feature.py)
- [scripts/python/setup_plan.py](scripts/python/setup_plan.py)
- [scripts/python/setup_tasks.py](scripts/python/setup_tasks.py)
- [tests/parity_helpers.py](tests/parity_helpers.py)
- [tests/test_check_prerequisites_python_parity.py](tests/test_check_prerequisites_python_parity.py)
- [tests/test_create_new_feature_python_parity.py](tests/test_create_new_feature_python_parity.py)
- [tests/test_setup_tasks.py](tests/test_setup_tasks.py)
- [tests/test_setup_tasks_python_parity.py](tests/test_setup_tasks_python_parity.py)

</details>



## Purpose and Scope

The `check-prerequisites` script is a unified utility used to identify the active feature directory and catalog available design documents. It is a critical component of the Spec-Driven Development (SDD) workflow, specifically serving as the discovery mechanism for commands like `/speckit.tasks` and `/speckit.implement`. 

The script ensures that the AI agent has complete visibility into the project's planning artifacts (like `spec.md`, `plan.md`, and `data-model.md`) before generating tasks or starting implementation. It supports text-based status reporting, JSON output for machine consumption, and dynamic template resolution for workflow steps.

**Sources:** [scripts/bash/check-prerequisites.sh:3-19](), [scripts/powershell/check-prerequisites.ps1:3-15](), [scripts/python/check_prerequisites.py:2-7]()

---

## Overview

The `check-prerequisites` script provides a single source of truth for:
1.  **Path Resolution**: Determining absolute paths for the repository root, current branch, and feature-specific directories.
2.  **Prerequisite Validation**: Verifying that mandatory files (like `plan.md`) exist before a workflow phase begins.
3.  **Document Discovery**: Scanning the feature directory for optional artifacts like research notes, data models, or API contracts.
4.  **Template Composition**: Resolving and returning the content of specified templates (e.g., `checklist-template`) through the template override stack.

**Sources:** [scripts/bash/check-prerequisites.sh:5-6](), [scripts/bash/check-prerequisites.sh:140-179](), [scripts/python/check_prerequisites.py:122-134]()

---

## Invocation and Parameters

### Command Syntax

The script is available in Bash, PowerShell, and Python to ensure compatibility across all AI agent environments.

**Bash:**
```bash
./.specify/scripts/bash/check-prerequisites.sh [OPTIONS]
```

**PowerShell:**
```powershell
.\.specify\scripts\powershell\check-prerequisites.ps1 [OPTIONS]
```

**Python:**
```bash
python3 ./.specify/scripts/python/check_prerequisites.py [OPTIONS]
```

### Parameters

| Parameter (Bash/Py) | Parameter (PS) | Description |
| :--- | :--- | :--- |
| `--json` | `-Json` | Output results in JSON format for AI agent parsing. |
| `--require-tasks` | `-RequireTasks` | Forces a check for `tasks.md`. Used during implementation. |
| `--include-tasks` | `-IncludeTasks` | Includes `tasks.md` in the `AVAILABLE_DOCS` list. |
| `--paths-only` | `-PathsOnly` | Skips validation and only outputs resolved path variables. |
| `--template NAME` | `-Template NAME` | Include composed template content in JSON output. |
| `--help`, `-h` | `-Help`, `-h` | Displays usage information and examples. |

**Sources:** [scripts/bash/check-prerequisites.sh:10-15](), [scripts/powershell/check-prerequisites.ps1:10-15](), [scripts/python/check_prerequisites.py:38-44]()

---

## Logic and Data Flow

### Feature Path Resolution
The script relies on `common` utility libraries to resolve paths. It uses `get_feature_paths` to populate the `FeaturePaths` data structure based on the current Git branch, environment variables (`SPECIFY_FEATURE_DIRECTORY`), or `feature.json`.

**Diagram: Natural Language to Code Entity Space (Path Resolution)**

```mermaid
graph TD
    User["User/Agent Context"] -- "Where is my feature?" --> Script["check_prerequisites.py"]
    Script -- "Call" --> GetPaths["get_feature_paths (common.py)"]
    
    subgraph "Code Entity Space: common.py"
        GetPaths -- "Detects" --> REPO_ROOT["repo_root"]
        GetPaths -- "Parses" --> CURRENT_BRANCH["current_branch"]
        GetPaths -- "Constructs" --> FEATURE_DIR["feature_dir"]
        GetPaths -- "Data Object" --> FP_OBJ["FeaturePaths (dataclass)"]
    end
    
    FEATURE_DIR -- "Points to" --> FS["specs/NNN-short-name/"]
    
    subgraph "File System Entities"
        FS --> SPEC["feature_spec (spec.md)"]
        FS --> PLAN["impl_plan (plan.md)"]
        FS --> TSK["tasks (tasks.md)"]
    end
```
**Sources:** [scripts/python/common.py:123-134](), [scripts/python/common.py:136-183](), [scripts/python/check_prerequisites.py:203-211]()

### Validation and Discovery Logic
The script performs sequential checks to build the `AVAILABLE_DOCS` list and validate environment readiness.

**Diagram: Execution Flow and Validation Logic**

```mermaid
flowchart TD
    Start["Invoke check-prerequisites"] --> Resolve["Resolve Paths (get_feature_paths)"]
    Resolve --> PathsOnly{"--paths-only?"}
    
    PathsOnly -- "Yes" --> OutputPaths["Output REPO_ROOT, BRANCH, etc."]
    PathsOnly -- "No" --> DirExists{"feature_dir exists?"}
    
    DirExists -- "No" --> SpecErr["Error: Run /speckit.specify"]
    DirExists -- "Yes" --> PlanExists{"plan.md exists?"}
    
    PlanExists -- "No" --> PlanErr["Error: Run /speckit.plan"]
    PlanExists -- "Yes" --> ReqTasks{"--require-tasks?"}
    
    ReqTasks -- "Yes" --> TasksExist{"tasks.md exists?"}
    TasksExist -- "No" --> TaskErr["Error: Run /speckit.tasks"]
    
    TasksExist -- "Yes" --> Scan["Scan for Optional Docs"]
    ReqTasks -- "No" --> Scan
    
    Scan --> DocList["Build AVAILABLE_DOCS:<br/>research.md<br/>data-model.md<br/>contracts/<br/>quickstart.md"]
    DocList --> TmplCheck{"--template requested?"}
    TmplCheck -- "Yes" --> ResTmpl["resolve_template_content"]
    TmplCheck -- "No" --> FinalOutput["Output JSON or Text"]
    ResTmpl --> FinalOutput
```
**Sources:** [scripts/bash/check-prerequisites.sh:133-179](), [scripts/powershell/check-prerequisites.ps1:94-142](), [scripts/python/check_prerequisites.py:217-258]()

---

## Output Formats

### JSON Mode (`--json`)
Used by AI agents to programmatically determine which files to read for context.

```json
{
  "FEATURE_DIR": "/path/to/project/specs/001-feature",
  "AVAILABLE_DOCS": ["research.md", "data-model.md", "contracts/"],
  "TEMPLATE_CONTENT": "# Checklist\n..."
}
```

**Sources:** [scripts/bash/check-prerequisites.sh:182-201](), [scripts/python/check_prerequisites.py:246-258]()

### Text Mode (Default)
Used for human-readable status checks. The Python and PowerShell versions handle Unicode encoding issues by falling back to ASCII markers `[OK]` and `[FAIL]` if the terminal does not support the `✓` glyph.

```text
FEATURE_DIR:/path/to/project/specs/001-feature
AVAILABLE_DOCS:
  ✓ research.md
  ✗ data-model.md
  ✓ contracts/
  ✗ quickstart.md
```

**Sources:** [scripts/python/check_prerequisites.py:161-177](), [scripts/powershell/check-prerequisites.ps1:155-169]()

---

## Implementation Details

### Required vs. Optional Documents
The script enforces a strict hierarchy:
1.  **Mandatory**: `FEATURE_DIR` and `plan.md` must exist for success. [scripts/python/check_prerequisites.py:217-227]()
2.  **Conditional Mandatory**: `tasks.md` is required only if `--require-tasks` is passed. [scripts/python/check_prerequisites.py:230-235]()
3.  **Optional**: The script checks for `research.md`, `data-model.md`, `quickstart.md`, and the `contracts/` directory (ensuring it contains files). [scripts/python/check_prerequisites.py:122-134]()

### Template Resolution Stack
When `--template` is provided, the script uses `resolve_template_content` from the common utility library. This function searches the 4-layer resolution stack:
1.  `.specify/templates/overrides/`
2.  Installed Presets
3.  Installed Extensions
4.  Core `.specify/templates/`

**Sources:** [scripts/python/common.py:230-264](), [scripts/bash/check-prerequisites.sh:172-179]()

---

## Integration with Task and Plan Setup
While `check-prerequisites` validates the environment, `setup-tasks.py` and `setup-plan.sh` are responsible for initializing their respective files. `setup-tasks` specifically uses `check-prerequisites` logic to ensure the `plan.md` and `spec.md` are present before resolving the `tasks-template`.

**Diagram: Natural Language to Code Entity Space (Task Setup & Prerequisites)**

```mermaid
graph TD
    subgraph "Validation: check_prerequisites.py"
        CHECK["check_prerequisites.py"] -- "Validates" --> FEATURE_DIR["feature_dir"]
        CHECK -- "Validates" --> IMPL_PLAN["impl_plan (plan.md)"]
    end

    subgraph "Initialization: setup_tasks.py"
        SETUP["setup_tasks.py"] -- "Calls" --> RESOLVE["resolve_template_content (common.py)"]
        RESOLVE -- "Finds" --> T_TMPL["tasks-template.md"]
        SETUP -- "Returns" --> TASKS_JSON["JSON with TEMPLATE_CONTENT"]
    end

    FEATURE_DIR -.-> SETUP
```

**Sources:** [scripts/python/setup_tasks.py:109-123](), [scripts/python/setup_tasks.py:128-148](), [scripts/powershell/setup-tasks.ps1:35-47]()

---

# Page: update-agent-context

# update-agent-context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/agent-context/README.md](extensions/agent-context/README.md)
- [extensions/agent-context/agent-context-config.yml](extensions/agent-context/agent-context-config.yml)
- [extensions/agent-context/commands/speckit.agent-context.update.md](extensions/agent-context/commands/speckit.agent-context.update.md)
- [extensions/agent-context/scripts/bash/update-agent-context.sh](extensions/agent-context/scripts/bash/update-agent-context.sh)
- [extensions/agent-context/scripts/powershell/update-agent-context.ps1](extensions/agent-context/scripts/powershell/update-agent-context.ps1)
- [extensions/agent-context/scripts/python/update_agent_context.py](extensions/agent-context/scripts/python/update_agent_context.py)
- [tests/extensions/test_extension_agent_context.py](tests/extensions/test_extension_agent_context.py)
- [tests/extensions/test_update_agent_context_feature_json.py](tests/extensions/test_update_agent_context_feature_json.py)
- [tests/extensions/test_update_agent_context_python_parity.py](tests/extensions/test_update_agent_context_python_parity.py)

</details>



## Purpose and Scope

This page documents the agent context update mechanism implemented in the `agent-context` extension. The primary scripts, `extensions/agent-context/scripts/bash/update-agent-context.sh` [extensions/agent-context/scripts/bash/update-agent-context.sh:1-15](), `extensions/agent-context/scripts/powershell/update-agent-context.ps1` [extensions/agent-context/scripts/powershell/update-agent-context.ps1:1-11](), and the Python port `extensions/agent-context/scripts/python/update_agent_context.py` [extensions/agent-context/scripts/python/update_agent_context.py:1-17](), are responsible for refreshing the managed "Spec Kit" section within AI agent instruction files (e.g., `CLAUDE.md`, `.github/copilot-instructions.md`, `AGENTS.md`, `GEMINI.md`).

The synchronization process ensures that AI agents have a direct reference to the active `plan.md` for the current feature, allowing them to stay aligned with the implementation strategy defined during the Spec-Driven Development (SDD) planning phase.

Sources: [extensions/agent-context/scripts/bash/update-agent-context.sh:1-15](), [extensions/agent-context/scripts/powershell/update-agent-context.ps1:1-11](), [extensions/agent-context/scripts/python/update_agent_context.py:1-17](), [extensions/agent-context/README.md:1-6]()

---

## Overview

The `agent-context` extension provides a non-intrusive way to keep AI coding assistants informed. It operates by inserting or updating a specific block of text delimited by configurable markers. The scripts support multiple context files simultaneously via the `context_files` configuration [extensions/agent-context/commands/speckit.agent-context.update.md:11-20]() and can "self-seed" the target file based on the active integration if no configuration is explicitly provided [extensions/agent-context/scripts/python/update_agent_context.py:70-85]().

**High-level execution flow:**

Title: "Agent Context Update Logic"
```mermaid
flowchart TD
    A["update-agent-context.sh/ps1/py"] --> B["Load agent-context-config.yml"]
    B --> C["Parse context_files list & markers"]
    C --> D{"plan_path provided?"}
    D -- "No" --> E1{"feature.json exists?"}
    E1 -- "Yes" --> E2["Read feature_directory"]
    E1 -- "No" --> E3["Fallback: mtime specs/*/plan.md"]
    D -- "Yes" --> F["Use provided path"]
    E2 --> G["Construct Managed Section"]
    E3 --> G
    F --> G
    G --> H["Iterate CONTEXT_FILES"]
    H --> I{"Markers found?"}
    I -- "Yes" --> J["Replace existing block"]
    I -- "No" --> K["Append block"]
    J --> L["Write file (UTF-8)"]
    K --> L
```

Sources: [extensions/agent-context/scripts/bash/update-agent-context.sh:62-119](), [extensions/agent-context/scripts/bash/update-agent-context.sh:120-166](), [extensions/agent-context/scripts/powershell/update-agent-context.ps1:170-212](), [extensions/agent-context/scripts/python/update_agent_context.py:141-173]()

---

## Usage

The update script can be invoked manually or automatically via extension hooks.

**Bash:**
```bash
.specify/extensions/agent-context/scripts/bash/update-agent-context.sh [plan_path]
```

**PowerShell:**
```powershell
.specify/extensions/agent-context/scripts/powershell/update-agent-context.ps1 [plan_path]
```

**Python:**
```bash
python3 .specify/extensions/agent-context/scripts/python/update_agent_context.py [plan_path]
```

If `plan_path` is omitted, the script first attempts to read `.specify/feature.json` to identify the active feature directory [extensions/agent-context/scripts/python/update_agent_context.py:144-164](). If that file is missing or the plan does not exist, it falls back to a heuristic that selects the most recently modified `plan.md` within the `specs/` directory tree [extensions/agent-context/scripts/python/update_agent_context.py:174-190]().

Sources: [extensions/agent-context/scripts/bash/update-agent-context.sh:11-15](), [extensions/agent-context/scripts/powershell/update-agent-context.ps1:11-15](), [extensions/agent-context/scripts/python/update_agent_context.py:141-190]()

---

## Configuration

The extension behavior is controlled by `.specify/extensions/agent-context/agent-context-config.yml`.

| Field | Purpose | Priority |
|---|---|---|
| `context_file` | Single project-relative path to the agent file | Lower |
| `context_files` | List of project-relative paths for multi-agent sync | Higher |
| `context_markers.start` | Opening delimiter for the managed section | Default: `<!-- SPECKIT START -->` |
| `context_markers.end` | Closing delimiter for the managed section | Default: `<!-- SPECKIT END -->` |

If `context_file` is empty, the script attempts to "self-seed" by looking up the active integration in `.specify/init-options.json` [extensions/agent-context/scripts/python/update_agent_context.py:75-82]() and mapping it to a default filename using `agent-context-defaults.json` [extensions/agent-context/scripts/python/update_agent_context.py:86-102]().

Sources: [extensions/agent-context/README.md:27-48](), [extensions/agent-context/scripts/bash/update-agent-context.sh:122-158](), [extensions/agent-context/scripts/python/update_agent_context.py:45-109]()

---

## Implementation Details

### Configuration Parsing
The scripts require **Python 3** and **PyYAML** to parse the YAML configuration. 
* **Bash**: Uses a Python heredoc to parse the YAML and emit JSON for the shell to process [extensions/agent-context/scripts/bash/update-agent-context.sh:69-166]().
* **PowerShell**: Attempts native `ConvertFrom-Yaml` first, then falls back to `ConvertFrom-Json`, and finally uses a Python subprocess if needed [extensions/agent-context/scripts/powershell/update-agent-context.ps1:181-212]().
* **Python**: Directly imports `yaml` (PyYAML) to parse the config file [extensions/agent-context/scripts/python/update_agent_context.py:220-225]().

### Cursor IDE Support (.mdc)
The PowerShell implementation includes a specific function `Add-MdcFrontmatter` [extensions/agent-context/scripts/powershell/update-agent-context.ps1:23-71]() to ensure that `.mdc` rule files (used by Cursor) carry the required YAML frontmatter with `alwaysApply: true`. This allows Spec Kit to manage Cursor-specific rules effectively.

Sources: [extensions/agent-context/scripts/powershell/update-agent-context.ps1:23-71]()

### Security Constraints
To prevent path traversal and ensure project isolation, the scripts validate every path in `context_files`:
1. **No Absolute Paths**: Rejects paths starting with `/` or drive letters [extensions/agent-context/scripts/python/update_agent_context.py:114-118]().
2. **No Backslashes**: Rejects `\` to ensure cross-platform consistency [extensions/agent-context/scripts/python/update_agent_context.py:119-123]().
3. **No Traversal**: Rejects `..` segments [extensions/agent-context/scripts/python/update_agent_context.py:124-128]().
4. **Sub-path Validation**: The PowerShell version uses `Test-IsSubPath` [extensions/agent-context/scripts/powershell/update-agent-context.ps1:149-167]() and the Python version uses `Path.relative_to` [extensions/agent-context/scripts/python/update_agent_context.py:131-137]() to ensure the resolved path is within the project root.

Sources: [extensions/agent-context/scripts/powershell/update-agent-context.ps1:149-167](), [extensions/agent-context/scripts/python/update_agent_context.py:112-138](), [extensions/agent-context/README.md:45-47]()

---

## Integration Mapping

The following diagram shows how the `agent-context` extension bridges the "Natural Language" intent of an agent integration to the specific file entities in the codebase.

Title: "Integration to Code Entity Mapping"
```mermaid
flowchart LR
    subgraph "Natural Language Space (Integrations)"
        I1["'claude'"]
        I2["'copilot'"]
        I3["'hermes'"]
    end

    subgraph "Code Entity Space (agent-context)"
        C["agent-context-config.yml"]
        D["agent-context-defaults.json"]
        S["update_agent_context.py"]
        
        F1["CLAUDE.md"]
        F2[".github/copilot-instructions.md"]
        F3[".hermes/instructions.md"]
    end

    I1 -- "Look up default" --> D
    I2 -- "Look up default" --> D
    I3 -- "Look up default" --> D
    
    D -- "Self-seed path" --> C
    C -- "context_files: [paths]" --> S
    S -- "Upsert Section" --> F1
    S -- "Upsert Section" --> F2
    S -- "Upsert Section" --> F3
```

Sources: [extensions/agent-context/README.md:1-45](), [extensions/agent-context/scripts/bash/update-agent-context.sh:141-158](), [extensions/agent-context/scripts/python/update_agent_context.py:70-109]()

---

## Data Flow Architecture

The update scripts act as a bridge between the SDD artifacts (plans) and the agent's operational context.

Title: "Plan to Agent Context Data Flow"
```mermaid
flowchart LR
    subgraph "Input Space (SDD Artifacts)"
        P["specs/*/plan.md"]
        FJ[".specify/feature.json"]
        CFG["agent-context-config.yml"]
    end

    subgraph "Processing Space (Python/Shell)"
        PY["_collect_context_files"]
        DET["_resolve_plan_path"]
        UPS["Upsert Logic (Regex/Replace)"]
    end

    subgraph "Output Space (Agent Context)"
        TARGET["context_files (e.g. CLAUDE.md)"]
    end

    FJ -- "feature_directory" --> DET
    P -- "mtime fallback" --> DET
    DET -- "PLAN_PATH" --> UPS
    CFG -- "markers" --> PY
    PY -- "MARKER_START/END" --> UPS
    UPS -- "Write UTF-8" --> TARGET
```

Sources: [extensions/agent-context/scripts/bash/update-agent-context.sh:69-166](), [extensions/agent-context/scripts/python/update_agent_context.py:45-109](), [extensions/agent-context/scripts/python/update_agent_context.py:141-190](), [extensions/agent-context/scripts/bash/update-agent-context.sh:203-245]()

---

## Extension Hooks

The `agent-context` extension is integrated into the Spec Kit workflow via hooks defined in `extension.yml`. This ensures the agent context is automatically refreshed whenever a specification or plan is updated.

| Hook | Command Triggered | Description |
|---|---|---|
| `after_specify` | `speckit.agent-context.update` | Refreshes context after `specify` command completes |
| `after_plan` | `speckit.agent-context.update` | Refreshes context after `plan` command completes |

Sources: [extensions/agent-context/extension.yml:1-30](), [extensions/agent-context/README.md:14-15]()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bash/common.sh](scripts/bash/common.sh)
- [scripts/bash/create-new-feature.sh](scripts/bash/create-new-feature.sh)
- [scripts/bash/setup-plan.sh](scripts/bash/setup-plan.sh)
- [scripts/powershell/common.ps1](scripts/powershell/common.ps1)
- [scripts/powershell/create-new-feature.ps1](scripts/powershell/create-new-feature.ps1)
- [scripts/powershell/setup-plan.ps1](scripts/powershell/setup-plan.ps1)
- [scripts/python/check_prerequisites.py](scripts/python/check_prerequisites.py)
- [scripts/python/common.py](scripts/python/common.py)
- [scripts/python/create_new_feature.py](scripts/python/create_new_feature.py)
- [scripts/python/setup_plan.py](scripts/python/setup_plan.py)
- [scripts/python/setup_tasks.py](scripts/python/setup_tasks.py)
- [tests/parity_helpers.py](tests/parity_helpers.py)
- [tests/test_check_prerequisites_paths_only.py](tests/test_check_prerequisites_paths_only.py)
- [tests/test_check_prerequisites_python_parity.py](tests/test_check_prerequisites_python_parity.py)
- [tests/test_create_new_feature_python_parity.py](tests/test_create_new_feature_python_parity.py)
- [tests/test_init_dir.py](tests/test_init_dir.py)
- [tests/test_setup_plan_feature_json.py](tests/test_setup_plan_feature_json.py)
- [tests/test_setup_plan_no_overwrite.py](tests/test_setup_plan_no_overwrite.py)
- [tests/test_setup_tasks_python_parity.py](tests/test_setup_tasks_python_parity.py)
- [tests/test_timestamp_branches.py](tests/test_timestamp_branches.py)

</details>



## Purpose and Scope

This page documents the shared utility functions provided by `scripts/bash/common.sh`, `scripts/powershell/common.ps1`, and `scripts/python/common.py`. These modules contain cross-platform helper functions used by all scripts in the workflow, including `create-new-feature` [scripts/bash/create-new-feature.sh:185](), `setup-plan` [scripts/python/setup_plan.py](), `setup-tasks` [scripts/python/setup_tasks.py:11-28](), and prerequisite checks [scripts/python/check_prerequisites.py:12-27]().

The common utilities handle four critical responsibilities:
1.  **Environment Resolution** — Determining repository root, current feature/branch, and file paths [scripts/bash/common.sh:56-73](), [scripts/python/common.py:60-75]().
2.  **State Persistence** — Safely reading and writing `.specify/feature.json` to maintain context between command executions [scripts/bash/common.sh:135-161](), [scripts/python/common.py:98-119]().
3.  **Template Resolution** — Finding templates through the multi-layer resolution stack (overrides → presets → extensions → core) [scripts/python/common.py:228-266]().
4.  **Platform Abstraction** — Providing equivalent logic for Bash, PowerShell, and Python environments to ensure consistent behavior across OSs [scripts/python/common.py:1-3](), [scripts/powershell/common.ps1:2-3]().

**Sources:**
* [scripts/bash/common.sh:1-3]()
* [scripts/powershell/common.ps1:1-3]()
* [scripts/python/common.py:1-3]()
* [scripts/python/setup_tasks.py:11-28]()

---

## Overview

The common utility modules provide a consistent API across three runtimes. Each script sources or imports its platform-specific common module and invokes the same logical functions with equivalent behavior, often verified by parity tests [tests/test_check_prerequisites_python_parity.py:1-10]().

### Script Integration Architecture

The following diagram illustrates how core workflow scripts depend on the common utility layer to bridge the gap between high-level commands and the underlying file system.

Title: "Script to Utility Layer Dependencies"
```mermaid
graph TB
    subgraph "Bash_Scripts"
        SetupPlanSH["setup-plan.sh"]
        CreateFeatureSH["create-new-feature.sh"]
        SetupTasksSH["setup-tasks.sh"]
        CommonSH_Source["source common.sh"]
    end
    
    subgraph "PowerShell_Scripts"
        SetupPlanPS["setup-plan.ps1"]
        CreateFeaturePS["create-new-feature.ps1"]
        SetupTasksPS["setup-tasks.ps1"]
        CommonPS_Source[". common.ps1"]
    end

    subgraph "Python_Scripts"
        SetupPlanPY["setup_plan.py"]
        CreateFeaturePY["create_new_feature.py"]
        SetupTasksPY["setup_tasks.py"]
        CommonPY_Import["import common"]
    end
    
    subgraph "Common_Utilities_Bash [common.sh]"
        get_repo_root["get_repo_root()"]
        get_feature_paths["get_feature_paths()"]
        read_feature_json["read_feature_json_feature_directory()"]
        persist_feature_json["_persist_feature_json()"]
    end
    
    subgraph "Common_Utilities_PS [common.ps1]"
        Get_RepoRoot["Get-RepoRoot"]
        Get_FeaturePathsEnv["Get-FeaturePathsEnv"]
        Save_FeatureJson["Save-FeatureJson"]
    end

    subgraph "Common_Utilities_PY [common.py]"
        py_get_repo_root["get_repo_root()"]
        py_get_feature_paths["get_feature_paths()"]
        py_persist_feature["persist_feature_json()"]
        resolve_template["resolve_template()"]
    end
    
    SetupPlanSH --> CommonSH_Source
    CreateFeatureSH --> CommonSH_Source
    SetupTasksSH --> CommonSH_Source
    CommonSH_Source --> get_repo_root
    CommonSH_Source --> get_feature_paths
    
    SetupPlanPS --> CommonPS_Source
    CreateFeaturePS --> CommonPS_Source
    SetupTasksPS --> CommonPS_Source
    CommonPS_Source --> Get_RepoRoot
    CommonPS_Source --> Get_FeaturePathsEnv

    SetupPlanPY --> CommonPY_Import
    CreateFeaturePY --> CommonPY_Import
    SetupTasksPY --> CommonPY_Import
    CommonPY_Import --> py_get_repo_root
    CommonPY_Import --> py_get_feature_paths
```

**Sources:**
* [scripts/bash/common.sh:56-73]()
* [scripts/powershell/common.ps1:79-96]()
* [scripts/python/common.py:60-75]()
* [scripts/bash/create-new-feature.sh:184-187]()
* [scripts/powershell/create-new-feature.ps1:109-113]()
* [scripts/python/setup_tasks.py:10-28]()

---

## Core Functions

### get_repo_root / Get-RepoRoot

This function identifies the project root by searching upward for the `.specify` directory [scripts/bash/common.sh:6-25](), [scripts/python/common.py:20-29](). It also supports an explicit `SPECIFY_INIT_DIR` override for CI/monorepo environments, which is strictly validated to ensure it contains a `.specify/` folder [scripts/bash/common.sh:38-52](), [scripts/python/common.py:31-57]().

**Logic Flow:**
1.  Check for `SPECIFY_INIT_DIR` environment variable [scripts/bash/common.sh:58-61](), [scripts/python/common.py:61-62]().
2.  Invoke `find_specify_root` to search upward for `.specify/` [scripts/bash/common.sh:64-68](), [scripts/python/common.py:64-66]().
3.  Final fallback to script location or current working directory [scripts/bash/common.sh:71-72](), [scripts/python/common.py:68-75]().

**Sources:**
* [scripts/bash/common.sh:6-73]()
* [scripts/powershell/common.ps1:6-96]()
* [scripts/python/common.py:20-75]()

### get_feature_paths / Get-FeaturePathsEnv

This is the primary initialization function. It resolves absolute paths for all standard SDD documents based on the current feature context. In Python, this returns a `FeaturePaths` dataclass [scripts/python/common.py:122-134]().

#### Data Entity Mapping
The following diagram maps the logical concept of a "Feature" to the concrete file entities and variables used by the system.

Title: "Feature Context Data Model"
```mermaid
classDiagram
    class FeaturePaths {
        +repo_root: Path
        +current_branch: str
        +feature_dir: Path
        +feature_spec: Path
        +impl_plan: Path
        +tasks: Path
        +research: Path
        +data_model: Path
        +quickstart: Path
        +contracts_dir: Path
    }
    
    FeaturePaths ..> "specs/${feature_dir}/" : feature_dir
    FeaturePaths ..> "specs/${feature_dir}/spec.md" : feature_spec
    FeaturePaths ..> "specs/${feature_dir}/plan.md" : impl_plan
    FeaturePaths ..> "specs/${feature_dir}/tasks.md" : tasks
    
    class Persistence {
        +feature_json: ".specify/feature.json"
    }
    
    FeaturePaths -- Persistence : "loads feature_directory"
```

**Resolution Priority for `FEATURE_DIR`:**
1.  `SPECIFY_FEATURE_DIRECTORY` environment variable [scripts/bash/common.sh:167-172](), [scripts/python/common.py:142-148]().
2.  `.specify/feature.json` "feature_directory" key [scripts/bash/common.sh:173-174](), [scripts/python/common.py:149-161]().
3.  Error if no context is available [scripts/bash/common.sh:182-185](), [scripts/python/common.py:162-167]().

**Sources:**
* [scripts/bash/common.sh:154-185]()
* [scripts/powershell/common.ps1:160-185]()
* [scripts/python/common.py:136-183]()

---

## Feature State Persistence

Spec Kit uses `.specify/feature.json` to "pin" the active feature. This allows AI agents and CLI users to run commands without needing to be on a specific Git branch.

### Reading and Writing Feature State

The utilities provide robust JSON handling even in environments where `jq` is not available. Bash falls back to Python or `sed`/`grep` [scripts/bash/common.sh:95-129](). Python uses the standard `json` module [scripts/python/common.py:82-91]().

| Function (Bash) | Function (Python) | Description |
| :--- | :--- | :--- |
| `read_feature_json_feature_directory` | `read_feature_json_feature_directory` | Extracts the directory path from JSON [scripts/bash/common.sh:95](), [scripts/python/common.py:82](). |
| `_persist_feature_json` | `persist_feature_json` | Updates the JSON file if the value has changed [scripts/bash/common.sh:135](), [scripts/python/common.py:98](). |

**Sources:**
* [scripts/bash/common.sh:95-161]()
* [scripts/powershell/common.ps1:114-158]()
* [scripts/python/common.py:82-120]()

---

## Template Resolution Stack

Scripts use `resolve_template` to find the correct Markdown template. The Python implementation provides `resolve_template_content` to retrieve the final string through the multi-layer resolution stack: **overrides → presets → extensions → core** [scripts/python/common.py:228-305]().

**Python Usage Example:**
```python
tasks_template_content = resolve_template_content("tasks-template", paths.repo_root)
```
[scripts/python/setup_tasks.py:128-130]()

**Sources:**
* [scripts/python/common.py:228-305]()
* [scripts/python/setup_tasks.py:128-130]()

---

## Branch Identification Utilities

The `create-new-feature` scripts utilize common logic to determine the next available feature number or format a timestamp-based branch name.

### Sequential vs. Timestamp Numbering
*   **Sequential:** The system scans the `specs/` directory for the highest numeric prefix (>=3 digits) and increments it [scripts/bash/create-new-feature.sh:112-134](), [scripts/powershell/create-new-feature.ps1:53-69]().
*   **Timestamp:** Uses `YYYYMMDD-HHMMSS` to ensure uniqueness [scripts/bash/create-new-feature.sh:56-58](), [scripts/powershell/create-new-feature.ps1:29]().

### Branch Name Sanitization
`clean_branch_name` (Bash), `ConvertTo-CleanBranchName` (PowerShell), and internal Python logic ensure user descriptions become URL-safe identifiers [scripts/bash/create-new-feature.sh:148-151](), [scripts/powershell/create-new-feature.ps1:86-90]().

**Sources:**
* [scripts/bash/create-new-feature.sh:100-168]()
* [scripts/powershell/create-new-feature.ps1:53-108]()
* [tests/test_timestamp_branches.py:1-28]()

---

## Usage Example: Python Environment Initialization

Standard boilerplate for a Spec Kit Python script involves importing common helpers and resolving paths.

```python
from common import get_feature_paths

try:
    paths = get_feature_paths(script_file=Path(__file__))
except SystemExit as exc:
    # Handle failure to resolve project/feature context
    sys.exit(exc.code)
```
[scripts/python/setup_tasks.py:101-107]()

**Sources:**
* [scripts/python/setup_tasks.py:10-28]()
* [scripts/python/common.py:136-183]()

---

# Page: Templates Reference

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

# Page: Document Templates

# Document Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/reference/agentic-bugfix.md](docs/reference/agentic-bugfix.md)
- [docs/reference/agentic-sdd.md](docs/reference/agentic-sdd.md)
- [docs/reference/overview.md](docs/reference/overview.md)
- [spec-driven.md](spec-driven.md)
- [templates/checklist-template.md](templates/checklist-template.md)
- [templates/plan-template.md](templates/plan-template.md)
- [templates/spec-template.md](templates/spec-template.md)
- [templates/tasks-template.md](templates/tasks-template.md)

</details>



This page describes the document templates that Spec Kit installs into a project and uses throughout the Spec-Driven Development (SDD) workflow. These are **static Markdown scaffolds** located in the `.specify/templates/` directory—they define structure and placeholders, but are filled in by AI agent commands at runtime.

This page covers the document templates themselves. For the command files that instruct AI agents how to fill in these templates, see [Command Template Format (12.2)](). For the specific slash commands, see [speckit.specify (5.2)](), [speckit.plan (5.4)](), and [speckit.tasks (5.3)]().

---

## Template Overview

The primary document templates serve distinct roles in the SDD lifecycle, transforming user intent into structured, executable technical documentation.

**Template-to-Command Relationship**

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    USER["User Description ($ARGUMENTS)"]
  end

  subgraph "Code Entity Space (Templates & Scripts)"
    SPEC_T["templates/spec-template.md"]
    PLAN_T["templates/plan-template.md"]
    TASK_T["templates/tasks-template.md"]
    CONST_T["templates/constitution-template.md"]
    
    CHECK_PREREQ["check-prerequisites.sh"]
  end

  subgraph "Output Artifacts"
    SPEC_MD["specs/###-name/spec.md"]
    PLAN_MD["specs/###-name/plan.md"]
    TASK_MD["specs/###-name/tasks.md"]
    CONST_MD["constitution.md"]
  end

  USER -->|"speckit.specify"| SPEC_T
  SPEC_T -->|"populates"| SPEC_MD
  
  SPEC_MD -->|"speckit.plan"| PLAN_T
  PLAN_T -->|"populates"| PLAN_MD
  
  PLAN_MD -->|"speckit.tasks"| CHECK_PREREQ
  CHECK_PREREQ --> TASK_T
  TASK_T -->|"populates"| TASK_MD

  INIT["specify init"] -->|"installs"| CONST_T
  CONST_T -->|"initializes"| CONST_MD
```

Sources: [templates/spec-template.md:1-7](), [templates/plan-template.md:1-6](), [templates/tasks-template.md:1-9](), [templates/constitution-template.md:1-4]()

| Template File | Output File | Created By | Consumed By |
|---|---|---|---|
| `templates/spec-template.md` | `specs/###-name/spec.md` | `speckit.specify` | `speckit.clarify`, `speckit.plan`, `speckit.tasks` |
| `templates/plan-template.md` | `specs/###-name/plan.md` | `speckit.plan` | `speckit.tasks`, `speckit.implement`, `update-agent-context` |
| `templates/tasks-template.md` | `specs/###-name/tasks.md` | `speckit.tasks` | `speckit.implement` |
| `templates/constitution-template.md` | `constitution.md` | `specify init` | `speckit.plan` (Gate Check) |
| `templates/checklist-template.md` | `specs/###-name/checklists/[domain].md` | `speckit.checklist` | Manual validation |

---

## `spec-template.md`

**File**: [templates/spec-template.md]()

This template is the primary requirement artifact. It is copied into `specs/[###-feature-name]/spec.md` when `speckit.specify` initializes a new feature branch.

### Sections and Structure

The template enforces a prioritized, test-first structure for requirements.

**Section Map for `spec-template.md`**

```mermaid
flowchart TD
  ROOT["spec.md"] --> US["User Scenarios & Testing\n(mandatory)"]
  ROOT --> REQ["Requirements\n(mandatory)"]
  ROOT --> SC["Success Criteria\n(mandatory)"]

  US --> US1["User Story 1 — P1\nAcceptance Scenarios\nIndependent Test"]
  US --> US2["User Story 2 — P2\nAcceptance Scenarios\nIndependent Test"]
  US --> EC["Edge Cases"]

  REQ --> FR["Functional Requirements\nFR-001, FR-002, ..."]
  REQ --> KE["Key Entities\n(Data definitions)"]

  SC --> MO["Measurable Outcomes\nSC-001, SC-002, ..."]
```

Sources: [templates/spec-template.md:1-131]()

### Key Components

*   **User Stories**: Must be prioritized (P1, P2, P3) and independently testable [templates/spec-template.md:13-24](). Each story includes "Acceptance Scenarios" in Given/When/Then format [templates/spec-template.md:36-37]().
*   **Functional Requirements**: Tagged as `FR-NNN`. The template explicitly includes the `[NEEDS CLARIFICATION: ...]` pattern for identifying gaps [templates/spec-template.md:88-99]().
*   **Success Criteria**: Tagged as `SC-NNN`. These must be technology-agnostic and measurable outcomes [templates/spec-template.md:106-119]().

---

## `plan-template.md`

**File**: [templates/plan-template.md]()

Populated by `speckit.plan`, this template bridges the gap between requirements and code. It is used to perform technical research and define the system architecture.

### Technical Context Parsing

The `Technical Context` section contains key-value pairs that are machine-readable by the `update-agent-context` scripts [templates/plan-template.md:13-38]().

| Field | Purpose |
|---|---|
| `Language/Version` | Defines the runtime and compiler version. |
| `Primary Dependencies` | Lists core frameworks (e.g., FastAPI, UIKit). |
| `Storage` | Defines the persistence layer (e.g., PostgreSQL). |
| `Testing` | Specifies the test runner (e.g., pytest). |
| `Target Platform` | Specifies environment (e.g., Linux, iOS). |

### Constitution Gate

The template includes a mandatory **Constitution Check** gate [templates/plan-template.md:39-44](). This section must be filled based on the project's constitution principles. If violations occur, they must be justified in the **Complexity Tracking** table [templates/plan-template.md:106-113]().

### Project Structure Options

The template provides three mutually exclusive layout options for the AI to select from:
1.  **Single project**: Standard `src/` and `tests/` [templates/plan-template.md:68-78]().
2.  **Web application**: Split `backend/` and `frontend/` [templates/plan-template.md:80-93]().
3.  **Mobile + API**: Split `api/` and `ios/` or `android/` [templates/plan-template.md:95-101]().

Sources: [templates/plan-template.md:1-113]()

---

## `tasks-template.md`

**File**: [templates/tasks-template.md]()

This template is consumed by `speckit.tasks` to generate a dependency-ordered task list. It uses a specific format: `[ID] [P?] [Story] Description` [templates/tasks-template.md:16]().

### Phase-Based Organization

Tasks are grouped into logical phases to ensure foundational work precedes feature work:

1.  **Phase 1: Setup**: Shared infrastructure [templates/tasks-template.md:48-55]().
2.  **Phase 2: Foundational**: Blocking prerequisites (e.g., DB schema) that must be complete before any user story implementation [templates/tasks-template.md:58-73]().
3.  **Phase 3+: User Stories**: Grouped by the priorities (P1, P2) defined in `spec.md` [templates/tasks-template.md:77-146]().
4.  **Phase N: Polish**: Documentation, cleanup, and performance optimization [templates/tasks-template.md:150-160]().

### Dependency Rules

The template defines strict execution order [templates/tasks-template.md:163-191]():
*   **Parallelism**: Tasks marked `[P]` can run in parallel if they touch different files [templates/tasks-template.md:18]().
*   **TDD Enforcement**: Tests (if included) MUST be written and FAIL before implementation [templates/tasks-template.md:182]().
*   **Entity Order**: Models before services, services before endpoints [templates/tasks-template.md:183-185]().

Sources: [templates/tasks-template.md:1-191]()

---

## `constitution-template.md`

**File**: [templates/constitution-template.md]()

This template is used during `specify init` to create the project's "Constitution"—the set of non-negotiable architectural principles.

**Constitution Structure**

```mermaid
classDiagram
  class Constitution {
    +CorePrinciples
    +AdditionalConstraints
    +DevelopmentWorkflow
    +Governance
    +VersionInfo
  }
  class Principle {
    +Name
    +Description
    +Examples
  }
  Constitution --> Principle : contains
```

Sources: [templates/constitution-template.md:1-50]()

It includes placeholders for:
*   **Core Principles**: High-level philosophies (e.g., "Library-First", "Test-First") [templates/constitution-template.md:4-30]().
*   **Governance**: Rules for how the constitution is amended and how PRs are verified against it [templates/constitution-template.md:43-47]().

---

## `checklist-template.md`

**File**: [templates/checklist-template.md]()

Used by the `speckit.checklist` command, this template provides a standard format for feature-specific validation.

### Structure and Usage

The template organizes items into categories and uses sequential numbering (`CHK001`, `CHK002`) [templates/checklist-template.md:25-36](). It includes a warning that the `__SPECKIT_COMMAND_CHECKLIST__` command must replace sample items with actual items based on feature context [templates/checklist-template.md:12-23]().

### Review Ownership and Gates
*   **Reviewer-Owned**: Mark an item `[x]` only when the reviewer determines the requirements-quality criterion is satisfied [templates/checklist-template.md:8-9]().
*   **Implementation Gate**: The `/speckit.implement` command reads this checkbox state as a gate and asks for confirmation before proceeding if items are unchecked [docs/reference/agentic-sdd.md:92-93]().
*   **Non-Modification**: `__SPECKIT_COMMAND_IMPLEMENT__` must not modify these markers [templates/checklist-template.md:41]().

Sources: [templates/checklist-template.md:1-45](), [docs/reference/agentic-sdd.md:92-93]()

---

# Page: Command Template Format

# Command Template Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/specify_cli/_invocation_style.py](src/specify_cli/_invocation_style.py)
- [src/specify_cli/integrations/qodercli/__init__.py](src/specify_cli/integrations/qodercli/__init__.py)
- [templates/commands/analyze.md](templates/commands/analyze.md)
- [templates/commands/checklist.md](templates/commands/checklist.md)
- [templates/commands/clarify.md](templates/commands/clarify.md)
- [templates/commands/constitution.md](templates/commands/constitution.md)
- [templates/commands/implement.md](templates/commands/implement.md)
- [templates/commands/plan.md](templates/commands/plan.md)
- [templates/commands/specify.md](templates/commands/specify.md)
- [templates/commands/tasks.md](templates/commands/tasks.md)
- [tests/integrations/test_integration_qodercli.py](tests/integrations/test_integration_qodercli.py)
- [tests/integrations/test_integration_zed.py](tests/integrations/test_integration_zed.py)

</details>



This page documents the source format of command template files located in `templates/commands/`, and the technical pipeline that transforms them into per-agent command files. This system allows Spec Kit to maintain a single source of truth for SDD logic while supporting 30+ AI agents with diverse formatting requirements.

---

## Overview

Every `/speckit.*` command begins as a Markdown file with YAML frontmatter. The transformation process manages the lifecycle of these templates:

1.  **Parsing**: Extracting metadata and instructions from the source `.md`.
2.  **Substitution**: Replacing placeholders like `{SCRIPT}`, `{ARGS}`, and `__AGENT__` with platform-specific values.
3.  **Path Normalization**: Rewriting repo-relative paths (e.g., `../../scripts/`) to project-relative paths (e.g., `.specify/scripts/`).
4.  **Formatting**: Converting the resulting content into Markdown, TOML, YAML, or Skills formats based on the target agent's requirements.

Sources: [templates/commands/specify.md:1-11](), [templates/commands/plan.md:1-15]()

---

## Template File Structure

Command templates use a standard structure to separate metadata from the instructional body.

```markdown
---
description: Create or update the feature specification from a natural language feature description.
handoffs: 
  - label: Build Technical Plan
    agent: speckit.plan
    prompt: Create a plan for the spec. I am building with...
scripts:
  sh: scripts/bash/check-prerequisites.sh --json
  ps: scripts/powershell/check-prerequisites.ps1 -Json
  py: scripts/python/check_prerequisites.py --json
---

## User Input
```text
$ARGUMENTS
```
You **MUST** consider the user input before proceeding (if not empty).
```

### Frontmatter Specification

| Field | Type | Role |
| :--- | :--- | :--- |
| `description` | String | Used for agent UI help text and metadata [templates/commands/specify.md:2](). |
| `handoffs` | List | Defines "suggested next steps" for the agent to display after execution [templates/commands/specify.md:3-10](). |
| `scripts` | Mapping | Maps shell variants (`sh`, `ps`, `py`) to the script providing JSON context [templates/commands/plan.md:11-15](). |

Sources: [templates/commands/specify.md:1-11](), [templates/commands/plan.md:1-15](), [templates/commands/implement.md:1-7]()

---

## Placeholder Syntax

The transformation engine resolves three primary categories of placeholders:

### 1. Script & Argument Tokens
*   `{SCRIPT}`: Replaced by the path to the shell-specific script defined in the frontmatter (e.g., `scripts/bash/setup-tasks.sh`) [templates/commands/tasks.md:63]().
*   `{ARGS}`: Replaced by the agent's native argument variable [templates/commands/tasks.md:139]().
*   `__AGENT__`: Replaced by the specific agent ID (e.g., `claude`, `hermes`).
*   `$ARGUMENTS`: A literal placeholder used within the Markdown body to indicate where user input should be injected [templates/commands/specify.md:16]().

### 2. Path Normalization
Templates pointing to core directories in the Spec Kit repository are updated to work within a user's project structure:
*   `../../scripts/` $\rightarrow$ `.specify/scripts/`
*   `../../templates/` $\rightarrow$ `.specify/templates/`
*   `../../memory/` $\rightarrow$ `.specify/memory/`

### 3. Command Token Resolution
The system resolves tokens like `__SPECKIT_COMMAND_SPECIFY__` into the actual slash command string the agent expects. This varies by agent type (e.g., `/speckit-specify` vs `$speckit-specify`).

Sources: [templates/commands/tasks.md:63](), [templates/commands/tasks.md:139](), [templates/commands/specify.md:16]()

---

## Agent-Specific Formatting

Spec Kit supports diverse output formats to accommodate different AI assistant architectures.

### Markdown & Skills
Standard Markdown files used by agents like Claude, Cursor, and Zed. The `SkillsIntegration` variant uses a specific directory convention (e.g., `.agents/skills/speckit-tasks/SKILL.md` for Zed) [tests/integrations/test_integration_zed.py:12-17]().

### Invocation Styles
Agents use different prefixes for their slash commands, especially when in "Skills" mode:
*   **Slash Agents**: `/speckit-plan` (e.g., Devin, Grok, Zed) [src/specify_cli/_invocation_style.py:15-17]().
*   **Dollar Agents**: `$speckit-plan` (e.g., Command Code, Codex) [src/specify_cli/_invocation_style.py:12]().
*   **Skill-Colon Agents**: `/skill:speckit-plan` (e.g., Kimi) [src/specify_cli/_invocation_style.py:35]().

### Agent Context Management
Agents often have a managed context file (e.g., `CLAUDE.md`). The `update-agent-context` scripts parse `plan.md` to synchronize project metadata into these files within `SPECKIT START/END` markers.

Sources: [src/specify_cli/_invocation_style.py:12-35](), [tests/integrations/test_integration_zed.py:12-17](), [src/specify_cli/integrations/qodercli/__init__.py:11-25]()

---

## Implementation Data Flow

### Command Registration Pipeline

This diagram shows how templates are transformed into agent-specific artifacts.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        ["templates/commands/tasks.md"]
        ["templates/commands/plan.md"]
    end

    subgraph "Code Entity Space (Transformation)"
        ["SkillsIntegration"]
        ["QodercliIntegration"]
        ["ZedIntegration"]
    end

    ["templates/commands/tasks.md"] --> ["SkillsIntegration"]
    ["templates/commands/plan.md"] --> ["SkillsIntegration"]
    
    subgraph "Filesystem Output"
        ["SKILL.md"]
        ["SKILL.md"]
    end

    ["SkillsIntegration"] --> ["SKILL.md"]
    ["QodercliIntegration"] --> ["SKILL.md"]
    ["ZedIntegration"] --> ["SKILL.md"]
```

Sources: [src/specify_cli/integrations/qodercli/__init__.py:11-25](), [tests/integrations/test_integration_zed.py:12-17]()

### Invocation Prefix Mapping

This diagram maps the logic in `_invocation_style.py` to the resulting rendered commands.

```mermaid
flowchart LR
    subgraph "Agent Registry"
        ["'kimi'"]
        ["'zed'"]
        ["'command-code'"]
    end

    subgraph "Code Entity: get_invocation_prefix"
        ["get_invocation_prefix"]
    end

    subgraph "Rendered Invocation"
        ["/skill:speckit-plan"]
        ["/speckit-plan"]
        ["$speckit-plan"]
    end

    ["'kimi'"] --> ["get_invocation_prefix"]
    ["'zed'"] --> ["get_invocation_prefix"]
    ["'command-code'"] --> ["get_invocation_prefix"]

    ["get_invocation_prefix"] --> ["/skill:speckit-plan"]
    ["get_invocation_prefix"] --> ["/speckit-plan"]
    ["get_invocation_prefix"] --> ["$speckit-plan"]
```

Sources: [src/specify_cli/_invocation_style.py:49-61](), [tests/integrations/test_integration_zed.py:40-65]()

---

## Extension and Preset Hooks

Command templates include logic for checking **Extension Hooks**. This is written into the command body for the LLM to execute at runtime.

1.  **Discovery**: The command instructs the agent to check `.specify/extensions.yml` in the project root [templates/commands/specify.md:24-26]().
2.  **Filtering**: The agent filters hooks by `enabled` status and ignores `condition` expressions [templates/commands/specify.md:27-30]().
3.  **Execution**: Mandatory hooks (`optional: false`) are executed via the `EXECUTE_COMMAND` token, while optional hooks are presented as suggestions [templates/commands/specify.md:32-53]().

Sources: [templates/commands/specify.md:21-54](), [templates/commands/tasks.md:26-59](), [templates/commands/plan.md:25-58]()

---

# Page: Development and Release

# Development and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/RELEASE-PROCESS.md](.github/workflows/RELEASE-PROCESS.md)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release-trigger.yml](.github/workflows/release-trigger.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [spec-driven.md](spec-driven.md)
- [templates/plan-template.md](templates/plan-template.md)
- [templates/spec-template.md](templates/spec-template.md)
- [templates/tasks-template.md](templates/tasks-template.md)

</details>



This page provides an overview of the development workflow and release pipeline for Spec Kit maintainers and contributors. It covers the local development process, the automated release system, and the CI/CD workflows that build and distribute the toolkit.

For detailed instructions on setting up a local development environment, see [Local Development Setup](#13.1). For the complete release process documentation, see [Release Process](#13.2). For CI/CD workflow implementation details, see [CI/CD Workflows](#13.3). For the package build system internals, see [Package Build System](#13.4).

## Scope of This Document

This document covers:
- **Local development workflow** for testing CLI, script, and template changes.
- **Release workflow architecture** featuring a split-workflow design for version consistency.
- **CI/CD pipeline overview** for linting, testing, and security scanning.
- **Development lifecycle** from code changes to published releases.

This document does NOT cover:
- Extension development (see [Developing Extensions](#7.3)).
- User-facing project initialization (see [Initializing a Project](#2.2)).
- AI Agent integration details (see [AI Agent Integration](#6)).

## Local Development Workflow

Spec Kit is a hybrid project consisting of a Python CLI (`specify_cli`) and a collection of Markdown templates and supporting scripts. Development requires validating both the Python code and the generated scaffolding.

### Environment Setup

The project uses `uv` for package management. Contributors should install Python 3.11+ and `uv` before starting [CONTRIBUTING.md:11-13]().

```bash
# Fork and clone the repository
# Configure and install dependencies with test extras
uv sync --extra test

# Verify the CLI works from source
uv run specify --help

# Install the CLI in editable mode for local testing
uv pip install -e .
```

**Sources:** [CONTRIBUTING.md:11-13](), [CONTRIBUTING.md:38-47]()

### Testing Changes

Maintainers should validate changes in a specific order to catch regressions early:

1.  **Automated Checks:** Use `pytest` to validate logic and agent configuration consistency [CONTRIBUTING.md:94-96](). 
2.  **Full Test Suite:** Run the full suite via `.venv/bin/python -m pytest tests` to ensure subpackages are resolved correctly [CONTRIBUTING.md:106-116]().
3.  **Linting:** The project uses `markdownlint-cli2` for documentation quality [.github/workflows/lint.yml:39-45]() and `shellcheck` for script validation [.github/workflows/lint.yml:55-56]().
4.  **Manual Workflow Tests:** After automated checks pass, verify slash commands like `/speckit.specify` in a target coding agent [CONTRIBUTING.md:78-82]().

### Development Workflow Diagram

This diagram maps the local development actions to the specific code entities involved.

```mermaid
graph TB
    subgraph "Local_Code_Space"
        [CLI_SRC] -- "src/specify_cli/"
        [TMPL_SRC] -- "templates/"
        [SCR_SRC] -- "scripts/"
    end

    subgraph "Validation_Commands"
        [UV_RUN] -- "uv run specify"
        [PYTEST] -- "python -m pytest tests/"
        [MD_LINT] -- "markdownlint-cli2"
        [SHELLCHECK] -- "shellcheck"
    end

    subgraph "Target_Entities"
        [VENV_BIN] -- ".venv/bin/specify"
        [AGENT_SESSION] -- "Claude/Windsurf/etc"
    end

    [CLI_SRC] --> [PYTEST]
    [CLI_SRC] --> [UV_RUN]
    
    [TMPL_SRC] --> [MD_LINT]
    [SCR_SRC] --> [SHELLCHECK]
    
    [UV_RUN] --> [VENV_BIN]
    [VENV_BIN] -- "slash command test" --> [AGENT_SESSION]
```

**Sources:** [CONTRIBUTING.md:78-116](), [.github/workflows/lint.yml:39-56]()

## Release Process Overview

Spec Kit uses an automated release process featuring a "Trigger" workflow to ensure version consistency between Git tags, `pyproject.toml`, and `CHANGELOG.md`.

### Workflow Architecture

The process relies on a split-workflow design [.github/workflows/RELEASE-PROCESS.md:7-12]():
1.  **Release Trigger (`release-trigger.yml`):** Manually started via `workflow_dispatch`. It determines the next version (manual or auto-increment) [.github/workflows/release-trigger.yml:29-64](), updates `pyproject.toml` [.github/workflows/release-trigger.yml:79-82](), and automatically generates `CHANGELOG.md` entries from git commits since the last tag [.github/workflows/release-trigger.yml:84-118]().
2.  **Release Workflow (`release.yml`):** Automatically triggered by the push of a version tag (e.g., `v*`) [.github/workflows/release.yml:3-6](). It creates the official GitHub Release and populates it with installation instructions [.github/workflows/release.yml:41-88]().

### Release Pipeline Diagram

This diagram bridges the high-level release stages with the specific GitHub Actions workflows.

```mermaid
graph LR
    subgraph "Phase_1_Trigger"
        [DISPATCH] -- "workflow_dispatch"
        [TRIG_WF] -- "release-trigger.yml"
    end

    subgraph "Phase_2_Tagging"
        [PYPROJ] -- "pyproject.toml"
        [CHANGELOG] -- "CHANGELOG.md"
        [GIT_TAG] -- "git tag vX.Y.Z"
    end

    subgraph "Phase_3_Artifacts"
        [REL_WF] -- "release.yml"
        [GH_RELEASE] -- "GitHub Release"
    end

    [DISPATCH] --> [TRIG_WF]
    [TRIG_WF] -- "update version" --> [PYPROJ]
    [TRIG_WF] -- "generate from commits" --> [CHANGELOG]
    [TRIG_WF] -- "push tag" --> [GIT_TAG]
    
    [GIT_TAG] -- "on: push: tags" --> [REL_WF]
    [REL_WF] --> [GH_RELEASE]
```

**Sources:** [.github/workflows/release-trigger.yml:1-178](), [.github/workflows/release.yml:1-88](), [.github/workflows/RELEASE-PROCESS.md:1-152]()

## CI/CD Pipeline Architecture

The repository utilizes several workflows to maintain code quality and automate documentation.

| Workflow | File Path | Purpose |
| :--- | :--- | :--- |
| **Lint** | `.github/workflows/lint.yml` | Runs `markdownlint` and `shellcheck` on all Markdown and Shell files [.github/workflows/lint.yml:11-56](). |
| **CodeQL** | `.github/workflows/codeql.yml` | Performs semantic analysis for security vulnerabilities in Python and Actions [.github/workflows/codeql.yml:10-32](). |
| **Docs Deploy** | `.github/workflows/docs.yml` | Builds and deploys the DocFX site to GitHub Pages when `docs/` changes [.github/workflows/docs.yml:26-69](). |
| **Release Trigger** | `.github/workflows/release-trigger.yml` | Manages versioning, changelog generation, and tag creation [.github/workflows/release-trigger.yml:12-171](). |

### Security Scanning
In addition to CodeQL, contributors can run local security audits using `pip-audit` to check for known vulnerabilities in dependencies [CONTRIBUTING.md:121-122]().

**Sources:** [.github/workflows/lint.yml:1-56](), [.github/workflows/codeql.yml:1-32](), [CONTRIBUTING.md:121-122]()

## Development to Release Lifecycle

The complete lifecycle for a contribution follows these steps:

1.  **Branching:** Create a branch following the `<type>/<number>-<short-slug>` convention (e.g., `feat/2342-workflow-cli`) [CONTRIBUTING.md:60-72]().
2.  **Pull Request:** Submit PR with descriptive commit messages. These messages are vital as they directly become the `CHANGELOG.md` entries [.github/workflows/RELEASE-PROCESS.md:35-49]().
3.  **Trigger Release:** A maintainer runs the "Release Trigger" workflow. This workflow creates a release branch, updates the version, pushes the tag, and opens a PR to merge the version bump back to `main` [.github/workflows/release-trigger.yml:158-171]().
4.  **Publishing:** The `release.yml` workflow reacts to the tag push, creates the GitHub release, and summarizes changes [.github/workflows/release.yml:79-88]().
5.  **Dev-Increment:** The trigger workflow automatically increments the version to a `.dev0` state (e.g., `0.1.12.dev0`) after the tag is pushed to ensure development installs are clearly marked [.github/workflows/release-trigger.yml:142-156]().

**Sources:** [CONTRIBUTING.md:60-72](), [.github/workflows/release-trigger.yml:142-171](), [.github/workflows/RELEASE-PROCESS.md:50-96]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [docs/local-development.md](docs/local-development.md)
- [src/specify_cli/_console.py](src/specify_cli/_console.py)
- [src/specify_cli/commands/init.py](src/specify_cli/commands/init.py)
- [tests/integrations/test_cli.py](tests/integrations/test_cli.py)
- [tests/test_console_imports.py](tests/test_console_imports.py)
- [tests/test_live_transient_windows.py](tests/test_live_transient_windows.py)

</details>



This page provides a technical guide for setting up a development environment for Spec Kit. It covers the use of `uv` for dependency management, running the `specify` CLI from source, and the specialized testing workflows required for validating slash commands, templates, and the workflow engine.

## Prerequisites

To contribute to Spec Kit, the following tools must be installed on your local machine:

| Tool | Minimum Version | Purpose |
|---|---|---|
| **Python** | 3.11+ | Core runtime for the `specify` CLI. |
| **uv** | Latest | Python package manager used for environment sync and running CLI commands. [docs/local-development.md:112-114]() |
| **Git** | Latest | Required for version control and branch-based feature detection. |
| **AI Agent** | Supported | At least one supported AI coding agent is required for end-to-end workflow testing. |

---

## Development Environment Options

### 1. Manual Setup with `uv`
The recommended way to set up the environment is using `uv`. This ensures all dependencies, including those required for testing, are correctly isolated.

```bash
# Fork and clone the repository
git clone https://github.com/github/spec-kit.git
cd spec-kit

# Create a virtual environment and activate it
uv venv
source .venv/bin/activate  # or .venv\Scripts\Activate.ps1 on Windows

# Install project in editable mode
uv pip install -e .

# Verify the CLI works from source
specify --help
```
Sources: [docs/local-development.md:9-14](), [docs/local-development.md:34-46]()

### 2. DevContainer Setup
For VS Code or GitHub Codespaces users, a pre-configured environment is available. It includes Python 3.13 (based on Debian Trixie), Node.js (for CLI-based agents), and .NET (for DocFx). [.devcontainer/devcontainer.json:6-26]()

**Key Automation in DevContainer:**
The `.devcontainer/post-create.sh` script automatically installs various CLI agents to facilitate testing:
- **NPM-based:** Claude Code, GitHub Copilot CLI, Gemini CLI, Codex, Auggie, Qwen, Junie, etc. [.devcontainer/post-create.sh:26-60]()
- **Python-based:** Kimi CLI (via `npm` package `@moonshot-ai/kimi-code`). [.devcontainer/post-create.sh:91-94]()
- **Binary-based:** Kiro CLI (via install script with SHA256 verification). [.devcontainer/post-create.sh:62-89]()
- **System Tools:** `uv` (via `pipx`) and `docfx` (via `dotnet tool`). [.devcontainer/post-create.sh:111-119]()

Sources: [.devcontainer/devcontainer.json:1-74](), [.devcontainer/post-create.sh:1-125]()

---

## Running the CLI from Source

When developing new features for the `specify` CLI (located in `src/specify_cli/`), you can iterate rapidly using several execution methods.

### Execution Methods
| Method | Command | Use Case |
|---|---|---|
| **Module Entrypoint** | `python -m src.specify_cli` | Fastest feedback without installation. [docs/local-development.md:18-24]() |
| **Script Entrypoint** | `python src/specify_cli/__init__.py` | Direct script invocation using shebang logic. [docs/local-development.md:26-30]() |
| **Editable Install** | `uv pip install -e .` | Best for testing the `specify` binary globally in the venv. [docs/local-development.md:41-46]() |
| **Local uvx** | `uvx --from . specify` | Simulates end-user installation from a local path. [docs/local-development.md:52-56]() |

### Implementation to Source Mapping

This diagram illustrates how the CLI entrypoint links to the internal source structure during development.

**Figure 1: Source to Execution Mapping**
```mermaid
graph TD
    subgraph "LocalWorkingTree [src/specify_cli/]"
        Entry["__init__.py / __main__.py"]
        Workflow["workflows/"]
        Integrations["integrations/"]
        Console["_console.py"]
        InitCmd["commands/init.py"]
    end

    subgraph "DevelopmentInvocation"
        PythonM["python -m src.specify_cli"]
        UvRun["uv run specify"]
        UvPip["uv pip install -e ."]
    end

    Entry --> PythonM
    Entry --> UvPip
    UvPip --> UvRun
    
    UvRun -->|"Calls"| InitCmd
    InitCmd -->|"Uses"| Console
    
    UvRun -->|"Scaffolds"| TestDir["Test Project Directory"]
    TestDir -->|".specify/scripts/"| Scripts["scripts/"]
    TestDir -->|".specify/templates/"| Templates["templates/"]
```

Sources: [docs/local-development.md:16-56](), [src/specify_cli/commands/init.py:1-30](), [src/specify_cli/_console.py:1-7]()

---

## Adding New Integrations

For developers adding support for a new AI agent, the CLI provides a scaffolding utility to generate the necessary boilerplate.

### Scaffolding Command
Use the `integration scaffold` command to create the initial Python package and test skeleton. [docs/local-development.md:101-105]() Hyphenated keys are automatically converted to Python-safe package names (e.g., `my-agent` becomes `my_agent`). [docs/local-development.md:113-116]()

```bash
# Example for a new Markdown-based agent
specify integration scaffold my-agent --type markdown
```

### Scaffold Implementation
The scaffolding command supports four primary integration types:
- `markdown`: Standard markdown-based agent context. [docs/local-development.md:107]()
- `toml`: TOML-based configuration agents. [docs/local-development.md:108]()
- `yaml`: YAML-based configuration agents. [docs/local-development.md:109]()
- `skills`: Agent "skills" or "tools" definitions. [docs/local-development.md:110]()

The scaffold creates a new directory in `src/specify_cli/integrations/[package_name]/` and a corresponding test file in `tests/integrations/`. [docs/local-development.md:113-116]() Developers must manually register the new integration in `src/specify_cli/integrations/__init__.py`. [docs/local-development.md:117-119]()

Sources: [docs/local-development.md:101-119]()

---

## Testing Workflows

Testing Spec Kit requires automated checks for logic and manual agent-based workflow tests for slash commands.

### 1. Manual Slash Command Testing
Any change affecting a slash command (e.g., `/speckit.tasks`) requires manual verification through an AI agent.

**The Validation Process:**
1. **Set up a test project:** Scaffold a new project using your local branch.
   ```bash
   # Use the --integration flag to specify the agent
   python -m src.specify_cli init test-proj --integration claude --script sh
   ```
   [docs/local-development.md:23-24]()
2. **Interactive Selection:** When running `init` in a TTY, the `select_with_arrows` helper is used to pick integrations. [src/specify_cli/_console.py:150-186]() On Windows, `Live(transient=False)` is used to avoid cursor restoration hangs. [tests/test_live_transient_windows.py:1-10]()

**Figure 2: CLI Diagnostic and UI Logic**
```mermaid
graph TD
    subgraph "specify_cli._console"
        ST["StepTracker"]
        SWA["select_with_arrows"]
        EC["err_console"]
    end

    subgraph "specify_cli.commands.init"
        INIT["init command"]
        IE["_install_extension_during_init"]
    end

    INIT -->|"Displays progress"| ST
    INIT -->|"Prompts user"| SWA
    INIT -->|"Installs deps"| IE
    IE -->|"Logs errors"| EC
```

Sources: [src/specify_cli/_console.py:44-73](), [src/specify_cli/_console.py:150-186](), [src/specify_cli/commands/init.py:101-186](), [tests/test_live_transient_windows.py:71-93]()

### 2. Automated Checks
CI enforces several automated checks. Run these locally before pushing:
- **Linting:** `uvx ruff check src tests` [docs/local-development.md:123-127]()
- **CLI Diagnostics:** Tests in `tests/integrations/test_cli.py` verify that the CLI correctly handles unknown integrations and non-interactive flags. [tests/integrations/test_cli.py:46-56](), [tests/integrations/test_cli.py:125-159]()
- **Console Regression:** `tests/test_console_imports.py` ensures that core UI symbols remain available for extensions. [tests/test_console_imports.py:1-32]()

Sources: [docs/local-development.md:121-127](), [tests/integrations/test_cli.py:1-159](), [tests/test_console_imports.py:1-107]()

---

## Building and Packaging

To validate the build system before submitting a PR:

1. **Build Wheel:**
   ```bash
   uv build
   ```
   This generates artifacts in the `dist/` directory. [docs/local-development.md:135-142]()

2. **Verify Permissions:**
   After running `init`, check that shell scripts are executable on POSIX systems. The CLI is responsible for setting the owner execute bit. [docs/local-development.md:90-97]()

3. **Cleanup:**
   Remove build artifacts and virtual environments using:
   ```bash
   rm -rf .venv dist build *.egg-info
   ```
   [docs/local-development.md:177-183]()

Sources: [docs/local-development.md:90-97](), [docs/local-development.md:135-142](), [docs/local-development.md:177-183]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/RELEASE-PROCESS.md](.github/workflows/RELEASE-PROCESS.md)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release-trigger.yml](.github/workflows/release-trigger.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This page documents the automated release process for Spec Kit, including version tagging, the split workflow architecture, and version synchronization between the codebase and git tags.

## Overview

The release pipeline is split into two distinct GitHub Actions workflows to ensure version consistency. This architecture guarantees that git tags always point to a commit where the `pyproject.toml` file already contains the correct version, preventing "version drift" where tags point to commits with outdated metadata.

| Workflow | File | Trigger | Responsibility |
|:---|:---|:---|:---|
| **Release Trigger** | `release-trigger.yml` | Manual (`workflow_dispatch`) | Versioning logic, `CHANGELOG.md` updates, tag creation, and PR generation. |
| **Release** | `release.yml` | Tag push (`v*`) | Generating release notes and publishing the GitHub Release. |

Sources: [.github/workflows/RELEASE-PROCESS.md:5-12](), [.github/workflows/release-trigger.yml:1-10](), [.github/workflows/release.yml:1-7](), [.github/workflows/RELEASE-PROCESS.md:184-191]()

---

## Release Pipeline Architecture

The following diagram illustrates the data flow from the manual trigger to the final published release.

**Release Pipeline — Workflow and Entity Interaction**

```mermaid
flowchart TD
    subgraph "Trigger Phase [.github/workflows/release-trigger.yml]"
        A["Actions UI\nworkflow_dispatch"] --> B["Determine version\n(Step: Determine version)"]
        B --> C{"Manual Input?"}
        C -- "No" --> D["Auto-increment Patch\n(v0.1.10 -> v0.1.11)"]
        C -- "Yes" --> E["Validate SemVer\n(X.Y.Z)"]
        D --> F["Create release branch\nchore/release-vX.Y.Z"]
        E --> F
        F --> G["Update pyproject.toml\n(sed version)"]
        F --> H["Update CHANGELOG.md\n(awk/git log)"]
        G --> I["Create and push tag\n(git tag -a)"]
        H --> I
        I --> J["Open pull request\n(gh pr create)"]
    end

    subgraph "Publication Phase [.github/workflows/release.yml]"
        I --> K["Trigger: push tags v*"]
        K --> L["Extract version from tag\n(GITHUB_REF)"]
        L --> M["Check if release already exists\n(gh release view)"]
        M -- "Not Exists" --> N["Generate release notes\n(git log --no-merges)"]
        N --> O["Create GitHub Release\n(gh release create)"]
    end
```

Sources: [.github/workflows/release-trigger.yml:29-171](), [.github/workflows/release.yml:20-88](), [.github/workflows/RELEASE-PROCESS.md:99-132]()

---

## Release Trigger Workflow

**File**: [.github/workflows/release-trigger.yml]()

This workflow manages the "pre-release" state. It is responsible for incrementing versions and ensuring the repository state matches the intended release metadata before the tag is ever cut.

### Versioning Logic
The workflow determines the next version based on user input or the existing git history:
1. **Manual**: Users can provide a specific version (e.g., `0.1.11`). The workflow strips any `v` prefix and validates the format against `^[0-9]+\.[0-9]+\.[0-9]+$`. [.github/workflows/release-trigger.yml:34-44]()
2. **Auto-increment**: If no version is provided, it fetches the latest tag using `git describe --tags --abbrev=0` (defaulting to `v0.0.0`) and increments the **patch** version. [.github/workflows/release-trigger.yml:46-64]()

Sources: [.github/workflows/release-trigger.yml:34-64]()

### CHANGELOG Automation
The workflow automatically updates `CHANGELOG.md` by:
1. Identifying the previous tag using `git tag -l 'v*' --sort=-version:refname`. [.github/workflows/release-trigger.yml:92-92]()
2. Extracting all non-merge commit messages since that tag using `git log --oneline "$PREVIOUS_TAG"..HEAD --no-merges`. [.github/workflows/release-trigger.yml:97-97]()
3. Inserting a new entry below the marker comment `<!-- insert new changelog below this comment -->` using `awk`. [.github/workflows/release-trigger.yml:112-113]()

Sources: [.github/workflows/release-trigger.yml:84-118]()

### Post-Tag Synchronization
After pushing the release tag, the workflow performs maintenance to keep `main` healthy:
1. **Bump to dev version**: It immediately updates `pyproject.toml` to the next development iteration (e.g., `0.1.12.dev0`) so that development installs are clearly marked. [.github/workflows/release-trigger.yml:142-156]()
2. **Open pull request**: It creates a PR to merge the release branch (containing the version bump and changelog) back into `main`. [.github/workflows/release-trigger.yml:158-171]()

Sources: [.github/workflows/release-trigger.yml:142-171]()

---

## Release Workflow

**File**: [.github/workflows/release.yml]()

This workflow is triggered automatically whenever a tag starting with `v` is pushed. [.github/workflows/release.yml:4-6]()

### Implementation Details

**Natural Language to Code Entity Mapping**

```mermaid
flowchart LR
    subgraph "GitHub Action: Create Release [.github/workflows/release.yml]"
        Step1["Extract version from tag"] --- Code1["VERSION=${GITHUB_REF#refs/tags/}"]
        Step2["Check if release already exists"] --- Code2["gh release view $VERSION"]
        Step3["Generate release notes"] --- Code3["git log --oneline --no-merges $PREVIOUS_TAG..HEAD"]
        Step4["Create GitHub Release"] --- Code4["gh release create $VERSION --notes-file"]
    end
    
    Code1 -.->|used by| Code2
    Code1 -.->|used by| Code4
    Code3 -.->|outputs to| File1["release_notes.md"]
    File1 -.->|read by| Code4
```

Sources: [.github/workflows/release.yml:20-88]()

### Release Notes Generation
The workflow generates a `release_notes.md` file dynamically:
- It includes a standard installation block using `uv tool install` pointing to the specific git tag. [.github/workflows/release.yml:68-71]()
- It appends a "What's Changed" section containing the commit log since the last tag. [.github/workflows/release.yml:75-77]()
- If no previous tag is found, it defaults to the last 20 commits or the entire history if the commit count is small. [.github/workflows/release.yml:54-63]()

Sources: [.github/workflows/release.yml:41-78]()

---

## CI/CD Infrastructure

Beyond release-specific workflows, the project maintains several quality gates:

*   **Linting**: Uses `markdownlint-cli2` for documentation and `shellcheck` for shell scripts in the repository. [.github/workflows/lint.yml:39-56]()
*   **Security**: Runs CodeQL analysis for Actions and Python on every push to `main`. [.github/workflows/codeql.yml:1-32]()
*   **Documentation**: Deploys DocFX documentation to GitHub Pages when changes occur in the `docs/` directory. [.github/workflows/docs.yml:1-69]()

Sources: [.github/workflows/lint.yml](), [.github/workflows/codeql.yml](), [.github/workflows/docs.yml]()

---

## Troubleshooting

- **Duplicate Tags**: The `release-trigger` workflow checks for existing tags and will fail early if a collision is detected to prevent overwriting history. [.github/workflows/release-trigger.yml:66-71]()
- **Release Trigger PAT**: The `release-trigger.yml` requires a `RELEASE_PAT` (Personal Access Token) because the default `GITHUB_TOKEN` cannot trigger the subsequent `release.yml` workflow when it pushes a tag. [.github/workflows/release-trigger.yml:22]()

Sources: [.github/workflows/release-trigger.yml:22](), [.github/workflows/release-trigger.yml:66-71]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/aw/actions-lock.json](.github/aw/actions-lock.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/RELEASE-PROCESS.md](.github/workflows/RELEASE-PROCESS.md)
- [.github/workflows/add-community-bundle.lock.yml](.github/workflows/add-community-bundle.lock.yml)
- [.github/workflows/add-community-extension.lock.yml](.github/workflows/add-community-extension.lock.yml)
- [.github/workflows/add-community-extension.md](.github/workflows/add-community-extension.md)
- [.github/workflows/add-community-preset.lock.yml](.github/workflows/add-community-preset.lock.yml)
- [.github/workflows/add-community-preset.md](.github/workflows/add-community-preset.md)
- [.github/workflows/bug-assess.lock.yml](.github/workflows/bug-assess.lock.yml)
- [.github/workflows/bug-assess.md](.github/workflows/bug-assess.md)
- [.github/workflows/bug-fix.lock.yml](.github/workflows/bug-fix.lock.yml)
- [.github/workflows/bug-fix.md](.github/workflows/bug-fix.md)
- [.github/workflows/bug-test.lock.yml](.github/workflows/bug-test.lock.yml)
- [.github/workflows/bug-test.md](.github/workflows/bug-test.md)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/feature-assess.lock.yml](.github/workflows/feature-assess.lock.yml)
- [.github/workflows/feature-assess.md](.github/workflows/feature-assess.md)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/release-trigger.yml](.github/workflows/release-trigger.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [tests/test_github_workflows.py](tests/test_github_workflows.py)

</details>



This document describes the GitHub Actions workflows that automate the build, test, release, and community catalog management processes for Spec Kit. It covers the core CI/CD pipeline, security auditing, and the automated handling of community-submitted extensions, presets, and bundles.

---

## Workflow Overview

Spec Kit utilizes a comprehensive set of GitHub Actions workflows to maintain code quality and automate the lifecycle of the toolkit and its ecosystem.

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| **Release Trigger** | [.github/workflows/release-trigger.yml]() | Manual | Manages version bumping, CHANGELOG updates, and tag creation |
| **Create Release** | [.github/workflows/release.yml]() | Tag `v*` | Generates release notes and creates GitHub Releases |
| **Publish to PyPI** | [.github/workflows/publish-pypi.yml]() | Manual | Builds and uploads the package to PyPI using `uv` |
| **Test & Lint Python** | [.github/workflows/test.yml]() | Push `main`, PR | Runs `ruff` linting and `pytest` across Python 3.13-3.14 |
| **Security Audit** | [.github/workflows/security.yml]() | Push, PR, Cron | Audits dependencies using `pip-audit` and `uv` |
| **Community Catalog** | `add-community-*.lock.yml` | Issue Labeled | Automates validation and PR creation for community submissions |
| **Lint** | [.github/workflows/lint.yml]() | Push `main`, PR | Validates Markdown files and Shell scripts |
| **Docs** | [.github/workflows/docs.yml]() | Push `main` (docs/), Manual | Builds and deploys DocFX documentation to GitHub Pages |
| **CodeQL** | [.github/workflows/codeql.yml]() | Push `main`, PR | Performs static analysis for Python and Actions |
| **Feature Assess** | [.github/workflows/feature-assess.lock.yml]() | Issue Labeled | Agentic pipeline for automated feature request assessment |

Sources: [.github/workflows/release-trigger.yml:3-9](), [.github/workflows/release.yml:3-6](), [.github/workflows/test.yml:6-10](), [.github/workflows/security.yml:6-13](), [.github/workflows/add-community-extension.lock.yml:51-56](), [.github/workflows/docs.yml:4-12](), [.github/workflows/codeql.yml:3-7](), [.github/workflows/feature-assess.lock.yml:51-57]()

---

## Release Process

The release process is split into two primary workflows to ensure version consistency between `pyproject.toml` and git tags, followed by an optional manual publishing step.

### Release Execution Flow

```mermaid
graph TD
    "Manual_Dispatch"["Manual Dispatch (release-trigger.yml)"] --> "Determine_Version"["Determine Version (Auto-patch or Manual)"]
    "Determine_Version" --> "Update_Files"["Update pyproject.toml & CHANGELOG.md"]
    "Update_Files" --> "Tag_Push"["Create & Push v* Tag"]
    "Tag_Push" --> "Release_WF"["Trigger release.yml (Tag Push)"]
    
    subgraph "Release_Workflow" [".github/workflows/release.yml"]
        "Release_WF" --> "Checkout_Tag"["actions/checkout (fetch-depth: 0)"]
        "Checkout_Tag" --> "Gen_Notes"["Generate release_notes.md from git log"]
        "Gen_Notes" --> "GH_Release"["gh release create (GitHub Release)"]
    end
    
    "Tag_Push" --> "Open_PR"["Open PR to merge version bump to main"]
    "GH_Release" --> "PyPI_Manual"["Manual Dispatch (publish-pypi.yml)"]
```

**Diagram: Split Release Pipeline Architecture**

### Release Trigger Workflow
The `release-trigger.yml` workflow handles the transition from manual intent to code updates:
1. **Version Determination**: If no version is provided via `github.event.inputs.version`, it auto-increments the patch version based on the latest tag retrieved via `git describe` [[.github/workflows/release-trigger.yml:32-64]]().
2. **File Synchronization**: It uses `sed` to update the `version` field in `pyproject.toml` [[.github/workflows/release-trigger.yml:81]]() and `awk` to inject new entries into `CHANGELOG.md` after the specific marker comment `<!-- insert new changelog below this comment -->` [[.github/workflows/release-trigger.yml:112-113]]().
3. **Tagging**: Creates a signed tag and pushes it along with a new branch `chore/release-vX.Y.Z` [[.github/workflows/release-trigger.yml:135-141]]().
4. **Dev Versioning**: Immediately bumps `pyproject.toml` to a `.dev0` version to ensure development installs are distinct [[.github/workflows/release-trigger.yml:143-156]]().

### Release Workflow
The `release.yml` workflow is triggered by the tag push [[.github/workflows/release.yml:3-6]]().
1. **Changelog Extraction**: It finds the previous tag using `git tag -l 'v*' --sort=-version:refname` [[.github/workflows/release.yml:48]]().
2. **Commit Log**: It retrieves all non-merge commits between the previous tag and `HEAD` to populate the "What's Changed" section of the release notes [[.github/workflows/release.yml:62-77]]().
3. **GitHub Release**: It creates the GitHub Release via `gh release create`, setting the title and attaching the generated notes [[.github/workflows/release.yml:84-86]]().

Sources: [.github/workflows/release-trigger.yml:29-178](), [.github/workflows/release.yml:20-88]()

---

## Python Testing and Quality Assurance

The `Test & Lint Python` workflow ensures code quality and compatibility across supported Python versions using the `uv` package manager.

### Testing Execution Flow

```mermaid
graph TD
    subgraph "Lint_Job" ["ruff"]
        "Lint_Checkout"["Checkout"] --> "Install_uv_Lint"["Install uv"]
        "Install_uv_Lint" --> "Python_3_14_Lint"["Set up Python 3.14"]
        "Python_3_14_Lint" --> "Ruff_Check"["uvx ruff check src tests"]
    end

    subgraph "Test_Job" ["pytest"]
        "OS_Matrix"["Matrix: ubuntu, windows, macos"] --> "Py_Matrix"["Matrix: 3.13, 3.14"]
        "Py_Matrix" --> "Test_Checkout"["Checkout"]
        "Test_Checkout" --> "Install_uv_Test"["Install uv"]
        "Install_uv_Test" --> "Sync_Deps"["uv sync --extra test"]
        "Sync_Deps" --> "Pytest_Run"["uv run pytest"]
    end
```

**Diagram: Python CI Pipeline**

The workflow utilizes `astral-sh/setup-uv` for high-performance dependency management [[.github/workflows/test.yml:18-19]](). The `pytest` job runs in parallel across a matrix of OS types and Python versions [[.github/workflows/test.yml:30-34]]().

### Platform-Specific Testing
On Windows, the test suite includes specific logic to handle Bash-based tests. The workflow documentation notes that `bash` tests auto-skip unless Git-for-Windows (MSYS2/MINGW) is detected, as the WSL launcher cannot handle native Windows paths in test fixtures [[.github/workflows/test.yml:50-53]]().

Sources: [.github/workflows/test.yml:12-55]()

---

## Community Catalog Automation

Spec Kit uses specialized "locked" workflows (powered by `gh-aw`) to process community submissions for extensions, presets, and bundles.

### Community Submission Flow

```mermaid
graph TD
    "Issue_Created"["Community Issue Created"] --> "Label_Added"["Label Added (e.g., extension-submission)"]
    "Label_Added" --> "AW_Workflow"["gh-aw Workflow Triggered"]
    
    subgraph "Automation_Logic" ["Automation (add-community-*.lock.yml)"]
        "AW_Workflow" --> "Sanitize"["Sanitize Issue Body"]
        "Sanitize" --> "Validate"["Validate Manifest (extension.yml/preset.yml/bundle.yml)"]
        "Validate" --> "Clone_Repo"["Clone Community Repository"]
        "Clone_Repo" --> "Update_Catalog"["Add to catalog.community.json"]
    end
    
    "Update_Catalog" --> "Open_Maintainer_PR"["Open PR for Maintainer Review"]
```

**Diagram: Community Catalog Automation Flow**

### Supported Submission Types
- **Extensions**: Triggered by the `extension-submission` label [[.github/workflows/add-community-extension.lock.yml:74]]().
- **Presets**: Triggered by the `preset-submission` label [[.github/workflows/add-community-preset.lock.yml:74]]().
- **Bundles**: Triggered by the `bundle-submission` label [[.github/workflows/add-community-bundle.lock.yml:26]]().

These workflows utilize a secure environment with firewall agents and API proxies to safely interact with community repositories and the Spec Kit catalog [[.github/workflows/add-community-extension.lock.yml:2-3]]().

Sources: [.github/workflows/add-community-extension.lock.yml:1-100](), [.github/workflows/add-community-preset.lock.yml:1-100](), [.github/workflows/add-community-bundle.lock.yml:1-26]()

---

## Agentic Workflows (gh-aw)

Spec Kit integrates `gh-aw` (GitHub Actions Agentic Workflows) to automate complex SDD tasks like feature assessment and bug triaging.

### Feature Assessment Architecture

```mermaid
graph TD
    "Issue_Labeled"["Issue Labeled: feature-assess"] --> "Runner_Provision"["Runner Provisioning (Steps 40-59)"]
    
    subgraph "Provisioning_Steps" ["feature-assess.md / feature-assess.lock.yml"]
        "Runner_Provision" --> "Install_uv"["setup-uv"]
        "Install_uv" --> "Install_CLI"["uv pip install --system ."]
        "Install_CLI" --> "Init_Spec"["specify init --integration copilot"]
        "Init_Spec" --> "Add_Assess"["specify extension add assess"]
    end
    
    "Add_Assess" --> "Agent_Active"["Copilot Agent Activation"]
    
    subgraph "Agent_Pipeline" ["Assess Pipeline (Step 141)"]
        "Agent_Active" --> "Intake"["intake"]
        "Intake" --> "Research"["research"]
        "Research" --> "Define"["define"]
        "Define" --> "Shape"["shape"]
        "Shape" --> "Decide"["decide"]
    end
    
    "Decide" --> "Verdict"["Post Verdict Comment & Labels"]
```

**Diagram: Agentic Feature Assessment Workflow**

The `feature-assess.md` definition provides the natural language instructions for the agent [[.github/workflows/feature-assess.md:74-81]](), while the `feature-assess.lock.yml` contains the compiled, secure execution plan [[.github/workflows/feature-assess.lock.yml:2-3]](). The workflow follows a strict URL safety policy, treating all fetched content as untrusted data [[.github/workflows/feature-assess.md:161-165]]().

Sources: [.github/workflows/feature-assess.md:39-165](), [.github/workflows/feature-assess.lock.yml:1-106]()

---

## Security and Maintenance

### Security Auditing
The `Security Audit` workflow [[.github/workflows/security.yml:1]]() performs two types of checks:
1. **Committed Requirements Audit**: Runs on every push/PR. It verifies that the `security-audit-requirements.txt` is current using `check_security_requirements.py` [[.github/workflows/security.yml:39]]() and then audits it using `pip-audit` with hash verification [[.github/workflows/security.yml:42]]().
2. **Scheduled Live Resolution**: Runs weekly on a matrix of OS and Python versions [[.github/workflows/security.yml:48-52]](). It performs a fresh `uv pip compile` to surface advisories in wheels that might only appear on specific interpreters [[.github/workflows/security.yml:73-75]]().

### Static Analysis and Linting
- **CodeQL**: Analyzes `python` and `actions` code for vulnerabilities [[.github/workflows/codeql.yml:19]]().
- **Markdownlint**: Validates documentation formatting, excluding community extensions [[.github/workflows/lint.yml:39-44]]().
- **Shellcheck**: Scans shell scripts for bugs with `--severity=error` [[.github/workflows/lint.yml:55-56]]().
- **Bash Portability**: Specifically rejects Bash 4+ features (like `${VAR^^}`) to ensure compatibility with macOS Bash 3.2 [[.github/workflows/lint.yml:62-70]]().

Sources: [.github/workflows/security.yml:16-78](), [.github/workflows/lint.yml:11-69](), [.github/workflows/codeql.yml:1-32]()

---

## Documentation Deployment

The documentation workflow builds and deploys DocFX documentation to GitHub Pages whenever changes are pushed to the `docs/` directory [[.github/workflows/docs.yml:4-9]]().

### Documentation Build Architecture

```mermaid
graph TB
    subgraph "Build_Phase" ["Build Phase"]
        "DocFX_Config"["docs/docfx.json"]
        "MD_Docs"["docs/*.md"]
        
        "DocFX_Config" --> "DocFX_Tool"["DocFX Tool (dotnet)"]
        "MD_Docs" --> "DocFX_Tool"
        
        "DocFX_Tool" --> "Site_Artifact"["docs/_site/ (Artifact)"]
    end

    subgraph "Deployment_Phase" ["Deployment Phase"]
        "Site_Artifact" --> "GH_Pages"["GitHub Pages"]
    end
```

**Diagram: DocFX Build and Deploy Process**

The workflow uses .NET 8.x to run the DocFX tool [[.github/workflows/docs.yml:37-43]](). It builds the site from the `docs/` directory [[.github/workflows/docs.yml:47-48]]() and uploads the resulting `_site` folder as a Pages artifact [[.github/workflows/docs.yml:53-56]]().

Sources: [.github/workflows/docs.yml:26-69]()

---

# Page: Package Build System

# Package Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/RELEASE-PROCESS.md](.github/workflows/RELEASE-PROCESS.md)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release-trigger.yml](.github/workflows/release-trigger.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [src/specify_cli/integrations/manifest.py](src/specify_cli/integrations/manifest.py)
- [src/specify_cli/shared_infra.py](src/specify_cli/shared_infra.py)
- [tests/integrations/test_manifest.py](tests/integrations/test_manifest.py)

</details>



The Package Build System is responsible for generating pre-built template packages for all supported AI agents during the release process. This system transforms generic command templates into agent-specific formats and directory structures, producing over 60 individual ZIP packages (30+ agents × 2 shell types) that users download during `specify init`.

For information about triggering the build process, see [Release Process](13.2)(). For the overall CI/CD infrastructure, see [CI/CD Workflows](13.3)().

## Overview

The build system is centered around the release automation logic (traditionally `create-release-packages.sh` in build environments) and the internal `_install_shared_infra` pipeline, which:

1.  Reads generic command templates from `templates/commands/*.md`.
2.  Processes each template through a placeholder replacement pipeline.
3.  Generates agent-specific command files in their required formats (Markdown, TOML, or Skills).
4.  Creates appropriate directory structures based on the `INTEGRATION_REGISTRY` metadata.
5.  Packages everything into versioned ZIP archives or bundles them into the Python wheel via `pyproject.toml` [pyproject.toml:29-54]().

This approach ensures consistent output across all agent variants and allows `specify init` to work without network access by using the bundled `core_pack` [pyproject.toml:30-31]().

**Sources:** [src/specify_cli/shared_infra.py:1-11](), [pyproject.toml:29-54]()

## Build Matrix Architecture

The build system operates on a multi-dimensional matrix defined by the supported integrations and shell types.

### Matrix Mapping (Natural Language to Code Entities)

```mermaid
graph TB
    subgraph "Build Matrix (Release Automation)"
        ReleaseWF[".github/workflows/release.yml"]
        
        ReleaseWF --> AgentDim["Agent Dimension<br/>(INTEGRATION_REGISTRY)"]
        ReleaseWF --> ShellDim["Shell Dimension<br/>(sh, ps, py)"]
        
        AgentDim --> A1["claude"]
        AgentDim --> A2["gemini"]
        AgentDim --> A7["zed"]
        AgentDim --> A25["hermes"]
        AgentDim --> A26["commandcode"]
        AgentDim --> AN["... (30+ total)"]
        
        ShellDim --> S1["sh (Bash)"]
        ShellDim --> S2["ps (PowerShell)"]
        ShellDim --> S3["py (Python)"]
        
        A1 --> Combo1["claude-sh"]
        A1 --> Combo2["claude-ps"]
        
        Combo1 --> ZIP1["spec-kit-template-claude-sh-vX.Y.Z.zip"]
    end
    
    ZIP1 --> Total["Total: 60+ ZIP packages"]
```

**Matrix Configuration:**

| Dimension | Values | Source |
|-----------|--------|--------|
| Agents | 30+ variants (e.g., Claude, Gemini, Zed, Hermes, Command Code) | [.github/workflows/release.yml:88]() |
| Shell Types | 3 variants (`sh`, `ps`, `py`) | [.github/workflows/release.yml:88]() |
| Total Packages | 60+ | ~30 × 2 (Standard variants) |

**Sources:** [.github/workflows/release.yml:88](), [.github/workflows/release.yml:88]()

## Template Processing Pipeline

The `IntegrationManifest` and `shared_infra.py` utilities implement the transformation pipeline to convert generic Markdown templates into agent-specific artifacts.

### Transformation Logic (Code Entity Flow)

```mermaid
graph LR
    subgraph "Input (templates/commands/*.md)"
        Template["Markdown Source"]
    end
    
    subgraph "Template Pipeline (shared_infra.py)"
        Template --> Parse["Parse YAML Frontmatter"]
        Parse --> ExtractBody["Extract: Body content"]
        
        ExtractBody --> ReplaceCmd["Replace __SPECKIT_COMMAND_NAME__"]
        
        ReplaceCmd --> StripFront["Strip Frontmatter"]
        
        StripFront --> ReplaceArgs["Replace {ARGS}"]
        ReplaceArgs --> ReplaceAgentName["Replace __AGENT__"]
    end
    
    subgraph "Output Formatting (Manifest Recording)"
        ReplaceAgentName --> Manifest["IntegrationManifest.record_file"]
        Manifest --> Write["Write to Project Path"]
    end
```

**Sources:** [src/specify_cli/integrations/manifest.py:142-167](), [src/specify_cli/shared_infra.py:137-156]()

### Placeholder Replacement

The system replaces several types of placeholders during template processing to adapt to the target agent's environment:

| Placeholder | Replacement | Source |
|-------------|-------------|--------|
| `__SPECKIT_COMMAND_<NAME>__` | Resolved using integration-specific separators | [src/specify_cli/integrations/manifest.py:104-128]() |
| `{ARGS}` | Agent-specific argument format (e.g., `$ARGUMENTS`, `{{args}}`) | [src/specify_cli/integrations/manifest.py:142-152]() |
| `__AGENT__` | The integration `key` (e.g. `claude`, `gemini`) | [src/specify_cli/integrations/manifest.py:122-122]() |

**Sources:** [src/specify_cli/integrations/manifest.py:104-128](), [src/specify_cli/shared_infra.py:111-134]()

## Agent-Specific Build Logic

The build process implements specialized logic for each agent's directory structure and file format requirements, governed by the `IntegrationManifest` which ensures files are placed correctly relative to the project root [src/specify_cli/integrations/manifest.py:136-138]().

### Integrity Verification

During the build and installation process, the system uses `verify_archive_sha256` to ensure the integrity of downloaded or processed artifacts. It uses `hmac.compare_digest` for constant-time comparison to prevent timing attacks [src/specify_cli/shared_infra.py:91-99]().

**Sources:** [src/specify_cli/shared_infra.py:42-99]()

## Script Variant Filtering

The build system bundles scripts based on the user's environment. The `shared_scripts_source` function resolves the location of these scripts within the `core_pack` or repository root [src/specify_cli/shared_infra.py:148-156]().

*   **Bash Scripts:** Located in `scripts/bash/`.
*   **PowerShell Scripts:** Located in `scripts/powershell/`.
*   **Python Scripts:** Located in `scripts/python/`.

**Sources:** [src/specify_cli/shared_infra.py:148-156](), [pyproject.toml:40-42]()

## Build Directory Structure (Core Pack)

The `pyproject.toml` file defines the `core_pack` structure, which is the "source of truth" for the files bundled within the `specify-cli` Python package [pyproject.toml:29-54]().

```mermaid
graph TB
    CorePack["specify_cli/core_pack/"]
    
    CorePack --> Templates["templates/"]
    Templates --> T1["spec-template.md"]
    Templates --> T2["plan-template.md"]
    
    CorePack --> Scripts["scripts/"]
    Scripts --> Bash["bash/"]
    Scripts --> PS["powershell/"]
    Scripts --> PY["python/"]
    
    CorePack --> Ext["extensions/"]
    Ext --> E1["git/"]
    Ext --> E2["agent-context/"]
```

**Sources:** [pyproject.toml:29-54](), [src/specify_cli/shared_infra.py:137-145]()

## Version Synchronization

The build system utilizes strict validation during the release process to ensure the version string is synchronized:

1.  **`pyproject.toml`**: The primary version definition [pyproject.toml:3-3]().
2.  **`CHANGELOG.md`**: Updated via the `Release Trigger` workflow using `sed` to update the version string [.github/workflows/release-trigger.yml:81-82]().
3.  **Git Tags**: Extracted during the release workflow to label artifacts [.github/workflows/release.yml:20-24]().
4.  **Integration Manifests**: Record the version of the CLI that performed the installation [src/specify_cli/integrations/manifest.py:128-128]().

**Sources:** [pyproject.toml:3-3](), [.github/workflows/release-trigger.yml:79-83](), [.github/workflows/release.yml:20-24](), [src/specify_cli/integrations/manifest.py:128-128]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/agent_request.yml](.github/ISSUE_TEMPLATE/agent_request.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/community/walkthroughs.md](docs/community/walkthroughs.md)
- [docs/guides/evolving-specs.md](docs/guides/evolving-specs.md)
- [docs/guides/existing-projects.md](docs/guides/existing-projects.md)
- [docs/install/pypi.md](docs/install/pypi.md)
- [docs/installation.md](docs/installation.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/reference/extensions.md](docs/reference/extensions.md)
- [docs/reference/integrations.md](docs/reference/integrations.md)
- [docs/reference/workflows.md](docs/reference/workflows.md)
- [docs/toc.yml](docs/toc.yml)
- [docs/upgrade.md](docs/upgrade.md)
- [extensions/agent-context/agent-context-defaults.json](extensions/agent-context/agent-context-defaults.json)
- [integrations/catalog.json](integrations/catalog.json)
- [pyproject.toml](pyproject.toml)
- [src/specify_cli/__init__.py](src/specify_cli/__init__.py)
- [src/specify_cli/agents.py](src/specify_cli/agents.py)
- [src/specify_cli/events.py](src/specify_cli/events.py)
- [src/specify_cli/extensions/__init__.py](src/specify_cli/extensions/__init__.py)
- [src/specify_cli/extensions/_commands.py](src/specify_cli/extensions/_commands.py)
- [src/specify_cli/integrations/__init__.py](src/specify_cli/integrations/__init__.py)
- [src/specify_cli/integrations/vibe/__init__.py](src/specify_cli/integrations/vibe/__init__.py)
- [src/specify_cli/presets/__init__.py](src/specify_cli/presets/__init__.py)
- [src/specify_cli/presets/_commands.py](src/specify_cli/presets/_commands.py)
- [src/specify_cli/workflows/_commands.py](src/specify_cli/workflows/_commands.py)
- [src/specify_cli/workflows/base.py](src/specify_cli/workflows/base.py)
- [src/specify_cli/workflows/catalog.py](src/specify_cli/workflows/catalog.py)
- [src/specify_cli/workflows/engine.py](src/specify_cli/workflows/engine.py)
- [src/specify_cli/workflows/overlays/__init__.py](src/specify_cli/workflows/overlays/__init__.py)
- [src/specify_cli/workflows/overlays/_commands.py](src/specify_cli/workflows/overlays/_commands.py)
- [src/specify_cli/workflows/overlays/composer.py](src/specify_cli/workflows/overlays/composer.py)
- [src/specify_cli/workflows/overlays/layer_sources.py](src/specify_cli/workflows/overlays/layer_sources.py)
- [src/specify_cli/workflows/overlays/merge.py](src/specify_cli/workflows/overlays/merge.py)
- [src/specify_cli/workflows/overlays/schema.py](src/specify_cli/workflows/overlays/schema.py)
- [src/specify_cli/workflows/steps/gate/__init__.py](src/specify_cli/workflows/steps/gate/__init__.py)
- [src/specify_cli/workflows/steps/shell/__init__.py](src/specify_cli/workflows/steps/shell/__init__.py)
- [tests/integrations/test_events.py](tests/integrations/test_events.py)
- [tests/integrations/test_integration_vibe.py](tests/integrations/test_integration_vibe.py)
- [tests/integrations/test_registry.py](tests/integrations/test_registry.py)
- [tests/test_agent_config_consistency.py](tests/test_agent_config_consistency.py)
- [tests/test_extension_skills.py](tests/test_extension_skills.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_presets.py](tests/test_presets.py)
- [tests/test_workflow_run_without_project.py](tests/test_workflow_run_without_project.py)
- [tests/test_workflows.py](tests/test_workflows.py)
- [tests/workflows/test_overlay_commands.py](tests/workflows/test_overlay_commands.py)
- [tests/workflows/test_overlay_layer_sources.py](tests/workflows/test_overlay_layer_sources.py)
- [tests/workflows/test_overlay_merge.py](tests/workflows/test_overlay_merge.py)
- [tests/workflows/test_overlay_schema.py](tests/workflows/test_overlay_schema.py)
- [workflows/PUBLISHING.md](workflows/PUBLISHING.md)
- [workflows/README.md](workflows/README.md)
- [workflows/speckit/workflow.yml](workflows/speckit/workflow.yml)

</details>



This page provides definitions for codebase-specific terminology, jargon, and domain concepts used throughout the Spec Kit project. It is intended to help onboarding engineers navigate the Spec-Driven Development (SDD) workflow and the underlying system architecture.

## Core Concepts

### Spec-Driven Development (SDD)
A methodology where specifications are treated as executable artifacts rather than static documentation. The workflow follows a specific phase progression: `constitution` → `specify` → `plan` → `tasks` → `implement` [README.md:55-58](), [README.md:71-77]().

### Slash Commands
The primary interface for AI agents to interact with Spec Kit. These are defined as Markdown, TOML, or YAML templates that instruct the agent to execute specific scripts or update files. These commands are typically prefixed with `/speckit.` [README.md:93-95](), [AGENTS.md:144-147]().
*   **Code Pointer**: `templates/commands/` [pyproject.toml:39-39]().

### Feature Directory
A specific subdirectory within `specs/` dedicated to a single feature or bug fix. It contains the `spec.md`, `plan.md`, and `tasks.md` files for that feature.
*   **Naming Convention**: Prefixed with a sequential number or timestamp depending on the `feature_numbering` configuration in `init-options.json` [src/specify_cli/_init_options.py:83]().

---

## Technical Terminology

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Agent Config** | A registry of supported AI agents and their specific configuration (paths, command formats). | `AGENT_CONFIG` in [src/specify_cli/_agent_config.py:56]() |
| **Core Pack** | A bundle of core templates and scripts embedded within the `specify-cli` wheel for air-gapped usage. | `core_pack/` in [pyproject.toml:29-50]() |
| **Extension** | A modular package that adds new slash commands or lifecycle hooks. | `ExtensionManager` in [src/specify_cli/extensions/__init__.py:36-36]() |
| **Preset** | A collection of template overrides used to customize the SDD workflow for specific tech stacks. | `PresetManager` in [src/specify_cli/presets/__init__.py:33-33]() |
| **Integration** | The system that manages AI agent support, replacing the legacy `--ai` flag. | `INTEGRATION_REGISTRY` in [src/specify_cli/integrations/__init__.py:33-33]() |
| **Catalog** | A system (stackable) that lists available extensions, presets, or workflows for discovery. | `CatalogStackBase` [src/specify_cli/extensions/__init__.py:45-45]() |
| **Workflow** | A multi-step, resumable automation pipeline system introduced in v0.7.0. | `WorkflowEngine` [src/specify_cli/workflows/engine.py:1-9]() |
| **Bundle** | A versioned package composing extensions, presets, and workflows into role-oriented stacks. | `BundleManifest` [pyproject.toml:54-54]() |
| **Auth Registry** | System for managing authentication (GitHub, Azure) for private catalogs. | `AUTH_REGISTRY` in [src/specify_cli/_version.py:72-73]() |
| **Assess Pipeline** | An opt-in workflow extension for vetting ideas before committing to code. | `extensions/assess` [pyproject.toml:46-46]() |
| **Bug Extension** | A bundled extension providing an `assess` -> `fix` -> `test` cycle for defect remediation. | `extensions/bug` [pyproject.toml:47-47]() |

---

## System Architecture

The following diagrams illustrate the relationship between the Natural Language Space (the user/agent interaction) and the Code Entity Space (the implementation).

### Workflow and CLI Execution Flow
"Natural Language Space" (Slash Commands) to "Code Entity Space" (Scripts/Templates)

```mermaid
graph TD
  subgraph "Natural Language Space (AI Agent Interface)"
    A["/speckit.specify"]
    B["/speckit.tasks"]
    C["/speckit.implement"]
  end

  subgraph "Code Entity Space (System Implementation)"
    direction TB
    A -->|"Triggers Template"| T1["templates/commands/specify.md"]
    B -->|"Triggers Template"| T2["templates/commands/tasks.md"]
    C -->|"Triggers Template"| T3["templates/commands/implement.md"]
    
    T1 -->|"Resolves via"| PR["PresetResolver"]
    
    subgraph "CLI Entry Point"
        CE1["src/specify_cli/__init__.py"]
        CE2["app = typer.Typer()"]
    end
    
    CE1 --> CE2
    CE2 -->|"Command: init"| INIT["src/specify_cli/shared_infra.py"]
    CE2 -->|"Command: workflow"| WF["src/specify_cli/workflows/engine.py"]
  end

  PR -->|"Locates"| ST["spec-template.md"]
  WF -->|"Loads"| WFY["WorkflowDefinition"]
  WFY -->|"Executes"| SR["STEP_REGISTRY"]
```
**Sources**: [src/specify_cli/__init__.py:91-97](), [pyproject.toml:19-20](), [src/specify_cli/workflows/engine.py:37-41](), [src/specify_cli/presets/__init__.py:129-130](), [src/specify_cli/workflows/engine.py:136-144]()

---

## Extension & Integration Architecture

### Integration Registry
The `INTEGRATION_REGISTRY` is the single source of truth for all supported AI agents. Each agent is defined as a subpackage under `src/specify_cli/integrations/` [AGENTS.md:27-30]().

```mermaid
graph TD
  subgraph "Integration Hierarchy"
    BASE["IntegrationBase (src/specify_cli/integrations/base.py)"]
    MD["MarkdownIntegration"]
    TOML["TomlIntegration"]
    YAML["YamlIntegration"]
    SKILLS["SkillsIntegration"]
    
    BASE --> MD
    BASE --> TOML
    BASE --> YAML
    BASE --> SKILLS
  end

  subgraph "Concrete Implementations"
    MD -->|"Example"| KILO["KilocodeIntegration"]
    TOML -->|"Example"| GEM["GeminiIntegration"]
    SKILLS -->|"Example"| CLD["ClaudeIntegration"]
  end

  KILO -.->|"Uses"| IM["IntegrationManifest (manifest.py)"]
  GEM -.-> IM
  CLD -.-> IM
  
  IM -.->|"Saves to"| JSON[".specify/integrations/key.manifest.json"]
```
**Sources**: [AGENTS.md:27-45](), [AGENTS.md:51-67](), [AGENTS.md:77-85]()

---

## Domain Concepts

### Agent Context Management
The system for synchronizing project metadata (plans, tech stacks) into agent-specific context files like `CLAUDE.md` or `GEMINI.md` [src/specify_cli/_utils.py:63-64](), [AGENTS.md:23-23]().

### Integration Key
The unique identifier for an agent. For CLI-based integrations, this must match the executable name (e.g., `gemini`) so that system path checks work correctly [AGENTS.md:91-91]().

### Integration Format Types
The CLI distinguishes between agents that prefer command definitions in different formats:
*   **Markdown**: Standard `.md` command files [AGENTS.md:79-81]().
*   **TOML**: Structured `.toml` commands (e.g., Gemini) [AGENTS.md:82-82]().
*   **YAML**: Recipe-based formats (e.g., Goose) [AGENTS.md:83-83]().
*   **Skills**: Directory-based skill sets (e.g., Claude Code, Codex) [AGENTS.md:84-84]().

### Extension Hooks
Points in the command lifecycle where external scripts can be executed. Extensions declare these in `extension.yml` (e.g., `after_tasks`) [src/specify_cli/extensions/__init__.py:134-140]().

### Workflow Steps
Individual units of execution within a workflow. Built-in types include `command`, `shell`, `prompt`, `gate`, `if`, `switch`, `while`, `do-while`, `fan-out`, `fan-in`, and `init` [tests/test_workflows.py:109-112]().

### Runtime Events System
A layer that captures agent-native lifecycle events (e.g., `session_start`, `pre_tool_use`) and dispatches them to registered integration hooks [src/specify_cli/events.py:1-20]().

### Spec Persistence Models
*   **Flow-Forward**: Updates move from Spec -> Plan -> Tasks.
*   **Flow-Back**: Implementation learnings update the Spec.
*   **Living Spec**: The spec is the source of truth throughout the lifecycle [README.md:55-58]().

### Workflow Overlays
A system for dynamically modifying workflow definitions at runtime using `insert_after`, `replace`, or `remove` operations [src/specify_cli/workflows/engine.py:8-9]().

### v1.0.0 Milestone Context
Signifies the transition of Spec Kit from a stable framework to an adaptable toolkit where "stability moves from the shape of the code to the shape of the process" [README.md:24-30]().

**Sources**: [src/specify_cli/__init__.py:77-81](), [AGENTS.md:13-156](), [src/specify_cli/extensions/__init__.py:62-73](), [tests/test_workflows.py:98-113](), [src/specify_cli/workflows/engine.py:136-144](), [README.md:24-30]()