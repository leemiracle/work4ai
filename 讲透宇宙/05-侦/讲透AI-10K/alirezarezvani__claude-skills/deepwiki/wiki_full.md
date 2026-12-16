# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [business-growth/.claude-plugin/plugin.json](business-growth/.claude-plugin/plugin.json)
- [c-level-advisor/.claude-plugin/plugin.json](c-level-advisor/.claude-plugin/plugin.json)
- [c-level-advisor/CLAUDE.md](c-level-advisor/CLAUDE.md)
- [c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md](c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [engineering-team/.claude-plugin/plugin.json](engineering-team/.claude-plugin/plugin.json)
- [engineering/.claude-plugin/plugin.json](engineering/.claude-plugin/plugin.json)
- [finance/.claude-plugin/plugin.json](finance/.claude-plugin/plugin.json)
- [marketing-skill/.claude-plugin/plugin.json](marketing-skill/.claude-plugin/plugin.json)
- [mkdocs.yml](mkdocs.yml)
- [product-team/.claude-plugin/plugin.json](product-team/.claude-plugin/plugin.json)
- [project-management/.claude-plugin/plugin.json](project-management/.claude-plugin/plugin.json)
- [ra-qm-team/.claude-plugin/plugin.json](ra-qm-team/.claude-plugin/plugin.json)

</details>



The Claude Skills repository (`https://github.com/alirezarezvani/claude-skills`) is a modular, production-ready library containing **388 agent skills** organized across **20 domains**, backed by **727 stdlib-only Python automation tools**, **842 reference guides**, and **118 agents**. Designed for interoperability, the library integrates natively with **13 AI coding tools**—including Claude Code, OpenAI Codex, Gemini CLI, Cursor, Aider, Windsurf, OpenClaw, and Hermes Agent—through standardized `SKILL.md` packages and automated conversion pipelines.

Sources: [README.md:1-11](), [.claude-plugin/marketplace.json:1-13](), [CLAUDE.md:5-12]()

---

## High-Level Architecture and Design

The repository relies on a clean separation of concerns between distribution manifests, agent orchestration frameworks, self-contained skill packages, governance standards, and automation scripts. Each skill package adheres to a uniform file structure containing master playbooks (`SKILL.md`), executable Python CLI tools (`scripts/`), curated domain knowledge (`references/`), and user-facing templates (`assets/`). 

For comprehensive details on the layered architecture, distribution manifests (`plugin.json`), skill package internal layouts, and the precise distinctions between **skills**, **agents**, and **personas**, refer to [Architecture Overview](#1.1).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["User Prompt: 'Audit security & check code'"]
        NL2["User Prompt: 'Run C-level boardroom advisory'"]
    end

    subgraph "CodeEntitySpace"
        M1[".claude-plugin/marketplace.json"]
        M2[".codex-plugin/plugin.json"]
        S1["engineering-team/skills/skill-security-auditor/SKILL.md"]
        S2["engineering-team/skills/skill-security-auditor/scripts/audit_tool.py"]
        A1["c-level-agents/agents/cs-ceo-advisor.md"]
    end

    NL1 --> S1
    NL2 --> A1
    M1 -.register.-> S1
    M2 -.register.-> S1
    S1 --> S2
```
*Diagram 1: Bridging natural language requests to marketplace manifests (`.claude-plugin/marketplace.json`), skill execution paths (`SKILL.md`), and Python tools (`scripts/audit_tool.py`).*

Sources: [README.md:24-44](), [.claude-plugin/marketplace.json:1-14](), [CLAUDE.md:5-12]()

---

## Installation and Multi-Tool Support

Installing skills takes minutes across supported runtimes. Native integrations are provided for Claude Code via marketplace additions (`/plugin marketplace add`), OpenAI Codex via `npx agent-skills-cli`, Gemini CLI via `./scripts/gemini-install.sh`, and OpenClaw via bootstrap scripts. For other environments like Cursor, Aider, Windsurf, Kilo Code, OpenCode, Augment, and Antigravity, conversion scripts translate the canonical skill base into native editor rules and markdown instructions.

For step-by-step installation walkthroughs across all 13 platforms, manual installation notes, and Windows-specific configuration requirements (such as enabling symlinks and `PYTHONUTF8=1`), refer to [Quick Start and Installation](#1.2).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        U1["User Command: './scripts/install.sh --tool cursor'"]
        U2["User Command: '/plugin marketplace add alirezarezvani/claude-skills'"]
    end

    subgraph "CodeEntitySpace"
        SCRIPTS["scripts/convert.sh"]
        INSTALL["scripts/install.sh"]
        MARKET[" .claude-plugin/marketplace.json "]
        TARGET1[".cursor/rules/"]
        TARGET2["~/.claude/skills/"]
    end

    U1 --> SCRIPTS
    SCRIPTS --> INSTALL
    INSTALL --> TARGET1
    U2 --> MARKET
    MARKET --> TARGET2
```
*Diagram 2: Mapping user installation commands to repository conversion scripts (`scripts/convert.sh`), marketplace registers (`.claude-plugin/marketplace.json`), and target runtime directories (`.cursor/rules/` and `~/.claude/skills/`).*

Sources: [README.md:47-123](), [docs/getting-started.md:1-180]()

---

## Child Pages

- [Architecture Overview](#1.1) — Detailed breakdown of the 5-layer architecture, skill package directory conventions, plugin manifests, and the difference between skills, agents, and personas.
- [Quick Start and Installation](#1.2) — Complete installation guides for Claude Code, Codex, Gemini CLI, OpenClaw, Cursor, Aider, and auxiliary platforms, including Windows prerequisites.

Sources: [README.md:1-150](), [CLAUDE.md:1-25]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [GEMINI.md](GEMINI.md)
- [README.md](README.md)
- [agents/CLAUDE.md](agents/CLAUDE.md)
- [business-growth/.claude-plugin/plugin.json](business-growth/.claude-plugin/plugin.json)
- [c-level-advisor/.claude-plugin/plugin.json](c-level-advisor/.claude-plugin/plugin.json)
- [c-level-advisor/CLAUDE.md](c-level-advisor/CLAUDE.md)
- [c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md](c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [engineering-team/.claude-plugin/plugin.json](engineering-team/.claude-plugin/plugin.json)
- [engineering/.claude-plugin/plugin.json](engineering/.claude-plugin/plugin.json)
- [finance/.claude-plugin/plugin.json](finance/.claude-plugin/plugin.json)
- [marketing-skill/.claude-plugin/plugin.json](marketing-skill/.claude-plugin/plugin.json)
- [mkdocs.yml](mkdocs.yml)
- [product-team/.claude-plugin/plugin.json](product-team/.claude-plugin/plugin.json)
- [project-management/.claude-plugin/plugin.json](project-management/.claude-plugin/plugin.json)
- [ra-qm-team/.claude-plugin/plugin.json](ra-qm-team/.claude-plugin/plugin.json)
- [scripts/audit_skills.py](scripts/audit_skills.py)
- [scripts/check_dual_publish.py](scripts/check_dual_publish.py)

</details>



## Purpose and Scope

This page explains the architectural design of the Claude Skills repository (`https://github.com/alirezarezvani/claude-skills`), covering its multi-layered architecture, package layouts, `plugin.json` manifest structures, and the structural distinctions between skills, agents, and personas. 

The system provides 388 production-ready skill packages across 20 domains, backed by 727 stdlib-only Python tools, 842 reference guides, 118 agents, and 150 slash commands distributed across 99 marketplace plugins [README.md:3-17](), [.claude-plugin/marketplace.json:7-12](), [CLAUDE.md:5-9]().

Sources: [.claude-plugin/marketplace.json:7-12](), [README.md:3-17](), [CLAUDE.md:5-9]()

---

## Core Architectural Principles

The repository adheres to several core architectural rules designed to maintain modularity, portability, and zero external runtime dependencies:

| Principle | Implementation | Rationale |
|-----------|---------------|-----------|
| **Agent-Skill Separation** | Agents orchestrate via relative paths (`../../`), skills remain completely self-contained | Skills are portable across different AI coding tools, while agents provide domain-specific orchestration |
| **Skills as Products** | Each skill is a standalone directory containing `SKILL.md`, `scripts/`, `references/`, and `assets/` | Users can extract and deploy individual skill packages without inheriting unused code |
| **Algorithm over AI** | Python tools use deterministic code execution with zero ML/LLM API calls | Maintains speed, testability, platform independence, and budget safety |
| **Standard Library Only** | Python scripts rely strictly on the Python standard library (`argparse`, `json`, `re`, etc.) | Eliminates `pip` install requirements, making execution reliable across diverse host environments |
| **Documentation-Driven** | Living documentation (`SKILL.md`, `CLAUDE.md`) maintained alongside code | Ensures agents can discover, parse, and execute workflows accurately |

Sources: [README.md:24-34](), [CLAUDE.md:5-11](), [agents/CLAUDE.md:8-16]()

---

## Five-Layer Architecture

The codebase is organized into five distinct layers that separate distribution, orchestration, implementation, governance, and automation.

### Architecture and Code Entity Mapping Diagram

The following diagram bridges natural language system concepts to concrete code entities in the repository tree:

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Dist["Distribution Layer"]
        Orch["Agent Orchestration Layer"]
        Impl["Skill Implementation Layer"]
        Gov["Governance Layer"]
        Auto["Automation Layer"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Marketfile[".claude-plugin/marketplace.json"]
        AgentDir["agents/ / c-level-agents/"]
        DomainDirs["marketing-skill/ product-team/ engineering-team/"]
        StandardsDir["standards/ / templates/"]
        CIWorkflows[".github/workflows/ci-quality-gate.yml"]
    end

    Dist --> Marketfile
    Orch --> AgentDir
    Impl --> DomainDirs
    Gov --> StandardsDir
    Auto --> CIWorkflows
```

Sources: [.claude-plugin/marketplace.json:14-115](), [CLAUDE.md:13-25](), [.github/workflows/ci-quality-gate.yml:1-50]()

### Layer Descriptions

1. **Distribution Layer (`.claude-plugin/marketplace.json`)**: Bundles skills into installable marketplace plugins for Claude Code, Codex, Gemini CLI, and other supported tools [.claude-plugin/marketplace.json:1-115](), [README.md:3-10]().
2. **Agent Orchestration Layer (`agents/`)**: Contains multi-skill orchestrator agents (`cs-*`) that coordinate workflows across domains using relative path resolution [CLAUDE.md:5-9](), [agents/CLAUDE.md:34-75]().
3. **Skill Implementation Layer**: Organizes domain folders (`marketing-skill/`, `product-team/`, `engineering-team/`, `c-level-advisor/`, etc.) containing the actual execution logic, CLI tools, and reference manuals [.claude-plugin/marketplace.json:7-12](), [README.md:13-16]().
4. **Governance Layer (`standards/`, `templates/`)**: Enforces repository standards (security, quality, git, documentation, communication) and agent scaffolding templates [CLAUDE.md:20-27](), [standards/CLAUDE.md:1-30]().
5. **Automation Layer (`.github/workflows/`)**: Provides CI quality gates, automated reviews, and local validation script infrastructure [CLAUDE.md:20-27](), [scripts/audit_skills.py:1-40]().

Sources: [.claude-plugin/marketplace.json:1-115](), [CLAUDE.md:13-27](), [agents/CLAUDE.md:34-75]()

---

## Skill Package Layout

Every skill package in the library follows a strict structural convention to guarantee uniform parsing by AI agents and developers.

### Skill Package Architecture

```mermaid
graph LR
    subgraph SkillPackage["Skill Directory Structure"]
        SkillMarkdown["SKILL.md<br/>Master Playbook"]
        ScriptsFolder["scripts/<br/>Python CLI Tools"]
        RefsFolder["references/<br/>Domain Knowledge"]
        AssetsFolder["assets/<br/>Templates & Artifacts"]
    end

    SkillMarkdown -->|"Executes via CLI"| ScriptsFolder
    SkillMarkdown -->|"Consults for context"| RefsFolder
    SkillMarkdown -->|"Instantiates"| AssetsFolder
```

Sources: [README.md:24-33](), [product-team/.claude-plugin/plugin.json:1-15]()

### Component Specifications

- **`SKILL.md`**: The primary entry point. Contains YAML frontmatter (metadata, triggers) followed by structured workflows, step-by-step execution guides, and decision trees.
- **`scripts/`**: Contains deterministic Python command-line utilities. All scripts are stdlib-only, accept input via files or stdin, support JSON formatting flags, and return clear exit codes (`0` for success, non-zero for errors).
- **`references/`**: Curated domain literature, architectural frameworks, and academic or industrial guidelines used by the agent during reasoning.
- **`assets/`**: Reusable templates, configuration skeletons, or boilerplate code provided to users for implementation.

Sources: [README.md:24-33](), [CLAUDE.md:5-11]()

---

## Plugin Manifests (`plugin.json`)

Plugins package one or more skills or agent collections for distribution via marketplace registries. Each domain or plugin directory contains a `.claude-plugin/plugin.json` manifest.

### Manifest Structure and Data Flow

```mermaid
graph TB
    subgraph ManifestFile["plugin.json Manifest"]
        PluginName["name"]
        PluginDesc["description"]
        PluginVersion["version"]
        PluginAuthor["author"]
        PluginSkills["skills: [./skills]"]
    end

    subgraph SidecarFile["authoring-notes.json"]
        Provenance["Attribution & Source Metadata"]
    end

    PluginName -.-> Marketplace["marketplace.json"]
    PluginSkills -.-> SkillDiscovery["Runtime Skill Discovery"]
    Provenance -.-> Compliance["License & Rights Auditing"]
```

Sources: [.claude-plugin/marketplace.json:1-15](), [engineering-team/.claude-plugin/plugin.json:1-13](), [product-team/.claude-plugin/plugin.json:1-15]()

### Validation and Schema Rules

- **Strict Schema Compliance**: Claude Code and marketplace validators reject manifests containing unrecognized extension fields (such as embedded `source` metadata blocks) [CHANGELOG.md:40-52](). Provenance and attribution data are instead maintained in sidecar files like `.claude-plugin/authoring-notes.json` [CHANGELOG.md:40-52]().
- **Domain Bundling**: Manifests point to skill directories via relative paths, allowing individual tools or full domain suites to be installed atomically via `/plugin install` commands [README.md:65-88](), [engineering-team/.claude-plugin/plugin.json:1-13]().

Sources: [.claude-plugin/marketplace.json:1-15](), [CHANGELOG.md:40-52](), [engineering-team/.claude-plugin/plugin.json:1-13]()

---

## Skills vs. Agents vs. Personas Distinction

The repository maintains clear boundaries between three conceptual abstractions: **Skills**, **Agents**, and **Personas**.

| Dimension | Skills | Agents | Personas |
|---|---|---|---|
| **Core Purpose** | *How* to execute a specific task or workflow | *What* automated workflow or multi-step pipeline to run | *Who* is thinking (cognitive voice, tone, and strategic bias) |
| **Scope** | Single technical or business domain | Domain-specific or orchestrator workflows | Cross-domain executive or engineering archetypes |
| **Execution Surface** | `SKILL.md` + Python scripts + references | `cs-*` agent markdown files in `agents/` | Role templates and command loadouts (`/cs:*`) |
| **Example** | `content-creator`, `tdd-guide`, `slo-architect` | `cs-content-creator`, `cs-fullstack-engineer` | `startup-cto`, `growth-marketer`, `solo-founder` |

Sources: [README.md:34-44](), [.gemini/skills-index.json:1-75]()

### Orchestration Interaction Pattern

```mermaid
graph LR
    Persona["Persona<br/>(e.g. startup-cto)"] -->|Activates| Agent["Agent<br/>(e.g. cs-backend-engineer)"]
    Agent -->|Invokes relative path| Skill["Skill<br/>(e.g. database-designer)"]
    Skill -->|Executes deterministic tool| Script["Python Tool<br/>(e.g. schema_validator.py)"]
```

Sources: [README.md:34-44](), [.gemini/skills-index.json:32-36]()

---

---

# Page: Quick Start and Installation

# Quick Start and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [INSTALLATION.md](INSTALLATION.md)
- [README.md](README.md)
- [agent-launcher/PUBLISH-CLAWHUB.md](agent-launcher/PUBLISH-CLAWHUB.md)
- [agent-launcher/skills/agent-launcher-orchestrator/README.md](agent-launcher/skills/agent-launcher-orchestrator/README.md)
- [agent-launcher/skills/agent-launcher-orchestrator/SKILL.md](agent-launcher/skills/agent-launcher-orchestrator/SKILL.md)
- [agent-launcher/skills/grade-iterate/README.md](agent-launcher/skills/grade-iterate/README.md)
- [agent-launcher/skills/grade-iterate/SKILL.md](agent-launcher/skills/grade-iterate/SKILL.md)
- [agent-launcher/skills/interview/README.md](agent-launcher/skills/interview/README.md)
- [agent-launcher/skills/interview/SKILL.md](agent-launcher/skills/interview/SKILL.md)
- [agent-launcher/skills/run-without-you/README.md](agent-launcher/skills/run-without-you/README.md)
- [agent-launcher/skills/run-without-you/SKILL.md](agent-launcher/skills/run-without-you/SKILL.md)
- [agent-launcher/skills/stage-launch/SKILL.md](agent-launcher/skills/stage-launch/SKILL.md)
- [agent-launcher/skills/wrap-up/SKILL.md](agent-launcher/skills/wrap-up/SKILL.md)
- [c-level-advisor/README.md](c-level-advisor/README.md)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [engineering-team/README.md](engineering-team/README.md)
- [engineering-team/skills/senior-devops/SKILL.md](engineering-team/skills/senior-devops/SKILL.md)
- [engineering-team/skills/senior-devops/scripts/deployment_manager.py](engineering-team/skills/senior-devops/scripts/deployment_manager.py)
- [engineering-team/skills/senior-devops/scripts/pipeline_generator.py](engineering-team/skills/senior-devops/scripts/pipeline_generator.py)
- [engineering-team/skills/senior-devops/scripts/terraform_scaffolder.py](engineering-team/skills/senior-devops/scripts/terraform_scaffolder.py)
- [engineering/skills/ci-cd-pipeline-builder/scripts/pipeline_generator.py](engineering/skills/ci-cd-pipeline-builder/scripts/pipeline_generator.py)
- [engineering/skills/ci-cd-pipeline-builder/scripts/stack_detector.py](engineering/skills/ci-cd-pipeline-builder/scripts/stack_detector.py)
- [engineering/skills/pr-review-expert/SKILL.md](engineering/skills/pr-review-expert/SKILL.md)
- [marketing-skill/README.md](marketing-skill/README.md)
- [mkdocs.yml](mkdocs.yml)
- [product-team/README.md](product-team/README.md)
- [project-management/.mcp.json](project-management/.mcp.json)
- [project-management/README.md](project-management/README.md)
- [ra-qm-team/README.md](ra-qm-team/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)

</details>



## Purpose and Scope

This page provides full technical guidance for installing the Claude Skills library across its supported ecosystems. It details the data flows, manifest structures, shell scripts, and conversion mechanisms used to deploy 388 modular skill packages and 727 stdlib-only Python automation tools to Claude Code, Gemini CLI, Codex, OpenClaw, Hermes Agent, Mistral Vibe, and target-converted platforms such as Cursor, Aider, and Windsurf, along with critical environment notes for Windows environments.

---

## Claude Code Marketplace & Plugin Installation

Claude Code relies on a centralized marketplace manifest defined at `.claude-plugin/marketplace.json` [.claude-plugin/marketplace.json:1-144](). When a user executes market registration or plugin installation commands, Claude Code reads the marketplace registry, resolves domain bundles or individual skill sources, and links them into the runtime environment.

```bash
# Add the remote marketplace registry
/plugin marketplace add alirezarezvani/claude-skills

# Install a complete domain bundle
/plugin install engineering-advanced-skills@claude-code-skills
```

The marketplace file exposes an array of plugins, mapping human-readable domain names to directory paths like `./marketing-skill` [.claude-plugin/marketplace.json:17-18](), `./c-level-advisor` [.claude-plugin/marketplace.json:41-42](), and `./engineering-team`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["Add marketplace registry to Claude Code"]
        NL2["Install domain bundle via plugin command"]
    end
    subgraph "CodeEntitySpace"
        CE1[".claude-plugin/marketplace.json"]
        CE2["plugins[] array lookup"]
        CE3["Target directory deployment"]
    end
    NL1 --> CE1
    NL2 --> CE2
    CE2 --> CE3
```

Sources: [.claude-plugin/marketplace.json:1-144](), [README.md:65-88]()

---

## CLI and Platform-Specific Installers

For agents outside Claude Code, dedicated installation scripts orchestrate setup. Each script automates dependency checks, tree resolution, and registration.

- **Gemini CLI:** Executing `./scripts/gemini-install.sh` or invoking `python3 scripts/sync-gemini-skills.py` populates the Gemini CLI configuration tree [README.md:53-64](), [docs/getting-started.md:45-56]().
- **OpenClaw:** The curl-piped installation script `scripts/openclaw-install.sh` configures OpenClaw skill bindings [README.md:96-100](), [docs/getting-started.md:58-62]().
- **OpenAI Codex:** Registered via `npx agent-skills-cli add alirezarezvani/claude-skills --agent codex` or through `scripts/codex-install.sh` [README.md:89-94](), [docs/getting-started.md:32-44]().
- **Hermes Agent & Mistral Vibe:** Handled via `python scripts/sync-hermes-skills.py` and `./scripts/vibe-install.sh`, maintaining the upstream `agentskills.io` `SKILL.md` format without modification [README.md:9-11](), [docs/getting-started.md:64-104]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N1["Install via Gemini CLI script"]
        N2["Execute OpenClaw install stream"]
        N3["Sync Hermes or Vibe agent skills"]
    end
    subgraph "CodeEntitySpace"
        C1["scripts/gemini-install.sh"]
        C2["scripts/openclaw-install.sh"]
        C3["scripts/sync-hermes-skills.py"]
        C4["scripts/vibe-install.sh"]
    end
    N1 --> C1
    N2 --> C2
    N3 --> C3
    N3 --> C4
```

Sources: [README.md:7-11](), [docs/getting-started.md:45-104]()

---

## Multi-Tool Conversion and Installation Pipeline

To support coding assistants that do not natively parse `SKILL.md` bundles, the repository provides translation scripts: `scripts/convert.sh` and `scripts/install.sh`. 

`convert.sh` parses canonical skill markdown files and converts them into target-specific formats—such as `.mdc` rules for Cursor, `CONVENTIONS.md` blocks for Aider, or structured directories for Windsurf and Kilo Code [README.md:111-123](), [docs/getting-started.md:105-181](). Once converted, `scripts/install.sh` deploys these rule sets into local repository paths or global configuration directories.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["Convert library for Cursor or Aider"]
        NL2["Deploy target rules via install script"]
    end
    subgraph "CodeEntitySpace"
        CE1["scripts/convert.sh"]
        CE2["scripts/install.sh"]
        CE3[".cursor/rules/"]
        CE4["CONVENTIONS.md"]
    end
    NL1 --> CE1
    NL2 --> CE2
    CE1 --> CE3
    CE1 --> CE4
```

Sources: [README.md:111-123](), [docs/getting-started.md:105-181]()

---

## Windows Installation Notes

Windows environments require specific configuration parameters to properly parse symbolic links and Unicode outputs across the mirroring architecture:

1. **Git Symlinks:** Cloners on Windows must execute `git clone -c core.symlinks=true` with **Developer Mode** enabled in Windows settings [README.md:49-50](). Without this, mirror trees (`.gemini/`, `.codex/`, `.vibe/`, `.hermes/`) check out as single-line pointer text files rather than valid directory trees.
2. **Unicode Console Encoding:** Python automation scripts print rich UTF-8 diagnostic outputs. Set `PYTHONUTF8=1` in the system environment variables to prevent legacy-codepage crashes on Windows consoles [README.md:49-50]().

Sources: [README.md:49-50]()

---

## Verification Steps and Python Tool Execution

After completing installation, verify that skill packages and underlying Python tools are fully responsive. All automation scripts operate entirely on the Python Standard Library with zero external package dependencies.

```bash
# Verify directory integrity
ls -la ~/.claude/skills/

# Test execution of a standard library tool
python ~/.claude/skills/content-creator/scripts/brand_voice_analyzer.py --help
```

Successful execution prints standard parameter documentation without throwing import or module errors.

Sources: [docs/getting-started.md:182-312]()

---

# Page: Skills Library

# Skills Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [business-growth/.claude-plugin/plugin.json](business-growth/.claude-plugin/plugin.json)
- [c-level-advisor/.claude-plugin/plugin.json](c-level-advisor/.claude-plugin/plugin.json)
- [c-level-advisor/CLAUDE.md](c-level-advisor/CLAUDE.md)
- [c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md](c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [engineering-team/.claude-plugin/plugin.json](engineering-team/.claude-plugin/plugin.json)
- [engineering/.claude-plugin/plugin.json](engineering/.claude-plugin/plugin.json)
- [finance/.claude-plugin/plugin.json](finance/.claude-plugin/plugin.json)
- [marketing-skill/.claude-plugin/plugin.json](marketing-skill/.claude-plugin/plugin.json)
- [mkdocs.yml](mkdocs.yml)
- [product-team/.claude-plugin/plugin.json](product-team/.claude-plugin/plugin.json)
- [project-management/.claude-plugin/plugin.json](project-management/.claude-plugin/plugin.json)
- [ra-qm-team/.claude-plugin/plugin.json](ra-qm-team/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This page documents the Skills Library: 388 production-ready skill packages organized across 20 domains [.claude-plugin/marketplace.json:11](). Each skill package follows a standardized structure containing documentation (`SKILL.md`), automation tools (`scripts/`), expert knowledge (`references/`), and user templates (`assets/`) [docs/index.md:67-73](). 

For details on agent orchestration over these skills, see [Agent System](#3). For distribution and installation mechanisms, see [Distribution and Multi-Tool Support](#6).

**Sources:** [.claude-plugin/marketplace.json:1-13](), [docs/index.md:61-82]()

---

## Domain Catalog and Organization

The 388 skills are distributed across 20 specialized domains [.claude-plugin/marketplace.json:11](), covering engineering, product, marketing, advisory, compliance, finance, research, operations, and publishing.

### Domain Summary Table

| Domain Directory | Skill Count | Primary Focus | Child Page Pointer |
|------------------|-------------|---------------|--------------------|
| `marketing-skill/`, `marketing/` | 47+ | Content, SEO/AEO, CRO, channels, growth, intelligence pods, LinkedIn | For details, see [Marketing Skills](#2.1) |
| `product-team/` | 17 | Orchestrator, OST linter, discovery cadence, PM toolkit, agile PO, UX research | For details, see [Product Team Skills](#2.2) |
| `engineering-team/`, `engineering/` | 78+ | Senior role skills, code reviewer, TDD, incident command, advanced POWERFUL tier | For details, see [Engineering Skills](#2.3) |
| `c-level-advisor/` | 33 | C-suite advisors (CEO/CTO/CFO/etc.), decision logger, router | For details, see [C-Level Advisory Skills](#2.4) |
| `project-management/` | 9 | Jira/Confluence experts, Scrum master, Atlassian MCP bridge | For details, see [Project Management Skills](#2.5) |
| `ra-qm-team/`, `compliance-os/` | 27 | ISO standards, MDR, FDA QMSR, GDPR, SOC2, EU AI Act | For details, see [Regulatory Affairs, Quality and Compliance Skills](#2.6) |
| `productivity/` | 6+ | Meetings, deep-work, weekly-review, capture, email, roast, handoff | For details, see [Productivity Skills](#2.7) |
| `research/`, `research-ops/` | 13 | Hybrid research router, deep-research, clinical research, research finance | For details, see [Research and Research Ops Skills](#2.8) |
| `business-growth/`, `commercial/`, `business-operations/`, `finance/` | 24+ | CSM, RevOps, pricing, deal desk, capacity planning, SaaS metrics | For details, see [Business, Commercial and Finance Skills](#2.9) |
| `markdown-html/` | 5 | Markdown-html-orchestrator, md-slides, md-document, md-review | For details, see [Markdown/HTML Publishing Skills](#2.10) |

**Sources:** [.claude-plugin/marketplace.json:1-113](), [README.md:1-100]()

---

## Skill Architecture and Package Layout

The Skills Library bridges natural language user intent to deterministic code execution entities through standardized package layouts. Every skill package contains a master playbook (`SKILL.md`), deterministic Python CLI tools (`scripts/`), reference guides (`references/`), and user-facing assets (`assets/`) [docs/index.md:67-73]().

### Diagram: Natural Language Space to Code Entity Space (Skill Resolution)

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_REQ["User Prompt: \"Review PR and check SEO/AEO\""]
    end

    subgraph "Orchestrator Domain"
        ORCH["Plugin Manifest<br/>.claude-plugin/plugin.json"]
        ROUTER["Goal Router<br/>goal_router.py"]
    end

    subgraph "Code Entity Space"
        SKILL_MD["SKILL.md<br/>Playbook Definition"]
        CLI_TOOL["Python CLI Tool<br/>scripts/seo_optimizer.py"]
        REF_DOC["Reference Guide<br/>references/aeo_guidelines.md"]
    end

    NL_REQ --> ORCH
    ORCH --> ROUTER
    ROUTER --> SKILL_MD
    SKILL_MD --> CLI_TOOL
    SKILL_MD --> REF_DOC

    style NL_REQ fill:#f9f9f9
    style ORCH fill:#f9f9f9
    style ROUTER fill:#f9f9f9
    style SKILL_MD fill:#f9f9f9
    style CLI_TOOL fill:#f9f9f9
    style REF_DOC fill:#f9f9f9
```

**Sources:** [.claude-plugin/marketplace.json:1-113](), [docs/index.md:67-73]()

### Diagram: Standard Skill Package Structure

```mermaid
graph LR
    PKG["Skill Package Directory<br/>(e.g., engineering-team/senior-architect)"]
    
    PKG --> SM["SKILL.md<br/>Master Instructions"]
    PKG --> SCRIPTS["scripts/<br/>Stdlib Python CLI"]
    PKG --> REFS["references/<br/>Domain Knowledge"]
    PKG --> ASSETS["assets/<br/>Templates"]
    
    SCRIPTS --> T1["analyzer.py"]
    SCRIPTS --> T2["validator.py"]
    
    REFS --> R1["architecture_patterns.md"]
    
    ASSETS --> A1["template.json"]

    style PKG fill:#f9f9f9
    style SM fill:#f9f9f9
    style SCRIPTS fill:#f9f9f9
    style REFS fill:#f9f9f9
    style ASSETS fill:#f9f9f9
```

**Sources:** [docs/index.md:67-73](), [README.md:24-33]()

---

## Per-Domain Child Pages

### 2.1 Marketing Skills
For details on content creation, SEO/AEO, CRO, channels, growth pods, intelligence, local-seo-manager, webinar-marketing, business-name-fit, and the `marketing/landing` and `marketing/linkedin` plugins, see [Marketing Skills](#2.1).
**Sources:** [.claude-plugin/marketplace.json:14-38](), [CHANGELOG.md:94-100]()

### 2.2 Product Team Skills
For details on `product-team/` skills including the product-skills orchestrator, OST linter, continuous discovery cadence tracker, product-manager-toolkit, agile-product-owner, ux-researcher-designer, code-to-prd, apple-hig-expert, and research-summarizer, see [Product Team Skills](#2.2).
**Sources:** [CLAUDE.md:6-11](), [product-team/.claude-plugin/plugin.json:1-15]()

### 2.3 Engineering Skills
For details on `engineering-team/` role-based skills (`senior-*` engineers, code-reviewer, tdd-guide, incident-commander, a11y-audit, playwright-pro, snowflake, google-workspace-cli) and advanced engineering plugins, see [Engineering Skills](#2.3).
**Sources:** [engineering-team/.claude-plugin/plugin.json:1-13](), [README.md:72-84]()

### 2.4 C-Level Advisory Skills
For details on the `c-level-advisor/` domain, full C-suite advisors (CEO/CTO/CFO/CMO/CPO/CRO/COO/CHRO/CISO/GC/CDO/CAIO/CCO/VPE), chief-of-staff router, decision-logger two-layer memory, executive-mentor, and deterministic calculators, see [C-Level Advisory Skills](#2.4).
**Sources:** [.claude-plugin/marketplace.json:40-110]()

### 2.5 Project Management Skills
For details on `project-management/` skills (`pm-skills`, `jira-expert`, `confluence-expert`, `atlassian-admin/templates`, `scrum-master`, `senior-pm`, `team-communications`) and Atlassian MCP integration, see [Project Management Skills](#2.5).
**Sources:** [.claude-plugin/marketplace.json:11-13](), [CLAUDE.md:6-11]()

### 2.6 Regulatory Affairs, Quality and Compliance Skills
For details on `ra-qm-team/` (ISO 13485, ISO 14971, MDR 2017/745, FDA QMSR, ISO 27001, GDPR, SOC2, EU AI Act, ISO 42001, agent-decision-receipts) and the `compliance-os` plugin, see [Regulatory Affairs, Quality and Compliance Skills](#2.6).
**Sources:** [.claude-plugin/marketplace.json:7-11]()

### 2.7 Productivity Skills
For details on the `productivity/` domain plugins (meetings, deep-work, weekly-review, capture, email, reflect, roast, handoff, fable-goal, andreessen, swedish-mentor) and their associated scripts and hooks, see [Productivity Skills](#2.7).
**Sources:** [CLAUDE.md:6-11](), [.claude-plugin/marketplace.json:7-13]()

### 2.8 Research and Research Ops Skills
For details on the `research/` plugins (research hybrid router, deep-research, litreview, dossier, patent, grants, syllabus, pulse, notebooklm, deepread) and the enterprise `research-ops/` domain, see [Research and Research Ops Skills](#2.8).
**Sources:** [README.md:5](), [CLAUDE.md:6-11]()

### 2.9 Business, Commercial and Finance Skills
For details on `business-growth`, `commercial/`, `business-operations/`, and `finance/` domains, see [Business, Commercial and Finance Skills](#2.9).
**Sources:** [CLAUDE.md:6-11](), [.claude-plugin/marketplace.json:7-13]()

### 2.10 Markdown/HTML Publishing Skills
For details on the `markdown-html` domain (`markdown-html-orchestrator`, `md-slides` deck renderer, `md-document`, `md-review`, `design-system`), see [Markdown/HTML Publishing Skills](#2.10).
**Sources:** [.claude-plugin/marketplace.json:7-13]()

---

# Page: Marketing Skills

# Marketing Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/skills/x-twitter-growth/SKILL.md](.gemini/skills/x-twitter-growth/SKILL.md)
- [agents/marketing/cs-webinar-marketer.md](agents/marketing/cs-webinar-marketer.md)
- [commands/cs-webinar.md](commands/cs-webinar.md)
- [docs/agents/cs-webinar-marketer.md](docs/agents/cs-webinar-marketer.md)
- [docs/commands/cs-webinar.md](docs/commands/cs-webinar.md)
- [docs/skills/marketing-skill/index.md](docs/skills/marketing-skill/index.md)
- [docs/skills/marketing-skill/webinar-marketing.md](docs/skills/marketing-skill/webinar-marketing.md)
- [docs/skills/marketing-skill/x-twitter-growth.md](docs/skills/marketing-skill/x-twitter-growth.md)
- [engineering-team/skills/embedded-iot-mentor/SKILL.md](engineering-team/skills/embedded-iot-mentor/SKILL.md)
- [engineering-team/skills/embedded-iot-mentor/references/hardware-selection.md](engineering-team/skills/embedded-iot-mentor/references/hardware-selection.md)
- [engineering/security-guidance/skills/security-guidance/SKILL.md](engineering/security-guidance/skills/security-guidance/SKILL.md)
- [finance/skills/stock-analysis/SKILL.md](finance/skills/stock-analysis/SKILL.md)
- [finance/skills/stock-analysis/references/sectors/holdco-assetmgr.md](finance/skills/stock-analysis/references/sectors/holdco-assetmgr.md)
- [marketing-skill/CLAUDE.md](marketing-skill/CLAUDE.md)
- [marketing-skill/skills/business-name-fit/SKILL.md](marketing-skill/skills/business-name-fit/SKILL.md)
- [marketing-skill/skills/local-seo-manager/SKILL.md](marketing-skill/skills/local-seo-manager/SKILL.md)
- [marketing-skill/skills/local-seo-manager/references/local-schema-types.md](marketing-skill/skills/local-seo-manager/references/local-schema-types.md)
- [marketing-skill/skills/local-seo-manager/references/local-seo-checklist.md](marketing-skill/skills/local-seo-manager/references/local-seo-checklist.md)
- [marketing-skill/skills/local-seo-manager/references/review-response-templates.md](marketing-skill/skills/local-seo-manager/references/review-response-templates.md)
- [marketing-skill/skills/local-seo-manager/scripts/nap_checker.py](marketing-skill/skills/local-seo-manager/scripts/nap_checker.py)
- [marketing-skill/skills/local-seo-manager/scripts/schema_generator.py](marketing-skill/skills/local-seo-manager/scripts/schema_generator.py)
- [marketing-skill/skills/local-seo-manager/scripts/service_area_generator.py](marketing-skill/skills/local-seo-manager/scripts/service_area_generator.py)
- [marketing-skill/skills/marketing-ops/SKILL.md](marketing-skill/skills/marketing-ops/SKILL.md)
- [marketing-skill/skills/webinar-marketing/SKILL.md](marketing-skill/skills/webinar-marketing/SKILL.md)
- [marketing-skill/skills/webinar-marketing/evals/evals.json](marketing-skill/skills/webinar-marketing/evals/evals.json)
- [marketing-skill/skills/webinar-marketing/references/benchmarks.md](marketing-skill/skills/webinar-marketing/references/benchmarks.md)
- [marketing-skill/skills/webinar-marketing/references/promotion-playbook.md](marketing-skill/skills/webinar-marketing/references/promotion-playbook.md)
- [marketing-skill/skills/webinar-marketing/references/webinar-formats.md](marketing-skill/skills/webinar-marketing/references/webinar-formats.md)
- [marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py](marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py)
- [marketing/landing/README.md](marketing/landing/README.md)
- [marketing/landing/agents/cs-landing.md](marketing/landing/agents/cs-landing.md)
- [marketing/landing/commands/cs-landing.md](marketing/landing/commands/cs-landing.md)
- [marketing/landing/skills/landing/SKILL.md](marketing/landing/skills/landing/SKILL.md)
- [marketing/landing/skills/landing/references/brand_system_design.md](marketing/landing/skills/landing/references/brand_system_design.md)
- [marketing/landing/skills/landing/references/gsap_animation_patterns.md](marketing/landing/skills/landing/references/gsap_animation_patterns.md)
- [marketing/landing/skills/landing/references/single_file_html_discipline.md](marketing/landing/skills/landing/references/single_file_html_discipline.md)
- [marketing/landing/skills/landing/scripts/brand_palette_validator.py](marketing/landing/skills/landing/scripts/brand_palette_validator.py)
- [marketing/landing/skills/landing/scripts/html_validator.py](marketing/landing/skills/landing/scripts/html_validator.py)
- [marketing/landing/skills/landing/scripts/kebab_slug_generator.py](marketing/landing/skills/landing/scripts/kebab_slug_generator.py)

</details>



## Purpose and Scope

This page details the **marketing-skill/** domain and associated marketing plugins within the repository. The marketing skill ecosystem contains 44+ specialist skills organized across 8 functional pods (Content, SEO + AEO, CRO, Channels, Growth, Intelligence, Sales Enablement, Marketing Ops), alongside advanced standalone plugins including `local-seo-manager`, `webinar-marketing`, `business-name-fit`, and `marketing/landing`. All tools are implemented purely in standard library Python without external dependencies, supporting zero-config execution via CLI or AI agent orchestrators.

For marketing agent orchestrators such as `cs-content-creator`, `cs-demand-gen-specialist`, and `cs-landing`, refer to [Marketing Agents](#3.2). For overall repository architecture, see [Skills Library](#2).

Sources: [marketing-skill/CLAUDE.md:1-7](), [docs/skills/marketing-skill/index.md:1-12]()

---

## Marketing Architecture & Routing

The central entry point for the marketing domain is `marketing-ops/SKILL.md`, which functions as a senior marketing operations router [marketing-skill/skills/marketing-ops/SKILL.md:1-15](). Before executing any specialist workflow, agents verify context via `.claude/product-marketing-context.md` or invoke the `marketing-context` skill [marketing-skill/skills/marketing-ops/SKILL.md:16-20]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        REQ1["Write a technical blog post"]
        REQ2["Audit my local Map Pack ranking"]
        REQ3["Fix webinar drop-off at registration"]
        REQ4["Build a dark-mode product landing page"]
    end

    subgraph "Routing & Control Space"
        ROUTER["marketing-ops/SKILL.md<br/>Central Routing Matrix"]
    end

    subgraph "Code Entity & Skill Space"
        CONTENT["content-production/SKILL.md<br/>seo_optimizer.py"]
        LOCAL["local-seo-manager/SKILL.md<br/>nap_checker.py<br/>schema_generator.py"]
        WEBINAR["webinar-marketing/SKILL.md<br/>webinar_funnel_scorer.py"]
        LANDING["marketing/landing/agents/cs-landing.md<br/>html_validator.py"]
    end

    REQ1 --> ROUTER
    REQ2 --> ROUTER
    REQ3 --> ROUTER
    REQ4 --> ROUTER

    ROUTER -->|Content Pod| CONTENT
    ROUTER -->|SEO Pod| LOCAL
    ROUTER -->|Channels Pod| WEBINAR
    ROUTER -->|Plugin Router| LANDING
```

Sources: [marketing-skill/CLAUDE.md:8-12](), [marketing-skill/skills/marketing-ops/SKILL.md:1-35]()

---

## Specialist Pods Breakdown

The 44+ skills are divided into 8 specialist pods, each addressing distinct growth and acquisition vectors:

```mermaid
graph LR
    subgraph "Marketing Pods"
        CPOD["Content Pod<br/>content-strategy, content-production,<br/>copywriting, content-humanizer"]
        SEOPOD["SEO + AEO Pod<br/>seo-audit, aeo, schema-markup,<br/>local-seo-manager"]
        CROPOD["CRO Pod<br/>page-cro, form-cro, onboarding-cro,<br/>paywall-upgrade-cro"]
        CHANPOD["Channels Pod<br/>email-sequence, cold-email, paid-ads,<br/>webinar-marketing"]
        GROWTH["Growth Pod<br/>ab-test-setup, referral-program,<br/>free-tool-strategy, churn-prevention"]
        INTEL["Intelligence Pod<br/>campaign-analytics, analytics-tracking,<br/>competitor-alternatives, social-media-analyzer"]
        GTM["Sales & GTM Pod<br/>launch-strategy, pricing-strategy,<br/>marketing-strategy-pmm"]
        OPS["Marketing Ops Pod<br/>marketing-ops, marketing-context"]
    end
```

Sources: [marketing-skill/CLAUDE.md:1-12](), [marketing-skill/skills/marketing-ops/SKILL.md:36-112]()

---

## Spotlight: Local SEO Manager

The `local-seo-manager` skill targets service-area businesses (HVAC, plumbing, appliance repair, electrical) focusing on Google Business Profile (GBP) ranking factors, NAP consistency, and local schema generation [marketing-skill/skills/local-seo-manager/SKILL.md:1-17]().

### Key Automation Scripts

1. **NAP Checker (`nap_checker.py`)** [marketing-skill/skills/local-seo-manager/scripts/nap_checker.py:1-40]():
   - Normalizes phone numbers (10-digit extraction via `normalize_phone()`).
   - Normalizes business names by lowercasing, stripping punctuation, and removing legal suffixes (`normalize_name()`).
   - Normalizes addresses, expanding abbreviations (e.g., `st` -> `street`, US state abbreviations via `US_STATE_ABBREVIATIONS`) (`normalize_address()`).
   - Compares canonical NAP records against directory listings, categorizing issues by tier (`compare_nap()`, `build_report()`).

2. **Schema Generator (`schema_generator.py`)** [marketing-skill/skills/local-seo-manager/scripts/schema_generator.py:1-60]():
   - Builds valid JSON-LD for `LocalBusiness`, `HomeAndConstructionBusiness`, `Service`, and `FAQPage` (`build_local_business()`, `build_service()`, `build_faq_page()`).
   - Validates lat/long coordinates and ensures aggregate ratings require both count and average to prevent search engine penalties (`_build_aggregate_rating()`).

3. **Service Area Generator (`service_area_generator.py`)** [marketing-skill/skills/local-seo-manager/scripts/service_area_generator.py:1-40]():
   - Generates structured briefs for neighborhood-specific landing pages (1,000–1,500 word targets, uniqueness checklists, and schema boilerplate).

```mermaid
graph TB
    subgraph "Local SEO Execution"
        INPUT["Canonical NAP JSON<br/>+ Directory Listings JSON"]
        
        SUB1["normalize_phone()<br/>nap_checker.py:24"]
        SUB2["normalize_name()<br/>nap_checker.py:32"]
        SUB3["normalize_address()<br/>nap_checker.py:60"]
        
        COMP["compare_nap()<br/>nap_checker.py:107"]
        REP["build_report()<br/>nap_checker.py:169"]
        
        SCHEMA["schema_generator.py<br/>build_local_business()<br/>build_service()"]
    end

    INPUT --> SUB1
    INPUT --> SUB2
    INPUT --> SUB3
    SUB1 --> COMP
    SUB2 --> COMP
    SUB3 --> COMP
    COMP --> REP
    REP --> SCHEMA
```

Sources: [marketing-skill/skills/local-seo-manager/SKILL.md:1-46](), [marketing-skill/skills/local-seo-manager/scripts/nap_checker.py:1-189](), [marketing-skill/skills/local-seo-manager/scripts/schema_generator.py:1-60]()

---

## Spotlight: Webinar Marketing & Funnel Scorer

The `webinar-marketing` skill covers end-to-end virtual event funnels: registration, promotion, show-up sequences, live-to-close conversion, and evergreen conversion [marketing-skill/skills/webinar-marketing/SKILL.md:1-16]().

### Funnel Scorer Implementation (`webinar_funnel_scorer.py`)

The script evaluates webinar performance against audience-temperature benchmarks (`customers`, `warm`, `owned_cold`, `paid_cold`) [marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py:34-40]:

- **`analyze(d)`**: Computes conversion rates across stages (`page_cvr`, `show_up`, `watch`, `cta`, `convert`), scales them against benchmarks (`stage_score()`), calculates overall scores, and identifies the bottleneck stage (`min(scored, key=scored.get)`) [marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py:73-113].
- **CLI Execution**: Supports JSON files, stdin piping, and embedded sample demonstration mode (`main()`) [marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py:142-187].

```mermaid
graph LR
    subgraph "Webinar Funnel Analysis"
        JSONIN["Funnel JSON Data<br/>(registrations, attended_live, etc.)"]
        ANALYZE["analyze(d)<br/>webinar_funnel_scorer.py:73"]
        BENCH["BENCHMARKS dict<br/>(customers, warm, owned_cold, paid_cold)"]
        SCORES["Compute Stage Scores & Rates<br/>stage_score()"]
        BOTTLENECK["Identify Bottleneck Stage<br/>min(scored, key=scored.get)"]
    end

    JSONIN --> ANALYZE
    BENCH --> ANALYZE
    ANALYZE --> SCORES
    SCORES --> BOTTLENECK
```

Sources: [marketing-skill/skills/webinar-marketing/SKILL.md:1-78](), [marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py:1-187]()

---

## Spotlight: Business Name Fit

The `business-name-fit` skill helps founders choose, vet, or validate startup, brand, or product names across cultures and target markets [marketing-skill/skills/business-name-fit/SKILL.md:1-16]().

- **Step 1 (Essentials)**: Establishes origin, target market(s), business area, and mode (finding vs. checking) [marketing-skill/skills/business-name-fit/SKILL.md:18-32].
- **Step 2 (Fit Checks)**: Runs rigorous evaluations covering meaning (taboos, slang), look-alikes, pronunciation, spelling, distinctiveness (WIPO scale: generic, descriptive, deceptive, suggestive, arbitrary, coined), sound-feel, tone fit, and origin authenticity [marketing-skill/skills/business-name-fit/SKILL.md:33-49].
- **Step 3 (Naming Brief & Constraints)**: Enforces a three-way constraint (rooted in origin, professional for industry, clean in target market) supported by `references/naming-research.md` and `references/worked-examples.md` [marketing-skill/skills/business-name-fit/SKILL.md:50-79].

Sources: [marketing-skill/skills/business-name-fit/SKILL.md:1-79]()

---

## Marketing Plugins: Landing & LinkedIn

The `marketing/landing` plugin and persona (`cs-landing`) provide automated generation of high-converting, premium one-page HTML landing pages with GSAP animations and mouse-parallax depth [marketing/landing/agents/cs-landing.md:1-10]().

### Plugin Script Architecture

1. **Brand Palette Validator (`brand_palette_validator.py`)**: Validates HEX format, verifies WCAG AA contrast (4.5:1 minimum) between text and background, and algorithmically derives secondary CSS custom properties (`--*-glow`, `--*-mid`) [marketing/landing/agents/cs-landing.md:62-66].
2. **Kebab Slug Generator (`kebab_slug_generator.py`)**: Generates sanitized URL-safe filenames (e.g., `quill-ai.html`) and detects collisions [marketing/landing/agents/cs-landing.md:67-71].
3. **HTML Validator (`html_validator.py`)**: Performs post-generation structure checks verifying required sections, CDN dependencies, `gsap.set()` initial states (preventing FOUC), responsive breakpoints, and absence of external CSS/JS files [marketing/landing/agents/cs-landing.md:72-76].

```mermaid
graph TB
    subgraph "Landing Page Generation Pipeline"
        INTAKE["cs-landing Agent<br/>Intake Q1-Q4 Grill-me"]
        PALETTE["brand_palette_validator.py<br/>WCAG AA & Derived CSS Vars"]
        SLUG["kebab_slug_generator.py<br/>Sanitized Output Filename"]
        WRITE["Single-Pass HTML Writer<br/>GSAP 3D + Inline CSS/JS"]
        VAL["html_validator.py<br/>FOUC check & Section audit"]
    end

    INTAKE --> PALETTE
    PALETTE --> SLUG
    SLUG --> WRITE
    WRITE --> VAL
```

Sources: [marketing/landing/agents/cs-landing.md:1-76]()

---

## Python Tools Execution & Data Flow

All Python tools across marketing skills adhere to strict repository conventions: standard library only, deterministic execution, and dual JSON / human-readable outputs [docs/skills/marketing-skill/index.md:1-15]().

```mermaid
sequenceDiagram
    participant User
    participant CLI["CLI Execution<br/>python3 <skill>/scripts/<tool>.py"]
    participant Script["Python Module<br/>(nap_checker.py / webinar_funnel_scorer.py)"]
    participant Engine["Stdlib Processing Engine<br/>json, re, argparse"]
    participant Out["Output Handler<br/>JSON Summary / Console Report"]

    User->>CLI: Run with config or sample data
    CLI->>Script: Parse arguments (sys.argv / stdin)
    Script->>Engine: Normalize data & compute metrics
    Note over Engine: Deterministic logic<br/>No external packages / No LLMs
    Engine->>Script: Return structured results dict
    Script->>Out: Format output
    Out->>User: Display human report / JSON block
```

Sources: [marketing-skill/CLAUDE.md:26-33](), [marketing-skill/skills/local-seo-manager/scripts/nap_checker.py:1-25](), [marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py:1-30]()

---

# Page: Product Team Skills

# Product Team Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audit/pm-product-agentic-2026-07/project-management.md](audit/pm-product-agentic-2026-07/project-management.md)
- [commands/code-to-prd.md](commands/code-to-prd.md)
- [docs/commands/plugin-audit.md](docs/commands/plugin-audit.md)
- [docs/commands/seo-auditor.md](docs/commands/seo-auditor.md)
- [docs/skills/engineering-team/epic-design.md](docs/skills/engineering-team/epic-design.md)
- [docs/skills/engineering-team/playwright-pro-browserstack.md](docs/skills/engineering-team/playwright-pro-browserstack.md)
- [docs/skills/engineering-team/playwright-pro-coverage.md](docs/skills/engineering-team/playwright-pro-coverage.md)
- [docs/skills/engineering-team/playwright-pro-fix.md](docs/skills/engineering-team/playwright-pro-fix.md)
- [docs/skills/engineering-team/playwright-pro-generate.md](docs/skills/engineering-team/playwright-pro-generate.md)
- [docs/skills/engineering-team/playwright-pro-init.md](docs/skills/engineering-team/playwright-pro-init.md)
- [docs/skills/engineering-team/playwright-pro-migrate.md](docs/skills/engineering-team/playwright-pro-migrate.md)
- [docs/skills/engineering-team/playwright-pro-report.md](docs/skills/engineering-team/playwright-pro-report.md)
- [docs/skills/engineering-team/playwright-pro-review.md](docs/skills/engineering-team/playwright-pro-review.md)
- [docs/skills/engineering-team/playwright-pro-testrail.md](docs/skills/engineering-team/playwright-pro-testrail.md)
- [docs/skills/engineering/skill-security-auditor.md](docs/skills/engineering/skill-security-auditor.md)
- [docs/skills/marketing-skill/content-strategy.md](docs/skills/marketing-skill/content-strategy.md)
- [docs/skills/product-team/code-to-prd.md](docs/skills/product-team/code-to-prd.md)
- [engineering/agent-harness/skills/agent-harness/assets/harnesses/product-team.json](engineering/agent-harness/skills/agent-harness/assets/harnesses/product-team.json)
- [engineering/agent-harness/skills/agent-harness/assets/harnesses/project-management.json](engineering/agent-harness/skills/agent-harness/assets/harnesses/project-management.json)
- [product-team/agents/cs-product-orchestrator.md](product-team/agents/cs-product-orchestrator.md)
- [product-team/agile-product-owner/skills/agile-product-owner/scripts/user_story_generator.py](product-team/agile-product-owner/skills/agile-product-owner/scripts/user_story_generator.py)
- [product-team/code-to-prd/.claude-plugin/plugin.json](product-team/code-to-prd/.claude-plugin/plugin.json)
- [product-team/code-to-prd/settings.json](product-team/code-to-prd/settings.json)
- [product-team/skills/product-skills/SKILL.md](product-team/skills/product-skills/SKILL.md)
- [product-team/skills/product-skills/scripts/discovery_cadence_tracker.py](product-team/skills/product-skills/scripts/discovery_cadence_tracker.py)
- [product-team/skills/product-skills/scripts/ost_linter.py](product-team/skills/product-skills/scripts/ost_linter.py)
- [product-team/skills/ux-researcher-designer/scripts/persona_generator.py](product-team/skills/ux-researcher-designer/scripts/persona_generator.py)
- [project-management/skills/pm-skills/SKILL.md](project-management/skills/pm-skills/SKILL.md)
- [project-management/skills/pm-skills/assets/expected_flow_metrics.json](project-management/skills/pm-skills/assets/expected_flow_metrics.json)
- [project-management/skills/pm-skills/scripts/jira_snapshot_bridge.py](project-management/skills/pm-skills/scripts/jira_snapshot_bridge.py)

</details>



## Purpose and Scope

This document details the product management skill catalog in the `product-team/` directory, including the `product-skills` orchestrator, machine-checkable governance tools (`ost_linter.py` and `discovery_cadence_tracker.py`), core toolkits (`product-manager-toolkit`, `agile-product-owner`, `ux-researcher-designer`), and standalone advanced plugins (`code-to-prd`, `apple-hig-expert`, and `research-summarizer`). These components provide structured frameworks, natural language routers, and deterministic scripts for product discovery, requirements reverse-engineering, accessibility audits, and prioritization.

Sources: [product-team/skills/product-skills/SKILL.md:1-20](), [product-team/agents/cs-product-orchestrator.md:1-10]()

---

## Product Domain Orchestrator & Discovery Loop (`product-skills`)

The `product-skills` orchestrator manages 16 distinct product lanes across bundled sub-skills and standalone plugins [product-team/skills/product-skills/SKILL.md:14-16]. It executes two primary modes: **Deterministic Routing** and **Bounded Continuous Discovery**.

### Routing Logic and Signal Classification
When a user provides a product inquiry, the orchestrator invokes a Python routing script to classify the goal and fork context to the appropriate sub-skill [product-team/skills/product-skills/SKILL.md:42-53]:

```bash
python3 scripts/product_goal_router.py --text "<the goal>" --output json
```

- **Exit 0**: Returns `route_to` specifying the target skill path.
- **Exit 2**: Prompts a single clarifying question naming candidate lanes.
- **Exit 3**: Requests goal restatement with a clear deliverable.

### Discovery Cadence and OST Linting
Continuous discovery operates as a weekly recurring agentic loop governed by two machine gates:
1. **Cadence Tracking**: `discovery_cadence_tracker.py` inspects `discovery_log.json` and enforces interview frequency (refusing with exit 5 if fewer than 2 interviews are logged) [product-team/skills/product-skills/SKILL.md:59-65].
2. **Opportunity Solution Tree (OST) Linting**: `ost_linter.py` validates `ost.json` structures against 5 rules (O1 Outcome root, O2 Opportunities as needs, O3 ≥ 2 solutions per opportunity, O4 assumption tests per solution, O5 zero orphan solutions) [product-team/skills/product-skills/SKILL.md:70-76].

Diagram: Natural Language Space to Code Entity Space for Product Routing and Discovery

```mermaid
graph TD
    NL[""User Natural Language Goal"<br/>Prioritize, Discovery, PRD, HIG"] --> ROUTER[""scripts/product_goal_router.py"<br/>Signal Classification"]
    ROUTER -->|"Exit 0"| SUB[""Target Skill Directory"<br/>product-manager-toolkit / code-to-prd / etc."]
    ROUTER -->|"Exit 2/3"| CLARIFY[""Clarifying Question Prompt"<br/>Refuse silent guessing"]
    
    DISC[""Continuous Discovery Loop"<br/>Weekly Habit Monitoring"] --> TRACKER[""scripts/discovery_cadence_tracker.py"<br/>Checks discovery_log.json"]
    TRACKER --> LINTER[""scripts/ost_linter.py"<br/>Validates ost.json Rules O1-O5"]
    LINTER -->|"Exit 0"| ROADMAP[""Roadmap Slot / Experiment Design"<br/>Authorized Execution"]
```
Sources: [product-team/skills/product-skills/SKILL.md:1-110](), [product-team/skills/product-skills/scripts/ost_linter.py:1-50]()

---

## Product Manager Toolkit & Agile Product Owner

The `product-manager-toolkit` and `agile-product-owner` skills provide quantitative prioritization and sprint execution tooling.

### Key Python Automation Tools
- **`rice_prioritizer.py`**: Computes RICE scores `(Reach × Impact × Confidence) / Effort` from CSV inputs and performs portfolio categorization (Quick Wins, Big Bets, Fill-Ins, Money Pits) with capacity constraint checks [product-team/skills/product-skills/SKILL.md:101-106].
- **`customer_interview_analyzer.py`**: Parses plain text interview transcripts to extract severity-scored pain points, priority-ranked feature requests, Jobs-to-be-Done (JTBD), and recurring themes.
- **`user_story_generator.py`**: Generates INVEST-compliant user stories with Given/When/Then acceptance criteria and story point estimations [engineering/agent-harness/skills/agent-harness/assets/harnesses/product-team.json:17-36].

| Tool Name | File Location | Key Arguments | Output Format |
|---|---|---|---|
| `rice_prioritizer.py` | `product-team/product-manager-toolkit/scripts/rice_prioritizer.py` | `csv_file`, `--capacity`, `--output` | JSON / CSV / Table |
| `customer_interview_analyzer.py` | `product-manager-toolkit/scripts/customer_interview_analyzer.py` | `transcript.txt`, `json` | Structured JSON/Text |
| `user_story_generator.py` | `product-team/agile-product-owner/skills/agile-product-owner/scripts/user_story_generator.py` | `--help`, `--sample` | User Story Stubs |

Sources: [engineering/agent-harness/skills/agent-harness/assets/harnesses/product-team.json:15-38](), [product-team/skills/product-skills/SKILL.md:25-37]()

---

## UX Research, Design, and Apple HIG

This group covers user understanding, interface token generation, and native platform compliance.

### Core Modules
- **`ux-researcher-designer`**: Uses `persona_generator.py` to synthesize qualitative research into demographic and psychographic profiles, user goals, and empathy maps.
- **`ui-design-system`**: Uses `design_token_generator.py` to compile design token systems (colors, typography scales, spacing grids, shadows) into CSS, SCSS, or JSON.
- **`apple-hig-expert`**: Audits iOS, macOS, watchOS, and visionOS interfaces against Apple Human Interface Guidelines (including Liquid Glass design specifications) via `hig_checker.py` [engineering/agent-harness/skills/agent-harness/assets/harnesses/product-team.json:52-81].

Sources: [engineering/agent-harness/skills/agent-harness/assets/harnesses/product-team.json:52-81](), [product-team/skills/product-skills/SKILL.md:27-28]()

---

## Code-to-PRD and Research Summarizer

Advanced standalone plugins that bridge implementation artifacts with product requirements and academic literature.

### `code-to-prd`
Reverse-engineers frontend (React, Vue, Next.js), backend (NestJS, Django, FastAPI), or fullstack codebases into structured Product Requirements Documents [docs/skills/product-team/code-to-prd.md:1-35].
1. **Scan**: `codebase_analyzer.py` detects frameworks, route configs, model schemas, and API inventories, exporting a temporary analysis JSON [commands/code-to-prd.md:21-34].
2. **Scaffold**: `prd_scaffolder.py` generates the `prd/` directory skeleton with `README.md`, per-page stubs, and appendix files [commands/code-to-prd.md:22-44].
3. **Analyze & Finalize**: Fills page documentation, API inventories, and enum dictionaries in batches [commands/code-to-prd.md:46-65].

### `research-summarizer`
Processes academic papers, web articles, and technical documentation using `extract_citations.py` and `format_summary.py` to generate comparative analyses and formatted citation lists [engineering/agent-harness/skills/agent-harness/assets/harnesses/product-team.json:125-152].

Sources: [docs/skills/product-team/code-to-prd.md:1-40](), [commands/code-to-prd.md:20-65]()

---

## Agent Orchestration: cs-product-orchestrator

The product domain agent `cs-product-orchestrator` (`agents/product/cs-product-orchestrator.md`) acts as an outcome-first product lead [product-team/agents/cs-product-orchestrator.md:1-15]. It enforces Matt Pocock-style grill discipline (one sharp question per turn with recommended answers) and orchestrates routing across all 16 lanes.

Diagram: Natural Language Space to Agent Entity Space for Product Orchestration

```mermaid
graph TD
    REQ[""User Slash Command"<br/>/cs:product, /cs:grill-product, /cs:product-loop"] --> AGENT[""agents/product/cs-product-orchestrator.md"<br/>Outcome-First Product Lead Persona"]
    AGENT --> ROUTER[""product-team/skills/product-skills/scripts/product_goal_router.py"<br/>Lane Selection"]
    AGENT --> DISCOVERY[""product-team/skills/product-skills/scripts/discovery_cadence_tracker.py"<br/>Weekly Cadence Audit"]
    AGENT --> LINTER[""product-team/skills/product-skills/scripts/ost_linter.py"<br/>Tree Governance G1-G5"]
    AGENT --> STANDALONE[""Standalone Plugins"<br/>code-to-prd, apple-hig-expert, research-summarizer"]
```

Sources: [product-team/agents/cs-product-orchestrator.md:1-81](), [product-team/skills/product-skills/SKILL.md:42-76]()

---

# Page: Engineering Skills

# Engineering Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/plugin-audit.md](.claude/commands/plugin-audit.md)
- [.hermes/skills/claude-skills/skills-index.json](.hermes/skills/claude-skills/skills-index.json)
- [.vibe/skills/claude-skills/skills-index.json](.vibe/skills/claude-skills/skills-index.json)
- [business-growth/CLAUDE.md](business-growth/CLAUDE.md)
- [business-growth/skills/contract-and-proposal-writer/SKILL.md](business-growth/skills/contract-and-proposal-writer/SKILL.md)
- [c-level-advisor/executive-mentor/skills/board-prep/SKILL.md](c-level-advisor/executive-mentor/skills/board-prep/SKILL.md)
- [c-level-advisor/executive-mentor/skills/challenge/SKILL.md](c-level-advisor/executive-mentor/skills/challenge/SKILL.md)
- [commands/plugin-audit.md](commands/plugin-audit.md)
- [docs/commands/code-to-prd.md](docs/commands/code-to-prd.md)
- [docs/skills/engineering-team/a11y-audit.md](docs/skills/engineering-team/a11y-audit.md)
- [docs/skills/engineering-team/code-reviewer.md](docs/skills/engineering-team/code-reviewer.md)
- [docs/skills/engineering-team/index.md](docs/skills/engineering-team/index.md)
- [docs/skills/product-team/index.md](docs/skills/product-team/index.md)
- [engineering-team/CLAUDE.md](engineering-team/CLAUDE.md)
- [engineering-team/skills/code-reviewer/README.md](engineering-team/skills/code-reviewer/README.md)
- [engineering-team/skills/code-reviewer/SKILL.md](engineering-team/skills/code-reviewer/SKILL.md)
- [engineering-team/skills/code-reviewer/assets/sample_c_clean.c](engineering-team/skills/code-reviewer/assets/sample_c_clean.c)
- [engineering-team/skills/code-reviewer/assets/sample_c_smells.c](engineering-team/skills/code-reviewer/assets/sample_c_smells.c)
- [engineering-team/skills/code-reviewer/assets/sample_csharp_clean.cs](engineering-team/skills/code-reviewer/assets/sample_csharp_clean.cs)
- [engineering-team/skills/code-reviewer/assets/sample_java_clean.java](engineering-team/skills/code-reviewer/assets/sample_java_clean.java)
- [engineering-team/skills/code-reviewer/assets/sample_java_smells.java](engineering-team/skills/code-reviewer/assets/sample_java_smells.java)
- [engineering-team/skills/code-reviewer/expected_outputs/sample_c_clean_quality.json](engineering-team/skills/code-reviewer/expected_outputs/sample_c_clean_quality.json)
- [engineering-team/skills/code-reviewer/expected_outputs/sample_c_smells_quality.json](engineering-team/skills/code-reviewer/expected_outputs/sample_c_smells_quality.json)
- [engineering-team/skills/code-reviewer/expected_outputs/sample_java_clean_quality.json](engineering-team/skills/code-reviewer/expected_outputs/sample_java_clean_quality.json)
- [engineering-team/skills/code-reviewer/expected_outputs/sample_java_smells_quality.json](engineering-team/skills/code-reviewer/expected_outputs/sample_java_smells_quality.json)
- [engineering-team/skills/code-reviewer/scripts/code_quality_checker.py](engineering-team/skills/code-reviewer/scripts/code_quality_checker.py)
- [engineering-team/skills/code-reviewer/scripts/pr_analyzer.py](engineering-team/skills/code-reviewer/scripts/pr_analyzer.py)
- [engineering-team/skills/email-template-builder/SKILL.md](engineering-team/skills/email-template-builder/SKILL.md)
- [engineering-team/skills/incident-commander/SKILL.md](engineering-team/skills/incident-commander/SKILL.md)
- [engineering-team/skills/senior-backend/scripts/backend_decision_engine.py](engineering-team/skills/senior-backend/scripts/backend_decision_engine.py)
- [engineering-team/skills/senior-frontend/scripts/frontend_decision_engine.py](engineering-team/skills/senior-frontend/scripts/frontend_decision_engine.py)
- [engineering-team/skills/stripe-integration-expert/SKILL.md](engineering-team/skills/stripe-integration-expert/SKILL.md)
- [engineering/skills/agent-workflow-designer/SKILL.md](engineering/skills/agent-workflow-designer/SKILL.md)
- [engineering/skills/env-secrets-manager/SKILL.md](engineering/skills/env-secrets-manager/SKILL.md)
- [engineering/skills/git-worktree-manager/SKILL.md](engineering/skills/git-worktree-manager/SKILL.md)
- [engineering/skills/monorepo-navigator/SKILL.md](engineering/skills/monorepo-navigator/SKILL.md)
- [engineering/skills/skill-tester/SKILL.md](engineering/skills/skill-tester/SKILL.md)
- [finance/CLAUDE.md](finance/CLAUDE.md)
- [product-team/CLAUDE.md](product-team/CLAUDE.md)
- [project-management/CLAUDE.md](project-management/CLAUDE.md)
- [ra-qm-team/CLAUDE.md](ra-qm-team/CLAUDE.md)

</details>



## Purpose and Scope

This page provides an overview of the role-based engineering skills located in the `engineering-team/` domain [engineering-team/CLAUDE.md:1-30](). These production-ready agent skills cover software architecture, full-stack development, code review automation, testing, incident management, cloud infrastructure, and specialized platforms. 

As a parent page, this section introduces the core engineering roles and tools at a high level. For advanced engineering capabilities, testing toolkits, and book-derived skills, refer to the child pages:
- For advanced infrastructure, RAG, database design, and CI/CD, see [Advanced Engineering Skills](#2.3.1).
- For automated browser testing, Playwright Pro, and test agents, see [Playwright Pro and Testing Toolkits](#2.3.2).
- For deep learning, reinforcement learning, and book-derived algorithms, see [Learning and Book-Derived Skills](#2.3.3).

Sources: [engineering-team/CLAUDE.md:1-30](), [docs/skills/engineering-team/index.md:1-15]()

## Role-Based Engineering Skills (`engineering-team/`)

The engineering domain organizes competencies by engineering roles and operational responsibilities. These include senior architecture and development roles, security operations, quality assurance, and specialized data platforms.

```mermaid
graph TB
    subgraph "Engineering Domain (engineering-team/)"
        ROLES["Role-Based Skills<br/>senior-architect, senior-frontend,<br/>senior-backend, senior-fullstack"]
        REVIEW["Code Review & Quality<br/>code-reviewer, tdd-guide, a11y-audit"]
        OPS["Operations & Reliability<br/>incident-commander, senior-devops"]
        DATA["Specialized Platforms<br/>snowflake, google-workspace-cli"]
    end
    
    ROLES -->|"enforces quality"| REVIEW
    REVIEW -->|"validates delivery"| OPS
    OPS -->|"manages infrastructure"| DATA
```

### Core Architecture and Development Roles
- **Senior Engineers**: `senior-architect`, `senior-frontend`, `senior-backend`, `senior-fullstack` provide system design templates, API scaffolding, and project structure generation [engineering-team/CLAUDE.md:7-11]().
- **Specialized Domains**: AI/ML/Data roles (`senior-data-scientist`, `senior-data-engineer`, `senior-ml-engineer`, `senior-prompt-engineer`, `senior-computer-vision`) manage data pipelines, MLOps, and LLM integrations [engineering-team/CLAUDE.md:26-29]().

Sources: [engineering-team/CLAUDE.md:1-30](), [docs/skills/engineering-team/index.md:1-75]()

## Code Review and Quality Assurance

The `code-reviewer` skill provides automated analysis of pull requests across numerous programming languages, detecting complexity, risks, code smells, and SOLID violations [engineering-team/skills/code-reviewer/SKILL.md:1-122]().

### Code Review and Quality Tooling

```mermaid
graph LR
    subgraph "Code Review Pipeline"
        DIFF["git diff / PR<br/>pr_analyzer.py"]
        QUALITY["Source Code<br/>code_quality_checker.py"]
        REPORT["Review Report<br/>review_report_generator.py"]
    end
    
    DIFF -->|"complexity & risk score"| REPORT
    QUALITY -->|"SOLID & smell detection"| REPORT
```

- **`pr_analyzer.py`**: Analyzes git diffs to detect hardcoded secrets, SQL injection patterns, debug statements, and risk categorizations [engineering-team/skills/code-reviewer/SKILL.md:63-93]().
- **`code_quality_checker.py`**: Evaluates functions against universal thresholds (e.g., function length > 50 lines, nesting > 4 levels, cyclomatic complexity > 10) [engineering-team/skills/code-reviewer/SKILL.md:95-121]().
- **`review_report_generator.py`**: Synthesizes findings into actionable markdown or JSON review verdicts [engineering-team/skills/code-reviewer/SKILL.md:126-151]().

Complementing code review, skills like `tdd-guide` and `a11y-audit` enforce test-driven development workflows and WCAG 2.2 accessibility compliance [engineering-team/CLAUDE.md:11-16]().

Sources: [engineering-team/skills/code-reviewer/SKILL.md:1-151](), [engineering-team/CLAUDE.md:1-20]()

## Operations, Security, and Specialized Platforms

Operational resilience and platform administration are handled via specialized command-line and agent skills:
- **Incident Commander**: Manages SEV1-SEV4 triage, incident taxonomies, and post-mortem workflows.
- **Security & SecOps**: `senior-secops`, `senior-security`, `incident-response`, and `threat-detection` handle vulnerability management, threat modeling, and IOC sweeps [engineering-team/CLAUDE.md:18-25]().
- **Data & Cloud Platforms**: `snowflake-development` optimizes SQL queries and data pipelines [engineering-team/CLAUDE.md:16](), while `google-workspace-cli` and `ms365-tenant-manager` streamline enterprise administration [engineering-team/CLAUDE.md:11]().

Sources: [engineering-team/CLAUDE.md:18-30](), [docs/skills/engineering-team/index.md:70-150]()

## Child Page Index

For deeper technical implementation, code examples, and advanced tooling specifications, proceed to the child pages:
- [Advanced Engineering Skills](#2.3.1) — Covers POWERFUL-tier engineering plugins, RAG architecture, database design, SLO tracking, and chaos engineering.
- [Playwright Pro and Testing Toolkits](#2.3.2) — Covers automated end-to-end browser testing, test generation agents, and testrail/browserstack integrations.
- [Learning and Book-Derived Skills](#2.3.3) — Covers deep learning model arithmetic, capacity planning, and book-to-skill conversion pipelines.

Sources: [Engineering Skills](#2.3)

---

# Page: Advanced Engineering Skills

# Advanced Engineering Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/skills/engineering/ci-cd-pipeline-builder.md](docs/skills/engineering/ci-cd-pipeline-builder.md)
- [docs/skills/engineering/mcp-server-builder.md](docs/skills/engineering/mcp-server-builder.md)
- [docs/skills/engineering/performance-profiler.md](docs/skills/engineering/performance-profiler.md)
- [docs/skills/ra-qm-team/capa-officer.md](docs/skills/ra-qm-team/capa-officer.md)
- [docs/skills/ra-qm-team/quality-documentation-manager.md](docs/skills/ra-qm-team/quality-documentation-manager.md)
- [docs/skills/ra-qm-team/quality-manager-qmr.md](docs/skills/ra-qm-team/quality-manager-qmr.md)
- [docs/skills/ra-qm-team/quality-manager-qms-iso13485.md](docs/skills/ra-qm-team/quality-manager-qms-iso13485.md)
- [engineering/llm-cost-optimizer/.claude-plugin/plugin.json](engineering/llm-cost-optimizer/.claude-plugin/plugin.json)
- [engineering/prompt-governance/.claude-plugin/plugin.json](engineering/prompt-governance/.claude-plugin/plugin.json)
- [engineering/skills/api-design-reviewer/SKILL.md](engineering/skills/api-design-reviewer/SKILL.md)
- [engineering/skills/changelog-generator/SKILL.md](engineering/skills/changelog-generator/SKILL.md)
- [engineering/skills/ci-cd-pipeline-builder/SKILL.md](engineering/skills/ci-cd-pipeline-builder/SKILL.md)
- [engineering/skills/ci-cd-pipeline-builder/references/pipeline-design-notes.md](engineering/skills/ci-cd-pipeline-builder/references/pipeline-design-notes.md)
- [engineering/skills/codebase-onboarding/SKILL.md](engineering/skills/codebase-onboarding/SKILL.md)
- [engineering/skills/dependency-auditor/SKILL.md](engineering/skills/dependency-auditor/SKILL.md)
- [engineering/skills/mcp-server-builder/SKILL.md](engineering/skills/mcp-server-builder/SKILL.md)
- [engineering/skills/mcp-server-builder/references/production-hardening-guide.md](engineering/skills/mcp-server-builder/references/production-hardening-guide.md)
- [engineering/skills/migration-architect/SKILL.md](engineering/skills/migration-architect/SKILL.md)
- [engineering/skills/observability-designer/SKILL.md](engineering/skills/observability-designer/SKILL.md)
- [engineering/skills/performance-profiler/SKILL.md](engineering/skills/performance-profiler/SKILL.md)
- [engineering/skills/performance-profiler/references/optimization-playbook.md](engineering/skills/performance-profiler/references/optimization-playbook.md)
- [engineering/skills/runbook-generator/SKILL.md](engineering/skills/runbook-generator/SKILL.md)
- [engineering/skills/ship-gate/SKILL.md](engineering/skills/ship-gate/SKILL.md)
- [engineering/skills/ship-gate/references/checks.md](engineering/skills/ship-gate/references/checks.md)
- [engineering/skills/ship-gate/references/patterns.md](engineering/skills/ship-gate/references/patterns.md)
- [engineering/skills/ship-gate/scripts/ship_gate_scanner.py](engineering/skills/ship-gate/scripts/ship_gate_scanner.py)
- [engineering/skills/skill-security-auditor/SKILL.md](engineering/skills/skill-security-auditor/SKILL.md)
- [engineering/skills/skill-security-auditor/references/threat-model.md](engineering/skills/skill-security-auditor/references/threat-model.md)
- [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py](engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py)
- [engineering/terraform-patterns/.claude-plugin/plugin.json](engineering/terraform-patterns/.claude-plugin/plugin.json)
- [finance/business-investment-advisor/.claude-plugin/plugin.json](finance/business-investment-advisor/.claude-plugin/plugin.json)
- [marketing-skill/video-content-strategist/.claude-plugin/plugin.json](marketing-skill/video-content-strategist/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This wiki page documents the **POWERFUL-tier** engineering skills located in the `engineering/` domain of the repository. These advanced capabilities provide production-grade automation for API-to-LLM bridge generation (`mcp-server-builder`), pre-installation security analysis (`skill-security-auditor`), system performance profiling (`performance-profiler`), CI/CD baseline generation (`ci-cd-pipeline-builder`), pre-production deployment gating (`ship-gate`), and infrastructure-as-code pattern enforcement (`terraform-patterns`). 

Targeted at senior engineers and architects, this document details script interfaces, data flows, and internal classes for each skill module.

Sources: 
- `engineering/skills/mcp-server-builder/SKILL.md`
- `engineering/skills/skill-security-auditor/SKILL.md`
- `engineering/skills/performance-profiler/SKILL.md`
- `engineering/skills/ci-cd-pipeline-builder/SKILL.md`
- `engineering/skills/ship-gate/SKILL.md`

---

## MCP Server Builder (`mcp-server-builder`)

The `mcp-server-builder` skill standardizes the translation of OpenAPI specifications into Model Context Protocol (MCP) server scaffolds in Python and TypeScript [engineering/skills/mcp-server-builder/SKILL.md:14-19](). 

### Architecture & Data Flow

```mermaid
graph TD
    A["OpenAPIInput"] -->|"openapi_to_mcp.py"| B["ToolManifest"]
    B -->|"mcp_validator.py"| C["ValidationResult"]
    C -->|"Strict Mode Check"| D["PythonOrTSScaffold"]

    subgraph "Code Entity Space"
    A
    B
    C
    D
    end
```
Sources: 
- `engineering/skills/mcp-server-builder/SKILL.md`

### Core Scripts and Interfaces
- `scripts/openapi_to_mcp.py`: Parses OpenAPI JSON/YAML from stdin or `--input` [engineering/skills/mcp-server-builder/SKILL.md:43-55]() and emits tool manifests along with starter server code (`--language python` or `--language typescript`) [engineering/skills/mcp-server-builder/SKILL.md:43-48]().
- `scripts/mcp_validator.py`: Evaluates generated `tool_manifest.json` files for naming collisions, empty required fields, and schema compliance under strict exit codes [engineering/skills/mcp-server-builder/SKILL.md:57-65]().

Sources: 
- `engineering/skills/mcp-server-builder/SKILL.md`

---

## Skill Security Auditor (`skill-security-auditor`)

The `skill-security-auditor` scans third-party AI agent skills for command injection, code execution risks, and malicious obfuscation before local installation [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:3-14]().

### Data Structures & Audit Lifecycle

```mermaid
graph TD
    A["TargetDirectory"] -->|"walk_files"| B["AuditReport"]
    B -->|"CODE_PATTERNS"| C["FindingCollection"]
    C -->|"Severity Evaluation"| D["VerdictDecision"]

    subgraph "Code Entity Space"
    B["AuditReport.to_dict()"]
    C["Finding"]
    D["Severity.CRITICAL"]
    end
```
Sources: 
- `engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py`

### Key Classes and Functions
- `Severity` (`IntEnum`): Classifies findings into `INFO`, `HIGH`, and `CRITICAL` levels [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:39-43]().
- `Finding` (`dataclass`): Holds violation context including `severity`, `category`, `file`, `line`, and recommended `fix` [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:58-66]().
- `AuditReport` (`dataclass`): Aggregates scan stats and computes exit verdicts (`PASS`, `WARN`, `FAIL`) via `verdict` property [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:74-101]().
- `CODE_PATTERNS`: Regex rule bank targeting risky calls such as `os.system()`, `eval()`, `exec()`, and `subprocess.run(..., shell=True)` [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:127-149]().

Sources: 
- `engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py`

---

## Performance Profiler (`performance-profiler`)

The `performance-profiler` skill guides systematic performance investigations across Node.js, Python, and Go applications, focusing on CPU bottlenecks, memory leaks, and query inefficiencies [engineering/skills/performance-profiler/SKILL.md:3-16]().

### Execution Flow and Rules
1. **Baseline Measurement**: Record P50, P95, P99 latency, request rates, error rates, and memory consumption before making modifications [engineering/skills/performance-profiler/references/optimization-playbook.md:22-31]().
2. **Targeted Profiling**: Execute language-specific profilers (py-spy for Python, pprof for Go, V8 heap snapshots for Node.js) [engineering/skills/performance-profiler/SKILL.md:20-21]().
3. **Remediation & Verification**: Apply fixes iteratively (e.g., eliminating N+1 queries, introducing dynamic imports) and re-run load tests via `k6` or `Artillery` [engineering/skills/performance-profiler/SKILL.md:16]().

Sources: 
- `engineering/skills/performance-profiler/SKILL.md`
- `engineering/skills/performance-profiler/references/optimization-playbook.md`

---

## CI/CD Pipeline Builder (`ci-cd-pipeline-builder`)

The `ci-cd-pipeline-builder` analyzes project dependencies and lockfiles to automatically generate environment-aware CI/CD pipelines [engineering/skills/ci-cd-pipeline-builder/SKILL.md:3-23]().

### Script Modules
- `scripts/stack_detector.py`: Scans repository files to detect language runtimes, testing frameworks, and build tools, outputting JSON payloads [engineering/skills/ci-cd-pipeline-builder/SKILL.md:37-40]().
- `scripts/pipeline_generator.py`: Converts stack detection payloads into GitHub Actions (`.github/workflows/ci.yml`) or GitLab CI configurations (`.gitlab-ci.yml`) [engineering/skills/ci-cd-pipeline-builder/SKILL.md:46-58]().

Sources: 
- `engineering/skills/ci-cd-pipeline-builder/SKILL.md`

---

## Ship Gate (`ship-gate`)

The `ship-gate` skill executes pre-production audits across application codebases to prevent shipping unvalidated secrets, database misconfigurations, or unhandled security flaws [engineering/skills/ship-gate/scripts/ship_gate_scanner.py:3-20]().

### Core Scanning Architecture

```mermaid
graph TD
    A["TargetDirectory"] -->|"walk_files"| B["StackDetection"]
    B -->|"grep_files"| C["CheckDefExecution"]
    C -->|"Result Collection"| D["ExitCodeEvaluation"]

    subgraph "Code Entity Space"
    B["Stack"]
    C["CheckDef"]
    D["Result"]
    end
```
Sources: 
- `engineering/skills/ship-gate/scripts/ship_gate_scanner.py`

### Key Data Structures
- `Status` (`Enum`): Represents check outcomes including `PASS`, `FAIL`, `SKIP`, and `MANUAL` [engineering/skills/ship-gate/scripts/ship_gate_scanner.py:76-81]().
- `Severity` (`Enum`): Categorizes check urgency into `CRITICAL`, `HIGH`, and `ADVISORY` [engineering/skills/ship-gate/scripts/ship_gate_scanner.py:83-87]().
- `CheckDef` & `Result`: Define individual compliance rules and group matched findings by file path and line number [engineering/skills/ship-gate/scripts/ship_gate_scanner.py:97-111]().

Sources: 
- `engineering/skills/ship-gate/scripts/ship_gate_scanner.py`

---

## Infrastructure and IaC Plugins

Advanced engineering also encompasses domain-specific infrastructure plugins such as `terraform-patterns` [engineering/terraform-patterns/.claude-plugin/plugin.json:2-3](), alongside container and orchestrator modules.

### Plugin Metadata Overview
- `terraform-patterns`: Provides agent guidance on module design structures, workspace configurations, state management protocols, and security hardening [engineering/terraform-patterns/.claude-plugin/plugin.json:3]().

Sources: 
- `engineering/terraform-patterns/.claude-plugin/plugin.json`

---

# Page: Playwright Pro and Testing Toolkits

# Playwright Pro and Testing Toolkits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c-level-advisor/executive-mentor/.claude-plugin/plugin.json](c-level-advisor/executive-mentor/.claude-plugin/plugin.json)
- [commands/a11y-audit.md](commands/a11y-audit.md)
- [engineering-team/a11y-audit/.claude-plugin/plugin.json](engineering-team/a11y-audit/.claude-plugin/plugin.json)
- [engineering-team/a11y-audit/README.md](engineering-team/a11y-audit/README.md)
- [engineering-team/google-workspace-cli/.claude-plugin/plugin.json](engineering-team/google-workspace-cli/.claude-plugin/plugin.json)
- [engineering-team/playwright-pro/.claude-plugin/plugin.json](engineering-team/playwright-pro/.claude-plugin/plugin.json)
- [engineering-team/playwright-pro/CLAUDE.md](engineering-team/playwright-pro/CLAUDE.md)
- [engineering-team/playwright-pro/README.md](engineering-team/playwright-pro/README.md)
- [engineering-team/playwright-pro/integrations/mcp-servers.example.json](engineering-team/playwright-pro/integrations/mcp-servers.example.json)
- [engineering-team/playwright-pro/skills/browserstack/SKILL.md](engineering-team/playwright-pro/skills/browserstack/SKILL.md)
- [engineering-team/playwright-pro/skills/migrate/SKILL.md](engineering-team/playwright-pro/skills/migrate/SKILL.md)
- [engineering-team/playwright-pro/skills/pw/SKILL.md](engineering-team/playwright-pro/skills/pw/SKILL.md)
- [engineering-team/playwright-pro/skills/testrail/SKILL.md](engineering-team/playwright-pro/skills/testrail/SKILL.md)
- [engineering-team/self-improving-agent/.claude-plugin/plugin.json](engineering-team/self-improving-agent/.claude-plugin/plugin.json)
- [engineering-team/self-improving-agent/skills/self-improving-agent/SKILL.md](engineering-team/self-improving-agent/skills/self-improving-agent/SKILL.md)
- [engineering-team/snowflake-development/.claude-plugin/plugin.json](engineering-team/snowflake-development/.claude-plugin/plugin.json)
- [engineering/agenthub/.claude-plugin/plugin.json](engineering/agenthub/.claude-plugin/plugin.json)
- [engineering/autoresearch-agent/.claude-plugin/plugin.json](engineering/autoresearch-agent/.claude-plugin/plugin.json)
- [engineering/docker-development/.claude-plugin/plugin.json](engineering/docker-development/.claude-plugin/plugin.json)
- [engineering/helm-chart-builder/.claude-plugin/plugin.json](engineering/helm-chart-builder/.claude-plugin/plugin.json)
- [product-team/research-summarizer/.claude-plugin/plugin.json](product-team/research-summarizer/.claude-plugin/plugin.json)

</details>



This page documents the `playwright-pro` plugin (`pw`), its underlying testing skills, specialized test agents, 55 production-ready test templates, manual MCP server integrations (TestRail and BrowserStack), and the validation flows associated with test-driven development (`tdd-guide`) and test execution (`skill-tester`).

---

## 1. Plugin Architecture and Manifest (`playwright-pro`)

The `playwright-pro` plugin is structured as a self-contained domain module inside the repository, exposing production-grade end-to-end testing capabilities for AI coding agents. The plugin manifest (`plugin.json`) defines its entry points, versioning (`2.9.0`), and skill directories [engineering-team/playwright-pro/.claude-plugin/plugin.json:1-15]().

The following diagram bridges natural language prompt inputs and slash commands to the underlying code entities and skill packages within the repository.

```mermaid
graph TD
    UserCommand["User Slash Command (/pw:generate /pw:fix /pw:testrail)"] --> SkillRouter["Plugin Skill Router (skills/pw/SKILL.md)"]
    SkillRouter --> CoreGen["Test Generator (skills/pw/SKILL.md)"]
    SkillRouter --> TestRailMod["TestRail Sync (skills/testrail/SKILL.md)"]
    SkillRouter --> BrowserStackMod["Cloud Grid (skills/browserstack/SKILL.md)"]
    
    SubagentLaunch["Agent Orchestration"] --> TestArchitect["test-architect Agent"]
    SubagentLaunch --> TestDebugger["test-debugger Agent"]
    SubagentLaunch --> MigrationPlanner["migration-planner Agent"]

    CoreGen --> TemplateLibrary["Templates (templates/README.md)"]
    TestRailMod --> TestRailMCP["MCP Server (integrations/testrail-mcp)"]
    BrowserStackMod --> BrowserStackMCP["MCP Server (integrations/browserstack-mcp)"]

    classDef default stroke:#000,fill:#fff;
```

Sources: `engineering-team/playwright-pro/.claude-plugin/plugin.json:1-15`, `engineering-team/playwright-pro/README.md:1-51`, `engineering-team/playwright-pro/skills/pw/SKILL.md:1-25`

---

## 2. Core Testing Skills and Command Set

The plugin exposes 9 specialized slash commands that translate user requirements into robust, self-healing Playwright test suites [engineering-team/playwright-pro/README.md:17-30](). 

### Available Commands

| Command | Target Action | Implementation Reference |
|---|---|---|
| `/pw:pw-init` | Scaffolds Playwright configuration, CI pipelines, and initial tests | `engineering-team/playwright-pro/README.md:21` |
| `/pw:generate <spec>` | Generates tests from user stories, URLs, or component names | `engineering-team/playwright-pro/README.md:22` |
| `/pw:pw-review` | Scans existing tests for anti-patterns and coverage deficiencies | `engineering-team/playwright-pro/README.md:23` |
| `/pw:fix <test>` | Diagnoses and resolves flaky or failing test executions | `engineering-team/playwright-pro/README.md:24` |
| `/pw:migrate` | Converts legacy Cypress or Selenium suites to Playwright | `engineering-team/playwright-pro/README.md:25` |
| `/pw:coverage` | Evaluates tested paths against application specifications | `engineering-team/playwright-pro/README.md:26` |
| `/pw:testrail` | Synchronizes test cases, runs, and results with TestRail | `engineering-team/playwright-pro/README.md:27` |
| `/pw:browserstack` | Dispatches execution across the BrowserStack cloud grid | `engineering-team/playwright-pro/README.md:28` |
| `/pw:report` | Formats custom test metrics and coverage summaries | `engineering-team/playwright-pro/README.md:29` |

### Golden Rules and Locator Priority

To maintain deterministic execution, all generated code adheres strictly to 10 golden rules enforced by the plugin context [engineering-team/playwright-pro/CLAUDE.md:5-17]():
1. **`getByRole()` over CSS/XPath** — Prioritizes user-facing accessibility semantics.
2. **Zero `page.waitForTimeout()`** — Enforces web-first assertions (`expect(locator).toBeVisible()`).
3. **Web-first assertions** — Utilizes auto-retrying `expect(locator)` matchers.
4. **Test isolation** — Prohibits shared state and execution-order coupling.
5. **Configuration-driven URLs** — Mandates `baseURL` usage in `playwright.config.ts`.

Sources: `engineering-team/playwright-pro/README.md:17-30`, `engineering-team/playwright-pro/CLAUDE.md:1-31`, `engineering-team/playwright-pro/skills/pw/SKILL.md:10-25`

---

## 3. Specialized Test Agents and Templates

Playwright Pro bundles specialized subagents and 55 pre-configured parameterizable test templates covering diverse domain requirements [engineering-team/playwright-pro/README.md:46-69]().

### Specialized Agents
* **`test-architect`**: Formulates end-to-end test strategies, fixture hierarchies, and directory layouts for complex applications [engineering-team/playwright-pro/README.md:48]().
* **`test-debugger`**: Systematic diagnostic agent analyzing traces, screenshots, and network failures using a structured taxonomy [engineering-team/playwright-pro/README.md:49]().
* **`migration-planner`**: Constructs file-by-file conversion matrices when porting legacy test frameworks to Playwright [engineering-team/playwright-pro/README.md:50]().

### Template Distribution
The 55 bundled templates span authentication (8), CRUD operations (6), checkout flows (6), search parameters (5), forms (6), dashboards (5), settings (4), onboarding (4), notifications (3), API verification (5), and accessibility audits (3) [engineering-team/playwright-pro/README.md:56-69]().

Sources: `engineering-team/playwright-pro/README.md:46-69`, `engineering-team/playwright-pro/skills/pw/SKILL.md:89-95`

---

## 4. MCP Integrations and Manual Registration

Optional integrations with TestRail and BrowserStack rely on Model Context Protocol (MCP) servers. Due to repository policies regarding vendored dependencies (`node_modules`), these servers are **not auto-registered** in the default plugin configuration (Issue #978) [engineering-team/playwright-pro/README.md:81-90]().

The integration and data synchronization workflow is mapped below:

```mermaid
graph TD
    LocalTestExec["Playwright Test Execution (npx playwright test)"] --> JSONReport["Output Report (test-results.json)"]
    JSONReport --> CLICommand["Command Router (/pw:testrail or /pw:browserstack)"]
    
    CLICommand --> ManualMCPConfig["User MCP Config (.mcp.json)"]
    ManualMCPConfig --> TestRailServer["Node Process (integrations/testrail-mcp/src/index.ts)"]
    ManualMCPConfig --> BrowserStackServer["Node Process (integrations/browserstack-mcp/src/index.ts)"]

    TestRailServer --> TestRailAPI["TestRail Cloud API"]
    BrowserStackServer --> BrowserStackCloud["BrowserStack CDP Endpoint"]

    classDef default stroke:#000,fill:#fff;
```

### Manual Setup Instructions
1. Navigate to the integration directory: `cd integrations/testrail-mcp` or `cd integrations/browserstack-mcp` [engineering-team/playwright-pro/README.md:86-88]().
2. Install dependencies locally: `npm install` [engineering-team/playwright-pro/README.md:88]().
3. Register the server in your project or user MCP configuration using `integrations/mcp-servers.example.json` as a reference template [engineering-team/playwright-pro/integrations/mcp-servers.example.json:1-27]().
4. Configure required environment variables (`TESTRAIL_URL`, `TESTRAIL_USER`, `TESTRAIL_API_KEY` or `BROWSERSTACK_USERNAME`, `BROWSERSTACK_ACCESS_KEY`) [engineering-team/playwright-pro/README.md:96-108]().

Sources: `engineering-team/playwright-pro/README.md:81-111`, `engineering-team/playwright-pro/skills/testrail/SKILL.md:13-30`, `engineering-team/playwright-pro/skills/browserstack/SKILL.md:13-29`, `engineering-team/playwright-pro/integrations/mcp-servers.example.json:1-27`

---

## 5. Validation Flows and Quality Gates

The plugin integrates tightly with validation and review loops to ensure code quality before commits are finalized [engineering-team/playwright-pro/skills/pw/SKILL.md:37-41]().

### Validation Checkpoints
* **Post-Generation Review**: Following `/pw:generate`, agents execute `/pw:pw-review` to inspect tests for locator anti-patterns, missing assertions, and isolation breaches [engineering-team/playwright-pro/skills/pw/SKILL.md:38]().
* **Regression Verification**: Following `/pw:fix`, test suites are re-run locally (`npx playwright test`) to confirm that regression boundaries are respected [engineering-team/playwright-pro/skills/pw/SKILL.md:39]().
* **Migration Coverage Parity**: Following `/pw:migrate`, `/pw:coverage` validates that all test cases mapped from legacy suites have functional equivalents in the generated Playwright code [engineering-team/playwright-pro/skills/pw/SKILL.md:40]().

Sources: `engineering-team/playwright-pro/skills/pw/SKILL.md:37-41`, `engineering-team/playwright-pro/CLAUDE.md:35-64`

---

# Page: Learning and Book-Derived Skills

# Learning and Book-Derived Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/book-to-skill/.claude-plugin/plugin.json](engineering/book-to-skill/.claude-plugin/plugin.json)
- [engineering/book-to-skill/README.md](engineering/book-to-skill/README.md)
- [engineering/book-to-skill/skills/book-to-skill/SKILL.md](engineering/book-to-skill/skills/book-to-skill/SKILL.md)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_skill_validator.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_skill_validator.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/docx.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/docx.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/epub.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/epub.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/pdf.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/pdf.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/utils.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/utils.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/zip_safety.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/zip_safety.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/extract_document.py](engineering/book-to-skill/skills/book-to-skill/scripts/extract_document.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py](engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/token_budget_estimator.py](engineering/book-to-skill/skills/book-to-skill/scripts/token_budget_estimator.py)
- [engineering/boost-asio-pro/SKILL.md](engineering/boost-asio-pro/SKILL.md)
- [engineering/boost-asio-pro/references/build.md](engineering/boost-asio-pro/references/build.md)
- [engineering/boost-asio-pro/references/classic-boost.md](engineering/boost-asio-pro/references/classic-boost.md)
- [engineering/boost-asio-pro/references/coroutines.md](engineering/boost-asio-pro/references/coroutines.md)
- [engineering/boost-asio-pro/references/pre-cpp20.md](engineering/boost-asio-pro/references/pre-cpp20.md)
- [engineering/boost-asio-pro/references/ssl.md](engineering/boost-asio-pro/references/ssl.md)
- [engineering/deep-learning-book/.claude-plugin/authoring-notes.json](engineering/deep-learning-book/.claude-plugin/authoring-notes.json)
- [engineering/deep-learning-book/.claude-plugin/plugin.json](engineering/deep-learning-book/.claude-plugin/plugin.json)
- [engineering/deep-learning-book/README.md](engineering/deep-learning-book/README.md)
- [engineering/deep-learning-book/agents/cs-deep-learning-tutor.md](engineering/deep-learning-book/agents/cs-deep-learning-tutor.md)
- [engineering/deep-learning-book/commands/cs-deep-learning.md](engineering/deep-learning-book/commands/cs-deep-learning.md)
- [engineering/deep-learning-book/commands/cs-dl-diagnose.md](engineering/deep-learning-book/commands/cs-dl-diagnose.md)
- [engineering/deep-learning-book/commands/cs-dl-reading-path.md](engineering/deep-learning-book/commands/cs-dl-reading-path.md)
- [engineering/deep-learning-book/skills/deep-learning-book/SKILL.md](engineering/deep-learning-book/skills/deep-learning-book/SKILL.md)
- [engineering/deep-learning-book/skills/deep-learning-book/assets/example_layer_spec.json](engineering/deep-learning-book/skills/deep-learning-book/assets/example_layer_spec.json)
- [engineering/deep-learning-book/skills/deep-learning-book/scripts/capacity_planner.py](engineering/deep-learning-book/skills/deep-learning-book/scripts/capacity_planner.py)
- [engineering/deep-learning-book/skills/deep-learning-book/scripts/model_arithmetic.py](engineering/deep-learning-book/skills/deep-learning-book/scripts/model_arithmetic.py)
- [engineering/deep-learning-book/skills/deep-learning-book/scripts/reading_path_planner.py](engineering/deep-learning-book/skills/deep-learning-book/scripts/reading_path_planner.py)
- [scripts/smoke_exceptions.txt](scripts/smoke_exceptions.txt)

</details>



## Purpose and Scope
This page covers the advanced learning and book-derived domains within the repository: the `deep-learning-book` study suite, the `boost-asio-pro` C++ networking guide, and the end-to-end `book-to-skill` compilation pipeline. These skills bridge foundational texts, specialized systems programming manuals, and document-to-agent translation mechanics.

---

## 1. Deep Learning Book Plugin (`deep-learning-book`)
The `deep-learning-book` plugin operationalizes Ian Goodfellow, Yoshua Bengio, and Aaron Courville's *Deep Learning* (MIT Press, 2016). It avoids copyright infringement by pointing to the official web publication (`deeplearningbook.org`) while embedding deterministic planning, shape arithmetic, and training diagnostics scripts.

### Key Scripts and Classes
- `reading_path_planner.py`: Computes prerequisite-closed reading paths through the 20 chapters based on user goals, background profiles (`none`, `math`, `applied`, `research`), and available weekly hours [engineering/deep-learning-book/skills/deep-learning-book/scripts/reading_path_planner.py:1-97](). It returns strict exit codes (e.g., exit `3` for out-of-scope topics like RLHF, exit `4` for unroutable goals) [engineering/deep-learning-book/skills/deep-learning-book/scripts/reading_path_planner.py:17-22]().
- `model_arithmetic.py`: Evaluates parameters, FLOPs/MACs, and activation memory per layer for linear, conv2d, pool2d, embedding, layernorm, and multi-head attention (MHA) layers [engineering/deep-learning-book/skills/deep-learning-book/scripts/model_arithmetic.py:1-48](). It parses JSON layer specs [engineering/deep-learning-book/skills/deep-learning-book/assets/example_layer_spec.json:1-41]() and raises `ShapeError` (exit `5`) on consecutive layer mismatches [engineering/deep-learning-book/skills/deep-learning-book/scripts/model_arithmetic.py:31-36]().
- `capacity_planner.py`: Combines the Chapter 5 bias-variance budget with Chapter 7 regularizers and double-descent corrections for overparameterized regimes [engineering/deep-learning-book/skills/deep-learning-book/scripts/capacity_planner.py:1-86]().

### Agents and Commands
- `cs-deep-learning-tutor`: Serves as the persona agent enforcing hard rules against raw text reproduction, requiring 2016-to-2026 delta checks [engineering/deep-learning-book/agents/cs-deep-learning-tutor.md:1-38]().
- `/cs:deep-learning`, `/cs:dl-reading-path`, and `/cs:dl-diagnose`: Slash commands routing user inquiries to the underlying scripts and chapter indices [engineering/deep-learning-book/commands/cs-deep-learning.md:1-46](), [engineering/deep-learning-book/commands/cs-dl-reading-path.md:1-33](), [engineering/deep-learning-book/commands/cs-dl-diagnose.md:1-45]().

### Diagram: Deep Learning Book Tool Architecture
```mermaid
graph TD
    User["User Query"] --> Cmd["/cs:deep-learning commands/cs-deep-learning.md"]
    Cmd --> Agent["cs-deep-learning-tutor agents/cs-deep-learning-tutor.md"]
    Agent --> Planner["reading_path_planner.py"]
    Agent --> Arithmetic["model_arithmetic.py"]
    Agent --> Capacity["capacity_planner.py"]
    Planner --> OutPath["Prerequisite-Closed Path"]
    Arithmetic --> OutMath["Shape & FLOP Report"]
    Capacity --> OutCap["Double-Descent Regularization Plan"]
```
**Sources:** [engineering/deep-learning-book/skills/deep-learning-book/scripts/reading_path_planner.py:1-159](), [engineering/deep-learning-book/skills/deep-learning-book/scripts/model_arithmetic.py:1-48](), [engineering/deep-learning-book/agents/cs-deep-learning-tutor.md:1-38](), [engineering/deep-learning-book/commands/cs-deep-learning.md:1-46]()

---

## 2. Boost Asio Pro Plugin (`boost-asio-pro`)
The `boost-asio-pro` skill provides production-grade architectural guidance for asynchronous C++ network programming using Boost.Asio. 

### Reference Guides
- `build.md`: CMake integration, target configuration, and header-only vs. compiled library linking [engineering/boost-asio-pro/references/build.md]().
- `coroutines.md`: Modern C++20 coroutine patterns (`co_await`, `co_yield`) with Asio `yield_context` and `awaitable` [engineering/boost-asio-pro/references/coroutines.md]().
- `pre-cpp20.md`: Callback-heavy, future/promise, and `boost::asio::spawn` stackful coroutine patterns for older C++ standards [engineering/boost-asio-pro/references/pre-cpp20.md]().
- `ssl.md`: Secure socket streams, context configuration, and handshake lifecycles [engineering/boost-asio-pro/references/ssl.md]().
- `classic-boost.md`: Legacy reactor patterns and io_service execution loops [engineering/boost-asio-pro/references/classic-boost.md]().

**Sources:** [engineering/boost-asio-pro/SKILL.md](), [engineering/boost-asio-pro/references/build.md](), [engineering/boost-asio-pro/references/coroutines.md]()

---

## 3. Book-to-Skill Conversion Pipeline (`book-to-skill`)
The `book-to-skill` plugin transforms raw documentation, specs, or books (PDF, EPUB, DOCX, HTML, Markdown, etc.) into structured, memory-efficient agent knowledge bases [engineering/book-to-skill/README.md:1-26]().

### Output File Budgets & Structure
| File | Contents | Token Budget |
|------|----------|--------------|
| `SKILL.md` | Core frameworks + chapter index + topic index | < 4,000 tokens (resident) |
| `chapters/chNN-*.md` | One summary per chapter | 800–3,000 tokens (on demand) |
| `glossary.md` | Alphabetized terms with chapter pointers | < 1,500 tokens |
| `patterns.md` | Techniques and design patterns with trade-offs | < 2,000 tokens |
| `cheatsheet.md` | Decision rules, thresholds, matrices | < 1,200 tokens |

**Sources:** [engineering/book-to-skill/README.md:15-24]()

### Toolchain Scripts
- `extract_document.py`: Multi-format extractor supporting invisible Unicode sanitization, XXE defense, and chapter detection across Latin, Roman, and CJK heading styles [engineering/book-to-skill/README.md:81]().
- `token_budget_estimator.py`: Models context-dump versus discovery-loop versus compiled-skill costs pre-flight [engineering/book-to-skill/README.md:83]().
- `book_skill_validator.py`: Evaluates frontmatter host lenses, safety rules, token budget limits, and index cross-references [engineering/book-to-skill/README.md:82]().
- `skill_plugin_emitter.py`: Wraps a generated skill into a repository-compliant plugin directory [engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py:1-19]() containing `.claude-plugin/plugin.json` [engineering/book-to-skill/.claude-plugin/plugin.json:1-15](), authoring notes, agents, commands, and README.

### Rights Gating and Manifest Conventions
`skill_plugin_emitter.py` enforces rights gates. When invoked with `--distribution shareable`, it aborts unless `--rights` explicitly provides a valid legal basis (`public-domain`, `open-license`, `internal-docs`, `author-permission`) [engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py:24-30](). Provenance metadata is stored exclusively in `authoring-notes.json` rather than `plugin.json` to prevent Claude Code manifest rejection on unknown keys [engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py:28-30]().

### Diagram: Document-to-Skill Conversion Pipeline
```mermaid
graph TD
    SourceDoc["Raw Source PDF/EPUB/DOCX"] --> Extractor["extract_document.py"]
    Extractor --> FullText["full_text.txt & metadata.json"]
    FullText --> Estimator["token_budget_estimator.py"]
    Estimator --> AgentGen["Agent Compiles Knowledge Base"]
    AgentGen --> Validator["book_skill_validator.py"]
    Validator --> Emitter["skill_plugin_emitter.py"]
    Emitter --> Manifest[".claude-plugin/plugin.json"]
    Emitter --> PluginPackage["Packaged Plugin Directory"]
```
**Sources:** [engineering/book-to-skill/README.md:77-85](), [engineering/book-to-skill/skills/book-to-skill/scripts/skill_plugin_emitter.py:1-42](), [engineering/book-to-skill/.claude-plugin/plugin.json:1-15]()

---

# Page: C-Level Advisory Skills

# C-Level Advisory Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL_PIPELINE.md](SKILL_PIPELINE.md)
- [business-growth/.claude-plugin/plugin.json](business-growth/.claude-plugin/plugin.json)
- [business-growth/skills/customer-success-manager/scripts/health_score_calculator.py](business-growth/skills/customer-success-manager/scripts/health_score_calculator.py)
- [business-growth/skills/revenue-operations/scripts/pipeline_analyzer.py](business-growth/skills/revenue-operations/scripts/pipeline_analyzer.py)
- [c-level-advisor/.claude-plugin/plugin.json](c-level-advisor/.claude-plugin/plugin.json)
- [c-level-advisor/CLAUDE.md](c-level-advisor/CLAUDE.md)
- [c-level-advisor/arquiteto-de-empresa/.claude-plugin/plugin.json](c-level-advisor/arquiteto-de-empresa/.claude-plugin/plugin.json)
- [c-level-advisor/arquiteto-de-empresa/README.md](c-level-advisor/arquiteto-de-empresa/README.md)
- [c-level-advisor/arquiteto-de-empresa/commands/cs-arquiteto.md](c-level-advisor/arquiteto-de-empresa/commands/cs-arquiteto.md)
- [c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/SKILL.md](c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/SKILL.md)
- [c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/assets/exemplo-bundle/index.md](c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/assets/exemplo-bundle/index.md)
- [c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/assets/exemplo-bundle/log.md](c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/assets/exemplo-bundle/log.md)
- [c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/references/phase_playbook.md](c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/references/phase_playbook.md)
- [c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/scripts/index_generator.py](c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/scripts/index_generator.py)
- [c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/scripts/okf_linter.py](c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/scripts/okf_linter.py)
- [c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/scripts/scaffold_bundle.py](c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/scripts/scaffold_bundle.py)
- [c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/references/ai_cost_economics.md](c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/references/ai_cost_economics.md)
- [c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/scripts/ai_cost_economics.py](c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/scripts/ai_cost_economics.py)
- [c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/scripts/model_buildvsbuy_calculator.py](c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/scripts/model_buildvsbuy_calculator.py)
- [c-level-advisor/skills/arquiteto-de-empresa/SKILL.md](c-level-advisor/skills/arquiteto-de-empresa/SKILL.md)
- [c-level-advisor/skills/arquiteto-de-empresa/assets/exemplo-bundle/index.md](c-level-advisor/skills/arquiteto-de-empresa/assets/exemplo-bundle/index.md)
- [c-level-advisor/skills/arquiteto-de-empresa/references/phase_playbook.md](c-level-advisor/skills/arquiteto-de-empresa/references/phase_playbook.md)
- [c-level-advisor/skills/arquiteto-de-empresa/scripts/index_generator.py](c-level-advisor/skills/arquiteto-de-empresa/scripts/index_generator.py)
- [c-level-advisor/skills/arquiteto-de-empresa/scripts/okf_linter.py](c-level-advisor/skills/arquiteto-de-empresa/scripts/okf_linter.py)
- [c-level-advisor/skills/arquiteto-de-empresa/scripts/scaffold_bundle.py](c-level-advisor/skills/arquiteto-de-empresa/scripts/scaffold_bundle.py)
- [c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md](c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md)
- [c-level-advisor/skills/chief-ai-officer-advisor/references/ai_cost_economics.md](c-level-advisor/skills/chief-ai-officer-advisor/references/ai_cost_economics.md)
- [c-level-advisor/skills/chief-ai-officer-advisor/scripts/ai_cost_economics.py](c-level-advisor/skills/chief-ai-officer-advisor/scripts/ai_cost_economics.py)
- [c-level-advisor/skills/chief-ai-officer-advisor/scripts/model_buildvsbuy_calculator.py](c-level-advisor/skills/chief-ai-officer-advisor/scripts/model_buildvsbuy_calculator.py)
- [c-level-advisor/skills/cpo-advisor/scripts/pmf_scorer.py](c-level-advisor/skills/cpo-advisor/scripts/pmf_scorer.py)
- [c-level-advisor/skills/cto-advisor/scripts/team_scaling_calculator.py](c-level-advisor/skills/cto-advisor/scripts/team_scaling_calculator.py)
- [engineering-team/.claude-plugin/plugin.json](engineering-team/.claude-plugin/plugin.json)
- [engineering-team/TEAM_STRUCTURE_GUIDE.md](engineering-team/TEAM_STRUCTURE_GUIDE.md)
- [engineering-team/a11y-audit/skills/a11y-audit/scripts/contrast_checker.py](engineering-team/a11y-audit/skills/a11y-audit/scripts/contrast_checker.py)
- [engineering-team/skills/incident-response/scripts/incident_triage.py](engineering-team/skills/incident-response/scripts/incident_triage.py)
- [engineering-team/skills/senior-ml-engineer/SKILL.md](engineering-team/skills/senior-ml-engineer/SKILL.md)
- [engineering-team/skills/senior-ml-engineer/references/llm_integration_guide.md](engineering-team/skills/senior-ml-engineer/references/llm_integration_guide.md)
- [engineering/.claude-plugin/plugin.json](engineering/.claude-plugin/plugin.json)
- [finance/.claude-plugin/plugin.json](finance/.claude-plugin/plugin.json)
- [marketing-skill/.claude-plugin/plugin.json](marketing-skill/.claude-plugin/plugin.json)
- [product-team/.claude-plugin/plugin.json](product-team/.claude-plugin/plugin.json)
- [project-management/.claude-plugin/plugin.json](project-management/.claude-plugin/plugin.json)
- [ra-qm-team/.claude-plugin/plugin.json](ra-qm-team/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This page documents the `c-level-advisor` domain, providing comprehensive technical details on the full C-suite virtual board of directors, the Chief of Staff routing engine, the two-layer memory decision logger, executive mentoring tools, the enterprise architect (`arquiteto-de-empresa`) framework, and the domain's deterministic calculators.

This domain is packaged as `c-level-skills` and includes 33 C-level advisory skills backed by Python analysis engines using standard library only [c-level-advisor/.claude-plugin/plugin.json:1-15](), [c-level-advisor/CLAUDE.md:1-43]().

Sources: [c-level-advisor/.claude-plugin/plugin.json:1-15](), [c-level-advisor/CLAUDE.md:1-43]()

---

## Full C-Suite Advisory Catalog & Architecture

The C-level advisory domain encompasses 14 executive advisory roles plus specialized cross-cutting and orchestration modules. Each skill implements a distinct reasoning technique and provides dedicated Python execution scripts and reference frameworks [c-level-advisor/CLAUDE.md:24-43]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    CEO[""CEOStrategyAdvisor""]
    CTO[""CTOTechnologyAdvisor""]
    CFO[""CFOFinancialAdvisor""]
    VPE[""VPEngineeringAdvisor""]
    end

    subgraph "CodeEntitySpace"
        S_ANALYST[""strategy_analyzer.py""]
        T_DEBT[""tech_debt_analyzer.py""]
        S_SCALE[""TeamScalingCalculator""]
        B_RATE[""burn_rate_calculator.py""]
        D_THROUGH[""delivery_throughput_analyzer.py""]
    end

    CEO --> S_ANALYST
    CTO --> T_DEBT
    CTO --> S_SCALE
    CFO --> B_RATE
    VPE --> D_THROUGH
```
*Figure 1: Natural Language C-Suite Roles to Code Entity Space Mapping*

Sources: [c-level-advisor/CLAUDE.md:24-43](), [c-level-advisor/skills/cto-advisor/scripts/team_scaling_calculator.py:12-18]()

---

## Chief of Staff Router & Decision Logger (Two-Layer Memory)

The Chief of Staff skill (`chief-of-staff`) acts as the central router for executive inquiries, directing queries across the virtual board. The Decision Logger (`decision-logger`) implements a two-layer memory system separating raw deliberation from approved, immutable enterprise decisions [c-level-advisor/CLAUDE.md:46-54]().

```mermaid
graph TB
    subgraph "RoutingAndMemory"
        INQUIRY[""UserExecutiveQuery""] --> COS[""ChiefOfStaffRouter""]
        COS --> BOARD_ROLE[""C-SuiteAdvisorRole""]
        BOARD_ROLE --> RAW_LOG[""RawMemoryLayer (Discussion/Alternatives)""]
        RAW_LOG --> APPROVED_LOG[""DecisionLogger (Two-Layer Memory)""]
    end
```
*Figure 2: Chief of Staff Routing and Two-Layer Memory Flow*

Sources: [c-level-advisor/CLAUDE.md:46-54]()

---

## Deterministic Calculators & Python Tooling

The C-level domain implements robust, standard-library-only Python tools to power quantitative decision-making across engineering scaling, product-market fit, and AI economics [c-level-advisor/CLAUDE.md:28-41]().

### Team Scaling Calculator (`TeamScalingCalculator`)

The `TeamScalingCalculator` class models engineering growth constraints using Conway's Law and Brooks' Law dynamics [c-level-advisor/skills/cto-advisor/scripts/team_scaling_calculator.py:12-16]().

```mermaid
graph LR
    subgraph "CalculationPipeline"
        INPUT[""current_state & growth_targets""] --> ANALYZE[""TeamScalingCalculator._analyze_current_state()""]
        ANALYZE --> TIMELINE[""TeamScalingCalculator._create_growth_timeline()""]
        TIMELINE --> HIRING[""TeamScalingCalculator._generate_hiring_plan()""]
        HIRING --> BUDGET[""TeamScalingCalculator._calculate_budget()""]
    end
```
*Figure 3: Team Scaling Calculation Pipeline (`TeamScalingCalculator`) [c-level-advisor/skills/cto-advisor/scripts/team_scaling_calculator.py:39-77]()*

Sources: [c-level-advisor/skills/cto-advisor/scripts/team_scaling_calculator.py:12-77]()

### PMF Scorer (`pmf_scorer.py`)

The Product-Market Fit scorer evaluates retention, engagement, satisfaction, and growth across distinct business models (B2B SaaS, consumer, marketplace, PLG) [c-level-advisor/skills/cpo-advisor/scripts/pmf_scorer.py:3-10]().

Sources: [c-level-advisor/skills/cpo-advisor/scripts/pmf_scorer.py:3-115]()

### AI Economics and Build-vs-Buy Calculators

Managed by the Chief AI Officer advisor (`chief-ai-officer-advisor`), these modules calculate model training and inference costs (`ai_cost_economics.py`) as well as architectural build-vs-buy financial thresholds (`model_buildvsbuy_calculator.py`) [c-level-advisor/CLAUDE.md:39]().

Sources: [c-level-advisor/CLAUDE.md:39](), [c-level-advisor/skills/chief-ai-officer-advisor/scripts/ai_cost_economics.py:1-50]()

---

## Executive Mentor & Arquiteto-de-Empresa Frameworks

### Executive Mentor

The Executive Mentor skill (`executive-mentor`) provides adversarial review capabilities through slash commands (`/em:challenge`, `/em:board-prep`, `/em:hard-call`, `/em:stress-test`, `/em:postmortem`) [c-level-advisor/CLAUDE.md:111-122]().

### Arquiteto-de-Empresa (`arquiteto-de-empresa`)

The enterprise architect skill provides structural scaffolding, OKF linting (`okf_linter.py`), and index generation (`index_generator.py`) to organize enterprise bundles and blueprints [c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/scripts/okf_linter.py:1-20]().

Sources: [c-level-advisor/CLAUDE.md:111-122](), [c-level-advisor/arquiteto-de-empresa/skills/arquiteto-de-empresa/scripts/okf_linter.py:1-20]()

---

# Page: Project Management Skills

# Project Management Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALLATION.md](INSTALLATION.md)
- [audit/pm-product-agentic-2026-07/project-management.md](audit/pm-product-agentic-2026-07/project-management.md)
- [c-level-advisor/README.md](c-level-advisor/README.md)
- [docs/custom-gpts.md](docs/custom-gpts.md)
- [docs/integrations.md](docs/integrations.md)
- [docs/llms-full.txt](docs/llms-full.txt)
- [docs/llms.txt](docs/llms.txt)
- [docs/overrides/404.html](docs/overrides/404.html)
- [docs/overrides/main.html](docs/overrides/main.html)
- [docs/overrides/partials/announce.html](docs/overrides/partials/announce.html)
- [docs/overrides/partials/copyright.html](docs/overrides/partials/copyright.html)
- [docs/plugins/index.md](docs/plugins/index.md)
- [docs/skills/engineering-team/senior-computer-vision.md](docs/skills/engineering-team/senior-computer-vision.md)
- [docs/skills/engineering-team/senior-data-engineer.md](docs/skills/engineering-team/senior-data-engineer.md)
- [docs/skills/index.md](docs/skills/index.md)
- [docs/skills/project-management/scrum-master.md](docs/skills/project-management/scrum-master.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [engineering-team/README.md](engineering-team/README.md)
- [engineering-team/skills/senior-computer-vision/SKILL.md](engineering-team/skills/senior-computer-vision/SKILL.md)
- [engineering-team/skills/senior-data-engineer/SKILL.md](engineering-team/skills/senior-data-engineer/SKILL.md)
- [engineering-team/skills/senior-devops/SKILL.md](engineering-team/skills/senior-devops/SKILL.md)
- [engineering-team/skills/senior-devops/scripts/deployment_manager.py](engineering-team/skills/senior-devops/scripts/deployment_manager.py)
- [engineering-team/skills/senior-devops/scripts/pipeline_generator.py](engineering-team/skills/senior-devops/scripts/pipeline_generator.py)
- [engineering-team/skills/senior-devops/scripts/terraform_scaffolder.py](engineering-team/skills/senior-devops/scripts/terraform_scaffolder.py)
- [engineering/agent-harness/skills/agent-harness/assets/harnesses/product-team.json](engineering/agent-harness/skills/agent-harness/assets/harnesses/product-team.json)
- [engineering/agent-harness/skills/agent-harness/assets/harnesses/project-management.json](engineering/agent-harness/skills/agent-harness/assets/harnesses/project-management.json)
- [engineering/skills/ci-cd-pipeline-builder/scripts/pipeline_generator.py](engineering/skills/ci-cd-pipeline-builder/scripts/pipeline_generator.py)
- [engineering/skills/ci-cd-pipeline-builder/scripts/stack_detector.py](engineering/skills/ci-cd-pipeline-builder/scripts/stack_detector.py)
- [engineering/skills/pr-review-expert/SKILL.md](engineering/skills/pr-review-expert/SKILL.md)
- [marketing-skill/README.md](marketing-skill/README.md)
- [product-team/README.md](product-team/README.md)
- [product-team/agents/cs-product-orchestrator.md](product-team/agents/cs-product-orchestrator.md)
- [product-team/agile-product-owner/skills/agile-product-owner/scripts/user_story_generator.py](product-team/agile-product-owner/skills/agile-product-owner/scripts/user_story_generator.py)
- [product-team/skills/product-skills/SKILL.md](product-team/skills/product-skills/SKILL.md)
- [product-team/skills/product-skills/scripts/discovery_cadence_tracker.py](product-team/skills/product-skills/scripts/discovery_cadence_tracker.py)
- [product-team/skills/product-skills/scripts/ost_linter.py](product-team/skills/product-skills/scripts/ost_linter.py)
- [product-team/skills/ux-researcher-designer/scripts/persona_generator.py](product-team/skills/ux-researcher-designer/scripts/persona_generator.py)
- [project-management/.mcp.json](project-management/.mcp.json)
- [project-management/README.md](project-management/README.md)
- [project-management/skills/pm-skills/SKILL.md](project-management/skills/pm-skills/SKILL.md)
- [project-management/skills/pm-skills/assets/expected_flow_metrics.json](project-management/skills/pm-skills/assets/expected_flow_metrics.json)
- [project-management/skills/pm-skills/scripts/jira_snapshot_bridge.py](project-management/skills/pm-skills/scripts/jira_snapshot_bridge.py)
- [project-management/skills/scrum-master/SKILL.md](project-management/skills/scrum-master/SKILL.md)
- [ra-qm-team/README.md](ra-qm-team/README.md)

</details>



## Purpose and Scope

This document details the **project management skills collection** located in `project-management/`, comprising 7 core expert skills (`pm-skills`, `senior-pm`, `scrum-master`, `jira-expert`, `confluence-expert`, `atlassian-admin`, `atlassian-templates`, and `team-communications`). These modules provide specialized agile delivery management, Atlassian suite governance, and direct integration via the Model Context Protocol (MCP) and Python automation scripts.

For product planning and user stories, see [Product Team Skills](#2.2). For engineering execution and CI/CD pipelines, see [Engineering Skills](#2.3).

Sources: [project-management/README.md:1-60](), [project-management/skills/pm-skills/SKILL.md:1-40]()

---

## Skills Architecture and Code Entities

The project management domain bridges natural language administrative tasks with executable Python tooling (`project-management/skills/pm-skills/scripts/jira_snapshot_bridge.py`) and Atlassian MCP primitives (`project-management/.mcp.json`).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language & Agent Roles"]
        N_SPM["Senior Project Manager<br/>senior-pm"]
        N_SM["Scrum Master<br/>scrum-master"]
        N_JE["Jira Expert<br/>jira-expert"]
        N_CE["Confluence Expert<br/>confluence-expert"]
        N_AA["Atlassian Admin<br/>atlassian-admin"]
        N_TC["Team Communications<br/>team-communications"]
    end

    subgraph CodeEntitySpace["Code Entity & Automation Layer"]
        PMS["project-management/skills/pm-skills/"]
        JSB["jira_snapshot_bridge.py<br/>pm-skills/scripts/"]
        EFM["expected_flow_metrics.json<br/>pm-skills/assets/"]
        MCP_CFG[".mcp.json<br/>project-management/"]
    end

    N_SPM --> PMS
    N_SM --> PMS
    N_JE --> JSB
    N_CE --> PMS
    N_AA --> MCP_CFG
    N_TC --> PMS
    PMS --> JSB
    PMS --> EFM
    JSB --> EFM

    style PMS fill:none,stroke:#000000,stroke-width:2px
    style JSB fill:none,stroke:#000000,stroke-width:1px
    style EFM fill:none,stroke:#000000,stroke-width:1px
    style MCP_CFG fill:none,stroke:#000000,stroke-width:1px
```

Sources: [project-management/README.md:37-80](), [project-management/skills/pm-skills/scripts/jira_snapshot_bridge.py:1-50]()

---

## Atlassian MCP Integration and Architecture

The Atlassian Model Context Protocol (MCP) integration enables direct execution of Jira and Confluence API requests through Claude Code agent interactions, defined in `project-management/.mcp.json`.

```mermaid
sequenceDiagram
    participant Agent as Claude Agent (scrum-master)
    participant MCP as Atlassian MCP (.mcp.json)
    participant Bridge as jira_snapshot_bridge.py
    participant JiraCloud as Jira Cloud REST API
    participant Confluence as Confluence Cloud REST API

    Agent->>MCP: mcp__atlassian__create_sprint(board_id, name)
    MCP->>JiraCloud: POST /rest/agile/1.0/sprint
    JiraCloud-->>MCP: Sprint JSON entity
    MCP-->>Agent: Confirmation & Sprint ID

    Agent->>Bridge: python jira_snapshot_bridge.py export --board 100
    Bridge->>JiraCloud: GET /rest/agile/1.0/board/100/issue
    JiraCloud-->>Bridge: Issue list JSON
    Bridge->>Bridge: Compute velocity & flow metrics against expected_flow_metrics.json
    Bridge-->>Agent: Snapshot report & metric deltas

    Agent->>MCP: mcp__atlassian__create_page(space, title, body)
    MCP->>Confluence: POST /rest/api/content
    Confluence-->>MCP: Created Page ID
    MCP-->>Agent: Page URL link
```

**Key MCP Operations:**
- Issue Creation: `mcp__atlassian__create_issue` mapping to Jira `/rest/api/3/issue`
- Sprint Management: `mcp__atlassian__create_sprint` mapping to Jira Agile endpoints
- Documentation Publishing: `mcp__atlassian__create_page` mapping to Confluence Content API

Sources: [project-management/.mcp.json:1-8](), [project-management/skills/pm-skills/scripts/jira_snapshot_bridge.py:15-85]()

---

## Python Automation Tools (`pm-skills`)

Unlike pure documentation collections, the `pm-skills` package includes deterministic Python utilities designed to process sprint snapshots and validate agile flow metrics.

### Key Scripts and Assets
- `project-management/skills/pm-skills/scripts/jira_snapshot_bridge.py`: Extracts local JSON snapshots of Jira boards, computes lead time, cycle time, and throughput, and compares them against target benchmarks.
- `project-management/skills/pm-skills/assets/expected_flow_metrics.json`: Contains structured baseline tolerances for WIP limits, bug-to-story ratios, and velocity variance.

```python
# Conceptual data flow inside jira_snapshot_bridge.py
import json

def evaluate_snapshot(snapshot_path, baseline_path):
    with open(snapshot_path) as f:
        issues = json.load(f)["issues"]
    with open(baseline_path) as f:
        baselines = json.load(f)
    
    # Compute cycle time per issue type
    completed = [i for i in issues if i["status"] == "Done"]
    # Validates metrics against expected_flow_metrics.json limits
    return {"total_completed": len(completed), "compliant": len(completed) > 0}
```

Sources: [project-management/skills/pm-skills/scripts/jira_snapshot_bridge.py:1-120](), [project-management/skills/pm-skills/assets/expected_flow_metrics.json:1-35]()

---

## Individual Skill Catalog

### 1. PM Skills (`pm-skills/`)
- **Purpose:** Core orchestrator skill for project management metrics, utilizing `jira_snapshot_bridge.py` and `expected_flow_metrics.json`.
- **Capabilities:** Snapshot analysis, flow metric auditing, release readiness scoring.
- **Sources:** [project-management/skills/pm-skills/SKILL.md:1-50]()

### 2. Senior PM (`senior-pm/`)
- **Purpose:** Strategic portfolio management, executive reporting, and risk management frameworks.
- **Capabilities:** Project charter generation, stakeholder communication matrices, budget oversight.
- **Sources:** [project-management/README.md:91-111]()

### 3. Scrum Master (`scrum-master/`)
- **Purpose:** Agile ceremony facilitation, velocity tracking, and impediment removal.
- **Capabilities:** Sprint planning automation, 4Ls/Start-Stop-Continue retrospective structures, burn-down analysis.
- **Sources:** [project-management/skills/scrum-master/SKILL.md:1-65]()

### 4. Jira Expert (`jira-expert/`)
- **Purpose:** JQL query writing, custom workflow configuration, and issue automation.
- **Capabilities:** Advanced JQL filtering (`sprint in openSprints() AND status != Done`), automation rule scaffolding.
- **Sources:** [project-management/README.md:138-160]()

### 5. Confluence Expert (`confluence-expert/`)
- **Purpose:** Space architecture, macro implementation, and enterprise knowledge management.
- **Capabilities:** Hierarchical space structuring, page templating, bi-directional Jira linking.
- **Sources:** [project-management/README.md:163-185]()

### 6. Atlassian Administrator (`atlassian-admin/`)
- **Purpose:** Global configuration, user provisioning, and security compliance.
- **Capabilities:** Permission scheme mapping, SSO/SAML setup, instance performance tuning.
- **Sources:** [project-management/README.md:188-210]()

### 7. Atlassian Template Creator (`atlassian-templates/`)
- **Purpose:** Template deployment for Confluence XML pages and Jira JSON issue schemas.
- **Capabilities:** Standardizing agile artifacts across multi-team deployments.
- **Sources:** [project-management/README.md:212-230]()

### 8. Team Communications (`team-communications/`)
- **Purpose:** Cross-functional synchronization, status broadcast frameworks, and escalation paths.
- **Capabilities:** Stakeholder digest generation, async update cadences.
- **Sources:** [project-management/README.md:232-250]()

---

## Cross-Functional Integrations and Workflows

Project management skills integrate directly with product discovery outputs and engineering execution states.

```mermaid
graph LR
    subgraph ProductSpace["Product Team"]
        RICE["rice_prioritizer.py"]
    end

    subgraph PMSpace["Project Management"]
        PM_SKILLS["pm-skills / scrum-master"]
        JSB["jira_snapshot_bridge.py"]
    end

    subgraph EngineeringSpace["Engineering Team"]
        GIT["Git Commit / PR"]
    end

    RICE -->|"Feature Ranking"| PM_SKILLS
    PM_SKILLS -->|"mcp__atlassian__create_issue"| JSB
    JSB -->|"Metrics Audit"| GIT
    GIT -->|"Auto-transition"| PM_SKILLS

    style RICE fill:none,stroke:#000000,stroke-width:1px
    style PM_SKILLS fill:none,stroke:#000000,stroke-width:2px
    style JSB fill:none,stroke:#000000,stroke-width:1px
    style GIT fill:none,stroke:#000000,stroke-width:1px
```

**Workflow Execution Sequence:**
1. Product prioritization JSON feeds into `scrum-master` sprint creation via `mcp__atlassian__create_sprint`.
2. Issues are tracked using JQL and analyzed locally using `jira_snapshot_bridge.py`.
3. CI/CD hooks transition Jira issues upon PR merges, closing the loop on delivery telemetry.

Sources: [project-management/README.md:260-310](), [project-management/skills/pm-skills/scripts/jira_snapshot_bridge.py:90-130]()

---

# Page: Regulatory Affairs, Quality and Compliance Skills

# Regulatory Affairs, Quality and Compliance Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compliance-os/.claude-plugin/plugin.json](compliance-os/.claude-plugin/plugin.json)
- [compliance-os/README.md](compliance-os/README.md)
- [compliance-os/agents/cs-compliance-officer.md](compliance-os/agents/cs-compliance-officer.md)
- [compliance-os/skills/ai-act-readiness/SKILL.md](compliance-os/skills/ai-act-readiness/SKILL.md)
- [compliance-os/skills/aims-audit/SKILL.md](compliance-os/skills/aims-audit/SKILL.md)
- [compliance-os/skills/compliance-os/SKILL.md](compliance-os/skills/compliance-os/SKILL.md)
- [compliance-os/skills/compliance-os/assets/company_profile_template.json](compliance-os/skills/compliance-os/assets/company_profile_template.json)
- [compliance-os/skills/compliance-os/assets/control_library_template.json](compliance-os/skills/compliance-os/assets/control_library_template.json)
- [compliance-os/skills/compliance-os/assets/mock_audit_library.json](compliance-os/skills/compliance-os/assets/mock_audit_library.json)
- [compliance-os/skills/compliance-os/references/audit_simulation_methodology.md](compliance-os/skills/compliance-os/references/audit_simulation_methodology.md)
- [compliance-os/skills/compliance-os/references/evidence_artifact_reuse_index.md](compliance-os/skills/compliance-os/references/evidence_artifact_reuse_index.md)
- [compliance-os/skills/compliance-os/scripts/cross_framework_mapper.py](compliance-os/skills/compliance-os/scripts/cross_framework_mapper.py)
- [compliance-os/skills/compliance-os/scripts/framework_selector.py](compliance-os/skills/compliance-os/scripts/framework_selector.py)
- [ra-qm-team/compliance-team-eu-ai-act/.claude-plugin/plugin.json](ra-qm-team/compliance-team-eu-ai-act/.claude-plugin/plugin.json)
- [ra-qm-team/compliance-team-eu-ai-act/README.md](ra-qm-team/compliance-team-eu-ai-act/README.md)
- [ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/SKILL.md](ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/SKILL.md)
- [ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/references/cross_framework_mapping_ai_act.md](ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/references/cross_framework_mapping_ai_act.md)
- [ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/references/eu_ai_act_titles.md](ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/references/eu_ai_act_titles.md)
- [ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/references/gpai_obligations.md](ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/references/gpai_obligations.md)
- [ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/references/high_risk_systems_annex_iii.md](ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/references/high_risk_systems_annex_iii.md)
- [ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/scripts/ai_act_obligation_tracker.py](ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/scripts/ai_act_obligation_tracker.py)
- [ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/scripts/ai_system_risk_classifier.py](ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/scripts/ai_system_risk_classifier.py)
- [ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/scripts/conformity_assessment_planner.py](ra-qm-team/compliance-team-eu-ai-act/skills/eu-ai-act-specialist/scripts/conformity_assessment_planner.py)
- [ra-qm-team/compliance-team-iso42001/.claude-plugin/plugin.json](ra-qm-team/compliance-team-iso42001/.claude-plugin/plugin.json)
- [ra-qm-team/compliance-team-iso42001/README.md](ra-qm-team/compliance-team-iso42001/README.md)
- [ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/SKILL.md](ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/SKILL.md)
- [ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/references/aims_controls_annex_a.md](ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/references/aims_controls_annex_a.md)
- [ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/references/aims_implementation_guide.md](ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/references/aims_implementation_guide.md)
- [ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/references/cross_framework_mapping_ai.md](ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/references/cross_framework_mapping_ai.md)
- [ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/references/iso42001_clauses.md](ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/references/iso42001_clauses.md)
- [ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/scripts/ai_risk_register_builder.py](ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/scripts/ai_risk_register_builder.py)
- [ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/scripts/aims_audit_scheduler.py](ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/scripts/aims_audit_scheduler.py)
- [ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/scripts/aims_gap_analyzer.py](ra-qm-team/compliance-team-iso42001/skills/iso42001-specialist/scripts/aims_gap_analyzer.py)
- [ra-qm-team/skills/agent-decision-receipts/SKILL.md](ra-qm-team/skills/agent-decision-receipts/SKILL.md)
- [ra-qm-team/skills/agent-decision-receipts/references/receipt-fields.md](ra-qm-team/skills/agent-decision-receipts/references/receipt-fields.md)
- [ra-qm-team/skills/agent-decision-receipts/scripts/build_action_manifest.py](ra-qm-team/skills/agent-decision-receipts/scripts/build_action_manifest.py)
- [ra-qm-team/skills/capa-officer/SKILL.md](ra-qm-team/skills/capa-officer/SKILL.md)
- [ra-qm-team/skills/eu-ai-act-specialist/SKILL.md](ra-qm-team/skills/eu-ai-act-specialist/SKILL.md)
- [ra-qm-team/skills/eu-ai-act-specialist/scripts/ai_system_risk_classifier.py](ra-qm-team/skills/eu-ai-act-specialist/scripts/ai_system_risk_classifier.py)
- [ra-qm-team/skills/iso42001-specialist/SKILL.md](ra-qm-team/skills/iso42001-specialist/SKILL.md)
- [ra-qm-team/skills/qms-audit-expert/references/iso13485_audit_playbook.md](ra-qm-team/skills/qms-audit-expert/references/iso13485_audit_playbook.md)
- [ra-qm-team/skills/quality-documentation-manager/SKILL.md](ra-qm-team/skills/quality-documentation-manager/SKILL.md)
- [ra-qm-team/skills/quality-documentation-manager/references/21cfr11-compliance-guide.md](ra-qm-team/skills/quality-documentation-manager/references/21cfr11-compliance-guide.md)
- [ra-qm-team/skills/quality-documentation-manager/references/document-control-procedures.md](ra-qm-team/skills/quality-documentation-manager/references/document-control-procedures.md)
- [ra-qm-team/skills/quality-manager-qmr/SKILL.md](ra-qm-team/skills/quality-manager-qmr/SKILL.md)
- [ra-qm-team/skills/quality-manager-qms-iso13485/SKILL.md](ra-qm-team/skills/quality-manager-qms-iso13485/SKILL.md)
- [ra-qm-team/skills/quality-manager-qms-iso13485/references/iso13485-clause-requirements.md](ra-qm-team/skills/quality-manager-qms-iso13485/references/iso13485-clause-requirements.md)
- [ra-qm-team/skills/regulatory-affairs-head/references/fda-submission-guide.md](ra-qm-team/skills/regulatory-affairs-head/references/fda-submission-guide.md)

</details>



## Purpose and Scope

This section details the production-ready Regulatory Affairs, Quality Management, and Compliance skills within the repository, encompassing the `ra-qm-team/` catalog, the meta-orchestrator `compliance-os/` plugin, AI governance frameworks (EU AI Act and ISO/IEC 42001), and provable agent governance via `agent-decision-receipts`. 

These skills provide comprehensive coverage of EU MDR 2017/745, FDA QMSR (21 CFR Part 820 incorporating ISO 13485:2016), ISO 13485, ISO 14971, ISO 27001, GDPR, SOC 2, EU AI Act (Regulation (EU) 2024/1689), ISO 42001, and post-quantum signed audit receipts. Each skill includes stdlib-only Python automation scripts, regulatory reference guides, and deterministic workflows.

**Location:** `ra-qm-team/`, `compliance-os/`, `ra-qm-team/compliance-team-eu-ai-act/`, `ra-qm-team/compliance-team-iso42001/`

Sources: [ra-qm-team/README.md:1-90](), [compliance-os/.claude-plugin/plugin.json:1-23](), [compliance-os/skills/compliance-os/SKILL.md:1-25]()

---

## Core RA/QM Team Architecture (`ra-qm-team/`)

The core quality management and regulatory affairs catalog organizes expert compliance skills across strategic leadership, core quality management, risk and security, and regulatory specialization layers.

### Organizational Structure

```mermaid
graph TB
    subgraph Strategic["Strategic Leadership Layer"]
        RA_HEAD["regulatory-affairs-head/<br/>• regulatory_pathway_analyzer.py<br/>• submission_timeline_tracker.py"]
        QMR["quality-manager-qmr/<br/>• qms_effectiveness_monitor.py<br/>• management_review_analyzer.py"]
    end
    
    subgraph CoreQM["Core Quality Management Layer"]
        QMS["quality-manager-qms-iso13485/<br/>• qms_compliance_checker.py<br/>• design_control_tracker.py"]
        CAPA["capa-officer/<br/>• capa_tracker.py<br/>• root_cause_analyzer.py"]
        DOC_MGR["quality-documentation-manager/<br/>• document_version_control.py<br/>• technical_file_builder.py"]
    end
    
    subgraph RegSpec["Regulatory & Risk Specialization"]
        RISK["risk-management-specialist/<br/>• risk_register_manager.py<br/>• fmea_calculator.py"]
        MDR["mdr-745-specialist/<br/>• mdr_compliance_checker.py<br/>• classification_analyzer.py"]
        FDA["fda-consultant-specialist/<br/>• fda_submission_packager.py<br/>• qsr_compliance_checker.py"]
    end
    
    RA_HEAD --> MDR
    RA_HEAD --> FDA
    QMR --> QMS
    QMS --> DOC_MGR
    QMS --> CAPA
    RISK --> CAPA
```

**Diagram: RA/QM Skills Hierarchical Organization**

Sources: [ra-qm-team/README.md:88-114](), [ra-qm-team/CLAUDE.md:6-30]()

### Key Regulatory Frameworks & QMSR Transition

A critical regulatory milestone reflected in the codebase is the **FDA Quality Management System Regulation (QMSR)** transition. Effective February 2, 2026 (89 FR 7496), the FDA amended 21 CFR Part 820 to incorporate ISO 13485:2016 by reference, aligning US medical device quality requirements with international standards [ra-qm-team/skills/qms-audit-expert/references/iso13485_audit_playbook.md:113-124](). Legacy subsection numbers (e.g., 820.30, 820.100) are retained solely as a historical index for auditors mapping pre-2026 documentation; current audits cite ISO 13485 clauses [ra-qm-team/skills/qms-audit-expert/references/iso13485_audit_playbook.md:113-124]().

Sources: [ra-qm-team/skills/qms-audit-expert/references/iso13485_audit_playbook.md:1-129](), [ra-qm-team/skills/regulatory-affairs-head/references/fda-submission-guide.md:113-130]()

---

## Compliance OS Meta-Orchestrator (`compliance-os/`)

The `compliance-os` plugin acts as a meta-orchestrator for multi-framework compliance programs, providing deterministic Python engines to select frameworks, map cross-framework controls, simulate audits, and consolidate evidence pools [compliance-os/skills/compliance-os/SKILL.md:1-25]().

### Code Entity Mapping: Compliance OS Engines

```mermaid
graph TB
    subgraph InputProfile["Company Profile Input"]
        PROFILE["company_profile_template.json"]
    end
    
    subgraph ComplianceOSCodeSpace["Compliance OS Python Engines"]
        FS["framework_selector.py<br/>(Input: profile -> Output: applicable frameworks ranked across 12 standards)"]
        CFM["cross_framework_mapper.py<br/>(Input: control libraries -> Output: unified matrix + overlap %)"]
        AS["audit_simulator.py<br/>(Input: scope -> Output: 8-15 finding scenarios + interview questions)"]
        EPG["evidence_pool_generator.py<br/>(Input: framework configs -> Output: consolidated evidence checklist + reuse map)"]
    end
    
    PROFILE --> FS
    FS --> CFM
    CFM --> AS
    AS --> EPG
```

**Diagram: Compliance OS Natural Language to Code Entity Mapping**

Sources: [compliance-os/.claude-plugin/plugin.json:1-23](), [compliance-os/skills/compliance-os/SKILL.md:1-35](), [compliance-os/skills/compliance-os/scripts/framework_selector.py:1-45]()

### Core Scripts and Tooling

1. `framework_selector.py`: A stdlib-only deterministic decision tree taking a company profile JSON (`company_profile_template.json`) and ranking applicable frameworks across 12 standards (ISO 27001, ISO 13485, ISO 42001, ISO 14971, EU AI Act, EU MDR 745, GDPR, SOC 2, FDA QSR, NIST CSF 2.0, NIS2, HIPAA) [compliance-os/skills/compliance-os/scripts/framework_selector.py:1-103]().
2. `cross_framework_mapper.py`: Computes control-level overlap across enabled frameworks using a curated ground-truth database, outputting unified control matrices and mapping confidence (`HIGH`/`MEDIUM`/`LOW`) [compliance-os/skills/compliance-os/scripts/cross_framework_mapper.py:1-48]().
3. `audit_simulator.py`: Generates mock internal audit findings (8–15 scenarios matching IIA standards) and control-specific interview questions [compliance-os/skills/compliance-os/SKILL.md:1-23]().
4. `evidence_pool_generator.py`: Consolidates evidence requirements across multiple active frameworks to highlight artifact reuse opportunities [compliance-os/skills/compliance-os/SKILL.md:1-23]().

Sources: [compliance-os/.claude-plugin/plugin.json:1-23](), [compliance-os/skills/compliance-os/scripts/framework_selector.py:1-157](), [compliance-os/skills/compliance-os/scripts/cross_framework_mapper.py:1-50]()

---

## AI Regulation & Management Systems (`compliance-team-eu-ai-act` & `compliance-team-iso42001`)

The repository includes specialized compliance plugins for artificial intelligence governance, covering the **EU AI Act (Regulation (EU) 2024/1689)** and **ISO/IEC 42001:2023 (AIMS)**.

### AI System Classification and Gap Analysis

```mermaid
graph TB
    subgraph AISkills["AI Compliance Plugins"]
        AI_ACT["compliance-team-eu-ai-act/<br/>• ai_system_risk_classifier.py<br/>• conformity_assessment_planner.py<br/>• ai_act_obligation_tracker.py"]
        ISO_42001["compliance-team-iso42001/<br/>• aims_gap_analyzer.py<br/>• ai_risk_register_builder.py<br/>• aims_audit_scheduler.py"]
    end
    
    subgraph RegulatoryOutputs["Deterministic Outputs"]
        R1["Prohibited / High-Risk / Limited / Minimal Risk Tiering"]
        R2["Annex IV Technical Documentation Checklist"]
        R3["AIMS Clauses 4-10 Scoring & Annex A Control Mapping"]
    end
    
    AI_ACT --> R1
    AI_ACT --> R2
    ISO_42001 --> R3
```

**Diagram: AI Compliance Engine Architecture**

Sources: [ra-qm-team/compliance-team-eu-ai-act/.claude-plugin/plugin.json:1-15](), [ra-qm-team/compliance-team-iso42001/.claude-plugin/plugin.json:1-15](), [ra-qm-team/skills/eu-ai-act-specialist/scripts/ai_system_risk_classifier.py:1-45]()

- `ai_system_risk_classifier.py`: Evaluates system characteristics against EU AI Act criteria to classify systems into prohibited practices (Article 5), high-risk systems (Article 6 + Annex III), limited-risk transparency obligations (Article 50), or minimal-risk [ra-qm-team/skills/eu-ai-act-specialist/scripts/ai_system_risk_classifier.py:1-12]().
- `aims_gap_analyzer.py`: Scores coverage across ISO 42001 Clauses 4–10 and generates remediation priorities for AI Management Systems [ra-qm-team/compliance-team-iso42001/.claude-plugin/plugin.json:1-15]().

Sources: [ra-qm-team/compliance-team-eu-ai-act/.claude-plugin/plugin.json:1-15](), [ra-qm-team/compliance-team-iso42001/.claude-plugin/plugin.json:1-15](), [ra-qm-team/skills/eu-ai-act-specialist/scripts/ai_system_risk_classifier.py:1-45]()

---

## Agent Decision Receipts and Provable Governance (`agent-decision-receipts`)

The `agent-decision-receipts` skill mints tamper-evident, cryptographically signed receipts for consequential autonomous agent actions, supporting compliance with **EU AI Act Article 12 record-keeping** requirements and Federal Rules of Evidence (FRE 902(13)/(14)) [ra-qm-team/skills/agent-decision-receipts/SKILL.md:1-25]().

### Cryptographic Verification Workflow

```mermaid
sequenceDiagram
    participant Agent as Autonomous Agent
    participant BuildScript as build_action_manifest.py
    participant Primitive as OpenAgentOntology [pq]
    participant Auditor as Offline Auditor / Verifier
    
    Agent->>BuildScript: Execute consequential action (deploy, pay, delete, decide)
    BuildScript->>BuildScript: Validate required manifest keys (agent_id, operation, target, policy)
    BuildScript-->Agent: Output action manifest JSON
    Agent->>Primitive: mint_receipt(manifest, decision="ACTION_GOVERNED")
    Primitive->>Primitive: Hash manifest & sign with Ed25519 + ML-DSA-65 + SLH-DSA
    Primitive--s Agent: Return self-contained receipt JSON
    Note over Agent,Auditor: Receipt stored independently of logs
    Auditor->>Primitive: verify_receipt(receipt)
    Primitive->>Primitive: Recompute sha256(canonical(evidence)) & check all signature legs
    Primitive--s Auditor: {ok: True, sig_ok: True, reason: verified offline}
```

**Diagram: Agent Decision Receipt Minting and Verification Workflow**

Sources: [ra-qm-team/skills/agent-decision-receipts/SKILL.md:1-46](), [ra-qm-team/skills/agent-decision-receipts/scripts/build_action_manifest.py:1-50]()

- **Core Workflow:** Deciding whether an action requires a receipt (side-effecting + consequential + later-provable), minting the receipt via `openagentontology`, and verifying it offline from the certificate alone without relying on active database lookups [ra-qm-team/skills/agent-decision-receipts/SKILL.md:1-46]().
- **Post-Quantum Cryptography:** Delegates signing to the open-source `openagentontology` package, signing payloads with Ed25519 as well as post-quantum primitives **ML-DSA-65 (FIPS 204)** and **SLH-DSA (FIPS 205)** when the `[pq]` backend is installed [ra-qm-team/skills/agent-decision-receipts/SKILL.md:1-15]().

Sources: [ra-qm-team/skills/agent-decision-receipts/SKILL.md:1-95](), [ra-qm-team/skills/agent-decision-receipts/scripts/build_action_manifest.py:1-60]()

---

## Audit-Prep Skills Catalog

The `compliance-os` plugin bundles framework-specific audit-prep skills designed to prepare organizations for certification audits:
- `iso27001-audit-prep`, `iso13485-audit-prep`, `gdpr-audit-prep`, `soc2-audit-prep`, `fda-qsr-audit-prep` [compliance-os/.claude-plugin/plugin.json:1-23]()
- Accompanied by specialized compliance agents (`cs-compliance-officer`, `cs-aims-iso42001`, `cs-ai-act-compliance`) and slash commands (`/cs:compliance-readiness`, `/cs:aims-audit`, `/cs:ai-act-readiness`) [compliance-os/.claude-plugin/plugin.json:1-23]().

Sources: [compliance-os/.claude-plugin/plugin.json:1-23](), [compliance-os/skills/compliance-os/SKILL.md:1-35]()

---

# Page: Productivity Skills

# Productivity Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/skills/handoff/SKILL.md](.gemini/skills/handoff/SKILL.md)
- [.gemini/skills/skills-handoff/SKILL.md](.gemini/skills/skills-handoff/SKILL.md)
- [audit/productivity-2026-07/00-MASTER.md](audit/productivity-2026-07/00-MASTER.md)
- [productivity/deep-work/skills/deep-work/scripts/focus_session_logger.py](productivity/deep-work/skills/deep-work/scripts/focus_session_logger.py)
- [productivity/deep-work/skills/deep-work/scripts/time_block_planner.py](productivity/deep-work/skills/deep-work/scripts/time_block_planner.py)
- [productivity/fable-goal/.claude-plugin/plugin.json](productivity/fable-goal/.claude-plugin/plugin.json)
- [productivity/fable-goal/README.md](productivity/fable-goal/README.md)
- [productivity/fable-goal/commands/cs-fable-goal.md](productivity/fable-goal/commands/cs-fable-goal.md)
- [productivity/fable-goal/skills/fable-goal/SKILL.md](productivity/fable-goal/skills/fable-goal/SKILL.md)
- [productivity/fable-goal/skills/fable-goal/references/goal_prompt_patterns.md](productivity/fable-goal/skills/fable-goal/references/goal_prompt_patterns.md)
- [productivity/fable-goal/skills/fable-goal/scripts/goal_prompt_self_check.py](productivity/fable-goal/skills/fable-goal/scripts/goal_prompt_self_check.py)
- [productivity/handoff/.claude-plugin/plugin.json](productivity/handoff/.claude-plugin/plugin.json)
- [productivity/handoff/README.md](productivity/handoff/README.md)
- [productivity/handoff/commands/cs-handoff-setup.md](productivity/handoff/commands/cs-handoff-setup.md)
- [productivity/handoff/commands/cs-handoff.md](productivity/handoff/commands/cs-handoff.md)
- [productivity/handoff/hooks/hooks.json](productivity/handoff/hooks/hooks.json)
- [productivity/handoff/hooks/session_end.py](productivity/handoff/hooks/session_end.py)
- [productivity/handoff/hooks/session_start.py](productivity/handoff/hooks/session_start.py)
- [productivity/handoff/skills/handoff/README.md](productivity/handoff/skills/handoff/README.md)
- [productivity/handoff/skills/handoff/SKILL.md](productivity/handoff/skills/handoff/SKILL.md)
- [productivity/handoff/skills/handoff/assets/example_handoff.md](productivity/handoff/skills/handoff/assets/example_handoff.md)
- [productivity/handoff/skills/handoff/scripts/cleanup.py](productivity/handoff/skills/handoff/scripts/cleanup.py)
- [productivity/handoff/skills/handoff/scripts/config_loader.py](productivity/handoff/skills/handoff/scripts/config_loader.py)
- [productivity/handoff/skills/handoff/scripts/handoff_self_check.py](productivity/handoff/skills/handoff/scripts/handoff_self_check.py)
- [productivity/handoff/skills/handoff/scripts/handoff_template_generator.py](productivity/handoff/skills/handoff/scripts/handoff_template_generator.py)
- [productivity/handoff/skills/handoff/scripts/redaction_linter.py](productivity/handoff/skills/handoff/scripts/redaction_linter.py)
- [productivity/handoff/skills/handoff/scripts/setup.py](productivity/handoff/skills/handoff/scripts/setup.py)
- [productivity/handoff/skills/handoff/scripts/skill_recommender.py](productivity/handoff/skills/handoff/scripts/skill_recommender.py)
- [productivity/meetings/.claude-plugin/plugin.json](productivity/meetings/.claude-plugin/plugin.json)
- [productivity/meetings/README.md](productivity/meetings/README.md)
- [productivity/meetings/agents/cs-meeting-discipline.md](productivity/meetings/agents/cs-meeting-discipline.md)
- [productivity/meetings/commands/cs-meeting-actions.md](productivity/meetings/commands/cs-meeting-actions.md)
- [productivity/meetings/commands/cs-meeting-prep.md](productivity/meetings/commands/cs-meeting-prep.md)
- [productivity/meetings/skills/meetings/SKILL.md](productivity/meetings/skills/meetings/SKILL.md)
- [productivity/meetings/skills/meetings/assets/example_agenda.md](productivity/meetings/skills/meetings/assets/example_agenda.md)
- [productivity/meetings/skills/meetings/assets/meeting_gate_worksheet.md](productivity/meetings/skills/meetings/assets/meeting_gate_worksheet.md)
- [productivity/meetings/skills/meetings/references/action_item_discipline.md](productivity/meetings/skills/meetings/references/action_item_discipline.md)
- [productivity/meetings/skills/meetings/references/agenda_discipline.md](productivity/meetings/skills/meetings/references/agenda_discipline.md)
- [productivity/meetings/skills/meetings/references/meeting_cost_canon.md](productivity/meetings/skills/meetings/references/meeting_cost_canon.md)
- [productivity/meetings/skills/meetings/scripts/action_item_extractor.py](productivity/meetings/skills/meetings/scripts/action_item_extractor.py)
- [productivity/meetings/skills/meetings/scripts/agenda_builder.py](productivity/meetings/skills/meetings/scripts/agenda_builder.py)
- [productivity/meetings/skills/meetings/scripts/meeting_cost_calculator.py](productivity/meetings/skills/meetings/scripts/meeting_cost_calculator.py)
- [productivity/reflect/README.md](productivity/reflect/README.md)
- [productivity/reflect/agents/cs-reflect.md](productivity/reflect/agents/cs-reflect.md)
- [productivity/reflect/commands/cs-reflect.md](productivity/reflect/commands/cs-reflect.md)
- [productivity/reflect/skills/reflect/SKILL.md](productivity/reflect/skills/reflect/SKILL.md)
- [productivity/reflect/skills/reflect/references/cognitive_bias_canon.md](productivity/reflect/skills/reflect/references/cognitive_bias_canon.md)
- [productivity/reflect/skills/reflect/references/conversation_reflection_practice.md](productivity/reflect/skills/reflect/references/conversation_reflection_practice.md)
- [productivity/reflect/skills/reflect/references/honest_output_discipline.md](productivity/reflect/skills/reflect/references/honest_output_discipline.md)
- [productivity/reflect/skills/reflect/scripts/bias_pattern_detector.py](productivity/reflect/skills/reflect/scripts/bias_pattern_detector.py)
- [productivity/reflect/skills/reflect/scripts/conversation_depth_analyzer.py](productivity/reflect/skills/reflect/scripts/conversation_depth_analyzer.py)
- [productivity/reflect/skills/reflect/scripts/directional_recommendation_validator.py](productivity/reflect/skills/reflect/scripts/directional_recommendation_validator.py)
- [productivity/weekly-review/.claude-plugin/plugin.json](productivity/weekly-review/.claude-plugin/plugin.json)
- [productivity/weekly-review/README.md](productivity/weekly-review/README.md)
- [productivity/weekly-review/agents/cs-weekly-review.md](productivity/weekly-review/agents/cs-weekly-review.md)
- [productivity/weekly-review/commands/cs-weekly-review.md](productivity/weekly-review/commands/cs-weekly-review.md)
- [productivity/weekly-review/skills/weekly-review/SKILL.md](productivity/weekly-review/skills/weekly-review/SKILL.md)
- [productivity/weekly-review/skills/weekly-review/assets/example_weekly_review.md](productivity/weekly-review/skills/weekly-review/assets/example_weekly_review.md)
- [productivity/weekly-review/skills/weekly-review/assets/weekly_review_checklist.md](productivity/weekly-review/skills/weekly-review/assets/weekly_review_checklist.md)
- [productivity/weekly-review/skills/weekly-review/references/gtd_weekly_review_canon.md](productivity/weekly-review/skills/weekly-review/references/gtd_weekly_review_canon.md)
- [productivity/weekly-review/skills/weekly-review/references/open_loop_psychology.md](productivity/weekly-review/skills/weekly-review/references/open_loop_psychology.md)
- [productivity/weekly-review/skills/weekly-review/references/review_cadence_design.md](productivity/weekly-review/skills/weekly-review/references/review_cadence_design.md)
- [productivity/weekly-review/skills/weekly-review/scripts/commitment_auditor.py](productivity/weekly-review/skills/weekly-review/scripts/commitment_auditor.py)

</details>



The `productivity/` domain contains modular, production-ready plugins and skills designed to enforce personal productivity disciplines—meeting hygiene, deep work time-blocking, GTD weekly reviews, conversation handoffs, and goal prompt generation. All execution logic is implemented via stdlib-only Python scripts with zero LLM calls, deterministic outputs, and strict exit-code based gating.

---

## 2.7.1 Meetings Plugin & Discipline

The `meetings` plugin enforces three sequential disciplines: gating a meeting's existence based on real dollar costs and necessity, building a decision-first timeboxed agenda, and extracting owned, dated action items from raw meeting notes `[productivity/meetings/skills/meetings/SKILL.md:1-98]`.

### Implementation & Scripts
- **`meeting_cost_calculator.py`**: Computes meeting costs using attendees, minutes, hourly rates, and Gloria Mark's 23-minute refocus overhead per attendee `[productivity/meetings/skills/meetings/scripts/meeting_cost_calculator.py:33-50]`. Evaluates three decision gates returning exit codes:
  - `ASYNC` (Exit 2): No decision needed; recommend a memo/thread.
  - `NOT-READY` (Exit 3): Decision exists, but missing agenda or owner.
  - `MEET` (Exit 0): Validated meeting; prints total cost and cost-per-minute `[productivity/meetings/skills/meetings/scripts/meeting_cost_calculator.py:59-78]`.
- **`agenda_builder.py`**: Parses structured topics (`title:desired_outcome:minutes:owner`) `[productivity/meetings/skills/meetings/scripts/agenda_builder.py:5-57]`. Enforces that any topic without a desired outcome triggers a refusal (`Exit 2`), sorts decision-first topics (`decide`, `choose`, `approve`), and checks if topic timeboxes plus a 5-minute closing "actions recap" fit the total meeting length `[productivity/meetings/skills/meetings/scripts/agenda_builder.py:31-98]`.
- **`action_item_extractor.py`**: Parses raw markdown notes using regular expressions to detect checkboxes, explicit prefixes (`ACTION:`, `TODO:`) and mention-backed or name-backed commitments `[productivity/meetings/skills/meetings/scripts/action_item_extractor.py:2-49]`. Captures owners and due dates, flagging `ORPHAN` (no owner) and `NO-DUE` items `[productivity/meetings/skills/meetings/scripts/action_item_extractor.py:13-19]`.

### Data Flow & Execution Architecture

```mermaid
graph TD
    A["Raw Input / Meeting Request"] --> B["meeting_cost_calculator.py"]
    B -->|"ASYNC (Exit 2)"| C["Send Memo / Thread"]
    B -->|"NOT-READY (Exit 3)"| D["Fix Agenda or Owner"]
    B -->|"MEET (Exit 0)"| E["agenda_builder.py"]
    E -->|"Refused (Exit 2/3)"| F["Trim Topics / Add Outcomes"]
    E -->|"Valid Agenda (Exit 0)"| G["Run Meeting / Output Markdown"]
    G --> H["action_item_extractor.py"]
    H --> I["Owned & Dated Checklist"]

    subgraph "Code Entities"
    B
    E
    H
    end

    subgraph "Natural Language Space"
    A
    C
    D
    G
    I
    end
```
*Diagram 1: Natural Language Space to Code Entity Mapping for the Meetings Plugin.*

Sources: `[productivity/meetings/skills/meetings/SKILL.md:1-98]`, `[productivity/meetings/skills/meetings/scripts/meeting_cost_calculator.py:1-179]`, `[productivity/meetings/skills/meetings/scripts/agenda_builder.py:1-205]`, `[productivity/meetings/skills/meetings/scripts/action_item_extractor.py:1-244]`, `[productivity/meetings/.claude-plugin/plugin.json:1-16]`

---

## 2.7.2 Deep Work Plugin & Time-Blocking

The `deep-work` plugin encodes Cal Newport's time-block planning principles, enforcing energy-first scheduling, deep-work ceilings, and shallow-work batching `[audit/productivity-2026-07/00-MASTER.md:75-80]`.

### Scripts & Logic
- **`time_block_planner.py`**: Takes start/end times, optional lunch breaks, and tasks (`name:minutes:deep|shallow`), ensuring each deep task receives at least 90 minutes `[productivity/deep-work/skills/deep-work/scripts/time_block_planner.py:27-40]`. Total deep time is capped at 4 hours (`240` minutes); demand exceeding the cap triggers a refusal (`Exit 2`) `[productivity/deep-work/skills/deep-work/scripts/time_block_planner.py:38-117]`. Shallow tasks are batched into at most two daily slots, separating work blocks with 10-minute context-switch buffers `[productivity/deep-work/skills/deep-work/scripts/time_block_planner.py:11-40]`.
- **`focus_session_logger.py`**: Maintains an atomic JSON-backed ledger of focus sessions in `~/.deep-work/sessions.json` `[productivity/deep-work/skills/deep-work/scripts/focus_session_logger.py:7-41]`. Supports subcommands (`log`, `status`, `streak`) to calculate weekly deep hours against configurable targets (default 15h) and track consecutive-day execution streaks `[productivity/deep-work/skills/deep-work/scripts/focus_session_logger.py:11-134]`.

Sources: `[productivity/deep-work/skills/deep-work/scripts/time_block_planner.py:1-301]`, `[productivity/deep-work/skills/deep-work/scripts/focus_session_logger.py:1-254]`, `[audit/productivity-2026-07/00-MASTER.md:75-80]`

---

## 2.7.3 Weekly Review & GTD Loop

The `weekly-review` plugin implements David Allen's GTD weekly review ritual across three phases: **GET CLEAR** (collect, process inboxes), **GET CURRENT** (review calendar, project lists, waiting-for items), and **GET CREATIVE** (someday/maybe lists) `[productivity/weekly-review/.claude-plugin/plugin.json:1-15]`.

### Key Components
- **`open_loop_scanner.py`**: Inventories workspace items like unchecked markdown checkboxes, `TODO`/`FIXME` code markers, and stale files.
- **`weekly_review_gate.py`**: Computes completion percentages, flags missing steps, and refuses a `COMPLETE` verdict if any `GET CURRENT` step remains unaccounted for.
- **`commitment_auditor.py`**: Evaluates project lists and outputs a 0–100 commitment health score while flagging `STALLED`, `NO-NEXT-ACTION`, and `SOMEDAY-CANDIDATE` items `[productivity/weekly-review/.claude-plugin/plugin.json:1-15]`.

Sources: `[productivity/weekly-review/.claude-plugin/plugin.json:1-15]`, `[audit/productivity-2026-07/00-MASTER.md:69-74]`

---

## 2.7.4 Goal Authoring & Fable-Goal

The `fable-goal` plugin converts rambling descriptions of desired outcomes into single, polished, autonomous `/goal` prompts ready for execution in a fresh session `[productivity/fable-goal/.claude-plugin/plugin.json:1-16]`.

### Self-Check Verification
- **`goal_prompt_self_check.py`**: Mechanically verifies drafted goal prompts against the `fable-goal` pre-delivery self-check criteria `[productivity/fable-goal/skills/fable-goal/scripts/goal_prompt_self_check.py:4-16]`:
  1. Word count inside the `150–350` target band `[productivity/fable-goal/skills/fable-goal/scripts/goal_prompt_self_check.py:35-35]`.
  2. Presence of the goal line (`... is your /goal`) `[productivity/fable-goal/skills/fable-goal/scripts/goal_prompt_self_check.py:62-65]`.
  3. Autonomy directive (`work completely autonomously`) `[productivity/fable-goal/skills/fable-goal/skills/goal_prompt_self_check.py:67-70]`.
  4. Verification-loop language (iteration passes, rendering, clicks) `[productivity/fable-goal/skills/fable-goal/scripts/goal_prompt_self_check.py:72-80]`.
  5. Creative-freedom grant `[productivity/fable-goal/skills/fable-goal/scripts/goal_prompt_self_check.py:82-88]`.
  6. Named delivery destination (`deploy`, `serve`, `links`, `path`) `[productivity/fable-goal/skills/fable-goal/scripts/goal_prompt_self_check.py:90-98]`.

Sources: `[productivity/fable-goal/.claude-plugin/plugin.json:1-16]`, `[productivity/fable-goal/skills/fable-goal/scripts/goal_prompt_self_check.py:1-170]`

---

## 2.7.5 Handoff & Session Continuity

The `handoff` plugin compacts ongoing conversations into structured handoff documents to transfer context across agent sessions `[productivity/handoff/.claude-plugin/plugin.json:1-15]`.

### Execution Architecture & Hooks
- **Configuration & Setup**: `setup.py` and `config_loader.py` manage storage locations (OS temp, home folder, or per-project `.handoff/`) so workspace directories remain clean `[productivity/handoff/.claude-plugin/plugin.json:1-15]`.
- **Sanitization & Linting**: `redaction_linter.py` scans text for sensitive tokens and secrets before writing files to disk.
- **Session Hooks**: `session_start.py` and `session_end.py` automate handoff loading and saving during session boundaries `[productivity/handoff/hooks/session_start.py]`, `[productivity/handoff/hooks/session_end.py]`.

Sources: `[productivity/handoff/.claude-plugin/plugin.json:1-15]`, `[productivity/handoff/skills/handoff/SKILL.md]`

---

## 2.7.6 Additional Productivity Plugins

The domain also includes several auxiliary plugins for focused productivity workflows:
- **`capture`**: Private brain-dump capture and processing workflow.
- **`email` (`inbox-setup`, `inbox-triage`)**: Email management setups and zero-inbox triage guidelines `[audit/productivity-2026-07/00-MASTER.md:4-30]`.
- **`reflect`**: Per-conversation retrospective reflection tool `[audit/productivity-2026-07/00-MASTER.md:4-30]`.
- **`roast`**: Red-teaming and aggressive critique plugin for personal ideas or plans `[audit/productivity-2026-07/00-MASTER.md:4-30]`.
- **`andreessen`**: Task-selection framework and decision pressure-testing based on Marc Andreessen's 3x5 card productivity methods `[audit/productivity-2026-07/00-MASTER.md:4-30]`.
- **`swedish-mentor`**: Structured coaching framework based on Scandinavian work-life balance and focus principles.

Sources: `[audit/productivity-2026-07/00-MASTER.md:1-108]`

---

# Page: Research and Research Ops Skills

# Research and Research Ops Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marketing/landing/.claude-plugin/plugin.json](marketing/landing/.claude-plugin/plugin.json)
- [productivity/capture/.claude-plugin/plugin.json](productivity/capture/.claude-plugin/plugin.json)
- [productivity/email/.claude-plugin/plugin.json](productivity/email/.claude-plugin/plugin.json)
- [productivity/reflect/.claude-plugin/plugin.json](productivity/reflect/.claude-plugin/plugin.json)
- [research/deep-research/.claude-plugin/plugin.json](research/deep-research/.claude-plugin/plugin.json)
- [research/deep-research/README.md](research/deep-research/README.md)
- [research/deep-research/agents/cs-deep-research.md](research/deep-research/agents/cs-deep-research.md)
- [research/deep-research/commands/cs-deep-research.md](research/deep-research/commands/cs-deep-research.md)
- [research/deep-research/skills/deep-research/SKILL.md](research/deep-research/skills/deep-research/SKILL.md)
- [research/deep-research/skills/deep-research/references/full-catalog.md](research/deep-research/skills/deep-research/references/full-catalog.md)
- [research/dossier/.claude-plugin/plugin.json](research/dossier/.claude-plugin/plugin.json)
- [research/dossier/README.md](research/dossier/README.md)
- [research/dossier/commands/cs-dossier.md](research/dossier/commands/cs-dossier.md)
- [research/dossier/skills/dossier/SKILL.md](research/dossier/skills/dossier/SKILL.md)
- [research/dossier/skills/dossier/references/conversation_hook_quality.md](research/dossier/skills/dossier/references/conversation_hook_quality.md)
- [research/dossier/skills/dossier/references/hypothesis_testing_discipline.md](research/dossier/skills/dossier/references/hypothesis_testing_discipline.md)
- [research/dossier/skills/dossier/references/subject_type_source_matrix.md](research/dossier/skills/dossier/references/subject_type_source_matrix.md)
- [research/dossier/skills/dossier/scripts/citation_tracker.py](research/dossier/skills/dossier/scripts/citation_tracker.py)
- [research/dossier/skills/dossier/scripts/disconfirming_evidence_balance.py](research/dossier/skills/dossier/scripts/disconfirming_evidence_balance.py)
- [research/dossier/skills/dossier/scripts/source_tier_classifier.py](research/dossier/skills/dossier/scripts/source_tier_classifier.py)
- [research/grants/.claude-plugin/plugin.json](research/grants/.claude-plugin/plugin.json)
- [research/litreview/.claude-plugin/plugin.json](research/litreview/.claude-plugin/plugin.json)
- [research/litreview/README.md](research/litreview/README.md)
- [research/litreview/agents/cs-litreview.md](research/litreview/agents/cs-litreview.md)
- [research/litreview/commands/cs-litreview.md](research/litreview/commands/cs-litreview.md)
- [research/litreview/skills/litreview/SKILL.md](research/litreview/skills/litreview/SKILL.md)
- [research/litreview/skills/litreview/references/docx_8_sections.md](research/litreview/skills/litreview/references/docx_8_sections.md)
- [research/litreview/skills/litreview/references/search_budget_allocation.md](research/litreview/skills/litreview/references/search_budget_allocation.md)
- [research/litreview/skills/litreview/scripts/citation_tracker.py](research/litreview/skills/litreview/scripts/citation_tracker.py)
- [research/notebooklm/.claude-plugin/plugin.json](research/notebooklm/.claude-plugin/plugin.json)
- [research/patent/.claude-plugin/plugin.json](research/patent/.claude-plugin/plugin.json)
- [research/pulse/.claude-plugin/plugin.json](research/pulse/.claude-plugin/plugin.json)
- [research/pulse/README.md](research/pulse/README.md)
- [research/pulse/agents/cs-pulse.md](research/pulse/agents/cs-pulse.md)
- [research/pulse/commands/cs-pulse.md](research/pulse/commands/cs-pulse.md)
- [research/pulse/skills/pulse/SKILL.md](research/pulse/skills/pulse/SKILL.md)
- [research/pulse/skills/pulse/scripts/citation_tracker.py](research/pulse/skills/pulse/scripts/citation_tracker.py)
- [research/research/.claude-plugin/plugin.json](research/research/.claude-plugin/plugin.json)
- [research/research/agents/cs-research.md](research/research/agents/cs-research.md)
- [research/research/commands/cs-research.md](research/research/commands/cs-research.md)
- [research/research/skills/research/SKILL.md](research/research/skills/research/SKILL.md)
- [research/research/skills/research/references/hybrid_router_architecture.md](research/research/skills/research/references/hybrid_router_architecture.md)
- [research/research/skills/research/scripts/classifier.py](research/research/skills/research/scripts/classifier.py)
- [research/syllabus/.claude-plugin/plugin.json](research/syllabus/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This page covers the technical implementation, architecture, and toolchains of the research plugins (`research`, `pulse`, `litreview`, `deep-research`, `dossier`, `patent`, `grants`, `syllabus`, `notebooklm`, `deepread`) and the enterprise research-ops domains. These packages handle deterministic classification, hybrid routing, multi-source recency tracking, academic literature orientation, high-stakes falsifiable investigation, and enterprise research operations.

---

## 1. Hybrid Research Router and Orchestrator (`research/research/`)

The `research` plugin serves as the primary entry point for any general or unrouted research request. It implements a hybrid architecture (Architecture C) consisting of a deterministic classification step that delegates to specialist skills or executes a fallback plan-decompose-search-synthesize-cite workflow [research/research/skills/research/SKILL.md:1-10].

### Deterministic Classification Implementation

Routing is governed by `research/research/skills/research/scripts/classifier.py`, which evaluates incoming questions against a static `SIGNALS` dictionary without invoking LLM reasoning for classification logic [research/research/skills/research/scripts/classifier.py:28-63].

```python
SIGNALS = {
    "pulse": ["reddit", "hn", "hacker news", "x.com", "twitter", "buzz", ...],
    "grants": ["nih", "grant", "grants for", "r01", "r21", "reporter", ...],
    "litreview": ["literature review", "lit review", "litreview", "pico", ...],
    "syllabus": ["syllabus", "course outline", "curriculum", "reading list", ...],
    "patent": ["prior art", "fto", "freedom to operate", "patent", ...],
    "dossier": ["dossier on", "due diligence", "background check", ...],
    "deepread": ["deep read", "deeply read", "read this book", "read this pdf", ...]
}
```[research/research/skills/research/scripts/classifier.py:28-63]

The `classify(question: str) -> dict` function computes substring matches, applies multi-word phrase checks, and returns a routing decision (`route_to`), confidence metadata, and per-specialist scores [research/research/skills/research/scripts/classifier.py:66-124]:
- **Silent Route:** Triggered when max score $\ge 2$ or exactly one match contains a multi-word phrase (space present) [research/research/skills/research/scripts/classifier.py:91-101].
- **Clarification (`ask`):** Triggered when a single bare-noun signal matches (e.g., `"patent"` or `"funding"`), forcing a single clarifying question with a recommended specialist [research/research/skills/research/scripts/classifier.py:102-108].
- **Fallback:** Triggered when no signals match or matches are ambiguous [research/research/skills/research/scripts/classifier.py:109-115].

```mermaid
graph TD
    NL["Natural Language Query"] -->|Invokes| Router["research/research/skills/research/SKILL.md"]
    Router -->|Executes Script| Class["classifier.py : classify()"]
    Class -->|Evaluates| Signals["SIGNALS Map in classifier.py"]
    Signals -->|Score >= 2 OR Strong Multi-Word Phrase| Spec["Specialist Delegation (pulse, litreview, grants...)"]
    Signals -->|Single Bare-Noun Signal| Ask["Clarification Prompt (route_to: ask)"]
    Signals -->|No Match / Ambiguous| Fallback["Plan-Decompose-Search Fallback Workflow"]

    Sources: research/research/skills/research/SKILL.md:1-102, research/research/skills/research/scripts/classifier.py:1-124
```

Sources: `research/research/skills/research/SKILL.md:1-102`, `research/research/skills/research/scripts/classifier.py:1-189`

---

## 2. Recency and Academic Research Plugins (`pulse` and `litreview`)

### Pulse Plugin (`research/pulse/`)

The `pulse` plugin takes the pulse of a topic across Reddit, Hacker News, the open web, and optional X/Twitter within a configurable time window [research/pulse/skills/pulse/SKILL.md:1-16]. It enforces the research-pack Agent Integrity Rules: parallel Phase 1–3 execution with a strict `1 q/sec` per-platform rate limit, citation discipline (`[Background]` tags for training knowledge), and three-count tracking (queries sent, sources received, sources cited) [research/pulse/skills/pulse/SKILL.md:31-41].

Helper scripts manage pre-flight and audit tasks:
- `skills/pulse/scripts/time_window_calculator.py`: Computes Unix timestamps and Reddit `t=` parameters from a window string [research/pulse/skills/pulse/SKILL.md:90-91].
- `skills/pulse/scripts/topic_slug_generator.py`: Generates filesystem-safe slugs and checks for pre-existing reports [research/pulse/skills/pulse/SKILL.md:92-93].
- `skills/pulse/scripts/citation_tracker.py`: JSON-backed audit logger storing session states in `~/.pulse_sessions/<session>.json` [research/pulse/skills/pulse/scripts/citation_tracker.py:1-46].

### Litreview Plugin (`research/litreview/`)

The `litreview` skill turns a research question into a structured mini literature review delivered as an 8-section Word document (`.docx`) [research/litreview/.claude-plugin/plugin.json:1-16]. It defaults to a keyless free lane using PubMed E-utilities and OpenAlex [research/litreview/.claude-plugin/plugin.json:1-16], enhanced by Consensus MCP when connected [research/litreview/.claude-plugin/plugin.json:1-16].

Key scripts include:
- `skills/litreview/scripts/free_search.py`: Performs keyless PubMed and OpenAlex queries via stdlib `urllib` [research/litreview/agents/cs-litreview.md:64-68].
- `skills/litreview/scripts/framework_recommender.py`: Suggests PICO, SPIDER, or Decomposition frameworks based on the question [research/litreview/agents/cs-litreview.md:74-77].
- `skills/litreview/scripts/cross_search_aggregator.py`: Computes repeat-hit papers, recurring authors, and citation rankings across searches [research/litreview/agents/cs-litreview.md:79-82].

```mermaid
graph TD
    UserQuery["User Prompt (/cs:pulse or /cs:litreview)"] --> AgentCore["Agent Orchestration (cs-pulse.md / cs-litreview.md)"]
    AgentCore --> PulseTrack["citation_tracker.py (Three-Count Audit State)"]
    AgentCore --> TimeCalc["time_window_calculator.py (Unix Timestamps)"]
    AgentCore --> SlugGen["topic_slug_generator.py (Filesystem Slug)"]
    LitReviewAgent["cs-litreview"] --> FreeSearch["free_search.py (PubMed & OpenAlex API)"]
    LitReviewAgent --> FrameworkRec["framework_recommender.py (PICO/SPIDER)"]
    LitReviewAgent --> Aggregator["cross_search_aggregator.py (Aggregates Repeat Hits)"]

    Sources: research/pulse/skills/pulse/SKILL.md:1-103, research/pulse/skills/pulse/scripts/citation_tracker.py:1-46, research/litreview/agents/cs-litreview.md:1-90
```

Sources: `research/pulse/skills/pulse/SKILL.md:1-103`, `research/pulse/skills/pulse/scripts/citation_tracker.py:1-46`, `research/litreview/agents/cs-litreview.md:1-178`, `research/litreview/.claude-plugin/plugin.json:1-16`

---

## 3. Deep Research and Entity Due Diligence (`deep-research` and `dossier`)

### Deep Research (`research/deep-research/`)

The `cs-deep-research` agent and its underlying skill handle high-stakes inquiries where rigor outweighs speed [research/deep-research/agents/cs-deep-research.md:1-12]. 
- **Core Workflow:** Reframes the core decision, establishes 2–4 falsifiable hypotheses, plans a multi-block sourcing strategy, dispatches parallel search sub-agents, triangulates every thesis against $\ge 3$ independent differently-typed sources, runs an adversarial critique pass, and emits an auditable research folder (`sources/NN_slug.md`) [research/deep-research/agents/cs-deep-research.md:21-31].
- **Hard Rules:** Empty fetch equals empty claim (no fabricated citations); a thesis backed by fewer than 3 independent sources is marked "insufficient evidence" [research/deep-research/agents/cs-deep-research.md:32-36].

### Dossier (`research/dossier/`)

The `dossier` skill performs decision-grade entity research, background checks, and competitive intelligence [research/research/skills/research/SKILL.md:33-43]. It enforces hypothesis-testing discipline, source-tier classification, and disconfirming evidence balance to prevent confirmation bias.

Sources: `research/deep-research/agents/cs-deep-research.md:1-65`, `research/research/skills/research/SKILL.md:33-46`

---

## 4. Specialized Research Domain Plugins

The research domain includes several narrow specialist skills invoked directly or via the hybrid router:

| Specialist Skill | Domain Focus | Key Tooling / Reference |
|---|---|---|
| `patent` | Prior-art, FTO, novelty search, and IP landscape | Patent search APIs, classification code analysis |
| `grants` | NIH funding intelligence, R01/K-awards, RePORTER, NOSI | NIH RePORTER integration, study section mapping |
| `syllabus` | Course outlines, curricula, and reading lists | Academic curriculum structuring guides |
| `notebooklm` | Browser automation for Google's NotebookLM | Playwright/browser automation interface for studio outputs |
| `deepread` | Evidence-first reading of supplied documents & PDFs | Argument mapping, claim extraction, Feynman technique |

Sources: `research/research/skills/research/SKILL.md:33-44`, `research/notebooklm/.claude-plugin/plugin.json:1-16`

---

## 5. Enterprise Research-Ops Domain

Enterprise research operations provide standardized frameworks across four specialized sub-domains:
- **`clinical-research`**: Protocol design, IRB submission tracking, patient recruitment forecasting, and clinical trial compliance alignment.
- **`market-research`**: Total Addressable Market (TAM) sizing, competitive positioning matrices, and customer segment voice analysis.
- **`product-research`**: Usability test synthesis, continuous discovery cadences, and opportunity solution tree (OST) mapping.
- **`research-finance`**: Research grant budgeting, burn-rate modeling for clinical/lab operations, and ROI tracking for commercial research initiatives.

Sources: Repository structure roadmap and enterprise domain specifications.

---

# Page: Business, Commercial and Finance Skills

# Business, Commercial and Finance Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/focused-fix.md](.claude/commands/focused-fix.md)
- [business-growth/.claude-plugin/plugin.json](business-growth/.claude-plugin/plugin.json)
- [business-growth/skills/customer-success-manager/scripts/health_score_calculator.py](business-growth/skills/customer-success-manager/scripts/health_score_calculator.py)
- [business-growth/skills/revenue-operations/scripts/pipeline_analyzer.py](business-growth/skills/revenue-operations/scripts/pipeline_analyzer.py)
- [business-operations/commands/cs-bizops.md](business-operations/commands/cs-bizops.md)
- [c-level-advisor/.claude-plugin/plugin.json](c-level-advisor/.claude-plugin/plugin.json)
- [c-level-advisor/CLAUDE.md](c-level-advisor/CLAUDE.md)
- [c-level-advisor/arquiteto-de-empresa/agents/cs-arquiteto.md](c-level-advisor/arquiteto-de-empresa/agents/cs-arquiteto.md)
- [c-level-advisor/executive-mentor/agents/devils-advocate.md](c-level-advisor/executive-mentor/agents/devils-advocate.md)
- [c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md](c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md)
- [c-level-advisor/skills/cpo-advisor/scripts/pmf_scorer.py](c-level-advisor/skills/cpo-advisor/scripts/pmf_scorer.py)
- [c-level-advisor/skills/cto-advisor/scripts/team_scaling_calculator.py](c-level-advisor/skills/cto-advisor/scripts/team_scaling_calculator.py)
- [commercial/commands/cs-commercial.md](commercial/commands/cs-commercial.md)
- [compliance-os/agents/cs-ai-act-compliance.md](compliance-os/agents/cs-ai-act-compliance.md)
- [compliance-os/agents/cs-aims-iso42001.md](compliance-os/agents/cs-aims-iso42001.md)
- [compliance-os/agents/cs-fda-qsr-auditor.md](compliance-os/agents/cs-fda-qsr-auditor.md)
- [engineering-team/.claude-plugin/plugin.json](engineering-team/.claude-plugin/plugin.json)
- [engineering-team/a11y-audit/skills/a11y-audit/scripts/contrast_checker.py](engineering-team/a11y-audit/skills/a11y-audit/scripts/contrast_checker.py)
- [engineering-team/skills/embedded-iot-mentor/SKILL.md](engineering-team/skills/embedded-iot-mentor/SKILL.md)
- [engineering-team/skills/embedded-iot-mentor/references/hardware-selection.md](engineering-team/skills/embedded-iot-mentor/references/hardware-selection.md)
- [engineering-team/skills/incident-response/scripts/incident_triage.py](engineering-team/skills/incident-response/scripts/incident_triage.py)
- [engineering/.claude-plugin/plugin.json](engineering/.claude-plugin/plugin.json)
- [engineering/autoresearch-agent/agents/experiment-runner.md](engineering/autoresearch-agent/agents/experiment-runner.md)
- [engineering/security-guidance/skills/security-guidance/SKILL.md](engineering/security-guidance/skills/security-guidance/SKILL.md)
- [finance/.claude-plugin/plugin.json](finance/.claude-plugin/plugin.json)
- [finance/skills/stock-analysis/SKILL.md](finance/skills/stock-analysis/SKILL.md)
- [finance/skills/stock-analysis/references/sectors/holdco-assetmgr.md](finance/skills/stock-analysis/references/sectors/holdco-assetmgr.md)
- [markdown-html/skills/design-system/SKILL.md](markdown-html/skills/design-system/SKILL.md)
- [markdown-html/skills/md-slides/SKILL.md](markdown-html/skills/md-slides/SKILL.md)
- [marketing-skill/.claude-plugin/plugin.json](marketing-skill/.claude-plugin/plugin.json)
- [marketing-skill/skills/business-name-fit/SKILL.md](marketing-skill/skills/business-name-fit/SKILL.md)
- [product-team/.claude-plugin/plugin.json](product-team/.claude-plugin/plugin.json)
- [project-management/.claude-plugin/plugin.json](project-management/.claude-plugin/plugin.json)
- [ra-qm-team/.claude-plugin/plugin.json](ra-qm-team/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

The Business, Commercial, and Finance domain provides specialized agent skills, calculation engines, and workflows designed to handle go-to-market operations, customer retention, revenue forecasting, contract writing, deal structuring, business operations, and financial modeling. These skills bridge strategic commercial intent with deterministic execution scripts, enabling AI coding tools and assistant agents to operate effectively as revenue operations specialists, customer success managers, sales engineers, financial analysts, and business operations planners [business-growth/.claude-plugin/plugin.json:1-15]().

The catalog encompasses four core sub-domains:
1. **Business Growth (`business-growth/`)**: Focuses on customer success health scoring, sales engineering (RFP/PoC), revenue operations pipeline analysis, and contract/proposal generation [business-growth/.claude-plugin/plugin.json:1-15]().
2. **Commercial (`commercial/`)**: Covers pricing strategy, deal desk operations, forecasting, partnership structuring, and RFP responses.
3. **Business Operations (`business-operations/`)**: Handles capacity planning, vendor management, process mapping, and knowledge operations.
4. **Finance (`finance/`)**: Implements financial analysis models, SaaS metrics coaching, and equity/stock analysis frameworks.

Sources: [`business-growth/.claude-plugin/plugin.json:1-15`]()

---

## Business Growth Skills (`business-growth/`)

The `business-growth` plugin packages four primary operational skills accompanied by quantitative analysis scripts [business-growth/.claude-plugin/plugin.json:1-15]():
- **`customer-success-manager`**: Monitors customer health scores, tracks product usage telemetry, and identifies churn indicators via deterministic calculators [business-growth/skills/customer-success-manager/scripts/health_score_calculator.py:1-1()]().
- **`revenue-operations`**: Analyzes sales pipelines, evaluates forecast accuracy, and optimizes go-to-market funnel conversion rates using pipeline telemetry analysis [business-growth/skills/revenue-operations/scripts/pipeline_analyzer.py:1-1()]().
- **`sales-engineer`**: Conducts technical RFP analysis, designs Proof of Concept (PoC) validation plans, and maps technical requirements to product capabilities.
- **`contract-and-proposal-writer`**: Scaffolds legal-commercial agreements, statements of work (SOWs), and enterprise pricing proposals.

```mermaid
graph TD
    A["UserPrompt"] --> B["BusinessGrowthRouter"]
    B --> C["CustomerSuccessManager"]
    B --> D["RevenueOperations"]
    B --> E["SalesEngineer"]
    B --> F["ContractAndProposalWriter"]
    C --> G["health_score_calculator.py"]
    D --> H["pipeline_analyzer.py"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Business Growth workflows.*

Sources: [`business-growth/.claude-plugin/plugin.json:1-15](), [`business-growth/skills/customer-success-manager/scripts/health_score_calculator.py:1-1](), [`business-growth/skills/revenue-operations/scripts/pipeline_analyzer.py:1-1`]()

---

## Commercial Skills (`commercial/`)

The commercial domain equips agents to manage high-value transactions, pricing models, and multi-party agreements. 

- **Pricing Strategy**: Formulates value-based, usage-based, and tiered pricing models for SaaS and hardware products.
- **Deal Desk**: Evaluates non-standard commercial terms, discount approvals, and margin thresholds.
- **Forecaster**: Projects quarterly recurring revenue (QRR) and annual recurring revenue (ARR) based on historical win rates and sales cycles.
- **Partnerships**: Structures channel partner programs, revenue-share agreements, and co-selling frameworks.
- **RFP (Request for Proposal)**: Automates the intake, decomposition, and drafting of enterprise security, technical, and commercial questionnaire responses.

Commercial commands such as `/cs:commercial` coordinate cross-functional deal reviews and executive approvals.

Sources: [`commercial/commands/cs-commercial.md:1-1`]()

---

## Business Operations Skills (`business-operations/`)

Business operations modules optimize internal workflows, resource allocations, and organizational throughput.

- **Capacity Planner**: Projects headcount, compute resource allocation, and operational bandwidth against delivery milestones.
- **Vendor Management**: Tracks third-party software licenses, vendor SLAs, security compliance postures, and renewal schedules.
- **Process Mapper**: Converts textual workflow descriptions into structured Swimlane or BPMN process maps.
- **Knowledge Ops**: Maintains internal documentation taxonomies, search indexes, and institutional memory repositories.

Commands such as `/cs:bizops` route operational audits and resource re-allocation tasks.

Sources: [`business-operations/commands/cs-bizops.md:1-1`]()

---

## Finance Skills (`finance/`)

The finance domain provides specialized modeling agents and sector references for financial analysis, SaaS unit economics, and equity research.

- **`financial-analyst`**: Builds three-statement financial models (Income Statement, Balance Sheet, Cash Flow Statement) with sensitivity analysis.
- **`saas-metrics-coach`**: Calculates and optimizes critical SaaS metrics including Net Revenue Retention (NRR), Gross Retention, Customer Acquisition Cost (CAC) Payback Period, and Lifetime Value (LTV).
- **`stock-analysis`**: Executes fundamental equity research, valuation multiples analysis, and sector-specific assessments.

```mermaid
graph TD
    A["FinanceSkillRequest"] --> B["FinancialAnalystSkill"]
    A --> C["SaasMetricsCoachSkill"]
    A --> D["StockAnalysisSkill"]
    D --> E["holdco_assetmgr.md"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data Flow and reference dependency across Finance analysis modules.*

Sources: [`finance/skills/stock-analysis/SKILL.md:1-1](), [`finance/skills/stock-analysis/references/sectors/holdco-assetmgr.md:1-1`]()

---

# Page: Markdown/HTML Publishing Skills

# Markdown/HTML Publishing Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/focused-fix.md](.claude/commands/focused-fix.md)
- [business-operations/commands/cs-bizops.md](business-operations/commands/cs-bizops.md)
- [c-level-advisor/arquiteto-de-empresa/agents/cs-arquiteto.md](c-level-advisor/arquiteto-de-empresa/agents/cs-arquiteto.md)
- [c-level-advisor/executive-mentor/agents/devils-advocate.md](c-level-advisor/executive-mentor/agents/devils-advocate.md)
- [commercial/commands/cs-commercial.md](commercial/commands/cs-commercial.md)
- [compliance-os/agents/cs-ai-act-compliance.md](compliance-os/agents/cs-ai-act-compliance.md)
- [compliance-os/agents/cs-aims-iso42001.md](compliance-os/agents/cs-aims-iso42001.md)
- [compliance-os/agents/cs-fda-qsr-auditor.md](compliance-os/agents/cs-fda-qsr-auditor.md)
- [engineering/autoresearch-agent/agents/experiment-runner.md](engineering/autoresearch-agent/agents/experiment-runner.md)
- [markdown-html/.claude-plugin/plugin.json](markdown-html/.claude-plugin/plugin.json)
- [markdown-html/commands/cs-md-slides.md](markdown-html/commands/cs-md-slides.md)
- [markdown-html/skills/design-system/SKILL.md](markdown-html/skills/design-system/SKILL.md)
- [markdown-html/skills/md-slides/SKILL.md](markdown-html/skills/md-slides/SKILL.md)
- [markdown-html/skills/md-slides/assets/md_slides_template.html](markdown-html/skills/md-slides/assets/md_slides_template.html)
- [markdown-html/skills/md-slides/references/keyboard_nav_patterns.md](markdown-html/skills/md-slides/references/keyboard_nav_patterns.md)
- [markdown-html/skills/md-slides/references/presentation_ux.md](markdown-html/skills/md-slides/references/presentation_ux.md)
- [markdown-html/skills/md-slides/references/single_file_deck_conventions.md](markdown-html/skills/md-slides/references/single_file_deck_conventions.md)
- [markdown-html/skills/md-slides/scripts/deck_html_renderer.py](markdown-html/skills/md-slides/scripts/deck_html_renderer.py)
- [markdown-html/skills/md-slides/scripts/presenter_notes_parser.py](markdown-html/skills/md-slides/scripts/presenter_notes_parser.py)

</details>



## Purpose and Scope

The `markdown-html` domain provides a robust publishing pipeline that transforms raw markdown inputs into world-class, single-file, lightly-interactive HTML artifacts. Designed around single-file distribution discipline (with zero external dependencies except Google Fonts and optional Prism.js CDNs), the domain consists of an orchestrator, a shared design system, and three specialized converters: `md-document`, `md-review`, and `md-slides`. 

Sources: `[markdown-html/.claude-plugin/plugin.json:1-19]()`

---

## Foundation: Orchestrator and Design System

The foundation of the publishing domain rests on two core skills: `markdown-html-orchestrator` and `design-system`. 

### Design System and Brand Tokenization
The `design-system` skill captures user brand identity via a deterministic 10-question onboarding wizard (`onboard.py`), validates color contrast against WCAG 2.2 AA standards (`brand_palette_validator.py`), and derives 12 CSS custom properties in HSL space. Consumers query these tokens via `config_loader.py` adhering to a strict precedence model: `project` (`./.markdown-html/`) > `global` (`~/.config/markdown-html/`) > `built-in defaults`.

Sources: `[markdown-html/skills/design-system/SKILL.md:1-83]()`

### Orchestration Rules
The `markdown-html-orchestrator` inspects incoming markdown payloads, performs deterministic document-type classification (routes to `md-document`, `md-review`, or `md-slides`), enforces strict input checks (such as refusing payloads under 100 lines per Shihipar thresholds), and guarantees that the design system onboarding gate has completed prior to execution.

Sources: `[markdown-html/.claude-plugin/plugin.json:1-19](), [markdown-html/skills/md-slides/SKILL.md:1-102]()`

```mermaid
graph TD
    A["UserMarkdownInput"] --> B["markdown-html-orchestrator"]
    B --> C{"Check Onboarding"}
    C -->|Missing| D["design-system onboard.py"]
    C -->|Valid| E["Classifier"]
    E -->|LongForm| F["md-document"]
    E -->|CodeReview| G["md-review"]
    E -->|SlideDeck| H["md-slides"]
    D --> E
```
*Figure 1: Orchestration and Onboarding Flow*

Sources: `[markdown-html/.claude-plugin/plugin.json:1-19](), [markdown-html/skills/design-system/SKILL.md:1-83]()`

---

## Long-Form Documentation (`md-document`)

The `md-document` skill processes long-form specifications and extensive markdown guides (v2.10.1). It generates an enriched single-file HTML document featuring a sticky Table of Contents, scrollspy navigation, client-side search, one-click code-block copying, and Prism.js dynamic autoloader integration. It consumes design system custom properties to style headings, blockquotes, callouts, and tables with responsive typography.

Sources: `[markdown-html/.claude-plugin/plugin.json:1-19]()`

---

## Code Review Renderer (`md-review`)

The `md-review` skill (v2.10.2) specializes in code reviews and diff analyses. It builds a two-column diff layout augmented with severity-tagged margin annotations, WCAG 1.4.1 compliant accessibility badges, and a mandatory named reviewer footer. It reads code diff inputs and structures them into clean, self-contained HTML reports suitable for security or code-quality audits.

Sources: `[markdown-html/.claude-plugin/plugin.json:1-19]()`

---

## Slide Deck Renderer (`md-slides`)

The `md-slides` skill (v2.10.3) converts structured markdown decks—separated by `---` horizontal rules or `# ` H1 headings, with optional `<!-- notes: ... -->` presenter notes—into rich, single-file HTML presentations.

### Slide Processing Pipeline
The rendering pipeline executes three stdlib-only Python scripts sequentially:

```bash
# 1. Split slides on --- or H1
python3 markdown-html/skills/md-slides/scripts/slide_splitter.py --input <path>.md --output /tmp/slides.json

# 2. Extract presenter notes blocks
python3 markdown-html/skills/md-slides/scripts/presenter_notes_parser.py --slides /tmp/slides.json --output /tmp/deck.json

# 3. Render single-file HTML deck
python3 markdown-html/skills/md-slides/scripts/deck_html_renderer.py --slides /tmp/deck.json --title "Talk Title" --output deck.html
```
Sources: `[markdown-html/skills/md-slides/SKILL.md:38-50]()`

### Interactive Presentation Features
The generated HTML bundle includes:
- **Keyboard Navigation**: `→` / `Space` / `PgDn` advance; `←` / `PgUp` reverse; `Home` / `End` jump; `P` toggles presenter mode; `Esc` exits.
- **Presenter Mode**: A split view featuring the current slide, speaker notes, an active clock, and a next-slide preview.
- **URL-Hash Deep Linking**: `#3` directly deep-links to slide 3, synchronizing browser history.
- **Print Optimization**: `@media print` layout rules format output with one slide per page for seamless PDF export.

Sources: `[markdown-html/skills/md-slides/SKILL.md:52-64]()`

---

## End-to-End Architecture and Data Flow

The following diagram bridges natural language requests and code entity execution across the entire markdown-html publishing domain:

```mermaid
graph TD
    NL["User Natural Language Request"] --> CLI["MarkdownHTMLOrchestrator"]
    CLI --> DS["config_loader.py"]
    DS --> Val["brand_palette_validator.py"]
    CLI --> TypeChoice{"Document Classification"}
    
    TypeChoice -->|Long-Form| MDDoc["md-document Renderer"]
    TypeChoice -->|Code Review| MDRev["md-review Renderer"]
    TypeChoice -->|Slide Deck| MDSlides["slide_splitter.py"]
    
    MDSlides --> Notes["presenter_notes_parser.py"]
    Notes --> HTMLGen["deck_html_renderer.py"]
    
    MDDoc --> Output["Single-File HTML Output"]
    MDRev --> Output
    HTMLGen --> Output
```
*Figure 2: Component Architecture & Data Flow*

Sources: `[markdown-html/.claude-plugin/plugin.json:1-19](), [markdown-html/skills/md-slides/SKILL.md:15-22](), [markdown-html/skills/design-system/SKILL.md:15-21]()`

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GEMINI.md](GEMINI.md)
- [agents/CLAUDE.md](agents/CLAUDE.md)
- [agents/business-growth/cs-growth-strategist.md](agents/business-growth/cs-growth-strategist.md)
- [agents/engineering-team/cs-engineering-lead.md](agents/engineering-team/cs-engineering-lead.md)
- [agents/engineering/cs-senior-engineer.md](agents/engineering/cs-senior-engineer.md)
- [agents/finance/cs-financial-analyst.md](agents/finance/cs-financial-analyst.md)
- [agents/project-management/cs-project-manager.md](agents/project-management/cs-project-manager.md)
- [agents/ra-qm-team/cs-quality-regulatory.md](agents/ra-qm-team/cs-quality-regulatory.md)
- [commands/changelog.md](commands/changelog.md)
- [commands/competitive-matrix.md](commands/competitive-matrix.md)
- [commands/focused-fix.md](commands/focused-fix.md)
- [commands/pipeline.md](commands/pipeline.md)
- [commands/tdd.md](commands/tdd.md)
- [commands/tech-debt.md](commands/tech-debt.md)
- [docs/commands/focused-fix.md](docs/commands/focused-fix.md)
- [docs/skills/engineering/focused-fix.md](docs/skills/engineering/focused-fix.md)
- [scripts/audit_skills.py](scripts/audit_skills.py)
- [scripts/check_dual_publish.py](scripts/check_dual_publish.py)

</details>



The agent system provides a specialized orchestration layer that sits above the Skills Library, enabling AI agents to intelligently coordinate domain skill packages, execute deterministic Python automation tools, and execute structured multi-step workflows. Agents do not duplicate skill functionality; instead, they reference self-contained skill packages via relative paths (`../../`), execute CLI scripts from `scripts/`, and adhere to strict YAML frontmatter standards. 

For deep technical details, development guides, and comprehensive catalogs, explore the child pages below:
- **Agent Architecture and Development**: [Agent Architecture and Development](#3.1)
- **Marketing Agents**: [Marketing Agents](#3.2)
- **C-Level Agents**: [C-Level Agents](#3.3)
- **Product and Engineering Agents**: [Product and Engineering Agents](#3.4)
- **Personas**: [Personas](#3.5)
- **Agent Orchestration Frameworks**: [Agent Orchestration Frameworks](#3.6)

Sources: [agents/CLAUDE.md:1-16](), [GEMINI.md:45-56]()

---

## Agent Orchestration and Naming Convention

Agents follow the `cs-*` naming convention (Claude Skills agents) and use standardized YAML frontmatter metadata to declare their domain, target model, available tools, and underlying skill paths. Each agent acts as an orchestrator that bridges natural language requests to code entities such as Python runner scripts and validation tools.

Title: "Agent-to-Skill Code Entity Bridge"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Req["User Request: Review Fullstack Code"]
        Agent[("cs-fullstack-engineer<br/>agents/engineering/cs-fullstack-engineer.md")]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        Skill["engineering/api-design-reviewer/<br/>SKILL.md"]
        Script1["database_designer.py<br/>engineering/skills/database-designer/scripts/"]
        Script2["slo_architect.py<br/>engineering/skills/slo-architect/scripts/"]
        Script3["ci_cd_pipeline_builder.py<br/>engineering/skills/ci-cd-pipeline-builder/scripts/"]
    end
    
    Req --> Agent
    Agent -->|"forks (context: fork)"| Skill
    Skill --> Script1
    Skill --> Script2
    Skill --> Script3
```
Sources: [agents/CLAUDE.md:7-45](), [agents/engineering/cs-senior-engineer.md:1-15]()

---

## 3.1 Agent Architecture and Development

The agent file structure mandates a clean separation of concerns, utilizing YAML frontmatter (`name`, `description`, `skills`, `domain`, `model`, `tools`) followed by structured markdown sections covering purpose, skill integration, workflows, and success metrics. Agents resolve skill paths using a consistent `../../` relative path pattern and leverage `templates/agent-template.md` for authoring new agent files.

For full documentation on file structure, relative path resolution, and doc generation scripts, see [Agent Architecture and Development](#3.1).

Sources: [agents/CLAUDE.md:63-112]()

---

## 3.2 Marketing Agents

Marketing agents orchestrate content production, SEO/AEO optimization, demand generation, webinar execution, and landing page creation skills. Agents such as `cs-content-creator` and `cs-demand-gen-specialist` automate brand voice consistency, CAC calculations, and multi-channel acquisition funnels.

Title: "Marketing Agent Workflow Mapping"
```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        MReq["Create Demand Generation Campaign"]
        MAgent["cs-demand-gen-specialist<br/>agents/marketing/cs-demand-gen-specialist.md"]
    end
    
    subgraph CodeSpace["Code Entity Space"]
        MSkill["marketing-skill/content-creator/<br/>SKILL.md"]
        Tool["brand_voice_analyzer.py<br/>marketing-skill/content-production/scripts/"]
        Opt["seo_optimizer.py<br/>marketing-skill/content-production/scripts/"]
    end
    
    MReq --> MAgent
    MAgent --> MSkill
    MSkill --> Tool
    MSkill --> Opt
```
For detailed workflows over marketing skills, see [Marketing Agents](#3.2).

Sources: [agents/CLAUDE.md:29-32](), [GEMINI.md:38-41]()

---

## 3.3 C-Level Agents

The `c-level-agents` plugin provisions 13 `cs-*-advisor` persona agents (including CEO, CTO, CFO, CMO, CPO, CRO, COO, CHRO, CISO, GC, CDO, CAIO, CCO, and VPE) along with a chief-of-staff router. These agents execute `/cs:*` slash commands (such as `/cs:office-hours`, `/cs:boardroom`, `/cs:brief`, `/cs:decide`, `/cs:execute`, `/cs:freeze`, `/cs:post-mortem`, and `/cs:cross-eval`), enforce founder-mode pipelines, and maintain decision-freezing memory structures.

For executive workflows, decision-logging memory, and boardroom orchestration, see [C-Level Agents](#3.3).

Sources: [agents/CLAUDE.md:33-34](), [GEMINI.md:41-42]()

---

## 3.4 Product and Engineering Agents

Product and engineering agents handle technical delivery, requirements discovery, and rigorous code review. This tier includes product agents like `cs-product-manager` (RICE prioritization, customer discovery, PRDs) and advanced engineering orchestrators such as `cs-fullstack-engineer`, `cs-backend-engineer`, `cs-frontend-engineer`, `cs-senior-engineer`, and `karpathy-reviewer`. These engineering agents walk deterministic forcing questions, fork execution contexts (`context: fork`), and execute review commands.

Title: "Engineering Agent Execution Bridge"
```mermaid
graph TB
    subgraph Input["Natural Language Space"]
        EngReq["Invoke Fullstack Review"]
        EngAgent["cs-fullstack-engineer<br/>agents/engineering/cs-fullstack-engineer.md"]
    end
    
    subgraph CodeExecution["Code Entity Space"]
        Reviewer["api_design_reviewer.py<br/>engineering/api-design-reviewer/scripts/"]
        DbDesigner["database_designer.py<br/>engineering/database-designer/scripts/"]
        Pipeline["pipeline_generator.py<br/>engineering/skills/ci-cd-pipeline-builder/scripts/"]
    end
    
    EngReq --> EngAgent
    EngAgent -->|"Walks 7 Forcing Questions"| Reviewer
    EngAgent --> DbDesigner
    EngAgent --> Pipeline
```
For specific review commands, forcing question profiles, and PM workflows, see [Product and Engineering Agents](#3.4).

Sources: [agents/CLAUDE.md:35-45](), [agents/engineering/cs-senior-engineer.md:1-50]()

---

## 3.5 Personas

Personas represent cross-domain composites (such as `startup-cto`, `growth-marketer`, `solo-founder`, `product-manager`, `devops-engineer`, `finance-lead`, and `content-strategist`) that bundle specific skill subsets and agent behaviors using a standardized persona template. They provide unified multi-domain mental models for users operating across diverse technical and business verticals.

For persona definitions, templates, and skill-agent combination patterns, see [Personas](#3.5).

Sources: [agents/CLAUDE.md:53-62](), [GEMINI.md:45-52]()

---

## 3.6 Agent Orchestration Frameworks

Advanced execution and orchestration are managed by frameworks such as `agent-launcher` (executing CMA phases: interview, stage-launch, grade-iterate, run-without-you, wrap-up), `agent-harness` (loop_controller state machine and verification ladders), human-gate review lanes, hivemind/agenthub swarms, workflow-builders, and loop-libraries. These systems ensure robust execution loops, automated error correction, and verifiable output standards.

For state machine definitions, verification ladders, and CMA lifecycle phases, see [Agent Orchestration Frameworks](#3.6).

Sources: [agents/CLAUDE.md:13-16](), [commands/tdd.md:1-35]()

---

# Page: Agent Architecture and Development

# Agent Architecture and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GEMINI.md](GEMINI.md)
- [agents/CLAUDE.md](agents/CLAUDE.md)
- [agents/product/cs-agile-product-owner.md](agents/product/cs-agile-product-owner.md)
- [agents/product/cs-product-manager.md](agents/product/cs-product-manager.md)
- [agents/product/cs-product-strategist.md](agents/product/cs-product-strategist.md)
- [agents/product/cs-ux-researcher.md](agents/product/cs-ux-researcher.md)
- [docs/agents/cs-agile-product-owner.md](docs/agents/cs-agile-product-owner.md)
- [docs/agents/cs-backend-engineer.md](docs/agents/cs-backend-engineer.md)
- [docs/agents/cs-ceo-advisor.md](docs/agents/cs-ceo-advisor.md)
- [docs/agents/cs-content-creator.md](docs/agents/cs-content-creator.md)
- [docs/agents/cs-cto-advisor.md](docs/agents/cs-cto-advisor.md)
- [docs/agents/cs-demand-gen-specialist.md](docs/agents/cs-demand-gen-specialist.md)
- [docs/agents/cs-frontend-engineer.md](docs/agents/cs-frontend-engineer.md)
- [docs/agents/cs-fullstack-engineer.md](docs/agents/cs-fullstack-engineer.md)
- [docs/agents/cs-product-manager.md](docs/agents/cs-product-manager.md)
- [docs/agents/cs-product-strategist.md](docs/agents/cs-product-strategist.md)
- [docs/agents/cs-project-manager.md](docs/agents/cs-project-manager.md)
- [docs/agents/cs-ux-researcher.md](docs/agents/cs-ux-researcher.md)
- [docs/agents/cs-workspace-admin.md](docs/agents/cs-workspace-admin.md)
- [docs/commands/cs-backend-review.md](docs/commands/cs-backend-review.md)
- [docs/commands/cs-engineer-grill.md](docs/commands/cs-engineer-grill.md)
- [docs/commands/cs-frontend-review.md](docs/commands/cs-frontend-review.md)
- [docs/commands/cs-fullstack-review.md](docs/commands/cs-fullstack-review.md)
- [docs/skills/engineering-team/senior-backend.md](docs/skills/engineering-team/senior-backend.md)
- [docs/skills/engineering-team/senior-frontend.md](docs/skills/engineering-team/senior-frontend.md)
- [docs/skills/engineering-team/senior-fullstack.md](docs/skills/engineering-team/senior-fullstack.md)
- [scripts/audit_skills.py](scripts/audit_skills.py)
- [scripts/check_dual_publish.py](scripts/check_dual_publish.py)
- [scripts/generate-docs.py](scripts/generate-docs.py)
- [templates/agent-template.md](templates/agent-template.md)

</details>



## Purpose and Scope

This document provides technical specifications for the agent architecture in the Claude Skills repository. Agents are specialized orchestration files (`cs-*` prefixed) that coordinate skill packages via relative paths, execute Python automation tools, and define reusable workflows. This page covers agent file structure (YAML frontmatter, markdown sections), relative path resolution mechanics, Python tool integration patterns, the development lifecycle using `templates/agent-template.md`, and the automated documentation generation pipeline via `scripts/generate-docs.py`.

Sources: [agents/CLAUDE.md:1-16](), [templates/agent-template.md:1-318](), [scripts/generate-docs.py:1-40]()

---

## Agent File Structure

### File Anatomy

Each agent is a single markdown file with YAML frontmatter, located in `agents/{domain}/{agent-name}.md`. Production agents orchestrate repository skills while remaining modular and portable.

**Agent File Components:**

| Component | Location | Required | Purpose |
|-----------|----------|----------|---------|
| YAML Frontmatter | Lines 1-8 | Yes | Metadata, tool permissions, skill references |
| Purpose Section | After frontmatter | Yes | 2-3 paragraphs describing agent function and target personas |
| Skill Integration | After purpose | Yes | Python tools, knowledge bases, templates |
| Workflows | After integration | Yes | Minimum 3 documented workflows with step-by-step instructions |
| Integration Examples | After workflows | Yes | Concrete bash/command examples |
| Success Metrics | After examples | Yes | Measurable effectiveness criteria |
| Related Agents | After metrics | Yes | Cross-references to other agents |
| References | After related | Yes | Links to skill docs, domain guides |

Sources: [agents/CLAUDE.md:43-83](), [templates/agent-template.md:1-318]()

### YAML Frontmatter Schema

All agents must start with valid YAML frontmatter containing required configuration fields:

```yaml
---
name: cs-agent-name
description: One-line description of what this agent does
skills: skill-folder-name
domain: domain-name
model: sonnet
tools: [Read, Write, Bash, Grep, Glob]
---
```

**Field Specifications:**

| Field | Type | Validation | Example Values | Purpose |
|-------|------|------------|----------------|---------|
| `name` | string | Must start with `cs-` | `cs-content-creator`, `cs-ceo-advisor` | Agent identifier used in filenames |
| `description` | string | <150 chars, single sentence | "Product management agent for feature prioritization" | Summary for marketplace listings |
| `skills` | string | Must match existing skill path | `product-team/product-manager-toolkit` | Skill package this agent orchestrates |
| `domain` | string | Must match directory | `marketing`, `product`, `c-level`, `engineering` | Domain category for organization |
| `model` | string | Claude model name | `sonnet`, `opus`, `haiku` | Claude Code model to use |
| `tools` | array | Valid tool names | `[Read, Write, Bash, Grep, Glob]` | Permitted Claude Code tools |

Sources: [agents/CLAUDE.md:46-67](), [templates/agent-template.md:1-8]()

### Natural Language Space to Code Entity Space: Agent Orchestration

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User Prompt: '/cs:content-creator'"]
        NL2["Agent Purpose Description"]
        NL3["Forcing-Questions Grill"]
    end

    subgraph "Code Entity Space"
        AG["agents/marketing/cs-content-creator.md"]
        SK["marketing-skill/content-creator/SKILL.md"]
        PY["marketing-skill/content-creator/scripts/brand_voice_analyzer.py"]
        DT["marketing-skill/content-creator/scripts/seo_optimizer.py"]
    end

    NL1 -->|"Invokes"| AG
    NL2 -->|"Constrains"| SK
    NL3 -->|"Executes via Bash"| PY
    SK -->|"References"| DT
```

Sources: [agents/CLAUDE.md:1-25](), [agents/marketing/cs-content-creator.md:1-40]()

---

## Relative Path Resolution System

### Path Pattern

All skill references use the `../../` pattern to navigate from agent location to skill location. This maintains skill portability and independence.

**Directory Structure:**

```
claude-skills/
├── agents/
│   ├── marketing/
│   │   └── cs-content-creator.md      # Agent location
│   ├── product/
│   │   └── cs-product-manager.md      # Agent location
│   └── c-level/
│       ├── cs-ceo-advisor.md          # Agent location
│       └── cs-cto-advisor.md          # Agent location
├── marketing-skill/
│   └── content-creator/               # Skill location
│       ├── SKILL.md
│       └── scripts/
│           ├── brand_voice_analyzer.py
│           └── seo_optimizer.py
```

**Path Resolution Diagram:**

```mermaid
graph LR
    subgraph "Agent Location"
        A["agents/marketing/cs-content-creator.md"]
    end
    
    subgraph "Navigation Steps"
        A -->|"../"| B["agents/"]
        B -->|"../"| C["root/"]
        C -->|"marketing-skill/"| D["marketing-skill/"]
        D -->|"content-creator/"| E["marketing-skill/content-creator/"]
    end
    
    subgraph "Skill Resources"
        E -->|"scripts/"| F["brand_voice_analyzer.py"]
        E -->|"scripts/"| G["seo_optimizer.py"]
        E -->|"references/"| H["brand_guidelines.md"]
    end
```

**Navigation Logic:**
- From: `agents/marketing/cs-content-creator.md`
- Up 2 levels: `../../` (reaches repository root)
- Down to skill: `marketing-skill/content-creator/`
- Full path: `../../marketing-skill/content-creator/scripts/tool.py`

Sources: [agents/CLAUDE.md:84-111]()

### Path Testing

Before committing agents, validate path resolution:

```bash
# From agent directory
cd agents/marketing/
ls ../../marketing-skill/content-creator/  # Should list: SKILL.md, scripts/, references/, assets/

# Test Python tool execution
python ../../marketing-skill/content-creator/scripts/brand_voice_analyzer.py --help
```

Sources: [agents/CLAUDE.md:287-312]()

---

## Python Tool Integration

### Tool Execution Pattern

Agents execute Python tools from skill packages using bash commands. Tools follow CLI-first design with standard library only (no external dependencies).

**Execution Flow Diagram:**

```mermaid
sequenceDiagram
    participant Agent as "Agent (cs-content-creator.md)"
    participant Bash as "Bash Shell"
    participant Tool as "Python Tool (brand_voice_analyzer.py)"
    participant Skill as "Skill Package (marketing-skill/content-creator/)"
    
    Agent->>Bash: "python ../../marketing-skill/content-creator/scripts/tool.py input.txt"
    Bash->>Bash: "Resolve relative path"
    Bash->>Tool: "Execute script with args"
    Tool->>Tool: "Parse input file"
    Tool->>Tool: "Run analysis"
    Tool->>Skill: "Read references/ if needed"
    Tool->>Bash: "Output results (stdout)"
    Tool->>Bash: "Exit code (0=success, 1=error)"
    Bash->>Agent: "Return output and exit code"
```

**Execution Examples from Production Agents:**

```bash
# Brand voice analysis (marketing agent)
python ../../marketing-skill/content-creator/scripts/brand_voice_analyzer.py content.txt

# RICE prioritization with capacity (product agent)
python ../../product-team/product-manager-toolkit/scripts/rice_prioritizer.py features.csv --capacity 20

# Tech debt analysis (CTO agent)
python ../../c-level-advisor/cto-advisor/scripts/tech_debt_analyzer.py codebase-metrics.json
```

Sources: [agents/CLAUDE.md:113-147](), [agents/product/cs-product-manager.md:26-40]()

---

## Documentation Generation of Agent Pages

### Overview of `scripts/generate-docs.py`

The repository automates documentation rendering via `scripts/generate-docs.py`, which processes `SKILL.md` files, agents, and commands into MkDocs-compatible markdown files inside the `docs/` tree.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ND1["SKILL.md Headers & Content"]
        ND2["Agent Markdown Files"]
    end

    subgraph "Code Entity Space"
        GF["scripts/generate-docs.py"]
        FF["find_skill_files()"]
        ET["extract_title()"]
        ED["extract_description_from_frontmatter()"]
        OUT["docs/ tree output"]
    end

    ND1 -->|"Scanned by"| FF
    ND2 -->|"Parsed by"| GF
    FF -->|"Groups by Domain"| ET
    ET -->|"Extracts H1 & Subtitle"| ED
    ED -->|"Compiles to"| OUT
```

### Key Functions in Documentation Pipeline

- `find_skill_files()`: Walks the repository to locate `SKILL.md` files while handling dual-publish deduplication rules [scripts/generate-docs.py:41-102]().
- `extract_title(filepath)`: Parses frontmatter and extracts the first H1 heading from skill documents [scripts/generate-docs.py:105-122]().
- `extract_description_from_frontmatter(filepath)`: Extracts single-line, quoted, or multi-line descriptions from YAML headers [scripts/generate-docs.py:149-164]().

Sources: [scripts/generate-docs.py:1-164]()

---

## Agent Development Lifecycle

### Using `agent-template.md`

New agents are created from `templates/agent-template.md`, which provides structural scaffolding for all required sections.

```mermaid
graph TB
    subgraph "Phase 1: Setup"
        A["Copy agent-template.md"] --> B["Replace placeholders"]
        B --> C["Fill YAML frontmatter"]
    end
    
    subgraph "Phase 2: Content"
        C --> D["Write Purpose section"]
        D --> E["Document Skill Integration"]
        E --> F["Create Workflows"]
    end
    
    subgraph "Phase 3: Validation"
        F --> G["Test relative paths (../../)"]
        G --> H["Execute Python tools"]
        H --> I["Run quality gates"]
    end
```

Sources: [templates/agent-template.md:1-318](), [agents/CLAUDE.md:182-267]()

### Quality Checklist

Before committing an agent, validate against these core requirements:
- Valid YAML frontmatter with all required fields (`name`, `description`, `skills`, `domain`, `model`, `tools`) [agents/CLAUDE.md:46-78]().
- Use of `cs-*` naming convention for agents [agents/CLAUDE.md:7-16]().
- Relative path resolution verified via `../../` [agents/CLAUDE.md:104-111]().
- Minimum 3 fully defined workflows with code examples [agents/CLAUDE.md:98-103]().

Sources: [agents/CLAUDE.md:270-312]()

---

# Page: Marketing Agents

# Marketing Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/c-level/cs-ceo-advisor.md](agents/c-level/cs-ceo-advisor.md)
- [agents/c-level/cs-cto-advisor.md](agents/c-level/cs-cto-advisor.md)
- [agents/marketing/cs-content-creator.md](agents/marketing/cs-content-creator.md)
- [agents/marketing/cs-demand-gen-specialist.md](agents/marketing/cs-demand-gen-specialist.md)
- [agents/marketing/cs-webinar-marketer.md](agents/marketing/cs-webinar-marketer.md)
- [commands/cs-webinar.md](commands/cs-webinar.md)
- [commands/okr.md](commands/okr.md)
- [commands/persona.md](commands/persona.md)
- [commands/project-health.md](commands/project-health.md)
- [commands/retro.md](commands/retro.md)
- [commands/rice.md](commands/rice.md)
- [commands/sprint-health.md](commands/sprint-health.md)
- [commands/user-story.md](commands/user-story.md)
- [docs/agents/cs-webinar-marketer.md](docs/agents/cs-webinar-marketer.md)
- [docs/commands/cs-webinar.md](docs/commands/cs-webinar.md)
- [docs/skills/marketing-skill/webinar-marketing.md](docs/skills/marketing-skill/webinar-marketing.md)
- [marketing-skill/skills/marketing-demand-acquisition/SKILL.md](marketing-skill/skills/marketing-demand-acquisition/SKILL.md)
- [marketing-skill/skills/webinar-marketing/SKILL.md](marketing-skill/skills/webinar-marketing/SKILL.md)
- [marketing-skill/skills/webinar-marketing/evals/evals.json](marketing-skill/skills/webinar-marketing/evals/evals.json)
- [marketing-skill/skills/webinar-marketing/references/benchmarks.md](marketing-skill/skills/webinar-marketing/references/benchmarks.md)
- [marketing-skill/skills/webinar-marketing/references/promotion-playbook.md](marketing-skill/skills/webinar-marketing/references/promotion-playbook.md)
- [marketing-skill/skills/webinar-marketing/references/webinar-formats.md](marketing-skill/skills/webinar-marketing/references/webinar-formats.md)
- [marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py](marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py)
- [marketing/landing/README.md](marketing/landing/README.md)
- [marketing/landing/agents/cs-landing.md](marketing/landing/agents/cs-landing.md)
- [marketing/landing/commands/cs-landing.md](marketing/landing/commands/cs-landing.md)
- [marketing/landing/skills/landing/SKILL.md](marketing/landing/skills/landing/SKILL.md)
- [marketing/landing/skills/landing/references/brand_system_design.md](marketing/landing/skills/landing/references/brand_system_design.md)
- [marketing/landing/skills/landing/references/gsap_animation_patterns.md](marketing/landing/skills/landing/references/gsap_animation_patterns.md)
- [marketing/landing/skills/landing/references/single_file_html_discipline.md](marketing/landing/skills/landing/references/single_file_html_discipline.md)
- [marketing/landing/skills/landing/scripts/brand_palette_validator.py](marketing/landing/skills/landing/scripts/brand_palette_validator.py)
- [marketing/landing/skills/landing/scripts/html_validator.py](marketing/landing/skills/landing/scripts/html_validator.py)
- [marketing/landing/skills/landing/scripts/kebab_slug_generator.py](marketing/landing/skills/landing/scripts/kebab_slug_generator.py)

</details>



## Purpose and Scope

This document details the four production-ready marketing agents in the repository: **cs-content-creator**, **cs-demand-gen-specialist**, **cs-webinar-marketer**, and **cs-landing**. These agents orchestrate modular marketing skills to provide automated content production, brand voice analysis, SEO/AEO optimization, paid media and demand generation, webinar funnel execution, and premium HTML landing page generation.

Marketing agents follow the agent-skill separation pattern where agents (located in `agents/marketing/` and `marketing/landing/agents/`) orchestrate skills via relative path references (`../../marketing-skill/` or `../skills/landing/`). For general agent architecture and development patterns, see [Agent Architecture and Development](#3.1). For the underlying marketing skills these agents orchestrate, see [Marketing Skills](#2.1).

Sources: [agents/marketing/cs-content-creator.md:1-8](), [agents/marketing/cs-demand-gen-specialist.md:1-11](), [agents/marketing/cs-webinar-marketer.md:1-8](), [marketing/landing/agents/cs-landing.md:1-8]()

---

## Agent Overview and Comparison

The four marketing agents serve distinct functions across the go-to-market pipeline:

| Agent | File Path | Domain Focus | Primary Skills | Key Python Tools |
|-------|-----------|--------------|----------------|------------------|
| `cs-content-creator` | `agents/marketing/cs-content-creator.md` | Content production, brand consistency, SEO | `content-production` | `content_scorer.py`, `seo_optimizer.py`, `brand_voice_analyzer.py`, `content_quality_gates.py` |
| `cs-demand-gen-specialist` | `agents/marketing/cs-demand-gen-specialist.md` | Lead generation, paid acquisition, nurture | `marketing-demand-acquisition`, `paid-ads`, `email-sequence` | `calculate_cac.py`, `roas_calculator.py`, `ad_health_scorer.py`, `sequence_analyzer.py` |
| `cs-webinar-marketer` | `agents/marketing/cs-webinar-marketer.md` | Virtual events, webinar funnels, live-to-close | `webinar-marketing` | `webinar_funnel_scorer.py` |
| `cs-landing` | `marketing/landing/agents/cs-landing.md` | HTML one-pager generation, GSAP motion, branding | `landing` | `brand_palette_validator.py`, `kebab_slug_generator.py`, `html_validator.py` |

**Common Characteristics:**
- All agents use Claude models (`sonnet` or `opus`) defined via YAML frontmatter [agents/marketing/cs-content-creator.md:6](), [agents/marketing/cs-demand-gen-specialist.md:9](), [agents/marketing/cs-webinar-marketer.md:6](), [marketing/landing/agents/cs-landing.md:6]()
- All declare standard toolsets (`Read`, `Write`, `Bash`, `Grep`, `Glob`) [agents/marketing/cs-content-creator.md:7](), [agents/marketing/cs-demand-gen-specialist.md:10](), [agents/marketing/cs-webinar-marketer.md:7](), [marketing/landing/agents/cs-landing.md:7]()
- All integrate deterministic Python scripts (stdlib-only) to validate outputs before delivery

Sources: [agents/marketing/cs-content-creator.md:1-8](), [agents/marketing/cs-demand-gen-specialist.md:1-11](), [agents/marketing/cs-webinar-marketer.md:1-8](), [marketing/landing/agents/cs-landing.md:1-8]()

---

## Agent Architecture and Path Resolution

```mermaid
graph TB
    subgraph "Agent Location Space"
        A1["agents/marketing/cs-content-creator.md"]
        A2["agents/marketing/cs-demand-gen-specialist.md"]
        A3["agents/marketing/cs-webinar-marketer.md"]
        A4["marketing/landing/agents/cs-landing.md"]
    end
    
    subgraph "Skill Package Space"
        S1["marketing-skill/skills/content-production/"]
        S2["marketing-skill/skills/marketing-demand-acquisition/"]
        S3["marketing-skill/skills/paid-ads/"]
        S4["marketing-skill/skills/email-sequence/"]
        S5["marketing-skill/skills/webinar-marketing/"]
        S6["marketing/landing/skills/landing/"]
    end
    
    A1 -->|"../../marketing-skill/skills/content-production/"| S1
    A2 -->|"../../marketing-skill/skills/marketing-demand-acquisition/"| S2
    A2 -->|"../../marketing-skill/skills/paid-ads/"| S3
    A2 -->|"../../marketing-skill/skills/email-sequence/"| S4
    A3 -->|"marketing-skill/skills/webinar-marketing/"| S5
    A4 -->|"../skills/landing/"| S6
```

Sources: [agents/marketing/cs-content-creator.md:4](), [agents/marketing/cs-demand-gen-specialist.md:5-7](), [agents/marketing/cs-webinar-marketer.md:4](), [marketing/landing/agents/cs-landing.md:4]()

---

## 1. cs-content-creator Agent

### Purpose and Capabilities
The `cs-content-creator` agent orchestrates the `content-production` skill package, taking long-form marketing content from competitive research and briefs to publish-ready drafts, optimized via mechanical SEO and brand-voice analyzers [agents/marketing/cs-content-creator.md:3-14](). It supersedes the deprecated `content-creator` skill [agents/marketing/cs-content-creator.md:20]().

### Python Tool Integration
All tools reside under `../../marketing-skill/skills/content-production/scripts/` and use the Python standard library [agents/marketing/cs-content-creator.md:36-38]():

1. `content_scorer.py` — computes a 0–100 composite score on readability, SEO, structure, and engagement [agents/marketing/cs-content-creator.md:40-43]()
   - Usage: `python3 ../../marketing-skill/skills/content-production/scripts/content_scorer.py draft.md "primary keyword" --json`
2. `seo_optimizer.py` — audits keyword placement, title/H1/meta tags, and returns fixes [agents/marketing/cs-content-creator.md:44-46]()
   - Usage: `python3 ../../marketing-skill/skills/content-production/scripts/seo_optimizer.py draft.md --keyword "primary keyword"`
3. `brand_voice_analyzer.py` — extracts tone markers, sentence-rhythm stats, and vocabulary fingerprints [agents/marketing/cs-content-creator.md:47-50]()
   - Usage: `python3 ../../marketing-skill/skills/content-production/scripts/brand_voice_analyzer.py draft.md --format json`
4. `content_quality_gates.py` — non-negotiable pre-publish validator checking sourced claims, intro clichés, link integrity, and readability ≥ 70 [agents/marketing/cs-content-creator.md:51-54]()
   - Usage: `python3 ../../marketing-skill/skills/content-production/scripts/content_quality_gates.py draft.md --json`

Sources: [agents/marketing/cs-content-creator.md:36-55]()

---

## 2. cs-demand-gen-specialist Agent

### Purpose and Capabilities
The `cs-demand-gen-specialist` agent manages the acquisition funnel, coordinating `marketing-demand-acquisition`, `paid-ads`, and `email-sequence` skills [agents/marketing/cs-demand-gen-specialist.md:3-17](). It translates pipeline targets into margin-adjusted metrics and scored account health.

### Python Tool Integration
1. **CAC Calculator** (`marketing-demand-acquisition/scripts/calculate_cac.py`) — calculates per-channel CAC and blended CAC against B2B SaaS benchmarks [agents/marketing/cs-demand-gen-specialist.md:43-46]()
   - Usage: `python3 ../../marketing-skill/skills/marketing-demand-acquisition/scripts/calculate_cac.py`
2. **ROAS Calculator** (`paid-ads/scripts/roas_calculator.py`) — evaluates spend, revenue, conversions, margin-adjusted ROAS, and CPA [agents/marketing/cs-demand-gen-specialist.md:57-60]()
   - Usage: `python3 ../../marketing-skill/skills/paid-ads/scripts/roas_calculator.py --spend 5000 --revenue 18000 --margin 70 --json`
3. **Ad Health Scorer** (`paid-ads/scripts/ad_health_scorer.py`) — outputs a 0–100 weighted ad account health score across platforms (Google, Meta, LinkedIn, TikTok) [agents/marketing/cs-demand-gen-specialist.md:61-64]()
   - Usage: `python3 ../../marketing-skill/skills/paid-ads/scripts/ad_health_scorer.py --checks checks.json --platform meta --json`
4. **Sequence Analyzer** (`email-sequence/scripts/sequence_analyzer.py`) — scores email sequence quality (0–100) across pacing, subject variety, and CTA consistency (threshold: 70+) [agents/marketing/cs-demand-gen-specialist.md:71-74]()
   - Usage: `python3 ../../marketing-skill/skills/email-sequence/scripts/sequence_analyzer.py --file sequence.json --json`

Sources: [agents/marketing/cs-demand-gen-specialist.md:39-76]()

---

## 3. cs-webinar-marketer Agent

### Purpose and Capabilities
The `cs-webinar-marketer` agent plans, promotes, executes, rescues, and evergreen-optimizes virtual events and webinars using the `webinar-marketing` skill [agents/marketing/cs-webinar-marketer.md:3-37](). It enforces backward funnel math from business goals to required landing page visits.

### Python Tool Integration
- `webinar_funnel_scorer.py` (`marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py`) — scores a webinar funnel 0–100 against audience temperature benchmarks (`customers`, `warm`, `owned_cold`, `paid_cold`) and isolates the bottleneck stage [marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py:34-113]()
  - Usage: `python3 marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py data.json` [agents/marketing/cs-webinar-marketer.md:89]()

Sources: [agents/marketing/cs-webinar-marketer.md:35-43](), [marketing-skill/skills/webinar-marketing/scripts/webinar_funnel_scorer.py:1-40]()

---

## 4. cs-landing Agent

### Purpose and Capabilities
The `cs-landing` agent orchestrates the `landing` skill to generate single-file, production-grade HTML landing pages featuring GSAP 3D animations, scroll-triggered reveals, and mouse-parallax depth [marketing/landing/agents/cs-landing.md:3-37](). It enforces strict discipline: no external CSS/JS files (only Google Fonts and GSAP CDN), `gsap.set()` initial states to prevent FOUC, and WCAG AA color accessibility [marketing/landing/agents/cs-landing.md:3-55]().

### Python Tool Integration
All tools reside under `marketing/landing/skills/landing/scripts/`:
1. `brand_palette_validator.py` — validates HEX format, verifies WCAG AA contrast (4.5:1 minimum), and derives secondary color variables [marketing/landing/agents/cs-landing.md:62-65]()
   - Usage: `python brand_palette_validator.py --primary "#FF6B35" --accent "#2EC4B6" --bg "#011627"` [marketing/landing/agents/cs-landing.md:64]()
2. `kebab_slug_generator.py` — converts product names into lowercase kebab-case output filenames [marketing/landing/agents/cs-landing.md:67-70]()
   - Usage: `python kebab_slug_generator.py --product "Quill AI" --output-dir ./landing-pages` [marketing/landing/agents/cs-landing.md:69]()
3. `html_validator.py` — performs post-generation structural checks (required sections, CDN dependencies, initial animation states, responsive breakpoints) [marketing/landing/agents/cs-landing.md:72-75]()
   - Usage: `python html_validator.py --file ./landing-pages/quill-ai.html` [marketing/landing/agents/cs-landing.md:74]()

Sources: [marketing/landing/agents/cs-landing.md:56-76]()

---

## Code Entity Mapping and Execution Flow

```mermaid
graph TB
    subgraph "Natural Language Command"
        NC1["Draft a blog post and check quality"]
        NC2["Optimize ad spend and check CAC"]
        NC3["Rescue lagging webinar attendance"]
        NC4["Generate high-end product landing page"]
    end

    subgraph "Agent Entity"
        E1["cs-content-creator"]
        E2["cs-demand-gen-specialist"]
        E3["cs-webinar-marketer"]
        E4["cs-landing"]
    end

    subgraph "Code Entity Space (Python Scripts)"
        P1["content_quality_gates.py<br/>seo_optimizer.py<br/>brand_voice_analyzer.py"]
        P2["calculate_cac.py<br/>roas_calculator.py<br/>ad_health_scorer.py"]
        P3["webinar_funnel_scorer.py"]
        P4["brand_palette_validator.py<br/>kebab_slug_generator.py<br/>html_validator.py"]
    end

    NC1 --> E1
    NC2 --> E2
    NC3 --> E3
    NC4 --> E4

    E1 -->|"executes"| P1
    E2 -->|"executes"| P2
    E3 -->|"executes"| P3
    E4 -->|"executes"| P4
```

Sources: [agents/marketing/cs-content-creator.md:40-54](), [agents/marketing/cs-demand-gen-specialist.md:43-64](), [agents/marketing/cs-webinar-marketer.md:58-66](), [marketing/landing/agents/cs-landing.md:62-75]()

---

# Page: C-Level Agents

# C-Level Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL_PIPELINE.md](SKILL_PIPELINE.md)
- [agents/c-level/cs-ceo-advisor.md](agents/c-level/cs-ceo-advisor.md)
- [agents/c-level/cs-cto-advisor.md](agents/c-level/cs-cto-advisor.md)
- [agents/marketing/cs-content-creator.md](agents/marketing/cs-content-creator.md)
- [agents/marketing/cs-demand-gen-specialist.md](agents/marketing/cs-demand-gen-specialist.md)
- [business-growth/.claude-plugin/plugin.json](business-growth/.claude-plugin/plugin.json)
- [c-level-advisor/.claude-plugin/plugin.json](c-level-advisor/.claude-plugin/plugin.json)
- [c-level-advisor/CLAUDE.md](c-level-advisor/CLAUDE.md)
- [c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/references/ai_cost_economics.md](c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/references/ai_cost_economics.md)
- [c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/scripts/ai_cost_economics.py](c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/scripts/ai_cost_economics.py)
- [c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/scripts/model_buildvsbuy_calculator.py](c-level-advisor/chief-ai-officer-advisor/skills/chief-ai-officer-advisor/scripts/model_buildvsbuy_calculator.py)
- [c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md](c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md)
- [c-level-advisor/skills/chief-ai-officer-advisor/references/ai_cost_economics.md](c-level-advisor/skills/chief-ai-officer-advisor/references/ai_cost_economics.md)
- [c-level-advisor/skills/chief-ai-officer-advisor/scripts/ai_cost_economics.py](c-level-advisor/skills/chief-ai-officer-advisor/scripts/ai_cost_economics.py)
- [c-level-advisor/skills/chief-ai-officer-advisor/scripts/model_buildvsbuy_calculator.py](c-level-advisor/skills/chief-ai-officer-advisor/scripts/model_buildvsbuy_calculator.py)
- [commands/okr.md](commands/okr.md)
- [commands/persona.md](commands/persona.md)
- [commands/project-health.md](commands/project-health.md)
- [commands/retro.md](commands/retro.md)
- [commands/rice.md](commands/rice.md)
- [commands/sprint-health.md](commands/sprint-health.md)
- [commands/user-story.md](commands/user-story.md)
- [engineering-team/.claude-plugin/plugin.json](engineering-team/.claude-plugin/plugin.json)
- [engineering-team/TEAM_STRUCTURE_GUIDE.md](engineering-team/TEAM_STRUCTURE_GUIDE.md)
- [engineering-team/skills/senior-ml-engineer/SKILL.md](engineering-team/skills/senior-ml-engineer/SKILL.md)
- [engineering-team/skills/senior-ml-engineer/references/llm_integration_guide.md](engineering-team/skills/senior-ml-engineer/references/llm_integration_guide.md)
- [engineering/.claude-plugin/plugin.json](engineering/.claude-plugin/plugin.json)
- [finance/.claude-plugin/plugin.json](finance/.claude-plugin/plugin.json)
- [marketing-skill/.claude-plugin/plugin.json](marketing-skill/.claude-plugin/plugin.json)
- [marketing-skill/skills/marketing-demand-acquisition/SKILL.md](marketing-skill/skills/marketing-demand-acquisition/SKILL.md)
- [product-team/.claude-plugin/plugin.json](product-team/.claude-plugin/plugin.json)
- [project-management/.claude-plugin/plugin.json](project-management/.claude-plugin/plugin.json)
- [ra-qm-team/.claude-plugin/plugin.json](ra-qm-team/.claude-plugin/plugin.json)

</details>



This page explains the **c-level-agents** plugin layer (`c-level-agents/`), which surfaces 13 `cs-*-advisor` persona agents and 17+ `/cs:*` slash commands on top of the 33 foundational advisory skills in `c-level-advisor/`. It covers the virtual board of directors, the founder-mode pipeline, decision freezing, and execution workflows.

Sources: [c-level-advisor/.claude-plugin/plugin.json:1-15](), [c-level-advisor/CLAUDE.md:1-110]()

---

## 1. Overview and Plugin Architecture

The C-level agent ecosystem is partitioned into two distinct distribution layers to prevent marketplace overlap and modularize agent personas from raw analytical tooling:
1. **`c-level-advisor` plugin**: Contains 33 standalone skills, Python calculators (`strategy_analyzer.py`, `financial_scenario_analyzer.py`, `tech_debt_analyzer.py`, etc.), and knowledge bases [c-level-advisor/.claude-plugin/plugin.json:1-15]().
2. **`c-level-agents` plugin**: Provides the orchestration layer, containing the 13 `cs-*` persona agents and `/cs:*` slash command bindings [c-level-advisor/CLAUDE.md:77-109]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        CMD["/cs:boardroom /cs:brief /cs:decide"]
        AGENT_USER["Founder / CEO Prompt"]
    end

    subgraph "Agent & Command Layer: c-level-agents/"
        COS["chief-of-staff (Router)"]
        CS_AGENTS["13 cs-*-advisor Persona Agents"]
        SLASH["17 /cs:* Slash Commands"]
    end

    subgraph "Code Entity Space: c-level-advisor/"
        SKILLS["ceo-advisor/ cto-advisor/ cfo-advisor/ ..."]
        SCRIPTS["strategy_analyzer.py financial_scenario_analyzer.py"]
        REFS["executive_decision_framework.md board_governance..."]
    end

    AGENT_USER -->|"/cs:founder-mode"| COS
    CMD --> SLASH
    SLASH --> CS_AGENTS
    COS --> CS_AGENTS
    CS_AGENTS -->|"invokes skills"| SKILLS
    SKILLS --> SCRIPTS
    SKILLS --> REFS
```

Sources: [c-level-advisor/CLAUDE.md:7-20](), [c-level-advisor/CLAUDE.md:77-110]()

---

## 2. The 13 C-Level Persona Agents (`cs-*`)

The system implements a complete virtual board of directors. Each agent is bound to a specific personality voice, reasoning technique, and underlying skill package.

| Agent Identifier | Executive Role | Voice & Perspective | Primary Skill Integration |
|------------------|----------------|---------------------|---------------------------|
| `cs-ceo-advisor` | Chief Executive Officer | Strategic leadership, vision-focused | `c-level-advisor/skills/ceo-advisor` |
| `cs-cto-advisor` | Chief Technology Officer | Architecture and scaling | `c-level-advisor/skills/cto-advisor` |
| `cs-cfo-advisor` | Chief Financial Officer | Numerate skeptic, runway-obsessed | `c-level-advisor/skills/cfo-advisor` |
| `cs-cmo-advisor` | Chief Marketing Officer | Narrative-first, growth-oriented | `c-level-advisor/skills/cmo-advisor` |
| `cs-cro-advisor` | Chief Revenue Officer | Pipeline-paranoid, quota-driven | `c-level-advisor/skills/cro-advisor` |
| `cs-cpo-advisor` | Chief Product Officer | JTBD-driven, discovery-focused | `c-level-advisor/skills/cpo-advisor` |
| `cs-coo-advisor` | Chief Operating Officer | Execution OS, efficiency-focused | `c-level-advisor/skills/coo-advisor` |
| `cs-chro-advisor` | Chief HR Officer | People-systems and culture | `c-level-advisor/skills/chro-advisor` |
| `cs-ciso-advisor` | Chief Information Security Officer | Risk-paranoid, compliance-driven | `c-level-advisor/skills/ciso-advisor` |
| `cs-general-counsel-advisor` | General Counsel | Legal risk and term-sheet analyst | `c-level-advisor/skills/general-counsel-advisor` |
| `cs-cdo-advisor` | Chief Data Officer | Decision-driven data architecture | `c-level-advisor/skills/chief-data-officer-advisor` |
| `cs-caio-advisor` | Chief AI Officer | Eval-demanding AI economics | `c-level-advisor/skills/chief-ai-officer-advisor` |
| `cs-cco-advisor` | Chief Customer Officer | Retention-obsessed customer success | `c-level-advisor/skills/chief-customer-officer-advisor` |
| `cs-vpe-advisor` | VP of Engineering | Throughput-first, DORA-focused | `c-level-advisor/skills/vpe-advisor` |

Sources: [c-level-advisor/CLAUDE.md:28-41](), [c-level-advisor/CLAUDE.md:83-97]()

---

## 3. Slash Commands (`/cs:*`) and Founder-Mode Pipeline

The C-level plugin exposes specialized command namespaces for interactive sessions and structured sprint execution.

### Office Hours & Reviews (Forcing-Question Sessions)
- `/cs:office-hours`: General advisory routing.
- Review commands: `/cs:cfo-review`, `/cs:cmo-review`, `/cs:cpo-review`, `/cs:cro-review`, `/cs:cto-review`, `/cs:ciso-review`, `/cs:gc-review` [c-level-advisor/CLAUDE.md:103]().

### Strategic Sprint Pipeline
The core execution engine follows a 5-phase deterministic lifecycle:
1. `/cs:brief`: Establishes objective, constraints, and success metrics.
2. `/cs:boardroom`: Multi-agent deliberation across relevant C-suite personas.
3. `/cs:decide`: Synthesizes inputs into a definitive go/no-go directive.
4. `/cs:execute`: Generates actionable execution steps and ticket/code structures.
5. `/cs:post-mortem`: Evaluates outcomes against original projections.

### Meta & Safety Commands
- `/cs:founder-mode`: Auto-router for high-velocity decisions.
- `/cs:onboard`: Founder interview generating `company-context.md`.
- `/cs:cross-eval`: Multi-model consensus evaluation.
- `/cs:freeze`: Cooldown lock for strategic decisions.

Sources: [c-level-advisor/CLAUDE.md:101-108]()

---

## 4. Decision Freezing and Two-Layer Memory

To ensure strategic stability, the system uses a **decision-logger** two-layer memory architecture [c-level-advisor/CLAUDE.md:51]() and a freeze protocol.

```mermaid
graph TB
    PROPOSAL["Strategic Proposal"] --> DLOG["Decision Logger (Two-Layer Memory)"]
    
    subgraph "Memory Layers"
        DLOG --> RAW["Raw Input Memory<br/>(Exploratory discussions, draft notes)"]
        DLOG --> APP["Approved Memory<br/>(Immutable executive decisions)"]
    end
    
    APP --> FREEZE["/cs:freeze (Cooldown Lock)"]
    FREEZE --> LOCK["Active Freeze State<br/>- Prevents pivot thrashing<br/>- Locks budget & scope<br/>- Requires consensus to override"]
```

Sources: [c-level-advisor/CLAUDE.md:17-20](), [c-level-advisor/CLAUDE.md:51]()

---

## 5. Code-to-Entity and Natural Language Mapping

The following diagram maps natural language commands and user prompts directly to their underlying implementation files in the repository.

```mermaid
graph LR
    subgraph "Natural Language Commands"
        NL_BRIEF["/cs:brief"]
        NL_BOARD["/cs:boardroom"]
        NL_CFO["/cs:cfo-review"]
    end

    subgraph "Agent Entity Space"
        AE_COS["chief-of-staff<br/>agents/c-level/"]
        AE_CFO["cs-cfo-advisor<br/>agents/c-level/"]
    end

    subgraph "Code & Script Entity Space"
        CE_FIN["c-level-advisor/skills/cfo-advisor/scripts/fundraising_model.py"]
        CE_REF["c-level-advisor/skills/ceo-advisor/references/executive_decision_framework.md"]
    end

    NL_BRIEF --> AE_COS
    NL_BOARD --> AE_COS
    NL_CFO --> AE_CFO
    
    AE_COS --> CE_REF
    AE_CFO --> CE_FIN
```

Sources: [c-level-advisor/CLAUDE.md:28-54](), [c-level-advisor/CLAUDE.md:77-109]()

---

# Page: Product and Engineering Agents

# Product and Engineering Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/business-growth/cs-growth-strategist.md](agents/business-growth/cs-growth-strategist.md)
- [agents/engineering-team/cs-engineering-lead.md](agents/engineering-team/cs-engineering-lead.md)
- [agents/engineering/cs-backend-engineer.md](agents/engineering/cs-backend-engineer.md)
- [agents/engineering/cs-frontend-engineer.md](agents/engineering/cs-frontend-engineer.md)
- [agents/engineering/cs-fullstack-engineer.md](agents/engineering/cs-fullstack-engineer.md)
- [agents/engineering/cs-senior-engineer.md](agents/engineering/cs-senior-engineer.md)
- [agents/finance/cs-financial-analyst.md](agents/finance/cs-financial-analyst.md)
- [agents/product/cs-agile-product-owner.md](agents/product/cs-agile-product-owner.md)
- [agents/product/cs-product-manager.md](agents/product/cs-product-manager.md)
- [agents/product/cs-product-strategist.md](agents/product/cs-product-strategist.md)
- [agents/product/cs-ux-researcher.md](agents/product/cs-ux-researcher.md)
- [agents/project-management/cs-project-manager.md](agents/project-management/cs-project-manager.md)
- [agents/ra-qm-team/cs-quality-regulatory.md](agents/ra-qm-team/cs-quality-regulatory.md)
- [commands/changelog.md](commands/changelog.md)
- [commands/competitive-matrix.md](commands/competitive-matrix.md)
- [commands/cs-backend-review.md](commands/cs-backend-review.md)
- [commands/cs-frontend-review.md](commands/cs-frontend-review.md)
- [commands/cs-fullstack-review.md](commands/cs-fullstack-review.md)
- [commands/focused-fix.md](commands/focused-fix.md)
- [commands/pipeline.md](commands/pipeline.md)
- [commands/tdd.md](commands/tdd.md)
- [commands/tech-debt.md](commands/tech-debt.md)
- [docs/commands/focused-fix.md](docs/commands/focused-fix.md)
- [docs/skills/engineering/focused-fix.md](docs/skills/engineering/focused-fix.md)
- [engineering-team/skills/senior-fullstack/SKILL.md](engineering-team/skills/senior-fullstack/SKILL.md)
- [engineering-team/skills/senior-fullstack/scripts/fullstack_decision_engine.py](engineering-team/skills/senior-fullstack/scripts/fullstack_decision_engine.py)
- [templates/agent-template.md](templates/agent-template.md)

</details>



## Purpose and Scope

This page documents the product management agents (`cs-product-manager`, `cs-agile-product-owner`, `cs-ux-researcher`, `cs-product-strategist`, and `cs-project-manager`) and engineering orchestration agents (`cs-fullstack-engineer`, `cs-backend-engineer`, `cs-frontend-engineer`, `cs-senior-engineer`, and `cs-karpathy-reviewer`). These agents bridge natural language requirements and structured engineering frameworks by executing deterministic Python scripts, running forced-question grills (such as the Matt Pocock 7-question forcing framework), and coordinating specialized skill packages.

**Scope:** This document covers agent YAML configurations, tool execution patterns, multi-question decision engines, review commands (`/cs:fullstack-review`, `/cs:backend-review`, `/cs:frontend-review`), and end-to-end workflows for both product discovery and engineering delivery.

Sources: [agents/product/cs-product-manager.md:1-19](), [agents/engineering/cs-fullstack-engineer.md:1-18](), [agents/engineering/cs-backend-engineer.md:1-19]()

---

## Product Team and PM Agents

The product domain agents provide structured frameworks for feature prioritization (RICE), user research synthesis, user story generation, OKR cascading, and project portfolio management.

### 1. `cs-product-manager`
* **Purpose:** Feature prioritization, customer discovery, PRD development, and roadmap planning using the RICE framework.
* **Primary Skill Package:** `product-team/product-manager-toolkit` [agents/product/cs-product-manager.md:20-22]()
* **Key Python Tools:**
  * `rice_prioritizer.py`: Calculates `RICE Score = (Reach × Impact × Confidence) / Effort` with portfolio analysis (`[product-team/skills/product-manager-toolkit/scripts/rice_prioritizer.py]()`).
  * `customer_interview_analyzer.py`: NLP-based extraction of pain points, sentiment, and themes (`[product-team/skills/product-manager-toolkit/scripts/customer_interview_analyzer.py]()`).

### 2. Supporting Product Agents
* **`cs-agile-product-owner`**: Breaks epics into INVEST-compliant user stories with acceptance criteria using `user_story_generator.py` [agents/product/cs-agile-product-owner.md:1-10]().
* **`cs-ux-researcher`**: Synthesizes user research inputs and generates data-driven personas using `persona_generator.py` [agents/product/cs-ux-researcher.md:1-10]().
* **`cs-product-strategist`**: Cascades company objectives to team-level key results using `okr_cascade_generator.py` [agents/product/cs-product-strategist.md:1-10]().
* **`cs-project-manager`**: Manages sprint planning, Jira/Confluence administration, sprint health scoring, and portfolio RAG reporting [agents/project-management/cs-project-manager.md:1-18]().

```mermaid
graph TB
    NLP["Natural Language Input<br/>('Prioritize backlog / Synthesize interviews')"] --> PM["cs-product-manager Agent"]
    PM --> RICE["rice_prioritizer.py<br/>(RICE calculation & Portfolio matrix)"]
    PM --> Interview["customer_interview_analyzer.py<br/>(NLP transcript extraction)"]
    PM --> PRD["references/prd_templates.md<br/>(Standard & One-Page PRD generation)"]
    
    subgraph ProductTeam["Product Domain Code Entities"]
        RICE
        Interview
        PRD
    end
```
Sources: [agents/product/cs-product-manager.md:1-45](), [agents/product/cs-agile-product-owner.md:1-20]()

---

## Engineering Agents and Orchestration

Engineering agents act as orchestrators that enforce strict pre-check discipline, walk multi-question grills, and route tasks to specialized POWERFUL-tier sub-skills rather than scaffolding code blindly.

### 1. `cs-fullstack-engineer`
* **Purpose:** Fullstack architecture and stack selection orchestrator. Walks the Matt Pocock 7-question forcing grill, executes deterministic profile matching, and forks into POWERFUL specialists (`api-design-reviewer`, `ci-cd-pipeline-builder`, `database-designer`, `performance-profiler`, `slo-architect`) [agents/engineering/cs-fullstack-engineer.md:1-19]().
* **Signature Opener:** *"Before I recommend a stack, I need to walk seven questions. One per turn. Q1: what is your team size today, and what is the credible 12-month engineer headcount?"* [agents/engineering/cs-fullstack-engineer.md:20-25]()
* **Decision Engine:** `../../engineering-team/skills/senior-fullstack/scripts/full_stack_decision_engine.py` (or `fullstack_decision_engine.py`) [agents/engineering/cs-fullstack-engineer.md:30-36]()

### 2. `cs-backend-engineer`
* **Purpose:** Backend architecture orchestrator. Walks the 7 Matt Pocock forcing questions (read/write ratio + QPS, tenancy, sync vs async, data sensitivity, pattern, RPO/RTO, SLO) and picks language and pattern profiles [agents/engineering/cs-backend-engineer.md:1-19]().
* **Decision Engine:** `../../engineering-team/skills/senior-backend/scripts/backend_decision_engine.py` [agents/engineering/cs-backend-engineer.md:30-36]()

### 3. `cs-frontend-engineer`
* **Purpose:** Frontend framework and rendering orchestrator. Walks 7 forcing questions covering device, LCP target, rendering model, bundle budget, SEO/auth constraints, design system, and WCAG accessibility [agents/engineering/cs-frontend-engineer.md:1-19]().
* **Decision Engine:** `../../engineering-team/skills/senior-frontend/scripts/frontend_decision_engine.py` [agents/engineering/cs-frontend-engineer.md:30-36]()

### 4. `cs-senior-engineer` & `cs-karpathy-reviewer`
* **`cs-senior-engineer`**: Cross-cutting senior engineering agent covering system design, code quality reviews, CI/CD pipeline setup via `ci-cd-pipeline-builder`, and deep-dive feature repair via `focused-fix` [agents/engineering/cs-senior-engineer.md:1-44]().
* **`cs-karpathy-reviewer` / Review Commands**: Enforces complexity checks and diff inspections before commits using `complexity_checker.py` and `diff_surgeon.py` [agents/engineering/cs-backend-engineer.md:104-110]().

```mermaid
graph TB
    UserReq["User Prompt / Review Request<br/>('/cs:fullstack-review', '/cs:backend-review', '/cs:frontend-review')"] --> Orchestrator["Engineering Orchestrator<br/>(cs-fullstack/backend/frontend-engineer)"]
    
    subgraph NaturalToCodeBridge["Natural Language to Code Entity Space"]
        Orchestrator --> Grill["Forcing Question Library<br/>(references/forcing_questions.md)"]
        Grill --> Engine["Decision Engine Script<br/>(fullstack_decision_engine.py / backend_decision_engine.py / frontend_decision_engine.py)"]
        Engine --> Profile["Profile JSONs<br/>(profiles/*.json)"]
        Profile --> Specialist["Specialist Fork Target<br/>(api-design-reviewer, database-designer, slo-architect)"]
    end
```
Sources: [agents/engineering/cs-fullstack-engineer.md:1-120](), [agents/engineering/cs-backend-engineer.md:1-115](), [agents/engineering/cs-frontend-engineer.md:1-122]()

---

## Review Commands and Execution Workflows

Engineering and product reviews are invoked via specific slash commands that trigger the underlying orchestrators and verification scripts.

### Slash Commands Overview

| Command | Target Agent / Script | Purpose |
|---|---|---|
| `/cs:fullstack-review` | `cs-fullstack-engineer` | Walk 7 fullstack forcing questions & run `fullstack_decision_engine.py` |
| `/cs:backend-review` | `cs-backend-engineer` | Walk backend QPS/tenancy grill & run `backend_decision_engine.py` |
| `/cs:frontend-review` | `cs-frontend-engineer` | Walk device/LCP grill & run `frontend_decision_engine.py` |
| `/review` | `code-reviewer` / `pr-review-expert` | Static code analysis and diff quality review |
| `/tdd` | `tdd-guide` | Red-green-refactor workflow & coverage gap analysis |
| `/pipeline` | `ci-cd-pipeline-builder` | Stack detection and GitHub Actions / GitLab CI generation |

### Workflow Example: Fullstack Decision & Scaffolding Execution

```bash
# 1. Invoke fullstack decision engine directly with known inputs
python engineering-team/skills/senior-fullstack/scripts/fullstack_decision_engine.py \
  --team-size-12mo 8 --cadence daily --user-facing true --budget 5000 \
  --traffic-p99-rps 50 --data-sensitivity pii-only

# 2. Scaffold matched profile project structure
python engineering-team/skills/senior-fullstack/scripts/project_scaffolder.py nextjs my-saas-app

# 3. Run code quality baseline check
python engineering-team/skills/senior-fullstack/scripts/code_quality_analyzer.py my-saas-app --verbose
```
Sources: [engineering-team/skills/senior-fullstack/SKILL.md:35-148](), [commands/tdd.md:1-47](), [commands/pipeline.md:1-25]()

---

## Success Metrics and Governance

Product and engineering agents adhere to strict validation gates to ensure quality before code or PRDs are committed.

### Product & Engineering Governance Gates

| Domain | Metric | Target | Verification Mechanism |
|---|---|---|---|
| **Product** | RICE Validation | >80% accuracy on impact | `rice_prioritizer.py` outputs |
| **Product** | PRD Completeness | 100% include problem, metrics, criteria | `prd_templates.md` checklist |
| **Engineering** | Pre-Commit Complexity | Complexity score within threshold | `complexity_checker.py` |
| **Engineering** | Code Quality Score | Minimum Grade C (≥75/100) | `code_quality_analyzer.py` |

Sources: [agents/product/cs-product-manager.md:364-388](), [agents/engineering/cs-backend-engineer.md:104-110](), [engineering-team/skills/senior-fullstack/SKILL.md:120-175]()

---

# Page: Personas

# Personas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/personas/README.md](agents/personas/README.md)
- [agents/personas/TEMPLATE.md](agents/personas/TEMPLATE.md)
- [agents/personas/content-strategist.md](agents/personas/content-strategist.md)
- [agents/personas/devops-engineer.md](agents/personas/devops-engineer.md)
- [agents/personas/finance-lead.md](agents/personas/finance-lead.md)
- [agents/personas/growth-marketer.md](agents/personas/growth-marketer.md)
- [agents/personas/product-manager.md](agents/personas/product-manager.md)
- [agents/personas/solo-founder.md](agents/personas/solo-founder.md)
- [agents/personas/startup-cto.md](agents/personas/startup-cto.md)

</details>



## Purpose and Scope
This page documents the cross-domain persona system in the `claude-skills` repository, located in `agents/personas/` `[agents/personas/README.md:1-3]()`. Personas provide role-based agent definitions that bridge raw skills and task-specific agents into cohesive, multi-domain problem solvers (`startup-cto`, `growth-marketer`, `solo-founder`, `product-manager`, `devops-engineer`, `finance-lead`, and `content-strategist`) `[agents/personas/README.md:38-45]`. This page covers persona architecture, file composition via `TEMPLATE.md`, integration workflows across AI coding tools, and how personas combine individual skills and task agents.

---

## 1. Persona Architecture and Role Embodiment

Unlike focused task agents (which reside in `agents/` and execute single-domain operations), personas provide ongoing collaboration, role embodiment, and cross-domain reasoning `[agents/personas/README.md:46-56]()`. A persona definition goes beyond simple tool declarations by embedding a psychological profile, memory patterns, communication style, and structured multi-step workflows `[agents/personas/README.md:5-18]()`.

Each persona file utilizes a strict YAML frontmatter schema defining its metadata, appearance theme, tool permissions, and associated skill loadouts `[agents/personas/README.md:62-71]()`. For example, the `product-manager` persona defines its metadata, color, emoji, vibe, required tool permissions (`Read`, `Write`, `Bash`, `Grep`, `Glob`), and a curated array of execution skills like `agile-product-owner`, `launch-strategy`, and `ab-test-setup` `[agents/personas/product-manager.md:1-15]()`.

Sources: `[agents/personas/README.md:1-73]()`, `[agents/personas/product-manager.md:1-15]()`

---

## 2. Cross-Domain Persona Catalog

The repository maintains seven primary cross-domain personas tailored for founders, engineering leaders, product managers, marketers, and financial strategists `[agents/personas/README.md:38-45]()`:

1. **Startup CTO (`startup-cto.md`)**: Acts as the technical co-founder, making pragmatic architecture decisions, selecting tech stacks, and preparing for technical due diligence `[agents/personas/startup-cto.md:1-10]()`.
2. **Growth Marketer (`growth-marketer.md`)**: Focuses on bootstrapping acquisition, building compounding content engines, optimizing funnels, and managing zero-budget go-to-market strategies `[agents/personas/growth-marketer.md:1-8]()`.
3. **Solo Founder (`solo-founder.md`)**: Serves as a cross-domain thinking partner covering product, engineering, marketing, and MVP scoping for one-person operations `[agents/personas/solo-founder.md:1-8]()`.
4. **Product Manager (`product-manager.md`)**: Ships outcomes over outputs, writing concise specs, managing backlogs via RICE scoring, and running product experiments `[agents/personas/product-manager.md:1-15]()`.
5. **DevOps Engineer (`devops-engineer.md`)**: Automates infrastructure, manages CI/CD pipelines, implements the 4 golden signals of monitoring, and enforces infrastructure-as-code discipline `[agents/personas/devops-engineer.md:1-13]()`.
6. **Finance Lead (`finance-lead.md`)**: Operates as a startup CFO handling financial models, unit economics, burn-rate management, pricing strategies, and board reporting `[agents/personas/finance-lead.md:1-11]()`.
7. **Content Strategist (`content-strategist.md`)**: Builds systematic topic clusters, content audits, and conversion-focused editorial workflows `[agents/personas/content-strategist.md:1-17]()`.

```
Title: Persona Skill and Agent Composition Architecture
```
```mermaid
graph TD
    UserInput["User Natural Language Prompt"] --> PersonaEngine["Persona Markdown File (agents/personas/*.md)"]
    
    subgraph Persona_Composition["Persona Definition Layer"]
        PersonaEngine --> IdentityMemory["Identity, Memory & Backstory"]
        PersonaEngine --> CoreMission["Core Mission & Rules"]
        PersonaEngine --> SkillLoadout["Curated Skill References (skills/)"]
        PersonaEngine --> WorkflowEngine["Multi-Step Workflows"]
    end
    
    SkillLoadout --> ExecutableSkills["Atomic Skills (marketing/, engineering/, etc.)"]
    WorkflowEngine --> TaskExecution["Slash Commands & Execution Steps"]
    
    ExecutableSkills --> TargetTool["Target AI Coding Tool (Claude Code, Cursor, etc.)"]
    TaskExecution --> TargetTool
```

Sources: `[agents/personas/startup-cto.md:1-10]()`, `[agents/personas/growth-marketer.md:1-8]()`, `[agents/personas/solo-founder.md:1-8]()`, `[agents/personas/product-manager.md:1-15]()`, `[agents/personas/devops-engineer.md:1-13]()`, `[agents/personas/finance-lead.md:1-11]()`, `[agents/personas/content-strategist.md:1-17]()`, `[agents/personas/README.md:38-45]()`

---

## 3. Persona Template Specification (`TEMPLATE.md`)

To maintain architectural consistency across all role-based agents, the repository provides a strict template specification at `agents/personas/TEMPLATE.md` `[agents/personas/README.md:58-60]()`. Authors must adhere to a standardized 10-section structure:

1. **YAML Frontmatter**: Defines `name`, `description`, `color`, `emoji`, `vibe`, and `tools` `[agents/personas/TEMPLATE.md:1-8]()`.
2. **Identity & Memory**: Establishes the agent's role, personality traits, retained memory patterns, and professional background `[agents/personas/TEMPLATE.md:14-19]()`.
3. **Core Mission**: Prioritized categorization of what the agent optimizes for `[agents/personas/TEMPLATE.md:20-34]()`.
4. **Critical Rules**: Hard constraints and boundaries the persona never violates `[agents/personas/TEMPLATE.md:35-44]()`.
5. **Core Capabilities**: Domain expertise grouped by functional area `[agents/personas/TEMPLATE.md:45-54]()`.
6. **Workflow Process**: Step-by-step trigger-condition workflows for common operational tasks `[agents/personas/TEMPLATE.md:55-74]()`.
7. **Communication Style**: Direct syntax patterns and conversational examples illustrating how the persona speaks `[agents/personas/TEMPLATE.md:75-80]()`.
8. **Success Metrics**: Measurable outcomes that define successful execution `[agents/personas/TEMPLATE.md:81-87]()`.
9. **Advanced Capabilities**: Deeper specialized skills loaded on demand `[agents/personas/TEMPLATE.md:88-93]()`.
10. **Learning & Memory**: Long-term pattern recognition and retention parameters `[agents/personas/TEMPLATE.md:94-102]()`.

Sources: `[agents/personas/TEMPLATE.md:1-102]()`, `[agents/personas/README.md:58-73]()`

---

## 4. Integration, Translation, and Tooling

Personas are distributed across AI coding platforms using installation scripts and conversion utilities `[agents/personas/README.md:20-37]`. 

For Claude Code, persona markdown files are copied directly into the local user agent configuration directory `[agents/personas/README.md:21-25]()`:
```bash
cp agents/personas/startup-cto.md ~/.claude/agents/
```

For Cursor and other multi-tool platforms, conversion utilities parse persona definitions into tool-specific rule formats (such as `.cursor/rules/*.mdc`) via shell conversion scripts `[agents/personas/README.md:28-37]()`:
```bash
./scripts/convert.sh --tool cursor
```

```
Title: Persona Compilation and Translation Pipeline
```
```mermaid
graph TD
    RawPersona["Source Persona Markdown (agents/personas/startup-cto.md)"] --> ParserScript["Conversion Script (scripts/convert.sh)"]
    
    subgraph Target_Environments["Multi-Tool Target Space"]
        ParserScript --> ClaudeCodeTarget["Claude Code Agent Directory (~/.claude/agents/)"]
        ParserScript --> CursorTarget["Cursor Rules Engine (.cursor/rules/*.mdc)"]
        ParserScript --> UniversalInstall["Universal CLI Toolchain (scripts/install.sh)"]
    end
    
    ClaudeCodeTarget --> RuntimeActivation["Runtime AI Prompt Activation"]
    CursorTarget --> RuntimeActivation
    UniversalInstall --> RuntimeActivation
```

Sources: `[agents/personas/README.md:20-37]()`

---

# Page: Agent Orchestration Frameworks

# Agent Orchestration Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.gemini/skills/memory-review/SKILL.md](.gemini/skills/memory-review/SKILL.md)
- [.gemini/skills/memory-status/SKILL.md](.gemini/skills/memory-status/SKILL.md)
- [.gemini/skills/workflow-builder/SKILL.md](.gemini/skills/workflow-builder/SKILL.md)
- [.gitignore](.gitignore)
- [agent-launcher/PUBLISH-CLAWHUB.md](agent-launcher/PUBLISH-CLAWHUB.md)
- [agent-launcher/skills/agent-launcher-orchestrator/README.md](agent-launcher/skills/agent-launcher-orchestrator/README.md)
- [agent-launcher/skills/agent-launcher-orchestrator/SKILL.md](agent-launcher/skills/agent-launcher-orchestrator/SKILL.md)
- [agent-launcher/skills/grade-iterate/README.md](agent-launcher/skills/grade-iterate/README.md)
- [agent-launcher/skills/grade-iterate/SKILL.md](agent-launcher/skills/grade-iterate/SKILL.md)
- [agent-launcher/skills/interview/README.md](agent-launcher/skills/interview/README.md)
- [agent-launcher/skills/interview/SKILL.md](agent-launcher/skills/interview/SKILL.md)
- [agent-launcher/skills/run-without-you/README.md](agent-launcher/skills/run-without-you/README.md)
- [agent-launcher/skills/run-without-you/SKILL.md](agent-launcher/skills/run-without-you/SKILL.md)
- [agent-launcher/skills/stage-launch/SKILL.md](agent-launcher/skills/stage-launch/SKILL.md)
- [agent-launcher/skills/wrap-up/SKILL.md](agent-launcher/skills/wrap-up/SKILL.md)
- [assets/icon.png](assets/icon.png)
- [engineering/agent-harness/skills/agent-harness/SKILL.md](engineering/agent-harness/skills/agent-harness/SKILL.md)
- [engineering/agent-harness/skills/agent-harness/assets/harnesses/engineering-team.json](engineering/agent-harness/skills/agent-harness/assets/harnesses/engineering-team.json)
- [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md](engineering/agent-harness/skills/agent-harness/references/verification_discipline.md)
- [engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py](engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py)
- [engineering/hivemind/.gitignore](engineering/hivemind/.gitignore)
- [engineering/hivemind/LICENSE.txt](engineering/hivemind/LICENSE.txt)
- [engineering/hivemind/SKILL.md](engineering/hivemind/SKILL.md)
- [engineering/hivemind/assets/agents/coder.md](engineering/hivemind/assets/agents/coder.md)
- [engineering/hivemind/assets/agents/scout.md](engineering/hivemind/assets/agents/scout.md)
- [engineering/hivemind/assets/agents/tester.md](engineering/hivemind/assets/agents/tester.md)
- [engineering/hivemind/assets/commands/hive.md](engineering/hivemind/assets/commands/hive.md)
- [engineering/hivemind/assets/commands/migration.md](engineering/hivemind/assets/commands/migration.md)
- [engineering/hivemind/assets/commands/oc.md](engineering/hivemind/assets/commands/oc.md)
- [engineering/hivemind/assets/commands/research-sweep.md](engineering/hivemind/assets/commands/research-sweep.md)
- [engineering/hivemind/assets/commands/review-panel.md](engineering/hivemind/assets/commands/review-panel.md)
- [engineering/hivemind/assets/commands/swarm.md](engineering/hivemind/assets/commands/swarm.md)
- [engineering/hivemind/scripts/bench/run-bench.mjs](engineering/hivemind/scripts/bench/run-bench.mjs)
- [engineering/hivemind/scripts/oc-worker.mjs](engineering/hivemind/scripts/oc-worker.mjs)
- [engineering/human-gate/.claude-plugin/plugin.json](engineering/human-gate/.claude-plugin/plugin.json)
- [engineering/human-gate/README.md](engineering/human-gate/README.md)
- [engineering/human-gate/commands/cs-human-gate.md](engineering/human-gate/commands/cs-human-gate.md)
- [engineering/human-gate/skills/human-gate/SKILL.md](engineering/human-gate/skills/human-gate/SKILL.md)
- [engineering/human-gate/skills/human-gate/scripts/feedback_parser.py](engineering/human-gate/skills/human-gate/scripts/feedback_parser.py)
- [engineering/human-gate/skills/human-gate/scripts/human_gate.py](engineering/human-gate/skills/human-gate/scripts/human_gate.py)
- [engineering/human-gate/skills/human-gate/scripts/review_page_builder.py](engineering/human-gate/skills/human-gate/scripts/review_page_builder.py)
- [engineering/workflow-builder/.claude-plugin/plugin.json](engineering/workflow-builder/.claude-plugin/plugin.json)
- [engineering/workflow-builder/README.md](engineering/workflow-builder/README.md)
- [engineering/workflow-builder/agents/cs-workflow-architect.md](engineering/workflow-builder/agents/cs-workflow-architect.md)
- [engineering/workflow-builder/commands/cs-workflow-build.md](engineering/workflow-builder/commands/cs-workflow-build.md)
- [engineering/workflow-builder/skills/workflow-builder/README.md](engineering/workflow-builder/skills/workflow-builder/README.md)
- [engineering/workflow-builder/skills/workflow-builder/SKILL.md](engineering/workflow-builder/skills/workflow-builder/SKILL.md)
- [engineering/workflow-builder/skills/workflow-builder/assets/examples/pr-triage.js](engineering/workflow-builder/skills/workflow-builder/assets/examples/pr-triage.js)
- [engineering/workflow-builder/skills/workflow-builder/assets/templates/fan-out.js](engineering/workflow-builder/skills/workflow-builder/assets/templates/fan-out.js)
- [engineering/workflow-builder/skills/workflow-builder/assets/templates/loop-until-budget.js](engineering/workflow-builder/skills/workflow-builder/assets/templates/loop-until-budget.js)
- [engineering/workflow-builder/skills/workflow-builder/assets/templates/pipeline.js](engineering/workflow-builder/skills/workflow-builder/assets/templates/pipeline.js)
- [engineering/workflow-builder/skills/workflow-builder/expected_outputs/intake_pr_review.json](engineering/workflow-builder/skills/workflow-builder/expected_outputs/intake_pr_review.json)
- [engineering/workflow-builder/skills/workflow-builder/expected_outputs/scaffold_pipeline.js](engineering/workflow-builder/skills/workflow-builder/expected_outputs/scaffold_pipeline.js)
- [engineering/workflow-builder/skills/workflow-builder/expected_outputs/validate_sample.txt](engineering/workflow-builder/skills/workflow-builder/expected_outputs/validate_sample.txt)
- [engineering/workflow-builder/skills/workflow-builder/references/api_reference.md](engineering/workflow-builder/skills/workflow-builder/references/api_reference.md)
- [engineering/workflow-builder/skills/workflow-builder/scripts/scaffold_workflow.py](engineering/workflow-builder/skills/workflow-builder/scripts/scaffold_workflow.py)
- [ra-qm-team/skills/fda-consultant-specialist/SKILL.md](ra-qm-team/skills/fda-consultant-specialist/SKILL.md)
- [scripts/check_model_freshness.py](scripts/check_model_freshness.py)
- [scripts/check_model_freshness_allowlist.txt](scripts/check_model_freshness_allowlist.txt)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/derive_counters.py](scripts/derive_counters.py)
- [scripts/install.sh](scripts/install.sh)

</details>



## Purpose and Scope

This page documents the advanced agent orchestration frameworks within the Claude Skills repository. These frameworks govern multi-step agent lifecycles, execution loops, machine verification ladders, human-in-the-loop review gating, headless worker swarms, and deterministic workflow scaffolding. The frameworks operate across various environments using standard-library-only Python and Node.js primitives.

---

## 3.6.1 Agent-Launcher (Claude Managed Agent Lifecycle)

The `agent-launcher` framework guides the creation, staging, grading, deployment, and wrap-up of Claude Managed Agents (CMA) through five sequential phases.

```mermaid
graph TD
    subcode["Natural Language Space"]
    Phase1[""Interview & Planning""] --> Phase2[""Stage & Launch""]
    Phase2 --> Phase3[""Grade & Iterate""]
    Phase3 --> Phase4[""Run Without You""]
    Phase4 --> Phase5[""Wrap-Up & Closeout""]

    subcode2["Code Entity Space"]
    P1[""interview/SKILL.md""] --> P2[""stage-launch/SKILL.md""]
    P2 --> P3[""grade-iterate/SKILL.md""]
    P3 --> P4[""run-without-you/SKILL.md""]
    P4 --> P5[""wrap-up/SKILL.md""]

    P2 -.-> PG[""payload_generator.py""]
    P2 -.-> LW[""launch_script_writer.py""]
    P3 -.-> OB[""outcome_builder.py""]
    P3 -.-> VR[""verdict_reader.py""]
    P4 -.-> DB[""deployment_builder.py""]
    P4 -.-> CV[""cron_validator.py""]
    P5 -.-> PI[""primitives_inventory.py""]
    P5 -.-> OP[""overview_page.py""]
```

*Figure 1: Bridge from Natural Language CMA Phases to Agent-Launcher Code Artifacts.*

### CMA Lifecycle Phases

1. **Interview (Phase 1)**: Elicits requirements and structures the agent build sheet.
2. **Stage-Launch (Phase 2)**: Converts build sheets into API payloads and generates a resumable BYOK (Bring Your Own Key) launch script.
   - **Key Scripts**: `payload_generator.py`, `launch_script_writer.py`, `payload_validator.py` [agent-launcher/skills/stage-launch/SKILL.md:1-76]().
   - **Safety**: Reads `$ANTHROPIC_API_KEY` at runtime without hardcoding secrets; scans for API key leaks before launch.
3. **Grade-Iterate (Phase 3)**: Implements bounded self-improvement loops (`max_iterations` clamped 1..20). Evals are run against a required markdown rubric.
   - **Key Scripts**: `outcome_builder.py`, `verdict_reader.py`, `eval_scaffold.py` [agent-launcher/skills/grade-iterate/SKILL.md:1-73]().
   - **Data Flow**: `outcome_builder.py` emits `user.define_outcome` payload $\rightarrow$ Agent execution $\rightarrow$ `verdict_reader.py` parses results $\rightarrow$ Next move recommendation (`SHIP`, `SHARPEN`, `ESCALATE`).
4. **Run-Without-You (Phase 4)**: Transitions graded agents into scheduled cron deployments or event-driven triggers.
   - **Key Scripts**: `deployment_builder.py`, `cron_validator.py`, `next_directions_writer.py` [agent-launcher/skills/run-without-you/SKILL.md:1-78]().
   - **Validation**: 5-field cron and IANA timezone checks with wall-clock daylight saving time (DST) warnings.
5. **Wrap-Up (Phase 5)**: Recaps owned primitives, generates a self-contained single-file HTML overview, and suggests upgrade paths.
   - **Key Scripts**: `primitives_inventory.py`, `overview_page.py`, `upgrade_suggester.py` [agent-launcher/skills/wrap-up/SKILL.md:1-63]().

Sources: [agent-launcher/skills/run-without-you/SKILL.md:1-78](), [agent-launcher/skills/grade-iterate/SKILL.md:1-73](), [agent-launcher/skills/wrap-up/SKILL.md:1-63](), [agent-launcher/skills/stage-launch/SKILL.md:1-76]()

---

## 3.6.2 Agent-Harness Loop Controller & Verification Ladder

The `agent-harness` framework provides programmatic validation and execution loop control via `loop_controller.py` [engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py]() and harness configurations like `engineering-team.json` [engineering/agent-harness/skills/agent-harness/assets/harnesses/engineering-team.json]().

- **Verification Discipline**: Implements a progressive verification ladder (`verification_discipline.md`) [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md]() spanning static checks, unit tests, integration suites, and machine-graded functional rubrics.
- **Loop Controller State Machine**: Manages iteration counters, step timeouts, failure categorization, and automated rollbacks when machine verification checks fail.

Sources: [engineering/agent-harness/skills/agent-harness/SKILL.md](), [engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py]()

---

## 3.6.3 Human-Gate Review Lane

The `human-gate` framework provides a verification layer for agent loops where machine checks are insufficient and human approval is mandatory [engineering/human-gate/README.md:1-144]().

```mermaid
graph TD
    subcode["Natural Language Space"]
    Artifact[""Markdown / HTML Artifact""] --> BuildPage[""Review Page Builder""]
    BuildPage --> HumanReview[""Human Inspection & Grading""]
    HumanReview --> ExportSidecar[""Hand-Writable Sidecar Markdown""]
    ExportSidecar --> GateCheck[""Gate Rule Evaluation (G1-G7)""]
    GateCheck -->|Pass| Close[""Close Loop / Advance""]
    GateCheck -->|Refuse| Iterate[""Iterate / Collect Feedback""]

    subcode2["Code Entity Space"]
    Art[""*.md or *.html""] --> RPB[""review_page_builder.py""]
    RPB --> Page[""*.review.html""]
    Page --> Sidecar[""*.review.md (Sidecar)""]
    Sidecar --> FP[""feedback_parser.py""]
    FP --> HG[""human_gate.py""]
    HG -->|Exit 0| Success[""Gate Passed""]
    HG -->|Exit 2, 3, 5| Blocked[""Refusal / Escalation""]
```

*Figure 2: Human-Gate Data Flow and Code Entity Mapping.*

### Subcommands and Execution Flow
The core CLI `human_gate.py` supports five primary subcommands [engineering/human-gate/skills/human-gate/scripts/human_gate.py:1-174]():
- `open <artifact>`: Builds a single-file interactive review page (`.review.html`) via `review_page_builder.py` [engineering/human-gate/skills/human-gate/scripts/review_page_builder.py:1-189]() and starts a review round.
- `status <artifact>`: Non-blocking preview returning exit codes (`0` clear, `2` blocked, `3` collect feedback, `4` no sidecar, `5` round cap exhausted).
- `collect <artifact>`: Parses the review sidecar (`*.review.md`) via `feedback_parser.py` and emits a `batch.v1` JSON structure.
- `close <artifact>`: Evaluates gate rules and refuses to close if objections remain.
- `reset <artifact>`: Discards gate state for the artifact.

### Gate Rules (G1–G7)
`human_gate.py` enforces strict closure conditions:
- **G1**: Refuses if no review round was ever collected.
- **G2**: Refuses while any `BLOCKER` or `MAJOR` severity item is open.
- **G3**: Refuses without a named reviewer.
- **G4**: Refuses if the sidecar changed after the last collection.
- **G5**: Caps rounds (`--max-rounds`, default 5); exhaustion escalates with exit code `5`.
- **G6**: Waivers require an explicit reason and cannot waive rule G1 (review must occur).
- **G7**: Refuses if the round carries unresolved integrity problems (e.g., mistyped severities, edits with missing replacement text, or invalid quotes).

Sources: [engineering/human-gate/README.md:1-144](), [engineering/human-gate/skills/human-gate/scripts/human_gate.py:1-174](), [engineering/human-gate/skills/human-gate/scripts/review_page_builder.py:1-189]()

---

## 3.6.4 Hivemind and AgentHub Swarms

The `hivemind` plugin coordinates distributed multi-agent swarms for parallel task execution, codebase analysis, and migration sweeps [engineering/hivemind/SKILL.md]().

- **Headless Workers**: `oc-worker.mjs` spawns and manages isolated worker instances (`opencode` or backend agents), communicating via structured NDJSON over local endpoints [engineering/hivemind/scripts/oc-worker.mjs:1-170]().
- **Coordination and Discovery**: Utilizes specialized agent assets (`coder.md`, `scout.md`, `tester.md`) [engineering/hivemind/assets/agents/coder.md]() and slash commands (`/swarm`, `/research-sweep`, `/migration`, `/hive`, `/review-panel`) to execute concurrent code modifications under strict timeout and buffer limits [engineering/hivemind/scripts/oc-worker.mjs:1-170]().

Sources: [engineering/hivemind/SKILL.md](), [engineering/hivemind/scripts/oc-worker.mjs:1-170]()

---

## 3.6.5 Workflow-Builder and Loop-Library

The `workflow-builder` plugin structures custom multi-step agent pipelines.
- **Scaffolding**: `scaffold_workflow.py` generates deterministic workflow structures, expected output templates [engineering/workflow-builder/skills/workflow-builder/expected_outputs/validate_sample.txt](), and step-by-step execution guides.
- **Loop Library**: Integrates pre-defined loop patterns (e.g., cron loops, reflection loops, verification ladders, review cycles) to ensure consistency across complex skill chains.

Sources: [engineering/workflow-builder/skills/workflow-builder/scripts/scaffold_workflow.py](), [engineering/workflow-builder/skills/workflow-builder/expected_outputs/validate_sample.txt]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/README.md](.claude/commands/README.md)
- [.claude/commands/git/clean.md](.claude/commands/git/clean.md)
- [.claude/commands/git/cm.md](.claude/commands/git/cm.md)
- [.claude/commands/git/cp.md](.claude/commands/git/cp.md)
- [.claude/commands/git/pr.md](.claude/commands/git/pr.md)
- [.claude/commands/review.md](.claude/commands/review.md)
- [.claude/commands/security-scan.md](.claude/commands/security-scan.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/skill_improvement.md](.github/ISSUE_TEMPLATE/skill_improvement.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONVENTIONS.md](CONVENTIONS.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the contribution lifecycle, developer tooling, quality assurance commands, and authoring guidelines for the Claude Skills repository. It acts as the primary reference for developers and AI agents adding new capabilities or maintaining existing skill domains.

As a parent page, this guide outlines the core pillars of repository contribution and links to dedicated child pages for detailed deep dives:
- For contribution lifecycles, issue/PR templates, and branching rules, see [Development Workflow](#4.1).
- For repository slash commands (`/git:cm`, `/git:cp`, `/git:pr`, `/review`, `/security-scan`), see [Git Workflow and Commands](#4.2).
- For skill authoring tooling, validation scripts, and testing pipelines, see [Skill Authoring Toolchain](#4.3).
- For template structures and per-domain governance files, see [Templates and Domain CLAUDE.md Guides](#4.4).

---

## Contribution Lifecycle and Standards

All contributions to the repository—whether from human developers or automated agents—must strictly adhere to the contribution guidelines (`CONTRIBUTING.md`) and technical conventions (`CONVENTIONS.md`). All pull requests must target the `dev` branch rather than `main` [CONTRIBUTING.md:9-11]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Idea[""NewSkillIdea""]
        PRDesc[""PullRequestDescription""]
    end

    subgraph "CodeEntitySpace"
        ContribMD[""CONTRIBUTING.md""]
        ConvMD[""CONVENTIONS.md""]
        SkillDir[""domain/skill-name/SKILL.md""]
        CIWorkflow["".github/workflows/ci-quality-gate.yml""]
    end

    Idea --> ContribMD
    ContribMD --> ConvMD
    ConvMD --> SkillDir
    SkillDir --> CIWorkflow
    CIWorkflow --> PRDesc

    style Idea fill:none
    style PRDesc fill:none
    style ContribMD fill:none
    style ConvMD fill:none
    style SkillDir fill:none
    style CIWorkflow fill:none
```

Key engineering rules enforced across all contributions include:
- **Frontmatter restriction:** `SKILL.md` frontmatter must contain strictly `name` and `description` fields only [CONTRIBUTING.md:78-88]().
- **Line limits:** `SKILL.md` files must remain under 500 lines; detailed guides should be migrated to `references/` [CONTRIBUTING.md:89-94]().
- **Standard library Python:** All automation scripts inside `scripts/` must be pure Python using standard libraries only, supporting `--help` and `--json` outputs [CONTRIBUTING.md:95-124]().

For detailed rules on the review queue, PR checklists, and branch re-targeting, see [Development Workflow](#4.1).

Sources: [CONTRIBUTING.md:1-226](), [CONVENTIONS.md:1-202]()

---

## Repository Slash Commands and Automation

The repository supplies a suite of custom slash commands located in `.claude/commands/` that abstract git operations and local quality checks into streamlined actions [.claude/commands/README.md:1-5]().

```mermaid
graph LR
    subgraph "CommandInterface"
        ReviewCmd[""/review""]
        SecScanCmd[""/security-scan""]
        GitCpCmd[""/git:cp""]
    end

    subgraph "ValidationCodeEntities"
        YamlLint[""yamllint""]
        CheckJson[""check-jsonschema""]
        Gitleaks[""gitleaks detect""]
        Safety[""safety check""]
    end

    ReviewCmd --> YamlLint
    ReviewCmd --> CheckJson
    SecScanCmd --> Gitleaks
    SecScanCmd --> Safety
    GitCpCmd --> ReviewCmd

    style ReviewCmd fill:none
    style SecScanCmd fill:none
    style GitCpCmd fill:none
    style YamlLint fill:none
    style CheckJson fill:none
    style Gitleaks fill:none
    style Safety fill:none
```

Core automation commands include:
- `/review`: Executes local quality gates including YAML linting, JSON schema validation, Python compilation checks, and markdown link verification [.claude/commands/review.md:1-33]().
- `/security-scan`: Scans for hardcoded secrets via `gitleaks` and vulnerability audits via `safety` [.claude/commands/security-scan.md:1-22]().
- `/git:cm`, `/git:cp`, `/git:pr`: Manage staging, Conventional Commits, and pull request creation [.claude/commands/README.md:9-16]().

For a complete breakdown of command options, commit message formats, and emergency bypass workflows, see [Git Workflow and Commands](#4.2).

Sources: [.claude/commands/README.md:1-306](), [.claude/commands/review.md:1-33](), [.claude/commands/security-scan.md:1-22]()

---

## Skill Authoring Toolchain

Developing new skills is supported by validation tools and authoring standards. Every skill must fit cleanly into one of the designated domain directories [CONVENTIONS.md:9-38](). 

The authoring toolchain tests structure, validates script behavior, and enforces security policies locally before submission [CONTRIBUTING.md:141-152]().

For detailed instructions on description validation,progressive disclosure design, and the book-to-skill conversion pipeline, see [Skill Authoring Toolchain](#4.3).

Sources: [CONTRIBUTING.md:141-152](), [CONVENTIONS.md:9-38]()

---

## Templates and Domain CLAUDE.md Guides

To maintain architectural uniformity across thousands of files, the repository maintains standardized templates (`templates/`) and domain-specific instruction files (`CLAUDE.md`, `GEMINI.md`) that constrain agent behavior in each directory.

For information on using `templates/agent-template.md` and respecting per-domain constraints, see [Templates and Domain CLAUDE.md Guides](#4.4).

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-24](), [CONVENTIONS.md:1-202]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/skill_improvement.md](.github/ISSUE_TEMPLATE/skill_improvement.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONVENTIONS.md](CONVENTIONS.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [audit/newgen-2026-06/c-level-advisor.md](audit/newgen-2026-06/c-level-advisor.md)
- [audit/newgen-2026-06/engineering-team.md](audit/newgen-2026-06/engineering-team.md)
- [audit/newgen-2026-06/product-pm.md](audit/newgen-2026-06/product-pm.md)
- [audit/pr-stream-2026-08/00-MASTER.md](audit/pr-stream-2026-08/00-MASTER.md)
- [audit/pr-stream-2026-08/closures.md](audit/pr-stream-2026-08/closures.md)
- [audit/pr-stream-2026-08/fix-series-governance.md](audit/pr-stream-2026-08/fix-series-governance.md)
- [audit/pr-stream-2026-08/fix-series-small.md](audit/pr-stream-2026-08/fix-series-small.md)
- [audit/pr-stream-2026-08/maintainer-drafts.md](audit/pr-stream-2026-08/maintainer-drafts.md)
- [audit/pr-stream-2026-08/new-skills.md](audit/pr-stream-2026-08/new-skills.md)

</details>



## Purpose and Scope

This page defines the end-to-end contribution lifecycle for the `claude-skills` repository, covering ideation, local implementation, pull request submission, automated gate enforcement, and release procedures. It details the mandatory rules established in `CONTRIBUTING.md` and `CONVENTIONS.md`, branch targeting requirements, issue and pull request templates, and the audit/planning streams used to sequence repository work.

Sources: [CONTRIBUTING.md:1-6](), [CONVENTIONS.md:1-5]()

---

## 1. Contribution Lifecycle & Branch Strategy

All contributions must follow a strict lifecycle from feature branch creation to integration into the protected development branch. **All pull requests must target the `dev` branch**; PRs targeting `main` are automatically closed.

```mermaid
graph TD
    Start["Developer Ideation / Issue"] --> Branch["git checkout -b feature/my-skill upstream/dev"]
    Branch --> Edit["Implement Skill / Fix in Domain Directory"]
    Edit --> LocalVal["Run Local Validators & Linters"]
    LocalVal --> Commit["/git:cm or /git:cp (Conventional Commits)"]
    Commit --> Push["git push origin feature/my-skill"]
    Push --> CI["ci-quality-gate.yml (Remote CI)"]
    CI --> PR["/git:pr (Target: dev)"]
    PR --> Review["Claude Code Review & Human Approval"]
    Review --> Merge["Merge to dev"]
    Merge --> Release["Maintainer Release to main"]
```
*Figure 1: Contribution Lifecycle mapped to execution commands and validation scripts.*

Sources: [CONTRIBUTING.md:9-20](), [CONTRIBUTING.md:175-184]()

---

## 2. Contribution Rules: CONTRIBUTING and CONVENTIONS

Every contribution—whether authored by a human or an AI agent—must adhere strictly to the rules defined in `CONTRIBUTING.md` and `CONVENTIONS.md`. Violations result in automated PR closure.

### SKILL.md Frontmatter & Structure Rules
- **Frontmatter Fields**: YAML frontmatter inside `SKILL.md` must contain **only** `name` and `description`. Fields like `license`, `metadata`, `triggers`, `version`, `author`, or `category` are strictly forbidden [CONTRIBUTING.md:78-87](), [CONVENTIONS.md:45-56]().
- **Line Budget**: `SKILL.md` must remain under 500 lines. Detailed instructions, edge cases, and extended guides must be offloaded to `references/` files [CONTRIBUTING.md:89-94](), [CONVENTIONS.md:60-62]().
- **Required Sections**: Every skill must include an H1 title, an Overview, Core Content (workflows/patterns), Anti-Patterns, and Cross-References [CONTRIBUTING.md:92-93](), [CONVENTIONS.md:69-78]().

### plugin.json and Sidecar Policy
- Standalone plugin manifests (`.claude-plugin/plugin.json`) must adhere to the exact schema specified in conventions [CONVENTIONS.md:88-104]().
- Per PR #966 enforcement, `source` and `attribution` extension keys are forbidden inside `plugin.json` (as they cause install failures in Claude Code) and must be placed in a sibling `.claude-plugin/authoring-notes.json` sidecar file [audit/pr-stream-2026-08/fix-series-small.md:14-23]().
- The `author` field must be structured as an object (`name`, `url`), never a raw string [CONVENTIONS.md:106-107]().

### Python Script Discipline
- **Standard Library Only**: All scripts in `scripts/` must use Python's standard library exclusively (e.g., `argparse`, `json`, `os`, `re`, `sys`). No external `pip` dependencies are allowed [CONTRIBUTING.md:58](), [CONVENTIONS.md:116-120]().
- **CLI & Machine Interfaces**: Scripts must support `--help` and a `--json` flag for machine-readable output [CONTRIBUTING.md:124](), [CONVENTIONS.md:121-122]().
- **Exit Codes**: Scripts must return deterministic exit codes: `0` for success, `1` for warnings, and `2` for critical errors [CONTRIBUTING.md:124](), [CONVENTIONS.md:123]().
- **Determinism**: Scripts must not execute network requests, LLM calls, or use non-deterministic modules (`random`, unpinned timestamps) [CONTRIBUTING.md:57](), [CONVENTIONS.md:124-125]().

Sources: [CONTRIBUTING.md:52-124](), [CONVENTIONS.md:43-127](), [audit/pr-stream-2026-08/fix-series-small.md:14-23]()

---

## 3. Issue and Pull Request Templates

The repository utilizes standardized templates to enforce metadata completeness and maintain issue hygiene.

### Pull Request Workflow & Template (`.github/PULL_REQUEST_TEMPLATE.md`)
PRs must explicitly state their intent, target the `dev` branch, and confirm local test execution.

```markdown
## Summary
- What: [What does this add/change/fix?]
- Why: [Why is this valuable?]

## Checklist
- [ ] **Target branch is `dev`** (not `main` — PRs to main will be auto-closed)
- [ ] Skill has `SKILL.md` with valid YAML frontmatter (`name`, `description`)
- [ ] Scripts (if any) run with `--help` without errors
- [ ] No hardcoded API keys, tokens, or secrets
- [ ] No vendor-locked dependencies without open-source fallback
- [ ] Follows existing directory structure (`domain/skill-name/SKILL.md`)

## Type of Change
- [ ] New skill
- [ ] Improvement to existing skill
- [ ] Bug fix
- [ ] Documentation
- [ ] Infrastructure / CI

## Testing
- [How did you verify this works?]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-24]()

---

## 4. Audit Streams, Planning, and Quality Gates

Work is sequenced and verified through formal audit streams (e.g., open-PR stream audits, new-generation domain audits) and automated gate scripts executed during CI and local checks.

### Automated Validation Toolchain & Gates

```mermaid
graph TB
    Sub["Developer Local Submit"] --> Val1["scripts/check_frontmatter.py<br/>(Gate G10: YAML frontmatter parsing)"]
    Val1 --> Val2["scripts/check_plugin_json.py<br/>(Manifest schema & sidecars)"]
    Val2 --> Val3["engineering/skill-tester/scripts/skill_validator.py<br/>(Structural & section checks)"]
    Val3 --> Val4["engineering/skill-security-auditor/scripts/skill_security_auditor.py<br/>(Security strict scan)"]
    Val4 --> CI["ci-quality-gate.yml<br/>(GitHub Actions Workflow)"]
```
*Figure 2: Validation Pipeline associating validation checks with code entity scripts.*

- **Gate G10 (`scripts/check_frontmatter.py`)**: Parses every `SKILL.md` file in the repository to catch unquoted colons or missing frontmatter blocks [audit/pr-stream-2026-08/fix-series-governance.md:17-25]().
- **Plugin JSON Validator (`scripts/check_plugin_json.py`)**: Validates `plugin.json` schemas across all 90+ plugins, ensuring strict field compliance and sidecar presence [audit/pr-stream-2026-08/fix-series-small.md:16-23]().
- **Skill Tester (`engineering/skill-tester/scripts/skill_validator.py`)**: Validates skill directory layouts, required headings, and frontmatter constraints [CONTRIBUTING.md:143-146](), [audit/pr-stream-2026-08/fix-series-governance.md:51-57]().
- **Security Auditor (`engineering/skill-security-auditor/scripts/skill_security_auditor.py`)**: Scans scripts and skill content for hardcoded secrets, dangerous subprocess patterns, and prompt exfiltration vectors [CONTRIBUTING.md:150-152](), [audit/pr-stream-2026-08/new-skills.md:14-15]().

Sources: [CONTRIBUTING.md:141-152](), [audit/pr-stream-2026-08/fix-series-governance.md:17-60](), [audit/pr-stream-2026-08/fix-series-small.md:14-23]()

---

## 5. Local Verification & Maintenance

Before submitting changes via `/git:cp` or opening a pull request, contributors must execute local validation scripts to ensure compliance:

```bash
# 1. Validate frontmatter across all skills
python3 scripts/check_frontmatter.py --all

# 2. Validate plugin manifests
python3 scripts/check_plugin_json.py --all

# 3. Run structural skill validation
python3 engineering/skill-tester/scripts/skill_validator.py <domain>/<skill-name>

# 4. Run security audit
python3 engineering/skill-security-auditor/scripts/skill_security_auditor.py <domain>/<skill-name> --strict
```

Maintainers handle downstream counter recalculations (`scripts/derive_counters.py`), marketplace synchronizations, and documentation builds post-merge. Contributors do not need to modify root index files or sync trees manually [CONTRIBUTING.md:205-216]().

Sources: [CONTRIBUTING.md:141-216](), [audit/pr-stream-2026-08/00-MASTER.md:17-21]()

---

# Page: Git Workflow and Commands

# Git Workflow and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/README.md](.claude/commands/README.md)
- [.claude/commands/git/clean.md](.claude/commands/git/clean.md)
- [.claude/commands/git/cm.md](.claude/commands/git/cm.md)
- [.claude/commands/git/cp.md](.claude/commands/git/cp.md)
- [.claude/commands/git/pr.md](.claude/commands/git/pr.md)
- [.claude/commands/plugin-audit.md](.claude/commands/plugin-audit.md)
- [.claude/commands/review.md](.claude/commands/review.md)
- [.claude/commands/security-scan.md](.claude/commands/security-scan.md)
- [.claude/commands/seo-auditor.md](.claude/commands/seo-auditor.md)
- [.gemini/skills/a11y-audit/SKILL.md](.gemini/skills/a11y-audit/SKILL.md)
- [.gemini/skills/cmd-a11y-audit/SKILL.md](.gemini/skills/cmd-a11y-audit/SKILL.md)
- [business-growth/CLAUDE.md](business-growth/CLAUDE.md)
- [commands/plugin-audit.md](commands/plugin-audit.md)
- [commands/seo-auditor.md](commands/seo-auditor.md)
- [docs/commands/a11y-audit.md](docs/commands/a11y-audit.md)
- [docs/commands/code-to-prd.md](docs/commands/code-to-prd.md)
- [docs/skills/product-team/index.md](docs/skills/product-team/index.md)
- [docs/skills/product-team/product-team.md](docs/skills/product-team/product-team.md)
- [engineering-team/CLAUDE.md](engineering-team/CLAUDE.md)
- [finance/CLAUDE.md](finance/CLAUDE.md)
- [product-team/CLAUDE.md](product-team/CLAUDE.md)
- [project-management/CLAUDE.md](project-management/CLAUDE.md)
- [ra-qm-team/CLAUDE.md](ra-qm-team/CLAUDE.md)

</details>



## Purpose and Scope

This page documents the git workflow system for the `claude-skills` repository, including repository slash commands (`/git:cm`, `/git:cp`, `/git:pr`, `/git:clean`, `/review`, `/security-scan`, `/plugin-audit`), branch strategy, commit conventions, and quality gates. The workflow enforces Conventional Commits format, runs multi-layer security validation, and integrates with GitHub automation for PR reviews and issue management.

For information about CI/CD workflows and automation infrastructure, see [Quality Gates and Testing](#5.3). For the broader development lifecycle including sprint planning, see [Development Workflow](#4.1).

Sources: [.github/AUTOMATION_SETUP.md:1-15](), [.claude/commands/README.md:1-24]()

## Command System Overview

The repository provides slash commands that orchestrate git operations and quality enforcement:

| Command | Purpose | Stage | Commit | Push | Quality Check | PR Creation |
|---------|---------|-------|--------|------|---------------|-------------|
| `/git:cm` | Commit locally | ✅ | ✅ | ❌ | ❌ | ❌ |
| `/git:cp` | Commit and push | ✅ | ✅ | ✅ | ✅ | ❌ |
| `/git:pr` | Create pull request | ❌ | ❌ | ❌ | Verify | ✅ |
| `/git:clean` | Delete merged branches | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/review` | Run quality checks | ❌ | ❌ | ❌ | ✅ | ❌ |
| `/security-scan` | Security validation | ❌ | ❌ | ❌ | ✅ | ❌ |
| `/plugin-audit` | Audit plugin manifests | ❌ | ❌ | ❌ | ✅ | ❌ |

Sources: [.claude/commands/README.md:9-25](), [.claude/commands/git/clean.md:1-10]()

### Command Execution Flow

```mermaid
graph TB
    subgraph "Local Commands"
        CM["/git:cm<br/>.claude/commands/git/cm.md"]
        CP["/git:cp<br/>.claude/commands/git/cp.md"]
        PR["/git:pr<br/>.claude/commands/git/pr.md"]
        CLEAN["/git:clean<br/>.claude/commands/git/clean.md"]
        REVIEW["/review<br/>.claude/commands/review.md"]
        SECSCAN["/security-scan<br/>.claude/commands/security-scan.md"]
        PLUGAUDIT["/plugin-audit<br/>.claude/commands/plugin-audit.md"]
    end
    
    subgraph "Git Operations"
        STATUS["git status --short"]
        DIFF["git diff -- path/to/file"]
        ADD["git add path/to/file"]
        COMMIT["git commit"]
        PUSH["git push origin $(branch)"]
        DELBRANCH["git branch -d / push origin --delete"]
    end
    
    subgraph "Quality & Audit Tools"
        YAMLLINT["yamllint"]
        JSONSCHEMA["check-jsonschema"]
        COMPILEALL["python -m compileall"]
        MDCHECK["markdown-link-check"]
        GITLEAKS["gitleaks detect"]
        SAFETY["safety check"]
        PLUGINCHECK["check_plugin_json.py"]
    end
    
    subgraph "Remote Triggers"
        CIGATE["gh workflow run<br/>ci-quality-gate.yml"]
        GHPR["gh pr create"]
    end
    
    CM --> STATUS
    CM --> DIFF
    CM --> ADD
    CM --> COMMIT
    
    CP --> REVIEW
    REVIEW --> YAMLLINT
    REVIEW --> JSONSCHEMA
    REVIEW --> COMPILEALL
    REVIEW --> MDCHECK
    REVIEW --> SAFETY
    
    CP --> ADD
    CP --> COMMIT
    CP --> PUSH
    CP --> CIGATE
    
    SECSCAN --> GITLEAKS
    SECSCAN --> SAFETY
    
    PR --> GHPR
    PR --> CIGATE
    
    CLEAN --> DELBRANCH
    PLUGAUDIT --> PLUGINCHECK
```

Sources: [.claude/commands/git/cm.md:1-14](), [.claude/commands/git/cp.md:1-14](), [.claude/commands/git/clean.md:1-40](), [.claude/commands/review.md:1-33](), [.claude/commands/security-scan.md:1-22]()

## Branch Strategy

The repository uses a three-tier branch model to isolate development and ensure production stability:

```mermaid
graph LR
    FEATURE["feature/*<br/>or<br/>fix/*<br/>or<br/>docs/*"]
    DEV["dev<br/>(integration)"]
    MAIN["main<br/>(production)"]
    
    FEATURE -->|"Pull Request"| DEV
    DEV -->|"Pull Request<br/>+ Review"| MAIN
    
    FEATURE -.->|"Direct PR<br/>(small changes)"| MAIN
```

**Branch Naming Conventions:**
- `feature/description` — New functionality
- `fix/issue-number` — Bug fixes
- `docs/area` — Documentation updates
- `refactor/component` — Code restructuring
- `test/scope` — Test additions

Sources: [.github/AUTOMATION_SETUP.md:132-143](), [.claude/commands/git/clean.md:1-15]()

## Conventional Commits Format

All commits follow the Conventional Commits specification with repository-specific extensions.

### Commit Message Structure

```
<type>(<scope>): <subject>

## Context
- Why this change was needed
- What problem it solves

## Testing
- [ ] All Python scripts tested
- [ ] Skills validated with Claude
- [ ] /review passed
- [ ] /security-scan passed

## Reviewers
- [ ] @username
```

Sources: [.github/commit-template.txt:1-14](), [.claude/commands/README.md:171-203]()

### Commit Types

| Type | Purpose | Example |
|------|---------|---------|
| `feat` | New feature | `feat(marketing-skill): add LinkedIn content framework` |
| `fix` | Bug fix | `fix(product-team): correct RICE prioritization calculation` |
| `docs` | Documentation | `docs(README): update skill installation instructions` |
| `style` | Formatting | `style(agents): apply consistent YAML formatting` |
| `refactor` | Code restructure | `refactor(tools): consolidate CLI argument parsing` |
| `perf` | Performance | `perf(scripts): optimize brand voice analyzer` |
| `test` | Test additions | `test(marketing): add unit tests for SEO optimizer` |
| `build` | Build system | `build(npm): update package dependencies` |
| `ci` | CI/CD changes | `ci(workflows): add auto-close issues on PR merge` |
| `chore` | Maintenance | `chore(deps): update safety to 3.2.4` |
| `revert` | Revert commit | `revert: feat(marketing-skill): remove broken feature` |

Sources: [.claude/commands/git/cm.md:8](), [.claude/commands/README.md:192]()

### Scope Conventions

Scopes correspond to top-level directories and subsystems:
- `marketing-skill` — Marketing domain skills
- `product-team` — Product management skills
- `c-level-advisor` — Executive advisory skills
- `engineering-team` — Engineering skills
- `ra-qm-team` — Regulatory affairs/QM skills
- `agents` — Agent orchestration layer
- `workflows` — GitHub workflows
- `docs` — Documentation
- `ci` — CI/CD infrastructure

Sources: [.claude/commands/README.md:194-196]()

## Quality Gates

The quality system implements defense-in-depth with local and remote validation layers.

### Local Quality Gates

#### `/review` Command

Executes validation tools before allowing commits:

```mermaid
graph TB
    REVIEW["/review command"]
    
    subgraph "Tool Installation"
        PIP["pip install yamllint==1.35.1<br/>check-jsonschema==0.28.4<br/>safety==3.2.4"]
        NPM["npm install -g<br/>markdown-link-check@3.12.2"]
    end
    
    subgraph "Validation Steps"
        YAML["yamllint .github/workflows<br/>line-length: max 160"]
        SCHEMA["check-jsonschema<br/>--schema github-workflow<br/>.github/workflows/*.yml"]
        PYTHON["python -m compileall<br/>marketing-skill product-team<br/>c-level-advisor engineering-team<br/>ra-qm-team"]
        MARKDOWN["markdown-link-check<br/>README.md"]
        DEPS["safety check --full-report<br/>requirements*.txt"]
    end
    
    REVIEW --> PIP
    REVIEW --> NPM
    REVIEW --> YAML
    REVIEW --> SCHEMA
    REVIEW --> PYTHON
    REVIEW --> MARKDOWN
    REVIEW --> DEPS
```

Sources: [.claude/commands/review.md:8-33]()

#### `/security-scan` and `/plugin-audit` Commands

Mandatory security validation and plugin integrity checks:

```mermaid
graph TB
    SECSCAN["/security-scan command"]
    PLUGAUDIT["/plugin-audit command"]
    
    subgraph "Security Checks"
        GITLEAKS["gitleaks detect<br/>--verbose --redact"]
        VULN["safety check --full-report<br/>--file requirements*.txt"]
    end
    
    subgraph "Plugin Verification"
        PLUGINJSON["python3 scripts/check_plugin_json.py"]
    end
    
    SECSCAN --> GITLEAKS
    SECSCAN --> VULN
    PLUGAUDIT --> PLUGINJSON
```

Sources: [.claude/commands/security-scan.md:5-22](), [.claude/commands/plugin-audit.md:1-15]()

### Remote Quality Gates

Remote validation occurs after push via GitHub Actions:

| Workflow | Trigger | Checks | Timeout |
|----------|---------|--------|---------|
| `ci-quality-gate.yml` | Push, PR | YAML lint, schema validation, Python syntax | 25 min |
| `claude-code-review.yml` | PR open/update | AI-powered code review, best practices | N/A |

**Branch Protection:**
The `main` branch enforces required status checks (`claude-review`), conversation resolution, and blocks force pushes.

Sources: [.github/branch-protection-config.json:1-17](), [.github/AUTOMATION_SETUP.md:156-161]()

## Complete Development Workflow

### Standard Feature Development Lifecycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Local as Local Machine
    participant Review as /review
    participant SecScan as /security-scan
    participant CP as /git:cp
    participant Remote as GitHub Remote
    participant CI as ci-quality-gate.yml
    participant PR as Pull Request
    participant Main as main branch
    
    Note over Dev,Main: Phase 1: Local Development
    Dev->>Local: Create/modify skill files
    Dev->>Review: /review
    Review-->>Dev: ✅ Pass or ❌ Fix
    Dev->>SecScan: /security-scan
    SecScan-->>Dev: ✅ Clean or ❌ Resolve
    
    Note over Dev,Main: Phase 2: Commit and Push
    Dev->>CP: /git:cp
    CP->>Review: Re-run /review
    CP->>Remote: Push branch & trigger CI
    CI-->>Remote: ✅ Pass or ❌ Fail
    
    Note over Dev,Main: Phase 3: Pull Request & Merge
    Dev->>PR: /git:pr
    PR->>Main: Merge PR (Auto-close issues)
```

Sources: [.claude/commands/README.md:129-156](), [.claude/commands/git/cp.md:1-14](), [.claude/commands/git/pr.md:1-25]()

## Emergency Procedures

### WORKFLOW_KILLSWITCH

Emergency control to disable all GitHub workflows immediately.

```bash
echo "STATUS: DISABLED" > .github/WORKFLOW_KILLSWITCH
git add .github/WORKFLOW_KILLSWITCH
git commit -m "emergency: Disable workflows"
git push origin main --no-verify
```

To re-enable:
```bash
echo "STATUS: ENABLED" > .github/WORKFLOW_KILLSWITCH
git commit -am "chore: Re-enable workflows"
git push
```

Sources: [.github/WORKFLOW_KILLSWITCH:1](), [.github/AUTOMATION_SETUP.md:166-186]()

## Best Practices

- ✅ Run `/review` to catch issues pre-commit.
- ✅ Run `/security-scan` for new dependencies or sensitive changes.
- ✅ Use `/git:clean` to prune merged local and remote branches [.claude/commands/git/clean.md:1-50]().
- ✅ Link related issues in pull requests using `Fixes #N` syntax [.github/AUTOMATION_SETUP.md:191-204]().

Sources: [.claude/commands/README.md:324-343]()

---

# Page: Skill Authoring Toolchain

# Skill Authoring Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/book-to-skill/.claude-plugin/authoring-notes.json](engineering/book-to-skill/.claude-plugin/authoring-notes.json)
- [engineering/book-to-skill/skills/book-to-skill/references/conversion_workflow.md](engineering/book-to-skill/skills/book-to-skill/references/conversion_workflow.md)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/config.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/config.py)
- [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/calibre.py](engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/parsers/calibre.py)
- [engineering/skill-doctor/.claude-plugin/authoring-notes.json](engineering/skill-doctor/.claude-plugin/authoring-notes.json)
- [engineering/skill-doctor/.claude-plugin/plugin.json](engineering/skill-doctor/.claude-plugin/plugin.json)
- [engineering/skill-doctor/LICENSE](engineering/skill-doctor/LICENSE)
- [engineering/skill-doctor/README.md](engineering/skill-doctor/README.md)
- [engineering/skill-doctor/agents/cs-skill-doctor.md](engineering/skill-doctor/agents/cs-skill-doctor.md)
- [engineering/skill-doctor/commands/cs-skill-doctor.md](engineering/skill-doctor/commands/cs-skill-doctor.md)
- [engineering/skill-doctor/skills/skill-doctor/SKILL.md](engineering/skill-doctor/skills/skill-doctor/SKILL.md)
- [engineering/skill-doctor/skills/skill-doctor/assets/report.example.json](engineering/skill-doctor/skills/skill-doctor/assets/report.example.json)
- [engineering/skill-doctor/skills/skill-doctor/scripts/collect_sessions.py](engineering/skill-doctor/skills/skill-doctor/scripts/collect_sessions.py)
- [engineering/skill-doctor/skills/skill-doctor/scripts/score_aggregator.py](engineering/skill-doctor/skills/skill-doctor/scripts/score_aggregator.py)
- [engineering/spinning-up-deep-rl/.claude-plugin/authoring-notes.json](engineering/spinning-up-deep-rl/.claude-plugin/authoring-notes.json)
- [engineering/spinning-up-deep-rl/.claude-plugin/plugin.json](engineering/spinning-up-deep-rl/.claude-plugin/plugin.json)
- [engineering/spinning-up-deep-rl/LICENSE](engineering/spinning-up-deep-rl/LICENSE)
- [engineering/spinning-up-deep-rl/README.md](engineering/spinning-up-deep-rl/README.md)
- [engineering/write-a-skill/.claude-plugin/plugin.json](engineering/write-a-skill/.claude-plugin/plugin.json)
- [engineering/write-a-skill/README.md](engineering/write-a-skill/README.md)
- [engineering/write-a-skill/agents/cs-skill-author.md](engineering/write-a-skill/agents/cs-skill-author.md)
- [engineering/write-a-skill/commands/cs-write-a-skill.md](engineering/write-a-skill/commands/cs-write-a-skill.md)
- [engineering/write-a-skill/skills/write-a-skill/SKILL.md](engineering/write-a-skill/skills/write-a-skill/SKILL.md)
- [engineering/write-a-skill/skills/write-a-skill/references/companion_tooling.md](engineering/write-a-skill/skills/write-a-skill/references/companion_tooling.md)
- [engineering/write-a-skill/skills/write-a-skill/references/description_design_patterns.md](engineering/write-a-skill/skills/write-a-skill/references/description_design_patterns.md)
- [engineering/write-a-skill/skills/write-a-skill/references/progressive_disclosure_principles.md](engineering/write-a-skill/skills/write-a-skill/references/progressive_disclosure_principles.md)
- [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md](engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md)
- [engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py](engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py)
- [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py](engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py)

</details>



## Purpose and Scope

The **Skill Authoring Toolchain** provides the programmatic tooling, validation engines, and conversion workflows required to author, audit, test, and upgrade agent skills across the repository. Rather than relying on unstructured human judgment, the toolchain enforces strict determinism via standard library Python scripts, cryptographic permission hardening (`chmod 0700`/`0600`), and automated quality gates. 

This page details the implementation and data flow of the primary authoring subsystems:
- **`write-a-skill`**: Frontmatter description validation [engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py:1-21]() and Matt Pocock's 6-item checklist runner [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:1-22]() enforcing progressive disclosure.
- **`skill-doctor`**: Local session harvesting [engineering/skill-doctor/skills/skill-doctor/scripts/collect_sessions.py:1-28]() with secret redaction [engineering/skill-doctor/skills/skill-doctor/scripts/collect_sessions.py:55-88]() and deterministic score aggregation [engineering/skill-doctor/skills/skill-doctor/scripts/score_aggregator.py:1-31]().
- **`book-to-skill`**: Layout-aware document extraction, token budget estimation, and multi-format conversion pipelines [engineering/book-to-skill/skills/book-to-skill/references/conversion_workflow.md:1-79]().
- **`SKILL_PIPELINE.md`**: Standardized authoring conventions, gate sequencing, and attribution discipline.

Sources: [engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py:1-21](), [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:1-22](), [engineering/skill-doctor/skills/skill-doctor/scripts/collect_sessions.py:1-28](), [engineering/skill-doctor/skills/skill-doctor/scripts/score_aggregator.py:1-31](), [engineering/book-to-skill/skills/book-to-skill/references/conversion_workflow.md:1-79]()

---

## 1. `write-a-skill` Authoring Engine & Validators

The `write-a-skill` domain standardizes how skill metadata and structure are validated before entering the repository [engineering/write-a-skill/agents/cs-skill-author.md:20-35](). It replaces subjective reviewer opinions with automated static analysis scripts.

### Description Validator (`skill_description_validator.py`)

The description validator extracts YAML frontmatter from `SKILL.md` files [engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py:73-100]() and evaluates descriptions against five mandatory rules:
1. **Presence**: `check_present()` verifies the description field is non-empty [engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py:103-108]().
2. **Length Limit**: `check_length()` enforces a maximum of 1024 characters [engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py:111-117]().
3. **Third-Person Voice**: `check_third_person()` scans for first-person (`i`, `me`, `my`, `we`) or second-person (`you`, `your`) pronouns [engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py:120-129]().
4. **Explicit Trigger Phrase**: `check_trigger()` matches against precompiled `TRIGGER_PATTERNS` (e.g., `use when`, `use for`, `invoke when`) to ensure agents know when to activate the skill [engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py:56-70,132-144]().
5. **Action Verb**: `check_first_sentence_has_verb()` verifies that the first sentence contains an action verb from `ACTION_VERB_VOCABULARY` [engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py:147-172]().

### Review Checklist Runner (`skill_review_checklist_runner.py`)

The checklist runner combines description checking with structure validation to execute Matt Pocock's 6-item review checklist programmatically [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:1-13]():
- **Rule 1**: Description includes triggers (`check_description_has_trigger`) [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:94-102]().
- **Rule 2**: `SKILL.md` length is under 100 lines (`check_skill_md_length`) [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:105-112]().
- **Rule 3**: No time-sensitive info (`check_no_time_sensitive`) [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:115-127]().
- **Rule 4**: Consistent terminology (`check_consistent_terminology`) [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:130-147]().
- **Rule 5**: Concrete examples included (`check_concrete_examples` — checks for code blocks) [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:150-157]().
- **Rule 6**: References are one level deep (`check_references_one_level_deep` — prevents deep nesting) [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:160-179]().

### Progressive Disclosure Architecture

To prevent context window bloating, skills adhere to a strict progressive disclosure hierarchy [engineering/write-a-skill/skills/write-a-skill/references/progressive_disclosure_principles.md:1-60]():
- **Metadata Layer**: YAML frontmatter and triggers in `SKILL.md` (always visible in agent system prompts).
- **Core Instruction Layer**: `SKILL.md` body kept strictly under 100 lines [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:105-112]().
- **Reference Layer**: Detailed frameworks, checklists, and deep dives stored in `references/` (loaded on demand via file read).
- **Tooling Layer**: Executable automation scripts in `scripts/` (stdlib-only Python) [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:39-46]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        AGENT["Agent System Prompt"] --> |"Reads Metadata & Triggers"| FRONT["SKILL.md Frontmatter & Core (<100 lines)"]
    end
    
    subgraph "Code Entity Space"
        FRONT --> |"Pointers"| REF["references/*.md<br/>(Detailed Frameworks)"]
        FRONT --> |"Execution"| SCRIPTS["scripts/*.py<br/>(Deterministic Tools)"]
    end

    Sources: [engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py:1-21](), [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:1-22](), [engineering/write-a-skill/skills/write-a-skill/references/progressive_disclosure_principles.md:1-60]()
```

Sources: [engineering/write-a-skill/skills/write-a-skill/scripts/skill_description_validator.py:1-172](), [engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py:94-179](), [engineering/write-a-skill/skills/write-a-skill/references/progressive_disclosure_principles.md:1-60]()

---

## 2. `skill-doctor` Session Mining & Scoring Gate

The `skill-doctor` subsystem benchmarks agent setups against real historical sessions [engineering/skill-doctor/README.md:1-12](). It operates via a rigid five-step pipeline [engineering/skill-doctor/README.md:18-27](): Collect (`collect_sessions.py`) -> Score -> Draft -> Aggregate (`score_aggregator.py`) -> Render (`render_report.py`).

### Collector Implementation (`collect_sessions.py`)

`collect_sessions.py` scans local Claude Code project history and Codex rollout JSONL files, detects skill usage, and redacts sensitive data [engineering/skill-doctor/skills/skill-doctor/scripts/collect_sessions.py:1-13]().
- **Secret Redaction**: Every transcript line passes through `redact_secrets()` before touching disk [engineering/skill-doctor/skills/skill-doctor/scripts/collect_sessions.py:71-88](). It applies 12 ordered `REDACTION_PATTERNS` covering private keys, AWS keys, GitHub/Anthropic/OpenAI tokens, JWTs, and connection strings [engineering/skill-doctor/skills/skill-doctor/scripts/collect_sessions.py:55-68]().
- **Permissions**: Output directories are created with `0700` permissions and files with `0600` permissions [engineering/skill-doctor/README.md:47-49]().

### Aggregator Gate (`score_aggregator.py`)

To eliminate scoring theater (where scoring agents artificially inflate grades or fabricate data), `score_aggregator.py` owns all aggregation arithmetic [engineering/skill-doctor/skills/skill-doctor/scripts/score_aggregator.py:1-31](). 
- **Mapping**: It converts rubric label tables (`EFFICIENCY_LABELS`, `CODE_QUALITY_LABELS`) into deterministic numeric scores [engineering/skill-doctor/skills/skill-doctor/scripts/score_aggregator.py:42-52]().
- **Validation Rules**:
  - Every sampled session must be scored; unsampled session scores trigger validation failure [engineering/skill-doctor/skills/skill-doctor/scripts/score_aggregator.py:6-9,129-131]().
  - Reasons must contain at least 20 characters of substantive text (`MIN_REASON_CHARS`) [engineering/skill-doctor/skills/skill-doctor/scripts/score_aggregator.py:54,147-151]().
  - Suggestions must cite verified sampled session IDs [engineering/skill-doctor/skills/skill-doctor/scripts/score_aggregator.py:12-15]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        TRANS["Raw LLM Session Transcripts"] --> COLLECT["collect_sessions.py<br/>(Secret Redaction & Inventory)"]
        COLLECT --> AGENT_SCORE["Scoring Agent<br/>(Outputs Labels & Reasons)"]
    end
    
    subgraph "Code Entity Space"
        AGENT_SCORE --> AGGREGATOR["score_aggregator.py<br/>(Deterministic Gate & Weights)"]
        AGGREGATOR --> VALIDATE{"Pass All Anti-Theater Checks?"}
        VALIDATE -->|Fail| EXIT4["Exit Code 4:<br/>Reject & Halt Write"]
        VALIDATE -->|Pass| RENDER["render_report.py<br/>(report.html / report.json)"]
    end

    Sources: [engineering/skill-doctor/README.md:18-27](), [engineering/skill-doctor/skills/skill-doctor/scripts/collect_sessions.py:55-88](), [engineering/skill-doctor/skills/skill-doctor/scripts/score_aggregator.py:1-31]()
```

Sources: [engineering/skill-doctor/README.md:1-124](), [engineering/skill-doctor/skills/skill-doctor/scripts/collect_sessions.py:1-119](), [engineering/skill-doctor/skills/skill-doctor/scripts/score_aggregator.py:1-81]()

---

## 3. `book-to-skill` Conversion Pipeline

The `book-to-skill` package automates the transformation of technical books and long documents into modular agent skill packages [engineering/book-to-skill/skills/book-to-skill/references/conversion_workflow.md:1-11]().

### Conversion Workflow (Steps 0 through 11)

The full conversion pipeline executes a structured sequence defined in [engineering/book-to-skill/skills/book-to-skill/references/conversion_workflow.md:1-178]():
- **Step 0 & 1 (Scope & Validation)**: Validates input extensions (`.pdf`, `.epub`, `.docx`, `.txt`, `.md`, `.mobi`, `.azw`, `.azw3`) [engineering/book-to-skill/skills/book-to-skill/references/conversion_workflow.md:15-34]().
- **Step 1.5 & 2 (Content Type & Extraction)**: Determines content type (`technical` vs `text`). Technical mode utilizes Docling for layout-aware extraction; mobi/azw formats invoke Calibre's `ebook-convert` [engineering/book-to-skill/skills/book-to-skill/references/conversion_workflow.md:38-79]() via `extract_with_ebook_convert()` [engineering/book-to-skill/skills/book-to-skill/parsers/calibre.py:11-37](). Artifacts are written to a private temporary working directory (`WORKDIR_MODE = 0o700`, `ARTIFACT_MODE = 0o600`) [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/config.py:19-32]().
- **Step 2.5 (Cost & Budget Estimation)**: Estimates token consumption and enforces chapter token ceilings (`CHAPTER_TOKEN_CEILING = 3_500`, `SKILL_FILE_BUDGETS`) [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/config.py:35-46]().
- **Steps 3–11**: Analyzes document structure, prompts for conversion depth (`reference` vs `study`), names the skill (`{author-lastname}-{core-concept}`), generates per-chapter markdown files, glossaries, patterns, cheatsheets, and compiles the master `SKILL.md`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        INPUT["Source Document<br/>(PDF, EPUB, MOBI, Markdown)"] --> STEP1["Step 1.5: Content Type<br/>(Technical vs Text)"]
    end
    
    subgraph "Code Entity Space"
        STEP1 --> EXTRACT["extract_document.py<br/>(Calibre / Docling Extractors)"]
        EXTRACT --> SECURE["config.py make_private_tempdir()<br/>(0700 Workdir / 0600 Artifacts)"]
        SECURE --> ESTIMATE["token_budget_estimator.py<br/>(Token Ceilings & Budgets)"]
        ESTIMATE --> COMPILE["Chapter Generation & SKILL.md Compilation"]
    end

    Sources: [engineering/book-to-skill/skills/book-to-skill/references/conversion_workflow.md:1-79](), [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/config.py:19-46](), [engineering/book-to-skill/skills/book-to-skill/parsers/calibre.py:11-37]()
```

Sources: [engineering/book-to-skill/skills/book-to-skill/references/conversion_workflow.md:1-178](), [engineering/book-to-skill/skills/book-to-skill/scripts/book_to_skill/config.py:1-76](), [engineering/book-to-skill/skills/book-to-skill/parsers/calibre.py:1-38]()

---

## 4. Skill Tester & Quality Gates (`SKILL_PIPELINE.md`)

The authoring toolchain enforces strict CI and pre-commit validation gates for any new or modified skill [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:1-17]().

### Gate Sequencing and Execution

Quality gates execute in a deterministic sequence to prevent regressions [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:63-76]():
1. **Description Validator** (`skill_description_validator.py`) — catches missing triggers and pronoun violations [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:68]().
2. **Structure Validator** (`skill_structure_validator.py`) — validates folder layout and line counts [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:69]().
3. **Review Checklist Runner** (`skill_review_checklist_runner.py`) — executes Matt Pocock's 6-item check [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:70]().
4. **Karpathy Complexity & Assumption Checkers** — enforce stdlib-only policy and determinism for scripts [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:39-48,71-72]().
5. **Link Integrity & Citation Density Scans** — guarantee provenance and reference resolution [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:35-38,50-52]().

### Binding vs. Advisory Cohorts

To manage legacy migration without breaking active pull requests, skills are split into two cohorts [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:115-127]():
- **New Skills (Post-v2.6.0)**: **Binding**. Must PASS all 6 checklist items before PR merge [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:123-125]().
- **Legacy Skills (Pre-v2.6.0)**: **Advisory**. Failures generate warnings for opportunistic refactoring rather than blocking the pipeline [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:123,126]().

Sources: [engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md:1-131]()

---

# Page: Templates and Domain CLAUDE.md Guides

# Templates and Domain CLAUDE.md Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/plugin-audit.md](.claude/commands/plugin-audit.md)
- [GEMINI.md](GEMINI.md)
- [agents/CLAUDE.md](agents/CLAUDE.md)
- [agents/product/cs-agile-product-owner.md](agents/product/cs-agile-product-owner.md)
- [agents/product/cs-product-manager.md](agents/product/cs-product-manager.md)
- [agents/product/cs-product-strategist.md](agents/product/cs-product-strategist.md)
- [agents/product/cs-ux-researcher.md](agents/product/cs-ux-researcher.md)
- [business-growth/CLAUDE.md](business-growth/CLAUDE.md)
- [commands/plugin-audit.md](commands/plugin-audit.md)
- [docs/commands/code-to-prd.md](docs/commands/code-to-prd.md)
- [docs/skills/product-team/index.md](docs/skills/product-team/index.md)
- [engineering-team/CLAUDE.md](engineering-team/CLAUDE.md)
- [finance/CLAUDE.md](finance/CLAUDE.md)
- [product-team/CLAUDE.md](product-team/CLAUDE.md)
- [project-management/CLAUDE.md](project-management/CLAUDE.md)
- [ra-qm-team/CLAUDE.md](ra-qm-team/CLAUDE.md)
- [scripts/audit_skills.py](scripts/audit_skills.py)
- [scripts/check_dual_publish.py](scripts/check_dual_publish.py)
- [templates/agent-template.md](templates/agent-template.md)

</details>



This page documents the repository's structural template system located in `templates/` and the per-domain governance files (`CLAUDE.md` and `GEMINI.md`) that constrain skill authoring, tool implementation, and agent orchestration across all 20 domains.

---

## 1. Agent and Workflow Templates (`templates/`)

The repository maintains standardized authoring templates to ensure architectural uniformity across all `cs-*` agents and skill packages. The primary template governing agent creation is `templates/agent-template.md` [templates/agent-template.md:1-8]().

### YAML Frontmatter Schema
Every agent derived from `templates/agent-template.md` must implement a strict YAML frontmatter specification containing identification fields, orchestrator targets, and tool permissions:

```yaml
---
name: cs-agent-name
description: What this agent does, followed by trigger phrasing. MUST include a "Use when…" clause plus at least 1 concrete trigger example. Up to 1024 characters allowed.
skills: skill-folder-name
domain: domain-name
model: sonnet
tools: [Read, Write, Bash, Grep, Glob]
---
```
*Sources: [templates/agent-template.md:1-8](), [agents/CLAUDE.md:65-78]()*

### Structural Markdown Sections
Following the frontmatter, template enforcement requires seven distinct markdown sections:
1. **Purpose**: 2-3 paragraphs defining the agent's functional scope, target audience, and problem space.
2. **Skill Integration**: Mappings to relative paths (`../../domain-skill/skill-name/`) [templates/agent-template.md:55-62]() encompassing Python automation tools, knowledge bases, and user-facing assets.
3. **Python Tools**: Detailed breakdown of executable scripts, file paths, command syntax, and feature flags.
4. **Knowledge Bases**: Pointers to domain-specific references (`references/`) [templates/agent-template.md:92-108]().
5. **Workflows**: Minimum of three deterministic operational workflows featuring goals, step-by-step actions, expected outputs, and time estimates [templates/agent-template.md:120-151]().
6. **Integration Examples**: Copy-paste-ready CLI commands and multi-tool coordination sequences [templates/agent-template.md:201-214]().
7. **Success Metrics**: Quantitative and qualitative indicators of agent effectiveness.

```mermaid
graph TD
    A["templates/agent-template.md"] --> B["YAML Frontmatter"]
    B --> C["Metadata & Trigger Phrasing"]
    A --> D["Markdown Body"]
    D --> E["Purpose & Scope"]
    D --> F["Skill Integration (../../domain-skill/)"]
    D --> G["Python Tools & CLI References"]
    D --> H["Minimum 3 Operational Workflows"]
    
    subgraph "Code Entity Space"
      C
      F
      G
    end

    subgraph "Natural Language Space"
      E
      H
    end
```
*Sources: [templates/agent-template.md:1-214]*, [agents/CLAUDE.md:53-103]()*

---

## 2. Per-Domain `CLAUDE.md` and `GEMINI.md` Guidance

Each domain directory contains a local `CLAUDE.md` guide that establishes strict local boundaries, naming conventions, tool constraints, and workflow patterns for AI coding assistants.

### Domain Guide Responsibilities
* **Tool Inventory Enumeration**: Lists all executable Python scripts within the domain's skills (e.g., `senior-fullstack/scripts/project_scaffolder.py` [engineering-team/CLAUDE.md:34-58](), `product-manager-toolkit/scripts/rice_prioritizer.py` [product-team/CLAUDE.md:56-80]()).
* **Standard Library Policy**: Mandates that all skill automation tools use the Python standard library only (`argparse`, `json`, `math`, `statistics`, `os`, `subprocess`) without external dependencies [finance/CLAUDE.md:88-94]().
* **Interface Contracts**: Enforces uniform CLI interfaces supporting JSON output flags (`--format json`, `--json`) and help menus via `argparse` [finance/CLAUDE.md:88-94]().
* **MCP Integration Rules**: Documents Model Context Protocol (MCP) server configurations, SSE endpoints, and canonical tool namespaces (e.g., Atlassian Remote MCP tools like `mcp__atlassian__createJiraIssue` [project-management/CLAUDE.md:48-68]()).

### Multi-Platform Mirroring (`GEMINI.md`)
The root `GEMINI.md` file defines foundational compatibility for Gemini CLI users, mapping domain directories to `activate_skill` tool protocols while enforcing ClawHub publishing constraints (such as `cs-` prefixing exclusively for slug conflicts) [GEMINI.md:1-75]().

```mermaid
graph TD
    A["Domain Root (engineering-team/, product-team/, ra-qm-team/)"] --> B["engineering-team/CLAUDE.md"]
    A --> C["product-team/CLAUDE.md"]
    A --> D["ra-qm-team/CLAUDE.md"]
    
    B --> E["Python Tool Mapping: project_scaffolder.py"]
    C --> F["Python Tool Mapping: rice_prioritizer.py"]
    D --> G["Regulatory Mapping: ISO 13485 / MDR 2017/745"]

    subgraph "Code Entity Space"
        E
        F
    end

    subgraph "Governance & Standards"
        G
    end
```
*Sources: [engineering-team/CLAUDE.md:1-58]*, [product-team/CLAUDE.md:1-80]*, [ra-qm-team/CLAUDE.md:1-48]*

---

## 3. Authoring Pipeline and Validation Integration

Templates and domain guides act as the input specifications verified by the repository's automated auditing scripts. The script `scripts/audit_skills.py` scans every SKILL.md file across the tree, evaluating them against the `write-a-skill` review checklist [scripts/audit_skills.py:1-26]().

### Audit Data Flow
```mermaid
graph TD
    A["scripts/audit_skills.py"] --> B["find_skills() (Walk Repo Tree)"]
    B --> C["SKILL.md Discovery"]
    C --> D["audit_skill(skill_folder)"]
    D --> E["Run skill_review_checklist_runner.py"]
    E --> F["Parse JSON Validation Output"]
    F --> G["Aggregate PASS/WARN/FAIL metrics"]
    
    subgraph "Code Entity Space"
      A
      B
      D
      E
    end

    subgraph "Validation Output"
      F
      G
    end
```
*Sources: [scripts/audit_skills.py:1-109]*

### Compliance Rules Enforced by Guidance Files
1. **Relative Path Integrity**: All agent-to-skill references must utilize the `../../` directory traversal pattern to maintain skill portability [agents/CLAUDE.md:104-118]().
2. **Strict Frontmatter Compliance**: Every agent or skill metadata block must contain valid YAML matching keys defined in `templates/agent-template.md` [templates/agent-template.md:1-8]() without extraneous unsupported fields.
3. **Execution Safety**: Scripts must execute locally without requiring paid third-party API keys or commercial credentials outside project-provided mechanisms [agents/CLAUDE.md:17-24]().

---

## Sources
- [engineering-team/CLAUDE.md]()
- [agents/CLAUDE.md]()
- [product-team/CLAUDE.md]()
- [scripts/audit_skills.py]()
- [ra-qm-team/CLAUDE.md]()
- [project-management/CLAUDE.md]()
- [finance/CLAUDE.md]()
- [agents/product/cs-product-manager.md]()
- [GEMINI.md]()
- [templates/agent-template.md]()
- [docs/skills/product-team/index.md]()
- [business-growth/CLAUDE.md]()

---

# Page: Quality and Governance

# Quality and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.github/workflows/ci-quality-gate.yml](.github/workflows/ci-quality-gate.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/pr-issue-auto-close.yml](.github/workflows/pr-issue-auto-close.yml)
- [.github/workflows/smart-sync.yml](.github/workflows/smart-sync.yml)
- [.yamllintignore](.yamllintignore)
- [assets/icon.png](assets/icon.png)
- [engineering/agent-harness/skills/agent-harness/SKILL.md](engineering/agent-harness/skills/agent-harness/SKILL.md)
- [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md](engineering/agent-harness/skills/agent-harness/references/verification_discipline.md)
- [engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py](engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py)
- [ra-qm-team/skills/fda-consultant-specialist/SKILL.md](ra-qm-team/skills/fda-consultant-specialist/SKILL.md)
- [scripts/check_model_freshness.py](scripts/check_model_freshness.py)
- [scripts/check_model_freshness_allowlist.txt](scripts/check_model_freshness_allowlist.txt)
- [scripts/check_plugin_json.py](scripts/check_plugin_json.py)
- [scripts/derive_counters.py](scripts/derive_counters.py)
- [scripts/openclaw-install.sh](scripts/openclaw-install.sh)
- [scripts/sync_skill_bundles.py](scripts/sync_skill_bundles.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the repository's quality assurance and governance systems, which enforce strict validation standards across all skills, agents, and automation scripts. The system enforces "zero defect handoff" through a multi-layered standards library, robust repository validation scripts, automated CI/CD quality gates (G1–G10), and workflow automation.

As a parent page, this guide introduces the core subsystems and links to detailed child pages:
- For standards details, see [Standards Library](#5.1)
- For validation script mechanics, see [Repository Validation Scripts](#5.2)
- For test gates and execution flows, see [Quality Gates and Testing](#5.3)
- For CI/CD workflows and automation controls, see [Automation and CI/CD](#5.4)

Sources: `[standards/CLAUDE.md:1-176]()`, `[.github/workflows/ci-quality-gate.yml:1-164]()`

---

## 5.1 Standards Library

The standards library establishes enforceable requirements across five core domains, ordered by strict priority. All code, skills, and documentation must adhere to these policies before merging into `main`.

```mermaid
graph TB
    subgraph "Standards Priority Hierarchy"
        SEC[""1. Security Standards<br/>standards/security/security-standards.md<br/>HIGHEST PRIORITY""]
        QUAL[""2. Quality Standards<br/>standards/quality/quality-standards.md<br/>Zero Defect Handoff""]
        GIT[""3. Git Workflow Standards<br/>standards/git/git-workflow-standards.md<br/>Conventional Commits""]
        DOC[""4. Documentation Standards<br/>standards/documentation/documentation-standards.md<br/>Living Docs, Max 200 Lines""]
        COMM[""5. Communication Standards<br/>standards/communication/communication-standards.md<br/>Absolute Honesty""]
    end
    
    SEC --> QUAL
    QUAL --> GIT
    GIT --> DOC
    DOC --> COMM
```

### Key Policy Highlights
- **Priority Ordering:** Security overrides quality, which overrides git workflows, documentation, and communication.
- **Python Policy:** All automation tools shipped inside skill or plugin folders must be pure Python utilizing the standard library only (`stdlib-only`).
- **Documentation Limits:** Individual `CLAUDE.md` files maintain a strict ceiling (typically max 200 lines) to prevent context bloat.

For comprehensive details on each standard, see [Standards Library](#5.1).

Sources: `[standards/CLAUDE.md:1-176]()`, `[scripts/derive_counters.py:1-31]()`

---

## 5.2 Repository Validation Scripts

The `scripts/` directory contains an extensive suite of standalone Python validators that enforce consistency across the canonical skill tree. These scripts execute locally during development and remotely within GitHub Actions workflows.

```mermaid
graph LR
    subgraph "Validation Script Suite"
        COUNTERS[""derive_counters.py<br/>Headline counters & G3 check""]
        FRESH[""check_model_freshness.py<br/>Gate G7 retired model linter""]
        PATHS[""check_paths.py<br/>Gate G1 path-existence linter""]
        FRONT[""check_frontmatter.py<br/>Gate G10 YAML parser""]
        PLUGIN[""check_plugin_json.py<br/>Manifest schema validator""]
        DUAL[""check_dual_publish.py<br/>Gate G4 dual-publish guard""]
        SMOKE[""smoke_scripts.py<br/>Gate G8 script --help smoke""]
    end

    TREE[""Canonical Skill Tree""] --> COUNTERS
    TREE --> FRESH
    TREE --> PATHS
    TREE --> FRONT
    TREE --> PLUGIN
    TREE --> DUAL
    TREE --> SMOKE
```

### Core Validators
- **`derive_counters.py`**: Acts as the single source of truth for repository headline counters (skills, plugins, python tools, references, agents, commands, domains) and implements CI Gate G3 via `--check` `[scripts/derive_counters.py:1-28]`.
- **`check_model_freshness.py`**: Implements Gate G7 to flag retired or superseded model identifiers (e.g., Claude 3 family, old GPT iterations) in codebases and docs `[scripts/check_model_freshness.py:1-29]`.
- **`check_paths.py` & `check_frontmatter.py`**: Enforces path existence (Gate G1) and validates YAML frontmatter correctly (Gate G10) `[.github/workflows/ci-quality-gate.yml:105-115]`.
- **`check_plugin_json.py`**: Validates `plugin.json` manifests against ClawHub schemas, ensuring required fields and correct `./` relative paths `[scripts/check_plugin_json.py:1-48]`.
- **`smoke_scripts.py` & `smoke_json_output.py`**: Executes script `--help` smoke tests (Gate G8) and validates JSON output samples (Gate G9) `[.github/workflows/ci-quality-gate.yml:128-136]`.

For deep-dive documentation on each script and its allowlists, see [Repository Validation Scripts](#5.2).

Sources: `[scripts/derive_counters.py:1-31]`, `[scripts/check_model_freshness.py:1-29]`, `[scripts/check_plugin_json.py:1-48]`, `[.github/workflows/ci-quality-gate.yml:91-140]()`

---

## 5.3 Quality Gates and Testing

Code changes must pass a rigorous defense-in-depth gate system comprising local pre-commit checks and remote post-push validation jobs.

```mermaid
graph TB
    DEV[""Developer Commit""] --> LOCAL[""Local Review & Security Scans<br/>/review, /security-scan""]
    LOCAL --> PUSH[""git push / Pull Request""]
    PUSH --> CI[""ci-quality-gate.yml<br/>25-Minute Timeout Job""]
    
    subgraph ""Remote Quality Gates (G1–G10)""
        CI --> G1[""G1: Path Existence (check_paths.py)""]
        CI --> G3[""G3: Counters Check (derive_counters.py)""]
        CI --> G4[""G4: Dual-Publish Guard (check_dual_publish.py)""]
        CI --> G7[""G7: Model Freshness (check_model_freshness.py)""]
        CI --> G8[""G8: Script Smoke (smoke_scripts.py)""]
        CI --> G10[""G10: Frontmatter YAML (check_frontmatter.py)""]
    end
    
    CI --> REVIEW[""claude-code-review.yml<br/>AI-powered analysis""]
    REVIEW --> MERGE[""Branch Protection & Merge""]
```

### Summary of Quality Gates (G1–G10)
- **Gate G1 (`check_paths.py`)**: Validates internal file and link paths.
- **Gate G3 (`derive_counters.py --check`)**: Ensures README and docs aggregate counters match disk reality.
- **Gate G4 (`check_dual_publish.py`)**: Checks dual-publish synchronization.
- **Gate G7 (`check_model_freshness.py`)**: Rejects unexplained retired model strings.
- **Gate G8 (`smoke_scripts.py`)**: Verifies CLI script executability via `--help`.
- **Gate G9 (`smoke_json_output.py`)**: Advisory check validating JSON output formatting.
- **Gate G10 (`check_frontmatter.py`)**: Parses skill YAML frontmatter cleanly.

For instructions on executing local review and security scans (`/review`, `/security-scan`), see [Quality Gates and Testing](#5.3).

Sources: `[.github/workflows/ci-quality-gate.yml:1-165]`, `[scripts/derive_counters.py:1-31]`, `[scripts/check_model_freshness.py:1-29]`

---

## 5.4 Automation and CI/CD

Automation workflows hosted in `.github/workflows/` manage continuous integration, issue tracking synchronization, and emergency safeguards.

```mermaid
graph TB
    subgraph ""GitHub Workflows""
        CI_WORKFLOW[""ci-quality-gate.yml<br/>Lint, Tests, Docs, Security""]
        CLAUDE_WORKFLOW[""claude.yml / claude-code-review.yml<br/>AI Code Review""]
        AUTO_CLOSE[""pr-issue-auto-close.yml<br/>Auto-close linked issues on merge""]
        SMART_SYNC[""smart-sync.yml<br/>Bidirectional project board sync""]
    end

    subgraph ""Emergency Control""
        KILLSWITCH["".github/WORKFLOW_KILLSWITCH<br/>Emergency workflow shutdown""]
    end

    KILLSWITCH -.->|disables| CI_WORKFLOW
    KILLSWITCH -.->|disables| AUTO_CLOSE
    KILLSWITCH -.->|disables| SMART_SYNC
```

### Automation Subsystems
- **GitHub Workflows:** Core workflows handle syntax validation (`ci-quality-gate.yml`), AI-driven PR assessments (`claude.yml`), automatic issue resolution (`pr-issue-auto-close.yml`), and debounced project board synchronization (`smart-sync.yml`) `[.github/workflows/ci-quality-gate.yml:1-25]`, `[.github/workflows/smart-sync.yml:1-15]`.
- **Rate-Limit Circuit Breakers:** Synchronization workflows query GitHub API rate limits before operating, avoiding disruptions if API quotas fall below safe thresholds `[.github/workflows/smart-sync.yml:65-104]`.
- **Emergency Kill Switch:** The presence of `.github/WORKFLOW_KILLSWITCH` set to `DISABLED` immediately short-circuits automated actions across workflows `[.github/workflows/pr-issue-auto-close.yml:23-31]`.

For complete documentation on branch protection setup, circuit breakers, and workflow configurations, see [Automation and CI/CD](#5.4).

Sources: `[.github/workflows/ci-quality-gate.yml:1-25]`, `[.github/workflows/smart-sync.yml:1-104]`, `[.github/workflows/pr-issue-auto-close.yml:20-31]`

---

# Page: Standards Library

# Standards Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/skill_improvement.md](.github/ISSUE_TEMPLATE/skill_improvement.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONVENTIONS.md](CONVENTIONS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

The Standards Library defines the foundational quality, security, and workflow requirements enforced across all 388 skills and 118 agents in the repository [README.md:3-14](). These standards ensure consistency, zero-dependency reliability, and maintainability through a priority-ordered framework that governs all skill development, Python automation tooling, and documentation work [standards/CLAUDE.md:1-176]().

Sources: [README.md:3-14](), [standards/CLAUDE.md:1-176]()

---

## Standards Architecture & Priority Ordering

The standards library consists of five core domains organized in strict priority order, where higher-priority standards take precedence during conflict resolution [standards/CLAUDE.md:1-40]().

```mermaid
graph TB
    STANDARDS["standards/"]
    
    SECURITY["security/<br/>security-standards.md<br/>PRIORITY: 1"]
    QUALITY["quality/<br/>quality-standards.md<br/>PRIORITY: 2"]
    GIT["git/<br/>git-workflow-standards.md<br/>PRIORITY: 3"]
    DOCS["documentation/<br/>documentation-standards.md<br/>PRIORITY: 4"]
    COMM["communication/<br/>communication-standards.md<br/>PRIORITY: 5"]
    
    STANDARDS --> SECURITY
    STANDARDS --> QUALITY
    STANDARDS --> GIT
    STANDARDS --> DOCS
    STANDARDS --> COMM
    
    SECURITY -->|"Enforces"| NO_SECRETS["No secrets in commits<br/>Input validation<br/>Dependency audits"]
    QUALITY -->|"Enforces"| ZERO_DEFECT["Zero defect handoff<br/>PEP 8 compliance<br/>Stdlib-only Python policy"]
    GIT -->|"Enforces"| CONVENTIONAL["Conventional Commits<br/>Branch strategy<br/>feature -> dev -> main"]
    DOCS -->|"Enforces"| LIVING_DOCS["Living docs<br/>Max 200 lines CLAUDE.md<br/>Markdown standards"]
    COMM -->|"Enforces"| HONESTY["Absolute honesty<br/>Zero fluff<br/>Pragmatic focus"]
```

Sources: [standards/CLAUDE.md:1-148]()

| Priority | Standard | Directory | Primary Focus | Non-Negotiable Requirements |
|----------|----------|-----------|---------------|----------------------------|
| 1 | Security | `standards/security/` | Secrets detection, input validation, dependency scanning | `gitleaks` clean, no hardcoded credentials, environment variables |
| 2 | Quality | `standards/quality/` | Code quality, testing, zero defect handoff | PEP 8 compliance, type hints, docstrings, stdlib-only Python |
| 3 | Git Workflow | `standards/git/` | Conventional commits, branch strategy, traceability | Conventional Commit format, feature branches, PR requirements |
| 4 | Documentation | `standards/documentation/` | Living docs, markdown quality, structure consistency | Max 200 lines per CLAUDE.md, no broken links, regular updates |
| 5 | Communication | `standards/communication/` | Absolute honesty, zero fluff, pragmatic focus | Direct assessments, no vague statements, actionable suggestions only |

Sources: [standards/CLAUDE.md:140-148]()

---

## Security Standards (Priority 1)

Security standards are non-negotiable and enforced at multiple quality gates before code reaches the main branch [standards/CLAUDE.md:94-109]().

```mermaid
graph LR
    DEV["DeveloperCode"]
    LOCAL_SCAN["security-scan<br/>gitleaks"]
    COMMIT["gitCommit"]
    CI_SCAN["ci-quality-gate.yml<br/>RemoteScan"]
    MERGE["MergeToMain"]
    
    DEV --> LOCAL_SCAN
    LOCAL_SCAN -->|"Clean"| COMMIT
    LOCAL_SCAN -->|"SecretsFound"| BLOCK1["BlockCommit"]
    COMMIT --> CI_SCAN
    CI_SCAN -->|"Clean"| MERGE
    CI_SCAN -->|"SecretsFound"| BLOCK2["BlockPR"]
```

Sources: [standards/CLAUDE.md:94-109](), [.gitignore:5-16]()

### Secret Detection and Dependency Management

- **No Secrets:** No API keys, passwords, or tokens in any committed file; all credentials must be retrieved via `os.environ.get()` [standards/CLAUDE.md:94-109]().
- **Stdlib-Only Python Policy:** All Python automation tools across the repository must use the Python standard library exclusively, avoiding third-party package dependencies (zero `pip install` requirements for tools) [README.md:24-33](), [CLAUDE.md:5-10]().

Sources: [standards/CLAUDE.md:94-109](), [README.md:24-33]()

---

## Quality Standards (Priority 2)

Quality standards enforce the "zero defect handoff" principle, ensuring all scripts, markdown files, and workflows are fully verified before merge [standards/CLAUDE.md:34-48]().

### Python Tool Quality Requirements

All Python tools must adhere to strict PEP 8 formatting rules, include full type hints on function signatures, provide docstrings, and expose clean CLI interfaces with proper exit codes [standards/CLAUDE.md:34-48]().

```mermaid
graph TB
    TOOL_START["PythonToolInit"]
    LINT["flake8 / black --check"]
    TYPES["TypeHintsCheck"]
    CLI_TEST["CLIArgparseTest"]
    EXIT_CODE["ExitCodeValidation"]
    PASS["ProductionReady"]
    
    TOOL_START --> LINT
    LINT -->|"Pass"| TYPES
    TYPES -->|"Pass"| CLI_TEST
    CLI_TEST -->|"Pass"| EXIT_CODE
    EXIT_CODE -->|"Pass"| PASS
```

Sources: [standards/CLAUDE.md:34-48](), [marketing-skill/CLAUDE.md:1-39]()

---

## Git Workflow Standards (Priority 3)

Git workflow standards enforce strict Conventional Commits formatting and branch hygiene [standards/CLAUDE.md:50-77]().

### Commit Format and Branch Strategy

- **Conventional Commits:** `<type>[optional scope]: <description>` where types include `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`, and `ci` [standards/CLAUDE.md:50-77]().
- **Branch Strategy:** Changes flow from `feature/*` or `fix/*` branches into `dev` for integration testing, and subsequently into `main` for production releases [standards/CLAUDE.md:50-77]().

Sources: [standards/CLAUDE.md:50-77]()

---

## Documentation Standards (Priority 4)

Documentation standards mandate living documentation where instruction files are updated in tandem with code changes [standards/CLAUDE.md:79-93]().

### Doc Size Limits and Structure

- **Line Limit:** Individual `CLAUDE.md` guidance files must maintain a maximum length of **200 lines** to prevent context pollution [standards/CLAUDE.md:79-93]().
- **Markdown Quality:** All internal and external links are validated for integrity; headings must follow a consistent descending hierarchy without skipped levels [standards/CLAUDE.md:79-93]().

Sources: [standards/CLAUDE.md:79-93]()

---

## Communication Standards (Priority 5)

Communication standards govern the tone and clarity of agent responses, prompt templates, and markdown documentation [standards/CLAUDE.md:16-33]().

- **Absolute Honesty:** Direct technical assessments without softening language; state assumptions explicitly [standards/CLAUDE.md:16-33]().
- **Zero Fluff:** Eliminate vague qualifiers, start immediately with actionable recommendations, and utilize bulleted lists or comparative tables [standards/CLAUDE.md:16-33]().
- **Pragmatic Focus:** Prioritize concrete code examples, exact file paths, and copy-pasteable command-line instructions over theoretical explanations [standards/CLAUDE.md:16-33]().

Sources: [standards/CLAUDE.md:16-33]()

---

## Standards Application Workflow & Integration

The standards library integrates directly with repository automation scripts and validation pipelines to block non-compliant code before merge [standards/CLAUDE.md:110-176]().

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Standards as Standards Library
    participant Local as Local Checks (/review)
    participant CI as Remote CI Gate (ci-quality-gate.yml)
    
    Dev->>Standards: Consult standards/* guidelines
    Dev->>Local: Execute /review & /security-scan
    Local->>Standards: Verify gitleaks, PEP 8, link checks
    Local-->>Dev: Pass or Block
    Dev->>CI: Push branch & Open PR
    CI->>Standards: Validate schemas, linters, stdlib compliance
    CI-->>Dev: Ready to Merge / Block PR
```

Sources: [standards/CLAUDE.md:110-176]()

---

# Page: Repository Validation Scripts

# Repository Validation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.github/workflows/ci-quality-gate.yml](.github/workflows/ci-quality-gate.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/enforce-pr-target.yml](.github/workflows/enforce-pr-target.yml)
- [.github/workflows/pr-issue-auto-close.yml](.github/workflows/pr-issue-auto-close.yml)
- [.github/workflows/skill-quality-review.yml](.github/workflows/skill-quality-review.yml)
- [.github/workflows/skill-security-audit.yml](.github/workflows/skill-security-audit.yml)
- [.github/workflows/smart-sync.yml](.github/workflows/smart-sync.yml)
- [.yamllintignore](.yamllintignore)
- [GEMINI.md](GEMINI.md)
- [agents/CLAUDE.md](agents/CLAUDE.md)
- [assets/icon.png](assets/icon.png)
- [engineering/agent-harness/skills/agent-harness/SKILL.md](engineering/agent-harness/skills/agent-harness/SKILL.md)
- [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md](engineering/agent-harness/skills/agent-harness/references/verification_discipline.md)
- [engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py](engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py)
- [engineering/universal-scraping-architect/.gitignore](engineering/universal-scraping-architect/.gitignore)
- [engineering/universal-scraping-architect/agents/cs-scraping-architect.md](engineering/universal-scraping-architect/agents/cs-scraping-architect.md)
- [engineering/universal-scraping-architect/commands/cs-scrape.md](engineering/universal-scraping-architect/commands/cs-scrape.md)
- [marketing-skill/skills/marketing-demand-acquisition/scripts/calculate_cac.py](marketing-skill/skills/marketing-demand-acquisition/scripts/calculate_cac.py)
- [ra-qm-team/skills/fda-consultant-specialist/SKILL.md](ra-qm-team/skills/fda-consultant-specialist/SKILL.md)
- [scripts/audit_skills.py](scripts/audit_skills.py)
- [scripts/check_dual_publish.py](scripts/check_dual_publish.py)
- [scripts/check_model_freshness.py](scripts/check_model_freshness.py)
- [scripts/check_model_freshness_allowlist.txt](scripts/check_model_freshness_allowlist.txt)
- [scripts/check_paths.py](scripts/check_paths.py)
- [scripts/check_paths_allowlist.txt](scripts/check_paths_allowlist.txt)
- [scripts/check_plugin_json.py](scripts/check_plugin_json.py)
- [scripts/derive_counters.py](scripts/derive_counters.py)
- [scripts/openclaw-install.sh](scripts/openclaw-install.sh)
- [scripts/review-new-skills.sh](scripts/review-new-skills.sh)
- [scripts/smoke_scripts.py](scripts/smoke_scripts.py)
- [scripts/sync_skill_bundles.py](scripts/sync_skill_bundles.py)

</details>



## Purpose and Scope

This page details the repository validation scripts located in the `scripts/` directory. These Python scripts act as strict quality gates (designated G1 through G10) within the CI/CD pipeline, ensuring structural integrity, accurate documentation metrics, schema compliance, and executable correctness across the 388+ agent skills and 700+ Python tools. All validators are written in pure Python using only standard library modules and execute without side effects.

---

## 1. Headline Counters & Manifest Validation (`derive_counters.py`, `check_plugin_json.py`)

The repository maintains absolute synchronization between its filesystem contents and headline statistics displayed across `README.md`, `CLAUDE.md`, marketplace metadata, and plugin manifests using `scripts/derive_counters.py`. Concurrently, `scripts/check_plugin_json.py` enforces strict schema constraints required by ClawHub and Claude Code.

### Counter Derivation and `--check` Mode

`scripts/derive_counters.py` implements a filesystem traversal via `canonical_walk()` that prunes excluded top-level directories (`.git`, `.codex`, `docs`, `audit`, etc.) [scripts/derive_counters.py:41-76] and counts repository artifacts:
- `skills`: Count of `SKILL.md` files [scripts/derive_counters.py:8-81]
- `plugins_on_disk`: Count of `**/.claude-plugin/plugin.json` manifests [scripts/derive_counters.py:9-101]
- `python_tools`: `.py` files in the canonical tree excluding root `scripts/` [scripts/derive_counters.py:103-106]
- `references`: `.md` files under any `references/` directory [scripts/derive_counters.py:13-108]
- `agents`: `.md` files under `agents/` directories (excluding documentation files) [scripts/derive_counters.py:14-110]
- `commands`: `.md` files under `commands/` directories [scripts/derive_counters.py:15-112]
- `domains`: Top-level folders containing at least one `SKILL.md` [scripts/derive_counters.py:16-99]

When invoked with `--check` (CI Quality Gate G3), `derive_counters.py` parses standardized regex claim patterns (`CLAIM_PATTERNS`) against core documentation files [scripts/derive_counters.py:21-28, 140-166]. It also verifies that every on-disk domain matches the per-domain skill table in `README.md`.

### Plugin Manifest Schema Enforcement

`scripts/check_plugin_json.py` validates `.claude-plugin/plugin.json` files against ClawHub specifications [scripts/check_plugin_json.py:2-33]. It checks:
- Exact key matching against `ALLOWED` (`name`, `description`, `version`, `author`, `homepage`, `repository`, `license`, `skills`) [scripts/check_plugin_json.py:41-66].
- Prohibition of legacy un-namespaced fields like `source` or `attribution`, which must be relocated to sibling `.claude-plugin/authoring-notes.json` files [scripts/check_plugin_json.py:44-85].
- Semantic versioning compliance (`SEMVER`) [scripts/check_plugin_json.py:47, 92-98].
- Correct `skills` path prefixing (`./` required for Claude Code plugin specifications) [scripts/check_plugin_json.py:14-33, 121-161].

```mermaid
graph TD
    A["Filesystem Canonical Tree"] -->|canonical_walk| B["scripts/derive_counters.py"]
    B -->|derive| C["Counter Dictionary (skills, python_tools, domains)"]
    C -->|--check mode| D["Gate G3 Assertion vs README.md & marketplace.json"]
    
    E[".claude-plugin/plugin.json"] -->|validate| F["scripts/check_plugin_json.py"]
    F -->|_check_keys| G["Check Allowed Fields"]
    F -->|_check_skills| H["Validate ./ Prefix in skills path"]
    F -->|_check_authoring_notes| I["Verify authoring-notes.json"]
```
*Diagram 1: Counter derivation and plugin manifest validation data flow, mapping natural language requirements to code entities.*

Sources: `[scripts/derive_counters.py:33-126]`, `[scripts/derive_counters.py:140-166]`, `[scripts/check_plugin_json.py:34-85]`, `[scripts/check_plugin_json.py:121-161]`

---

## 2. Path, Frontmatter, and Freshness Linters (`check_paths.py`, `check_frontmatter.py`, `check_model_freshness.py`)

Integrity checks on markdown contents, references, and model naming conventions are enforced via dedicated static analysis scripts.

### Path-Existence Linter (`check_paths.py` — Gate G1)
`scripts/check_paths.py` scans markdown files for internal file references, relative paths, and script links, verifying that target files exist on disk. False positives (teaching examples, user project structures, or code snippets) are suppressed using `scripts/check_paths_allowlist.txt` [scripts/check_paths_allowlist.txt:1-48].

### Frontmatter YAML Validator (`check_frontmatter.py` — Gate G10)
`scripts/check_frontmatter.py` parses YAML frontmatter in all `SKILL.md` files and agent definitions. Unlike primitive regex approaches, it uses robust YAML parsers to catch syntax malformations that would otherwise cause Claude Code to silently load a skill with an empty description.

### Retired Model Identifier Linter (`check_model_freshness.py` — Gate G7)
`scripts/check_model_freshness.py` scans codebases for stale or retired AI model identifiers (e.g., `claude-instant`, legacy Claude 3 families, superseded GPT-4 or Gemini 1.5 variants) [scripts/check_model_freshness.py:55-79]. 
- It distinguishes between live executable defaults (e.g., `model = "claude-3-opus"`) and historical citations or paper references using `is_citation()` and `looks_executable()` heuristics [scripts/check_model_freshness.py:118-126, 144-154].
- Unresolvable occurrences require explicit justification entries in `scripts/check_model_freshness_allowlist.txt`.

Sources: `[scripts/check_model_freshness.py:55-79]`, `[scripts/check_model_freshness.py:118-126]`, `[scripts/check_paths_allowlist.txt:1-48]`

---

## 3. Smoke Testing & Behavioral Validators (`smoke_scripts.py`, `smoke_json_output.py`, `check_dual_publish.py`, `audit_skills.py`)

Execution validation ensures that automation scripts run successfully and that synchronization trees remain consistent.

### Script `--help` Smoke Gate (`smoke_scripts.py` — Gate G8)
`scripts/smoke_scripts.py` executes every `.py` file found in the canonical tree with `python3 <file> --help`, asserting an exit code of `0` within a 15-second timeout [scripts/smoke_scripts.py:4-35, 74-95].
- Multi-threaded execution is managed via `concurrent.futures.ThreadPoolExecutor` [scripts/smoke_scripts.py:126-130].
- Hook scripts reading from stdin or non-CLI utilities are exempted via `scripts/smoke_exceptions.txt` [scripts/smoke_scripts.py:4-7, 44-59].

### Dual-Publish Drift Guard (`check_dual_publish.py` — Gate G4)
`scripts/check_dual_publish.py` verifies that mirror trees (`.codex/`, `.gemini/`, `.hermes/`, `.vibe/`) remain synchronized with the canonical skill directories, preventing publication drift.

### Skill Auditing (`audit_skills.py`)
`scripts/audit_skills.py` conducts deep structural audits of skill packages, verifying directory layout conventions (`SKILL.md`, `scripts/`, `references/`, `assets/`), required headers, and documentation constraints.

Sources: `[scripts/smoke_scripts.py:62-95]`, `[scripts/smoke_scripts.py:97-165]`, `[scripts/check_model_freshness.py:129-156]`

---

## 4. CI Quality Gate Integration

All validation scripts are centrally orchestrated by GitHub Actions in `.github/workflows/ci-quality-gate.yml` [__github/workflows/ci-quality-gate.yml:19-140]. The quality workflow sets up Python 3.11, installs development requirements, runs syntax compilation across all skill domains, and executes validation gates sequentially.

```mermaid
graph TD
    A["GitHub Actions Workflow (.github/workflows/ci-quality-gate.yml)"] -->|Step 1| B["compileall (Python Syntax Check)"]
    A -->|Step 2| C["check_plugin_json.py --all (Gate G2)"]
    A -->|Step 3| D["check_skill_names.py --all"]
    A -->|Step 4| E["check_paths.py --all (Gate G1)"]
    A -->|Step 5| F["check_frontmatter.py --all (Gate G10)"]
    A -->|Step 6| G["check_dual_publish.py (Gate G4)"]
    A -->|Step 7| H["check_model_freshness.py --all (Gate G7)"]
    A -->|Step 8| I["smoke_scripts.py (Gate G8)"]
    A -->|Step 9| J["smoke_json_output.py (Gate G9 - advisory)"]
    A -->|Step 10| K["derive_counters.py --check (Gate G3)"]
```
*Diagram 2: CI Quality Gate pipeline execution flow, mapping workflow verification steps to execution scripts.*

Sources: `[.github/workflows/ci-quality-gate.yml:78-140]`

---

# Page: Quality Gates and Testing

# Quality Gates and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-quality-gate.yml](.github/workflows/ci-quality-gate.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/enforce-pr-target.yml](.github/workflows/enforce-pr-target.yml)
- [.github/workflows/pr-issue-auto-close.yml](.github/workflows/pr-issue-auto-close.yml)
- [.github/workflows/skill-quality-review.yml](.github/workflows/skill-quality-review.yml)
- [.github/workflows/skill-security-audit.yml](.github/workflows/skill-security-audit.yml)
- [.github/workflows/smart-sync.yml](.github/workflows/smart-sync.yml)
- [.yamllintignore](.yamllintignore)
- [engineering/skills/ship-gate/SKILL.md](engineering/skills/ship-gate/SKILL.md)
- [engineering/skills/ship-gate/references/checks.md](engineering/skills/ship-gate/references/checks.md)
- [engineering/skills/ship-gate/references/patterns.md](engineering/skills/ship-gate/references/patterns.md)
- [engineering/skills/ship-gate/scripts/ship_gate_scanner.py](engineering/skills/ship-gate/scripts/ship_gate_scanner.py)
- [engineering/skills/skill-security-auditor/SKILL.md](engineering/skills/skill-security-auditor/SKILL.md)
- [engineering/skills/skill-security-auditor/references/threat-model.md](engineering/skills/skill-security-auditor/references/threat-model.md)
- [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py](engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py)
- [engineering/universal-scraping-architect/.gitignore](engineering/universal-scraping-architect/.gitignore)
- [engineering/universal-scraping-architect/agents/cs-scraping-architect.md](engineering/universal-scraping-architect/agents/cs-scraping-architect.md)
- [engineering/universal-scraping-architect/commands/cs-scrape.md](engineering/universal-scraping-architect/commands/cs-scrape.md)
- [marketing-skill/skills/marketing-demand-acquisition/scripts/calculate_cac.py](marketing-skill/skills/marketing-demand-acquisition/scripts/calculate_cac.py)
- [scripts/check_paths.py](scripts/check_paths.py)
- [scripts/check_paths_allowlist.txt](scripts/check_paths_allowlist.txt)
- [scripts/check_plugin_json.py](scripts/check_plugin_json.py)
- [scripts/openclaw-install.sh](scripts/openclaw-install.sh)
- [scripts/review-new-skills.sh](scripts/review-new-skills.sh)
- [scripts/smoke_scripts.py](scripts/smoke_scripts.py)
- [scripts/sync_skill_bundles.py](scripts/sync_skill_bundles.py)

</details>



## Purpose and Scope

This document details the quality gate system, automated testing protocols, and compliance checks that enforce the repository standards defined in [Standards Library](#5.1). The codebase implements a robust, defense-in-depth validation strategy across two primary enforcement vectors: **local developer commands** (pre-commit checks via `/review` and `/security-scan`) and **remote CI quality gates** (`ci-quality-gate.yml`, Tessl skill quality reviews, security audits, and PR target enforcement). 

For details on the CI workflows orchestrating these components, see [Automation and CI/CD](#5.4). For underlying coding and documentation standards, see [Standards Library](#5.1).

---

## Quality Gate Architecture

The validation architecture enforces schema compliance, syntax correctness, structural integrity, and security standards at multiple checkpoints before code is merged.

```mermaid
graph TB
    subgraph "Local Workspace"
        DEV["Developer"]
        REV["/review command"]
        SEC["/security-scan command"]
    end

    subgraph "Remote CI Pipelines"
        CI_GATE["ci-quality-gate.yml<br/>(Gates G1–G10)"]
        SKILL_REV["skill-quality-review.yml<br/>(Tessl CLI)"]
        SEC_AUDIT["skill-security-auditor.yml<br/>(Security Auditor)"]
        PR_ENFORCE["enforce-pr-target.yml<br/>(Target Branch Guard)"]
    end

    DEV -->|Runs locally| REV
    DEV -->|Runs locally| SEC
    REV -->|Validates syntax & schemas| CI_GATE
    SEC -->|Scans secrets & deps| SEC_AUDIT
    DEV -->|Opens PR against dev| PR_ENFORCE
    CI_GATE -->|Blocks on failure| MERGE["Merge to dev / main"]
    SKILL_REV -->|Scores SKILL.md| MERGE
    SEC_AUDIT -->|Blocks high/critical| MERGE
    PR_ENFORCE -->|Blocks main PRs| MERGE
```

**Sources:** [.github/workflows/ci-quality-gate.yml:1-164](), [.github/workflows/skill-quality-review.yml:1-185](), [.github/workflows/skill-security-audit.yml:1-194](), [.github/workflows/enforce-pr-target.yml:1-75]()

---

## Remote CI Quality Gates (G1–G10)

The core validation job runs in `.github/workflows/ci-quality-gate.yml` [.github/workflows/ci-quality-gate.yml:19-25]. It enforces strict checks ranging from Python syntax compilation to custom structural audits (designated as Gates G1 through G10).

### Comprehensive Gate Inventory

| Gate | Name / Script | Enforcement | Purpose |
|------|---------------|-------------|---------|
| **G1** | Path-existence linter (`check_paths.py`) | Blocking [.github/workflows/ci-quality-gate.yml:105-107]() | Validates relative file references inside `SKILL.md` documents against the canonical tree. |
| **G3** | Counter derivation check (`derive_counters.py`) | Blocking [.github/workflows/ci-quality-gate.yml:137-139]() | Verifies headline catalog counters match actual counts. |
| **G4** | Dual-publish drift guard (`check_dual_publish.py`) | Blocking [.github/workflows/ci-quality-gate.yml:116-118]() | Detects state drift between canonical trees and sync mirrors. |
| **G7** | Retired model identifier lint (`check_model_freshness.py`) | Blocking [.github/workflows/ci-quality-gate.yml:124-126]() | Blocks usage of retired model IDs across documentation and configs. |
| **G8** | Script `--help` smoke gate (`smoke_scripts.py`) | Blocking [.github/workflows/ci-quality-gate.yml:128-130]() | Ensures every `.py` file exits `0` on `--help` within 15 seconds. |
| **G9** | JSON-output sample gate (`smoke_json_output.py`) | Advisory [.github/workflows/ci-quality-gate.yml:132-135]() | Validates structured JSON output formats across tools. |
| **G10** | Frontmatter YAML validator (`check_frontmatter.py`) | Blocking [.github/workflows/ci-quality-gate.yml:112-114]() | Parses and validates YAML frontmatter in all skill markdown files. |
| — | Python syntax check (`compileall`) | Blocking [.github/workflows/ci-quality-gate.yml:78-90]() | Compiles Python files across all 20+ skill domains and `scripts/`. |
| — | Plugin manifest validation (`check_plugin_json.py`) | Blocking [.github/workflows/ci-quality-gate.yml:91-94]() | Enforces ClawHub schema rules on all `plugin.json` files. |
| — | Skill name shadowing check (`check_skill_names.py`) | Blocking [.github/workflows/ci-quality-gate.yml:95-98]() | Prevents built-in name shadowing conflicts. |

**Sources:** [.github/workflows/ci-quality-gate.yml:78-140](), [scripts/smoke_scripts.py:1-42](), [scripts/check_plugin_json.py:1-50]()

---

## Skill Quality Review Workflow (Tessl)

The `.github/workflows/skill-quality-review.yml` workflow automatically assesses modified skills in pull requests using the Tessl CLI [.github/workflows/skill-quality-review.yml:2-10].

```mermaid
graph TB
    subgraph "Trigger & Detection"
        PR["Pull Request Created/Synchronized"]
        DETECT["detect-skills job<br/>Finds changed SKILL.md files"]
    end

    subgraph "Review Execution"
        INSTALL["Install Tessl CLI"]
        REVIEW["tessl skill review <skill_dir> --json"]
        PARSE["Parse scores (Description, Content, Overall)"]
    end

    subgraph "Verdict Handling"
        CHECK{Score >= 70?}
        PASS["Mark PASS (✅)"]
        FAIL["Mark NEEDS WORK (⚠️)<br/>OVERALL_EXIT = 1"]
        ERR["Tool Error (⚙️)<br/>Non-blocking (bypasses CLI outage)"]
    end

    PR --> DETECT
    DETECT -->|Has skills| INSTALL
    INSTALL --> REVIEW
    REVIEW --> PARSE
    PARSE --> CHECK
    CHECK -->|Yes| PASS
    CHECK -->|No| FAIL
    PARSE -->|CLI Crash| ERR
```

### Key Implementation Details
- **Path Filtering:** Automatically skips non-skill directories [.github/workflows/skill-quality-review.yml:44-46].
- **Score Threshold:** Requires an overall review score `>= 70` to pass [.github/workflows/skill-quality-review.yml:103,155].
- **Tool Failure Resilience:** If the Tessl CLI encounters a tool error (`VSTATUS == ERROR`), it issues a warning rather than failing the build, protecting against external service outages [.github/workflows/skill-quality-review.yml:145-154].

**Sources:** [.github/workflows/skill-quality-review.yml:1-185]()

---

## Skill Security Audit Workflow

The `.github/workflows/skill-security-audit.yml` workflow scans skill packages and agent definitions for security vulnerabilities using `engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py` [.github/workflows/skill-security-audit.yml:1-111].

```mermaid
graph TB
    subgraph "Workflow Trigger"
        PR_FILES["PR modifies engineering/, agents/, etc."]
        DETECT_MOD["detect-changes job<br/>Extracts unique skill directories"]
    end

    subgraph "Security Scanning"
        RUN_AUDITOR["Run skill_security_auditor.py --strict --json"]
        PARSE_FINDINGS["Parse findings (Critical, High, Info)"]
    end

    subgraph "Verdict & Actions"
        VERDICT_CHECK{Verdict?}
        V_PASS["PASS (✅) -> No blocking issues"]
        V_WARN["WARN (⚠️) -> High severity findings"]
        V_FAIL["FAIL (❌) -> Critical findings (OVERALL_EXIT = 1)"]
    end

    PR_FILES --> DETECT_MOD
    DETECT_MOD -->|Changed skills| RUN_AUDITOR
    RUN_AUDITOR --> PARSE_FINDINGS
    PARSE_FINDINGS --> VERDICT_CHECK
    VERDICT_CHECK --> V_PASS
    VERDICT_CHECK --> V_WARN
    VERDICT_CHECK --> V_FAIL
```

### Audit Rules and Checks
The underlying security scanner (`engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py`) evaluates scripts and markdown files for:
- **Command Injection:** Unsafe usage of `os.system()`, `os.popen()`, or `subprocess.run(..., shell=True)` [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:127-156].
- **Arbitrary Code Execution:** Dangerous evaluation functions like `eval()`, `exec()`, and dynamic imports [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:157-192].
- **Obfuscation:** Base64 decoding or suspicious byte manipulations [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:193-198].

**Sources:** [.github/workflows/skill-security-audit.yml:1-194](), [engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py:1-198]()

---

## PR Target Enforcement

The `.github/workflows/enforce-pr-target.yml` workflow enforces repository governance rules regarding branch targeting [.github/workflows/enforce-pr-target.yml:1-16].

### Rule Specification
- **Hard Rule:** All pull requests must target the `dev` branch [.github/workflows/enforce-pr-target.yml:46].
- **Allowed Exception:** Only `dev -> main` promotion pull requests are permitted to target `main` [.github/workflows/enforce-pr-target.yml:25-31].
- **Action on Violation:** Non-maintainer PRs targeting `main` directly are commented on and automatically closed [.github/workflows/enforce-pr-target.yml:40-73]. Maintainer PRs fail the status check and require manual retargeting [.github/workflows/enforce-pr-target.yml:33-41].

**Sources:** [.github/workflows/enforce-pr-target.yml:1-75]()

---

## Local Review and Security-Scan Commands

Developers can execute validation checks locally prior to committing code using local slash commands and scripts.

### 1. Local Review Suite (`/review`)
Runs standard linters, YAML validators, JSON schema checks, and Python syntax compilation over the repository.

### 2. Local Security Scan (`/security-scan`)
Executes `gitleaks` for secret detection and `safety` for Python dependency audits.

```bash
# Example local dependency audit
safety check --full-report --file requirements.txt

# Example local script help smoke test (Gate G8 equivalent)
python3 scripts/smoke_scripts.py
```

**Sources:** [.github/workflows/ci-quality-gate.yml:52-140](), [scripts/smoke_scripts.py:1-42]()

---

# Page: Automation and CI/CD

# Automation and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AUTOMATION_SETUP.md](.github/AUTOMATION_SETUP.md)
- [.github/WORKFLOW_KILLSWITCH](.github/WORKFLOW_KILLSWITCH)
- [.github/branch-protection-config.json](.github/branch-protection-config.json)
- [.github/commit-template.txt](.github/commit-template.txt)
- [.github/workflows/ci-quality-gate.yml](.github/workflows/ci-quality-gate.yml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/pr-issue-auto-close.yml](.github/workflows/pr-issue-auto-close.yml)
- [.github/workflows/smart-sync.yml](.github/workflows/smart-sync.yml)
- [.github/workflows/sync-codex-skills.yml](.github/workflows/sync-codex-skills.yml)
- [.yamllintignore](.yamllintignore)
- [scripts/check_plugin_json.py](scripts/check_plugin_json.py)
- [scripts/openclaw-install.sh](scripts/openclaw-install.sh)
- [scripts/sync-codex-skills.py](scripts/sync-codex-skills.py)
- [scripts/sync-gemini-skills.py](scripts/sync-gemini-skills.py)
- [scripts/sync-hermes-skills.py](scripts/sync-hermes-skills.py)
- [scripts/sync-vibe-skills.py](scripts/sync-vibe-skills.py)
- [scripts/sync_skill_bundles.py](scripts/sync_skill_bundles.py)

</details>



## Purpose and Scope
This page documents the automation infrastructure that enforces quality standards, manages pull request workflows, synchronizes project state across GitHub systems, and maintains external tool integrations. The automation layer implements continuous integration, automated code review, intelligent issue management, and Codex skill synchronization through production GitHub workflows and an emergency kill switch mechanism.

For local quality enforcement, see [Repository Validation Scripts](#5.2). For standards enforced by these workflows, see [Standards Library](#5.1).

Sources: [.github/AUTOMATION_SETUP.md:1-325](), [.github/workflows/ci-quality-gate.yml:1-164](), [.github/workflows/sync-codex-skills.yml:1-89]()

---

## Workflow Architecture and Execution Model
The automation system consists of 6 core workflows organized into quality enforcement, code review, project management, and repository synchronization. Each workflow includes safety mechanisms and operates under least privilege principles.

Title: "Workflow Trigger and Execution Pipeline"
```mermaid
graph TB
    subgraph "Trigger Events"
        PR_OPEN["pull_request<br/>opened, synchronize, reopened"]
        PR_MERGE["pull_request<br/>closed + merged"]
        ISSUE_CHANGE["issues<br/>labeled, closed, reopened"]
        PUSH_MAIN["push<br/>paths: **/SKILL.md, sync-codex-skills.py"]
        MANUAL["workflow_dispatch<br/>manual trigger"]
        MENTION["@claude mention<br/>in issue/PR"]
    end
    
    subgraph "Safety Layer"
        KILLSWITCH[".github/WORKFLOW_KILLSWITCH<br/>STATUS: ENABLED/DISABLED"]
        RATE_LIMIT["Rate Limit Check<br/>gh api rate_limit"]
        BYPASS["Bypass Detection<br/>[EMERGENCY], skip-review label"]
        CONCURRENCY["concurrency<br/>cancel-in-progress: true"]
    end
    
    subgraph "Workflows"
        CI_GATE["ci-quality-gate.yml<br/>quality job"]
        CLAUDE_REVIEW["claude-code-review.yml<br/>claude-review job"]
        CLAUDE_CODE["claude.yml<br/>claude job"]
        AUTO_CLOSE["pr-issue-auto-close.yml<br/>close-linked-issues job"]
        SMART_SYNC["smart-sync.yml<br/>determine-direction & sync jobs"]
        CODEX_SYNC["sync-codex-skills.yml<br/>sync job"]
    end
    
    subgraph "Execution & Scripts"
        CHECKOUT["actions/checkout@v4"]
        SETUP_PY["setup-python@v5 (Python 3.11)"]
        SCRIPT_EXEC["scripts/sync-codex-skills.py<br/>scripts/check_plugin_json.py"]
    end
    
    PR_OPEN --> KILLSWITCH
    PR_MERGE --> KILLSWITCH
    ISSUE_CHANGE --> KILLSWITCH
    PUSH_MAIN --> KILLSWITCH
    MANUAL --> KILLSWITCH
    MENTION --> KILLSWITCH
    
    KILLSWITCH --> CONCURRENCY
    CONCURRENCY --> BYPASS
    BYPASS --> RATE_LIMIT
    
    RATE_LIMIT --> CI_GATE
    RATE_LIMIT --> CLAUDE_REVIEW
    RATE_LIMIT --> CLAUDE_CODE
    RATE_LIMIT --> AUTO_CLOSE
    RATE_LIMIT --> SMART_SYNC
    RATE_LIMIT --> CODEX_SYNC
    
    CODEX_SYNC --> CHECKOUT
    CHECKOUT --> SETUP_PY
    SETUP_PY --> SCRIPT_EXEC
```
Sources: [.github/workflows/ci-quality-gate.yml:1-164](), [.github/workflows/sync-codex-skills.yml:1-89](), [.github/workflows/pr-issue-auto-close.yml:1-200]()

---

## GitHub Workflows Detailed Reference

### 1. `ci-quality-gate.yml` — Continuous Integration Quality Gate
Enforces code quality standards across the codebase through linting, validation, syntax compilation, and dependency checks [.github/workflows/ci-quality-gate.yml:1-164](). It triggers on `pull_request` (`opened`, `synchronize`, `reopened`, `ready_for_review`), `workflow_dispatch`, and `repository_dispatch` (`ci-quality`) [.github/workflows/ci-quality-gate.yml:4-13]().

- **Ref Resolution**: Dynamically resolves target commit SHA or branch ref depending on event source [.github/workflows/ci-quality-gate.yml:27-39]().
- **Validation Gates**: Runs YAML linting, GitHub workflow schema validation via `check-jsonschema==0.28.4`, Python syntax compilation across all domains (`python -m compileall`), `scripts/check_plugin_json.py`, `scripts/check_skill_names.py`, path-existence linter (gate G1), frontmatter YAML validator (gate G10), dual-publish drift guard (gate G4), retired model identifier lint (gate G7), script `--help` smoke gate (gate G8), and counter derivation check (gate G3) [.github/workflows/ci-quality-gate.yml:52-140]().
- **Security Audit**: Runs `safety==3.2.4` vulnerability checks on all `requirements*.txt` files [.github/workflows/ci-quality-gate.yml:141-155]().

Sources: [.github/workflows/ci-quality-gate.yml:1-164]()

### 2. `sync-codex-skills.yml` — OpenAI Codex Symlink Synchronization
Automates the synchronization of skill packages for OpenAI Codex compatibility [.github/workflows/sync-codex-skills.yml:1-89]().

- **Triggers**: Pushes to `main` or `dev` affecting any `**/SKILL.md` or `scripts/sync-codex-skills.py`, and `workflow_dispatch` with a `dry_run` boolean input [.github/workflows/sync-codex-skills.yml:4-18]().
- **Implementation**: Runs `scripts/sync-codex-skills.py` with `--verbose` and `--validate` (or `--dry-run`) using the `PROJECTS_TOKEN` secret [.github/workflows/sync-codex-skills.yml:38-46]().
- **Auto-Commit**: If changes are detected in `.codex/` on a non-main branch (`dev`), `stefanzweifel/git-auto-commit-action@v5` automatically commits changes under `github-actions[bot]` [.github/workflows/sync-codex-skills.yml:48-66](). If drift occurs on `main`, a workflow warning is issued [.github/workflows/sync-codex-skills.yml:67-71]().

Title: "Codex Skills Synchronization Pipeline"
```mermaid
graph TB
    subgraph "Trigger & Checkout"
        PUSH["push: **/SKILL.md, scripts/sync-codex-skills.py<br/>branches: main, dev"]
        CHECKOUT_CODEX["actions/checkout@v4<br/>token: secrets.PROJECTS_TOKEN"]
        SETUP_PY_CODEX["setup-python@v5 (Python 3.11)"]
    end
    
    subgraph "Execution"
        RUN_SYNC["python scripts/sync-codex-skills.py<br/>--verbose --validate"]
        DIFF_CHECK["git diff --quiet .codex/"]
    end
    
    subgraph "Outcome"
        AUTO_COMMIT["stefanzweifel/git-auto-commit-action@v5<br/>Commit to dev branch"]
        WARN_MAIN["echo ::warning::Drift on main"]
        SUMMARY_GEN["Generate Step Summary<br/>.codex/skills-index.json"]
    end
    
    PUSH --> CHECKOUT_CODEX
    CHECKOUT_CODEX --> SETUP_PY_CODEX
    SETUP_PY_CODEX --> RUN_SYNC
    RUN_SYNC --> DIFF_CHECK
    DIFF_CHECK -->|has_changes=true & dev| AUTO_COMMIT
    DIFF_CHECK -->|has_changes=true & main| WARN_MAIN
    DIFF_CHECK --> SUMMARY_GEN
```
Sources: [.github/workflows/sync-codex-skills.yml:1-89](), [scripts/sync-codex-skills.py:1-162]()

### 3. `claude-code-review.yml` and `claude.yml` — Automated Code Review & Assistance
Handles automated PR reviews and on-demand `@claude` interactions [.github/workflows/claude-code-review.yml:1-142](), [.github/workflows/claude.yml:1-49]().
- **Bypass Mechanisms**: Skips automated review if PR title contains `[EMERGENCY]`, `[SKIP REVIEW]`, `[HOTFIX]`, or if PR labels include `emergency`, `skip-review`, `hotfix` [.github/workflows/claude-code-review.yml:35-58]().
- **Tool Allowlist**: Restricts Claude execution to read-only GitHub CLI commands (`gh issue view:*`, `gh pr diff:*`, etc.) [.github/workflows/claude-code-review.yml:110-113]().

Sources: [.github/workflows/claude-code-review.yml:1-142](), [.github/workflows/claude.yml:1-49]()

### 4. `pr-issue-auto-close.yml` — Automatic Issue Closure on PR Merge
Closes linked issues when a pull request is merged [.github/workflows/pr-issue-auto-close.yml:1-200]().
- **Extraction**: Uses `actions/github-script@v7` with regex patterns (`fix|fixes|close|closes|resolve|resolves #123`) across PR body, title, and commit messages [.github/workflows/pr-issue-auto-close.yml:33-84]().
- **Board Update**: Adds `status: done` and removes `status: in-progress` / `status: in-review` labels [.github/workflows/pr-issue-auto-close.yml:143-182]().

Sources: [.github/workflows/pr-issue-auto-close.yml:1-200]()

### 5. `smart-sync.yml` — Bidirectional State Synchronization
Synchronizes issues and project board status columns [.github/workflows/smart-sync.yml:1-390]().
- **Rate-Limit Circuit Breaker**: Queries `gh api rate_limit` and requires at least 50 remaining calls for REST and GraphQL resources before proceeding [.github/workflows/smart-sync.yml:80-100]().
- **Debouncing**: Applies a 10-second `sleep` delay to prevent event storms [.github/workflows/smart-sync.yml:105-119]().

Sources: [.github/workflows/smart-sync.yml:1-390]()

---

## Emergency Controls: `WORKFLOW_KILLSWITCH`
The `.github/WORKFLOW_KILLSWITCH` file serves as a global emergency kill switch [.github/WORKFLOW_KILLSWITCH:1](). When set to `STATUS: DISABLED`, all dependent workflows immediately exit before running execution steps [.github/workflows/pr-issue-auto-close.yml:23-31](), [.github/workflows/claude-code-review.yml:26-34](), [.github/workflows/smart-sync.yml:30-38]().

Sources: [.github/WORKFLOW_KILLSWITCH:1](), [.github/workflows/pr-issue-auto-close.yml:23-31]()

---

## Branch Protection and Rate-Limit Circuit Breakers
- **Branch Protection Configuration**: Defined in [.github/branch-protection-config.json:1-17](), enforcing required status checks (`claude-review`), strict up-to-date checks, conversation resolution, and disabled force-pushes/deletions.
- **Circuit Breakers**: Implemented in [.github/workflows/smart-sync.yml:80-100](), halting execution if GitHub API quota falls below 50 remaining requests.

Sources: [.github/branch-protection-config.json:1-17](), [.github/workflows/smart-sync.yml:80-100]()

---

# Page: Distribution and Multi-Tool Support

# Distribution and Multi-Tool Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/custom-gpts.md](docs/custom-gpts.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/integrations.md](docs/integrations.md)
- [docs/llms-full.txt](docs/llms-full.txt)
- [docs/llms.txt](docs/llms.txt)
- [docs/overrides/404.html](docs/overrides/404.html)
- [docs/overrides/main.html](docs/overrides/main.html)
- [docs/overrides/partials/announce.html](docs/overrides/partials/announce.html)
- [docs/overrides/partials/copyright.html](docs/overrides/partials/copyright.html)
- [docs/plugins/index.md](docs/plugins/index.md)
- [docs/skills/engineering-team/senior-computer-vision.md](docs/skills/engineering-team/senior-computer-vision.md)
- [docs/skills/engineering-team/senior-data-engineer.md](docs/skills/engineering-team/senior-data-engineer.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [docs/skills/index.md](docs/skills/index.md)
- [docs/skills/project-management/scrum-master.md](docs/skills/project-management/scrum-master.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [engineering-team/skills/senior-computer-vision/SKILL.md](engineering-team/skills/senior-computer-vision/SKILL.md)
- [engineering-team/skills/senior-data-engineer/SKILL.md](engineering-team/skills/senior-data-engineer/SKILL.md)
- [mkdocs.yml](mkdocs.yml)
- [project-management/skills/scrum-master/SKILL.md](project-management/skills/scrum-master/SKILL.md)

</details>



This page provides a high-level overview of how the Claude Skills library reaches 13 distinct AI coding platforms [README.md:1-10](). The repository bridges modular authoring formats (`SKILL.md` playbooks, Python stdlib tools, and reference docs) to native registries, offline mirror trees, automated conversion scripts, a full documentation portal, and an audit-driven growth roadmap [CLAUDE.md:1-10](). 

This is a parent page. For deep technical details, implementation specifics, and configuration files, please refer to the following child pages:
- [Marketplace and Plugin Registry](#6.1) — Plugin manifest structures, schema requirements, and domain bundles.
- [Multi-Tool Sync and Conversion](#6.2) — Mirror trees, sync scripts, and conversion toolchains for Cursor, Aider, Windsurf, and other agents.
- [Documentation Site](#6.3) — MkDocs Material configuration, `docs/` tree structure, and site generation pipelines.
- [Growth Strategy and Roadmap](#6.4) — Catalog scaling trajectory, automated audit pipelines, and token optimization goals.

---

## 6.1. Marketplace and Plugin Registry

The repository operates as a multi-platform registry where skills are organized into domain bundles and standalone packages [.claude-plugin/marketplace.json:1-144](). The marketplace manifest (`.claude-plugin/marketplace.json`) defines metadata, authorship, categories, and relative paths for all 99 plugins [.claude-plugin/marketplace.json:1-144](). Similarly, Codex and other platforms consume per-plugin `.json` manifests [.codex-plugin/plugin.json]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_REG[""Marketplace Registry & Bundles""]
        NL_MANIFEST[""Per-Plugin Manifests""]
    end

    subgraph "Code Entity Space"
        CE_MARKETPLACE["".claude-plugin/marketplace.json""]
        CE_CODEX["".codex-plugin/plugin.json""]
        CE_PLUGINS[""plugins[] array metadata""]
    end

    NL_REG --> CE_MARKETPLACE
    CE_MARKETPLACE --> CE_PLUGINS
    NL_MANIFEST --> CE_CODEX

    classDef default fill:#f5f0ec,stroke:#57534e,stroke-width:1px,color:#1c1917;
```

For detailed marketplace configuration, schema validation rules, and bundle layouts, see [Marketplace and Plugin Registry](#6.1).

Sources: [.claude-plugin/marketplace.json:1-144](), [README.md:12-33]()

---

## 6.2. Multi-Tool Sync and Conversion

To support 13 distinct AI coding tools, the repository maintains pre-generated mirror trees (`.codex/`, `.gemini/`, `.hermes/`, `.vibe/`) alongside deterministic sync and conversion scripts [README.md:1-10](). Utilities such as `scripts/convert.sh` and `scripts/install.sh` translate canonical `SKILL.md` structures into platform-native formats (such as Cursor `.mdc` files or Aider `CONVENTIONS.md` rules) [README.md:111-123]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_MIRROR[""Platform Mirror Trees""]
        NL_CONVERT[""Conversion & Install Scripts""]
    end

    subgraph "Code Entity Space"
        CE_CODEX_DIR["".codex/skills-index.json""]
        CE_GEMINI_DIR["".gemini/skills-index.json""]
        CE_SCRIPTS[""scripts/convert.sh & scripts/install.sh""]
    end

    NL_MIRROR --> CE_CODEX_DIR
    NL_MIRROR --> CE_GEMINI_DIR
    NL_CONVERT --> CE_SCRIPTS

    classDef default fill:#f5f0ec,stroke:#57534e,stroke-width:1px,color:#1c1917;
```

For full setup instructions, mirror tree layouts, and per-tool installation targets, see [Multi-Tool Sync and Conversion](#6.2).

Sources: [README.md:1-10](), [docs/getting-started.md:105-180]()

---

## 6.3. Documentation Site

The repository publishes a documentation site built with MkDocs Material and styled using the custom "Clay" design system [mkdocs.yml:1-87](). The `docs/` tree hosts guides, domain overviews, and reference pages generated via `scripts/generate-docs.py` [mkdocs.yml:1-129](). It also emits LLM-friendly endpoints like `llms.txt` and `llms-full.txt` for agent ingestion [mkdocs.yml]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_DOCS[""Documentation Source Tree""]
        NL_CONFIG[""Site Theme & Generation""]
    end

    subgraph "Code Entity Space"
        CE_MKDOCS[""mkdocs.yml""]
        CE_CSS[""docs/stylesheets/extra.css""]
        CE_GEN[""scripts/generate-docs.py""]
    end

    NL_DOCS --> CE_MKDOCS
    NL_CONFIG --> CE_CSS
    NL_CONFIG --> CE_GEN

    classDef default fill:#f5f0ec,stroke:#57534e,stroke-width:1px,color:#1c1917;
```

For details on the documentation architecture, theme overrides, and generator scripts, see [Documentation Site](#6.3).

Sources: [mkdocs.yml:1-129](), [docs/stylesheets/extra.css:1-17]()

---

## 6.4. Growth Strategy and Roadmap

The catalog expands through an audit-driven pipeline that tracks headline counters (skills, Python tools, reference guides, agents, and slash commands) [CLAUDE.md:1-10](). The roadmap prioritizes rigorous quality gates, orchestration-layer scaling, and strict token optimization protocols to maintain efficiency across all integrated platforms [CLAUDE.md]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_ROADMAP[""Growth Trajectory & Audit Pipelines""]
        NL_METRICS[""Token Optimization & Counters""]
    end

    subgraph "Code Entity Space"
        CE_DERIVE[""scripts/derive_counters.py""]
        CE_CHANGELOG[""CHANGELOG.md""]
    end

    NL_ROADMAP --> CE_CHANGELOG
    NL_METRICS --> CE_DERIVE

    classDef default fill:#f5f0ec,stroke:#57534e,stroke-width:1px,color:#1c1917;
```

For roadmap phases, audit criteria, and token efficiency targets, see [Growth Strategy and Roadmap](#6.4).

Sources: [CLAUDE.md:1-10](), [CHANGELOG.md:1-40]()

---

# Page: Marketplace and Plugin Registry

# Marketplace and Plugin Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [STORE.md](STORE.md)
- [business-growth/.claude-plugin/plugin.json](business-growth/.claude-plugin/plugin.json)
- [c-level-advisor/.claude-plugin/plugin.json](c-level-advisor/.claude-plugin/plugin.json)
- [c-level-advisor/CLAUDE.md](c-level-advisor/CLAUDE.md)
- [c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md](c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [engineering-team/.claude-plugin/plugin.json](engineering-team/.claude-plugin/plugin.json)
- [engineering/.claude-plugin/plugin.json](engineering/.claude-plugin/plugin.json)
- [engineering/llm-cost-optimizer/.claude-plugin/plugin.json](engineering/llm-cost-optimizer/.claude-plugin/plugin.json)
- [engineering/prompt-governance/.claude-plugin/plugin.json](engineering/prompt-governance/.claude-plugin/plugin.json)
- [finance/.claude-plugin/plugin.json](finance/.claude-plugin/plugin.json)
- [finance/business-investment-advisor/.claude-plugin/plugin.json](finance/business-investment-advisor/.claude-plugin/plugin.json)
- [marketing-skill/.claude-plugin/plugin.json](marketing-skill/.claude-plugin/plugin.json)
- [marketing-skill/video-content-strategist/.claude-plugin/plugin.json](marketing-skill/video-content-strategist/.claude-plugin/plugin.json)
- [mkdocs.yml](mkdocs.yml)
- [product-team/.claude-plugin/plugin.json](product-team/.claude-plugin/plugin.json)
- [project-management/.claude-plugin/plugin.json](project-management/.claude-plugin/plugin.json)
- [ra-qm-team/.claude-plugin/plugin.json](ra-qm-team/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This section explains the marketplace and plugin registry architecture of the Claude Skills repository. The repository provides distribution manifests (`.claude-plugin/marketplace.json`, `.codex-plugin/plugin.json`), per-plugin manifest schemas (`plugin.json`), domain bundle vs. standalone package routing, and human-readable catalog listings (`STORE.md`). These mechanisms allow 388 production-ready skills across 20 domains to be published and installed across Claude Code, OpenAI Codex, and 11 other coding tools [.claude-plugin/marketplace.json:1-13](), [README.md:1-10](), [CLAUde.md:1-10]().

Sources: [.claude-plugin/marketplace.json:1-13](), [README.md:1-10](), [CLAUDE.md:1-10]()

---

## `.claude-plugin/marketplace.json` Schema and Registry

The central marketplace manifest for Claude Code is stored at `.claude-plugin/marketplace.json`. It defines repository metadata, owner details, aggregated headline counters, and the `plugins[]` array mapping all available domain bundles and standalone packages [.claude-plugin/marketplace.json:1-14]().

### Manifest Schema Structure

```json
{
  "name": "claude-code-skills",
  "owner": {
    "name": "Alireza Rezvani",
    "url": "https://alirezarezvani.com"
  },
  "description": "...",
  "homepage": "https://github.com/alirezarezvani/claude-skills",
  "repository": "https://github.com/alirezarezvani/claude-skills",
  "metadata": {
    "description": "...",
    "version": "2.12.0"
  },
  "plugins": [
    {
      "name": "marketing-skills",
      "source": "./marketing-skill",
      "description": "...",
      "version": "2.9.0",
      "author": { "name": "Alireza Rezvani" },
      "keywords": ["marketing", "seo", ...],
      "category": "marketing"
    }
  ]
}
```

### Diagram: Natural Language Space to Code Entity Space (`marketplace.json` resolution)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_REQ[""User requests domain bundle or individual skill via /plugin install""]
    end

    subgraph "CodeEntitySpace"
        CLI_PARSER[""Claude Code Plugin Runtime (cli/plugin.py)""]
        MARKETPLACE_JSON[""".claude-plugin/marketplace.json""]
        CHECK_PLUGIN[""scripts/check_plugin_json.py""]
        DERIVE_COUNTERS[""scripts/derive_counters.py""]
        PLUGIN_DIR[""Plugin Source Tree (e.g. ./marketing-skill/.claude-plugin/plugin.json)""]
    end

    NL_REQ --> CLI_PARSER
    CLI_PARSER --> MARKETPLACE_JSON
    MARKETPLACE_JSON -->|Validates Schema| CHECK_PLUGIN
    MARKETPLACE_JSON -->|Synchronizes Counters| DERIVE_COUNTERS
    MARKETPLACE_JSON -->|Resolves Source Path| PLUGIN_DIR
```

Sources: [.claude-plugin/marketplace.json:1-144](), [CLAUDE.md:1-15]()

---

## Codex Plugin Registry (`.codex-plugin/plugin.json`)

For OpenAI Codex and related tooling, the repository maintains parallel indexing structures. While Codex utilizes runtime skill discovery via `.codex/skills-index.json`, plugin distribution configurations are mirrored to accommodate Codex CLI requirements [.codex/skills-index.json:1-15](), [README.md:1-10]().

### Codex Index Structure

The skills index maps individual skill absolute/relative file paths and categories for Codex consumers:
- `version`: Protocol version string (`1.0.0`) [.codex/skills-index.json:1-3]()
- `name`: Repository package identifier (`claude-code-skills`) [.codex/skills-index.json:1-3]()
- `skills[]`: Flat array of skill definitions containing `name`, `source`, `category`, and `description` [.codex/skills-index.json:7-15]()

Sources: [.codex/skills-index.json:1-15](), [README.md:1-10]()

---

## Per-Plugin `plugin.json` Schema Requirements

Every individual domain plugin directory contains a nested `.claude-plugin/plugin.json` manifest (e.g., `engineering-team/.claude-plugin/plugin.json` and `product-team/.claude-plugin/plugin.json`) [engineering-team/.claude-plugin/plugin.json:1-13](), [product-team/.claude-plugin/plugin.json:1-15]().

### Required Manifest Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `name` | string | Unique plugin installation identifier | `engineering-skills`, `product-skills` [engineering-team/.claude-plugin/plugin.json:2](), [product-team/.claude-plugin/plugin.json:2]() |
| `description` | string | Comprehensive summary of bundled skills, tools, and orchestration features | See `engineering-team/.claude-plugin/plugin.json:3` |
| `version` | string | Semantic version string | `2.9.0`, `2.11.1` [engineering-team/.claude-plugin/plugin.json:4](), [product-team/.claude-plugin/plugin.json:4]() |
| `author` | object | Author object with `name` and optional `url` | `{"name": "Alireza Rezvani", ...}` [engineering-team/.claude-plugin/plugin.json:5-8]() |
| `homepage` | string | URL pointing to domain documentation | [engineering-team/.claude-plugin/plugin.json:9]() |
| `repository` | string | Main repository URL | [engineering-team/.claude-plugin/plugin.json:10]() |
| `license` | string | SPDX license identifier | `MIT` [engineering-team/.claude-plugin/plugin.json:11]() |
| `skills` | array | Array of relative skill paths included in plugin | `["./skills"]` [engineering-team/.claude-plugin/plugin.json:12]() |

### Strict Schema Enforcement and Sidecars

Claude Code's manifest validator strictly rejects unrecognized keys (issue #954) [CHANGELOG.md:40-52](). Extended provenance blocks (such as custom `source` or authoring notes) are stored in separate sidecars like `.claude-plugin/authoring-notes.json` rather than embedded in `plugin.json`, ensuring compliance with `scripts/check_plugin_json.py` [CHANGELOG.md:40-52]().

Sources: [engineering-team/.claude-plugin/plugin.json:1-13](), [product-team/.claude-plugin/plugin.json:1-15](), [CHANGELOG.md:40-52]()

---

## Domain Bundles vs Standalone Packages

The registry distinguishes between two distribution modalities: **Domain Bundles** and **Standalone Packages**.

### Comparison Table

| Attribute | Domain Bundles | Standalone Packages |
|-----------|----------------|---------------------|
| **Scope** | Aggregates an entire domain directory (e.g. `./engineering-team`, `./marketing-skill`) [.claude-plugin/marketplace.json:15-40]() | Targets a single specific skill or specialized agent sub-plugin |
| **Manifest Source** | `./engineering-team` | `./marketing-skill/content-creator` [.claude-plugin/marketplace.json:78-87]() |
| **Use Case** | Installing broad domain expertise (e.g., all 32 engineering skills) [engineering-team/.claude-plugin/plugin.json:3]() | Installing isolated atomic capabilities (e.g. `skill-security-auditor`) [README.md:83-87]() |
| **Registry Mapping** | Mapped as primary plugin entries in `marketplace.json` | Exposed individually for targeted dependency deployment |

Sources: [.claude-plugin/marketplace.json:15-87](), [README.md:70-87](), [engineering-team/.claude-plugin/plugin.json:1-13]()

---

## `STORE.md` Listings and Marketplace Synchronization

`STORE.md` serves as the human-readable directory listing of all available plugins, agents, and slash commands across the repository.

### Synchronization Data Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DEV_CHANGES[""Developer adds/updates skill or agent package""]
    end

    subgraph "CodeEntitySpace"
        TREE_SCAN[""Directory Tree Scan""]
        DERIVE_SCRIPT[""scripts/derive_counters.py""]
        MARKETPLACE_JSON[""".claude-plugin/marketplace.json""]
        STORE_MD[""STORE.md Listing""]
        CHECK_VALIDATORS[""scripts/check_plugin_json.py & CI Gates""]
    end

    DEV_CHANGES --> TREE_SCAN
    TREE_SCAN --> DERIVE_SCRIPT
    DERIVE_SCRIPT -->|Updates Headline Counters| MARKETPLACE_JSON
    DERIVE_SCRIPT -->|Synchronizes Catalog| STORE_MD
    MARKETPLACE_JSON --> CHECK_VALIDATORS
    STORE_MD --> CHECK_VALIDATORS
```

### Automated Validation Checks

To prevent version drift between file trees and registry manifests, CI validation scripts enforce strict constraints:
- `scripts/derive_counters.py --check`: Verifies that headline skill, tool, reference, agent, and command counters match the physical repository tree [CLAUDE.md:5-10]().
- `scripts/check_plugin_json.py`: Validates all `.claude-plugin/plugin.json` and marketplace schemas against unexpected keys [CHANGELOG.md:40-52]().

Sources: [STORE.md](), [CLAUDE.md:5-10](), [CHANGELOG.md:40-52]()

---

# Page: Multi-Tool Sync and Conversion

# Multi-Tool Sync and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/skills/andreessen/SKILL.md](.gemini/skills/andreessen/SKILL.md)
- [.gemini/skills/claude-coach/SKILL.md](.gemini/skills/claude-coach/SKILL.md)
- [.gemini/skills/cmd-code-to-prd/SKILL.md](.gemini/skills/cmd-code-to-prd/SKILL.md)
- [.gemini/skills/code-to-prd/SKILL.md](.gemini/skills/code-to-prd/SKILL.md)
- [.gemini/skills/plugin-audit/SKILL.md](.gemini/skills/plugin-audit/SKILL.md)
- [.gemini/skills/universal-scraping-architect/SKILL.md](.gemini/skills/universal-scraping-architect/SKILL.md)
- [.github/workflows/sync-codex-skills.yml](.github/workflows/sync-codex-skills.yml)
- [.gitignore](.gitignore)
- [agent-launcher/PUBLISH-CLAWHUB.md](agent-launcher/PUBLISH-CLAWHUB.md)
- [agent-launcher/skills/agent-launcher-orchestrator/README.md](agent-launcher/skills/agent-launcher-orchestrator/README.md)
- [agent-launcher/skills/agent-launcher-orchestrator/SKILL.md](agent-launcher/skills/agent-launcher-orchestrator/SKILL.md)
- [agent-launcher/skills/grade-iterate/README.md](agent-launcher/skills/grade-iterate/README.md)
- [agent-launcher/skills/grade-iterate/SKILL.md](agent-launcher/skills/grade-iterate/SKILL.md)
- [agent-launcher/skills/interview/README.md](agent-launcher/skills/interview/README.md)
- [agent-launcher/skills/interview/SKILL.md](agent-launcher/skills/interview/SKILL.md)
- [agent-launcher/skills/run-without-you/README.md](agent-launcher/skills/run-without-you/README.md)
- [agent-launcher/skills/run-without-you/SKILL.md](agent-launcher/skills/run-without-you/SKILL.md)
- [agent-launcher/skills/stage-launch/SKILL.md](agent-launcher/skills/stage-launch/SKILL.md)
- [agent-launcher/skills/wrap-up/SKILL.md](agent-launcher/skills/wrap-up/SKILL.md)
- [engineering/universal-scraping-architect/.claude-plugin/plugin.json](engineering/universal-scraping-architect/.claude-plugin/plugin.json)
- [engineering/universal-scraping-architect/skills/universal-scraping-architect/SKILL.md](engineering/universal-scraping-architect/skills/universal-scraping-architect/SKILL.md)
- [engineering/universal-scraping-architect/skills/universal-scraping-architect/references/firecrawl-technical-guide.md](engineering/universal-scraping-architect/skills/universal-scraping-architect/references/firecrawl-technical-guide.md)
- [engineering/universal-scraping-architect/skills/universal-scraping-architect/references/local-extraction-patterns.md](engineering/universal-scraping-architect/skills/universal-scraping-architect/references/local-extraction-patterns.md)
- [engineering/universal-scraping-architect/skills/universal-scraping-architect/references/scraping-ethics-security.md](engineering/universal-scraping-architect/skills/universal-scraping-architect/references/scraping-ethics-security.md)
- [engineering/universal-scraping-architect/skills/universal-scraping-architect/requirements.txt](engineering/universal-scraping-architect/skills/universal-scraping-architect/requirements.txt)
- [engineering/universal-scraping-architect/skills/universal-scraping-architect/scripts/firecrawl_example.py](engineering/universal-scraping-architect/skills/universal-scraping-architect/scripts/firecrawl_example.py)
- [engineering/universal-scraping-architect/skills/universal-scraping-architect/scripts/local_bs4_example.py](engineering/universal-scraping-architect/skills/universal-scraping-architect/scripts/local_bs4_example.py)
- [productivity/andreessen/skills/andreessen/README.md](productivity/andreessen/skills/andreessen/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-codex-skills.py](scripts/sync-codex-skills.py)
- [scripts/sync-gemini-skills.py](scripts/sync-gemini-skills.py)
- [scripts/sync-hermes-skills.py](scripts/sync-hermes-skills.py)
- [scripts/sync-vibe-skills.py](scripts/sync-vibe-skills.py)

</details>



## Purpose and Scope

This document specifies the multi-tool synchronization and conversion subsystems of the Claude Skills repository. The repository maintains interoperability across 13 distinct AI coding assistants and agent runtimes by providing automated sync scripts for mirror trees (`.codex/`, `.gemini/`, `.hermes/`, `.vibe/`) and format conversion/installation utilities (`scripts/convert.sh`, `scripts/install.sh`) `[scripts/sync-codex-skills.py:3-11](), [scripts/sync-hermes-skills.py:3-21](), [scripts/convert.sh:1-7](), [scripts/install.sh:1-7]()`. 

The synchronization framework maps standardized skill packages (`SKILL.md` with YAML frontmatter) into target environments without duplicating raw content, utilizing directory symlinks and metadata indexes (`.codex/skills-index.json`).

Sources: `[scripts/sync-codex-skills.py:1-11]()`, `[scripts/sync-hermes-skills.py:3-21]()`, `[scripts/convert.sh:1-7]()`, `[scripts/install.sh:1-7]()`

---

## Mirror Trees and Symlink Sync Engines

The repository implements automated sync engines that maintain mirror directory structures for external agent runtimes, specifically OpenAI Codex and Nous Research Hermes Agent `[scripts/sync-codex-skills.py:3-7](), [scripts/sync-hermes-skills.py:3-20]()`. Because these platforms adhere to the `agentskills.io` standard (`SKILL.md` with YAML frontmatter), the synchronization scripts do not require format translation; instead, they construct structured symlink farms `[scripts/sync-hermes-skills.py:9-11]()`.

### Codex and Hermes Sync Implementation

The sync scripts (`scripts/sync-codex-skills.py` and `scripts/sync-hermes-skills.py`) execute a deterministic domain scan across registered domain dictionaries `[scripts/sync-codex-skills.py:21-95](), [scripts/sync-hermes-skills.py:36-55]()`. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User / CI Workflow Request"] --> B["Sync Execution Command"]
    end
    subgraph "Code Entity Space"
        B --> C["find_skills(repo_root) in sync-codex-skills.py"]
        C --> D["SKILL_DOMAINS Dict Iteration"]
        D --> E["extract_skill_description(skill_md)"]
        E --> F["Generate .codex/skills-index.json"]
        B --> G["discover_skills(repo_root, domains) in sync-hermes-skills.py"]
        G --> H["Read YAML Frontmatter via read_frontmatter()"]
        H --> I["Create Symlinks in ~/.hermes/skills/claude-skills/"]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for Codex and Hermes skill synchronization.*

The discovery engine (`find_skills`) supports three distinct directory layouts across domain modules `[scripts/sync-codex-skills.py:98-116]()`:
1. **Flat-domain pattern:** `<domain>/skills/<name>/SKILL.md`
2. **Legacy pattern:** `<domain>/<name>/SKILL.md`
3. **Nested plugin pattern:** `<domain>/<plugin>/skills/<name>/SKILL.md`

Discovered paths are deduplicated against a `seen_paths` set, preventing duplicate entries when internal plugin structures overlap `[scripts/sync-codex-skills.py:117-137]()`. 

Continuous integration automation (`.github/workflows/sync-codex-skills.yml`) monitors changes to `**/SKILL.md` and `scripts/sync-codex-skills.py`, executing the synchronization script under dry-run or validation modes on every push `[.github/workflows/sync-codex-skills.yml:1-46]()`.

Sources: `[scripts/sync-codex-skills.py:21-162]`, `[scripts/sync-hermes-skills.py:36-128]`, `[.github/workflows/sync-codex-skills.yml:1-90]`

---

## Conversion Pipeline (`convert.sh`)

For platforms that do not natively consume multi-file skill directories or standard Markdown frontmatter, the repository provides `scripts/convert.sh` `[scripts/convert.sh:1-7]()`. This Bash utility processes core skill files into platform-specific rule files (e.g., Cursor `.mdc` files, Aider `CONVENTIONS.md`, or flat tool bundles) `[scripts/install.sh:247-268]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        J["Convert Command Execution"] --> K["Parse Tool Arguments"]
    end
    subgraph "Code Entity Space"
        K --> L["init_count_vars()"]
        L --> M["extract_frontmatter(file) via Awk Engine"]
        M --> N["yaml_unquote() & yaml_quote()"]
        N --> O["extract_body(file) via Awk Engine"]
        O --> P["copy_supporting_dirs(src, dst)"]
        P --> Q["append_aider_skill() / Flat Rule Generation"]
    end
    
    style J fill:#fff,stroke:#000,stroke-width:1px
    style K fill:#fff,stroke:#000,stroke-width:1px
    style L fill:#fff,stroke:#000,stroke-width:1px
    style M fill:#fff,stroke:#000,stroke-width:1px
    style N fill:#fff,stroke:#000,stroke-width:1px
    style O fill:#fff,stroke:#000,stroke-width:1px
    style P fill:#fff,stroke:#000,stroke-width:1px
    style Q fill:#fff,stroke:#000,stroke-width:1px
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for the `convert.sh` text parsing pipeline.*

### Frontmatter Extraction Engine

The conversion pipeline relies on an embedded `awk` script inside `extract_frontmatter()` to parse YAML headers without external Python or Node.js dependencies `[scripts/convert.sh:147-249]`. The parser handles quoted strings, escaped characters, multi-line block descriptions (`>` or `|`), and trims whitespace prior to exporting shell variables `[scripts/convert.sh:157-247]`.

Supported target tools in `convert.sh` and `install.sh` include:
* **Cursor:** Converts skills into flat `.mdc` rule files residing in `.cursor/rules/` `[scripts/install.sh:251-253]()`.
* **Aider:** Aggregates repository rules into a consolidated `CONVENTIONS.md` file `[scripts/install.sh:157-179, 254-256]()`.
* **Windsurf, OpenCode, Augment:** Copies structured skill bundles into tool-specific configuration hierarchies under `.tool/skills/` `[scripts/install.sh:181-207, 260-268]()`.
* **Antigravity:** Installs complete skill directory trees into `~/.gemini/antigravity/skills/` `[scripts/install.sh:79-124, 247-250]()`.

Sources: `[scripts/convert.sh:1-294]`, `[scripts/install.sh:1-276]`

---

## Installation Automation (`install.sh`)

The `scripts/install.sh` script automates the deployment of converted artifacts from `integrations/` to active user projects or global IDE directories `[scripts/install.sh:1-7]`. 

### Installation Functions and Overwrite Guards

The installation script implements safety checks via `confirm_overwrite()`, prompting the user before deleting or overwriting pre-existing integration targets unless the `--force` flag is specified `[scripts/install.sh:56-69, 111-116, 141-147, 170-175, 193-199]()`. 

| Target Tool | Integration Output Path | Installation Handler Function |
|---|---|---|
| `antigravity` | `~/.gemini/antigravity/skills/` (or `--target`) | `install_antigravity()` `[scripts/install.sh:79-124]()` |
| `cursor` | `<target>/.cursor/rules/*.mdc` | `install_flat_rules_tool()` `[scripts/install.sh:126-155]()` |
| `aider` | `<target>/CONVENTIONS.md` | `install_aider()` `[scripts/install.sh:157-179]()` |
| `kilocode` | `<target>/.kilocode/rules/*.md` | `install_flat_rules_tool()` `[scripts/install.sh:126-155]()` |
| `windsurf` | `<target>/.windsurf/skills/` | `install_skill_bundle_tool()` `[scripts/install.sh:181-207]()` |
| `opencode` | `<target>/.opencode/skills/` | `install_skill_bundle_tool()` `[scripts/install.sh:181-207]()` |
| `augment` | `<target>/.augment/skills/` | `install_skill_bundle_tool()` `[scripts/install.sh:181-207]()` |

Sources: `[scripts/install.sh:79-207]`

---

## Multi-Tool Integration Summary

To ensure seamless distribution across disparate assistant ecosystems, the repository isolates integration outputs from the canonical source tree. As defined in `.gitignore`, generated integration folders (`integrations/`), mirror trees (`.codex/`, `.gemini/`, `.hermes/`, `.vibe/`), and runtime scratchpads are excluded from core source tracking, ensuring that synchronization artifacts can be deterministically re-built via `convert.sh` and sync utilities `[.gitignore:41-48]()`.

Sources: `[.gitignore:41-48]`

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agents/cs-agile-product-owner.md](docs/agents/cs-agile-product-owner.md)
- [docs/agents/cs-ceo-advisor.md](docs/agents/cs-ceo-advisor.md)
- [docs/agents/cs-content-creator.md](docs/agents/cs-content-creator.md)
- [docs/agents/cs-cto-advisor.md](docs/agents/cs-cto-advisor.md)
- [docs/agents/cs-demand-gen-specialist.md](docs/agents/cs-demand-gen-specialist.md)
- [docs/agents/cs-product-manager.md](docs/agents/cs-product-manager.md)
- [docs/agents/cs-product-strategist.md](docs/agents/cs-product-strategist.md)
- [docs/agents/cs-project-manager.md](docs/agents/cs-project-manager.md)
- [docs/agents/cs-ux-researcher.md](docs/agents/cs-ux-researcher.md)
- [docs/agents/cs-workspace-admin.md](docs/agents/cs-workspace-admin.md)
- [docs/commands/plugin-audit.md](docs/commands/plugin-audit.md)
- [docs/commands/seo-auditor.md](docs/commands/seo-auditor.md)
- [docs/custom-gpts.md](docs/custom-gpts.md)
- [docs/integrations.md](docs/integrations.md)
- [docs/llms-full.txt](docs/llms-full.txt)
- [docs/llms.txt](docs/llms.txt)
- [docs/overrides/404.html](docs/overrides/404.html)
- [docs/overrides/main.html](docs/overrides/main.html)
- [docs/overrides/partials/announce.html](docs/overrides/partials/announce.html)
- [docs/overrides/partials/copyright.html](docs/overrides/partials/copyright.html)
- [docs/plugins/index.md](docs/plugins/index.md)
- [docs/skills/engineering-team/a11y-audit.md](docs/skills/engineering-team/a11y-audit.md)
- [docs/skills/engineering-team/epic-design.md](docs/skills/engineering-team/epic-design.md)
- [docs/skills/engineering-team/index.md](docs/skills/engineering-team/index.md)
- [docs/skills/engineering-team/playwright-pro-browserstack.md](docs/skills/engineering-team/playwright-pro-browserstack.md)
- [docs/skills/engineering-team/playwright-pro-coverage.md](docs/skills/engineering-team/playwright-pro-coverage.md)
- [docs/skills/engineering-team/playwright-pro-fix.md](docs/skills/engineering-team/playwright-pro-fix.md)
- [docs/skills/engineering-team/playwright-pro-generate.md](docs/skills/engineering-team/playwright-pro-generate.md)
- [docs/skills/engineering-team/playwright-pro-init.md](docs/skills/engineering-team/playwright-pro-init.md)
- [docs/skills/engineering-team/playwright-pro-migrate.md](docs/skills/engineering-team/playwright-pro-migrate.md)
- [docs/skills/engineering-team/playwright-pro-report.md](docs/skills/engineering-team/playwright-pro-report.md)
- [docs/skills/engineering-team/playwright-pro-review.md](docs/skills/engineering-team/playwright-pro-review.md)
- [docs/skills/engineering-team/playwright-pro-testrail.md](docs/skills/engineering-team/playwright-pro-testrail.md)
- [docs/skills/engineering-team/senior-computer-vision.md](docs/skills/engineering-team/senior-computer-vision.md)
- [docs/skills/engineering-team/senior-data-engineer.md](docs/skills/engineering-team/senior-data-engineer.md)
- [docs/skills/engineering/skill-security-auditor.md](docs/skills/engineering/skill-security-auditor.md)
- [docs/skills/index.md](docs/skills/index.md)
- [docs/skills/marketing-skill/content-strategy.md](docs/skills/marketing-skill/content-strategy.md)
- [docs/skills/product-team/code-to-prd.md](docs/skills/product-team/code-to-prd.md)
- [docs/skills/project-management/scrum-master.md](docs/skills/project-management/scrum-master.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [engineering-team/skills/senior-computer-vision/SKILL.md](engineering-team/skills/senior-computer-vision/SKILL.md)
- [engineering-team/skills/senior-data-engineer/SKILL.md](engineering-team/skills/senior-data-engineer/SKILL.md)
- [project-management/skills/scrum-master/SKILL.md](project-management/skills/scrum-master/SKILL.md)
- [scripts/generate-docs.py](scripts/generate-docs.py)

</details>



## Purpose and Scope
This section details the architecture and implementation of the `claude-skills` documentation site. Powered by MkDocs Material with custom layout overrides and the "Clay" design system, the documentation pipeline automatically translates repository artifacts (`SKILL.md` packages, agent definitions, and slash commands) into a structured web portal. This page covers `scripts/generate-docs.py`, the layout of the `docs/` tree, theme customization via `extra.css`, template overrides, AI agent indexing via `llms.txt`, and integration with Custom GPT endpoints.

---

## 1. Configuration and Build System (`mkdocs.yml` & `scripts/generate-docs.py`)

The documentation build is orchestrated by MkDocs using `mkdocs.yml` configuration alongside the automation script `scripts/generate-docs.py` [scripts/generate-docs.py:1-12]`. The generator script performs a recursive traversal of the repository to discover `SKILL.md` files, parse YAML frontmatter, handle dual-publish deduplication, and generate markdown pages inside the `docs/` directory.

### Domain Mapping and Traversal Logic
The generator defines a `DOMAINS` dictionary mapping repository domain prefixes to display titles, sorting orders, icons, and plugin names [scripts/generate-docs.py:12-32]. 

The core discovery function `find_skill_files()` walks the repository root, collects paths containing `SKILL.md`, and implements a two-pass deduplication check [scripts/generate-docs.py:41-102]. Because skills can be published in both a domain bundle (`<domain>/skills/<name>/SKILL.md`) and a standalone wrapper (`<domain>/<name>/skills/<name>/SKILL.md`), the second pass identifies and omits standalone wrappers whose names already exist in the bundled set [scripts/generate-docs.py:64-85].

```mermaid
graph TB
    subgraph Repository ["Filesystem Repository"]
        W["os.walk(REPO_ROOT)"] --> SM["SKILL.md Files"]
    end

    subgraph Generator ["scripts/generate-docs.py"]
        SM --> FS["find_skill_files()"]
        FS --> Pass1["Pass 1: Group by domain"]
        Pass1 --> Pass2["Pass 2: Dual-publish deduplication"]
        Pass2 --> Ext["Extract metadata:<br/>extract_title()<br/>extract_description_from_frontmatter()"]
    end

    subgraph Target ["Documentation Output"]
        Ext --> MD["Generated docs/ pages"]
    end

    style W fill:none,stroke:#000,stroke-width:2px
    style SM fill:none,stroke:#000,stroke-width:2px
    style FS fill:none,stroke:#000,stroke-width:2px
    style Pass1 fill:none,stroke:#000,stroke-width:2px
    style Pass2 fill:none,stroke:#000,stroke-width:2px
    style Ext fill:none,stroke:#000,stroke-width:2px
    style MD fill:none,stroke:#000,stroke-width:2px
```

Sources: `scripts/generate-docs.py:1-122`

---

## 2. Documentation Directory Structure (`docs/`)

The generated and static documentation resides in the `docs/` directory, adhering to the following structural organization:

| Directory / File Path | Role and Contents |
|-----------------------|-------------------|
| `docs/skills/` | Generated per-domain skill catalog pages and index [docs/skills/index.md:1-43] |
| `docs/agents/` | Agent architecture pages and individual agent workflow guides (e.g., `cs-cto-advisor.md`, `cs-ceo-advisor.md`) [docs/agents/cs-cto-advisor.md:1-15] |
| `docs/commands/` | Reference documentation for repository slash commands and audit tools |
| `docs/plugins/` | Marketplace and registry documentation detailing 78 installable plugins [docs/plugins/index.md:1-15] |
| `docs/stylesheets/` | Custom CSS files including `extra.css` implementing the Clay design system |
| `docs/overrides/` | Jinja2 template overrides for Material for MkDocs (`main.html`, partials) |

Sources: `docs/skills/index.md:1-43`, `docs/plugins/index.md:1-15`, `docs/agents/cs-cto-advisor.md:1-15`

---

## 3. The Clay Design System and Material Overrides (`docs/stylesheets/extra.css` & `docs/overrides/`)

The documentation site replaces default MkDocs Material styling with the **Clay design system** defined in `docs/stylesheets/extra.css` [docs/stylesheets/extra.css:1-10]. It establishes CSS custom properties for warm clay/coral primary tones (`--cs-clay`, `--cs-clay-soft`) and violet secondary tones (`--cs-violet`), alongside surface variables for light (`default`) and dark (`slate`) modes [docs/stylesheets/extra.css:11-88].

### Template Overrides and Structured Data
- **`docs/overrides/main.html`**: Extends Material's base template to inject Google Tag Manager scripts, Open Graph meta tags, Twitter card properties, and JSON-LD structured data (`WebSite`, `SoftwareSourceCode`, and `TechArticle`) [docs/overrides/main.html:1-102].
- **`docs/overrides/partials/copyright.html`**: Customizes the footer copyright region to append machine-readable discovery links for AI agents (`llms.txt` and `llms-full.txt`) [docs/overrides/partials/copyright.html:1-33].

```mermaid
graph TB
    subgraph DesignSystem ["Design & Theme Engine"]
        CSS["docs/stylesheets/extra.css<br/>(Clay Design System)"] --> Vars["CSS Variables:<br/>--cs-clay, --cs-violet"]
    end

    subgraph Templates ["Jinja2 Overrides"]
        MH["docs/overrides/main.html"] --> Meta["OpenGraph, Twitter Cards,<br/>JSON-LD Structured Data"]
        CR["docs/overrides/partials/copyright.html"] --> Links["Footer AI Links:<br/>llms.txt, llms-full.txt"]
    end

    subgraph Render ["MkDocs Material Engine"]
        Vars --> Site["Rendered HTML Pages"]
        Meta --> Site
        Links --> Site
    end

    style CSS fill:none,stroke:#000,stroke-width:2px
    style Vars fill:none,stroke:#000,stroke-width:2px
    style MH fill:none,stroke:#000,stroke-width:2px
    style Meta fill:none,stroke:#000,stroke-width:2px
    style CR fill:none,stroke:#000,stroke-width:2px
    style Links fill:none,stroke:#000,stroke-width:2px
    style Site fill:none,stroke:#000,stroke-width:2px
```

Sources: `docs/stylesheets/extra.css:1-88`, `docs/overrides/main.html:1-102`, `docs/overrides/partials/copyright.html:1-33`

---

## 4. AI Agent Discoverability and Custom Endpoints (`llms.txt`, `llms-full.txt`, & `docs/custom-gpts.md`)

To support autonomous agents and large language models consuming repository documentation, the site implements the `llmstxt.org` specification alongside specialized Custom GPT integrations.

### Agent Discovery Files
- **`docs/llms.txt`**: A concise, machine-readable site index providing AI agents with structured navigational hints and domain summaries.
- **`docs/llms-full.txt`**: A comprehensive single-file consolidation of the repository description, skill architecture, and core references designed for direct ingestion into model context windows.

### Custom GPT Endpoints (`docs/custom-gpts.md`)
The site exposes documentation links for 6 hosted Custom GPT endpoints that package repository workflows for direct use within ChatGPT [docs/custom-gpts.md:1-64]:
1. **Solo Founder** — Architecture, go-to-market, fundraising, and time management [docs/custom-gpts.md:16-23].
2. **SEO Audit Expert** — Technical audits, Core Web Vitals, and on-page optimization [docs/custom-gpts.md:24-31].
3. **Content Strategist** — Topic clusters, calendars, and audience research [docs/custom-gpts.md:32-39].
4. **Product Manager Toolkit** — User stories, PRDs, sprint planning, and RICE scoring [docs/custom-gpts.md:40-47].
5. **Conversion Copywriter** — Landing pages, email sequences, and A/B test variants [docs/custom-gpts.md:48-55].
6. **CTO Advisor** — Tech debt assessment, team scaling, ADRs, and DORA metrics [docs/custom-gpts.md:56-63].

Sources: `docs/overrides/partials/copyright.html:1-33`, `docs/custom-gpts.md:1-64`

---

# Page: Growth Strategy and Roadmap

# Growth Strategy and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [assets/icon.png](assets/icon.png)
- [audit/newgen-2026-06/c-level-advisor.md](audit/newgen-2026-06/c-level-advisor.md)
- [audit/newgen-2026-06/engineering-team.md](audit/newgen-2026-06/engineering-team.md)
- [audit/newgen-2026-06/product-pm.md](audit/newgen-2026-06/product-pm.md)
- [audit/pr-stream-2026-08/00-MASTER.md](audit/pr-stream-2026-08/00-MASTER.md)
- [audit/pr-stream-2026-08/closures.md](audit/pr-stream-2026-08/closures.md)
- [audit/pr-stream-2026-08/fix-series-governance.md](audit/pr-stream-2026-08/fix-series-governance.md)
- [audit/pr-stream-2026-08/fix-series-small.md](audit/pr-stream-2026-08/fix-series-small.md)
- [audit/pr-stream-2026-08/maintainer-drafts.md](audit/pr-stream-2026-08/maintainer-drafts.md)
- [audit/pr-stream-2026-08/new-skills.md](audit/pr-stream-2026-08/new-skills.md)
- [engineering/agent-harness/skills/agent-harness/SKILL.md](engineering/agent-harness/skills/agent-harness/SKILL.md)
- [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md](engineering/agent-harness/skills/agent-harness/references/verification_discipline.md)
- [engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py](engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py)
- [ra-qm-team/skills/fda-consultant-specialist/SKILL.md](ra-qm-team/skills/fda-consultant-specialist/SKILL.md)
- [scripts/check_model_freshness.py](scripts/check_model_freshness.py)
- [scripts/check_model_freshness_allowlist.txt](scripts/check_model_freshness_allowlist.txt)
- [scripts/derive_counters.py](scripts/derive_counters.py)

</details>



## Purpose and Scope

This document details the scaling trajectory, governance pipelines, orchestration architectures, and token optimization goals of the Claude Skills repository. It outlines how the catalog expands from foundational modules to a robust library of ~388 production-ready skills across 20 domains, supported by automated derivation scripts [scripts/derive_counters.py:1-39], marketplace registries [.codex-plugin/plugin.json:1-48], audit-driven contribution workflows [audit/pr-stream-2026-08/00-MASTER.md:1-71], and model-freshness enforcement [scripts/check_model_freshness.py:1-80].

Sources: [scripts/derive_counters.py:1-39](), [.codex-plugin/plugin.json:1-47](), [audit/pr-stream-2026-08/00-MASTER.md:1-71]()

---

## Catalog Growth Trajectory and Headline Counters

The repository relies on a single source of truth script, `scripts/derive_counters.py`, to calculate headline metrics across the canonical tree. These counters are embedded into documentation, marketplace manifests, and plugin configurations.

```mermaid
graph TB
    subgraph "Natural Language Space"
        REQ["User Requirement<br/>Catalog Scale & Scope"]
        DOC["Documentation Banners<br/>README.md & CLAUDE.md"]
    end
    
    subgraph "Code Entity Space"
        WALK["canonical_walk()<br/>scripts/derive_counters.py"]
        DERIVE["derive(root)<br/>scripts/derive_counters.py"]
        MARKET["marketplace.json<br/>.claude-plugin/marketplace.json"]
        PLUGIN["plugin.json<br/>.codex-plugin/plugin.json"]
    end
    
    REQ --> DOC
    DOC --> WALK
    WALK --> DERIVE
    DERIVE --> MARKET
    DERIVE --> PLUGIN
```

**Catalog Scale Derivation Flow**

This diagram illustrates how Natural Language claims in documentation and marketplace metadata are programmatically verified and derived by `scripts/derive_counters.py` against the canonical file tree.

**Current Catalog Metrics:**
- **Skills (`SKILL.md` count):** ~388 across 20 domains
- **Python Automation Tools (`.py` files excluding root `scripts/`):** 720+ stdlib-only tools
- **Reference Guides (`references/*.md`):** 800+ expert documents
- **Agents (`agents/*.md`):** 118+ orchestration and persona agents
- **Slash Commands (`commands/*.md`):** 150+ operational commands
- **Marketplace Plugins:** 99+ registered entries

Sources: [scripts/derive_counters.py:1-126](), [.codex-plugin/plugin.json:1-47]()

---

## Audit-Driven New-Skill Pipelines

External and maintainer contributions flow through a strict validation pipeline managed via audit streams [audit/pr-stream-2026-08/00-MASTER.md:1-71] and automated quality gates. New skill submissions (e.g., `boost-asio-pro` [audit/pr-stream-2026-08/new-skills.md:25-57], `stock-analysis` [audit/pr-stream-2026-08/new-skills.md:60-120]) are subjected to rigorous static analysis, security auditing, and validator checks.

```mermaid
graph TB
    subgraph "Natural Language Space"
        EXTPR["External PR Submission<br/>New Skill / Tooling"]
        HUMAN["Maintainer Code Review<br/>Practitioner Judgment"]
    end
    
    subgraph "Code Entity Space"
        VALIDATOR["skill_validator.py<br/>engineering/skills/skill-tester/scripts/"]
        AUDITOR["skill_security_auditor.py<br/>engineering/skills/skill-security-auditor/scripts/"]
        FRONT["check_frontmatter.py<br/>scripts/check_frontmatter.py"]
        COUNTER["derive_counters.py<br/>scripts/derive_counters.py"]
    end
    
    EXTPR --> HUMAN
    HUMAN --> VALIDATOR
    HUMAN --> AUDITOR
    VALIDATOR --> FRONT
    AUDITOR --> COUNTER
```

**Audit-Driven Validation Pipeline**

This diagram bridges natural language PR submissions to the automated code validation tools that enforce structural, metadata, and security compliance before merging.

**Validation Criteria:**
- **Zero Subprocess/Shell Vulnerabilities:** Enforced by static AST scanning (`grep -rnE 'subprocess|eval|urllib|requests|socket'`) [audit/pr-stream-2026-08/new-skills.md:113-113].
- **Stdlib-Only Discipline:** All Python engines rely exclusively on Python standard library modules (`argparse`, `json`, `math`, `re`, `statistics`, `dataclasses`).
- **Frontmatter & Description Caps:** Manifest descriptions must not exceed 1024 characters to ensure compatibility with client marketplaces [.codex-plugin/plugin.json:1-48], [audit/pr-stream-2026-08/fix-series-small.md:69-100].

Sources: [audit/pr-stream-2026-08/00-MASTER.md:1-71](), [audit/pr-stream-2026-08/new-skills.md:1-120](), [audit/pr-stream-2026-08/fix-series-small.md:69-100]()

---

## Orchestration-Layer Plans and Agent Ecosystem

The orchestration layer coordinates multi-agent workflows, separating agent control logic from skill implementations via relative paths (`../../`).

**Core Orchestration Components:**
- **Agent Launchers & Harnesses:** Manage CMA phases (interview, stage-launch, grade-iterate, run-without-you, wrap-up) [audit/pr-stream-2026-08/maintainer-drafts.md:65-112].
- **Tiered Memory Systems (L0–L3):** Manage context persistence across sessions via atomic memory tracking (`atoms.jsonl`) and recurrence-gated promotion [audit/pr-stream-2026-08/maintainer-drafts.md:115-122].
- **Human-in-the-Loop Gates:** Enforce review checkpoints (`human_gate.py`) for critical execution paths [audit/pr-stream-2026-08/maintainer-drafts.md:16-62].

Sources: [audit/pr-stream-2026-08/maintainer-drafts.md:16-122]()

---

## Token Optimization and Model Governance

To control execution cost and maintain context relevance, the repository employs model freshness linters and token budget strategies.

**Model Freshness Enforcement (`scripts/check_model_freshness.py`):**
- Flags retired or superseded model identifiers (e.g., legacy Claude 3 families, older GPT variants) in config values, script defaults, and pricing tables [scripts/check_model_freshness.py:53-79].
- Differentiates active executable settings from historical citations through regex pattern matching and context hints [scripts/check_model_freshness.py:81-94].
- Maintains an explicit allowlist for frozen regulatory text and historical benchmarks [scripts/check_model_freshness_allowlist.txt:1-29].

Sources: [scripts/check_model_freshness.py:1-171](), [scripts/check_model_freshness_allowlist.txt:1-28]()

---

# Page: Memory and Context Systems

# Memory and Context Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/agent-memory/.claude-plugin/authoring-notes.json](engineering/agent-memory/.claude-plugin/authoring-notes.json)
- [engineering/agent-memory/.claude-plugin/plugin.json](engineering/agent-memory/.claude-plugin/plugin.json)
- [engineering/agent-memory/DESIGN.md](engineering/agent-memory/DESIGN.md)
- [engineering/agent-memory/README.md](engineering/agent-memory/README.md)
- [engineering/agent-memory/agents/cs-memory-curator.md](engineering/agent-memory/agents/cs-memory-curator.md)
- [engineering/agent-memory/commands/cs-memory.md](engineering/agent-memory/commands/cs-memory.md)
- [engineering/agent-memory/hooks/hooks.json](engineering/agent-memory/hooks/hooks.json)
- [engineering/agent-memory/hooks/session_end.py](engineering/agent-memory/hooks/session_end.py)
- [engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py](engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py)
- [engineering/agent-memory/skills/agent-memory/scripts/validate_examples.py](engineering/agent-memory/skills/agent-memory/scripts/validate_examples.py)
- [engineering/memory-engineering/skills/memory-engineering/SKILL.md](engineering/memory-engineering/skills/memory-engineering/SKILL.md)
- [engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py](engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py)
- [engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py](engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py)
- [engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py](engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py)
- [engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py](engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py)

</details>



## Purpose and Scope

The memory and context subsystems provide persistent, tiered, and metabolically regulated knowledge layers for agents operating within the repository. Traditional agent memory models rely on flat, unbounded instruction files (such as root `CLAUDE.md` blocks) that suffer from context bloat, staleness, and false permanence [engineering/agent-memory/DESIGN.md:31-50](). This page offers a high-level parent overview of the repository's advanced memory mechanisms:
- Hierarchical, recurrence-gated agent memory plugins (`engineering/agent-memory`)
- Deterministic memory engineering design and gating scripts (`engineering/memory-engineering`)
- Self-improving loops and context handoff utilities

For full technical depth, refer to the respective child pages: [Agent Memory Plugin (L0–L3)](#7.1), [Memory Engineering and Self-Improving Agents](#7.2), and [Context Handoff and Coaching Tools](#7.3).

---

## 7.1 Agent Memory Plugin (L0–L3)

The agent memory subsystem addresses context bloat by replacing flat memory injection with a four-tier durability ladder:
- **L0:** Raw session transcripts (`.jsonl` logs) [engineering/agent-memory/README.md:18-24]()
- **L1:** Candidate memory atoms extracted via rule-based heuristics [engineering/agent-memory/README.md:18-24]()
- **L2:** Project-scoped context rules injected at session start [engineering/agent-memory/README.md:18-24]()
- **L3:** Stable, cross-project global persona rules [engineering/agent-memory/README.md:18-24]()

Lifecycle hooks orchestrate this system asynchronously or on demand [engineering/agent-memory/hooks/hooks.json:1-39](). `hooks/session_start.py` injects L3 and L2 contexts; `hooks/user_prompt_submit.py` handles L1 recall under strict latency bounds [engineering/agent-memory/hooks/hooks.json:1-39](); and `hooks/session_end.py` asynchronously extracts, redacts, merges, and stages candidate atoms [engineering/agent-memory/hooks/session_end.py:1-24](). Promotion from L1 to L2 requires cross-session recurrence and multi-day spans, enforced deterministically by `memory_promote.py` [engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:1-26](). Curation is managed via the `/cs:memory` command set and the `cs-memory-curator` agent [engineering/agent-memory/README.md:74-75]().

For deep dives on schemas, hook contracts, constraints, and curation commands, see [Agent Memory Plugin (L0–L3)](#7.1).

### Diagram: Memory Tier Progression to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawTranscripts"] --> B["CandidateAtoms"]
        B --> C["ProjectContext"]
        C --> D["GlobalPersona"]
    end
    subgraph "CodeEntitySpace"
        E["hooks/session_end.py"] --> F["memory_extract.py"]
        F --> G["AtomStore"]
        G --> H["memory_promote.py"]
        H --> I["hooks/session_start.py"]
    end
    A -.-> E
    B -.-> G
    C -.-> I
    D -.-> I
```
Sources: [engineering/agent-memory/README.md:18-24](), [engineering/agent-memory/hooks/hooks.json:1-39](), [engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:1-26]()

---

## 7.2 Memory Engineering and Self-Improving Agents

Memory engineering treats memory not merely as a storage bucket, but as a system with a metabolism focused on what it forgets [engineering/memory-engineering/skills/memory-engineering/SKILL.md:17-25](). The `memory-engineering` skill provides stdlib-only Python tools that price memory systems, architecture options, density, and forgetting policies [engineering/memory-engineering/skills/memory-engineering/SKILL.md:14-25]().

Key tooling modules include:
- `memory_architecture_picker.py`: Evaluates memory paradigms (`long_context`, `flat_rag`, `structured_rag`, `agentic`) against design constraints without relying on external LLM calls [engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:1-35]().
- `memory_cost_profiler.py`: Splits costs between construction and query phases, calculating cost per correct answer and amortization ratios [engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py:1-22]().
- `forgetting_policy_linter.py`: Enforces strict non-negotiable gates—specifically **F1** (explicit forgetting rule) and **F4** (contradictions must be surfaced to a human, never auto-merged) [engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py:1-31]().
- `memory_density_auditor.py`: Classifies memory records into `FACT`, `SKILL`, `LOG`, or `PROSE` to eliminate low-density noise [engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py:1-28]().

For implementation details on memory-engineering scripts and self-improving feedback loops, see [Memory Engineering and Self-Improving Agents](#7.2).

### Diagram: Memory Engineering Lenses to Audit Scripts

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        J["StanfordCostLens"] --> K["CostProfilerScript"]
        L["ArchitecturalChoiceLens"] --> M["ArchitecturePickerScript"]
        N["MetabolismAndForgettingLens"] --> O["ForgettingLinterScript"]
        P["KnowledgeDensityLens"] --> Q["DensityAuditorScript"]
    end
    subgraph "CodeEntitySpace"
        K --> R["memory_cost_profiler.py"]
        M --> S["memory_architecture_picker.py"]
        O --> T["forgetting_policy_linter.py"]
        Q --> U["memory_density_auditor.py"]
    end
```
Sources: [engineering/memory-engineering/skills/memory-engineering/SKILL.md:27-35](), [engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py:1-22](), [engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:1-35](), [engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py:1-31](), [engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py:1-28]()

---

## 7.3 Context Handoff and Coaching Tools

To maintain continuity across tool boundaries and distinct sessions, the repository implements specialized context handoff plugins (`engineering/handoff`, `productivity/handoff`) equipped with robust redaction linters and hook architectures [engineering/agent-memory/DESIGN.md:85-91](). Complementing these are compression and optimization strategies such as caveman/grill-me compression protocols, claude-coach prompt rating engines, collaboration-proof session evidence validators, and the `skillopt-sleep` background optimization loops [engineering/agent-memory/DESIGN.md:58-70]().

For a complete breakdown of handoff mechanics, compression workflows, and background optimization scripts, see [Context Handoff and Coaching Tools](#7.3).

---
Sources: [engineering/agent-memory/DESIGN.md:58-91]()

---

# Page: Agent Memory Plugin (L0–L3)

# Agent Memory Plugin (L0–L3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/agent-memory/.claude-plugin/authoring-notes.json](engineering/agent-memory/.claude-plugin/authoring-notes.json)
- [engineering/agent-memory/.claude-plugin/plugin.json](engineering/agent-memory/.claude-plugin/plugin.json)
- [engineering/agent-memory/DESIGN.md](engineering/agent-memory/DESIGN.md)
- [engineering/agent-memory/README.md](engineering/agent-memory/README.md)
- [engineering/agent-memory/agents/cs-memory-curator.md](engineering/agent-memory/agents/cs-memory-curator.md)
- [engineering/agent-memory/commands/cs-memory.md](engineering/agent-memory/commands/cs-memory.md)
- [engineering/agent-memory/hooks/hooks.json](engineering/agent-memory/hooks/hooks.json)
- [engineering/agent-memory/hooks/session_end.py](engineering/agent-memory/hooks/session_end.py)
- [engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py](engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py)
- [engineering/agent-memory/skills/agent-memory/scripts/validate_examples.py](engineering/agent-memory/skills/agent-memory/scripts/validate_examples.py)

</details>



## Purpose and Scope
This document provides a technical deep dive into the `engineering/agent-memory` plugin (`[engineering/agent-memory/.claude-plugin/plugin.json:1-15]()`). The plugin replaces flat, monolithic memory models (`CLAUDE.md` injection) with a structured, four-tier recurrence-gated memory system (`[engineering/agent-memory/README.md:1-126]()`). It outlines the architecture of L0 through L3 tiers, hook triggers (`SessionStart`, `UserPromptSubmit`, `SessionEnd`), the `atoms.jsonl` schema, recurrence rules, contradiction detection via reverse join, redaction guards, and the human-in-the-loop curation workflow managed by `/cs:memory` and `cs-memory-curator` (`[engineering/agent-memory/agents/cs-memory-curator.md:1-63]()`, `[engineering/agent-memory/commands/cs-memory.md:1-101]()`).

---

## 1. The Memory Tier Model (L0–L3)

Claude Code's default memory model relies on a single injection policy: always injecting `CLAUDE.md` in full on every session (`[engineering/agent-memory/DESIGN.md:31-47]()`). At scale (360+ skills), this causes token bloat, staleness, and false permanence. The agent-memory plugin introduces a four-tier ladder based on durability, explicit retrieval scopes, and recurrence gates (`[engineering/agent-memory/README.md:16-24]()`):

*   **L0 (Raw Transcripts):** Unprocessed session history logs (`*.jsonl`). Never injected or committed; acts as the primary read-source during session teardown (`[engineering/agent-memory/README.md:18-20]()`).
*   **L1 (Candidate Atoms):** Extracted facts stored in `.memory/atoms.jsonl`. Gitignored, recalled dynamically on lexical relevance per prompt via `UserPromptSubmit`, and evaluated for recurrence (`[engineering/agent-memory/README.md:18-21]()`).
*   **L2 (Project Context):** Stable rules tied to a specific project. Injected once per `SessionStart`, committed to project-level `CLAUDE.md` only after explicit human adoption (`[engineering/agent-memory/README.md:18-22]()`).
*   **L3 (Cross-Project Persona):** Global operational rules. Always injected across all projects, committed to the global `CLAUDE.md` after multi-project validation (`[engineering/agent-memory/README.md:18-23]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        L0Text["Raw Session Transcripts"]
        L1Text["Candidate Atoms"]
        L2Text["Project Context"]
        L3Text["Global Persona"]
    end

    subgraph "Code Entity Space"
        L0Sys["harvest.py / session_id"] -->|extract| L1Sys["memory_extract.py"]
        L1Sys -->|atoms.jsonl| L2Sys["memory_promote.py (L1->L2)"]
        L2Sys -->|staged/promotions.json| L3Sys["memory_promote.py (L2->L3)"]
        L3Sys -->|adopt command| CSMem["commands/cs-memory.md"]
    end

    L0Text --> L0Sys
    L1Text --> L1Sys
    L2Text --> L2Sys
    L3Text --> L3Sys
```

Sources: `[engineering/agent-memory/DESIGN.md:31-50](), [engineering/agent-memory/README.md:16-33]()`

---

## 2. Hook Architecture and Execution Flow

The plugin automates capture, injection, and retrieval through three hooks defined in `hooks/hooks.json` (`[engineering/agent-memory/hooks/hooks.json:1-39]()`). Each hook fails open (`exit 0`), ensuring runtime disruptions never block user workflows (`[engineering/agent-memory/hooks/hooks.json:2-2]()`).

```mermaid
sequenceDiagram
    autonumber
    participant Agent as "Claude Agent"
    participant HookConf as "hooks/hooks.json"
    participant StartScript as "hooks/session_start.py"
    participant PromptScript as "hooks/user_prompt_submit.py"
    participant EndScript as "hooks/session_end.py"
    participant Core as "memory_core.py"
    participant Promoters as "memory_promote.py"

    Agent->>HookConf: "SessionStart Event"
    HookConf->>StartScript: "Execute python3 session_start.py"
    StartScript->>Core: "AtomStore.read(L2, L3)"
    
    Agent->>HookConf: "UserPromptSubmit Event"
    HookConf->>PromptScript: "Execute python3 user_prompt_submit.py (100ms budget)"
    PromptScript->>Core: "Lexical scan over L1 atoms"
    
    Agent->>HookConf: "SessionEnd Event (async: true)"
    HookConf->>EndScript: "Execute python3 session_end.py"
    EndScript->>Core: "extract.extract() & merge_into_store()"
    EndScript->>Core: "mark_contradictions()"
    EndScript->>Promoters: "promote_l1_to_l2() & promote_l2_to_l3()"
    Promoters->>Core: "stage() -> .memory/staged/promotions.json"
```

### Hook Implementation Details
*   **`SessionStart` (`session_start.py`):** Injected with a 5-second timeout limit (`[engineering/agent-memory/hooks/hooks.json:4-14]()`). Loads global L3 persona rules and project-specific L2 rules into the agent context.
*   **`UserPromptSubmit` (`user_prompt_submit.py`):** Enforces a strict 100ms internal self-budget against a monotonic clock (`[engineering/agent-memory/hooks/hooks.json:2-2]()`). Scans L1 candidate atoms for lexical match against user prompts, returning available matches before timeout.
*   **`SessionEnd` (`session_end.py`):** Runs asynchronously (`async: true`) to capture session telemetry without impacting teardown latency (`[engineering/agent-memory/hooks/hooks.json:26-37]()`). Executes a strict safety pipeline:
    1.  **Extract:** Rule-based high-precision marker matching (`[engineering/agent-memory/hooks/session_end.py:8-8]()`).
    2.  **Redact:** Lexical secret scrubbing across all candidate atoms (`[engineering/agent-memory/hooks/session_end.py:9-9]()`).
    3.  **Merge:** Increment observations, extend session lists, and maximize confidence values (`[engineering/agent-memory/hooks/session_end.py:10-11]()`).
    4.  **Detect:** Run contradiction rules via reverse join (`[engineering/agent-memory/hooks/session_end.py:12-12]()`).
    5.  **Write:** Atomic file replacement under a 5-second lock (`[engineering/agent-memory/hooks/session_end.py:13-16]()`).
    6.  **Promote:** Evaluate L1→L2 and L2→L3 promotion criteria and stage proposals in `.memory/staged/` (`[engineering/agent-memory/hooks/session_end.py:17-20]()`).

Sources: `[engineering/agent-memory/hooks/hooks.json:1-39](), [engineering/agent-memory/hooks/session_end.py:1-91]()`

---

## 3. Schema and Recurrence-Gated Promotion

Promotion between tiers is strictly recurrence-based and deterministic. Confidence levels (`observed`, `stated`, `verified`) establish baseline requirements, which are managed by `skills/agent-memory/scripts/memory_promote.py` (`[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:1-133]()`).

### Promotion Thresholds
*   **L1 → L2 Promotion (`promote_l1_to_l2`):**
    *   Requires at least 3 distinct sessions spanning at least 2 distinct calendar days for `observed` confidence (`[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:46-52]()`).
    *   `stated` claims require 2 sessions (distinct-day rule still applies) (`[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:8-10]()`).
    *   `verified` claims promote on a single observation and are exempt from the distinct-days constraint (`[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:8-10]()`).
*   **L2 → L3 Promotion (`promote_l2_to_l3`):**
    *   Requires an atom to be held at L2 across $\ge 2$ distinct projects, with an age of $\ge 30$ days, and remaining uncontested (`[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:78-93]()`). This is executed as a project-free merge (`[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:79-82]()`).

### Hard Gates
Two blocking conditions prevent automated promotion:
1.  **Redaction Flag (`redacted: true`):** Atoms modified by the redaction engine never promote automatically, requiring manual human inspection (`[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:42-43]()`).
2.  **Open Contradictions:** An active contradiction blocks promotion until resolved (`[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:44-45]()`).

Sources: `[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:1-133]()`

---

## 4. Contested Claims and Redaction

Data integrity relies on strict detection mechanisms implemented in `memory_core.py` and invoked during session wrap-up and inspection.

*   **Contradiction Detection (Reverse Join):** When two claims overlap in semantic scope but assert conflicting states, the system flags the older atom as contested without auto-merging or discarding either record (`[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:19-20]()`, `[engineering/agent-memory/README.md:93-95]()`). Resolution is deferred entirely to human review (`[engineering/agent-memory/agents/cs-memory-curator.md:46-48]()`).
*   **Redaction Engine:** Employs a 17-pattern regex linter to scrub tokens matching API keys, credentials, and personal identifiers prior to disk writes (`[engineering/agent-memory/README.md:11-11]()`, `.claude-plugin/plugin.json:3-3`). Any altered atom receives `redacted: true`, creating a permanent hard gate against unverified promotion (`[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:42-43]()`).

Sources: `[engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:19-45](), [engineering/agent-memory/README.md:93-95]()`

---

## 5. Curation via `/cs:memory` and `cs-memory-curator`

Memory hygiene is maintained through the `/cs:memory` slash command (`[engineering/agent-memory/commands/cs-memory.md:1-101]()`) and the `cs-memory-curator` agent persona (`[engineering/agent-memory/agents/cs-memory-curator.md:1-63]()`). The curator operates under a strict **refusal posture**: unauthorized or unciteable data is rejected to protect the committed state of `CLAUDE.md` (`[engineering/agent-memory/agents/cs-memory-curator.md:8-11]()`).

### Slash Command Subcommands
*   `/cs:memory status` (default): Inspects L1, L2, and L3 tiers, reviews `.memory/staged/promotions.json`, and parses `.memory/errors.log` for silently dropped writes (`[engineering/agent-memory/commands/cs-memory.md:16-23]()`).
*   `/cs:memory why "<claim>"`: Executes `memory_inspect.py --why` to audit observation counts, distinct sessions, distinct calendar days, and source line back-pointers (`[engineering/agent-memory/commands/cs-memory.md:32-38]()`).
*   `/cs:memory contested`: Presents conflicting claims side-by-side for human resolution (`[engineering/agent-memory/commands/cs-memory.md:46-53]()`).
*   `/cs:memory adopt`: Executes the multi-step adoption protocol (`[engineering/agent-memory/commands/cs-memory.md:56-71]()`):
    1. Refreshes staged proposals.
    2. Backs up both project and global `CLAUDE.md` files with timestamps.
    3. Walks staged items one by one, verifying citations.
    4. Refuses redacted or unresolvable atoms.
    5. Appends approved items to `CLAUDE.md` under `<!-- agent-memory: adopted -->`.
*   `/cs:memory forget "<claim>"`: Removes specified atoms from `.memory/atoms.jsonl` and prunes corresponding entries from `CLAUDE.md` after taking backups (`[engineering/agent-memory/commands/cs-memory.md:75-88]()`).

Sources: `[engineering/agent-memory/agents/cs-memory-curator.md:1-63](), [engineering/agent-memory/commands/cs-memory.md:1-101]()`

---

# Page: Memory Engineering and Self-Improving Agents

# Memory Engineering and Self-Improving Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering-team/playwright-pro/.mcp.json](engineering-team/playwright-pro/.mcp.json)
- [engineering-team/playwright-pro/LICENSE](engineering-team/playwright-pro/LICENSE)
- [engineering-team/playwright-pro/agents/migration-planner.md](engineering-team/playwright-pro/agents/migration-planner.md)
- [engineering-team/playwright-pro/agents/test-architect.md](engineering-team/playwright-pro/agents/test-architect.md)
- [engineering-team/playwright-pro/agents/test-debugger.md](engineering-team/playwright-pro/agents/test-debugger.md)
- [engineering-team/playwright-pro/hooks/detect-playwright.sh](engineering-team/playwright-pro/hooks/detect-playwright.sh)
- [engineering-team/playwright-pro/hooks/hooks.json](engineering-team/playwright-pro/hooks/hooks.json)
- [engineering-team/playwright-pro/hooks/validate-test.sh](engineering-team/playwright-pro/hooks/validate-test.sh)
- [engineering-team/self-improving-agent/CLAUDE.md](engineering-team/self-improving-agent/CLAUDE.md)
- [engineering-team/self-improving-agent/LICENSE](engineering-team/self-improving-agent/LICENSE)
- [engineering-team/self-improving-agent/README.md](engineering-team/self-improving-agent/README.md)
- [engineering-team/self-improving-agent/agents/memory-analyst.md](engineering-team/self-improving-agent/agents/memory-analyst.md)
- [engineering-team/self-improving-agent/agents/skill-extractor.md](engineering-team/self-improving-agent/agents/skill-extractor.md)
- [engineering-team/self-improving-agent/hooks/error-capture.sh](engineering-team/self-improving-agent/hooks/error-capture.sh)
- [engineering-team/self-improving-agent/hooks/hooks.json](engineering-team/self-improving-agent/hooks/hooks.json)
- [engineering-team/self-improving-agent/reference/memory-architecture.md](engineering-team/self-improving-agent/reference/memory-architecture.md)
- [engineering-team/self-improving-agent/reference/promotion-rules.md](engineering-team/self-improving-agent/reference/promotion-rules.md)
- [engineering-team/self-improving-agent/settings.json](engineering-team/self-improving-agent/settings.json)
- [engineering-team/self-improving-agent/skills/extract/SKILL.md](engineering-team/self-improving-agent/skills/extract/SKILL.md)
- [engineering-team/self-improving-agent/skills/memory-review/SKILL.md](engineering-team/self-improving-agent/skills/memory-review/SKILL.md)
- [engineering-team/self-improving-agent/skills/memory-status/SKILL.md](engineering-team/self-improving-agent/skills/memory-status/SKILL.md)
- [engineering-team/self-improving-agent/skills/promote/SKILL.md](engineering-team/self-improving-agent/skills/promote/SKILL.md)
- [engineering-team/self-improving-agent/skills/remember/SKILL.md](engineering-team/self-improving-agent/skills/remember/SKILL.md)
- [engineering/agenthub/agents/hub-coordinator.md](engineering/agenthub/agents/hub-coordinator.md)
- [engineering/karpathy-coder/agents/karpathy-reviewer.md](engineering/karpathy-coder/agents/karpathy-reviewer.md)
- [engineering/karpathy-coder/commands/karpathy-check.md](engineering/karpathy-coder/commands/karpathy-check.md)
- [engineering/karpathy-coder/hooks/karpathy-gate.sh](engineering/karpathy-coder/hooks/karpathy-gate.sh)
- [engineering/memory-engineering/.claude-plugin/plugin.json](engineering/memory-engineering/.claude-plugin/plugin.json)
- [engineering/memory-engineering/README.md](engineering/memory-engineering/README.md)
- [engineering/memory-engineering/agents/cs-memory-engineer.md](engineering/memory-engineering/agents/cs-memory-engineer.md)
- [engineering/memory-engineering/commands/cs-forgetting-audit.md](engineering/memory-engineering/commands/cs-forgetting-audit.md)
- [engineering/memory-engineering/commands/cs-memory-engineering.md](engineering/memory-engineering/commands/cs-memory-engineering.md)
- [engineering/memory-engineering/skills/memory-engineering/SKILL.md](engineering/memory-engineering/skills/memory-engineering/SKILL.md)
- [engineering/memory-engineering/skills/memory-engineering/assets/forgetting_policy_template.md](engineering/memory-engineering/skills/memory-engineering/assets/forgetting_policy_template.md)
- [engineering/memory-engineering/skills/memory-engineering/assets/memory_design_spec.example.json](engineering/memory-engineering/skills/memory-engineering/assets/memory_design_spec.example.json)
- [engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py](engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py)
- [engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py](engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py)
- [engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py](engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py)
- [engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py](engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py)

</details>



This page documents the memory-engineering skill scripts and the self-improving-agent plugin. It covers deterministic memory architecture selection, cost profiling, forgetting policy enforcement, knowledge density auditing, and automated memory curation, promotion, and error-capture hooks.

---

## 1. Memory-Engineering Skill Scripts

The `memory-engineering` skill package `[engineering/memory-engineering/skills/memory-engineering/SKILL.md:1-10]` provides four deterministic, stdlib-only Python scripts designed to measure, price, audit, and gate agent memory systems without relying on external LLM calls or network access `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:21]`. 

Based on the Stanford characterization (arXiv:2606.06448), these tools evaluate memory systems across four paradigm families:

1. **`long_context` (Paradigm I)**: Raw history kept in the window `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:13]`.
2. **`flat_rag` (Paradigm II)**: BM25 or embedding retrieval over text chunks `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:14]`.
3. **`structured_rag` (Paradigm III)**: GraphRAG or Mem0-style entity/relationship extraction `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:15]`.
4. **`agentic` (Paradigm IV)**: Letta or MIRIX-style agentic control loops with self-editing capabilities `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:16]`.

### Script Breakdown

| Script | Purpose | Key Exit Codes |
| :--- | :--- | :--- |
| `memory_architecture_picker.py` | Scores memory families against constraints; names trade-offs and tie-breaking questions. | `0` (single match), `2` (ambiguous tie), `3` (invalid input), `4` (no viable family) `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:23-28]` |
| `memory_cost_profiler.py` | Splits workload into construction vs. query phases, computes cost per *correct* answer and amortization ratios. | `0` (profile produced), `2` (write-path dominant / under-amortized), `3` (invalid input) `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py:16-21]` |
| `forgetting_policy_linter.py` | Enforces explicit forgetting rules (F1) and contradiction surfacing policies (F4). | `0` (PASS), `2` (CONDITIONAL), `3` (invalid input), `4` (FAIL) `[engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py:26-31]` |
| `memory_density_auditor.py` | Classifies records into FACT, SKILL, LOG, or PROSE, detecting duplicates and staleness. | `0` (dense), `2` (log/duplicate heavy), `3` (invalid input) `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py:24-28]` |

Sources: `[engineering/memory-engineering/skills/memory-engineering/SKILL.md:76-84]`, `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:1-28]`, `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py:1-21]`, `[engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py:1-31]`, `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py:1-28]`

---

## 2. The Self-Improving Agent Plugin

The `self-improving-agent` plugin `[engineering-team/self-improving-agent/CLAUDE.md:1-3]` automates the curation of Claude Code's auto-memory (`~/.claude/projects/<project>/memory/`) into durable project knowledge, structured rules, and reusable skills.

### Key Components

* **`memory-analyst` Agent**: A read-only analysis agent spawned via `/si:memory-review` `[engineering-team/self-improving-agent/agents/memory-analyst.md:1-7]`. It evaluates auto-memory files (`MEMORY.md`, topic files) across three dimensions—**Durability**, **Impact**, and **Scope** (0–3 scale)—identifying promotion candidates (score $\ge 6$), stale file references, and contradictions with `CLAUDE.md` `[engineering-team/self-improving-agent/agents/memory-analyst.md:35-61]`.
* **`skill-extractor` Agent**: Spawned by `/si:extract` to transform proven debugging patterns or solutions into standalone skill packages containing a `SKILL.md` file with strict frontmatter rules and no project-specific hardcoding `[engineering-team/self-improving-agent/agents/skill-extractor.md:1-134]`.
* **Error-Capture Hooks**: A `PostToolUse` Bash hook `[engineering-team/self-improving-agent/hooks/hooks.json:1-16]` executing `error-capture.sh` `[engineering-team/self-improving-agent/hooks/error-capture.sh:1-120]`. It scans command execution outputs for error patterns (`error:`, `Traceback`, `FATAL`, non-zero exit codes) while filtering out false positives (`error-handler`, `catch (error)`, etc.) `[engineering-team/self-improving-agent/hooks/error-capture.sh:36-84]`. On match, it emits a concise ~40 token reminder prompting the agent to preserve solutions via `/si:remember` `[engineering-team/self-improving-agent/hooks/error-capture.sh:110-119]`.

Sources: `[engineering-team/self-improving-agent/CLAUDE.md:1-85]`, `[engineering-team/self-improving-agent/agents/memory-analyst.md:1-82]`, `[engineering-team/self-improving-agent/agents/skill-extractor.md:1-134]`, `[engineering-team/self-improving-agent/hooks/hooks.json:1-16]`, `[engineering-team/self-improving-agent/hooks/error-capture.sh:1-120]`

---

## 3. Architecture and Data Flow

### Memory Engineering Architecture
The following diagram maps user evaluation intents to the execution flow of the memory engineering pipeline scripts.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Choose Memory Architecture"]
        B["Price Write Path Workload"]
        C["Audit Forgetting Policy Gate"]
        D["Analyze Memory Store Density"]
    end

    subgraph "Code Entity Space"
        E["memory_architecture_picker.py"]
        F["memory_cost_profiler.py"]
        G["forgetting_policy_linter.py"]
        H["memory_density_auditor.py"]
    end

    A -->|"python memory_architecture_picker.py --constraints"| E
    B -->|"python memory_cost_profiler.py --spec"| F
    C -->|"python forgetting_policy_linter.py --policy"| G
    D -->|"python memory_density_auditor.py --dir"| H

    E -->|"Exit 0 / Exit 2 (Tie)"| I["Architecture Family & Cost Trade-off"]
    F -->|"Exit 0 / Exit 2 (Write Dominant)"| J["Cost per Correct Answer & Amortization Ratio"]
    G -->|"Exit 0 (PASS) / Exit 4 (FAIL)"| K["Blocking Gate (F1 Forgetting & F4 Contradictions)"]
    H -->|"Exit 0 / Exit 2 (Log Heavy)"| L["FACT/SKILL/LOG/PROSE Classification"]

    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: `[engineering/memory-engineering/skills/memory-engineering/SKILL.md:36-50]`, `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:1-30]`, `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py:1-25]`, `[engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py:1-35]`, `[engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py:1-30]`

---

### Self-Improving Agent Hook & Promotion Pipeline
This diagram outlines how terminal errors trigger the auto-memory ingestion hook and how the memory analyst processes records for rule promotion or skill extraction.

```mermaid
graph TD
    subgraph "Execution & Capture Space"
        M["Bash Tool Execution"] --> N["error-capture.sh"]
        N -->|"Pattern Match (Exit Code / Traceback)"| O["Auto-Memory MEMORY.md"]
    end

    subgraph "Curation & Analysis Space"
        O --> P["memory-analyst.md (/si:memory-review)"]
        P -->|"Score Durability, Impact, Scope"| Q{"Score >= 6?"}
    end

    subgraph "Action & Extraction Space"
        Q -->|"Yes: Promote Pattern"| R["CLAUDE.md / .claude/rules/ (/si:promote)"]
        Q -->|"Yes: Extract Portable Pattern"| S["skill-extractor.md (/si:extract)"]
        S --> T["Standalone SKILL.md Package"]
    end

    style N fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#f9f,stroke:#333,stroke-width:2px
    style S fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: `[engineering-team/self-improving-agent/CLAUDE.md:1-85]`, `[engineering-team/self-improving-agent/agents/memory-analyst.md:1-82]`, `[engineering-team/self-improving-agent/agents/skill-extractor.md:1-134]`, `[engineering-team/self-improving-agent/hooks/error-capture.sh:1-120]`

---

# Page: Context Handoff and Coaching Tools

# Context Handoff and Coaching Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/skills/handoff/SKILL.md](.gemini/skills/handoff/SKILL.md)
- [.gemini/skills/skills-handoff/SKILL.md](.gemini/skills/skills-handoff/SKILL.md)
- [engineering/caveman/README.md](engineering/caveman/README.md)
- [engineering/caveman/agents/cs-caveman-mode.md](engineering/caveman/agents/cs-caveman-mode.md)
- [engineering/caveman/commands/cs-caveman.md](engineering/caveman/commands/cs-caveman.md)
- [engineering/caveman/skills/caveman/SKILL.md](engineering/caveman/skills/caveman/SKILL.md)
- [engineering/caveman/skills/caveman/references/companion_tooling.md](engineering/caveman/skills/caveman/references/companion_tooling.md)
- [engineering/caveman/skills/caveman/references/compression_principles.md](engineering/caveman/skills/caveman/references/compression_principles.md)
- [engineering/caveman/skills/caveman/references/when_caveman_backfires.md](engineering/caveman/skills/caveman/references/when_caveman_backfires.md)
- [engineering/caveman/skills/caveman/scripts/caveman_compressor.py](engineering/caveman/skills/caveman/scripts/caveman_compressor.py)
- [engineering/caveman/skills/caveman/scripts/caveman_lint.py](engineering/caveman/skills/caveman/scripts/caveman_lint.py)
- [engineering/caveman/skills/caveman/scripts/token_savings_estimator.py](engineering/caveman/skills/caveman/scripts/token_savings_estimator.py)
- [engineering/chaos-engineering/skills/chaos-engineering/scripts/blast_radius_calculator.py](engineering/chaos-engineering/skills/chaos-engineering/scripts/blast_radius_calculator.py)
- [engineering/claude-coach/.claude-plugin/plugin.json](engineering/claude-coach/.claude-plugin/plugin.json)
- [engineering/claude-coach/agents/cs-claude-coach.md](engineering/claude-coach/agents/cs-claude-coach.md)
- [engineering/claude-coach/commands/cs-claude-coach.md](engineering/claude-coach/commands/cs-claude-coach.md)
- [engineering/claude-coach/skills/claude-coach/README.md](engineering/claude-coach/skills/claude-coach/README.md)
- [engineering/claude-coach/skills/claude-coach/SKILL.md](engineering/claude-coach/skills/claude-coach/SKILL.md)
- [engineering/claude-coach/skills/claude-coach/references/cheat-codes.md](engineering/claude-coach/skills/claude-coach/references/cheat-codes.md)
- [engineering/claude-coach/skills/claude-coach/references/coaching-rules.md](engineering/claude-coach/skills/claude-coach/references/coaching-rules.md)
- [engineering/claude-coach/skills/claude-coach/scripts/cheat_code_filter.py](engineering/claude-coach/skills/claude-coach/scripts/cheat_code_filter.py)
- [engineering/claude-coach/skills/claude-coach/scripts/coach_tip_classifier.py](engineering/claude-coach/skills/claude-coach/scripts/coach_tip_classifier.py)
- [engineering/claude-coach/skills/claude-coach/scripts/prompt_rater.py](engineering/claude-coach/skills/claude-coach/scripts/prompt_rater.py)
- [engineering/collab-proof/.claude-plugin/plugin.json](engineering/collab-proof/.claude-plugin/plugin.json)
- [engineering/collab-proof/LICENSE](engineering/collab-proof/LICENSE)
- [engineering/collab-proof/skills/collab-proof/SKILL.md](engineering/collab-proof/skills/collab-proof/SKILL.md)
- [engineering/collab-proof/skills/collab-proof/references/ai-collaboration-evidence.md](engineering/collab-proof/skills/collab-proof/references/ai-collaboration-evidence.md)
- [engineering/collab-proof/skills/collab-proof/references/developer-portfolio-proof.md](engineering/collab-proof/skills/collab-proof/references/developer-portfolio-proof.md)
- [engineering/collab-proof/skills/collab-proof/references/session-documentation-patterns.md](engineering/collab-proof/skills/collab-proof/references/session-documentation-patterns.md)
- [engineering/collab-proof/skills/collab-proof/references/tamper-evident-proof.md](engineering/collab-proof/skills/collab-proof/references/tamper-evident-proof.md)
- [engineering/grill-me/skills/grill-me/SKILL.md](engineering/grill-me/skills/grill-me/SKILL.md)
- [engineering/grill-with-docs/.claude-plugin/plugin.json](engineering/grill-with-docs/.claude-plugin/plugin.json)
- [engineering/grill-with-docs/README.md](engineering/grill-with-docs/README.md)
- [engineering/grill-with-docs/agents/cs-grill-with-docs.md](engineering/grill-with-docs/agents/cs-grill-with-docs.md)
- [engineering/grill-with-docs/commands/cs-grill-with-docs.md](engineering/grill-with-docs/commands/cs-grill-with-docs.md)
- [engineering/grill-with-docs/skills/grill-with-docs/ADR-FORMAT.md](engineering/grill-with-docs/skills/grill-with-docs/ADR-FORMAT.md)
- [engineering/grill-with-docs/skills/grill-with-docs/CONTEXT-FORMAT.md](engineering/grill-with-docs/skills/grill-with-docs/CONTEXT-FORMAT.md)
- [engineering/grill-with-docs/skills/grill-with-docs/SKILL.md](engineering/grill-with-docs/skills/grill-with-docs/SKILL.md)
- [engineering/grill-with-docs/skills/grill-with-docs/references/adr_practice.md](engineering/grill-with-docs/skills/grill-with-docs/references/adr_practice.md)
- [engineering/grill-with-docs/skills/grill-with-docs/references/context_md_as_artifact.md](engineering/grill-with-docs/skills/grill-with-docs/references/context_md_as_artifact.md)
- [engineering/grill-with-docs/skills/grill-with-docs/references/ubiquitous_language.md](engineering/grill-with-docs/skills/grill-with-docs/references/ubiquitous_language.md)
- [engineering/grill-with-docs/skills/grill-with-docs/scripts/adr_scanner.py](engineering/grill-with-docs/skills/grill-with-docs/scripts/adr_scanner.py)
- [engineering/handoff/skills/handoff/SKILL.md](engineering/handoff/skills/handoff/SKILL.md)
- [engineering/skillopt-sleep/.claude-plugin/plugin.json](engineering/skillopt-sleep/.claude-plugin/plugin.json)
- [engineering/skillopt-sleep/LICENSE](engineering/skillopt-sleep/LICENSE)
- [engineering/skillopt-sleep/README.md](engineering/skillopt-sleep/README.md)
- [engineering/skillopt-sleep/commands/skillopt-sleep.md](engineering/skillopt-sleep/commands/skillopt-sleep.md)
- [engineering/skillopt-sleep/hooks/hooks.json](engineering/skillopt-sleep/hooks/hooks.json)
- [engineering/skillopt-sleep/hooks/on-session-end.sh](engineering/skillopt-sleep/hooks/on-session-end.sh)
- [engineering/skillopt-sleep/scripts/install-cron.sh](engineering/skillopt-sleep/scripts/install-cron.sh)
- [engineering/skillopt-sleep/scripts/run-sleep.sh](engineering/skillopt-sleep/scripts/run-sleep.sh)
- [engineering/skillopt-sleep/scripts/sleep.sh](engineering/skillopt-sleep/scripts/sleep.sh)
- [engineering/skillopt-sleep/skillopt_sleep/__main__.py](engineering/skillopt-sleep/skillopt_sleep/__main__.py)
- [engineering/skillopt-sleep/skillopt_sleep/backend.py](engineering/skillopt-sleep/skillopt_sleep/backend.py)
- [engineering/skillopt-sleep/skillopt_sleep/cycle.py](engineering/skillopt-sleep/skillopt_sleep/cycle.py)
- [engineering/skillopt-sleep/skillopt_sleep/scheduler.py](engineering/skillopt-sleep/skillopt_sleep/scheduler.py)
- [engineering/skillopt-sleep/skillopt_sleep/staging.py](engineering/skillopt-sleep/skillopt_sleep/staging.py)
- [engineering/skillopt-sleep/skillopt_sleep/state.py](engineering/skillopt-sleep/skillopt_sleep/state.py)
- [engineering/skillopt-sleep/skills/skillopt-sleep/SKILL.md](engineering/skillopt-sleep/skills/skillopt-sleep/SKILL.md)
- [engineering/skills/api-design-reviewer/scripts/api_linter.py](engineering/skills/api-design-reviewer/scripts/api_linter.py)
- [engineering/skills/chaos-engineering/scripts/blast_radius_calculator.py](engineering/skills/chaos-engineering/scripts/blast_radius_calculator.py)
- [engineering/skills/secrets-vault-manager/scripts/audit_log_analyzer.py](engineering/skills/secrets-vault-manager/scripts/audit_log_analyzer.py)
- [engineering/skills/slo-architect/scripts/error_budget_calculator.py](engineering/skills/slo-architect/scripts/error_budget_calculator.py)
- [engineering/skills/slo-architect/scripts/slo_review.py](engineering/skills/slo-architect/scripts/slo_review.py)
- [engineering/slo-architect/skills/slo-architect/scripts/error_budget_calculator.py](engineering/slo-architect/skills/slo-architect/scripts/error_budget_calculator.py)
- [engineering/slo-architect/skills/slo-architect/scripts/slo_review.py](engineering/slo-architect/skills/slo-architect/scripts/slo_review.py)
- [productivity/handoff/.claude-plugin/plugin.json](productivity/handoff/.claude-plugin/plugin.json)
- [productivity/handoff/README.md](productivity/handoff/README.md)
- [productivity/handoff/commands/cs-handoff-setup.md](productivity/handoff/commands/cs-handoff-setup.md)
- [productivity/handoff/commands/cs-handoff.md](productivity/handoff/commands/cs-handoff.md)
- [productivity/handoff/hooks/hooks.json](productivity/handoff/hooks/hooks.json)
- [productivity/handoff/hooks/session_end.py](productivity/handoff/hooks/session_end.py)
- [productivity/handoff/hooks/session_start.py](productivity/handoff/hooks/session_start.py)
- [productivity/handoff/skills/handoff/README.md](productivity/handoff/skills/handoff/README.md)
- [productivity/handoff/skills/handoff/SKILL.md](productivity/handoff/skills/handoff/SKILL.md)
- [productivity/handoff/skills/handoff/assets/example_handoff.md](productivity/handoff/skills/handoff/assets/example_handoff.md)
- [productivity/handoff/skills/handoff/scripts/cleanup.py](productivity/handoff/skills/handoff/scripts/cleanup.py)
- [productivity/handoff/skills/handoff/scripts/config_loader.py](productivity/handoff/skills/handoff/scripts/config_loader.py)
- [productivity/handoff/skills/handoff/scripts/handoff_self_check.py](productivity/handoff/skills/handoff/scripts/handoff_self_check.py)
- [productivity/handoff/skills/handoff/scripts/handoff_template_generator.py](productivity/handoff/skills/handoff/scripts/handoff_template_generator.py)
- [productivity/handoff/skills/handoff/scripts/redaction_linter.py](productivity/handoff/skills/handoff/scripts/redaction_linter.py)
- [productivity/handoff/skills/handoff/scripts/setup.py](productivity/handoff/skills/handoff/scripts/setup.py)
- [productivity/handoff/skills/handoff/scripts/skill_recommender.py](productivity/handoff/skills/handoff/scripts/skill_recommender.py)

</details>



## Purpose and Scope
This section covers the context preservation, token compression, adversarial challenge, prompt coaching, session provenance, and background offline self-optimization subsystems (`7.3`). These modules allow agents to serialize state across sessions, lint outgoing text for credentials, prune token overhead, evaluate user prompts, measure developer-AI collaboration, and run unattended offline optimization loops.

Sources: `productivity/handoff/.claude-plugin/plugin.json:1-16]`, `engineering/skillopt-sleep/.claude-plugin/plugin.json:1-15]()`

---

## 1. Context Handoff Plugins (`engineering/handoff` & `productivity/handoff`)

The handoff tooling packs conversational state into portable markdown documents, ensuring smooth transitions between fresh agent instances. 

### Core Components and Handoff Lifecycle
- **`session_end.py`**: Intercepts session termination to prompt or execute state summarization.
- **`session_start.py`**: Automatically detects and injects the latest handoff document upon initializing a new session.
- **`redaction_linter.py`**: Scans handoff drafts for keys, tokens, and PII prior to persistence (`[productivity/handoff/skills/handoff/scripts/redaction_linter.py:36-136]()`). It applies regex patterns for AWS keys (`[productivity/handoff/skills/handoff/scripts/redaction_linter.py:38-46]()`), GitHub tokens (`[productivity/handoff/skills/handoff/scripts/redaction_linter.py:48-52]()`), OpenAI/Anthropic keys (`[productivity/handoff/skills/handoff/scripts/redaction_linter.py:53-61]()`), database connection strings (`[productivity/handoff/skills/handoff/scripts/redaction_linter.py:96-101]()`), and private key blocks (`[productivity/handoff/skills/handoff/scripts/redaction_linter.py:78-81]()`).

```mermaid
graph TD
    A["User Ends Session"] --> B["session_end.py Hook"]
    B --> C["Generate Handoff Summary"]
    C --> D["redaction_linter.py scan_text()"]
    D --> E{{"Findings Detected?"}}
    E -- "Yes (Strict Mode)" --> F["Block Save (Exit 1)"]
    E -- "No / Clean" --> G["Write to .handoff/ or OS Temp"]
    G --> H["session_start.py Hook (Next Session)"]
    H --> I["Inject Latest Handoff Context"]

    subgraph "Code Entity Space"
        B
        D
        H
    end

    subgraph "Natural Language Space"
        A
        C
        E
        F
        G
        I
    end
```
Sources: `productivity/handoff/hooks/session_end.py:1-40]`, `productivity/handoff/skills/handoff/scripts/redaction_linter.py:1-180]()`

---

## 2. Compression and Challenge Frameworks (`caveman`, `grill-me`)

To manage context windows and test architectural assumptions, the repository provides specialized token-reduction and stress-testing skills.

### Caveman Mode (`engineering/caveman`)
- **Token Compression**: Strips conversational filler, courtesy phrasing, and redundant syntax, reducing token expenditure during iterative code generation.
- **Minimalist Vocabulary**: Instructs the model to reply using shorthand expressions, bullet points, and code snippets exclusively.

### Grill-Me and Grill-With-Docs (`engineering/grill-me`, `engineering/grill-with-docs`)
- **Adversarial Interrogation**: Subjects agent proposals or code changes to rigorous cross-examination.
- **Documentation Validation**: `grill-with-docs` cross-references developer assertions against reference manuals and specification sheets before accepting implementation plans.

Sources: `engineering/caveman/skills/caveman/SKILL.md:1-40]`, `engineering/grill-me/skills/grill-me/SKILL.md:1-50]()`

---

## 3. Prompt Rating and Coaching (`claude-coach`)

The `claude-coach` plugin evaluates user prompts and provides inline mentorship to improve human-agent interaction quality.

### Key Python Utilities
- **`prompt_rater.py`**: Scores prompt specificity, constraint clarity, and context adequacy.
- **`cheat_code_filter.py`**: Identifies anti-patterns and suboptimal prompt constructions.
- **`coach_tip_classifier.py`**: Selects targeted coaching interventions based on real-time dialogue telemetry.

```mermaid
graph TD
    A["User Submits Prompt"] --> B["prompt_rater.py evaluate()"]
    B --> C["cheat_code_filter.py scan()"]
    C --> D["coach_tip_classifier.py select_tip()"]
    D --> E{{"Prompt Score < Threshold?"}}
    E -- "Yes" --> F["Inject Coaching Tip & Refinement"]
    E -- "No" --> G["Proceed with Execution"]

    subgraph "Code Entity Space"
        B
        C
        D
    end

    subgraph "Natural Language Space"
        A
        E
        F
        G
    end
```
Sources: `engineering/claude-coach/skills/claude-coach/SKILL.md:1-45]()`

---

## 4. Collaboration Proof and Retrospective Evidence (`collab-proof`)

The `collab-proof` plugin audits session histories to establish clear attribution between human engineering direction and AI-assisted generation.

### Analysis Framework
- **4-Frame Analysis**: Evaluates intent setting, architectural choice, implementation execution, and validation testing.
- **Tamper-Evident Proof**: Compiles cryptographic or structured audit trails verifying developer agency over generated artifacts, preventing unverified automated commits (`[engineering/collab-proof/skills/collab-proof/references/tamper-evident-proof.md:1-50]()`).

Sources: `engineering/collab-proof/skills/collab-proof/SKILL.md:1-40]`, `engineering/collab-proof/skills/collab-proof/references/ai-collaboration-evidence.md:1-30]()`

---

## 5. Background Self-Optimization (`skillopt-sleep`)

`skillopt-sleep` executes offline, nightly agent self-evolution by harvesting past sessions, mining recurring tasks, replaying them under a budget, and consolidating learnings into validated memory (`CLAUDE.md`) and skills (`SKILL.md`) (`[engineering/skillopt-sleep/skills/skillopt-sleep/SKILL.md:1-40]()`).

### Execution Pipeline (`cycle.py`)
The orchestrator function `run_sleep_cycle()` wires six distinct processing phases (`[engineering/skillopt-sleep/skillopt_sleep/cycle.py:93-111]()`):
1. **Harvest**: Reads `~/.claude/projects/*/<session>.jsonl` transcript logs read-only (`[engineering/skillopt-sleep/skills/skillopt-sleep/SKILL.md:35]()`).
2. **Mine**: Converts session digests into structured `TaskRecord` instances (`[engineering/skillopt-sleep/skillopt_sleep/cycle.py:162-175]()`).
3. **Replay**: Executes mined tasks offline against the candidate skill and memory baseline (`[engineering/skillopt-sleep/skills/skillopt-sleep/SKILL.md:37]()`).
4. **Consolidate**: Generates bounded edits via reflection (`dream_consolidate()`), subject to a held-out validation gate (`[engineering/skillopt-sleep/skills/skillopt-sleep/SKILL.md:38]()`).
5. **Stage**: Writes proposals (`proposed_CLAUDE.md`, `proposed_SKILL.md`), diffs, and `report.md` into `<project>/.skillopt-sleep/staging/<date>/` without modifying live project files (`[engineering/skillopt-sleep/skillopt_sleep/staging.py:115-173]()`).
6. **Adopt**: Explicitly copies staged proposals over live files after taking a local backup (`[engineering/skillopt-sleep/skillopt_sleep/staging.py:1-7]()`).

### Security Hardening and State Management
- **Redaction**: `redact_secrets()` scrubs API keys (OpenAI, Anthropic, AWS, GitHub, Slack, Google, Stripe), JWTs, and private key blocks from diagnostics, staging reports, cross-night task archives (`state.json`), and CLI logs (`[engineering/skillopt-sleep/skillopt_sleep/staging.py:22-74]()`, `[engineering/skillopt-sleep/skillopt_sleep/state.py:109-114]()`).
- **Scheduler**: `scheduler.py` manages a secure crontab entry for unattended nightly execution, sanitizing paths and arguments using `shlex.quote()` to prevent command injection (`[engineering/skillopt-sleep/skillopt_sleep/scheduler.py:69-95]()`).

Sources: `engineering/skillopt-sleep/skills/skillopt-sleep/SKILL.md:1-120]`, `engineering/skillopt-sleep/skillopt_sleep/cycle.py:1-171]`, `engineering/skillopt-sleep/skillopt_sleep/staging.py:1-75]`, `engineering/skillopt-sleep/skillopt_sleep/scheduler.py:69-95]`, `engineering/skillopt-sleep/skillopt_sleep/state.py:1-115]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [agent-launcher/PUBLISH-CLAWHUB.md](agent-launcher/PUBLISH-CLAWHUB.md)
- [agent-launcher/skills/agent-launcher-orchestrator/README.md](agent-launcher/skills/agent-launcher-orchestrator/README.md)
- [agent-launcher/skills/agent-launcher-orchestrator/SKILL.md](agent-launcher/skills/agent-launcher-orchestrator/SKILL.md)
- [agent-launcher/skills/grade-iterate/README.md](agent-launcher/skills/grade-iterate/README.md)
- [agent-launcher/skills/grade-iterate/SKILL.md](agent-launcher/skills/grade-iterate/SKILL.md)
- [agent-launcher/skills/interview/README.md](agent-launcher/skills/interview/README.md)
- [agent-launcher/skills/interview/SKILL.md](agent-launcher/skills/interview/SKILL.md)
- [agent-launcher/skills/run-without-you/README.md](agent-launcher/skills/run-without-you/README.md)
- [agent-launcher/skills/run-without-you/SKILL.md](agent-launcher/skills/run-without-you/SKILL.md)
- [agent-launcher/skills/stage-launch/SKILL.md](agent-launcher/skills/stage-launch/SKILL.md)
- [agent-launcher/skills/wrap-up/SKILL.md](agent-launcher/skills/wrap-up/SKILL.md)
- [assets/icon.png](assets/icon.png)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [engineering/agent-harness/skills/agent-harness/SKILL.md](engineering/agent-harness/skills/agent-harness/SKILL.md)
- [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md](engineering/agent-harness/skills/agent-harness/references/verification_discipline.md)
- [engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py](engineering/agent-harness/skills/agent-harness/scripts/loop_controller.py)
- [engineering/agent-memory/.claude-plugin/authoring-notes.json](engineering/agent-memory/.claude-plugin/authoring-notes.json)
- [engineering/agent-memory/.claude-plugin/plugin.json](engineering/agent-memory/.claude-plugin/plugin.json)
- [engineering/agent-memory/DESIGN.md](engineering/agent-memory/DESIGN.md)
- [engineering/agent-memory/README.md](engineering/agent-memory/README.md)
- [engineering/agent-memory/agents/cs-memory-curator.md](engineering/agent-memory/agents/cs-memory-curator.md)
- [engineering/agent-memory/commands/cs-memory.md](engineering/agent-memory/commands/cs-memory.md)
- [engineering/agent-memory/hooks/hooks.json](engineering/agent-memory/hooks/hooks.json)
- [engineering/agent-memory/hooks/session_end.py](engineering/agent-memory/hooks/session_end.py)
- [engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py](engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py)
- [engineering/agent-memory/skills/agent-memory/scripts/validate_examples.py](engineering/agent-memory/skills/agent-memory/scripts/validate_examples.py)
- [engineering/human-gate/.claude-plugin/plugin.json](engineering/human-gate/.claude-plugin/plugin.json)
- [engineering/human-gate/README.md](engineering/human-gate/README.md)
- [engineering/human-gate/commands/cs-human-gate.md](engineering/human-gate/commands/cs-human-gate.md)
- [engineering/human-gate/skills/human-gate/SKILL.md](engineering/human-gate/skills/human-gate/SKILL.md)
- [engineering/human-gate/skills/human-gate/scripts/feedback_parser.py](engineering/human-gate/skills/human-gate/scripts/feedback_parser.py)
- [engineering/human-gate/skills/human-gate/scripts/human_gate.py](engineering/human-gate/skills/human-gate/scripts/human_gate.py)
- [engineering/human-gate/skills/human-gate/scripts/review_page_builder.py](engineering/human-gate/skills/human-gate/scripts/review_page_builder.py)
- [mkdocs.yml](mkdocs.yml)
- [ra-qm-team/skills/fda-consultant-specialist/SKILL.md](ra-qm-team/skills/fda-consultant-specialist/SKILL.md)
- [scripts/check_model_freshness.py](scripts/check_model_freshness.py)
- [scripts/check_model_freshness_allowlist.txt](scripts/check_model_freshness_allowlist.txt)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/derive_counters.py](scripts/derive_counters.py)
- [scripts/install.sh](scripts/install.sh)

</details>



## Purpose and Scope

This wiki page defines 32 codebase-specific terms, architectural patterns, subsystem identifiers, and governance rules used across the Claude Skills repository (`https://github.com/alirezarezvani/claude-skills`). Each entry details the term's technical purpose, data flow role, and exact code pointers to implementation files, scripts, and validation mechanisms.

---

## 1. Core Skill & Package Architecture

### Agent Skill
A self-contained modular instruction package designed to equip AI coding agents with domain-specific expertise. Each skill bundles a playbook, deterministic CLI tools, curated references, and templates without external dependencies [docs/index.md:61-75]().
* **Structure:** Comprises `SKILL.md`, a `scripts/` directory for Python automation, a `references/` directory for domain documentation, and an `assets/` directory for output templates [docs/index.md:67-73]().
* **Sources:** `docs/index.md:61-75](), [README.md:24-31()`

### SKILL.md
The primary Markdown control file inside any skill directory. It contains YAML frontmatter defining skill metadata, tool invocations, and step-by-step operational workflows that the AI agent follows autonomously [README.md:24-28]().
* **Sources:** `README.md:24-28](), [docs/index.md:69()`

### plugin.json
The JSON manifest file required for marketplace registration and plugin loading [README.md:113-122](). It defines plugin metadata, descriptions, version numbers, and keyword categorizations under `.claude-plugin/plugin.json` or domain-specific subfolders [README.md:113-122]().
* **Sources:** `.claude-plugin/marketplace.json:1-13](), [README.md:113-122()`

### Marketplace Bundle vs Standalone
* **Marketplace Bundle:** An installable plugin package containing an entire domain or group of related skills (e.g., `engineering-advanced-skills@claude-code-skills` bundling 25 POWERFUL-tier engineering skills) [README.md:73]().
* **Standalone Package:** A single targeted skill package installed independently via the marketplace (e.g., `skill-security-auditor@claude-code-skills`) [README.md:83]().
* **Sources:** `README.md:65-87](), [.claude-plugin/marketplace.json:14-113()`

### Canonical Tree
The filtered filesystem tree containing the authoritative source code of the repository, explicitly excluding sync mirrors (`.codex/`, `.gemini/`, `.hermes/`, `.vibe/`), documentation build artifacts (`docs/`), internal audit directories (`audit/`), and VCS metadata [scripts/derive_counters.py:41-54]().
* **Sources:** `scripts/derive_counters.py:41-54()`

### Progressive Disclosure
An architectural design pattern wherein detailed domain knowledge, heavy references, and edge-case instructions are hidden behind high-level summaries in `SKILL.md` and loaded on demand only when specific triggers occur, preventing context-window exhaustion [README.md:24-28]().
* **Sources:** `README.md:24-28](), [docs/index.md:61-82()`

---

## Diagram: Natural Language Space to Code Entity Space (Skill Lifecycle)

The following diagram maps high-level user intents (Natural Language Space) directly to concrete filesystem paths and Python execution scripts (Code Entity Space) within the skill authoring and execution lifecycle.

```mermaid
graph TD
    A["Natural Language Intent"] --> B["Command Invocation /cs:write-skill"]
    B --> C["SKILL.md Playbook Parsing"]
    C --> D["Deterministic Script Execution"]
    
    subgraph "Code Entity Space"
        D --> E["scripts/write_a_skill.py"]
        D --> F["scripts/skill_doctor.py"]
        D --> G["scripts/derive_counters.py"]
    end

    E --> H["Markdown & Frontmatter Validation"]
    F --> I["Scoring & Token Budget Check"]
    G --> J["Headline Counter Sync Verification"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `scripts/derive_counters.py:1-37](), [README.md:24-31()*

---

## 2. Execution & Orchestration Subsystems

### POWERFUL Tier
An advanced tier of high-complexity engineering skills (e.g., `mcp-server-builder`, `rag-architect`, `slo-architect`, `chaos-engineering`) designed for sophisticated systems architecture, deep code analysis, and production-grade deployments [README.md:73]().
* **Sources:** `README.md:73](), [mkdocs.yml:191()`

### Persona
A cross-domain, role-based agent identity (e.g., `startup-cto`, `growth-marketer`, `solo-founder`) that bundles curated skill loadouts, distinct decision-making frameworks, and specific communication styles [docs/index.md:129-135]().
* **Sources:** `.gemini/skills-index.json:17-25](), [docs/index.md:129-135()`

### cs-* Command / Agent
A naming convention and prefix for specialized C-suite and domain orchestrator agents (e.g., `cs-backend-engineer`, `cs-ceo-advisor`) and their corresponding slash commands (e.g., `/cs:backend-review`) [README.md:5]().
* **Sources:** `README.md:5](), [.gemini/skills-index.json:32-36()`

### Fork-Orchestrator
An orchestration pattern utilizing `context: fork` in agent definitions to isolate heavy intake processing, large payloads, and tool execution outputs from the parent terminal session thread [CLAUDE.md:9]().
* **Sources:** `CLAUDE.md:9](), [.codex/skills-index.json:12()`

### Stdlib-Only Policy
A strict repository governance rule mandating that all automation scripts written in Python (`.py`) must rely exclusively on the Python standard library, with zero third-party `pip` packages permitted [README.md:29]().
* **Sources:** `README.md:29](), [CLAUDE.md:8()`

---

## 3. Agent Launcher & CMA Mechanics

### CMA (Claude Managed Agent)
An autonomous background or scheduled agent built using the `agent-launcher/` domain framework, executed securely within the user's own Anthropic account via API primitives [CLAUDE.md:8]().
* **Sources:** `CLAUDE.md:8](), [.codex/skills-index.json:9-13()`

### BYOK (Bring Your Own Key)
An operational security pattern where workflow tools never embed credentials or make direct network calls; instead, execution scripts generate secure `curl` commands or expect runtime environment variables like `$ANTHROPIC_API_KEY` to be supplied by the user [README.md:12]().
* **Sources:** `.codex/skills-index.json:12](), [agent-launcher/skills/stage-launch/SKILL.md()`

### Build Sheet
The structured JSON artifact (`build-sheet.json`) generated during Phase 1 (`interview`) of CMA agent creation that captures intake parameters, primitive mappings, v1/v2 deferrals, and evaluation plans [README.md:24]().
* **Sources:** `.codex/skills-index.json:24()`

### Loop Shape
The execution architecture compiled by `loop_compiler.py` in the `agent-launcher` subsystem, defining whether a CMA runs as a single-pass workflow, a bounded `grade→iterate` loop, or a recurring POSIX-cron scheduled deployment [CLAUDE.md:8]().
* **Sources:** `.codex/skills-index.json:12](), [CLAUDE.md:8()`

---

## Diagram: Natural Language Space to Code Entity Space (CMA Compilation)

This diagram illustrates how user requests to build and deploy managed agents translate through orchestration routers into concrete execution scripts and JSON build sheets.

```mermaid
graph TD
    A["User Request: Build Managed Agent"] --> B["goal_router.py (Phase Dispatch)"]
    B --> C["interview Skill / interview_planner.py"]
    C --> D["build_sheet_builder.py"]
    D --> E["build-sheet.json Artifact"]
    E --> F["stage-launch Skill / payload_generator.py"]
    F --> G["launch.sh (BYOK Runtime Execution)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `.codex/skills-index.json:12-36](), [CLAUDE.md:8()*

---

## 4. Quality Gates, Validation & Testing

### Verification Ladder
A graduated, multi-stage testing discipline (progressing from syntax verification and unit testing to integration checks and production safety validation) enforced by engineering harness specifications [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md]().
* **Sources:** `engineering/agent-harness/skills/agent-harness/references/verification_discipline.md()`

### Verification Theater
The anti-pattern of passing superficial, mock, or rubber-stamped checks without performing genuine functional verification or rigorous testing, actively blocked by repository gate rules [engineering/agent-harness/skills/agent-harness/references/verification_discipline.md]().
* **Sources:** `engineering/agent-harness/skills/agent-harness/references/verification_discipline.md()`

### Gates G1–G10 (Gate Rules G1–G7)
Automated CI validation checks and script-driven guardrails (e.g., `scripts/derive_counters.py --check`) that inspect frontmatter validity, marketplace metadata, JSON outputs, path structures, and skill counts before pull request merges [scripts/derive_counters.py:21-28]().
* **Sources:** `scripts/derive_counters.py:21-28](), [CLAUDE.md:8()`

### Headline Counters
Aggregate repository metrics (total active skills, registered plugins, python tools, references, agents, and commands) computed dynamically from the canonical tree by `scripts/derive_counters.py` [scripts/derive_counters.py:2-17]().
* **Sources:** `scripts/derive_counters.py:2-17](), [CLAUDE.md:8()`

### Sidecar
A supplemental companion file (such as `.claude-plugin/authoring-notes.json` or `.review.md` review logs) stored alongside a primary artifact to record metadata, feedback, or validation results without violating core manifest schemas [CHANGELOG.md:49]().
* **Sources:** `CHANGELOG.md:49](), [.gitignore:67-70()`

---

## 5. Memory, Context & Advanced Systems

### Atom
A granular, atomic unit of L1 memory extracted from session transcripts within the `agent-memory` subsystem, representing a single observed operational fact or correction [engineering/agent-memory/README.md]().
* **Sources:** `engineering/agent-memory/README.md](), [.gitignore:74-79()`

### L0–L3 Tiers
A hierarchical durability-based memory model used in agent memory engineering [engineering/agent-memory/DESIGN.md:24-25]():
* **L0:** Raw session transcript harvest (`SessionDigest`).
* **L1:** Extracted candidate memory atoms (`atoms.jsonl`).
* **L2:** Curated project-level operating rules (`CLAUDE.md`).
* **L3:** Global multi-project operational principles.
* **Sources:** `engineering/agent-memory/DESIGN.md:24-25](), [CHANGELOG.md()`

### Recurrence Gate
A validation threshold ensuring that a learned fact or operational adjustment has recurred across multiple independent user sessions before being promoted to higher memory tiers, distinguishing durability from one-off quality [engineering/agent-memory/DESIGN.md:78-81]().
* **Sources:** `engineering/agent-memory/DESIGN.md:78-81()`

### Contested Claim
An explicit finding or historical contradiction that is marked as debated or disputed in documentation and deltas rather than falsely harmonized or quietly discarded [CHANGELOG.md:79]().
* **Sources:** `CHANGELOG.md:79()`

### Two-Layer Memory
A memory architecture that separates short-term operational capture and transcript harvesting from long-term curated human-vetted instruction sets [CLAUDE.md:8()dat].
* **Sources:** `CLAUDE.md:8()`

### BYO-Sync Tier
A platform integration tier (supporting agents like Hermes Agent and Mistral Vibe) where users clone the core repository and execute local synchronization scripts (e.g., `python scripts/sync-hermes-skills.py`) to populate local skill directories without remote marketplace dependencies [README.md:9-10]().
* **Sources:** `README.md:9-10](), [docs/getting-started.md:64-104()`

### Mirror Tree
A specialized filesystem directory structure (`.codex/`, `.gemini/`, `.hermes/`, `.vibe/`) maintained at the repository root to mirror skill packages into alternative agent CLI runtimes [README.md:49]().
* **Sources:** `README.md:49](), [scripts/derive_counters.py:41-54()`

### QMSR / AIMS
* **QMSR (Quality System Regulation):** Regulatory frameworks and compliance guidelines implemented within the `ra-qm-team/` domain (e.g., FDA QMS, ISO 13485) [README.md:5]().
* **AIMS (AI Management Systems):** Governance standards covering AI trustworthiness and operational controls (e.g., ISO 42001, EU AI Act compliance) [README.md:5]().
* **Sources:** `README.md:5](), [.claude-plugin/marketplace.json:7()`