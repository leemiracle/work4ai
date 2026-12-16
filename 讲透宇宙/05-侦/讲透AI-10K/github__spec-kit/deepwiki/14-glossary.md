<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 14 Glossary · fetched 2026-11-19 -->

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